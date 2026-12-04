---
changeId: 261128-pfd-cloud-deduct
title: 云端扣分链路——deduct_points 三护栏、四条拒绝沿可见、确认环云端半、prompt 四面语义换向与 redeem census 三类处置
rigor: full
riskTier: high
sourceType: proposal
origin:
  ref: delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md
  upstreamFrozen: sha1:000a6e676104917f
  workstream: 261128-points-freeform-deduct
taskpackageRef: delivery/taskpackages/261128-pfd-cloud-deduct/taskpackage.json
reviewed-by: architect（/triage-change ③拆包分流 review 2026-11-28，findings F-01–F-12 + sign-off = workstream review.md）；门 1 待主线程另派
date: 2026-11-28
gateProfile: ["contract-drift", "state-machine", "security", "ai-cost-audit", "test-quality", "evidence-integrity", "docs-sync"]
dependsOn: ["261124-preset-points-config"]
mergeOrder: 79
---

# 背景摘录（workType = new-capability + remediation，两锚并取：新建型锚「现状与差距」、整改型锚「问题与根因」，均在 PROPOSAL §2）

## 现状与差距（新建型半）

已就绪的基础比 261103 那趟列车厚得多——积分数据域已 live 且经四轮真机收口，`deduct_points` 需要的全部机制都已在世，缺的只是一个新入口与护栏换向：

- **云端确定性单 writer 已在世**：`server/gateway/points.py` 的 `add_points`（`:545`）与 `redeem_points`（`:600`，函数体至 `:661`）共享同一把进程间锁临界区（`_critical:285`）、同一套 `command_id` 传输重放（`:616-622`）、同一条按 signed delta 匹配的短窗语义去重（`:629-637`，负值形态先例就在 `redeem_points`）、同一条 `_recompute_chain`（`:470`，redeem 内调用点在 `:649`）与原子写（`_write_state:436-460`）。
- **确认环的三个先例齐备**：云端发起的整屏覆盖层演出 = `char` view 与提醒弹窗；设备回执 = 渲染完成回 JSON-RPC 回执；front 按连接持有 pending + 超时巡检 = `pending_stop` 的 `PENDING_STOP_SECONDS` 10 秒窗口。ADR-022 理由段已逐条点名，本批不凭空造新机制。
- **语音注入链已在世且已验证**：`front_app.py:1081-1101` 的短窗去重分支已把 `build_speech_injection` + `_send_engine_leg_frames`（`:1091-1100`）跑通（2026-11-06 真机轮 F9 修复）。缺陷1 的收口是复用同一条链，不是新建音频通道（ADR-003）。
- **三面 anchors 已齐**：需求 v1.73 frozen（`780f8973`）、架构+契约 landed（`7e27fc63` / tree `982ee968`，landing-verifier PASS、`pre-merge-escalation-gate.mjs` 实测 PASS）、ADR-021 / ADR-022 已入档。

**差距四件，全部是「还没建」而非「坏了」**：① `points.py` 没有 `deduct_points`，负向写入的唯一入口是带目标锁的 `redeem_points`（锁在 `:625` `if int(points) != target_points`）；② front 没有确认环，`_consume_points_intent`（`:1029`）是「截获 → 立即执行 → 推帧」的单程链；③ 固件没有 `points_confirm` 分支（归 W2）；④ prompt 四面仍在教模型「兑换只认激活目标分值」，且缺陷2 的部署面对账从未做过。

**前置批次状态**：261124（预置分值可配）的架构+契约面已 landed（`ec195ec5`），但**其实现包尚未落 `plan.md`、尚未 launch**（2026-11-28 实查：`delivery/taskpackages/` 无 261124 条目，其 spine `anchors.imp` 仍为「待回填」、`status: in-flight`）。它是本包的硬前置，见下文「跨包事实」第 1 条。

## 问题与根因（整改型半）

**缺陷1 · front 拒绝静默。** 孩子在积分页说「兑换铅笔扣五积分」，模型正确产出 `control/redeem_points points=5`，front 按契约正确拒绝，但拒绝对孩子完全不可见——孩子听到模型的「好呀，用五积分兑换铅笔～」，然后什么都没发生。代码锚 = `front_app.py:1069-1073`：`except ValueError as exc:` → 注释「拒绝面：不落账、不推送、不透传（不伪造成功回执）」→ `log.warning(...)` → `return True`，零语音注入、零帧推送。真机证据 = 2026-11-26 21:19:04 / 21:19:35 两条 `points_intent rejected … redeem_points only accepts the active target value 100, got 5`。根因两层：① 架构级空白（arch §5.2 场景⑥A 原本只写「成功」与「短窗去重」两条出路，拒绝沿在架构面是空白，实现忠实于架构）——本批已填补（`:238` ⑥A 重写为加分支 / 扣分支双出路并明写「拒绝与超时沿一律可见」）；② 需求已 frozen 而实现只达半条（原 S-F6.3 AC3 自 v1.71 起就要求「温和拒答并说明」，实现只做了「不落账」半）——这是实现未达 frozen AC，不是需求缺口。**收口 = 本包**，复用 `:1091-1100` 已在世的注入链，无腿 / 注入失败 = 降级留痕、绝不阻断拦截消费。

**缺陷2 · 模型预宣结果。** 同一回合模型先说「好呀，用五积分兑换铅笔～」——在网关还没执行、账本还没写入之前就宣布了一个没有发生的结果；同轮还出现「积分本里的变动得由家长来处理」这类通道口径错话。`AGENTS.md:68` 已逐字明写「你也**不宣称已记账 / 已兑换成功**，只按网关推来的真实结果说话」——**规范在位而 live 行为违背**。**根因未定，这是本批唯一一处根因尚未查明的缺陷，故本包第一个切片是对账而非修改**：只有两种可能且修法完全相反——(a) live 上的 prompt 与仓内镜像漂移（部署面缺陷，改仓内 prompt 无用，必须修部署）；(b) 镜像一致但模型遵循度不足（需强化措辞并靠真机轮实证）。**不对账就改 prompt 可能白改。**

# 可行性判据

- **机制全部已在世，无需新造**：`deduct_points` 是 `redeem_points` 的护栏换向（拆掉 `:623-628` 的目标锁、换成「单笔 ≤ 当前余额」+「事由必填」），锁临界区、`command_id` 重放、短窗去重、`_recompute_chain`、原子写、回执接线六件全部复用；确认环的三个先例（覆盖层演出 / 渲染即回执 / per-connection pending + 10 秒巡检）齐备，ADR-022 明写「本决策不是凭空新机制」。
- **wire 已 frozen，两包只读消费**：契约 §1.3⑨（`:231-240`，含 `command_id` / `points` / `reason` / `balance_after` / `timeout_sec` 五键与生产纪律）、§四 `kidpal_points_confirm`（`:375`）、§1.4 `deduct_points` 行（`:260`）与表后段（`:262`）、§1.5 第 3 条白名单 9→10（`:272`）与第 7 条（`:276`）、§1.6 禁令句（`:281`）全部已 landed。本包不写 `docs/contracts/**`。
- **L0 backend slice 可独立验证，不需要真机**：`task-intake-and-slicing.md:201` 允许用 API 响应 / 状态 / 事件流独立验证、不要求用户可见 UI。假设备 WS 夹具先例 = `test_points_e2e_spike.acceptance.py:485` `_engine_to_device`，可完整驱动「截获 → 建 pending → 下发确认帧 → 回执 → 落账 → 推 `points_home`」与四条拒绝/超时沿。**代价如实标注：可独立验证 ≠ 可独立交付**（F-08），跨端往返的收口归 W2。
- **两处 live 相位可行**：PDC-E1 的部署面对账只需 ECS 只读访问（md5 + 实读摘录，不改 live）；PDC-E7 的 QQ 侧回执形状可在离线验收用 CLI 直调覆盖，真实 QQ 取证并入 §5 收口轮（owner = W2）。
- **spike-first 未命中，但强化句必须保留**：确认环是本仓第一个「front 持有 pending、跨设备往返」的写确认环，host 假设备夹具验不出真机 WS 时序 → 该往返是 W2 真机轮的第一取证项，且必须消费端可观测。本包不得以离线证据冒充该项。

# 跨包事实与共享冻结面约束（含跨切片边角）

