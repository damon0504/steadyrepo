"""Candidate verification and immutable, portable delivery receipts."""
import ast
import json
from pathlib import Path
import re
import sys

from repository import (CONFIG, FEATURE, HANDOFF, PROGRESS, Problem, View, change_record, field,
                        config, digest, documents, fingerprint, git, head, need, plan, records, sections, DECISION)
from runtime import SENSITIVE_PATTERN, atomic, event, execute, folder, journal, now, owner, safe, save


MAINTENANCE_TOOLS = {'maintenance/health/measure.py','maintenance/regression/test_tools.py',
                     'maintenance/regression/check_x.py','maintenance/publish.py',
                     'maintenance/template-files.json'}


def quality(path):
    return (path in MAINTENANCE_TOOLS or path in ('AGENTS.md','docs/clean-state.md')
            or path.startswith(('.harness/','.githooks/','.codex/')) and path != CONFIG)


def changed(view, old):
    return {p for p in view.files.keys() | old.files.keys()
            if p not in view.files or p not in old.files or view.files[p][0] != old.files[p][0]
            or (view.files[p][1] != old.files[p][1] and view.read(p) != old.read(p))}


def only_core(paths):
    docs = {FEATURE,PROGRESS,HANDOFF}
    if MAINTENANCE_TOOLS.intersection(paths):
        docs.add('maintenance/spec/changes.md')
    if 'maintenance/template-files.json' in paths:
        docs.add('LICENSE')
    return any(quality(p) for p in paths) and all(quality(p) or p in docs
            or p.startswith(('tests/evidence/','docs/handoffs/')) for p in paths)


def candidate(view,s):
    fs = documents(view)
    key = s['feature']
    basis = plan(view,fs,key,s['plan']['independent'])
    need(basis == s['plan'], '冻结依据变化，须核对授权并重新冻结')
    return fingerprint(view,basis)


def approved_plan(ref, key, previous, independent, tip, *, require_current=False):
    """Check the user decision and the exact proposed plan at its immutable revision."""
    match = re.fullmatch(r'([0-9a-f]{40}|[0-9a-f]{64}):(D-\d{3,})',ref or '')
    need(match,'变更冻结依据须引用完整提交号:D-编号')
    revision, decision = match.groups()
    need(git('merge-base',revision,tip,optional=True).decode().strip() == revision,
         '授权提交不在当前历史中')
    source = View(revision)
    entries = records(source.text(DECISION),'D')
    need(decision in entries,'授权决策不存在')
    body = entries[decision][1]
    need(field(body,'状态') == '生效' and field(body,'用户确认') == '已批准'
         and field(body,'变更功能') == key and field(body,'原计划摘要') == previous,
         '决策未批准本功能相应的冻结变更')
    need(re.fullmatch(r'(?:chat|doc):[\w./#-]+',field(body,'授权出处')),'需要用户确认消息或文档的可追溯引用')
    if require_current:
        current = records(View(tip).text(DECISION),'D').get(decision)
        need(current == entries[decision],'授权决策已经变化或失效')
    return digest(plan(source,documents(source),key,independent))


def verify(s, harness_only=False):
    view = View()
    fs = audit(view)
    cfg = config(view)
    harness = [sys.executable,'-m','unittest','discover','-s','.harness/tests','-v']
    if harness_only:
        return execute('harness',harness,s)
    if s:
        owner(s)
        s.pop('verification',None)
        save(s)
        need(fs[s['feature']]['status'] == '进行中','验证需要进行中的功能')
        fp = candidate(view,s)
        need(candidate(View('index'),s) == fp, '请明确暂存待验证的候选内容')
        delta = changed(View('index'),View(s['base']))
        core = any(quality(p) for p in delta)
        need(not core or s['plan']['independent'] and s.get('authorization'), '核心变更需要独立任务、授权依据与独立验收')
    else:
        fp,core,delta = None,False,set()
    rows = [dict(name='documents',status='PASS',exit_code=0)]
    if core or not s:
        rows.append(execute('harness',harness,s))
    if MAINTENANCE_TOOLS.intersection(delta):
        rows.append(execute('maintenance',[sys.executable,'-B','maintenance/regression/test_tools.py','-v'],s))
    required = cfg['verify']['required']
    for name in ('check','test','build'):
        if name == 'test' and not cfg['commands'][name] and only_core(delta):
            rows.append(dict(name='test',status='SKIPPED',exit_code=None,scope_base=s['base'],
                             reason='本次只修改 Harness，产品测试未配置；单独核验 Harness 回归'))
        elif name in required or cfg['commands'][name]:
            rows.append(execute(name,cfg['commands'][name],s))
    status = next((r['status'] for r in rows if r['status'] != 'PASS' and 'scope_base' not in r),'PASS')
    if s:
        need(candidate(View(),s) == fp == candidate(View('index'),s), '验证期间候选发生变化')
        s['verification'] = dict(fingerprint=fp,checks=rows,status=status,time=now())
        save(s)
        event(s,'verify.finished',status=status,fingerprint=fp)
    return dict(status=status,checks=rows,run=s['run'] if s else None,fingerprint=fp,
                plan_digest=digest(s['plan']) if s else None,feature='待产品验收' if s else '未进行功能验收')


