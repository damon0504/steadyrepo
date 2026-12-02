#!/usr/bin/env python3
"""通用项目 Harness 的公共入口。"""
import argparse
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'.harness/tools'))
from repository import (CONFIG, FEATURE, HANDOFF, Problem, View, change_record, config,
                        digest, documents, field, git, head, need, plan)
import runtime as rt
import evidence as ev


def hooks():
    configured = git('config','--get','core.hooksPath',optional=True).decode().strip()
    enabled = configured == '.githooks' and all(os.access(Path('.githooks')/name,os.X_OK)
                                                for name in ('pre-commit','post-commit','commit-msg'))
    return dict(path=configured or '默认 .git/hooks',enabled=enabled)


def setup():
    view = View()
    documents(view)
    configured = git('config','--get','core.hooksPath',optional=True).decode().strip()
    if configured != '.githooks':
        default = Path(git('rev-parse','--git-path','hooks').decode().strip())
        need(not configured and not any(p.is_file() and not p.name.endswith('.sample') for p in default.glob('*')),
             '已有 Git Hooks，保留配置；请协调现有门禁后启用')
        git('config','--local','core.hooksPath','.githooks')
    need(hooks()['enabled'],'Git Hooks 配置异常或不可执行')
    cmd = config(view)['commands']['setup']
    return rt.execute('setup',cmd) if cmd else dict(status='PASS',harness='Git Hooks 已启用',product='NOT_CONFIGURED')


def git_status():
    return git('-c','core.quotepath=false','status','--porcelain=v1','--untracked-files=all').decode().splitlines()


def start(a):
    need(not rt.current(),'工作区已有运行锁')
    need(head() and not git_status(),'请先核对并保存需求，使用干净工作区或独立 worktree')
    need(hooks()['enabled'],'Git Hooks 未启用，请先 setup')
    view = View()
    fs = ev.audit(view)
    key = a.feature
    need(key in fs and fs[key]['status'] in ('待开始','已阻塞'), '当前状态不能启动')
    need(all(fs[k]['status'] == '已完成' for k in fs[key]['deps']), '功能依赖未满足')
    need(not any(f['status'] == '进行中' for f in fs.values()), '存在进行中任务')
    sid = rt.identifier(a.session or rt.session())
    if a.authorization:
        rt.note(a.authorization)
    need(not a.authorization or a.independent, '核心授权任务必须独立验收')
    s = dict(run=rt.new_id(),feature=key,session=sid,builder=sid,pid=os.getppid(),base=head(),
             started=rt.now(),status='STARTING',plan=plan(view,fs,key,a.independent),
             limit=config(view)['runtime']['max_run_bytes'])
    s['authorization'] = a.authorization
    if a.continues:
        need(re.fullmatch(r'R-[a-f0-9]{16}',a.continues),'原 Run 标识无效')
        s['continues'] = a.continues
    rt.save(s)
    rt.atomic(rt.LOCK,dict(run=s['run']))
    rt.event(s,'run.start',base=s['base'])
    rt.atomic(FEATURE,change_record(key,[(r'^- 状态：(?:待开始|已阻塞)$',lambda m:'- 状态：进行中')]))
    s['status'] = 'ACTIVE'
    rt.save(s)
    return dict(status='PASS',run=s['run'],session=sid,plan_digest=digest(s['plan']))


def codex_event():
    data = sys.stdin.buffer.read(65537)
    need(len(data) <= 65536,'Hook 输入超限')
    obj = json.loads(data)
    name = obj['hook_event_name']
    need(name in ('SessionStart','Stop','PostToolUse'),'不支持的事件')
    sid = obj['session_id']
    need(isinstance(sid,str) and re.fullmatch(r'[\w.:-]{1,128}',sid),'会话标识无效')
    cwd = obj['cwd']
    need(Path(cwd).is_absolute() and subprocess.check_output(
        ['git','-C',cwd,'rev-parse','--show-toplevel'],text=True).strip() == str(ROOT),'Hook 仓库不匹配')
    if name == 'PostToolUse':
        need(isinstance(obj.get('tool_name'),str) and obj['tool_name'],'缺少工具标识')
    s = rt.current()
    callback = dict(callback=name,session_hash=digest(sid))
    if s and sid == s['session'] and not s.get('handoff'):
        rt.event(s,'codex.callback',source='codex',**callback)
    else:
        # Latest sample is sufficient to distinguish unbound callbacks from run coverage.
        rt.atomic(rt.RT/'unbound.json',dict(time=rt.now(),**callback))
    return None


