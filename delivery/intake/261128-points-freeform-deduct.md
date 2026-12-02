---
changeId: 261128-points-freeform-deduct
sources:
  humanVerbatim:
    - "现在就直接修，还有一个问题，刚刚说 兑换铅笔扣5分，但是没有扣呀"
    - "减分也要孩子能做，现在就该，另外左键值可以才成 说话.双击详"
    - "我们不要兑换库的概念了，任意东西都可以作为兑换，孩子说兑换什么扣积分 就执行扣，"
    - "为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线"
    - "没问题，你triage开始做吧，"
    - "启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话"
  refs:
    - "真机事故 KPLOG000 2026-11-26 21:19:00-21:19:37（ASR「兑换铅笔扣五积分」→ OpenClaw 产 control/redeem_points points=5 两次 → front 两次 rejected）"
    - "front 拒绝日志逐字：points_intent rejected corr_id=2e697fc1… action=redeem_points detail=redeem_points only accepts the active target value 100, got 5（21:19:04 与 21:19:35 两条）"
    - "docs/requirements.md:719 S-F6.3 AC3（human 拍板「只认目标分值」，本批反转）"
    - "docs/requirements.md:725 S-F6.3 补充规则反转句①（惩罚性扣分/语音删除/加分护栏 第一版不做，human 批示）"
    - "docs/requirements.md:742 S-F6.4 补充规则反转句②（惩罚性扣分的门对所有通道关闭）"
    - "docs/contracts/interface-contract.md:244 §1.4 redeem_points 行 / :246 表后段两型 / :258 §1.5.3 / :262 §1.5.7 / :267 §1.6"
    - "server/gateway/front/front_app.py:1069-1073（缺陷1 拒绝静默）与 :1081-1100（dedup 已有语音注入链，可复用）"
    - "server/gateway/points.py:623-628（目标锁判据，本批随 redeem_points 退役而消失）"
    - "server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68（缺陷2：已明写「不宣称已记账/已兑换成功」而 live 未遵循）"
    - "docs/debt/tech/TECH-261024-overlay-close-speaking-no-session-end（已归档，同一需求锚「结束会话回原页」的前半批）"
    - "delivery/intake/261124-preset-points-config.md（在途前置批，merge order 约束）"
    - "delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md（已 landed ec195ec5；本批不回退）"
    - "本批已先行直修的两件（不在本 spine 范围，仅记关联）：commit 32534a67 语音轮结束回落原页、commit 8c8cf303 P3 左键帽「说话·双击详」"
