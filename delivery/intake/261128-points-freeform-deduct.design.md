# 261128-points-freeform-deduct · companion 设计稿

> 依据 `change-intake.md` §7a：跨面 + 需求档 2 + 含 human 设计取舍点 → 设 companion 设计稿。
> **免冻、不进任何门**；设计对抗审归下游面 loop 既有环节（需求档 2 的 architect 必派 / `/arch-change` 的 architect-reviewer 四查）。
> 写者 = 主线程，内容 = `/triage-change` 三轮 architect 探测的**窄读终版**结论（宽读版结论已全部撤回，见 §1 裁定链）。
> spine（路由账本）= [261128-points-freeform-deduct.md](261128-points-freeform-deduct.md)；本文件是「往哪改」的设计承载，spine 的 faceMap 是它的摘要。

---

## 1. 裁定链与最终口径

**核心设计 = 把「目标」与「兑换门禁」解绑。** 目标留作储蓄激励 + 进度线照画；门禁拆掉，让孩子说兑换/扣什么就按他说的分值扣。进度线的意义**不依赖**门禁——「我还差多少能换到游乐场」在孩子能随时花 5 分换铅笔之后依然成立，任何扣分都让他离目标更远。

裁定时间线（三轮，**后一轮推翻前一轮的部分必须按最终态读**）：

| 轮 | human 裁定 | 状态 |
|---|---|---|
| 1 | 减分口径 = **完全任意金额**（孩子说扣几分就扣几分、事由取孩子说的名目） | **有效** |
| 1 | 护栏一 单笔上限 = **当前余额**（否决 architect 推荐的绝对常量 20 分） | **有效** |
| 1 | 护栏二 = **不得扣成负**（余额封顶） | **有效** |
| 1 | 护栏三 = **设备端确认弹窗**（在看到「改判 ③ 拆包 / 触 UI / 要出图」代价声明后仍选它） | **有效** |
| 1 | 护栏四 家长审计 = **被动可查**（不建云端→家长推送通路） | **有效** |
| 1 | QQ 通道 = **同开**（QQ 侧不设确认弹窗） | **有效** |
| 2 | 判据边界原话「我们不要兑换库的概念了，任意东西都可以作为兑换，孩子说兑换什么扣积分 就执行扣」→ 初裁**整体废除奖励库（宽读）** | **已被推翻** |
| 2 | Q-A `redeem_points` = **删除**（front 保留一个版本显式拒绝 + 语音说明） | **有效** |
| 2 | Q-B = **不留容忍、同窗一次性切换** | 有效但**窄读下已无实质内容**（见 §6.2） |
| 2 | Q-C `ec195ec5` 回退 = 并入本批 | **整题作废**（窄读下不回退） |
| 2 | 261124 去向 = 两包串行共享部署 → 矛盾解法 = 废库优先、261124 实现面作废 | **已被推翻** |
| 3 | human 原话「为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线」→ **改裁：目标与进度线保留，只拆兑换门禁（窄读）** | **最终态** |
| 3 | Q-D = **不出图，真机轮看实物**（豁免范围窄读后收窄为**仅新增覆盖层** `points-deduct-confirm`；主页不重画） | **有效** |
| 3 | 需求对齐白话 summary → human「没问题」 | **有效** |
| 3 | 预授权「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」 | **有效**，范围见 spine `openQ.q14` |

**主线程 L1/L0 就地裁（不消耗 human 出场，依据见 spine openQ）**：
- `q12` 确认提示语 = **由 front 注入**（与确认帧同刻的 `kidpal_speak`），模型只说中性承接语。依据 = human 已批的白话 summary 逐字含「模型不许再说『已经扣好啦』…它只能中性承接，真实结果由云端算完再播」+ 契约 §1.6「权威数据与执行结果只由 front 依据 points.py 推送和播报」。
- `q13` 需求面 §8 **登记规则级砍除行**（兑换金额门禁 + `redeem_points` 动作）。依据 = §8 既收 story 也收规则/演出/视图（先例 `requirements.md:916` 倒计时贴纸、`:917` 查字窗组词行）。

---

## 2. 本批不动清单（负向清单 · 起草前必读 · 防过度扩张）

> **本节的效力高于任何「顺手改一下」的冲动。** 上一轮宽读探测曾把契约范围报大（误称 §1.3⑦ 有 `progress_*` 字段），已由主线程向 human 当面订正。宽读派生的全部结论同步撤回。

### 需求面不动
1. **S-F6.5 整条 story（`requirements.md:746-760`）不退役**，AC1/AC2/AC3/AC4 全部不动，**不进 §8 已砍清单**（story 级）。
2. **S-F6.4 AC6（`:739` QQ 改预置分值）保留不动。**
3. **S-F6.1 AC1（`:684`）主页构成、AC2（`:685`）进度线/刻度伸缩/越目标延伸、AC4（`:687`）空态两态 全部不动。**
4. **WF-F6-01 积分主页线框（`:648-662`）不重画**，刻度 `25/50/75/[游乐场·100]` 保留。
5. S-F6.2 AC1/AC3/AC5（`:701`/`:703`/`:705`）、S-F6.3 AC2（`:718` 加分任意金额）、S-F6.5 补充规则中「预置不可删」「唯一激活」两条 **不动**。
6. §2.3 矩阵的「P3 积分主页」「P3 详细账本」「P3 · 账本删除确认子态」三行（`:141-143`）**不动**。
7. §2.4 页面结构（`:176` 起）4 页循环与 P3 页位 **不动**。
8. §6 路线图阶段五（`:872-877`）**不删件**（S-F6.1~6.5 全保留）。
9. `docs/glossary.md:12`「星星积分本」词条（含「激活目标进度线」）**不动**；`:15`「激活目标」词条**不退役**（只补一句「不再作为任何写入门禁」）。
10. NFR 域统计与条目数（`:845` 六域 10 条）**不动**——本批不新增/删除 NFR，只改两条措辞。

### 契约面不动
11. **§1.3⑦ `points_home` 的 `target` 四键（`id`/`name`/`points`/`asset`）、示例载荷、`asset` 闭集 `sc-choco`/`sc-movie`/`sc-wheel`/`sc-gift`/`sc-flag` 全部保留。**
12. **§1.3⑦ `:196` 生产纪律「负余额只能来自删除重算后的 points.py 状态」逐字保留**（余额封顶裁定使其继续为真）。
13. **§1.3⑧ `points_ledger`（`:198-229`）零改动。**
14. §1.3 末 2026-11-25 契约变更记录段（`:231`）、§1.4 的 261019/261116 两段（`:250`/`:252`）、§四 的 261021/261022/261103/261116 四段（`:362-368`）**全部保留不删**（append-only 历史账）。
15. **§四 `kidpal_session_ctx`（`:355`）零改动**——窄读下「front 从 points.py 取余额、**激活目标**、最近记录」继续为真（宽读版判它要改，**该判断已撤回**）。
16. §四 `kidpal_points_delete`（`:359`）、`kidpal_points_page`（`:360`）、`kidpal_story_*` 三条、`listen`、`kidpal_keepalive` **全部零改动**。
17. **§1.4 表后段「四个网关决定类动作分两型」的计数与两型分类学不动**（只换成员：截获执行类 = `add_points` + `deduct_points`）。
18. §二 课表 MD、§三 提醒 **零改动**。

### 架构面不动
19. **§5.2 场景⑥E 目标配置整段（`:242`，含 261125 批刚写的改预置分值全部行为句）保留不动。**
20. **§5.3.3 的「积分目标配置的出厂种子换代与线上收口三步」（`:282`）保留不动**（261124 实现面照原计划执行它）。
21. **§5.4 数据行 `points/state.json`（`:293`）与 `:294` 锁行不动**——本批 state 形状**零变化**（无新键、无退役键、历史兑换分录原样保留可读可渲染）。
22. **§5.5.2 资产登记（`:321`）与五个 `sc-*` 场景美术不动、继续消费。**
23. **§5.5.4（`:338`）`points-home` 四态（正常/空账/数据未达/负余额）不动；V9 帧指针不升 V10。**
24. **ADR-020（`docs/decisions/ADR.md:170`）继续有效、不加 superseded 注记**——仅按 ADR-014 的 amend 记载先例补一句「目标分值不再是写入门禁，仅作进度线分母与家长可配储蓄目标」。
25. **§5.1.2 `points.py` 行的「预置目标分值『代码内出厂种子 + state 内覆盖』合并单源…（ADR-020）」整句保留。**
26. §5.1.1 渲染节点层行（`:179`）主页面枚举 `KP_PAGE_*` 与 `KP_PAGE_COUNT=4` **不动**。
27. §6.5 第 1/2/3 条（传输幂等 / 短窗去重 / keyset 分页）**不重写**，只在第 2 条补「扣分同族」半句。

### 实现面与账本不动
28. **`server/gateway/points.py` 的 target 全族全部保留**：`PRESET_TARGETS:72-77`、`DEFAULT_TARGET:81-86`、`CUSTOM_TARGET_*:89-91`、`_preset_targets`、`_all_targets`、`_resolve_active`、`get_active_target`、`list_targets`、`add_custom_target`、`set_active_target`、`delete_target`、CLI `targets`/`target-add`/`target-switch`/`target-delete`。
29. **`firmware/main/display/points_page.c:672-677` 的「revision / balance / target 必带」校验不动**（无需任何过渡容忍代码）。
30. **`points_page.c` 的进度线全族保留**：`kidpal_points_progress:942-959`、`kidpal_points_scale_x:1203-1213`、`kidpal_points_scene_asset`、`points_page.h:52-54` 的 `target_name`/`target_points`/`target_asset` 三字段。
31. **`points_page.c:950-951` 的负余额钳位画法保留**（小伴钳位起点 + 全线虚线）。
32. **三件验收文件不退役**：`server/acceptance/test_reward_goal_config.acceptance.py`、`server/tests/test_points_goal_units.py`、`firmware/main/test/reward_goal_config.acceptance.c`（宽读版的整件退役**全部撤回**）。
33. **`test_points_e2e_spike.acceptance.py:842-843`（target 缺四键必拒）不反转。**
34. **`firmware/main/test/points_device_ui.acceptance.c` 的 target/progress 断言保持绿**（不属改写面）。
35. **`delivery/intake/261124-preset-points-config.md` 保持 `in-flight` 不动**；`docs/debt/requirement/REQ-261126-custom-target-points-edit.md` 与 `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md` **保持 live、不 closed**；**`ec195ec5` 不回退不 revert**；`delivery/review/261125-arch-review-preset-points-config/**` **不改写**。
36. **不立新 debt 条目**记录「资产未删除」（资产继续在用，无遗留）。
37. **不立 ADR-021「废库」那条**（ADR 编号见 §5.3，本批立的两条是解绑与确认环）。

