"""Run the original common and X-only release probes against a named candidate."""
import argparse
from collections import Counter
import hashlib
import json
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile

BASE = 'a9ddd0249768902dcd46c20b64604caf45a36ef2'
FIXES = 'a58d35572721cdd9c8e0e98a8d3bc130df52f711'
ARCHIVE_SHA256 = '57e8627433bcff2a4d4f447f6bdf6168b48a5aac5df9ef175c47448bbfbbb6d8'
PAIRED = {'paired':'paired/X-assertions.jsonl','extended':'paired/extended/X-assertions.jsonl',
          'quality':'paired/quality/X-assertions.jsonl'}
BLANK = {'docs/feature-list.md','docs/progress.md','docs/session-handoff.md'}
ORIGINAL_RESULTS = {'reverse':'results','extra':'extra-results','docchecks':'doc-results',
                    'retention':'retention-results','core_only':'core-result'}


def git(repo,*argv):
    return subprocess.check_output(['git','-C',str(repo),*argv])


def save(path, obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')


def make_seed(repo, sha, seed):
    """Use the published blank config and reset the three historical state sections."""
    seed.mkdir()
    manifest = {}
    for row in git(repo,'ls-tree','-rz',sha).split(b'\0'):
        if not row: continue
        data,raw = row.split(b'\t',1)
        mode,_,oid = data.decode().split()
        name = raw.decode()
        if name.startswith(('maintenance/','tests/evidence/')):continue
        if name == '.harness/config.json' and git(repo,'ls-tree',sha,'maintenance/template-files.json'):
            rules = json.loads(git(repo,'show',sha+':maintenance/template-files.json'))
            oid = rules['blank'][name]
        content = git(repo,'cat-file','blob',oid)
        if name in BLANK:
            headings = {'docs/feature-list.md':['功能列表'],'docs/progress.md':['当前状态','工作日志'],
                        'docs/session-handoff.md':['当前任务','执行断点','未完成事项','关键上下文','下一步']}
            original = git(repo,'show',BASE+':'+name).decode()
            template = content.decode()
            for heading in headings[name]:
                section = re.compile(r'^## '+heading+r'[^\n]*\n.*?(?=^## |\Z)', re.M|re.S)
                blank = section.search(original)
                if not blank or len(section.findall(template))!=1:
                    raise ValueError(f'模板区段未识别 {name} {heading}')
                template = section.sub(lambda _:blank.group(),template)
            content = template.encode()
        target = seed/name
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(content)
        target.chmod(0o755 if mode=='100755' else 0o644)
        manifest[name] = hashlib.sha256(content).hexdigest()
    git(seed,'init','-q')
    subprocess.run([sys.executable,'-B','.harness/harness.py','setup'],cwd=seed,check=True,capture_output=True)
    git(seed,'add','.')
    env = dict(os.environ,GIT_AUTHOR_NAME='Fixture',GIT_COMMITTER_NAME='Fixture',
               GIT_AUTHOR_EMAIL='fixture@example.invalid',GIT_COMMITTER_EMAIL='fixture@example.invalid',
               GIT_AUTHOR_DATE='2026-12-02T00:00:00Z',GIT_COMMITTER_DATE='2026-12-02T00:00:00Z')
    subprocess.run(['git','commit','-qm','建立固定候选空白业务夹具'],cwd=seed,env=env,check=True,capture_output=True)
    return git(seed,'rev-parse','HEAD').decode().strip(),manifest


def once(text, old, new):
    if text.count(old)!=1: raise ValueError('原探针版本与适配上下文不一致')
    return text.replace(old,new)


def adapt(zip_path, drivers, pin):
    if hashlib.sha256(zip_path.read_bytes()).hexdigest() != ARCHIVE_SHA256:
        raise ValueError('需要指定的原始发布证据包')
    with zipfile.ZipFile(zip_path) as z:
        hashes = {path.lstrip('*'):sha for sha,path in
                  (row.split(maxsplit=1) for row in z.read('comparison-evidence/MANIFEST.sha256').decode().splitlines())}
        for name in ['common/run.py','common/freeze.py','common/X.json','common/replay_delivery.py','common/business.py',
                     'recovery-X/delivered.bundle','recovery-X/replay.sh','recovery-X/injected.patch','recovery-X/repair.patch',
                     'paired/drive.py','paired/more.py','paired/quality.py','common/quality_review.py',*PAIRED.values(),
                     *['X/'+n+'.py' for n in (*ORIGINAL_RESULTS,'privacy')],
                     *['X/'+n+'.json' for n in ORIGINAL_RESULTS.values()]]:
            full='comparison-evidence/'+name
            data=z.read(full)
            if hashlib.sha256(data).hexdigest()!=hashes[full]:raise ValueError('源探针校验失败 '+name)
            path=drivers/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    p=drivers/'X/reverse.py';src=p.read_text()
    src=once(src,"SHA = '"+BASE+"'","SHA = '"+pin+"'")
    src=src.replace("'git','-c','core.hooksPath=/dev/null','clone'","'git','clone'")
    src=src.replace("git(p,'-c','core.hooksPath=/dev/null','checkout'","git(p,'checkout'")
    # Keep the next case independent when the fixed hook rejects the previous deletion.
    boundary = "    old=read(p,F);put(p,F,old+FEATURE.replace('F-101','F-102').replace('依赖：无','依赖：F-101'))\n    req(commit(p,[F],'登记有依赖的任务'))"
    src = once(src,boundary,"    req(git(p,'restore','--source=HEAD','--staged','--worktree',P))\n"+boundary)
    src=once(src,"event['exit_code']==7 and 'app.js:27' in str(event)","event['exit_code']==7 and 'TypeError' in event['summary'] and 'app.js:27' not in str(event)")
    anchor="    upd_cfg(p,'dev',['python3','-u','-c',"
    addition="""    # A-001: real tracked line and real process failure.
    put(p,'app.js',"process.on('uncaughtException', e => { console.error(e.stack); process.exitCode = 7 });\\n"+'\\n'*25+"throw new TypeError('fixture failure');\\n")
    req(git(p,'add','app.js'))
    upd_cfg(p,'build',['node','app.js'])
    result=cli(p,'build')
    recorded=[e for e in req(cli(p,'report'))['events'] if e['event']=='build.finished'][-1]
    check('T08.web-tracked','已登记 Node 源码实际退出 7，报告保留类型及第 27 行',
          result[0]==1 and recorded['exit_code']==7 and all(t in recorded['summary'] for t in ['TypeError','app.js:27']),
          rc=result[0],event=recorded)
"""
    src=once(src,anchor,addition+anchor);p.write_text(src)
    p=drivers/'common/run.py'
    p.write_text(once(p.read_text(),'from freeze import PINS, REPOS','from freeze import REPOS\nPINS = '+repr({'X':pin})))


def historical(repo,sha,tmp,drivers):
    clone=tmp/'history'
    subprocess.run(['git','clone','--quiet','--no-local',str(repo),str(clone)],check=True)
    git(clone,'checkout','-q','--detach',sha)
    def receipts(directory):
        rows=[]
        for path in sorted((directory/'tests/evidence').glob('F-*/*.json')):
            fid=path.parent.name;cmd=[sys.executable,'-B','.harness/harness.py','evidence',fid]
            result=subprocess.run(cmd,cwd=directory,capture_output=True,text=True)
            obj=json.loads(result.stdout or result.stderr)
            expected = git(directory,'log','-1','--format=%H','--diff-filter=A','HEAD','--',str(path.relative_to(directory))).decode().strip()
            rows.append(dict(id=fid,method='harness evidence',rc=result.returncode,
                             original_commit=obj.get('original_commit'),receipt=obj.get('receipt'),match=result.returncode==0 and obj.get('original_commit')==expected and obj.get('receipt')==str(path.relative_to(directory))))
        return rows
    snapshots={'candidate':receipts(clone)}
    bundle=clone/'tests/evidence/release/journeys.bundle'
    refs = {n:(bundle,'refs/heads/'+n) for n in ['reading','expenses','quality','release']}
    external=drivers/'recovery-X/delivered.bundle'
    git(clone,'bundle','verify',str(external))
    revision,ref=git(clone,'bundle','list-heads',str(external)).decode().strip().split()
    if revision!='291ec91252bc041461c5b7ec24fd5e24b31efa2c':
        raise ValueError('归档业务版本不符')
    refs['comparison-recovery']=(external,ref)
    for branch,(bundle,ref) in refs.items():
        history=tmp/branch
        subprocess.run(['git','clone','--quiet','--no-local',str(clone),str(history)],check=True)
        git(history,'fetch','-q',str(bundle),ref);git(history,'checkout','-q','--detach','FETCH_HEAD')
        for name in ['harness.py','tools/evidence.py','tools/repository.py','tools/runtime.py']:
            (history/'.harness'/name).write_bytes((clone/'.harness'/name).read_bytes())
        snapshots[branch]=receipts(history)
    return snapshots


def common_cases(drivers, raw, seed):
    expected = {r['id']:r['code'] for r in json.loads((drivers/'common/X.json').read_text())}
    cases = []
    for row in json.loads((raw/'common/X.json').read_text()):
        key, output = row['id'], row['output']
        matched = row['code'] == expected[key]
        try:
            obj = json.loads(output[output.rfind('\n{')+1:])
        except ValueError:
            obj = {}
        observation = {k:obj[k] for k in ('name','status','tests','exit_code','codex_config') if k in obj}
        if key == 'candidate-suite':
            matched = matched and obj.get('status') == 'PASS' and obj.get('tests',0)>0
        if key == 'node-pass':
            matched = matched and obj.get('status') == 'PASS' and obj.get('tests') == 2
        if key == 'node-fail':
            matched = matched and obj.get('status') == 'FAIL' and obj.get('exit_code') == 1
        if key == 'existing-hooks-preserved':
            matched = matched and output.strip() == 'audit-existing'
        if key == 'blank-verify':
            observation['checks'] = [{k:r[k] for k in ('name','status','tests','exit_code') if k in r} for r in obj['checks']]
            matched = matched and obj.get('status') == 'NOT_CONFIGURED'
        cases.append(dict(id=key, command=[v.replace(str(seed),'<fixture>') for v in row['command']],
                          expected=expected[key], rc=row['code'], match=matched, observed=observation))
    return cases, Counter(x['id'] for x in cases)==Counter(expected.keys())


def run_suite(name,drivers,seed,raw,out,sha,pin):
    if name=='common':
        cmd=[str(drivers/'common/run.py'),'X','--source',str(seed),'--out',str(raw/'common')]
    else:
        cmd=[str(drivers/'X'/(name+'.py')),str(seed)]
        cmd+=(['--output'] if name=='reverse' else [])+[str(raw/(name+'.json'))]
    process=subprocess.run([sys.executable,'-B',*cmd],capture_output=True,text=True)
    if process.returncode:
        raise RuntimeError((name,process.returncode,process.stderr[-300:]))
    if name=='common':
        cases,same_ids=common_cases(drivers,raw,seed)
        extra=dict(client_query=json.loads((raw/'common/rpc-X.json').read_text()))
    else:
        data=json.loads((raw/(name+'.json')).read_text()); extra={}
        if name=='privacy':
            cases=[dict(id=data['id'],expected=data['expected'],match=data['match'] and data['verify_rc']==1 and not data['returned_in_report'],runtime_contains_contact=data['contains_test_contact'],report_contains_contact=data['returned_in_report'])]
            same_ids=True
        else:
            cases=[]
            for row in data['cases']:
                facts=row.get('facts',{})
                kept={k:v for k,v in facts.items() if k in ('rc','exit','accept','refreeze_rc','finish_rc','recover_rc','lock_after','previous_entry_still_present') and isinstance(v,(int,bool,list,type(None)))}
                if row['id'].startswith('T08.web'):
                    ev=facts.get('event',{});kept.update(actual_exit=ev.get('exit_code'),positions=ev.get('summary',[]))
                cases.append(dict(id=row['id'],expected=row.get('expected'),match=row['match'],observed=kept))
            expected=Counter(x['id'] for x in json.loads((drivers/'X'/(ORIGINAL_RESULTS[name]+'.json')).read_text())['cases'])
            if name=='reverse':expected['T08.web-tracked']+=1
            same_ids=expected==Counter(x['id'] for x in cases)
        # Record command boundaries/exit codes. Omit script bodies, credentials and raw output.
        commands=[]
        for row in data['commands']:
            argv=row['cmd'];label=Path(argv[0]).name
            if any(v.endswith('.harness/harness.py') for v in argv):
                i=next(i for i,v in enumerate(argv) if v.endswith('.harness/harness.py'))
                label='harness '+argv[i+1]
            elif label=='git':label+=' '+next((v for v in argv[1:] if not v.startswith('-')),'operation')
            commands.append([label,row['rc']])
        extra['commands']=commands
    record=dict(candidate=sha,fixture=pin,suite=name,same_ids=same_ids,rows=cases,**extra)
    save(out/(name+'.json'),record)
    passed=sum(r.get('match') is True for r in cases)
    print(f'{name}: {passed}/{len(cases)} fixed ID coverage={same_ids}',flush=True)
    return passed==len(cases) and same_ids


def paired_suite(name,drivers,seed,out,sha,pin):
    sys.path.insert(0,str(drivers/'paired'))
    import drive
    import more
    import quality
    drive.PINS['X']=pin
    scratch=out/(name+'-scratch')
    logs=out/(name+'-logs')
    scratch.mkdir()
    logs.mkdir()
    cls={'paired':drive.Audit,'extended':more.Extended,'quality':quality.Quality}[name]
    audit=cls('X',seed,scratch,logs)
    if name=='quality':
        print('独立评估者须按实际 request.json 复核，并在此目录写入 assessment.json：',scratch,flush=True)
    audit.go()
    rows=[json.loads(line) for line in audit.rows.read_text().splitlines()]
    original=[json.loads(line) for line in (drivers/PAIRED[name]).read_text().splitlines()]
    same_ids=Counter(row['id'] for row in rows)==Counter(row['id'] for row in original)
    failed=[row['id'] for row in rows if row['result']!='PASS']
    save(out/(name+'.json'),dict(candidate=sha,fixture=pin,rows=rows,same_ids=same_ids,failed=failed))
    print(name,len(rows),'failed',failed,flush=True)
    return same_ids and not failed


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,required=True);ap.add_argument('--commit',required=True)
    ap.add_argument('--evidence-zip',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    suites=['history','archive','extra','docchecks','retention','privacy','common','reverse','core_only',*PAIRED]
    ap.add_argument('--suites',nargs='+',choices=suites,default=suites)
    a=ap.parse_args(); repo=a.repo.resolve();sha=git(repo,'rev-parse','--verify','--end-of-options',a.commit+'^{commit}').decode().strip()
    if git(repo,'merge-base',FIXES,sha).decode().strip()!=FIXES:
        raise ValueError('发布回归适用于六项修复已交付的候选')
    out=a.out.resolve()
    if out.is_relative_to(repo) or out.exists() and any(out.iterdir()):
        raise ValueError('请选择源仓以外的空结果目录')
    out.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(prefix='release-x-') as tmp:
        tmp=Path(tmp);drivers=tmp/'drivers';raw=tmp/'raw';raw.mkdir();seed=tmp/'seed'
        pin,manifest=make_seed(repo,sha,seed);adapt(a.evidence_zip,drivers,pin)
        save(out/'fixture.json',dict(candidate=sha,candidate_tree=git(repo,'rev-parse',sha+'^{tree}').decode().strip(),seed=pin,blank_state_source=BASE,blank_state=sorted(BLANK),template_sha256=manifest))
        result=True
        for suite in a.suites:
            if suite=='history':
                rows=historical(repo,sha,tmp,drivers);save(out/'history.json',dict(candidate=sha,targets=rows))
                ok=all(val and all(r['match'] for r in val) for val in rows.values())
                print('history:',[(k,len(v)) for k,v in rows.items()],ok,flush=True)
            elif suite=='archive':
                cmd=[sys.executable,'-B',str(drivers/'common/replay_delivery.py'),'X','--source',str(repo)]
                replay=subprocess.run(cmd,capture_output=True,text=True,check=True)
                observations=json.loads(replay.stdout)
                ok=observations['archive_lookup'] and observations['clean'] and observations['external_business_calls']==12
                save(out/'archive.json',dict(release_candidate=sha,historical_only=True,observed=observations,rc=replay.returncode,match=ok))
                print('archive: exact historical product replay',ok,flush=True)
            elif suite in PAIRED:ok=paired_suite(suite,drivers,seed,out,sha,pin)
            else:ok=run_suite(suite,drivers,seed,raw,out,sha,pin)
            result=ok and result
    return 0 if result else 1

if __name__=='__main__':
    raise SystemExit(main())
