---
changeId: 261128-pfd-device-confirm
title: 设备扣分确认环——points_confirm 第 10 view 解析与 shape 校验、points-deduct-confirm 覆盖层子态与三手势、kidpal_points_confirm 上行、R2 回落 canary；兼本 workstream 收口轮 owner
rigor: full
riskTier: high
sourceType: proposal
origin:
  ref: delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md
  upstreamFrozen: sha1:000a6e676104917f
  workstream: 261128-points-freeform-deduct
taskpackageRef: delivery/taskpackages/261128-pfd-device-confirm/taskpackage.json
reviewed-by: architect（/triage-change ③拆包分流 review 2026-11-28，findings F-01–F-12 + sign-off = workstream review.md）；门 1 待主线程另派
date: 2026-11-28
gateProfile: ["contract-drift", "state-machine", "security", "ai-cost-audit", "test-quality", "evidence-integrity", "docs-sync"]
dependsOn: ["261128-pfd-cloud-deduct"]
mergeOrder: 80
---

# 背景摘录（workType = new-capability + remediation，两锚并取，均在 PROPOSAL §2）

## 现状与差距（新建型半）

设备侧要建的三件（新 view 分支、覆盖层子态、上行发送缝）**每一件都有已在世的同族实现可直接复用**，这是 human 能裁「不出图、真机轮看实物」（spine `openQ.q11=(b)`）在技术上成立的前提：

- **覆盖层形态已在世且已跑通**：`points-delete-confirm` 的整屏覆盖、页点消失、KEY 确认 / BOOT 取消 / 10 秒静默取消，在固件与 host 验收里都是绿的。`points-deduct-confirm` 复用同族布局与坐标（requirements `:647` 线框清单行「扣分确认同样复用 WF-F2-05 同族，不另画新框」+ `:158` 同族口径住三处 + arch §5.5.4 `:339`）。
- **三手势语义已有逐字可仿的判定函数**：`points_page.c:1001` `kidpal_points_delete_confirm_decide(int gesture)` 的映射就是契约要的形态——`KPTS_DEL_GESTURE_KEY_SHORT` → CONFIRM，`BOOT_SHORT` / `BOOT_DOUBLE` / `BOOT_LONG` → CANCEL，`default` → NONE（其余不响应）。手势码闭集在 `points_page.h:140-145`，动作码在 `:171-173`。
- **10 秒静默取消已有可注入的步进函数**：`points_page.h:179` `#define KPTS_DELETE_IDLE_MS 10000UL` + `points_page.c:1012` `kidpal_points_delete_idle_step(unsigned long *idle_ms, unsigned long dt_ms)`。
- **上行私有消息的发送缝已有两个先例**：`protocols/protocol.cc:233` `SendKidpalPointsPage`（261104-k0）与 `:265` `SendKidpalPointsDelete`（261104-k2），都是「逐字仿契约 §四」的无接收者发送原语，friend 声明在 `protocol.h:104-109`、原语声明在 `:156`；JSON 转义工具 `kidpal_points_json_escape` 在 `protocol.cc:193`。`kidpal_points_confirm` 是同族第三件。
- **页点消失与 BOOT 不翻页不是新机制**：既有 `front_is_overlay` 夹钳同源承载（`kidpal_render_node.cc:787` / `:804` / `:819` / `:836` / `:1426` / `:1643-1644`，`kidpal_render_node_front_is_overlay` 定义在 `:1645`、板级 dispatch 消费点 `:1688`）。删除确认覆盖层与故事删除确认（`STORY_DELETE`，2026-09-29 seam [K10]）都已纳入该闭集。
- **三面 anchors 已齐**：需求 v1.73 frozen（`780f8973`，含 `:144` §2.3 矩阵「P3 · 扣分确认子态」行、`:681` WF-F6-03 线框、S-F6.3 AC4 `:739`）、架构+契约 landed（`7e27fc63`，arch §5.1.1 `:182` 已写「10 view 白名单路由」、§5.5.4 `:339` 已列 `points-deduct-confirm`、契约 §1.3⑨ `:231-240` 与 §四 `:375` 已在场）、ADR-022 已入档。

**差距三件，全部是「还没建」**：① `view_router.c` 没有 `points_confirm` 分支（现 9 条 strcmp：`:41` text / `:44` home / `:47` control / `:50` char / `:53` schedule / `:56` story_list / `:59` story_text / `:64` points_home / `:67` points_ledger）；② 没有 `points-deduct-confirm` 覆盖层子态（`points_page.h:232-234` 现三条 `KPTS_SUBSTATE_NONE` / `LEDGER` / `DELETE_CONFIRM`）；③ 没有该上行帧的发送缝。

## 问题与根因（整改型半，本包承担其中两条的收口证据）

**缺陷1 · front 拒绝静默**（代码修复归 W1）：孩子在积分页说「兑换铅笔扣五积分」，模型正确产出 `control/redeem_points points=5`，front 按契约正确拒绝（`front_app.py:1069-1073` 只 `log.warning` 后 `return True`，零语音注入、零帧推送），孩子听到模型的「好呀，用五积分兑换铅笔～」然后什么都没发生。**本包的角色 = 真机复证**：PROPOSAL §5 第 1 项目的 4 要求四条拒绝/超时沿各有独立取证（孩子听到一句如实说明的录音或串口实录 + 屏上零 `points_home` 帧的 front 日志）。