---

## 3. 需求面改动清单（档 2 结构性 + 触 UI）

全部行号在 `docs/requirements.md`。**需求面「兑换」全文 25 处，story-author 须在改前/改后对照里逐处交代「保留（作为孩子口语名目 / 历史分录示例）或改写（作为门禁语义）」**——这是 requirement-reviewer 查 3（撞车复核）的输入。

| 行 | 改动 |
|---|---|
| `:642` | F6 引言「攒够激活目标的分值去兑换奖励」必须改——目标保留为储蓄激励，但「攒够才能兑换」的门禁语义消失。建议：「攒积分、随时按自己说的名目花掉；激活目标是储蓄的可视化激励，不是花钱的门禁」 |
| `:646` | 线框清单行「删除确认复用 WF-F2-05 同族（整屏覆盖弹窗，不另画新框）」→ 补「**扣分确认同样复用 WF-F2-05 同族，不另画新框**」。**这一行是 Q-D「不出图」的依据载体，必须写在这里** |
| `:664-677` | WF-F6-02 分录示例可保留；建议补一条小额扣分示例（如 `-5 65→60 兑换铅笔`）反映新主用例 |
| 新增 | **WF-F6-03 · 扣分确认弹窗线框**（ASCII 框，WF-F2-05 同族）：大字「扣掉这 5 分？」+ 事由 + 扣后余额 + 键帽左「确认」右「取消」+「10 秒不动就取消」提示。**触 UI 批次必须有线框载体——不出图 ≠ 不画框** |
| `:686` | **S-F6.1 AC3：保留并强化**（见下方「特别裁定二」） |
| `:688` | S-F6.1 AC5 补一句交叉引用「扣分不得使余额为负（S-F6.3 AC3）」，本体不动 |
| `:689` | S-F6.1 AC6 常驻语音提示话术示例可补扣分句式（措辞归文案单源） |
| `:702` | S-F6.2 AC2「加分与兑换分录统一此形状」→「**加分与扣分分录统一此形状**（扣分名目住原因位）」 |
| `:704` | S-F6.2 AC4 尾句「兑换动作不受影响、仍要求余额 ≥ 激活目标分值（S-F6.3 AC3）」→「**扣分单笔不得超过当前余额**（S-F6.3 AC3）；负余额仍只出现在删除重算路径」 |
| `:712`/`:714` | S-F6.3 标题「设备语音记账与**兑换**」→「与**扣分**」；叙述「攒够了说一声就能兑换」→「想换什么说一声就扣，攒着的目标还在」 |
| `:717` | **AC1 重写**：三件套门槛（事由 + 动作词 + 分值）保留；动作词「扣」**二义消解**——现行例句「我们今天去游乐场了，扣100分」是兑换句，新语义下「扣 N 分」一律是扣分动作、兑换名目进事由；补「缺分值不产动作、模型口语引导重说（设备语音侧不受 QQ『一次性可判』硬约束）」 |
| `:719` | **AC3 整条重写**：删目标锁与「只认目标分值」全部内容、**删反例「目标 100 说『扣20分』→ 温和拒答」**（新语义下该句必须落账——**本批最容易被漏掉的判据反转**）；新三件护栏 = ① 单笔 ≤ 当前余额，超出温和说明「只有 N 分」且不落账 ② 事由必填，缺事由温和说明且不落账 ③ **任何拒绝都必须说出来、不静默** |
| `:720` | **AC4 整条重写**：删「真实兑现后才扣 / 绝不提前扣 / 资格不自动扣分」；新 = 扣分即时生效 + **设备端确认弹窗**（显示扣几分、事由、扣后余额；KEY 确认才落账；BOOT 任一手势或 10 秒无操作 = 不落账 + 一句轻回应）+ **确认后跳积分本页展示新余额**（与 AC2 加分行为对齐）、取消/超时停留原页不跳页 |
| `:721` | AC5「兑换侧『同一次兑换不重复扣分』同此」→「**扣分侧同此**」（机制零改动） |
| `:722` | AC6 措辞「记账/兑换」→「记账/扣分」+ 补「确认弹窗在断网时不可达（扣分走云端）」 |
| `:725` | **反转句①三件分别处置**：惩罚性扣分**改为做**（本批）／语音删除**仍不做**／加分护栏（单笔分值上限）**仍不做** |
| `:731` | S-F6.4 叙述「加扣积分、查账、删除误记、调整预置奖励分值和兑换」→ **只删「和兑换」**（调整预置分值保留） |
| `:734` | S-F6.4 AC1「兑换同 S-F6.3 规则（只认激活目标分值…）」→「**扣分同 S-F6.3 规则**（任意金额任意名目、单笔 ≤ 余额、事由必填、同一次不重复扣）；**QQ 侧不设确认弹窗**（家长消息本身即确认）」 |
| `:738` | AC5 事件枚举「加分/兑换/切目标/删除/改预置分值」→「加分/**扣分**/切目标/删除/改预置分值」（后三项保留） |
| `:742` | **反转句②删除**，改「扣分对所有通道开放、护栏一致（单笔 ≤ 余额 + 事由必填）；QQ 侧不设确认弹窗」 |
| `:755` | **特别裁定一**：S-F6.5 AC5 末句「Then 设备端进度线**与兑换门槛**随新分值更新」→「Then **设备端进度线刻度**随新分值更新」（删「与兑换门槛」半句；刻度伸缩仍真，门禁消失） |
| `:758` | S-F6.5 补充规则：删「与兑换门槛」；「可配性不改变『预置不可删』（AC4）、『唯一激活』（AC3）、**『兑换只认激活目标分值』（S-F6.3 AC3）三条既有规则**」→ **改为两条**，逐字「可配性不改变『预置不可删』（AC4）与『唯一激活』（AC3）两条既有规则」 |
| `:141-143` 间 | **§2.3 矩阵新增一行「P3 · 扣分确认子态」**：KEY 短按 = 确认扣分（落账 + 跳积分本页）／KEY 双击·长按 = 不响应／BOOT 短按·双击·长按 = 取消回原页／10 秒无操作静默取消。**列序与 `:143`「P3 · 账本删除确认子态」逐列对齐** |
| `:157` | 矩阵注记破坏性动作口径：「本批起同族口径住两处」→「**住三处**」（P4 故事列表删除 / P3 详细账本删除 / **P3 扣分确认**）。**必须写明两点差异**：① 触发源（前两处 = 设备按键发起、纯本地；扣分确认 = 云端薄意图发起、需上行回执）② **归类**——扣分确认**不是**「破坏性动作」（它不毁掉孩子已产生的内容），它借用同族覆盖层形态与手势映射，但性质是「**写前确认**」。**不写清会被 reviewer 查 2（纪律合规）否回** |
| `:71` | §2.2 键帽条行覆盖层枚举「（提醒弹窗、查字窗、语音轮演出、删除确认）」→ 加「**扣分确认**」。**不新增独立状态行**（删除确认在 §2.2 亦无独立行，保持同族同形） |
| `:820` | NFR-OFF-1 积分边界「语音/QQ 记账与兑换失败给可见安抚」→「记账与**扣分**」 |
| `:840` | NFR-PERF-4 重写为**两段软时延**：「说完 → 确认弹窗出现」+「确认 → 积分页刷新出新余额」；阈值仍待真机定数、**不新增阈值语义** |
| `:898` §8 | **新增一行规则级砍除**（非 story 级）：项 = 「S-F6.3 AC3 兑换金额门禁（『只认激活目标分值』）+ 契约 `redeem_points` 动作」；砍因 = human 2026-11-27 原话逐字 + 目标与门禁解绑（目标保留为储蓄激励）；日期 = 2026-11-28 human 裁 |
| `:929` 之上 | §9 追加 **v1.73** 行（**一批一版**，不跨两版；v1.72 行不动不回退）。先例 = v1.71 一行承载 F6 五 story + S-F2.6 + §2.3 矩阵重排 + 页点 3→4 |
| glossary | `:15`「激活目标」词条**补一句**「激活目标是储蓄激励与进度线分母，**不再作为任何写入门禁**（v1.73）」；`:16`「账本分录」词条「加/兑统一形状」→「加/扣统一形状」。**写者 = 主线程**（glossary 不在 story-author 写域，`requirement-change.md:72` 明定其写面限 requirements.md + architecture.md） |

### 特别裁定一 · S-F6.5 AC5 门槛半句
见上表 `:755`/`:758`：**进度线联动保留、门槛联动删除**，「三条既有规则」收敛为两条。这是窄读下唯一需要改 S-F6.5 的地方，改完后 S-F6.5 其余四条 AC 与补充规则全部成立。

### 特别裁定二 · S-F6.1 AC3 应保留并强化
`:686` 原文逐字：「Given 兑换扣分发生，When 回到本页，Then 按新余额重画进度线（如 150 − 100 = 50，小伴回到 50 的位置）——**『够不够兑换』只是小伴与场景标在线上的位置关系，不是页面状态**」。

窄读后这最后一句从「附带说明」**升格为进度线存在的正当性依据**——它正好说明进度线不是门禁，因此与「门禁已拆」完全不冲突，反而是 human 那句「为什么要移走进度线」的 **spec 内答案**。建议改写为：

> Given **任何余额变动发生（加分 / 扣分）**，When 回到本页，Then 按新余额重画进度线（小伴位置与实线长度随之变化，如 70 − 5 = 65，小伴回到 65 的位置）——进度线是**储蓄激励的可视化，不是兑换资格门**：孩子随时可以花掉积分，花掉后小伴后退、离目标更远，这条语义即「够不够兑换只是位置关系」的现行体现。

