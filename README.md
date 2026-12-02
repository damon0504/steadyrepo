# 通用项目 Harness

一套通过自然语言持续推进软件项目的轻量运行体系。

## 初始化

本机需要 Python 3.9 或更新版本和 Git。将模板复制或克隆到本地 Git 仓库，在支持本地文件和终端操作的 Agent 中打开。

请 Agent：

「按照 AGENTS.md 初始化项目，并验证 Harness 是否可用。」

## 日常使用

- 帮我实现这个功能。
- 继续推进项目。
- 告诉我现在做到哪里了。
- 出问题了，自行排查并修复。

## 运行检查

统一入口：python3 .harness/harness.py

Agent 应通过该入口完成环境初始化、状态查询、验证和诊断。具体项目的运行命令维护在 .harness/config.json 中。

空白模板尚未配置产品运行和测试命令时，应显示未配置，而不是验证通过。

Harness 的运行规则见 AGENTS.md，设计及演进原则见 .harness/principles.md。

## 模板与贡献

直接克隆公开仓库即可获得空白的 `template` 分支。请先告诉 Agent 你的项目目标，登记本项目的真实运行和测试命令。第一个功能从 F-001 开始。

参与 Harness 本身的开发，请从 `main` 建立贡献分支，提交 Pull Request 时选择 `main` 为目标分支。维护者在 `main` 验收改动，再发布到 `template`。维护记录和发布指南见 [维护分支](https://github.com/damon0504/project-harness-template/tree/main/maintenance)。
