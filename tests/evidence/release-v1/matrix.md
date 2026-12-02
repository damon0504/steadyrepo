# 原始规格 193 项候选追踪表

证据索引中的相对路径均位于同目录的 [实测归档](observations.zip) 内。标注 Git 的引用按冻结的候选提交读取。

复核候选 `9d41ba9357230d319c4bf5bf6a6e1d4181464712`，范围为本机 macOS arm64、Python、Git、已受信 Codex 和 Node 正反例。

原审计 §4 的编号、标题和状态逐项保留。候选栏按实际已测范围判定；证据代码见文末。

PASS 187｜PARTIAL 6

| 编号 | 原要求 | 原审计 | 候选 | 核对方式 | 证据及限制 |
|---|---|---|---|---|---|
| P-01 | 仓库即规范 | PASS | PASS | 静态与实测 | AG、J、L |
| P-02 | 小而美 | PARTIAL | PASS | 静态与实测 | PR、EV、COST、I07。限定本地小项目。固定口径实测，新增三项维护工具，核心有效行增加 15.98%。原审计未测大仓，当前也不外推大仓表现。 |
| P-03 | 权威信息唯一 | PASS | PASS | 原静态条文保留 | AG |
| P-04 | 渐进式上下文 | PASS | PASS | 原静态条文保留 | AG |
| P-05 | 目标驱动 | PASS | PASS | 原静态条文保留 | AG |
| P-06 | 机械约束优先 | PARTIAL | PASS | 实测证据 | B:T06.indented-unmet-criterion、B:T07.invalid-index、I01 |
| P-07 | 证据优先 | PARTIAL | PASS | 实测证据 | B:T06.missing-ac、B:T06.attachment-tamper、H |
| P-08 | 可观测性 | PARTIAL | PASS | 静态与实测 | OB、P:T08.private-contact、R:T08.missing、R:T11.postcommit-loss |
| P-09 | 可恢复性 | PARTIAL | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| P-10 | 渐进式演进 | PASS | PASS | 静态与实测 | PR、I07、B:T10.authorized-closure |
| T-01 | Harness 使用 Python 3 标准库作为基础运行环境 | PASS | PASS | 静态与实测 | PY、C:host-python、C:candidate-suite |
| T-02 | 使用单一 CLI 入口，替代多组独立操作脚本 | PASS | PASS | 静态与实测 | LI、C:candidate-suite、J |
| T-03 | 使用本地 JSON/JSONL 保存运行数据，不引入数据库和监控服务 | PASS | PASS | 静态与实测 | RT、R:T08.capacity、R:T08.missing |
| T-04 | Codex Hooks 作为第一套 Agent 平台适配器，核心保持跨平台能力 | PARTIAL | PASS | 实测证据 | CB、C:no-adapter-check。macOS 已测；其他操作系统不在声明范围。 |
| T-05 | 详细运行日志默认不提交 Git | PASS | PASS | 静态与实测 | IG、H |
| T-06 | 重要验收结论及必要的脱敏证据必须持久化，并与被验证版本关联 | PARTIAL | PASS | 实测证据 | B:T06.changed-candidate、B:T06.attachment-tamper、H |
| T-07 | 功能清单使用 Markdown，不维护第二份 JSON 功能清单 | PASS | PASS | 原静态条文保留 | FL |
| T-08 | 不设置功能优先级字段 | PASS | PASS | 原静态条文保留 | FL |
| T-09 | 同一工作区每次只推进一个独立功能任务 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| T-10 | Harness 核心规则允许受控演进，不允许普通执行任务自行弱化 | PARTIAL | PASS | 静态与实测 | ED、B:T10.core-commit-without-run、B:T10.authorized-closure、X:T03.refreeze-authorization、I04 |
| D01 | 项目运行规范 | PASS | PASS | 原静态条文保留 | AG |
| D01-01 | 具备集中式权威来源及更新触发条件 | PASS | PASS | 原静态条文保留 | AG |
| D01-02 | 明确新会话仅默认读取进度快照 | PASS | PASS | 原静态条文保留 | AG |
| D01-03 | 实质性开发前必读产品与架构 | PASS | PASS | 原静态条文保留 | AG |
| D01-04 | 定义完整工作生命周期 | PASS | PASS | 原静态条文保留 | AG |
| D01-05 | 具备单任务推进、暂停及切换规则 | PASS | PASS | 原静态条文保留 | AG |
| D01-06 | 明确验收、Git 提交及异常处理 | PASS | PASS | 原静态条文保留 | AG |
| D01-07 | 明确不能擅自削弱标准、修改核心规范 | PASS | PASS | 原静态条文保留 | AG |
| D01-08 | 时间格式及默认时区明确 | PASS | PASS | 原静态条文保留 | AG |
| D02 | 产品定义 | PASS | PASS | 原静态条文保留 | PD |
| D03 | 技术架构 | PASS | PASS | 原静态条文保留 | AR |
| D04 | 永久决策记录 | PASS | PASS | 静态与实测 | C:valid-records、C:duplicate-decision、EV |
| D04-01 | 永久保留维护规则及可复制格式 | PASS | PASS | 原静态条文保留 | DE |
| D04-04 | 记录选择原因，而不只是最终选择 | PASS | PASS | 原静态条文保留 | DE |
| D04-05 | 支持决策废弃、替代及历史保留 | PASS | PASS | 原静态条文保留 | DE |
| D04-02 | 唯一 ID，不复用 | PASS | PASS | 静态与实测 | C:valid-records、C:duplicate-decision、EV |
| D04-03 | 分钟级时间 | PASS | PASS | 实测证据 | R:T02.valid、R:T02.bad-time |
| D04-06 | 自动检查 ID、必要字段和替代关系 | PASS | PASS | 实测证据 | C:duplicate-decision、D:T02.unpaired-decision、D:T02.missing-replacement |
| D05 | 功能清单 | PARTIAL | PASS | 实测证据 | B:T06.indented-unmet-criterion、B:T07.invalid-index、I01 |
| D06 | 进度快照与历史日志 | PARTIAL | PASS | 实测证据 | I05、R:T02.append、R:T02.history-loss |
| D06-01 | 当前状态和历史工作日志两个区域明确存在 | PASS | PASS | 原静态条文保留 | PG |
| D06-02 | 当前状态覆盖更新 | PASS | PASS | 实测证据 | I05、R:T02.append、R:T02.history-loss |
| D06-04 | 永久保留日志格式及维护规则 | PASS | PASS | 原静态条文保留 | PG |
| D06-05 | 日志以实际成果为单位，而不是操作流水 | PASS | PASS | 原静态条文保留 | PG |
| D06-07 | 新会话默认只读取当前状态 | PASS | PASS | 原静态条文保留 | PG |
| D06-03 | 工作日志持续追加且按时间倒序 | PARTIAL | PASS | 实测证据 | I05、R:T02.append、R:T02.history-loss |
| D06-06 | 时间精确到分钟 | PASS | PASS | 静态与实测 | R:T02.append、PG |
| D07 | 交接与断点 | PASS | PASS | 静态与实测 | HO、C:invalid-handoff、R:T11.handoff、J |
| D08 | 工作区交付标准 | PASS | PASS | 原静态条文保留 | CL |
| D09 | 需求模板 | PASS | PASS | 静态与实测 | RQ、C:valid-records |
| D10 | 产品验收模板 | PASS | PASS | 原静态条文保留 | AT |
| D11 | 非技术 README | PASS | PASS | 静态与实测 | RM、DC |
| H01 | 设计与受控演进 | PASS | PASS | 静态与实测 | PR、I07、B:T10.authorized-closure |
| H02 | 验收规范 | PASS | PASS | 静态与实测 | ED、B:T10.core-commit-without-run、B:T10.authorized-closure、X:T03.refreeze-authorization、I04 |
| H03 | 可观测与恢复 | PARTIAL | PASS | 静态与实测 | OB、P:T08.private-contact、R:T08.missing、R:T11.postcommit-loss |
| R01-01 | 最多一个 Feature 处于进行中 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| R01-02 | 依赖未满足时不得无视依赖启动 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| R01-03 | 验证失败但仍可修复时保持进行中 | PASS | PASS | 实测证据 | R:T05.failure、R:T05.success、L |
| R01-04 | 验收未通过不能标记已完成 | FAIL | PASS | 实测证据 | I01、B:T06.indented-unmet-criterion、B:T06.missing-ac、C:candidate-suite |
| R01-05 | 已阻塞必须保存原因及恢复信息 | PASS | PASS | 实测证据 | X:T11.checkpoint、X:T11.blocked-retention |
| R01-06 | 已取消必须保留记录和取消原因 | PASS | PASS | 实测证据 | D:T02.cancel |
| R01-07 | 正常完成后才允许继续下一项任务 | PARTIAL | PASS | 实测证据 | J、B:T07.delivery、B:T06.indented-unmet-criterion |
| R01-08 | 异常切换前必须保存并隔离当前任务现场 | PASS | PASS | 实测证据 | X:T11.checkpoint、X:T11.blocked-retention |
| R02-01 | 启动任务前以原子方式获取运行锁 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| R02-02 | 两个执行者同时获取锁时最多一个成功 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| R02-03 | 任务状态与运行锁状态保持一致 | PARTIAL | PASS | 实测证据 | I02、R:T11.postcommit-loss、R:T11.postcommit-intact、L |
| R02-04 | 未完成或未正式交接时不得提前释放锁 | PASS | PASS | 实测证据 | CB、B:T11.live-owner |
| R02-05 | 普通 Agent 对话轮次结束不自动释放锁 | PASS | PASS | 实测证据 | CB、B:T11.live-owner |
| R02-06 | 锁拥有者异常退出时能够识别并安全恢复 | PARTIAL | PASS | 实测证据 | I02、R:T11.postcommit-loss、R:T11.postcommit-intact、L |
| R02-07 | 不得仅因锁文件存在时间过长就直接删除 | PASS | PASS | 实测证据 | B:T11.live-owner、X:T11.blocked-retention |
| R02-08 | 恢复时保护用户和其他执行者已有改动 | PASS | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| C01 | setup | PASS | PASS | 实测证据 | DC、C:setup-no-tracked-drift、C:blank-verify。原样克隆带七项已结清维护记录，产品测试未配置；使用独立空白记录的夹具另证新产品流程。 |
| C02 | dev | PASS | PASS | 实测证据 | R:T05.deadline、B:T05.interrupt。验证进程实际可停止；内置超时单独记录。 |
| C03 | check | PARTIAL | PASS | 实测证据 | B:T06.indented-unmet-criterion、B:T07.invalid-index、I01 |
| C04 | test | PASS | PASS | 实测证据 | B:T05.real-failure、B:T05.build-failure、B:T05.zero、B:T05.all-skip、DC |
| C05 | build | PASS | PASS | 实测证据 | B:T05.real-failure、B:T05.build-failure、B:T05.zero、B:T05.all-skip、DC |
| C06 | verify | PARTIAL | PASS | 实测证据 | C:blank-verify、B:T10.actual-regression、B:T06.indented-unmet-criterion |
| C07 | start | PASS | PASS | 实测证据 | R:T04.race、R:T04.dependency |
| C08 | finish | PARTIAL | PASS | 实测证据 | I02、R:T11.postcommit-loss、R:T11.postcommit-intact、L |
| C09 | status | PASS | PASS | 实测证据 | DC、L |
| C10 | doctor | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| C11 | report | PARTIAL | PASS | 实测证据 | P:T08.private-contact、R:T08.tail、L。已结清的原 Run 与接续 Run 仍显示通用修复提示；状态、互链、收据及工作区均可独立判断。 |
| C12 | recover | PARTIAL | PASS | 实测证据 | R:T11.handoff、R:T11.postcommit-loss、L |
| M01 | 核心文件 | PASS | PASS | 实测证据 | D:T02.missing-template |
| M02 | Feature ID | PASS | PASS | 实测证据 | C:duplicate-feature、C:duplicate-decision、D:T02.invalid-feature-id、D:T02.invalid-decision-id |
| M03 | Decision ID | PASS | PASS | 实测证据 | C:duplicate-feature、C:duplicate-decision、D:T02.invalid-feature-id、D:T02.invalid-decision-id |
| M04 | 功能状态 | PASS | PASS | 实测证据 | D:T02.invalid-status、D:T02.dup-status |
| M05 | 必需字段 | PASS | PASS | 实测证据 | D:T02.invalid-status、D:T02.dup-status |
| M06 | 单任务 | PASS | PASS | 实测证据 | C:two-wip、B:T07.invalid-index |
| M07 | 功能依赖 | PASS | PASS | 实测证据 | D:T02.cycle、R:T02.bad-dep |
| M08 | 决策替代 | PASS | PASS | 实测证据 | D:T02.unpaired-decision、D:T02.missing-replacement |
| M09 | 关联路径 | PASS | PASS | 实测证据 | C:missing-ref |
| M10 | 功能完成 | FAIL | PASS | 实测证据 | I01、B:T06.indented-unmet-criterion、B:T06.missing-ac、C:candidate-suite |
| M11 | 验收证据 | PASS | PASS | 实测证据 | B:T06.no-evaluator、B:T06.attachment-tamper、B:T06.indented-unmet-criterion、H |
| M12 | 会话交接 | PASS | PASS | 实测证据 | C:invalid-handoff |
| M13 | Markdown 解析 | PASS | PASS | 实测证据 | B:T03.fence、B:T03.fenced-example |
| G01 | 核心文档及状态格式合法 | PARTIAL | PASS | 实测证据 | B:T06.indented-unmet-criterion、B:T07.invalid-index、I01 |
| G02 | 不存在违反单任务规则的暂存版本 | PASS | PASS | 实测证据 | C:two-wip、B:T07.invalid-index |
| G03 | 已完成任务具有合法验收证据 | PARTIAL | PASS | 实测证据 | B:T06.no-evaluator、B:T06.attachment-tamper、B:T06.indented-unmet-criterion、H |
| G04 | 执行必要的快速质量检查 | PASS | PASS | 实测证据 | D:T07.credential、D:T07.syntax、B:T07.invalid-index |
| G05 | 检查明显不应提交的敏感文件或内容 | PASS | PASS | 实测证据 | D:T07.credential、D:T07.syntax、B:T07.invalid-index |
| G06 | 检查失败时拒绝正常提交并保留现场 | PASS | PASS | 实测证据 | D:T07.credential、D:T07.syntax、B:T07.invalid-index |
| G07 | 检查实际暂存区，而不是被未暂存内容掩盖的工作区状态 | PASS | PASS | 实测证据 | B:T07.invalid-index、B:T07.delivery |
| E01 | 与明确的 Feature 及 Run 关联 | PASS | PASS | 实测证据 | J、B:T03.frozen-ac、B:T06.changed-candidate、H |
| E02 | 与具体的验收依据关联 | PASS | PASS | 实测证据 | J、B:T03.frozen-ac、B:T06.changed-candidate、H |
| E03 | 与实际被验证的候选版本关联 | PASS | PASS | 实测证据 | J、B:T03.frozen-ac、B:T06.changed-candidate、H |
| E04 | 保存实际执行的机器检查结果 | PASS | PASS | 实测证据 | B:T10.actual-regression、Q |
| E05 | 逐项对应完成条件 | FAIL | PASS | 实测证据 | I01、B:T06.indented-unmet-criterion、B:T06.missing-ac、C:candidate-suite |
| E06 | 明确验收方式、独立性及环境限制 | PASS | PASS | 实测证据 | B:T06.required-independent、B:T06.same-builder、B:T10.independent-issue |
| E07 | 必要附件真实存在且具有完整性保障 | PASS | PASS | 实测证据 | B:T06.attachment-missing、B:T06.attachment-tamper |
| E08 | 敏感信息及非必要草稿字段不进入持久证据 | PARTIAL | PARTIAL | 实测证据 | I03、P:T08.private-contact、B:T06.project-extra-fields。自动诊断投影、私有输入、已检查附件和收据通过；人工提交的任意自由文字仍依赖提交者先脱敏。 |
| E09 | 必要证据写入失败不得宣称完整通过 | PASS | PASS | 实测证据 | B:T06.evidence-write-failure、B:T06.retry-issuance |
| E10 | 新克隆能够读取并核实持久证据 | PASS | PASS | 实测证据 | B:T10.fresh-history、B:T10.next-feature-history、H |
| O01 | Python、Git 及必要环境 | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| O02 | Git 版本、分支及工作区状态 | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| O03 | Harness 配置及文档一致性 | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| O04 | Git Hooks 安装与启用情况 | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| O05 | 当前 Feature、Run、运行锁及异常状态 | PARTIAL | PARTIAL | 实测证据 | R:T11.dead-owner、B:T11.live-owner、L。实测父进程退出和活动拥有者保护。跨工具调用持续存在的 Agent 是否已退出仍须结合会话现场确认。 |
| O06 | 最近运行失败、验证缺口及异常退出 | PASS | PASS | 实测证据 | R:T08.field、R:T08.tail、R:T08.missing、I02 |
| O07 | 日志缺失、损坏或其他采集异常 | PASS | PASS | 实测证据 | R:T08.field、R:T08.tail、R:T08.missing、I02 |
| O08 | Codex 配置与实际观测情况 | PASS | PASS | 实测证据 | CB、CU、C:no-adapter-doctor |
| O09 | 已配置的产品环境及健康检查 | PASS | PASS | 实测证据 | DC、U:T08.configured-health |
| O10 | 必要证据位置及下一步诊断方向 | PASS | PASS | 实测证据 | R:T08.web、R:T08.web-tracked、P:T08.private-contact、L |
| A01 | 使用实际客户端支持的配置及事件格式 | PARTIAL | PASS | 实测证据 | CB、CU |
| A02 | 正确定位当前 Git 仓库及入口，包括从子目录启动 | PASS | PASS | 静态与实测 | R:T09.hooks、LI。子目录触发使用合成输入；真实回调单列 V49。 |
| A03 | 对 Hook 输入结构检查、最小化采集 | PASS | PASS | 静态与实测 | R:T09.hooks、LI。子目录触发使用合成输入；真实回调单列 V49。 |
| A04 | 明确关联 Session 与 Run | PASS | PASS | 实测证据 | CB、CU |
| A05 | 未绑定会话不得自动归属其他 Run | PASS | PASS | 实测证据 | CU、CB |
| A06 | 不因 Stop 自动完成任务或释放锁 | PASS | PASS | 实测证据 | CB |
| A07 | 不自动提升权限、修改全局配置或授予信任 | PASS | PASS | 静态与实测 | LI、C:existing-hooks-preserved、CB。检查 setup 和平台回调代码；复核实际已受信客户端，没有在验收中变更信任。 |
| A08 | 平台适配失败时通用核心仍可使用 | PASS | PASS | 实测证据 | C:no-adapter-check、C:no-adapter-doctor、R:T09.off |
| A09 | 明确报告未配置、未启用、未观测、采集异常等 | PASS | PASS | 实测证据 | C:no-adapter-check、C:no-adapter-doctor、R:T09.off |
| A10 | 不将模拟回调当作实际客户端证据 | PASS | PASS | 静态与实测 | OB、R:T09.hooks、CB |
| V01 | 空白模板初始化 | PASS | PASS | 实测证据 | DC、C:setup-no-tracked-drift、C:blank-verify。原样克隆带七项已结清维护记录，产品测试未配置；使用独立空白记录的夹具另证新产品流程。 |
| V02 | 重复执行 setup | PASS | PASS | 实测证据 | DC、C:setup-no-tracked-drift、C:blank-verify。原样克隆带七项已结清维护记录，产品测试未配置；使用独立空白记录的夹具另证新产品流程。 |
| V03 | 产品测试尚未配置 | PASS | PASS | 实测证据 | DC、C:setup-no-tracked-drift、C:blank-verify。原样克隆带七项已结清维护记录，产品测试未配置；使用独立空白记录的夹具另证新产品流程。 |
| V04 | 按模板新增决策 | PASS | PASS | 实测证据 | C:valid-records、C:missing-ref、R:T02.bad-time |
| V05 | 新增功能及关联需求 | PASS | PASS | 实测证据 | C:valid-records、C:missing-ref、R:T02.bad-time |
| V06 | Markdown 示例包含假 ID、状态等 | PASS | PASS | 实测证据 | B:T03.fence、B:T03.fenced-example |
| V07 | 真实需求中的代码示例变化 | PASS | PASS | 实测证据 | B:T03.fence、B:T03.fenced-example |
| V08 | 追加历史工作日志 | PARTIAL | PASS | 实测证据 | I05、R:T02.append、R:T02.history-loss |
| V09 | 交接任务结束 | PASS | PASS | 静态与实测 | HO、C:invalid-handoff、R:T11.handoff、J |
| V10 | 两个进行中的 Feature | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| V11 | 两个进程同时启动任务 | PASS | PASS | 实测证据 | C:two-wip、R:T04.race、R:T04.dependency |
| V12 | 用户原有未提交改动 | PASS | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| V13 | 功能依赖未满足 | PASS | PASS | 实测证据 | R:T04.dependency |
| V14 | 任务验证失败 | PASS | PASS | 实测证据 | R:T05.failure、R:T05.success、L |
| V15 | 外部阻塞后切换任务 | PASS | PASS | 实测证据 | X:T11.checkpoint、X:T11.blocked-retention |
| V16 | Agent 异常退出 | PARTIAL | PARTIAL | 实测证据 | R:T11.dead-owner、B:T11.live-owner、L。实测父进程退出和活动拥有者保护。跨工具调用持续存在的 Agent 是否已退出仍须结合会话现场确认。 |
| V17 | 已提交但未释放锁时退出 | PARTIAL | PASS | 实测证据 | I02、R:T11.postcommit-loss、R:T11.postcommit-intact、L |
| V18 | 正常会话切换 | PASS | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| V19 | 原占用者仍在工作 | PARTIAL | PARTIAL | 实测证据 | R:T11.dead-owner、B:T11.live-owner、L。实测父进程退出和活动拥有者保护。跨工具调用持续存在的 Agent 是否已退出仍须结合会话现场确认。 |
| V20 | 实际测试失败 | PASS | PASS | 实测证据 | B:T05.real-failure-issuance |
| V21 | 未满足全部完成条件 | FAIL | PASS | 实测证据 | I01、B:T06.indented-unmet-criterion、B:T06.missing-ac、C:candidate-suite |
| V22 | 缺少必要独立验收 | PASS | PASS | 实测证据 | B:T06.required-independent、B:T06.same-builder、B:T10.independent-issue |
| V23 | 候选通过后再次修改 | PASS | PASS | 实测证据 | B:T03.fenced-example、B:T06.changed-candidate |
| V24 | 验收附件不存在 | PASS | PASS | 实测证据 | B:T06.attachment-missing、B:T06.attachment-tamper |
| V25 | 验收附件内容变化 | PASS | PASS | 实测证据 | B:T06.attachment-missing、B:T06.attachment-tamper |
| V26 | 必要证据写入失败 | PASS | PASS | 实测证据 | B:T06.evidence-write-failure、B:T06.retry-issuance |
| V27 | 评估含无关草稿字段 | PASS | PASS | 实测证据 | B:T06.project-extra-fields |
| V28 | 新克隆查询历史验收证据 | PASS | PASS | 实测证据 | B:T10.fresh-history、B:T10.next-feature-history、H |
| V29 | 正常新增后续功能 | PASS | PASS | 实测证据 | B:T10.fresh-history、B:T10.next-feature-history、H |
| V30 | Harness 质量机制被修改 | PASS | PASS | 实测证据 | B:T10.actual-regression、B:T10.self-review-rejected、B:T10.independent-issue、B:T10.authorized-closure |
| V31 | Git Hooks 正常启用 | PASS | PASS | 实测证据 | B:T07.invalid-index、B:T07.delivery |
| V32 | 非法功能状态进入暂存区 | PASS | PASS | 实测证据 | B:T07.invalid-index、B:T07.delivery |
| V33 | 暂存区错误、工作区正确 | PASS | PASS | 实测证据 | B:T07.invalid-index、B:T07.delivery |
| V34 | 用户已有其他 Hooks | PASS | PASS | 实测证据 | B:T07.keep-user-hooks、C:existing-hooks-preserved |
| V35 | 正常保存未验证断点 | PASS | PASS | 实测证据 | X:T11.checkpoint、X:T11.blocked-retention |
| V36 | 正常交付 | PARTIAL | PASS | 实测证据 | J、B:T07.delivery、B:T06.indented-unmet-criterion |
| V37 | Hooks 未启用或配置异常 | PASS | PASS | 实测证据 | DC、C:existing-hooks-doctor、U:T08.configured-health |
| V38 | 命令正常执行 | PASS | PASS | 实测证据 | R:T05.success、R:T05.failure、J |
| V39 | 命令实际失败 | PARTIAL | PASS | 实测证据 | R:T08.web、R:T08.web-tracked、P:T08.private-contact、L |
| V40 | 外部终止开发进程 | PASS | PASS | 实测证据 | R:T05.deadline、B:T05.interrupt。验证进程实际可停止；内置超时单独记录。 |
| V41 | 整份运行日志丢失 | PASS | PASS | 实测证据 | R:T08.field、R:T08.tail、R:T08.missing、I02 |
| V42 | JSONL 出现损坏尾部 | PASS | PASS | 实测证据 | R:T08.field、R:T08.tail、R:T08.missing、I02 |
| V43 | 日志出现敏感信息 | FAIL | PASS | 实测证据 | P:T08.private-contact、R:T08.web、R:T08.web-tracked、I03 |
| V44 | 运行记录超限 | PASS | PASS | 实测证据 | R:T08.capacity、I02 |
| V45 | 清理过期 Run | PASS | PASS | 实测证据 | R:T08.active-clean、U:T08.closed-clean、X:T11.blocked-retention |
| V46 | 新会话查询失败 Run | PASS | PASS | 实测证据 | L、Q |
| V47 | 产品健康检查尚未配置 | PASS | PASS | 实测证据 | DC、U:T08.configured-health |
| V48 | 模拟受支持 Hook 事件 | PASS | PASS | 静态与实测 | R:T09.hooks、LI。子目录触发使用合成输入；真实回调单列 V49。 |
| V49 | 真实 Codex 会话触发事件 | UNVERIFIED | PASS | 实测证据 | CB、CU |
| V50 | 未绑定 Session | PASS | PASS | 实测证据 | CU、CB |
| V51 | Stop 事件发生 | PASS | PASS | 实测证据 | CB |
| V52 | Hook 未获信任或未生效 | PARTIAL | PARTIAL | 实测证据 | C:no-adapter-doctor、R:T09.off、CB。已验证无适配器和已受信两端；未撤销本机信任以触发实际拒绝回调。 |
| V53 | 平台适配完全不可用 | PASS | PASS | 实测证据 | C:no-adapter-check、C:no-adapter-doctor、R:T09.off |
| V54 | 普通开发发现 Harness 问题 | PARTIAL | PARTIAL | 静态与实测 | PR、R:T10.ordinary、B:T10.core-commit-without-run。普通任务的禁止越权变更已实测，专门的新 Agent 提案环节未另行演练。 |
| V55 | 获授权修改质量机制 | PASS | PASS | 实测证据 | B:T10.actual-regression、B:T10.self-review-rejected、B:T10.independent-issue、B:T10.authorized-closure |
| V56 | 新 Agent 从仓库接续 | PASS | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| V57 | 非技术用户提出新功能 | PASS | PASS | 实测证据 | J。订阅业务从需求起由 Agent 自行完成两次交付。夹具复用既有业务实现，本用例只验收工程流程。 |
| V58 | 用户要求自行诊断 | PARTIAL | PASS | 实测证据 | L、I06、B:T11.owner-exited-postcommit |
| V59 | 使用另一种技术栈初始化 | PASS | PASS | 实测证据 | C:node-pass、C:node-fail、J |
| V60 | 检查仓库复杂度 | PARTIAL | PASS | 静态与实测 | PR、EV、COST、I07。限定本地小项目。固定口径实测，新增三项维护工具，核心有效行增加 15.98%。原审计未测大仓，当前也不外推大仓表现。 |