**实现成本 = 零**：`kidpal_points_progress:942-959` 已按 `frame.balance` 重算 `pos`/`solid_len`/`overshoot`，任意扣分天然驱动小伴后退。这是一条「需求强化、实现零改动」的 AC，应在 §9 v1.73 行里作为「进度线保留」的技术依据点名。

### 起草时必须写清的三条新规则
- **R1 确认覆盖层的层级**：扣分确认 = 整屏覆盖、**压在语音轮演出之上**（与提醒弹窗同族：页点消失、BOOT 不翻页）；**确认提示语由 front 注入**（与确认帧同刻，走既有 `kidpal_speak` 链），**不由模型回复文本承载**——弹窗与语音同源同刻，不存在两层竞争，且直接压住缺陷2（模型预宣）。
- **R2 确认环与语音轮收口的关系**：孩子处置（确认/取消/超时）后覆盖层关闭，**语音轮按既有会话结束规则回落原页**，不得强行恢复到播报态、更不得回落首页。这是 commit `32534a67`（「语音轮结束回落原页而非首页——修 P2/P3 被踢回 P1」）的**回归 canary，必须写进 W2 固件包的验收断言**。
- **R3 确认弹窗的出现页**：孩子在任意页说扣分句 → 弹窗覆盖在**当前页**之上（不先跳页）；确认后按 AC2 同族行为跳积分本页展示新余额；取消/超时停留原页不跳页。

### §9 v1.73 依据列的「跳过出图」措辞（逐字可用）
> **触 UI 但 human 2026-11-27 明示跳过出图与看图终拍**（裁「不出图、真机轮看实物」）：uiux-author 仅产 brief 升版与出图规格单，主线程未执行 `shoot_design.mjs`、无 PNG 落 `docs/ui/`、`UI-DESIGN-VERSIONS.md` current 指针不升版；新增覆盖层 `points-deduct-confirm` 复用既有 `points-delete-confirm` 同族布局与坐标（WF-F2-05 同族，需求 `:646` 线框清单行已钉「不另画新框」），builder 布局坐标权威 = 既有删除确认帧 + 规格单；**观感终判延至实现包真机轮**，真机看图后若需改版按 requirement-change.md 档 2 否回循环重派 uiux-author。**跳过范围仅限「出图 + 看图终拍」两步**，档 2 其余流程（story-author 两轮 / architect 可行性 / reviewer 五查 / human 终拍）不减。

依据 = AGENTS.md Hard Rules 唯一例外条款 + `requirement-change.md:30` 同族记账纪律；**spine `openQ.q11` 已双处留痕**。

---

## 4. 契约面精确 diff（纯加法 + 一处云端动作退役，**零 breaking 减法**）

文件 = `docs/contracts/interface-contract.md`。**四分类 = `ACCOMPANIES_SPEC_CHANGE`**（论证见 §4.3）。

| 位置 | 改动 |
|---|---|
| `:192` §1.3⑦ 字段约束 | **`target` 四键与示例保留**；只改两半句：① 「设备端进度线刻度**与兑换门槛**一律按本字段伸缩，**云端兑换校验**一律按 points.py 当前合并结果」→「设备端进度线刻度一律按本字段伸缩（**该字段不再是任何写入门禁**），云端目标解析一律按 points.py 当前合并结果」；② 「`delta` 正数表示加分、负数表示**兑换**」→「负数表示**扣分**（含孩子说的兑换名目）」 |
| `:196` §1.3⑦ 生产纪律 | 「负余额只能来自删除重算后的 points.py 状态」**逐字保留**；补一句「`points_confirm` 的 `balance_after` 是 front 只读预览值、不落账」 |
| §1.3 **新增 ⑨ `points_confirm`** | `{"view":"points_confirm","data":{"command_id":"...","points":5,"reason":"兑换铅笔","balance_after":65,"timeout_sec":10}}`。字段约束 = **全部由 front 依据 points.py 只读计算产生、模型不得生成任何字段**（沿 `:196` 生产纪律）；`command_id` = front 建立的唯一键、设备原样回传；前台覆盖层演出帧、**不属 restore 数据更新**；`timeout_sec` 属行为策略（权威承载 = arch §6.5 新增条），契约只给缺省示意（与 `restore` 同型）；**省略整帧 = 无确认环、向后兼容** |
| `:246` §1.4 | **删 `redeem_points` 行**；**新增 `deduct_points` 行**：`data={"action":"deduct_points","points":5,"reason":"兑换铅笔"}`；`points` 正整数表扣分绝对值（执行器写 `delta = -points`）、`reason` 非空事由；**不直接下发设备**——front 截获、建 command_id、下发 `points_confirm`、**收到设备确认回执后**才交 points.py 执行；缺事由 / 超当前余额 / 非正整数一律拒绝且不写账，**拒绝必须以语音可见**；模型不提供负 delta、不宣称已扣分 |
| `:248` 表后段 | 「四个网关决定类动作分两型」**计数与分类学不动**，只把截获执行类枚举里的 `redeem_points` 换成 `deduct_points`；补一句「`points_confirm` **不是 control 动作**，它是 front 自推的演出帧（§1.3⑨）：self_push 路径放行、relay 路径恒拒」 |
| `:258` §1.5.3 | view 白名单枚举加 `points_confirm`；句末「白名单仍 **9 个 view、零扩**」→「白名单 **9→10**（本批 + `points_confirm`）」；「`add_points`/`redeem_points` 由 front 截获执行」→ `add_points`/`deduct_points`；补「`points_confirm` 完整帧仅 front 自推可下发、引擎侧恒拒转」；「self_push 路径对 `add_points`/`redeem_points` 恒拒」→ 对 `deduct_points` 恒拒、**对 `points_confirm` 放行** |
| `:262` §1.5.7 | 动作枚举改；**补两句**：① 拒绝以**结构化回执**返回（reason code + 可播报数值：当前余额 / 还差多少），由执行器单源产生，front 只做话术装配、不另算数值；② front 持有 pending 扣分意图（command_id → {points, reason}）并 10 秒超时丢弃，**设备只回传 command_id 与决定、不回传数值**（防伪造） |
| `:267` §1.6 | view 枚举 9→10；「完整兑换句只发 control/redeem_points {points}」→「**完整扣分句（含任意兑换名目）只发 control/deduct_points（points,reason）**，reason 取孩子说的名目原文、简短不含分值」；删「兑换不产目标 id」→ 改「**不得生成 `points_confirm` 的任何字段**」；「不得宣称已经记账/兑换成功」→「**不得宣称已经记账 / 扣分 / 兑换成功，也不得代替设备宣布确认结果**」（缺陷2 的契约面承载） |
| §四 **新增 `kidpal_points_confirm`** | `{"session_id":"...","type":"kidpal_points_confirm","command_id":"<front 下发过的值>","decision":"ok"}`；**command_id 只能取 front 下发过的值、设备不造 id**（逐字沿 `:359` 纪律）；front 整条消费并拦截、不下透引擎；按**本连接**权威校验 pending 存在且未超时（沿 `:358`「不信载荷 session_id、以连接为准」）；单向通知无应答，落账结果由既有 `points_home` 帧承载（隐式 ack 对账，沿 `:359`）；**省略整条 = 无确认，pending 超时丢弃、向后兼容** |
| §1.3 末 / §四 末 | 各追加一条本批契约变更记录段（既有七段全部保留） |

### 4.1 `redeem_points` 退役处置（Q-A 已裁删除）
契约表行删除 + front 保留**一个版本**的「显式拒绝 + 语音说明」（不静默、不当 deduct 执行），一个版本后移除（**留根项**）；退役声明写进本批契约变更记录段。

### 4.2 为什么用新 view `points_confirm` 而不复用 `control` 动作
① 覆盖层演出 + 带数据的权威载荷在本仓恒用 view 承载（查字 = `char`、提醒 = alert 通道），`control` 的语义是「设备行为指令」、其 `data` 是按 action 自由形状且**无 shape floor**（§1.5.3 的机械校验按 view 建），把 command_id/points/reason/balance_after 放进 control 等于放弃机械校验面；② 复用 control 会逼出「网关决定类第三型（需设备演出且回执）」，**永久复杂化 §1.4 的分类学**，而新 view 的代价是一次性可枚举的（白名单 9→10 + view_router 一条分支 + mcp 工具说明 + 两条基数断言反转）。

### 4.3 四分类论证（canonical 五值权威 = `.claude/rules/contracts.md`）
五值分的是 **spec 与契约的关系**，不是 diff 大小或加减方向：
- 不是 `NO_CONTRACT_CHANGE` / `IMPLEMENTATION_ADAPTER`：新增一个 view、新增一条上行私有消息、退役一个 control 动作，都是 wire 面事实，adapter 无法承载。
- 不是 `SPEC_CONTRACT_DRIFT`：今日 spec 与契约**完全一致**（都有目标锁），本批是 human 主动反转方向，不是发现两边打架需要裁改哪边。
- 不是 `CONTRACT_CHANGE_REQUIRED`：该值对应「现有契约无法表达**已批准**设计」的**独立**契约变更；本批设计尚未批准，契约 diff 与需求 / 架构改动同批原子落。先例一致：261103（points 两 view + 两薄意图 + 两私有消息，比本批大得多）与 261125 均判 `ACCOMPANIES_SPEC_CHANGE`。
- **次分类不需要**（261115 批曾标「主 ACCOMPANIES + 次 SPEC_CONTRACT_DRIFT」是因该批确实同时修了一处 spec↔契约表述冲突；本批无此情形）。
- **与宽读版的差别（须写进变更记录段）**：本批**不含 breaking 减法**——全部 wire 变更是 additive（白名单 9→10、新上行消息），唯一退役项 `redeem_points` 属**云端处理面退役**：固件从不消费 points 类 control 帧（`architecture.md:200`「引擎来源的同名列举不进入设备控制路由」+ `display_schema.py:165-175` 双路径恒拒），故**对固件零 breaking**；对模型的 breaking 由 prompt 三面同批刷新 + front 一个版本显式拒绝承接。**因此不需要「兼容窗口」声明**，只需「additive 扩白名单 + 动作退役与拒绝口径」两句。