faceMap:
  requirements: 动（档 2 结构性 + 触 UI，human 2026-11-27 明示豁免出图与看图终拍）。改动行：:642 F6 引言（目标从门禁语义改为储蓄激励）/ :646 线框清单行补「扣分确认复用 WF-F2-05 同族、不另画新框」（= Q-D 不出图的依据载体）/ :664-677 WF-F6-02 补小额扣分示例 / 新增 WF-F6-03 扣分确认弹窗线框 / :686 S-F6.1 AC3 **保留并强化**（进度线是储蓄激励可视化、非兑换资格门）/ :688 AC5 补交叉引用 / :689 AC6 话术示例 / :702 S-F6.2 AC2「加分与兑换」→「加分与扣分」/ :704 AC4 尾句改余额封顶 / :712+:714 S-F6.3 标题与叙述「兑换」→「扣分」/ :717 AC1 重写（动作词「扣」二义消解）/ :719 **AC3 整条重写**（删目标锁 + **删反例「目标 100 说扣20分→拒答」，新语义下该句必须落账**＝本批最易漏的判据反转 + 新护栏三件）/ :720 **AC4 整条重写**（扣分即时生效 + 设备端确认弹窗 + 确认后跳积分本页）/ :721 AC5 扣分侧同型 / :722 AC6 措辞 / :725 **反转句①三件分别处置**（惩罚性扣分改为做 / 语音删除仍不做 / 加分护栏仍不做）/ :731 S-F6.4 叙述只删「和兑换」/ :734 AC1 QQ 扣分同构 + QQ 侧不设确认弹窗 / :738 AC5 事件枚举 / :742 **反转句②删除** / :755+:758 S-F6.5 AC5 与补充规则删「兑换门槛联动」半句、三条既有规则收敛为两条 / §2.3 :141-143 间新增「P3 · 扣分确认子态」矩阵行 / :157 破坏性动作口径「住两处」→「住三处」并写明两点差异（触发源 = 云端薄意图；归类 = **写前确认**，不是破坏性动作）/ :71 §2.2 键帽条覆盖层枚举加「扣分确认」（不新增独立状态行）/ :820 NFR-OFF-1 / :840 NFR-PERF-4 重写为两段软时延（不新增阈值语义）/ :898 §8 新增**规则级**砍除行（兑换金额门禁 + redeem_points 动作）/ :929 之上 §9 追加 v1.73 行（一批一版；v1.72 行不动）。**需求面「兑换」全文 25 处须逐处交代保留或改写**（reviewer 查 3 输入）。glossary :15「激活目标」补「不再作为任何写入门禁」、:16「账本分录」「加/兑」→「加/扣」，写者 = 主线程（不在 story-author 写域）。
  architecture: 动（清单较宽读大幅收窄）。:103 §2.4 原则3 保留「目标配置不变量」+ 补扣分护栏与 pending 意图属 gateway 可机判执行层 / :153 NFR-PERF-4 两段软时延 / :157 NFR-OFF-1 措辞 / :181 §5.1.1 points_page 职责**追加**确认覆盖层子态（进度线/分页/RAM 缓存三项职责保留）/ :182 view 路由 9→10 / :187 MCP 工具面 10 view + points_confirm 属前台覆盖层演出帧、不属 restore / :198 §5.1.2 front 行追加确认环六步职责 + 拒绝/超时沿必须注入语音 + bootstrap 不恢复 pending / :200 display_schema 10 view + 来源门禁 + 动作枚举 / :207 points.py 行**全段保留（含 ADR-020 合并单源句）**，只追加护栏单源与结构化拒绝回执 / :208 QQ skill 追加 deduct 子命令（目标配置三子命令保留）/ :238 §5.2 ⑥A **重写为确认环链路** + 拒绝/超时沿可见（现状⑥A 拒绝沿在架构面是空白 = 缺陷1 能存活的架构级原因）/ :239 ⑥B QQ 侧扣分 + 不走确认环 / :240 ⑥C 补「bootstrap 不恢复 pending」/ :243 ⑥ 尾段拒绝口径 / :282 §5.3.3 **保留 261125 那条** + 新增本批部署序条（先烧板后部署云端、同窗切换、无需 state 备份）/ :299 渲染缓存追加 pending command_id（易失） / :338 §5.5.4 points-home 四态不动 + 新增 points-deduct-confirm（复用 points-delete-confirm 同族布局坐标，**V9 指针不升版**）/ :350 §5.5.5 十选一 + 两类薄意图改 add/deduct + 判据边界 + 不预宣强化 / :396-399 §6.5 第2条补扣分同族 + **新增第4条确认环 pending 意图** / :466 §7 接口指针 / §12 追加 changeId 行 / 头部 frozen 指针 v1.72→v1.73。**ADR 立两条**：ADR-021（目标与兑换门禁解绑、redeem_points 退役、反转两条 human 批示的记账、accepted residual = 孩子可自行扣到 0 且加分侧仍无上限、ADR-020 不加 superseded 只按 ADR-014 amend 先例补一句）+ ADR-022（扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」写确认环；含为何不用语音二次确认、为何设备只回传 command_id 不回传数值、**为何用新 view 而非复用 control**、三沿降级口径、三个先例关系）。
  contract: 动——**纯加法 + 一处云端动作退役，零 breaking 减法**（与宽读版结论相反）。四分类 = ACCOMPANIES_SPEC_CHANGE（五值分的是 spec↔契约关系而非 diff 方向；今日 spec 与契约完全一致，本批是 human 主动反转方向，非 drift；设计尚未批准故非 CONTRACT_CHANGE_REQUIRED；先例 261103 与 261125 同判）。精确 diff：:192 §1.3⑦ **target 四键与示例全部保留**，只改两半句（删「与兑换门槛…云端兑换校验」、delta 负数语义改「扣分（含孩子说的兑换名目）」）/ :196 生产纪律「负余额只能来自删除重算」**逐字保留** + 补 balance_after 为 front 只读预览值不落账 / §1.3 **新增 ⑨ points_confirm**（command_id/points/reason/balance_after/timeout_sec，全部 front 只读计算、模型不得生成任何字段；前台覆盖层演出帧、不属 restore；省略整帧 = 无确认环、向后兼容）/ :246 §1.4 **删 redeem_points 行、新增 deduct_points 行**（front 截获→建 command_id→下发确认帧→**收到设备回执后**才交 points.py 执行；缺事由/超余额/非正整数拒绝且不写账、**拒绝必须以语音可见**）/ :248 表后段**计数与两型分类学不动**（截获执行类成员 redeem→deduct）+ 补「points_confirm 不是 control 动作，是 front 自推演出帧：self_push 放行、relay 恒拒」/ :258 §1.5.3 白名单 **9→10（本批反转「零扩」句）** + 动作枚举 + points_confirm 来源门禁与 self_push 放行 / :262 §1.5.7 动作枚举 + **补两句**（结构化拒绝回执由执行器单源、front 只装配话术不算数值；front 持 pending、**设备只回传 command_id 与决定不回传数值**）/ :267 §1.6 view 枚举 10 + 完整扣分句只发 deduct_points（points,reason 两键） + 不得生成 points_confirm 任何字段 + 「不得宣称已记账/兑换成功」扩为含扣分与**不得代替设备宣布确认结果** / §四 **新增 kidpal_points_confirm**（command_id 只能取 front 下发过的值、设备不造 id，沿 :359；按本连接权威校验 pending，沿 :358；单向通知、落账结果由 points_home 帧承载隐式 ack）/ §1.3 末与 §四末各追加一条变更记录段（既有七段全保留）。redeem_points 退役处置 = 契约表行删除 + front 保留**一个版本**显式拒绝 + 语音说明（不静默、不当 deduct 执行）。**冻结验收反转 2 条须显式申报**（先例 261115 批形态）。
  implementation: 动——**③ 拆包 N=2**（W1 云端 / W2 固件，文件面 server 树与 firmware 树零交集，可两 Pod 并行）。落点 = delivery/workstreams/261128-points-freeform-deduct/ 下的 PROPOSAL.md 与 review.md，human 触点② 盖 FROZEN → portfolio-planner 拆包。riskTier **high**（从宽读版的 critical 降回：契约变更是 additive 非 breaking、零迁移、零删数）；rigor full（两包均是，lite 不适用）；sourceType proposal（decisionCoverage 必填不豁免）；gateProfile = contract-drift/state-machine/security/ai-cost-audit/test-quality/evidence-integrity/docs-sync（不含 migration/notification/real-db）。spike-first **未命中**（新子系统/新外部依赖/新数据迁移三问全否；确认环三个先例齐备 = char view 与提醒弹窗的覆盖层演出 + alert 渲染即回执 + pending_stop 10 秒巡检），但 rationale 须含强化句：确认环是本仓首个 front 持有 pending 跨设备往返的写确认环，host 假设备验不出真机 WS 时序 → 该往返列为 W2 真机轮第一取证项（消费端可观测）。**redeem_points census = 125 处 / 19 活文件，须按 A 类真退役（估 10–20 处）/ B 类换造数手段（占多数，断言语义等价保留）/ C 类文字刷新 三类处置**，W1 的 1g 前置技术评估必须产出逐行 census（形态比照 261125 批 PROPOSAL §3.2）。
  governance: 不动（窄读复核结论不变）。.claude/scripts/ 38 个脚本 + verify-gates.json + hooks/ 无任何一处硬编 view 基数、view 名清单、control action 名或 story 编号表（spec-anchor-check.mjs 按锚行动态解析；brief-inputs.mjs 的契约 wire 节常量只列节号，本批新上行消息正落 §四，无需改常量）。故白名单 9→10、新增 UI 锚 points-deduct-confirm、S-F6.5 保留、redeem_points 退役均不触任何 gate 或登记表。唯一 governance-adjacent = Q-D 跳过出图使 requirement-change.md:58 的 UI-ready 文句判据「frozen 页图在位」半条字面不满足，但该判据**无机器牙**（全域 grep uiReady/UI_DESIGN_VERSIONS/shoot_design 于 .claude/scripts+verify-gates+hooks 零命中）→ 处置 = planner launch 预检按 §9 v1.73 依据列的 human 豁免记录放行 + pod-events 记 friction，**不立 ARQ**（无真实机器阻塞，立条目是给不存在的牙记账）。
