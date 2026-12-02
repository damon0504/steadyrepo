"""Local coordination, bounded event journal and observable subprocesses."""
from contextlib import contextmanager
from datetime import datetime, timezone, timedelta
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from uuid import uuid4

from repository import Problem, need, digest, git

RT = Path('.harness/runtime')
RUNS = RT/'runs'
LOCK = RT/'active-run.lock'
ZONE = timezone(timedelta(hours=8))
EXIT = {'PASS':0,'FAIL':1,'NOT_CONFIGURED':3,'SKIPPED':4,'BLOCKED':5,'INTERRUPTED':130}


def now():
    return datetime.now(ZONE).isoformat(timespec='milliseconds')


def safe(path):
    path = Path(path)
    need(not any(p.is_symlink() for p in (path,*path.parents)), f'拒绝经符号链接写入 {path}')
    return path


def atomic(path, data):
    path = safe(path)
    path.parent.mkdir(exist_ok=True, parents=True)
    data = data if isinstance(data,str) else json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=path.parent,delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp,path)
    finally:
        temp.unlink(missing_ok=True)


def load(path):
    return json.loads(safe(path).read_text())


@contextmanager
def guard(name='state'):
    safe(RT).mkdir(exist_ok=True,parents=True)
    with safe(RT/(name+'.guard')).open('a+b') as f:
        if os.name == 'nt':
            import msvcrt
            if f.tell() == 0:
                f.write(b'0')
                f.flush()
            f.seek(0)
            msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK if name == 'state' else msvcrt.LK_LOCK,1)
        else:
            import fcntl
            try:
                fcntl.flock(f,fcntl.LOCK_EX | (fcntl.LOCK_NB if name == 'state' else 0))
            except BlockingIOError:
                raise Problem('工作区正在执行其他状态变更或验证') from None
        yield


def folder(rid):
    need(re.fullmatch(r'R-[a-f0-9]{16}',rid), 'Run ID 无效')
    return safe(RUNS/rid)


def state(rid):
    return load(folder(rid)/'run.json')


def save(s):
    atomic(folder(s['run'])/'run.json',s)


def current():
    return state(load(LOCK)['run']) if safe(LOCK).exists() else None


def session():
    return os.getenv('HARNESS_SESSION') or os.getenv('CODEX_THREAD_ID') or 'pid-'+str(os.getppid())


