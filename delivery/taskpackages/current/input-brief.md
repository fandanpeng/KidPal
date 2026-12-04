# input-brief · 261128-pfd-device-confirm

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-02T02:31:54.713Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261128-pfd-device-confirm/taskpackage.json` · subsystem: firmware：display/points_page 覆盖层子态与 shape 校验 + view_router 第 10 view + keybar 三槽键帽与页点消失 + kidpal_render_node 覆盖层演出与回落路径 + mcp_server 手势分派 + protocols 上行发送缝 + host 验收登记 · rigor: full

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | `§1.3` | 1.3 各 view 类型定义 | 44 | ok |
| `docs/contracts/interface-contract.md` | `⑦` | ⑦ `points_home` —— P3 星星积分本主页（2026-11-04 新增，`261103-star-points-story-cover`） | 165 | ok |
| `docs/contracts/interface-contract.md` | `⑨` | ⑨ `points_confirm` —— P3 扣分确认覆盖层（2026-11-28 新增，`261128-points-freeform-deduct`） | 231 | ok |
| `docs/contracts/interface-contract.md` | `§1.5` | 1.5 网关的职责（薄，零自研业务逻辑红线不变） | 268 | ok |
| `docs/contracts/interface-contract.md` | `§四` | 四、端云协议剖面（小智协议消息子集，2026-09-03 新增，方向 B） | 359 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/261128-points-freeform-deduct/review.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/261128-points-freeform-deduct/roadmap.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261128-pfd-device-confirm/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261128-pfd-cloud-deduct/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.design.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | — | 无锚点（整文件） | — | bare |
| `docs/architecture.md` | — | 无锚点（整文件） | — | bare |
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `docs/decisions/ADR.md` | — | 无锚点（整文件） | — | bare |
| `docs/ui/UIUX-DESIGN-BRIEF.md` | — | 无锚点（整文件） | — | bare |
| `docs/ui/UI-DESIGN-VERSIONS.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | `§2.3` | 2.3 按键手势（3 键，无触摸；本节为权威键位定义） | 131 | ok |
| `docs/requirements.md` | `F6` | F6 星星积分本（本批新增） | 641 | ok |
| `docs/requirements.md` | `S-F6.3` | S-F6.3 · 设备语音记账与扣分（本批新增） | 731 | ok |
| `docs/requirements.md` | `NFR-PERF-4` | NFR-PERF-4 · 记账反馈时延（本批新增） | 858 | ok |
| `docs/requirements.md` | `NFR-OFF-1` | NFR-OFF-1 · 离线边界 | 838 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§2` | 2. 现在在哪（现状与差距 + 问题与根因） | 44 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `现状与差距` | 现状与差距 | 46 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `问题与根因` | 问题与根因 | 67 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§3.1` | 3.1 方案空间与裁定 | 87 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§3.2` | 3.2 human 取舍点（OQ）与裁定 | 110 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§3.3` | 3.3 非目标（防 scope creep） | 129 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§3.4` | 3.4 逃生门申报 | 144 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§3.5` | 3.5 `redeem` census 的处置授权与 W1 的交付义务 | 155 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§4` | 4. 拆包预判（意图提示，非权威） | 179 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§5` | 5. workstream 收口标准 | 206 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§6` | 6. 留根清单 | 228 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/review.md` | `A. 上游三面落地后的实读校准` | A. 上游三面落地后的实读校准（设计稿是落地前写的，本节记出入） | 9 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/review.md` | `F. findings` | F. findings（实质单轮 review） | 62 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/review.md` | `architect sign-off` | architect sign-off | 79 | ok |
| `docs/architecture.md` | `§4` | 4. 质量属性 → 架构对策映射（需求↔架构接缝） | 144 | ok |
| `docs/architecture.md` | `§5.1.1` | 5.1.1 设备端组件（firmware/main/） | 171 | ok |
| `docs/architecture.md` | `§5.2` | 5.2 运行视图（关键场景端到端） | 219 | ok |
| `docs/architecture.md` | `§5.3.3` | 5.3.3 运维面 | 274 | ok |
| `docs/architecture.md` | `§5.4` | 5.4 数据视图（谁拥有、存哪、活多久） | 285 | ok |
| `docs/architecture.md` | `§5.5.4` | 5.5.4 UI 演出与现状 | 332 | ok |
| `docs/architecture.md` | `§6.5` | 6.5 幂等与一致性 | 394 | ok |
| `docs/contracts/interface-contract.md` | `§1.4` | 1.4 控制类指令（OpenClaw 判意图或 front 检出后下发） | 247 | ok |
| `docs/decisions/ADR.md` | `ADR-021` | ADR-021 · 目标与兑换门禁解绑：`redeem_points` 退役，任意名目任意金额的减分统一由 `deduct_points` 承载 | 179 | ok |
| `docs/decisions/ADR.md` | `ADR-022` | ADR-022 · 扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」的写确认环；新增 `points_confirm` view 与 `kidpal_points_confirm` 上行消息 | 187 | ok |
| `docs/ui/UIUX-DESIGN-BRIEF.md` | `§9` | 9. 出图规格单：扣分确认覆盖层 `points-deduct-confirm`（随批 `261128-points-freeform-deduct`，对齐 requirements.md updating v1.73；**本批不出图**） | 270 | ok |
| `docs/ui/UIUX-DESIGN-BRIEF.md` | `§9.2` | 9.2 版面区块与坐标（能复用 `points-delete-confirm` 同名区块即复用，不新造几何） | 282 | ok |
| `docs/ui/UIUX-DESIGN-BRIEF.md` | `§9.4` | 9.4 键帽三槽文案（键名不上屏、帽内直写动作） | 306 | ok |