## 证据索引

“Git”引用按上述提交读取。B、C、D、K、P、R、U、X 的冒号后是结果文件内的实际断言编号。其他缩写对应具体来源或独立报告。

- `C`　FINAL-COMMON/common.json
- `R`　FINAL-COMMON/reverse.json
- `D`　FINAL-COMMON/docchecks.json
- `K`　FINAL-COMMON/core_only.json
- `U`　FINAL-COMMON/retention.json
- `X`　FINAL-COMMON/extra.json
- `P`　FINAL-COMMON/privacy.json
- `B`　paired-9d41ba9/summary.json
- `J`　journey-9d41ba9/journey-summary.json
- `L`　journey-9d41ba9/cold-summary.json
- `Q`　journey-9d41ba9/cold-external.json
- `CB`　live-release.json + final-independent-prereqs.json
- `CU`　live-unbound.json（较早实机） + FINAL-COMMON/reverse.json（最终候选 T09.hooks）
- `COST`　rc-metrics.json + final-independent-prereqs.json
- `DC`　matrix-9d41ba9/direct.json
- `H`　FINAL-COMMON/history.json
- `AG`　Git 9d41ba93:AGENTS.md
- `PR`　Git 9d41ba93:.harness/principles.md（原条文保留，M-001 增补五行）
- `OB`　Git 9d41ba93:.harness/observability.md
- `PD`　Git 9d41ba93:docs/product.md
- `AR`　Git 9d41ba93:docs/architecture.md
- `DE`　Git 9d41ba93:docs/decision.md
- `HO`　Git 9d41ba93:docs/session-handoff.md
- `CL`　Git 9d41ba93:docs/clean-state.md
- `RQ`　Git 9d41ba93:docs/requirements/template.md
- `AT`　Git 9d41ba93:tests/acceptance/template.md
- `RM`　Git 9d41ba93:README.md
- `IG`　Git 9d41ba93:.gitignore
- `FL`　Git 9d41ba93:docs/feature-list.md
- `PG`　Git 9d41ba93:docs/progress.md
- `LI`　Git 9d41ba93:.harness/harness.py (hooks@20, setup@27, codex_event@75)
- `LM`　Git 9d41ba93:.harness/tools/repository.py (records@132, plan@247)
- `EV`　Git 9d41ba93:.harness/tools/evidence.py (approved_plan@44, precommit@230, check_receipt@167)
- `RT`　Git 9d41ba93:.harness/tools/runtime.py (diagnostic@220, alive@99, recovery_event@193)
- `PY`　Git 9d41ba93: 四个核心 Python 文件的 import 检查
- `ED`　Git 9d41ba93:.harness/evaluation.md
- `I01`　Git 9d41ba93:tests/evidence/F-001/R-52e2a3776d7048b7/independent-checks.json
- `I04`　Git 9d41ba93:tests/evidence/F-002/R-6e8d26d338164456/independent-checks.json
- `I02`　Git 9d41ba93:tests/evidence/F-003/R-26f51e1454bb40c4/independent-checks.json
- `I03`　Git 9d41ba93:tests/evidence/F-004/R-28f4a3b172a44409/independent-checks.json
- `I05`　Git 9d41ba93:tests/evidence/F-005/R-a7b4e6522b46471a/independent-checks.json
- `I06`　Git 9d41ba93:tests/evidence/F-006/R-c8228150f3144bc0/independent-checks.json
- `I07`　Git 9d41ba93:tests/evidence/F-007/R-739e30d604af4749/independent-checks.json
