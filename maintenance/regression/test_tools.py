"""Check the release cost convention against a fixed, hand-counted tree."""
import importlib.util
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest


class Costs(unittest.TestCase):
    def test_committed_bytes_and_groups(self):
        path = Path(__file__).resolve().parents[1]/'health/measure.py'
        module = importlib.util.spec_from_file_location('measure',path)
        metrics = importlib.util.module_from_spec(module)
        module.loader.exec_module(metrics)
        with TemporaryDirectory() as temp:
            root = Path(temp)
            def git(*argv):
                subprocess.run(['git','-c','user.name=Fixture','-c','user.email=fixture@example.invalid',*argv],
                               cwd=root,check=True,capture_output=True)
            git('init','-q')
            snapshot = '## 当前状态\n一\n\n'
            files = {'AGENTS.md':'一\n二\n','docs/session-handoff.md':'交接','docs/product.md':'abc',
                     'docs/architecture.md':'技术','docs/progress.md':'# 状态\n'+snapshot+'## 工作日志\n旧\n',
                     '.harness/tools/c.py':'# note\n  # note\n\nx=1\n','tests/evidence/1.txt':'a',
                     'maintenance/regression/x.py':'# x','maintenance/health/x.txt':'健康',
                     'maintenance/spec/x.md':'规则','maintenance/release.md':'a','.codex/hooks.json':'{}',
                     '.harness/tests/t.py':'# test','.harness/config.json':'{}','src/.gitkeep':''}
            for name,body in files.items():
                dest=root/name
                dest.parent.mkdir(parents=True,exist_ok=True)
                dest.write_bytes(body.encode())
            git('add','.')
            git('commit','-qm','fixture')
            (root/'AGENTS.md').write_text('工作区已变动')
            git('add','AGENTS.md')
            result=metrics.measure(root,'HEAD')
            self.assertEqual((result['core_lines'],result['core_effective']),(4,1))
            self.assertEqual((result['agents_lines'],result['agents_bytes']),(2,8))
            self.assertEqual(result['cold_bytes'],8+6+len(snapshot.encode()))
            self.assertEqual(result['development_bytes'],9)
            self.assertEqual(result['tracked'],15)
            self.assertEqual({k:v['files'] for k,v in result['groups'].items()},
                             {'runtime':2,'test':1,'config':1,'docs-templates':5,'archive':1,
                              'maintenance/regression':1,'maintenance/spec':1,'maintenance/health':1,
                              'maintenance':1,'product-placeholder':1})


class ReleaseChecks(unittest.TestCase):
    def test_partial_results_and_false_success(self):
        from check_x import common_cases
        with TemporaryDirectory() as temp:
            root = Path(temp)
            drivers, raw = root/'original', root/'results'
            for directory in (drivers,raw):
                (directory/'common').mkdir(parents=True)
            original = [{'id':'node-pass','code':0},{'id':'node-fail','code':1}]
            (drivers/'common/X.json').write_text(json.dumps(original))
            rows = [dict(original[0],command=['node'],output='{"status":"PASS","tests":0}')]
            path = raw/'common/X.json'
            path.write_text(json.dumps(rows))
            checked, complete = common_cases(drivers,raw,root)
            self.assertFalse(complete)
            self.assertFalse(checked[0]['match'])
            rows[0]['output']='{"status":"PASS","tests":2}'
            rows.append(dict(original[1],command=['node'],output='{"status":"FAIL","exit_code":1}'))
            path.write_text(json.dumps(rows))
            checked,complete = common_cases(drivers,raw,root)
            self.assertTrue(complete and all(row['match'] for row in checked))


class TemplateRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = Path(__file__).resolve().parents[1] / 'publish.py'
        spec = importlib.util.spec_from_file_location('publish', script)
        cls.tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.tool)

    def test_projection_and_unclassified_paths(self):
        tool = self.tool
        source = tool.View('index')
        rules = json.loads(source.text(tool.LIST))
        # Use the actual staged manifest and the original immutable blank blobs.
        files = tool.template_files(source, rules)
        self.assertFalse(any(p.startswith(('tests/evidence/', 'maintenance/')) for p in files))
        source.files['tests/evidence/new-receipt.json'] = ('100644', 'unused')
        self.assertEqual(tool.template_files(source, rules), files)
        source.files['unexpected.txt'] = ('100644', 'unused')
        with self.assertRaisesRegex(ValueError, '清单与提交文件不符'):
            tool.template_files(source, rules)
        source.files = files
        tool.verify_blank(source)
        self.assertEqual(tool.View(tool.make_tree(files)).files, files)

    def test_license_scope_still_requires_business_tests(self):
        from evidence import only_core
        pair = {'maintenance/template-files.json', 'LICENSE'}
        self.assertTrue(only_core(pair))
        self.assertFalse(only_core({'LICENSE'}))
        self.assertFalse(only_core(pair | {'src/product.py'}))
        self.assertFalse(only_core({'maintenance/health/measure.py', 'LICENSE'}))

    def test_reject_existing_business_records(self):
        tool = self.tool
        with self.assertRaises(ValueError):
            tool.verify_blank(tool.View('HEAD'))


if __name__ == '__main__':
    unittest.main()
