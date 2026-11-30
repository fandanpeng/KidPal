# PROPOSAL · 261128-arch-review-points-freeform-deduct

> **状态：FROZEN v1.1 · 2026-11-28 · 主路径 Track B，R2 GREEN，由主线程凭判官 GREEN 标冻**（起草 = architect，主线程派发；作者≠判官，§7 由 reviewer 自写，作者全程未自标 FROZEN；FROZEN 由主线程于 R2 GREEN 后施加，依据见下方 FROZEN 留痕行。落地恒归主线程 packet-bound；行为权威 requirements v1.73 已 frozen 并已提交 `780f8973`，落地时序前置起草期即已满足〔见 §5 基线 K〕。**v1.1 = 收口 R1 唯一必改 F1 + 重算 §5 全部受影响预期值 + 处置 A1/A2 两条 advisory**，修订明细见下一行注记与 §4。）
> **R1 评审结果留痕（2026-11-28，architect-reviewer）**：**BLOCK(F1) —— 否回待修订**。唯一必改 F1 = OQ-1(a) 增补 T6 两处「兑换门槛」残留的最小半句修订；四查其余全部 PASS、判档主路径、契约四分类 = `ACCOMPANIES_SPEC_CHANGE`、OQ-2 判 (a) 可接受、不进 Track A 且无 Track A 升级理由。修 F1 后送窄复核（只核 F1 收口与修订引入的新矛盾，不重跑全量四查）。详见 §7。
> **修订注记（v1.0 → v1.1，2026-11-28，作者 architect；上一行 reviewer 的 R1 留痕与 §7 全节逐字零改动、位置不动）**：**① F1 收口** = 按 architect-reviewer R1 裁定的 OQ-1=(a)，在 **T6 增补两处最小半句修订**——`docs/architecture.md:242`（§5.2 场景⑥E）与 `:308`（§5.4 尾段）各删一处被本批证伪的「兑换门槛」从句，替换文本逐字用 reviewer 给定版本；T6 标题、问题③、证据两块原文、根因③、改法③ 同步扩写，**261125 批写在 ⑥E 与 §5.4 尾段的全部行为句逐字保全**（装配副本机械复核 9 条行为句各仍恰命中 1 次，见 §5 留痕 ⑥）。**② F1 的必然牵连（作者自行补齐并在此点名）**：T9 的 §12 changeId 行「改动面」列补入该两处对账（§12 是定稿记账，改动面列须与实际 diff 一致）；T11 的 ADR-020 amend 注记末句由「归 §4 OQ-1 裁定」改为「已随本批做最小半句修订」并把读法规则收窄为只对 ADR-020 自身三处历史措辞生效；ADR-021 关联段补该两处对账的决策依据指针；§0.5 非目标、§3.1 面级分类与不动清单对照、§3.4 残留表、§4 OQ-1 五处同步为「已裁 (a)」。**③ §5 重算（因 F1 改的是 §2 落地字节）**：§2 围栏块配对 **45 → 47**；三对 sha256 中 **architecture 与 ADR 变、contract 逐字未变**（`ce13e13a…1367`，这是「F1 未触契约面」的机械证据，与 reviewer 预估的「三对全变」不符，以实跑为准，见 §5 基线 O）；架构 numstat 实跑 `ins=25 / del=22`（与 reviewer 预估一致）、被替换行清单 20 → **22 行**（增 `:242`/`:308`）；§5 第 6 项架构 `ADR-021` 命中 **3 → 4**（落点 `:103`/`:207`/`:242`/`:569`，与 reviewer 预估一致）；第 1/2/3/6/7/8/9/10/13 项与留痕 ①–⑦ 全部按 47 对重跑回填。**④ 两条 advisory 处置**：A1 → §5 基线 A 增「命令面只 surface 必改 7 处中的 6 处，`contract:267` 以人工补入」旁注；A2 → §5 基线 L 的文件集由四件改为 **canonical 五件（含 requirements、glossary）**并与 §3.4 表口径统一（broad 模式 12 行 / 精确「兑换门槛」四字串 9 行，逐行归类）。**⑤ 装配沙盘仍在仓外**（`C:/Users/15802/AppData/Local/Temp/kp261128/`），**不入仓、不入 packet、不是官方门**；主线程落地前须用官方 `node .claude/scripts/assemble-edits.mjs <编辑清单.json> <仓外输出根>` 按 47 对重跑一次（§5 第 3 项）。
> **R2 评审结果留痕（2026-11-28，architect-reviewer）**：**GREEN —— F1 收口**。三份 canonical after sha256（arch `321b959e…e7bc` / contract `ce13e13a…1367` 逐字未变 / ADR `a2fb6b95…e133`）、numstat（25/22、24/7、17/0）、行数（581/397/193）、`ADR-021` 命中 3→4、47 锚各恰命中 1 次、`兑换门槛` 1 行 2 次白名单——全部经独立装配实跑复现，无新矛盾。**凭本 GREEN 可标 FROZEN（归主线程）；落地前官方 `assemble-edits.mjs` 仍须主线程按 47 对重跑一次。详见 §7 R2 段。**
> **FROZEN 留痕（2026-11-28，主线程）**：主线程凭 architect-reviewer R2 `verdict: GREEN` 标冻本 PROPOSAL v1.1。标冻前主线程已独立完成的核验（不采信作者与判官任一方的自述）：① 写域核验——五份 canonical（architecture / contract / ADR / requirements / glossary）对 HEAD 零 diff，`git status` 仅多出本 review 目录；② 官方门亲跑——`landing-fidelity-check.mjs --preflight` = `ok:true / section2BodyFound:true / anchorCount:3 / anchorUnion:[architecture, contract, ADR] / findings:[] / advisories:[]`，`--cite-check --phase draft` = `ok:true / targetCount:3 / checkedCount:47 / missing:[] / unverified:[] / notChecked:47`；③ **官方 `assemble-edits.mjs` 已按 47 对亲跑**（§5 第 3 项要求的那一次，判官的自建装配器是沙盘、不冒充官方门）→ `ok:true`，三件 after sha256 = architecture `321b959e158562870b71e1618427a043615bb6d76740b5ae686abb070fd2e7bc` / contract `ce13e13a33794770af3d273901358ed2655c35ae6da929fd096acd8d40291367` / ADR `a2fb6b9544488c6c5b85526a7f61c0bd4918a131c3c054cf469ae295dfa3e133`，**与作者 §5 基线 O 及判官 R2 独立复现值三方逐字相同**；④ 主线程自建的编辑清单抽取器（仓外 `c:/tmp/extract-landing-edits.mjs`，从 §2 的 94 个围栏块按「带锚 result 先认领、无锚 result 按文档序配剩余 original」两阶段配对，并按 cue 原文解析四种组装式 REPLACE/APPEND/APPEND_BLANK/PREPEND/WHOLE）产出 47 对，分布 architecture 28 / contract 18 / ADR 1，与 cite-check 的 matched 落点逐字相符。**抽取过程中发现并修正两处会导致静默写错 canonical 的陷阱**：(i) T10 的 18 对里 4 个带锚「追加」块排在替换块序列前部，纯位置配对会从第 5 对起整体错位一格；(ii)「追加」型有四种组装式而非一种，一律按「newStr = 块本身」处理会使 architecture 少 2 行、contract 少 6 行——两者都是靠 sha256 对账才暴露（`assemble-edits` 的 `ok:true` 只保证 oldStr 命中、不保证 newStr 正确）。**标冻范围** = §2 改法集 T1–T11（47 对围栏块）+ §5 验证集；landing-manifest 三行不变。**注**：本批为契约面变更，按 CLAUDE.md「在 docs/contracts/** 下改动前先进 plan mode」的纪律，主线程判定本批已在 `/arch-change` loop 内完成远强于 plan mode 的审议（三轮 architect 探测 + 判官 R1 四查否回 + R2 窄复核 GREEN + 官方门三方 sha256 对账），且 261015 批已撤销人类契约签字门、以 `pre-merge-escalation-gate.mjs` 三件联立机械凭据闸替代，human 亦于 2026-11-28 预授权「该改需求，架构，实现就按流程走吧」，故不再另进 plan mode；此判断如实记此，供 loop-retro 复核。
> **行为权威**：`docs/requirements.md` **v1.73 frozen · 2026-11-28**（commit `780f8973`，工作树与 HEAD 同哈希、零未提交漂移）。本 PROPOSAL 引需求权威一律按 **story / AC 身份**引（如「S-F6.3 AC3」「S-F6.3 AC4」「§2.3 矩阵『P3 · 扣分确认子态』行」「WF-F6-03」），**不引 requirements 行号**——需求面刚定稿，行号在后续勘误中仍可能位移，身份锚比行号锚耐久。
> **承载 ARQ**：无独立 ARQ 条目。根来源 = spine `delivery/intake/261128-points-freeform-deduct.md`（faceMap.contract「动——纯加法 + 一处云端动作退役」与 faceMap.architecture「动（清单较宽读大幅收窄）」两句）+ companion 设计稿 `delivery/intake/261128-points-freeform-deduct.design.md` §4 / §5.1 / §5.2 / §5.3 / §7（`/triage-change` 三轮 architect 探测的**窄读终版**结论）+ requirements v1.73 §9 版本行依据列（明写「契约 §1.4 `redeem_points` 动作」退役与「架构/契约面归后续 `/arch-change`」）。本批不借机结项任何既有 ARQ / TECH / CDQ / REQ 条目；`REQ-261126-custom-target-points-edit` 与 `TECH-261126-preset-override-seed-equal-semantics` 两条 debt **保持 live、不 closed**（设计稿 §2 不动清单第 35 项）。
> **review 轨**：Track B 常驻主路径。**轻路径判据①与③双双否定**：①非零语义变化——拆掉一个已 frozen 的写入门禁（兑换金额门禁）、新增一个「云端发起 → 设备确认 → front 持有 pending」的写确认环、退役一个 control 动作；③触 `docs/contracts/interface-contract.md`（新增 1 个 view + 新增 1 条上行私有消息 + 退役 1 个 control 动作）。判据④亦否定（改 §5.1.1 / §5.1.2 / §5.2 / §5.5.4 / §5.5.5 视图结构）。**Track A 段不触发**：human 已裁「该不该变」（完全任意金额 + 目标与门禁解绑），15 条 openQ 全部 resolved，方向已收敛；护栏（单笔 ≤ 余额 / 事由必填 / 确认弹窗 / 被动可查）是批内取舍点且已全部裁完，不构成方向级根本分叉；无人声明红队。最终判档归 architect-reviewer，**只升不降**。
> **packet-binding（FROZEN 生效）**：packet-id = 本 `PROPOSAL.md` §2 改法集（T1–T11，含 T10 契约包三节）+ §5 验证集。packet = FROZEN PROPOSAL + landing-manifest + architect-landing-summary。
> **landing-lane**：`packet-bound`。canonical 落地恒归主线程；本起草只写本 PROPOSAL，不直改 `docs/architecture.md`、`docs/contracts/interface-contract.md`、`docs/decisions/ADR.md`，不碰 `docs/requirements.md`（已 frozen）、`docs/glossary.md`（主线程已于 v1.73 同批改完两词条）、`docs/ui/**`、`delivery/intake/**`、`docs/debt/**`，也不碰任何实现面文件。
> **riskTier**：medium。证成一句话：本批 diff 只有三份 canonical / 决策文档、零实现代码、零 live 数据、零迁移（`points/state.json` 形状零变化），但它是**本仓契约面第一次退役一个已 merged 且有冻结验收的 control 动作**，并连带反转 2 条冻结验收的硬基数断言、新增 2 条 ADR，故不判 low-medium。
> **review profile**：架构面 + 契约面（触契约分支，显式标注）+ ADR；G1 指令根 / G2 角色流程定义 / G3 强制执行层 = **零触**（设计稿 faceMap.governance 已核：`.claude/scripts/` 全部脚本 + `verify-gates.json` + `hooks/` 无一处硬编 view 基数、view 名清单、control action 名或 story 编号表，故白名单 9→10 与 `redeem_points` 退役不触任何 gate 或登记表）。
> **触契约四分类初判（canonical 五值权威 = `.claude/rules/contracts.md`）**：**`ACCOMPANIES_SPEC_CHANGE`**（完整逐值论证见 T10 的 §10.4 节；**次分类不需要**）。最终分类归 architect-reviewer。若 reviewer 改判 `NO_CONTRACT_CHANGE` / `IMPLEMENTATION_ADAPTER`，则契约文件退出 manifest、T10 整条撤回，本批降为纯架构面 + ADR 批；若改判 `SPEC_CONTRACT_DRIFT` / `CONTRACT_CHANGE_REQUIRED`，则须回 `/arch-change` 重走触契约分支的裁定链（本稿已在 T10 逐值给出不成立理由，供 reviewer 直接复核）。
>
> **结构字段硬条款**：landing-manifest 围栏块与 packet-id 行是 PROPOSAL 结构字段：**GREEN 结论前必须在场**（最终期限 FROZEN；围栏块置 Status 头部块下方固定位，一行一个目标路径）；判官随 GREEN 结论核对、缺项打回，主线程标 FROZEN 前再人工复核。

```landing-manifest
docs/architecture.md
docs/contracts/interface-contract.md
docs/decisions/ADR.md
```

---

## 0. 想实现的效果与差距（含意图保真与裁定链）

### 0.1 目标效果一句话

把「目标」与「兑换门禁」**解绑**：激活目标与进度线原样保留作储蓄激励，门禁拆掉——孩子说兑换什么、扣几分，就按他说的名目与分值扣，只受三条护栏约束（单笔 ≤ 当前余额 / 事由必填 / 设备端确认弹窗）；任何拒绝都必须说出来、不再静默。

### 0.2 意图保真 · human 六条原话逐字（spine `sources.humanVerbatim`）

以下六条为 spine frontmatter 逐字转录，是本批全部改法的语义源头：

1. 「现在就直接修，还有一个问题，刚刚说 兑换铅笔扣5分，但是没有扣呀」
2. 「减分也要孩子能做，现在就该，另外左键值可以才成 说话.双击详」
3. 「我们不要兑换库的概念了，任意东西都可以作为兑换，孩子说兑换什么扣积分 就执行扣，」
4. 「为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线」
5. 「没问题，你triage开始做吧，」
6. 「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」

**逐条落地对照**（本 PROPOSAL 只承载架构+契约面那一半；需求面已由 v1.73 承载、实现面归 ③ 拆包）：

| 原话 | 本批承载 |
|---|---|
| 1（「说兑换铅笔扣5分，但是没有扣」） | 触发事故本身。两个缺陷同批收口：**门禁太窄**（5 分 ≠ 激活目标 100 分被拒）由 T10 的 `redeem_points` 退役 + `deduct_points` 新增承载；**拒绝静默**由 T1（结构化拒绝回执）+ T5（§5.2 ⑥A 拒绝沿可见）承载。原话里的「现在就直接修」已由主线程以两个直修 commit 兑现（`32534a67` 语音轮结束回落原页 / `8c8cf303` P3 左键帽文案），**不在本批范围**，但 `32534a67` 是本批确认环的**回归 canary**（见 T7 与 §5 下游实现契约第 17 项） |
| 2（「减分也要孩子能做」+ 左键帽） | 前半 = 本批全部；后半（左键帽）已由 `8c8cf303` 直修兑现，不在本批范围 |
| 3（「不要兑换库的概念…孩子说兑换什么扣积分就执行扣」） | **本条是宽读的来源，必须与第 4 条合读**（见 §0.3 裁定链）。窄读终态下它的效力 = 兑换**塌缩为扣分**（任意金额、任意名目），`redeem_points` 退役（spine `openQ.q8` human 裁「删除」）；**不等于**废除奖励库 |
| 4（「为啥移走进度线…为什么要移走进度线」） | **推翻第 3 条的宽读**。目标与进度线保留、只拆门禁。本批因此：契约 §1.3⑦ `target` 四键与示例载荷**全部保留**、`kidpal_session_ctx` 的「激活目标」摘要注入**零改动**、固件进度线全族**零改动**、`ec195ec5` / v1.72 **不回退**、ADR-020 **不加 superseded** |
| 5（「没问题，你triage开始做吧」） | 对需求对齐白话 summary 的认可。该 summary 逐条覆盖本批全部语义（任意金额任意名目、确认弹窗三手势与 10 秒静默取消、单笔 ≤ 余额、拒绝必须说出来、模型不预宣、QQ 同开不弹窗、家长被动可查、目标与进度线保留），是 spine `openQ.q12`（确认提示语由 front 注入）与 `q15`（accepted residual）的裁定依据 |
| 6（预授权） | 范围见 spine `openQ.q14`：人类裁定的门按预授权 + 前序对齐内容处置，**独立评审门不减**（architect-reviewer 四查与四分类、landing-verifier PASS verdict、`pre-merge-escalation-gate.mjs` 机械凭据闸照跑）；远程发布不在预授权内 |

### 0.3 裁定链 · q7 的三次转折（**宽读被推翻**，六个月后接手者必读）

spine `openQ.q7` 记录了三轮裁定，**后一轮推翻前一轮的部分必须按最终态读**。这里把转折写清，否则本批的契约 diff 会被误读为「废库」：

| 轮 | human 裁定 | 终态 |
|---|---|---|
| 1 | 减分口径 = **完全任意金额**（孩子说扣几分就扣几分、事由取孩子说的名目）；护栏一 单笔上限 = **当前余额**（否决 architect 推荐的绝对常量 20 分）；护栏二 = **不得扣成负**；护栏三 = **设备端确认弹窗**（在看到「改判 ③ 拆包 / 触 UI / 要出图」的代价声明后仍选它）；护栏四 家长审计 = **被动可查**（不建云端→家长推送通路）；QQ 通道 = **同开**（QQ 侧不设确认弹窗） | **全部有效** |
| 2 | 判据边界原话（上表第 3 条）→ 初裁「**整体废除奖励库**」（宽读）；Q-A `redeem_points` = **删除**；Q-B = **不留容忍、同窗一次性切换**；Q-C `ec195ec5` 回退 = 并入本批；261124 实现面作废 | 宽读**已被第 3 轮推翻**；Q-A **有效**；Q-B 有效但窄读下**已无实质内容**（`points_home` 形状零改动，无过渡代码可写）；Q-C **整题作废**；261124 实现面**恢复意义** |
| 3 | human 原话（上表第 4 条）→ **改裁：目标与进度线保留，只拆兑换门禁（窄读）**；Q-D = **不出图、真机轮看实物**（豁免范围收窄为**仅新增覆盖层** `points-deduct-confirm`，主页不重画）；需求对齐白话 summary → 「没问题」；预授权 | **最终态** |

**核心设计一句话**：进度线的意义**不依赖**门禁——「我还差多少能换到游乐场」在孩子能随时花 5 分换铅笔之后依然成立，任何扣分都让他离目标更远。这一句在需求面的载体 = S-F6.1 AC3（v1.73 已「保留并强化」，把「『够不够兑换』只是小伴与场景标在线上的位置关系，不是页面状态」从附带说明升格为进度线存在的正当性依据）；在架构面的载体 = 本批 T3（`points_page` 进度线 / 分页 / RAM 缓存三项职责**保留原文**）与 T6（§5.4 渲染缓存行的 target / 游标 / 分页缓存**保留**）；在决策档的载体 = ADR-021（T11）。

**宽读派生并已同步撤回的结论清单**（本批**不做**这些）：S-F6.5 整条 story 退役、契约 §1.3⑦ `target` 四键删除、`kidpal_session_ctx` 摘要去掉「激活目标」、`ec195ec5` / v1.72 回退、ADR-020 加 superseded、固件积分主页重画、进度线全族退役、三件目标配置验收件整件退役、261124 实现面作废、立「废库」ADR。

**上一轮宽读探测的一处事实报错，本稿以实读证据钉死**：宽读版曾称契约 §1.3⑦ 含 `progress_*` 字段。实跑结果 = `grep -c "progress" docs/contracts/interface-contract.md` → **0**；§1.3⑦ 现行字段清单逐字见 §5 基线 E，共 16 个 JSON 键、**无任何 `progress_*`**。`progress` 只活在固件实现面（`firmware/main/display/points_page.c:941` 的 `kidpal_points_progress` 与 `points_page.h:131` 的 `kidpal_points_progress_t`），是设备按帧内 `balance` / `target.points` 自行换算的**几何派生量**，从来不是 wire 字段。该报错已由主线程当面向 human 订正，宽读派生结论全部撤回。

### 0.4 现状差距

1. **门禁太窄，孩子的合法诉求在现行设计里不可表达**：`server/gateway/points.py:625-628` 把兑换金额钉死为「必须等于当前激活目标分值」。2026-11-26 21:19 真机三源对齐取证：孩子在积分页说「兑换铅笔扣五积分」，OpenClaw 正确产出 `{"view":"control","data":{"action":"redeem_points","points":5}}`（21:19:04 与 21:19:35 两次），front 两次按契约正确拒绝，拒绝文本逐字 = `redeem_points only accepts the active target value 100, got 5`（当前激活目标 = 游乐场 100 分、余额 70）。
2. **拒绝沿在架构面是空白 = 缺陷1 能存活的架构级原因**：`docs/architecture.md:238` 的 §5.2 场景⑥A 只写了成功与短窗去重两条出路，**没有任何一句写拒绝怎么办**。实现面因此只做了「不落账」半：`server/gateway/front/front_app.py:1069-1073` 的 `ValueError` 分支只 `log.warning` 后 `return True`，零语音注入、零帧推送。而 requirements 自 v1.71 起就 frozen 要求「温和拒答并说明」——这是**实现未达 frozen AC**，但架构面的沉默是它长期不被发现的结构性诱因。
3. **拒绝面形状不足以承载新 AC3**：现状拒绝是裸英文 `ValueError` 字符串，而 v1.73 的 S-F6.3 AC3 要求「温和说明『只有 N 分』」——真实数值只能由执行器给（front 不做第二份余额算法、模型不得生成权威值）。**拒绝面从异常字符串升级为结构化回执（reason code + 可播报数值）是本批最实质的架构新增设计点**（设计稿 §8 ② 明令立独立 T = 本稿 T1）。
4. **模型预宣结果（缺陷2）**：`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68` 早已逐字明写「不宣称已记账 / 已兑换成功」，live 却违背（journalctl openclaw-gateway 2026-11-26 21:19:04/21:19:35 播报原文）。契约 §1.6 的禁令句因此需要**强化**（本批 T10 把它扩为含扣分、并新增「不得代替设备宣布确认结果」）。**注意**：修 prompt 之前必须先做部署面对账（live 与仓内镜像 md5 是否漂移），否则可能白改——这一步是 W1 实现包的第一个切片，不属本批。
5. **本仓没有「云端发起、设备确认」的写确认环先例**：扣分确认需要 front 持有 pending 意图、设备只回传决定不回传数值。三个可复用先例齐备（覆盖层演出 = `char` view 与提醒弹窗；设备回执 = alert 渲染即回执；front per-connection pending + 超时巡检 = `pending_stop` 10 秒窗口），但**协议形状**必须新立：新增 1 个 view（`points_confirm`）+ 新增 1 条上行私有消息（`kidpal_points_confirm`）。架构面与契约面对此**完全空白**。
6. **架构面 5 处 view 基数字面与契约面 2 处即将失真**：白名单 9→10 后，`docs/architecture.md:182`/`:187`/`:200`/`:350`/`:466` 与 `docs/contracts/interface-contract.md:258`/`:267` 共 **7 处活文档**必须同批改（实跑 census 见 §5 基线 A）。
7. **`ec195ec5` / v1.72 的去留需要一次明确处置**：宽读版曾判「回退并入本批」，窄读下整题作废。但**处置结论必须写下来**，否则下一批会再问一次（见 §3.6，含 `git show --stat` 实跑证据）。

### 0.5 非目标（本批不做）

- **不改 `docs/requirements.md`**（v1.73 已 frozen 且为本批行为权威，逐字不回改；§5 第 5 项以 `git hash-object` 双时点核对，防借本批回改）。
- **不改 `docs/glossary.md`**：主线程已随 v1.73 同批改完「激活目标」与「账本分录」两词条（起草期实读确认 `docs/glossary.md:15` 已含「**激活目标是储蓄激励与进度线分母，不再作为任何写入门禁**（v1.73，`261128-points-freeform-deduct`…）」、`:16` 已改「加/扣统一形状」），本批零动作。
- **不改任何实现面文件**：`server/gateway/points.py`、`server/gateway/front/front_app.py`、`server/gateway/display_schema.py`、`server/acceptance/**`、`server/tests/**`、`firmware/**`、`server/deploy/**`（含两份积分 SKILL.md 与 workspace-kidpal `AGENTS.md`）全部交 ③ 拆包（W1 云端 / W2 固件）+ dev-loop；本批只在 §3.3 / §3.5 给清单与处置方向。
- **不动 live 数据**：不连 ECS、不跑迁移、不删线上临时自定义目标「游乐场 100 分」（那是 261124 实现包按 `docs/architecture.md:282` 收口三步的义务，**不并入本批**）。
- **不做设计稿 §2「本批不动清单」37 项列明的任何事**（该清单是本批 T 集的栅栏；逐条对照见 §3.1 与 §3.4）。**唯一经裁定的例外（R1 F1）**：第 19 项「§5.2 场景⑥E 整段保留不动」的封锁范围，经 architect-reviewer 按四查之查 4 裁定为**不覆盖被本批证伪的「兑换门槛」从句**——故 T6 对 `:242` 与 `:308` 各做一处最小半句修订，261125 批写在这两节的**全部行为句逐字保全**（裁定理由逐字见 §4 OQ-1）。除此两处外，第 19 项照旧遵守。特别地：不退役 S-F6.5、不删契约 `target` 四键与 `asset` 闭集、不改 §1.3⑧ `points_ledger`、不改 §四 `kidpal_session_ctx` / `kidpal_points_delete` / `kidpal_points_page` / `kidpal_story_*` / `listen` / `kidpal_keepalive`、不改 §二 课表 MD 与 §三 提醒、不删任何既有契约变更记录段、不改 §5.4 `points/state.json` 数据行与锁行（形状零变化）、不动 §5.5.2 资产登记与五个 `sc-*`、不动 §5.5.4 `points-home` 四态、不升 V9 帧指针、不改 §5.1.1 渲染节点层的 `KP_PAGE_*` 与 `KP_PAGE_COUNT=4`、不重写 §6.5 第 1/2/3 条本体、不给 ADR-020 加 superseded、不立「废库」ADR、不立新 debt 条目。
- **不引入多设备 / 多孩子身份**，不把扣分或目标配置开放给设备端发起（设备只回传 `command_id` 与决定）。
- **不做主动推送家长通知**（裁定 = 被动可查）；**不做加分上限**（S-F6.3 AC2「加分任意金额」不动）；**不做语音删除**（S-F6.3 补充规则仍不做）；**不在本批根治「模型预宣 + 网关注入更正 = 双源话术」的抑制机制**（本批以 prompt 强化 + 确认提示语改由 front 注入缓解，根治另立批）。

### 0.6 spec 关系总说明

本批行为语义**全部有 frozen 需求权威**（v1.73），无一处架构面暗改需求：任意金额任意名目扣分 = S-F6.3 AC1 + AC3；三条护栏 = S-F6.3 AC3；确认弹窗三手势与 10 秒静默取消 = S-F6.3 AC4 + §2.3 矩阵「P3 · 扣分确认子态」行 + WF-F6-03；确认后跳积分本页 / 取消与超时停留原页 = S-F6.3 AC4 末句（v1.73 已按 requirement-reviewer 建议③拆清两支落点）；确认提示语不由对话回复文本承载 = S-F6.3 补充规则；QQ 侧不设确认弹窗 = S-F6.4 AC1 + AC4；家长被动可查 = S-F6.4 AC2；两段软时延 = NFR-PERF-4；断网扣分不可达 = NFR-OFF-1。

**标 `spec-silent` 的三类**（本 PROPOSAL 交实现面的设计载荷，**刻意不写进 canonical**，沿 261125 批纪律防同一事实两处腐烂）：① 结构化拒绝回执的内部形状（reason code 字面、字段名、序列化形态）；② pending 超时值 10 秒是否入契约（本批裁定 = **不入**，契约 §1.3⑨ 只给 `timeout_sec` 缺省示意，行为策略权威承载 = arch §6.5 新增第 4 条，与 `restore` 的「触发时机属行为策略」同型处理）；③ front pending 的数据结构与巡检实现。若 reviewer 认为必须改变 v1.73 已冻结的行为语义，须退回需求面并把新前置条件登记进 spine，不在本批暗改。

---

## 2. 问题、根因与改法（T1…T11 + 契约包三节）

**【新机制 spike 申报】**（判据 = `.claude/references/change-triage.md`「新机制批判定」节）：**本批不引入新机制**——① 新子系统 = 否：扣分复用 `points.py` 单 writer（ADR-018），确认环三个先例齐备（云端发起的覆盖层演出 = §1.3① `char` view 与 §三 提醒弹窗；设备回执 = §三「渲染完成回 JSON-RPC 回执」即渲染即确认；front per-connection pending + 超时巡检 = §5.1.2 的 `pending_stop` 10 秒窗口 `PENDING_STOP_SECONDS`）；② 新外部依赖 = 否：家长审计裁为**被动可查**，不建云端→家长推送通路，§1.2 外部依赖清单零增删；③ 新数据迁移 = 否：`points/state.json` 形状**零变化**（无新键、无退役键，`deduct` 分录与既有分录同六键，历史 `reason="兑换游乐场"` 分录原样保留可读可渲染），不跑一次性迁移脚本。故 ①②③ 三种 spike 相位结论均不适用。**存疑向严的兜底**：确认环是本仓**第一个 front 持有 pending 跨设备往返的写确认环**，host 假设备验不出真机 WS 时序——若 architect-reviewer 判本批命中新机制，则按相位 ② 处置：实现面切片序最前放最小验证包，其**消费端验收观测** = 「front 下发 `points_confirm` → 真机弹窗 → KEY 确认 → 上行 `kidpal_points_confirm` → 落账 → 屏上余额变化」（可观测、不是生产者自证），首尾 canary = 该往返前后各一次只读 `show` 回执对照；该裁定不改变本批 canonical 落地范围。本稿已把这条往返列为下游实现契约的第 17 项（W2 真机轮第一取证项）。

### T1 · 拒绝面从裸异常字符串升级为执行器单源的结构化回执（本批最实质的架构新增设计点）

**问题**：现行积分拒绝路径只抛英文 `ValueError` 字符串，front 捕获后只写一条 warning 日志就返回，零语音注入、零帧推送——孩子说完一句扣分话，什么都没发生、也什么都没听到。requirements 自 v1.71 起就 frozen 要求「温和拒答并说明」，实现只做了「不落账」半；v1.73 的 S-F6.3 AC3 把这条强化为三条护栏并要求「任何拒绝都必须说出来、不得静默」，且要求说明**真实数值**（「只有 N 分」）。数值只能由执行器产生：front 不做第二份余额算法（契约 §1.3⑦ 生产纪律），模型不得生成任何权威值（契约 §1.6）。裸异常字符串承载不了 reason code 与可播报数值这两件，因此拒绝面的**形状**必须升级。影响面 = 四类拒绝沿（缺事由 / 超当前余额 / 畸形意图 / pending 超时）× 两个通道（设备语音 / QQ），发生频率 = 每一次护栏命中。

**证据**：门槛的唯一实现落点与两条拒绝消息在 `server/gateway/points.py:625-628`（金额必须等于激活目标分值）与 `:638-640`（余额不足），均为裸 `ValueError`；front 侧静默分支在 `server/gateway/front/front_app.py:1069-1073`，同函数 `:1081-1100` 的短窗去重分支**已有**可复用的语音注入链（`build_speech_injection` + `_send_engine_leg_frames`，ADR-003 音频链）。真机拒绝文本逐字与三段取证见 §0.4 第 1 条。架构面现状（本 T 的落地对象）：

原文（`docs/architecture.md:207` §5.1.2 points.py 组件行尾句，逐字；起草期 `grep -cF` 实测命中 = 1）：

```text
不得各自硬编一份预置默认分值（ADR-020）。 |
```

原文（`docs/architecture.md:243` §5.2 场景⑥ 尾段拒绝句子串，逐字；实测命中 = 1）：

```text
句式不完整不执行；兑换分值不等于当前激活目标或余额不足时拒绝且不写账；
```

**根因**：`docs/architecture.md:238` 的 §5.2 场景⑥A 只写了成功与短窗去重两条出路，**拒绝沿在架构面是空白**；§5.1.2 的 points.py 组件行只钉了「唯一确定性 writer」与「合并单源」两条**写侧/读侧**单源纪律，没有钉「拒绝也是执行器单源产出、且必须结构化」。缺口的本质不是「实现漏了一句语音」，而是**架构面从未把拒绝当作一条需要设计的出路**——于是实现面按最省事的方式（抛异常）处理，异常被上层吞掉，缺陷1 长期不可见。

**改法**：两处。① §5.1.2 points.py 组件行尾句之后接一句「护栏单源 + 结构化拒绝回执」纪律，点名三类消费方不得重复实现或预判护栏，并钉死「不返回裸异常字符串」。② §5.2 场景⑥ 尾段把「兑换分值不等于当前激活目标或余额不足」这条已随门禁退役的拒绝判据，替换为新的三类拒绝判据 + 「拒绝必须对孩子可见」+ 「不推 `points_home`（不伪造成功回执）」。契约面承载在 T10 的 §1.5.7 两句（结构化回执由执行器单源产生、front 只装配话术）；拒绝沿的端到端链路承载在 T5 的 §5.2 ⑥A。`spec 关系 = within-spec`（S-F6.3 AC3 三条护栏 + 「任何拒绝都必须说出来」）+ `spec-silent`（reason code 字面、字段名与序列化形态）。

替换后（`docs/architecture.md:207` 组件行尾句，逐字；原句逐字保留并在其后接续）：

```text
不得各自硬编一份预置默认分值（ADR-020）。扣分护栏（单笔 ≤ 当前余额、事由必填、分值为正整数）是执行器单源校验，通道侧不得重复实现或预判；**拒绝以结构化回执返回（reason code + 可播报数值：当前余额 / 还差多少），不返回裸异常字符串**——数值只能由执行器产生，front 只做话术装配、不另算余额，模型不得生成任何权威值（ADR-021）。 |
```

替换后（`docs/architecture.md:243` §5.2 场景⑥ 尾段拒绝句，逐字）：

```text
句式不完整不执行；扣分超过当前余额、缺事由或分值非正整数时拒绝且不写账，且**拒绝必须对孩子可见**——front 依执行器结构化回执注入一句如实说明（含真实数值），绝不静默返回，也绝不推送 points_home 伪造一次没有发生的记账；
```

目标文件：`docs/architecture.md`（改）

### T2 · §2.4 原则 3 归属注记 + §4 两条 NFR 映射行（扣分护栏与 pending 属可机判执行层；NFR-PERF-4 拆两段）

**问题**：三处映射与归属声明即将失真。① §2.4 原则 3 的「积分同型切分注记」列举了 gateway 可机判执行层的成员（命令校验 / 余额重算 / 目标配置不变量 / 原子持久化），但本批新增的两件——扣分护栏与确认环 pending 意图管理——不在列举内；不补，实现面就可能把「护栏该谁判」「pending 该谁持有」理解成 LLM 或设备的事。② §4 的 NFR-PERF-4 行现写「记账/兑换到积分页刷新（软时延）」，一行承载一段时延；v1.73 已把该 NFR 重写为**两段**（说完 → 确认弹窗出现、确认 → 积分页刷新出新余额），映射行不拆就无法指向承载机制。③ §4 的 NFR-OFF-1 行措辞不含扣分，且没有说明「断网时确认覆盖层不可达」这条 v1.73 新钉的边界。

**证据**：原文（`docs/architecture.md:103` §2.4 原则 3 积分同型切分注记尾句，逐字；实测命中 = 1）：

```text
命令校验、余额重算、目标配置不变量和原子持久化是 gateway 可机判执行层（points.py 单 writer），与 ADR-002/ADR-004 的混合分层同型，不解释为允许 front 或 QQ 各自发明业务规则。
```

原文（`docs/architecture.md:153` §4 NFR-PERF-4 整行，逐字；实测命中 = 1）：

```text
| NFR-PERF-4 记账/兑换到积分页刷新（软时延） | front 截获薄意图 → points.py 确定性执行 → 权威 points_home 推送（阈值权威 = requirements NFR-PERF-4〔软时延、真机调优定数〕，不在架构写数） | §5.1.2 points.py 组件行 / §5.2 场景⑥ / §6.6 |
```

原文（`docs/architecture.md:157` §4 NFR-OFF-1 行尾段子串，逐字；实测命中 = 1）：

```text
+ 积分只驻云端、设备无离线写队列（points 行，§5.4 / §6.2） | §6.2 / §5.4 |
```

需求面权威 = v1.73 的 NFR-PERF-4（「扣分拆**两段**：①『说完 → 确认弹窗出现』；②『确认 → 积分页刷新出新余额』。**阈值待真机调优定数**，不得写死为验收值（不新增阈值语义）」）与 NFR-OFF-1 积分边界（「断网时积分本**不可写**——语音/QQ 记账与扣分失败给可见安抚」）。

**根因**：§4 是「需求↔架构接缝」表，需求面一改阈值结构，映射行就必须跟着改指向，否则 planner 与 acceptance-author 从 NFR 找不到承载机制；§2.4 原则 3 是本仓「哪些事归可机判执行层」的归属总纲，新机制入册前必须在此登记归属，这是 ADR-002「可机判性切分」的既有纪律。

**改法**：三处。① 原则 3 尾句后接一条扣分护栏同型注记，把「护栏 + pending 意图管理」登记为 gateway 可机判执行层，并显式写「目标配置不变量保留」（防止注记被误读为本批动了目标配置）。② NFR-PERF-4 行整行重写为两段，机制位置列补 §5.1.2 front 组件行与 §6.5 第 4 条。③ NFR-OFF-1 行尾段补扣分与确认覆盖层不可达。`spec 关系 = within-spec`（两条 NFR 的 v1.73 措辞）+ `spec-silent`（阈值数值，架构面不写数）。

替换后（`docs/architecture.md:103` 原则 3 尾句，逐字；原句逐字保留并接续）：

```text
命令校验、余额重算、目标配置不变量和原子持久化是 gateway 可机判执行层（points.py 单 writer），与 ADR-002/ADR-004 的混合分层同型，不解释为允许 front 或 QQ 各自发明业务规则。**扣分护栏同型注记（`261128-points-freeform-deduct`，2026-11-28）**：目标配置不变量保留（激活目标仍是唯一储蓄目标与进度线分母），扣分护栏（单笔 ≤ 当前余额、事由必填）与确认环 pending 意图管理（command_id 唯一键、按连接持有、超时丢弃）同属 gateway 可机判执行层，不是 LLM 业务生成——模型只产薄意图、不预判护栏结果、不持有 pending 状态、不生成确认帧任何字段（ADR-021 / ADR-022）。
```

替换后（`docs/architecture.md:153` NFR-PERF-4 整行，逐字）：

```text
| NFR-PERF-4 记账/扣分到积分页刷新（软时延，扣分拆两段） | 第一段「说完 → 确认弹窗出现」= front 截获 deduct 薄意图 → 建 command_id → 依 points.py 只读状态算扣后余额 → 下发 points_confirm 覆盖层帧（同刻注入确认提示语）；第二段「确认 → 积分页刷新出新余额」= 设备上行 kidpal_points_confirm → points.py 确定性执行 → 权威 points_home 推送（阈值权威 = requirements NFR-PERF-4〔两段软时延、真机调优定数〕，不在架构写数） | §5.1.2 points.py 与 front 组件行 / §5.2 场景⑥A / §6.5 第 4 条 / §6.6 |
```

替换后（`docs/architecture.md:157` NFR-OFF-1 行尾段，逐字）：

```text
+ 积分只驻云端、设备无离线写队列（记账与**扣分**同此，points 行，§5.4 / §6.2）；扣分确认覆盖层由云端帧驱动，断网时无帧即不可达，扣分与记账同走一条可见失败路径、不本地排队补写 | §6.2 / §5.4 |
```

目标文件：`docs/architecture.md`（改）

### T3 · §5.1.1 设备端组件三行：points_page 职责追加确认覆盖层子态 + view 路由与 MCP 工具面 9→10

**问题**：设备端三行的职责与基数即将失真。① 页面组件行的 `points_page` 职责列举了「P3 积分主页、详细账本、删除确认、分页游标与 RAM 缓存」五项，本批新增的扣分确认覆盖层子态不在内——不补，W2 固件包没有架构级职责依据。② view 路由行写「9 view 白名单路由」并逐个列举，白名单 9→10 后该行既是基数漂移也是枚举缺项。③ MCP 工具面行写「扩至 9 view」，且有一处**语义陷阱**：该行现写「积分权威帧只更新 RAM 缓存并按 `restore` 决定是否接管前台」，而 `points_confirm` 是**前台覆盖层演出帧、不属 restore 数据更新**，若不显式排除，实现面会把确认帧当恢复帧处理（只填缓存不弹窗）= 确认环直接失效。

**证据**：原文（`docs/architecture.md:181` 页面组件行内 `points_page` 职责子串，逐字；实测命中 = 1）：

```text
`points_page` 承载 P3 积分主页、详细账本、删除确认、分页游标与 RAM 缓存；
```

原文（`docs/architecture.md:182` view 路由行前半，逐字；实测命中 = 1）：

```text
| view 路由 | `display/view_router.c` | 9 view 白名单路由（text/home/control/char/schedule/story_list/story_text/points_home/points_ledger），UNKNOWN 拒绝；
```

原文（`docs/architecture.md:187` MCP 工具面整行，逐字；实测命中 = 1）：

```text
| MCP 工具面 | `mcp_server.cc` | `kidpal/display` 工具说明与路由扩至 9 view；积分权威帧只更新 RAM 缓存并按 `restore` 决定是否接管前台；删除账本分录经 §四 `kidpal_points_delete` 上行，分页经 `kidpal_points_page` 上行，均不走 MCP display 反向调用。 |
```

设备侧零计数常量的实证（起草期实跑，命令与输出见 §5 基线 A）：`firmware/main/display/view_router.c` 按 view 名逐条 `strcmp` 路由，全文无 `COUNT` / `NUM_` / `= 9` 类计数常量（`grep -nE "COUNT|_N\b|NUM_|= *9\b"` 对 `view_router.c` 与 `view_router.h` 零命中），故 9→10 在固件路由层**只是加一条分支**；既有 points 分支形态在 `view_router.c:62-69`（`points_home` / `points_ledger` 各一条 `strcmp`，注释自陈「additive 尾部追加…数值码 7/8 只增不改，既有 0..6 零偏移」），子页判定在 `:141-152`。

**根因**：本仓的设备端组件行是「职责 + 基数 + 枚举」三合一的写法，任何 wire 面加法都会同时打到三处；而 `restore` 语义是 260923 批为「后台数据更新不抢前台」立的，它的前提是**该帧只承载数据**——覆盖层演出帧不满足这个前提，必须显式排除，否则旧规则会静默吞掉新帧。

**改法**：三行各改一处，全部为「原句保留 + 追加」形态。① `points_page` 职责列举插入扣分确认覆盖层子态（含布局复用来源、10 秒静默取消、上行回执载体三项要点），**进度线 / 分页 / RAM 缓存三项职责保留原文**（设计稿 §2 不动清单第 30 项）。② view 路由行基数 9→10、枚举补 `points_confirm`、补一句 additive 与零偏移纪律，**UNKNOWN 拒绝语义不变**。③ MCP 工具面行基数 9→10、补 `points_confirm` 的 restore 例外、上行枚举补 `kidpal_points_confirm`。`spec 关系 = within-spec`（S-F6.3 AC4 + §2.3 矩阵「P3 · 扣分确认子态」行 + WF-F6-03）。

替换后（`docs/architecture.md:181` 页面组件行子串，逐字）：

```text
`points_page` 承载 P3 积分主页、详细账本、删除确认、**扣分确认覆盖层子态**（`points-deduct-confirm`，复用删除确认同族布局与坐标；10 秒无操作静默取消；处置结果经 §四 `kidpal_points_confirm` 上行回执）、分页游标与 RAM 缓存；
```

替换后（`docs/architecture.md:182` view 路由行前半，逐字）：

```text
| view 路由 | `display/view_router.c` | 10 view 白名单路由（text/home/control/char/schedule/story_list/story_text/points_home/points_ledger/points_confirm），UNKNOWN 拒绝；`points_confirm` 为 261128 additive 追加（9→10），既有 9 个数值码零偏移、路由按 view 名逐条比对、无计数常量；
```

替换后（`docs/architecture.md:187` MCP 工具面整行，逐字）：

```text
| MCP 工具面 | `mcp_server.cc` | `kidpal/display` 工具说明与路由扩至 10 view；积分权威帧只更新 RAM 缓存并按 `restore` 决定是否接管前台——**`points_confirm` 例外：它是前台覆盖层演出帧（与提醒弹窗同族），不属 restore 数据更新，「只更新 RAM 缓存」那半句对它不适用，`data.restore` 键不得出现**；删除账本分录经 §四 `kidpal_points_delete` 上行，分页经 `kidpal_points_page` 上行，扣分确认回执经 §四 `kidpal_points_confirm` 上行，均不走 MCP display 反向调用。 |
```

目标文件：`docs/architecture.md`（改）

### T4 · §5.1.2 服务端组件四行：front 确认环六步职责 + display_schema 来源门禁 + QQ skill 扣分子命令

**问题**：服务端四行是确认环的机制权威落点，现状全部空白或即将失真。① front 行的「积分面」只写了「校验薄意图 → 建 command_id → 调 points.py 执行 → 按真实结果答复与推送」这条**直通链**，没有「先确认再执行」的分叉；确认环的六步职责（建 command_id / 按连接持有 pending / 下发确认帧 / 消费上行回执 / 执行 / 推送与播报）、拒绝与超时沿必须注入语音、bootstrap 不恢复 pending 三件都无处登记。② display_schema 行写「9 view 白名单」并把网关决定类枚举为 `add_points` / `redeem_points`。③ QQ 积分 skill 行没有扣分子命令，也没有「QQ 侧不走确认环」这条关键差异。

**证据**：原文（`docs/architecture.md:198` front 行积分面尾句，逐字；实测命中 = 1）：

```text
front 不做第二份余额算法，所有成功/拒绝均以 points.py 回执为准。
```

原文（`docs/architecture.md:198` front 行主动展示句子串，逐字；实测命中 = 1）：

```text
设备主动语音记账/兑换成功或短窗去重命中时例外，主动展示积分主页。
```

原文（`docs/architecture.md:200` display_schema 行前半，逐字；实测命中 = 1）：

```text
| display 校验 | `gateway/display_schema.py` | 9 view 白名单 + 积分 shape floor + 来源门禁。
```

原文（`docs/architecture.md:200` display_schema 行后半，逐字；实测命中 = 1）：

```text
`add_points` / `redeem_points` 由 front 截获执行，引擎来源的同名列举不进入设备控制路由；front 自推的权威 points 帧走既有 self_push 通路。 |
```

原文（`docs/architecture.md:208` QQ 积分 skill 行尾句，逐字；实测命中 = 1）：

```text
歧义命令用普通 QQ 文本报错并给可重述格式，删除以稳定记录 id 或最近列表序号定位。 |
```

per-connection pending 的既有先例（起草期实读，非本批 manifest 目标，逐字见 §3.5 证据块）：`docs/architecture.md:198` front 行自陈「**`pending_stop` → 受保护态，禁止当刻 cancel 与当刻释放**，交既有 10 秒巡检（`PENDING_STOP_SECONDS`）」——本批的 pending 扣分意图与之同型（按连接持有、超时巡检丢弃），是 ADR-022 的先例依据之一。需求面权威 = S-F6.4 AC1（「**扣分同 S-F6.3 规则**…**QQ 侧不设确认弹窗**（家长消息本身即确认，一次性可判见 AC4）」）。

**根因**：front 行现有措辞把「校验」与「执行」写成一步，隐含假设是**薄意图一旦通过校验就该落账**；确认环打破了这个假设——通过校验只意味着可以**问孩子**，落账要等设备回执。这个分叉必须显式写进组件职责，否则实现面会把 pending 建成一个可有可无的中间态。display_schema 行的 `restore` 与来源门禁同 T3 的根因。QQ 侧不走确认环是一条**差异**而非遗漏，必须写清依据（家长消息本身即确认 + 「一次性可判」是 frozen 硬约束），否则实现面会给 QQ 也加一层确认、直接违 S-F6.4 AC4。

**改法**：四处，全部「原句保留 + 追加」。① front 行积分面尾句后接确认环六步职责 + 拒绝与超时沿必须注入语音（四类各一句、且不推 `points_home`）+ pending 10 秒超时丢弃 + bootstrap 不恢复 pending；「front 不做第二份余额算法」逐字保留。② front 行「记账/兑换成功」改「记账/扣分成功」并补确认后跳页与取消超时不跳页的落点差异。③ display_schema 行基数 9→10、动作枚举 redeem→deduct、补 `points_confirm` 来源门禁（仅 front 自推、引擎侧恒拒转）与 `redeem_points` 退役后的处置。④ QQ skill 行补 `deduct` 子命令 + QQ 侧不走确认环 + 目标配置三子命令职责不变。`spec 关系 = within-spec`（S-F6.3 AC3/AC4、S-F6.4 AC1/AC4）+ `spec-silent`（pending 数据结构与巡检实现）。

替换后（`docs/architecture.md:198` front 行积分面尾句，逐字；原句逐字保留并接续）：

```text
front 不做第二份余额算法，所有成功/拒绝均以 points.py 回执为准。**扣分确认环（`261128-points-freeform-deduct`，ADR-022）**：front 截获 `deduct_points` 薄意图后**不立即执行**，而是① 建立唯一 `command_id` ② 按**本连接**持有 pending 扣分意图（command_id → {points, reason}）③ 依 points.py 只读状态算出扣后余额、以 self_push 下发契约 §1.3⑨ `points_confirm` 覆盖层帧，并同刻经既有 `kidpal_speak` 引擎腿注入确认提示语（ADR-003 音频链；提示语不由模型回复文本承载，避免「回复已说扣好啦、弹窗还没确认」两层打架）④ 消费契约 §四 `kidpal_points_confirm` 上行回执（只认 command_id 与决定，**设备不回传数值**）⑤ 按本连接权威校验 pending 在场且未超时，决定为确认才交 points.py 执行、推 `points_home` 并播报真实结果。**拒绝沿与超时沿必须注入语音、不得静默**：缺事由 / 超当前余额 / 畸形意图 / pending 超时四类各注入一句如实说明（数值取执行器结构化回执，front 只装配话术），且**一律不推 `points_home`**——不伪造一次没有发生的记账。pending 10 秒超时丢弃；**连接期 bootstrap 不恢复 pending 确认帧**（确认环只在发起它的那个语音回合内有效、跨连接不恢复，避免重连后弹出过期确认）；无腿 / 注入失败 = 降级留痕，绝不阻断拦截消费。
```

替换后（`docs/architecture.md:198` front 行主动展示句，逐字）：

```text
设备主动语音记账/扣分成功或短窗去重命中时例外，主动展示积分主页（扣分**确认后**跳积分本页展示新余额，与加分行为对齐；**取消与超时停留原页、不跳页**——requirements S-F6.3 AC4 末句两支落点）。
```

替换后（`docs/architecture.md:200` display_schema 行前半，逐字）：

```text
| display 校验 | `gateway/display_schema.py` | 10 view 白名单 + 积分 shape floor + 来源门禁。
```

替换后（`docs/architecture.md:200` display_schema 行后半，逐字）：

```text
`add_points` / `deduct_points` 由 front 截获执行，引擎来源的同名列举不进入设备控制路由；front 自推的权威 points 帧走既有 self_push 通路。`points_confirm` 的完整帧同样**仅 front 自推可下发、引擎侧来源恒拒转**（它是 front 依 points.py 只读状态装配的覆盖层演出帧，模型不得生成其任何字段）。`redeem_points` 已随 `261128-points-freeform-deduct` 退役、不再是网关决定类成员；front 对其保留一个版本的显式拒绝 + 语音说明（不静默、不当 deduct 执行），引擎来源同名 action 恒拒。 |
```

替换后（`docs/architecture.md:208` QQ 积分 skill 行尾句，逐字；原句逐字保留并接续）：

```text
歧义命令用普通 QQ 文本报错并给可重述格式，删除以稳定记录 id 或最近列表序号定位。扣分经 `deduct` 子命令进同一执行器、同一护栏（单笔 ≤ 当前余额、事由必填），**QQ 侧不走确认环**——家长消息本身即确认，且 requirements S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」是硬约束；拒绝以普通 QQ 文本一次性报错、不追问。目标配置三子命令（新增 / 切换 / 删除）与改预置分值子命令职责不变（ADR-020）。 |
```

目标文件：`docs/architecture.md`（改）

### T5 · §5.2 场景⑥ 运行视图：⑥A 重写为确认环链路 + 拒绝沿可见，⑥B QQ 扣分，⑥C bootstrap 不恢复 pending

**问题**：§5.2 场景⑥ 是积分面的端到端行为权威，现状三处不足以承载本批。① ⑥A 把语音积分写成一条直通链（薄意图 → 校验 → command_id → 串行执行 → 播报与推送），既没有「先确认再执行」的分叉，也**完全没有拒绝沿**——只写了成功与不完整句两条出路。这正是缺陷1（拒绝静默）能在架构面长期隐形的地方：一个不被架构描述的分支，实现面就不会为它设计可见性。② ⑥B 的 QQ 侧没有扣分命令，也没有「不走确认环」这条差异。③ ⑥C 的冷启动恢复推送没有排除 pending 确认帧——不写清，重连后可能弹出孩子早已离开语境的过期确认。

**证据**：原文（`docs/architecture.md:238` §5.2 场景⑥A 整行，逐字；实测命中 = 1）：

```text
A. 设备语音：设备在积分主页/详细账本发起会话时先送 `kidpal_session_ctx`（points_home / points_ledger，详细账本可带 selected_id）→ front 从 points.py 取当前余额、激活目标与被选分录，经既有内部注入通道形成有界账本摘要 → ASR/OpenClaw 只产 add_points / redeem_points 薄意图 → front 校验并生成稳定 command_id → points.py 串行执行 → front 按真实回执播报结果并推送 points_home。成功或短窗去重命中时该主动语音路径展示 P3 积分主页；不完整句不产动作、只走普通对话。
```

原文（`docs/architecture.md:239` §5.2 场景⑥B 尾句，逐字；实测命中 = 1）：

```text
设备在其他页不抢前台，积分页在屏时原地刷新。任何路径不得调用 ask_user。
```

原文（`docs/architecture.md:240` §5.2 场景⑥C 尾句，逐字；实测命中 = 1）：

```text
revision 不一致或游标失效时回最新首页并令设备清空旧分页缓存，不静默拼接不同版本。
```

**根因**：⑥A 写于 261103 批，当时的积分写入只有加分一条路径——加分是「自报即到账」，没有确认环节，也几乎没有拒绝沿（只有畸形句与去重）。本批引入的扣分同时带来**写前授权**（确认环）与**三类护栏拒绝**，两者都是新出路，必须在运行视图里显式成形；否则实现面只能从组件行反推链路，而组件行不承载时序。

**改法**：⑥A 整行重写为「加分支 / 扣分支（确认环）」双出路 + 拒绝与超时沿可见段；`kidpal_session_ctx` 摘要注入段（含**激活目标**）**逐字保留不动**（设计稿 §2 不动清单第 15 项：窄读下「front 从 points.py 取余额、激活目标、最近记录」继续为真，宽读版判它要改的结论已撤回）。⑥B 尾句后追加 QQ 扣分与不走确认环。⑥C 尾句后追加 bootstrap 不恢复 pending。`spec 关系 = within-spec`（S-F6.3 AC1/AC3/AC4、S-F6.3 补充规则、S-F6.4 AC1/AC4）。

替换后（`docs/architecture.md:238` §5.2 场景⑥A 整行，逐字）：

```text
A. 设备语音：设备在积分主页/详细账本发起会话时先送 `kidpal_session_ctx`（points_home / points_ledger，详细账本可带 selected_id）→ front 从 points.py 取当前余额、激活目标与被选分录，经既有内部注入通道形成有界账本摘要 → ASR/OpenClaw 只产 add_points / deduct_points 薄意图（模型不产 target id、不产负 delta、**不产 `points_confirm` 的任何字段**）→ front 校验并生成稳定 command_id，此后**分两支**。**加分支**：front 直接交 points.py 串行执行 → 按真实回执播报结果并推送 points_home；成功或短窗去重命中时该主动语音路径展示 P3 积分主页。**扣分支（确认环，`261128-points-freeform-deduct`，ADR-022）**：front **不立即执行**——① 按本连接持有 pending 扣分意图（command_id → {points, reason}）② 依 points.py 只读状态算出扣后余额 ③ 以 self_push 同刻下发契约 §1.3⑨ `points_confirm` 覆盖层帧与确认提示语的 `kidpal_speak` 注入（ADR-003 音频链；提示语不由模型回复文本承载，避免「回复已说扣好啦、弹窗还没确认」两层打架）④ 设备整屏覆盖弹窗压在孩子**当前所在页**之上（不先跳页），KEY 短按 = 确认 / BOOT 任一手势 = 取消 / 10 秒无操作 = 静默取消 / 其余手势不响应，覆盖层内页点消失、BOOT 不翻页 ⑤ 设备上行契约 §四 `kidpal_points_confirm`（**只回传 command_id 与决定、不回传数值**）⑥ front 按本连接权威校验 pending 在场且未超时：确认 = 交 points.py 执行 + 推 points_home + 播报真实结果 + 设备跳积分本页；取消或超时 = 不落账、不跳页、注入一句轻回应。**拒绝与超时沿一律可见**：缺事由 / 超当前余额 / 畸形意图 / pending 超时四类各注入一句如实说明（数值取执行器结构化回执，front 只装配话术、不另算余额），且**一律不推 points_home**——不伪造一次没有发生的记账。确认 / 取消 / 超时后覆盖层关闭，语音轮按既有会话结束规则**回落原页**，不得强行恢复播报态、更不得回落首页。不完整句不产动作、只走普通对话。
```

替换后（`docs/architecture.md:239` §5.2 场景⑥B 尾句，逐字；原句逐字保留并接续）：

```text
设备在其他页不抢前台，积分页在屏时原地刷新。任何路径不得调用 ask_user。扣分命令（`deduct`）走同一执行器与同一护栏（单笔 ≤ 当前余额、事由必填），**QQ 侧不走确认环**——家长消息本身即确认，且 S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」是硬约束；拒绝以普通 QQ 文本一次性报错、不追问。
```

替换后（`docs/architecture.md:240` §5.2 场景⑥C 尾句，逐字；原句逐字保留并接续）：

```text
revision 不一致或游标失效时回最新首页并令设备清空旧分页缓存，不静默拼接不同版本。连接期 bootstrap 的恢复推送**不含 pending 扣分确认帧**——确认环只在发起它的那个语音回合内有效、跨连接不恢复，避免重连后弹出过期确认（孩子早已不在那个语境里）；断连即丢弃 pending，不落账、不补发。
```

目标文件：`docs/architecture.md`（改）

### T6 · §5.3.3 新增部署序与四格中间态条 + §5.4 积分渲染缓存行追加 pending command_id + §5.2 ⑥E 与 §5.4 尾段「兑换门槛」残留最小半句对账（R1 F1）

**问题**：三类空白/失真。① §5.3.3 运维面现有七条，261125 批新增的那条只覆盖「出厂种子换代与线上收口」，没有一条说明本批的部署序；而本批是**跨端**变更（固件与云端必须都到位才有功能），部署序错了会造成一段功能空窗，且四格中间态的安全性结论（两格都 fail-safe）目前只在设计稿里、不在 canonical。② §5.4 的「积分渲染缓存」行列举了设备 RAM 里的五件缓存物，pending 确认帧的 `command_id` 不在内——不登记，实现面可能把它写进 NVS/SD（违介质禁令）或试图跨连接恢复（违 ⑥C 新条）。③ **（R1 F1 增补）** §5.2 场景⑥E（`:242`）与 §5.4 尾段（`:308`）各留一处「兑换门槛」措辞——这两行是**现行有效的机制描述**（不是 append-only 历史账），planner 与 builder 会当权威读；本批退役兑换门禁后，它们描述的行为在系统中**已无实体**，即本批自身改动直接证伪了它们。

**证据**：原文（`docs/architecture.md:282` §5.3.3 末条尾句，逐字；实测命中 = 1；本 T 的新条以它为定位锚，紧接其后成为该节第八条）：

```text
三项齐备才算收口，「已经改过文件」不是证据。
```

原文（`docs/architecture.md:299` §5.4 积分渲染缓存整行，逐字；实测命中 = 1）：

```text
| 积分渲染缓存 | 设备 RAM | 固件 | 缓存 points_home、已取账本页、revision、游标与当前选中 id；掉电即失，禁止写 NVS/SD | 重启后靠恢复推送和按需分页重建 | 契约 §1.3⑦⑧ / §四 |
```

原文（`docs/architecture.md:242` §5.2 场景⑥E 内「兑换门槛」子串，逐字；起草期与 architect-reviewer R1、主线程三方各自 `grep -cF` 实测命中均 = 1）：

```text
激活项改值后设备端进度线刻度与兑换门槛随新分值更新
```

原文（`docs/architecture.md:308` §5.4 尾段内「兑换门槛」子串，逐字；三方各自 `grep -cF` 实测命中均 = 1）：

```text
静默退回会把家长配的值悄悄改掉，并连带改掉兑换门槛
```

`points/state.json` 形状零变化的依据（起草期实读，非本批 manifest 目标）：`server/gateway/points.py` 的 `ENTRY_KEYS` 为分录六键（id / delta / reason / occurred_at / balance_before / balance_after），`deduct` 分录与既有 `add` / `redeem` 分录**同六键**；state 顶层键族（revision / balance / entries / targets / active_target / preset_points / receipts）本批**零增零删**，故无迁移、无退役键、历史 `reason="兑换游乐场"` 分录原样可读可渲染。残留全量 census 与逐处归类见 §3.4（canonical 四件共 7 行，其中 contract `:192` 由 T10 的 K1 处置、ADR `:173`/`:174`/`:175` 由 T11 的 amend 注记承载、requirements `:950` 属 §9 版本行 append-only 历史，剩 arch 两行即本 T 的第 ③ 项）。

**根因**：① 架构文档把「部署后核验」写成引擎补丁与端口的核验清单，261125 批才第一次把**数据面换代**当运维面一等公民；本批要补的是第三类——**跨端 wire 加法的部署序**。它的性质与 261125 那条不同：不是「顺序错了会坏数据」，而是「顺序错了会有一段功能空窗」，因此必须把四格中间态的安全性结论一并写下，否则下一个接手的人会把强推荐误读成硬约束（宽读版就误判过一次，见 §0.3）。② pending 是新引入的易失状态，未登记进数据视图就会被实现面误当持久业务副本。③ 残留的根因是**退役一个机制时，只扫了「以该机制为主语」的句子，漏了「以该机制为从句宾语」的句子**——`:242` 的主语是「改值联动」、`:308` 的主语是「fail-loud 的必要性」，「兑换门槛」在两处都只作宾语出现，因此按主题词扫描时不显形。这也解释了为什么设计稿 §2 不动清单第 19 项会把它一并封住：该条的立法意图是**防宽读式过度扩张**（整段删除 ⑥E、撤销 261125 的目标配置能力），而不是冻结一个被本批证伪的从句。

**改法**：① §5.3.3 末尾追加一条运维条目，写清 wire 变更性质（全 additive、`points_home` 形状零改动）、零 state 备份/零迁移/零过渡容忍代码的依据、部署序（先烧固件后部署云端、prompt 三面同窗 + md5 核验）、四格中间态逐格判定、以及「强推荐而非硬约束」的诚实标注与「合并 ≠ 部署」的口径。② §5.4 渲染缓存行追加 pending `command_id`（易失、掉电即失、不恢复），格式权威列补 §1.3⑨。③ **（R1 F1，architect-reviewer 按查 4「镜像句边界 / 牵连面完整」裁 OQ-1=(a)）** `:242` 与 `:308` 各做**最小半句修订**：只把失真的「兑换门槛」子句换成存续事实（进度线刻度），`:242` 另补一句「目标分值不再是写入门禁 + ADR-021」把机制退役的指针就地留下；**261125 批在 ⑥E 与 §5.4 尾段写的全部行为句逐字保全**（只认预置 id、只改分值、同一把尺、零分录、不改余额、只 bump revision、同族幂等与同值 no-op、合并点唯一、覆盖不落 state、缺席即种子不迁移、显式值跨换代存活、fail-loud、直读路径同规则、ADR-001 三面相等），故不构成对不动清单第 19 项立法意图的侵犯。本批是 v1.73（同日改 S-F6.5 AC5 删「与兑换门槛」联动）之后第一个架构面批，正是镜像对账的自然时点。`spec 关系 = within-spec`（Q-B「不留容忍、同窗一次性切换」在窄读下天然满足；S-F6.5 AC5 的刻度联动语义）。

追加（oldStr = 上方锚块即 `docs/architecture.md:282` 该条尾句〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + 本块；即新条紧接 §5.3.3 现末条之后成为该节第八条，多行 newStr 按 §5 基线 H 用 CRLF）：

```text
- **扣分链路的部署序与四格中间态（`261128-points-freeform-deduct`）**：本批 wire 变更**全部 additive**（display 白名单 9→10 + 新增上行 `kidpal_points_confirm`），`points_home` 帧形状**零改动**（`target` 四键保留、分录六键保留），故**无需 state 备份、不跑迁移、不需要任何过渡容忍代码**——`points/state.json` 形状零变化（无新键、无退役键，历史兑换分录原样保留可读可渲染），固件侧 `points_page.c` 的「revision / balance / target 必带」校验原样保留即继续为真。部署序 = **先烧固件（W2）、后部署云端（W1）**，prompt 三面与云端同窗铺放并 md5 核验，两步压在同一窗口内完成。四格中间态：① 新固件 + 旧云端 = **零回归安全**（新固件认识 `points_confirm` 但旧 front 永不发它，弹窗永不出现；`points_home` 形状未变，积分页与进度线完全正常）；② 旧固件 + 新云端 = **账本安全但体验劣化**（旧固件 view_router 按 UNKNOWN 拒收 → 弹窗不出现 → front pending 10 秒超时 → 不扣分 fail-safe，但孩子「说了扣分却什么都没发生」，是缺陷1 的翻版），**由部署序排除**；③ 两端都新 = 目标态。两格中间态**都 fail-safe**（账本永不被错误写入），故本部署序是**强推荐而非硬约束**——序错了不坏数据、只造成一段功能空窗。**合并序与部署序无关**（云端与固件文件面不相交，谁先合并皆可）；**合并 ≠ 部署**，设备不在手边时云端可先合 main 但不部署 live，等设备在手时按「烧板 → 部署」一次完成，不采用云端先部署的方案（会落进第 ② 格）。
```

替换后（`docs/architecture.md:299` §5.4 积分渲染缓存整行，逐字）：

```text
| 积分渲染缓存 | 设备 RAM | 固件 | 缓存 points_home、已取账本页、revision、游标与当前选中 id，以及 **pending 扣分确认帧的 `command_id`（易失、掉电即失、不恢复）**；掉电即失，禁止写 NVS/SD | 重启后靠恢复推送和按需分页重建；pending `command_id` 不重建（确认环不跨连接恢复，§5.2 ⑥C） | 契约 §1.3⑦⑧⑨ / §四 |
```

替换后（`docs/architecture.md:242` §5.2 场景⑥E 内子串，逐字；R1 F1；只换失真子句，⑥E 其余全部行为句逐字不动）：

```text
激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）
```

替换后（`docs/architecture.md:308` §5.4 尾段内子串，逐字；R1 F1；只换失真子句，尾段其余全部合并规则句逐字不动）：

```text
静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**
```

目标文件：`docs/architecture.md`（改）

### T7 · §5.5.4 新增 `points-deduct-confirm` 覆盖层态（四态不动、V9 指针不升版）+ §5.5.5 积分静态语义改十选一与判据边界

**问题**：两处开发视图空白。① §5.5.4 的「积分与封皮 UI 态」条列举了 `points-home` 四态、`points-ledger`、`points-delete-confirm`、`story-cover`，本批新增的扣分确认覆盖层态不在内——而它是 W2 固件包的**布局坐标权威落点**（human 裁「不出图」，builder 的坐标权威 = 既有删除确认帧 + 规格单，这条替代关系必须写在 canonical 里）。② §5.5.5 的「积分静态语义」段写「view 白名单由七选一改九选一」「add_points / redeem_points 两类薄意图」「兑换不产目标 id」，三处即将失真；更关键的是它**没有判据边界**——模型面对「兑换铅笔扣五分」该映射到哪个 action，现状无一句话可依据，而这正是 2026-11-26 事故的根因族。

**证据**：原文（`docs/architecture.md:338` §5.5.4 四态子串，逐字；实测命中 = 1；与下一块同行、互不重叠）：

```text
`points-home` 含正常、空账、数据未达、负余额四态；`points-ledger` 为全量可及的分屏列表，
```

原文（`docs/architecture.md:338` §5.5.4 V9 指针句，逐字；实测命中 = 1）：

```text
布局坐标与 1bpp 形态只指 UI-DESIGN-VERSIONS current 对应的 v9 / V9 帧，不在本文件复制像素。
```

原文（`docs/architecture.md:350` §5.5.5 积分静态语义前三句，逐字；实测命中 = 1）：

```text
**积分静态语义**：workspace-kidpal/AGENTS.md 的 view 白名单由七选一改九选一，新增积分回合与 points_home / points_ledger 导航薄载荷、add_points / redeem_points 两类薄意图。模型不得生成余额、目标分值权威值、分录 id、变动前后余额、revision、游标、资产标识或成功回执；只说中性承接语，实际结果由 front 播报。完整句式缺少事由/动作/分值时不产动作，兑换不产目标 id。
```

出图豁免的授权载体（起草期实读）：requirements v1.73 §9 版本行依据列已逐字载明「**触 UI 但 human 2026-11-27 明示跳过出图与看图终拍**（裁『不出图、真机轮看实物』）：uiux-author 仅产 brief 升版与出图规格单，主线程未执行 `shoot_design.mjs`、无 PNG 落 `docs/ui/`、`UI-DESIGN-VERSIONS.md` current 指针不升版；新增覆盖层 `points-deduct-confirm` 复用既有 `points-delete-confirm` 同族布局与坐标（WF-F2-05 同族…）」；spine `openQ.q11` 双处留痕。

**根因**：§5.5.4 是本仓「UI 态清单 + 坐标权威指针」的单一落点，新增一个覆盖层态若不入册，实现面就没有权威可引、只能各自发明坐标；而「不出图」这个 human 豁免使**坐标权威从 PNG 转移到既有同族帧**，这个转移必须在 canonical 里显式成立，否则 W2 包的 launch 预检会卡在「frozen 页图在位」这条判据上（该判据无机器牙，处置见 spine `openQ` 的 L0-10）。§5.5.5 的根因是 prompt 面纪律只写了「不得生成什么」，没写「该怎么映射」——负向纪律不足以约束一个二义的动词（「扣」既曾是兑换句的一部分，现在一律是扣分动作）。

**改法**：① §5.5.4 在 `points-delete-confirm` 之后插入 `points-deduct-confirm` 态（复用同族布局与坐标、信息项、键帽语义、10 秒静默取消、压在语音轮演出之上、覆盖在当前页之上不先跳页），并在 V9 指针句补「本批不升版 + 豁免依据 + 观感终判延至实现包真机轮」；**`points-home` 四态逐字不动**（设计稿 §2 不动清单第 23 项）。② §5.5.5 前三句整体重写：九选一改十选一、两类薄意图改 add/deduct 并注明 redeem 已退役、禁令句扩为含 `points_confirm` 任何字段与「不得代替设备宣布确认结果」、删「兑换不产目标 id」并替换为**判据边界句**。`spec 关系 = within-spec`（S-F6.3 AC1/AC4、S-F6.3 补充规则、WF-F6-03、§2.3 矩阵新行）。

替换后（`docs/architecture.md:338` §5.5.4 四态子串，逐字；`points-home` 四态逐字保留并接续）：

```text
`points-home` 含正常、空账、数据未达、负余额四态（**本批四态不动**）；`points-ledger` 为全量可及的分屏列表，
```

替换后（`docs/architecture.md:338` §5.5.4 V9 指针句，逐字）：

```text
**`points-deduct-confirm`（本批新增，`261128-points-freeform-deduct`）= 扣分确认覆盖层态**：复用 `points-delete-confirm` 同族布局与坐标（WF-F2-05 同族、**不另画新框**），信息项 = 扣几分 + 事由 + 扣后余额，键帽左「确认」右「取消」，另带「10 秒不动就取消」提示；KEY 短按 = 确认扣分、BOOT 任一手势 = 取消回原页、10 秒无操作 = 静默取消回原页、其余手势不响应；它压在语音轮演出之上（页点消失、BOOT 不翻页，与提醒弹窗同族），覆盖在孩子**当前所在页**之上、不先跳页。布局坐标与 1bpp 形态只指 UI-DESIGN-VERSIONS current 对应的 v9 / V9 帧（**本批不升版**——human 2026-11-27 明示「不出图、真机轮看实物」，新增覆盖层复用既有删除确认帧，故 builder 的布局坐标权威 = 既有 `points-delete-confirm` 帧 + uiux-author 出图规格单；观感终判延至实现包真机轮，真机看图后若需改版按 `/requirement-change` 档 2 否回循环重派），不在本文件复制像素。
```

替换后（`docs/architecture.md:350` §5.5.5 积分静态语义前三句，逐字）：

```text
**积分静态语义**：workspace-kidpal/AGENTS.md 的 view 白名单由七选一改九选一、**本批改十选一**（+ `points_confirm`），积分回合与 points_home / points_ledger 导航薄载荷、**add_points / deduct_points 两类薄意图**（`redeem_points` 已随 `261128-points-freeform-deduct` 退役，不再出现在任何 prompt 面）。模型不得生成余额、目标分值权威值、分录 id、变动前后余额、revision、游标、资产标识或成功回执，**也不得生成 `points_confirm` 的任何字段、不得代替设备宣布确认结果**；只说中性承接语，实际结果由 front 播报。完整句式缺少事由/动作/分值时不产记账动作，只说普通答复；**判据边界（本批钉）**：孩子说「兑换 X 扣 N 分」一律映射为 `deduct_points`（`points` = N、`reason` = 孩子说的名目原文、简短不含分值），任意兑换名目都走扣分，**不存在「金额必须等于目标分值」这条判据**；「扣 N 分」在任何语境下都是扣分动作，兑换名目住事由位。
```

目标文件：`docs/architecture.md`（改）

### T8 · §6.5 幂等与一致性：第 2 条补短窗去重的扣分同族，新增第 4 条确认环 pending 意图

**问题**：§6.5 现有三条（传输幂等 / 短窗语义去重 / 分页一致性），本批新增的确认环 pending 意图**不属于任何一条**：它既不是传输幂等（管的是「同一次逻辑命令的重试」，属写后幂等），也不是语义去重（管的是「孩子短窗内重复表达」），更不是分页一致性。不新立一条，pending 的四个关键属性（按连接持有 / command_id 唯一键 / 超时丢弃 / 跨连接不恢复）就无处承载，而它同时是本仓的**跨端协议先例**（ADR-022）——未来任何「云端发起需孩子确认的写动作」都要引它。另外第 2 条现写「以相同正负分值和保守归一化后的事由匹配」，扣分侧是否同族适用需要一句显式确认。

**证据**：原文（`docs/architecture.md:398` §6.5 第 2 条尾句，逐字；实测命中 = 1）：

```text
命中后返回“已记过”回执和当前权威余额，不新增分录；它与 command_id 无关，窗口外同文案仍是合法新命令。
```

原文（`docs/architecture.md:399` §6.5 第 3 条尾句，逐字；实测命中 = 1；本 T 的新条以它为定位锚，紧接其后成为该节第 4 条）：

```text
每页 total 始终为当前全量分录数，items.length 不顶替 total。
```

扣分侧零新机制的依据（起草期实读，非本批 manifest 目标）：`server/gateway/points.py` 的短窗去重按 signed delta 匹配，`redeem_points` 已传负值（`_find_duplicate(full, -int(points), reason, now_dt)`）；`command_id` 传输幂等按裸键存回执、与 `target:` / `delete:` 前缀命名空间隔离。故扣分复用同两条路径、零新机制（spine L0-4）。

**根因**：§6.5 的三条都是「同一个写入被重复触发怎么办」的机制；确认环引入的是**第四类问题——写入之前的授权状态怎么管**。它是状态而非去重，生命周期绑连接而非绑命令，且**必须与传输幂等双层并存**（任一层单独失效都会产生真实缺陷：只有 pending 无回执 = 网络重试重复扣分；只有回执无 pending = 未经孩子确认即落账）。这个「双层互不替代」的关系是新事实，必须写下来。

**改法**：① 第 2 条尾句后追加扣分同族半句（signed delta 匹配、与 `add_points` 共用同一条去重路径、零新机制）。② 新增第 4 条「确认环 pending 意图」，写清六件：按连接持有（不落盘、不进 state、不跨连接恢复）、`command_id` 唯一键、超时丢弃（起步 10 秒、真机调优后回填本节）、与第 1 条的双层关系与各自失效后果、设备只回传决定不回传数值的防伪造依据、三类非法回执的处置。`spec 关系 = within-spec`（S-F6.3 AC4/AC5）+ `spec-silent`（超时数值入 arch 不入契约、pending 数据结构）。

替换后（`docs/architecture.md:398` §6.5 第 2 条尾句，逐字；原句逐字保留并接续）：

```text
命中后返回“已记过”回执和当前权威余额，不新增分录；它与 command_id 无关，窗口外同文案仍是合法新命令。**扣分同族适用**：短窗匹配按 signed delta（负值）与保守归一化后的事由，`deduct_points` 与既有 `add_points` 共用同一条去重路径、零新机制（历史 `redeem_points` 已传负值，形态不变）。
```

追加（oldStr = 上方锚块即 `docs/architecture.md:399` 第 3 条尾句〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + 本块；即新条紧接第 3 条之后成为 §6.5 第 4 条）：

```text
4. **确认环 pending 意图（`261128-points-freeform-deduct`，ADR-022）**：扣分确认环的 pending 意图按**连接**持有——不落盘、不进 `points/state.json`、不跨连接恢复；`command_id` 是唯一键；超时（起步 10 秒，真机调优定数后回填本节）即丢弃并注入一句轻回应。它与第 1 条传输幂等是**双层、互不替代**：pending 管「孩子有没有确认这一次扣分」（**写前授权**，未确认则永不进执行器），command_id 回执管「同一次逻辑命令的重试不重复落账」（**写后幂等**，执行器内）。两层各失效一次即产生真实缺陷——只有 pending 无回执 = 网络重试重复扣分；只有回执无 pending = 未经孩子确认即落账。设备只回传 `command_id` 与决定、**不回传数值**（points / reason / balance_after 一律以 front 持有的 pending 为准），故设备侧无法伪造一笔金额或事由不同的扣分；不在 pending 集合内、跨连接伪造、或超时后迟到的回执一律拒绝且不落账。确认环只在发起它的那个语音回合内有效，断连即丢弃、不补发、不在下一次建连时重弹（§5.2 ⑥C）。
```

目标文件：`docs/architecture.md`（改）

### T9 · §7 接口指针 + 头部 frozen 指针 v1.72→v1.73 + §12 定稿记账行

**问题**：三处指针与记账。① §7 的 display 统一响应块（E1）指针行写「9 view 白名单」并把 front 截获执行的薄意图枚举为 `add_points`/`redeem_points`；该行还残留 261103 批的「本批 + points_home/points_ledger」措辞（从未随后续批刷新），本批一并校正为按批点名。② 头部定名行仍写「需求 = requirements.md，v1.72 frozen，2026-11-24」，而需求面已于 2026-11-28 frozen v1.73。③ §12 变更记录还没有本批 changeId 行——它是本仓架构内容变更的**定稿标记**（`launchPreconditions` 的「支撑语义 → architecture 已冻结」判据 = §12 对应 changeId 行在场），缺行等于本批没有定稿凭据。

**证据**：原文（`docs/architecture.md:466` §7 E1 指针行前半，逐字；实测命中 = 1）：

```text
- **display 统一响应块（E1）**：`{view, data, speech_hint?}`，9 view 白名单（本批 + points_home/points_ledger，完整载荷由 front 单源产生，add_points/redeem_points 为 front 截获执行的薄意图）；引擎剥离 → front 校验（V27）→ mcp 下发；
```

原文（`docs/architecture.md:7` 头部定名行内子串，逐字；实测命中 = 1）：

```text
（需求 = requirements.md，v1.72 frozen，2026-11-24）
```

原文（`docs/architecture.md:567` §12 表首数据行行首子串，逐字；实测命中 = 1；本 T 的新行插在其上，倒序纪律不破）：

```text
| 261125-arch-review-preset-points-config | 2026-11-25 | 头部定名行需求 frozen 指针 v1.71→v1.72
```

需求面已 frozen 的实证 = §5 基线 K（`docs/requirements.md:7` 现行「当前版本 **v1.73**」、`:8` 现行「状态：frozen · v1.73 · 2026-11-28」，工作树与 HEAD 同哈希 `2fd0e704…7a873`，commit `780f8973`）。

**根因**：需求面批只按镜像句接缝改架构的镜像句，不刷架构头部的 frozen 指针（那是架构面自己的状态指针）；指针刷新与定稿记账因此必然落在紧随其后的架构面批，本批是 v1.73 之后的第一个架构面批。§7 E1 行的「本批」措辞是 261103 批留下的自指残留——「本批」在 append-only 的指针行里会随每一次后续批失真，本批改为按 changeId 点名，消除这个复发面。

**改法**：① §7 E1 行基数 9→10、按批点名两次加法、动作枚举改 add/deduct 并注明 redeem 已退役。② 头部定名行版本指针 v1.72/2026-11-24 → v1.73/2026-11-28（只刷指针，定名句其余逐字不动）。③ §12 表首插入本批 changeId 行，改动面逐节点名、依据列指向本 PROPOSAL 与 spine 并注明契约与两条 ADR 同批原子落。`spec 关系 = within-spec`（纯指针与记账，零语义变化；本 T 单独看满足轻路径判据，但随主路径批同包落地，不单独拆批）。

替换后（`docs/architecture.md:466` §7 E1 指针行前半，逐字）：

```text
- **display 统一响应块（E1）**：`{view, data, speech_hint?}`，**10 view 白名单**（`261103-star-points-story-cover` + points_home/points_ledger，`261128-points-freeform-deduct` + `points_confirm` 扣分确认覆盖层帧；完整载荷由 front 单源产生，add_points/**deduct_points** 为 front 截获执行的薄意图——`redeem_points` 已随 261128 退役）；引擎剥离 → front 校验（V27）→ mcp 下发；
```

替换后（`docs/architecture.md:7` 头部定名行子串，逐字）：

```text
（需求 = requirements.md，v1.73 frozen，2026-11-28）
```

追加（oldStr = 上方锚块即 `docs/architecture.md:567` 行首子串〔逐字保留、不改一字〕，newStr = 本块新行 + CRLF + 该 oldStr；即新行插在 261125 行之上、成为 §12 表首数据行）：

```text
| 261128-arch-review-points-freeform-deduct | 2026-11-28 | 头部定名行需求 frozen 指针 v1.72→v1.73 / §2.4 原则 3（扣分护栏与确认环 pending 属 gateway 可机判执行层注记）/ §4 NFR-PERF-4 改两段软时延 + NFR-OFF-1 措辞含扣分 / §5.1.1（points_page 职责追加扣分确认覆盖层子态、view 路由 9→10、MCP 工具面 9→10 且 points_confirm 不属 restore）/ §5.1.2（front 行追加确认环六步职责 + 拒绝与超时沿必须注入语音 + bootstrap 不恢复 pending；display_schema 行 9→10 + points_confirm 来源门禁 + 动作枚举 redeem→deduct + redeem 退役处置；points.py 行追加护栏单源与结构化拒绝回执；QQ skill 行追加 deduct 子命令且不走确认环）/ §5.2 场景⑥A 重写为加分支与扣分支双出路 + 拒绝沿可见、⑥B QQ 扣分、⑥C bootstrap 不恢复 pending、⑥ 尾段拒绝口径、**⑥E「兑换门槛」残留最小半句对账（R1 F1）** / §5.3.3 新增部署序与四格中间态条 / §5.4 积分渲染缓存行追加 pending command_id + **尾段「兑换门槛」残留最小半句对账（R1 F1）** / §5.5.4 新增 points-deduct-confirm 覆盖层态（四态不动、V9 指针不升版）/ §5.5.5 积分静态语义十选一 + 判据边界 + 不预宣强化 / §6.5 第 2 条补扣分同族 + 新增第 4 条确认环 pending 意图 / §7 display 指针 10 view（并校正 261103 遗留的「本批」自指措辞）/ §12 本行 | delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md（requirements v1.73 frozen 为行为权威、逐字不回改；契约 §1.3⑦ 字段约束与生产纪律、§1.3 新增 ⑨ points_confirm、§1.4 redeem_points 退役 + deduct_points 新增、§1.4 表后段成员换代、§1.5.3 白名单 9→10、§1.5.7 结构化拒绝回执与设备不回传数值、§1.6 prompt 纪律、§四 新增 kidpal_points_confirm 同批原子落；ADR-021 / ADR-022 同批落 + ADR-020 append-only amend 注记；spine = delivery/intake/261128-points-freeform-deduct.md，anchors.arch 与 anchors.contract 由主线程回填；实现面 = ③ 拆包 W1 云端 / W2 固件，交 portfolio-planner + dev-loop，冻结验收断言反转 2 条显式申报见本 PROPOSAL §3.7） |
```

目标文件：`docs/architecture.md`（改）

### T10 · 契约包三节：新增 §1.3⑨ `points_confirm` 与 §四 `kidpal_points_confirm`，§1.4 `redeem_points` 退役并新增 `deduct_points`，白名单 9→10

**问题**：契约面必须承载本批的全部 wire 事实，否则架构面的确认环没有可依据的数据形状。现状六处不足：① §1.3 只有 ⑦⑧ 两个积分 view，没有承载「扣分确认覆盖层」的帧形状，`command_id` / `points` / `reason` / `balance_after` / `timeout_sec` 五个字段无处定义。② §1.4 的 `redeem_points` 行把金额钉死为「必须等于当前激活目标分值」，与 v1.73 直接冲突；且没有 `deduct_points` 这个动作。③ §1.4 表后段的两型分类学把截获执行类枚举为 `add_points` / `redeem_points`。④ §1.5 第 3 条的白名单枚举与基数（「白名单仍 9 个 view、零扩」）、第 7 条的动作枚举即将失真，且**没有一句规定拒绝怎么返回**——这正是缺陷1 在契约面的空白。⑤ §1.6 的 system prompt 约束句仍教模型发 `redeem_points`，禁令句只到「不得宣称已经记账/兑换成功」，**不含「不得代替设备宣布确认结果」**（缺陷2 的契约面承载缺位）。⑥ §四 没有承载设备确认回执的上行私有消息。

**证据**：原文（`docs/contracts/interface-contract.md:192` §1.3⑦ 字段约束句内子串一 · 门禁半句，逐字；实测命中 = 1；与下一块同行、互不重叠）：

```text
设备端进度线刻度与兑换门槛一律按本字段伸缩，云端兑换校验一律按 points.py 当前合并结果
```

原文（`docs/contracts/interface-contract.md:192` §1.3⑦ 字段约束句内子串二 · `delta` 负数语义，逐字；实测命中 = 1）：

```text
`delta` 正数表示加分、负数表示兑换；
```

原文（`docs/contracts/interface-contract.md:196` §1.3⑦ 生产纪律尾句，逐字；实测命中 = 1）：

```text
负余额只能来自删除重算后的 points.py 状态，front 不另做钳位。
```

原文（`docs/contracts/interface-contract.md:229` §1.3⑧ 生产纪律条全文，逐字；实测命中 = 1；本 T 的新 ⑨ 节以它为定位锚，紧接其后、落在 §1.3 末的两条契约变更记录段之前）：

```text
- **生产纪律**：完整载荷只能由 front 产生，模型不得生成 items/balance/revision/page/restore。分页请求—应答、游标失效与版本重置的 wire 规则见 §四 `kidpal_points_page`；本 view 不继承 story_list 的 16 条窗口。
```

原文（`docs/contracts/interface-contract.md:246` §1.4 `redeem_points` 整行，逐字；实测命中 = 1）：

```text
| `redeem_points` | 完整兑换句的薄意图：`data={"action":"redeem_points","points":100}`；points 必须等于当前激活目标分值 | **不直接下发设备**。front 交 points.py 校验当前目标与余额，成功后由执行器生成负向分录，事由统一取“兑换<当前目标名>”；金额不匹配或余额不足拒绝且不写账。模型不提供 target id，不直接提供负 delta，不宣称已兑换。 |
```

原文（`docs/contracts/interface-contract.md:248` §1.4 表后段截获执行类子串，逐字；实测命中 = 1）：

```text
**截获执行类**（`add_points` / `redeem_points`）——引擎 display 流可携带其薄意图供 front 截获执行，控制帧不下发任何一端，设备只消费执行后的权威积分视图；
```

原文（`docs/contracts/interface-contract.md:248` §1.4 表后段尾句，逐字；实测命中 = 1；本 T 的「`points_confirm` 不是 control 动作」补句以它为定位锚）：

```text
二者均以 front 机械自推单源恰一帧下发设备（`self_push=True` 豁免口），引擎侧同名 action 拒转。
```

原文（`docs/contracts/interface-contract.md:258` §1.5 第 3 条内子串一 · 白名单枚举与基数注记，逐字；实测命中 = 1；三块同行、互不重叠）：

```text
view ∈ 白名单 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger、data shape/大小上限（白名单 7→9，2026-11-04 `261103-star-points-story-cover`）
```

原文（`docs/contracts/interface-contract.md:258` §1.5 第 3 条内子串二 · 截获执行与 relay，逐字；实测命中 = 1）：

```text
`add_points`/`redeem_points` 由 front 截获执行、不走板端 relay。
```

原文（`docs/contracts/interface-contract.md:258` §1.5 第 3 条内子串三 · self_push 分流与白名单基数句，逐字；实测命中 = 1）：

```text
self_push 路径对 `start_organizing` 与 `end_session` 放行、对 `add_points`/`redeem_points` 恒拒。白名单仍 9 个 view、零扩。
```

原文（`docs/contracts/interface-contract.md:262` §1.5 第 7 条内子串一 · 首句与动作枚举，逐字；实测命中 = 1；两块同行、互不重叠）：

```text
7. 积分面机械职责（2026-11-04 新增，`261103-star-points-story-cover`）：front 把 add_points / redeem_points 薄意图交给 points.py 同一确定性执行器；QQ skill 也仅调该执行器 CLI。
```

原文（`docs/contracts/interface-contract.md:262` §1.5 第 7 条内子串二 · 尾句，逐字；实测命中 = 1）：

```text
命令校验、余额重算、目标配置不变量和原子写是机械执行，不是 LLM 业务生成，零自研第二套业务逻辑红线不变。
```

原文（`docs/contracts/interface-contract.md:267` §1.6 约束段内子串一 · view 枚举，逐字；实测命中 = 1；三块同行、互不重叠）：

```text
view 取 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger 之一。
```

原文（`docs/contracts/interface-contract.md:267` §1.6 约束段内子串二 · 薄意图句，逐字；实测命中 = 1）：

```text
完整加分句只发 control/add_points {points,reason}，完整兑换句只发 control/redeem_points {points}。
```

原文（`docs/contracts/interface-contract.md:267` §1.6 约束段内子串三 · 禁令句，逐字；实测命中 = 1）：

```text
不得生成余额、激活目标、最近记录、分录 id、前后余额、revision、游标、资产或 restore，不得宣称已经记账/兑换成功；
```

原文（`docs/contracts/interface-contract.md:360` §四 `kidpal_points_page` 条尾句，逐字；实测命中 = 1；本 T 的新上行消息条以它为定位锚，紧接其后、落在 §四 的四条契约变更记录段之前）：

```text
front 对每一请求至多回一帧；空结果以权威 `items=[]` 返回，不伪造分录。省略整条消息 = 不取页，向后兼容。
```

原文（`docs/contracts/interface-contract.md:231` §1.3 末 261125 契约变更记录段尾句，逐字；实测命中 = 1；本 T 的新 §1.3 记录段以它为定位锚）：

```text
随 `261125-arch-review-preset-points-config` 同批原子落地，见 delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md。）
```

原文（`docs/contracts/interface-contract.md:368` §四 末 261116 契约变更记录段尾句，逐字；实测命中 = 1；本 T 的新 §四 记录段以它为定位锚。**该锚须用长形**——短形「随 `261115-…` 同批原子落地，见 delivery/review/261115-…/PROPOSAL.md。）」在全文命中 **2** 次〔`:252` 与 `:368`〕，起草期 `grep -cF` 实测，故取含前句的长形使命中恰为 1）：

```text
既有帧形状零改动、display 白名单仍 9 个、`kidpal_*` 上行帧字段零改动；引擎侧零 diff。随 `261115-arch-review-session-channel-resident` 同批原子落地，见 delivery/review/261115-arch-review-session-channel-resident/PROPOSAL.md。）
```

既有契约变更记录计数（起草期 `grep -cF "（契约变更记录" docs/contracts/interface-contract.md` 实测，命令与输出见 §5 基线 J）：全文 **14** 条 = §1.3〔`:44`–`:232`〕内 **8** 条（`:89`/`:90`/`:111`/`:112`/`:113`/`:131`/`:163`/`:231`）+ §1.4 末 **2** 条（`:250`/`:252`）+ §四〔`:345`–`:376`〕内 **4** 条（`:362`/`:364`/`:366`/`:368`）。本批新增 2 条 → §1.3 内第 9 条、§四 内第 5 条、全文第 15 与 16 条。**既有 14 条全部保留不删**（append-only 历史账，设计稿 §2 不动清单第 14 项）。

**根因**：契约面是本仓唯一的数据格式事实源，wire 面的每一件事（新增帧、退役动作、基数变化、拒绝返回形状）都必须在此成形，否则实现面会各自发明。本批的深层根因有两条：① `redeem_points` 把「奖励库门禁」这个**业务规则**写进了 wire 动作的判据里（「points 必须等于当前激活目标分值」），于是业务规则一变，wire 面就必须动——这是 ADR-021 要记的取舍。② 契约面历来只钉「什么形状可以下发」，**从不钉「拒绝怎么回去」**，于是拒绝沿成了三不管地带（架构面空白 + 契约面空白 + 实现面吞异常）= 缺陷1 的完整成因链。本批在 §1.5 第 7 条补上结构化拒绝回执这条，是把「拒绝也是协议的一部分」这个事实第一次写进契约。

**改法**：18 处编辑（下方 K1–K17 共 17 条处方，其中 K17 含两处追加），全部为「原句逐字保留 + 追加」或「成员换代」形态，**零 breaking 减法**（唯一退役项 `redeem_points` 属云端处理面退役，对固件零 breaking，依据见下方 impact 节）。逐处见下方 18 个围栏块。**wire 变更性质**：additive = 新 view `points_confirm`（白名单 9→10）+ 新上行 `kidpal_points_confirm` + 新 control 动作 `deduct_points`；退役 = `redeem_points`（契约表行删除 + front 保留一个版本显式拒绝）。**形状零改动项**（逐条对照设计稿 §2 不动清单第 11–18 项，本批一律不触）：§1.3⑦ `target` 四键与示例载荷与 `asset` 闭集、§1.3⑦ `:196` 负余额生产纪律句本体、§1.3⑧ `points_ledger` 全体、§1.4 表后段「四个网关决定类动作分两型」的计数与分类学、§四 `kidpal_session_ctx` / `kidpal_points_delete` / `kidpal_points_page` / `kidpal_story_*` / `listen` / `kidpal_keepalive`、§二 课表 MD、§三 提醒、既有 14 条契约变更记录段。

#### §10.1 契约包三节 · proposedContractDiff

- **displayBlock（E1 / §1.3）**：① §1.3⑦ `points_home` 字段约束句改两半句（删「与兑换门槛…云端兑换校验」这半句的门禁语义、`delta` 负数语义由「兑换」改「扣分（含孩子说的兑换名目）」），**`target` 四键、示例载荷、`asset` 闭集、`recent` 三条窗口、`restore` 语义全部逐字保留**；② §1.3⑦ 生产纪律尾句后补两句（扣分护栏使扣分路径永不产生负余额、`points_confirm.balance_after` 是只读预览值不落账），**「负余额只能来自删除重算后的 points.py 状态」逐字保留**；③ **§1.3 新增 ⑨ `points_confirm`**（五键载荷 + 板子行为 + 五条约束：字段约束 / 生产纪律 / restore 不适用 / 来源门禁 / 省略整帧向后兼容）；④ §1.3 末追加一条契约变更记录段。**§1.3⑧ `points_ledger` 零改动。**
- **controlAction（§1.4）**：① **删 `redeem_points` 行、新增 `deduct_points` 行**（两键载荷 `points` + `reason`；金额任意名目任意；front 截获 → 建 command_id → 持 pending → 下发确认帧 → **收到设备回执后**才执行；三类拒绝且不写账、拒绝必须以语音可见；模型四不）；② 表后段截获执行类成员 `redeem_points` → `deduct_points`，**「四个网关决定类动作分两型」的计数与两型分类学逐字不动**；③ 表后段尾句后补一句「`points_confirm` 不是 control 动作，是 front 自推的演出帧：self_push 放行、relay 恒拒，不参与本节计数」。**`end_session` / `stop_speaking` / `start_recording` / `start_organizing` / `add_points` 五行零改动。**
- **gatewayDuty（§1.5）**：① 第 3 条白名单枚举加 `points_confirm`、基数注记补「9→10，2026-11-28」、截获执行 relay 句成员换代并补 `points_confirm` 来源门禁、句末「白名单仍 9 个 view、零扩」改为「白名单 **9→10**」并补 `points_confirm` 的 self_push 放行 / relay 恒拒；② 第 7 条动作枚举 `redeem_points` → `deduct_points`，并**补两句**（拒绝以结构化回执返回、由执行器单源产生、front 只装配话术不另算数值；front 持有 pending 扣分意图并 10 秒超时丢弃、设备只回传 command_id 与决定不回传数值以防伪造）。**第 1/2/4/5/6 条零改动。**
- **promptDuty（§1.6）**：view 枚举 9→10；「完整兑换句只发 control/redeem_points {points}」改为「**完整扣分句（含任意兑换名目）只发 control/deduct_points（points, reason）**，reason 取孩子说的名目原文、简短不含分值」；「不得生成…restore」句补「**不得生成 `points_confirm` 的任何字段**」；「不得宣称已经记账/兑换成功」扩为「**不得宣称已经记账 / 扣分 / 兑换成功，也不得代替设备宣布确认结果**」（缺陷2 的契约面承载）。告别回合纪律段与承载对账段零改动。
- **shimApi / §四 端云协议剖面**：**新增 `kidpal_points_confirm`**（端→网关单向通知；`command_id` 只能取 front 下发过的值、设备不造 id；front 整条消费并拦截不下透引擎；按**本连接**权威校验 pending 存在且未超时；落账结果由既有 `points_home` 帧承载 = 隐式 ack 对账；省略整条 = 无确认、pending 超时丢弃、向后兼容）；§四 末追加一条契约变更记录段。**既有七条（hello / Opus / stt-tts / abort / listen / kidpal_keepalive / kidpal_session_ctx / kidpal_story_delete / kidpal_story_fetch / kidpal_story_discard / kidpal_points_delete / kidpal_points_page）与 mcp 工具调用 / llm-system / 会话连续性承载 / provider 硬约束各条零改动。**
- **strokeFormat（D3）/ scheduleMD（B1）/ §三 提醒**：未触，不携 diff。

#### §10.2 契约包三节 · impact

**消费方影响面逐方枚举**：

| 消费方 | 影响 | 依据 |
|---|---|---|
| **固件 `view_router.c`** | 加一条 `strcmp(view, "points_confirm")` 分支；**无计数常量**，既有 9 个数值码零偏移 | 起草期实跑：`view_router.c` / `view_router.h` 对 `COUNT\|_N\b\|NUM_\|= *9\b` 零命中（§5 基线 A）；既有 points 分支形态在 `:62-69` |
| **固件 `mcp_server.cc`** | 工具说明文本刷新（9→10 view）；`points_confirm` 不走 MCP display 反向调用 | arch §5.1.1 MCP 工具面行（T3） |
| **固件 `points_page.c` / `.h`** | 新增覆盖层子态解析与渲染；**`points_home` 解析与进度线几何全族零改动** | `points_page.c:672-677` 的「revision / balance / target 必带」校验逐字见 §5 基线 D——`points_home` 形状零改动，故该校验原样保留即继续为真，**无需任何过渡容忍代码**（这是窄读相对宽读的关键收益） |
| **front `display_schema.py`** | `VALID_VIEWS` 加 `points_confirm`（`:33`）+ 模块 docstring 列举刷新（`:7-8`）+ `points_confirm` 的 shape floor 与来源门禁 | 起草期实读 `:1-43`，逐字见 §5 基线 A |
| **front `front_app.py`** | 新增 pending 状态机与 `kidpal_points_confirm` 上行拦截；`:1891` 把 `sorted(gw_display.VALID_VIEWS)` 传出，**自动跟随、零改动** | 起草期实跑（§5 基线 A） |
| **OpenClaw prompt 三面** | `workspace-kidpal/AGENTS.md:66`（redeem 薄意图示例 → deduct）+ `:68`（不预宣句强化）；`kidpal-points-write/SKILL.md:36`（redeem 行 → deduct）+ `:105-106`（两条兑换报错话术）+ `:132-139`（§6 兑换纪律整节 → 扣分纪律）+ `:153`（「不提供惩罚性扣分入口」句**反转**）+ `:160`（预置清单段**保留**）；`kidpal-points-answer/SKILL.md` 目标问答口径**保留**（目标仍在），其 `:22/:26/:30` 的 40 分字面属 **261124 批的刷新待办**、由 261124 实现包处理，本批不重复改。ADR-001 三面相等：prompt 面的 `deduct` 子命令字面必须与 `points.py` CLI **同批**相等 | 处置方向见 §3.8 第 3 项；归 W1，不入本批 manifest |
| **冻结验收断言** | **2 条硬基数断言必须反转**（9→10）：`server/acceptance/test_points_e2e_spike.acceptance.py:798` 与 `server/tests/test_points_spike_units.py:526`；同处 3 条 additive 守卫必须保持绿。**非静默反转，显式申报见 §3.7** | 两条断言现文逐字见 §5 基线 C |
| **`redeem_points` 引用面** | 活文件 **131 行 / 21 文件**（起草期实跑，含 `_cmd_redeem` 与 CLI 裸动词 `redeem ` 派生形态），按 A 真退役 / B 换造数手段 / C 文字刷新三类处置；逐行全量分类归 **W1 的 1g 前置技术评估**，本批只给抽样归类 | census 命令、逐文件行号与三类抽样见 §5 基线 B 与 §3.3 |
| **治理机检面** | **零触**——`.claude/scripts/**` 全部脚本 + `verify-gates.json` + `hooks/` 无一处硬编 view 基数、view 名清单、control action 名或 story 编号表 | 设计稿 faceMap.governance 已核；本批不改任何 `.claude/**` 文件 |
| **live 数据面** | **零触**——`points/state.json` 形状零变化，无迁移、无备份要求、无退役键 | T6 的 §5.3.3 新条 |

**对固件零 breaking 及其依据（本批最需要钉死的一句）**：本批**不含 breaking 减法**。全部 wire 变更是 additive（白名单 9→10、新增一条上行私有消息、新增一个 control 动作）；唯一退役项 `redeem_points` 属**云端处理面退役**——固件**从不消费** points 类 control 帧：`docs/architecture.md:200` 明定「引擎来源的同名列举不进入设备控制路由」，`firmware/main/display/view_router.c:97-100` 的负锚注释逐字自陈「积分两动作是**网关决定类**——front 截获薄意图交 points.py 执行，控制帧不发给任何一端；设备侧**不可路由** = 误下发即降级，绝不在此执行任何记账语义（故不登记 `VRT_CTRL_*` 数值码，落到下方 UNKNOWN）」，且 `server/gateway/display_schema.py` 对 `control/add_points|redeem_points` 双路径恒拒（模块 docstring `:17-18` 逐字自陈）。故删掉这个动作对固件是**零 diff**：设备端本来就没有它的分支。对**模型**的 breaking 由 prompt 三面同批刷新 + front 保留一个版本显式拒绝承接。**因此本批不需要「兼容窗口」声明**（spine `openQ.q9` 的窄读结论），只需「additive 扩白名单 + 动作退役与拒绝口径」两句——这与宽读版判「需 breaking 减法与兼容窗口」的结论**相反**，该差别已写进本批契约变更记录段（见 K5）。

#### §10.3 契约包三节 · validationPlan

**canonical 落地侧**（本批可机械判定，详见 §5 第 6–12 项）：① 白名单基数反转的正反配对断言（契约内 `白名单仍 9 个 view、零扩` 残留 = 0、`9→10` 恰 1、`points_confirm` 在 §1.3⑨ / §1.5.3 / §1.6 / §四 四处恰次在场）；② `redeem_points` 在契约活段的残留 = 0、在 append-only 历史段的残留 = 白名单成员（§5 第 7 项逐条给白名单）；③ `deduct_points` / `kidpal_points_confirm` 的恰次计数从处方新文正推；④ 契约示例 JSON 严格解析与算术自洽复跑（`balance_before + delta == balance_after`）；⑤ `contract-lint.mjs` warning 集合不扩大；⑥ 三份目标文件真实 diff 范围核对；⑦ `pre-merge-escalation-gate.mjs` 三件联立凭据（FROZEN PROPOSAL + PASS landing-verdict + manifest 覆盖契约路径）。

**实现侧**（下游实现契约，**不是本文档批的假绿灯**，详见 §5 第 13–18 项）：两条基数断言反转 + 三条 additive 守卫保持绿；确认环往返（front pending → `points_confirm` 帧形状与来源门禁 → 上行 `kidpal_points_confirm` → 落账 + `points_home` 不带 restore + 播报）；**拒绝与超时沿四条独立断言**（缺事由 / 超余额 / 畸形意图 / 10 秒超时，每条同时断言零 `points_home` 帧）；门禁断言（`points_confirm` relay 恒拒 / self_push 放行；`deduct_points` 双路径恒拒且 ∈ `GATEWAY_DECISION_CONTROL_ACTIONS`、∉ `FORWARDABLE_CONTROL_ACTIONS`）；防伪造断言（不在 pending 集合内 / 跨连接 / 超时后迟到一律拒绝且不落账）；固件覆盖层三手势 + 10 秒静默取消 + 上行帧形状 + **R2 回归 canary（语音轮结束回落原页，不回退 commit `32534a67`）**；真机端到端往返取证（W2 真机轮第一取证项，消费端可观测）。

#### §10.4 四分类论证（canonical 五值权威 = `.claude/rules/contracts.md`）

**裁定 = `ACCOMPANIES_SPEC_CHANGE`**。**次分类不需要。** 五值分的是 **spec 与契约的关系**，不是 diff 大小或加减方向，逐值论证：

- **不是 `NO_CONTRACT_CHANGE`**（现有契约足够 / 实现走偏）：本批新增 1 个 view、新增 1 条上行私有消息、退役 1 个 control 动作、新增 1 个 control 动作，全部是 wire 面事实，现有契约**无法**表达；也不是「实现走偏」——实现完全按现行契约执行（front 两次拒绝都正确），错的是契约承载的业务规则本身。
- **不是 `IMPLEMENTATION_ADAPTER`**（契约合理、实现侧需 adapter / mapper / 本地格式转换）：没有任何 adapter 能把「金额必须等于激活目标分值」这个 wire 判据转换成「任意金额」——判据写在契约文本里，不在实现里。
- **不是 `SPEC_CONTRACT_DRIFT`**（已批准 spec 与契约冲突，须裁改哪边）：本批之前 spec 与契约**完全一致**（requirements v1.72 的 S-F6.3 AC3 与契约 §1.4 `redeem_points` 行都写「只认激活目标分值」，两边同源、无冲突）。本批是 human **主动反转方向**，不是发现两边打架需要裁改哪边。这是与 261115 批的关键差别——该批标「主 `ACCOMPANIES_SPEC_CHANGE` + 次 `SPEC_CONTRACT_DRIFT`」是因为它确实同时修了一处 spec↔契约表述冲突（§1.4 `end_session` 行与表行自相矛盾），**本批无此情形，故次分类不需要**。
- **不是 `CONTRACT_CHANGE_REQUIRED`**（现有契约无法表达**已批准**设计的**独立**契约变更）：本批设计在起草时**尚未批准**（v1.73 于本批起草同期才 frozen，架构面与 ADR 尚未落），契约 diff 与需求 / 架构改动**同批原子落**，不是独立契约变更。先例一致：`261103-star-points-story-cover`（新增 points 两 view + 两薄意图 + 两私有消息，比本批大得多）与 `261125-arch-review-preset-points-config` 均判 `ACCOMPANIES_SPEC_CHANGE`（后者由 architect-reviewer R1 正式裁定，逐字见其 PROPOSAL §7）。
- **是 `ACCOMPANIES_SPEC_CHANGE`**（随 spec / 架构变更携带，同批原子落地）：行为权威 = requirements v1.73（S-F6.3 AC1/AC3/AC4/AC5、S-F6.4 AC1/AC4、§2.3 矩阵「P3 · 扣分确认子态」行、WF-F6-03、NFR-PERF-4、NFR-OFF-1、§8 规则级砍除行），架构同批 = T1–T9，ADR 同批 = ADR-021 / ADR-022 + ADR-020 amend 注记。契约包三节并入本批 PROPOSAL，随批原子落地。

**CDQ / debt 登记（主线程账本动作，非本批 manifest 目标）**：reviewer 给出正式四分类后，主线程按 `.claude/references/contract-change-evidence.md`（收窄版）决定是否在 `docs/debt/contract/` 登记条目（机读 `fourClass` 取正式裁定值、`loopEvidence` 指本 changeId 与 landing-verdict 结果摘要）；起草 agent 不写 debt 账本。

#### §10.5 契约面 18 处逐字处方（K1–K17，K17 含两处追加）

**一处形态声明（承重，须先读）**：新增 §1.3⑨ 的示例载荷采**单行 inline code span** 形态，而非 §1.3①–⑧ 的多行 json 围栏形态。两条理由：① **文体有据**——§四 全部私有消息条（`kidpal_points_delete` / `kidpal_points_page` / `kidpal_story_fetch` 等）与 §1.4 全部动作行的载荷示例都用单行 inline 形态，⑨ 的载荷是 5 键扁平对象、单行完整可读；② **机械门形态约束**——本 PROPOSAL 的 §2 承重块经 `landing-fidelity-check.mjs` 的 `extractFencedBlocks` 对账，该提取器以「行首可选空白 + 三反引号 + 其后只允许空白」为**唯一闭行判据**、不识别四反引号外层围栏（起草期实读该函数 `:550-568`），故 §2 内的落地块**不得嵌套三反引号行**，否则 landing 相位块被腰斩、其后 §2 切片边界错位（`fenceFlags` 连带失真）。这是机械门形态约束，不是文体偏好。**architect-reviewer R1 已裁 (a) 可接受**（§4 OQ-2；reviewer 独立亲核同一机械约束 = `landing-fidelity-check.mjs:550-568` 的 `extractFencedBlocks`，闭行判据为「行首可选空白 + 三反引号 + 其后只允许空白」，不识别嵌套，与作者起草期实读结论一致），故**单行 inline 确定为本批落地形态**。(b) 的替代路径（把该块逐字文本移入 `landing-edits.json`、§2 只留散文处方）**本批不启用**，作为知识保留在 §6 留根——将来任何批要在 §2 落地块里承载含独立成行三反引号的内容（多行 json / markdown 围栏、脚本正文里的正则字面等），都会撞上同一约束，处置路径同 (b)。

**K1 · §1.3⑦ 字段约束句 · 门禁半句（`:192`）**

替换后（逐字；`target` 四键、`points` 为当前生效分值、消费方不得硬编、`asset` 闭集全部逐字保留，只改门禁那半句）：

```text
设备端进度线刻度一律按本字段伸缩（**该字段自 261128 起不再是任何写入门禁**，只作进度线分母与家长可配的储蓄目标），云端目标解析一律按 points.py 当前合并结果
```

**K2 · §1.3⑦ 字段约束句 · `delta` 负数语义（`:192`）**

替换后（逐字）：

```text
`delta` 正数表示加分、负数表示扣分（含孩子说的兑换名目——名目住 `reason` 位）；
```

**K3 · §1.3⑦ 生产纪律尾句（`:196`）**

替换后（逐字；「负余额只能来自删除重算后的 points.py 状态，front 不另做钳位」逐字保留并接续）：

```text
负余额只能来自删除重算后的 points.py 状态，front 不另做钳位（扣分「单笔 ≤ 当前余额」护栏使扣分路径永不产生负余额，负余额仍只出现在删除重算路径）。§1.3⑨ `points_confirm` 的 `balance_after` 是 front 依 points.py 只读状态算出的**预览值、不落账**——只有设备确认回执到达、执行器真写入后，权威余额才由 `points_home` 帧承载。
```

**K4 · §1.3 新增 ⑨ `points_confirm`**

追加（oldStr = 上方 §1.3⑧ 生产纪律条全文即 `docs/contracts/interface-contract.md:229`〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + CRLF + 本块；即新节紧接 §1.3⑧ 之后、落在 §1.3 末的契约变更记录段之前，多行 newStr 按 §5 基线 H 用 CRLF）：

```text
#### ⑨ `points_confirm` —— P3 扣分确认覆盖层（2026-11-28 新增，`261128-points-freeform-deduct`）

示例载荷（单行形态，与 §四 私有消息条、§1.4 动作行同型）：`{"view":"points_confirm","data":{"command_id":"ptc_01J...","points":5,"reason":"兑换铅笔","balance_after":65,"timeout_sec":10}}`

板子行为：整屏覆盖弹窗压在**孩子当前所在页**之上（不先跳页），显示扣几分、事由与扣后余额；KEY 短按 = 确认扣分（上行 §四 `kidpal_points_confirm`；落账后由 front 推 `points_home`，设备跳积分本页展示新余额）；BOOT 任一手势 = 取消回原页；`timeout_sec` 秒无操作 = 静默取消回原页；其余手势不响应。覆盖层内页点消失、BOOT 不翻页（与提醒弹窗、删除确认同族）。取消与超时都不落账、不跳页，并给一句轻回应。

- **字段约束**：`command_id` 为 front 建立的唯一键（字符串），设备**原样回传**、不解析不改造；`points` 为正整数 = 扣分绝对值（执行器写 `delta = -points`）；`reason` 为非空事由（孩子说的名目原文，简短不含分值）；`balance_after` 为整数预览值 = 当前余额 − `points`（护栏保证 ≥ 0，**不为负**）；`timeout_sec` 为正整数缺省示意——超时值属**行为策略**，权威承载 = arch §6.5 第 4 条，契约不钉数值（与 §1.3② `data.restore` 的「触发时机属行为策略」同型处理）。
- **生产纪律**：完整载荷**只能由 front 依据 points.py 只读状态计算产生，模型不得生成任何字段**（沿 §1.3⑦ 生产纪律）。`balance_after` 是 front 只读预览值、**不落账**；权威余额只在设备确认回执到达、执行器真写入后由 `points_home` 帧承载。
- **restore 不适用**：本 view 是**前台覆盖层演出帧**，不属恢复性数据更新——`data.restore` 键在本 view 无意义、不得出现（arch §5.1.1 MCP 工具面行同此口径）。
- **来源门禁**：完整 `points_confirm` 帧仅 front 自推（`self_push`）可下发；引擎 display 流来源一律拒转（§1.5 第 3 条）。它**不是 control 动作**（§1.4 表后段）。
- **省略整帧 = 无确认环，向后兼容**：旧固件收到它按 `view_router` UNKNOWN 拒绝（不渲染、不崩溃），front 侧 pending 超时丢弃、不落账（fail-safe，账本安全）；新固件配旧云端时该帧永不下发，积分页与进度线**零回归**（`points_home` 形状未变）。
```

**K5 · §1.3 末追加契约变更记录段（第 9 条）**

追加（oldStr = 上方 §1.3 末 261125 记录段尾句即 `docs/contracts/interface-contract.md:231` 尾部子串〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + CRLF + 本块）：

```text
（契约变更记录：2026-11-28 经 `/arch-change` 批准（`261128-arch-review-points-freeform-deduct`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：**目标与兑换门禁解绑**——§1.3 新增 ⑨ `points_confirm` 扣分确认覆盖层帧（五键载荷、全部由 front 依 points.py 只读状态产生、模型不得生成任何字段、不属 restore、仅 front 自推可下发、省略整帧 = 无确认环向后兼容）+ §1.4 **删 `redeem_points` 行、新增 `deduct_points` 行**（金额任意名目任意；front 截获 → 建 command_id → 持 pending → 下发确认帧 → **收到设备回执后**才交 points.py 执行；缺事由 / 超当前余额 / 非正整数一律拒绝且不写账，**拒绝必须以语音可见**）+ §1.4 表后段截获执行类成员换代（**「四个网关决定类动作分两型」的计数与分类学不动**）并补「`points_confirm` 不是 control 动作」+ §1.5 第 3 条白名单 **9→10**（`points_confirm`；反转本节既有「白名单仍 9 个 view、零扩」句）+ 第 7 条动作枚举换代并补两句（**拒绝以结构化回执返回、由执行器单源产生、front 只装配话术不另算数值**；front 持 pending 扣分意图并 10 秒超时丢弃、**设备只回传 command_id 与决定、不回传数值**以防伪造）+ §1.6 view 枚举 10、完整扣分句只发 `control/deduct_points（points, reason）`、禁令句扩为「不得生成 `points_confirm` 任何字段」与「不得宣称已经记账 / 扣分 / 兑换成功，也不得代替设备宣布确认结果」+ §四 新增 `kidpal_points_confirm`（端→网关单向；command_id 只能取 front 下发过的值、设备不造 id；按本连接权威校验 pending；落账结果由既有 `points_home` 帧承载 = 隐式 ack 对账；省略整条 = 无确认、pending 超时丢弃、向后兼容）。**wire 变更性质 = 纯加法 + 一处云端动作退役，零 breaking 减法**：`points_home` / `points_ledger` 帧形状零改动（`target` 四键与分录六键、`asset` 闭集、restore 语义、keyset 分页规则全部不变），`points/state.json` 形状零变化（无新键、无退役键，历史兑换分录原样保留可读可渲染），故**不需要兼容窗口声明**、不需要过渡容忍代码、不需要 state 备份或迁移。`redeem_points` 退役对**固件零 breaking**——固件从不消费 points 类 control 帧（arch §5.1.2 display_schema 行「引擎来源的同名列举不进入设备控制路由」+ `view_router.c` 负锚「设备侧不可路由、不登记 `VRT_CTRL_*` 数值码」+ `display_schema.py` 双路径恒拒），对模型的 breaking 由 prompt 三面同批刷新 + front 保留一个版本显式拒绝承接。**冻结验收断言反转 2 条显式申报（非静默改判据）**：`server/acceptance/test_points_e2e_spike.acceptance.py:798` 的 `assertEqual(len(set(views)), 9)` 与 `server/tests/test_points_spike_units.py:526` 的 `assertEqual(len(ds.VALID_VIEWS), 9)` 均须由 9 改 10（白名单基数随本批 additive 扩容）；同处三条 additive 守卫（既有 7 view 逐个 `assertIn`、`{"points_home","points_ledger"} <= VALID_VIEWS` 子集断言、`assertNotIn("story_cover", VALID_VIEWS)` 负锚）**必须保持绿、不得动**；授权载体三处并存（本记录段答「为什么反转」+ workstream PROPOSAL §3.1 裁定表答「授权哪个包改」+ W1 `plan.md` 答「本包怎么改」），先例形态 = 261115 批本文件 §1.4 末记录段。**与宽读探测结论的差别（如实记账）**：起草前的宽读轮曾判本批含 breaking 减法与兼容窗口、并误称 §1.3⑦ 载荷含进度线几何字段；human 2026-11-27 以「为啥移走进度线…为什么要移走进度线」推翻宽读后，全部结论按窄读终态重出——实读核实 §1.3⑦ 现行字段清单为 `revision` / `balance` / `target` 四键 / `recent` 分录六键 / `restore`，**无任何进度线字段**（进度线几何是固件按帧内 `balance` 与 `target.points` 自行换算的派生量，从来不是 wire 字段）。行为权威 = requirements v1.73（S-F6.3 AC1/AC3/AC4/AC5、S-F6.4 AC1/AC4、§2.3 矩阵「P3 · 扣分确认子态」行、WF-F6-03、NFR-PERF-4、NFR-OFF-1、§8 规则级砍除行）；架构同批 = arch §2.4 原则 3 / §4 两条 NFR / §5.1.1 / §5.1.2 / §5.2 场景⑥ / §5.3.3 / §5.4 / §5.5.4 / §5.5.5 / §6.5 / §7 / §12；ADR-021 与 ADR-022 同批落、ADR-020 补 append-only amend 注记；随 `261128-arch-review-points-freeform-deduct` 同批原子落地，见 delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md。）
```

**K6 · §1.4 删 `redeem_points` 行、新增 `deduct_points` 行（`:246`）**

替换后（逐字；整行替换，行位置不变、仍在 `add_points` 行之后）：

```text
| `deduct_points` | 完整扣分句的薄意图：`data={"action":"deduct_points","points":5,"reason":"兑换铅笔"}`；points 为正整数 = 扣分绝对值（执行器写 `delta = -points`），reason 为非空事由（孩子说的名目原文，简短不含分值）；**金额任意、名目任意**——不存在「必须等于激活目标分值」这条判据（261128 起 `redeem_points` 退役，ADR-021） | **不直接下发设备**。front 截获、建立 command_id、按本连接持有 pending 意图并下发 §1.3⑨ `points_confirm` 确认帧，**收到设备 §四 `kidpal_points_confirm` 确认回执后**才交 points.py 执行，再按真实结果播报并推送 points_home。缺事由、超当前余额、points 非正整数或句式不完整时一律拒绝且不写账，**拒绝必须以语音可见**（front 依执行器结构化回执注入一句如实说明，不静默、不推 points_home 伪造成功回执）。模型不提供 target id，不直接提供负 delta，不生成 `points_confirm` 任何字段，不宣称已扣分，不代替设备宣布确认结果。 |
```

**K7 · §1.4 表后段 · 截获执行类成员换代（`:248`）**

替换后（逐字；「四个网关决定类动作分两型，relay 直转对四者恒拒」的计数与分类学逐字不动，只换成员）：

```text
**截获执行类**（`add_points` / `deduct_points`）——引擎 display 流可携带其薄意图供 front 截获执行，控制帧不下发任何一端，设备只消费执行后的权威积分视图；
```

**K8 · §1.4 表后段尾句后补「`points_confirm` 不是 control 动作」（`:248`）**

追加（oldStr = 上方 §1.4 表后段尾句锚块，newStr = **下方本块整段**——本块已逐字含锚句 + 同一行内接续的补句，故装配时按整段置换处理，**不得再另拼一次锚**，否则锚句重复）：

```text
二者均以 front 机械自推单源恰一帧下发设备（`self_push=True` 豁免口），引擎侧同名 action 拒转。**`points_confirm` 不是 control 动作**，它是 front 自推的覆盖层演出帧（§1.3⑨）：self_push 路径放行、relay 路径恒拒；它不参与本节「四个网关决定类动作分两型」的计数与分类学。`redeem_points` 已于 2026-11-28 退役（`261128-points-freeform-deduct`）：契约表行删除，front 保留**一个版本**的显式拒绝 + 语音说明（不静默、不当 `deduct_points` 执行），一个版本后移除。
```

**K9 · §1.5 第 3 条 · 白名单枚举与基数注记（`:258`）**

替换后（逐字）：

```text
view ∈ 白名单 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger/points_confirm、data shape/大小上限（白名单 7→9，2026-11-04 `261103-star-points-story-cover`；9→10，2026-11-28 `261128-points-freeform-deduct`）
```

**K10 · §1.5 第 3 条 · 截获执行与 `points_confirm` 来源门禁（`:258`）**

替换后（逐字）：

```text
`add_points`/`deduct_points` 由 front 截获执行、不走板端 relay；`points_confirm` 完整帧**仅 front 自推可下发、引擎侧来源恒拒转**（模型不得生成其任何字段，§1.3⑨ 生产纪律）；`redeem_points` 已退役、不再是网关决定类成员，引擎来源同名 action 恒拒。
```

**K11 · §1.5 第 3 条 · self_push 分流与白名单基数句（`:258`）**

替换后（逐字；**反转本节既有「白名单仍 9 个 view、零扩」句**）：

```text
self_push 路径对 `start_organizing` 与 `end_session` 放行、对 `add_points`/`deduct_points` 恒拒、**对 `points_confirm` 放行**（它是 front 自推的覆盖层演出帧，不是 control 动作）。白名单 **9→10**（2026-11-28 `261128-points-freeform-deduct` + `points_confirm`；既有 9 个 view 零偏移、零退役）。
```

**K12 · §1.5 第 7 条 · 动作枚举换代（`:262`）**

替换后（逐字）：

```text
7. 积分面机械职责（2026-11-04 新增，`261103-star-points-story-cover`；2026-11-28 动作换代，`261128-points-freeform-deduct`）：front 把 add_points / deduct_points 薄意图交给 points.py 同一确定性执行器；QQ skill 也仅调该执行器 CLI。
```

**K13 · §1.5 第 7 条 · 尾句后补两句（结构化拒绝回执 + pending 与防伪造）（`:262`）**

追加（oldStr = 上方 §1.5 第 7 条尾句锚块，newStr = **下方本块整段**——本块已逐字含锚句 + 同一行内接续的两句，故装配时按整段置换处理，**不得再另拼一次锚**，否则锚句重复）：

```text
命令校验、余额重算、目标配置不变量和原子写是机械执行，不是 LLM 业务生成，零自研第二套业务逻辑红线不变。**拒绝同样是执行器单源产出**：护栏命中（缺事由 / 超当前余额 / 分值非正整数）以**结构化回执**返回（reason code + 可播报数值：当前余额 / 还差多少），由执行器单源产生，front 只做话术装配、不另算数值，**不返回裸异常字符串**——拒绝必须对孩子可见，静默拒绝即违约。**扣分确认环的 pending 意图由 front 按连接持有**（command_id → {points, reason}，超时 10 秒丢弃；超时值属行为策略、权威承载 = arch §6.5 第 4 条），**设备只回传 command_id 与决定、不回传数值**（防伪造：金额与事由一律以 front 持有的 pending 为准，不在 pending 集合内 / 跨连接 / 超时后迟到的回执一律拒绝且不落账）。
```

**K14 · §1.6 view 枚举（`:267`）**

替换后（逐字）：

```text
view 取 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger/points_confirm 之一。
```

**K15 · §1.6 薄意图句（`:267`）**

替换后（逐字）：

```text
完整加分句只发 control/add_points {points,reason}，**完整扣分句（含任意兑换名目）只发 control/deduct_points {points,reason}**——reason 取孩子说的名目原文、简短不含分值；「兑换 X 扣 N 分」一律映射为扣分（points=N、reason=名目），**不存在「金额必须等于目标分值」这条判据**，`redeem_points` 已退役、不得再发。
```

**K16 · §1.6 禁令句（`:267`，缺陷2 的契约面承载）**

替换后（逐字）：

```text
不得生成余额、激活目标、最近记录、分录 id、前后余额、revision、游标、资产或 restore，**不得生成 `points_confirm` 的任何字段**，不得宣称已经记账 / 扣分 / 兑换成功，**也不得代替设备宣布确认结果**（确认 / 取消 / 超时一律由设备的处置决定，结果由 front 依 points.py 真实回执播报）；
```

**K17 · §四 新增 `kidpal_points_confirm` 消息条 + §四 末追加契约变更记录段**

追加（oldStr = 上方 §四 `kidpal_points_page` 条尾句即 `docs/contracts/interface-contract.md:360` 尾部子串〔逐字保留、不改一字〕，newStr = 该锚 + CRLF + 本条；即新条紧接 `kidpal_points_page` 之后、落在 §四 的四条契约变更记录段之前）：

```text
- **`kidpal_points_confirm` 消息**（端→网关，KidPal 私有扩展消息；2026-11-28 新增，`261128-points-freeform-deduct`）：设备在扣分确认覆盖层处置后发送 `{"session_id":"...","type":"kidpal_points_confirm","command_id":"<front 下发过的值>","decision":"ok"}`——`command_id` **只能取 front 经 §1.3⑨ `points_confirm` 下发过的值，设备不造 id**（闭集来源，逐字沿 `kidpal_points_delete` 的「id 只能取 points_ledger items 下发过的值，设备不造 id」纪律）；`decision` 闭集 `ok`（KEY 短按确认）/ `cancel`（BOOT 任一手势取消、10 秒无操作静默取消）。**front 整条消费并拦截、不下透引擎**：按**本连接的权威**校验 pending 存在且未超时（**不信载荷中的 `session_id` 值**——会话绑定以连接为准，沿 `kidpal_story_discard` 纪律）；`decision=ok` 才交 points.py 执行、推 `points_home`（不带 restore，主动展示积分本页）并播报真实结果，`decision=cancel` 或超时 = 不落账、不跳页、注入一句轻回应。**设备不回传 points / reason / balance_after 任何数值**——金额与事由一律以 front 持有的 pending 为准，故设备侧无法伪造一笔金额或事由不同的扣分；不在 pending 集合内、跨连接伪造或超时后迟到的回执一律拒绝且不落账。**单向通知、无独立应答消息**——可靠性 = 隐式 ack：落账结果由既有 `points_home` 帧承载（沿 `kidpal_points_delete` 的「重推对账 = 隐式 ack」先例），设备未收到该帧可重发同一 `command_id`，front 幂等承接（pending 已消费 = 幂等 no-op，不重复落账）。**省略整条消息 = 无确认，pending 超时丢弃、不落账、向后兼容**；旧固件不发它，新 front 的 pending 一律超时丢弃（fail-safe，账本安全）。
```

追加（oldStr = 上方 §四 末 261116 记录段尾句即 `docs/contracts/interface-contract.md:368` 长形尾部子串〔逐字保留、不改一字；**须用长形**，短形全文命中 2 次〕，newStr = 该锚 + CRLF + CRLF + 本块；即新记录段成为 §四 内第 5 条）：

```text
（契约变更记录：2026-11-28 经 `/arch-change` 批准（`261128-arch-review-points-freeform-deduct`；四分类 = `ACCOMPANIES_SPEC_CHANGE`）：§四新增 `kidpal_points_confirm`（端→网关私有扩展消息：扣分确认覆盖层的处置回执；`command_id` 只能取 front 下发过的值、设备不造 id，沿 `kidpal_points_delete` 纪律；front 整条消费并拦截、按**本连接**权威校验 pending、不信载荷 `session_id`，沿 `kidpal_story_discard` 纪律；**设备只回传 command_id 与决定、不回传数值**以防伪造；单向通知无应答，落账结果由既有 `points_home` 帧承载 = 隐式 ack 对账；省略整条 = 无确认、pending 超时丢弃、向后兼容）+ §1.3 新增 ⑨ `points_confirm` 下行覆盖层帧（与该上行消息构成**本仓首个「云端发起、设备确认、front 持有 pending」的写确认环**，决策本体 = ADR-022）。既有帧形状零改动、`kidpal_*` 既有上行帧字段零改动、引擎侧零 diff；display 白名单 **9→10**（additive，既有 9 个零偏移），反转 §1.5 第 3 条既有「白名单仍 9 个 view、零扩」句。随 `261128-arch-review-points-freeform-deduct` 同批原子落地，见 delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md。）
```

目标文件：`docs/contracts/interface-contract.md`（改）

### T11 · 新增 ADR-021（目标与兑换门禁解绑）与 ADR-022（扣分确认环），并给 ADR-020 补一条 append-only amend 注记

**问题**：本批做的两组选择都是长期决策、且每组都有一条看起来更省事的反面路线，只改架构节与契约行不能保存「为什么不那样做」的理由。第一组是**业务门禁模型**：为什么把目标与门禁解绑而不是放宽门禁阈值、为什么删 `redeem_points` 而不是保留别名或双动作、护栏为什么是这三条、以及**本批反转了两条 human 明示批示**这件必须记账的事。第二组是**端云交互协议形状**：为什么不用语音二次确认、为什么 front 持有 pending、为什么设备不回传数值、为什么用新 view 而不复用 `control` 动作、三沿怎么降级。另外 ADR-020（261125 批）的决策③④与理由段共三处写了「兑换门槛」，门禁退役后这些措辞失效，但**决策本体（种子 + 覆盖两段式、合并点唯一、改值零分录只 bump revision、覆盖不入契约、fail-loud）全部继续有效**——需要一条 amend 注记把「哪半句失效、哪部分不动」写清，否则下一次改出厂默认值的人会以为整条 ADR 作废。

**证据**：`docs/decisions/ADR.md` 现行末条 = ADR-020（起草期机械枚举，命令与输出见 §5 基线 G：`grep -c "^## ADR-" docs/decisions/ADR.md` = **20**，末三条 = ADR-018 / ADR-019 / ADR-020；`grep -c "ADR-021"` 与 `grep -c "ADR-022"` 对 `docs/decisions/ADR.md` / `docs/architecture.md` / `docs/contracts/interface-contract.md` 三文件均 = **0**），故本批新号 = **ADR-021 / ADR-022**，无跳号、无抢号。amend 记载的两种既有先例（起草期实读逐字，见 §3.5 证据块）：**形式甲** = ADR-014 对 ADR-001 的 amend（记载在**新条目内**：标题括注「（amend ADR-001 实例枚举）」+ 关联段「ADR-001（本 ADR amend 其实例枚举，不覆盖两原则本体）」，ADR-001 本体**未被触碰**）；**形式乙** = ADR-016 的「**2026-10-26 注记（决策②的机制枚举部分失效，决策本体不变）**」与 ADR-017 的「**2026-10-28 P0 实产复测注记（…只追加实测、不改上列决策语义）**」——两条都是在既有条目末尾 **append 一个带日期的注记 bullet**，既有行零改写。ADR.md 文件头纪律逐字：「**append-only：不覆盖、不改写既有条目**；推翻旧决策 = 新增一条并注明 supersedes ADR-XXX」。

**根因**：需求面只钉行为（扣几分、怎么确认），不钉「为什么门禁要拆」与「为什么确认环是这个协议形状」；契约面只钉 wire 形状，不钉取舍。按本仓三份分工句「决策本体归 ADR.md」，这些必须落成 append-only 的决策条目。**拆两条而非一条的根因**：两条的决策轴不同（一是业务门禁模型、二是端云交互协议形状）、替代方案集不同、复用价值不同——ADR-022 是**跨端协议先例**（未来任何「云端发起需孩子确认的写动作」都引它），ADR-021 是一次性业务决策（门禁拆了就不会再拆一次）；且只有 ADR-021 需承载「反转 human 批示」的记账，把它混进协议决策会稀释那笔记账的可见性。

**改法**：在 `docs/decisions/ADR.md` 文件尾 append ADR-021 与 ADR-022（五小节固定格式），并在 ADR-020 的关联段之后 append 一条带日期的 amend 注记 bullet；既有 ADR-001~020 的**既有行零改写**、编号零跳号。三件合成**一次 append 编辑**（oldStr = ADR-020 关联段尾句，newStr = 该尾句 + CRLF + amend 注记 + CRLF + CRLF + ADR-021 + CRLF + CRLF + ADR-022），避免同一锚被两条编辑争用。逐字文本即下方追加块——**只此一份**，不在 §6 另附副本（两份逐字文本必然漂移，落地以本块为唯一装配来源）。`spec 关系 = within-spec`；门禁模型与协议形状为架构裁量。

**ADR-020 不加 superseded 的判据**：superseded 适用于「决策本体被推翻」；本批推翻的只是 ADR-020 顺带提到的**一个下游用途**（目标分值作兑换门禁），而 ADR-020 的六个决策点（id/名称/美术/数量归代码种子、分值两段式、合并点唯一、改值只认 id 且零分录只 bump revision、覆盖违约 fail-loud、覆盖不入契约）**逐条继续为真**——目标还在、进度线分母还在、家长可配还在、改值命令还在。故采 amend 记载（形式甲 + 形式乙并用），不采 superseded。

原文（`docs/decisions/ADR.md:176` ADR-020 关联段尾句子串，逐字；起草期 `grep -cF` 实测命中 = 1；本 T 的三件 append 以它为唯一定位锚）：

```text
交 `/triage-change` + dev-loop，不在本批。
```

追加（oldStr = 上方锚块〔逐字保留、不改一字〕，newStr = 该 oldStr + CRLF + 本块；即先在 ADR-020 关联段之后 append 一条 amend 注记 bullet，再空一行接 ADR-021 与 ADR-022 两条新条目，既有 ADR-001~020 的既有行零改写；多行 newStr 按 §5 基线 H 用 CRLF）：

```text
- **2026-11-28 amend 注记（决策本体不变，「兑换门槛」措辞失效；`261128-points-freeform-deduct`）**：本条决策③「由 front 既有 revision 观察缝推 points_home 恢复帧带动设备端进度线刻度与兑换门槛」、决策④「静默退回会在家长不知情时改掉兑换门槛」与理由段「设备端刻度与兑换门槛自动跟随」三处的「兑换门槛」自 261128 起读作「**进度线刻度**」——兑换金额门禁已随契约 §1.4 `redeem_points` 退役（决策本体 = ADR-021），**目标分值不再是任何写入门禁，仅作进度线分母与家长可配的储蓄目标**。决策本体（① id / 名称 / 场景美术 / 数量归代码内出厂种子且不可改不可删、② 分值两段式与合并点唯一在 points.py、③ 改值只认预置 id / 只改分值 / 同一把尺 / 零分录 / 不改余额 / revision +1 / 同族幂等与同值 no-op、④ 覆盖违约 fail-loud、⑤ 游乐场出厂种子 40→100、⑥ 覆盖不入端云契约）**逐条继续有效、不加 superseded**：目标仍在、进度线分母仍在、家长可配面仍在、改值命令仍在，被推翻的只是「目标分值同时充当兑换门禁」这个下游用途。amend 记载沿 ADR-014 对 ADR-001 的先例（在新条目内记 amend、不覆盖被 amend 条目的决策本体），本注记的 append 形态沿 ADR-016「2026-10-26 注记」与 ADR-017「2026-10-28 P0 实产复测注记」先例（append-only、既有行零改写）。同源残留处置：arch §5.2 场景⑥E 与 §5.4 尾段各一处「兑换门槛」措辞**已随本批做最小半句修订**（分别改为「设备端进度线刻度随新分值更新（目标分值不再是写入门禁，ADR-021）」与「并连带改掉进度线刻度」；261125 批写在这两节的全部行为句逐字保全），故本注记的读法规则只对**本条 ADR 自身**的三处历史措辞生效——ADR 是 append-only 决策档、既有行不改写。

## ADR-021 · 目标与兑换门禁解绑：`redeem_points` 退役，任意名目任意金额的减分统一由 `deduct_points` 承载

- **日期**：2026-11-28（`261128-arch-review-points-freeform-deduct` 架构+契约面 Track B；行为输入 = requirements v1.73 S-F6.3 AC1/AC3/AC4/AC5 + S-F6.4 AC1/AC4 + §2.3 矩阵「P3 · 扣分确认子态」行 + §8 规则级砍除行，均 frozen；human 2026-11-26/27/28 原话与拍板见 spine `delivery/intake/261128-points-freeform-deduct.md` 的 `sources.humanVerbatim` 六条与 `openQ` 15 条）
- **决策**：① **把「目标」与「兑换门禁」解绑**：激活目标与进度线原样保留（储蓄激励 + 进度线分母 + 家长可配分值，ADR-020 全部继续有效），但**目标分值不再是任何写入门禁**；孩子说兑换什么、扣几分，就按他说的名目与分值扣（任意金额、任意名目），兑换塌缩为扣分。② **契约 §1.4 `redeem_points` 退役、新增 `deduct_points`**（`points` + `reason` 两键；执行器写 `delta = -points`，`reason` 住孩子说的名目）；退役处置 = 契约表行删除 + front 保留**一个版本**的显式拒绝 + 语音说明（不静默、不当 `deduct_points` 执行），一个版本后移除。**这是本仓契约面第一次退役一个已 merged 且有冻结验收的 control 动作**（human 2026-11-27 明确授权，spine `openQ.q8`）。③ **护栏替换**：从「金额必须等于激活目标分值」这一条门禁，换成三条护栏——单笔 ≤ 当前余额（超出温和说明「只有 N 分」且不落账）/ 事由必填（缺事由温和说明且不落账）/ **任何拒绝都必须说出来、不得静默**。④ **反转两条 human 明示批示并在此记账**：requirements 原 S-F6.3 补充规则「惩罚性扣分第一版不做」改为**本批做**；原 S-F6.4 补充规则「惩罚性扣分的门对所有通道关闭」改为**扣分对所有通道开放、护栏一致**（QQ 侧不设确认弹窗，家长消息本身即确认）。两处反转均由 human 2026-11-27 亲自裁定，v1.73 §8 已登记规则级砍除行（含 human 原话逐字）。⑤ **accepted residual（如实记账，human 2026-11-28 已明示接受）**：孩子可自行把余额扣到 0，且**加分侧仍任意金额自报即到账、无上限**（S-F6.3 AC2 本批不动）——账本完整性因此**依赖事后审计**（家长被动可查 + 既有删除更正通道），事前唯一刹车 = 设备端确认弹窗（ADR-022）。不写成需求约束，承载 = 本条后果段 + workstream PROPOSAL 非目标节。
- **理由**：目标锁是 2026-11-26 21:19 真机事故的**判据来源**——孩子在积分页说「兑换铅笔扣五积分」，OpenClaw 正确产出 `redeem_points points=5`，front 两次按契约正确拒绝（拒绝文本逐字 `redeem_points only accepts the active target value 100, got 5`，当时激活目标 = 游乐场 100 分、余额 70），**且拒绝是静默的**。也就是说：契约、实现与验收全部按设计工作，而孩子的合法诉求在现行设计里**根本不可表达**——这是门禁模型本身的缺陷，不是实现缺陷。删 `redeem_points` 而不保留别名或双动作的理由：兑换塌缩为扣分后两个 action 语义完全相同，保留同义双动作会迫使 prompt 面向模型解释两者差别，而「**模型分不清近义动作**」正是本次事故的根因族（模型把「兑换铅笔扣五积分」映射到目标锁的 `redeem_points` 而非任意金额的减分）——留着一个语义重叠的动作就是留着下一次误映射的入口。进度线保留的理由：**进度线的意义不依赖门禁**——「我还差多少能换到游乐场」在孩子能随时花 5 分换铅笔之后依然成立，任何扣分都让他离目标更远；human 2026-11-27 原话「为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线」正是这条判断，需求面的载体 = S-F6.1 AC3 把「『够不够兑换』只是小伴与场景标在线上的位置关系，不是页面状态」从附带说明**升格为进度线存在的正当性依据**。护栏取「单笔 ≤ 当前余额」而不取绝对常量上限的理由：human 明确否决了 architect 推荐的绝对常量 20 分；余额封顶既保住「不得扣成负」这条 frozen 口径（requirements S-F6.1 AC5 / S-F6.2 AC4 与契约 §1.3⑦ 生产纪律三处零改动），又不对孩子的合法消费设一个需要随年龄重调的魔数。
- **备选与放弃原因**：① **放宽门禁阈值**（把「必须等于目标分值」改成「≤ 目标分值」或「任意 5 的倍数」）——放弃：仍然是门禁，仍然会拒绝孩子的某一部分合法诉求，且阈值本身需要人维护；本批的问题是「门禁该不该存在」而不是「阈值该定多少」。② **保留 `redeem_points` 作 `deduct_points` 的别名**——放弃：wire 上多一个同义动作，prompt 面必须解释差别，模型误映射面不减反增（正是事故根因族）；别名的唯一收益是省掉一次退役，而退役成本已由 census 量化为可分类处置（A 真退役 / B 换造数手段 / C 文字刷新三类，见该批 PROPOSAL §3.3）。③ **保留 `redeem_points` 作「兑换库内奖励」的专用动作、`deduct_points` 只管库外**——放弃：这就是 human 明确推翻的**宽读**（整体废除奖励库）的反面版本，同样要求模型区分「这个奖励在不在库里」，而库的存在对孩子不可见、对模型是纯负担；且需求面已裁 S-F6.5 整条 story 保留但**只作储蓄目标**，不再有任何「库内兑换」语义。④ **整体废除奖励库、退役目标与进度线**（宽读版方案）——放弃：human 2026-11-27 推翻（原话见上）；代价实证 = 需退役 S-F6.5 整条 story、删契约 `target` 四键与 `asset` 闭集、回退 `ec195ec5` 与 v1.72、重画固件积分主页、整件退役三个验收文件、给 ADR-020 加 superseded，且会让在途的 261124 实现面失去意义——窄读把这一切归零。⑤ **给扣分设绝对上限常量**（architect 起草期推荐 20 分）——放弃：human 否决，理由见上（余额封顶已足够，魔数需随年龄重调）。⑥ **把「孩子可自行扣到 0」写成需求约束或加二次门槛**——放弃：human 2026-11-28 明示接受为 residual（决策⑤），加门槛等于把刚拆掉的门禁换个名字装回去。⑦ **本批同时给加分侧加上限护栏**——放弃：需求面明确「加分护栏（单笔分值上限）仍不做」（S-F6.3 补充规则第一版边界，v1.73 逐字保留），扩了就是架构面暗改需求；不对称性如实记在决策⑤ 的 residual 里。
- **关联**：requirements v1.73（S-F6.3 AC1/AC3/AC4/AC5 与补充规则、S-F6.4 AC1/AC4/AC5 与补充规则、S-F6.1 AC3/AC5、S-F6.2 AC2/AC4、S-F6.5 AC5 与补充规则、§2.3 矩阵「P3 · 扣分确认子态」行、§2.2 键帽条覆盖层枚举、NFR-OFF-1、NFR-PERF-4、§8 规则级砍除行、§9 v1.73 行）；arch §2.4 原则 3（扣分护栏与 pending 属可机判执行层）/ §4 两条 NFR 映射 / §5.1.2 points.py 行（护栏单源 + 结构化拒绝回执）与 QQ skill 行 / §5.2 场景⑥A⑥B 与尾段、**⑥E 与 §5.4 尾段的「兑换门槛」残留对账（本条是该两处半句修订的决策依据）** / §5.5.5 积分静态语义判据边界 / §7 E1 指针；契约 §1.3⑦ 字段约束与生产纪律、§1.4 `deduct_points` 行与表后段、§1.5 第 3 与第 7 条、§1.6、§1.3 末与 §四 末两条契约变更记录段；ADR-018（积分账本确定性单 writer 与分页）——本条改的是**写入门禁模型**，单 writer 与分页语义零改动；ADR-020（预置分值种子 + 覆盖）——本条 **amend 其「兑换门槛」措辞、不 supersede 其决策本体**（amend 注记同批 append）；ADR-022（扣分确认环，同批立）——本条的第三条护栏「设备端确认」由其承载；ADR-001（渲染面 == 声明面 == 被测面）——支撑「prompt 三面的 `deduct` 子命令字面必须与 `points.py` CLI 同批相等」；spine = `delivery/intake/261128-points-freeform-deduct.md`（15 条 openQ 全部 resolved，q7 记宽读→推翻→窄读三轮、q8 裁删 `redeem_points`、q15 记 accepted residual）；设计稿 = `delivery/intake/261128-points-freeform-deduct.design.md`；实现面（`points.py` 的 `deduct_points` 与 `redeem_points` 退役、front 拒绝沿语音注入、prompt 三面刷新、131 行 redeem census 的 A/B/C 三类处置、两条冻结验收基数断言反转）交 ③ 拆包 W1 + dev-loop，不在本批。

## ADR-022 · 扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」的写确认环；新增 `points_confirm` view 与 `kidpal_points_confirm` 上行消息

- **日期**：2026-11-28（`261128-points-freeform-deduct` 架构+契约面 Track B；行为输入 = requirements v1.73 S-F6.3 AC4 + S-F6.3 补充规则 + §2.3 矩阵「P3 · 扣分确认子态」行 + WF-F6-03，均 frozen；human 2026-11-27 在看到「改判 ③ 拆包 / 触 UI / 要出图」的代价声明后仍选确认弹窗，spine `openQ.q4`）
- **决策**：① 扣分是**写前确认**（先问孩子、再写账），不是破坏性动作确认——它不毁掉孩子已产生的内容，借用的只是同族覆盖层形态与手势映射。② 载体 = **新增下行 view `points_confirm`（契约 §1.3⑨）+ 新增上行私有消息 `kidpal_points_confirm`（契约 §四）**，display 白名单 9→10（additive，既有 9 个零偏移）。③ **pending 由 front 按连接持有**（command_id → {points, reason}），不落盘、不进 `points/state.json`、**跨连接不恢复**（连接期 bootstrap 不推 pending 确认帧）；超时（起步 10 秒，真机调优后回填 arch §6.5 第 4 条）即丢弃。④ **设备只回传 `command_id` 与 `decision`、不回传任何数值**——`command_id` 只能取 front 下发过的值（设备不造 id），金额与事由一律以 front 持有的 pending 为准，故设备侧无法伪造一笔金额或事由不同的扣分；不在 pending 集合内 / 跨连接伪造 / 超时后迟到的回执一律拒绝且不落账。⑤ **三沿降级口径**：超时 = 不落账 + 一句轻回应 + 停留原页；取消（BOOT 任一手势）= 不落账 + 停留原页；断连 = pending 丢弃、不补发、不在下一次建连时重弹。三沿**都不落账**（fail-safe：账本永不被错误写入）。⑥ **手势与超时**沿删除确认同族：整屏覆盖 + KEY 短按确认 + BOOT 任一手势取消 + 10 秒无操作静默取消 + 其余手势不响应 + 覆盖层内页点消失 + BOOT 不翻页；弹窗覆盖在孩子**当前所在页**之上（不先跳页），确认后跳积分本页展示新余额、取消与超时停留原页。⑦ **确认提示语由 front 注入**（与确认帧同刻的 `kidpal_speak`，ADR-003 音频链），**不由模型回复文本承载**——弹窗与语音同源同刻，不存在两层竞争，并直接压住「模型预宣结果」这个缺陷。⑧ **QQ 侧不走确认环**（家长消息本身即确认，且 requirements S-F6.4 AC4「一次性可判、不依赖多轮澄清问答」是硬约束）。⑨ 确认环与传输幂等是**双层、互不替代**（pending = 写前授权，command_id 回执 = 写后幂等；任一层单独失效即产生真实缺陷），权威承载 = arch §6.5 第 4 条。
- **理由**：**为什么不用语音二次确认**（「你确定要扣 5 分吗？」再听一句）——三条：human 明确裁弹窗（在看到代价声明后仍选它）；语音二次确认与本仓「一次性可判」的同族纪律冲突（S-F6.4 AC4 明定 QQ 命令不依赖多轮澄清问答，设备侧的 ASR 误识率会让二次确认本身成为新的误判源）；成本最高收益最低——它需要 front 承载一个跨轮次的对话状态机（记住上一轮问了什么、这一轮是不是回答），而弹窗只需要一个 pending 键值对。**为什么 front 持有 pending 而不是设备持有**：设备是哑终端（arch §2.1）、业务状态只驻 RAM 且掉电即失（决策 24 介质禁令），把待确认的金额放在设备侧就等于让设备持有一份业务真相；放在 front 则与「唯一确定性 writer 在 points.py、front 是唯一公网入口」的既有分层一致，且天然获得「按连接权威」这个防伪边界（沿 `kidpal_story_discard` 的「不信载荷 session_id、以连接为准」纪律）。**为什么设备不回传数值**：若设备回传 points，则任何一次帧篡改或固件缺陷都能改掉扣分金额，而 front 无从对账；只回传 command_id 与决定，使设备的权限严格限于「对 front 已经算好的这一笔说是或否」，与 `kidpal_points_delete` 的「id 只能取 points_ledger items 下发过的值，设备不造 id」同族。**为什么用新 view 而不复用 `control` 动作**：① 覆盖层演出 + 带数据的权威载荷在本仓**恒用 view 承载**（查字 = `char`、提醒 = alert 通道），`control` 的语义是「设备行为指令」、其 `data` 是按 action 自由形状且**无 shape floor**（契约 §1.5 第 3 条的机械校验按 view 建），把 command_id / points / reason / balance_after 放进 control 等于**放弃机械校验面**；② 复用 control 会逼出「网关决定类第三型（需设备演出且需回执）」，**永久复杂化 §1.4 的分类学**（现行「四个网关决定类动作分两型」是本仓 261115 批才刚消解过一次自相矛盾的产物），而新 view 的代价是一次性可枚举的：白名单 9→10 + `view_router.c` 一条分支（无计数常量）+ `mcp_server.cc` 工具说明 + `display_schema.py` 两处 + 两条冻结验收基数断言反转。**先例关系（三件，说明本决策不是凭空新机制）**：覆盖层演出 = §1.3① `char` view 与 §三 提醒弹窗（整屏覆盖、页点消失、BOOT 不翻页）；设备回执 = §三「渲染完成回 JSON-RPC 回执」（渲染即确认、即出队）；front per-connection pending + 超时巡检 = §5.1.2 的 `pending_stop` 10 秒窗口（`PENDING_STOP_SECONDS`，同为按连接持有、超时丢弃、跨连接不恢复）。
- **备选与放弃原因**：① **语音二次确认**——放弃：见理由段三条。② **复用 `control` 动作承载确认帧**——放弃：见理由段两条（放弃机械校验面 + 永久复杂化 §1.4 分类学）。③ **设备本地持有 pending 并在设备侧判定超时**——放弃：违哑终端与介质禁令（业务状态不得驻设备），且设备无权威余额、算不出 `balance_after`。④ **设备回传 points / reason 以便 front 少存一份状态**——放弃：把伪造面从「决定」扩到「金额」，防伪造边界失效。⑤ **新增一对请求-应答消息（front 问、设备答、front 再确认收到）**——放弃：本仓已有隐式 ack 先例（`kidpal_story_delete` / `kidpal_points_delete` 的「重推对账 = 隐式 ack」），落账结果由既有 `points_home` 帧承载即可，新增应答帧是纯增量成本且违反 ADR-005 的边界克制。⑥ **pending 跨连接恢复（写进 state 或重连后重弹）**——放弃：孩子早已不在那个语境里，重连后弹出过期确认比不弹更糟；断连即丢弃是 fail-safe 侧。⑦ **确认环同时用于加分**——放弃：加分是「自报即到账」的正向动作，无 ASR 误扣风险面，加一层确认只增加摩擦；需求面亦未要求（S-F6.3 AC2 不动）。⑧ **QQ 侧也走确认环**——放弃：见决策⑧，家长消息本身即确认，且违 S-F6.4 AC4 硬约束。⑨ **把 10 秒超时值写进契约**——放弃：它是行为策略而非数据形状，权威承载 = arch §6.5 第 4 条（真机调优后回填），契约 §1.3⑨ 只给 `timeout_sec` 缺省示意，与 `data.restore` 的「触发时机属行为策略、不进契约」同型处理。
- **关联**：requirements v1.73（S-F6.3 AC4 与补充规则、§2.3 矩阵「P3 · 扣分确认子态」行与矩阵注记「同族口径住三处」的两点差异、§2.2 键帽条覆盖层枚举、WF-F6-03 扣分确认弹窗线框、S-F6.4 AC1/AC4、NFR-PERF-4 两段软时延）；arch §5.1.1（`points_page` 职责追加确认覆盖层子态、view 路由 9→10、MCP 工具面 `points_confirm` 不属 restore）/ §5.1.2 front 行（确认环六步职责 + 拒绝与超时沿必须注入语音 + bootstrap 不恢复 pending）与 display_schema 行（来源门禁）/ §5.2 场景⑥A 与 ⑥C / §5.3.3（部署序与四格中间态）/ §5.4（渲染缓存追加 pending command_id）/ §5.5.4（`points-deduct-confirm` 覆盖层态）/ §6.5 第 4 条（pending 意图，本条的机制权威）；契约 §1.3⑨ `points_confirm`、§1.4 表后段「`points_confirm` 不是 control 动作」、§1.5 第 3 条（白名单 9→10 与来源门禁）与第 7 条（pending 与设备不回传数值）、§1.6（不得生成 `points_confirm` 任何字段、不得代替设备宣布确认结果）、§四 `kidpal_points_confirm`；ADR-003（`kidpal_speak` 借引擎既有音频链出音——确认提示语与拒绝话术的注入通道）/ ADR-005 与 ADR-010（restore 语义与「数据面更新 vs 前台接管分离」——本条明确 `points_confirm` **不属** restore，是该模式的反例边界）/ ADR-007（删除 = 端→网关单向 + 隐式 ack 对账，本条上行消息同型）/ ADR-011（设备发起请求—应答环的边界克制）/ ADR-018（积分单 writer 与分页）/ ADR-019（通道常驻与会话边界——pending 不跨连接恢复与「连接期一次性 bootstrap」语义对齐）/ ADR-021（同批立，本条承载其第三条护栏「设备端确认」）；**回归 canary** = commit `32534a67`「语音轮结束回落原页而非首页——修 P2/P3 被踢回 P1」：确认环收口后语音轮必须按既有会话结束规则回落原页，不得回退该修复，此项列为 W2 固件包的验收断言；spine = `delivery/intake/261128-points-freeform-deduct.md`（q4 确认弹窗、q9 兼容窗口在窄读下已无实质内容、q12 确认提示语由 front 注入）；实现面（固件覆盖层子态与上行发送缝、front pending 状态机与拒绝沿语音注入、两条冻结验收基数断言反转）交 ③ 拆包 W1 / W2 + dev-loop，不在本批。
```

目标文件：`docs/decisions/ADR.md`（改，ADR-020 之后 append 一条 amend 注记 + 文件尾 append 两条新条目）

---

## 3. 影响面 sweep 分类（ARQ-096 义务，UNCLASSIFIED=0）

### 3.1 面级分类

| 面 | 文件 / 范围 | 类别 | 说明（消费方写清） |
|---|---|---|---|
| 架构面 | `docs/architecture.md`（头部定名行、§2.4 原则 3、§4 两条 NFR 映射、§5.1.1 三行、§5.1.2 四行、§5.2 场景⑥A⑥B⑥C 与尾段、**§5.2 ⑥E 与 §5.4 尾段各一处「兑换门槛」残留最小半句对账（R1 F1）**、§5.3.3 新条、§5.4 渲染缓存行、§5.5.4、§5.5.5、§6.5 第 2 条与新增第 4 条、§7 E1 指针、§12 新行） | 本批落地（manifest） | 消费方 = portfolio-planner / planner / acceptance-author / builder / verifier / 运维面；§5.2 ⑥A 与 §6.5 第 4 条是确认环的机制权威，§5.3.3 新条是部署序权威 |
| 契约面 | `docs/contracts/interface-contract.md`（§1.3⑦ 两处半句、§1.3 新增 ⑨、§1.3 末新记录段、§1.4 `redeem_points` 行换代与表后段两处、§1.5 第 3 条三处与第 7 条两处、§1.6 三处、§四 新增一条与新记录段） | 本批落地（manifest，触契约分支） | 消费方 = 固件 `view_router.c` / `mcp_server.cc` / `points_page.c`、front `display_schema.py` / `front_app.py`、OpenClaw prompt 三面、冻结验收；合并过 `pre-merge-escalation-gate.mjs` 三件联立 |
| 决策面 | `docs/decisions/ADR.md`（ADR-020 后 append 一条 amend 注记 + 文件尾 append ADR-021 / ADR-022） | 本批落地（manifest） | 消费方 = 后续任何「云端发起需孩子确认的写动作」批（引 ADR-022）与任何积分门禁相关批（引 ADR-021）；append-only，ADR-001~020 既有行零改写 |
| 需求面 | `docs/requirements.md` | 未触（零改，机械保护） | v1.73 已 frozen（commit `780f8973`）且为本批行为权威；§5 第 5 项以 `git hash-object` 双时点核对，防借本批回改 |
| 术语面 | `docs/glossary.md` | 未触（主线程已随 v1.73 同批改完） | 起草期实读确认 `:15`「激活目标」已补「**激活目标是储蓄激励与进度线分母，不再作为任何写入门禁**（v1.73，`261128-points-freeform-deduct`…）」、`:16`「账本分录」已改「加/扣统一形状，扣分名目住原因位」；本批零动作 |
| UI 设计面 | `docs/ui/UIUX-DESIGN-BRIEF.md` / `UI-DESIGN-VERSIONS.md` / `kidpal-ui-design-v9.html` | 未触（human 2026-11-27 明示豁免出图与看图终拍） | 豁免范围 = **仅新增覆盖层** `points-deduct-confirm`；主页不重画、**V9 current 指针不升版**；uiux-author 只产 brief 升版与出图规格单，builder 布局坐标权威 = 既有 `points-delete-confirm` 帧 + 规格单；观感终判延至实现包真机轮（授权载体 = requirements v1.73 §9 版本行依据列 + spine `openQ.q11`，本批 arch §5.5.4 已把这条替代关系写进 canonical） |
| 治理面 G1/G2/G3 | `AGENTS.md` / `CLAUDE.md` / `docs/DEV-GOVERNANCE.md` / `.claude/**` | 未触（零触） | 本批不新增门、不改判档判据、不改任何 agent 定义或脚本；`.claude/scripts/**` + `verify-gates.json` + `hooks/` 无一处硬编 view 基数、view 名清单、control action 名或 story 编号表，故白名单 9→10 与 `redeem_points` 退役不触任何 gate 或登记表（设计稿 faceMap.governance 结论，本批采纳） |
| 实现面·云端 | `server/gateway/points.py` / `front/front_app.py` / `display_schema.py` | 交 ③ 拆包 W1 + dev-loop | 见 §3.8 第 1 项；**不入本批 manifest**（按 `.claude/rules/repo-structure.md` 属实现面、writer = dev-loop） |
| 实现面·固件 | `firmware/main/display/points_page.c` / `.h` / `view_router.c` / `keybar.c` / `kidpal_render_node.cc` / `mcp_server.cc` / 上行发送缝 | 交 ③ 拆包 W2 + dev-loop | 见 §3.8 第 2 项 |
| 实现面·冻结验收与夹具 | `server/acceptance/**`（含 2 条基数断言反转）/ `server/tests/**` / `firmware/main/test/**` | 交 ③ 拆包 W1 / W2 + dev-loop | 反转 2 条的显式申报见 §3.7；`redeem` census 三类处置见 §3.3；改已 merged 包的冻结验收属需授权动作，不得由实现批静默改判据 |
| 实现面·部署 prompt / skill | `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` / `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` / `.../workspace-kidpal/kidpal-points-answer/SKILL.md` | 交 ③ 拆包 W1 + dev-loop | 见 §3.8 第 3 项；按 ADR-001 三面相等与代码同批落，**不入本批 manifest**（理由同 261125 批：ADR-001 要求 prompt 面与 `points.py` CLI 字面**同批**相等，本批先改 skill 会写下一个尚不存在的子命令名） |
| 证据 / 队列面 | `delivery/intake/261128-points-freeform-deduct.md`（anchors.arch / anchors.contract 回填）、`delivery/review/INDEX.md`、`delivery/workstreams/261128-points-freeform-deduct/**`（待建） | 主线程记账（非本批 manifest） | 由主线程跑 `node .claude/scripts/changes-index.mjs --upsert 261128-arch-review-points-freeform-deduct` 与 spine anchors 回填；architect 不改 spine 历史字段、不跑该脚本。**本批不立新 debt 条目**（设计稿 §2 不动清单第 36 项：资产继续在用、无遗留），`REQ-261126` 与 `TECH-261126` 两条 debt 保持 live 不 closed |
| live 数据面 | ECS `/opt/kidpal/points/state.json` | 未触（本批零 live 动作） | 形状零变化、零迁移、零备份要求；线上临时自定义目标「游乐场 100 分」的收口三步仍归 261124 实现包（arch §5.3.3 既有那条），**不并入本批** |

**UNCLASSIFIED = 0**：本批触点面（架构 / 契约 / 决策）与全部牵连面（需求 / 术语 / UI / 治理 / 实现四类 / 证据 / live）均已在上表分类，无「待定」。

**与设计稿 §2「本批不动清单」37 项的逐条对照**（该清单是本批 T 集的栅栏）：需求面第 1–10 项 = 本批零触（需求面已由 v1.73 承载，本批不回改）；契约面第 11–18 项 = **逐条遵守**（`target` 四键与示例与 `asset` 闭集保留 / `:196` 负余额句逐字保留 / §1.3⑧ 零改动 / 既有 14 条记录段全保留 / §四 `kidpal_session_ctx` 零改动 / `kidpal_points_delete` 与 `kidpal_points_page` 与 `kidpal_story_*` 与 `listen` 与 `kidpal_keepalive` 零改动 / §1.4 表后段「四个网关决定类动作分两型」的计数与分类学逐字不动只换成员 / §二 §三 零改动）；架构面第 19–27 项 = 第 20/21/22/23/25/26/27 项**逐条遵守**，**第 24 项（ADR-020 不加 superseded）遵守**；**第 19 项（§5.2 场景⑥E 整段保留不动）经 architect-reviewer R1 按查 4 裁定为 (a) 最小半句修订**——该条立法意图是防宽读式过度扩张（整段删 ⑥E、撤销 261125 目标配置能力），不覆盖被本批证伪的「兑换门槛」从句，故 T6 对 `:242` 与 `:308` 各删一处失真子句、**261125 批的全部行为句逐字保全**（裁定理由与逐字处方见 §4 OQ-1 与 T6；残留 census 见 §3.4）；实现面与账本第 28–37 项 = 本批零触（全部交 dev-loop 或保持不动）。

### 3.2 view 白名单 9→10 的活文档 census（sweep 透镜义务）

**枚举命令**（起草期 2026-11-28 实跑；命令与逐行输出 verbatim 见 §5 基线 A）：

```text
grep -rn "9 view\|9 个 view\|九选一\|VALID_VIEWS\|白名单 7→9\|白名单仍\|9 选 1" \
     docs/ server/ firmware/ .claude/   （排除 archive/ 与 docs/notes/showme/）
```

**必改 = 7 处（与设计稿 §4.4 逐条一致，实跑复核无出入）**：

| # | 位置 | 现行字面 | 本批处置 | 承载 T |
|---|---|---|---|---|
| 1 | `docs/architecture.md:182` | 「9 view 白名单路由（text/home/…/points_ledger）」 | 基数 9→10 + 枚举补 `points_confirm` + additive 零偏移句 | T3 |
| 2 | `docs/architecture.md:187` | 「工具说明与路由扩至 9 view」 | 基数 9→10 + `points_confirm` 不属 restore 例外 + 上行枚举补 `kidpal_points_confirm` | T3 |
| 3 | `docs/architecture.md:200` | 「9 view 白名单 + 积分 shape floor + 来源门禁」 | 基数 9→10 + 动作枚举换代 + `points_confirm` 来源门禁 + redeem 退役处置 | T4 |
| 4 | `docs/architecture.md:350` | 「view 白名单由七选一改九选一」 | 补「本批改十选一」+ 两类薄意图换代 | T7 |
| 5 | `docs/architecture.md:466` | 「9 view 白名单（本批 + points_home/points_ledger…）」 | 基数 9→10 + 按 changeId 点名两次加法（并校正 261103 遗留的「本批」自指措辞） | T9 |
| 6 | `docs/contracts/interface-contract.md:258` | 白名单枚举 9 项 +「白名单 7→9」+「白名单仍 9 个 view、零扩」 | 枚举补 `points_confirm` + 基数注记补「9→10，2026-11-28」+ **反转「零扩」句** | T10（K9/K10/K11） |
| 7 | `docs/contracts/interface-contract.md:267` | 「view 取 char/…/points_ledger 之一」 | 枚举补 `points_confirm` | T10（K14） |

**不改 = 6 处（append-only 历史账与已归档制品；设计稿 §4.4 记「3 处」，实跑发现其漏列 3 处，逐条见下）**：

| # | 位置 | 性质 | 与设计稿的出入 |
|---|---|---|---|
| 1 | `docs/architecture.md:569` | §12 的 `261103-star-points-story-cover` 历史行（两处「9 view」） | 一致（设计稿已列） |
| 2 | `docs/contracts/interface-contract.md:368` | 261116 契约变更记录段（「display 白名单仍 9 个」） | 一致（设计稿已列） |
| 3 | `firmware/main/test/acceptance/red-baseline/red-baseline-summary.char-stroke.md:87` 与 `.../story-p3-red-baseline-summary.md:148` | 两件历史红基线制品（「VALID_VIEWS 七 view 白名单零漂移」） | 一致（设计稿以「两件」计为 1 项） |
| 4 | **`docs/contracts/interface-contract.md:366`** | 261103 契约变更记录段（「§1.5 白名单 7→9 与积分来源门禁」） | **设计稿漏列**——它与 `:368` 同为 append-only 历史账，处置相同（不改），但漏列会让「不改清单」看起来不完整，落地核验时可能被误判为残留 |
| 5 | **`docs/debt/contract/_archive/2026/CDQ-261103-star-points-story-cover.md:21`** | 已结项归档的契约决策账条目（「③ §1.5 白名单 7→9 + 积分来源门禁」） | **设计稿漏列**——已归档制品，append-only 纪律下不改写 |
| 6 | **`firmware/main/display/view_router.h:37`** | 头文件注释「既有 0..6 零偏移——契约 §1.3⑦⑧ 白名单 7→9 的设备消费半」 | **设计稿漏列**（设计稿只点了 `view_router.c`）——该注释陈述的是 261103 批的历史事实，本批 additive 9→10 后它仍为真，**不改**；归 W2 的 C 类文字刷新裁量（可顺手补一句 9→10，非验收要求） |

**代码面（交 dev-loop，不入本批 manifest）**：`server/gateway/display_schema.py:7-8`（模块 docstring 的 `VALID_VIEWS ==` 列举 +「（2026-11-04 additive 7→9）」注记）与 `:31-32`（`VALID_VIEWS` 定义前注释）与 `:33-43`（`VALID_VIEWS` 集合本体，9 个成员）→ W1 加 `points_confirm`；`:155-156` 的白名单校验按集合工作、**无基数常量**、自动跟随。`server/gateway/front/front_app.py:1891` 把 `sorted(gw_display.VALID_VIEWS)` 传出 → **自动跟随、零改动**（设计稿结论经实跑复核成立）。`firmware/main/display/view_router.c` 按 view 名逐条 `strcmp` 路由、**无计数常量**（`grep -nE "COUNT|_N\b|NUM_|= *9\b"` 对 `view_router.c` 与 `view_router.h` 零命中）→ 加一条分支即可，既有 points 分支形态在 `:62-69`、子页判定在 `:141-152`。`firmware/main/mcp_server.cc` 工具说明文本 → W2 刷新。`server/acceptance/test_points_e2e_spike.acceptance.py` 的 docstring 与注释 7 处（`:18`/`:87`/`:151`/`:176`/`:772`/`:781`/`:785`）+ `server/acceptance/test_story_cover_nav.acceptance.py:7` + `firmware/main/test/points_spike.acceptance.c:677` = 「白名单 7→9」历史注记的 C 类文字刷新（设计稿未列，本稿补入 census 以闭合枚举）。

**完备性论证**（复扫模式完备性先验）：本 census 扫的是「view 白名单基数的字面承载」，形态集 = ① 中文基数形（`9 view` / `9 个 view` / `九选一`）② 迁移注记形（`白名单 7→9`）③ 零扩声明形（`白名单仍`）④ 代码常量形（`VALID_VIEWS`）⑤ 变体（`9 选 1`）。范围 = `docs/` + `server/` + `firmware/` + `.claude/`，排除 `archive/` 与 `docs/notes/showme/`。**已知漏网形态申报**：以英文写成的基数（`nine views`）与以表达式承载的基数（如 `len(...) == 9`）不被上述正则的中文形覆盖——前者起草期另以 `grep -rn "VALID_VIEWS"` 交叉核对（命中面已全部列入上表），后者已由 §3.7 的两条硬基数断言 census 单独覆盖（`len(set(views)), 9` 与 `len(ds.VALID_VIEWS), 9`），故无遗漏。

### 3.3 `redeem_points` census 与 A/B/C 三类抽样归类

**枚举命令与结果**（起草期 2026-11-28 实跑，命令与逐文件行号 verbatim 见 §5 基线 B）：活文件（排除 `delivery/**` 证据面、`docs/debt/**` 账本与归档、参考树、`build/`、`__pycache__`）命中 = **131 行 / 21 文件**。

**与设计稿「125 处 / 19 活文件」的出入与逐项对账**：设计稿的口径排除了 `docs/requirements.md` 与 `docs/decisions/ADR.md` 两份 canonical（它们在 census 里各命中 3 行与 1 行），且 `server/gateway/points.py` 计 22 行（本稿实测 24 行，差 2 行 = `_cmd_redeem` 派生形态，设计稿自陈「含 `_cmd_redeem` 等派生形态实际略高」）。**逐项对账**：131 − 3（requirements）− 1（ADR）− 2（points.py 派生形态差）= **125**；文件数 21 − 2 = **19**。故两个口径**完全可调和**，不是计数错误；本稿按「以实跑为准」报 131/21，并把差额的三处归属点名如上。**注意 `docs/requirements.md` 的 3 行命中在 v1.73 里已是对旧门禁的否定与历史记账**（`:8` 状态行、`:937` §8 规则级砍除行、`:949` §9 版本行），属 C 类且**已由需求面批处置完毕**，本批与实现面均零动作；`docs/decisions/ADR.md:176` 是 ADR-020 关联段对 261125 批的事实记载（「§1.4 `redeem_points` 行示例同批改值」），append-only 历史、**不改**。

**逐文件分布（活文件 21 件，行号 verbatim 见 §5 基线 B）**：`server/gateway/points.py` 24 / `server/acceptance/test_points_ledger_core.acceptance.py` 21 / `server/acceptance/test_points_e2e_spike.acceptance.py` 20 / `server/tests/test_points_spike_units.py` 9 / `docs/contracts/interface-contract.md` 7 / `server/gateway/display_schema.py` 6 / `firmware/main/test/points_spike.acceptance.c` 6 / `server/gateway/front/front_app.py` 5 / `server/acceptance/test_qq_points_channel.acceptance.py` 5 / `server/acceptance/test_points_device_ui.acceptance.py` 5 / `docs/architecture.md` 5 / `server/acceptance/test_session_end_intent.acceptance.py` 4 / `docs/requirements.md` 3 / `server/tests/test_points_ledger_units.py` 2 / `server/acceptance/test_reward_goal_config.acceptance.py` 2 / `server/acceptance/test_record_dialogue_guide.acceptance.py` 2 / `server/tests/test_points_cli_units.py` 1 / `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` 1 / `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` 1 / `firmware/main/display/view_router.c` 1 / `docs/decisions/ADR.md` 1。

**三类抽样归类（本批只给抽样；逐行全量分类归 W1 的 1g 前置技术评估，形态比照 261125 批 PROPOSAL §3.2 的 17 文件 A–E 分类）**：

- **A 类 · 真退役**（断言 redeem 门本身，或就是被退役的代码路径）。抽样实证：`server/gateway/points.py:600`（`def redeem_points(...)` 定义）、`:625-628`（目标锁判据与拒绝消息，逐字见 §3.5）、`:638-640`（余额不足拒绝）、`:1276`（`def _cmd_redeem`）、`:1458`（CLI 注册表 `"redeem": _cmd_redeem,`）、`:1191-1192`（usage 两行）；`server/acceptance/test_points_ledger_core.acceptance.py:189`（coverage map 行 `K1L-A4 -> test_k1l_a4_redeem_active_target_gate_and_real_redemption`，逐字见 §3.5）；`server/tests/test_points_cli_units.py:143`；`server/acceptance/test_points_e2e_spike.acceptance.py:16`（K0PTS-A2 docstring「redeem 只认当前激活目标分值」半）、`:844-851`（`GATEWAY_DECISION_CONTROL_ACTIONS` 含 `add_points`/`redeem_points` 的登记断言 → 须改 `add_points`/`deduct_points`）；`server/acceptance/test_reward_goal_config.acceptance.py:64`/`:466` 中「改值后**兑换门槛**联动」的部分（**该文件整体保留**，只逐条判门槛联动的 case；「改值后**刻度**联动」的 case 必须继续绿）。
- **B 类 · 换造数手段、断言语义不变**（占多数）。抽样实证：`server/acceptance/test_points_ledger_core.acceptance.py:724` 逐字 `pts.redeem_points(state, 40, now=_t(60))   # 50 -> 10`（见 §3.5），下游 `:725-753` 消费该分录测删除重算、负余额、逐条前后余额与剩余分录保留——换成 `deduct_points(state, 40, "<名目>")`（余额前置满足即可）后**分页 / 重算 / 形状断言全部等价保留**。**一处与设计稿的分类分歧（如实申报）**：设计稿把 `:747` 的 `assertEqual(redeem_entry["reason"], "兑换游乐场")` 归 A 类；本稿判**它属 B 类**——该断言的语义是「删除重算后剩余分录的事由不丢」，换造数手段后只需把期望字面改成传入的名目，判别力不变，不构成「断言 redeem 门本身」。此分歧不影响工作量与处置方向，仅供 W1 的 1g 逐行分类时参考。
- **C 类 · 文字刷新**（docstring 与注释，不改判据）。抽样实证：`server/gateway/points.py:7`/`:10`/`:26`/`:32`/`:664`/`:676`/`:756`/`:787`/`:800`/`:812`/`:832`/`:1143`（模块头 frozen contract 注记、state 形状注记、回执命名空间隔离注记、六子命令分隔注释）；`server/gateway/display_schema.py:17`（docstring 的 `control/add_points|redeem_points from ANY path` 拒绝列举）、`:53`/`:57`/`:62`/`:148`/`:169`；`server/gateway/front/front_app.py:91`/`:1031`/`:1033`（`_consume_points_intent` docstring）；`firmware/main/display/view_router.c:97-100`（负锚注释「契约 §1.4 add_points / redeem_points 行」，逐字见 §3.5）；`firmware/main/test/points_spike.acceptance.c:13`/`:41`/`:166`/`:646`/`:693`/`:694`；`docs/architecture.md:567`（§12 的 261125 历史行，**不改**）；`docs/decisions/ADR.md:176`（ADR-020 关联段历史记载，**不改**）。

**census 的性质声明**：131 行是**引用面规模**，不是退役工作量。B 类占多数（换造数手段即断言语义等价保留），C 类是文字刷新，真正的 A 类退役抽样估算在 10–20 行量级。**riskTier 不因这个行数升级为 critical**：它是工作量而非不可逆性（B 类换造数手段后断言语义等价、A 类退役有 workstream 授权），不构成 critical 的三条触发条任一（实现包不写 `docs/contracts/**`、零迁移、零删数——删的是代码路径不是数据）。

### 3.4 「兑换门槛」措辞残留 census（起草期新发现，设计稿未覆盖）

**枚举命令与结果**（起草期实跑，命令与输出 verbatim 见 §5 基线 L；**R1 A2 处置：口径统一为 canonical 五件**）：`grep -rn "兑换门槛\|兑换门\|兑换校验\|兑换资格"` 对 `docs/architecture.md` + `docs/decisions/ADR.md` + `docs/contracts/interface-contract.md` + `docs/requirements.md` + `docs/glossary.md` 命中 **12 行**（arch 2 / ADR 3 / contract 1 / requirements 5 / glossary 1）；其中精确「兑换门槛」四字串 **9 行**（arch 2 / ADR 3 / contract 1 / requirements 3 / glossary 0——glossary `:15` 命的是「兑换门禁」不是「兑换门槛」）。**12 行中只有 arch 2 行是真残留**，其余 10 行分别是：contract `:192` 由 T10 的 K1 处置；ADR `:173`/`:174`/`:175` 由 T11 的 amend 注记承载读法；requirements 5 行（`:8` 状态行「目标与兑换门禁解绑」、`:705` S-F6.1 AC3「不是兑换资格门」、`:937` §8 规则级砍除行、`:949` §9 v1.73 行、`:950` §9 v1.72 行）**全是对旧门禁的否定 / 砍除记账 / append-only 版本行，需求面已处置**；glossary `:15`「不再作为任何写入门禁」由主线程随 v1.73 已处置。逐行归类：

| 位置 | 现行字面（片段） | 处置 |
|---|---|---|
| `docs/contracts/interface-contract.md:192` | 「设备端进度线刻度**与兑换门槛**一律按本字段伸缩，**云端兑换校验**一律按 points.py 当前合并结果」 | **本批已处置** = T10 的 K1（删门禁半句、改为「该字段不再是任何写入门禁」） |
| `docs/decisions/ADR.md:173`（决策③）/`:174`（理由）/`:175`（备选④） | 「带动设备端进度线刻度与兑换门槛」/「设备端刻度与兑换门槛自动跟随」/「设备端刻度与兑换门槛会停在旧值」 | **本批已处置** = T11 的 ADR-020 amend 注记（三处「兑换门槛」统一读作「进度线刻度」；既有行零改写，符合 append-only） |
| `docs/requirements.md:950`（§9 的 v1.72 行） | 「激活目标改值后设备端进度线刻度与兑换门槛随新分值更新」 | **已由需求面处置**：v1.73 的 §9 v1.72 行按 append-only 保留原文，v1.73 行⑤ 明写「S-F6.5 半句删除（特别裁定）——AC5 与补充规则删『与兑换门槛』联动」，故历史行的「兑换门槛」是版本记录的一部分、不改 |
| **`docs/architecture.md:242`（§5.2 场景⑥E）** | 「激活项改值后设备端进度线刻度**与兑换门槛**随新分值更新」 | **本稿新发现的残留 → R1 F1 已裁 (a) 随本批修订**（T6）。设计稿 §2 不动清单第 19 项明写「⑥E 整段保留不动」，起草期本稿未自行越界、升 §4 OQ-1 交裁；architect-reviewer 按查 4 裁该条立法意图不覆盖被本批证伪的从句，故做最小半句修订、261125 行为句逐字保全 |
| **`docs/architecture.md:308`（§5.4 尾段）** | 「fail-loud 拒绝加载、不静默退回种子（静默退回会把家长配的值悄悄改掉，**并连带改掉兑换门槛**）」 | **本稿新发现的残留 → R1 F1 已裁 (a) 随本批修订**（T6）。设计稿 §5.1 改动清单与 §2 不动清单均未点名该行（第 21 项只钉 `:293` 数据行与 `:294` 锁行），故本就不在栅栏内；同 OQ-1 裁定一并处置 |

**为什么这两处是真残留而不是可接受的历史措辞（= architect-reviewer R1 裁 OQ-1=(a) 的查 4 论证）**：与 ADR / §9 版本行不同，arch §5.2 ⑥E 与 §5.4 尾段是**现行有效的机制描述**（不是 append-only 历史账），planner 与 builder 会把它们当权威读。门禁退役后，「改值后兑换门槛随新分值更新」这句在系统里**没有对应物**——没有任何代码路径会因改值而更新一个门禁，即**本批自身改动直接证伪了它们**，属本批牵连面。设计稿 §2 不动清单第 19 项的立法意图是防宽读式过度扩张（整段删 ⑥E、撤销 261125 目标配置能力），不是把被本批证伪的从句一并冻结。**R1 已裁 (a) 随本批做最小半句修订，落点 = T6**；装配副本机械复核证明 261125 批写在这两节的 9 条行为句（只认预置 id / 只改分值 / 同一把尺 / 零分录不改余额只 bump revision / 同族幂等与同值 no-op / 合并点唯一 / fail-loud / 直读路径同规则 / 执行器只认 id）**各仍恰命中 1 次、逐字保全**（§5 留痕 ⑥），故不侵犯第 19 项立法意图。

### 3.5 实现面与决策档证据块（非本批 manifest 目标，不参与 cite 对账；逐字留痕）

以下各块是 §2 各 T 的证据引据，**住在实现面或已 frozen 的决策/需求档**，不属本批 landing-manifest，故列在本节而非 §2（避免被 `--cite-check` 当作落地文本对账）。

**① `server/gateway/points.py:623-628` — 目标锁判据（本次真机事故的判据来源，本批随 `redeem_points` 退役而消失）**：

```python
        active = _resolve_active(full)
        target_points = int(active["points"])
        if int(points) != target_points:
            raise ValueError(
                f"redeem_points only accepts the active target value {target_points}, "
                f"got {points}")
```

**② `server/gateway/points.py:638-640` — 余额不足拒绝（同族裸 `ValueError`，T1 要升级为结构化回执的第二个实例）**：

```python
            if int(full["balance"]) < int(points):
                raise ValueError(
                    f"redeem_points insufficient balance {full['balance']} < {points}")
```

**③ `server/acceptance/test_points_ledger_core.acceptance.py:723-726` — B 类造数夹具实证（redeem 只被当「产生一条负 delta 分录」用）**：

```python
        plus = pts.add_points(state, 50, "误记的大扫除", now=_t(0))
        pts.redeem_points(state, 40, now=_t(60))   # 50 -> 10
        st_before = pts.read_state(state)
        self.assertEqual(st_before["balance"], 10, "K1L RED(前置): 删除前余额非 10。")
```

**④ `server/acceptance/test_points_ledger_core.acceptance.py:189` — A 类真退役的 coverage map 行**：

```text
K1L-A4 -> test_k1l_a4_redeem_active_target_gate_and_real_redemption
```

**⑤ `firmware/main/display/view_router.c:97-100` — 固件从不消费 points 类 control 帧的负锚（「对固件零 breaking」的机械依据）**：

```c
    /* 负锚（261104-k0-points-e2e-spike [G1]；契约 §1.4 add_points / redeem_points 行）：
     * 积分两动作是**网关决定类**——front 截获薄意图交 points.py 执行，控制帧不发给
     * 任何一端；设备只消费执行后的权威积分视图。设备侧**不可路由** = 误下发即降级，
     * 绝不在此执行任何记账语义（故不登记 VRT_CTRL_* 数值码，落到下方 UNKNOWN）。 */