1. **261124 是本包的硬前置（blocking edge，不是 mergeOrder 注记）**。两批同改 `server/gateway/points.py` 与同四份 deploy 声明面，且是**同文件内的行级交错**：261124 的刷新目标是 `kidpal-points-write/SKILL.md:36`（`redeem --points 40`）、`:105`（「现在激活的奖励要 40 分才能兑」）、`:160`（「游乐场 40 分（出厂默认激活）」）与 `kidpal-points-answer/SKILL.md:22`/`:26`/`:30`（40 分字面），而本包的退役目标是**同一批文件**的 `:36`/`:105`/`:132-139`/`:153`/`:172` 与 answer skill 的 `:32`/`:43`/`:49`。顺序颠倒会让 261124 去刷一个即将被删的动作，产生一次纯浪费的改动 + 一个必然的冲突面。**且本包的 1g changeManifest 基线 = 261124 落地后的 `points.py` 形状**（出厂种子 + state 内稀疏覆盖的合并单源，ADR-020），否则会写在旧硬编形状上。该边**目前未满足**（`dependsOn` 已按 spine changeId `261124-preset-points-config` 预填；若其实现包最终 changeId 不同，主线程须同步改 `dependsOn` 与 `launchPreconditions` 并重跑 `render-roadmap.mjs`）。两批的 live 部署与真机轮不共享（261124 零固件改动、独立部署只需云端重启）。
2. **包间文件所有权不相交**：本包 = `server/**`，W2 = `firmware/**`，交集 = ∅。唯一潜在重叠面是 `server/acceptance/**`——**它归本包 owning**，W2 不得写入 `server/**` 任何文件；W2 若需跨端验收，只能在 `firmware/main/test/**` 下新建独立文件并追加进 `HOST_ACCEPTANCE_SRCS`（`CMakeLists.txt:25`，既有条目 `:368`/`:378`/`:387`，只追加不摘除）。因此本包 changeManifest 不含任何 firmware 路径，W2 的两处固件 C 类注释（`points_page.h:41`、`view_router.c:97`）也不在本包 scope 内。
3. **合并序与部署序无关，但部署序是强推荐**：文件面不相交，谁先合并皆可不产生冲突；本包 mergeOrder=79 先于 W2 的 80，理由是 W2 的真机收口轮结构上要求本包已 live（W2 是本 workstream 收口轮 owner）。部署序 = 先烧固件（W2）→ 后部署云端（本包）→ prompt 四面与云端同窗铺放 + md5 核验，两步压在同一窗口内。四格中间态：F_new+S_old 零回归可接受；**F_old+S_new 安全但体验劣化**（旧固件 `view_router` 按 UNKNOWN 拒收 → 弹窗不出现 → front pending 10 秒超时不扣分，fail-safe，但孩子「说了扣分却什么都没发生」= 缺陷1 翻版，且若本包的超时语音注入已上线，孩子会听到一句无来由的「这次没扣成」）→ 由部署序排除。
4. **pending 是易失态，不落盘、不进 state、跨连接不恢复**（D-12）：`points/state.json` 形状零变化（无新键、无退役键），`deduct` 分录与既有分录同六键 `ENTRY_KEYS`（`points.py:108`），历史 `reason="兑换游乐场"` 分录原样保留可读可渲染（`_entry_shape_error:168` 只校验六键与类型，`reason` 为任意非空字符串，读侧零风险）。arch §5.4 渲染缓存行（`:300`）已把 pending `command_id` 定为掉电即失、不恢复。故本包**不做任何 state 迁移或键清理**（PROPOSAL §3.3 第 6 条）。
5. **确认提示语只由 front 注入，不由模型文本承载**（D-05 / spine q12=(a)）：与确认帧同刻的 `kidpal_speak` 走 `:1091-1100` 同款链。选 (a) 而非 (c)「两者都出」的理由 = (c) 会复制 dedup 路径已有的「双源话术」accepted residual，不在新环上复制。**但残留的既有 residual 不得被当缺陷顺手修**：「模型预宣 + 网关注入更正 = 孩子听到两句矛盾话」的抑制机制**另立批**（PROPOSAL §3.3 第 7 条），本包只以 prompt 禁令句强化 + 确认提示语改由 front 注入两条缓解。
6. **QQ 侧同开扣分但不走确认环**（D-11 / spine q6=(c)）：依据 S-F6.4 AC4「QQ 命令不依赖多轮澄清问答」硬约束。QQ 只经 `points.py` CLI（唯一 writer），单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；歧义、超余额、缺事由一次性普通文本报错，不追问、不调 `ask_user`（TECH-261030，且有冻结负锚看守）。CLI 子命令实现位在 `points.py:1276-1290` `_cmd_redeem`，退役须同步换 `_cmd_deduct`，其声明面 = `manifest.yaml:240` 的 note 子命令枚举。
7. **accepted residual 已裁，不得「顺手修掉」**（F-12 / ADR-021 决策⑤）：孩子可自行把余额扣到 0，且**加分侧仍任意金额自报即到账**（S-F6.3 AC2 本批不动）。这个不对称是裁过的——扣分有护栏 + 确认，加分两者都没有；账本完整性因此依赖事后审计（家长被动可查 + 既有删除更正通道），事前唯一刹车 = 确认弹窗。builder / verifier 若「顺手」给加分侧加上限，那是架构面暗改需求。不写成需求约束、不另立 debt（spine q15 human 2026-11-28 明示接受）。
8. **契约 §1.3⑨ 来源门禁的承载位是既有常量，additive 安全**：`display_schema.py:72` `POINTS_SOURCE_GATED_VIEWS`（消费点唯一在 `:245`）须扩入 `points_confirm`；全域 grep 确认**无任何冻结断言钉其成员或基数**，故为纯加法。相邻的 `:64` `SELF_PUSH_EXEMPT_CONTROL_ACTIONS` **零改动**（截获执行类 `add_points` / `deduct_points` 即便 self_push 仍恒拒，只有截获转发类 `start_organizing` / `end_session` 豁免）。
9. **相邻冻结锚扫查（起包自查，changeManifest 定稿后须复扫）**：本包 changeManifest 的目标符号与常量对既有冻结件的字面扫查已在拆包期做过一轮，命中清单与处置见下节「冻结验收处置」；planner 在 1g 定稿后须按 `task-intake-and-slicing.md`「相邻冻结锚扫查」节复扫一次，**扫查结果为空也要显式记一句「零命中」**。已核为零命中的邻近面：`.claude/scripts/` 38 个脚本 + `verify-gates.json` + `hooks/` 无任何一处硬编 view 基数、view 名清单、control action 名或 story 编号表（review.md §B 独立复核成立），故白名单 9→10 与 `redeem_points` 退役不触任何 gate 或登记表，**不立 governance 面变更**（PROPOSAL §3.3 第 10 条）。**1g 复扫（2026-12-02）结果 = 零命中**：扫 `.claude/scripts/`（48 件）+ `.claude/hooks/`（10 件）+ `.claude/verify-gates.json` + `.claude/scope-map.json` + `.claude/**` 全域，目标符号（view 名清单与基数 9、`redeem_points`/`deduct_points`、CLI 子命令 `redeem`、四个集合常量名、`kidpal_points*` 族、story 编号表、coverage marker `K0PTS`/`K1L`/`K3Q`、`server/gateway/points`、skill 名）全部零命中；扫查有效性已用阳性对照验证。三处良性邻接（`verify-gates.json:62` note 散文、`merge-driver.mjs` 自测夹具字符串、`crq-migrate.mjs` 历史路由表）均非 gate/登记表约束。
10. **UI-ready 判据的 human 豁免（launch 预检须放行并记 friction，不立 ARQ）**：human q11=(b) 不出图、真机轮看实物，豁免范围窄读后收窄为仅新增覆盖层 `points-deduct-confirm`（V9 指针不升版、主页不重画）。该判据无机器强制（全域 grep `uiReady` / `UI_DESIGN_VERSIONS` / `shoot_design` 于 `.claude/scripts` + `verify-gates.json` + `hooks` 零命中），依据列已载入 requirements §9 v1.73 行。

# 冻结验收处置（D-14 授权链的第三载体：「本包怎么改」）

**授权载体三处并存、分工不重叠**：契约变更记录段（`interface-contract.md:245`）答「为什么反转」+ workstream PROPOSAL §3.1 D-14 答「授权哪个包改」（human 触点② 盖 FROZEN）+ **本节答「本包怎么改」**。

## A. 授权反转两条（9 → 10）

| # | 文件与行 | 现文（逐字） | 本包改法 |
|---|---|---|---|
| ① | `server/acceptance/test_points_e2e_spike.acceptance.py:798` | `self.assertEqual(len(set(views)), 9,` | 字面 `9` → `10`，同行末尾的 RED 消息 `f"K0PTS-A3 RED: 白名单基数 {len(set(views))} != 9。"`（`:799`）随改为 `!= 10` |
| ② | `server/tests/test_points_spike_units.py:526` | `self.assertEqual(len(ds.VALID_VIEWS), 9)` | 字面 `9` → `10`；方法名 `test_whitelist_is_additive_nine`（`:525`）同步改名（去 `_nine`） |

**性质声明**：① 的载体是已 merged 的冻结验收件，改 `9`→`10` **含删除行**，故**不适用** `DEV-GOVERNANCE.md`「tighten-only 修订窗口」（该窗口的第 1 件是 `git diff -U0` 删除行数 = 0 的机器闸）；它是 **spec 修订授权的判据换代**。**处置义务**：在该文件 `REVISION LOG`（`:226`）**append** 一条带 `Reason` 与三载体指针的记录，**不改写既有条目**（先例形态 = 261115 批 §1.4 末记录段）。`test_points_spike_units.py` 属 `server/tests/` 单元面，无 REVISION LOG 义务，方法名同步改名即可。

## B. 必须保持绿的 additive 守卫（D-14 清单 (i)–(v)，逐条列名，不得动）