### 4.4 view 白名单 9→10 的活文档 census（7 处必改；历史账 3 处不改）
**必改**：`docs/architecture.md:182`（view_router 行）、`:187`（MCP 工具面行）、`:200`（display_schema 行）、`:350`（§5.5.5「七选一改九选一」→ 十选一）、`:466`（§7 接口指针 E1 行）；`docs/contracts/interface-contract.md:258`（§1.5.3）、`:267`（§1.6）。
**不改**：`docs/architecture.md:569`（261103 历史 §12 行）、`docs/contracts/interface-contract.md:368`（261116 历史变更记录）、`firmware/main/test/acceptance/red-baseline/*.md` 两件（历史制品）。
**代码面**：`server/gateway/display_schema.py:7`（模块 docstring 列举）+ `:33`（`VALID_VIEWS`）；`server/gateway/front/front_app.py:1891`（把 `sorted(VALID_VIEWS)` 传出，**自动跟随、零改动**）；`firmware/main/display/view_router.c`（按 view 名逐条 `strcmp` 路由，**无计数常量**，加一条分支即可，`:67`/`:146` 为既有 points 分支形态）；`firmware/main/mcp_server.cc`（工具说明文本）。

---

## 5. 架构面

### 5.1 逐节改动清单（`docs/architecture.md`）

| 节 / 行 | 改动 |
|---|---|
| `:103` §2.4 原则3 积分注记 | **保留「目标配置不变量」**（目标还在）；补「**扣分护栏（单笔 ≤ 当前余额、事由必填）与确认环 pending 意图管理**属 gateway 可机判执行层，不是 LLM 业务生成」 |
| `:153` §4 NFR-PERF-4 行 | 改为两段软时延（说完→弹窗、确认→刷新） |
| `:157` §4 NFR-OFF-1 行 | 措辞含扣分（低强度） |
| `:181` §5.1.1 页面组件行 | `points_page` 职责**追加**「扣分确认覆盖层子态 + 10 秒静默取消 + 上行回执」；**进度线 / 分页 / RAM 缓存三项职责保留原文** |
| `:182` view 路由行 | 9 → **10** view（+ `points_confirm`），UNKNOWN 拒绝语义不变 |
| `:187` MCP 工具面行 | 「扩至 9 view」→ 10；补「`points_confirm` 是前台覆盖层演出帧（与提醒弹窗同族），**不属 restore 数据更新**，不适用『只更新 RAM 缓存』那半句」 |
| `:198` §5.1.2 front 行·积分面 | 追加确认环职责：建 command_id → **持有 per-connection pending** → 下发 `points_confirm` → 消费 `kidpal_points_confirm` 上行 → 执行 → 推 `points_home` + 播报；**拒绝/超时沿必须注入语音（不得静默）**；连接期 bootstrap **不恢复 pending**。「front 不做第二份余额算法」保留 |
| `:200` display_schema 行 | 9 → 10 view；`points_confirm` 来源门禁（仅 front 自推）；动作枚举 redeem→deduct |
| `:207` points.py 行 | **全段保留（含 ADR-020 合并单源句）**，只追加「扣分护栏是执行器单源校验，通道侧不得重复实现或预判；**拒绝以结构化回执返回（reason code + 可播报数值），不返回裸异常字符串**」 |
| `:208` QQ 积分 skill 行 | 追加 `deduct` 子命令；删 redeem 纪律指向；**目标配置三子命令职责保留** |
| `:238` §5.2 场景⑥A | **重写为确认环链路**（薄意图 → pending → `points_confirm` 下行 → KEY/BOOT/超时 → `kidpal_points_confirm` 上行 → 执行 → `points_home` + 播报）+ **拒绝/超时沿可见**（现状⑥A 只写成功与去重两条出路，**拒绝沿在架构面是空白 = 缺陷1 能存活的架构级原因**）；`kidpal_session_ctx` 摘要注入段（含**激活目标**）**保留不动** |
| `:239` ⑥B | QQ 侧追加扣分命令 + **QQ 侧不走确认环**（家长消息即确认） |
| `:240` ⑥C | 追加「连接期 bootstrap **不恢复 pending 确认帧**——确认环只在语音回合内有效、跨连接不恢复，避免重连后弹出过期确认」 |
| `:243` ⑥ 尾段 | 「兑换分值不等于当前激活目标或余额不足时拒绝且不写账」→「**扣分超过当前余额或缺事由时拒绝且不写账，且拒绝必须可见**」；command_id 重放与短窗去重句保留、扩扣分侧 |
| `:282` §5.3.3 | **保留 261125 那条**；**新增**本批部署序条（先烧固件、后部署云端、同窗一次性切换；pending 不跨连接恢复故无需清理动作；**无 state 备份要求**——形状零变化） |
| `:299` 积分渲染缓存行 | 追加「pending 确认帧的 `command_id`（易失、掉电即失、不恢复）」；**target / 游标 / 分页缓存保留** |
| `:338` §5.5.4 | `points-home` 四态**不动**；**新增 `points-deduct-confirm`** 覆盖层态（复用 `points-delete-confirm` 同族布局与坐标）；**V9 指针不升版** |
| `:350` §5.5.5 积分静态语义 | 「七选一改九选一」→ 补「本批改十选一」；「两类薄意图」→ `add_points` / `deduct_points`；删「兑换不产目标 id」；补判据边界（任意兑换名目 → deduct）+ 不预宣结果强化 |
| `:396-399` §6.5 | 第 2 条短窗去重补「扣分同族」半句；**新增第 4 条「确认环 pending 意图」**：按连接持有、command_id 唯一键、10 秒超时丢弃 + 语音说明、跨连接不恢复、与传输幂等（第 1 条）双层不互相替代 |
| `:466` §7 接口指针 | 「9 view 白名单」→ 10；「add_points/redeem_points 为 front 截获执行的薄意图」→ add_points/deduct_points；补 `points_confirm` 与 `kidpal_points_confirm` 指针 |
| §12 文末 / 头部定名行 | 追加本批 changeId 行（**不删 261125 行**）；frozen 指针 v1.72 → **v1.73** |

### 5.2 `ec195ec5` / v1.72 处置（窄读终态 = 不回退）
**关键事实**：`git show --stat ec195ec5` 的 15 个文件**全是 docs / delivery / debt，零实现面代码**——`server/gateway/points.py:72-77` 的 `PRESET_TARGETS` 至今仍是硬编 40。所以窄读下不存在任何 live 代码回滚问题，且因奖励库保留，**文档也无需回退**。逐件处置：

| ec195ec5 落的东西 | 窄读处置 |
|---|---|
| requirements v1.72（S-F6.5 AC1 预置 20/30/100/50 + AC5 可配 + S-F6.4 AC6） | **全部保留**；只按 §3 改 AC5 与 `:758` 的「兑换门槛联动」半句 |
| v1.72 的数值示例同步与 WF-F6-01/02 线框 | **全部保留**（WF-F6-02 只**追加**一条小额扣分示例） |
| architecture §5.1.2 合并单源句 / §5.2 ⑥E / §5.3.3 收口三步 / §5.4 数据行 / §5.5.2 资产登记 | **全部保留**；§5.3.3 只**追加**本批部署序条 |
| 契约 §1.3⑦⑧/§1.4 示例 40→100 + 「消费方不得硬编目标分值」约束句 | **保留**；约束句只删「兑换门槛」半句（刻度伸缩仍真） |
| ADR-020（种子 + 覆盖、改值零分录、覆盖不入契约） | **不加 superseded**；按 ADR-014 的 amend 记载先例补一句「目标分值不再是写入门禁，仅作进度线分母与家长可配储蓄目标」 |
| `delivery/review/261125-arch-review-preset-points-config/**` | **全部不回退、不改写**（批证据 append-only） |
| live ECS 临时自定义目标「游乐场 100 分」 | **仍按 261124 的 `architecture.md:282` 收口三步处理**（实现上线并确认预置游乐场为 100 后删除该自定义项、激活目标切回 `preset-playground`）——这是 261124 实现包的义务，**不并入本批** |

### 5.3 ADR：立两条
- **ADR-021 · 目标与兑换门禁解绑：`redeem_points` 退役，任意名目任意金额的减分统一由 `deduct_points` 承载**。决策本体 = ① 为什么解绑（目标锁是本次真机事故的判据来源：孩子说「兑换铅笔扣五积分」被 front 按「只认 100」拒绝且静默；而进度线的价值**不依赖**门禁）② 为什么删 `redeem_points` 而不保留别名或双动作（同义双动作迫使 prompt 面向模型解释差别，**模型分不清近义动作正是事故根因族**）③ 护栏替换：从「金额必须等于目标分值」改为「单笔 ≤ 当前余额 + 事由必填 + 设备端确认」④ **反转两条 human 批示**的记账（`:725` 惩罚性扣分不做 / `:742` 扣分门对所有通道关闭）⑤ 后果段如实记 accepted residual（孩子可自行把余额扣到 0、加分侧仍任意金额自报即到账 `:718` 不动，账本完整性依赖事后审计 = 家长被动可查 + 既有删除更正通道，事前唯一刹车 = 确认弹窗）⑥ **ADR-020 不加 superseded**，按 ADR-014 amend 先例补一句。
- **ADR-022 · 扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」的写确认环**。决策本体 = ① 为什么不用语音二次确认（human 裁定 + `S-F6.4 AC4`「一次性可判」同族纪律 + 需 front 承载 pending 状态机，成本最高收益最低）② 为什么 front 持有 pending 而**设备只回传 command_id 与决定、不回传数值**（防伪造，与 `kidpal_points_delete`「设备不造 id」同族）③ **为什么用新 view 而非复用 `control`**（见 §4.2）④ 三沿降级口径（超时 = 不扣 + 一句轻回应；取消 = 不扣 + 停留原页；断连 = pending 丢弃、不跨连接恢复）⑤ 先例关系：覆盖层演出 = `char` view 与提醒弹窗；设备回执 = alert 渲染即回执；front per-connection pending + 超时巡检 = `pending_stop` 10 秒窗口。
- **为什么拆两条**：决策轴不同（一是业务门禁模型，二是端云交互协议形状）、替代方案不同、复用价值不同（**ADR-022 是跨端协议先例**，未来任何「云端发起需孩子确认的写动作」都引它；ADR-021 是一次性业务决策），且只有 ADR-021 需承载「反转 human 批示」的记账。编号 = ADR-021 / ADR-022（现最高 ADR-020、共 20 条，`docs/decisions/ADR.md:170`）。

