# SteadyRepo

**用 AI 开发，让项目持续走在正轨上。**

[English](README.md) · [创建项目](https://github.com/damon0504/steadyrepo/generate) · [参与贡献](CONTRIBUTING.md)

一套以仓库为中心的轻量 AI 开发体系，让 Agent 持续理解项目、逐项交付、真实验证，并能在新会话中安全接续。

你只需要告诉编程 Agent 想做什么。SteadyRepo 为它提供统一的工作规则、项目文档和验证工具。项目的需求、决策、进展与交付证据保存在仓库里，而不是某一次聊天里。

你不需要亲自管理每个工程步骤，但仍由你决定产品目标、确认重大改变、评价实际产品体验。

## 为什么需要 SteadyRepo？

| 没有统一的项目运行机制 | 使用 SteadyRepo 后 |
| --- | --- |
| 每次新会话都要重复介绍项目 | 产品、架构、进度保存在仓库中 |
| Agent 没弄清需求就开始写代码 | 先明确任务范围和怎样才算完成 |
| Agent 说完成了，却不知道是否可信 | 实际执行检查，保存与验证版本关联的证据 |
| 出错或会话中断后不知道怎么继续 | 查看运行记录，定位问题并安全恢复 |
| 多个功能同时推进，改动难以区分 | 一次推进一个独立任务，明确交接 |

## 快速开始

你需要 Git、Python 3.9 或更新版本，以及能够读写本地文件、执行终端操作的 AI 编程 Agent。建议从 Codex 开始，实际支持范围见下文。

1. 打开[原项目仓库](https://github.com/damon0504/steadyrepo)，点击 **Use this template → Create a new repository**，填写你自己的项目名称。不要勾选 **Include all branches**。
2. 将**你自己新建的仓库**克隆到电脑（可以使用 GitHub Desktop 或常用 Git 工具），在 Codex 中打开该文件夹。
3. 发送下面这段话，把示例产品换成自己的想法：

```text
按照 AGENTS.md 初始化项目，并检查 Harness 是否可用。
我想做一个管理个人订阅的 Web 应用。
请帮我明确产品定义、第一项任务和完成条件。
只有涉及重大决策或必要权限时才需要我确认。
```

Agent 应完成环境检查、项目初始化、实际开发与测试命令配置，并引导你完成必要授权。确认产品范围后再推进。允许脚本和 Hooks 运行之前，请先检查仓库内容及权限。

空白模板不是已经开发好的应用，也没有你自己的业务测试。这些需要在具体项目中建立。Harness 自测通过不代表产品测试通过。

## 日常使用

直接用自然语言与 Agent 交流，不需要学习特殊命令格式。

| 你对 Agent 说 | Harness 帮助它做什么 |
| --- | --- |
| 帮我实现这个功能。 | 明确任务、开发、验证并保存成果 |
| 继续推进项目。 | 读取当前状态，接续适当的任务 |
| 告诉我现在做到哪里了。 | 查询项目进度及验证证据 |
| 出问题了，自行排查并修复。 | 查看失败记录，复现问题并验证修复 |

例如，你要求实现登录功能。Agent 先记录正常登录及异常场景应达到的结果，再开发并运行相关测试，保存真实结果。复杂或高风险改动按项目规则进行独立验收；必要检查不能执行时，不把任务宣布为已验证完成。

## 它是如何工作的？

```text
你的目标
    ↓
明确任务与完成条件
    ↓
一次开发一个任务
    ↓
实际检查与验收
    ↓
保存证据、同步项目状态、提交版本
    ↓
继续工作或交接给新会话
```

SteadyRepo 将三种机制结合起来：

- **项目上下文**：产品目标、技术架构、决策、任务状态及交接都记录在 Markdown 文档中。
- **可重复验证**：统一的本地 CLI、文档检查、Git Hooks、任务锁和与版本关联的验收证据，帮助阻止错误的完成声明。
- **运行可观测性**：本地记录关键操作及失败信息，供 Agent 排查和恢复；获得信任并启用 Codex Hooks 后，还可采集客户端支持的事件。

Harness 核心使用 Python 标准库及 Git，不依赖额外数据库或云端监控服务。具体产品可以使用自己的技术栈与依赖。

## 仓库里有什么？

| 位置 | 内容 |
| --- | --- |
| `AGENTS.md` | Agent 的项目运行规则 |
| `docs/` | 产品定义、架构、决策、任务、进度及交接 |
| `src/` | 产品代码的初始目录 |
| `tests/` | 随项目建立的测试、验收场景与证据 |
| `.harness/` | 本地运行工具和验证规则 |
| `.githooks/`、`.codex/` | Git 本地检查及 Codex 事件适配 |

产品的代码目录与运行命令可以根据实际技术栈调整；Harness 保留通用运行约定。

## 支持范围与限制

v1.0 已在 macOS 本地环境使用 Git、Python 和已授信的 Codex 进行验收，并验证了 Python 和 Node 业务测试场景。其他操作系统、线上部署、浏览器 UI 和移动真机不在该次验证范围内。其他编程 Agent 可以尝试使用通用文档和 CLI，但其平台集成尚未验证。当前核心项目文档及任务约定使用中文。

Harness 有助于发现问题和保存证据，但不保证 AI 生成的软件绝对正确、安全或已满足生产上线要求。本地 Git 门禁和任务协调不是安全沙箱；需要独立验收时仍需要真正的独立验收者。外部服务、凭据、费用及重大产品决策仍可能需要你的授权。不要将密钥或客户隐私写入证据、日志或 Issue。

技术细节见 [项目运行规范](AGENTS.md)、[验收规范](.harness/evaluation.md)、[运行观测与恢复](.harness/observability.md) 和 [v1.0 发布报告](https://github.com/damon0504/steadyrepo/blob/main/tests/evidence/release-v1/report.md)，其中包含尚存限制。

<details>
<summary>可选：在终端查看 Harness 状态</summary>

在你自己的项目仓库根目录运行：

```sh
python3 .harness/harness.py setup
python3 .harness/harness.py status
python3 .harness/harness.py doctor
python3 .harness/harness.py verify --harness-only
```

`setup` 在不与已有配置冲突时启用仓库 Git Hooks，不自动授予 Codex Hook 信任。`verify --harness-only` 检查 Harness 本身；产品仍需配置并运行自己的测试。项目命令维护在 `.harness/config.json`。

</details>

## 使用还是参与开发？

| 分支 | 用途 |
| --- | --- |
| [`template`](https://github.com/damon0504/steadyrepo/tree/template)（默认） | 面向普通使用者的空白项目，不包含上游维护工具与历史验收归档 |
| [`main`](https://github.com/damon0504/steadyrepo/tree/main) | 面向 Harness 贡献者和维护者，包含设计规格、回归测试、健康度及发布工具 |

想开发自己的应用？[从模板创建新仓库](https://github.com/damon0504/steadyrepo/generate)。

想改进 SteadyRepo？Fork 原仓库，从 `main` 创建贡献分支，并向上游 **main** 提交 PR，不要向 `template` 提交。改进在 `main` 验收后再发布到 `template`。请先阅读[贡献指南](CONTRIBUTING.md)。欢迎可复现的 Bug 反馈、使用案例、文档改进及有证据支持的小型改进。

[反馈问题](https://github.com/damon0504/steadyrepo/issues) · [发布版本](https://github.com/damon0504/steadyrepo/releases) · [设计原则](.harness/principles.md)

## 许可证

[MIT](LICENSE)。本项目是独立开源项目，并非 Codex 或 OpenAI 官方产品。