## ①b · story 语义权威（S-Fx.y 整节照录 · machine-derived 投影）

### S-F6.1 · 源 = `docs/requirements.md` 节首行 :698 · 本包声明 AC 粒度回引：`S-F6.1-AC1`、`S-F6.1-AC2`、`S-F6.1-AC3`、`S-F6.1-AC5`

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

### S-F6.2 · 源 = `docs/requirements.md` 节首行 :715 · 本包声明 AC 粒度回引：`S-F6.2-AC1`、`S-F6.2-AC3`、`S-F6.2-AC4`

> **语义权威仍在 requirements 现文**；本段为脚本只读投影（整节照录、不改写不蒸馏），requirements 变更后重跑本脚本刷新。

```markdown
##### S-F6.2 · 浏览详细账本与删除误记（本批新增）

> 作为孩子，我希望翻完整账本看每一笔加扣分的来龙去脉、记错了还能删掉那笔，以便账本始终诚实、余额算得清。

**验收标准**
- AC1：Given 在积分主页 KEY 双击（或说「打开详细账本」），When 进详细账本，Then 完整账本列表 = 时间倒序全量分录，形态与故事列表一致（分屏浏览、选中行带边框、「第 x 屏 · 共 y 屏」）；**全量可及**——任意历史分录都能翻到（分页形状由架构面钉，需求只锁「全量可及」）；页内按键与故事列表同型（§2.3）：BOOT 浏览/跳屏、BOOT 长按进删除确认、KEY 短按开语音会话（积分语境，带账本上下文）、KEY 长按回积分主页。
- AC2（分录单行呈现，human 2026-11-03 终拍裁定）：Given 浏览分录，When 看每条，Then **每条分录单行呈现 = 分值 + 变动前→变动后余额 + 原因 + 日期**（加分与扣分分录统一此形状，如「+3 18→21 主动洗碗 今天」「−100 142→42 兑换游乐场 11月3日」「−5 65→60 兑换铅笔 今天」）；扣分分录的兑换名目在原因位承载、来龙去脉（换什么、动了多少、从多少到多少）单行可读；箭头字形与紧凑写法归设计稿/实现，需求钉「单行、变动前后余额紧跟分值、不再两行显示」。
- AC3：Given 选中某条分录按 BOOT 长按，When 删除确认弹出，Then 整屏覆盖弹窗（**复用 WF-F2-05 同族**：大字「删掉这条？」+ 待删分录，页点消失同覆盖层口径）：KEY 短按 = 确认删除、BOOT 任一手势 = 取消回账本、10 秒无操作静默取消；其余手势不响应。
- AC4（删除重算与负余额，OQ-1）：Given 确认删除某条分录，When 删除生效，Then 余额立即重算并刷新显示与进度线（如误加 50 分删掉后余额回到删除前的值）；**删除重算允许负余额**（如加 100 → 扣 100 → 删那笔 +100，余额 −100）——负余额只出现在删除重算路径；**扣分单笔不得超过当前余额**（S-F6.3 AC3），扣分不会把余额扣成负。
- AC5（断网）：Given 设备断网，When 尝试删除，Then 给可见失败提示、不本地假删——账本一切写入只走云端（回引 NFR-OFF-1）。

**线框**：WF-F6-02（详细账本列表，与 WF-F2-01 同型）+ WF-F2-05 同族复用声明（删除确认弹窗不另画新框）。
**补充规则**：数据口径 = 删除 = 云端账本移除该分录并重算（设备不承载账本写入，回引 NFR-OFF-1）；删除后其余分录保留不清零；删除生效后经云端刷新设备显示（余额、进度线、账本列表一并更新）。「全量可及」为需求语义，分页/窗口形状权威归架构与契约面（不照搬故事列表最近窗口的措辞）。埋点 = 无。
**锚**：UI = `points-ledger`（新增，随批 261103-star-points-story-cover 在途） ｜ 支撑 = arch §5.5.4（UI 演出，板）、§5.1（front 组件，云）
**可行性**：🟡（故事列表与删除确认可复用，完整账本须新增分页/删除协议及云端重算，不能沿用 16 条窗口）
```

