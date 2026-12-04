---
workstream: 261128-points-freeform-deduct
workType: [new-capability, remediation]
status: frozen
freezeState: frozen
opened: 2026-11-28
upstreamRefs:
  - "delivery/intake/261128-points-freeform-deduct.md"
  - "delivery/intake/261128-points-freeform-deduct.design.md"
  - "docs/requirements.md §9 v1.73（2026-11-28 frozen，commit 780f8973，hash 2fd0e7047f200bd0fe35ef7a9e165f7f2ac7a873）"
  - "delivery/review/261128-arch-review-points-freeform-deduct/PROPOSAL.md"
  - "delivery/intake/261124-preset-points-config.md"
  - "docs/debt/requirement/REQ-261126-custom-target-points-edit.md"
  - "docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md"
---

# 积分任意扣分与扣分确认环（目标与兑换门禁解绑）

> **状态：FROZEN v1.2 · 2026-12-02**（**v1.2 = 单点 amend §3.1 D-14**：追加授权第六条冻结断言反转 **C-5**——`server/tests/test_points_spike_units.py:531-535` 的 `test_points_actions_are_decision_class_not_forwardable` 钉 `{"add_points","redeem_points"} ⊆ GATEWAY_DECISION_CONTROL_ACTIONS`，本包按已授权 F-06 换代集合成员后该断言会真红；经 human 2026-12-02 在 W1 Pod intake 期间裁「同型授权，amend D-14 到 v1.2」。**v1.1 的全部内容与 §1–§7 其余各节逐字未动**，故 v1.1 的 FROZEN 凭据与门 1 GREEN 结论继续有效、不重过门 1；amend 明细见 §7 末条与 D-14 行内【v1.2 amend】段。）（**v1.1 = 单点 amend §3.1 D-14**：追加授权三条 `redeem` 成员对撞 C-1/C-2/C-4 的冻结验收反转，经 human 2026-11-28 裁「amend D-14 + 重新 FROZEN」；**§1 七条业务目的、§2 现状与根因、§3.3 非目标、§3.4 逃生门、§4 拆包预判、§5 收口标准、§6 留根全部逐字未动**，故 v1.0 的 FROZEN 凭据与门 1 GREEN 结论继续有效、不重过门 1；amend 明细见 §7 末条与 D-14 行内【v1.1 amend】段。）（v1.0 FROZEN 凭据 = ① human 触点① 已裁实现面路由「确认走弹窗（接受③拆包）」；② architect 分流 review = **③拆包 N=2 GREEN**（findings F-01–F-12 与 sign-off 全文 = `review.md`）；③ 三面 anchors 已回填（spine 3/4，`imp` 待拆包后回填）；④ §1 起草侧自检两查通过（story 编号无一命中已砍清单、可行性五 story 全 🟡 零 🔴）；⑤ 上游需求面 v1.73 frozen（`780f8973`）+ 架构契约面 landed 且 landing-verifier PASS、合并闸 PASS（`7e27fc63` / `51fa7c57`）；⑥ **human 触点② 以预授权方式行使**——human 2026-11-28 原话逐字「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」，且 §1 七条业务目的已于同日以白话 summary 呈 human、human 回「没问题，你triage开始做吧」。**如实记：主线程据预授权盖冻结，human 未逐字复核本 PROPOSAL 全文**；两个 🟡 来源（模型判据边界遵循度无机械闸兜住 / 确认环真机 WS 时序 host 验不出）按 §1 自检第二查「不阻塞冻结但不得静默」的要求，已在主线程呈报中显式告知 human。作者≠判官：设计审链归 architect 分流 review + 门 1，architect 未自冻。**v1.1 的 re-FROZEN 则不同：human 于 2026-11-28 就 C-1/C-2/C-4 授权载体显式选定「amend D-14 + 重新 FROZEN」，属对该 amend 的明示批准，非预授权代行使。**）
> 本件由主线程按 `/triage-change` ③档路径落盘（`change-triage.md` §4：主线程落盘 reviewed plan、写域零扩张）；内容 = architect 分流 review 的 reviewed plan，起草基础 = `delivery/intake/261128-points-freeform-deduct.design.md` §9 骨架，并按**上游三面落地后的真实文本**逐条校准（校准出入见 `review.md` §A）。
> 权威序恒为：`docs/contracts/interface-contract.md` > `docs/requirements.md` v1.73 + `docs/architecture.md` > 本件。本件是路径选择记录，不自冻成第二事实源。

## 1. 要达成什么（业务目的清单）

**【硬项 · 枚举式】**

| # | 业务目的 | 可观察判据 | workType | 来源 |
|---|---|---|---|---|
| 1 | 孩子语音说「扣 N 分 + 名目」即扣，金额任意、名目任意（兑换塌缩为扣分） | 真机说「兑换铅笔扣五分」→ 弹确认窗（显示扣 5 分 / 事由「兑换铅笔」/ 扣后余额）→ KEY 短按确认 → 余额 −5、详细账本出现该条单行分录（`−5 65→60 兑换铅笔`）、设备跳积分本页 | new-capability | `S-F6.3 · 设备语音记账与扣分（AC1、AC3）` + `docs/requirements.md:937` §8 规则级砍除行 + ADR-021 决策①② |
| 2 | 扣分前设备端确认，防 ASR / 意图误扣 | KEY 短按确认才落账；BOOT 任一手势或 10 秒无操作 = 不落账 + 一句轻回应 + 停留原页；其余手势不响应；覆盖层内页点消失、BOOT 不翻页 | new-capability | `S-F6.3 · 设备语音记账与扣分（AC4）` + `docs/requirements.md:144` §2.3 矩阵「P3 · 扣分确认子态」行 + `:681` WF-F6-03 + 契约 §1.3⑨ / §四 `kidpal_points_confirm` + ADR-022 |
| 3 | 单笔扣分不得超过当前余额，永不扣成负 | 余额 3 时说「扣 5 分」→ 不落账、孩子听到一句如实说明（含真实余额）、`points/state.json` 零写入、屏上不出现 `points_home` 帧 | new-capability | `S-F6.3 · 设备语音记账与扣分（AC3）` + `S-F6.2 · 浏览详细账本与删除误记（AC4）` + 契约 §1.3⑦ 生产纪律（负余额仍只出现在删除重算路径） |
| 4 | 任何拒绝沿对孩子可见（不再静默） | 缺事由 / 超余额 / 畸形意图 / 确认超时四类，孩子都听到一句如实说明；四类均零 `points_home` 帧（不伪造一次没有发生的记账） | remediation | 缺陷证据 `server/gateway/front/front_app.py:1069-1073`（`except ValueError` 分支只 `log.warning` 后 `return True`，零语音注入、零帧推送）+ `S-F6.3 · …（AC3）` 末句自 v1.71 起 frozen 而实现只做半条 + 真机事故 2026-11-26 21:19:04 / 21:19:35 两条 `points_intent rejected … redeem_points only accepts the active target value 100, got 5` |
| 5 | 模型不预宣结果、不代替设备宣布确认结果 | 真机扣分回合，孩子听到的话术不含「已经扣好啦 / 已经兑换啦 / 我这就帮你换」，只有中性承接语 + front 注入的确认提示语 + 依真实回执播报的结果 | remediation | 缺陷证据 `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68`（「你也**不宣称已记账 / 已兑换成功**」已逐字明写而 live 未遵循）+ 契约 §1.6 禁令句 + arch §5.5.5「积分静态语义」 |
| 6 | 家长通道同开扣分，一次性可判，QQ 侧不设确认弹窗 | QQ 说「扣他 5 分，弄坏玩具」→ 单行 key=value 回执含 `delta=-5`、`balance`、`reason`、`command_id`；歧义 / 超余额 / 缺事由一次性普通文本报错、不追问、不调 `ask_user` | new-capability | `S-F6.4 · QQ 家长记账与更正（AC1、AC4）` + arch §5.2 ⑥B + ADR-022 决策⑧ |
| 7 | 家长被动可查审计 | QQ 问「最近扣了什么」→ `recent` 回执如实列出每条扣分的事由、分值、变动前后余额与时间；本批不建任何云端→家长主动推送通路 | new-capability | `S-F6.4 · QQ 家长记账与更正（AC2）` + spine `openQ.q5`（human 裁「被动可查」，故 spike-first 不命中） |

> **引用形态说明**：上表 story 引用严格为 `S-Fx.y · 标题（AC 号集）`，只加判据、不改语义；story 语义唯一权威 = `docs/requirements.md` v1.73 现文，本件不复制、不改写、不复述。

**【硬项 · 起草侧自检两查（FROZEN 前自查，降低冻结后打回）】**

- [x] **清单引用的 story 编号无一命中「已砍清单」节**（2026-11-28 实查 `docs/requirements.md:917-937`）：引用 S-F6.2 / S-F6.3 / S-F6.4 三条均存续；S-F6.1 与 S-F6.5 整条不退役（设计稿 §2 不动清单第 1、5 项，已由 v1.73 落实）。**须显式记录一处机械 grep 会误判的形态**：`:937` 的砍除行标题字面含「S-F6.3 AC3」，裸 `grep "S-F6.3" §8` 会命中并误报为「引用了已砍项」；该行自身逐字写明「**规则级砍除（非 story 级）**：S-F6.3 整条 story 存续，AC3/AC4 改写为新护栏与确认环；本行只砍规则，不砍 story」，故第 1、3、4 条来源列引用 `S-F6.3 · …（AC3）` **不构成命中**。portfolio-planner 与门 1 复核本查时按该行正文判定，不按标题字面 grep 判定。
- [x] **引用 story 的可行性三态无 🔴**（2026-11-28 实查）：S-F6.1 `:713` 🟡 / S-F6.2 `:729` 🟡 / S-F6.3 `:746` 🟡 / S-F6.4 `:763` 🟡 / S-F6.5 `:779` 🟡，**零 🔴**。**🟡 的两个来源须由 human 在触点② 知情**（不阻塞冻结，但不得静默）：**(a) 模型判据边界遵循度**——「任意兑换名目 → `deduct_points`」这条判据只有 prompt 面纪律承载、**无任何机械闸兜住**；2026-11-26 21:19 的真机事故本身就是该风险面的实证（模型把「兑换铅笔扣五积分」映射到了目标锁的 `redeem_points`）。**(b) 确认环真机 WS 时序**——本环是本仓第一个「front 持有 pending、跨设备往返」的写确认环，host 假设备夹具（`server/acceptance/test_points_e2e_spike.acceptance.py:485` `_engine_to_device`）验不出真机 WS 时序。两者的兜底安排见 §5 与 `review.md` F-10。