def report(s):
    events,gaps = rt.journal(s)
    if s.get('collection_gap') and s['collection_gap'] not in gaps:
        gaps.append(s['collection_gap'])
    running = {}
    for item in events:
        name = item['event']
        if name.endswith('.started'):
            running[name[:-8]] = item['time']
        if name.endswith('.finished'):
            running.pop(name[:-9],None)
    return dict(run=s['run'],feature=s['feature'],status=s['status'],started=s['started'],ended=s.get('ended'),
                continues=s.get('continues'),successor=s.get('successor'),
                base=s['base'],final=s.get('final'),session=s['session'],owner_process_alive=rt.alive(s['pid']),
                handed_off=s.get('handoff',False),candidate=s.get('verification'),plan_digest=digest(s['plan']),
                evidence=str(rt.folder(s['run'])),events=events,gaps=gaps,unfinished_operations=running,
                coverage=dict(cli=any(e['source']=='cli' for e in events),git=any(e['source']=='git' for e in events),
                              codex=any(e['source']=='codex' for e in events)),
                root_cause='待核实，错误摘要是机器观察',next='核查失败或未结束的操作、当前 Git 差异及证据；修复后重新验证')


def latest():
    paths = list(rt.safe(rt.RUNS).glob('R-*/run.json'))
    return rt.load(max(paths,key=lambda p:p.stat().st_mtime_ns)) if paths else None


def doctor(a,s):
    view = View()
    result = dict(python=platform.python_version(),git=git('--version').decode().strip(),head=head(),
                  branch=git('branch','--show-current').decode().strip(),worktree=git_status(),git_hooks=hooks())
    issues = []
    try:
        fs = ev.audit(view,s)
        active = [k for k,f in fs.items() if f['status'] == '进行中']
        result['active_features'] = active
        last = s or latest()
        retained = (not s and last and last['status'] == 'SUPERSEDED' and active == [last['feature']])
        if retained:
            result['retained_workspace'] = '原现场保留；后续工作可在已交付版本继续：'+last['final']
        elif active != ([s['feature']] if s else []):
            issues.append('核对运行锁与功能状态（可能尚待提交或 finish）')
    except (Problem,OSError,KeyError,TypeError,ValueError) as e:
        issues.append(str(e))
    if not result['git_hooks']['enabled']:
        issues.append('Git Hooks 未启用或配置异常')
    hook_path = Path('.codex/hooks.json')
    result['codex_config'] = '未配置'
    if hook_path.exists():
        try:
            handlers = json.loads(hook_path.read_text())['hooks']
            for name in ('SessionStart','PostToolUse','Stop'):
                groups = handlers[name]
                need(isinstance(groups,list) and groups, f'{name} 没有处理器')
                commands = []
                for group in groups:
                    need(isinstance(group,dict) and isinstance(group.get('hooks'),list),'Hook 组结构无效')
                    commands.extend(h for h in group['hooks'] if isinstance(h,dict) and h.get('type') == 'command')
                need(any(isinstance(h.get('command'),str) and '.harness/harness.py' in h['command']
                         and h['command'].rstrip().endswith(' codex-event') for h in commands),
                     f'{name} 未连接本仓库回调入口')
            result['codex_config'] = '已配置；信任及实际启用状态须在客户端 /hooks 核对'
        except (KeyError,OSError,ValueError,TypeError) as e:
            result['codex_config'] = '配置异常 '+str(e)
            issues.append(result['codex_config'])
    if (rt.RT/'codex-gap.json').exists():
        result['last_callback_error'] = rt.load(rt.RT/'codex-gap.json')
        issues.append('曾出现回调采集异常，请核查客户端日志及时间')
    result['unbound_callback'] = rt.load(rt.RT/'unbound.json') if (rt.RT/'unbound.json').exists() else '未观测'
    if s or latest():
        r = report(s or latest())
        result['recent_run'] = r
        if not s and r['status'] in ('STARTING','ACTIVE'):
            issues.append('存在没有运行锁的未结束 Run，请核查现场')
        if r['gaps'] or r['unfinished_operations'] or s and not r['owner_process_alive']:
            issues.append('存在采集缺口、未结束操作或原占用进程退出，请核对 recover')
    cfg = config(view)
    result['missing_env'] = [k for k in cfg['diagnostics']['required_env'] if not os.getenv(k)]
    health = cfg['commands']['health']
    result['health'] = rt.execute('health',health,s) if a.health else ('SKIPPED' if health else 'NOT_CONFIGURED')
    result['issues'] = issues
    result['status'] = 'BLOCKED' if issues or result['missing_env'] else 'PASS'
    if isinstance(result['health'],dict) and result['health']['status'] != 'PASS':
        result['status'] = result['health']['status']
    return result