---

## 6. 实现面：判档、切片、部署序

### 6.1 判档

| 字段 | 裁决 |
|---|---|
| **档位** | **③ 拆包，N = 2**（W1 云端 / W2 固件） |
| **riskTier** | **high**（从宽读版的 critical **降回**） |
| **rigor** | **full**（两包均是；lite 快路径不适用） |
| **sourceType** | **proposal**（两包均是；`decisionCoverage` 必填不豁免） |
| **gateProfile** | `contract-drift` / `state-machine` / `security` / `ai-cost-audit` / `test-quality` / `evidence-integrity` / `docs-sync`（**不含** `migration`、`notification`、`real-db`） |
| **落点** | `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` + `review.md`（human 触点② 盖 FROZEN）→ portfolio-planner 拆 2 包 → 各包 `delivery/taskpackages/<id>/plan.md` |

**riskTier 从 critical 降回 high**（逐条对 `task-intake-and-slicing.md:171`）：critical 三条触发条**全部不命中**——① 实现包不写 `docs/contracts/**`，且契约变更是 additive（白名单 9→10 + 新上行消息），**宽读版的 breaking 减法已不存在**；② **零迁移**（`state.json` 形状零变化：无新键、无退役键，`deduct` 分录与既有分录同六键，历史 `reason="兑换游乐场"` 分录原样保留可读可渲染）；③ **零删数**（删的是 `redeem_points` 的**代码路径**，不是数据）。high 命中四条：cross-system behavior（OpenClaw prompt ↔ front ↔ points.py ↔ 固件渲染 + 新上行帧）、security 轴（负向写权开放给孩子语音 + `command_id` 闭集防伪造 + relay 双路径恒拒防注入）、state machine with user/business impact（front pending 确认环 + 固件覆盖层子态 + 10 秒超时）、AI cost/audit correctness（模型判据边界遵循度 + 家长被动可查审计）。**存疑向严的复核**：唯一可能拉回 critical 的是「`redeem_points` 退役涉及 125 处引用的大面积测试改写」，但那是**工作量**不是**不可逆性**（B 类换造数手段后断言语义等价、A 类退役有 workstream 授权），不构成 critical 触发条。

**判 ③ 拆包**（四判据逐条过 `task-intake-and-slicing.md:208-213`）：① 改动行数量级——W1 侧含 `points.py` + `front_app.py` + `display_schema.py` + 三份 deploy prompt/skill + **125 处 redeem census 的 A/B/C 三类处置（server 测试面 76 处跨 11 件）**；W2 侧含 `points_page.c/.h` + `view_router.c` + `keybar.c` + `kidpal_render_node.cc` + `mcp_server.cc` + 上行发送缝 + 固件 host 验收。两端合计明显超单包量级，**且分属 Python 与 C 两套工具链**。② 文件面 `server/**` 与 `firmware/**` **天然不相交**（唯一交界是 wire 形状，由 frozen 契约承载，不是文件共享）→ 拆包零冲突成本、可两 Pod 并行。③ 单包验证预算——一包要跑 server pytest（11 个受影响测试文件）+ host_app runner + 真机看屏 + live QQ 取证 + 部署序核验，超一个 Pod 的 fixBudget。④ N = 2，远低于 Pod 并行度量级。
**垂直切片维核实（`:201-203`）**：W1 = L0 backend slice，可用假设备 WS 独立验证（夹具先例 = `test_points_e2e_spike.acceptance.py:755` 的 `_engine_to_device`），「不要求用户可见 UI」；W2 = 设备渲染切片，可用 host 注入帧独立验证 + 真机看屏。**诚实标注**：两包各自都**不是独立可交付的用户价值**（确认环是跨端往返，任一端单独 live 时功能不可用），但垂直切片维要求的是「可独立**验证**」而非「可独立**交付**」，故切法成立；代价必须在 workstream **§5 收口标准**里显式承接（收口轮 = 两端都 live 后的一次真机轮，**owner = W2**）。
**为什么不判 ② 单包 Full**：唯一吸引力是省掉 workstream + portfolio-planner + 门 1 一层编排，但量级（判据 1）与验证预算（判据 3）双双失衡，且本功能面的**直接先例就是把 server 与固件分开**（261103 列车的 K1 = 云端账本核心、K2 = 固件设备 UI，各自独立 Full 包）。

**spike-first 前置问 = 未命中，非新机制批，不立 spike 包。** ① 新子系统 = 否（扣分复用 `points.py` 单 writer；确认环三个先例齐备：云端发起的覆盖层演出 = `char` view / 提醒弹窗，设备回执 = alert 渲染即回执，front per-connection pending + 超时巡检 = `pending_stop` 10 秒窗口）；② 新外部依赖 = 否（被动可查，不建云端→家长推送通路）；③ 新数据迁移 = 否（state 形状零变化，宽读版的退役键问题在窄读下**不存在**）。**但 rationale 须含强化句**：确认环是本仓**第一个 front 持有 pending 跨设备往返的写确认环**，host 假设备验不出真机 WS 时序 → 把「front 下发 `points_confirm` → 真机弹窗 → KEY → 上行 → 落账 → 屏上余额变化」列为 **W2 真机轮的第一个取证项**（消费端可观测，不是生产者自证）。

### 6.2 两包划分

**W1 · 云端扣分链路（含拒绝可见 + 确认环云端半 + prompt 三面）**
- owning：`server/gateway/points.py`、`server/gateway/front/front_app.py`、`server/gateway/display_schema.py`、`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`、`server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md`、`server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md`、`server/acceptance/**`、`server/tests/**`
- 垂直切片：「一句扣分话 → 建 pending → 下发确认帧 →（假设备）回执 → 落账 → `points_home` + 播报；三类拒绝与超时沿均有语音」
- 关键内容：`deduct_points`（单笔 ≤ 余额 / 事由必填 / `command_id` 幂等 / 短窗去重同族 / **结构化拒绝回执**）；删 `redeem_points` + `_cmd_redeem` + CLI 注册项，front 对 redeem 保留一个版本显式拒绝 + 语音；`_consume_points_intent` 改确认环；新上行 `kidpal_points_confirm` 拦截消费；**缺陷1 收口**（复用 `front_app.py:1081-1100` 的 `build_speech_injection` + `_send_engine_leg_frames`）；`display_schema` 加 `points_confirm`（VALID_VIEWS + shape floor + 仅 front 自推）；prompt 三面刷新（**含缺陷2 的不预宣强化**）；redeem census A/B/C 三类处置
- **第一个切片必须是缺陷2 的部署面对账**：`AGENTS.md:68` 已逐字写「不宣称已记账 / 已兑换成功」而 live 违背 → 只有两种可能：(a) live 与仓内镜像漂移（= 部署面缺陷，修部署、改 prompt 无用）；(b) 镜像一致但模型遵循度不足（= 需强化措辞）。**不对账就改 prompt 可能白改**。产出 = md5 对比结论 + live 文件实读摘录。顺带覆盖同缺陷另一半：「积分本里的变动得由家长来处理」这句错话属「设备语音通道能做什么」的口径错误，同在 AGENTS.md 积分节。
- blocking edges：**dependsOn 261124 实现包（merge order，同 `points.py` 与同三份 prompt 文件）** + 契约 §1.3⑨ / §四新条已 frozen
- launch 前置：`anchors.req`/`arch`/`contract` 三件齐 + **261124 已合并**

**W2 · 固件确认覆盖层 + 上行回执（兼本 workstream 收口轮 owner）**
- owning：`firmware/main/display/points_page.c`/`.h`、`view_router.c`、`keybar.c`、`kidpal_render_node.cc`、`mcp_server.cc`、上行发送缝（`application.cc` / `protocols/protocol.cc`）、`firmware/main/test/**` + `firmware/main/test/host_app/main/CMakeLists.txt`
- 垂直切片：「收到 `points_confirm` 帧 → 整屏覆盖弹窗 → KEY/BOOT/10 秒 → 上行 `kidpal_points_confirm` → 收 `points_home` 重画」
- 关键内容：新 view 解析与 shape 校验（**`points_page.c:672-677` 的 target 必带校验保持不动**）；覆盖层子态（复用 `points-delete-confirm` 同族布局与坐标）+ 键帽三槽文案 + 页点消失 + BOOT 不翻页 + 10 秒静默取消；上行帧发送；**R2 回归 canary：语音轮结束回落原页（不得回退 `32534a67`）**；**既有 `points_home` 解析与进度线几何断言全部保持绿（零回归守卫，窄读的关键收益）**；`points_spike.acceptance.c` 的 6 处 redeem 引用按 A/B/C 分类处置
- blocking edges：契约形状已 frozen；**真机端到端证据 dependsOn W1 已部署 live**（开发可与 W1 并行，文件面不相交）

**包间文件所有权不相交核实**：W1 = `server/**`；W2 = `firmware/**`。**零交集**。唯一共享面 = frozen 契约文本（两包都只读消费）。

### 6.3 部署顺序与四格中间态（按 Q-B「不留容忍、同窗一次性切换」）

**结论：先烧固件（W2）→ 后部署云端（W1）→ prompt 三面与云端同窗铺放并 md5 核验；两步安排在同一窗口内完成，中间态时长压到最短。** 注意这是**部署序**，与**合并序**（W1 先合并、W2 后合并皆可，文件面不相交）无关。

| 组合 | 行为 | 判定 |
|---|---|---|
| F_old + S_old | 现状（有目标锁、扣分被静默拒） | 起点 |
| **F_new + S_old** | 新固件认识 `points_confirm` 但旧 front 永不发它 → 弹窗永不出现；`points_home` 形状未变（target 仍必带、旧 front 仍产）→ **积分页与进度线完全正常、零回归**；孩子说扣分 → 旧 front 仍按目标锁拒 → 仍静默（缺陷1 未修，与现状同） | **推荐的中间态：零回归、安全** |
| F_old + S_new | 新 front 下发 `points_confirm` → 旧固件 `view_router` UNKNOWN 拒绝（`architecture.md:182`）→ 弹窗不出现 → front pending 10 秒超时 → **不扣分（fail-safe，账本安全）**，但孩子「说了扣分却什么都没发生」= **缺陷1 的翻版**，且若 W1 的超时语音注入已上线，孩子会听到一句无来由的「这次没扣成」 | 安全但体验劣化，**由部署序排除** |
| F_new + S_new | 目标态 | 终点 |