**缺陷2 · 模型预宣结果**（对账与措辞归 W1）：`AGENTS.md:68` 已逐字明写「你也**不宣称已记账 / 已兑换成功**」而 live 违背，根因未定（部署漂移 or 遵循度不足）。**本包的角色 = 真机判定**：§5 第 1 项目的 5（真机扣分回合的模型话术实录，不含任何预宣式措辞）与 §5 第 2 项（模型判据边界三句式的实际 action 取证）只能在真机轮判定，而真机轮 owner 是本包。

**F_old + S_new 中间态是本包必须知道的一处体验风险**：若云端先部署而固件未烧板，旧 `view_router` 按 UNKNOWN 拒收 `points_confirm` → 弹窗不出现 → front pending 10 秒超时 → 不扣分（账本安全，fail-safe），但孩子「说了扣分却什么都没发生」= **缺陷1 的翻版**；且若 W1 的超时语音注入已上线，孩子还会听到一句无来由的「这次没扣成」。故部署序必须**先烧本包固件、后部署 W1 云端**（arch §5.3.3 `:283` 四格分析，定性为强推荐而非硬约束）。

# 可行性判据

- **wire 已 frozen，本包只读消费**：契约 §1.3⑨（`:231-240`）钉死五键载荷 `{"command_id","points","reason","balance_after","timeout_sec"}`、板子行为（整屏覆盖压在当前页之上、KEY 确认、BOOT 取消、`timeout_sec` 静默取消、其余手势不响应、覆盖层内页点消失、BOOT 不翻页、取消与超时都不落账不跳页并给一句轻回应）、`restore` 不适用、来源门禁（仅 front self_push）；§四（`:375`）钉死上行 `kidpal_points_confirm`。本包不写 `docs/contracts/**`。
- **host 注入帧可独立验证渲染与手势语义**：设备渲染切片可用 host runner 注入帧驱动（先例 = `points_device_ui.acceptance.c` / `points_spike.acceptance.c` 已在 `HOST_ACCEPTANCE_SRCS`），三手势映射、静默取消步进、子态上界、键帽三槽、页点隐藏全部可离线断言，**不需要真机**。
- **真机相位有结构性前置**：`points_confirm` 帧只能由 front 产生（契约 §1.3⑨ 来源门禁），故真机看到弹窗必然要求 W1 已 live。这正是 PROPOSAL §5 把收口轮 owner 结构性地判给本包的原因，也是本包 `dependsOn` W1 的原因。
- **不出图可行**：布局坐标权威 = 既有删除确认帧（`kidpal_render_node.cc:1425` 整屏覆盖 + `:1235`/`:1251` 框内单行分录版式、列位整体右移进圆角框）+ `docs/ui/UIUX-DESIGN-BRIEF.md` §9 出图规格单；V9 指针不升版（`docs/ui/UI-DESIGN-VERSIONS.md` current 仍指 V9），主页不重画。UI-ready 文句判据半条字面不满足一事已经 human 明示豁免，该判据无机器强制（review.md §B 独立复核：全域 grep `uiReady` / `UI_DESIGN_VERSIONS` / `shoot_design` 于 `.claude/scripts` + `verify-gates.json` + `hooks` 零命中），planner launch 预检按 requirements §9 v1.73 依据列的豁免记录放行 + `pod-events` 记一条 friction，**不立 ARQ**。
- **spike-first 未命中，但强化句对本包是硬义务**：确认环是本仓第一个「front 持有 pending、跨设备往返」的写确认环，host 假设备夹具（`test_points_e2e_spike.acceptance.py:485` `_engine_to_device`）验不出真机 WS 时序 → 完整往返是本包真机轮的**第一取证项**，且必须**消费端可观测**（屏上余额与账本分录变化），**不接受生产者自证**（front 日志说「已下发」不构成通过）。

# 跨包事实与共享冻结面约束（含跨切片边角）