facePlan:
  - "步骤0 主线程记账（本会话）：落本 spine；**261124 spine 保持 in-flight、REQ-261126 与 TECH-261126 两条 debt 保持 live、ec195ec5 不回退、261125 review 制品不改写**（宽读轮未执行任何记账动作，无脏状态需清理）。"
  - "步骤1 前置批 261124 实现面分档与 launch（architect 已裁：② 单包 Full / high / full / sourceType=proposal，落 delivery/taskpackages/<id>/plan.md）。与本批是 **merge order 约束而非设计依赖**——两批同改 server/gateway/points.py 与同三份 deploy prompt 文件，且 261124 会把 AGENTS.md:66 的 redeem 示例与 SKILL.md:160 预置清单刷成 100 分、而本批随后删除 redeem 动作，**顺序颠倒会让 261124 去刷一个即将被删的动作** → 261124 必须先合并先部署。本批 W1 的 changeManifest 基线 = 261124 落地后的 points.py 形状。**部署与真机轮不共享**（窄读复核撤回宽读版结论）：261124 零固件改动、独立部署只需云端重启、风险最低且能立即清掉线上临时目标「游乐场 100 分」；其 live 收口是 architecture.md:282 明定「三项齐备」，拆窗口会让收口证据悬置。"
  - "步骤2 需求面 /requirement-change 档 2 + 触 UI（Q-D 豁免出图与看图终拍）：story-author 盘上 updating 起草（含牵连面清单标「触 UI」+ 新增 WF-F6-03 线框 + 「兑换」25 处逐处交代）→ architect 可行性三件（**已由 triage 三轮探测产出，免派**，免派事由记 §9 v1.73 依据列）→ uiux-author 生成模式**只产 brief 升版 + 出图规格单**（主线程不执行 shoot_design.mjs、无 PNG 落 docs/ui/、UI-DESIGN-VERSIONS.md current 指针不升版）→ requirement-reviewer **五查**（第五查对照规格单与 WF-F6-03 线框而非 PNG；dispatch 输入须显式写明本批 human 豁免出图）→ human 终拍（不看图）→ 主线程翻 frozen v1.73 + §9 行 + 回填 anchors.req。三条新规则须在起草时写清：R1 确认覆盖层压在语音轮演出之上、**确认提示语由 front 注入不由模型文本承载**；R2 确认环收口后语音轮按既有规则**回落原页**（= commit 32534a67 的回归 canary，必须进 W2 验收断言）；R3 弹窗覆盖在当前页之上、确认后才跳积分本页、取消/超时停留原页。"
  - "步骤3 架构+契约面 /arch-change 主路径 Track B（轻路径判据①③双否；方向已收敛不进 Track A）：architect 起草 PROPOSAL（T 集 + 契约包三节 + ADR-021/022 草案 + view 基数 census 7 处活文档 + redeem 三类 census + 冻结验收反转 2 条显式申报）→ architect-reviewer 四查 + 四分类确认 → 主线程凭 GREEN 标 FROZEN → packet-bound 落地（landing-summary 结构两件 + landing-manifest 围栏块）→ landing-verifier 出 PASS verdict（pre-merge-escalation-gate.mjs 三件联立）→ 前置升级闸 → 合并 → 回填 anchors.arch/anchors.contract。起草可与步骤2 并行（不同文件），但 PROPOSAL 的行为权威必须引 frozen v1.73 → **落地在步骤2 之后**。"
  - "步骤4 实现面 ③ 拆包：主线程建 delivery/workstreams/261128-points-freeform-deduct/（设计权威落家）→ architect 出 review.md（findings + sign-off）→ human 触点② 盖 FROZEN（作者≠判官）→ portfolio-planner 拆 2 包四件套 → 门1 architect 轻量 checklist review → human 过目切法 → 逐包 planner /build-feature。**launch 硬前置**：anchors.req/arch/contract 三件齐（change-intake.md:79 + requirement-change.md:58 updating 态不得被引用）；**W1 另加一条本批特有前置 = 261124 实现包已合并**。"
  - "步骤5 live 部署与收口：**先烧固件（W2）→ 后部署云端（W1）→ prompt 三面与云端同窗铺放 + md5 核验 → 真机端到端轮**。四格中间态分析：F_new+S_old 零回归安全（新固件认识 points_confirm 但旧 front 永不发；points_home 形状未变，积分页与进度线完全正常）；F_old+S_new 安全但体验劣化（旧固件 view_router UNKNOWN 拒收 → 弹窗不出现 → pending 超时不扣分 fail-safe，但孩子「说了扣分却什么都没发生」= 缺陷1 翻版）→ **由部署序排除**。窄读下两格都 fail-safe，故部署序是**强推荐而非硬约束**（宽读版那条「旧固件整帧拒收」的硬回归不存在，points_page.c:672-677 的 target 必带校验保持原样、无需过渡容忍代码）。无需 state 备份（形状零变化）。设备不在手边时：云端可合并 main 但不部署 live。合并 ≠ 部署，live 门只认 live 证据。"