def reviewed(raw, key, rid, basis, view):
    out = {k:raw[k] for k in ('evaluator','independent','environment','limitations')}
    for k in ('evaluator','environment','limitations'):
        need(isinstance(out[k],str) and 0 < len(out[k].strip()) <= 2000, f'验收字段无效 {k}')
    need(type(out['independent']) is bool and (not basis['independent'] or out['independent']), '缺少独立验收')
    rows = []
    for i,c in enumerate(raw['criteria'],1):
        r = {k:c[k] for k in ('id','operation','observation','status','evidence')}
        need(r['id'] == f'AC-{i}' and r['status'] == 'PASS' and all(
            isinstance(v,str) and 0 < len(v.strip()) <= 2000 for v in r.values()), '逐项验收缺失或未通过')
        rows.append(r)
    need(len(rows) == len(basis['criteria']), '完成条件数量不符')
    out['criteria'] = rows
    artifacts = {}
    prefix = f'tests/evidence/{key}/{rid}/'
    for p in raw.get('artifacts',[]):
        need(p.startswith(prefix), '附件应位于本次 Run 的证据目录')
        data = view.plain(p)
        need(0 < len(data) <= 1048576 and not SENSITIVE_PATTERN.search(data.decode()), '附件为空、超限或包含敏感内容；请提供脱敏文本')
        artifacts[p] = digest(data)
    for r in rows:
        for p in re.findall(r'tests/evidence/[^\s`，。]+',r['evidence']):
            need(p in artifacts,'引用的验收附件未登记')
    need(not SENSITIVE_PATTERN.search(json.dumps(out,ensure_ascii=False)), '验收包含敏感字段内容')
    return out,artifacts


def accept(s,path):
    owner(s)
    v = s.get('verification',{})
    fp = candidate(View(),s)
    need(v.get('status') == 'PASS' and fp == v.get('fingerprint') == candidate(View('index'),s), '缺少当前候选通过的机器验证')
    need(not journal(s)[1], '运行证据存在缺口')
    key,rid = s['feature'],s['run']
    raw = json.loads(Path(path).read_text())
    need(raw.get('run') == rid and raw.get('fingerprint') == fp and raw.get('plan_digest') == digest(s['plan']),
         '评估未绑定本次 Run、计划及候选')
    review,attachments = reviewed(raw,key,rid,s['plan'],View())
    need(not review['independent'] or review['evaluator'] != s['builder'],'独立验收者与 Builder 相同')
    receipt = dict(schema=1,feature=key,run=rid,verified_at=v['time'],fingerprint=fp,
                   plan_digest=digest(s['plan']),independent=s['plan']['independent'],checks=v['checks'],
                   evaluation=review,artifacts=attachments)
    if s.get('plan_changes'):
        receipt['plan_changes'] = s['plan_changes']
    if s.get('continues'):
        receipt['predecessor'] = dict(run=s['continues'],base=s['base'])
    target = f'tests/evidence/{key}/{rid}.json'
    need(not git('ls-tree','HEAD','--',target),'历史证据不可改写')
    text = change_record(key,[(r'^- 状态：进行中$',lambda m:'- 状态：已完成')],receipt=target)
    atomic(target,receipt)
    s['receipt'] = digest(Path(target).read_bytes())
    save(s)
    event(s,'accept.saved',fingerprint=fp)
    atomic(FEATURE,text)
    return target


def history(path,tip='HEAD'):
    return git('log','-1','--format=%H','--diff-filter=A',tip,'--',path,optional=True).decode().strip() if head() else ''