## 2. 现在在哪（现状与差距 + 问题与根因）

### 现状与差距

（**新建型**子形。）

已就绪的基础，比 261103 那趟列车开工时厚得多——那时整个积分数据域不存在，现在它已 live 且经四轮真机收口：

- **云端确定性单 writer 已在世**：`server/gateway/points.py` 的 `add_points` / `redeem_points` 共享同一把进程间锁临界区、同一套 `command_id` 传输幂等（`:616-622` 重放回执）、同一条短窗语义去重（`:629-637`，已按 signed delta 匹配，负值形态先例就在 `redeem_points`）、同一条 `_recompute_chain` 余额重算与原子写（`_write_state:436-460`）。`deduct_points` 需要的全部机制**都已存在**，缺的只是一个新入口与护栏换向。
- **确认环的三个先例齐备**：云端发起的整屏覆盖层演出 = `char` view 与 §三 提醒弹窗；设备回执 = §三「渲染完成回 JSON-RPC 回执」；front 按连接持有 pending + 超时巡检 = `pending_stop` 的 `PENDING_STOP_SECONDS` 10 秒窗口（arch §5.1.2）。ADR-022 理由段已逐条点名这三件，本批不凭空造新机制。
- **覆盖层形态可直接复用**：`points-delete-confirm` 已在固件与 host 验收里跑通（整屏覆盖、页点消失、KEY 确认 / BOOT 取消 / 10 秒静默取消）。`points-deduct-confirm` 复用同族布局与坐标，这也是 human 裁「不出图、真机轮看实物」在技术上能成立的前提（arch §5.5.4 `:339`、`docs/ui/UIUX-DESIGN-BRIEF.md` §9 出图规格单已就位，`UI-DESIGN-VERSIONS.md` current 指针未升版、仍指 V9）。
- **语音注入链已在世且已验证**：`front_app.py:1081-1101` 的短窗去重分支已经把 `build_speech_injection` + `_send_engine_leg_frames` 这条链跑通（2026-11-06 真机轮 F9 修复），缺陷1 的收口是**复用同一条链**，不是新建音频通道（ADR-003）。
- **三面 anchors 已齐**：需求 v1.73 frozen（`780f8973`）、架构+契约 landed（`7e27fc63` / tree `982ee968`，landing-verifier PASS、`pre-merge-escalation-gate.mjs` 实测 PASS）。ADR-021 / ADR-022 已入档，ADR-020 按 ADR-014 amend 先例补注记、未加 superseded。

**差距 = 目标能力 − 现状**，共四件，全部是「还没建」而非「坏了」：

1. `points.py` 没有 `deduct_points`；负向写入的唯一入口是带目标锁的 `redeem_points`（`:600-628`，锁在 `:625` `if int(points) != target_points`）。
2. front 没有确认环：`_consume_points_intent`（`front_app.py:1029`）是「截获 → 立即执行 → 推帧」的单程链，没有 pending 态、没有 `points_confirm` 下行、没有 `kidpal_points_confirm` 上行消费。
3. 固件没有 `points_confirm` 的 view 分支（`view_router.c` 现 9 条）、没有 `points-deduct-confirm` 覆盖层子态、没有该上行帧的发送缝。
4. prompt 四面（三份 prompt + `server/deploy/manifest.yaml` 注记）仍在教模型「兑换只认激活目标分值」，且缺陷2 的部署面对账从未做过。

前置批次状态：**261124（预置分值可配）的架构+契约面已 landed（`ec195ec5`），但其实现包尚未落 `plan.md`、尚未 launch**（2026-11-28 实查：`delivery/taskpackages/` 无 261124 条目，spine `anchors.imp` 仍为「待回填」）。它是本 workstream W1 的**硬前置**，理由与强度见 §4 与 `review.md` F-01。两条相关 debt（`REQ-261126-custom-target-points-edit`、`TECH-261126-preset-override-seed-equal-semantics`）保持 live、本批不动、不借本批结项。

### 问题与根因

（**整改型**子形；承载缺陷1 与缺陷2。）

**缺陷1 · front 拒绝静默。**

- 问题行为：孩子在积分页说「兑换铅笔扣五积分」，模型正确产出 `control/redeem_points points=5`，front 按契约正确拒绝，**但拒绝对孩子完全不可见**——孩子听到的是模型的「好呀，用五积分兑换铅笔～」，然后什么都没发生。
- 证据锚（verbatim，2026-11-26 真机三源对齐取证：设备 KPLOG000 21:19:00-21:19:37 + 引擎 docker logs + front journalctl）：front 日志两条 `points_intent rejected corr_id=2e697fc1… action=redeem_points detail=redeem_points only accepts the active target value 100, got 5`（21:19:04 与 21:19:35）。代码锚 = `server/gateway/front/front_app.py:1069-1073`：`except ValueError as exc:` → 注释「拒绝面：不落账、不推送、不透传（不伪造成功回执）」→ `log.warning(...)` → `return True`。零语音注入、零帧推送。
- 根因（两层，缺一不可）：**① 架构级空白**——`docs/architecture.md` §5.2 场景⑥A 在本批之前只写了「成功」与「短窗去重」两条出路，**拒绝沿在架构面是空白**；实现忠实于架构，架构没写的那条出路就没被实现。本批已填补（`:238` ⑥A 重写为加分支 / 扣分支双出路并明写「拒绝与超时沿一律可见」）。**② 需求已 frozen 而实现只达半条**——`requirements.md` 原 S-F6.3 AC3 自 v1.71 起就要求「温和拒答并说明当前目标要扣多少、不落账」，实现只做了「不落账」半。这是**实现未达 frozen AC**，不是需求缺口。
- 收口归属：W1，复用 `front_app.py:1081-1101` 已在世的注入链（`build_speech_injection` + `_send_engine_leg_frames`），无腿 / 注入失败 = 降级留痕、绝不阻断拦截消费。

**缺陷2 · 模型预宣结果。**

- 问题行为：同一回合里模型先说「好呀，用五积分兑换铅笔～」——在网关还没执行、账本还没写入之前，就已经向孩子宣布了一个没有发生的结果。同轮还出现「积分本里的变动得由家长来处理」这类通道口径错话。
- 证据锚：`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:68` 已逐字明写「你也**不宣称已记账 / 已兑换成功**，只按网关推来的真实结果说话」——**规范在位而 live 行为违背**。
- 根因（**未定，这是本批唯一一处根因尚未查明的缺陷，故 W1 的第一个切片是对账而非修改**）：只有两种可能，且修法完全相反——(a) live 上的 prompt 与仓内镜像漂移（= 部署面缺陷，改仓内 prompt 无用，必须修部署）；(b) 镜像一致但模型遵循度不足（= 需强化措辞并靠真机轮实证）。**不对账就改 prompt 可能白改**。
- 收口归属：W1 第一个切片。产出 = live 与仓内镜像的 md5 对比结论 + live 文件实读摘录。架构面已同批强化承载（契约 §1.6 禁令句扩为「不得宣称已经记账 / 扣分 / 兑换成功，**也不得代替设备宣布确认结果**」；arch §5.5.5「不预宣强化」），但**强化是否有效只能由真机轮判定**。

## 3. 怎么走（方案空间 + 裁定）

### 3.1 方案空间与裁定

**【硬项 · 每条裁定带 spec 关系标注】**（token 字面精确：`需修订` / `within-spec` / `spec-silent`）

