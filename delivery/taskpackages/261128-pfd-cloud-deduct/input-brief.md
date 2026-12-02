# input-brief · 261128-pfd-cloud-deduct

> **非权威派生物**（脚本生成，Git-tracked）：本文件是**本次派发消费期的封闭输入清单快照**，不是事实源——契约 / spec / 代码各自仍是其自身 SSOT。改本文件无意义，改 refs 后重跑脚本。
> **行号快照语义**：下文行号 = 生成时点解析结果，**非长期事实源**；消费时若 symbol 已移位，重跑 `brief-inputs.mjs` 取新行号，不得照旧行号通读整文件。
> generated-at: 2026-12-02T00:59:48.429Z · 生成器: .claude/scripts/brief-inputs.mjs · 消费方: acceptance-author + builder（单份共用）
> 来源 TaskPackage: `delivery/taskpackages/261128-pfd-cloud-deduct/taskpackage.json` · subsystem: server/gateway：points.py 扣分执行器与 CLI + front 确认环 pending 与拒绝沿语音注入 + display_schema 白名单 9→10 与来源门禁 + 四处 prompt/部署声明面语义换向 + server 测试面 A/B/C census 处置 · rigor: full

## ① 契约 / spec 锚点节（定位到节，**不抽正文**——正文仍在 SSOT，读它）