def check_receipt(view,fs,key,s=None,*,tip='HEAD'):
    path = fs[key]['result'].strip()
    m = re.fullmatch('tests/evidence/'+key+r'/(R-[a-f0-9]{16})\.json',path)
    need(m, f'{key} 缺少验收证据引用')
    body = view.plain(path)
    receipt = json.loads(body)
    rid = m[1]
    need(receipt['schema'] == 1 and receipt['feature'] == key and receipt['run'] == rid, '验收证据身份错误')
    origin = history(path,tip)
    source = View(origin) if origin else view
    if origin:
        need(source.plain(path) == body,'历史证据被更改')
        original = documents(source)
        need(original[key]['result'] == path and original[key]['status'] == '已完成','历史版本未交付')
    else:
        need(s and s.get('receipt') == digest(body) and s['run'] == rid and s['feature'] == key, '新证据未经当前 Run 验收')
        original = fs
    basis = plan(source,original,key,receipt['independent'])
    changes = receipt.get('plan_changes',[])
    for i,change in enumerate(changes):
        if 'reference' in change:
            approved = approved_plan(change['reference'],key,change['previous'],receipt['independent'],origin or head())
            need(approved == change['current'],'收据与批准版本不符')
        need(not i or changes[i-1]['current'] == change['previous'],'计划修订链不完整')
    need(not changes or changes[-1]['current'] == digest(basis),'最后批准的计划与收据不符')
    need(digest(basis) == receipt['plan_digest'] and fingerprint(source,basis) == receipt['fingerprint'],'候选或验收依据与证据不符')
    need(original[key]['criteria_text'] == fs[key]['criteria_text'] and original[key]['scope'] == fs[key]['scope'],
         '已完成功能范围变化，请建立关联变更任务')
    checks = receipt['checks']
    passed = {c['name'] for c in checks if c['status'] == 'PASS' and c['exit_code'] == 0}
    applicable = set(basis['required'])
    exempt = [c for c in checks if 'scope_base' in c]
    if exempt:
        row = exempt[0]
        base = row['scope_base']
        need(len(exempt) == 1 and row['name'] == 'test' and row['status'] == 'SKIPPED'
             and basis['independent'] and not basis['commands']['test'] and 'harness' in passed
             and re.fullmatch(r'[a-f0-9]{40,64}',base) and only_core(changed(source,View(base))),
             '项目测试不适用的范围或 Harness 回归证据不符')
        if MAINTENANCE_TOOLS.intersection(changed(source,View(base))):
            need('maintenance' in passed and any(c['name']=='maintenance' and c.get('tests',0)>0 for c in checks),
                 '维护工具缺少真实通过的专项回归')
        if origin:
            need(git('merge-base',base,origin).decode().strip() == base,'无效的维护起点')
        applicable.discard('test')
    need({'documents',*applicable} <= passed and len(passed)+len(exempt) == len(checks), '机器检查记录不完整')
    review,attachments = reviewed(dict(receipt['evaluation'],artifacts=list(receipt['artifacts'])),key,rid,basis,source)
    need(review == receipt['evaluation'] and attachments == receipt['artifacts'], '原始验收附件或评估不一致')
    for p,h in attachments.items():
        need(digest(view.plain(p)) == h,'验收附件被更改')
    return origin


def audit(view,s=None):
    from runtime import current
    fs = documents(view)
    s = s if s is not None else current()
    for key,f in fs.items():
        if f['status'] == '已完成':
            check_receipt(view,fs,key,s)
    return fs


def precommit(s):
    view = View('index')
    fs = audit(view,s)
    active = [k for k,f in fs.items() if f['status'] == '进行中']
    need(not active or s and active == [s['feature']], '暂存的进行中任务与运行锁不一致')
    if s:
        need(s['feature'] in fs and fs[s['feature']]['status'] in ('进行中','已完成','已取消','已阻塞'),
             '暂存的任务状态与运行锁不一致')
    if head():
        old = View(head())
        for path,kind in ((FEATURE,'F'),(DECISION,'D')):
            if path in old.files:
                need(records(old.text(path),kind).keys() <= records(view.text(path),kind).keys(), '历史记录不得删除')
        paths = changed(view,old)
        if PROGRESS in paths and PROGRESS in old.files:
            def entries(snapshot):
                log = sections(snapshot.text(PROGRESS),2)['工作日志']
                return list(sections(log,3).items())
            previous = entries(old)
            need(not previous or entries(view)[-len(previous):] == previous,
                 '工作日志须保留既有成果及顺序；请在开头追加新记录或更正')
        if FEATURE in old.files:
            for k,f in documents(old).items():
                if f['status'] in ('已完成','已取消'):
                    need(fs[k]['status'] == f['status'] and fs[k]['result'] == f['result'],'已结束记录不得回退或换证')
        if any(quality(p) for p in paths):
            need(s and s['plan']['independent'] and s.get('authorization'),
                 '既有核心机制变更需要有授权的独立 Run')
        if s:
            key = s['feature']
            if fs[key]['status'] == '已完成':
                need(candidate(view,s) == s['verification']['fingerprint'],'暂存候选失效')
            if any(quality(p) for p in paths):
                need(s['plan']['independent'] and s.get('authorization'),'质量机制变更需要授权及独立任务')
    else:
        paths = view.files
    for path in paths:
        if path not in view.files:
            continue
        name = Path(path).name.lower()
        need(name not in ('.env','id_rsa','id_ed25519') and not (name.startswith('.env.') and name != '.env.example')
             and not name.endswith(('.p12','.key','.pem')) and not path.startswith('.harness/runtime/'),'暂存了敏感文件或运行记录')
        data = view.read(path)
        if b'\0' not in data:
            need(not SENSITIVE_PATTERN.search(data.decode(errors='replace')), '暂存内容可能包含敏感信息 '+path)
        if path.endswith('.py'):
            ast.parse(data,filename=path)
