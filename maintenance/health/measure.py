"""Measure tracked bytes at a commit. The index and working files are never inputs."""
import argparse
from collections import defaultdict
import json
import platform
import re
import subprocess
from pathlib import Path


def group(path):
    if path.startswith("tests/evidence/"):
        return "archive"
    if path.startswith(("maintenance/regression/", "maintenance/health/", "maintenance/spec/")):
        return "/".join(path.split("/")[:2])
    if path.startswith("maintenance/"):
        return "maintenance"
    if path.startswith((".harness/tests/", "tests/audit/")):
        return "test"
    if path.startswith((".githooks/", ".codex/")) or path.startswith(".harness/") and path.endswith(".py"):
        return "runtime"
    if path.startswith(".harness/schemas/") or path in (".gitignore", ".harness/config.json"):
        return "config"
    if path.startswith("src/"):
        return "product-placeholder"
    return "docs-templates"


def measure(repo, commit):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])

    sha = git("rev-parse", "--verify", "--end-of-options", commit + "^{commit}").decode().strip()
    sizes = defaultdict(lambda: {"files": 0, "bytes": 0})
    core_lines = core_effective = 0
    cold = {}
    for entry in git("ls-tree", "-rz", sha).split(b"\0"):
        if not entry:
            continue
        meta, raw = entry.split(b"\t", 1)
        path = raw.decode()
        _, kind, oid = meta.split()
        if kind != b"blob":
            raise ValueError(f"unsupported entry: {path}")
        data = git("cat-file", "blob", oid.decode())
        category = group(path)
        sizes[category]["files"] += 1
        sizes[category]["bytes"] += len(data)
        if category == "runtime" and path.endswith(".py"):
            lines = data.splitlines()
            core_lines += len(lines)
            core_effective += sum(bool(line.strip()) and not line.lstrip().startswith(b"#") for line in lines)
        if path in ("AGENTS.md", "docs/session-handoff.md", "docs/product.md", "docs/architecture.md"):
            cold[path] = len(data)
        if path == "AGENTS.md":
            agents_lines = len(data.splitlines())
        if path == "docs/progress.md":
            section = re.search(r"^## 当前状态[^\n]*\n.*?(?=^## |\Z)", data.decode(), re.M | re.S)
            if section is None:
                raise ValueError("docs/progress.md 缺少当前状态")
            cold[path] = len(section.group().encode())
    return dict(method="v1", sha=sha, tree=git("rev-parse", sha+"^{tree}").decode().strip(),
                tracked=sum(item["files"] for item in sizes.values()), groups=dict(sizes),
                core_lines=core_lines, core_effective=core_effective, agents_lines=agents_lines,
                agents_bytes=cold["AGENTS.md"], cold_bytes=sum(cold[k] for k in
                ("AGENTS.md", "docs/progress.md", "docs/session-handoff.md")),
                development_bytes=cold["docs/product.md"] + cold["docs/architecture.md"],
                environment=dict(system=platform.system(), architecture=platform.machine(),
                                 python=platform.python_version(), git=git("--version").decode().strip()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("commit")
    args = parser.parse_args()
    print(json.dumps(measure(args.repo, args.commit), ensure_ascii=False, indent=2))