def finish(s,checkpoint=None):
    locked = s is not None
    if not locked:
        s = latest()
        need(s and s['status'] == 'COMPLETED' and s['final'] == head(),'无可核实的本次交付')
    rt.owner(s)
    need(not git_status() and head() != s['base'],'交付或断点须已提交，工作区须完成核对')
    need(git('merge-base',s['base'],head()).decode().strip() == s['base'],'提交历史与初始版本分叉')
    view = View(head())
    fs = ev.audit(view,s)
    key = s['feature']
    f = fs[key]
    if s['status'] == 'COMPLETED':
        need(s['final'] == head() and checkpoint in (None,'HEAD'),'已结清交付的版本或断点不符')
        checkpoint = None
    if checkpoint:
        need(f['status'] in ('已取消','已阻塞'),'仅阻塞或取消任务可保存断点')
        need(re.fullmatch(r'[\w./-]+',checkpoint) and not checkpoint.startswith('-'),'checkpoint 引用无效')
        ref = git('rev-parse','--verify',checkpoint+'^{commit}').decode().strip()
        need('未验证' in git('log','-1','--format=%s',ref).decode(),'checkpoint 须明确标记未验证')
        need(ref != s['base'] and git('merge-base',s['base'],ref).decode().strip() == s['base'],
             'checkpoint 须从本次 Run 的起点产生')
        snapshot = documents(View(ref))
        need(key in snapshot and snapshot[key]['status'] in ('进行中','已阻塞','已取消'),
             'checkpoint 须包含本功能执行现场')
        changed = ev.changed(view,View(s['base']))
        need(all(p in (FEATURE,HANDOFF,'docs/progress.md') or p.startswith('docs/handoffs/') for p in changed),
             '任务改动应隔离至 checkpoint 分支')
        if f['status'] == '已阻塞':
            body = view.text(field(ev.records(view.text(FEATURE),'F')[key][1],'断点'))
            need(checkpoint in body or ref in body,'独立断点须引用 checkpoint')
        status = 'BLOCKED' if f['status'] == '已阻塞' else 'CANCELLED'
    else:
        need(f['status'] == '已完成','功能尚未通过验收')
        origin = ev.check_receipt(view,fs,key,s)
        need(origin == head() and s['run'] in f['result'] and ev.candidate(view,s) == s['verification']['fingerprint']
             and digest(view.plain(f['result'])) == s.get('receipt'),'实际提交不是本次通过的交付')
        status = 'COMPLETED'
    if s['status'] != status:
        rt.recovery_event(s,'run.finish',result=status,commit=head())
        s.update(status=status,final=head(),ended=rt.now())
        rt.save(s)
    if locked:
        rt.LOCK.unlink()
    return dict(status='PASS',result=status,commit=head(),collection_gap=s.get('collection_gap'))


def settle_delivery(a,s):
    need(a.apply and re.fullmatch(r'R-[a-f0-9]{16}',a.confirm_run or ''),
         '结清隔离交付须 --apply 并明确 --confirm-run 原Run')
    locked = s is not None
    if not locked:
        s = rt.state(a.confirm_run)
        need(s['status'] == 'SUPERSEDED','无匹配的已结清原 Run')
    need(s['run'] == a.confirm_run and re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}',a.delivered),
         '原 Run 或交付提交无效')
    if s['status'] == 'SUPERSEDED':
        need(s['final'] == a.delivered,'重复结清引用的交付版本不符')
    else:
        need(s['status'] == 'ACTIVE' and (s.get('handoff') or not rt.alive(s['pid'])),
             '活动拥有者须先交接；异常退出须核实 Run')
    need(head() == s['base'] and git('merge-base',s['base'],a.delivered).decode().strip() == s['base'],
         '隔离交付或原现场与 Run 起点不符')
    view = View(a.delivered)
    fs = documents(view)
    key = s['feature']
    need(fs[key]['status'] == '已完成' and ev.check_receipt(view,fs,key,tip=a.delivered) == a.delivered,
         '需要隔离交付的原始提交与正式收据')
    receipt = json.loads(view.plain(fs[key]['result']))
    need(receipt.get('predecessor') == dict(run=s['run'],base=s['base']) and receipt['run'] != s['run']
         and receipt['plan_digest'] == digest(s['plan']),'接续收据与原 Run、起点或冻结计划不符')
    if s['status'] != 'SUPERSEDED':
        rt.recovery_event(s,'run.superseded',successor=receipt['run'],commit=a.delivered)
        s.update(status='SUPERSEDED',successor=receipt['run'],final=a.delivered,ended=rt.now())
        rt.save(s)
    if locked:
        rt.LOCK.unlink()
    return dict(status='PASS',result='SUPERSEDED',run=s['run'],successor=s['successor'],commit=s['final'],
                next='原工作树和暂存区保留；在已交付工作树继续开发')


