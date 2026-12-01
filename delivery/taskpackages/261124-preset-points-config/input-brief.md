# input-brief · 261124-preset-points-config

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-11-28T15:54:04.359Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261124-preset-points-config/taskpackage.json` · subsystem: server/gateway：points.py 预置分值「代码内出厂种子 + state 内稀疏覆盖」合并单源、覆盖键加载/校验/合并/落盘、target-set-points 改值函数与 CLI 子命令、PRESET_TARGETS 与 DEFAULT_TARGET 双字面收口为派生、区间常量正名共用（唯一实现面代码改动）。server/deploy：四份声明面同批刷新（kidpal-points-write/SKILL.md + kidpal-points-answer/SKILL.md + workspace-kidpal/AGENTS.md + manifest.yaml 的 note 子命令枚举）。server/acceptance 与 server/tests：9 件冻结验收与单元件的分值换代与耦合算术改算。firmware/main/test：3 件 host 验收夹具随已 landed 的契约新示例同值换代——本包的 firmware 触点全部落在 host 测试构建内（host_app 的 HOST_ACCEPTANCE_SRCS，CMakeLists.txt:368/378/387 已登记），固件生产面 firmware/main/display/** 与 firmware/main/mcp_server.cc 零改动、不进设备镜像、不需烧板，故 subsystem 虽含 firmware 路径但本包性质仍是纯云端包（详见 notes 第 8 条）。 · rigor: full

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | `§1.3` | 1.3 各 view 类型定义 | 44 | ok |
| `docs/contracts/interface-contract.md` | `⑦` | ⑦ `points_home` —— P3 星星积分本主页（2026-11-04 新增，`261103-star-points-story-cover`） | 165 | ok |
| `docs/contracts/interface-contract.md` | `⑧` | ⑧ `points_ledger` —— P3 详细账本分页（2026-11-04 新增，`261103-star-points-story-cover`） | 198 | ok |
| `docs/contracts/interface-contract.md` | `§1.4` | 1.4 控制类指令（OpenClaw 判意图或 front 检出后下发） | 247 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | — | 无锚点（整文件） | — | bare |
| `delivery/review/261125-arch-review-preset-points-config/architect-landing-summary.md` | — | 无锚点（整文件） | — | bare |
| `delivery/review/261125-arch-review-preset-points-config/landing-verdict.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261124-preset-points-config/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261124-preset-points-config.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.design.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | — | 无锚点（整文件） | — | bare |
| `docs/architecture.md` | — | 无锚点（整文件） | — | bare |
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `docs/decisions/ADR.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/requirement/REQ-261126-custom-target-points-edit.md` | — | 无锚点（整文件） | — | bare |
| `docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | `S-F6.5` | S-F6.5 · 奖励场景与激活目标配置（本批新增） | 765 | ok |
| `docs/requirements.md` | `S-F6.4` | S-F6.4 · QQ 家长记账与更正（本批新增） | 748 | ok |
| `docs/requirements.md` | `S-F6.1` | S-F6.1 · 看积分进度与最近记录（本批新增） | 698 | ok |
| `docs/requirements.md` | `§9` | 9. 变更记录（版本管理） | 943 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§0` | 0. 想实现的效果与差距 | 24 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§2` | 2. 问题、根因与改法（T1…T7 + 契约包三节） | 50 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§3.1` | 3.1 面级分类 | 403 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§3.2` | 3.2 出厂默认值换代的机械 census（sweep 透镜义务） | 424 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§3.3` | 3.3 交 `/triage-change` + dev-loop 的实现面清单（不计入本批 manifest） | 450 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§4` | 4. human 取舍点（OQ） | 461 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§5` | 5. 验证集（landing 前机械前置 + landing 后核验） | 488 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§6` | 6. 留根清单 | 638 | ok |
| `docs/architecture.md` | `§5.1.2` | 5.1.2 服务端组件（server/） | 194 | ok |
| `docs/architecture.md` | `§5.2` | 5.2 运行视图（关键场景端到端） | 219 | ok |
| `docs/architecture.md` | `§5.3.3` | 5.3.3 运维面 | 274 | ok |
| `docs/architecture.md` | `§5.4` | 5.4 数据视图（谁拥有、存哪、活多久） | 285 | ok |
| `docs/architecture.md` | `§5.5.2` | 5.5.2 资产管线（预栅格化 1bpp） | 320 | ok |
| `docs/architecture.md` | `§5.5.5` | 5.5.5 OpenClaw prompt 承载与版本化（静态 / 动态两件） | 341 | ok |
| `docs/architecture.md` | `§12` | 12. 变更记录 | 563 | ok |
| `docs/decisions/ADR.md` | `ADR-001` | ADR-001 · 版本化部署制品的接线不变式：渲染面 == 声明面 == 被测面，且守卫必须版本无关 | 11 | ok |
| `docs/decisions/ADR.md` | `ADR-020` | ADR-020 · 预置奖励目标分值 = 代码内出厂种子 + state 内稀疏覆盖；改值零分录、只 bump revision；覆盖不入端云契约 | 170 | ok |
| `docs/decisions/ADR.md` | `ADR-021` | ADR-021 · 目标与兑换门禁解绑：`redeem_points` 退役，任意名目任意金额的减分统一由 `deduct_points` 承载 | 179 | ok |
| `docs/DEV-GOVERNANCE.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.design.md` | `§10` | 10. 前置批 261124 实现面分档（本批的 merge-order 前置） | 406 | ok |
| `delivery/taskpackages/261128-pfd-cloud-deduct/plan.md` | `跨包事实与共享冻结面约束` | 跨包事实与共享冻结面约束（含跨切片边角） | 48 | ok |
| `.claude/references/task-intake-and-slicing.md` | — | 无锚点（整文件） | — | bare |
| `.claude/references/change-triage.md` | — | 无锚点（整文件） | — | bare |

## ①b · story 语义权威（S-Fx.y 整节照录 · machine-derived 投影）

### S-F6.5 · 源 = `docs/requirements.md` 节首行 :765 · 本包声明 AC 粒度回引：`S-F6.5-AC1`、`S-F6.5-AC3`、`S-F6.5-AC4`、`S-F6.5-AC5`

> **语义权威仍在 requirements 现文**；本段为脚本只读投影（整节照录、不改写不蒸馏），requirements 变更后重跑本脚本刷新。

```markdown
##### S-F6.5 · 奖励场景与激活目标配置（本批新增）