1. **文件所有权不相交，且本包不得写入 `server/**` 任何文件**（F-09 规则，写死）：本包 = `firmware/**`，W1 = `server/**`，逐条比对交集 = ∅，唯一共享面是 frozen 契约文本（两包都只读消费）。唯一潜在重叠面 = `server/acceptance/**`（若本包想加一条 front 层跨端验收）——处置：**要么归 W1 owning，要么在 `firmware/main/test/**` 下新建独立文件并追加进 `HOST_ACCEPTANCE_SRCS`**（`firmware/main/test/host_app/main/CMakeLists.txt:25`，既有条目 `:368` `points_spike.acceptance.c` / `:378` `points_device_ui.acceptance.c` / `:387` `reward_goal_config.acceptance.c`，**只追加不摘除**，新登记行须置于 host smoke acceptance 之前，因 smoke 末位 = 最先执行、包 0 boundary 注册序守卫）。直接先例 = 261103 批门 1 F-01（K0a/K0 双认领同一 `CMakeLists.txt`、「文件零重叠」声明失真）；**注意 261104-k2 的 changeManifest 曾同时含 `server/gateway/front/front_app.py` 与 `server/acceptance/test_points_device_ui.acceptance.py`，那是本规则出台前的形态，本批不得复制**。
2. **`dependsOn` W1 是结构性的（收口相位），不是开发相位**：开发与离线验证可与 W1 并行（文件面不相交、无 rebase 冲突面），但真机端到端取证与合并在结构上必须晚于 W1 merged + live。故 mergeOrder = W1 79 → 本包 80；本包不得在 W1 live 之前宣告收口或合并。**合并序与部署序无关**（谁先合并皆可不产生冲突），但**部署序有强推荐**：先烧本包固件 → 后部署 W1 云端 → prompt 四面与云端同窗铺放 + 核验，两步压在同一窗口内。
3. **`command_id` 的所有权在 front，设备原样回传**（契约 §1.3⑨ 字段约束逐字：「`command_id` 为 front 建立的唯一键（字符串），设备**原样回传**、不解析不改造」）。设备不得生成、不得改写、不得本地持久化该键；`points/state.json` 与设备 NVS/SD 都不承载 pending（arch §5.4 `:300` 已定 pending `command_id` 易失、掉电即失、不恢复）。
4. **`balance_after` 是预览值，不是权威余额**（契约 §1.3⑨ 生产纪律）：设备只显示，**不本地算余额、不本地扣分、不乐观更新**。权威余额只在确认回执到达、执行器真写入后由 `points_home` 帧承载，设备收到后重画并跳积分本页。护栏（单笔 ≤ 当前余额 / 事由必填 / 永不扣成负）全部在 W1 的执行器单源，设备侧不得复制一套判定。
5. **上行帧丢失的兜底是一条跨端边角，须显式裁定而非默认**：孩子按了 KEY 但上行帧丢失 → front pending 10 秒超时 → 不落账 → 孩子「确认了却什么都没发生」。删除族已有重发/对账先例（`points_page.h:184-186` `KPTS_DELETE_RESEND_MS 5000UL` / `KPTS_DELETE_RESEND_MAX 3`、`:191` `kidpal_points_delete_reconcile_hit`，实现在 `points_page.c:1021-1050`）。确认环是否需要同款重发由本包 acceptance-author 依 frozen 契约 §四 裁定：契约未禁重发，故需要则属包内实现、不扩契约；不需要则以 W1 的超时语音说明为唯一兜底，并在验收里**显式记为 accepted residual**。**不得在设备侧自行决定「超时即确认」**——那会把 fail-safe 翻成 fail-dangerous（未确认却扣分）。
6. **新子态必须同时接进四处同源消费点，漏一处即静默半残**（这是本包最容易漏的跨文件事实）：① `points_page.h:232-234` 子态枚举加 `KPTS_SUBSTATE_DEDUCT_CONFIRM`；② **`points_page.c:1143` 的子态上界校验是硬编常量** `if (substate < KPTS_SUBSTATE_NONE || substate > KPTS_SUBSTATE_DELETE_CONFIRM) { substate = KPTS_SUBSTATE_NONE; }`——不同步放宽上界，新子态会被静默归零为 NONE，host 与真机都表现为「弹窗永不出现、键帽画错」且**不报红**；③ `keybar.c:292` `kidpal_keybar_points_slots(int substate, ...)` 加 `case`（`:306` 的 `KPTS_SUBSTATE_DELETE_CONFIRM` 是同族先例，键帽字面单源注记在 `:288`）；④ `kidpal_render_node.cc:1543-1545` 的子态分派（现按 `DELETE_CONFIRM` / `LEDGER` 分支）与 `:1643-1644` 的 `front_is_overlay` 闭集纳入（页点隐藏与键路由同源）。另需注意 `application.cc:1571-1573` 消费 `kidpal_points_ui_substate()` / `kidpal_points_ui_selected_id()` 判定积分语境——新子态若未纳入，扣分确认覆盖层前台时发起的语音轮会丢积分语境。
7. **R2 回归 canary 是结构性的，不是礼节性回归**：commit `32534a67`（2026-11-26，「fix(display): 语音轮结束回落原页而非首页——修 P2/P3 被踢回 P1」）与本批确认环收口**共用 `kidpal_render_node_voice_end` 的回落路径**（定义 `kidpal_render_node.cc:686`，调用点 `application.cc:1531` 与 `mcp_server.cc:1081`；`story_page.h:402` 逐字点名 `kidpal_story_render_page_state` 的消费点就是 voice_end）。requirements v1.73 的 S-F6.3 AC4 与补充规则已把它写成需求约束。**既有冻结承载 = `record_session_repair.acceptance.c` 的 seam [R5]**（`:113` / `:118` / `:467` weak 定义 / `:942`）；本包**不修改该文件**，新 canary（从 P2 发起扣分 → 取消 → 必须回 P2，不得回 P1）作为 additive 断言落本包自己的新验收件，并在真机轮实跑一次。
8. **`kidpal_render_node_voice_end` 上有字面结构锚，改它必须保签名与内部调用**（拆包期交叉扫描新查出，上游未点名）：`chrome_ghost.acceptance.c:1069-1080` 以 `cg_find_def(rn_code, "void kidpal_render_node_voice_end(void)")` 逐字锚定义存在性，并在函数窗口内要求出现 `kidpal_keybar_scene_reset(`；`:1082-1090` 的 [CG-C4] 另钉 `keybar.h` 四个声明（`kidpal_keybar_scene_set` / `_get` / `_reset` / `kidpal_keybar_story_transition_slots`）。该锚自带 RED(infra) 文案「既有锚漂移, 须复核不得改判为绿」——**漂移即红且不得降级为绿**。本包改回落路径与 `keybar.h` 加新子态槽时，函数签名逐字与 `scene_reset` 调用都不得漂移。
9. **固件侧 redeem 的处置只有两处注释 + 一条活负锚，不得扩面**：F-05 补出的两处生产文件 C 类（两份上游 census 都缺席）= `points_page.h:41` 的 `int delta;  /* 正数 = 加分、负数 = 兑换 */` 须改为「负数 = 扣分（含兑换名目）」（契约 §1.3⑦ 落地后该 seam 注释与契约相反，且它是 builder 读得最勤的那类注释），`view_router.c:97` 的负锚注释「（261104-k0-points-e2e-spike [G1]；契约 §1.4 add_points / **redeem_points** 行）」其契约指针已失效（§1.4 该行已删），改指 §1.4 `deduct_points` 行并保留 `redeem_points` 作已退役动作的负锚说明。F-06 的活负锚 = `points_spike.acceptance.c:693-694` `K0_CTRL_UNKNOWN, kidpal_display_control_action("redeem_points")`，它断言的是「网关决定类 control 动作在设备侧不可路由」，这条性质在退役后**依然为真、且对 `deduct_points` 更重要**（契约 §1.4「不直接下发设备」）——**不得当 A 类退役删掉**，处置 = 保持绿 + 追加 `kidpal_display_control_action("deduct_points") == VRT_CTRL_UNKNOWN` 平行负锚 + 保留 `redeem_points` 负锚作「已退役动作不得复活成可路由」的守卫。**两处注释零行为改动，不得借此扩 changeManifest 到 `points_page.c` 的 target 校验或进度线几何**（D-16 + PROPOSAL §3.3 第 4 条）。
10. **冻结验收基数反转（9→10）归 W1，本包只作零回归复核**：D-14 授权的两条反转（`server/acceptance/test_points_e2e_spike.acceptance.py:798`、`server/tests/test_points_spike_units.py:526`）与五条 additive 守卫 (i)–(v) 全在 `server/**`，本包不得写入、不得改字面，只在真机与 host 侧复核「白名单扩到 10 之后既有 9 view 行为零偏移」。**注意守卫 (iii) 的性质**：`server/acceptance/test_story_cover_nav.acceptance.py:381-384` 是 `assertNotIn("story_cover", ds.VALID_VIEWS)` **负锚**，不是子集断言（设计稿 §7.1 曾误称，PROPOSAL D-14 与 review F-11 已按实读订正）——固件侧同型纪律是本包**不得新增任何 view 名**，只加 `points_confirm` 一条。
11. **accepted residual 已裁，不得当缺陷顺手修**（F-12 / ADR-021 决策⑤）：孩子可自行把余额扣到 0，加分侧仍任意金额自报即到账；账本完整性依赖事后审计，**事前唯一刹车就是本包的确认弹窗**。这不构成「给弹窗加二次确认」或「给加分侧也加弹窗」的理由——不对称是裁过的。同理，PROPOSAL §3.3 第 7 条的「模型预宣 + 网关注入更正 = 孩子听到两句矛盾话」的抑制机制**另立批**，本包不得顺手加抢话抑制。
12. **相邻冻结锚扫查（起包自查，changeManifest 定稿后须复扫）**：拆包期已扫出一轮（第 7、8、9、10 条与 `impactedTestsSeed` 的 14 项即其结果），planner 在 1g 定稿后须按 `task-intake-and-slicing.md`「相邻冻结锚扫查」节用本包目标符号与常量（`points_confirm` / `KPTS_SUBSTATE_*` / `kidpal_keybar_points_slots` / `kidpal_render_node_voice_end` / `SendKidpalPoints*` / `KPTS_DELETE_IDLE_MS`）对既有冻结件复扫一次，**扫查结果为空也要显式记一句「零命中」**。governance 面零命中已复核（`.claude/scripts/` 无硬编 view 基数 / view 名清单 / control action 名 / story 编号表，review.md §B），故白名单 9→10 与新增 UI 锚 `points-deduct-confirm` 不触任何 gate 或登记表。

