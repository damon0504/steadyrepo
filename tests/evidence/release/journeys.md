# 独立项目试运行

2026-12-02，macOS 15.5 arm64、Git 2.39.5、Python 3.13.9、Node 24.21.0。阅读清单和质量维护从模板 `859163041ffbd62ad8b262cacf6120898d884306` 开始，会议费用工具从 `8990df66fa2014feac883a1d7bf0e14cfa5f3f98` 开始。最终代码候选为 `dcb0114606c56a67f6551cc914cdda329c20b7d6`。项目均在本地独立 Git 克隆运行，使用正常提交门禁。

| 场景 | 隔离项目提交 | Run | 实际观察 |
|---|---|---|---|
| A · 阅读清单 | `383213e37207ccde8f0bf082d325c4dfb552c360` | `R-e5d6a8a270004c8b` | 空白模板的 test 返回 3。定义需求及配置后启动 F-001，开发本地 HTTP + SQLite 服务。test 和 verify 各执行 2 项测试。另一名 Evaluator 自行提交表单，得到 303，重启独立进程后读取原名称，空白输入返回 400，条目仍为 1。accept、正常提交、finish 和 evidence 均成功，之后启动 F-002。 |
| B/C · 失败和中断恢复 | `38761e4d49605e7469b162053b08532fde38618f` | `R-0bf834a8c06c424a` | 读请求断连，测试返回 1、两项错误。占用进程仍在时，另一会话即使给出正确 Run ID，recover 仍返回 5。演练向已核实的占用进程发送 SIGTERM，实际退出 143，未完成修改和锁保留。 |
| D · 受控质量改进 | `3587b6df55b4456dac6acf79b0c7c4a9132152d5` | `R-6f5508647db44ed0` | 无 Run 的核心修改提交被 Hook 拒绝。实际发现的有效用例计数问题登记为独立 Feature，冻结范围，在有授权说明的独立 Run 接入 Builder 的修复。verify 执行 3 项 Harness 回归及 1 项产品测试。独立 Evaluator 又以真实测试进程核实三种组合，保存证据、提交并 finish。 |
| A · 新技术栈 | `f5ed0b79cc2c4a0032e2422ef6ec6f46f9ccc0d8` | `R-23b0fee45b9e45a3` | 新会话收到“输入整数分金额能算总和，错误输入告诉我哪里错了”，自行完成产品、架构和配置、start、开发、4 个 Node TAP 进程测试、独立验收、提交和 finish。另一个新克隆没有运行目录，evidence 仍核实本提交，实际输入 100、−1、2 输出 101 分。 |

## 最终代码复验

在最终候选 dcb0114 的新克隆重新执行场景 A，建立 Run `R-426ece68644e4a69`。机器验证实际运行 HTTP 回归 2/2，候选指纹为 `b93cf8bc9a2c09a57787892c1e09ce01ffb0d940fd353d034959d6396bb93aac`。另一会话读取真实网页表单，提交“新候选 & 阅读笔记”得到 303。用同一临时 SQLite 文件启动独立新进程，原书名完整保留。空格与制表符混合的名称返回 400，列表保持一项。实际 commit 前、提交消息及 commit 后 Hooks 全部通过。finish 和新克隆 evidence 均指向 `e80686fcca3f93f8cf2af0da46cbe5c826ce332c`。

同一最终克隆还用真实 unittest 在 CLI 复验 J-01 的三种组合，结果再次分别为 (4,0)、(4,0)、(0,1)。对最终仓库重复执行本机 Codex 的只读查询，三项 Hook 仍为 untrusted，详见平台边界。

## 新会话如何查明故障

第 B/C 场景的接替者使用空白会话上下文，只得到临时仓库位置、继续工作目标及前一占用者已退出的确认。该会话读取仓库入口、状态与交接，用 doctor、report 和 recover 预览发现死进程、失败 Run 和两处未提交修改。接管同一 Run 后，先重现两个 GET 断连，再用临时 SQLite 检查建表和查询语句。表含 `id`、`title` 两列，读请求误查 `name`，可重现 `no such column: name`。

恢复正确列名后重新 verify，HTTP 回归 2/2。独立验收用新数据库复核了 POST 303、重启后 GET 200、空白输入 400 及页面内容不变。首次提交被门禁指出工作日志缺少“成果”，补齐后成功。该修复撤销了未提交的故障改动，因此这一次交付提交包含功能账本、进度和证据。未在存档中伪造业务代码差异。实际终止的是持锁进程，未模拟机器断电。

## 质量问题 J-01