```

**⑥ `server/gateway/display_schema.py:7-8` 与 `:17-18` — 模块 docstring 的白名单列举与双路径恒拒声明（W1 的 C 类刷新对象）**：

```python
        VALID_VIEWS == {char, schedule, story_list, story_text, text, home, control,
                        points_home, points_ledger}   （2026-11-04 additive 7→9）
```

```python
                control/add_points|redeem_points from ANY path (front 截获执行，控制帧
                 不发任何一端；契约 §1.4) /
```

**⑦ `docs/architecture.md:198` — front per-connection pending 的既有先例（ADR-022 决策③ 的依据，逐字节选）**：

```text
**`pending_stop` → 受保护态，禁止当刻 cancel 与当刻释放**，交既有 10 秒巡检（`PENDING_STOP_SECONDS`）
```

**⑧ `docs/decisions/ADR.md:142` — amend 注记的 append 形态先例（形式乙，T11 的 ADR-020 注记照此形态）**：

```text
- **2026-10-26 注记（决策②的机制枚举部分失效，决策本体不变）**：`noisePatterns` 已于 2026-10-24 退役
```

**⑨ `docs/decisions/ADR.md:119` 与 `:125` — amend 记载的先例（形式甲，ADR-014 对 ADR-001，记载在新条目内、被 amend 条目零触碰）**：

```text
## ADR-014 · 记忆架构：Honcho 自托管 + 设备级 peer + 白名单资格门 + 抽取三层纵深（amend ADR-001 实例枚举）
```

```text
ADR-001（本 ADR amend 其实例枚举，不覆盖两原则本体）
```

**⑩ `docs/contracts/interface-contract.md:252` — 冻结验收反转显式申报的先例形态（§3.7 逐字引用其原句）**：

```text
冻结验收齿反转 1 条显式申报（`test_record_dialogue_guide.acceptance.py` 的 `self_push=True` + `end_session` 由 `assertFalse` 改 `assertTrue`，非静默改齿）
```

### 3.6 `ec195ec5` / requirements v1.72 处置（窄读终态 = 不回退）

**关键事实（起草期实跑核实，命令与 verbatim 输出见 §5 基线 F）**：`git show --stat ec195ec5` 的 **15 个文件全部落在 `delivery/` 与 `docs/` 两棵树下，零实现面代码**——`server/**` 与 `firmware/**` 命中 **0**。因此 `server/gateway/points.py` 的 `PRESET_TARGETS` 至今仍是硬编 40（预置分值可配的**实现**属 261124 实现包，尚未开工）。这给出两条结论：① 窄读下**不存在任何 live 代码回滚问题**（没有代码可回滚）；② 因奖励库与目标配置保留，**文档也无需回退**（v1.72 与 261125 批的全部 canonical 改动在窄读下继续为真）。spine `openQ.q10` 的「并入本批」整题因此作废。

**逐件处置表**（对照设计稿 §5.2，本稿逐件实读复核，无出入）：

| `ec195ec5` 落的东西 | 窄读处置 | 本批承载 |
|---|---|---|
| requirements v1.72（S-F6.5 AC1 预置 20/30/100/50 + AC5 可配 + S-F6.4 AC6） | **全部保留**；v1.73 只改 AC5 与补充规则的「兑换门槛联动」半句（三条既有规则收敛为两条），§9 的 v1.72 行原样保留 | 需求面已落（v1.73 §9 行⑤） |
| v1.72 的数值示例同步与 WF-F6-01/02 线框 | **全部保留**（WF-F6-02 只追加一条小额扣分示例） | 需求面已落 |
| architecture §5.1.2 合并单源句 / §5.2 ⑥E / §5.3.3 收口三步 / §5.4 数据行 / §5.5.2 资产登记 | **全部保留**；§5.3.3 只**追加**本批部署序条（T6），§5.1.2 只**追加**护栏单源与结构化拒绝回执句（T1），§5.4 只改**渲染缓存行**（T6）而数据行 `:293` 与锁行 `:294` 零改动 | T1 / T6 |
| 契约 §1.3⑦⑧ 与 §1.4 示例 40→100 + 「消费方不得硬编目标分值」约束句 | **保留**；约束句只删「与兑换门槛…云端兑换校验」半句（刻度伸缩仍真），§1.3⑧ 零改动 | T10（K1） |
| ADR-020（种子 + 覆盖、改值零分录、覆盖不入契约） | **不加 superseded**；按 amend 先例补一条带日期的 append-only 注记 | T11 |
| `delivery/review/261125-arch-review-preset-points-config/**` | **全部不回退、不改写**（批证据 append-only） | 本批零触 |
| live ECS 临时自定义目标「游乐场 100 分」 | **仍按 261124 的 arch §5.3.3 既有收口三步处理**（实现上线并确认预置游乐场为 100 后删除该自定义项、激活目标切回 `preset-playground`）——这是 261124 实现包的义务，**不并入本批** | 本批零触（arch §5.3.3 既有那条逐字保留） |

### 3.7 冻结验收断言反转 2 条 · 显式申报（非静默改判据）

**先例形态（逐字引用 `docs/contracts/interface-contract.md:252` 的 261115 批契约变更记录段。该先例原文含一个本仓现已停用的单字黑话〔见 AGENTS.md「输出标准」节〕，按「引用逐字精确」纪律保留原字不改写；本稿自撰散文一律写「验收断言」）**：

```text
冻结验收齿反转 1 条显式申报（`test_record_dialogue_guide.acceptance.py` 的 `self_push=True` + `end_session` 由 `assertFalse` 改 `assertTrue`，非静默改齿）
```

**本批申报：冻结验收断言反转 2 条显式申报（display 白名单基数 9→10，由 `assertEqual(..., 9)` 改 `assertEqual(..., 10)`，非静默改判据）**：

| # | 位置 | 现文逐字（起草期实读，见 §5 基线 C） | 反转后 |
|---|---|---|---|
| 1 | `server/acceptance/test_points_e2e_spike.acceptance.py:798-799` | `self.assertEqual(len(set(views)), 9,` / `f"K0PTS-A3 RED: 白名单基数 {len(set(views))} != 9。")` | 两处 9 → **10** |
| 2 | `server/tests/test_points_spike_units.py:526` | `self.assertEqual(len(ds.VALID_VIEWS), 9)` | 9 → **10**（测试方法名 `test_whitelist_is_additive_nine` 亦须同步改名，属 C 类文字刷新） |

**反转理由（答「为什么反转」）**：这两条断言钉的是 display 白名单的**基数**，本批 additive 扩容 9→10（新增 `points_confirm`），基数断言必然随之改；不改则 W1 的实现无法通过既有冻结验收，或更糟——实现批为了让它变绿而**不新增 view**（把确认帧塞进 `control`，正是 ADR-022 备选② 已放弃的路线）。

**同处必须保持绿的 additive 守卫（不得动，逐条实读核实现文见 §5 基线 C）**：① `test_points_e2e_spike.acceptance.py:789-793`（既有 7 个 view 逐个 `assertIn`，additive「只增不减」纪律）；② 同文件 `:794-797`（`points_home` / `points_ledger` 逐个 `assertIn`）；③ `test_points_spike_units.py:527`（`{"points_home","points_ledger"} <= set(ds.VALID_VIEWS)` 子集断言）；④ `test_story_cover_nav.acceptance.py:381-384`（`assertNotIn("story_cover", ds.VALID_VIEWS)` 负锚——ADR-018 明确否决新增 `story_cover` view；本批新增的是 `points_confirm`，该负锚**继续为真、必须保持绿**）。**一处对设计稿的措辞订正**：设计稿 §7.1 称第 ④ 项为「`story_cover` 子集断言」，实读为 `assertNotIn` **负锚**（断言 `story_cover` **不在**白名单内），不是子集断言；处置结论不变（保持绿），但描述须准确，否则实现批可能误以为它需要随基数改动。

**授权载体（三处并存不冲突，逐处答一个问题）**：① **本 PROPOSAL 的契约变更记录段（T10 的 K5）**答「**为什么反转**」——先例形态即上方 261115 批那段；② **workstream PROPOSAL §3.1 裁定表**（`delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`，human 触点② 盖 FROZEN）答「**授权哪个包改**」；③ **W1 `plan.md`** 显式列名答「**本包怎么改**」。`mutation-check.mjs` / `acceptance-coverage-check.mjs` 读包内字段、**无中央登记表**，故反转处置只需在各包 `mutationEvidence` / `acceptance` 字段如实填，**不产生 governance 面改动**（本批 G1/G2/G3 零触的结论不因这 2 条反转而改变）。

### 3.8 交 `/triage-change` ③ 拆包 + dev-loop 的实现面清单（不计入本批 manifest）

**拆包意图提示（拆包权威归 portfolio-planner 四件套 + 门 1，本节不代裁）**：设计稿 §6.2 已给 W1（云端）/ W2（固件）两包切法，本稿复核其**文件所有权零交集**成立（W1 = `server/**`，W2 = `firmware/**`，唯一共享面 = frozen 契约文本，两包都只读消费），并复核**垂直切片维**：两包各自都可独立**验证**（W1 用假设备 WS 夹具，先例 = `test_points_e2e_spike.acceptance.py:755` 的 `_engine_to_device`；W2 用 host 注入帧 + 真机看屏），但各自都**不是独立可交付的用户价值**（确认环是跨端往返，任一端单独 live 时功能不可用）——代价必须在 workstream §5 收口标准里显式承接（收口轮 = 两端都 live 后的一次真机轮，owner = W2）。

1. **W1 · 云端扣分链路**：`server/gateway/points.py`（新增 `deduct_points`：单笔 ≤ 余额 / 事由必填 / `command_id` 幂等 / 短窗去重同族 / **结构化拒绝回执**；删 `redeem_points` + `_cmd_redeem` + CLI 注册项与 usage 两行；front 对 redeem 保留一个版本显式拒绝 + 语音）、`server/gateway/front/front_app.py`（`_consume_points_intent` 改确认环；新上行 `kidpal_points_confirm` 拦截消费；**缺陷1 收口** = 复用 `:1081-1100` 的 `build_speech_injection` + `_send_engine_leg_frames`）、`server/gateway/display_schema.py`（`VALID_VIEWS` 加 `points_confirm` + shape floor + 仅 front 自推；动作枚举换代；docstring 与注释刷新）、`server/acceptance/**` 与 `server/tests/**`（2 条基数断言反转 + redeem census A/B/C 三类处置 + 净增断言，见 §5 第 13–16 项）。**第一个切片必须是缺陷2 的部署面对账**：`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68` 已逐字写「不宣称已记账 / 已兑换成功」而 live 违背 → 只有两种可能（(a) live 与仓内镜像漂移 = 部署面缺陷，修部署、改 prompt 无用；(b) 镜像一致但模型遵循度不足 = 需强化措辞）；**不对账就改 prompt 可能白改**。产出 = md5 对比结论 + live 文件实读摘录。
2. **W2 · 固件确认覆盖层 + 上行回执（兼本 workstream 收口轮 owner）**：`firmware/main/display/points_page.c` / `.h`（新 view 解析与 shape 校验，**`:672-677` 的「revision / balance / target 必带」校验保持不动**；覆盖层子态复用 `points-delete-confirm` 同族布局与坐标 + 键帽三槽文案 + 页点消失 + BOOT 不翻页 + 10 秒静默取消；**进度线全族与负余额钳位画法保留**）、`view_router.c`（加一条 `strcmp` 分支 + `:97-100` 负锚注释刷新）、`keybar.c`、`kidpal_render_node.cc`、`mcp_server.cc`（工具说明文本）、上行发送缝（`application.cc` / `protocols/protocol.cc`）、`firmware/main/test/**` + `firmware/main/test/host_app/main/CMakeLists.txt`（**只追加、不摘除**既有登记）。**R2 回归 canary**：语音轮结束回落原页（不得回退 commit `32534a67`）；**既有 `points_home` 解析与进度线几何断言全部保持绿**（零回归守卫，窄读的关键收益）。
3. **部署 prompt / skill 三面（ADR-001 三面相等，与代码同批落）**：`kidpal-points-write/SKILL.md:36`（redeem 行 → deduct）、`:105-106`（两条兑换报错话术 → 扣分话术）、`:132-139`（§6 兑换纪律整节 → 扣分纪律）、`:153`「不提供惩罚性扣分入口（`add` 只加分；减分只发生在兑换与删除重算）」→ **反转**、`:160` 预置清单段**保留**；`workspace-kidpal/AGENTS.md:66`（redeem 薄意图示例 → deduct）、`:68`（不预宣句**强化**）；`kidpal-points-answer/SKILL.md` 目标问答口径**保留**（目标仍在），其 `:22/:26/:30` 的 40 分字面属 **261124 批的刷新待办**、由 261124 实现包处理，本批不重复改。**prompt 面的 `deduct` 子命令字面必须与 `points.py` CLI 同批相等**（ADR-001）。
4. **净增验收断言（acceptance-author 裁量，本批给方向）**：① 确认环往返（front pending → `points_confirm` 帧形状与来源门禁 → 上行 `kidpal_points_confirm` → 落账 + `points_home` 不带 restore + 播报）；② **拒绝与超时沿必须有语音注入**（缺事由 / 超余额 / 畸形意图 / 10 秒超时 = **四条独立断言**，每条同时断言「零 `points_home` 帧」）；③ 门禁（`points_confirm` relay 恒拒 / self_push 放行；`deduct_points` relay 与 self_push **双路径恒拒**且 ∈ `GATEWAY_DECISION_CONTROL_ACTIONS`、∉ `FORWARDABLE_CONTROL_ACTIONS`）；④ 防伪造（`command_id` 不在 pending 集合内 / 跨连接伪造 / 超时后迟到 → 一律拒绝且不落账）；⑤ 固件（`points_confirm` 解析 + 覆盖层三手势 + 10 秒静默取消 + 上行帧形状 + R2 回归 canary）。
5. **明确不动（防过度扩张）**：`server/acceptance/test_reward_goal_config.acceptance.py` / `server/tests/test_points_goal_units.py` / `firmware/main/test/reward_goal_config.acceptance.c` **三件不退役**；`test_points_e2e_spike.acceptance.py:842-843`（target 缺四键必拒）**不反转**（现文实读见 §5 基线 C，`points_home` 形状零改动故它继续为真）；同文件 `:762-764`（拒绝沿零 `points_home` 帧）**保持绿**——缺陷1 的修复只注入语音、不推帧，此断言继续为真；`firmware/main/test/points_device_ui.acceptance.c` 的 target/progress 断言**不改**；`HOST_ACCEPTANCE_SRCS` 的既有登记**不摘除**，只按需追加 W2 新验收件。
6. **launch 硬前置**：三面 anchors（req / arch / contract）齐 + **W1 另需 261124 实现包已合并**（merge order 约束：两批同改 `server/gateway/points.py` 与同三份 deploy prompt 文件，且 261124 会把 `AGENTS.md:66` 的 redeem 示例与 `SKILL.md:160` 预置清单刷成 100 分、而本批随后删除 redeem 动作，顺序颠倒会让 261124 去刷一个即将被删的动作）。W1 的 1g 前置技术评估（changeManifest）必须基于 **261124 落地后的 `points.py` 形状**（种子 + 覆盖合并单源）。

---

## 4. human 取舍点（OQ）——**两条均已于 R1 由 architect-reviewer 裁定，本节由「待裁」改为「已裁 + 处置落点」**

> v1.0 交审时本节列两个 OQ 待裁；architect-reviewer R1（§7，verdict `BLOCK(F1)`）已逐条裁定，**两条均无需升 human**（OQ-1 属四查之查 4「牵连面完整 / 镜像句边界」的评审职权范围，OQ-2 属查 2「纪律合规」的格式职权范围）。下方保留 v1.0 的选项与推荐位（append-only 精神，便于六个月后看清「当时有哪些路可走」），并在每条前加**裁定行**。

**OQ-1 · arch §5.2 场景⑥E（`:242`）与 §5.4 尾段（`:308`）各一处「兑换门槛」措辞残留怎么处置？**（起草期新发现，设计稿 §2 不动清单第 19 项与 §5.1 改动清单均未覆盖；census 与理由见 §3.4）

- **裁定（architect-reviewer R1，2026-11-28）= (a) 随本批做最小半句修订，本项即 R1 的唯一必改 F1**。**裁定理由以 reviewer 的查 4 论证为准（与作者 v1.0 的推荐理由不同，逐字承接）**：本批退役「兑换门槛」这一机制本身，而 `:242` 与 `:308` 是**现行有效的机制描述**（非 append-only 历史账），门禁退役后这两句描述的行为在系统中不再存在——即**本批自身改动直接证伪了它们**，属本批牵连面；设计稿 §2 不动清单第 19 项「§5.2 场景⑥E 整段保留不动」的**立法意图是防宽读式过度扩张**（整段删除 ⑥E、撤销 261125 目标配置能力），**不是把「被本批证伪的半句」一并冻结**；最小半句修订删的只是失真的「兑换门槛」子句、保全 261125 全部行为句，不侵犯该意图；且本批是 v1.73（同日改 S-F6.5 AC5 删「与兑换门槛」联动）之后**第一个架构面批**，正是镜像对账的自然时点。
- **处置落点**：已增补进 **T6**（`### T6` 标题、问题③、证据两块原文、根因③、改法③ 与两个「替换后」块）。逐字处方 = reviewer 给定文本，两处锚串经 architect 起草期、architect-reviewer R1、主线程**三方各自 `grep -cF` 实测命中均 = 1**：
  - `docs/architecture.md:242` oldStr `激活项改值后设备端进度线刻度与兑换门槛随新分值更新` → newStr `激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）`
  - `docs/architecture.md:308` oldStr `静默退回会把家长配的值悄悄改掉，并连带改掉兑换门槛` → newStr `静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**`
- **连带处置（本稿作者按 F1 的必然牵连自行补齐，已在退出报告点名）**：① T9 的 §12 changeId 行「改动面」列补入该两处对账（§12 是定稿记账，改动面列必须与实际 diff 一致，否则记账失真）；② T11 的 ADR-020 amend 注记末句由「其是否随本批做最小半句修订归 §4 OQ-1 裁定」改为「**已随本批做最小半句修订**」，并把该注记的读法规则收窄为只对 ADR-020 自身三处历史措辞生效；③ ADR-021 关联段补「⑥E 与 §5.4 尾段的『兑换门槛』残留对账（本条是该两处半句修订的决策依据）」；④ §0.5 非目标、§3.1 面级分类与不动清单对照、§3.4 残留表三处同步为「已裁 (a)」。
- **manifest 与 packet-id 的 T 范围不变**：仍是三份文件、T1–T11，`--preflight` 的 `anchorCount` 仍为 **3**；变的是 §2 的围栏块配对数（45 → **47**）与三对 sha256 / numstat（实跑真值见基线 O）。
- v1.0 原选项留档：(a) 随本批做最小半句修订【推荐位，已采纳】/ (b) 不动，由 ADR-020 amend 注记 + §12 行承载读法 / (c) 另立一批纯文字对账（`design-doc-polish` 类）。v1.0 的推荐理由（「planner 与 builder 会当权威读；ADR 注记与 §12 行不是他们的常规查阅入口」）与 reviewer 的查 4 论证**结论一致、进路不同**——reviewer 的进路更硬（「被本批证伪」是客观属性，不依赖「谁会去读哪里」的行为假设），故以 reviewer 的为准。

**OQ-2 · 契约新增 §1.3⑨ `points_confirm` 的示例载荷用单行 inline 形态还是多行 json 围栏形态？**

- **裁定（architect-reviewer R1，2026-11-28）= (a) 单行 inline，可接受；本稿已按此写、§2 处方零改动**。**reviewer 独立核了机械约束并给出精确锚**：`landing-fidelity-check.mjs` 的 `extractFencedBlocks`（reviewer 亲核 `:550-568`）闭行判据 = 「行首可选空白 + 三反引号 + 其后只允许空白」，**不识别嵌套**；故 §2 T10 的落地块若含多行 json 围栏，其独立成行的闭合三反引号会被当外层闭行、**腰斩该块**。结论：「§1.3⑨ 用多行 json 围栏」与「§2 承重块经机械门逐字对账」**不可兼得**；(a) 以 §四 私有消息条与 §1.4 动作行的既有单行 inline 形态为据，**非破例**。
- **处置落点**：§10.5 的「一处形态声明」保留为承重记录（其两条理由现均有 reviewer 独立复核背书）；§6 留根的对应条目由「待裁」改为「已裁 (a)、替代路径作废但保留为知识」。
- v1.0 原选项留档：(a) 单行 inline code span【推荐位，已采纳】/ (b) 多行 json 围栏以与 §1.3①–⑧ 视觉齐整，代价 = 该块逐字文本移出 §2 机械对账面、改由主线程在 `landing-edits.json` 承载。**因裁 (a)，(b) 的处置路径本批不启用。**

---

## 5. 验证集（landing 前机械前置 + landing 后核验）

> **撰写三规则遵守声明**：① 本节所有预期值 = 起草期（2026-11-28）**实跑输出回填**，基线 A–O 全部现跑，无一处推算；第 6/7/8/9/10 项的落地后计数由**装配副本实跑**取得（基线 O），不是从处方心算，也不采信 architect-reviewer R1 的预估值（R1 预估与实跑的对照见基线 O，其中「三对 sha256 全变」一项经实跑证伪：contract 逐字未变）；**v1.1 因 R1 F1 改动 §2 落地字节，已按自身纪律整体重跑，v1.0 的 45 对结果全部作废**；② 白名单与计数**从处方新文正推**——处方文本自带的字面（新记录段里回引的被反转旧句、被退役动作名）已计入命中集合并逐条点名（见第 6/7 项白名单说明）；③ 每条负向断言均配正向断言（第 5/6/7/8/9 项成对出现）。**时点标注**：每项标 pre-commit / post-commit，双时点项逐子句注明归属。**复跑分档**：改稿轮只复跑被改 T 的验证项并在修订记录列明范围；**全量复跑义务保留在 FROZEN 标注前与落地后核验前两个时点，不得窄化**。

### 起草期实跑基线（2026-11-28）

**基线 A · view 白名单 9→10 活文档 census**（对应 §3.2）。命令：

```bash
grep -rn "9 view\|9 个 view\|九选一\|VALID_VIEWS\|白名单 7→9\|白名单仍\|9 选 1" \
     docs/ server/ firmware/ .claude/ | grep -v "/archive/" | grep -v "^docs/notes/showme"
```

关键输出 verbatim（去掉 `__pycache__` 与 `host_app/build` 的二进制命中后共 41 行；下表为其中的活文档与代码面命中，逐行原样）：

```text
docs/architecture.md:182:| view 路由 | `display/view_router.c` | 9 view 白名单路由（text/home/control/char/schedule/story_list/story_text/points_home/points_ledger），UNKNOWN 拒绝；
docs/architecture.md:187:| MCP 工具面 | `mcp_server.cc` | `kidpal/display` 工具说明与路由扩至 9 view；
docs/architecture.md:200:| display 校验 | `gateway/display_schema.py` | 9 view 白名单 + 积分 shape floor + 来源门禁。
docs/architecture.md:350:**积分静态语义**：workspace-kidpal/AGENTS.md 的 view 白名单由七选一改九选一，
docs/architecture.md:466:- **display 统一响应块（E1）**：`{view, data, speech_hint?}`，9 view 白名单（本批 + points_home/points_ledger，
docs/architecture.md:569:| 261103-star-points-story-cover | 2026-11-04 | … 枚举驱动语境与 9 view … §7 display 指针 9 view …
docs/contracts/interface-contract.md:258:…view ∈ 白名单 char/…/points_ledger、data shape/大小上限（白名单 7→9，2026-11-04 …）…白名单仍 9 个 view、零扩。
docs/contracts/interface-contract.md:366:（契约变更记录：2026-11-04 … §1.5 白名单 7→9 与积分来源门禁 …）
docs/contracts/interface-contract.md:368:（契约变更记录：2026-11-16 … display 白名单仍 9 个 …）
docs/debt/contract/_archive/2026/CDQ-261103-star-points-story-cover.md:21:… ③ §1.5 白名单 7→9 + 积分来源门禁 …
server/acceptance/test_points_e2e_spike.acceptance.py:798:        self.assertEqual(len(set(views)), 9,
server/tests/test_points_spike_units.py:526:        self.assertEqual(len(ds.VALID_VIEWS), 9)
server/tests/test_points_spike_units.py:527:        self.assertTrue({"points_home", "points_ledger"} <= set(ds.VALID_VIEWS))
server/gateway/display_schema.py:7:        VALID_VIEWS == {char, schedule, story_list, story_text, text, home, control,
server/gateway/display_schema.py:33:VALID_VIEWS = {
server/gateway/front/front_app.py:1891:        sorted(gw_display.VALID_VIEWS), gw_fallback.SOOTHING_TIMEOUT_MS, gw_mcp.TOOL_DISPLAY]}
firmware/main/display/view_router.h:37:     * 既有 0..6 零偏移——契约 §1.3⑦⑧ 白名单 7→9 的设备消费半；seam 权威 =
firmware/main/test/acceptance/red-baseline/red-baseline-summary.char-stroke.md:87:… VALID_VIEWS 七 view 白名单零漂移 …
firmware/main/test/acceptance/red-baseline/story-p3-red-baseline-summary.md:148:… `VALID_VIEWS` 七 view + `MAX_DATA_BYTES=65536` …
firmware/main/test/points_spike.acceptance.c:677:                  "移；契约 §1.3 白名单 7→9 的设备消费半；契约见本文件头注 [G1]）",
```

**核实结论**：设计稿 §4.4 的「**7 处必改**」经实跑逐条核对**完全准确**（arch `:182`/`:187`/`:200`/`:350`/`:466` + contract `:258`/`:267`）；「**3 处不改**」**偏少**——实跑为 **6 处**，设计稿漏列 `docs/contracts/interface-contract.md:366`、`docs/debt/contract/_archive/2026/CDQ-261103-star-points-story-cover.md:21`、`firmware/main/display/view_router.h:37`（三处均为 append-only 历史账或已归档制品，处置同为不改）。逐条清单见 §3.2。

**命令面覆盖度旁注（R1 advisory A1 处置）**：上述单条 grep 的模式集只 surface「必改 7 处」中的 **6 处**——`docs/contracts/interface-contract.md:267`（§1.6 的「view 取 char/schedule/story_list/story_text/text/home/control/points_home/points_ledger 之一」）**不含任何基数 token**（它只列枚举、不写「9 view」），故不被该命令命中，是起草期**人工补入**的，依据 = §1.6 的 view 枚举必须与 §1.5 第 3 条白名单同集（同一事实的第二处承载，改一处不改另一处即产生 prompt 面与网关面的白名单漂移）。因此「7 处必改」是**命令 surface 6 处 + 人工补入 1 处**的合计数，不是单命令输出——报称与实跑口径在此显式对齐。该行已由 T10 的 K14 锚定，起草期 `grep -cF` 实测命中 = 1，实质 census 完整无漏。

**基线 B · `redeem_points` census**（对应 §3.3）。命令：

```bash
grep -rn "redeem_points\|_cmd_redeem\|redeem " --include=*.py --include=*.c --include=*.cc \
  --include=*.h --include=*.md --include=*.mjs --include=*.json --include=*.txt . \
  | grep -v "^./ESP32-S3-RLCD-4.2-Demo/" | grep -v "^./build/" | grep -v "__pycache__" \
  | grep -v "/host_app/build/" | grep -v "/archive/" | grep -v "^./delivery/archive/"
```

全量命中 = **237 行**（含 `delivery/**` 证据面与 `docs/debt/**`）。剔除 `delivery/**`（append-only 批证据，不改写）与 `docs/debt/**`（账本与归档）后的**活文件** census：

```text
总行数 = 131    活文件数 = 21
./server/gateway/points.py                                     24 : 7 10 26 32 600 610 627 640 664 676 756 787 800 812 832 1143 1191 1192 1276 1277 1283 1284 1288 1458
./server/acceptance/test_points_ledger_core.acceptance.py      21 : 62 79 135 167 724 826 831 841 850 860 861 886 941 942 1043 1044 1056 1274 1291 1307 1308
./server/acceptance/test_points_e2e_spike.acceptance.py        20 : 16 53 81 98 122 124 145 151 171 309 689 693 709 719 724 729 844 848 903 1260
./server/tests/test_points_spike_units.py                       9 : 202 215 222 228 237 250 254 530 532
./docs/contracts/interface-contract.md                          7 : 231 246 248 258 262 267 366
./server/gateway/display_schema.py                              6 : 17 53 57 62 148 169
./firmware/main/test/points_spike.acceptance.c                  6 : 13 41 166 646 693 694
./server/gateway/front/front_app.py                             5 : 91 795 1031 1033 1068
./server/acceptance/test_qq_points_channel.acceptance.py        5 : 15 56 78 149 782
./server/acceptance/test_points_device_ui.acceptance.py         5 : 91 427 835 844 845
./docs/architecture.md                                          5 : 200 238 350 466 567
./server/acceptance/test_session_end_intent.acceptance.py       4 : 12 90 336 368
./docs/requirements.md                                          3 : 8 937 949
./server/tests/test_points_ledger_units.py                      2 : 262 325
./server/acceptance/test_reward_goal_config.acceptance.py       2 : 64 466
./server/acceptance/test_record_dialogue_guide.acceptance.py    2 : 100 298
./server/tests/test_points_cli_units.py                         1 : 143
./server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md  1 : 36
./server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md      1 : 66
./firmware/main/display/view_router.c                           1 : 97
./docs/decisions/ADR.md                                         1 : 176
```

**核实结论**：设计稿 §7.2 的「125 处 / 19 活文件」与本稿「131 行 / 21 文件」**可完全调和**，差额逐项 = `docs/requirements.md` 3 行 + `docs/decisions/ADR.md` 1 行（设计稿的活文件口径未含这两份 canonical）+ `server/gateway/points.py` 2 行（设计稿自陈「含 `_cmd_redeem` 等派生形态实际略高」，实测 `points.py` 为 24 行、设计稿记 22）：131 − 3 − 1 − 2 = **125**，21 − 2 = **19**。设计稿逐文件分布中其余 12 个文件的行数与本稿实测**逐个精确相符**（ledger_core 21 / e2e_spike 20 / spike_units 9 / contract 7 / display_schema 6 / points_spike.acceptance.c 6 / front_app 5 / qq_channel 5 / device_ui 5 / architecture 5 / session_end_intent 4）。**按本稿口径报 131/21**（以实跑为准）。三类抽样归类见 §3.3；**逐行全量 A/B/C 分类归 W1 的 1g 前置技术评估**，不在本棒。

**基线 C · 两条硬基数断言与三条 additive 守卫的现文逐字**（对应 §3.7）。命令 = `sed -n` 定点读，输出 verbatim：

```text
server/acceptance/test_points_e2e_spike.acceptance.py
  :785        # ---- 白名单 7→9（additive；既有 7 零偏移） ------------------------------
  :786        views = getattr(ds, "VALID_VIEWS", None)
  :789        for v in ("char", "schedule", "story_list", "story_text", "text", "home",
  :790                  "control"):
  :791            self.assertIn(v, views,
  :792                              f"K0PTS-A3 RED: 既有 view {v!r} 从白名单消失 —— additive "
  :793                              "纪律被破（7→9 只增不减）。")
  :794        for v in ("points_home", "points_ledger"):
  :795            self.assertIn(v, views,
  :796                              f"K0PTS-A3 RED: 白名单未增 {v!r} —— 白名单 7→9 未落（契约 "
  :797                              "§1.5，2026-11-04 LANDED）。")
  :798        self.assertEqual(len(set(views)), 9,
  :799                         f"K0PTS-A3 RED: 白名单基数 {len(set(views))} != 9。")
  :762        self.assertEqual(_points_home_frames(dev.sent_text), [],
  :763                     "K0PTS-A2 RED: 拒绝路径仍推 points_home —— 设备会"
  :764                     "看到一次没有发生的记账（成功回执伪造面）。")
  :839        bad_target = {"view": "points_home",
  :840                  "data": {"revision": 1, "balance": 5, "target": {"name": "x"},
  :841                  "recent": []}}
  :842        self.assertFalse(ds.validate_display(bad_target, self_push=True)[0],
  :843                     "K0PTS-A3 RED: target 缺四键未拒（契约 §1.3⑦ target 恒四键）。")
  :844        # ---- 决定类登记：add_points/redeem_points 双路径恒拒 --------------------
  :848        for a in ("add_points", "redeem_points"):
  :849            self.assertIn(a, actions,

server/tests/test_points_spike_units.py
  :525    def test_whitelist_is_additive_nine(self):
  :526        self.assertEqual(len(ds.VALID_VIEWS), 9)
  :527        self.assertTrue({"points_home", "points_ledger"} <= set(ds.VALID_VIEWS))

server/acceptance/test_story_cover_nav.acceptance.py
  :380        # tooth 4: 白名单零扩（不新增 story_cover view / 不造 cover_total 帧）。
  :381        self.assertNotIn(
  :382            "story_cover", ds.VALID_VIEWS,
  :383            "C6 RED: display 白名单出现 story_cover view —— ADR-018 明确否决新增 "
  :384            "story_cover view（story_list.total 唯一计数源）。")
```

**反转对象 = `:798`+`:799`（两处 9）与 `:526`（一处 9）**；`:525` 的方法名 `test_whitelist_is_additive_nine` 属 C 类文字刷新（同步改名，非判据）。**必须保持绿 = `:789-797`（两组逐个 `assertIn`）、`:527`（子集断言）、`:381-384`（`assertNotIn` 负锚）、`:762-764`（拒绝沿零 `points_home` 帧）、`:842-843`（target 缺四键必拒，`points_home` 形状零改动故继续为真）**。`:844`/`:848-849` 属 A 类（决定类成员换代为 `add_points`/`deduct_points`）。**对设计稿的措辞订正**：设计稿 §7.1 称 `test_story_cover_nav.acceptance.py:382` 为「`story_cover` 子集断言」，实读为 `assertNotIn` **负锚**（断言 `story_cover` 不在白名单内）；处置结论不变（保持绿、不受 9→10 影响），但描述须准确。

**基线 D · `firmware/main/display/points_page.c:672-677` 现文逐字**（证明窄读下无需过渡容忍代码）。命令 `sed -n '665,685p'`，输出 verbatim：

```c
    if (!seen_rev || !seen_bal || !seen_target) {
        return -1; /* revision / balance / target 必带 */
    }
    if (!target_name_seen || !target_points_seen) {
        return -1; /* target 缺 name 或 points = 载荷违反契约 */
    }
    return 0;
