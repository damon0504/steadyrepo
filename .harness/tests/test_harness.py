"""Real CLI/Git acceptance in disposable blank projects, no dependency installation."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import unittest

ROOT = Path(__file__).resolve().parents[2]
CLI = [sys.executable,'.harness/harness.py']
GIT = ['git','-c','user.name=Harness Test','-c','user.email=test@example.invalid']
FEATURE = 'docs/feature-list.md'
CONFIG = '.harness/config.json'
RECORD = """
### F-001 | 读取问候语

- 状态：待开始
- 依赖：无
- 关联：docs/requirements/greeting.md

#### 功能描述

返回约定的问候语。代码示例保留原文。

```text
### F-999 | 围栏示例
- 状态：进行中
```

#### 完成条件

- [ ] 返回 hello

#### 验证结果

未验证
"""
TEST = """import unittest
from greeting import greet
class Greeting(unittest.TestCase):
    def test_greeting(self):
        self.assertEqual(greet(), 'hello')
"""


class Project(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)/'project'
        self.path.mkdir()
        for name in ('AGENTS.md','README.md','.gitignore'):
            shutil.copy2(ROOT/name,self.path/name)
        for name in ('.harness','.githooks','docs','tests/acceptance'):
            shutil.copytree(ROOT/name,self.path/name,ignore=shutil.ignore_patterns('runtime','__pycache__'))
        # A downstream project may already have features, decisions and product commands.
        for name,heading in ((FEATURE,'功能列表'),('docs/decision.md','决策列表'),('docs/progress.md','工作日志')):
            self.write(name,self.read(name).split('\n## '+heading+'\n')[0]+'\n## '+heading+'\n\n暂无记录。\n')
        self.write('docs/session-handoff.md','# 会话交接\n- 交接时间：2026-01-01 00:00\n- 关联功能：无\n')
        cfg = json.loads(self.read(CONFIG))
        cfg.update(commands=dict.fromkeys(('setup','dev','check','test','build','health')),
                   verify={'required':['test']},diagnostics={'required_env':[]},
                   runtime={'retention_days':30,'max_run_bytes':10485760})
        self.write(CONFIG,json.dumps(cfg))
        self.env = dict(os.environ,HARNESS_SESSION='builder',GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL=os.devnull)
        # The suite may itself be launched from a Git hook or another project.
        for name in ('GIT_DIR','GIT_INDEX_FILE','GIT_WORK_TREE','GIT_PREFIX'):
            self.env.pop(name,None)
        self.git('init','-q')
        self.cli('setup')
        self.git('add','.')
        self.git('commit','-qm','空白模板')

    def command(self,args,code=0,**kw):
        p = subprocess.run(args,cwd=self.path,env=self.env,text=True,capture_output=True,timeout=60,**kw)
        self.assertEqual(p.returncode,code,(args,p.stdout,p.stderr))
        return p.stdout + p.stderr

    def git(self,*args,code=0):
        return self.command([*GIT,*args],code)

    def cli(self,*args,code=0):
        return self.command([*CLI,*args],code)

    def read(self,name):
        return (self.path/name).read_text()

    def write(self,name,value):
        (self.path/name).parent.mkdir(parents=True,exist_ok=True)
        (self.path/name).write_text(value)

    def register(self):
        cfg = json.loads(self.read(CONFIG))
        cfg['commands']['test'] = [sys.executable,'-B','-m','unittest','discover','-s','tests','-v']
        self.write(CONFIG,json.dumps(cfg))
        self.write('docs/requirements/greeting.md','# 返回约定值\n```\nhello\n```\n')
        self.write(FEATURE,self.read(FEATURE)+RECORD)
        self.git('add','.')
        self.git('commit','-qm','登记需求')

    def start(self):
        self.register()
        self.rid = json.loads(self.cli('start','F-001','--independent'))['run']

    def implement(self,greeting='hello'):
        self.write('greeting.py',f'def greet():\n    return {greeting!r}\n')
        self.write('tests/test_greeting.py',TEST)
        self.git('add','.')

    def verify(self):
        output = self.cli('verify')
        return json.loads(output[output.index('{\n  "status"'):])

    def review(self,v,**changes):
        raw = {k:v[k] for k in ('run','plan_digest','fingerprint')}
        raw.update(evaluator='fixture-reviewer',independent=True,environment='临时测试仓库',
                   limitations='结构验证，评估输入为模拟',criteria=[dict(id='AC-1',status='PASS',
                   operation='调用 greet()',observation='返回 hello',evidence='test_greeting')])
        raw.update(changes)
        path = self.path.parent/'review.json'
        path.write_text(json.dumps(raw))
        return str(path)

    def test_blank_and_staged_gates(self):
        self.cli('setup')
        self.cli('test',code=3)
        self.assertIn('NOT_CONFIGURED',self.cli('doctor'))
        self.write('docs/requirements/greeting.md','# 示例')
        self.write(FEATURE,self.read(FEATURE)+RECORD.replace('待开始','坏状态'))
        self.git('add','.')
        self.write(FEATURE,self.read(FEATURE).replace('坏状态','待开始'))
        self.git('commit','-qm','无效候选',code=1)
        self.git('add',FEATURE)
        self.git('commit','-qm','合法候选')
        self.write('AGENTS.md',self.read('AGENTS.md')+'\n未经授权修改\n')
        self.git('add','AGENTS.md')
        self.git('commit','-qm','未经授权',code=1)

    def test_lock_dependencies_and_handoff(self):
        self.register()
        self.write('original.txt','用户改动')
        self.cli('start','F-001',code=5)
        self.assertEqual(self.read('original.txt'),'用户改动')
        self.git('add','original.txt')
        self.git('commit','-qm','保存已有工作')
        commands = [subprocess.Popen(CLI+['start','F-001'],cwd=self.path,env=self.env,
                    stdout=subprocess.PIPE,stderr=subprocess.PIPE) for _ in range(2)]
        for proc in commands:
            proc.communicate(timeout=15)
        self.assertEqual(sorted(p.returncode for p in commands),[0,5])
        self.env['HARNESS_SESSION']='other'
        self.cli('recover','--apply',code=5)
        self.cli('finish',code=5)
        self.env['HARNESS_SESSION']='builder'
        name='docs/session-handoff.md'
        self.write(name,self.read(name).replace('关联功能：无','关联功能：F-001'))
        self.cli('handoff')
        self.env['HARNESS_SESSION']='other'
        self.cli('recover','--apply')
        self.assertEqual(json.loads(self.cli('status'))['run']['session'],'other')

    def test_progress_history(self):
        path = 'docs/progress.md'
        title = '## 工作日志\n'
        def append(label):
            text = self.read(path)
            entry = f'\n### 2026-12-31 18:00 | {label}\n\n- 成果：{label}\n'
            self.write(path,text.replace(title,title+entry,1))
            self.git('add',path)
            self.git('commit','-qm',label)
        append('第一条成果')
        append('同分钟另一条')
        append('更正第一条')
        good = self.read(path)
        self.write(path,good.replace('- 成果：第一条成果','- 成果：覆盖旧成果'))
        self.git('add',path)
        self.write(path,good)
        self.git('commit','-qm','错误历史仍在暂存区',code=1)
        self.write(path,good.replace('### 2026-12-31 18:00 | 第一条成果\n\n- 成果：第一条成果',''))
        self.git('add',path)
        self.git('commit','-qm','删除旧成果',code=1)
        self.write(path,good.replace('- 当前重点：','- 当前重点：新进度 ',1))
        self.git('add',path)
        self.git('commit','-qm','覆盖当前快照')

    def test_all_criteria(self):
        self.register()
        original = self.read(FEATURE)
        first = '- [ ] 返回 hello'
        second = '- [ ] 返回字符串'
        for invalid in ('  '+first, first+'\n  '+second, first+'\n* 子条件'):
            self.write(FEATURE,original.replace(first,invalid))
            self.assertIn('完成条件格式', self.cli('check',code=5))
            self.git('add',FEATURE)
            self.git('commit','-qm','格式无效',code=1)
        example = '\n```markdown\n  - [ ] 示例\n```'
        self.write(FEATURE,original.replace(first,first+'\n'+second+example))
        self.git('add',FEATURE)
        self.git('commit','-qm','登记两项条件')
        self.rid = json.loads(self.cli('start','F-001','--independent'))['run']
        self.implement()
        v = self.verify()
        review = Path(self.review(v))
        self.cli('accept',str(review),code=5)
        self.cli('finish',code=5)
        self.assertFalse((self.path/f'tests/evidence/F-001/{self.rid}.json').exists())
        raw = json.loads(review.read_text())
        raw['criteria'].append(dict(raw['criteria'][0],id='AC-2',observation='hello 是字符串'))
        review.write_text(json.dumps(raw))
        self.cli('accept',str(review))
        self.assertIn(example,self.read(FEATURE))
        self.git('add','.')
        self.git('commit','-qm','交付两项条件')
        self.cli('finish')

    def test_failed_stale_and_persistent_delivery(self):
        self.start()
        self.implement('wrong')
        self.cli('verify',code=1)
        self.assertIn('AssertionError',self.cli('report'))
        self.implement()
        v = self.verify()
        self.cli('accept',self.review(v,independent=False),code=5)
        self.cli('accept',self.review(v,criteria=[]),code=5)
        self.write('greeting.py',self.read('greeting.py')+'\n')
        self.git('add','greeting.py')
        self.cli('accept',self.review(v),code=5)
        fresh=self.verify()
        self.cli('accept',self.review(v),code=5)
        art = f'tests/evidence/F-001/{self.rid}/observed.txt'
        self.cli('accept',self.review(fresh,artifacts=[art]),code=5)
        self.write(art,'hello')
        self.cli('accept',self.review(fresh,artifacts=[art],draft='private draft'))
        receipt=f'tests/evidence/F-001/{self.rid}.json'
        self.assertNotIn('private draft',self.read(receipt))
        self.git('add','.')
        self.write(art,'changed')
        self.cli('check',code=5)
        self.write(art,'hello')
        self.git('commit','-qm','交付')
        self.cli('finish')
        self.assertIsNone(json.loads(self.cli('status'))['run'])
        origin=self.git('rev-parse','HEAD').strip()
        self.write('next.txt','next')
        self.git('add','next.txt')
        self.git('commit','-qm','后续工作')
        clone = self.path.parent/'clone'
        self.git('clone','-q','.',str(clone))
        self.path=clone
        self.assertEqual(json.loads(self.cli('evidence','F-001'))['original_commit'],origin)

    def test_frozen_requirement_and_log_loss(self):
        self.start()
        self.implement()
        self.write('docs/requirements/greeting.md','# 返回约定值\n```\ngoodbye\n```\n')
        self.git('add','.')
        self.cli('verify',code=5)
        path=f'.harness/runtime/runs/{self.rid}/events.jsonl'
        with (self.path/path).open('ab') as f:
            f.write(b'{')
        self.cli('test',code=5)
        self.assertTrue(self.read(path).endswith('{'))
        self.assertIn('损坏',self.cli('report'))
        (self.path/path).unlink()
        self.cli('test',code=5)
        self.assertIn('日志缺失',self.cli('report'))

    def test_isolated_delivery(self):
        self.start()
        original,old = self.path,self.rid
        self.write('user-note.txt','用户草稿')
        self.write('README.md',self.read('README.md')+'\n已暂存内容')
        self.git('add','README.md')
        self.write('README.md', self.read('README.md')+'\n未暂存的追加')
        child = original.parent/'isolated'
        self.git('worktree','add','-q','--detach',str(child),'HEAD')
        self.path = child
        self.env['HARNESS_SESSION'] = 'isolated-builder'
        self.rid = json.loads(self.cli('start','F-001','--independent','--continues',old))['run']
        self.implement()
        self.cli('accept',self.review(self.verify()))
        self.git('add','.')
        self.git('commit','-qm','隔离交付')
        self.cli('finish')
        delivered = self.git('rev-parse','HEAD').strip()
        self.path = original
        args = ('recover','--apply','--confirm-run',old,'--delivered',delivered)
        self.cli(*args,code=5)
        self.env['HARNESS_SESSION']='builder'
        name='docs/session-handoff.md'
        self.write(name,self.read(name).replace('关联功能：无','关联功能：F-001'))
        self.cli('handoff')
        self.env['HARNESS_SESSION']='recipient'
        def snapshot():
            return (self.git('diff','--binary'),self.git('diff','--cached','--binary'),
                    self.read('user-note.txt'),self.git('rev-parse','HEAD'))
        before=snapshot()
        self.cli(*args[:-1],before[-1],code=5)
        for _ in range(2):
            result=json.loads(self.cli(*args))
            self.assertEqual((result['result'],result['successor']),('SUPERSEDED',self.rid))
            self.assertEqual(snapshot(),before)
        self.assertIsNone(json.loads(self.cli('status'))['run'])
        self.assertIn(delivered,self.cli('doctor'))

    def test_approved_plan_change(self):
        self.start()
        self.implement()
        initial = self.verify()
        self.write(FEATURE,self.read(FEATURE).replace('- [ ] 返回 hello','- [ ] 返回问候字符串 hello'))
        self.cli('refreeze','--reason','措辞调整',code=5)
        self.cli('refreeze','--reason','确认请求','--approval','待确认',code=5)
        before = json.loads(self.cli('report'))
        self.assertEqual(before['plan_digest'],initial['plan_digest'])
        self.assertEqual(before['candidate']['fingerprint'],initial['fingerprint'])
        path = 'docs/decision.md'
        body = ('\n### D-001 | 明确问候语\n\n- 时间：2026-01-01 10:00\n- 状态：生效\n'
                '- 替代：无\n- 用户确认：待确认\n- 变更功能：F-001\n- 授权出处：chat:fixture/message-1\n'
                '- 原计划摘要：'+initial['plan_digest']+'\n\n#### 背景\n\n明确类型。\n\n'
                '#### 决策\n\n问候语须为字符串。\n\n#### 依据\n\n夹具模拟用户决定。\n')
        self.write(path,self.read(path)+body)
        self.git('add','.')
        self.git('commit','-qm','未验证：记录提案')
        pending = self.git('rev-parse','HEAD').strip()
        self.cli('refreeze','--reason','确认请求','--approval',pending+':D-001',code=5)
        self.write(path,self.read(path).replace('用户确认：待确认','用户确认：已批准'))
        self.git('add',path)
        self.git('commit','-qm','未验证：夹具记录用户批准')
        ref = self.git('rev-parse','HEAD').strip()+':D-001'
        self.cli('refreeze','--reason','确认类型','--approval',ref)
        self.assertIsNone(json.loads(self.cli('report'))['candidate'])
        self.cli('accept',self.review(initial),code=5)
        self.cli('accept',self.review(self.verify()))
        receipt=json.loads(self.read(f'tests/evidence/F-001/{self.rid}.json'))
        change, = receipt['plan_changes']
        self.assertEqual((change['reference'],change['previous'],change['current']),
                         (ref,initial['plan_digest'],receipt['plan_digest']))
        self.git('add','.')
        self.git('commit','-qm','交付新计划')
        self.cli('finish')
        self.cli('evidence','F-001')

    def test_dev_interruption_and_simulated_hook(self):
        self.register()
        cfg=json.loads(self.read(CONFIG))
        cfg['commands']['dev']=[sys.executable,'-u','-c','import time; print("ready",flush=True); time.sleep(50)']
        self.write(CONFIG,json.dumps(cfg))
        self.git('add',CONFIG)
        self.git('commit','-qm','配置开发命令')
        self.cli('start','F-001')
        proc=subprocess.Popen(CLI+['dev'],cwd=self.path,env=self.env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        try:
            self.assertEqual(proc.stdout.readline(),b'ready\n')
            proc.terminate()
            streams = proc.communicate(timeout=5)
            self.assertEqual(proc.returncode,130,streams)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()
        for sid in ('other','builder'):
            self.command(CLI+['codex-event'],input=json.dumps(dict(hook_event_name='Stop',cwd=str(self.path),session_id=sid)))
        r=json.loads(self.cli('report'))
        self.assertEqual(sum(e['source']=='codex' for e in r['events']),1)
        self.assertTrue(any(e.get('status')=='INTERRUPTED' for e in r['events']))
        self.assertEqual(r['status'],'ACTIVE')

    def test_finish_with_damaged_journal(self):
        self.start()
        self.implement()
        self.cli('accept',self.review(self.verify()))
        self.git('add','.')
        self.git('commit','-qm','已验证交付')
        runtime = self.path/'.harness/runtime'
        run = runtime/'runs'/self.rid
        log = run/'events.jsonl'
        receipt = f'tests/evidence/F-001/{self.rid}.json'
        # Restore only the disposable runtime between independent crash scenarios.
        snapshot = self.path.parent/'saved-runtime'
        shutil.copytree(runtime,snapshot)
        for case in ('intact','missing','truncated','capacity'):
            with self.subTest(case=case):
                shutil.copytree(snapshot,runtime,dirs_exist_ok=True)
                if case == 'missing':
                    log.unlink()
                elif case == 'truncated':
                    with log.open('ab') as stream:
                        stream.write(b'{')
                elif case == 'capacity':
                    saved = json.loads((run/'run.json').read_text())
                    saved['limit'] = log.stat().st_size
                    (run/'run.json').write_text(json.dumps(saved))
                original = log.read_bytes() if log.exists() else None
                text = self.read(receipt)
                self.write(receipt,text+' ')
                self.cli('finish',code=5)
                self.assertTrue((runtime/'active-run.lock').exists())
                self.write(receipt,text)
                result = json.loads(self.cli('finish'))
                self.assertEqual(result['result'],'COMPLETED')
                self.assertEqual(bool(result['collection_gap']),case!='intact')
                self.assertFalse((runtime/'active-run.lock').exists())
                again = json.loads(self.cli('finish'))
                self.assertEqual(again,result)
                if case != 'intact':
                    self.assertTrue(json.loads(self.cli('report'))['gaps'])
                    self.assertEqual(log.read_bytes() if log.exists() else None,original)

    def test_platform_diagnostics(self):
        self.write('.codex/hooks.json',json.dumps({'hooks':dict.fromkeys(('SessionStart','PostToolUse','Stop'),[])}))
        self.assertIn('配置异常',self.cli('doctor',code=5))
        self.command(CLI+['codex-event'],code=5,input='{}')
        self.assertIn('last_callback_error',self.cli('doctor',code=5))
        self.cli('check')

    def test_error_projection(self):
        self.start()
        self.implement()
        marker = 'fixture'+' private customer message'
        contact = '+1-'+'202-555-0147'
        email = 'fixture'+'@example.invalid'
        credential = 'sk-' + 'SYNTHETICVALUE'
        values = [marker,contact,email,credential]
        self.write('greeting.py',"def greet():\n    raise ValueError("+repr(' '.join(values))+")\n")
        self.git('add','greeting.py')
        self.cli('verify',code=1)
        report = self.cli('report')
        self.assertIn('ValueError',report)
        self.assertIn('greeting.py:2',report)
        self.assertIn('已省略',report)
        self.assertTrue(all(value not in report for value in values))
        # The archived synthetic web location is unknown to Git.
        self.write('build_fixture.py',"print('TypeError: invalid total at app.js:27')\nraise SystemExit(7)\n")
        cfg = json.loads(self.read(CONFIG))
        cfg['commands']['build'] = [sys.executable,'build_fixture.py']
        self.write(CONFIG,json.dumps(cfg))
        self.cli('build',code=1)
        self.assertNotIn('app.js:27',self.cli('report'))
        # Exercise a real Node failure when the second runtime is installed.
        node = shutil.which('node')
        if node:
            self.write('app.js',"console.log('app.js:4000');\n"+'\n'*25+'throw new TypeError('+json.dumps(' '.join(values))+');\n')
            self.git('add','app.js')
            cfg['commands']['build'] = [node,'app.js']
            self.write(CONFIG,json.dumps(cfg))
            self.cli('build',code=1)
            self.assertIn('app.js:27',self.cli('report'))
            self.assertNotIn('app.js:4000',self.cli('report'))
        self.assertTrue(all(value not in self.cli('report') for value in values))
        for path in (self.path/'.harness/runtime').rglob('*'):
            if path.is_file():
                self.assertTrue(all(value.encode() not in path.read_bytes() for value in values),path.name)

    def test_preserve_existing_hooks_and_zero_tests(self):
        self.git('config','core.hooksPath','existing')
        self.cli('setup',code=5)
        self.assertEqual(self.git('config','core.hooksPath').strip(),'existing')
        self.cli('doctor',code=5)
        cfg=json.loads(self.read(CONFIG))
        cfg['commands']['test']=[sys.executable,'-m','unittest','discover','-s','tests']
        self.write(CONFIG,json.dumps(cfg))
        self.cli('test',code=4)
        self.write('tests/test_expected.py',"import unittest\nclass Pending(unittest.TestCase):\n    @unittest.expectedFailure\n    def test_pending(self): self.fail('unfinished')\n")
        self.cli('test',code=4)


if __name__ == '__main__':
    unittest.main()
