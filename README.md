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