```

（行号对应：`:672` = `if (!seen_rev || !seen_bal || !seen_target) {`，`:673` = 注释「revision / balance / target 必带」，`:675-677` = target 的 name / points 两键校验与 `return 0`。）**结论**：本批 `points_home` 帧形状**零改动**（`target` 四键与示例载荷全部保留），故该校验**原样保留即继续为真**，W2 固件包**不需要任何过渡容忍代码**——这是窄读相对宽读的关键收益，也是 spine `openQ.q9`「兼容窗口在窄读下已无实质内容」的机械依据。

**基线 E · 契约 §1.3⑦ `points_home` 现行字段清单与 `progress` 零命中**（钉死宽读轮的事实误报）。命令与输出 verbatim：

```text
$ sed -n '165,196p' docs/contracts/interface-contract.md | grep -oE '"[a-z_]+":' | sort -u
"asset":        "balance":       "balance_after":  "balance_before":
"data":         "delta":         "id":             "name":
"occurred_at":  "points":        "reason":         "recent":
"restore":      "revision":      "target":         "view":
（共 16 个 JSON 键）

$ grep -c "progress" docs/contracts/interface-contract.md
0
```

**结论**：§1.3⑦ `points_home` 的现行字段清单 = `view` / `data` / `revision` / `balance` / `target`{`id`,`name`,`points`,`asset`} / `recent`[{`id`,`delta`,`reason`,`occurred_at`,`balance_before`,`balance_after`}] / `restore`，**共 16 键、无任何 `progress_*`**；`progress` 在整个契约文件命中 **0**。进度线相关的 `progress` 符号只活在固件实现面（`firmware/main/display/points_page.c:941` 的 `kidpal_points_progress`、`points_page.h:131` 的 `kidpal_points_progress_t`），是设备按帧内 `balance` 与 `target.points` 自行换算的**几何派生量**，从来不是 wire 字段。**故上一轮宽读探测「§1.3⑦ 含 `progress_*` 字段」的报称为事实错误，本基线以实读证据钉死，防再次误报。**

**基线 F · `git show --stat ec195ec5` verbatim**（`ec195ec5` / v1.72 不回退的关键事实依据，对应 §3.6）：

```text
commit ec195ec500cc41141ff0b64681d62309ba06104b
Author: DavidFan <710168693@qq.com>
Date:   Thu Nov 26 21:41:26 2026 +0800

    feat(261125): 预置奖励分值可配置架构落地 + 需求 v1.72 游乐场默认 100

 delivery/intake/261124-preset-points-config.md     |  51 ++
 delivery/intake/INDEX.md                           |   5 +-
 .../PROPOSAL.md                                    | 723 +++++++++++++++++++++
 .../architect-landing-summary.md                   |  42 ++
 .../events.jsonl                                   |  13 +
 .../landing-edits.json                             | 100 +++
 delivery/review/INDEX.md                           |   1 +
 docs/architecture.md                               |  14 +-
 docs/contracts/interface-contract.md               |  16 +-
 docs/debt/requirement/INDEX.md                     |   5 +-
 .../REQ-261126-custom-target-points-edit.md        |  25 +
 docs/debt/tech/INDEX.md                            |   5 +-
 ...-261126-preset-override-seed-equal-semantics.md |  27 +
 docs/decisions/ADR.md                              |   8 +
 docs/requirements.md                               |  35 +-
 15 files changed, 1035 insertions(+), 35 deletions(-)
```

**核实结论**：15 个文件**全部落在 `delivery/`（6 件）与 `docs/`（9 件）两棵树下**，`server/**` 与 `firmware/**` 命中 **0**——设计稿 §5.2 的关键事实**经实跑核实为真**。故窄读下不存在任何 live 代码回滚问题（`server/gateway/points.py` 的 `PRESET_TARGETS` 至今仍是硬编 40，预置分值可配的**实现**属 261124 实现包、尚未开工），且因奖励库与目标配置保留，文档也无需回退。

**基线 G · ADR 编号 census**。命令与输出 verbatim：

```text
$ grep -c "^## ADR-" docs/decisions/ADR.md
20
$ grep -n "^## ADR-" docs/decisions/ADR.md | tail -3
161:## ADR-019 · 语音会话生命周期与 WS 通道生命周期解耦…
170:## ADR-020 · 预置奖励目标分值 = 代码内出厂种子 + state 内稀疏覆盖…
$ grep -c "ADR-021" docs/decisions/ADR.md docs/architecture.md docs/contracts/interface-contract.md docs/requirements.md
docs/decisions/ADR.md:0   docs/architecture.md:0   docs/contracts/interface-contract.md:0   docs/requirements.md:0
$ grep -c "ADR-022" …（同上四文件）
docs/decisions/ADR.md:0   docs/architecture.md:0   docs/contracts/interface-contract.md:0   docs/requirements.md:0
```

**结论**：现行末条 = ADR-020（`:170`），共 20 条；`ADR-021` 与 `ADR-022` 在四份 canonical 文件**零命中**，故本批新号 = **ADR-021 / ADR-022**，无跳号、无抢号；落地前 `ADR-023` 必须零命中。

**基线 H · 三份目标文件行尾形态（两个独立信号源一致）**：

```text
$ git ls-files --eol docs/architecture.md docs/contracts/interface-contract.md docs/decisions/ADR.md
i/lf    w/crlf  attr/     docs/architecture.md
i/lf    w/crlf  attr/     docs/contracts/interface-contract.md
i/lf    w/crlf  attr/     docs/decisions/ADR.md

$ tr -dc '\r' < <file> | wc -c   vs   wc -l < <file>
docs/architecture.md                  CR=578   wc-l=578
docs/contracts/interface-contract.md  CR=380   wc-l=380
docs/decisions/ADR.md                 CR=176   wc-l=176
```

两信号源一致（CR 计数 == 行数）= 三件**全行 CRLF、无裸 LF**。**装配含义**：编辑清单里的多行 oldStr / newStr 必须按 CRLF 书写；插入型 newStr 的换行同样用 CRLF，避免工作树出现混合行尾。本 PROPOSAL 由 Write 落盘为 LF，`--cite-check` 双侧归一（脚本 `norm` 已实现 CRLF→LF），故 cite 对账不受影响（基线 O 的装配沙盘已按 CRLF 归一后实跑，装配副本三件 CR 计数 == 行数，见下）。

**基线 I · 新 token 的零命中基线**（命令 = `grep -rn <token>` 对 `docs/architecture.md` `docs/contracts/interface-contract.md` `docs/decisions/ADR.md` `docs/requirements.md` `docs/glossary.md`）：

```text
points_confirm          → 五文件全部 0 命中
kidpal_points_confirm   → 五文件全部 0 命中
deduct_points           → 1 命中：docs/requirements.md:937（§8 规则级砍除行）
points-deduct-confirm   → 2 命中：docs/requirements.md:681（WF-F6-03 线框标题）、:949（§9 v1.73 行）
```

**结论**：本批三份 manifest 目标文件对四个新 token **全部零命中**，故落地后的计数是纯「0 → N」正向断言，无既有残留干扰；requirements 的 3 处命中属需求面已落地的权威文本（本批不回改）。

**基线 J · 契约变更记录计数与节域边界**。命令与输出 verbatim：

```text
$ grep -cF "（契约变更记录" docs/contracts/interface-contract.md
14
$ grep -nF "（契约变更记录" docs/contracts/interface-contract.md | cut -d: -f1
89 90 111 112 113 131 163 231 250 252 362 364 366 368
$ grep -n "^## \|^### " docs/contracts/interface-contract.md   （节域边界）
44:### 1.3 各 view 类型定义      233:### 1.4 控制类指令…
254:### 1.5 网关的职责…          264:### 1.6 对 OpenClaw 的要求…
345:## 四、端云协议剖面…         377:## 待 OpenClaw 确认点
```

**结论**：全文 **14** 条 = §1.3〔`:44`–`:232`〕内 **8** 条（`:89`/`:90`/`:111`/`:112`/`:113`/`:131`/`:163`/`:231`）+ §1.4 末 **2** 条（`:250`/`:252`）+ §四〔`:345`–`:376`〕内 **4** 条（`:362`/`:364`/`:366`/`:368`）。本批新增 2 条 → §1.3 内第 **9** 条、§四 内第 **5** 条、全文第 **15 与 16** 条（装配副本实测 = 16，见基线 O）。**既有 14 条全部保留不删。**

**基线 K · requirements v1.73 frozen 状态与哈希**：

```text
$ sed -n '7p' docs/requirements.md
> 当前版本 **v1.73**；版本历史与逐次变更见文末 §9「变更记录」。
$ git log --oneline -1 -- docs/requirements.md
780f8973 feat(261128): 需求面 v1.73 frozen——目标与兑换门禁解绑 + 扣分确认环
$ git hash-object docs/requirements.md
2fd0e7047f200bd0fe35ef7a9e165f7f2ac7a873
$ git rev-parse HEAD:docs/requirements.md
2fd0e7047f200bd0fe35ef7a9e165f7f2ac7a873
$ sed -n '8p' docs/requirements.md | cut -c1-40
> 状态：frozen · v1.73 · 2026-11-28（v1.73 =
```

**结论**：v1.73 **已 frozen 且已提交**（工作树与 HEAD 同哈希 `2fd0e704…7a873`、零未提交漂移）。**任务派发时的时序约束（「requirements 现处 updating v1.73、尚未 frozen」）在起草期内已被主线程推进解除**，故本批 packet-bound 落地的前置「v1.73 已 frozen」**起草期即已满足**，落地不必再等。本 PROPOSAL 仍按 story / AC 身份引需求权威（不引行号），因为身份锚比行号锚耐久。

**基线 L · 「兑换门槛」措辞残留 census**（对应 §3.4 与 §4 OQ-1；**R1 advisory A2 处置：文件集由四件统一为 canonical 五件**，与 §3.4 表口径一致）。命令与输出 verbatim：

```text
$ grep -rn "兑换门槛\|兑换门\|兑换校验\|兑换资格" docs/architecture.md docs/decisions/ADR.md \
      docs/contracts/interface-contract.md docs/requirements.md docs/glossary.md
docs/architecture.md:242:…激活项改值后设备端进度线刻度与兑换门槛随新分值更新…（§5.2 场景⑥E）
docs/architecture.md:308:…静默退回会把家长配的值悄悄改掉，并连带改掉兑换门槛）…（§5.4 尾段）
docs/decisions/ADR.md:173:…带动设备端进度线刻度与兑换门槛…（ADR-020 决策③）
docs/decisions/ADR.md:174:…设备端刻度与兑换门槛自动跟随…（ADR-020 理由）
docs/decisions/ADR.md:175:…激活项改值后设备端刻度与兑换门槛会停在旧值…（ADR-020 备选④）
docs/contracts/interface-contract.md:192:…设备端进度线刻度与兑换门槛一律按本字段伸缩，云端兑换校验一律按 points.py 当前合并结果…
docs/requirements.md:8:> 状态：frozen · v1.73 …（v1.73 = 目标与兑换门禁解绑…）
docs/requirements.md:705:- AC3：…进度线是储蓄激励的可视化，不是兑换资格门…
docs/requirements.md:937:| **S-F6.3 AC3 兑换金额门禁（「只认激活目标分值」） + 契约 `redeem_points` 动作** | …
docs/requirements.md:949:| v1.73 | … ⑤ **S-F6.5 半句删除**（特别裁定）——AC5 与补充规则删「与兑换门槛」联动 …
docs/requirements.md:950:| v1.72 | … 激活目标改值后设备端进度线刻度与兑换门槛随新分值更新 …
docs/glossary.md:15:- **激活目标**：…**不再作为任何写入门禁**（v1.73，`261128-points-freeform-deduct`…）

$ for f in docs/architecture.md docs/decisions/ADR.md docs/contracts/interface-contract.md docs/requirements.md docs/glossary.md; do printf "%s %s\n" "$f" "$(grep -c '兑换门槛\|兑换门\|兑换校验\|兑换资格' $f)"; done
docs/architecture.md 2      docs/decisions/ADR.md 3      docs/contracts/interface-contract.md 1
docs/requirements.md 5      docs/glossary.md 1                                     → broad 合计 12 行

$ grep -rc "兑换门槛" …（同五文件，精确四字串）
docs/architecture.md:2   docs/decisions/ADR.md:3   docs/contracts/interface-contract.md:1
docs/requirements.md:3   docs/glossary.md:0                                          → 精确合计 9 行
（glossary `:15` 命的是「兑换门禁」不是「兑换门槛」，故精确串为 0——这正是 R1 advisory A2 指出的口径差）

$ grep -cF "设备端进度线刻度与兑换门槛随新分值更新" docs/architecture.md
1
$ grep -cF "并连带改掉兑换门槛" docs/architecture.md
1
```

**结论（12 行逐行归类，只有 arch 2 行是真残留）**：① **真残留 2 行 = arch `:242` 与 `:308`** —— 设计稿 §2 不动清单第 19 项封住 `:242`、`:308` 未被任何清单点名；起草期本稿未自行越界、升 §4 OQ-1 交裁；**architect-reviewer R1 已裁 (a) 随本批做最小半句修订，落点 = T6**（两处锚串经 architect、reviewer、主线程三方各自 `grep -cF` 实测命中均 = 1）。② contract `:192` 由 T10 的 K1 处置。③ ADR `:173`/`:174`/`:175` 由 T11 的 amend 注记统一承载读法（append-only，既有行零改写）。④ requirements 5 行**全部合法**：`:8` 状态行与 `:949` v1.73 行是「解绑」与「删联动」的**记账本身**、`:705` S-F6.1 AC3 是「不是兑换资格门」的**否定句**、`:937` §8 是**规则级砍除行**、`:950` v1.72 行是 **append-only 版本历史**（v1.73 §9 行⑤ 已明写「S-F6.5 半句删除」，故历史行不改）。⑤ glossary `:15` 已由主线程随 v1.73 处置为「不再作为任何写入门禁」。**落地后复跑判据**：arch 的 `兑换门槛` 命中应由 2 → **0**，唯一合法残留是 §12 本批 changeId 行（`:569`）里描述该两处对账的 2 次自指（处方文本自带字面，属 §5 三规则第 2 条的白名单成员，见第 6 项）。

**基线 M · 两份既有机械门的基线输出**：

```text
$ node .claude/scripts/spec-anchor-check.mjs
{ "specAnchorCheck": "forward", "design": "kidpal-ui-design-v9.html",
  "designIdCount": 78, "archSectionCount": 48, "storyCount": 20,
  "anchorLines": 44, "errors": [], "ok": true }

$ node .claude/scripts/contract-lint.mjs
{ "ok": true, "gate": "contract-lint",
  "warnings": ["contract-link-broken:相对链接目标不存在 ../../delivery/changes/arch/260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md"] }
```

`contract-lint` 的 1 条 warning 是历史批归档路径漂移（260923 批），非本批引入；落地后 warning 集合必须是本集合的**子集**（不新增）。

**基线 N · §1.4 网关决定类计数与固件路由无计数常量**：

```text
$ sed -n '239,247p' docs/contracts/interface-contract.md | grep -c "^| \`"
6                      ← §1.4 表共 6 个 action 行（end_session / stop_speaking / start_recording /
                          start_organizing / add_points / redeem_points）
$ grep -o "四个网关决定类动作分两型" docs/contracts/interface-contract.md | head -1
四个网关决定类动作分两型   ← 其中 4 个是网关决定类（截获执行类 add_points+redeem_points /
                          截获转发类 end_session+start_organizing）
$ grep -nE "COUNT|_N\b|NUM_|= *9\b" firmware/main/display/view_router.c firmware/main/display/view_router.h
（零命中）               ← 固件 view 路由无计数常量，9→10 只是加一条 strcmp 分支
$ grep -c "kidpal_points_progress" firmware/main/display/points_page.c
2                      ← 进度线几何是固件派生量（:941 定义），不是 wire 字段
```

**基线 O · 装配沙盘（packet-bound lane 义务件；§5 第 6/7/8/9/10 项预期值的实跑来源）——v1.1 按 F1 重跑，作废 v1.0 的 45 对结果**

装配器 = 起草期一次性沙盘脚本（读 §2 的 **47 对**「原文 / 替换后·追加」围栏块，按各 T 标签行写明的公式组装 oldStr/newStr，多行串一律按基线 H 转 CRLF，输出根在**仓外**临时目录）。**v1.1 实跑结果**：

```text
edits: 47   misses: 0        ← 47 条 oldStr 全部恰命中 1 次（0 次 = 上游漂移、>1 次 = 锚串太短，两者都中止）

docs/architecture.md                 before 47c6ed1d…ca48  after 321b959e…e7bc  lines 578 → 581  CR=581
docs/contracts/interface-contract.md before 395f822a…4793  after ce13e13a…1367  lines 380 → 397  CR=397
docs/decisions/ADR.md                before 1b63ed7a…4edd  after a2fb6b95…e133  lines 176 → 193  CR=193

numstat（git diff --no-index --numstat 原件 vs 装配副本，实跑）：
docs/architecture.md                     ins=25  del=22  net=+3
docs/contracts/interface-contract.md     ins=24  del=7   net=+17
docs/decisions/ADR.md                    ins=17  del=0   net=+17
```

**与 v1.0 的逐件对比（F1 的影响面机械可见）**：

| 件 | v1.0 after sha256 | v1.1 after sha256 | 变否 | 原因 |
|---|---|---|---|---|
| `docs/architecture.md` | `4027bdd8…1e4d` | **`321b959e…e7bc`** | **变** | F1 的 `:242`/`:308` 两处替换 + T9 §12 行改动面列补入该两处对账 |
| `docs/contracts/interface-contract.md` | `ce13e13a…1367` | `ce13e13a…1367` | **逐字未变** | **F1 未触契约面**——这是机械证据，不靠人读 diff 自证 |
| `docs/decisions/ADR.md` | `2ccb4578…b661` | **`a2fb6b95…e133`** | **变** | T11 的 ADR-020 amend 注记末句由「归 OQ-1 裁定」改为「已随本批修订」+ ADR-021 关联段补两处对账的决策依据指针 |

**与 architect-reviewer R1 预估的对照（以实跑为准，差异显式指出）**：① 架构 numstat 预估 `ins=25 / del=22` → 实跑 **`ins=25 / del=22`，一致**；② 架构 `ADR-021` 命中预估 3→4 → 实跑 **4**（落点 `:103`/`:207`/`:242`/`:569`），**一致**；③ 行数预估「净增行仍 +3、行数仍 578→581」→ 实跑 **一致**；④ **预估「三对 sha256 全变」→ 实跑只有两对变，contract 的 after sha256 逐字未变**（`ce13e13a…1367`）——因为 F1 只动 architecture（两处半句 + §12 记账行）与 ADR（amend 注记 + ADR-021 关联），契约面 18 处处方零字节变动。**此差异对本批有利**：contract 的 after sha 不变即「F1 未波及契约面」的机械证明，reviewer 的 R2 窄复核可直接以该 sha 同一性佐证「契约处方与 R1 已 GREEN 的版本逐字相同」。

**跨批一致性核对（不受 F1 影响，继续成立）**：本批三个 `before` sha256 与 261125 批 PROPOSAL §5 留痕 ⑧ 记录的三个 `after` sha256 **逐字相同**（architecture `47c6ed1d…ca48` / contract `395f822a…4793` / ADR `1b63ed7a…4edd`）——即 261125 批的落地字节就是本批的起点，中间无第三方漂移。**v1.1 复跑确认三件 `before` 均未变**（若任一变动即 fail-loud：说明有别的批先落地了，本批锚串须重新提取）。

**行数增量逐条对账（证明无夹带）**：
- architecture **+3** = §5.3.3 新条 1 行（T6）+ §6.5 第 4 条 1 行（T8）+ §12 新行 1 行（T9）。**F1 的两处是同行内替换，不增行**（`:242` 与 `:308` 各 1 删 1 增）。其余 22 处编辑亦全为同行内替换。
- contract **+17** = §1.3⑨ 新节 12 行（K4）+ §1.3 末新记录段 2 行（K5）+ §四 新消息条 1 行（K17a）+ §四 末新记录段 2 行（K17b）。其余 13 处编辑全为同行内替换。
- ADR **+17** = amend 注记 1 行 + 空行 1 + ADR-021（标题 + 空行 + 五小节 = 7 行）+ 空行 1 + ADR-022（标题 + 空行 + 五小节 = 7 行）= 17，**纯 append、删除列 = 0**。
- 三件 **CR 计数 == 行数**（581 / 397 / 193）= **零混合行尾**（多行串按 CRLF 写清单这条纪律生效的正向证据；改前三件同为纯 CRLF，见基线 H）。
- **numstat 的删/增口径自洽核算**：architecture `del=22` = 22 处**同行内替换**各记 1 删（行号清单见第 9 项），三处纯插入（§5.3.3 新条 / §6.5 第 4 条 / §12 新行）按 git 最小 diff 记 0 删 1 增，故 `ins = 22 + 3 = 25`；contract `del=7` = 7 处同行内替换（`:192`/`:196`/`:246`/`:248`/`:258`/`:262`/`:267`），四处纯插入共 17 行，故 `ins = 7 + 17 = 24`；ADR `del=0`、`ins=17`。三件逐条闭合，无未解释的增删。

**起草期装配沙盘发现并已修正的两处装配歧义（如实记；v1.0 起留痕，v1.1 复跑确认未复发）**：① K8（§1.4 表后段补句）与 K13（§1.5 第 7 条补两句）两处的「追加」块**自身已逐字含锚句**，若按「newStr = 锚 + 块」装配会造成锚句重复——首轮沙盘实测复现该重复（锚句 `grep -c` = 2），已把两处标签行改写为「newStr = **下方本块整段**，按整段置换处理，**不得再另拼一次锚**」，复跑后回到 1；同类风险已对**全部 47 对**机械扫描（判据 = result 块是否 `startsWith` 其 original 块），命中 7 对（`#4→7`、`#16→21`、`#27→30`、`#28→31`、`#46→48`、`#62→81`、`#67→86`），其中 5 对本就按整段置换书写、2 对即上述已修正者。② 契约 K5 记录段原写「`progress` 在本文件全文命中 0」，该字面自身会把命中数变成 2（自指伪影，装配副本实测复现），已改写为不含该 ASCII token 的表述，复跑后契约 `progress` 命中回到 **0**（与基线 E 守恒）。**F1 新增的两对（`#34→38`、`#35→39`）均为纯 replace、result 块不含锚句，无上述风险。**

### landing 前（pre-commit）

1. **PROPOSAL 结构门**（pre-commit）：`node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md` → 预期 `ok:true`、`section2BodyFound:true`、`findings:[]`、`advisories:[]`（manifest 全为文件路径、无目录 token）、`anchorCount:3` 且 `anchorUnion` 恰为 [`docs/architecture.md`, `docs/contracts/interface-contract.md`, `docs/decisions/ADR.md`]（`anchorCount` = **去重后的锚并集成员数**，不是锚行数——本批 11 条锚行去重后为 3 个文件；判据是并集与 landing-manifest 集合相等）。**起草期 2026-11-28 已实跑（v1.0 与 v1.1 各一次，两次输出逐字相同——F1 不新增目标文件、只增 §2 围栏块，故 `anchorCount` 与 `anchorUnion` 不变），实际输出逐字见本节末留痕 ①。**
2. **承重引文对账**（pre-commit）：`node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md --phase draft` → 预期 `ok:true`、`phase:"draft"`、`frozen:false`、`targetCount:3`、`checkedCount = 47`、`missing:[]`、`unverified:[]`、`notChecked = 47`（全部 role=result，属 landing 相位）。**v1.1 已实跑，实际输出逐字见本节末留痕 ②**；47 块原文的 matched 落点 = architecture **28** 块（v1.0 的 26 + F1 新增 2）+ contract 18 块 + ADR 1 块。**如实申报一类刻意形态**：全部实现面证据（`points.py` / `points_page.c` / `view_router.c` / `display_schema.py` / 三件验收文件 / ADR amend 先例 / 261115 反转先例）的逐字块**一律住在 §3.5 而非 §2**——因为 `--cite-check` 只对 §2 的围栏块对账 manifest 三文件，把非 manifest 目标的证据块放进 §2 会在 landing 相位被判 `missing`（该脚本对 unlabeled 块在 landing 期按 result 处理，起草期实读 `:731-739` 确认）。这是 261125 批同类申报的修正版：该批把两块非 manifest 证据留在 §2 并声明「draft 与 landing 两相位都列入 notChecked」，与本脚本实际行为不符（landing 期 unlabeled → 按 result 检），本批改为**物理隔离到 §3.5**，从根上消除该风险。
3. **共享锚文装配器**（pre-commit，FROZEN 前必跑）：主线程按 §2 各 T 的 **47 对**「原文 / 替换后·追加」块生成编辑清单（多行锚按基线 H 用 CRLF；**K8 与 K13 两处按整段置换、不得另拼锚**，见基线 O 末段），运行 `node .claude/scripts/assemble-edits.mjs <编辑清单.json> <仓外输出根>` → 预期每条 oldStr **恰命中 1 次**（47/47）、输出副本仅含 manifest 三文件、三件 after sha256 = 基线 O 的 v1.1 值 **`321b959e…e7bc`（architecture）/ `ce13e13a…1367`（contract）/ `a2fb6b95…e133`（ADR）**、numstat = `+25/−22`、`+24/−7`、`+17/−0`（若 §2 任何块被改动，三对 sha256 全部作废、须重生成清单并重跑）。**起草期沙盘已实跑等价结果**（基线 O：`edits: 47 / misses: 0`），但沙盘用的是起草期一次性脚本、**不是** `assemble-edits.mjs` 本体，故本项在主线程手上仍须用官方装配器重跑一次，不得以沙盘结果冒充当该门已绿。
4. **spec 锚全量复跑**（pre-commit）：重跑基线 M 的 `spec-anchor-check.mjs` → 预期逐字段等于基线 M（`designIdCount=78`、`archSectionCount=48`、`storyCount=20`、`anchorLines=44`、`errors=[]`、`ok=true`）。判据说明：本批在 §5.3.3 与 §6.5 追加的是 bullet 与编号项、在 §12 追加的是表行、在 §1.3⑨（契约）追加的是小节——**architecture 不新增任何小节**，故 `archSectionCount` 必须仍为 **48**；装配副本实跑代理量 = `grep -cE '^#{2,4} ' ` 改前 48 / 改后 **48**（基线 O 副本实测），若变 49 说明误加了小节标题（会搅动 requirements 的支撑锚编号面）即 RED。**申报**：`spec-anchor-check.mjs` 只读仓内路径、装配副本不在其读取路径上，故本项真跑只能落在落地后（post-commit）；起草期以标题行计数作代理量，不冒充该项已跑。
5. **需求面零触**（双时点，逐子句归属）：landing 前（pre-commit）`git hash-object docs/requirements.md` 须等于基线 K 的 `2fd0e7047f200bd0fe35ef7a9e165f7f2ac7a873`；commit 后（post-commit）再运行一次须仍等于同一值。同判据适用于 `docs/glossary.md`（主线程已随 v1.73 改完，本批零动作）。正向落点由第 3 项装配副本恰含三文件证明（避免只查禁改面形成真空绿）。
6. **架构面新旧句正反配对**（pre-commit 跑装配副本 / post-commit 跑落地文件，两次同判据；**预期值 = 基线 O 装配副本实跑回填**，`grep -cF` 口径 = **命中行数**）：
   - 正向（v1.1 装配副本实跑值）：`points_confirm` = **11** 行（`153,181,182,187,198,200,238,283,351,468,569`；含 `kidpal_points_confirm` 的 7 行，二者为子串关系）；`kidpal_points_confirm` = **7**（`153,181,187,198,238,283,569`）；`deduct_points` = **7**（`198,200,238,351,399,468,569`）；`points-deduct-confirm` = **3**（`181,339,569`）；**`ADR-021` = 4**（`103,207,242,569`——**v1.0 为 3，F1 的 `:242` 替换文本引入第 4 处**，与 reviewer R1 预估一致）；`ADR-022` = **5**（`103,198,238,401,569`）；`261128-points-freeform-deduct` = **10**（`103,198,200,238,283,339,351,401,468,569`）；`10 view` = **5**（`182,187,200,468,569`）；`（需求 = requirements.md，v1.73 frozen，2026-11-28）` = **1**；`确认环 pending 意图` = **3**；`扣分链路的部署序与四格中间态` = **1**；`结构化回执` = **4**。
   - **正向 · F1 专项（R1 必改的两处替换是否真落）**：`激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）` = **1**（装配副本落点 `:242`）；`静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**` = **1**（落点 **`:309`**——原 `:308`，因 T6 在 §5.3.3 追加了一条 bullet 使该行下移 1 位；此为纯插入导致的行号位移，非处方错误）。
   - 负向：`9 view 白名单路由` = **0**、`扩至 9 view` = **0**、`9 view 白名单 + 积分 shape floor` = **0**、`（需求 = requirements.md，v1.72 frozen，2026-11-24）` = **0**、`由七选一改九选一，新增积分回合` = **0**（该旧句已被 T7 重写为「由七选一改九选一、**本批改十选一**」，故完整旧串归零）、`兑换分值不等于当前激活目标` = **0**（T1 已替换）、`ADR-023` = **0**（无抢号）。
   - **负向 · F1 专项**：`设备端进度线刻度与兑换门槛随新分值更新` = **0**、`并连带改掉兑换门槛` = **0**、`兑换校验` = **0**（三者在 v1.0 装配副本上分别命中 1 / 1 / 0，v1.1 全部归零 = F1 真落地的反向证据）。
   - **守恒断言 · 261125 批行为句逐字保全（F1 不侵犯不动清单第 19 项立法意图的机械证明）**：以下 9 条 261125 批写在 §5.2 ⑥E 与 §5.4 尾段的行为句，在 v1.1 装配副本上**各仍恰命中 1 次**——`改值命令**只接受预置目标 id**` / `改预置分值同样**零分录、不改余额**，只 bump revision` / `新分值与当前生效分值相同 = 幂等 no-op` / `合并点唯一在 points.py` / `键不在预置 id 集合内 = 状态损坏，fail-loud 拒绝加载` / `任何直读 state 文件的路径` / `预置分值改值同一把尺（5–200 正整数` / `名称、场景美术与预置数量固定不变、预置项仍不可删` / `执行器只认目标 id，奖励名到 id 的解析由 QQ skill 先读只读列举取得`。任一为 0 即证明 F1 改超了「最小半句」的边界，直接 RED。
   - **白名单（三规则第 2 条，从处方正推）**：① `redeem_points` 在 architecture 落地后仍命中 **6 行**（`:200`/`:351`/`:399`/`:468`/`:569`/`:570`），全部为**合法成员**而非残留——前 5 行是本批新写的**退役声明**（display_schema 行、§5.5.5 积分静态语义、§6.5 第 2 条扣分同族句、§7 E1 指针、§12 本批行），第 6 行 `:570` 是 §12 的 `261125-arch-review-preset-points-config` **历史行**（append-only，不得改写）。② `v1.73 frozen` 命中 **2 行**（`:7` 头部定名行 + `:569` §12 本批行依据列），均为处方自带字面。③ **（v1.1 新增）** `兑换门槛` 落地后仍命中 **2 次、集中在 1 行**（`:569` 即 §12 本批 changeId 行的「改动面」列，逐字为「⑥E『兑换门槛』残留最小半句对账（R1 F1）」与「尾段『兑换门槛』残留最小半句对账（R1 F1）」）——这是**记账行在描述自己改了什么**，属处方自带字面、合法成员；除该行外任何 `兑换门槛` 命中即 RED（`兑换门槛` 在 architecture 的命中由 v1.0 的 2 行 → v1.1 的 1 行 2 次，两处真残留已清零）。**除上述三类白名单外任何 `redeem_points` / `兑换门槛` 命中即 RED。**
7. **契约面新旧句正反配对**（pre-commit 跑装配副本 / post-commit 跑落地文件；预期值 = 基线 O 装配副本实跑回填，`grep -cF` 口径 = 命中行数）。**v1.1 复跑声明**：F1 未触契约面（contract 的 after sha256 与 v1.0 逐字相同 = `ce13e13a…1367`），故本项全部预期值经 v1.1 装配副本**重跑后逐字不变**，下列数值为 v1.1 实跑值：
   - 正向：`points_confirm` = **12** 行（`196,231,233,235,240,245,260,262,272,281,375,385`）；`kidpal_points_confirm` = **5** 行（`235,245,260,375,385`）；`deduct_points` = **6** 行（`245,260,262,272,276,281`）；`9→10` = **3** 行（`245,272,385`）；`（契约变更记录：2026-11-28` = **2** 行（`245,385`）；`四个网关决定类动作分两型` = **2** 行（`245,262`；出现**次数** = 3，因 `:262` 一行内含原句与 K8 补句各一次）；`（契约变更记录` 全文条数 = **16**（基线 J 的 14 + 本批 2）。
   - 负向：`完整兑换句只发 control/redeem_points` = **0**、`不得宣称已经记账/兑换成功；` = **0**（旧禁令句已被 K16 扩写）、`| \`redeem_points\` |` = **0**（§1.4 表行已换代为 `deduct_points`）、`（白名单 7→9，2026-11-04 \`261103-star-points-story-cover\`）` = **0**（K9 已把右括号改为分号接续「9→10，2026-11-28」）、`progress` = **0**（与基线 E 同值，**守恒断言**：证明本批没有把宽读轮误报的进度线字段带进契约）。
   - **白名单（三规则第 2 条，从处方正推）**：① `白名单仍 9 个 view、零扩` 在落地后仍命中 **2 行**（`:245` 与 `:385`）——两处都是**本批新写的契约变更记录段在引用被反转的旧句**（「反转本节既有『白名单仍 9 个 view、零扩』句」），属处方自带字面、合法成员；**原 `:258` 的那一处已由 K11 消除**，故除这两条记录段外任何命中即 RED。② `redeem_points` 落地后命中 **7 行**（`:243`/`:245`/`:260`/`:262`/`:272`/`:281`/`:381`）：`:243` = 261125 历史记录段、`:381` = 261103 历史记录段（两条 append-only 历史账，不得改写），`:245` = 本批新 §1.3 记录段的退役声明、`:260` = 新 `deduct_points` 行内的「261128 起 `redeem_points` 退役」、`:262` = §1.4 表后段的退役与一个版本显式拒绝口径、`:272` = §1.5 第 3 条的「已退役、不再是网关决定类成员」、`:281` = §1.6 的「已退役、不得再发」——**7 行全部为合法成员**（2 历史 + 5 退役声明），除此以外任何命中即 RED。
8. **ADR append 形态**（post-commit；预期值 = 基线 O 装配副本实跑回填；**v1.1 已重跑，下列全部数值经复核实跑确认不变**——T11 的 amend 注记末句与 ADR-021 关联段虽因 F1 改了字，但都是**同一 bullet 行内的改写**，不增删行，故 ADR 的行数、numstat 与全部结构断言读数与 v1.0 相同，只有 after sha256 由 `2ccb4578…b661` 变为 `a2fb6b95…e133`）：`git diff --numstat -- docs/decisions/ADR.md` → **删除列 = 0**、新增列 = **17**（append-only，既有 20 条零改）；`grep -c "^## ADR-" docs/decisions/ADR.md` = **22**（基线 G 的 20 + 2）；`grep -c "^## ADR-021 ·"` = **1**（落点 `:179`）；`grep -c "^## ADR-022 ·"` = **1**（落点 `:187`）；`grep -c "^## ADR-023"` = **0**（负向：无抢号）；`grep -cF "2026-11-28 amend 注记"` = **1**（落点 `:177`，即 ADR-020 关联段之后）；ADR-020 关联段尾句 `交 \`/triage-change\` + dev-loop，不在本批。` 仍恰 **1** 次（证明 amend 注记是 append、未改写既有行）。正向配对 = ADR-021 与 ADR-022 各五小节（`- **日期**：` / `- **决策**：` / `- **理由**：` / `- **备选与放弃原因**：` / `- **关联**：`）**各恰 1**（装配副本实测：两条均 5×1）。

### landing 后、commit 前与 post-commit

9. **真实 diff 范围**（post-commit）：`git diff --name-only <落地前 base>..HEAD` → **非证据改动恰为 manifest 三文件**（`docs/architecture.md` / `docs/contracts/interface-contract.md` / `docs/decisions/ADR.md`）；`delivery/review/261128-arch-review-points-freeform-deduct/**`、`delivery/intake/**`、`delivery/*/INDEX.md`、`delivery/workstreams/**` 属证据与记账面、不计入范围违例。正向配对 = 三文件各自的 `--numstat` 新增列均 > 0（证明三件都真落了），且**逐文件 numstat 恰为 architecture `+25 / −22`、contract `+24 / −7`、ADR `+17 / −0`**（v1.1 以 `git diff --no-index --numstat` 对装配副本实跑取得，逐字见本节末留痕 ⑤；净增行 = +3 / +17 / +17，与基线 O 的行数增量一致；architecture 由 v1.0 的 `+23/−20` 变为 `+25/−22` = F1 的 `:242`/`:308` 两处同行内替换各贡献 1 删 1 增，与 reviewer R1 预估一致）。读法：删除列非 0 的两件**不是删内容**，而是 22 与 7 处**同行内替换**（git 按行记 1 删 1 增）——architecture 的 **22 行** = `:7`/`:103`/`:153`/`:157`/`:181`/`:182`/`:187`/`:198`/`:200`/`:207`/`:208`/`:238`/`:239`/`:240`/**`:242`**/`:243`/`:299`/**`:308`**/`:338`/`:350`/`:398`/`:466`（v1.0 的 20 行 + F1 增 `:242`/`:308`，加粗两处；该 22 行清单由 `git diff --no-index -U0` 的 hunk 头逐行展开取得，非推算），contract 的 7 行 = `:192`/`:196`/`:246`/`:248`/`:258`/`:262`/`:267`；**任何超出这两组行号的删除即夹带，直接 RED**。三处纯插入锚（architecture `:282` §5.3.3 / `:399` §6.5 / `:567` §12）按 git 最小 diff 记 0 删 1 增，故不在删除清单内。ADR 删除列 = 0 是 append-only 的机械证明。
10. **契约示例严格解析与自洽复跑**（post-commit）：重跑基线 O 的 json 围栏脚本 → 预期 **12 个 json 围栏、严格可解析 10 个、解析失败集合仍恰为第 1 与第 2 块**（`"view": "<视图类型>"` 占位与 char 示例省略号，与 261103 / 261125 两批基线同口径、**不扩大**）；`points_home`（第 9 块）`target.points=100`、`balance=23`、`recent[0]` = `delta −100 / before 123 / after 23`、`coherent=true`、`restore=true`；`points_ledger`（第 10 块）`balance=23`、`items[0]` = `delta −100 / before 123 / after 23`、`coherent=true`。**装配副本已实跑，输出逐字见本节末留痕 ③**——即 §1.3⑦⑧ 的示例载荷**未被本批任何一处编辑扰动**（261125 批的取值换代结果原样保存）。正向断言 = 两块仍严格可解析且算术自洽；负向断言 = 不出现 `before + delta != after` 形态。
11. **契约 lint 与需求哈希复跑**（post-commit）：`node .claude/scripts/contract-lint.mjs` → `ok:true` 且 `warnings` ⊆ 基线 M 的单条集合（负向：不新增 warning；正向：`ok:true` 本身即 happy-path）；`git hash-object docs/requirements.md` 仍 = 基线 K（第 5 项 post-commit 子句）；`node .claude/scripts/spec-anchor-check.mjs` 逐字段 = 基线 M（第 4 项的真跑落点在此，`archSectionCount` 必须仍为 **48**）。
12. **契约机械凭据闸**（pre-merge，主线程）：`node .claude/scripts/pre-merge-escalation-gate.mjs` → 本批契约 diff 须三件联立：**FROZEN PROPOSAL 在场** + **PASS landing-verdict 在场** + **landing-manifest 覆盖 `docs/contracts/interface-contract.md`**。预期本批 manifest 已含该路径（正向，见 Status 头部块下方围栏），故闸放行条件取决于 FROZEN 与 verdict 两件是否齐备；**不以文本评审替代该闸**。
13. **落地后全量复跑**（post-commit，不得窄化）：第 1、2（改 `--phase landing` 复跑——此时 **47** 个「替换后 / 追加」块须全部命中、`missing:[]`，**47** 个「原文」块转入 `notChecked` 属正确形态；**起草期已在装配副本上模拟该相位，47/47 逐字命中，见本节末留痕 ④**）、4、5、6、7、8、9、10、11 项全量重跑；再由 landing-verifier 逐文件人读 diff，核对 §2 各 T（含 T11 的 ADR-020 amend 注记与两条新 ADR）与本 §5，确认无夹带（尤其确认零 requirements / glossary / UI 设计面 / `.claude/**` / 实现面改动）。

### 下游实现契约 validationPlan（不是本文档批的假绿灯）

14. **两条基数断言反转 + additive 守卫**：`test_points_e2e_spike.acceptance.py:798-799` 的两处 9 → 10、`test_points_spike_units.py:526` 的 9 → 10（方法名 `test_whitelist_is_additive_nine` 同步改名）；同时 `:789-797`（两组逐个 `assertIn`）、`:527`（子集断言）、`test_story_cover_nav.acceptance.py:381-384`（`assertNotIn("story_cover", …)` 负锚）、`test_points_e2e_spike.acceptance.py:762-764`（拒绝沿零 `points_home` 帧）、`:842-843`（target 缺四键必拒）**五条全部保持绿**。授权载体三处并存见 §3.7。
15. **确认环往返**：front 建 pending → `points_confirm` 帧形状与来源门禁（仅 front 自推、引擎侧 relay 恒拒）→ 上行 `kidpal_points_confirm` → 落账 → `points_home`（**不带 restore**，主动展示）+ 播报 → 设备跳积分本页。
16. **拒绝与超时沿必须有语音注入（缺陷1 收口）**：缺事由 / 超当前余额 / 畸形意图 / 10 秒 pending 超时 = **四条独立断言**，且每条**同时断言「零 `points_home` 帧」**（不伪造成功回执）；数值来自执行器结构化回执（reason code + 当前余额 / 还差多少），front 只装配话术。
17. **门禁与防伪造**：`points_confirm` 引擎侧 relay 恒拒 / front self_push 放行；`deduct_points` relay 与 self_push **双路径恒拒**且 ∈ `GATEWAY_DECISION_CONTROL_ACTIONS`、∉ `FORWARDABLE_CONTROL_ACTIONS`（现文锚 = `test_points_e2e_spike.acceptance.py:844-851`，成员换代为 add/deduct）；设备回传的 `command_id` 不在 pending 集合内 / 跨连接伪造 / 超时后迟到 → 一律拒绝且不落账。
18. **固件与真机取证**：`points_confirm` 解析 + 覆盖层三手势（KEY 确认 / BOOT 任一手势取消 / 其余不响应）+ 10 秒静默取消 + 上行帧形状 + **R2 回归 canary（语音轮结束回落原页，不回退 commit `32534a67`）** + **既有 `points_home` 解析与进度线几何断言全部保持绿**（零回归守卫）。**真机端到端往返 = W2 真机轮第一取证项**（「front 下发 `points_confirm` → 真机弹窗 → KEY → 上行 → 落账 → 屏上余额变化」，消费端可观测、不是生产者自证）；文件写入或 pytest 读回不得单独作为本项通过依据。
19. **redeem census 三类处置 + prompt 三面相等（ADR-001）**：§3.3 的 131 行按 A/B/C 三类逐行分类（W1 的 1g 前置技术评估产出，形态比照 261125 批 PROPOSAL §3.2）；prompt 三面（`kidpal-points-write/SKILL.md` / `workspace-kidpal/AGENTS.md` / `kidpal-points-answer/SKILL.md`）的 `deduct` 子命令字面必须与 `points.py` CLI **同批相等**，`SKILL.md:153`「不提供惩罚性扣分入口」句必须反转，`:160` 预置清单段保留；`kidpal-points-answer/SKILL.md:22/:26/:30` 的 40 分字面属 261124 批待办、本批不重复改。

### 起草期自检留痕（2026-11-28 实跑输出；预期值一律由此回填，落地前复跑不得窄化）

> **v1.1 重跑声明**：R1 F1 改动的是 §2 落地字节，故本节 ①–⑤ **全部在 v1.1 稿上重跑**、v1.0 的对应输出作废（v1.0 值仅在基线 O 的对比表里作为差异留痕保留）；⑥ 为 v1.1 新增（F1 专项守恒复核）。

**① PROPOSAL 结构门 `--preflight`（只读干跑）**——命令 `node .claude/scripts/landing-fidelity-check.mjs --preflight delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md`，v1.1 实跑输出逐字：

```text
{
  "ok": true,
  "gate": "landing-preflight",
  "proposal": "delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md",
  "section2BodyFound": true,
  "anchorCount": 3,
  "anchorUnion": [
    "docs/architecture.md",
    "docs/contracts/interface-contract.md",
    "docs/decisions/ADR.md"
  ],
  "advisories": [],
  "findings": [],
  "note": "只读干跑：只保证 §2 锚清单「形态可解析」，不做 §2↔manifest 对账；不参与任何门判定。"
}
```

读法：`anchorUnion` 三件与 landing-manifest 三行**集合相等**（逐 token 核过，11 条锚行的括注里零路径 token 夹带）；`findings:[]` = 无加粗锚行、无缺锚清单；`advisories:[]` = manifest 无目录 token。`anchorCount` 是去重后的并集成员数（3），不是锚行数（11 条锚行分属 T1–T11：T1–T9 各 1 条指 architecture、T10 一条指 contract、T11 一条指 ADR）。**v1.0 与 v1.1 两次输出逐字段相同**——F1 只增 §2 围栏块、不新增目标文件，故本门读数不变，这正是「manifest 与 packet-id 的 T 范围不变」的机械证据。

**② 承重引文对账 `--cite-check --phase draft`**——命令 `node .claude/scripts/landing-fidelity-check.mjs --cite-check delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md --phase draft`，v1.1 实跑关键字段逐字：

```text
ok: true   gate: landing-cite-check   phase: "draft"   frozen: false   targetCount: 3
checkedCount: 47   missing: []   unverified: []
notChecked: 47 => {"result": 47}
coverage: {"fenced":true,"inline":true,"blockquote":false}
matched 落点: {"docs/architecture.md":28,"docs/contracts/interface-contract.md":18,"docs/decisions/ADR.md":1}
notChecked 中 role 非 result 的块: []
```

读法：**47** 块「原文」围栏全部逐字命中磁盘现文（architecture **28**〔v1.0 的 26 + F1 新增 `:242`/`:308` 两块〕+ contract 18 + ADR 1 = 47），`missing:[]` / `unverified:[]`；47 块「替换后 / 追加」全部 role=result → draft 期 `notChecked`（正确形态，其字节对账在第 13 项的 `--phase landing` 复跑）；**§2 内零 unlabeled 块**（实现面证据已物理隔离到 §3.5，见第 2 项申报）。

**③ 契约示例严格解析与算术自洽（装配副本实跑）**——命令 = 对基线 O 的 contract 装配副本逐块 `JSON.parse` 提取 json 围栏并断言 `balance_before + delta == balance_after` 且 `balance_after == balance`，v1.1 实跑输出逐字（与 v1.0 **逐字相同**，因 contract 的 after sha256 未变）：

```text
  block#9 view=points_home target.points=100 balance=23 recent[0]= delta -100/before 123/after 23 coherent=true restore=true
  block#10 view=points_ledger target.points=- balance=23 items[0]= delta -100/before 123/after 23 coherent=true restore=true
  json 围栏总数 = 12  严格可解析 = 10  解析失败/不自洽块 = [1,2]
```

（`target.points=-` 表示 `points_ledger` 块本就不含 `target` 键，与基线一致，非缺失。解析失败的第 1、2 块 = `"view": "<视图类型>"` 占位与 char 示例省略号，与 261103 / 261125 两批基线同口径、**未扩大**。§1.3⑨ 用单行 inline 承载示例，**不进 json 围栏计数**，故围栏总数仍为 12——这与 reviewer R1 的 FROZEN 前置清单第 10 项口径一致。）

**④ landing 相位模拟（装配副本上预跑第 13 项的 cite-check landing 半）**——命令 = 对 **47** 个「替换后 / 追加」块逐个在对应装配副本里做逐字 `includes` 对账，v1.1 实跑输出逐字：

```text
result 块逐字命中 = 47 / 47
```

**申报**：这是对 `--cite-check --phase landing` 的**等价模拟**（同一判据：块正文逐字 `includes` 于 manifest 目标文件），不是该门本体的实跑——门本体只读仓内路径，装配副本在仓外，故真跑只能落在落地后（第 13 项）。起草期以模拟量回填预期值，不冒充该门已绿。

**⑤ 装配副本 `--numstat`（第 9 项预期值的实跑来源）**——命令 = `git diff --no-index --numstat -- <仓内原件> <仓外装配副本>`，v1.1 实跑输出逐字：

```text
docs/architecture.md                     ins=25  del=22
docs/contracts/interface-contract.md     ins=24  del=7
docs/decisions/ADR.md                    ins=17  del=0
```

与基线 O 的行数增量交叉对账：净增 = 25−22 = **+3**（architecture，578→581）、24−7 = **+17**（contract，380→397）、17−0 = **+17**（ADR，176→193），三件逐条相符。architecture 的 22 处删除行清单由 `git diff --no-index -U0` 的 hunk 头逐行展开取得（命令与输出见第 9 项），与「22 处同行内替换 + 3 处纯插入 = ins 25」的口径闭合。

**⑥ F1 专项 · 261125 批行为句守恒复核 + 两处替换的落地字节目检（v1.1 新增）**——命令 = 在 architecture 装配副本上对 9 条 261125 行为句逐条 `grep -cF`，并定点打印 `:242` / `:309` 两行的落地文本。实跑输出逐字：

```text
=== 261125 行为句守恒（9 条，必须各恰 1）===
  1  <- 改值命令**只接受预置目标 id**
  1  <- 改预置分值同样**零分录、不改余额**，只 bump revision
  1  <- 新分值与当前生效分值相同 = 幂等 no-op
  1  <- 合并点唯一在 points.py
  1  <- 键不在预置 id 集合内 = 状态损坏，fail-loud 拒绝加载
  1  <- 任何直读 state 文件的路径
  1  <- 预置分值改值同一把尺（5–200 正整数
  1  <- 名称、场景美术与预置数量固定不变、预置项仍不可删
  1  <- 执行器只认目标 id，奖励名到 id 的解析由 QQ skill 先读只读列举取得

=== F1 两处替换的落地字节目检（装配副本行号）===
  :242 …激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021），非激活项改值只体现为 revision 变化、设备端画面不变。改值与既有目标命令同族幂等：…
  :309 …不静默退回种子（静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**）；任何直读 state 文件的路径（如板侧问答的兜底读源）…

=== 「兑换门槛」在 architecture 装配副本的残留定性 ===
  :569  出现 2 次  | 261128-arch-review-points-freeform-deduct | 2026-11-28 | 头部定名行需求 frozen 指针 v1.72→v1.73 / …
  （即 §12 本批 changeId 行的「改动面」列在描述自己改了什么，属处方自带字面 = 第 6 项白名单成员③；:242 与 :308/:309 两处真残留已清零）
```

**结论**：F1 的最小半句修订**只删失真从句、未动任何 261125 行为句**（9/9 守恒），两处替换在上下文中语义连贯（`:242` 后半句「非激活项改值只体现为 revision 变化」原样接续；`:309` 的括号内因果句读法不变），故不构成对设计稿 §2 不动清单第 19 项立法意图的侵犯——这与 architect-reviewer R1 的查 4 裁定理由一致，且由机械复核而非人读自证。

**⑦ FROZEN 标注前仍须补跑的两件（DRAFT 阶段未完成，不得当作已验）**：(a) 若 R2 窄复核后 §2 任何围栏块再被改动，基线 O 的 47 对配对、三对 sha256、留痕 ⑤ 的三对 numstat 与全部行数增量**全部作废**，须按 FROZEN 版重新装配并重跑第 3、6、7、8、9、10 项与本节 ①–⑥；(b) 第 1、2、4、5、6、7 项须在 FROZEN 版上**全量复跑**（复跑分档规则：FROZEN 标注前与落地后核验前两个时点不得窄化）。**与 reviewer R1 的 FROZEN 前置清单并读**：该清单所列「改 F1 后重算项」基于 47 对口径，与本节 v1.1 实跑值一致，二者互为复核。

**⑧ 起草期未做且如实申报的三件**：① **未跑官方 `assemble-edits.mjs`**——起草期用仓外一次性沙盘脚本完成等价装配（v1.1 = `edits: 47 / misses: 0`），主线程须按第 3 项用官方装配器重跑，沙盘结果不得冒充该门；沙盘与其输出副本全部住在仓外 `C:/Users/15802/AppData/Local/Temp/kp261128/`，**不入仓、不入 packet**。② **未跑 `spec-anchor-check.mjs` 与 `contract-lint.mjs` 于装配副本**——两脚本只读仓内路径，装配副本不在其读取路径上，故第 4 项以标题行计数 48/48 作代理量、第 11 项留待 post-commit 真跑（两者的仓内基线已在基线 M 实跑留痕）。③ **未产出逐行全量 redeem A/B/C 分类**——按派发边界归 W1 的 1g 前置技术评估，本批只给三类抽样归类（§3.3）与 census 数据源（基线 B）。

---

## 6. 留根清单

- **front 对 `redeem_points` 的「一个版本显式拒绝」的移除时点**：本批只钉「保留一个版本」（契约 §1.4 表后段 K8 补句 + §1.3⑨ 省略语义），**未钉「哪个版本」**。重评触发 = 下一个固件批收口时顺带移除（届时全量设备已认 `points_confirm`，显式拒绝失去意义）。不立 debt 条目（设计稿 §2 不动清单第 36 项：不立新 debt），可见性由本条与 workstream §6 留根承载。
- **`points_confirm` 的 `timeout_sec` 真机调优定数**：起步 10 秒，权威承载 = arch §6.5 新增第 4 条（本批 T8）。真机轮取证后回填该节，**不入契约**（与 `data.restore` 的「触发时机属行为策略」同型）。重评触发 = W2 真机轮实测孩子处置耗时分布。
- **NFR-PERF-4 两段软时延的真机定数**：arch §4 映射行（T2）与 requirements NFR-PERF-4 均**刻意不写数**。重评触发 = W2 真机轮实测「说完 → 弹窗」与「确认 → 刷新」两段耗时。
- **「模型预宣 + 网关注入更正 = 双源话术」的根治另立批**：本批以 prompt 三面强化（契约 §1.6 禁令句扩写，T10 的 K16）+ **确认提示语改由 front 注入**（arch §5.1.2 与 §5.2 ⑥A，T4/T5）缓解，不在新环上复制 dedup 路径已有的双源 residual。重评触发 = 真机轮仍观测到模型预宣扣分结果。
- **arch §5.2 ⑥E（`:242`）与 §5.4 尾段（`:308`）的「兑换门槛」残留 —— R1 已裁 (a)，本批 T6 收口，本条由「待裁留根」转为「落地后核查项」**：落地后 architecture 全文 `兑换门槛` 命中应由 2 行降为 **1 行 2 次**（唯一合法残留 = §12 本批 changeId 行在描述自己改了什么，属处方自带字面）；若落地后仍命中 `:242` 或 `:308`/`:309`，即 F1 未真落，RED。**同族的长期纪律（留根、不硬治）**：本批暴露的缺陷类是「退役一个机制时只扫以该机制为主语的句子、漏扫以它为从句宾语的句子」——ADR-020 的三处「兑换门槛」正是同一形态（已由 T11 amend 注记承载）。将来任何批退役一个机制时，残留扫描应同时按**主语位与宾语位**两种句法位置跑一遍，而不是只按主题词扫。该纪律不进 canonical，作为起草自律件记此。
- **契约 §1.3⑨ 示例载荷的形态 —— R1 已裁 (a) 单行 inline，本条由「待裁留根」转为「已裁记录 + 知识留根」**：裁定理由已由 architect-reviewer 独立复核机械约束（`landing-fidelity-check.mjs` 的 `extractFencedBlocks`，reviewer 亲核 `:550-568`，闭行判据 = 行首可选空白 + 三反引号 + 其后只允许空白，**不识别嵌套**），并与作者起草期实读结论一致；(b) 的替代路径（把该块移入 `landing-edits.json`）**本批不启用**，但作为知识保留在此——将来任何批要在 §2 落地块里承载含三反引号的内容（多行 json / markdown 围栏、脚本正文里的正则字面等），都会撞上同一约束，处置路径同 (b)。**这是机械门的形态约束、不是本批的文体偏好**，故记此防下一次重复踩。
- **`redeem_points` census 的 B 类换造数手段若无法保持断言语义等价**：逃生门 = 停，回 workstream 重判该 case 属 A 类退役还是需保留 redeem 内部入口——**不得在 Pod 内自裁保留一个契约已退役的动作**（设计稿 §9 §3.4 逃生门申报，本批采纳并登记于此）。
- **ADR-021 的 accepted residual 观测项**：孩子可自行把余额扣到 0、加分侧仍任意金额自报即到账（S-F6.3 AC2 本批不动）。账本完整性依赖事后审计（家长被动可查 + 既有删除更正通道），事前唯一刹车 = 确认弹窗。重评触发 = 真机 / live 观测到孩子把余额扣到 0 后出现真实困扰（例如反复要求「恢复」），或家长提出加分上限诉求 → 回 `/requirement-change` 补 AC，不在架构面暗改。
- **自律件（不进 canonical）**：本批 §2 的 **47 对**锚全部以机械提取取得、未凭目视转录——47 个「原文」块由 `--cite-check --phase draft` 逐块对账磁盘现文（v1.1 `checkedCount:47` / `missing:[]` / `unverified:[]`），47 个「替换后 / 追加」块由装配沙盘逐条核实 oldStr **恰命中 1 次**（v1.1 `edits:47 / misses:0`）并在装配副本上逐字回检（**47/47**）。落地期若上游漂移导致 0 命中，按 `assemble-edits` fail-loud 中止并重排清单，不以「差不多那句」代锚。**三处起草期自纠已留痕**：① 契约 K5 记录段原写「`progress` 在本文件全文命中 0」——该字面自身会把命中数变成 2（自指伪影，装配副本实测复现），已改写为不含该 ASCII token 的表述，复跑后契约 `progress` 命中回到 **0**（与基线 E 守恒）；② K8 与 K13 两处「追加」块自身已含锚句，原标签「newStr = 该锚 + 本句」会导致锚句重复（装配副本实测 `grep -c` = 2），已改标签为「newStr = 下方本块整段，不得再另拼一次锚」，复跑回到 1，并对全部 47 对做 `startsWith` 机械扫描确认无同类未觉察者；③ **（v1.1）** R1 F1 的替换文本由 architect-reviewer 给定，本稿**逐字采用、未改一字**，但落地行号与 reviewer 预估有一处差异需点名——`:308` 的替换在装配副本上落在 **`:309`**（因 T6 在 §5.3.3 追加一条 bullet 使其下移 1 位），属纯插入导致的位移、非处方错误；已在 §5 第 6 项与留痕 ⑥ 双处记明，防落地核验时按 `:308` 找不到而误判 RED。另：F1 引入的「261125 行为句 9 条守恒」复核（留痕 ⑥）是本稿自加的边界证明，reviewer 未要求，但它把「最小半句修订不侵犯不动清单第 19 项立法意图」从论证变成了机械判据。
- **ADR-021 / ADR-022 / ADR-020 amend 注记的逐字文本唯一副本 = T11 的追加块**（§6 不再附副本，防两份逐字文本漂移）；landing 时主线程以该块为唯一装配来源，`--cite-check --phase landing` 对账同一块。

---

## 7. 评审记录

（判官 append-only 区；待 architect-reviewer 四查〔① 意图保真 ② 纪律合规 ③ 撞车复核 ④ 牵连面完整〕、轻/主判档与契约四分类正式裁定。主线程不预判结论，作者不自评、不预填 verdict。**本稿为 DRAFT v1.0，交审范围 = §0 意图与裁定链 + §2 T1–T11（含 T10 契约包三节与 §10.4 四分类论证）+ §3 影响面 sweep（含 §3.7 冻结验收反转 2 条显式申报）+ §4 两个 OQ + §5 验证集（基线 A–O 全部起草期实跑）+ §6 留根。需 reviewer 特别裁定的三件**：① **§4 OQ-1**——arch §5.2 ⑥E（`:242`）与 §5.4 尾段（`:308`）的「兑换门槛」残留是否随本批做最小半句修订（涉及设计稿 §2 不动清单第 19 项这道栅栏的解释权，本稿按栅栏原样起草、T 集未含该两处）；② **§4 OQ-2**——契约 §1.3⑨ 示例载荷的单行 inline 形态是否可接受（本稿给两条理由与一条替代路径）；③ **契约四分类**——本稿初判 `ACCOMPANIES_SPEC_CHANGE`、次分类不需要，逐值论证见 §10.4，正式裁定归 reviewer。另请复核本稿对设计稿的 **5 处实读订正**：view census「不改」由 3 处订正为 6 处（§3.2）、redeem census 由 125/19 订正为 131/21 并给逐项调和（§3.3 与基线 B）、`test_story_cover_nav.acceptance.py:381-384` 由「子集断言」订正为 `assertNotIn` 负锚（基线 C）、`ledger_core:747` 的 A/B 类归属分歧（§3.3）、requirements v1.73 已 frozen 且已提交故落地时序前置已满足（基线 K）。）



### 审稿记录 · architect-reviewer · R1 · 2026-11-28

verdict: BLOCK(F1)

**评审对象** = 本 `PROPOSAL.md` DRAFT v1.0（§2 T1–T11，含 T10 契约包三节与 §10.4 四分类论证；§3.5 实读订正；§4 OQ-1/OQ-2；§5 基线 A–O；§6 留根）。本轮 = R1 全量四查（不窄化）。

**判档 = 主路径**（只升不降；判据为 PROPOSAL 客观属性，非作者自述）。轻路径判据①非零语义变化（拆一个已 frozen 写入门禁 + 新增「云端发起 / 设备确认 / front 持 pending」写确认环 + 退役一个 control 动作）、③触 `docs/contracts/interface-contract.md`、④触 §5.1.1/§5.1.2/§5.2/§5.4/§5.5.4/§5.5.5 视图结构——①②③④均不满足，主路径成立。

**Track A 段 = 不触发**（独立核）：① human 立项已裁「该不该变」（完全任意金额 + 目标与门禁解绑，spine `openQ` q1–q17 全 resolved），方向已收敛；② 评审中未发现方向级根本分叉（OQ-1 是残留收口的范围取舍、OQ-2 是格式取舍，均非根本方案分叉）；③ 无人声明红队。不进 Track A 成立，无升级理由。

**契约四分类（正式裁定）= `ACCOMPANIES_SPEC_CHANGE`**（独立判，非采信 §10.4）。逐值复核：新增 1 view + 1 上行私有消息 + 退役 1 control 动作 + 新增 1 control 动作均为 wire 事实（非 `NO_CONTRACT_CHANGE`）；wire 判据写在契约文本里、adapter/mapper 无法把它改写成「任意金额」（非 `IMPLEMENTATION_ADAPTER`）；本批前 spec（v1.72）与契约完全同源（同写目标锁）、本批是 human 主动反转方向而非发现两边打架（非 `SPEC_CONTRACT_DRIFT`）；设计在起草期尚未批准、契约与需求/架构/ADR 同批原子落（非 `CONTRACT_CHANGE_REQUIRED`）。故 = `ACCOMPANIES_SPEC_CHANGE`，**次分类不需要**（本批无 261115 式 spec↔契约自相矛盾）。先例 261103 / 261125 同判，与 261125 R1 正式裁定一致。

**OQ-2 裁定 = (a) 单行 inline，可接受**（本稿已按此写、无需改）。独立核机械约束成立：`landing-fidelity-check.mjs` 的 `extractFencedBlocks`（亲核 `:550-568`）闭行判据 = `/^\s*```\s*$/`（独立成行的三反引号），不识别嵌套；§2 T10 的落地块若含多行 json 围栏，其独立闭行 ` ``` ` 会被当外层闭行、腰斩块。故 §1.3⑨ 用多行 json 围栏与「§2 承重块经机械门对账」不可兼得；(a) 以 §四 私有消息条与 §1.4 动作行的既有单行 inline 形态为据，非破例。

**OQ-1 裁定 = (a) 随本批做最小半句修订（本项 = F1，必改）**。查 4「镜像句边界 / 牵连面完整」结论：本批退役「兑换门槛」这一机制本身，而 `docs/architecture.md:242`（§5.2 ⑥E「激活项改值后设备端进度线刻度与兑换门槛随新分值更新」）与 `:308`（§5.4 尾段「并连带改掉兑换门槛」）是**现行有效机制描述**（非 append-only 历史账），门禁退役后这两句描述的行为在系统中不再存在——即本批自身改动直接证伪了它们，属本批牵连面。设计稿 §2 不动清单第 19 项「§5.2 ⑥E 整段保留不动」的立法意图是防宽读式过度扩张（整段删除 ⑥E、撤销 261125 目标配置能力），不是把「被本批证伪的半句」一并冻结；最小半句修订删的只是失真的「兑换门槛」子句、保全 261125 全部行为句，不侵犯该意图。且本批是 v1.73（同日改 S-F6.5 AC5 删「与兑换门槛」联动）之后第一个架构面批，正是镜像对账的自然时点。**要求 architect 在 T6 增补两处替换后块**（锚串已核各命中恰 1 次）：`:242` → 「激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）」；`:308` → 「静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**」。manifest 与 packet-id 的 T 范围不变（仍三份文件）。

**四查结论**：

1. **意图保真 PASS**。human 六条原话逐字与 spine `openQ` 17 条 ruling 逐条承接：q7 三轮转折（宽读 → 被原话「为啥移走进度线」推翻 → 窄读：目标与进度线保留、只拆门禁）按最终态读，本稿 §0.3 载明；**无宽读残留**——契约 §1.3⑦ `target` 四键与示例逐字保留（K1 只改门禁半句）、`kidpal_session_ctx`「激活目标」摘要零改（T5 保留）、固件进度线全族零改（T3/T6/T7 保留）、`ec195ec5`/v1.72 不回退、ADR-020 不加 superseded（T11 amend）。q1–q6、q8–q16 全部有落点；q15 accepted residual 承载 = ADR-021 决策⑤。需求权威 v1.73 已 frozen（亲跑 `git hash-object` 与 `git rev-parse HEAD:docs/requirements.md` 同为 `2fd0e704…7a873`，与基线 K 一致），S-F6.3 AC1/AC3/AC4 实读（requirements `:731-740`）与本稿映射一致（AC3 删反例「目标 100 说扣 20 分→拒答」并反转为照扣、三护栏齐；AC4 设备端确认弹窗两支持平）。

2. **纪律合规 PASS**（附 advisory 格式订正建议 A1/A2）。三份分工句遵守：「指针不抄细节」（§7 E1 指 contract）、「决策本体归 ADR.md」（T11 两 ADR）、「数据格式归 contracts/」（T10）、「需求与阈值归 requirements.md」（T2 NFR 行明写「不在架构写数」）。锚稳定：architecture 不新增小节（`archSectionCount` 必须仍 48，与 baseline M 一致）、契约新增 ⑨ 不扰 ①–⑧ 编号、§四 新增消息条与记录段不重编号。ADR append-only 纪律（`docs/decisions/ADR.md:6` 逐字）遵守：T11 = amend 注记 + 两新条目、既有 ADR-001~020 零改写、不加 superseded。

3. **撞车复核 PASS**。ADR-020 amend（非 supersede）与 ADR.md append-only 纪律及设计 §2 第 24 项一致；§1.4「四个网关决定类动作分两型」计数（6 action 行、4 网关决定类：截获执行类 add/deduct + 截获转发类 end_session/start_organizing）与分类学在 K7 只换成员、不动计数（基线 N 亲核相符）；K6 换行 + K8 退役声明同处不冲突（同行不同子串）。

4. **牵连面完整 PASS（OQ-1 残留除外，见上）**。view 白名单 census 亲核：**必改 7 处**（arch `:182`/`:187`/`:200`/`:350`/`:466` + contract `:258`/`:267`）全部覆盖；**不改 6 处**（arch `:569` + contract `:366`/`:368` + `CDQ-261103:21` + `view_router.h:37` + red-baseline 两件）——设计稿「3 处」下走为「6 处」**经亲核成立**（contract `:366`、CDQ `:21`、view_router.h `:37` 三处确为 append-only 历史账 / 已归档制品）。`redeem_points` census 亲核 = **131 行 / 21 文件**，逐文件分布与 §3.3 / 基线 B 逐行精确相符；125/19 ↔ 131/21 调和算式（131 − 3 需求 − 1 ADR − 2 points.py 派生形差 = 125；21 − 2 = 19）亲核成立。兑换门槛残留 7 行（contract `:192` K1 / ADR `:173-175` T11 / requirements `:950` 历史 / arch `:242`、`:308` OQ-1）均已识别归类。冻结验收反转 2 条（e2e_spike `:798-799` 两处 9、spike_units `:526` 一处 9）亲核现文；additive 守卫（`:789-797` 逐个 assertIn、`:527` 子集断言、story_cover_nav `:381-384` `assertNotIn` 负锚、`:762-764` 拒绝沿零 points_home、`:842-843` target 缺四键必拒）保持绿。architect 报的实读订正逐条亲核成立：① view census 3→6；② redeem 125/19→131/21；③ story_cover_nav `:381-384` 为 `assertNotIn` 负锚（非子集断言）；④ ledger_core `:747` A→B 重分类（该断言语义 = 剩余分录事由不丢，换造数手段后改期望字面即可，判 B 成立）；⑤ requirements v1.73 已 frozen 已提交（基线 K）。

**独立复核（亲跑，非采信作者自述）**：`git show --stat ec195ec5` = 15 文件全在 `delivery/` + `docs/`、`server/**` 与 `firmware/**` 命中 0（基线 F 属实）；`grep -c "^## ADR-"` = 20、末条 ADR-020、ADR-021/022 四文件零命中（基线 G 属实）；`grep -cF "（契约变更记录"` = 14（基线 J 属实）；两条硬基数断言现文与行号逐字相符（基线 C）。**官方门亲跑**：`landing-fidelity-check.mjs --preflight` = `ok:true` / `anchorCount:3` / `anchorUnion` = 三 manifest 文件 / `findings:[]` / `advisories:[]`；`--cite-check --phase draft` = `ok:true` / `checkedCount:45` / `missing:[]` / `unverified:[]` / `notChecked` 45（全 role=result）——即 §2 全部 45 块「原文」逐字命中现文，与本稿基线 O 与留痕 ①② 一致。§2 的 K1–K17 契约 18 处锚串与 T1–T11 架构锚串逐条亲核，均现文恰命中 1 次（K17b 短形 2 次、长形 1 次，与处方声明一致）。

**Findings**：

- **F1（必改）= OQ-1(a)**：arch §5.2 ⑥E（`:242`）与 §5.4 尾段（`:308`）的「兑换门槛」残留随本批做最小半句修订，按上文两处替换文本增补进 §2 T6。**注意 F1 改的是 §2 落地字节**：增补后基线 O 的架构 `numstat` 由 `ins=23 / del=20` 变为 `ins=25 / del=22`（`:242`/`:308` 两处同行内替换各贡献 1 删 1 增、净增行仍 +3、行数仍 578→581）、三对 sha256 全变；§5 第 9 项删除行清单由 20 行增至 **22 行**（增 `:242`/`:308`）；§5 第 6 项 architecture 正向计数随之变（`:242` 替换文本引入 `ADR-021` 字面，架构 `ADR-021` 命中 **3→4**、落点 `:103/:207/:242/:569`），须一并重算预期值。故 F1 修订后**须重跑 §5 第 3、6、7、8、9、10 项并作废旧的基线 O / 留痕 ③⑤ 预期值**。
- **A1（建议，advisory）**：§5 基线 A 的 grep 命令不 surface `contract:267`（其形态为「view 取 char/… 之一」，不含「9 view」等 token），但 §3.2 必改表第 7 项已正确纳入、K14 锚定——census 实质完整，惟「实跑复核无出入」所附单命令不含该行；建议在基线 A 旁注「contract:267 以人工补入、命令面只 surface 6 处」，使报称与实跑一致。
- **A2（建议，advisory）**：§5 基线 L 的四文件集为 arch / ADR / contract / **glossary**，返回 6 行；而 §3.4 表述「canonical 四件命中 7 行」实含 **requirements:950**（glossary `:15` 只命「兑换门」（兑换门禁）不命「兑换门槛」）。两处口径不一；实质 census（§3.4 表 7 行）完整正确，建议把基线 L 文件集改为含 requirements、或注明 glossary 行系「兑换门禁」命中、requirements `:950` 为另补。

**FROZEN 前置清单（architect + 主线程执行；改 F1 后、标 FROZEN 前）**：

- **F1 增补 + 重算**：在 §2 T6 追加两处替换后块（`:242` / `:308`，锚串各已核恰 1 次），按基线 H 用 CRLF 写清 oldStr/newStr；重生成 §2 全部配对与基线 O（45→**47** 对）、三对 sha256、§5 第 3/6/7/8/9/10 项预期值。
- **§5 全量复跑（不得窄化）**：改 F1 后按 §5 ⑦⑥(b)——**FROZEN 标注前**重跑第 1（preflight）、2（cite-check draft；此时 47 块）、3（`assemble-edits.mjs` 官方装配器，47 edits 各恰命中 1 次）、4（spec-anchor，`archSectionCount` 必须仍 48）、5（requirements hash = 基线 K 同值）、6（架构正反配对，含更新后的 `ADR-021`=4）、7（契约正反配对）、8（ADR append）全量；**落地后**重跑第 9（diff 范围，架构删除行 = 22 行含 `:242`/`:308`）、10（契约 json 围栏 12 / 可解析 10 / 失败 [1,2] 守恒——⑨ 为 inline 不入 json 围栏计数）、11（lint + spec-anchor + requirements hash）、12（`pre-merge-escalation-gate.mjs` 三件联立）、13（cite-check `--phase landing` 47/47）。
- **交接须知完整性**：architect §5 ⑦⑥ 与 §6 留根给出的复跑清单方向正确，惟其基于 F1 前（45 对）的预期值；F1 落定后须整体按 47 对重生成，本篇所列「改 F1 后重算项」为补充，二者并读。

**记录边界**：本记录 append-only，只写评审结论 / 否回 findings / FROZEN 前置；不改 §1–§6、§8–§10 处方，不落 canonical（落地恒归主线程 packet-bound），不自评降级，不标 FROZEN。评审对象为设计稿（PROPOSAL）；实现 diff 评审留待 packet-bound 落地后另轮（届时补 reviewedCommit / reviewedTree）。本轮为 BLOCK，修 F1 后送窄复核（只核 F1 收口与修订引入的新矛盾，不重跑全量四查）。


### 审稿记录 · architect-reviewer · R2 · 2026-11-28

verdict: GREEN

**范围** = 窄复核：只核 F1 两处增补 + §5 重算是否到位（实跑非推算）+ 修订引入的新矛盾；不重跑全量四查。评审对象 = PROPOSAL DRAFT v1.1（1,715 行 / 281,703 字节）；无实现 diff，无 reviewedCommit / reviewedTree。

**独立复核方法（以实跑为准，不采信自述）**：我以 python 在仓外临时目录（不入仓、不入 packet）独立重建装配器，从本 PROPOSAL §2 抽取全部围栏块、按各 T 的处方规则装配三份 canonical，逐字复算 after sha256 与行数，与 architect 的 §5 预期值逐项对照。**本次亦订正我自己 R1 的一处预估错误**：R1 我预估「F1 三对 sha256 全变」，实跑只有 architecture 与 ADR 变、contract 未变（见下）——这是第三次「判官预估与作者实跑不符」，以实跑为准。

**F1 两处增补 · 逐字核（item 1）= PASS**。亲取 T6 两块「替换后」围栏块逐字：`:242` = 「激活项改值后设备端进度线刻度随新分值更新（**目标分值不再是写入门禁**，ADR-021）」、`:308` = 「静默退回会把家长配的值悄悄改掉，**并连带改掉进度线刻度**」——两块与我 R1 给定文本**逐字一致**。装配副本各命中 1 次；现文 `docs/architecture.md` 对两处 newStr 命中 **0** 次（无抢锚、无提前落地）。

**T6 承载与 manifest（item 2）= PASS**。T6 标题含「§5.2 ⑥E 与 §5.4 尾段『兑换门槛』残留最小半句对账（R1 F1）」；问题③/根因③/改法③/两块「原文」证据均在；`--preflight` 亲跑 `ok:true / anchorCount:3 / anchorUnion:[architecture, contract, ADR] / findings:[] / advisories:[]`——manifest 仍三份、packet-id 的 T 范围（T1–T11）未变。

**F1 必然牵连四处（item 3）= PASS**：① T9 §12 本批行「改动面」列已补「⑥E『兑换门槛』残留最小半句对账（R1 F1）」「尾段『兑换门槛』残留最小半句对账（R1 F1）」两处；② T11 的 ADR-020 amend 注记末句已改「**已随本批做最小半句修订**」并把读法收窄为只对 ADR-020 自身三处历史措辞生效（§2 块内实见）；③ ADR-021 关联段已补「⑥E 与 §5.4 尾段的『兑换门槛』残留对账」；④ §0.5 非目标 / §3.1 面级分类与对照 / §3.4 残留表 / §4 OQ-1 / §6 五处均同步为「已裁 (a)」。

**§5 重算 · 实跑核（item 4）= PASS（逐项复现）**。独立装配三份 canonical，after sha256 与行数逐项复现 architect 预期值：
- **architecture**：after = `321b959e158562870b71e1618427a043615bb6d76740b5ae686abb070fd2e7bc`（与 `321b959e…e7bc` 逐字相同）、578→**581** 行。
- **ADR**：after = `a2fb6b954448…`（与 `a2fb6b95…e133` 相同）、176→**193** 行。
- **contract**：after = `ce13e13a33794770af3d273901358ed2655c35ae6da929fd096acd8d40291367`（与 `ce13e13a…1367` 逐字相同）、before = `395f822a…ca4793`、380→**397** 行。
- **47 对配对**：§2 围栏块 = **94**（47 对）；47 个「原文」块逐块对照其 T 目标文件，**各恰命中 1 次（0 例外）**——`edits:47 / misses:0` 亲验成立。
- **numstat 口径闭合亲验**：architecture del=**22** = 22 处同行内替换的 distinct 行数（`:7/:103/:153/:157/:181/:182/:187/:198/:200/:208/:238/:239/:240/:242/:243/:299/:308/:338/:350/:398/:466`；`:198/:200/:338` 各含两子串编辑但同属 1 行；`:242`/`:308` 即 F1）、ins = 22 + 3 处纯插入（§5.3.3 新条 / §6.5 第 4 条 / §12 新行）= **25**，净 +3；contract del=7（`:192/:196/:246/:248/:258/:262/:267`）+17 插入 = 24，净 +17；ADR del=0 +17 = 17，净 +17。三件逐条闭合。
- **§5 第 9 项删除行清单 20→22**：distinct 替换行集合已含 `:242`/`:308`。
- **§5 第 6 项架构 `ADR-021` 3→4**：装配副本实核 `ADR-021` 命中 **4 行**，落点 `:103`/`:207`/`:242`/`:569`，与声明逐字相符。
- **第 7/8/10 项口径**：contract after sha = `ce13e13a` 逐字未变 ⇒ 第 7（契约正反配对）、第 10（契约 json 12/10/[1,2]）确应逐字不变（我以 hand-mapped 装配独立复现同一 sha）；ADR after sha 变（`2ccb4578…`→`a2fb6b95…`）而结构读数（`^## ADR-`=22、五小节各 1、删除列 0）不变 ⇒ 第 8 项「只有 sha 变」成立。

**sha 同一性作为「F1 未触契约面」的机械证明（协调项 1）= 成立、我接受**。这不是「省略一次必要的契约面重审」，而是「我以实跑独立证明 contract 落地字节与 R1 已 GREEN 版本 byte-identical（after sha 逐字相同 `ce13e13a…1367`，before `395f822a…ca4793` 亦与 v1.0 同）」——契约面零改动，就不存在需重审的契约增量。故接受以 sha 同一性替代契约面重审，并写明：**这是机械等价证明，不是省略核验**。

**architect 自加的「9 条行为句守恒」断言（item 5）= 有效，且我以更强证据背书**。逐字符 diff 装配副本与原件的 `:242`/`:308`：`:242` 唯一改动幅度 = 「与兑换门槛随新分值更新」→「随新分值更新（**目标分值不再是写入门禁**，ADR-021）」，其前文「激活项改值后设备端进度线刻度」与后文「，非激活项改值只体现为 revision 变化、设备端画面不变。改值与既有目标命令同族幂等……」**逐字节不变**；`:308` 唯一改动 = 「并连带改掉兑换门槛」→「**并连带改掉进度线刻度**」，其余逐字节不变。故「只删失真从句、未动任何行为句」不仅由 9 条计数成立，更由「改动幅度仅限目标从句」的字节级证明兜底——即便存在作者未列的第 10 条行为句亦必被保全。9 条断言作人读辅助即可，非阻塞。

**白名单第③类「自指合法残留」（item 6）= 可接受**。装配副本实核落地后 `兑换门槛` 全文命中 = **1 行 2 次、全在 `:569` §12 本批 changeId 行**（「改动面」列复述自己改了什么），`:242`/`:308` 已清零。此「残留 = 1 行 2 次」与 R1 的「残留 = 0」不矛盾——R1 的「0」指 `:242`/`:308` 两处失真机制描述清零；`:569` 是变更记账行复述本次改动（与历来 §12 行同型），属独立类别、§5 三规则第 2 条已树为白名单成员③，「除该行外任何命中即 RED」判据明确，可接受。（提示非阻塞：§3.4 `:1449` 处「命中应由 2 → 0」措辞略松，严格应为「真残留 2 行 → 0、仅余 `:569` 自指 1 行 2 次」，与 `:1532`/`:1660` 口径统一。）

**A1/A2 处置（item 7）= PASS**。A1：§5 基线 A 已增「命令面只 surface 必改 7 处中的 6 处、`contract:267` 以人工补入」旁注（依据 = §1.6 view 枚举须与 §1.5 第 3 条白名单同集）。A2：§5 基线 L 文件集已由四件改 canonical 五件（含 requirements、glossary）并与 §3.4 口径统一（broad `兑换门槛|兑换门|兑换校验|兑换资格` = 12 行 / 精确「兑换门槛」四字串 = 9 行 / glossary `:15` 命的是「兑换门禁」故精确串为 0）；落地后复跑判据「arch `兑换门槛` 由 2 行 → 1 行 2 次（唯一 `:569` 自指）」与第③类白名单一致，可接受。

**§4 OQ-1/OQ-2 改「已裁」（item 8）= PASS**。两 OQ 均加裁定行 + 处置落点；OQ-1 裁定理由**逐字采用我 R1 的查 4 论证**（「被本批证伪」是客观属性）；v1.0 原选项 (a)/(b)/(c) 与推荐理由按 append-only 留档（`:1148`）。**评价句「reviewer 的进路更硬…」（`:1148`）**：位于 OQ-1 留档段内，事实准确、说明为何采纳查 4 论证而非 v1.0 推荐理由；**属可保留的透明记录、但非必要**——它是作者对 reviewer 推理的相对评价，去掉「更硬」比较措辞、改为中性「采用查 4 的客观属性进路」更干净，非阻塞、留作者裁量。

**无新矛盾（item 9）= PASS**。v1.1 新增：§6 留根的「退役机制时按主语位与宾语位两处句法位置扫残留」长期纪律（自陈不硬治、不进 canonical，与既有节无冲突，且正确捕捉 ADR-020 三处「兑换门槛」同属宾语位）；§10.5 形态声明改「(a) 确定为落地形态、(b) 作为知识保留」（与 OQ-2 裁定一致）；自律件第三处自纠（`:308`→`:309` 位移留痕）。三处均属证据/自律面，未改 §2 处方语义、未触 canonical。

**位移与自指残留口径（落地核验须知）**：`:308` 的 F1 替换在装配副本落到 **`:309`**（T6 在 §5.3.3 `:282` 追加 bullet 使其下移 1 位）——已在 **留痕 ⑥（`:1639` 逐字「:309 …并连带改掉进度线刻度」）与 §6 留根（`:1660`「若落地后仍命中 :242 或 :308/:309，即 F1 未真落，RED」）双处记明**，表述无歧义、并显式告知落地核验者不要把 `:309` 的存在误判为 RED。落地后 `兑换门槛` 合法残留 = `:569` 1 行 2 次；`redeem_points` 合法残留 = 6 行（`:200/:351/:399/:468/:569` + `:570` 历史行）；除白名单外任何命中即 RED。

**纪律自查（item 10）= PASS**。`齿` 全文命中 **2**，均在逐字引用 261115 先例的 ```text 围栏块内（`:1083`、`:1107`），符合 AGENTS.md「逐字引用可保留、自撰散文一律写『验收断言』」。

---

## 落地侧交接（GREEN 依据摘要 + 复跑清单）

**可标 FROZEN 的依据**：① 四查在 R1 已全量 PASS（查 4 的 OQ-1 残留即 F1，本轮已收口）；② F1 两处逐字到位、manifest/packet-id 未变；③ 三份 canonical after sha256、numstat、行数、`ADR-021` 计数、47 锚各 1 次命中、`兑换门槛`/`redeem_points` 白名单——全部经我**独立装配实跑复现**，与 architect §5 预期值逐字相符；④ 无新矛盾。判档主路径、契约四分类 `ACCOMPANIES_SPEC_CHANGE`（次分类不需要）、OQ-2=(a)、OQ-1=(a) 均维持 R1 结论。

**FROZEN 前不得窄化（全量复跑，architect §5 ⑦⑥(b)）**：第 1（preflight）、2（cite-check draft，47 块）、3（**官方 `assemble-edits.mjs` 按 47 对，oldStr 各恰命中 1 次——我已在 R2 用自建装配器复现三件 after sha，但官方门本体仍须主线程跑一次，沙盘不等于官方门**）、4（spec-anchor，archSectionCount 必须仍 48）、5（requirements hash = 基线 K `2fd0e704…7a873`）、6（架构正反配对 + F1 专项 + 守恒 + 白名单）、7（契约正反配对）、8（ADR append：删除列 0 / `^## ADR-`=22 / 五小节各 1）。

**落地后必重跑（post-commit）**：第 9（diff 范围 = manifest 三文件，架构删除行 22 含 `:242`/`:308`）、10（契约 json 12/10/[1,2]）、11（lint + spec-anchor + requirements hash）、12（`pre-merge-escalation-gate.mjs` 三件联立）、13（cite-check `--phase landing` 47/47）。

**交接须知核**：architect §5 ⑦⑥ 与 §6 留根给出的复跑清单方向正确且已按 47 对重生成预期值，完整；R2 在其上补两条落地提醒（`:309` 位移、`:569` 自指白名单），不改变义务集。

**记录边界**：本 R2 记录 append-only，不改 R1 记录、不改 §2 处方；不落 canonical；不标 FROZEN（归主线程凭本 GREEN）；实现 diff 评审留待 packet-bound 落地后另轮。