def alive(pid):
    if os.name == 'nt':
        # Windows os.kill(pid, 0) is not a portable liveness probe.
        import ctypes
        from ctypes import wintypes
        kernel = ctypes.WinDLL('kernel32',use_last_error=True)
        kernel.OpenProcess.restype = wintypes.HANDLE
        handle = kernel.OpenProcess(0x00100000,False,pid)  # SYNCHRONIZE
        if not handle:
            return ctypes.get_last_error() != 87  # ERROR_INVALID_PARAMETER: no such process
        try:
            return kernel.WaitForSingleObject(wintypes.HANDLE(handle),0) != 0
        finally:
            kernel.CloseHandle(wintypes.HANDLE(handle))
    try:
        os.kill(pid,0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def owner(s):
    need(s and s['session'] == session() and not s.get('handoff'), '需要当前 Run 的拥有会话，先查看 recover')


def new_id():
    return 'R-'+uuid4().hex[:16]


def journal(s):
    path = folder(s['run'])
    with guard('events'):
        return read_events(path)


def read_events(path):
    log = safe(path/'events.jsonl')
    mark = safe(path/'journal.json')
    gaps, events = [], []
    if not mark.exists():
        gaps.append('缺少日志水位')
    try:
        stamp = load(mark) if mark.exists() else {}
        need(isinstance(stamp,dict),'水位结构无效')
    except (TypeError,ValueError):
        stamp = {}
        gaps.append('日志水位损坏')
    if log.exists():
        for i,line in enumerate(log.read_bytes().splitlines(keepends=True),1):
            try:
                item = json.loads(line)
                need(isinstance(item,dict) and all(isinstance(item.get(k),str) for k in
                     ('event','time','source','run','feature')) and item['seq'] == i and line.endswith(b'\n'),
                     '事件结构、序号或尾部异常')
                events.append(item)
            except (KeyError,TypeError,ValueError):
                gaps.append(f'第 {i} 条损坏')
                break
    else:
        gaps.append('整份事件日志缺失')
    if len(events) != stamp.get('count') or (events and events[0]['event'] != 'run.start'):
        gaps.append('生命周期记录不完整')
    if stamp.get('gap'):
        gaps.append(stamp['gap'])
    return events,gaps


def event(s, event_name, source='cli', **data):
    if not s:
        return
    path = folder(s['run'])
    with guard('events'):
        mark = path/'journal.json'
        log = safe(path/'events.jsonl')
        if event_name == 'run.start' and not mark.exists() and not log.exists():
            events,gaps = [],[]
        else:
            events,gaps = read_events(path)
        if gaps:
            raise Problem('采集异常，保留原始现场：'+'、'.join(gaps))
        item = dict(seq=len(events)+1,time=now(),run=s['run'],feature=s['feature'],source=source,event=event_name,**data)
        data_bytes = (json.dumps(item,ensure_ascii=False)+'\n').encode()
        if (log.stat().st_size if log.exists() else 0)+len(data_bytes) > s['limit']:
            atomic(mark,dict(count=len(events),gap='事件容量超限'))
            raise Problem('事件容量超限，未写入')
        with log.open('ab') as f:
            f.write(data_bytes)
            f.flush()
            os.fsync(f.fileno())
        atomic(mark,dict(count=len(events)+1))


def recovery_event(s, name, **data):
    """Preserve a damaged journal while recording recovery in durable Run state."""
    gaps = journal(s)[1]
    if not gaps:
        try:
            event(s,name,**data)
        except Problem:
            gaps = journal(s)[1]
            if not gaps:
                raise
    if gaps:
        s['collection_gap'] = '恢复或结清时的原事件缺口：'+'、'.join(gaps)


SENSITIVE_PATTERN = re.compile(r'(?:password|passwd|secret|token|authorization|cookie|api[_-]?key|private[_-]?key)[ \t]*["\x27]?[ \t]*[:=][ \t]*["\x27]?\S+|bearer\s+\S+|-----BEGIN [A-Z ]*PRIVATE KEY|(?:sk-|gh[pousr]_|github_pat_|AKIA)[A-Za-z0-9_-]{8,}|https?://[^\s/]+:[^\s@]+@',re.I)


def note(value):
    need(isinstance(value,str) and 0 < len(value.strip()) <= 500 and not SENSITIVE_PATTERN.search(value),
         '说明应为不含凭据的简短文字')


def identifier(value):
    need(re.fullmatch(r'[\w.:-]{1,128}',value) and not SENSITIVE_PATTERN.search(value),'会话标识无效')
    return value


def diagnostic(output):
    """Persist known error classes and tracked source locations, never message text."""
    tracked = {os.fsdecode(p) for p in git('ls-files','-z','--cached').split(b'\0') if p}
    root = str(Path.cwd()) + os.sep
    kinds = {'AssertionError','AttributeError','FileNotFoundError','ImportError','IndexError',
             'KeyError','ModuleNotFoundError','NameError','OSError','PermissionError','RuntimeError',
             'SyntaxError','TypeError','ValueError','ZeroDivisionError','Error','RangeError',
             'ReferenceError','AggregateError','URIError'}
    result = []
    frames = None
    line_counts = {}
    for line in output.splitlines():
        line = line.strip().removeprefix('# ').strip()
        if line == 'Traceback (most recent call last):':
            frames = 'python'
        kind = line.partition(':')[0]
        if kind in kinds:
            frames = 'node'
            if kind not in result:
                result.append(kind)
        frame = None
        if frames == 'python':
            frame = re.fullmatch(r'File "([^"]+\.py)", line (\d{1,6})(?:, in .*)?',line)
        elif frames == 'node':
            frame = re.fullmatch(r'at (?:.*? \()?(?:file://)?([^():]+\.[cm]?js):'
                                 r'(\d{1,6})(?::\d{1,6})?\)?',line)
        if frame:
            path = frame[1].removeprefix(root)
            if (path not in tracked or not re.fullmatch(r'[\w./-]{1,160}',path)
                    or sum(c.isdigit() for c in path) > 5 or SENSITIVE_PATTERN.search(path)):
                continue
            if path not in line_counts:
                source = Path(path)
                try:
                    regular = source.resolve() == Path.cwd()/source and source.is_file()
                    bounded = regular and source.stat().st_size <= 1048576
                    line_counts[path] = len(source.read_bytes().splitlines()) if bounded else 0
                except OSError:
                    line_counts[path] = 0
            location = f'{path}:{frame[2]}'
            if 0 < int(frame[2]) <= line_counts[path] and location not in result:
                result.append(location)
    return result[-10:] + ['错误消息正文及未知位置已省略；请在相同候选上重现']


def test_count(output):
    patterns = (r'Ran (\d+) tests?\b', r'\b(\d+) passed\b', r'(?:^|\n)[#ℹ ]*pass (\d+)\b',
                r'\bTests:\s*(\d+) passed', r'^HARNESS_TESTS=(\d+)\s*$')
    counts = [int(n) for p in patterns for n in re.findall(p,output,re.M)]
    excluded = re.findall(r'(?:skipped|expected failures)=(\d+)',output)
    n = max(counts, default=0)
    return max(0,n-sum(map(int,excluded)))


def execute(name,argv,s=None):
    if not argv:
        return dict(name=name,status='NOT_CONFIGURED',exit_code=None)
    event(s,name+'.started')
    start = time.monotonic()
    tail = bytearray()
    interrupted = False
    def stop(signum,frame):
        nonlocal interrupted
        interrupted = True
        raise KeyboardInterrupt
    proc = None
    old = {}
    try:
        for sig in (signal.SIGTERM,signal.SIGINT):
            old[sig] = signal.signal(sig,stop)
        proc = subprocess.Popen(argv,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,bufsize=0,
                                start_new_session=os.name != 'nt')
        while True:
            chunk = os.read(proc.stdout.fileno(),8192)
            if not chunk:
                break
            sys.stdout.buffer.write(chunk)
            sys.stdout.buffer.flush()
            tail.extend(chunk)
            del tail[:-65536]
        code = proc.wait()
        status = 'INTERRUPTED' if code < 0 else 'PASS' if code == 0 else 'FAIL'
    except KeyboardInterrupt:
        interrupted = True
        code,status = 130,'INTERRUPTED'
    except OSError as exc:
        tail.extend(f'Error: {type(exc).__name__} errno {exc.errno}'.encode())
        code,status = None,'BLOCKED'
    finally:
        for sig,handler in old.items():
            signal.signal(sig,handler)
        if proc and interrupted:
            try:
                if os.name != 'nt':
                    os.killpg(proc.pid,signal.SIGTERM)
                    time.sleep(.15)
                    os.killpg(proc.pid,signal.SIGKILL)
                else:
                    proc.kill()
            except ProcessLookupError:
                pass
            except PermissionError:
                # Some desktop sandboxes permit signalling the direct child only.
                proc.kill()
                tail.extend(b'\nError: process group signalling denied; check descendants')
            proc.wait()
        if proc:
            proc.stdout.close()
    output = tail.decode(errors='replace')
    row = dict(name=name,status=status,exit_code=code,duration_ms=round(1000*(time.monotonic()-start)))
    if name in ('test','harness','maintenance') and (status == 'PASS' or code == 5 and 'NO TESTS RAN' in output):
        row['tests'] = test_count(output)
        if not row['tests']:
            row.update(status='SKIPPED',summary=['未检测到已执行的有效测试'])
    if row['status'] != 'PASS' and 'summary' not in row:
        row['summary'] = diagnostic(output)
    event(s,name+'.finished',**row)
    return row


def clean(days):
    cutoff = datetime.now(ZONE)-timedelta(days=days)
    removed = []
    active = current()
    for p in sorted(safe(RUNS).glob('R-*')):
        safe(p)
        s = state(p.name)
        if active and active['run'] == p.name or s['status'] not in ('COMPLETED','CANCELLED'):
            continue
        if datetime.fromisoformat(s['ended']) < cutoff:
            need(not any(x.is_symlink() for x in p.rglob('*')), '清理遇到符号链接')
            shutil.rmtree(p)
            removed.append(p.name)
    return removed