> 作为家长，我希望从常用奖励场景里挑一个设为当前目标、随时调整预置奖励的分值、也能自定义新奖励，以便目标跟着孩子的情况走。

**验收标准**
- AC1（预置场景库，human 2026-11-03 拍板第一版，2026-11-24 改游乐场分值为 100）：Given 出厂状态，When 看场景库，Then 预置四项 = 巧克力 20 分 / 看电影 30 分 / **游乐场 100 分（出厂默认激活）** / 礼物 50 分，每场景 = 奖励名 + 目标分值 + 场景美术；出厂默认激活保证单页进行中恒有目标、不存在「暂无目标」页面态。四项出厂默认分值只是初始种子——此后家长按需改值走家长通道配置（AC5），属正常使用、不构成需求变更。
- AC2（自定义奖励，OQ-3）：Given 家长经 QQ 新增自定义奖励（奖励名 + 目标分值），When 分值为 5–200 的正整数，Then 入库、可激活；自定义场景在进度线上用**通用标记图**（不做逐个定制美术）；When 分值出界，Then 按 S-F6.4 AC4 一次性报错说明允许范围。
- AC3（切换，唯一激活）：Given 家长经 QQ 设置/切换激活目标，When 生效，Then 同一时刻只有一个激活目标，设备端进度线场景标与刻度随之更新——分值刻度随激活目标伸缩（激活 60 分目标时刻度画到 60）；**设备端不设目标**（目标设置只走 QQ 家长通道）。
- AC4（删除，OQ-2）：Given 家长要求删除某场景，When 它是预置场景，Then 不可删除；When 它是自定义奖励且非当前激活目标，Then 删除生效；When 它正在激活中，Then **禁止直接删除**、回复须先切换到其他目标再删。
- AC5（预置分值可配置，human 2026-11-24 拍板）：Given 家长经 QQ 要求修改某一预置奖励的分值（如「把游乐场改成 120 分」），When 说清奖励名 + 新分值且新分值为 5–200 的正整数，Then 该预置项分值更新，名称、场景美术与预置数量固定不变，预置项仍不可删除；修改本身不产生分录、不改余额；When 它是当前激活目标，Then 设备端进度线刻度随新分值更新（沿用 AC3 刻度伸缩语义）。Given 新分值出界或说不清改哪个奖励/改成多少，When 提交，Then 按 S-F6.4 AC4 一次性报错说明允许范围与正确说法、不执行。