# 铁律约束

- **只加不改既有 view 语义**：`points_confirm` 走 additive 尾部追加（`view_router.c:62` 的既有注记体例即先例），既有 9 条 strcmp 分支与数值码零偏移；不得重排、不得改名、不得复用既有码位。
- **shape 校验 fail-closed**：非 JSON 对象、缺 `command_id` / `points` / `reason` / `balance_after` / `timeout_sec` 任一键、类型错、`points` 非正整数、`reason` 空、`balance_after` 为负、出现 `data.restore` 键——一律拒收不画、不崩、不留半态（沿 `points_page.c:556` `kidpal_points_home_parse` 的既有 fail-closed 体例，其 `:83` 注释逐字：非 JSON 对象 / 缺 revision、balance、target / target 缺 name 或 points 一律拒）。
- **设备零写权、零本地账本**：不本地扣分、不本地算余额、不落 NVS/SD 积分副本、不建离线写队列、不重启后补发上行、不乐观更新。确认与取消都只发上行或只关层，账本变动一律等权威 `points_home` 帧。
- **覆盖层不抢会话、不抢页**：覆盖层前台时页点隐藏与键路由同源（`front_is_overlay`），BOOT 不翻页、不起会话 / 聆听（沿 `kidpal_render_node.cc:787` 的既有纪律：无 `ToggleChatState`）；不得新造第二套页点隐藏开关。
- **三手势闭集，其余不响应**：KEY 短按 = 确认；BOOT 短按 / 双击 / 长按 = 取消回原页；`timeout_sec` 秒无操作 = 静默取消回原页；其余手势一律不响应。取消与超时都不落账、不跳页、给一句轻回应。**不得把超时当确认。**
- **零回归守卫（窄读的关键收益，必须全绿）**：既有 `points_home` 解析（`kidpal_points_home_parse:556`）、四态判定（`kidpal_points_home_state:924`）、进度线几何（`kidpal_points_progress:941` / `kidpal_points_scale_x:1203`）、场景美术映射（`kidpal_points_scene_asset:1177`）、`points-delete-confirm` 三手势与 10 秒静默取消、keyset 分页与删除重算、`points_page.c` 的「revision / balance / target 必带」校验（原样保留即继续为真）、四个预置场景美术与刻度、BOOT 四页循环与逐层返回——**全部不变**。`firmware/main/test/points_device_ui.acceptance.c` 的 target/progress 断言不改（PROPOSAL §3.3 第 8 条），`firmware/main/test/reward_goal_config.acceptance.c` 不退役（第 4、8 条）。
- **不改 spec、不改契约、不改 V9 指针**：不得修改 `docs/requirements.md`、`docs/architecture.md`、`docs/contracts/**`、`docs/decisions/ADR.md`、`docs/ui/**`。发现 `points_confirm` 帧形状或 pending 环与契约冲突 → 停，走逃生门第 1 条（`/arch-change` + architect-reviewer 四分类，canonical 五值权威 = `.claude/rules/contracts.md`）；发现 B 类无法保持断言语义等价 → 停，走逃生门第 2 条；发现必须改 `.claude/**` 或新增机械闸 → 停，走逃生门第 3 条；发现 target 全族必须改 → 停，走逃生门第 4 条；发现需求语义缺口（例如确认弹窗的落点两支在某真实场景下不成立）→ 停，走逃生门第 5 条；changeManifest 不够（普通情形）→ 走逃生门第 6 条（planner 带根因假设回 architect 的 1g 扩单通道，唯一扩单通道）。
- **写域硬边界**：不得写入 `server/**` 任何文件；`HOST_ACCEPTANCE_SRCS` 既有登记只追加不摘除；`chrome_ghost.acceptance.c` / `record_session_repair.acceptance.c` / `reward_goal_config.acceptance.c` 等 must-stay-green 冻结件**故意不入 changeManifest**（不入清单即机械禁止改写）。