**性质说明（诚实标注）**：窄读下两个中间态**都 fail-safe**（账本永不被错误写入），所以部署序**不是宽读版那种「不可违反的硬约束」，而是「强推荐」**——序错了不会坏数据、只会有一段功能空窗。Q-B「不留容忍」在窄读下**天然满足、无需任何过渡代码**（`points_home` 形状零改动，`points_page.c:672-677` 原样保留）。
**若设备不在手边**：云端可先合并 main 但**不部署 live**（本仓合并 ≠ 部署），等设备在手时按「烧板 → 部署」一次完成；**不采用**云端先部署的方案（会落进第三格）。
**无需 state 备份**（与宽读版不同）：本批 state 形状零变化、零退役键，`_write_state:439-450` 写的仍是同一套键。

---

## 7. 冻结验收处置清单

### 7.1 反转（2 条，必须显式申报、不得静默改判据）
1. `server/acceptance/test_points_e2e_spike.acceptance.py:798` — `assertEqual(len(set(views)), 9)` → **10**
2. `server/tests/test_points_spike_units.py:526` — `assertEqual(len(ds.VALID_VIEWS), 9)` → **10**

**同处必须保持绿的 additive 守卫（不得动）**：`test_points_e2e_spike.acceptance.py:789-797`（既有 7 view 逐个 `assertIn`）、`test_points_spike_units.py:527`（`{"points_home","points_ledger"} <= VALID_VIEWS`）、`test_story_cover_nav.acceptance.py:382`（`story_cover` 子集断言）。

**授权载体（三处并存不冲突）**：`/arch-change` PROPOSAL 契约变更记录段显式申报（答「为什么反转」，先例 = 261115 批逐字「冻结验收齿反转 1 条显式申报…非静默改齿」）+ workstream PROPOSAL §3.1 裁定表（答「授权哪个包改」，human 盖 FROZEN）+ W1 `plan.md` 显式列名（答「本包怎么改」）。`mutation-check.mjs` / `acceptance-coverage-check.mjs` 读包内字段、**无中央登记表**，故退役处置只需在各包 `mutationEvidence` / `acceptance` 字段如实填，**不产生 governance 面改动**。

### 7.2 `redeem_points` census = 125 处 / 19 活文件，按三类处置
> **这是本批最容易失控的一处**（上一轮未量到）。精确分布（`grep -rn "redeem_points\|redeem "`，排除 `archive/` 与参考树；含 `_cmd_redeem` 等派生形态实际略高）：`server/gateway/points.py` 22、`server/acceptance/test_points_ledger_core.acceptance.py` 21、`test_points_e2e_spike.acceptance.py` 20、`server/tests/test_points_spike_units.py` 9、`docs/contracts/interface-contract.md` 7、`server/gateway/display_schema.py` 6、`firmware/main/test/points_spike.acceptance.c` 6、`server/gateway/front/front_app.py` 5、`test_qq_points_channel.acceptance.py` 5、`test_points_device_ui.acceptance.py` 5、`docs/architecture.md` 5、`test_session_end_intent.acceptance.py` 4、其余 7 个文件各 1–2。
> **必须按三类读，否则会把 census 误报成退役规模。**

- **A 类 · 真退役**（断言 redeem 门本身，估 10–20 处）：`test_points_ledger_core.acceptance.py:189` 的 `test_k1l_a4_redeem_active_target_gate_and_real_redemption`、`:747` 的 `assertEqual(redeem_entry["reason"], "兑换游乐场")`、`test_points_cli_units.py:323-333`（`test_redeem_gate_rejects_zero_write` 三条）、`test_points_e2e_spike.acceptance.py:16` 的 K0PTS-A2 兑换门半、`test_reward_goal_config.acceptance.py` 中「改值后**兑换门槛**联动」的部分（**该文件整体保留**，只逐条判门槛联动的 case；「改值后**刻度**联动」的 case 必须继续绿）。
- **B 类 · 换造数手段、断言语义不变**（占多数）：把 redeem 当「产生一条负 delta 分录」的夹具。实证取样 `test_points_ledger_core.acceptance.py:724` 逐字 `pts.redeem_points(state, 40, now=_t(60))   # 50 -> 10`，下游 `:746-752`/`:784` 消费该分录测删除重算、分页与 recent 形状。换成 `deduct_points(state, 40, "<名目>")`（余额前置满足即可）后**分页 / 重算 / 形状断言全部等价保留**。
- **C 类 · 文字刷新**：docstring 与 coverage 注释（`points.py:7,10,26,32`、各测试件头部、`front_app.py:1031-1046` 的 `_consume_points_intent` docstring、`display_schema.py:53,62,148,168-169` 注释）。

**W1 的 1g 前置技术评估（architect changeManifest）必须产出逐行 A/B/C 分类 census**，形态比照 261125 批 PROPOSAL §3.2 的 17 文件 A–E 分类。

### 7.3 prompt 三面
- `kidpal-points-write/SKILL.md:36`（redeem 行）、`:105-106`（两条兑换报错话术）、`:132-139`（§6 兑换纪律整节）→ 改写为扣分纪律；`:153`「不提供惩罚性扣分入口（`add` 只加分；减分只发生在兑换与删除重算）」→ **反转**；`:160` 预置清单段**保留**（窄读下预置清单仍在）。
- `workspace-kidpal/AGENTS.md:66`（redeem 薄意图示例）→ 换 deduct；`:68` 不预宣句**强化**。
- `kidpal-points-answer/SKILL.md`：目标问答口径**保留**（目标仍在）；该文件 `:22/:26/:30` 的 40 分字面属 **261124 批的刷新待办**，由 261124 实现包处理，本批不重复改。
- **ADR-001 三面相等**：prompt 面的 `deduct` 子命令字面必须与 `points.py` CLI **同批**相等。

### 7.4 净增验收断言
1. 确认环往返：front pending → `points_confirm` 帧形状与来源门禁 → 上行 `kidpal_points_confirm` → 落账 + `points_home`（不带 restore）+ 播报。
2. **拒绝/超时沿必须有语音注入**（缺陷1 收口）：缺事由 / 超余额 / 畸形意图 / 10 秒超时 = **四条独立断言**，且每条同时断言「零 `points_home` 帧」（不伪造成功回执）。
3. 门禁：`points_confirm` 引擎侧 relay 恒拒 / front self_push 放行；`deduct_points` relay 与 self_push **双路径恒拒**且 ∈ `GATEWAY_DECISION_CONTROL_ACTIONS`、∉ `FORWARDABLE_CONTROL_ACTIONS`。
4. 防伪造：设备回传的 `command_id` 不在 pending 集合内 / 跨连接伪造 / 超时后迟到 → 一律拒绝且不落账。
5. 固件：`points_confirm` 解析 + 覆盖层三手势 + 10 秒静默取消 + 上行帧形状 + **R2 回归 canary（语音轮结束回落原页，不回退 `32534a67`）**。

### 7.5 明确不动（防过度扩张）
`test_reward_goal_config.acceptance.py` / `test_points_goal_units.py` / `firmware/main/test/reward_goal_config.acceptance.c` **三件不退役**；`test_points_e2e_spike.acceptance.py:842-843`（target 缺四键必拒）**不反转**；`:762-764`（拒绝沿零 `points_home` 帧）**保持绿**——缺陷1 的修复只注入语音、不推帧，此断言继续为真；`points_device_ui.acceptance.c` 的 target/progress 断言**不改**；`HOST_ACCEPTANCE_SRCS` 的既有登记（`host_app/main/CMakeLists.txt:367`/`:378`/`:387`）**不摘除**，只按需追加 W2 新验收件。

---

## 8. 可行性三件（档 2 必派产出，可被 `/requirement-change` 流程 3 直接消费）

**① 三态 = 🟡（无 🔴）**。🟡 的**两个来源**：(a) 「任意兑换名目 → `deduct_points`」的判据边界只能由 prompt 面纪律承载、**无机械闸兜住**，须真机轮实证遵循度——2026-11-26 21:19 的事故本身就是该风险面的实证（模型把「兑换铅笔扣五积分」映射到目标锁的 `redeem_points`）；(b) 确认环是**本仓第一个 front 持有 pending 跨设备往返的写确认环**，host 假设备验不出真机 WS 时序。其余（扣分执行、护栏、拒绝可见、QQ 同构、进度线强化）全部有既有机制或既有先例承载。