anchors:
  req: "docs/requirements.md §9 v1.73 行（2026-11-28 frozen，头部状态行 `frozen · v1.73 · 2026-11-28` 在位）——目标与兑换门禁解绑：S-F6.3 改名「设备语音记账与扣分」，AC1 消解「扣」二义，**AC3 整条重写**（删「只认激活目标分值」门禁与反例「目标 100 说扣20分→温和拒答」并反转为照扣，改三条护栏：单笔 ≤ 当前余额 / 事由必填 / 任何拒绝不得静默），**AC4 整条重写**（扣分即时生效 + 设备端确认弹窗 + 落点两支：确认→跳积分本页、取消·超时→回发起页）；S-F6.1 AC3 **保留并强化**（进度线是储蓄激励可视化、不是兑换资格门）；S-F6.2 AC2/AC4 改扣分口径；S-F6.4 AC1 QQ 同开且不设确认弹窗、AC5 事件枚举、补充规则反转句②；**S-F6.5 整条不退役**，只删 AC5 与补充规则的「兑换门槛」联动半句、三条既有规则收敛为两条；新增 WF-F6-03 扣分确认弹窗线框 + §2.3 矩阵「P3 · 扣分确认子态」行 + `:158` 注记「住三处」与两点差异；§2.2 键帽条覆盖层枚举加「扣分确认」；NFR-OFF-1 / NFR-PERF-4（两段软时延）；§8 规则级砍除行（兑换金额门禁 + 契约 redeem_points 动作）。流程留痕 = §9 v1.73 依据列（story-author 盘上起草 → architect 可行性三件**免派**，载体 = 本 spine 的 design.md §8，🟡 无 🔴 → uiux-author 仅产 brief §9 出图规格单 → requirement-reviewer **五查 PASS / GREEN 零必改项** → human 终拍以**预授权 + 前序白话对齐**方式行使、未逐字看稿，已如实记；触 UI 的「出图 + 看图终拍」两步经 human 明示豁免，档 2 其余流程一步未减）；spec-anchor-check 绿（20 stories / 44 anchor lines / design 仍 v9 未升版）。**docs/glossary.md** 同批由主线程改三词条：`:15`「激活目标」补「不再作为任何写入门禁」、`:16`「账本分录」「加/兑」→「加/扣」、`:19`「记录语境」P3→P4（档 0 勘误，见 openQ q16）。**docs/ui/UIUX-DESIGN-BRIEF.md** 新增 §9 出图规格单（纯新增 103 行、零删改；`UI-DESIGN-VERSIONS.md` 的 current 指针未动、无 PNG、未建 v10）。"
  arch: "docs/architecture.md §12 changeId 行 `261128-arch-review-points-freeform-deduct`（2026-11-28 landed，提交 7e27fc63 / tree 982ee968）——§2.4 原则3 扣分护栏与 pending 归属 / §4 两条 NFR 映射 / §5.1.1 三行（points_page 职责追加确认覆盖层子态、view 路由 9→10、MCP 工具面 10 view）/ §5.1.2 四行（front 确认环六步职责 + 拒绝沿必须注入语音 + bootstrap 不恢复 pending；display_schema 来源门禁；points.py 结构化拒绝回执；QQ skill deduct 子命令）/ §5.2 场景⑥A 重写为确认环链路并**填补拒绝沿的架构级空白**（缺陷1 能长期存活的根因）+ ⑥B QQ 不走确认环 + ⑥C 不恢复 pending / §5.3.3 新增本批部署序条（先烧固件→后部署云端→prompt 三面同窗 + md5 核验）/ §5.4 渲染缓存追加易失 pending command_id / §5.5.4 新增 points-deduct-confirm（points-home 四态不动、**V9 指针未升版**）/ §5.5.5 十选一 + 两类薄意图 add/deduct + 不预宣强化 / §6.5 新增第 4 条确认环 pending 意图 / §7 接口指针 / 头部 frozen 指针 v1.72→v1.73。**ADR 新增两条**：ADR-021（目标与兑换门禁解绑、redeem_points 退役、反转两条 human 批示的记账、accepted residual = 孩子可自行扣到 0 且加分侧仍无上限）+ ADR-022（扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」写确认环；含为何用新 view 而非复用 control）；**ADR-020 不加 superseded**，按 ADR-014 amend 先例补注记，`^## ADR-` 20→22、既有 20 条零改写（numstat 17 增 / 0 删）。**R1 F1 两处失真从句对账已落**：`:242`（§5.2 ⑥E）补「目标分值不再是写入门禁，ADR-021」、`:309`（§5.4 尾段，原件 `:308`，因 T6 在 §5.3.3 插 bullet 位移 1 行）「兑换门槛」→「进度线刻度」，261125 行为句逐字保全（守恒抽样 7 条全在）。**ec195ec5 不回退**（该提交 15 文件全在 docs/delivery/debt、零实现面代码）。制品 = delivery/review/261128-arch-review-points-freeform-deduct/（FROZEN v1.1 PROPOSAL 1772 行 + R1 BLOCK(F1)/R2 GREEN + architect-landing-summary + landing-edits.json 47 条 + landing-verdict PASS）；主路径 Track B，packet-bound。"
  contract: "**ACCOMPANIES_SPEC_CHANGE**（architect-reviewer R1 独立裁、R2 维持；次分类不需要）——同批随架构原子落，提交 7e27fc63；review id 261128-arch-review-points-freeform-deduct。**纯加法 + 一处云端动作退役、零 breaking 减法**：§1.3⑦ `target` 四键与示例载荷**逐字保留**（窄读裁定：奖励库与进度线不废），只改门禁那半句与 delta 负数语义（负数 = 扣分，含孩子说的兑换名目）；`:196` 生产纪律「负余额只能来自删除重算」逐字保留；**新增 §1.3⑨ points_confirm**（command_id/points/reason/balance_after/timeout_sec，全部 front 只读计算、模型不得生成任何字段；balance_after 为预览值不落账；省略整帧 = 无确认环、向后兼容）；§1.4 **删 redeem_points 行、新增 deduct_points 行**（front 截获→建 command_id→下发确认帧→**收到设备回执后**才交 points.py 执行；拒绝必须以语音可见）；表后段「四个网关决定类动作分两型」**计数与分类学不动**、只换成员；§1.5.3 白名单 **9→10**（反转既有「零扩」句）+ points_confirm 仅 front 自推、self_push 放行 relay 恒拒；§1.5.7 补结构化拒绝回执由执行器单源 + 「设备只回传 command_id 与决定、不回传数值」防伪造；§1.6 view 枚举 10 + 扣分句只发 deduct_points{points,reason} + **不得宣称已记账/扣分/兑换成功、不得代替设备宣布确认结果**（缺陷2 的契约面承载）；**§四新增 kidpal_points_confirm**（设备不造 id、按本连接权威校验 pending、单向通知、落账结果由 points_home 承载隐式 ack）；§四 kidpal_session_ctx / kidpal_points_delete / kidpal_points_page **零改动**。契约变更记录段 14→**16** 条（既有全保留）。落地后计数：contract 380→397 行 / +24−7 / after sha256 ce13e13a…1367、`progress` 全文命中 **0**（钉死宽读轮把固件 host seam 字段误报为 wire 字段的错误）、json 围栏 12 / 可解析 10 / 失败集合仍 [1,2]、redeem_points 残留恰 7 行（2 历史记录段 + 5 退役声明）。**冻结验收反转 2 条已非静默申报**（server/acceptance/test_points_e2e_spike.acceptance.py:798 与 server/tests/test_points_spike_units.py:526 的白名单基数 9→10）：授权载体三处并存 = 本批契约变更记录段答「为什么反转」+ 待建 workstream PROPOSAL §3.1 答「授权哪个包改」+ W1 plan.md 答「本包怎么改」；**本批文档面未改任何验收文件**，反转由实现面 W1 执行。**合并闸三件联立已齐**：pre-merge-escalation-gate.mjs 实测 PASS（kind=gov，「无例外命中，可交给 merge-driver」）；§7 verdict token 序列经闸内同一正则逐行实跑 = [BLOCK(L1679), GREEN(L1722)]，**末 token = GREEN**（261125 批曾因 R2 写 verdict: PASS 致 isGreenVerdict=false 恒 BLOCK，本批不重演）。**本地 main 合并尚未执行**——merge-to-main skill 硬前置是净树，而工作树挂着 261125 批其 landing-verifier 写的 3 行 append-only 行号订正（非本批产出、主线程不代提交）；合并对本批非即时必需（实现面 Pod 才从 main 起），故推迟到树净或 human 明示。"
  imp: "③ 拆包 N=2，四件套已落盘并过门 1 **GREEN**（commit 44d3041f 拆包 + da6db625 门 1 节 append + b33de58c PROPOSAL amend/re-FROZEN v1.1）。**W1 = `261128-pfd-cloud-deduct`**（mergeOrder 79，riskTier high / rigor full / sourceType proposal，owning = `server/**` 19 项：生产面 points.py + front_app.py + display_schema.py、prompt 与部署声明面 4 件含 `manifest.yaml`、测试面 11 件、新验收件 test_points_deduct_confirm.acceptance.py）；**W2 = `261128-pfd-device-confirm`**（mergeOrder 80，high/full，owning = `firmware/**` 17 项，**兼本 workstream 收口轮 owner**）。两包文件面交集 = ∅（门 1 程序化比对确认，261104-k2 的 server+firmware 混清单陷阱未复制）；WIP=2 可并行开发，但 mergeOrder W1→W2（收口轮结构序：W2 真机取证必然要求 W1 已 live，而 Pod 真机轮在合并之前）。制品 = `delivery/workstreams/261128-points-freeform-deduct/`{PROPOSAL.md FROZEN v1.1 pin sha1:b467df3e076b7d7d, review.md（分流 review F-01–F-12 + 门 1 M1-01–M1-04）pin sha1:e9328e09ae54465e, roadmap.md, task_plan.md, decision-coverage.json（38 条决策映射 / 10 条跨包行为 / 4 条 launchPreconditions 用 canonical `text` 键）} + 两包 `delivery/taskpackages/<id>/`{taskpackage.json, plan.md}。里程碑登记 = `delivery/milestones/milestones.jsonl` **M9-points-freeform-deduct**（state=planning / health=green，补登依据 = portfolio-planner Step 1 fail-closed ①未满足，先例 261115 门 1 F-09 同型经 human 裁「补登」）。机械门：taskpackage-required-check 两包 missing 恰为 Draft 态三件（acceptance-author 唯一写点）、coverageErrors/warnings 空；devloop-artifact-check ok:true/advisories 空；brief-inputs --dry-run warning=0。**launch 前置四条现状**：① 261124 实现包已合并 = **未满足**（human 2026-11-28 裁「现在起」，plan.md 起草中）② 三面 anchors 齐 + 本 `anchors.imp` 回填 = **本条即回填，满足**③ 门 1 GREEN + human 过目切法 + C-1/C-2/C-4 授权裁定 = **已满足**（门 1 GREEN；human 2026-11-28 追认 FROZEN 并过目七条业务目的；C-1/C-2/C-4 裁「amend D-14 + 重新 FROZEN」已落 b33de58c）④ 四件套 commit 到专用 base ref = 已 commit 于 `dev/pod-m2`（非 main），**专用 base ref 的最终 SHA 待 launch 执行者回填**。故 **W2 可 launch（其 LP 只剩相位前置）、W1 仍卡在 ①**。**→ 2026-12-01 launch 面准备完成**：261124 全四面闭环（PR #58 合入 main `82132de2`、live 与真机四条 PASS、spine closed），① 满足；专用 base ref = `base/261128-points-freeform-deduct` @ `c4a21d50`（自 main 建出，四件套已在其内含）；运行时 worktree 就地复用 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`，human 指示不新建）；四条 launchPreconditions 已全回填 verified；`portfolio-reconcile --check-launch ... --base-ref base/261128-points-freeform-deduct` = ok:true / blocking:[] / warn:[]。**→ 2026-12-02 W1 intake 期间**：1g 前置技术预评查出第六条冻结断言对撞 C-5（`server/tests/test_points_spike_units.py:531-535`），human 裁「同型授权，amend D-14 到 v1.2」→ PROPOSAL FROZEN v1.1 → v1.2（pin `sha1:a23a86dd97897ce2`）；两包 `origin.upstreamFrozen` 与 workstream `decision-coverage.json` 已同步重算，census 权威产物 = `delivery/taskpackages/261128-pfd-cloud-deduct/census-redeem.md`（330 行 / 24 文件；W1 面 312/18，补盲轴单字「兑」另 24 行 / 8 文件、manifest 19→20 项）。"