| 裁定 | 内容 | spec 关系 | 说明 |
|---|---|---|---|
| D-01 | 目标与兑换门禁解绑：任意金额、任意名目的减分统一由 `deduct_points` 承载；`redeem_points` 退役 | `需修订` → **已闭合** | 修订已落地：`requirements.md` v1.73（S-F6.3 AC1/AC3、`:937` §8 规则级砍除行）frozen `780f8973`；契约 §1.4 删 `redeem_points` 行 + 新增 `deduct_points` 行（`:260`）landed `7e27fc63`；决策本体 = ADR-021。**launchPrecondition 已由「等待 spec 修订冻结」转为「核验三面 anchors 齐 + `imp` 回填」** |
| D-02 | 三条护栏替换原门禁：单笔 ≤ 当前余额 / 事由必填 / 任何拒绝不得静默 | `需修订` → **已闭合** | v1.73 S-F6.3 AC3 整条重写（原「目标 100 说扣20分 → 温和拒答」反例已删并反转为照扣）；执行器单源承载见 arch §5.1.2 `points.py` 行（`:207`） |
| D-03 | 扣分即时生效 + 设备端整屏确认弹窗（写前确认，非破坏性动作确认） | `需修订` → **已闭合** | v1.73 S-F6.3 AC4 整条重写 + `:144` §2.3 矩阵「P3 · 扣分确认子态」行 + `:158` 注记「同族口径住三处」与两点差异 + `:681` WF-F6-03；arch §5.1.1 / §5.5.4 / §6.5 第 4 条；决策本体 = ADR-022 |
| D-04 | wire 加法：新下行 view `points_confirm` + 新上行 `kidpal_points_confirm`；display 白名单 9→10 | `需修订` → **已闭合** | 契约 §1.3⑨（`:231-240`）、§四（`:375`）、§1.5 第 3 条白名单 9→10（`:272`）landed；arch §5.1.1 `:182` view 路由 10、§5.1.2 `:200` display_schema 来源门禁 |
| D-05 | 确认提示语由 front 注入（与确认帧同刻的 `kidpal_speak`），不由模型回复文本承载 | `within-spec` | 契约 §1.6 + arch §5.2 ⑥A（`:238`）+ ADR-022 决策⑦；spine `openQ.q12` 主线程按 L1 就地裁。裁定只选实现路径 = 复用 `front_app.py:1091-1100` 同款注入链 |
| D-06 | **结构化拒绝回执的存在与内容类**（reason code + 可播报数值：当前余额 / 还差多少），由执行器单源产生、front 只装配话术不另算数值、不返回裸异常字符串 | `within-spec` | **对设计稿 §9 的校准**：设计稿把「结构化拒绝回执的形状」整条判为 `spec-silent`，那是落地前的写法；现已 landed 进 arch §5.1.2 `points.py` 行（`:207`）与契约 §1.5 第 7 条（`:276`），故**存在与内容类升为 `within-spec`**，不再留根 |
| D-07 | reason code 的**字面枚举**与回执**字段名** | `spec-silent` | 留根（D-06 的剩余部分）。沿 261125 批「内部形状刻意不写进 canonical」纪律：契约只钉「结构化、含可播报数值、执行器单源」，字面形状归实现；由门 1 或收口定是否补进 spec |
| D-08 | `points_confirm.timeout_sec` 键入契约、缺省示意 10 秒 | `within-spec` | **对设计稿 §9 的校准**：设计稿判「`timeout_sec` 是否入契约」为 `spec-silent`；现已 landed——契约 §1.3⑨ 载荷含 `timeout_sec`（`:233`），§1.5 第 7 条明写「超时 10 秒丢弃；**超时值属行为策略、权威承载 = arch §6.5 第 4 条**」，与 `data.restore` 的「触发时机属行为策略、不进契约」同型处理（ADR-022 备选⑨） |
| D-09 | 超时值真机调优后的**定数** | `spec-silent` | 留根，回填点已指名 = arch §6.5 第 4 条（`:401`，「起步 10 秒，真机调优定数后回填本节」）。见 §6 留根清单第 ②③ 条 |
| D-10 | 确认覆盖层复用既有 `points-delete-confirm` 同族布局与坐标，不另画新框、V9 指针不升版 | `within-spec` | `requirements.md:647` 线框清单行「扣分确认同样复用 WF-F2-05 同族，不另画新框」+ `:158` 同族口径 + arch §5.5.4（`:339`）。builder 的布局坐标权威 = 既有删除确认帧 + `docs/ui/UIUX-DESIGN-BRIEF.md` §9 出图规格单 |
| D-11 | QQ 侧扣分同开但**不走确认环** | `within-spec` | `requirements.md` S-F6.4 AC1（`:753`）与 AC4（`:756`，「QQ 命令不依赖多轮澄清问答」硬约束）+ arch §5.2 ⑥B（`:239`）+ ADR-022 决策⑧ |
| D-12 | pending 按连接持有、不落盘、不进 `points/state.json`、**跨连接不恢复** | `within-spec` | arch §5.2 ⑥C（`:240`）+ §6.5 第 4 条（`:401`）+ §5.4 渲染缓存行（`:300`，pending `command_id` 易失、掉电即失、不恢复）+ ADR-022 决策③⑤ |
| D-13 | 部署序 = 先烧固件（W2）→ 后部署云端（W1）→ prompt 四面与云端同窗铺放并 md5 核验；两步压在同一窗口内 | `within-spec` | arch §5.3.3 新增条（`:283`）已 landed 全套四格中间态分析与「强推荐而非硬约束」定性。**本件把「三面」订正为「四面」**（含 `server/deploy/manifest.yaml:240` 的子命令注记，依据见 `review.md` F-03） |
| D-14 | **冻结验收断言反转 5 条的显式授权**（基数断言 2 条 9→10 + 拆包期交叉扫描新查出的 `redeem` 成员对撞 3 条 C-1/C-2/C-4），**授权包 = W1** | `within-spec` | 反转是已 landed 的契约 §1.5 第 3 条「白名单 9→10」的机械后果，不是改判据。授权对象逐字：① `server/acceptance/test_points_e2e_spike.acceptance.py:798` `self.assertEqual(len(set(views)), 9,` → 10；② `server/tests/test_points_spike_units.py:526` `self.assertEqual(len(ds.VALID_VIEWS), 9)` → 10（方法名 `test_whitelist_is_additive_nine`（`:525`）同步改名）。**同时必须保持绿的五条 additive 守卫（不得动）**：(i) `test_points_e2e_spike.acceptance.py:789-797` 既有 7 view 逐个 `assertIn` + `points_home`/`points_ledger` 逐个 `assertIn`；(ii) `test_points_spike_units.py:527` 子集断言 `{"points_home","points_ledger"} <= set(ds.VALID_VIEWS)`；(iii) **`test_story_cover_nav.acceptance.py:381-384` 是 `assertNotIn("story_cover", ds.VALID_VIEWS, …)` 负锚，不是子集断言**（设计稿 §7.1 曾误称「`story_cover` 子集断言」，本件按实读订正）；(iv) `test_points_e2e_spike.acceptance.py:762-764` 拒绝沿零 `points_home` 帧（缺陷1 的修复只注入语音、不推帧，该断言继续为真）；(v) `test_points_e2e_spike.acceptance.py:842-843` target 缺四键必拒（窄读下 target 四键保留，**不反转**）。**授权载体三处并存、分工不重叠**：契约变更记录段（`interface-contract.md:245`）答「为什么反转」+ 本 PROPOSAL D-14 答「授权哪个包改」（human 触点② 盖 FROZEN）+ W1 `plan.md` 答「本包怎么改」。**性质声明**：①的载体是已 merged 的冻结验收件，改 `9`→`10` 含删除行，**不适用** `DEV-GOVERNANCE.md`「tighten-only 修订窗口」（该窗口要求 `git diff -U0` 删除行数 = 0）；它是 **spec 修订授权的判据换代**，处置 = W1 在该文件 `REVISION LOG`（`:226`）**append** 一条带 `Reason` 与授权三载体指针的记录，不改写既有条目。**【v1.1 amend · 2026-11-28】追加授权三条 `redeem` 成员对撞（C-1/C-2/C-4）**：拆包期 portfolio-planner 的跨包共享冻结面交叉扫描查出，门 1 判官逐字实读核实并给裁定建议，**human 2026-11-28 裁「amend D-14 + 重新 FROZEN」**（而非「门 1 verdict + plan.md 显式列名」的轻量替代），理由 = 授权留在 FROZEN 设计单一源、与本条既有三载体链同构，不在门 1 verdict 与 plan.md 之间另立第二授权源。三条同属「已 landed 契约 §1.4/§1.5 的机械后果、不是改判据」，与本条原有两条基数断言同源；均含删除行，故同样**不适用** tighten-only 修订窗口，属 re-spec 类须经 human 授权（`DEV-GOVERNANCE.md §6` 第 1 件删除行=0 机器闸 / 第 5 件改行为定义升 human）。逐条授权对象与**反转后必须同时补的正锚**：**C-1** `server/acceptance/test_points_e2e_spike.acceptance.py:903-906` 的 `for needle in ("add_points", "redeem_points"): assertIn(needle, prompt)`（`prompt` = `workspace-kidpal/AGENTS.md`，`AGENTS_MD` 定义在同文件 `:267`）→ 反转为 `("add_points", "deduct_points")`，与 F-06 对 `:848` 的处置同型，`REVISION LOG`（`:226`）append 一条；**必须补 `assertIn("deduct_points", prompt)` 正锚**——否则「任意兑换名目 → `deduct_points`」这条判据边界（🟡(a) 风险面，只有 prompt 纪律承载、无机械闸）在 prompt 面零正锚；`add_points` 正锚不动。**C-2** `server/acceptance/test_qq_points_channel.acceptance.py:782` 的 `("redeem 子命令", "redeem"),`（在 `:775` `test_k3q_a5_pins_machine_surface` 的 `pairs` 内，由 `:792` 的 `missing` 列表 + `:793-795` `assertEqual(missing, [])` 钉死，`self.text` = `kidpal-points-write/SKILL.md`）→ 反转为 `("deduct 子命令", "deduct")`；反转后该 needle 本身即 `deduct` 的正锚，并须核 `:781` `("add 子命令","add")` 等其余子命令正锚不动、该 case 整体仍钉死全 CLI 面。**C-4（三条里最关键，因为不报红）** `server/acceptance/test_session_end_intent.acceptance.py:90` 的 `POINTS_ACTIONS = ("add_points", "redeem_points")`（驱动 `:369-375` 的 self_push 恒拒正锚，`:12`/`:336` docstring 同源）→ 重指为 `("add_points", "deduct_points")` 并同步刷新 docstring。**病灶机制（门 1 判官在 `display_schema.py` 实读核实）**：`redeem_points` 现在 `GATEWAY_DECISION_CONTROL_ACTIONS`（`:56-57`），走 `:165` 分支 → `:172` self_push 但不在 `SELF_PUSH_EXEMPT_CONTROL_ACTIONS`（`:64` 只 start_organizing/end_session）→ `:174-175` 返回「gateway intent decision, not forwardable」，`assertFalse` 以**正确理由**绿；一旦 `redeem_points` 移出该集合，它落到 `:176` `elif action not in FORWARDABLE_CONTROL_ACTIONS:`（`:67` 只 stop_speaking/start_recording）→ `:177` 返回「unknown / not forwardable」，`assertFalse` **仍绿但理由变成「未知动作」**，断言退化为「任意垃圾字符串都被拒」的 vacuous 覆盖，而真正该被恒拒的 `deduct_points` **零正锚**——**不处置不会有任何机械信号，比红更危险**。**故 C-4 除重指常量外，必须追加一条断言显式钉 `deduct_points ∈ GATEWAY_DECISION_CONTROL_ACTIONS`**，防「重指了 `POINTS_ACTIONS` 但忘了把 `deduct_points` 加进集合」导致断言以 unknown 理由假绿（即 C-4 当前病灶的镜像）。三条的授权载体沿用本条既有三载体分工（契约变更记录段答「为什么」+ 本 D-14 答「授权哪个包改」+ W1 `plan.md`「冻结验收处置 C 节」答「本包怎么改」，该节已逐条列名）；**W1 在 human ratify 之前不得动这三处冻结件**（LP[3] 的 conjunct，ratify 已发生于 2026-11-28）。**【v1.2 amend · 2026-12-02】追加授权第六条冻结断言反转 C-5**：W1 Pod Step 1g 前置技术预评实读查出 `server/tests/test_points_spike_units.py:531-535` 的 `test_points_actions_are_decision_class_not_forwardable` 以 `self.assertTrue({"add_points","redeem_points"} <= set(ds.GATEWAY_DECISION_CONTROL_ACTIONS))` 钉死成员子集——F-06 授权的 `GATEWAY_DECISION_CONTROL_ACTIONS` 成员换代（`redeem_points` → `deduct_points`）落地后该断言**会真红**（不是 vacuous），而契约 §1.5 第 3 条已明写 `redeem_points` 已退役、不再是网关决定类成员（`:272`），故「保留 `redeem_points` 让断言继续绿」与已 landed 契约冲突、不可行。C-5 与 C-1/C-2/C-4 同源同型（都是已 landed 契约 §1.4/§1.5 的机械后果，不是改判据），**human 2026-12-02 裁「同型授权，amend D-14 到 v1.2」**（W1 Pod intake 期间，Pod 内 AskUserQuestion 显式提问，pod-events `human-decision` eventId `8bf5d4be-c9f0-4a1a-9573-a0fe4480a754`）。授权对象与反转后必须同时满足：**C-5** `server/tests/test_points_spike_units.py:531-535` 的两条集合断言 → 成员换为 `("add_points","deduct_points")`，即断言 `deduct_points ∈ GATEWAY_DECISION_CONTROL_ACTIONS` 且 `∉ FORWARDABLE_CONTROL_ACTIONS`，`add_points` 半逐字保留。该文件属 `server/tests/` 单元面（非 `**/acceptance/**`），落笔归 builder（scope-map：acceptance-author 写权不含 `server/tests`）；无 REVISION LOG 义务；含删除行，同样不适用 tighten-only 修订窗口，属 re-spec 类须经 human 授权（已获）。 |
| D-15 | `redeem` 引用面按 A 类真退役 / B 类换造数手段（断言语义等价保留）/ C 类文字刷新 三类处置 | `within-spec` | 授权依据 = ADR-021 决策②（退役处置 = 契约表行删除 + front 保留一个版本显式拒绝 + 语音说明）+ 契约 §1.4 表后段（`:262`）。census 规模、口径订正与「W1 的 1g 必须产出逐行 census」的交付义务见 §3.5 |
| D-16 | **负向 scope：target 全族与 `_load_full` 校验零改动** | `within-spec` | 设计稿 §2 不动清单第 28/29 项 + arch §5.1.2 `points.py` 行（ADR-020 合并单源句全段保留）+ ADR-020 amend 注记（`ADR.md:177`，决策本体逐条继续有效、不加 superseded）。逐字清单：`PRESET_TARGETS:72`、`DEFAULT_TARGET:81`、`CUSTOM_TARGET_*:89-91`、`_default_active_id:297`、`_preset_targets:301`、`_all_targets:306`、`_resolve_active:311`、`_load_full:400-402` 的 `known_ids` 校验、`_write_state:447-448` 的稀疏 `active_target` 写入、`get_active_target:861`、`list_targets:867`、`set_active_target:951`、`points_home` 载荷生产的 `target` 键（`:1035`）。**这些不在任何包的 changeManifest 内**；理由见 `review.md` F-07 |