**线框**：无（设置走 QQ 家长通道，无板端设置页；场景标与刻度显示归 WF-F6-01 进度线）。
**补充规则**：预置清单 = human 2026-11-03 拍板第一版（四项出厂分值 巧克力 20 / 看电影 30 / 游乐场 100 / 礼物 50，2026-11-24 定稿）；**预置项只有分值可配置**，区间与自定义奖励同尺 = 5–200 正整数（OQ-3 裁定），名称、场景美术与预置数量固定、不可改不可删；改值不产生分录、不改余额，改值后激活目标的进度线刻度随新分值更新；可配性不改变「预置不可删」（AC4）与「唯一激活」（AC3）两条既有规则，也不改变「设备端不设目标、配置只走 QQ 家长通道」；预置场景美术出厂自带、自定义用通用标记图（资产登记归架构面）。埋点 = 无。
**锚**：UI = 无（板端无设置 UI；场景标显示归 WF-F6-01） ｜ 支撑 = arch §5.1（服务端组件，云）
**可行性**：🟡（云端目标配置与既有资产管线可承载，预置/自定义/唯一激活规则须确定性校验及切目标联动验收）

---
```

### S-F6.4 · 源 = `docs/requirements.md` 节首行 :748 · 本包声明 AC 粒度回引：`S-F6.4-AC4`、`S-F6.4-AC5`、`S-F6.4-AC6`

> **语义权威仍在 requirements 现文**；本段为脚本只读投影（整节照录、不改写不蒸馏），requirements 变更后重跑本脚本刷新。

```markdown
##### S-F6.4 · QQ 家长记账与更正（本批新增）

> 作为家长，我希望在 QQ 里就能给孩子加扣积分、查账、删除误记、调整预置奖励分值，以便随时掌握和更正孩子的账本。

**验收标准**
- AC1（记账同构）：Given 家长在 QQ 说（如「给小伴加 3 分，今天老师表扬了」），When 消息收到，Then 解析后记账——账面规则与设备语音完全同构（human 拍板「与语音同规则」）：加任意分 + 事由；**扣分同 S-F6.3 规则**（任意金额任意名目、单笔不超过当前余额、事由必填、同一次扣分不重复扣）；**QQ 侧不设确认弹窗**（家长消息本身即确认，一次性可判见 AC4）。
- AC2（查账）：Given 家长询问当前余额、激活目标或最近记录，When 发问，Then 回答账本真实状态。
- AC3（删除）：Given 家长要求删除某条记录，When 定位明确（如「删掉刚才那条加 3 分」类稳定指认），Then 该分录删除、余额重算；When 定位含糊或指认不上，Then 用普通文字回复说明可用的定位方式、不进入追问卡死。
- AC4（一次性可判，硬约束）：Given 家长消息含糊或格式错误，When 无法唯一理解，Then 用普通文字回复说明正确说法——每条消息独立可执行或独立报错，**QQ 命令不依赖多轮澄清问答**（措辞面归实现）。
- AC5（推送不抢前台）：Given QQ 通道到账（加分/扣分/切目标/删除/改预置分值），When 设备正在其他页，Then 只更新数据、不抢前台；When 积分本页在屏，Then 原地刷新余额与进度线。
- AC6（修改预置奖励分值，human 2026-11-24 拍板）：Given 家长在 QQ 说「把游乐场改成 120 分」，When 说清奖励名 + 新分值且新分值为 5–200 的正整数，Then 执行修改并回复结果（规则见 S-F6.5 AC5）；When 说不清改哪个奖励或改成多少，Then 用普通文字一次性报错、不追问；When 新分值出界，Then 一次性报错说明允许范围、不执行。

**线框**：无（QQ 侧无设备 UI；设备侧显示落点 = WF-F6-01 原地刷新）。
**补充规则**：通道 = 家长主通道 QQ（S-F1.5 先例同型）；**扣分对所有通道开放、护栏一致**（任意金额任意名目、单笔不超过当前余额 + 事由必填）；**QQ 侧不设确认弹窗**（家长消息本身即确认）；「一次性可判 + 普通文字错误回复」为硬设计约束（QQ 侧歧义命令宁可报错重来、不挂起等补充——多轮澄清不可依赖），具体回复格式归实现；修改预置奖励分值同样守「一次性可判」——说清奖励名 + 新分值才执行，歧义与越界均一次性普通文本报错、不追问。埋点 = 无。
**锚**：UI = 无（QQ 侧无板端 UI） ｜ 支撑 = arch §5.1（服务端组件·家长通道，云）
**可行性**：🟡（QQ 与 front 在线推送先例可复用，须新 skill 共用单一 writer 并实证一次性报错和不抢前台）
```

### S-F6.1 · 源 = `docs/requirements.md` 节首行 :698 · 本包声明 AC 粒度回引：`S-F6.1-AC2`

> **语义权威仍在 requirements 现文**；本段为脚本只读投影（整节照录、不改写不蒸馏），requirements 变更后重跑本脚本刷新。

```markdown
##### S-F6.1 · 看积分进度与最近记录（本批新增）