openQ:
  - id: q1-减分口径
    question: 「减分也要孩子能做」放开到哪一档？
    ruling: human 2026-11-26 裁「完全任意金额」——孩子说扣几分就扣几分、事由取孩子说的名目。
    status: resolved
  - id: q2-单笔上限
    question: 单笔扣分上限设多少？
    ruling: human 裁「上限 = 当前余额」（否决 architect 推荐的绝对常量 20 分）。与 q3 合并后净规则 = 单笔 ≤ 当前余额，无绝对上限。该护栏只读 balance、不读目标配置，故与在途 261124（预置分值可配）在 points.py 的耦合为零。
    status: resolved
  - id: q3-余额边界
    question: 扣分能否把余额扣成负数？
    ruling: human 裁「不得扣成负（余额封顶）」——保住 requirements.md:688 / :704 与契约 :196 三条 frozen 口径零改动。
    status: resolved
  - id: q4-扣分确认
    question: 扣分是否需要孩子确认？
    ruling: human 裁「设备端确认弹窗」，且在看到「改判 ③ 拆包 / 触 UI / 要出图」的代价声明后仍选它（二次确认题「确认走弹窗（接受③拆包）」）。手势与超时按 L0 沿删除确认同族：整屏覆盖 + KEY 确认 + BOOT 任一手势取消 + 10 秒静默取消 + 其余手势不响应 + 页点消失 + BOOT 不翻页。
    status: resolved
  - id: q5-家长审计
    question: 家长怎么看到扣分？
    ruling: human 裁「被动可查」——不建云端→家长主动推送通路，故 spike-first 不命中。
    status: resolved
  - id: q6-QQ通道
    question: QQ 家长通道是否同开扣分？
    ruling: human 裁「同开」——S-F6.4 AC1「与语音完全同构」frozen 规则不动；requirements.md:742「惩罚性扣分的门对所有通道关闭」照反转。**QQ 侧不设确认弹窗**（L0：家长消息本身即确认 + :737 AC4「不依赖多轮澄清」硬约束）。
    status: resolved
  - id: q7-判据边界与奖励库存废
    question: 兑换与扣分的判据边界怎么定？
    ruling: "human 原话「我们不要兑换库的概念了，任意东西都可以作为兑换，孩子说兑换什么扣积分 就执行扣」→ 初次裁定为「整体废除奖励库（宽读）」，随后 human 以「为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线」**推翻宽读**，改裁「目标与进度线保留，只拆兑换门禁」（窄读）。**核心设计 = 把「目标」与「兑换门禁」解绑**：目标留作储蓄激励 + 进度线照画，门禁拆掉让兑换/扣分自由。进度线的意义不依赖门禁。宽读派生的全部结论同步撤回（S-F6.5 不退役、契约 target 四键不删、ec195ec5 不回退、固件主页不重画、261124 实现面恢复意义、不立废库 ADR）。判据边界结论 = 兑换塌缩为扣分，redeem_points 删除（见 q8）。"
    status: resolved
  - id: q8-redeem处置
    question: redeem_points 这个 wire action 是删除还是并入 deduct_points？
    ruling: human 裁「删除」。理由：兑换塌缩为扣分后两个 action 语义相同，保留会迫使 prompt 面向模型解释差别，而「模型分不清近义动作」正是本次事故的根因族。breaking 处置 = front 保留一个版本的显式拒绝 + 语音说明（不静默、不当 deduct 执行），一个版本后移除（留根）。**这是契约面 control 动作的首次删除，human 已明确授权。**
    status: resolved
  - id: q9-兼容窗口
    question: wire 形状变更的过渡兼容窗口怎么做？
    ruling: human 裁「不留容忍、同窗一次性切换」。**窄读下该裁定已无实质内容**——points_home 帧形状零改动（target 四键保留），points_page.c:672-677 的 target 必带校验保持原样、无需任何过渡容忍代码；只剩「先烧板、同窗切换」这条节奏结论。剩余 wire 变更是加法（新 view + 新上行），对旧固件天然 fail-safe。
    status: resolved
  - id: q10-回退归属
    question: ec195ec5 / v1.72 的回退是并入本批还是另立一批？
    ruling: human 裁「并入本批架构+契约面」。**窄读后整题作废**——奖励库保留，ec195ec5 不回退、ADR-020 不加 superseded（仅按 ADR-014 amend 先例补一句「目标分值不再是写入门禁」）、§9 v1.72 行与 §12 的 261125 行与契约变更记录段全部原样保留。关键事实：ec195ec5 的 15 个文件全是 docs/delivery/debt、零实现面代码，points.py:72-77 至今仍是硬编 40。
    status: resolved
  - id: q11-看图终拍
    question: 进度线移除后积分主页的版面，走不走 human 看图终拍？
    ruling: "human 裁「不出图，真机轮看实物」。**注：该裁定的前提（主页重画）已随窄读消失**——主页不重画、进度线保留、V9 指针不升版。豁免范围收窄为**仅新增覆盖层 points-deduct-confirm**：uiux-author 仍产 brief 升版与出图规格单，但主线程不执行 shoot_design.mjs、无 PNG 落 docs/ui/；该覆盖层复用既有 points-delete-confirm 同族布局与坐标（WF-F2-05 同族，需求 :646 线框清单行钉「不另画新框」），builder 布局坐标权威 = 既有删除确认帧 + 规格单；观感终判延至实现包真机轮。这是 requirement-change.md:45-47 对触 UI 批次法定终拍义务的**显式跳过**，依 AGENTS.md Hard Rules 唯一例外条款如实记录；§9 v1.73 依据列须载明跳过措辞（architect 已给逐字可用版本），spine 与 §9 双处留痕。"
    status: resolved
  - id: q12-确认提示语承载
    question: 扣分确认的提示语由谁承载（front 注入 / 模型回复文本 / 两者都出）？
    ruling: "主线程按 change-intake.md §6 L1 就地裁 = **A 由 front 注入（与确认帧同刻的 kidpal_speak），模型只说中性承接语**。依据：human 2026-11-27 已批的需求对齐白话 summary 逐字含「模型不许再说『已经扣好啦』这种话。它只能中性承接（『好，扣 5 分换铅笔』），真实结果由云端算完再播」= 即选项 A；且与契约 :267「权威数据与执行结果只由 front 依据 points.py 推送和播报」一致，复用 front_app.py:1090-1100 的 dedup 同款注入链。附带收益：需求面 R1 自动无层竞争（弹窗与提示语同源同刻）。选项 C（两者都出）会复制 dedup 路径已有的「双源话术」accepted residual，不在新环上复制。**未按 architect 建议升 L2**，因 human 已实质裁过同一问题。"
    status: resolved
  - id: q13-§8规则级砍除行
    question: 需求面 §8 是否登记「规则级砍除」行（兑换金额门禁 + redeem_points 动作）？
    ruling: 主线程按 L0 裁 = **登记**。依据：§8 既收 story 也收规则/演出/视图（先例 :916「P1 倒计时贴纸」、:917「查字窗右栏组词行」均为规则级），且 redeem_points 是已 merged 且有冻结验收的契约动作被退役——不留砍因行，六个月后看到 test_points_ledger_core.acceptance.py 的 test_k1l_a4_redeem_active_target_gate_and_real_redemption 被退役会无处查因。砍因列须含 human 2026-11-27 原话逐字 + 目标与门禁解绑；日期 = 2026-11-28。
    status: resolved
  - id: q14-预授权范围
    question: human 预授权覆盖到哪一层？
    ruling: "human 2026-11-28 原话「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」。主线程据此处置：① **人类裁定的门**（需求面终拍、workstream PROPOSAL 的 FROZEN、路由确认）按本预授权 + 前序已对齐内容处置，裁定原话逐字记本 spine；② **独立评审门不减**——requirement-reviewer 五查、architect-reviewer 四查与四分类、landing-verifier PASS verdict、pre-merge-escalation-gate 机械凭据闸照跑（作者≠判官防线，human 说的「按流程走」包含它）；③ headless 拉起守 change-intake.md §5 三铁律（到人类门即停 + 禁递归拉孙会话 + 身份三件套显式）；④ 远程发布（push release/* 与开 PR）不在预授权内，仍归 human。"
    status: resolved
  - id: q15-accepted-residual
    question: 孩子可自行把余额扣到 0、加分侧仍任意金额无上限，是否接受？
    ruling: "接受并记账（human 裁定组合 q1+q2+q3 的净效果，已在需求对齐白话 summary 中向 human 明示「这是你选的这个，我不反对，但会把它写进决策记录」，human 回「没问题」）。承载 = ADR-021 后果段 + workstream PROPOSAL §3.3 非目标，**不写成需求约束**。账本完整性依赖事后审计（家长被动可查 + 既有删除更正通道）+ 确认弹窗这一道事前刹车。"
    status: resolved
  - id: q16-两处档0勘误
    question: requirement-reviewer 五查 PASS 后提出的两处「本批牵连之外的存量文本问题」如何处置？
    ruling: "主线程裁 = **两处都随本批以档 0 勘误修，不另记 debt**。① `docs/requirements.md:43` §2.1①「超时 60 秒 → 自动关闭，**回常显**」与本批 AC4「更不回落首页」自相矛盾——该行是 commit `32534a67`（语音轮结束回落原页而非首页）**只改实现未同步需求文本**留下的存量漂移；reviewer 给了「档 0 勘误 / 另记 REQ debt」两个选项，主线程选勘误，理由 = 本批正要 freeze 的同一份文档里留一条与新增 AC 直接矛盾的行，比 scope 多一行更糟。② `docs/glossary.md:19`「记录语境：在 **P3** 按 KEY 发起的会话」——四页化（261103）后记录语境在 **P4**，P3 现为积分页；reviewer 结论倾向「不应顺带修、另记 debt」，但其同时给出「最省路径 = 主线程档 0 勘误」；主线程采后者，理由 = glossary 属主线程写域、纯事实错误零设计语义、且本批已在改该文件 `:15`/`:16` 两词条，为一个字符立 debt 条目的开销高于修正本身。**两处均属 reviewer 自己提出的处置选项之一，故不构成越过评审**；已在 §9 v1.73 依据列逐字留痕。"
    status: resolved
  - id: q17-子agent自述与diff不符
    question: uiux-author 自述「brief 既有节 §1–§8 逐字零改动」，主线程 git diff 查出 104 insertions / 1 deletion，如何处置？
    ruling: "主线程核出该 1 处 deletion 不是内容丢失，而是 uiux-author 给既有行「刻度标签 y68 → y80」的 `y80` 加了粗体标记（零语义变化，且同行 `y54` 本就是粗体，改后反而一致）。**主线程按自己划给它的 scope（既有节零改动）还原了这 4 个字符**，现 brief 为纯新增 103 行、零删改；requirement-reviewer 另判事项 A 已独立复核确认（`git diff --numstat` = 103/0）并判「无需在 §9 留痕」。**流程教训记此**：子 agent 的自检自述不得直接采信，主线程须以 diff 或实跑独立核一遍——同一批次内 architect 亦曾自述出错（把固件 host seam 的结构体字段 `pos`/`solid_len`/`overshoot` 误报为契约 §1.3⑦ 的 wire 字段，导致主线程向 human 申报了过大的契约范围，已当面订正）。本条不立 ARQ（无机器可拦的牙，属编排纪律），留作 loop-retro 素材。"
    status: resolved
  - id: q18-arch兑换门槛残留
    question: "`docs/architecture.md:242`（§5.2 ⑥E「激活项改值后设备端进度线刻度**与兑换门槛**随新分值更新」）与 `:308`（§5.4 尾段「**并连带改掉兑换门槛**」）在门禁退役后失真，如何处置？(a) 随本批做最小半句修订 / (b) 不动，由 ADR-020 amend 注记 + §12 行承载读法 / (c) 另立纯文字对账批。涉及设计稿 §2 不动清单第 19 项这道栅栏的解释权。"
    ruling: "**architect-reviewer R1 按查 4「镜像句边界 / 牵连面完整」独立裁 (a)**（必改项 F1，T6 增补两处）。**判官明确未采信主线程立场**——主线程倾向 (a) 的理由是「栅栏立法意图是防宽读式整段删除」，但主线程是那道栅栏的作者、对解释权有自利嫌疑，故只当输入提交；判官是按不同理由独立得出同向结论：本批退役了「兑换门槛」这一机制，而该两处是**现行有效机制描述**、被本批自身改动直接证伪（门禁已无实体、描述的行为不存在）；最小半句修订只删失真子句、保全全部 261125 行为句，不侵犯第 19 项保全目标配置能力的立法意图；且本批是 v1.73（同日改 S-F6.5 AC5 删「与兑换门槛」联动）之后第一个架构面批，镜像对账正当时。替换文本逐字：`:242` →「激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）」；`:308` →「静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**」。两处锚串经判官与主线程各自亲核 `grep -cF` = 1 / 1。manifest 与 packet-id 的 T 范围不变（仍三份文件、anchorCount 仍 3）。**连带后果**：F1 改 §2 落地字节 → 配对 45→47 对、架构 numstat 与三对 sha256 全变、§5 第 3/6/7/8/9/10 项须实跑重生成（禁止推算、不得直接抄判官预估值）。"
    status: resolved
  - id: q19-契约示例载荷形态
    question: 契约 §1.3⑨ `points_confirm` 的示例载荷用 (a) 单行 inline code span 还是 (b) 多行 json 围栏（与 §1.3①–⑧ 齐整）？
    ruling: "**architect-reviewer R1 裁 (a)，可接受、无需改**。机械约束经判官独立核实成立：`landing-fidelity-check.mjs:550-568` 的 `extractFencedBlocks` 闭行判据 = 独立成行三反引号（`/^\\s*```\\s*$/`）、**不识别嵌套围栏**，故 §2 T10 落地块若含多行 json 围栏，其独立闭行会被当外层闭行腰斩该块；且契约 §四 全部私有消息条与 §1.4 全部动作行本就是单行 inline 形态，(a) 非破例。属查 2 纪律合规范围（契约格式一致性 vs 落地机械门约束的取舍），机械约束是硬的一方。"
    status: resolved
