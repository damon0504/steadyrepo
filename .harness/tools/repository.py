"""Repository views and the small, fixed Markdown record grammar."""
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path, PurePosixPath


class Problem(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Problem(message)


def git(*args, optional=False):
    p = subprocess.run(['git', *args], capture_output=True)
    if p.returncode and not optional:
        raise Problem(p.stderr.decode(errors='replace').strip() or 'Git 操作失败')
    return p.stdout if not p.returncode else b''


def head():
    return git('rev-parse', '--verify', 'HEAD', optional=True).decode().strip()


def digest(data):
    if not isinstance(data, bytes):
        data = json.dumps(data, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(data).hexdigest()


FEATURE = 'docs/feature-list.md'
DECISION = 'docs/decision.md'
PROGRESS = 'docs/progress.md'
HANDOFF = 'docs/session-handoff.md'
CONFIG = '.harness/config.json'
CORE = ('AGENTS.md README.md .gitignore docs/product.md docs/architecture.md docs/clean-state.md '
        'docs/requirements/template.md tests/acceptance/template.md .harness/principles.md '
        '.harness/evaluation.md .harness/observability.md .harness/harness.py '
        '.githooks/pre-commit .githooks/post-commit').split() + [FEATURE, DECISION, PROGRESS, HANDOFF, CONFIG]


def local(path):
    need(isinstance(path, str) and path and PurePosixPath(path).as_posix() == path
         and not path.startswith(('/', '.git/')) and '..' not in PurePosixPath(path).parts,
         f'非法仓库路径 {path}')
    return path


class View:
    """Read one working directory, index or immutable commit, including Git file modes."""
    def __init__(self, ref='work'):
        self.ref = ref
        self.files = {}
        if ref == 'work':
            for raw in git('ls-files', '-z', '--cached', '--others', '--exclude-standard').split(b'\0'):
                if raw:
                    p = Path(os.fsdecode(raw))
                    if p.is_symlink() or p.is_file():
                        self.files[str(p)] = ('120000' if p.is_symlink() else
                                              '100755' if os.access(p, os.X_OK) else '100644', None)
        else:
            rows = git('ls-files', '--stage', '-z') if ref == 'index' else git('ls-tree', '-rz', ref)
            for row in filter(None, rows.split(b'\0')):
                meta, path = row.split(b'\t', 1)
                mode, second, third = meta.decode().split()
                if ref == 'index':
                    need(third == '0', '暂存区有未解决冲突')
                self.files[os.fsdecode(path)] = (mode, second if ref == 'index' else third)

    def read(self, path):
        local(path)
        need(path in self.files, f'缺少 {path}')
        mode, oid = self.files[path]
        need(mode in ('100644', '100755', '120000'), f'不支持此候选文件类型 {path}')
        if oid:
            return git('cat-file', 'blob', oid)
        if mode == '120000':
            return os.fsencode(os.readlink(path))
        return Path(path).read_bytes()

    def plain(self, path):
        need(path in self.files and self.files[path][0].startswith('100'), f'需要普通文件 {path}')
        return self.read(path)

    def text(self, path):
        return self.plain(path).decode()


def visible(raw):
    """Mask fenced lines while retaining offsets into the original text."""
    result = []
    fence = ''
    for line in raw.splitlines(keepends=True):
        m = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        hidden = bool(fence or m)
        if m:
            mark, tail = m.groups()
            if not fence:
                fence = mark
            elif mark.startswith(fence) and not tail.strip():
                fence = ''
        result.append(re.sub(r'[^\n]', ' ', line) if hidden else line)
    return ''.join(result)


def field(body, name, optional=False):
    hits = re.findall(r'^- ' + name + r'[：:] *([^\n]*)$', visible(body), re.M)
    if not hits and optional:
        return ''
    need(len(hits) == 1 and hits[0].strip(), f'{name} 缺失或重复')
    return hits[0].strip()


def sections(body, level):
    pattern = '^' + '#' * level + r' ([^\n]+)$'
    headings = list(re.finditer(pattern, visible(body), re.M))
    result = {}
    for i, m in enumerate(headings):
        name = m[1].strip()
        need(name not in result, f'重复标题 {name}')
        content = body[m.end():headings[i+1].start() if i+1 < len(headings) else len(body)]
        result[name] = content.lstrip('\n').rstrip() if level == 4 and name == '完成条件' else content.strip()
    return result


def records(raw, kind):
    entries = {}
    for title, body in sections(raw, 3).items():
        m = re.fullmatch(kind + r'-(\d{3,}) *\| *(.+)', title)
        need(m and int(m[1]) > 0, f'记录标题不合法 {title}')
        key = kind + '-' + m[1]
        need(key not in entries, f'重复 ID {key}')
        entries[key] = (m[2], body)
    return entries


def refs(value):
    return [] if value in ('', '无') else re.split(r'[,，、\s]+', value)


def acyclic(edges):
    done = set()
    def visit(key, stack):
        need(key in edges, f'引用不存在 {key}')
        need(key not in stack, f'循环引用 {key}')
        if key not in done:
            for dep in edges[key]:
                visit(dep, stack | {key})
            done.add(key)
    for key in edges:
        visit(key, set())


def minute(value):
    need(re.fullmatch(r'\d{4}-\d\d-\d\d \d\d:\d\d', value), f'时间应精确到分钟 {value}')
    dt.datetime.strptime(value, '%Y-%m-%d %H:%M')


def config(view):
    c = json.loads(view.text(CONFIG))
    need(c['schema_version'] == 1 and c['harness_version'], '不支持的配置版本')
    for key in ('setup','dev','check','test','build','health'):
        cmd = c['commands'][key]
        need(cmd is None or isinstance(cmd, list) and cmd and all(isinstance(s,str) and s for s in cmd),
             f'{key} 需要非空 argv 或 null')
    required = c['verify']['required']
    need(isinstance(required,list) and 'test' in required and set(required) <= {'check','test','build'}, '必要检查须包含 test')
    need(isinstance(c['diagnostics']['required_env'],list) and all(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',s) for s in c['diagnostics']['required_env']), '环境变量名无效')
    for key in ('retention_days','max_run_bytes'):
        need(type(c['runtime'][key]) is int and c['runtime'][key] > 0, '容量或保留期限非法')
    return c


def documents(view):
    for path in CORE:
        need(view.plain(path).strip(), f'空文件 {path}')
    config(view)
    raw = view.text(FEATURE)
    fs = {}
    for key, (name, body) in records(raw,'F').items():
        parts = sections(body,4)
        need(all(parts.get(k) for k in ('功能描述','完成条件','验证结果')), f'{key} 缺少描述、条件或结果')
        criteria = []
        for number,line in enumerate(visible(parts['完成条件']).splitlines(),1):
            if line.strip():
                item = re.fullmatch(r'- \[([ xX])\] (\S.*)',line)
                need(item, f'{key} 完成条件格式无效（区内第 {number} 行），请将每项条件顶格单列')
                criteria.append(item.groups())
        need(criteria, f'{key} 缺少完成条件')
        status = field(body,'状态')
        need(status in ('待开始','进行中','已完成','已阻塞','已取消'), f'{key} 状态无效')
        if status in ('已取消','已阻塞'):
            field(body,'原因')
        if status == '已阻塞':
            path = field(body,'断点')
            need(path.startswith('docs/handoffs/') and view.plain(path).strip(), '阻塞任务需要独立断点')
        links = refs(field(body,'关联',True))
        for path in links:
            if not re.fullmatch(r'F-\d{3,}',path):
                view.plain(path)
        if status == '已完成':
            need(all(x.lower() == 'x' for x,_ in criteria), f'{key} 条件未全部勾选')
        fs[key] = dict(name=name, status=status, scope=parts['功能描述'], criteria=[c for _,c in criteria],
                       criteria_text=re.sub(r'(?m)^- \[[xX]\] ', '- [ ] ',parts['完成条件'].strip()),
                       deps=refs(field(body,'依赖',True)), links=links, result=parts['验证结果'])
    acyclic({k:v['deps'] for k,v in fs.items()})
    for f in fs.values():
        need(all(k in fs for k in f['links'] if re.fullmatch(r'F-\d{3,}',k)), '关联功能不存在')
    need(sum(f['status'] == '进行中' for f in fs.values()) <= 1, '多个功能进行中')
    ds = records(view.text(DECISION),'D')
    edges = {}
    targets = set()
    for key, (_,body) in ds.items():
        minute(field(body,'时间'))
        need(field(body,'状态') in ('生效','已废弃','已被替代'), f'{key} 决策状态无效')
        need(all(sections(body,4).get(s) for s in ('背景','决策','依据')), f'{key} 缺少决策内容')
        edges[key] = refs(field(body,'替代'))
        for other in edges[key]:
            need(other in ds and other not in targets and field(ds[other][1],'状态') == '已被替代', '替代关系冲突')
            targets.add(other)
    acyclic(edges)
    need(all(field(b,'状态') != '已被替代' or k in targets for k,(_,b) in ds.items()), '缺少替代决策')
    progress = sections(view.text(PROGRESS),2)
    minute(field(progress['当前状态'],'更新时间'))
    for name in ('当前阶段','整体进展','当前重点','阻塞问题'):
        field(progress['当前状态'],name)
    times = []
    for title,body in sections(progress['工作日志'],3).items():
        date, sep, label = title.partition(' | ')
        minute(date)
        need(sep and label and field(body,'成果'), '工作日志需要标题和成果')
        times.append(date)
    need(times == sorted(times,reverse=True), '工作日志须倒序')
    handoff = view.text(HANDOFF)
    minute(field(handoff,'交接时间'))
    active = field(handoff,'关联功能')
    need(active == '无' or active in fs and fs[active]['status'] in ('进行中','已阻塞'), '交接功能无效')
    return fs


def plan(view, fs, key, independent):
    f = fs[key]
    basis = {k:f[k] for k in ('name','scope','criteria','criteria_text','deps','links')}
    basis['references'] = {p:digest(view.plain(p)) for p in f['links'] if p not in fs}
    basis['commands'] = config(view)['commands']
    basis['required'] = config(view)['verify']['required']
    basis['independent'] = independent
    return basis


def fingerprint(view, basis):
    entries = []
    for path,(mode,_) in sorted(view.files.items()):
        if path.startswith(('tests/evidence/','docs/handoffs/')) or path in (FEATURE,PROGRESS,HANDOFF):
            continue
        entries.append([path,mode,digest(view.read(path))])
    return digest([basis,entries])


def change_record(key, edits, receipt=None):
    path = Path(FEATURE)
    raw = path.read_text()
    mask = visible(raw)
    m = re.search(r'^### '+key+r' *\|[^\n]*\n',mask,re.M)
    need(m, f'未找到 {key}')
    end = re.search(r'^### ', mask[m.end():],re.M)
    stop = m.end()+end.start() if end else len(raw)
    body = raw[m.end():stop]
    for pattern,replacement in edits:
        matches = list(re.finditer(pattern,visible(body),re.M))
        need(matches, f'{key} 缺少可更新字段')
        for hit in reversed(matches):
            body = body[:hit.start()]+replacement(hit)+body[hit.end():]
    if receipt:
        # Update only the two delivery sections, including when checkboxes already have ticks.
        for title in ('完成条件','验证结果'):
            mask = visible(body)
            header = re.search(r'^#### '+title+r'$',mask,re.M)
            need(header, f'缺少 {title}')
            rest = re.search(r'^#{1,4} ',mask[header.end():],re.M)
            stop_at = header.end()+rest.start() if rest else len(body)
            content = body[header.end():stop_at]
            if title == '完成条件':
                for tick in reversed(list(re.finditer(r'^- \[ \] ',visible(content),re.M))):
                    content = content[:tick.start()]+'- [x] '+content[tick.end():]
            else:
                content = '\n\n'+receipt+'\n\n'
            body = body[:header.end()]+content+body[stop_at:]
    return raw[:m.end()]+body+raw[stop:]