> 作为孩子，我希望翻开积分本一眼看到我的余额、激活目标在哪、最近几笔得分，以便知道离奖励还有多远。

**验收标准**
- AC1：Given 翻到 P3 星星积分本，When 看屏，Then 顶部 = 页名 + 当前积分（金币内嵌五角星符号 + 数字），下部 = 最近三条积分记录（每条 = 分值 + 原因 + 日期）+ 「详细」入口（KEY 双击进详细账本，屏上提示承载双击口令）；页点 4 点、第 3 实心。本页**单页进行中**——始终是同一个账本页，不设「已达成待兑现」「暂无目标自由积累」独立状态页（human 裁收敛）。
- AC2：Given 激活目标场景（出厂默认 = 游乐场 100 分），When 看中部进度线，Then 起点、分值刻度与激活目标的场景标（画在激活目标的分值位）一并显示，小伴标志放在线上代表当前余额位置，已走过的部分为实线、未走到为虚线；超激活目标时实线与小伴越过场景标继续延伸、页面结构不变；不放「再得 N 分就能去游乐场」一类解释文案。分值刻度随激活目标伸缩（见 S-F6.5 AC3）。
- AC3：Given **任何余额变动发生（加分 / 扣分）**，When 回到本页，Then 按新余额重画进度线（小伴位置与实线长度随之变化，如 70 − 5 = 65，小伴回到 65 的位置）——进度线是**储蓄激励的可视化，不是兑换资格门**：孩子随时可以花掉积分，花掉后小伴后退、离目标更远，这条语义即「够不够兑换只是位置关系」的现行体现。
- AC4（空态两态，S-F1.1/S-F2.1 先例同型）：Given 账本数据已送达且确无分录（新账本），When 看本页，Then 余额如实显示 0、最近记录区显示空态话术；Given 账本数据未达（未收到数据），When 看本页，Then 余额与记录区**不显示数字**（未知显数会误导）、屏显「积分数据还在路上，等一等再来看」类话术——**纯等待口径、不暗示故障或打不开**（human 2026-11-03 终拍裁定），数据到达后本页刷新为正常显示——两态判据落在「有无账本数据」而非「断网与否」；话术逐字归文案单源/设计稿、与无内容空态话术保持可区分。
- AC5（负余额显示，OQ-1）：Given 删除重算后余额为负（仅删除重算路径可为负，见 S-F6.2 AC4），When 看本页，Then 余额数字如实显示负值、不藏数；负余额下进度线的画法（小伴位置、实线虚线走向）留设计稿/线框迭代，本 AC 只钉「负数可见」；扣分不得使余额为负（S-F6.3 AC3）。
- AC6：Given 本页任意时刻，When 孩子看屏，Then 常驻语音入口提示照常在位（S-F2.1 AC3 先例同型，如「说『加5分』就能记账」「说『兑换铅笔扣五分』就能扣」类，措辞归文案单源/设计稿）；键帽「问一问 / 下一页」按 §2.3 本页行。Given 孩子说「打开积分本」，When 设备收到，Then 切到本页。