status: in-flight
---

## 背景与触发（散文补充，frontmatter 之外的过程账）

**触发事故**：2026-11-26 21:19 真机三源对齐取证（设备 KPLOG000 + 引擎 docker logs + front journalctl）。孩子在积分页说「兑换铅笔扣五积分」，OpenClaw 正确产出 `{"view":"control","data":{"action":"redeem_points","points":5}}`（21:19:04 与 21:19:35 两次），front 两次按契约正确拒绝（`redeem_points only accepts the active target value 100, got 5`，当前激活目标 = 游乐场 100 分、余额 70），**但拒绝是静默的**——`front_app.py:1069-1073` 的 ValueError 分支只 `log.warning` 后 `return True`，零语音注入、零帧推送。孩子听到的是模型的「好呀，用五积分兑换铅笔～」，然后什么都没发生。

**由此暴露的三件事**，构成本批的三个目的族：
1. **门禁太窄**：兑换只认激活目标的精确分值，孩子想花 5 分换铅笔这件事在现行设计里根本不可表达 → human 裁「完全任意金额」+ 目标与门禁解绑。
2. **拒绝静默**：`requirements.md:719` S-F6.3 AC3 自 v1.71 起就 frozen 要求「温和拒答并说明当前目标要扣多少、不落账」，实现只做了「不落账」半。这是**实现未达 frozen AC**，不是需求缺口 → 随本批实现面收口，复用同函数 dedup 分支（`:1081-1100`）已有的 `build_speech_injection` + `_send_engine_leg_frames` 链。
3. **模型预宣结果**：`workspace-kidpal/AGENTS.md:68` 早已逐字明写「不宣称已记账 / 已兑换成功」，live 却违背 → 必须先做**部署面对账**（live 与仓内镜像 md5 是否漂移），再决定是修部署还是强化措辞；不对账就改 prompt 可能白改。这一步是 W1 的第一个切片。