# demo 证据形态（与 roadmap ③ 一致）

- **host runner（离线，本包主证据面）**：注入 `points_confirm` 帧驱动覆盖层子态，断言三手势映射、`timeout_sec` 静默取消步进、子态上界放宽后新子态不被归零、键帽三槽字面、覆盖层前台时页点隐藏与 BOOT 不翻页、shape 校验逐类拒收（缺键 / 类型错 / `balance_after` 为负 / 出现 `restore`）、上行帧 `command_id` 原样回传；同时跑既有 `points_spike` / `points_device_ui` / `keybar_three_slot` / `chrome_ghost` / `record_session_repair` / `four_page_skeleton` / `reminder_overlay_unify` / `story_cover_nav` 全域零回归。
- **device build**：`firmware/main` 全量编译绿（含新子态与上行发送缝），资产管线不新增（复用 V9 删除确认同族坐标，无新 `.bin`）。
- **真机轮（收口轮，owner = 本包；前置 = W1 已 merged 且云端已 live）**，PROPOSAL §5 八项缺一不算收口：
  1. **§1 七条业务目的逐条真机可观察**：目的 1（真机说「兑换铅笔扣五分」→ 弹窗显示扣 5 分 / 事由「兑换铅笔」/ 扣后余额 → KEY 确认 → 屏上余额 −5 + 详细账本出现该条单行分录 `−5 65→60 兑换铅笔` + 跳积分本页）；目的 2（三手势各跑一次，取消与超时均不落账、停留原页、给一句轻回应，覆盖层内页点消失、BOOT 不翻页）；目的 3（余额 3 时说「扣 5 分」→ 不落账 + 孩子听到含真实余额的一句说明 + `state.json` 零写入）；目的 4（**四条独立取证**：缺事由 / 超余额 / 畸形意图 / 确认超时，每条都要有「孩子听到一句如实说明」的录音或串口实录 + 「屏上零 `points_home` 帧」的 front 日志）；目的 5（真机扣分回合的模型话术实录，不含任何预宣式措辞）；目的 6（真实 QQ 发一条带唯一 canary 事由的扣分命令 → 单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；另发一条歧义命令 → 一次性普通文本报错、不追问）；目的 7（真实 QQ 问「最近扣了什么」→ `recent` 回执如实列出该 canary 条目）。
  2. **模型判据边界遵循度实证**（🟡 来源 (a) 的兜底）：三句式各跑一次并记录模型实际产出的 action——「兑换铅笔扣五分」（事故原句，必须产 `deduct_points`、`points=5`、`reason` 取名目）、「扣20分」（裸扣分句，必须产 `deduct_points` 且不被任何门禁拒绝）、「我要兑换游乐场」（旧门禁的触发句，现在必须产 `deduct_points`、`points=100`、`reason="兑换游乐场"` 而不是被拒）。三条都不得出现 `redeem_points`。
  3. **确认环真机往返时序（🟡 来源 (b) 的兜底，第一取证项）**：消费端可观测的完整链——front 下发 → 弹窗出现 → KEY → 上行 → 落账 → 屏上余额变化，附时延记数（供回填 arch §6.5 第 4 条 `:401` 与 NFR-PERF-4 `:858` 两段软时延：「说完 → 确认弹窗出现」与「确认 → 积分页刷新出新余额」）。**不接受生产者自证。**
  4. **部署序证据（三件齐）**：① 烧板记录（本包固件版本 + 烧写时间）；② front 部署记录（云端重启 + 版本号，W1 提供）；③ prompt 四面核验（W1 提供：三份 prompt 的仓内镜像 == live 铺放件 md5，`verify-deploy.sh` 口径；第四面 `server/deploy/manifest.yaml` 自身不部署，只做仓内一致性核验）。**md5 相等只证明部署保真、不证明语义正确**，故必须与第 ⑤ 项并列。
  5. **退役面机械清零核验**：`grep -rn "redeem" server/deploy/` → 0 命中（W1 提供，起点 6 行 / 4 文件）；`grep -rn "redeem\|兑换" server/gateway/ firmware/main/display/` → 只剩 C 类历史注记与合法保留项（儿童口语名目 / 历史分录事由），逐条在 docs-delta 里点名（本包负责 `firmware/main/display/` 半 = `points_page.h:41` 与 `view_router.c:97`）。
  6. **R2 回归 canary 实跑**：确认环收口后从 P2 发起扣分 → 取消 → 必须回 P2，不得回 P1。
  7. **零回归守卫**：既有 `points_home` 解析、进度线几何、`points-delete-confirm`、分页与删除重算的真机行为不变。
  8. **两条冻结验收基数断言反转后的五条 additive 守卫全绿**（D-14 清单 (i)–(v)，由 W1 的 server pytest 提供，本包在收口证据里引用其结果，不重跑不改写）。