| 守卫 | 位置 | 性质（逐字判读） |
|---|---|---|
| (i) | `test_points_e2e_spike.acceptance.py:789-797` | 既有 7 view（`char`/`schedule`/`story_list`/`story_text`/`text`/`home`/`control`）逐个 `assertIn` + `points_home`/`points_ledger` 逐个 `assertIn`——additive「只增不减」纪律 |
| (ii) | `test_points_spike_units.py:527` | 子集断言 `{"points_home","points_ledger"} <= set(ds.VALID_VIEWS)` |
| (iii) | `test_story_cover_nav.acceptance.py:381-384` | **`assertNotIn("story_cover", ds.VALID_VIEWS, …)` 负锚，不是子集断言**（ADR-018 明确否决新增 `story_cover` view）。设计稿 §7.1 曾误称「子集断言」，PROPOSAL D-14 与 review F-11 已按实读订正——两者性质不同：负锚是「某 view 永不得进白名单」，子集断言是「某两 view 恒在白名单内」，混淆会误判哪条可以动 |
| (iv) | `test_points_e2e_spike.acceptance.py:762-764` | 拒绝沿零 `points_home` 帧。**缺陷1 的修复只注入语音、不推帧，该断言继续为真**——这是「拒绝可见」与「不伪造成功回执」两条纪律能同时成立的关键，改法不得为了「让孩子看见」而推帧 |
| (v) | `test_points_e2e_spike.acceptance.py:842-843` | target 缺四键必拒。窄读下 target 四键（`id`/`name`/`points`/`asset`）保留，**不反转** |

## C. 同型对撞（拆包期 C-1/C-2/C-4 + 1g 新查出 C-5；均经 D-14 授权后动）

按 portfolio-planner「跨包共享常量 / 共享冻结面交叉扫描」的**行为碰撞型**判据查出：本批改面撞既有冻结验收的正锚，冻结面优先、supersede 须走授权。四条（C-1/C-2/C-4 拆包期查出、C-5 由 1g 补查）的建议处置与 D-14 同源（都是已 landed 契约 §1.4/§1.5 的机械后果，不是改判据），但**授权须由门 1 判官与 human 认定后再动冻结件**：

| # | 位置与现文（逐字） | 冲突 | 建议处置 |
|---|---|---|---|
| C-1 | `test_points_e2e_spike.acceptance.py:903-906`：`for needle in ("add_points", "redeem_points"):` → `self.assertIn(needle, prompt, …)`，其中 `prompt = AGENTS_MD.read_text(...)`（`AGENTS_MD` 定义在 `:267` = `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`） | PROPOSAL §5 收口第 5 项要求 `grep -rn "redeem" server/deploy/` → **0 命中**（依据 = landed arch §5.5.5 逐字「`redeem_points` 已随 `261128-points-freeform-deduct` 退役，**不再出现在任何 prompt 面**」）。清零即红，两条纪律不能同时成立 | 反转成 `("add_points", "deduct_points")`，与 F-06 对 `:848` 的处置同型；REVISION LOG 同条 append |
| C-2 | `test_qq_points_channel.acceptance.py:782`：`("redeem 子命令", "redeem"),`（在 `:775` `test_k3q_a5_pins_machine_surface` 的 `pairs` 元组内，由 `missing = [label for label, needle in pairs if needle not in self.text]` + `assertEqual(missing, [])` 钉死） | 本包退役 `redeem` CLI 子命令、改 `deduct`，token 清零即红 | 反转成 `("deduct 子命令", "deduct")` |
| C-4 | `test_session_end_intent.acceptance.py:90`：`POINTS_ACTIONS = ("add_points", "redeem_points")`，驱动 `:369-375` 的「self_push 下仍恒拒」正锚（`:12` / `:336` docstring 同源） | **不会红，但会静默失效**：`display_schema.validate_display` 对未知 control 动作 fail-closed（`:174-176` `elif action not in FORWARDABLE_CONTROL_ACTIONS: return (False, ...)`），故 `redeem_points` 移出 `GATEWAY_DECISION_CONTROL_ACTIONS` 后该断言以「unknown / not forwardable」的理由继续绿——覆盖变成 vacuous，而 `deduct_points` 反而**零正锚** | 重指为 `("add_points", "deduct_points")`，`:12` / `:336` docstring 同步刷新。这条比红更危险，必须显式处置 |
| **C-5（1g 新查出，D-14 v1.2 授权 2026-12-02）** | `server/tests/test_points_spike_units.py:531-535`：`self.assertTrue({"add_points","redeem_points"} <= set(ds.GATEWAY_DECISION_CONTROL_ACTIONS))`，同方法 `:534-535` 另钉 `assertFalse({...} & set(ds.FORWARDABLE_CONTROL_ACTIONS))` | **会真红（不 vacuous）**：F-06 授权的成员换代后 `redeem_points` 不再在集合内；而契约 §1.5 第 3 条（`:272`）已明写其退役、不再是决定类成员，故保留旧成员不可行 | 两条断言成员换为 `("add_points","deduct_points")`，`add_points` 半逐字保留；落笔归 builder（`server/tests` 非 `**/acceptance/**`）。授权 = PROPOSAL D-14 v1.2 amend（human 2026-12-02，pod-events `human-decision` `8bf5d4be-…`） |

C-3（非断言，C 类文字刷新）：同 `test_points_e2e_spike.acceptance.py:138-148` 的文件头 D 面声明 docstring 仍写「完整兑换句只产 `control/redeem_points {points}`」，随批刷新为 `deduct_points` + `reason`。

## D. F-06 授权的成员换代（不是反转，是换成员 + 追加平行负锚）

- `test_points_e2e_spike.acceptance.py:848` `for a in ("add_points", "redeem_points"):` → 换成员为 `("add_points", "deduct_points")`；且 `∉ FORWARDABLE_CONTROL_ACTIONS` 那半必须继续绿（契约 §1.5 第 3 条：relay 对全部四个网关决定类恒拒；self_push 对 `deduct_points` 恒拒）。**注**：review F-06 写「`:846` 起的 for 循环」，实读该 `for` 在 `:848`（`:846` 是 `actions = getattr(...)` 行）。
- `test_points_device_ui.acceptance.py:843-845` 的 `assertNotIn("gw_points.redeem_points", inspect.getsource(front._consume_kidpal_control))` 是**活的负锚**（断言「网关决定类 control 动作在设备私有帧路径无写账入口」），退役后自然绿；按 F-06 同型**追加** `deduct_points` 平行负锚，并保留 `redeem_points` 负锚作为「已退役动作不得复活成可写入口」的守卫（收紧型、合法）。同文件 `:846` 的 `assertIn("gw_points.add_points", inspect.getsource(front._consume_points_intent))` 是**正锚、必须继续绿**——重构 `if/else` 分支时不得让该字面消失。
- 固件侧同型负锚 `firmware/main/test/points_spike.acceptance.c:693-694`（`kidpal_display_control_action("redeem_points") == K0_CTRL_UNKNOWN`）归 **W2**，本包不得写入。

# redeem census 三类处置义务（W1 的 1g 交付物，写死、不得推给下游）

**授权** = ADR-021 决策② + 契约 §1.4 表后段（`:262`）：契约表行删除 + front 保留**一个版本**的显式拒绝 + 语音说明（不静默、不当 `deduct_points` 执行），一个版本后移除。移除时点 = 下一个固件批顺带摘除（PROPOSAL §6 留根第 1 条，登记在 `crossPackageBehaviors` 防无人盯）。

**三类定义**：**A 类 · 真退役**（断言 redeem 门本身，抽样估算 10–20 行量级）；**B 类 · 换造数手段、断言语义等价保留**（占多数，把 redeem 当「产生一条负 delta 分录」的夹具）；**C 类 · 文字刷新**（docstring 与 coverage 注释）。

**census 口径（必须两轴，必须排除假阳性轴）**：

- 模式 = `redeem`（裸 token、大小写敏感）**∪** `兑换`；范围 = `server/**` + `firmware/main/**`，排除 `archive/`。
- **必须排除 `兑现`**：它在本仓测试散文里是通用中文动词（「已兑现 / 未兑现 / 最短兑现」= fulfilled），不承载兑换语义。实证 = `firmware/main/test/schedule_grid_16px.acceptance.c:54,174,1069,1088,1103`、`sd_card_mount.acceptance.c:68,106,821`、`chrome_ghost.acceptance.c:164`、`server/acceptance/test_story_fetch.py:37`。误纳会把 census 从 319/22 虚高到 **377 行 / 47 文件**，多出的 25 个文件全是噪声、使 census 不可用。
- 单轴英文窄模式系统性漏计 **206 行**（漏计最密处正是缺陷2 所在的 prompt 面与验收夹具），且有两个文件只在并集模式下出现（`server/tests/test_points_goal_units.py`、`firmware/main/display/points_page.h`）。

**拆包期实跑结果（供 1g 对账，不是替代 1g）**：`git grep` 两轴、tracked、排除 `archive/` = **321 行 / 24 文件**；PROPOSAL §3.5 写 **319 行 / 22 文件**，差 **+2 行 / +2 文件**。按 owning 面切分：**本包（`server/**`）= 303 行 / 18 文件**，其中测试面 11 件 = `test_points_ledger_core.acceptance.py` 81、`test_points_e2e_spike.acceptance.py` 39、`test_reward_goal_config.acceptance.py` 27、`test_points_spike_units.py` 26、`test_qq_points_channel.acceptance.py` 26、`test_points_cli_units.py` 13、`test_points_device_ui.acceptance.py` 9、`test_session_end_intent.acceptance.py` 4、`test_points_ledger_units.py` 3、`test_points_goal_units.py` 2、`test_record_dialogue_guide.acceptance.py` 2；生产面 3 件 = `points.py` 35、`front_app.py` 7、`display_schema.py` 6；prompt/部署面 4 件 = `kidpal-points-write/SKILL.md` 13、`kidpal-points-answer/SKILL.md` 6、`workspace-kidpal/AGENTS.md` 3、`manifest.yaml` 1。**W2（`firmware/main/**`）= 18 行 / 6 文件**（`points_spike.acceptance.c` 11、`points_device_ui.acceptance.c` 3、`reward_goal_config.acceptance.c` 1、`host_app/main/CMakeLists.txt` 1、`view_router.c` 1、`points_page.h` 1）。**1g 须重跑并显式解释与上游 319/22 的 2 行 / 2 文件差集**（不解释 = 拆包漏扫）。