### 3.2 human 取舍点（OQ）与裁定

**本件不新开 OQ。** 全部取舍点已在上游三面 loop 内由 human 裁毕并落 spine（`delivery/intake/261128-points-freeform-deduct.md` `openQ` 19 条全部 resolved），此处只把承重裁定与推荐位对照留痕，供 portfolio-planner 与门 1 直接消费；裁定原话逐字权威 = spine，本件不复述、不改写。

| OQ | 选项与 architect 推荐位 | human 裁定与日期 |
|---|---|---|
| q1/q2/q3 减分口径与护栏 | (a) 绝对常量上限 20 分【architect 推荐】 / (b) 上限 = 当前余额 / (c) 不设上限 | **完全任意金额 + 上限 = 当前余额 + 不得扣成负**（2026-11-26/27；否决推荐位。理由 = 余额封顶已足够，魔数需随年龄重调） |
| q4 扣分是否需孩子确认 | (a) 不确认 / (b) 语音二次确认 / (c) 设备端确认弹窗 | **(c) 确认弹窗**（2026-11-27；**在看到「改判 ③拆包 / 触 UI / 要出图」的代价声明后仍选它**，二次确认题「确认走弹窗（接受③拆包）」） |
| q5 家长审计 | (a) 主动推送 / (b) 被动可查 | **(b) 被动可查**（2026-11-27；故 spike-first 不命中） |
| q6 QQ 通道 | (a) 不同开 / (b) 同开且同设弹窗 / (c) 同开不设弹窗 | **(c) 同开、QQ 侧不设确认弹窗**（2026-11-27；依据 S-F6.4 AC4「一次性可判」硬约束） |
| q7 判据边界与奖励库存废 | (a) 整体废除奖励库【宽读，初裁】 / (b) 目标与进度线保留、只拆兑换门禁 | **(b) 窄读**（2026-11-27；human 原话「为啥移走进度线，我们设置一个目标比如游乐场，然后兑换可以任意金额，任意兑换物，为什么要移走进度线」**推翻宽读**，宽读派生结论全部撤回） |
| q8 `redeem_points` 处置 | (a) 删除 / (b) 并入 `deduct_points` 作别名 / (c) 保留作库内专用 | **(a) 删除**（2026-11-27；**契约面 control 动作的首次删除，human 已明确授权**。理由 = 同义双动作迫使 prompt 面向模型解释差别，而「模型分不清近义动作」正是事故根因族） |
| q9 兼容窗口 | (a) 留容忍 / (b) 同窗一次性切换 | **(b)**，且窄读下已无实质内容（`points_home` 形状零改动，`points_page.c` 的 target 必带校验原样保留即继续为真，无需过渡容忍代码） |
| q11 看图终拍 | (a) 出图 + 看图终拍 / (b) 不出图、真机轮看实物 | **(b)**（2026-11-27；豁免范围窄读后收窄为**仅新增覆盖层** `points-deduct-confirm`，主页不重画、V9 指针不升版。按 AGENTS.md Hard Rules 唯一例外条款如实记录，`requirements.md` §9 v1.73 依据列已载明跳过措辞） |
| q12 确认提示语承载 | (a) front 注入 / (b) 模型回复文本 / (c) 两者都出【architect 建议升 L2】 | **(a) front 注入**（主线程按 `change-intake.md` §6 L1 就地裁，未升 L2；依据 = human 已批的白话 summary 逐字含「模型不许再说『已经扣好啦』…真实结果由云端算完再播」。(c) 会复制 dedup 路径已有的「双源话术」accepted residual，不在新环上复制） |
| q15 accepted residual | (a) 写成需求约束 / (b) 接受并记账 | **(b) 接受并记账**（2026-11-28；承载 = ADR-021 决策⑤ + 本件 §3.3，**不写成需求约束**） |

**须在触点② 呈报 human 知情的两件事（不是新 OQ，是知情项）**：① §1 自检第二查的 🟡 两个来源（模型判据边界遵循度 / 确认环真机 WS 时序）；② 本件对设计稿的四处订正（D-06、D-08 的 spec 关系升格，D-13 的「三面 → 四面」，D-14 的负锚订正，以及 `review.md` F-02 把 `kidpal-points-answer/SKILL.md` 的兑换语义改写纳入 W1 交付面）——四处均**依据已 landed 的 canonical 文本**推出，不构成新方向、不消耗 human 裁定，但改变了 W1 的交付面边界，故须知情。

### 3.3 非目标（防 scope creep）

本 workstream 不做以下各件；每件注明归属，防止实现批擅自扩面：