**② 逐 story/AC 技术锚**
- **S-F6.3 新 AC3（护栏三件）**：锚 = `points.py` 新 `deduct_points` 的 `balance < points → 拒绝`（与 `redeem_points:638-640` 同型）+ 事由必填（与 `add_points:556-557` 同型）+ **结构化拒绝回执**。**关键实现要点**：现状拒绝是裸英文 `ValueError`（`:625-628`、`:639-640`），而 AC3 要求「温和拒答并**说明**」真实数值，数值只能由执行器给——front 不做第二份余额算法（契约 `:262`）、模型不得生成权威值（契约 `:267`）。**拒绝面从异常字符串升级为结构化回执（reason code + 可播报数值）是本批最实质的架构新增设计点**，必须在 `/arch-change` PROPOSAL 里立一条独立 T。
- **S-F6.3 新 AC4（确认环）**：锚 = front per-connection pending（先例 `pending_stop` 10 秒巡检，`architecture.md:198`）+ 新 view `points_confirm`（先例 `char` 覆盖窗 / 提醒弹窗 + alert 渲染即回执）+ 新上行 `kidpal_points_confirm`（先例 `kidpal_points_delete:359`「设备不造 id」+ `kidpal_story_discard:358`「以连接为权威、不信载荷」）+ 固件覆盖层（先例 `points-delete-confirm`，**可直接复用其布局与坐标 → 这是 Q-D 不出图仍能开工的技术前提**）。
- **S-F6.1 AC3（进度线强化）**：锚 = **实现零改动**——`kidpal_points_progress:942-959` 已按 `frame.balance` 重算 `pos`/`solid_len`/`overshoot`，任意扣分天然驱动小伴后退。
- **S-F6.5 AC5 / 补充规则（删兑换门槛联动）**：锚 = **实现零改动**——261124 实现包的改值命令只 bump revision、设备按新 `target.points` 重画刻度（`architecture.md:242` 已定「零分录、不改余额、只 bump revision」），本就不含兑换门槛的代码路径；门槛唯一的实现落点是 `points.py:625-628`，随 `redeem_points` 删除而消失。
- **S-F6.4 AC1（QQ 扣分）**：锚 = `_CLI_COMMANDS:1456` 注册 `deduct` + `_cmd_deduct`（与 `_cmd_add:1260` 同型）+ `SKILL.md:33-43` 表格行 + `:153` 边界句反转；**QQ 侧不走确认环**（L0 裁定，依据 `requirements.md:737` AC4「QQ 命令不依赖多轮澄清问答」硬约束）。
- **S-F6.2 AC2 / AC4**：锚 = 分录六键形状零改动（`points.py:108-109` `ENTRY_KEYS`），固件按 delta 正负与 reason 通用渲染 → **固件账本列表零改动**；AC4 的余额封顶由 `deduct_points` 校验承载，`_recompute_chain:470` 的负余额能力保留（删除重算路径仍可为负）。
- **NFR-PERF-4 两段软时延**：锚 = 「说完 → 弹窗」与「确认 → 刷新」，仍不写死阈值，随真机调优回填。
- **NFR-OFF-1**：锚 = 断网时扣分走同一异常分支（`front_app.py:1074-1079`，不本地排队补写）；确认弹窗在断网时不可达（无云端帧）。

**③ 影响面概貌**：server 3 文件（`points.py` / `front_app.py` / `display_schema.py`）+ deploy 3 文件（AGENTS.md + 两份 SKILL.md）+ firmware 6–7 文件（`points_page.c/.h` / `view_router.c` / `keybar.c` / `kidpal_render_node.cc` / `mcp_server.cc` / 上行发送缝）+ 两侧测试（server 11 件受影响、firmware 2 件）+ `firmware/main/test/host_app/main/CMakeLists.txt`（**只追加、不摘除**）。**docs 四份**：`requirements.md`（需求面）、`architecture.md` + `docs/contracts/interface-contract.md` + `docs/decisions/ADR.md`（架构面）、`docs/glossary.md`（主线程）。**零迁移、零退役键、零 art 分区改动、零固件主页重画。**

---

## 9. workstream PROPOSAL 骨架（可直接落盘）

**落点**：`delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`（+ `review.md`）

```yaml
workstream: 261128-points-freeform-deduct
workType: [new-capability, remediation]
status: draft
opened: 2026-11-28
upstreamRefs:
  - delivery/intake/261128-points-freeform-deduct.md          # spine（human 原话逐字：宽读→推翻→窄读三条）
  - delivery/intake/261128-points-freeform-deduct.design.md   # 本设计稿
  - docs/requirements.md §9 v1.73                             # 需求面定稿载体（落地后回填）
  - delivery/review/<arch-review-id>/PROPOSAL.md              # 架构+契约批（含 ADR-021 / ADR-022）
  - delivery/intake/261124-preset-points-config.md            # 在途前置批（merge order）
  - docs/debt/requirement/REQ-261126-custom-target-points-edit.md   # 仍 live，本批不动
```

`workType` 两值 → §2 并列两子形节名，**逐字**：`### 现状与差距`（新建型）+ `### 问题与根因`（整改型，承载缺陷1/缺陷2）。**`refactor` 不列入**——窄读下没有结构性减法，`redeem_points` 退役属新建型的连带收口，不单独构成重构目的。节名与 `plan.md` 骨架锚名、`roadmap.md` ① 节投影引用逐字一致（`docs/templates/WORKSTREAM-PROPOSAL.template.md:41`）。

### §1 业务目的清单【硬项 · 枚举式】（7 条；宽读版的「奖励库整体退役」已删除）

| # | 业务目的 | 可观察判据 | workType | 来源 |
|---|---|---|---|---|
| 1 | 孩子语音说「扣 N 分 + 名目」即扣，金额任意、名目任意（兑换塌缩为扣分） | 真机说「兑换铅笔扣五分」→ 弹确认窗（显示扣 5 分 / 事由「兑换铅笔」/ 扣后余额）→ KEY 确认 → 余额 −5、详细账本出现该条单行分录、跳积分本页 | new-capability | `S-F6.3 · 设备语音记账与扣分（AC1、AC3、AC4）` + human 2026-11-27 原话 |
| 2 | 扣分前设备端确认，防 ASR / 意图误扣 | KEY 确认才落账；BOOT 任一手势或 10 秒无操作 = 不落账 + 一句轻回应 + 停留原页；其余手势不响应 | new-capability | `S-F6.3 · …（AC4）` + §2.3 新矩阵行「P3 · 扣分确认子态」+ WF-F6-03 |
| 3 | 单笔扣分不得超过当前余额，永不扣成负 | 余额 3 时说「扣 5 分」→ 不落账、孩子听到「只有 3 分」类如实说明、`state.json` 零写入 | new-capability | `S-F6.3 · …（AC3）` + `S-F6.2 · …（AC4）` |
| 4 | 任何拒绝沿对孩子可见（不再静默） | 缺事由 / 超余额 / 畸形意图 / 确认超时四类，孩子都听到一句如实说明；屏上不出现「没有发生的记账」 | remediation | 证据 `server/gateway/front/front_app.py:1069-1073`（ValueError 分支只 `log.warning` 后 `return True`，零语音零帧）+ `S-F6.3 · …（AC3）` 后半自 v1.71 起 frozen 未实现 + 真机事故 2026-11-26 21:19 |
| 5 | 模型不预宣结果 | 真机扣分回合，孩子听到的话术不含「已经扣好啦 / 已经兑换啦 / 我这就帮你换」，只有中性承接 + 网关推来的真实结果与 front 注入的确认提示语 | remediation | 证据 journalctl openclaw-gateway 2026-11-26 21:19:04/21:19:35 播报原文 + 契约 §1.6 + `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68`（已写而未遵循） |
| 6 | 家长通道同开扣分，一次性可判，QQ 侧不设确认弹窗 | QQ 说「扣他 5 分，弄坏玩具」→ 单行 key=value 回执含 `delta=-5`、`balance`、`reason`、`command_id`；歧义 / 超余额一次性普通文本报错、不追问 | new-capability | `S-F6.4 · QQ 家长记账与更正（AC1、AC4）` |
| 7 | 家长被动可查审计 | QQ 问「最近扣了什么」→ `recent` 回执如实列出每条扣分的事由、分值、变动前后余额与时间 | new-capability | `S-F6.4 · …（AC2）` |

**§1 起草侧自检两查**：
- [x] 清单引用的 story 编号**无一命中已砍清单**——引用 S-F6.2 / S-F6.3 / S-F6.4（均存续，S-F6.5 不退役）；§8 新增的是**规则级**砍除行（兑换金额门禁 + `redeem_points` 动作），不是 story，不构成命中。
- [ ] 引用 story 的可行性三态**无 🔴**——见 §8（结论 🟡、无 🔴）；勾选前须让 human 知情 🟡 的两个来源（模型判据边界遵循度 + 确认环真机 WS 时序）。

### §3.1 裁定表的 spec 关系标注（token 字面精确）
- 护栏三件（单笔 ≤ 余额 / 确认弹窗 / 被动审计）= `需修订`（`requirements.md` S-F6.3 + §2.2/§2.3，走 `/requirement-change` 档 2；**登记到 W1 与 W2 的 `launchPreconditions`**）
- wire 加法（新 view `points_confirm` + 新上行 `kidpal_points_confirm` + `redeem_points` 退役）= `需修订`（走 `/arch-change`；登记到 W1 与 W2）
- 结构化拒绝回执的形状（reason code 字面、字段名）= `spec-silent`（留根，沿 261125 批「内部形状刻意不写进 canonical」纪律）
- pending 超时值 10 秒与 `timeout_sec` 是否入契约 = `spec-silent`（行为策略，权威承载 = arch §6.5 新增条）
- 确认覆盖层复用既有删除确认布局坐标 = `within-spec`（引 `requirements.md:646` 线框清单行「复用 WF-F2-05 同族，不另画新框」+ `:157` 同族口径）

### §3.3 非目标（防 scope creep）
不做主动推送家长通知（裁定 = 被动可查；将来要做另立批，届时 spike-first 命中）；不做加分上限（`:718` AC2「加分任意金额」不动）；不做语音删除（`:725` 仍不做）；**不退役奖励库 / 进度线 / 预置四场景 / 家长可配分值**（human 2026-11-27 推翻宽读，S-F6.5 与 ADR-020 全部保留）；不动 `REQ-261126-custom-target-points-edit`（该 debt 仍 live）；不做 state 迁移或键清理（形状零变化）；不在本批根治「模型预宣 + 网关注入更正 = 双源话术」的抑制机制（本批以 prompt 强化 + **确认提示语改由 front 注入**缓解，根治另立批）；不动 §7.5 列明的验收件。

### §3.4 逃生门申报
实现期若发现 `points_confirm` 形状或 pending 环与契约冲突 → 走 `/arch-change` + architect-reviewer 四分类，**不在 Pod 内自裁**；若发现 redeem census 的 B 类换造数手段无法保持断言语义等价 → 停，回 workstream 重判该 case 属 A 类退役还是需保留 redeem 内部入口（**不得在 Pod 内自裁保留一个契约已退役的动作**）。

### §4 拆包预判 / §5 收口标准 / §6 留根清单
- **§4** = 本文 §6.2 的 W1 / W2（意图提示；拆包权威 = portfolio-planner 四件套 + 门 1）。
- **§5 收口轮 owner = W2**（其真机取证必然要求 W1 已 live）；一次真机轮覆盖 §1 七条目的 + 部署序证据（烧板 → front 部署 → prompt 三面 md5 核验）+ R2 回归 canary（语音轮结束回落原页）。
- **§6 留根**：① front 对 `redeem_points` 的「一个版本显式拒绝」的移除时点（下一个固件批顺带）；② `points_confirm` 的 `timeout_sec` 真机调优定数（回填 arch §6.5）；③ NFR-PERF-4 两段软时延的真机定数；④「模型预宣 + 网关注入」双源话术的根治（另立批）。

