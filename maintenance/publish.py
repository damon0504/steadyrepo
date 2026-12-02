"""Prepare a template commit from a reviewed main delivery, or check that exact candidate.

Run from the root of the maintenance checkout. This command never advances a branch.
prepare SOURCE --previous none|SHA
check   SOURCE --previous none|SHA --candidate SHA
Read previous from the last published record (none on the first release).
Prepare writes Git objects only. Give the candidate a temporary local ref for the evaluator.
After independent clean-clone acceptance run check with the same source, candidate and previous.
Record that result on main. Promote the exact tested commit using git update-ref with the old
object ID (all zeros on first creation); push only a fast-forward from the published tip.
A template-only clone has no need for this tool. Blank entries name stable Git blob IDs;
new blank formats must be reviewed on main. Contributions target main.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.harness/tools'))
from evidence import check_receipt
from repository import (CONFIG, DECISION, FEATURE, HANDOFF, PROGRESS, View, config, documents,
                        field, git, local, need, records, sections)

LIST = 'maintenance/template-files.json'
SHA = r'[0-9a-f]{40}'
STATE = {CONFIG, DECISION, FEATURE, HANDOFF, PROGRESS, 'docs/product.md', 'docs/architecture.md',
         'src/.gitkeep'}


def template_files(source, rules):
    shared = rules['shared']
    blank = rules['blank']
    maintenance = rules['maintenance']
    paths = [*shared, *blank, *maintenance]
    need(len(paths) == len(set(paths)), '发布清单有重复路径')
    need(set(blank) >= STATE, '业务初始文件缺少空白样本')
    for p in paths:
        local(p)
        need(not p.startswith(('tests/evidence/', '.harness/runtime/')), '发布清单包含运行或维护证据')
    need(all(p.startswith('maintenance/') for p in maintenance)
         and not any(p.startswith('maintenance/') for p in [*shared, *blank]), '维护文件归类错误')
    known = {p for p in source.files if not p.startswith('tests/evidence/')}
    need(known == set(paths), '清单与提交文件不符：' + ', '.join(sorted(known ^ set(paths))))
    files = {p: source.files[p] for p in shared}
    for p, oid in blank.items():
        need(re.fullmatch(SHA, oid) and git('cat-file', '-t', oid).strip() == b'blob', '空白样本无效 '+p)
        files[p] = ('100644', oid)
    need(all(mode in ('100644', '100755') for mode, _ in files.values()), '模板只接受普通文件')
    return files


def verify_blank(view):
    need(not documents(view) and not records(view.text(DECISION), 'D'), '模板包含任务或决策')
    progress = sections(view.text(PROGRESS), 2)
    need(progress['工作日志'].strip() == '暂无记录。' and
         field(progress['当前状态'], '当前阶段') == '空白模板', '模板已有进度记录')
    need(field(view.text(HANDOFF), '关联功能') == field(view.text(HANDOFF), '关联 Run') == '无',
         '模板存在交接任务')
    cfg = config(view)
    need(all(v is None for v in cfg['commands'].values()) and cfg['verify']['required'] == ['test'],
         '模板缺少空白业务配置或测试要求')
    need(not view.plain('src/.gitkeep'), '产品占位文件非空')


def projection(sha):
    need(re.fullmatch(SHA, sha), '来源必须是完整提交号')
    need(git('merge-base', sha, 'refs/heads/main').decode().strip() == sha, '来源不在 main 历史中')
    source = View(sha)
    features = documents(source)
    for key, feature in features.items():
        if feature['status'] != '已完成':
            continue
        receipt = feature['result']
        if git('log', '-1', '--diff-filter=A', '--format=%H', sha, '--', receipt).decode().strip() == sha:
            need(check_receipt(source, features, key, tip=sha) == sha, '来源收据未通过')
            record = json.loads(source.text(receipt))
            need(record['independent'] and record['evaluation']['independent'], '来源缺少独立验收')
            break
    else:
        raise ValueError('来源没有在该提交签发的维护收据')
    source.files = template_files(source, json.loads(source.text(LIST)))
    verify_blank(source)
    return source.files


def make_tree(files):
    with TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / 'index'))
        entries = b''.join(f'{mode} {oid}\t{p}\0'.encode() for p, (mode, oid) in sorted(files.items()))
        subprocess.run(['git', 'update-index', '-z', '--index-info'], input=entries, env=env, check=True)
        return subprocess.check_output(['git', 'write-tree'], env=env, text=True).strip()


def release(args):
    previous = args.previous
    actual = git('rev-parse', '--verify', 'refs/heads/template', optional=True).decode().strip() or 'none'
    need(previous == actual, 'template 已变化，请重新核对上次发布版本')
    files = projection(args.source)
    tree = make_tree(files)
    parents = []
    if previous != 'none':
        need(re.fullmatch(SHA, previous), '需要上次模板完整提交号')
        message = git('show', '-s', '--format=%B', previous).decode().strip()
        match = re.fullmatch('Publish template from ('+SHA+')', message)
        need(match, '上次模板缺少固定来源')
        old = match[1]
        need(git('merge-base', old, args.source).decode().strip() == old, '来源早于上次发布或已分叉')
        need(projection(old) == View(previous).files, '上次模板与其来源不符')
        parents = [previous]
    unchanged = bool(parents and files == View(previous).files)
    if args.action == 'check':
        candidate = args.candidate
        need(candidate and re.fullmatch(SHA, candidate), '需要候选的完整提交号')
        if unchanged:
            need(candidate == previous, '模板无变化，不应生成新提交')
        else:
            actual_parents = git('show', '-s', '--format=%P', candidate).decode().split()
            need(actual_parents == parents and View(candidate).files == files, '候选父版本或文件树不符')
            need(git('show', '-s', '--format=%B', candidate).decode().strip() ==
                 'Publish template from '+args.source, '候选来源标记不符')
    elif unchanged:
        candidate = previous
    else:
        parent_args = ['-p', previous] if parents else []
        candidate = git('commit-tree', tree, *parent_args, '-m', 'Publish template from '+args.source).decode().strip()
    return dict(source=args.source, previous=previous, candidate=candidate, tree=tree,
                files=len(files), unchanged=unchanged)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'check'])
    parser.add_argument('source')
    parser.add_argument('--previous', required=True)
    parser.add_argument('--candidate')
    args = parser.parse_args()
    try:
        os.chdir(ROOT)
        print(json.dumps(release(args), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as error:
        sys.exit('发布检查失败：'+str(error))