### S-F6.3 · 源 = `docs/requirements.md` 节首行 :731 · 本包声明 AC 粒度回引：`S-F6.3-AC1`、`S-F6.3-AC4`、`S-F6.3-AC6`

> **语义权威仍在 requirements 现文**；本段为脚本只读投影（整节照录、不改写不蒸馏），requirements 变更后重跑本脚本刷新。

```markdown
##### S-F6.3 · 设备语音记账与扣分（本批新增）

> 作为孩子，我希望直接跟小伴说「我今天扫地了，加5分」就能记账、想换什么说一声就扣、攒着的目标还在，以便不等家长操作也能自己攒积分、自己花积分。

**验收标准**
- AC1（记账句式门槛，human 2026-11-03 拍板）：Given 孩子对设备说话，When 语句是**明确完整的记账句式**——事由 + 动作词（加/扣）+ 分值（如「我今天扫地了，加5分」「兑换铅笔扣五分」），Then 触发记账；动作词「扣」一律是扣分——「扣 N 分」= 按 N 分从余额里扣、兑换什么名目写在事由位（如「我们今天去游乐场了，扣100分」= 事由「兑换游乐场」、扣 100 分），不再有「只认目标分值」的兑换动作；When 只提事件、不带分值动作（如随口说「我们去游乐场了」），Then **不触发**记账、走普通对话、不落任何账；When 有事由与动作但缺分值（如只说「扣一下」），Then 不产生记账动作、小伴用口语引导孩子补上分值再说（如「要扣几分呀」——设备语音侧不受 QQ「一次性可判」的硬约束）。
- AC2（加分）：Given 完整加分句，When 说出，Then 立即记账（加分任意金额 + 事由，自报即到账——设备不区分说话的是家长还是孩子），并自动跳转积分本页展示新余额。
- AC3（扣分护栏，human 2026-11-27 拍板「任意金额、任意名目」）：Given 孩子的扣分句（事由 + 扣 + 分值），When 单笔分值 ≤ 当前余额，Then 进入扣分确认（按 AC4 落账）——**不分目标、不要求等于任何目标分值**：目标 100 说「扣20分」照扣，目标 50 说「扣40分」照扣；When 单笔分值 > 当前余额（如余额只有 3 分却说「扣5分」），Then 不落账，小伴温和说明「只有 N 分」（如实报当前余额、不说教）；When 缺事由，Then 不落账，小伴温和说明要扣什么、请孩子补上名目。以上任何拒绝都必须**说出来、不得静默**——孩子说得出话，就一定要听到一句如实的回应。
- AC4（扣分即时生效 + 设备端确认，human 2026-11-27 拍板）：Given 扣分句通过 AC3 护栏，When 设备收到，Then **先弹整屏确认弹窗**（WF-F6-03 同族：显示扣几分、事由、扣后余额；覆盖在孩子当前所在页之上、不先跳页），KEY 短按 = 确认扣分（落账即时生效、产生一条负向分录，分录形状同 S-F6.2 AC2 单行口径：兑换名目住原因位、分值 + 变动前后余额 + 日期；事后跳积分本页展示新余额，与 AC2 加分行为对齐）；BOOT 任一手势 = 取消、10 秒无操作 = 静默取消——取消与超时都**不落账、不跳页、给小伴一句轻回应**（如「那这次不扣啦」），停留原页。扣分由孩子说了算，不设「真实兑现后才扣」的前提；确认 / 取消 / 超时后覆盖层关闭，**落点分两支**——确认分支跳积分本页展示新余额（本条前段），取消与超时分支回**发起时的当前页**；两支都不得强行恢复播报态、更不得回落首页（语音轮按既有会话结束规则收口）。
- AC5（短窗去重，human 拍板）：Given 短时间内（起步 10 分钟、真机调优定数——验收经注入时间覆盖）分值相同且事由相近的重复记账句，When 再次说出，Then 不记第二条、友好回应「这条刚才记过啦」并跳积分本页；扣分侧「同一次扣分不重复扣」同此。
- AC6（断网）：Given 断网，When 语音记账/扣分，Then 失败给可见安抚（「现在联系不上账本，等会儿再试」类，措辞归文案单源/设计稿），**不本地暂存补记**（回引 NFR-OFF-1）；扣分要经云端、断网时确认弹窗弹不出来，同样按失败安抚收口。

**线框**：无专属页——语音记账/扣分 = 会话态复用共享底座（WF-B-01/02/03）；扣分确认 = WF-F6-03（复用 WF-F2-05 同族，不另画新框）；记账/扣分成功跳转落点 = WF-F6-01。
**补充规则**：在积分本页（主页/详细账本）发起的会话带**积分语境**（浏览账本时问「我为什么得了3分」最顺手）——语境信号的技术载体与取值归架构/契约面，本 story 只钉意图。记账句式门槛以 human 2026-11-03 拍板为准（讨论前文「我们去完游乐场啦」类不完整句按门槛不落账，正负两类都进验收）。**扣分确认覆盖层（本批钉）**：确认弹窗是整屏覆盖层、压在语音轮演出之上（页点消失、BOOT 不翻页，与提醒弹窗同族）；弹窗出现的同时小伴口头报确认提示语，这句提示语由设备按账本权威结果播报、不由对话回复的文字承载——避免「回复已经说扣好啦、而弹窗还没确认」两层打架。**收口口径**：孩子处置（确认 / 取消 / 超时）后覆盖层关闭，语音轮按既有会话结束规则回落原页——不强行恢复播报态、更不回落首页。第一版边界（本批改判）：**惩罚性扣分本批做**（任意金额任意名目，护栏见 AC3、确认见 AC4）；**语音删除仍不做**——删除只走设备按键（S-F6.2）与 QQ（S-F6.4）；**加分护栏（单笔分值上限）仍不做**——加分仍任意金额自报即到账（AC2）。埋点 = 无。
**锚**：UI = 共享底座（语音轮三态） ｜ 支撑 = arch §5.1（front 组件，云）、§5.2（运行场景，云）
**可行性**：🟡（语音链路已有，薄意图→确定性账本→权威推送路径可行；两处待真机实证 = 「扣」字判据边界（任意名目塌缩为扣分）只有提示语面纪律承载、无机械闸兜住，与扣分确认往返（弹窗 → 按键 → 设备回执 → 落账 → 屏上余额变化）的真机往返时序；句式门槛、短窗去重与扣分护栏仍须 K0/真机验收）
```


## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

| 类别 | 路径 |
|---|---|
| designRefs | `docs/ui/V9/points-delete-confirm.png` |
| designRefs | `docs/ui/V9/points-home.png` |
| designRefs | `docs/ui/V9/points-ledger.png` |
| sharedUiRefs | `docs/ui/kidpal-ui-design-v9.html` |
| sharedUiRefs | `docs/ui/UIUX-DESIGN-BRIEF.md` |
| sharedUiRefs | `docs/ui/UI-DESIGN-VERSIONS.md` |

页级 PNG（400×300）= **布局坐标定位权威**：layout 常量按图定，文字线框仅口径补充。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

| 对端文件 | symbol | 行号区间（生成时点） | 其余命中行 |
|---|---|---|---|
| `server/gateway/display_schema.py` | `POINTS_SOURCE_GATED_VIEWS` | :281-286 | — |
| `server/gateway/front/front_app.py` | `_consume_points_intent` | :1284-1288 | 2345 |
| `server/gateway/front/front_app.py` | `_push_display_payload` | :803-813 | 928, 1035, 1170, 1241, 1368, 1616, 1620, 1694, 1868 |
| `server/gateway/points.py` | `read_state` | :474-475 | 1281, 1444, 1520, 1548, 1587, 1624, 1665 |