---

## 10. 前置批 261124 实现面分档（本批的 merge-order 前置）

| 字段 | 裁决 |
|---|---|
| 档位 | **② 单包 Full** |
| riskTier | **high** |
| rigor | **full**（lite 不适用：需 live 部署 + 真机看进度线刻度到 100 + 真实 QQ 改值取证） |
| sourceType | **proposal**（载荷 = 261125 FROZEN PROPOSAL §3.3 清单，`decisionCoverage` 必填不豁免） |
| gateProfile | `docs-sync` / `test-quality` / `evidence-integrity` / `ai-cost-audit`（prompt 三面相等） |
| 落点 | `delivery/taskpackages/<id>/plan.md`（id 建议 `261128-preset-points-config-impl`，由主线程定并回填 261124 spine 的 `anchors.imp`） |

**rationale**：① 判 ② 不判 ③——它是**单切片**（积分目标配置面），文件面集中在 `points.py` + 5 件 server 验收 + 4 件 server 单元 + 3 件固件 host 验收 + 3 件 deploy prompt（PROPOSAL §3.2 census 17 文件），拆两包会让 `points.py` **同文件被两包认领**（状态模型与 40→100 换代 census 都在该文件），违 `task-intake-and-slicing.md:211`「包间文件所有权不相交」；且机制与换代必须**同批相等**（ADR-001 三面相等），拆开制造漂移窗口。② 判 Full 不判 Lite——17 文件 census + 冻结验收换代 + live 收口三步 + 真机看刻度，超 Lite 的「一轮收」判据。③ riskTier high 不 critical——**零迁移**（PROPOSAL §2 与 architect-reviewer R1 均已认定 additive 可选键、旧 state 可读、不跑迁移脚本，`:677`）、**零删数**、实现包不写 `docs/contracts/**`（契约 diff 已随 ec195ec5 落地）。④ **spike-first 未命中**（architect-reviewer R1 已逐字认定，PROPOSAL `:677`）。

**与本批的关系 = merge order 约束，不是设计依赖**：两批都改 `server/gateway/points.py` 与同三份 deploy prompt/skill 文件 → 必须串行合并；且 261124 会把 `AGENTS.md:66` 的 redeem 示例分值刷成 100、把 `SKILL.md:160` 的预置清单刷成 100，而本批随后**删除 redeem 动作**——**顺序颠倒会让 261124 去刷一个即将被删的动作**。故 **261124 实现包必须先合并、先部署**。本批 W1 的 1g 前置技术评估（changeManifest）必须基于 **261124 落地后的 `points.py` 形状**（种子 + 覆盖合并单源），否则会写在旧硬编形状上。

**部署与真机轮不共享**（窄读复核后撤回宽读版「共享一次部署」的结论）：① 261124 **零固件改动**（PROPOSAL §3.1 已核实生产面零处硬编预置分值），独立部署只需云端重启，**风险最低且能立即清掉线上脏状态**（临时自定义目标「游乐场 100 分」）；本批需**烧板**，节奏受设备在手时间约束，不应让低风险的 261124 等它。② 261124 的 live 收口是 `architecture.md:282` 明定的「**三项齐备才算收口**」（只读列举预置 100 在场 + `show` 回执激活目标 id 为 `preset-playground` + **设备端进度线刻度显示到 100**），拆窗口会让收口证据悬置。③ 若合并部署，烧板失败会连带阻塞 261124 的云端改动。④ 两次部署的成本仅一次 front 重启（设备自动重连，ADR-019 通道常驻 + 封顶长跑重连），可接受。

---

## 11. L0 就地裁定清单（写 spine `openQ` 留痕，不消耗 human 出场）

| id | 裁定 | canonical 依据（逐字可引） |
|---|---|---|
| L0-1 | 扣分句沿用「事由 + 动作词 + 分值」三件套门槛，**事由必填**、缺事由不产动作；裸「扣 N 分」拒绝并温和说明 | `requirements.md:717`（三件套已 frozen）+ 契约 `:245`（`add_points`「reason 为非空事由」，同构推论） |
| L0-2 | 确认弹窗手势与超时 = **整屏覆盖 + KEY 确认 + BOOT 任一手势取消 + 10 秒无操作静默取消 + 其余手势不响应 + 覆盖层内页点消失 + BOOT 不翻页** | `requirements.md:157`（删除确认同族口径逐字）+ `:143`/`:146` 矩阵行 + `:71` 键帽条覆盖层口径 + v1.39 BOOT 隔离 |
| L0-3 | **超时/取消必须给一句轻回应**（不同于删除确认的纯静默），因为扣分确认由**语音回合**发起、孩子在等回话 | `requirements.md:782` NFR-PERF-1「不冷场」+ `:719` AC3「温和拒答」精神；差异点须在 S-F6.3 新 AC4 写清 |
| L0-4 | `command_id` 传输幂等与短窗语义去重对扣分**同型适用**，零新机制 | `architecture.md:397-398`（已按「相同正负分值」写）+ `points.py:508-527`（signed delta 匹配，`redeem_points:630` 已传负值先例） |
| L0-5 | 拒绝/超时沿话术经既有 `kidpal_speak` 引擎腿注入（ADR-003 音频链），**不新建音频通道**；无腿 / 注入失败 = 降级留痕、绝不阻断拦截消费 | `front_app.py:1090-1100`（dedup 已在用的同一条链与同一降级纪律） |
| L0-6 | 冻结验收退役 = **`git mv` 进 archive、不删除**，并从 `HOST_ACCEPTANCE_SRCS` 摘除；server 侧同族（**本批窄读下无整件退役，仅 §7.2 A 类逐条**） | `firmware/main/test/HOST_TEST_CONVENTIONS.md:41-44` 逐字 + `server/acceptance/archive/`（10 件先例 + README） |
| L0-7 | QQ 侧扣分**不设确认弹窗**（家长消息本身即确认），设备侧才设 | `requirements.md:737` S-F6.4 AC4「QQ 命令不依赖多轮澄清问答」硬约束 + `:742` 补充规则 |
| L0-8 | 确认弹窗载荷的 `balance_after` 是 **front 只读预览值、不落账**；模型不得生成 `points_confirm` 任何字段 | 契约 `:196` 生产纪律（「完整载荷只能由 front 依据 points.py 当前状态产生」）+ `:267` §1.6 |
| L0-9 | 确认环 **跨连接不恢复**（bootstrap 不推 pending 确认帧），避免重连后弹出过期确认 | `architecture.md:198` 连接期一次性六件的 bootstrap 语义对齐 |
| L0-10 | UI-ready 判据豁免按 §9 v1.73 依据列记录放行 + `pod-events` 记一条 friction，**不立 ARQ** | 该判据**无机器牙**：`.claude/scripts/*.mjs` + `verify-gates.json` + `hooks/` 全域 grep `uiReady`/`UI_READY`/`UI_DESIGN_VERSIONS`/`shoot_design` = 零命中；`requirement-change.md:58` 是文句约定 + planner launch 预检的人读项，且该节末句自陈「引用校验机检齿留根至实包跑 2–3 单后按摩擦立项」。无真实机器阻塞而立条目 = 给不存在的牙记账 |

---

## 12. 执行序（facePlan 摘要，权威 = spine `facePlan`）

1. **步骤0 主线程记账**（已完成）：落 spine + 本设计稿 + INDEX 重建。**261124 spine 保持 `in-flight`、两条 debt 保持 live、`ec195ec5` 不回退、261125 review 制品不改写。**
2. **步骤1 前置批 261124 实现面**：落 `plan.md`（② 单包 Full / high / full）→ 回填 261124 spine `anchors.imp` → planner 跑 `/build-feature` → 合并 → 部署（云端重启即可，含 live 收口三步）。
3. **步骤2 需求面 `/requirement-change` 档 2 + 触 UI**（Q-D 豁免出图与看图终拍）：story-author 盘上 updating 起草 → **architect 可行性免派**（本文 §8 即三件，免派事由记 §9 v1.73 依据列）→ uiux-author 生成模式**只产 brief 升版 + 出图规格单** → requirement-reviewer **五查**（第五查对照规格单与 WF-F6-03 线框而非 PNG）→ human 终拍（不看图）→ 主线程翻 frozen **v1.73** + §9 行 + glossary 两词条 + 回填 `anchors.req`。
4. **步骤3 架构+契约面 `/arch-change` 主路径 Track B**：architect 起草 PROPOSAL（T 集 + 契约包三节 + ADR-021/022 草案 + view 基数 census + redeem 三类 census + 冻结验收反转 2 条显式申报）→ architect-reviewer 四查 + 四分类确认 → 主线程凭 GREEN 标 FROZEN → packet-bound 落地 → landing-verifier 出 PASS verdict → 前置升级闸 → 合并 → 回填 `anchors.arch`/`anchors.contract`。**起草可与步骤2 并行（不同文件），落地必须在步骤2 之后**（PROPOSAL 的行为权威须引 frozen v1.73）。
5. **步骤4 实现面 ③ 拆包**：建 `delivery/workstreams/261128-points-freeform-deduct/` → architect 出 `review.md` → human 触点② 盖 FROZEN → portfolio-planner 拆 2 包四件套 → 门1 architect 轻量 checklist review → human 过目切法 → 逐包 planner `/build-feature`。**launch 硬前置**：三面 anchors 齐 + **W1 另需 261124 已合并**。
6. **步骤5 live 部署与收口**：先烧固件（W2）→ 后部署云端（W1）→ prompt 三面同窗铺放 + md5 核验 → 真机端到端轮（收口 owner = W2）。**合并 ≠ 部署，live 门只认 live 证据。**

**三面的先后一句话**：步骤 2 与 3 的**起草可并行、落地必须 2 先 3 后**；步骤 4 的拆包可在 3 落地前开始起草 PROPOSAL 但**不得 launch 任何包**；步骤 5 恒最后且必须按固件→云端→prompt 的序。