**1g 实跑结果（2026-12-02，HEAD `3c03a651`，权威落点 = [`census-redeem.md`](census-redeem.md)）**：两轴 = **330 行 / 24 文件**（W1 `server/**` = **312 行 / 18 文件**；W2 = 18 行 / 6 文件，与拆包期零漂移）。较拆包期 321/24 的 +9 行全部来自 261124 合入（5 个文件各净增 1–2 行，其中 4 行在 REVISION LOG 内属 append-only 保留、5 行是活注释属 C 类必刷——`ledger_core:882/:1334`、`qq:512`、`cli_units:327/:328`）。**另补一条拆包期漏扫的轴**：单字缩写 `兑`（`grep -rnP '兑(?!换|现)'`）盲区 = 24 行 / 8 文件，其中 `server/deploy/openclaw-skills/workspace-main/AGENTS.md:250` 原不在 manifest 内，已按 1g 扩单通道加入（19→20 项）；`manifest.yaml:234` 同属该轴。`census-redeem.md` 载 M1-01 要求的 supersede 句（「PROPOSAL §3.5 的 319/22 是起草期估算，本 1g 实跑 330/24 为准」）。

**census 落点** = 本包的 1g 制品 [`census-redeem.md`](census-redeem.md)（随包证据入库，**不落 workstream 目录**：PROPOSAL §6 留根第 6 条 census 是 changeManifest 派生物、随包生命周期走；workstream 只保留 §3.5 的口径定义与三类授权，避免双源漂移）。收口时 integrator 的 docs-delta 引本包 census，不回抄。

**性质声明（防误报，必须写进 census 产物）**：321/319 行是**引用面规模，不是退役规模，更不是改动规模**。B 类换造数手段后断言语义等价保留；历史夹具里的 `兑换游乐场` 事由与儿童口语名目「兑换铅笔」在 v1.73 下**是合法保留项**（契约 §1.4 `reason="兑换铅笔"` 就是新语义的正例）；C 类只是文字刷新。真正的 A 类退役抽样估算在 10–20 行量级。**riskTier 不因这个行数升级为 critical**——它是工作量而非不可逆性，不构成 critical 三条触发条任一。

**已实读定位的分类样例（1g 从此起步，不是全部）**：

- **A 类**：`test_points_ledger_core.acceptance.py:189`（K1L-A4 coverage 映射行）与 `:818-869`（`test_k1l_a4_redeem_active_target_gate_and_real_redemption` 本体）、`:747` `assertEqual(redeem_entry["reason"], "兑换游乐场")`；`test_points_cli_units.py:323-333` `test_redeem_gate_rejects_zero_write` 三条拒因中前两条（余额不足 / 金额不符激活目标）随门禁退役，第三条（非正整数）在 `deduct` 下继续为真；`test_points_e2e_spike.acceptance.py:16` K0PTS-A2 兑换门半与 `:694-768` 本体；`test_qq_points_channel.acceptance.py:491-522` `test_k3q_a1_redeem_active_target_gate_negative`；`test_points_spike_units.py` `RedeemPointsTests` 五方法（`:210-255` 区）与 `:425-442`；`test_reward_goal_config.acceptance.py` 中「改值后**兑换门槛**联动」的 case（**该文件整体保留**，只逐条判门槛联动；「改值后**刻度**联动」的 case 必须继续绿）。
- **B 类**：`test_points_ledger_core.acceptance.py:724` 逐字 `pts.redeem_points(state, 40, now=_t(60))   # 50 -> 10`，下游 `:746-752` / `:784` / `:792` 消费该分录测删除重算、分页与 recent 形状 → 换成 `deduct_points(state, 40, "<名目>")`（余额前置满足即可）后分页 / 重算 / 形状断言全部等价保留；`test_points_device_ui.acceptance.py:427`；`test_points_ledger_units.py:262`/`:325`；`test_points_goal_units.py:271`（CLI 动词换 `deduct`）；`test_points_cli_units.py:136-148`（回执键集与负 delta）、`:473-480`（`command_id` 重放不重复扣）、`:261-267`（缺 `command_id` 为 usage error）。
- **C 类**：`points.py` 的模块 docstring 与 coverage 注释（`:7`/`:10`/`:26`/`:32` 区）、各测试件头部（`test_points_ledger_core.acceptance.py:62`/`:79`/`:135`/`:167`、`test_points_device_ui.acceptance.py:4`/`:28`/`:91`/`:121`/`:810`、`test_session_end_intent.acceptance.py:12`/`:336`、`test_record_dialogue_guide.acceptance.py:100`/`:298`、`test_points_e2e_spike.acceptance.py:138-148`）、`front_app.py:1029-1046` 的 `_consume_points_intent` docstring、`display_schema.py:53`/`:62`/`:148`/`:168-169` 注释；`test_points_ledger_units.py:185` 夹具 `reason="兑换"` 与 `test_points_goal_units.py:281` `["兑换游乐场"]`（历史名目快照不得被切换改写）属**合法保留项**，不得当 A 类清掉。

# F-07 两条残余形态与三条处置（本批最大实现陷阱）

**原形态（宽读）不成立**：删 target 全族 → `_load_full` 的 `active_target ∈ known_ids` 校验（`points.py:400-402`）失去同步 → live state fail-loud、整本账拒读。窄读下 target 全族**保留**（PROPOSAL D-16、arch §5.1.2 ADR-020 合并单源句全段保留、ADR-020 amend 注记「决策本体逐条继续有效、不加 superseded」），故作为设计变更的原形态不存在。**但两个残余形态真实存在**：

- **残余形态 (a) 过度删除冲动 —— host 测不出的 live-only 全量失效。** `redeem_points:623-628` 是 target 全族**唯一**充当「写入门禁」的位点，其余消费者全是读取/生产/校验位点（`_resolve_active` 另有 `:861`/`:951`/`:1035`，`_all_targets` 另有 `:308`/`:867`/`:946`，`_default_active_id` 另有 `:327`/`:397`/`:447`）。一个被交代「退役 redeem」的 builder 若推理「门禁拆了，这个函数里的目标查询就是死代码」并清扫出界，就会打到 `_load_full:400-402` 或 `_default_active_id:297-298` 或 `_write_state:447-448`。**host 夹具结构上触发不到**：全新 state 走 `_empty_full()`（`:321`，其 `active_target = _default_active_id()` ∈ PRESET ids），任何缺 `active_target` 键的 state 也走同一 fallback（`:397`）——唯一能触发 `known_ids` 失败的是一份**带显式非默认 `active_target` 的 state**，而这正是当前 ECS 的形态（自定义「游乐场 100 分」）、也正是 261124 收口三步之后会留下的形态（`preset-playground`）。所以失效是 **live-only、全量（整本账拒读）、且恰好落在 merge-order 前置跑完之后**。既有负锚 `test_points_ledger_units.py:432-437`（`active_target="ghost"` → `ValueError`）只覆盖「未知 id 被拒」，**覆盖不到「显式非默认但合法的 id 仍可读」**。
- **残余形态 (b) 移植不彻底 —— 静默违反 AC3 事由必填护栏。** `deduct_points` 最自然的实现路径是复制 `redeem_points`（它已具备 `command_id` 重放 `:616-622`、短窗去重 `:629-637`、`_recompute_chain` 调用 `:649`、回执接线）。若 `:623-628` 删得不彻底——例如保留 `active = _resolve_active(full)`（`:623`）并在缺事由时回退 `reason = f"兑换{active['name']}"`（`:629`）——结果是写下一条孩子从未要求的分录。这是**语义陷阱不是崩溃陷阱**，host 只在有「缺事由 → 拒绝且零分录」显式断言时才接得住。

**三条处置（全部落 acceptance，不由 builder 自裁）**：

1. **显式负向 scope 行**（= PROPOSAL D-16，逐字清单）：target 全族零改动——`PRESET_TARGETS:72`、`DEFAULT_TARGET:81`、`CUSTOM_TARGET_MIN_POINTS:89` / `CUSTOM_TARGET_MAX_POINTS:90` / `CUSTOM_TARGET_ASSET:91`、`_default_active_id:297`、`_preset_targets:301`、`_all_targets:306`、`_resolve_active:311`、`_load_full:400-402` 的 `known_ids` 校验、`_write_state:447-448` 的稀疏 `active_target` 写入、`get_active_target`、`list_targets`、`set_active_target`、`points_home` 载荷生产的 `target` 键（`:1035`）——**全部不在 changeManifest 内**。（行号锚判读注记：D-16 对 `get_active_target` / `list_targets` / `set_active_target` 给的 `:861` / `:867` / `:951` 是**各函数内的 target 族触点行**，def 分别在 `:858` / `:864` / `:923`；勿误判为漏引。）
2. **一条 live-shape 读取冒烟**（残余形态 (a) 的唯一机械兜底）：host 夹具里造一份带**显式非默认 `active_target`** 的 state（自定义 id 与 `preset-playground` 各一），断言本包改动后 `_load_full` 仍成功、余额与分录仍可读。既有夹具形状根本触发不到，故必须新建。
3. **一条「缺事由 → 拒绝 + 零分录 + 零 `points_home` 帧 + 有语音」断言**（残余形态 (b) 的兜底），与超余额 / 畸形意图 / 确认超时并列，共四条独立断言（PROPOSAL §5 第 1 项目的 4）。