1. **不做云端→家长主动推送通知**（human 裁 = 被动可查，spine `openQ.q5`）。将来要做另立批，届时 spike-first 前置问命中（新建一条端到端通路）。
2. **不做加分侧上限护栏**（`requirements.md` S-F6.3 补充规则「加分护栏（单笔分值上限）仍不做」v1.73 逐字保留；S-F6.3 AC2「加分任意金额、自报即到账」本批不动）。加分侧无上限是 ADR-021 决策⑤ 如实记账的 accepted residual 的一半。
3. **不做语音删除**（S-F6.3 补充规则「语音删除仍不做」；删除只走设备按键 S-F6.2 与 QQ S-F6.4）。
4. **不退役奖励库 / 进度线 / 预置四场景 / 家长可配分值**（human 2026-11-27 推翻宽读）。S-F6.5 整条 story 保留、ADR-020 决策本体逐条继续有效、`ec195ec5` 不回退、`delivery/review/261125-arch-review-preset-points-config/**` 不改写、固件积分主页不重画、三个验收件（`test_reward_goal_config.acceptance.py` / `test_points_goal_units.py` / `firmware/main/test/reward_goal_config.acceptance.c`）不退役。
5. **不动 `REQ-261126-custom-target-points-edit` 与 `TECH-261126-preset-override-seed-equal-semantics`**（两条 debt 保持 live，本批不借其结项）。
6. **不做 state 迁移或键清理**（`points/state.json` 形状零变化：无新键、无退役键，`deduct` 分录与既有分录同六键 `ENTRY_KEYS`，历史 `reason="兑换游乐场"` 分录原样保留可读可渲染——`_entry_shape_error` 只校验六键与类型，`reason` 为任意非空字符串，故读侧零风险）。
7. **不解决「模型预宣 + 网关注入更正 = 孩子听到两句矛盾话」的抑制机制**。现状短窗去重路径（`front_app.py:1081-1101`）已是同型：模型先说一句、front 再注入一句，双源话术是**既有 accepted residual**。本批只以两条缓解——prompt 面禁令句强化（契约 §1.6）+ **确认提示语改由 front 注入而不由模型文本承载**（D-05，使新环上不再复制该 residual）；**根治（即抑制模型在网关结果到达前抢话的机制）另立批**。本条必须显式写在这里：architect-reviewer R2 与 architect 起草期都点过它，若不写成非目标，实现批极易把「顺手加个抢话抑制」当成本批的一部分而扩面。
8. **不动设计稿 §7.5 列明的验收件**：`test_reward_goal_config.acceptance.py` / `test_points_goal_units.py` / `reward_goal_config.acceptance.c` 三件不退役；`test_points_e2e_spike.acceptance.py:842-843`（target 缺四键必拒）不反转；`:762-764`（拒绝沿零 `points_home` 帧）保持绿；`points_device_ui.acceptance.c` 的 target/progress 断言不改；`HOST_ACCEPTANCE_SRCS`（`firmware/main/test/host_app/main/CMakeLists.txt:25`）既有登记（`:368`/`:378`/`:387`）**不摘除、只按需追加**。
9. **不做多设备 / 多孩子身份体系，不重开引擎 Intent，不把故事星星与积分合并**（沿 261103 workstream 非目标，本批无新事实使其复议）。
10. **不立 governance 面变更**。spine `faceMap.governance` 已核：`.claude/scripts/` 38 个脚本 + `verify-gates.json` + `hooks/` 无任何一处硬编 view 基数、view 名清单、control action 名或 story 编号表，故白名单 9→10、新增 UI 锚 `points-deduct-confirm`、S-F6.5 保留、`redeem_points` 退役均不触任何 gate 或登记表。唯一 governance-adjacent = UI-ready 文句判据半条字面不满足（human 已豁免出图），但该判据**无机器强制**（全域 grep `uiReady` / `UI_DESIGN_VERSIONS` / `shoot_design` 于 `.claude/scripts` + `verify-gates.json` + `hooks` 零命中）→ 处置 = planner launch 预检按 §9 v1.73 依据列的 human 豁免记录放行 + `pod-events` 记一条 friction，**不立 ARQ**（无真实机器阻塞，立条目是给不存在的强制力记账）。

### 3.4 逃生门申报

实现期发现与 spec / 契约冲突时的出口，**一律不在 Pod 内自裁**：

1. **`points_confirm` 帧形状或 pending 环与契约冲突** → 停，走 `/arch-change` loop + architect-reviewer 四分类（canonical 五值权威 = `.claude/rules/contracts.md`），契约包三节随批原子落，合并过机械凭据闸。Pod 无权改 `docs/contracts/**`（scope-map per-agent deny + dev-loop settings 契约禁写 + Bash 重定向写恒拦，三道防线均在位）。
2. **`redeem` census 的 B 类「换造数手段」无法保持断言语义等价** → 停，回本 workstream 重判该 case 属 A 类真退役还是需保留一个内部入口。**不得在 Pod 内自裁保留一个契约已退役的动作**（`redeem_points` 已从契约 §1.4 表行删除，任何实现面残留都是契约漂移）。
3. **发现必须改 `.claude/**`、新增机械闸或扩大 kidpal 写权** → 停，回 intake 加 governance 面，走 `/gov-change`，由 human 裁定。
4. **发现 target 全族必须改动才能完成 `deduct_points`**（即 D-16 的负向 scope 被打破）→ 停，回本 workstream；这是 `review.md` F-07 点名的陷阱触发信号，不是可以就地扩 changeManifest 的普通扩单。
5. **发现需求语义有缺口**（例如确认弹窗的落点两支在某真实场景下不成立）→ 零自改，交 architect 走 `/requirement-change`；`docs/requirements.md` 不在任何实现包的写域内。
6. **changeManifest 范围不够**（普通情形，非上述 1–5）→ 走 planner 带根因假设回 architect 的 1g 扩单通道（唯一扩单通道），扩单留痕 = 清单 append + 评估依据一句。

### 3.5 `redeem` census 的处置授权与 W1 的交付义务

**授权**：ADR-021 决策② + 契约 §1.4 表后段（`:262`）已授权「契约表行删除 + front 保留**一个版本**的显式拒绝 + 语音说明（不静默、不当 `deduct_points` 执行），一个版本后移除」。三类处置定义：

- **A 类 · 真退役**（断言 redeem 门本身，抽样估算 10–20 行量级）：`test_points_ledger_core.acceptance.py:189` `test_k1l_a4_redeem_active_target_gate_and_real_redemption`、`:747` `assertEqual(redeem_entry["reason"], "兑换游乐场")`、`test_points_cli_units.py:323-333` `test_redeem_gate_rejects_zero_write` 三条、`test_points_e2e_spike.acceptance.py:16` K0PTS-A2 兑换门半、`test_reward_goal_config.acceptance.py` 中「改值后**兑换门槛**联动」的 case（**该文件整体保留**，只逐条判门槛联动；「改值后**刻度**联动」的 case 必须继续绿）。
- **B 类 · 换造数手段、断言语义等价保留**（占多数）：把 redeem 当「产生一条负 delta 分录」的夹具。实证取样 `test_points_ledger_core.acceptance.py:724` 逐字 `pts.redeem_points(state, 40, now=_t(60))   # 50 -> 10`，下游 `:746-752` / `:784` 消费该分录测删除重算、分页与 recent 形状；换成 `deduct_points(state, 40, "<名目>")`（余额前置满足即可）后分页 / 重算 / 形状断言全部等价保留。
- **C 类 · 文字刷新**：docstring 与 coverage 注释（`points.py:7,10,26,32`、各测试件头部、`front_app.py:1029-1046` 的 `_consume_points_intent` docstring、`display_schema.py:53,62,148,168-169` 注释），以及 `review.md` F-05 补出的两处固件注释。

**W1 的交付义务（写死，不得推给下游）**：W1 的 **1g 前置技术评估（architect 技术预评档）必须产出逐行 A/B/C census**，形态比照 `delivery/review/261125-arch-review-preset-points-config/PROPOSAL.md` §3.2 的 17 文件 A–E 分类表（一文件一行、给出该文件内每类的行号区间与处置），落点 = W1 的 `plan.md` 或 1g 回执，随包证据入库。

**census 口径（本件按实跑订正，`review.md` F-04 为据）**：

| 口径 | 命令模式 | 范围 | 结果（2026-11-28 落地后实跑） |
|---|---|---|---|
| 上游冻结口径 | `redeem_points\|redeem _cmd_redeem\|redeem(` 派生形态 | 排除 `delivery/**` 与 `docs/debt/**` | **131 行 / 21 文件**（arch 批 PROPOSAL §3.3 与基线 B，起草期实测） |
| 同模式、落地后、仅实现面 | `redeem_points\|redeem ` | `server/**` + `firmware/main/**`，排除 `archive/` | **113 行 / 17 文件** |
| **本件要求的 census 模式** | `redeem`（裸 token、大小写敏感）**∪** `兑换` | 同上 | **319 行 / 22 文件** |

**必须用第三行的模式，理由三条**：① 英文窄模式系统性漏计 CLI 动词的反引号形态（`` `redeem` ``，无尾随空格）与全部中文语义承载——漏计量 = 319 − 113 = **206 行**；② 漏计最密的地方正是缺陷2 所在的 prompt 面（`kidpal-points-write/SKILL.md` 1→13 行、`kidpal-points-answer/SKILL.md` 0→6 行、`workspace-kidpal/AGENTS.md` 1→3 行）与验收夹具（`test_points_ledger_core` 21→81、`test_reward_goal_config` 2→27）；③ 有两个文件只在并集模式下出现，窄模式完全看不见：`server/tests/test_points_goal_units.py` 与 `firmware/main/display/points_page.h`。

**必须同时声明一条假阳性轴（否则 census 会虚高到不可用）**：`兑现` 在本仓测试散文里是通用中文动词（「已兑现 / 未兑现 / 最短兑现」= fulfilled），**不承载兑换语义**，必须从模式中排除。实证：`firmware/main/test/schedule_grid_16px.acceptance.c:54,174,1069,1088,1103`、`sd_card_mount.acceptance.c:68,106,821`、`chrome_ghost.acceptance.c:164`、`server/acceptance/test_story_fetch.py:37` 全部是该用法。若误纳 `兑现`，census 会从 319 行 / 22 文件虚高到 **377 行 / 47 文件**，多出的 25 个文件全是噪声。

**性质声明（防误报）**：319 行是**引用面规模，不是退役规模，更不是改动规模**。B 类换造数手段后断言语义等价保留，历史夹具里的 `兑换游乐场` 事由与儿童口语名目「兑换铅笔」在 v1.73 下**是合法保留项**（契约 §1.4 `reason="兑换铅笔"` 就是新语义的正例），C 类只是文字刷新。真正的 A 类退役抽样估算在 10–20 行量级。**riskTier 不因这个行数升级为 critical**：它是工作量而非不可逆性，不构成 critical 三条触发条任一。