**同会话已先行直修的两件（不在本 spine 范围，仅记关联与回归 canary 义务）**：
- `32534a67` 语音轮结束回落原页而非首页（修 P2/P3 被踢回 P1）——本批确认环的 R2 规则以它为**回归 canary**，必须进 W2 验收断言。
- `8c8cf303` P3 积分页左键帽「详·双击」→「说话·双击详」（单击=开语音会话这一动作原先在 P3 无屏上提示）。两处逐字冻结的验收锚（keybar_three_slot KKB-A3 / retract_p4_three_page M2K2-A2 tooth 4）由主线程自行重钉，REVISION LOG append 不改写历史条目。
- 两件均经 human 明示「现在就直接修」跳过 dev-loop，按 AGENTS.md Hard Rules 唯一例外条款在各自 commit message 如实记录「跳过流程」。

**上述两件直修的真机验收（2026-11-28 21:12，human 按键 + KPLOG 双证，method: kplog）**：human 2026-11-28 明示「验证没有问题」。设备侧结构化证据（段号 = KPLOG000 当前段；墙上时间窗 2026-11-28 21:12:33–21:12:58；uptime 169,821,773–169,846,823 ms，设备自 2026-11-26 22:02 烧板后连续运行未复位）——按 `kidpal-device-logs` skill 的隐私纪律**只摘最小语义行，不含任何对话转写原文**（该窗口内有 1 条 ASR 转写行，未摘入）：