- **本包不产 V9 出图、不升 UI-DESIGN-VERSIONS 指针**（human q11=(b) 豁免）；观感终判 = 真机轮看实物，看屏照片入 `device-evidence/`。

# 验收方向（acceptance-author 细化，非冻结）

> 本节是拆包期给出的**断言方向与承重判据**，不是冻结验收。`acceptance` / `acceptanceTestsFile` / `redBaselineResult` 在 `taskpackage.json` 中保持空骨架，由 Pod 内 acceptance-author 唯一产出并冻结（`task-intake-and-slicing.md:300`；261115 批门 1 F-04 先例：拆包侧预写这三面 = 越过唯一写点）。planner 在 Step 8b 核对忠实度（AC 回引号集与 `sourceRefs` 一致 + story 补充规则逐条有落点 + 断言方向不弱于、不钉反）。

## PDD-A 组 · view 路由与载荷 shape

- **PDD-A1**：第 10 view additive——`view_router.c` 新增 `points_confirm` 分支后，既有 9 条 strcmp 分支（`:41` text / `:44` home / `:47` control / `:50` char / `:53` schedule / `:56` story_list / `:59` story_text / `:64` points_home / `:67` points_ledger）的返回码**零偏移**；`points_confirm` 得到独立新码位，不复用、不重排、不插队（沿 `:62` 既有 additive 尾部追加注记体例）。回引 D-04、arch §5.1.1 `:182`。
- **PDD-A2**：载荷 shape 校验 fail-closed——非 JSON 对象、缺 `command_id` / `points` / `reason` / `balance_after` / `timeout_sec` 任一键、类型错、`points` 非正整数、`reason` 空、`balance_after` 为负、出现 `data.restore` 键 → 一律拒收不画、不崩、不留半态（沿 `kidpal_points_home_parse:556` 的既有 fail-closed 体例，其 `points_page.h:83` 注释逐字：非 JSON 对象 / 缺 revision、balance、target / target 缺 name 或 points 一律拒）。回引契约 §1.3⑨（`:231-240`）字段约束与「restore 不适用」条。
- **PDD-A3**：网关决定类动作恒 UNKNOWN 的负锚族——`kidpal_display_control_action("redeem_points") == K0_CTRL_UNKNOWN`（`points_spike.acceptance.c:693-694`）**保持绿、不得当 A 类退役删掉**（它断言的是「网关决定类 control 动作在设备侧不可路由」，这条性质在退役后依然为真、且对 `deduct_points` 更重要），并**追加** `kidpal_display_control_action("deduct_points") == K0_CTRL_UNKNOWN` 平行负锚；既有动作（`end_session` 等）零偏移。回引 F-06、契约 §1.4「不直接下发设备」（`:262`）。

## PDD-B 组 · 覆盖层子态、三手势、键帽与上行