**逃生门**：若发现必须改 target 全族才能完成 `deduct_points`（即 D-16 的负向 scope 被打破）→ **停，回本 workstream**（PROPOSAL §3.4 第 4 条）；这是 F-07 点名的陷阱触发信号，**不是可以就地扩 changeManifest 的普通扩单**。

# F-02 / F-03：prompt 四面的语义换向（不是 token 清零）

**五面清单**（PROPOSAL D-13 已把「三面」订正为「四面」；1g 补查出行 5 的 `workspace-main/AGENTS.md`，本包按 1g 扩单通道扩到五面）：

| # | 文件 | manifest 条目 | 本包改法 |
|---|---|---|---|
| 1 | `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` | `:206-209`（`verify: md5`） | `:66` 兑换段整段换向为扣分薄意图（`control/deduct_points {points, reason}`）；`:68` 禁令句随契约 §1.6 扩为「不得宣称已经记账 / 扣分 / 兑换成功，**也不得代替设备宣布确认结果**」；`:15` 积分问答回合行的「兑换只报『够 / 不够 + 差多少分』」换向（进度线语义保留、门禁语义消失）；顺带修「积分本里的变动得由家长来处理」这句通道口径错话 |
| 2 | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` | `:237-240`（`verify: md5`） | `:36` 子命令表 `redeem` 行 → `deduct`（含 `--reason`）；`:58` 事由由 CLI 取「兑换<激活目标名>」的句子删除（事由改由家长/孩子原文承载）；`:105-106` 一次性报错表的两行兑换门禁 → 换成超余额与缺事由两类；`:132-139` §6「兑换纪律」整节换向为扣分纪律（真实兑现后才扣 → 孩子/家长说的名目即事由）；`:153` 「减分只发生在兑换与删除重算」→「减分只发生在扣分与删除重算」；`:172` 切目标段的「之后兑换只认新的激活目标分值」删除（目标分值不再是写入门禁）；`:3`/`:9`/`:86` 描述与并集纪律文字刷新 |
| 3 | `server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md` | `:249-252`（`verify: md5`） | **语义换向，不是 token 清零**：`:32` 与 `:43` 逐字复述了被退役的门禁（「『能不能兑换 XX』→ 只报『够 / 不够 + 差多少分』，例如『还差 20 分，攒够就能换』」/「兑换类问题只有『够 / 不够 + 差多少』」），须改为「你想换什么随时可以扣，你现在有 N 分；目标还差 M 分」型口径（**进度线语义保留**——「离目标还差多少」在 S-F6.1 AC3 强化后是储蓄激励；**门禁语义消失**）；`:32` 另有一处**存量事实错误**「兑换由孩子按板子上的兑换键、网关执行器落账」——设备上不存在任何「兑换键」（requirements §2.3 权威键位矩阵无此键），本批之后确认更是弹窗而非按键，该句必须删掉；`:3`/`:8`/`:49`/`:51` 描述与只读纪律文字刷新（`:49` 的 `add / redeem` 换 `add / deduct`） |
| 4 | `server/deploy/manifest.yaml` | 自身即清单，**不部署** | 仅 `:240` 的 `note` 字段子命令枚举 `add/redeem/delete/show/recent/targets` → `add/deduct/delete/show/recent/targets`，并刷 `:234` 注释「家长在 QQ 里加/兑/查/删」→「加/扣/查/删」。**不得动同条目的 `owner: deploy.sh` / `verify: md5` / `restart: none` 三字段与 `dst`**——`test_qq_points_channel.acceptance.py:945-960` 的 K3Q-A7 正锚钉死这四件 |
| **5（1g 补查，manifest 19→20 项）** | `server/deploy/openclaw-skills/workspace-main/AGENTS.md` | `:210-213`（`verify: md5`，`dst=/root/.openclaw/workspace/AGENTS.md`） | `:250`「一切积分写动作（加/**兑**/查/删/目标配置）」→ 改「加/扣/查/删/目标配置」。这是 D-11 的 QQ 家长侧 actor 护栏；两轴 census 与 `grep -rn "redeem"` 对它**结构性失明**（单字「兑」），见 census-redeem.md 补盲轴节。已实读确认无任何冻结断言引用该文件，零授权风险 |

**两条核验并列、不互相替代**（F-02/F-03 的共同结论：md5 相等只证明部署保真、不证明语义正确，语义可以完全错而 md5 完全相等）：

- **机械面**：`grep -rn "redeem" server/deploy/` → **0 命中**（拆包期实跑起点 = **6 行 / 4 文件**：`manifest.yaml` 1、`AGENTS.md` 1、`kidpal-points-answer/SKILL.md` 1、`kidpal-points-write/SKILL.md` 3）。
- **语义面**：一条独立验收断言——answer skill 不得出现「够不够兑换 / 还差 N 分才能换 / 攒够就能换」这类门禁式答复口径（PROPOSAL §6 留根第 7 条：`grep` 清零只能证明 token 没了，证明不了语义换向）。判据字面归本包 acceptance-author，PROPOSAL 只钉「必须有」。

**md5 核验的口径订正（收口证据按此采集，不虚报）**：四面中只有三份 prompt 文件在 manifest 里有 live 对应件，`manifest.yaml` 自身是核验清单、不部署，故第四面只能做**仓内一致性核验**（note 的子命令枚举与实际 CLI 面对齐），不能做 md5 比对。`verify-deploy.sh` 恒 manifest 驱动、对全部条目一视同仁执行 md5 / marker 两路径（行尾归一 md5，repo CRLF 与 ECS LF 两侧可比），不为任何单文件设特例减免。

# 技术方案（planner+architect 预评）

> **留痕**：2026-12-02 · W1 Pod Step 1g · architect 只读 advisory 回执（效力声明：不豁免任何门、不改验收与 TaskPackage 事实、不构成通过判据；fixer 可拿证据反驳；意见与冻结验收冲突时以验收为准）。本节由 planner 汇总落盘，完整回执要点见下；census 权威产物 = [`census-redeem.md`](census-redeem.md)。

## 最高优先五件（builder 必读）

1. **`display_schema._points_floor` 是 `POINTS_SOURCE_GATED_VIEWS` 的第二消费点**（`:245` 判定后 `:246` 立即转调）。只把 `points_confirm` 加进 `:72` 集合而不给 `_points_floor`（`:85-125`）加分支，会让每帧 `points_confirm` 落进 `else # points_ledger` 兜底、因缺 `data["page"]` 被拒；`front_app.py:797-801` 随后静默 `return` 零帧（日志前缀还是误导性的 `story_display_push skipped`）。改法 = `else` 收窄为 `elif view == "points_ledger":`，新增 `elif view == "points_confirm":` 校验五键（`command_id` 非空 str / `points` 正整数非 bool / `reason` 非空 str / `balance_after` 整数 / `timeout_sec` 正数），末尾 **fail-closed 默认分支**（不得放行）。
2. **第五个部署面** = `server/deploy/openclaw-skills/workspace-main/AGENTS.md:250`（单字「兑」）；`grep -rn "redeem" server/deploy/` 对它失明，须用补盲轴 grep 核验（见 census-redeem.md）。
3. **C-5** = `server/tests/test_points_spike_units.py:531-535` 两条集合断言按 D-14 v1.2 换成员。
4. **C-4 型 vacuous 绿**：`session_end_intent` 重指后应同时判拒绝理由（含决定类语义、不含 `unknown / not forwardable`），防「重指了常量但漏加集合成员」的镜像复发。
5. **F-07(a) live-only 失效**：target 全族零改动 + live-shape 读取冒烟（显式非默认 `active_target` 两份夹具）不可省。

## 实现要点（architect advisory 摘要）