上述对端解析器源码 = **本包必读输入**：跨端 wire 形状断言须对照对端实际接受什么来钉（数字 id vs 字符串 id、未知 type 处理、字段是否字符串化），不得按本侧契约想象。

## ③ 先例（同 subsystem 已 merged 包，封顶 3 个，按 changeId 日期前缀倒序）

（无同 subsystem 的已 merged 先例包）

## ④ 清单外阅读申报（超读是常态动作，不申报才是问题）

交付报告须原样带下表回传。清单外阅读**允许**；空表 = 本次未超读。planner 据非空表落一条 `over-scan` friction（advisory 记账，绝不当门）。

| 清单外文件 | 原因（一句话） |
|---|---|
| （无） | — |

## ⑤ 跨包承接面（上游登记的、**承接包 = 本包**的跨包行为）

| 来源 | 行为 | 语义 owner | 承接包（`carriedBy ?? owner`） | note |
|---|---|---|---|---|
| `package:261128-pfd-cloud-deduct` | 确认环真机往返端到端取证与 workstream 收口轮 | `261128-pfd-device-confirm` | `261128-pfd-device-confirm` | PROPOSAL §5 收口轮 owner = W2（结构性：其真机取证必然要求 W1 已 live）。移交判据 = 本包 merged + 云端已部署 live + prompt 四面已同窗铺放且 md5 核验通过；本包不得声称任何孩子可见结果，其验收基于假设备 WS 夹具。 |
| `workstream:261128-points-freeform-deduct` | 确认环真机往返端到端取证与 workstream 收口轮 | `261128-pfd-device-confirm` | `261128-pfd-device-confirm` | PROPOSAL §5 收口轮 owner = W2（结构性：其真机取证必然要求 W1 已 live）。移交判据 = 本包 merged + 云端已部署 live + prompt 四面已同窗铺放且 md5 核验通过；本包不得声称任何孩子可见结果，其验收基于假设备 WS 夹具。 |
| `workstream:261128-points-freeform-deduct` | 确认环真机往返端到端取证与 workstream 收口轮（八项） | `261128-pfd-device-confirm` | `261128-pfd-device-confirm` | PROPOSAL §5 结构性归属：本包真机取证必然要求 W1 已 live，故收口轮 owner 不是指派而是结构决定。移交判据 = W1 merged + 云端已部署 live + prompt 四面已同窗铺放并核验；证据形态 = 消费端可观测（屏上余额与账本分录变化），不接受生产者自证。 |
| `workstream:261128-points-freeform-deduct` | points_confirm / kidpal_points_confirm 的 wire 形状与 pending 语义 | `261128-pfd-cloud-deduct` | `261128-pfd-device-confirm` | wire 权威 = 已 frozen 的契约 §1.3⑨（:231-240）与 §四（:375），两包都只读消费、都不得改 docs/contracts/**。本包发现形状或语义缺口 → 停，走 PROPOSAL §3.4 逃生门第 1 条（/arch-change + architect-reviewer 四分类），Pod 内不自裁。command_id 由 front 建立、设备原样回传不解析不改造。 |
| `workstream:261128-points-freeform-deduct` | 上行帧丢失时的确认环兜底（front pending 10 秒超时 vs 设备侧重发） | `261128-pfd-cloud-deduct` | `261128-pfd-device-confirm` | 跨切片边角：孩子按了 KEY 但上行帧丢失 → front pending 10 秒超时 → 不落账 → 孩子「确认了却什么都没发生」。删除族已有重发/对账先例（points_page.h:184-186 KPTS_DELETE_RESEND_MS 5000 / KPTS_DELETE_RESEND_MAX 3、:191 kidpal_points_delete_reconcile_hit，实现在 points_page.c:1021-1050）。确认环是否需要同款重发由本包的 acceptance-author 依 frozen 契约 §四裁定；若需要则属包内实现（契约未禁重发），若不需要则以 front 超时语音说明为唯一兜底并在验收里显式记为 accepted residual。不得为此扩契约、不得在设备侧自行决定「超时即确认」。 |
| `workstream:261128-points-freeform-deduct` | R2 回归 canary：语音轮结束回落原页（commit 32534a67 不得回退） | `261128-pfd-device-confirm` | `261128-pfd-device-confirm` | 该修复与本批确认环收口共用 kidpal_render_node_voice_end 的回落路径（story_page.h:402 逐字点名消费点），requirements v1.73 的 S-F6.3 AC4 与补充规则已把它写成需求约束。既有冻结承载 = record_session_repair.acceptance.c 的 seam [R5] kidpal_story_render_page_state；本包不修改该文件，新 canary（扣分取消后必须回原页）作为 additive 断言落本包新验收件，真机轮实跑一次（从 P2 发起扣分 → 取消 → 必须回 P2）。 |
| `workstream:261128-points-freeform-deduct` | redeem 退役：固件侧两处 C 类注释与一条活负锚 | `261128-pfd-device-confirm` | `261128-pfd-device-confirm` | points_page.h:41（delta 语义注记）与 view_router.c:97（失效契约指针）是 F-05 补出的两处、两份上游 census 都缺席；points_spike.acceptance.c:693-694 是 F-06 的活负锚（不得当 A 类删）。prompt 四面与 server/** 的退役归 W1，本包不得写入。 |

上述条目 = **本包承接的跨包行为**（上游起包期 / 拆包期登记）。验收面须覆盖它们，或在本包 review-packet 的「未覆盖面申报」段写明去向（`dev-loop.md`「### 合并门 Review Packet」）。

## ⑥ 非阻断 advisory 明细（终端只打汇总；此处保留定位）

- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md
- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/review.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/review.md
- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/roadmap.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/roadmap.md
- **info · whole-document** · ref=`delivery/taskpackages/261128-pfd-device-confirm/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261128-pfd-device-confirm/plan.md
- **info · whole-document** · ref=`delivery/taskpackages/261128-pfd-cloud-deduct/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261128-pfd-cloud-deduct/plan.md
- **info · whole-document** · ref=`delivery/intake/261128-points-freeform-deduct.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261128-points-freeform-deduct.md
- **info · whole-document** · ref=`delivery/intake/261128-points-freeform-deduct.design.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261128-points-freeform-deduct.design.md
- **info · whole-document** · ref=`docs/requirements.md`：Markdown 整文件引用（不自动猜章节）：docs/requirements.md
- **info · whole-document** · ref=`docs/architecture.md`：Markdown 整文件引用（不自动猜章节）：docs/architecture.md
- **info · whole-document** · ref=`docs/contracts/interface-contract.md`：Markdown 整文件引用（不自动猜章节）：docs/contracts/interface-contract.md
- **info · whole-document** · ref=`docs/decisions/ADR.md`：Markdown 整文件引用（不自动猜章节）：docs/decisions/ADR.md
- **info · whole-document** · ref=`docs/ui/UIUX-DESIGN-BRIEF.md`：Markdown 整文件引用（不自动猜章节）：docs/ui/UIUX-DESIGN-BRIEF.md
- **info · whole-document** · ref=`docs/ui/UI-DESIGN-VERSIONS.md`：Markdown 整文件引用（不自动猜章节）：docs/ui/UI-DESIGN-VERSIONS.md