| 路径 | 锚点 | 节标题 | 节首行 | 状态 |
|---|---|---|---|---|
| `docs/contracts/interface-contract.md` | `§1.3` | 1.3 各 view 类型定义 | 44 | ok |
| `docs/contracts/interface-contract.md` | `⑦` | ⑦ `points_home` —— P3 星星积分本主页（2026-11-04 新增，`261103-star-points-story-cover`） | 165 | ok |
| `docs/contracts/interface-contract.md` | `⑨` | ⑨ `points_confirm` —— P3 扣分确认覆盖层（2026-11-28 新增，`261128-points-freeform-deduct`） | 231 | ok |
| `docs/contracts/interface-contract.md` | `§1.4` | 1.4 控制类指令（OpenClaw 判意图或 front 检出后下发） | 247 | ok |
| `docs/contracts/interface-contract.md` | `§1.5` | 1.5 网关的职责（薄，零自研业务逻辑红线不变） | 268 | ok |
| `docs/contracts/interface-contract.md` | `§1.6` | 1.6 对 OpenClaw 的要求（system prompt 约束） | 278 | ok |
| `docs/contracts/interface-contract.md` | `§四` | 四、端云协议剖面（小智协议消息子集，2026-09-03 新增，方向 B） | 359 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/261128-points-freeform-deduct/review.md` | — | 无锚点（整文件） | — | bare |
| `delivery/workstreams/261128-points-freeform-deduct/roadmap.md` | — | 无锚点（整文件） | — | bare |
| `delivery/taskpackages/261128-pfd-cloud-deduct/plan.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261128-points-freeform-deduct.design.md` | — | 无锚点（整文件） | — | bare |
| `delivery/intake/261124-preset-points-config.md` | — | 无锚点（整文件） | — | bare |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | — | 无锚点（整文件） | — | bare |
| `docs/architecture.md` | — | 无锚点（整文件） | — | bare |
| `docs/contracts/interface-contract.md` | — | 无锚点（整文件） | — | bare |
| `docs/decisions/ADR.md` | — | 无锚点（整文件） | — | bare |
| `docs/requirements.md` | `NFR-PERF-4` | NFR-PERF-4 · 记账反馈时延（本批新增） | 858 | ok |
| `docs/requirements.md` | `NFR-OFF-1` | NFR-OFF-1 · 离线边界 | 838 | ok |
| `docs/requirements.md` | `S-F6.3` | S-F6.3 · 设备语音记账与扣分（本批新增） | 731 | ok |
| `docs/requirements.md` | `§8` | 8. 已砍清单（编号不回收，记录砍因与日期） | 917 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `§2` | 2. 现在在哪（现状与差距 + 问题与根因） | 44 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `问题与根因` | 问题与根因 | 67 | ok |
| `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md` | `现状与差距` | 现状与差距 | 46 | ok |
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
| `docs/architecture.md` | `§5.1.2` | 5.1.2 服务端组件（server/） | 194 | ok |
| `docs/architecture.md` | `§5.2` | 5.2 运行视图（关键场景端到端） | 219 | ok |
| `docs/architecture.md` | `§5.3.3` | 5.3.3 运维面 | 274 | ok |
| `docs/architecture.md` | `§5.4` | 5.4 数据视图（谁拥有、存哪、活多久） | 285 | ok |
| `docs/architecture.md` | `§5.5.5` | 5.5.5 OpenClaw prompt 承载与版本化（静态 / 动态两件） | 341 | ok |
| `docs/architecture.md` | `§6.5` | 6.5 幂等与一致性 | 394 | ok |
| `docs/architecture.md` | `§12` | 12. 变更记录 | 563 | ok |
| `docs/decisions/ADR.md` | `ADR-020` | ADR-020 · 预置奖励目标分值 = 代码内出厂种子 + state 内稀疏覆盖；改值零分录、只 bump revision；覆盖不入端云契约 | 170 | ok |
| `docs/decisions/ADR.md` | `ADR-021` | ADR-021 · 目标与兑换门禁解绑：`redeem_points` 退役，任意名目任意金额的减分统一由 `deduct_points` 承载 | 179 | ok |
| `docs/decisions/ADR.md` | `ADR-022` | ADR-022 · 扣分确认环 = 本仓首个「云端发起、设备确认、front 持有 pending」的写确认环；新增 `points_confirm` view 与 `kidpal_points_confirm` 上行消息 | 187 | ok |
| `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` | `§3.2` | 3.2 出厂默认值换代的机械 census（sweep 透镜义务） | 424 | ok |

## ①b · story 语义权威（S-Fx.y 整节照录 · machine-derived 投影）

### S-F6.2 · 源 = `docs/requirements.md` 节首行 :715 · 本包声明 AC 粒度回引：`S-F6.2-AC4`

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

### S-F6.3 · 源 = `docs/requirements.md` 节首行 :731 · 本包声明 AC 粒度回引：`S-F6.3-AC1`、`S-F6.3-AC3`、`S-F6.3-AC4`、`S-F6.3-AC5`、`S-F6.3-AC6`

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

### S-F6.4 · 源 = `docs/requirements.md` 节首行 :748 · 本包声明 AC 粒度回引：`S-F6.4-AC1`、`S-F6.4-AC2`、`S-F6.4-AC4`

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


## ①c · UI 设计 refs（uiux block 透传 · 页级 PNG = 布局坐标定位权威 · 本节主要消费方 = builder）

`none` —— uiux block 不在场或无在盘设计 refs（`designRefs[]` / `sharedUiRefs[]`）。本包若实有 UI 面，回报 planner 补挂——不脑补。

## ② 跨端对端面（crossEnd · 本批限自有实现面 firmware/** · server/**）

| 对端文件 | symbol | 行号区间（生成时点） | 其余命中行 |
|---|---|---|---|
| `firmware/main/display/view_router.c` | `kidpal_display_route` | :33-74 | — |
| `firmware/main/display/points_page.c` | `kidpal_points_delete_confirm_decide` | :1001-1010 | — |
| `firmware/main/protocols/protocol.cc` | `SendKidpalPointsDelete` | :265-276 | — |
| `firmware/main/mcp_server.cc` | `McpServer::DoTool` | :2906-2974 | — |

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
| `package:261124-preset-points-config` | redeem 动作的存废与 prompt 四面的 redeem→deduct 语义换向（本包显式不做、交下游承接） | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | **本包只刷分值字面、不碰动作存废**——这是两批的行级交错边界，逐行表见本包 plan.md §5.1。本包在 write SKILL 的 :36（redeem 行）与 :105（「现在激活的奖励要 40 分才能兑」报错行）只把 40 刷成 100，两行本体保留；在 AGENTS.md:66 只把 points 值 40 刷成 100，redeem_points 这个 token 必须原样留在文里（test_points_e2e_spike.acceptance.py:903-906 的正锚在本包落地后仍须绿）；在 manifest.yaml:240 的 note 里把 redeem 原样列进准确的十子命令枚举。下游承接 = 261128 W1 的 PDC-E7（grep -rn redeem server/deploy/ 由 6 行/4 文件降到 0）与其 D-14/D-15 授权的冻结件反转。**登记在此防「本包刷完就以为完事」**：本包刷过的 :36 与 :105 与 :66 三处在下一个包里会被整行删除或换向，这是已裁顺序下的预期一次性浪费（design.md §10 逐字「顺序颠倒会让 261124 去刷一个即将被删的动作」——正序的代价是这一次重复劳动，逆序的代价是冲突面 + 写在旧形状上，故取正序）。 |
| `package:261124-preset-points-config` | display 白名单基数 9→10 与 redeem_points 相关的冻结断言反转（本包显式不做） | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | 本包**不触 display_schema.py、不触 wire 面**，故 test_points_e2e_spike.acceptance.py:798 的 len(set(views)) == 9、:903-906 的 AGENTS.md redeem_points 正锚、test_points_spike_units.py:525-527 的基数与方法名、test_qq_points_channel.acceptance.py:782 的 redeem 子命令 needle、test_session_end_intent.acceptance.py:90 的 POINTS_ACTIONS 五处**在本包落地后全部原样继续绿**，它们一起构成「本包零 wire 面改动」的机械证据。反转授权归 261128 W1（其 D-14 已授权 :798 与 :526 两条，另三条属其 launchPreconditions[2] 升级门 1 与 human 的授权缺口 C-1/C-2/C-4）。**本包 verifier 若发现这五处任一变红 = builder 越界，按 plan.md §7 逃生门停包回主线程，不得在 Pod 内自行修绿。** |
| `workstream:261128-points-freeform-deduct` | 扣分确认环的 wire 形状与 pending 语义（points_confirm 下行 / kidpal_points_confirm 上行） | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | 契约 §1.3⑨（:231-240）与 §四（:375）已 frozen，本包是云端 producer/consumer；W2 只读消费同一 frozen 契约。两包都不得改 docs/contracts/**，发现形状或语义缺口走 PROPOSAL §3.4 逃生门第 1 条（/arch-change + 四分类）。 |
| `workstream:261128-points-freeform-deduct` | 拒绝沿对孩子可见（缺陷1 收口） | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | 四条独立断言（缺事由 / 超余额 / 畸形意图 / 确认超时）在本包冻结并机械验证；W2 的真机轮复证「孩子实际听到一句如实说明」与「屏上零 points_home 帧」（PROPOSAL §5 第 1 项目的 4 要求四条独立取证）。 |
| `workstream:261128-points-freeform-deduct` | redeem 退役：prompt 四面语义换向与机械清零 | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | 本包独占 server/deploy/** 四面；W2 只承接固件侧两处 C 类注释（points_page.h:41 的 delta 语义注记、view_router.c:97 的失效契约指针），不触 server/** 任何文件（F-09 规则）。 |
| `workstream:261128-points-freeform-deduct` | front 对 redeem_points 的「一个版本显式拒绝 + 语音说明」的移除时点 | `261128-pfd-cloud-deduct` | `261128-pfd-cloud-deduct` | PROPOSAL §6 留根第 1 条（ADR-021 决策②、契约 §1.4 表后段 :262）：本包必须落该显式拒绝路径（不静默、不当 deduct_points 执行），移除条件 = 下一个固件批顺带摘除。登记在此防「摘除时点无人盯 → 永久残留」；摘除本身不在本 workstream 任何包的 scope 内。 |

上述条目 = **本包承接的跨包行为**（上游起包期 / 拆包期登记）。验收面须覆盖它们，或在本包 review-packet 的「未覆盖面申报」段写明去向（`dev-loop.md`「### 合并门 Review Packet」）。

## ⑥ 非阻断 advisory 明细（终端只打汇总；此处保留定位）

- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md
- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/review.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/review.md
- **info · whole-document** · ref=`delivery/workstreams/261128-points-freeform-deduct/roadmap.md`：Markdown 整文件引用（不自动猜章节）：delivery/workstreams/261128-points-freeform-deduct/roadmap.md
- **info · whole-document** · ref=`delivery/taskpackages/261128-pfd-cloud-deduct/plan.md`：Markdown 整文件引用（不自动猜章节）：delivery/taskpackages/261128-pfd-cloud-deduct/plan.md
- **info · whole-document** · ref=`delivery/intake/261128-points-freeform-deduct.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261128-points-freeform-deduct.md
- **info · whole-document** · ref=`delivery/intake/261128-points-freeform-deduct.design.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261128-points-freeform-deduct.design.md
- **info · whole-document** · ref=`delivery/intake/261124-preset-points-config.md`：Markdown 整文件引用（不自动猜章节）：delivery/intake/261124-preset-points-config.md
- **info · whole-document** · ref=`delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md`：Markdown 整文件引用（不自动猜章节）：delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md
- **info · whole-document** · ref=`docs/requirements.md`：Markdown 整文件引用（不自动猜章节）：docs/requirements.md
- **info · whole-document** · ref=`docs/architecture.md`：Markdown 整文件引用（不自动猜章节）：docs/architecture.md
- **info · whole-document** · ref=`docs/contracts/interface-contract.md`：Markdown 整文件引用（不自动猜章节）：docs/contracts/interface-contract.md
- **info · whole-document** · ref=`docs/decisions/ADR.md`：Markdown 整文件引用（不自动猜章节）：docs/decisions/ADR.md