- **PDD-B1**：子态与上界——新增 `KPTS_SUBSTATE_DEDUCT_CONFIRM`（`points_page.h:232-234` 现三条）后，`kidpal_points_ui_set_substate` 的上界校验（`points_page.c:1143` 现硬编 `substate > KPTS_SUBSTATE_DELETE_CONFIRM` 即归零为 NONE）已同步放宽；断言新子态 set 后 get 回同值、**不被静默归零**，越界值仍归 NONE（既有防御保留）。漏这一行的表现是「弹窗永不出现、键帽画错」且**不报红**，故必须有独立断言。回引本 plan「跨包事实」第 6 条。
- **PDD-B2**：三手势闭集——KEY 短按 → 确认；BOOT 短按 / 双击 / 长按 → 取消回原页；其余手势（KEY 双击 / KEY 长按等）→ **不响应**（零动作、零上行、零关层）。判定函数与 `kidpal_points_delete_confirm_decide:1001` 同族同形（手势码闭集 `points_page.h:140-145`、动作码 `:171-173`）。回引契约 §1.3⑨ 板子行为、requirements `:144` §2.3 矩阵「P3 · 扣分确认子态」行、`:681` WF-F6-03。
- **PDD-B3**：`timeout_sec` 静默取消——注入 dt 步进（同族先例 `points_page.h:179` `KPTS_DELETE_IDLE_MS 10000UL` + `points_page.c:1012` `kidpal_points_delete_idle_step`）：未满零取消、满即静默取消回原页；取消路径**零上行、零本地扣分**，并给一句轻回应；**帧内 `timeout_sec` 值生效**（不得无视帧内值只认硬编 10000，因超时值的权威承载是 arch §6.5 第 4 条 `:401` 而非契约）。回引 D-08、§6 留根第 ②③ 条。
- **PDD-B4**：覆盖层演出与页点 / 翻页——弹窗为整屏覆盖、压在**孩子当前所在页**之上（不先跳页）；覆盖层前台时中槽页点隐藏，且是经既有 `front_is_overlay` 同源机制（`kidpal_render_node.cc:787` / `:804` / `:819` / `:836` / `:1426` / `:1643-1644`，`kidpal_render_node_front_is_overlay` 定义 `:1645`、板级 dispatch 消费点 `:1688`）——**负锚：不得新造第二套页点隐藏开关**；BOOT 任一手势在覆盖层前台时**不翻页**、不起会话 / 聆听（沿 `:787` 既有纪律：无 `ToggleChatState`）。回引 D-10、arch §5.5.4 `:339`。
- **PDD-B5**：键帽三槽——`kidpal_keybar_points_slots`（`keybar.c:292`）对新子态给出同族三槽字面（左 / 中 / 右），既有 `KPTS_SUBSTATE_NONE` / `LEDGER` / `DELETE_CONFIRM`（`:306`）三态的槽位与页点断言**零偏移**；键帽字面单源注记体例沿 `keybar.c:288` / `keybar.h:158-166`。回引 D-10、`keybar_three_slot.acceptance.c:1078`（V9 `points-delete-confirm.png` 的 DELETE_CONFIRM「删掉/算了」槽位锚）。
- **PDD-B6**：上行 `kidpal_points_confirm`——发送缝沿 `SendKidpalPointsDelete`（`protocol.cc:265`，注释体例 `:256-258`「逐字仿契约 §四」）同族的无接收者发送原语，friend 声明沿 `protocol.h:107-109`、原语声明沿 `:156`；载荷**原样回传** front 建立的 `command_id`（不解析、不改造、不重新生成），转义复用 `kidpal_points_json_escape`（`protocol.cc:193`），**不得自造转义**；确认后收 `points_home` 权威帧才重画并跳积分本页——**设备零本地算余额、零本地扣分、零乐观更新**。回引契约 §四 `:375`、D-12、arch §5.4 `:300`。
- **PDD-B7**：上行丢失兜底的**显式裁定**（不得默认、不得留空）——acceptance-author 须二择一并留痕：① 按删除族先例实现有界重发 + 对账（`points_page.h:184-186` `KPTS_DELETE_RESEND_MS 5000UL` / `KPTS_DELETE_RESEND_MAX 3`、`:191` `kidpal_points_delete_reconcile_hit`，实现在 `points_page.c:1021-1050`）；② 显式记为 accepted residual（唯一兜底 = W1 的 front pending 超时语音说明）。契约 §四未禁重发，故 ① 属包内实现、不扩契约；**任何情形下都不得在设备侧自行决定「超时即确认」**（那会把 fail-safe 翻成 fail-dangerous：未确认却扣分）。回引本 plan「跨包事实」第 5 条。
- **PDD-B8**：积分语境不因新子态丢失——`application.cc:1571-1573` 消费 `kidpal_points_ui_substate()` / `kidpal_points_ui_selected_id()` 的判定已纳入新子态：扣分确认覆盖层前台时发起的语音轮仍带积分语境（`kidpal_session_ctx` 的 `source_page` 正确），否则孩子在弹窗上问「我为什么扣了 5 分」会丢语境。回引 S-F6.3 补充规则（积分语境）、arch §5.2 ⑥A `:238`。

## PDD-C 组 · 零回归、canary 与固件侧 redeem 处置