## 4. 拆包预判（意图提示，非权威）

**本节是意图提示。拆包权威 = portfolio-planner 产的四件套（`roadmap.md` + `taskpackage.json` × N + `plan.md` × N + `decision-coverage.json`）经门 1（architect 轻量 checklist review）冻结 + human 过目切法。** 下面给出的包边界、owning 清单与 blocking edges 是 architect 的切法建议，portfolio-planner 可以改，但改了要在门 1 说明理由。

两包共同的档位字段（triage 已裁，不由 portfolio-planner 重判）：**③ 拆包 N=2 / riskTier high / rigor full（两包均是，lite 快路径不适用）/ sourceType proposal（两包均是，`decisionCoverage` 必填不豁免）/ gateProfile = `contract-drift` · `state-machine` · `security` · `ai-cost-audit` · `test-quality` · `evidence-integrity` · `docs-sync`（不含 `migration` / `notification` / `real-db`）**。

**riskTier 从宽读版的 critical 降回 high**，逐条对 `task-intake-and-slicing.md:171`：critical 三条触发条**全部不命中**——① 实现包不写 `docs/contracts/**`，且契约变更是 additive（白名单 9→10 + 新上行消息），宽读版的 breaking 减法已不存在；② **零迁移**（`points/state.json` 形状零变化）；③ **零删数**（删的是 `redeem_points` 的代码路径，不是数据）。high 命中四条（`:172`）：cross-system behavior（OpenClaw prompt ↔ front ↔ points.py ↔ 固件渲染 + 新上行帧）、security 轴（负向写权开放给孩子语音 + `command_id` 闭集防伪造 + relay 双路径恒拒防注入）、state machine with user impact（front pending 确认环 + 固件覆盖层子态 + 10 秒超时）、AI cost/audit correctness（模型判据边界遵循度 + 家长被动可查审计）。**落地后补一条新证据坐实「非 breaking」**：契约面已实测为纯加法——`target` 四键（`id`/`name`/`points`/`asset`）与示例载荷逐字保留，`grep -c "progress" docs/contracts/interface-contract.md` = **0**（钉死宽读轮把固件 host seam 的几何派生量 `pos`/`solid_len`/`overshoot` 误报为 wire 字段的错误；进度线几何从来不是 wire 字段，是设备按帧内 `balance` 与 `target.points` 自行换算的）。**存疑向严的复核**：唯一可能拉回 critical 的是「`redeem` 退役涉及大面积测试改写」（本件实测 319 行引用面），但那是工作量不是不可逆性，不构成触发条。

**spike-first 前置问 = 未命中，非新机制批，不立 spike 包**（`change-triage.md` §2「新机制批判定」）：① 新子系统 = 否（扣分复用 `points.py` 单 writer；确认环三个先例齐备——云端发起的覆盖层演出 = `char` view 与提醒弹窗，设备回执 = alert 渲染即回执，front per-connection pending + 超时巡检 = `pending_stop` 的 `PENDING_STOP_SECONDS` 10 秒窗口，ADR-022 理由段已逐条点名）；② 新外部依赖 = 否（被动可查，不建云端→家长推送通路）；③ 新数据迁移 = 否（state 形状零变化，宽读版的退役键问题在窄读下不存在）。**rationale 强化句（必带）**：确认环是**本仓第一个 front 持有 pending、跨设备往返的写确认环**，host 假设备夹具验不出真机 WS 时序 → 把「front 下发 `points_confirm` → 真机弹窗 → KEY 短按 → 上行 `kidpal_points_confirm` → 落账 → 屏上余额变化」这条完整往返列为 **W2 真机轮的第一个取证项**，且必须是**消费端可观测**（屏上余额与账本分录变化），不是生产者自证（front 日志说「已下发」不算）。

**判 ③ 拆包**，四判据逐条过 `task-intake-and-slicing.md:210-213`：① 改动行数量级——W1 侧含 `points.py` + `front_app.py` + `display_schema.py` + 四处 prompt/部署声明面 + 319 行 census 的实现面处置（其中 server 测试面 11 件）；W2 侧含 `points_page.c/.h` + `view_router.c` + `keybar.c` + `kidpal_render_node.cc` + `mcp_server.cc` + 上行发送缝 + 固件 host 验收——两端合计明显超单包量级，**且分属 Python 与 C 两套工具链**；② 文件面 `server/**` 与 `firmware/**` **天然不相交**（唯一交界是 wire 形状，由 frozen 契约承载、两包都只读消费）→ 拆包零冲突成本、可两 Pod 并行；③ 单包验证预算——一包要跑 server pytest（11 个受影响测试文件）+ host_app runner + 真机看屏 + live QQ 取证 + 部署序核验，超一个 Pod 的 fixBudget；④ N = 2，远低于 Pod 并行度量级。**为什么不判 ② 单包 Full**：唯一吸引力是省掉 workstream + portfolio-planner + 门 1 一层编排，但量级（判据 1）与验证预算（判据 3）双双失衡，且本功能面的直接先例就是把 server 与固件分开（261103 列车的 K1 = 云端账本核心、K2 = 固件设备 UI，各自独立 Full 包）。

| 包 | 切片 | owning（文件面） | 垂直切片与验收要点方向 | blocking edges / launchPreconditions |
|---|---|---|---|---|
| **W1** | 云端扣分链路（拒绝可见 + 确认环云端半 + prompt 四面 + census 处置） | `server/gateway/points.py`、`server/gateway/front/front_app.py`、`server/gateway/display_schema.py`、`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`、`server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md`、`server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md`、**`server/deploy/manifest.yaml`（子命令注记，F-03 补入）**、`server/acceptance/**`、`server/tests/**` | 「一句扣分话 → 建 pending → 下发确认帧 →（假设备）回执 → 落账 → `points_home` + 播报；三类拒绝与超时沿均有语音且零 `points_home` 帧」。L0 backend slice，按 `task-intake-and-slicing.md:201` 可用假设备 WS 独立验证（夹具先例 = `test_points_e2e_spike.acceptance.py:485` `_engine_to_device`），**不要求用户可见 UI**，也**不得声称任何孩子可见的结果** | **dependsOn 261124 实现包已合并**（强度与理由见下）+ 三面 anchors 齐（现已 3/4，`imp` 待本 workstream 拆包后回填）+ 契约 §1.3⑨ / §1.5 第 3、7 条 / §四新条已 frozen（已满足） |
| **W2** | 固件确认覆盖层 + 上行回执（**兼本 workstream 收口轮 owner**） | `firmware/main/display/points_page.c` / `points_page.h`、`view_router.c`、`keybar.c`、`kidpal_render_node.cc`、`mcp_server.cc`、上行发送缝（`application.cc` / `protocols/protocol.cc`）、`firmware/main/test/**`、`firmware/main/test/host_app/main/CMakeLists.txt`（**只追加、不摘除**） | 「收到 `points_confirm` 帧 → 整屏覆盖弹窗压在当前页之上 → KEY/BOOT/10 秒三手势 → 上行 `kidpal_points_confirm` → 收 `points_home` 重画 + 跳积分本页」。设备渲染切片，可用 host 注入帧独立验证 + 真机看屏。**必含 R2 回归 canary：语音轮结束回落原页，不得回退 commit `32534a67`**；**既有 `points_home` 解析与进度线几何断言全部保持绿（零回归守卫，窄读的关键收益）** | 契约形状已 frozen（已满足）；开发可与 W1 并行（文件面不相交）；**真机端到端取证 dependsOn W1 已部署 live** |

**W1 的第一个切片必须是缺陷2 的部署面对账**（不是写代码）：`AGENTS.md:68` 已逐字写「不宣称已记账 / 已兑换成功」而 live 违背 → 只有两种可能（(a) live 与仓内镜像漂移 = 部署面缺陷，改 prompt 无用；(b) 镜像一致但模型遵循度不足 = 需强化措辞）。**不对账就改 prompt 可能白改**。产出 = md5 对比结论 + live 文件实读摘录，落 W1 包证据。顺带覆盖同缺陷另一半：「积分本里的变动得由家长来处理」这句通道口径错话同在 `AGENTS.md` 积分节。

**W1 的 1g changeManifest 基线 = 261124 落地后的 `points.py` 形状**（种子 + 覆盖合并单源，ADR-020），否则会写在旧硬编形状上。

**261124 → W1 的 blocking edge（portfolio-planner 必须遵守，不是建议）**：两批**同改 `server/gateway/points.py` 与同四份部署/prompt 文件**，且是**同文件内的行级交错**——261124 的刷新目标是 `kidpal-points-write/SKILL.md:36`（`redeem --points 40`）、`:105`（「现在激活的奖励要 40 分才能兑」）、`:160`（「游乐场 40 分（出厂默认激活）」）与 `kidpal-points-answer/SKILL.md:22/:26/:30`（40 分字面），而 W1 的退役目标是同一批文件的 `:36`/`:105`/`:132-139`/`:153`/`:172` 与 answer skill 的 `:32`/`:43`/`:49`。**顺序颠倒会让 261124 去刷一个即将被删的动作**（`redeem --points 100`），产生一次纯浪费的改动 + 一个必然的合并冲突面。故：**261124 实现包必须先合并、先部署**；portfolio-planner 须把它写成 W1 的 `dependsOn` 硬边（不是 mergeOrder 注记）。**注意 261124 的实现面档位已由 triage 裁为 ② 单包 Full / riskTier high / rigor full / sourceType proposal，但其 `plan.md` 尚未落、包尚未 launch**（2026-11-28 实查：`delivery/taskpackages/` 无该条目，261124 spine `anchors.imp` 仍为「待回填」）——所以这条边目前是**未消费的前置**，portfolio-planner intake 时必须先确认它已被建立并完成，否则 W1 不得 launch。