**线框**：WF-F6-01（实存；视觉权威 = showme 线框 + 本批 uiux-author 在途产物）。
**补充规则**：数据口径 = 余额是全部账本分录的计算结果，由云端算好、设备只显示权威值（账本云端为唯一真相源，回引 NFR-OFF-1）；积分页数据在设备启动后经恢复性推送补齐（S-F1.2/S-F2.1 冷启动恢复先例同型：只填数据不抢前台、本页在屏时原地刷新——机制归架构面，本 story 钉「重启后翻到积分页能看到权威余额与记录」）。金币符号与故事星星的视觉区分原则见 §4。埋点 = 无。
**锚**：UI = `points-home`（新增，随批 261103-star-points-story-cover 在途） ｜ 支撑 = arch §5.5.4（UI 演出，板）、§5.1（front 组件，云）
**可行性**：🟡（积分主页可复用 display、恢复推送与 1bpp 资产管线，新账本 view 及空态/负余额形状须随契约和 K0/K2 实证）
```


## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

| 对端文件 | symbol | 行号区间（生成时点） | 其余命中行 |
|---|---|---|---|
| `firmware/main/display/points_page.c` | `kidpal_points_scale_x` | :1203-1215 | — |
| `firmware/main/display/points_page.c` | `kidpal_points_progress` | :941-962 | 942 |
| `firmware/main/display/kidpal_render_node.cc` | `rn_points_line_x` | :1073-1088 | 1108, 1151 |
| `server/gateway/front/front_app.py` | `_build_points_ctx_summary` | :918-931 | 1552 |

上述对端解析器源码 = **本包必读输入**：跨端 wire 形状断言须对照对端实际接受什么来钉（数字 id vs 字符串 id、未知 type 处理、字段是否字符串化），不得按本侧契约想象。

## ③ 先例（同 subsystem 已 merged 包，封顶 3 个，按 changeId 日期前缀倒序）

（无同 subsystem 的已 merged 先例包）

## ④ 清单外阅读申报（超读是常态动作，不申报才是问题）

交付报告须原样带下表回传。清单外阅读**允许**；空表 = 本次未超读。planner 据非空表落一条 `over-scan` friction（advisory 记账，绝不当门）。

| 清单外文件 | 原因（一句话） |
|---|---|
| （无） | — |

## ⑤ 跨包承接面（上游登记的、**承接包 = 本包**的跨包行为）

`none` —— 两写面（包面 `taskpackage.json` / workstream `decision-coverage.json`）中无「承接包 = 本包」的登记。

`none` 是**结论**、不是省略：若你确信本包该承接某项跨包行为而上游未登记，写进 ④ 超读申报段并回报 planner（那正是本路要消的那类缝）。

## ⑥ 非阻断 advisory 明细（终端只打汇总；此处保留定位）

- **info · whole-document** · ref=`delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md`：Markdown 整文件引用（不自动猜章节）：delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md
- **info · whole-document** · ref=`delivery/review/261125-arch-review-preset-points-config/architect-landing-summary.md`：Markdown 整文件引用（不自动猜章节）：delivery/review/261125-arch-review-preset-points-config/architect-landing-summary.md
- **info · whole-document** · ref=`delivery/review/261125-arch-review-preset-points-config/landing-verdict.md`：Markdown 整文件引用（不自动猜章节）：delivery/review/261125-arch-review-preset-points-config/landing-verdict.md
- **info · whole-document** · ref=`delivery/taskpackages/261124-preset-points-config/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261124-preset-points-config/plan.md
- **info · whole-document** · ref=`delivery/intake/261124-preset-points-config.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261124-preset-points-config.md
- **info · whole-document** · ref=`delivery/intake/261128-points-freeform-deduct.design.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261128-points-freeform-deduct.design.md
- **info · whole-document** · ref=`docs/requirements.md`：Markdown 整文件引用（不自动猜章节）：docs/requirements.md
- **info · whole-document** · ref=`docs/architecture.md`：Markdown 整文件引用（不自动猜章节）：docs/architecture.md
- **info · whole-document** · ref=`docs/contracts/interface-contract.md`：Markdown 整文件引用（不自动猜章节）：docs/contracts/interface-contract.md
- **info · whole-document** · ref=`docs/decisions/ADR.md`：Markdown 整文件引用（不自动猜章节）：docs/decisions/ADR.md
- **info · whole-document** · ref=`docs/debt/requirement/REQ-261126-custom-target-points-edit.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/requirement/REQ-261126-custom-target-points-edit.md
- **info · whole-document** · ref=`docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md`：Markdown 整文件引用（不自动猜章节）：docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md
- **info · whole-document** · ref=`docs/DEV-GOVERNANCE.md`：Markdown 整文件引用（不自动猜章节）：docs/DEV-GOVERNANCE.md
- **info · whole-document** · ref=`.claude/references/task-intake-and-slicing.md`：Markdown 整文件引用（不自动猜章节）：.claude/references/task-intake-and-slicing.md
- **info · whole-document** · ref=`.claude/references/change-triage.md`：Markdown 整文件引用（不自动猜章节）：.claude/references/change-triage.md