- **`deduct_points` 派生**：以 `points.py:656-717` 为模板，逐项保留正整数门（bool 排除）→ `_coerce_now`/`_coerce_command_id` → `with _critical(path)` → `command_id` 重放 → 短窗去重（`_find_duplicate(full, -int(points), reason, now_dt)`）→ `_recompute_chain` → revision +1 → 回执落表 → `_write_state`。三处换向：① 删 `_resolve_active` + 目标锁；② `reason` 改入参并做非空校验（**绝不回退 `f"兑换{active['name']}"`**，函数体内不得出现 `_resolve_active`/`_all_targets`/`_default_active_id`/`PRESET_TARGETS`/`DEFAULT_TARGET` 任一字面）；③ 余额护栏改 `if int(points) > int(full["balance"]): raise`（恰好等于余额放行）。日志 `kind=deduct`。
- **结构化拒绝回执**：执行器单源定义异常类（建议 `PointsReject(ValueError)`，继承 `ValueError` 保既有 `except ValueError` 语义零偏移），携带 `code` + 可播报数值（`balance`/`requested`/`shortfall`）；front 只查表装配话术、不另算数值。acceptance 只钉「结构化 + 含可播报数值 + 执行器单源」三性质，不钉字面形状。
- **front 确认环**：pending 存具复用 `front_app.py:1125` `weakref.WeakKeyDictionary()` 形具（键 = websocket，连接亡即回收，天然满足不落盘/跨连接不恢复）；**不得**塞进 `state.json`。超时巡检挂既有 tick 循环、独立常量 `POINTS_CONFIRM_TIMEOUT_SEC`（缺省 10，权威 = arch §6.5 第 4 条）。`points_confirm` 下发走 `_push_display_payload`（self_push=True 单源），`balance_after` 由 front 依 `read_state` 只读计算，**不带 `data.restore`**。上行 `kidpal_points_confirm` 挂 `_consume_kidpal_control`（`:1480`），**必须校验 `command_id` 属本连接 pending 闭集**（跨连接/未知/过期一律丢弃零落账）——这是防伪造确认的唯一机制。
- **`_POINTS_SINGLE_SOURCE_VIEWS`（`front_app.py:89`）与 `POINTS_SOURCE_GATED_VIEWS`（`display_schema.py:72`）同名近义、语义不同**：前者是薄载荷展开门，`points_confirm` **绝不进**；后者是来源门禁，必须进。改动处各加一句区分注释。
- **语音注入**：`:1090-1100` 当前嵌在 dedup 分支内，抽成模块级协程（保持三件：`build_speech_injection` 返 `None` 静默跳过 / `sent` 为假记 degraded / `except` 记 err 不外抛），dedup 与四条拒绝沿共用。抽取前 grep `points_dedup_speech_degraded` / `points_dedup_speech_err` 确认断言引用；`_send_engine_leg_frames` 签名不动。**守卫 (iv)（`:779-780`）继续为真**：拒绝沿只注入语音、零 `points_home` 帧。
- **front 既有结构锚相容**：`test_points_device_ui.acceptance.py:856-859` `gw_points.add_points` 字面必须继续在 `_consume_points_intent` 源码中；`:860-865` 全模块 `gw_points.add_points(` 计数 = 1 必须继续绿（不得为回执补写新增第二调用点）；建议按 F-06 同型追加 `deduct_points(` 计数 = 1 平行正锚。
- **CLI 形态（planner 裁定）**：`_cmd_deduct` **只保留旗标形** `deduct --points N --reason TEXT [--command-id ID]`，**砍掉 legacy 位置形**（位置形可绕过「事由必填」护栏）；`_cli_usage` 两行、`write SKILL:36` 子命令表、`manifest.yaml:240` note 同步。`test_points_spike_units.py:460-466` 的 usage-error case 按新形重写（不是换词）。
- **F-07(a) 夹具**：落 `server/tests/test_points_ledger_units.py`（与 `:432-437` ghost 负锚同文件），用 `json.dump` 写两份最小 state，显式带 `"active_target": "preset-playground"` 与一份真实自定义 id（先 `add_custom_target` 造 id），断言 `_load_full`/`read_state` 成功、余额与逐条前后余额可读。变异判别力（验证断言有齿、不是要改 target 族）：删 `known_ids` 的自定义并集 → 自定义那份转红；让 `_preset_targets()` 不应用稀疏覆盖 → `preset-playground` 那份转红。
- **prompt 五面次序**：**PDC-E1 live md5 对账 + 实读摘录必须在任何仓内 prompt 编辑之前采集入库**（`verify-deploy.sh` 恒 manifest 驱动；仓内一改 live 即报漂移，事后无法区分既有漂移与自造漂移）。`points.py` 自身也是 manifest 登记的部署件，live 窗口须同时覆盖 `points.py` + 五份声明面。改后三条并列自检：① `grep -rn "redeem" server/deploy/` → 0；② **补盲轴** `grep -rnP '兑(?!换|现)' server/deploy/` → 0；③ answer SKILL 语义断言（禁门禁式口径、进度线语义保留、删「兑换键」存量事实错误）。
- **REVISION LOG 纪律**：`test_points_e2e_spike.acceptance.py:227` 节既有条目**一字不改**，W1 新条目 append 于 `:260` 之后，带 `Reason` + 三载体指针（契约变更记录段 / PROPOSAL D-14 / 本 plan.md）；**新条目不得写裸行号**（261124 已踩：append 自身推移行号使指针在写下时即失效），用符号名 + 断言语义，必须给行号时加「as of <commit>」。
- **`_cmd_deduct` 与 `_CLI_COMMANDS`**：`redeem` 表项删除、`deduct` 表项登记；`_cmd_redeem` 退役。front 收到 `control/redeem_points` 时**保留一个版本**的显式拒绝 + 语音说明（PDC-B7），不移除、不静默、不当 `deduct` 执行。

## 行号锚漂移（261124 合入导致；builder 按此读，勿按旧号）

- `points.py`：`ENTRY_KEYS:111` / `_critical:288` / `_default_active_id:300` / `_preset_targets:304` / `_all_targets:309` / `_resolve_active:325` / `_empty_full:335` / `_load_full:420` / `active_target` fallback `:449` / `known_ids` 校验 `:452-454` / `read_state:470` / `_write_state:490-523`（`os.replace` `:517`）/ 稀疏 `active_target` 写入 `:501-502` / `_recompute_chain:526` / `add_points:601` / `redeem_points:656-717` / command_id 重放 `:672-678` / 目标锁 `:679-684`（判据 `:681`）/ `reason` 回退 `:685` / 短窗去重 `:686-693` / 余额护栏 `:694-696` / `_recompute_chain` 调用 `:705` / `get_active_target:914` / `list_targets:921` / `set_active_target:980` / `build_points_home:1155` / `target` 键生产 `:1166` / `_cmd_redeem:1408-1422` / `_CLI_COMMANDS` 表项 `:1620` / `PRESET_TARGETS:76` / `DEFAULT_TARGET:88` / `CUSTOM_TARGET_*:92-94`。
- 零漂移文件：`front_app.py`（`_consume_points_intent:1029`、静默拒绝 `:1069-1073`、dedup `:1081-1101`、注入 `:1091-1100`、`_POINTS_OBSERVED:1125`、`_consume_kidpal_control:1480`、`_push_display_payload:790`、relay `:2046`）；`display_schema.py`（`VALID_VIEWS:33`、`GATEWAY_DECISION:56-57`、`SELF_PUSH_EXEMPT:64`、`FORWARDABLE:67`、`POINTS_SOURCE_GATED:72`、`_points_floor:85-125`、`validate_display:135`、未知动作 fail-closed `:176-177`）。
- 冻结验收件：`e2e_spike` 基数 `:815-816`、守卫 (i) `:806-813`、守卫 (iv) `:779-780`、守卫 (v) `:856-860`、F-06 `:865`、C-1 `:919-923`、REVISION LOG `:227`（新条目 append `:260` 后）；`spike_units` 方法名 `:527`、基数 `:528`、守卫 (ii) `:529`、C-5 `:531-535`、RedeemPointsTests `:206-262`；`qq` K3Q-A1 `:504-540`、C-2 `:800`（pairs `:795-809`）、K3Q-A7 `:963-977`；`session_end_intent` `:90`（消费 `:368-375`）；`ledger_core` K1L-A4 `:842-903`、B 类造数 `:747`、历史名目断言 `:770`；`reward_goal_config` K4G-A5 `:498-522`、K4G-A9 `:702-758`；`device_ui` 负锚 `:852-855`、正锚 `:856-859`、计数钉 `:860-865`；`ledger_units` ghost 负锚 `:432-437`；`story_cover_nav` 守卫 (iii) `:381-384`。

# 铁律约束

