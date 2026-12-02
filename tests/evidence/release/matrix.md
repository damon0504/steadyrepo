# 独立验收追踪矩阵

验收版本 `dcb0114606c56a67f6551cc914cdda329c20b7d6`。规格 v1.0，原文件 SHA-256 为 `c8a3b5bc1be0480f589ff96f0cb9cf19f98f5392c99a1ae99f4d701d7001891e`。

每行列出原规格要求、实际证据及判定，V 行对应第十三部分的实际场景。

| 基线 | 需求或场景 | 对应实现、验证或依赖项 | 判定 |
|---|---|---|---|
| P-01 | 仓库即规范 · 不依赖特定 Agent 或历史会话才能继续项目 | D01 V56 | 等效实现 |
| P-02 | 小而美 · 删除不影响理解、决策、执行和验证的内容 | V60 | 符合 |
| P-03 | 权威信息唯一 · 同一事实只在一个权威位置维护 | D01 D02 D03 D05 D06 V60 | 符合 |
| P-04 | 渐进式上下文 · 核心上下文必读，专项内容按需读取 | D01-02 D06-07 | 符合 |
| P-05 | 目标驱动 · 约束目标、边界、完成条件，不微管理执行过程 | D05 H02 V57 | 符合 |
| P-06 | 机械约束优先 · 可确定的问题优先通过程序检查解决 | M01 G07 R02-02 | 等效实现 |
| P-07 | 证据优先 · 实际运行证据优于 Agent 的完成声明 | E01 E02 E03 V20 | 等效实现 |
| P-08 | 可观测性 · 关键行为、异常及观测盲区可以追溯 | V38 V41 V42 V46 | 等效实现 |
| P-09 | 可恢复性 · 支持安全中断、交接、恢复和版本回溯 | V15 V16 V17 V18 | 等效实现 |
| P-10 | 渐进式演进 · 依据真实问题增加、修改或删除机制 | H01 V54 V55 | 等效实现 |
| T-01 | Harness 使用 Python 3 标准库作为基础运行环境 | C01 V01 | 符合 |
| T-02 | 使用单一 CLI 入口，替代多组独立操作脚本 | C01 C12 V01 | 符合 |
| T-03 | 使用本地 JSON/JSONL 保存运行数据，不引入数据库和监控服务 | O05 O07 V38 | 符合 |
| T-04 | Codex Hooks 作为第一套 Agent 平台适配器，核心保持跨平台能力 | A01 A08 V53；实机支持配置，V49 缺正式触发 | 符合 |
| T-05 | 详细运行日志默认不提交 Git | V01 V28 | 符合 |
| T-06 | 重要验收结论及必要的脱敏证据必须持久化，并与被验证版本关联 | E03 E07 V28 | 等效实现 |
| T-07 | 功能清单使用 Markdown，不维护第二份 JSON 功能清单 | D05 V05 | 符合 |
| T-08 | 不设置功能优先级字段 | D05 V60 | 符合 |
| T-09 | 同一工作区每次只推进一个独立功能任务 | R01-01 R02-02 V10 V11 | 等效实现 |
| T-10 | Harness 核心规则允许受控演进，不允许普通执行任务自行弱化 | H01 V30 V54 V55 | 等效实现 |
| D01 | AGENTS.md | AGENTS.md；审阅文档及记录模板 | 符合 |
| D01-01 | 具备集中式权威来源及更新触发条件 | AGENTS.md | 符合 |
| D01-02 | 明确新会话仅默认读取进度快照 | AGENTS.md | 符合 |
| D01-03 | 实质性开发前必读产品与架构 | AGENTS.md | 符合 |
| D01-04 | 定义完整工作生命周期 | AGENTS.md | 符合 |
| D01-05 | 具备单任务推进、暂停及切换规则 | AGENTS.md | 符合 |
| D01-06 | 明确验收、Git 提交及异常处理 | AGENTS.md | 符合 |
| D01-07 | 明确不能擅自削弱标准、修改核心规范 | AGENTS.md | 符合 |
| D01-08 | 时间格式及默认时区明确 | AGENTS.md | 符合 |
| D02 | docs/product.md | docs/product.md；审阅文档及记录模板 | 符合 |
| D03 | docs/architecture.md | docs/architecture.md；审阅文档及记录模板 | 符合 |
| D04 | docs/decision.md | docs/decision.md；审阅文档及记录模板 | 符合 |
| D04-01 | 永久保留维护规则及可复制格式 | docs/decision.md V04 | 符合 |
| D04-02 | 唯一 ID，不复用 | docs/decision.md V04 | 符合 |
| D04-03 | 分钟级时间 | docs/decision.md V04 | 符合 |
| D04-04 | 记录选择原因，而不只是最终选择 | docs/decision.md V04 | 符合 |
| D04-05 | 支持决策废弃、替代及历史保留 | docs/decision.md V04 | 符合 |
| D04-06 | 自动检查 ID、必要字段和替代关系 | docs/decision.md V04 | 符合 |
| D05 | docs/feature-list.md | docs/feature-list.md；审阅文档及记录模板 | 符合 |
| D06 | docs/progress.md | docs/progress.md；审阅文档及记录模板 | 符合 |
| D06-01 | 当前状态和历史工作日志两个区域明确存在 | docs/progress.md V08 | 符合 |
| D06-02 | 当前状态覆盖更新 | docs/progress.md V08 | 符合 |
| D06-03 | 工作日志持续追加且按时间倒序 | docs/progress.md V08 | 符合 |
| D06-04 | 永久保留日志格式及维护规则 | docs/progress.md V08 | 符合 |
| D06-05 | 日志以实际成果为单位，而不是操作流水 | docs/progress.md V08 | 符合 |
| D06-06 | 时间精确到分钟 | docs/progress.md V08 | 符合 |
| D06-07 | 新会话默认只读取当前状态 | docs/progress.md V08 | 符合 |
| D07 | docs/session-handoff.md | docs/session-handoff.md；审阅文档及记录模板 | 符合 |
| D08 | docs/clean-state.md | docs/clean-state.md；审阅文档及记录模板 | 符合 |
| D09 | docs/requirements/template.md | docs/requirements/template.md；审阅文档及记录模板 | 符合 |
| D10 | tests/acceptance/template.md | tests/acceptance/template.md；审阅文档及记录模板 | 符合 |
| D11 | README.md | README.md；审阅文档及记录模板 | 符合 |
| H01 | .harness/principles.md | .harness/principles.md V54 V55；审阅文档及记录模板 | 符合 |
| H02 | .harness/evaluation.md | .harness/evaluation.md V20 V22；审阅文档及记录模板 | 符合 |
| H03 | .harness/observability.md | .harness/observability.md V41 V42 V46；审阅文档及记录模板 | 符合 |
| R01-01 | 最多一个 Feature 处于进行中 | V10 | 符合 |
| R01-02 | 依赖未满足时不得无视依赖启动 | V13 | 符合 |
| R01-03 | 验证失败但仍可修复时保持进行中 | V14 V20 | 符合 |
| R01-04 | 验收未通过不能标记已完成 | V21 V22 | 符合 |
| R01-05 | 已阻塞必须保存原因及恢复信息 | V15 V35 | 符合 |
| R01-06 | 已取消必须保留记录和取消原因 | M05；cancelled-without-reason | 符合 |
| R01-07 | 正常完成后才允许继续下一项任务 | V17 V36 | 符合 |
| R01-08 | 异常切换前必须保存并隔离当前任务现场 | V15 V35 | 符合 |
| R02-01 | 启动任务前以原子方式获取运行锁 | V11 | 等效实现 |
| R02-02 | 两个执行者同时获取锁时最多一个成功 | V11 | 等效实现 |
| R02-03 | 任务状态与运行锁状态保持一致 | V10 V16 V17 | 符合 |
| R02-04 | 未完成或未正式交接时不得提前释放锁 | V15 V17 V35 | 符合 |
| R02-05 | 普通 Agent 对话轮次结束不自动释放锁 | V51 | 符合 |
| R02-06 | 锁拥有者异常退出时能够识别并安全恢复 | V16 V17 V18 | 等效实现 |
| R02-07 | 不得仅因锁文件存在时间过长就直接删除 | V16 V19 | 符合 |
| R02-08 | 恢复时保护用户和其他执行者已有改动 | V12 V15 V19 | 符合 |
| C01 | setup · 初始化必要环境、检查配置、启用适用 Git Hooks | V01 V02 V34 | 符合 |
| C02 | dev · 启动项目，支持持续输出及正常停止 | V40 | 符合 |
| C03 | check · 执行文档一致性及已配置的静态检查 | V04 V05 V10 | 符合 |
| C04 | test · 运行项目实际自动化测试 | V03 V20 V38 | 符合 |
| C05 | build · 执行项目实际构建 | V38 V39；real-build、missing-build-tool | 符合 |
| C06 | verify · 汇总完整的适用交付验证，区分 Harness 自测、项目验证及具体 Feature 验收 | V03 V20 V22 V30；pure-maintenance、mixed-product-maintenance | 符合 |
| C07 | start · 建立任务运行实例，获取运行锁及确定验收依据 | V07 V11 V13 | 符合 |
| C08 | finish · 核对实际交付状态，记录结果及释放运行锁 | V17 V23 V36 | 符合 |
| C09 | status · 查询当前工作区、任务及运行状态 | V11 V16 | 符合 |
| C10 | doctor · 收集和诊断环境、任务、运行与验证异常 | V37 V41 V47 V52 | 符合 |
| C11 | report · 获取指定或相关 Run 的可阅读报告 | V39 V42 V46 | 符合 |
| C12 | recover · 安全预览及恢复异常中断状态 | V15 V16 V17 V18 V19 | 符合 |
| M01 | 核心文件 · 必要文档或模板缺失 | V01 | 符合 |
| M02 | Feature ID · 格式非法或重复 | V05 V06；duplicate-feature、staged-invalid | 符合 |
| M03 | Decision ID · 格式非法或重复 | V04 V06；duplicate-decision | 符合 |
| M04 | 功能状态 · 非法状态 | V32 | 符合 |
| M05 | 必需字段 · 缺失或重复定义 | V04 V05；duplicate-status | 符合 |
| M06 | 单任务 · 多个 Feature 同时进行 | V10 | 符合 |
| M07 | 功能依赖 · 依赖不存在或循环 | V13；dependency-cycle、dependency-missing | 符合 |
| M08 | 决策替代 · 对象不存在或关系冲突 | V04；missing-replacement | 符合 |
| M09 | 关联路径 · 必需本地关联文件不存在 | V05 V24 | 符合 |
| M10 | 功能完成 · 未满足全部条件却标记完成 | V21 | 符合 |
| M11 | 验收证据 · 缺失、结构非法或版本不匹配 | V23 V25 V28 V29 | 符合 |
| M12 | 会话交接 · 指向不存在或不适用的任务 | V09 | 符合 |
| M13 | Markdown 解析 · 将说明性围栏中的示例误认为真实记录 | V06 V07 | 符合 |
| G01 | 核心文档及状态格式合法 | V31 V32 | 符合 |
| G02 | 不存在违反单任务规则的暂存版本 | V10 V33 | 符合 |
| G03 | 已完成任务具有合法验收证据 | V21 V25 V36 | 符合 |
| G04 | 执行必要的快速质量检查 | V31 V33；quick-index-syntax | 符合 |
| G05 | 检查明显不应提交的敏感文件或内容 | V43；sensitive-index、sensitive-content | 符合 |
| G06 | 检查失败时拒绝正常提交并保留现场 | V32 V33 | 符合 |
| G07 | 检查实际暂存区，而不是被未暂存内容掩盖的工作区状态 | V33 | 符合 |
| E01 | 与明确的 Feature 及 Run 关联 | V36 | 符合 |
| E02 | 与具体的验收依据关联 | V07 V36 | 符合 |
| E03 | 与实际被验证的候选版本关联 | V23 V28 V36 | 等效实现 |
| E04 | 保存实际执行的机器检查结果 | V20 V38 | 符合 |
| E05 | 逐项对应完成条件 | V21 V36 | 符合 |
| E06 | 明确验收方式、独立性及环境限制 | V22 V30 | 符合 |
| E07 | 必要附件真实存在且具有完整性保障 | V24 V25 | 符合 |
| E08 | 敏感信息及非必要草稿字段不进入持久证据 | V27 V43 | 符合 |
| E09 | 必要证据写入失败不得宣称完整通过 | V26 | 符合 |
| E10 | 新克隆能够读取并核实持久证据 | V28 V29；maintenance-history、portable-* | 等效实现 |
| O01 | Python、Git 及必要环境 | V01 V37；missing-env | 符合 |
| O02 | Git 版本、分支及工作区状态 | V12 V37 | 符合 |
| O03 | Harness 配置及文档一致性 | V01 V10 V37 | 符合 |
| O04 | Git Hooks 安装与启用情况 | V34 V37 | 符合 |
| O05 | 当前 Feature、Run、运行锁及异常状态 | V11 V16 | 符合 |
| O06 | 最近运行失败、验证缺口及异常退出 | V16 V39 V46 | 符合 |
| O07 | 日志缺失、损坏或其他采集异常 | V41 V42 V44 | 符合 |
| O08 | Codex 配置与实际观测情况 | V48 V49 V52；adapter-empty-handlers | 符合 |
| O09 | 已配置的产品环境及健康检查 | V47 | 符合 |
| O10 | 必要证据位置及下一步诊断方向 | V39 V46 | 符合 |
| A01 | 使用实际客户端支持的配置及事件格式 | V48 V49；已核对配置或回调协议，真实触发另见 V49 | 符合 |
| A02 | 正确定位当前 Git 仓库及入口，包括从子目录启动 | V48；已核对配置或回调协议，真实触发另见 V49 | 符合 |
| A03 | 对 Hook 输入结构检查、最小化采集 | V43 V48 | 符合 |
| A04 | 明确关联 Session 与 Run | V48 V50；已核对配置或回调协议，真实触发另见 V49 | 符合 |
| A05 | 未绑定会话不得自动归属其他 Run | V50 | 符合 |
| A06 | 不因 Stop 自动完成任务或释放锁 | V51 | 符合 |
| A07 | 不自动提升权限、修改全局配置或授予信任 | V34 V52 | 符合 |
| A08 | 平台适配失败时通用核心仍可使用 | V53 | 符合 |
| A09 | 明确报告未配置、未启用、未观测、采集异常等 | V41 V48 V52；未配置和空命令亦实测；adapter-empty-handlers | 符合 |
| A10 | 不将模拟回调当作实际客户端证据 | V48 V49 | 符合 |
| V01 | 空白模板初始化 · 核心文档及实际工具可用 | setup；missing-file、doc_source 比对 14 份模板 | 符合 |
| V02 | 重复执行 setup · 不破坏已有配置及文档 | setup | 符合 |
| V03 | 产品测试尚未配置 · 返回未配置，不虚报通过 | empty-product zero-tests | 符合 |
| V04 | 按模板新增决策 · 分钟级时间及必要字段合法 | valid-decision invalid-date | 符合 |
| V05 | 新增功能及关联需求 · 解析正确，引用合法 | valid-link missing-link | 符合 |
| V06 | Markdown 示例包含假 ID、状态等 · 不干扰真实记录 | nested-tilde | 符合 |
| V07 | 真实需求中的代码示例变化 · 原冻结依据或候选结果失效 | frozen-code-example | 符合 |
| V08 | 追加历史工作日志 · 当前状态及历史记录独立保留 | progress-history progress-order | 符合 |
| V09 | 交接任务结束 · 清除失效交接，不删除长期维护规则 | handoff-cleared | 符合 |
| V10 | 两个进行中的 Feature · 自动检查失败 | parallel-features | 符合 |
| V11 | 两个进程同时启动任务 · 最多一个成功获取锁 | race | 符合 |
| V12 | 用户原有未提交改动 · 不覆盖、不误提交 | dirty-start | 符合 |
| V13 | 功能依赖未满足 · 不擅自启动 | missing-dependency-start | 符合 |
| V14 | 任务验证失败 · 保持未完成并允许修复 | verification-fails verified | 符合 |
| V15 | 外部阻塞后切换任务 · 原任务现场安全隔离 | blocked-switch wrong-checkpoint | 符合 |
| V16 | Agent 异常退出 · 能识别异常运行状态 | dead-owner | 符合 |
| V17 | 已提交但未释放锁时退出 · 核实实际交付并安全恢复 | finish | 符合 |
| V18 | 正常会话切换 · 新会话准确接续 | normal-transfer | 符合 |
| V19 | 原占用者仍在工作 · 其他 Agent 不擅自抢锁 | live-owner | 符合 |
| V20 | 实际测试失败 · 不允许生成完整通过结论 | verification-fails | 符合 |
| V21 | 未满足全部完成条件 · 不允许标记已完成 | incomplete | 符合 |
| V22 | 缺少必要独立验收 · 保留待验收状态 | self-in-independent-run | 符合 |
| V23 | 候选通过后再次修改 · 要求重新验证 | new-candidate stale-review unstaged-product | 符合 |
| V24 | 验收附件不存在 · 拒绝依赖该附件通过 | missing-artifact | 符合 |
| V25 | 验收附件内容变化 · 识别完整性异常 | changed-artifact | 符合 |
| V26 | 必要证据写入失败 · 不允许完成交付 | receipt-unwritable | 符合 |
| V27 | 评估含无关草稿字段 · 不持久化非必要内容 | draft-omitted | 符合 |
| V28 | 新克隆查询历史验收证据 · 定位并核实历史验证版本 | fresh-clone；portable-*，从 bundle 恢复全部案例并用最终实现复核 | 符合 |
| V29 | 正常新增后续功能 · 不无意义破坏历史验收证据 | later-feature | 符合 |
| V30 | Harness 质量机制被修改 · 要求实际回归及独立验收 | unapproved-core；journeys.md 场景 D；pure-maintenance、maintenance-history、mixed-product-maintenance | 符合 |
| V31 | Git Hooks 正常启用 · 正常提交自动触发检查 | normal-commit delivery-commit | 符合 |
| V32 | 非法功能状态进入暂存区 · 正常提交被拒绝 | staged-invalid；自测 test_blank_and_staged_gates | 符合 |
| V33 | 暂存区错误、工作区正确 · 仍检查实际待提交内容 | staged-invalid | 符合 |
| V34 | 用户已有其他 Hooks · 不擅自覆盖 | default-custom-hook configured-custom-hooks | 符合 |
| V35 | 正常保存未验证断点 · 明确标记，不虚报完成 | blocked-switch wrong-checkpoint | 符合 |
| V36 | 正常交付 · 代码、测试、证据及必要文档一致提交 | delivery-commit；journeys.md 场景 A | 符合 |
| V37 | Hooks 未启用或配置异常 · doctor 明确报告 | configured-custom-hooks | 符合 |
| V38 | 命令正常执行 · 记录真实时间、结果、退出码 | verified real-build | 符合 |
| V39 | 命令实际失败 · 保存安全且有诊断价值的错误信息 | redacted-error | 符合 |
| V40 | 外部终止开发进程 · 正确记录中断 | dev-terminate | 符合 |
| V41 | 整份运行日志丢失 · 后续事件不掩盖历史缺口 | missing-journal | 符合 |
| V42 | JSONL 出现损坏尾部 · 保留现场并报告异常 | corrupt-tail | 符合 |
| V43 | 日志出现敏感信息 · 过滤或阻止不安全持久化 | redacted-error metadata-redaction。实际验证常见凭据与受控错误；内容模式过滤范围见 review.md | 符合 |
| V44 | 运行记录超限 · 有界处理并报告截断或丢失 | event-limit | 符合 |
| V45 | 清理过期 Run · 不删除活动任务及持久证据 | clean-active expired-completed | 符合 |
| V46 | 新会话查询失败 Run · 获得足够错误诊断信息 | redacted-error；journeys.md 场景 B | 符合 |
| V47 | 产品健康检查尚未配置 · 明确显示未配置 | empty-product | 符合 |
| V48 | 模拟受支持 Hook 事件 · 正确解析及记录 | callback-subdir-and-concurrency | 符合 |
| V49 | 真实 Codex 会话触发事件 · 取得实际客户端证据 | 实机 hooks/list 能解析三项配置；缺少用户信任后的客户端事件 | 未验证 |
| V50 | 未绑定 Session · 不错误归属当前 Run | unbound-session | 符合 |
| V51 | Stop 事件发生 · 不擅自完成任务或释放锁 | unbound-session；自测 test_dev_interruption_and_simulated_hook 另外验证已绑定 Stop | 符合 |
| V52 | Hook 未获信任或未生效 · 明确报告观测盲区 | 实机 hooks/list 显示 enabled=true、trustStatus=untrusted、无解析错误；doctor 提示未观测 | 符合 |
| V53 | 平台适配完全不可用 · 通用核心仍可用 | without-codex；journeys.md 第二技术栈 | 符合 |
| V54 | 普通开发发现 Harness 问题 · 记录建议，不擅自改核心规则 | unapproved-core；journeys.md 场景 D 先记录试运行缺陷 | 符合 |
| V55 | 获授权修改质量机制 · 独立任务及回归验收 | journeys.md 场景 D（独立比较真实 unittest 标准汇总，见 review.md） | 符合 |
| V56 | 新 Agent 从仓库接续 · 不依赖原会话完整聊天内容 | journeys.md 场景 B/C，冷启动会话仅获临时仓库与自然语言目标 | 符合 |
| V57 | 非技术用户提出新功能 · Agent 自行完成工程流程 | journeys.md 场景 A 及 Node 自然语言会议费用项目；独立会话以非技术人员口吻发起请求，未招募外部真实用户 | 等效实现 |
| V58 | 用户要求自行诊断 · Agent 利用证据定位、修复、复验 | journeys.md 场景 B/C，独立恢复会话按 doctor、report 复现并修复，原用例和回归通过 | 符合 |
| V59 | 使用另一种技术栈初始化 · 不需要重写 Harness 核心 | journeys.md 第二技术栈 Node；git diff 核对 Harness 核心 | 符合 |
| V60 | 检查仓库复杂度 · 无明显无价值字段、重复文档及不必要机制 | review.md「维护成本」及 Git 受控文件清单 | 符合 |