- **PDD-C1**：`points_home` 解析与进度线几何零回归（窄读的关键收益）——`kidpal_points_home_parse:556`（含「revision / balance / target 必带、target 缺 name 或 points 即拒」）、四态判定 `kidpal_points_home_state:924`（正常 / 空账 / 数据未达 / 负余额）、进度线 `kidpal_points_progress:941`、刻度换算 `kidpal_points_scale_x:1203`、场景美术映射 `kidpal_points_scene_asset:1177` 的既有断言全绿；`points_device_ui.acceptance.c` 的 target / progress 断言**不改**（PROPOSAL §3.3 第 8 条），进度线与目标刻度不重画、四个预置场景美术不动（第 4 条）。回引 D-16、§3.3。
- **PDD-C2**：R2 回归 canary（additive，不改既有冻结件）——在本包新验收件里断言「语音轮结束回落原页而非首页」，与 `record_session_repair.acceptance.c` 的 seam [R5] `kidpal_story_render_page_state`（`:113` / `:118` / `:467` weak 定义 / `:942`）同源；**同时**两条字面结构锚必须继续绿：`chrome_ghost.acceptance.c:1069-1080` 以 `cg_find_def` 逐字锚 `void kidpal_render_node_voice_end(void)` 的定义存在性 + 函数窗口内须有 `kidpal_keybar_scene_reset(`（该锚自带 RED(infra) 文案「既有锚漂移, 须复核不得改判为绿」→ 漂移即红且不得降级），`:1082-1090` [CG-C4] 钉 `keybar.h` 四声明（`kidpal_keybar_scene_set` / `_get` / `_reset` / `kidpal_keybar_story_transition_slots`）。回引 commit `32534a67`、PDD-E4、`story_page.h:402`。
- **PDD-C3**：删除确认同族零回归——`points-delete-confirm` 的三手势、10 秒静默取消（`KPTS_DELETE_IDLE_MS` + `kidpal_points_delete_idle_step:1012`）、隐式 ack 与重发 / 对账（`:1021-1050`）、keyset 分页与删除重算的 host 与真机行为全部不变。复用同族布局坐标不得反向改变删除确认的版式（`kidpal_render_node.cc:1425` 整屏覆盖 + `:1235`/`:1251` 框内单行分录版式、列位整体右移进圆角框）。回引 D-10、§3.3 第 8 条。
- **PDD-C4**：固件侧 redeem 的两处 C 类 + **零行为改动**——`points_page.h:41` 的 `int delta;  /* 正数 = 加分、负数 = 兑换 */` 改为「负数 = 扣分（含兑换名目）」（契约 §1.3⑦ 落地后该 seam 注释与契约相反，且它是 builder 读得最勤的那类注释）；`view_router.c:97` 的负锚注释「（261104-k0-points-e2e-spike [G1]；契约 §1.4 add_points / **redeem_points** 行）」其契约指针已失效（§1.4 该行已删），改指 §1.4 `deduct_points` 行（`:260`）并保留 `redeem_points` 作「已退役动作不得复活成可路由」的负锚说明。**断言这两处 diff 只含注释行、零可执行语句改动**（防借此扩面到 target 校验或进度线几何，D-16 + §3.3 第 4 条）。回引 F-05。
- **PDD-C5**：导航与覆盖层同族零回归——`four_page_skeleton` / `story_cover_nav` / `reminder_overlay_unify` / `retract_p4_three_page` / `session_channel_resident` / `session_end_intent_longretry` 六件全绿：BOOT 四页循环与页点、封皮分层与逐层返回、提醒弹窗的覆盖 / 关闭 / 键路由、P4 三页收口与回落、通道常驻与 listen start/stop 边界与 60s 超时、会话结束落点，均不因新子态改变。**不得因新覆盖层多出一条回落分支**（与 requirements §2.1 结束通道一致）。
- **PDD-C6**：host 登记 append-only——`HOST_ACCEPTANCE_SRCS`（`firmware/main/test/host_app/main/CMakeLists.txt:25`）既有三条（`:368` `points_spike.acceptance.c` / `:378` `points_device_ui.acceptance.c` / `:387` `reward_goal_config.acceptance.c`）**逐字保留、零摘除**，新件登记行追加且**置于 host smoke acceptance 之前**（smoke 末位 = 最先执行、包 0 boundary 注册序守卫），并按既有块的 builder FIRST ACTION 注记体例写明登记守；注册序守卫（既有 TEST 5 / TEST 7 登记守）继续绿。回引 F-09、§3.3 第 8 条。
- **PDD-C7**：真机收口轮八项（PROPOSAL §5，owner = 本包，缺一不算收口）——① §1 七条业务目的逐条真机可观察（目的 4 须**四条独立取证**：缺事由 / 超余额 / 畸形意图 / 确认超时，每条都要有「孩子听到一句如实说明」的录音或串口实录 + 「屏上零 `points_home` 帧」的 front 日志）；② 模型判据边界三句式实际 action 取证（「兑换铅笔扣五分」/「扣20分」/「我要兑换游乐场」，三条都不得出现 `redeem_points`）；③ 确认环真机往返第一取证项，**消费端可观测**的完整链（front 下发 → 弹窗出现 → KEY → 上行 → 落账 → 屏上余额变化）+ 时延记数，**不接受生产者自证**；④ 部署序三件证据（本包烧板记录 + W1 的 front 部署记录 + prompt 四面核验）；⑤ 退役面机械清零核验（本包负责 `firmware/main/display/` 半 = 2 行 / 2 文件）；⑥ R2 canary 实跑（从 P2 发起扣分 → 取消 → 必须回 P2，不得回 P1）；⑦ 零回归守卫真机复核；⑧ 五条 additive 守卫全绿（引 W1 的 server pytest 结果，**不重跑、不改写**）。回引 §5、F-08、F-10。