- **单 writer 不破**：`points/state.json` 的内部结构只由 `points.py` 拥有；front API 与 QQ CLI 都进入同一执行器，设备只显示权威结果，OpenClaw 不直接持写路径（ADR-018 / ADR-020 决策本体逐条继续有效，不加 superseded）。任何入口不得接收模型提交的权威余额、目标 id、分录 id、revision 或游标作为写入事实。
- **负余额只出现在删除重算路径**：扣分护栏「单笔 ≤ 当前余额」使扣分路径永不产生负余额（契约 §1.3⑦ 生产纪律，`display_schema` 的 floor 不得为此放开）；`points_confirm.balance_after` 是 front 只读预览值、**不落账**，权威余额只在设备确认回执到达、执行器真写入后由 `points_home` 帧承载。
- **拒绝可见 ≠ 伪造成功**：四条拒绝/超时沿必须各有一句可播报的如实说明，但**零 `points_home` 帧、零落账、`state.json` 零写入**；守卫 (iv)（`:762-764`）继续为真是这条铁律的机械表达。
- **两类幂等分离**：稳定 `command_id` 处理传输重试（同 id 重放返首次结果、零新增分录、revision 不变）；短窗语义去重处理用户重复表达（按 signed delta 匹配，负值形态先例在 `redeem_points:630`）。新的用户回合即使文案相同也不得复用旧 `command_id`。
- **pending 易失**：按连接持有、不落盘、不进 state、跨连接不恢复；超时丢弃即丢弃，不得补写、不得转为「默认确认」。
- **模型零写权、零权威字段生成**：`points_confirm` 完整载荷只能由 front 依 `points.py` 只读状态计算产生；`deduct_points` 是截获执行类，relay 与 self_push 双路径恒拒（契约 §1.5 第 3 条）。`points_confirm` 是**前台覆盖层演出帧**，`data.restore` 键在它上面无意义、不得出现。
- **不改 spec、不改契约**：不得修改 `docs/requirements.md`、`docs/architecture.md`、`docs/contracts/**`、`docs/decisions/ADR.md`。发现 `points_confirm` 帧形状或 pending 环与契约冲突 → 停，走逃生门第 1 条（`/arch-change` + architect-reviewer 四分类）；发现 B 类无法保持断言语义等价 → 停，走逃生门第 2 条（不得在 Pod 内自裁保留一个契约已退役的动作）；发现必须改 `.claude/**` 或新增机械闸 → 停，走逃生门第 3 条；发现 target 全族必须改 → 停，走逃生门第 4 条；发现需求语义缺口 → 停，走逃生门第 5 条；changeManifest 不够（普通情形）→ 走逃生门第 6 条（planner 带根因假设回 architect 的 1g 扩单通道，唯一扩单通道）。
- **不扩面**：PROPOSAL §3.3 十条非目标逐条有效，其中与本包直接相关的防扩面项 = 不做云端→家长主动推送、不做加分侧上限护栏、不做语音删除、不退役奖励库/进度线/预置四场景/家长可配分值、不动两条 261126 debt、不做 state 迁移或键清理、不解决「两句矛盾话」的抑制机制、不动 §7.5 列明的验收件、不立 governance 面变更。三个验收件（`test_reward_goal_config.acceptance.py` / `test_points_goal_units.py` / `firmware/main/test/reward_goal_config.acceptance.c`）**不退役**；`HOST_ACCEPTANCE_SRCS` 既有登记**不摘除、只按需追加**（该条属 W2 面，本包不得写入 firmware）。

# demo 证据形态（与 roadmap ③ 一致）

- **PDC-E1 部署面对账证据**：三份 prompt 面的行尾归一 md5「仓内 vs live」对比表 + live 文件实读摘录（含 `AGENTS.md` 积分节与 answer skill 的兑换问答口径原文）+ 二择一结论（部署漂移 / 遵循度不足）与据此选择的修法。**采集时点必须在任何仓内 prompt 编辑之前。**
- **server pytest**：`deduct_points` 三护栏（含余额边界 3 说扣 5、恰好等于余额、正整数门、bool 排除）、`command_id` 重放、注入时钟的短窗去重（负 delta 形态）、`_recompute_chain` 重算与原子写、四条拒绝/超时沿、live-shape 读取冒烟（自定义 id + `preset-playground` 各一）、QQ CLI `deduct` 回执键集与一次性报错的 RED→GREEN 与变异证据。
- **确认环云端半的假设备 WS 证据**：完整往返（截获 → pending → `points_confirm` 下发 → 回执 → 落账 → 恰一帧 `points_home`）+ 超时丢弃不落账 + 跨连接不恢复 + `points_confirm` 来源门禁（引擎 display 流拒转、self_push 放行）。**不得声称任何孩子可见的结果。**
- **冻结验收处置证据**：两条授权反转的 diff + REVISION LOG append 条目原文 + 五条 additive 守卫 (i)–(v) 全绿 + C-1/C-2/C-4 三条的授权凭据指针与反转 diff + F-06 的成员换代与追加负锚。
- **census 产物**：逐行 A/B/C 分类表（一文件一行、给出该文件内每类的行号区间与处置），形态比照 `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` §3.2 的 17 文件 A–E 分类表；含与上游 319/22 的差集解释与「引用面规模 ≠ 退役规模」的性质声明。
- **prompt 四面证据**：`grep -rn "redeem" server/deploy/` 的 0 命中输出（附起点 6 行 / 4 文件对照）+ answer skill 语义断言的实跑 + manifest `:240` note 与 CLI 面一致性核验。
- **live 相位**：真实 QQ 发一条带唯一 canary 事由的扣分命令 → 单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；另发一条歧义命令 → 一次性普通文本报错、不追问。（§5 收口轮的七条业务目的逐条真机可观察、模型判据边界三句式取证、确认环真机往返第一取证项、部署序三件、R2 回归 canary 归 W2 owner，本包只提供其前置 = merged + live 部署 + prompt 四面铺放与 md5 核验。）
- **本包不占用独立真机 UI 配额**（L0 backend slice）；跨端联合真机轮 owner = W2。

# 验收方向（acceptance-author 细化，非冻结）

> 本节是拆包期给出的**断言方向与承重判据**，不是冻结验收。`acceptance` / `acceptanceTestsFile` / `redBaselineResult` 在 `taskpackage.json` 中保持空骨架，由 Pod 内 acceptance-author 唯一产出并冻结（`task-intake-and-slicing.md:300`；261115 批门 1 F-04 先例：拆包侧预写这三面 = 越过唯一写点）。planner 在 Step 8b 核对忠实度（AC 回引号集与 `sourceRefs` 一致 + story 补充规则逐条有落点 + 断言方向不弱于、不钉反）。

## PDC-A 组 · `points.py` 执行器面

- **PDC-A1**：`deduct_points` 三护栏——单笔 ≤ 当前余额（余额 3 说扣 5 → `ValueError` 且零落账、零 revision 变化；恰好等于余额 → 允许）、事由必填（空 / 空白 / `None` / 非字符串 → `ValueError` 且零分录，**绝不回退成 `f"兑换{active['name']}"`**）、永不扣成负（护栏成立后扣分路径的 `balance_after` 恒 ≥ 0）。回引 S-F6.3-AC3、D-01、D-02、F-07 残余形态 (b)。
- **PDC-A2**：复用既有单 writer 机制的等价性——`deduct_points` 与 `add_points`（`:545`）共享 `_critical`（`:285`）进程间锁、`command_id` 传输重放（`:616-622`，同 id 重放返首次分录 id、零新增分录、revision 不变）、按 signed delta 的短窗语义去重（`:629-637`，注入时钟：窗内同负分值 + 保守归一化事由 → duplicate 回执 + 当前权威余额；窗外 → 合法新命令）、`_recompute_chain`（`:470`，redeem 内调用点 `:649`）全量重算与逐条前后余额链、`_write_state`（`:436-460`）的 tmp + `os.replace` 原子写与失败旧状态完整。回引 D-01、arch §6.5、契约 §1.4。
- **PDC-A3**：target 全族零改动（D-16 负向 scope 的机械表达）——D-16 逐字清单的 13 个符号 / 常量（`PRESET_TARGETS:72`、`DEFAULT_TARGET:81`、`CUSTOM_TARGET_*:89-91`、`_default_active_id:297`、`_preset_targets:301`、`_all_targets:306`、`_resolve_active:311`、`_load_full:400-402` 的 `known_ids` 校验、`_write_state:447-448` 的稀疏 `active_target` 写入、`get_active_target`、`list_targets`、`set_active_target`、`points_home` 的 `target` 键生产 `:1035`）在本包 diff 内**命中 0**。回引 D-16、F-07、ADR-020 amend 注记（`ADR.md:177`）。
- **PDC-A4**：**live-shape 读取冒烟**（F-07 残余形态 (a) 的唯一机械兜底，既有夹具结构上触发不到）——夹具造两份带**显式非默认 `active_target`** 的 state（一份自定义 id、一份 `preset-playground`），断言本包改动后 `_load_full` / `read_state`（`:416`）仍成功、余额与分录逐条可读、`known_ids` 校验未被打断。既有负锚 `test_points_ledger_units.py:432-437`（`active_target="ghost"` → `ValueError`）必须继续绿——它只覆盖「未知 id 被拒」，覆盖不到「显式非默认但合法的 id 仍可读」。回引 F-07、PROPOSAL §3.4 逃生门第 4 条。
- **PDC-A5**：CLI 面换代——`deduct` 子命令（实现位对照 `points.py:1276-1290` `_cmd_redeem`）的 `--points` / `--reason` / `--command-id` 与单行 key=value 回执键集（含 `delta=-N`）、缺 `command_id` 为 usage error、同 `command_id` 重放不重复扣；`redeem` 子命令退役后调用它得到一次性普通文本报错（不是 traceback、不是静默成功）。回引 D-11、S-F6.4-AC1/AC4、F-06。

## PDC-B 组 · front 确认环与拒绝沿

