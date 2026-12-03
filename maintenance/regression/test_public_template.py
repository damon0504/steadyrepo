"""Exercise the public documentation and new-project entry points on main's projection."""
import json
import re
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import publish

PAGES = ("README.md", "README.zh-CN.md", "CONTRIBUTING.md")
UPSTREAM = "https://github.com/damon0504/steadyrepo"


class PublicTemplate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = publish.View("index")
        rules = json.loads(cls.source.text(publish.LIST))
        cls.files = publish.template_files(cls.source, rules)

    def test_reader_navigation(self):
        for page in PAGES:
            with self.subTest(page=page):
                self.assertIn(page, self.files)
                body = self.source.text(page)
                self.assertNotIn("{{", body)
                self.assertIn(UPSTREAM + "/generate", body)
                self.assertIn(UPSTREAM + "/issues", body)
                for target in re.findall(r"\]\(([^)]+)\)", body):
                    if target.startswith("#"):
                        heading = target[1:].replace("-", " ")
                        self.assertIn("\n## " + heading + "\n", body.lower())
                    elif target.startswith("https://"):
                        self.assertTrue(target == UPSTREAM or target.startswith(UPSTREAM + "/"), target)
                    else:
                        self.assertIn(target, self.files)
                if page != "CONTRIBUTING.md":
                    other = PAGES[1] if page == PAGES[0] else PAGES[0]
                    self.assertIn("](" + other + ")", body)
                    self.assertIn("](CONTRIBUTING.md)", body)

    def test_first_use_in_blank_repository(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for name, (mode, oid) in self.files.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(publish.git("cat-file", "blob", oid))
                if mode == "100755":
                    path.chmod(0o755)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            commands = ["setup", "status", "doctor", "verify --harness-only"]
            for page in PAGES[:2]:
                body = (root / page).read_text()
                self.assertEqual(re.findall(r"^python3 \.harness/harness\.py (.+)$", body, re.M), commands)
            def cli(*args, expected=0):
                p = subprocess.run([sys.executable, ".harness/harness.py", *args],
                                   cwd=root, capture_output=True, text=True)
                self.assertEqual(p.returncode, expected, p.stdout + p.stderr)
                return json.loads(p.stdout)
            self.assertEqual(cli("setup")["product"], "NOT_CONFIGURED")
            self.assertEqual(cli("status")["features"], {})
            self.assertEqual(cli("doctor")["status"], "PASS")
            self.assertEqual(cli("test", expected=3)["status"], "NOT_CONFIGURED")


if __name__ == "__main__":
    unittest.main()
