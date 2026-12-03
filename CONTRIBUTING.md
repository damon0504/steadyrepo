# Contributing / 参与贡献

Thanks for helping improve SteadyRepo. Small, evidence-backed improvements are welcome. 欢迎有实际依据的小型改进，包括文档、使用体验、错误修复与技术栈适配。

## Choose the right branch / 选择正确的分支

- Building your own application? Use the [template](https://github.com/damon0504/steadyrepo/generate). 创建自己的产品不是上游贡献任务。
- Improving the harness? Fork [the upstream repository](https://github.com/damon0504/steadyrepo), make sure you have its `main` branch, and create a working branch from it. When opening a PR, explicitly select upstream `main` as the base. **Do not target `template`.** 改进 Harness 时必须从上游 main 开始，默认分支 template 仅用于分发。

If your fork contains only the default branch, fetch upstream `main` before starting. Do not merge main into template.

## Before making changes / 修改前

Read the upstream [AGENTS.md](https://github.com/damon0504/steadyrepo/blob/main/AGENTS.md), [design principles](https://github.com/damon0504/steadyrepo/blob/main/.harness/principles.md), and relevant [maintenance rules](https://github.com/damon0504/steadyrepo/tree/main/maintenance). The maintenance branch contains the versioned design specification and approved changes.

For substantial changes to the design, acceptance standards, safeguards or repository structure, open an issue first and discuss the tradeoff. 不要以修复缺陷为由擅自降低质量门禁或改变已确认的行为。

## Submit a useful issue / 反馈问题

Use [Issues](https://github.com/damon0504/steadyrepo/issues). Include:

- What you were trying to do, what you expected, and what actually happened.
- Harness version or commit, operating system, Python/Git versions, and agent/client version when relevant.
- Minimal reproduction steps and sanitized evidence; distinguish actual observations from hypotheses.

请移除密钥、用户数据和私有聊天内容。Security-sensitive problems should not be disclosed in a public issue; contact the maintainer privately through an available channel and avoid including exploit details in public discussions.

## Submit a pull request / 提交 PR

1. Keep one logical change per PR and explain the problem and the smallest reasonable fix.
2. Add or update tests when behavior changes; reproduce the original failure and verify the normal path.
3. Run applicable checks using the repository's documented maintenance process. Report failures, skipped checks, and limits honestly. Never disable existing checks to obtain a pass.
4. Describe user impact, design changes (if any), verification commands/results, and meaningful complexity changes. For a documentation-only change, state what was checked and whether behavior is unchanged.
5. Select upstream **main** as the PR base and wait for maintainer review. A verified change is later published to the template by maintainers.

A short PR description with problem, change, verification and limits is enough. AI-assisted contributions are welcome, but the contributor is responsible for checking the proposed changes. Keep discussion respectful and focused on the work.

The project is licensed under [MIT](LICENSE). By submitting a contribution, you should be able to license your contribution under the project's license.