def recover(a,s):
    if a.delivered:
        return settle_delivery(a,s)
    need(s,'无活动 Run')
    if not a.apply:
        return dict(status='SKIPPED',preview=report(s),head=head(),worktree=git_status())
    need(s['status'] != 'SUPERSEDED','接续已交付，请用原 Run 和交付提交复核收尾')
    if s['status'] in ('COMPLETED','CANCELLED','BLOCKED'):
        need(s.get('final') == head() and not git_status(),'收尾提交与现场不符')
        if s['status'] == 'COMPLETED':
            fs = ev.audit(View(head()),s)
            need(ev.check_receipt(View(head()),fs,s['feature'],s) == head()
                 and digest(View(head()).plain(fs[s['feature']]['result'])) == s.get('receipt'),
                 '已交付收据与本次 Run 不符')
        rt.LOCK.unlink()
        return dict(status='PASS',result=s['status'])
    need(s.get('handoff') or a.confirm_run == s['run'] and not rt.alive(s['pid']),
         '原会话需主动 handoff；异常接管需核对原占用者已退出及 --confirm-run RunID')
    need(git('merge-base',s['base'],head()).decode().strip() == s['base'],'Git 历史与 Run 不符')
    old = s['session']
    if s['status'] == 'STARTING':
        fs = documents(View())
        if fs[s['feature']]['status'] != '进行中':
            rt.atomic(FEATURE,change_record(s['feature'],[(r'^- 状态：(?:待开始|已阻塞)$',lambda m:'- 状态：进行中')]))
    s.update(session=rt.identifier(a.session or rt.session()),pid=os.getppid(),handoff=False,status='ACTIVE')
    rt.recovery_event(s,'run.recover',previous_session=old,new_session=s['session'])
    rt.save(s)
    return dict(status='PASS',run=s['run'],session=s['session'])


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command',required=True)
    for name in ('setup','dev','check','test','build','finish','start','status','doctor','report','recover',
                 'verify','accept','handoff','refreeze','clean','evidence','pre-commit','post-commit','commit-msg','codex-event'):
        cmd = sub.add_parser(name)
        if name in ('start','evidence'):
            cmd.add_argument('feature')
        if name in ('start','recover'):
            cmd.add_argument('--session')
        if name == 'start':
            cmd.add_argument('--independent',action='store_true')
            cmd.add_argument('--authorization')
            cmd.add_argument('--continues',help='隔离接续的原 Run ID')
        if name == 'recover':
            cmd.add_argument('--apply',action='store_true')
            cmd.add_argument('--confirm-run')
            cmd.add_argument('--delivered',help='已独立交付的接续提交完整 SHA')
        if name == 'doctor':
            cmd.add_argument('--health',action='store_true')
        if name == 'finish':
            cmd.add_argument('--checkpoint')
        if name == 'verify':
            cmd.add_argument('--harness-only',action='store_true')
        if name == 'accept':
            cmd.add_argument('review')
        if name == 'commit-msg':
            cmd.add_argument('message')
        if name == 'report':
            cmd.add_argument('run',nargs='?')
        if name == 'refreeze':
            cmd.add_argument('--reason',required=True)
            cmd.add_argument('--approval',help='已批准决策的完整提交号:D-编号')
    return p