- **PDC-B1**：完整确认往返（假设备 WS，夹具先例 `test_points_e2e_spike.acceptance.py:485` `_engine_to_device`）——投 `control/deduct_points {points:5, reason:"兑换铅笔"}` → front 建 pending 且**零落账**（`state.json` 字节不变）→ 设备腿恰收一帧 `points_confirm`（五键齐、`balance_after` = 当前余额 − `points`、`command_id` 由 front 生成、无 `restore` 键）→ 回投 `kidpal_points_confirm` 携带同一 `command_id` → 落账恰一条 `delta=-5` → 恰一帧 `points_home` 带权威新余额。回引 D-03、D-04、契约 §1.3⑨ / §四。
- **PDC-B2**：pending 易失性（D-12）——pending 不落盘（`state.json` 无新键、字节不变）、不进任何持久结构；换连接（新建 websocket）后原 pending 不恢复、原 `command_id` 的迟到回执不产生落账；模拟重启后零幽灵确认。回引 D-12、arch §5.4 `:300`。
- **PDC-B3**：超时沿——注入时钟走到 `timeout_sec`（缺省示意 10 秒）→ pending 丢弃、零落账、零 `points_home` 帧、有一句语音注入；**不得把超时当确认**（超时即确认会把 fail-safe 翻成 fail-dangerous）。回引 D-08、契约 §1.3⑨、PROPOSAL §5 第 1 项目的 4。
- **PDC-B4**：四条拒绝 / 超时沿的独立断言（缺事由 / 超余额 / 畸形意图 / 确认超时）——每条同时满足四件：`build_speech_injection` + `_send_engine_leg_frames` 注入恰一次（复用 `front_app.py:1091-1100` 同款链）、零 `points_home` 帧、零分录、`state.json` 零写入。**守卫 (iv)（`test_points_e2e_spike.acceptance.py:762-764`）必须继续绿**——「拒绝可见」与「不伪造成功回执」两条纪律同时成立的关键就在这里，不得为了让孩子看见而推帧。回引缺陷1（`front_app.py:1069-1073`）、D-06、S-F6.3-AC3。
- **PDC-B5**：注入降级不阻断——无引擎腿（`upstream=None` / 直调 / 离线）或 `_send_engine_leg_frames` 抛异常时：留一条降级 warning、拦截消费与拒绝语义不变、绝不外抛炸连接、绝不因为「说不了话」而放行落账。回引 D-05、ADR-003、NFR-OFF-1。
- **PDC-B6**：来源门禁与决定类恒拒——`points_confirm` 加入 `POINTS_SOURCE_GATED_VIEWS`（`display_schema.py:72`，消费点唯一在 `:245`，全域 grep 确认无冻结断言钉其成员或基数 → additive 安全）后：引擎 display 流来源的完整 `points_confirm` 帧一律拒转、front self_push 放行；`VALID_VIEWS`（`:33`）扩到 10；`GATEWAY_DECISION_CONTROL_ACTIONS`（`:56-57`）成员换代后 relay 对四个网关决定类恒拒、self_push 对 `deduct_points` 恒拒；`SELF_PUSH_EXEMPT_CONTROL_ACTIONS`（`:64`）**零改动**（仍只 `start_organizing` / `end_session`）。回引 D-04、契约 §1.5 第 3 条（`:272`）、F-06。
- **PDC-B7**：`redeem_points` 的「一个版本显式拒绝 + 语音说明」——front 收到 `control/redeem_points` 时**不静默、不当 `deduct_points` 执行**，而是拒绝 + 一句语音说明；该路径的存在与语义有断言看守。移除时点归下一个固件批（PROPOSAL §6 留根第 1 条），已登记在 `crossPackageBehaviors` 防无人盯。回引 ADR-021 决策②、契约 §1.4 表后段（`:262`）。
- **PDC-B8**：结构化拒绝回执由执行器单源产生（D-06 / D-07）——回执含 reason code 与可播报数值（当前余额 / 还差多少），front 只装配话术、**不另算数值、不返回裸异常字符串**；reason code 的字面枚举与字段名归实现（spec-silent 留根，D-07），故断言只钉「结构化 + 含可播报数值 + 执行器单源」三性质，不钉字面形状。回引 D-06、D-07、arch §5.1.2 `:207`、契约 §1.5 第 7 条（`:276`）。

## PDC-C 组 · prompt 四面、census 与冻结验收处置

- **PDC-C1**：D-14 授权的两条基数反转 + 五条 additive 守卫——`test_points_e2e_spike.acceptance.py:798`（含 `:799` RED 消息内的 `!= 9`）与 `test_points_spike_units.py:526` 的 9→10 落地、`:525` 方法名 `test_whitelist_is_additive_nine` 同步改名；守卫 (i) `:789-797` 逐个 `assertIn`、(ii) `spike_units:527` 子集断言、(iii) `test_story_cover_nav.acceptance.py:381-384` **`assertNotIn` 负锚**、(iv) `:762-764` 拒绝沿零 `points_home` 帧、(v) `:842-843` target 缺四键必拒，五条全绿；`REVISION LOG`（`:226`）**append** 一条带 `Reason` 与三载体指针（契约 `:245` / PROPOSAL D-14 / 本 plan.md）的记录且**既有条目零改写**（该改动含删除行，不适用 `DEV-GOVERNANCE.md` 的 tighten-only 修订窗口，性质 = spec 修订授权的判据换代）。回引 D-14、F-11。
- **PDC-C2**：三条新查出的同型对撞按授权处置——C-1（`e2e_spike:903-906` 的 AGENTS.md `redeem_points` 正锚）、C-2（`qq_points_channel:782` 的 `("redeem 子命令", "redeem")` needle）、C-4（`session_end_intent:90` 的 `POINTS_ACTIONS`）。**授权凭据必须在场**（门 1 verdict + human 过目记录）才可动这三处冻结件；动后 C-1 / C-2 的 `deduct_points` 正锚与 C-4 的重指各有断言看守，且 **C-4 不得停留在「以 `unknown / not forwardable` 理由意外绿」的 vacuous 形态**（`display_schema.py:174-176` 对未知动作 fail-closed，故不重指也不会红——静默覆盖失效比红更危险）。C-3（`e2e_spike:138-148` 文件头 docstring）属 C 类文字刷新。回引 roadmap ④「授权缺口」节、F-06 同型处置。
- **PDC-C3**：prompt 四面机械清零 + 语义断言——`grep -rn "redeem" server/deploy/` → **0 命中**（拆包期实跑起点 = 6 行 / 4 文件：`manifest.yaml` 1、`AGENTS.md` 1、`answer SKILL` 1、`write SKILL` 3）；`manifest.yaml:240` note 的子命令枚举与实际 CLI 面一致，且同条目 `owner: deploy.sh` / `verify: md5` / `restart: none` / `dst` 四件**零改动**（K3Q-A7 `test_qq_points_channel.acceptance.py:945-960` 必须继续绿）；**一条独立语义断言**（token 清零证明不了语义换向，PROPOSAL §6 留根第 7 条）：`kidpal-points-answer/SKILL.md` 不得出现「够不够兑换 / 还差 N 分才能换 / 攒够就能换」门禁式口径、进度线语义（「离目标还差多少」）保留、`:32` 的「孩子按板子上的兑换键」存量事实错误已删；`kidpal-points-write/SKILL.md` 的 K4G-A9 族（`test_reward_goal_config.acceptance.py:669-716`：三个 target 动词 / `5–200` 出界模式 / 四类目标错误一次性话术 / `targets` 只读列举 / 「切目标前先用 targets 拿 id」纪律）与 K3Q-A5 的 `ask_user` 负锚、禁直写 `state.json` 与 schedule 残留负锚族、`workspace-kidpal` 只读边界声明全部继续绿。回引 F-02、F-03、arch §5.5.5（`:341` 标题 / `:351` 积分静态语义）。
- **PDC-C4**：逐行 A/B/C census 产物在场——两轴模式（`redeem` 裸 token 大小写敏感 ∪ `兑换`，**显式排除假阳性轴 `兑现`**）、一文件一行、给出该文件内每类的行号区间与处置，形态比照 `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` §3.2；含与上游 319 行 / 22 文件的差集解释（拆包期实跑 = 321 行 / 24 文件）与「引用面规模 ≠ 退役规模 ≠ 改动规模」的性质声明；A 类逐条有退役凭据、B 类逐条有「断言语义等价保留」的说明、C 类逐条指明刷新位置。落点 = 本 plan.md 或本包 1g 回执件，**不落 workstream 目录**。回引 D-15、PROPOSAL §3.5、F-04、§6 留根第 6 条。
- **PDC-C5**：部署面对账证据在场且**采集时点早于任何仓内 prompt 编辑**——三份 prompt 面的行尾归一 md5「仓内 vs live」对比表 + live 文件实读摘录（含 `AGENTS.md` 积分节 `:15`/`:66`/`:68` 与 answer skill `:32`/`:43` 的兑换问答口径原文）+ 二择一结论（(a) 漂移 = 修部署 / (b) 一致 = 强化措辞）+ 据此选择的修法。理由 = `verify-deploy.sh` 恒 manifest 驱动、对全部条目一视同仁执行 md5 / marker 两路径核验，仓内一改 live 即报漂移，事后无法区分既有漂移与自造漂移。回引缺陷2、F-10 🟡(a)、PDC-E1。
- **PDC-C6**：QQ 侧一次性可判（D-11）——扣分命令带唯一 canary 事由 → 单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；歧义 / 超余额 / 缺事由 → 一次性普通文本报错、**零追问、零 `ask_user`**（TECH-261030）；QQ 侧**不产任何 `points_confirm` 帧**（不走确认环）；`recent` 回执如实列出每条扣分的事由、分值、变动前后余额与时间（被动可查，**不建任何云端→家长主动推送通路**）。回引 D-11、S-F6.4-AC1/AC2/AC4、PROPOSAL §3.3 第 1 条。
- **PDC-C7**：accepted residual 不被「顺手修掉」（F-12）——负向断言：本包 diff 内**不得出现任何加分侧上限护栏**（S-F6.3 AC2「加分任意金额、自报即到账」本批不动），也不得出现「模型预宣抢话抑制」机制（PROPOSAL §3.3 第 7 条另立批）。回引 ADR-021 决策⑤、spine `openQ.q15`、F-12。