**包间文件所有权不相交核实**：W1 = `server/**`，W2 = `firmware/**`，**交集 = ∅**（逐条比对两份 owning 清单）。唯一潜在重叠 = `server/acceptance/**`（若 W2 想加一条 front 层跨端验收）。**处置**：W2 **不得写入 `server/**` 任何文件**；跨端验收要么归 W1 的 owning（W1 拥有 `server/acceptance/**`），要么由 W2 在 `firmware/main/test/**` 下**新建独立文件**并追加进 `HOST_ACCEPTANCE_SRCS`（`CMakeLists.txt:25`，既有条目在 `:368`/`:378`/`:387`，**只追加不摘除**）。

**垂直切片维的诚实标注（必须写进 roadmap 与两包 plan）**：W1 与 W2 各自**可独立验证，但都不可独立交付**。确认环是跨端往返，任一端单独 live 时功能完全不可用（F_new + S_old：旧 front 永不发 `points_confirm`，弹窗永不出现；F_old + S_new：旧固件 `view_router` 按 UNKNOWN 拒收，pending 10 秒超时，孩子「说了扣分却什么都没发生」）。`task-intake-and-slicing.md:201` 要求的是「可独立**验证**」而非「可独立**交付**」，故切法成立；**代价由 §5 收口标准显式承接**（一次两端都 live 后的联合真机轮，owner = W2），不留成无 owner 项。

## 5. workstream 收口标准

**收口轮 owner = W2**（其真机取证必然要求 W1 已 live，故 owner 归属是结构性的、不是指派性的）。**一次联合真机端到端轮**覆盖以下全部，缺一不算收口：

1. **§1 七条业务目的逐条真机可观察**：
   - 目的 1：真机说「兑换铅笔扣五分」→ 弹窗（扣 5 分 / 事由「兑换铅笔」/ 扣后余额）→ KEY 确认 → 屏上余额 −5 + 详细账本出现该条单行分录 + 跳积分本页。
   - 目的 2：三手势各跑一次（KEY 确认 / BOOT 取消 / 10 秒静默），取消与超时均不落账、停留原页、给一句轻回应；覆盖层内页点消失、BOOT 不翻页。
   - 目的 3：余额 3 时说「扣 5 分」→ 不落账 + 孩子听到含真实余额的一句说明 + `state.json` 零写入。
   - 目的 4：**四条独立取证**（缺事由 / 超余额 / 畸形意图 / 确认超时），每条都要有「孩子听到一句如实说明」的录音或串口实录 + 「屏上零 `points_home` 帧」的 front 日志。
   - 目的 5：真机扣分回合的模型话术实录，不含任何预宣式措辞。
   - 目的 6：真实 QQ 发一条扣分命令（带唯一 canary 事由）→ 单行 key=value 回执含 `delta` / `balance` / `reason` / `command_id`；另发一条歧义命令 → 一次性普通文本报错、不追问。
   - 目的 7：真实 QQ 问「最近扣了什么」→ `recent` 回执如实列出该 canary 条目。
2. **模型判据边界遵循度实证（🟡 来源 (a) 的兜底）**：至少三种句式各跑一次并记录模型实际产出的 action——「兑换铅笔扣五分」（事故原句，必须产 `deduct_points`、`points=5`、`reason` 取名目）、「扣20分」（裸扣分句，必须产 `deduct_points` 且不被任何门禁拒绝）、「我要兑换游乐场」（**旧门禁的触发句，现在必须产 `deduct_points`、`points=100`、`reason="兑换游乐场"`，而不是被拒**）。三条都不得出现 `redeem_points`。
3. **确认环真机往返时序（🟡 来源 (b) 的兜底，W2 真机轮第一取证项）**：消费端可观测的完整链——front 下发 → 弹窗出现 → KEY → 上行 → 落账 → 屏上余额变化，附时延记数（供 §6 留根第 ②③ 条回填 arch §6.5 第 4 条与 NFR-PERF-4 两段软时延）。**不接受生产者自证**（front 日志说「已下发」不构成通过）。
4. **部署序证据（三件齐）**：① 烧板记录（W2 固件版本 + 烧写时间）；② front 部署记录（云端重启 + 版本号）；③ **prompt 四面 md5 核验**（三份 prompt + `server/deploy/manifest.yaml`；仓内镜像 == live 铺放件，`verify-deploy.sh` 口径）。**md5 相等只证明部署保真、不证明语义正确**，故必须与 ⑤ 并列。
5. **退役面机械清零核验**：`grep -rn "redeem" server/deploy/` → **0 命中**（依据 = 已 landed 的 arch §5.5.5 逐字「`redeem_points` 已随 `261128-points-freeform-deduct` 退役，**不再出现在任何 prompt 面**」）；`grep -rn "redeem\|兑换" server/gateway/ firmware/main/display/` → 只剩 C 类历史注记与合法保留项（儿童口语名目 / 历史分录事由），逐条在 W1/W2 的 docs-delta 里点名。
6. **R2 回归 canary**：语音轮结束**回落原页**，不得回退 commit `32534a67`（「语音轮结束回落原页而非首页——修 P2/P3 被踢回 P1」）。此项在 W2 的冻结验收断言里单列，且在真机轮实跑一次（确认环收口后从 P2 发起扣分 → 取消 → 必须回 P2，不得回 P1）。
7. **零回归守卫**：既有 `points_home` 解析、进度线几何（`kidpal_points_progress`）、`points-delete-confirm`、分页与删除重算的真机行为不变；`points_page.c` 的「revision / balance / target 必带」校验原样保留即继续为真。
8. **两条冻结验收基数断言反转后的五条 additive 守卫全绿**（D-14 清单 (i)–(v)）。

**合并 ≠ 部署，live 门只认 live 证据。** 设备不在手边时：W1 可先合并 main 但**不部署 live**，等设备在手时按「烧板（W2）→ 部署云端（W1）→ prompt 四面同窗铺放 + md5 核验」一次完成；**不采用云端先部署的方案**（会落进 arch §5.3.3 四格分析的第 ② 格：账本安全但体验劣化 = 缺陷1 翻版）。**合并序与部署序无关**（两包文件面不相交，谁先合并皆可）。

## 6. 留根清单

不关的根 + 交日落复盘项 + 登记不硬治项：

1. **front 对 `redeem_points` 的「一个版本显式拒绝 + 语音说明」的移除时点**（ADR-021 决策②、契约 §1.4 表后段 `:262`）。移除条件 = 下一个固件批顺带摘除；在此之前该拒绝路径必须保持「不静默、不当 `deduct_points` 执行」。摘除时点无人盯就会变成永久残留，故在此点名。
2. **`points_confirm.timeout_sec` 的真机调优定数**。回填点已指名 = arch §6.5 第 4 条（`:401`，「起步 10 秒，真机调优定数后回填本节」）。契约 §1.3⑨ 只给缺省示意，不进定数（ADR-022 备选⑨）。
3. **NFR-PERF-4 两段软时延的真机定数**（「说完 → 确认弹窗出现」与「确认 → 积分页刷新出新余额」）。阈值权威 = `requirements.md` NFR-PERF-4（`:858` 起），arch §4（`:153`）明写「不在架构写数」。
4. **「模型预宣 + 网关注入更正 = 孩子听到两句矛盾话」的根治另立批**。现状短窗去重路径已同型（`front_app.py:1081-1101`），属既有 accepted residual；本批只以 prompt 禁令句强化 + 确认提示语改由 front 注入缓解（§3.3 第 7 条）。
5. **arch §5.3.3 新增的部署序条（`:283`）是否需要 live 演练证据**——本件裁定：**需要，但只需一次、并入 §5 收口轮的第 4 项**（烧板记录 + front 部署记录 + prompt 四面 md5），不另立演练批。理由 = 该条本身自陈「两格中间态都 fail-safe，故部署序是强推荐而非硬约束」，序错的后果是一段功能空窗而非数据损坏，一次真实部署的证据足以支撑该定性；若将来出现第二个跨端 additive 批次，再评是否升为常设演练项（YAGNI，不预设）。
6. **W1 的 1g 逐行 A/B/C census 产物落点**——本件裁定：落 **W1 的 `delivery/taskpackages/<W1-id>/plan.md`**（或该包的 1g 回执件，随包证据入库），**不落本 workstream 目录**。理由 = census 是该包的 changeManifest 派生物、随包生命周期走；本 workstream 只保留 §3.5 的口径定义与三类处置授权（长周期记忆），不复制逐行结果（避免双源漂移）。收口时 integrator 的 docs-delta 引该包 census，不回抄。
7. **`kidpal-points-answer/SKILL.md` 的兑换语义改写需要一条独立验收断言，而不只是 token 清零**（`review.md` F-02）。留根形态 = W1 的 acceptance 里加一条「answer skill 不得出现『够不够兑换 / 还差 N 分才能换 / 攒够就能换』这类门禁式答复口径」的语义断言；`grep` 清零只能证明 token 没了，证明不了语义换向。该断言的判据字面归 W1 的 acceptance-author，本件只钉「必须有」。
8. **census 两轴模式（英文裸 token + 中文语义 token，并显式排除假阳性轴）作为可复用纪律**——本批实证了单轴英文模式的漏计量达 206 行（§3.5）。是否把它写成 `.claude/references/` 里的通用 census 纪律归 `/gov-change`，**本件不立 ARQ**（单次实证不足以立通用规则；留作 loop-retro 素材，若下一个退役批再现同型漏计则立项）。
9. **不借本批结项的既有 debt**：`REQ-261126-custom-target-points-edit`、`TECH-261126-preset-override-seed-equal-semantics`（两条属 261124 线，保持 live）；`TECH-261023-openclaw-tool-face-prompt-only-readonly`（并行防线，本批继续依赖「模型只产薄意图、front 确定性执行」，若改为模型直写账本须先正面处理该条并重审）。