def dispatch(a):
    name = a.command
    s = rt.current()
    if name == 'setup':
        return setup()
    if name == 'codex-event':
        try:
            return codex_event()
        except (KeyError,ValueError,TypeError,OSError,subprocess.SubprocessError):
            rt.atomic(rt.RT/'codex-gap.json',dict(time=rt.now(),reason='回调输入、仓库定位或日志写入异常'))
            raise
    if name == 'pre-commit':
        ev.precommit(s)
    elif name == 'commit-msg':
        if s:
            status = documents(View('index'))[s['feature']]['status']
            need(status == '已完成' or '未验证' in Path(a.message).read_text().splitlines()[0],
                 '断点提交标题须明确标记「未验证」')
    elif name == 'post-commit':
        if s:
            rt.event(s,'git.commit',source='git',commit=head())
        else:
            rt.atomic(rt.RT/'last-commit.json',dict(commit=head(),time=rt.now()))
    elif name == 'start':
        return start(a)
    elif name == 'finish':
        return finish(s,a.checkpoint)
    elif name == 'recover':
        return recover(a,s)
    elif name == 'handoff':
        rt.owner(s)
        need(field(Path(HANDOFF).read_text(),'关联功能') == s['feature'],'交接需指向当前功能')
        if not rt.journal(s)[1]:
            rt.event(s,'run.handoff')
        s['handoff'] = True
        rt.save(s)
    elif name == 'refreeze':
        rt.owner(s)
        rt.note(a.reason)
        basis = plan(View(),documents(View()),s['feature'],s['plan']['independent'])
        if basis == s['plan']:
            return dict(status='PASS',changed=False)
        previous = digest(s['plan'])
        change = dict(previous=previous,current=digest(basis),reason=a.reason)
        prior = s['plan']
        commands = dict(prior['commands'])
        for name in ('setup','dev','health'):
            commands[name] = basis['commands'][name]
        if dict(prior,commands=commands) != basis:
            approved = ev.approved_plan(a.approval,s['feature'],previous,basis['independent'],head(),require_current=True)
            need(approved == change['current'],'授权提交中的计划与拟冻结内容不同')
            change['reference'] = a.approval
        rt.event(s,'plan.refreeze',**change)
        s.setdefault('plan_changes',[]).append(change)
        s['plan'] = basis
        s.pop('verification',None)
        rt.save(s)
    elif name == 'verify':
        return ev.verify(s,a.harness_only)
    elif name == 'accept':
        path = ev.accept(s,a.review)
        return dict(status='PASS',receipt=path)
    elif name == 'doctor':
        return doctor(a,s)
    elif name == 'report':
        target = rt.state(a.run) if a.run else s or latest()
        need(target,'没有 Run 记录')
        return report(target)
    elif name == 'status':
        fs = documents(View())
        return dict(head=head(),worktree=git_status(),features={k:v['status'] for k,v in fs.items()},
                    run={k:s[k] for k in ('run','feature','status','session','pid')} if s else None)
    elif name == 'evidence':
        view = View()
        fs = documents(view)
        return dict(status='PASS',original_commit=ev.check_receipt(view,fs,a.feature,s),receipt=fs[a.feature]['result'])
    elif name == 'clean':
        return dict(status='PASS',removed=rt.clean(config(View())['runtime']['retention_days']))
    elif name in ('dev','check','test','build'):
        if s:
            rt.owner(s)
        if name == 'check':
            ev.audit(View(),s)
        cmd = config(View())['commands'][name]
        row = rt.execute(name,cmd,s)
        if name == 'check' and not cmd:
            return dict(status='PASS',documents='PASS',product='NOT_CONFIGURED')
        if name != 'dev' and s and row['status'] != 'PASS' and s.get('verification'):
            s.pop('verification')
            rt.save(s)
        return row
    return dict(status='PASS')


def main():
    a = parser().parse_args()
    os.chdir(ROOT)
    try:
        need(Path(git('rev-parse','--show-toplevel').decode().strip()).resolve() == ROOT,'请先在项目根目录初始化 Git')
        if a.command in ('start','finish','handoff','recover','verify','accept','refreeze','clean','check','test','build'):
            with rt.guard():
                result = dispatch(a)
        else:
            result = dispatch(a)
        if result is not None:
            print(json.dumps(result,ensure_ascii=False,indent=2))
        return rt.EXIT.get((result or {}).get('status'),0)
    except (ValueError,OSError,KeyError,IndexError,TypeError,SyntaxError,subprocess.SubprocessError) as e:
        print(json.dumps(dict(status='BLOCKED',reason=str(e)),ensure_ascii=False),file=sys.stderr)
        return rt.EXIT['BLOCKED']


if __name__ == '__main__':
    sys.exit(main())