```
[2026-11-28 21:12:51] I (169840253) waveshare_rlcd_4_2: key_route_dispatch corr_id=kdp-2068093 action=4(overlay_close)
[2026-11-28 21:12:51] I (169840313) kidpal_rn: PAGE_SWITCH from=schedule to=schedule trigger=net local_from=1 local_to=1
[2026-11-28 21:12:51] I (169840363) LcdDisplay: KEYBAR ovl=0 page=1 substate=-1 last_known=-1 left=问课程 right=翻页
[2026-11-28 21:12:53] I (169842373) kidpal_rn: PAGE_SWITCH from=schedule to=points_home trigger=key local_from=1 local_to=2
[2026-11-28 21:12:53] I (169842423) LcdDisplay: KEYBAR ovl=0 page=2 substate=-1 last_known=-1 left=说话·双击详 right=下一页
[2026-11-28 21:12:58] I (169846583) waveshare_rlcd_4_2: key_route_dispatch corr_id=kdp-2074423 action=4(overlay_close)
[2026-11-28 21:12:58] I (169846643) kidpal_rn: PAGE_SWITCH from=points_home to=points_home trigger=net local_from=2 local_to=2
[2026-11-28 21:12:58] I (169846693) LcdDisplay: KEYBAR ovl=0 page=2 substate=-1 last_known=-1 left=说话·双击详 right=下一页
```

判别力说明（三件，逐条对应 `32534a67` 与 `8c8cf303` 的验收意图）：
1. **回原页在 P2 与 P3 两页各实证一次**：`overlay_close` 后 `PAGE_SWITCH from=schedule to=schedule`（local 1→1）与 `from=points_home to=points_home`（local 2→2），随后 `KEYBAR ovl=0 page=1 left=问课程` 与 `page=2 left=说话·双击详` —— 落点页与发起页相同。修复前的对照证据在同段日志 earlier 窗口：2026-11-26 21:05:17 与 21:19:44 两次 `overlay_close` 后均为 `render home 400x300` + `KEYBAR ovl=0 page=0 left=说话 right=翻页`（被踢回 P1）。
2. **取证缝已补**：`trigger=net` 的 PAGE_SWITCH 行是 `32534a67` 新增的（改走单一页面渲染权威 `rn_render_kidpal_page_locked` 才有此行，旧的 `rn_render_home_locked` 直路不打 PAGE_SWITCH）。修复前该跳转在日志里**完全无痕**，只能靠 `render home` + `KEYBAR page=` 反推——这是当初该缺陷长期未被日志抓到的原因。
3. **新键帽字面在世**：`说话·双击详` 在该窗口命中 9 次（`8c8cf303`），旧字面「详·双击」零命中；同窗口 P4 封皮行仍为 `left=打开`、P1 仍为 `left=说话`、P2 仍为 `left=问课程`，即四页槽表其余三行零回归。
4. **次序与设计一致**：日志显示 `PAGE_SWITCH`（voice_end 内的渲染权威）先于 `voice_end: top=2` 与 `dismiss_front_overlay`，即仍是「Idle 分支先跑、Schedule 的 dismiss 后到」这一序——`32534a67` 的设计目标本就是**不依赖两者先后**（两序同果），此实证确认了该性质。

原始件保留在仓外 `c:/tmp/kplog-verify-ok.log`（900 行 / 94,582 字节，含 1 条 ASR 转写，按隐私纪律不入仓），结论复核期内不删。**本段是 W2（`261128-pfd-device-confirm`）R2 回归 canary 的可引真机基线**：该包验收断言「语音轮结束回落原页、不得回退 `32534a67`」可直接引本段的 `trigger=net` + `from==to` 形态作为 GREEN 判据形态。