## 7. 评审记录（append-only）

- 2026-11-26/27/28 · human 裁定链（三轮，后一轮推翻前一轮的部分按最终态读）：任意金额 + 余额封顶 + 不得扣成负 + 设备端确认弹窗（在看到「改判 ③拆包 / 触 UI / 要出图」代价声明后仍选它）+ 家长被动可查 + QQ 同开不弹窗 + 删 `redeem_points` + 不留兼容窗口 + **推翻宽读、改裁窄读**（原话「为啥移走进度线…」）+ 不出图真机轮看实物 + 预授权「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」。裁定原话逐字权威 = spine `openQ` 19 条（全部 resolved），本件 §3.2 只留对照痕。
- 2026-11-28 · 需求面：`/requirement-change` 档 2 + 触 UI，v1.73 frozen（commit `780f8973`）。requirement-reviewer **五查 PASS / GREEN、零必改项**，四条不阻塞建议全部采纳（含两处档 0 勘误：§2.1① 「超时 60 秒 → 回常显」改「回原页」，系 commit `32534a67` 只改实现未同步需求文本的存量漂移；`docs/glossary.md:19`「记录语境」P3→P4）。出图与看图终拍经 human 明示豁免，档 2 其余流程一步未减。
- 2026-11-28 · 架构+契约面：`/arch-change` 主路径 Track B，landed（commit `7e27fc63` / tree `982ee968`）。architect-reviewer R1 BLOCK(F1) → **R2 GREEN**；landing-verifier **PASS**（九条证伪判据全未命中，并做第五方独立抽取确认 `landing-edits.json` 是 §2 的机械翻译无私货）；`pre-merge-escalation-gate.mjs` 实测 **PASS**（kind=gov）。落地 = `docs/architecture.md` 578→581（+25/−22）、`docs/contracts/interface-contract.md` 380→397（+24/−7）、`docs/decisions/ADR.md` 176→193（+17/−0，`^## ADR-` 20→22）；新增 ADR-021 / ADR-022，ADR-020 按 ADR-014 amend 先例补注记、未加 superseded。
- 2026-11-28 · 实现面 `/triage-change` ③拆包：architect 分流 review 返回 **③拆包 N=2 GREEN**，实质单轮 review findings F-01–F-12 与 sign-off 全文 = `review.md`。本 PROPOSAL 由 architect 起草（设计稿 §9 骨架 + 上游三面落地后真实文本校准 + F-01–F-12 回灌），**主线程搬运落盘、不改内容**（`change-triage.md` §1 写域零扩张）。
- 2026-11-28 · human 触点②：**FROZEN v1.0**（作者≠判官；architect 未自冻）。**行使方式如实记 = 主线程据 human 预授权代盖，human 未逐字复核本件全文**：预授权原话逐字「启动流程，我提前给你授权，该改需求，架构，实现就按流程走吧，你来负责启动流程，可以headless，如果没卡住的话」；§1 七条业务目的已于同日以白话 summary 呈 human 并得「没问题，你triage开始做吧」。§1 自检第二查要求的两个 🟡 知情项（**(a)** 模型判据边界遵循度只有 prompt 面纪律承载、无机械闸兜住，2026-11-26 21:19 真机事故即该风险面实证；**(b)** 确认环是本仓首个 front 持 pending 跨设备往返的写确认环，host 假设备夹具 `test_points_e2e_spike.acceptance.py:485` `_engine_to_device` 验不出真机 WS 时序）已按「不阻塞冻结但不得静默」在主线程呈报中显式告知 human，兜底安排见 §5 与 `review.md` F-10。冻结后拆包下游 = portfolio-planner 指 workstream `261128-points-freeform-deduct`；**launch 硬前置未解除**：W1 仍须待 261124 实现包合并（merge order，同改 `server/gateway/points.py` 与同四份 deploy 声明面）。
- 2026-11-28 · **门 1（拆包冻结门）GREEN**（architect 判官实例，全文见 `review.md`「门 1」节，由主线程搬运 append、commit `da6db625`）：四件套经独立实读实跑复核——五项 checklist 全过、workType 两型并核通过、八条必审项成立、六条自报项处置正确、包间文件所有权交集 ∅、decisionCoverage 38 条零 dropped、launchPreconditions 四条真实且如实标 unverified、riskTier/rigor 未降、261115 批的 F-04（预写 acceptance 三面）与 F-09（缺 task_plan / 未登记 milestones）两类缺陷未重犯。findings 仅 4 条 MINOR/建议（M1-01 census 差集 321/24 vs 319/22、M1-02 「prompt 四面 md5」对 manifest.yaml over-claim、M1-03 `securityReviewRequired:false`、M1-04 mergeOrder 与 §5「谁先合并皆可」的表面张力），无 BLOCKING/MAJOR，均不构成拆包制品回修。判官另实读 `pre-merge-escalation-gate.mjs` 确认本件（workstream review.md）不进合并闸（`isGreenVerdict` 只作用于 `delivery/review/<changeId>/PROPOSAL.md` 且仅 `kind=gov`；本两包落 `delivery/taskpackages/` 判 `kind=devloop`、读 `supervisor-verdict.json`）。**门 1 GREEN 的效力边界**：只表示拆包四件套冻结、切法成立；不授权任何包 launch（LP[1]–LP[4] 须由 launch 执行者核为 verified）；不豁免 dev-loop 任何一道闸。
- 2026-11-28 · **human 触点②（第二次）：裁 C-1/C-2/C-4 授权载体 = 「amend D-14 + 重新 FROZEN」，本件随之 FROZEN v1.0 → v1.1**。背景：拆包期交叉扫描查出三条冻结断言对撞，均不在 v1.0 的 D-14 两条授权反转内、也不在 `review.md` F-11 的五条 must-stay-green 清单内；门 1 判官逐字实读核实三条成立（C-1 `test_points_e2e_spike.acceptance.py:903-906` 断言 AGENTS.md 必须含 `redeem_points`，与「prompt 面 redeem 清零」直接对撞即硬红；C-2 `test_qq_points_channel.acceptance.py:782` 的 `redeem` 子命令 needle，CLI 退役即硬红；**C-4 `test_session_end_intent.acceptance.py:90` 的 `POINTS_ACTIONS` 不报红但静默失效**——`redeem_points` 移出 `GATEWAY_DECISION_CONTROL_ACTIONS` 后该断言会以「unknown / not forwardable」的理由继续绿，覆盖退化为 vacuous，而 `deduct_points` 零正锚）。判官定位三条属 re-spec 类（含删除行，不适用 `DEV-GOVERNANCE.md §6` tighten-only 窗口），**授权裁定权归 human、判官只给建议不代裁**，并给两条载体路径。**human 选首选路径**（amend D-14 + 重新 FROZEN），理由 = 授权留在 FROZEN 设计单一源、与 D-14 既有三载体链同构。amend 内容 = D-14 标题由「反转 2 条」改「反转 5 条」+ 行内追加【v1.1 amend】段（三条逐字授权对象 + **每条反转后必须同时补的正锚**，其中 C-4 必须追加断言显式钉 `deduct_points ∈ GATEWAY_DECISION_CONTROL_ACTIONS`，防同一病灶的镜像复发）。**amend 范围严格限于 §3.1 D-14 一行 + 状态行 + 本节**，§1 七条业务目的与其余各节逐字未动，故 v1.0 的 FROZEN 凭据与门 1 GREEN 结论继续有效、**不重过门 1**。**连带义务（主线程已执行）**：PROPOSAL 文本变更 ⇒ `computeFrozenPin` 变 ⇒ 两包 `taskpackage.json` 的 `origin.upstreamFrozen` 与 workstream `decision-coverage.json` 的 `upstreamFrozen` 必须同步重算回填，否则 `--check-launch` 判上游漂移。W1 的 LP[3]「C-1/C-2/C-4 授权裁定」conjunct 自此满足（其余 conjunct「human 过目切法」同日由 human 追认 FROZEN 时一并行使）。
- 2026-12-02 · **human 裁定（第三次）：C-5 同型授权，本件随之 FROZEN v1.1 → v1.2**。背景：W1 Pod（`261128-pfd-cloud-deduct`）Step 1g 前置技术预评在已落地的 261124 基线上重跑实读，新查出第六条冻结断言对撞 **C-5** = `server/tests/test_points_spike_units.py:531-535` `test_points_actions_are_decision_class_not_forwardable` 钉 `{"add_points","redeem_points"} ⊆ GATEWAY_DECISION_CONTROL_ACTIONS`；F-06 授权的成员换代后该断言真红（不 vacuous），且契约 §1.5 第 3 条（`:272`）已明写 `redeem_points` 不再是决定类成员，故保留旧成员不可行。Pod 内以 AskUserQuestion 显式提问（未自裁），human 原文「同型授权，amend D-14 到 v1.2（推荐）」，决策入 pod-events `human-decision`（eventId `8bf5d4be-c9f0-4a1a-9573-a0fe4480a754`）。amend 内容 = 状态行 v1.1 → v1.2 + D-14 行内【v1.2 amend】段（C-5 逐字授权对象 + 反转后断言要求），**§1–§7 其余各节逐字未动**，故 v1.1 的 FROZEN 凭据与门 1 GREEN 结论继续有效、不重过门 1。**连带义务**：PROPOSAL 文本变更 ⇒ `computeFrozenPin` 变 ⇒ 两包 `taskpackage.json` 的 `origin.upstreamFrozen` 与 workstream `decision-coverage.json` 的 `upstreamFrozen` 同步重算回填（本次 W1 Pod 执行，因为两包均未 launch 消费 pin）。