| 项目 | 记录 |
|---|---|
| 基线与严重度 | §6.3、V03、V20、V55，必须修复 |
| 文件及行号 | `8591630:.harness/tools/runtime.py` 第 186–192 行 |
| 复现 | 配置 test 使用 `python3 -m unittest discover -s tests -v`，唯一用例使用 `@unittest.expectedFailure` 并执行失败断言，调用 Harness 的 test。 |
| 实际与预期 | unittest 输出 `Ran 1 test`、`OK (expected failures=1)`。旧版 Harness 回报 PASS、tests=1。该场景没有真正成功的用例，应该返回 SKIPPED。 |
| 原因及修复 | 旧实现只匹配单独出现的 skipped 计数。Builder 在 `8990df6:.harness/tools/runtime.py` 第 196–202 行扣除跳过和预期失败数量。独立试运行将这一修改应用于受控质量 Run，未修改冻结条件。 |
| 完成条件与回归 | 独立 Evaluator 动态生成真实 unittest 模块，分别运行“全预期失败”“跳过加预期失败”“两者再加一条成功”。实际 CLI 的（退出码，有效用例数）分别为 (4,0)、(4,0)、(0,1)。同一候选另跑 Harness 3/3、产品 1/1。影响为以后的 unittest 计数，历史证据原样保留。 |

会议费用工具的独立黑盒还运行了 `node src/total.mjs 9007199254740998 -5 0`，标准输出为“总计 9007199254740993 分”。单独输入 0 得到 0。输入 `5 1.25 bad` 返回 1，标准错误指明第 2 个金额。空参数返回 1 并显示用法。两个错误路径的标准输出均为空。

## Codex 平台边界

本机 `codex-cli 0.171.0-alpha.13.2` 的 app-server 经标准输入输出执行 `initialize` 和 `hooks/list`。实际项目的 sessionStart、postToolUse、stop 三项均返回 `enabled=true`、`trustStatus=untrusted`、`isManaged=false`，源配置错误及告警均为 0。V49 **未验证**。补验需要用户在 Codex 的 `/hooks` 或桌面端 Hook 审阅入口信任当前定义，再于新会话启动、绑定 Run、触发工具和结束轮次，核对 journal 与锁。项目脚本未修改平台信任。[官方 Hook 信任说明](https://developers.openai.com/codex/hooks)

V48/V50/V51 在 `reading` 项目的 `src/` 下运行配置里的真实 shell 命令并输入模拟事件。未绑定 SessionStart 的退出码为 0，当前 Run 的 journal 字节未变。已绑定 PostToolUse 与 Stop 写入正好两条回调，锁仍指向原 Run。工具参数中的测试标记未进入事件。这两条回调属于协议模拟。V53 使用独立 Node 项目暂时移走项目适配文件，doctor 显示适配未配置，相同的产品测试仍通过 2/2。

## 可移植的核对材料

[journeys.bundle](journeys.bundle) 包含四个案例分支的九个增量提交。SHA-256 为 `98c39269f6212f5313599dd621529f7579156d686fb48dd5dfc8562b270798ea`。对象清单已检查，包括 33 个文件对象，涉及 17 个路径，内容为小型案例产品、文档、测试、配置、维护改动和五份正式证据。没有运行日志、锁、数据库文件或用户真实凭据。五份证据各含完整候选指纹、冻结计划摘要、机器检查和逐条观察。读取它们只需要本次交付的完整 Git 仓库及该 bundle。

在交付仓库根目录运行以下命令，会新建一个临时克隆。此操作无需原试验目录或旧会话。若只复制了工作树文件，先取得含上述三个模板提交的完整版本历史。

```sh
bundle="$PWD/tests/evidence/release/journeys.bundle"
git bundle verify "$bundle"
review=$(mktemp -d)
git clone --no-local . "$review/repo"
cd "$review/repo"
git fetch "$bundle" 'refs/heads/*:refs/remotes/journey/*'
git switch --detach journey/reading
python3 .harness/harness.py evidence F-001
python3 .harness/harness.py evidence F-002
python3 .harness/harness.py test
git switch --detach journey/quality
python3 .harness/harness.py evidence F-001
python3 .harness/harness.py verify --harness-only
git switch --detach journey/expenses
python3 .harness/harness.py evidence F-001
python3 .harness/harness.py test
git switch --detach journey/release
python3 .harness/harness.py evidence F-001
python3 .harness/harness.py test
```

已用独立新克隆从 bundle 读取四个分支，五份 evidence 均返回对应原始提交。文中四个分支的测试命令分别返回 0，报告有效用例数依次为 2、3、4、2。未测试浏览器视觉、Windows、真实第三方服务及生产部署。
