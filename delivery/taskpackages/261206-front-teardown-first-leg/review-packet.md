# Review Packet · 261206-front-teardown-first-leg

> 包形：dev-loop / sourceType=maintenance · rigor=lite · riskTier=medium（planner 声明；合并门以 `supervisor-verdict-gate.mjs` 从 `main...HEAD` 机械重派生为准）· gateProfile=[test-quality, docs-sync] · 归属 workstream `261115-session-channel-resident`（程序级记忆留 `tech-debt-reduction`）。
> 分支 `dev/pod-m2` · base ref = 点火时 HEAD `2965c94c`（merge_base 同）· 本包改动已 commit 于本包 feature 提交（尚未 push、未 merge）。
> 白盒复核：**不是本包义务**——本包非 nano 档（②单包 Lite / medium），无 architect 白盒复核适用（白盒复核为 nano 判档前提）。

## 1. Change Size

- **Files changed（实现 + 测试面）**：
  - `server/gateway/front/front_app.py` — **+8 / −0**（ws_gateway try 块内、`_done` 异常检查后、finally 前，加恰一处收尾归因日志；`_first_leg` 局部变量 + 两行注释）。
  - `server/acceptance/test_front_teardown_first_leg.acceptance.py` — **新建 636 行**（FTL-A1..A4 冻结验收，fixture 自含、双桩照 RCL-A3/SCRF-B5 既有形态重建；零改任何既有冻结件）。
- **Net diff（对账面 firmware/** + server/**）**：server 面 1 改 + 1 新增；front_app 净 +8。
- **Scope**：server-only（front 代理会话收尾观测 + 回归齿补齐）；零 wire 帧、零固件、零 `docs/contracts/**`、零 spec。
- **Split recommendation**：无——单一自洽变更（一条日志 + 一组配套冻结齿 + docs 闭账）。

## 2. Verification Evidence

- **Structural gates（final r3 十闸全绿，`observedGateExit=0`）**：taskpackage-required / change-manifest / **firmware-build（ESP-IDF 真编译 pass，idf.py via venv）** / contract-lint / acceptance-coverage / mutation-check(skip=绿) / docs-sync / security / unit / acceptance 全 `ok:true`。承重 fact = `delivery/taskpackages/261206-front-teardown-first-leg/verifier-evidence/rounds/r3.json`（phase=final / round=3 / invocationId `76a8f6bb-2ee2-404e-aeb4-33c9fade77d0`）。`verifier-evidence-check` 复核 **factOk=true / observedGateExit=0**。
- **冻结验收（FTL-A1..A4）**：4/4 绿。A1 行为级（engine-leg-first 完整收尾 + cancel(ws_disconnect) + 会话 pop + 双腿摘除 + 设备腿弃收 `receive_cancelled`）；A2/A3 observability（进程内 logging.Handler 捕获真实 emit，first_leg=engine / device）；A4 单源结构守卫（token 在 front_app.py 源文本恰 1 处）。红基线 = 3 failed（A2/A3/A4）/ 1 passed（A1 must-stay-green），见 taskpackage `redBaselineResult`。
- **全量 server 离线基线**：unit 闸 **575 passed / 9 deselected / 45 subtests / 0 failed**；acceptance 闸 **538 passed / 9 deselected / 45 subtests / 0 failed**。acceptance 538 = 上游基线 **534** + 4 条新 FTL（全绿）——**零新增红，既有冻结件（RCL/SCRF 等）零回退**。
- **Security gate**：`securityReviewRequired=false`，pass。
- **Mutation check**：跳过（绿）——无 DB/落库/事件存储面；行为断言即 fixture 内真实进程内对象（StoryAccumulator cancel/pop、`_alert_legs`/`_session_legs_map` 摘除、`receive_cancelled`）的 before/after 状态变异，日志断言经进程内 Handler 捕获。
- **Docs sync**：pass——`docRefs` 已回填归档终态路径，场上有件。

## 3. Docs Sync

- `docs/debt/tech/TECH-261011-front-half-open-proxy.md`：frontmatter 翻 `closed` / `closed 2026-12-08` / `closedBy 261206-front-teardown-first-leg` + 正文 append 闭账段（含 human 2026-12-06 范围 A / 选项 B 排除）。
- `debt-render.mjs` 自动归位 `docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md`（人不搬文件），两处 INDEX（`docs/debt/tech/INDEX.md` + `docs/debt/tech/_archive/2026/INDEX.md`）再生。
- `delivery/workstreams/tech-debt-reduction/task_plan.md` W1 项 5 销账行（范围 A 口径收窄 + 选项 B 已排除）；两处 progress（`tech-debt-reduction` / `261115-session-channel-resident`）append 收口段。
- **契约 / 需求 / 架构面零改动**（`NO_CONTRACT_CHANGE`）——详见 `docs-delta.md`。spec 面零漂移，无需交 architect。

## 4. Demo 对账（workstream 包必填）

- **本包效果段锚**：`delivery/workstreams/tech-debt-reduction/task_plan.md` W1 项 5 + plan §3「单发射点收尾归因日志」/ §4「engine-leg-first 反向冻结齿」。
- **demo 证据形态**：**FTL-A1..A4 四齿**（behavior + observability + 结构守卫三层断言，真 ws_gateway + 真双泵 + 真 StoryAccumulator）+ **全量 server 离线基线**（unit 575 / acceptance 538 全绿，零新增红）。
- **一致性结论**：D1（engine-leg-first 不悬挂行为）↔ FTL-A1 对上；D2（收尾归因日志 `ws_session_teardown first_leg∈{engine,device,both}` 单发射点）↔ FTL-A2/A3/A4 对上；journal 零事件缺陷闭环 → 两泵吞异常、`ws_pump_ended` 只在异常逃逸命中，本行落正常收尾沿，与 plan 效果**一致**。设备腿「真关闭」不在离线 demo 内承载，归 live 面（见 §5 GAP-1）。

## 5. 未覆盖面申报（逐条一行，对照 acceptance[] + 契约/决策条目 + 效果段）

- **GAP-1**：设备腿**真关闭**（normal 路径无显式 close，依赖 handler 返回后 ASGI 层隐式关闭）= live 面；本件不断言 `idle socket.closed_with`（fake 不建模 ASGI 隐式关闭），也不造显式 close 假齿（选项 B 排除面）。
- **GAP-2**：收尾日志**落盘面**（ECS journal 保留 / kplog 轮转）不钉——只钉进程 logger `kidpal-front` 一行冻结 token。
- **GAP-3**：ws_gateway 自身被外部取消（进程关停）时 CancelledError 从 wait 抛出、走 finally 但本归因行**不落**——plan §3 已申报的已知边界，本件不扩。
- **GAP-4**：live journal 可见 `ws_session_teardown`（FTL-X5）= 部署后主线程顺带观察（**非 blocking 门**，不挡合并）。
- 其余设计面均有 FTL 验收承载；**无其它未覆盖面（零缺口）**。

## 6. Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| （本 diff 零新增 `minimal:` 标记） | — | — | no-trigger |

- 注：`front_app.py:3354` 存在**既有**（非本 diff 引入）心跳间隔 `minimal:` 标记——本包零触碰该区（`git diff` 仅 3506-3516），不纳入本包简化债务。

## 7. Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | Maintainability | `_first_leg` 用链式条件表达式（`"both" if ... else "engine" if ... else "device"`）略密 | changed-code hunk `front_app.py:3511-3514`；readability heuristic（非规范来源，judgement） | 无需动作（形态照 plan §3 既定、可读且正确；替换为 if/elif 不增加价值） |

- **无 BLOCKING / SHOULD finding**。结构闸（tsc/lint/contract-lint 等）PASS 不复述为 finding（归 §2 verifier evidence）；gate 全绿仍需完整五轴语义 review（下节）。

## 8. Five-Axis Review

1. **Correctness**：`pump_up`/`pump_dn` 均为 `asyncio.create_task(...)`（`front_app.py:3446-3447`）之 Task 对象，故 `pump_up in _done` 按 Task 身份命中正确（`asyncio.wait` 返回原 Task 集合，非协程）。FIRST_COMPLETED 保证 `_done` 非空 → 三分支穷尽且互斥：双泵同拍 = both、仅 pump_up = engine、否则 = device。三向断言由 FTL-A2（engine）/ A3（device）实跑钉死；both 分支由判定逻辑自洽覆盖。req 偏移零、控制流零变更、`ws_pump_ended`（异常逃逸 warning）语义零偏移。
2. **Test quality**：三层不互替——A1 承载行为重量（真 ws_gateway + 真双泵 + 真 StoryAccumulator 取消/弹会话 + 真双腿摘除 + 设备腿弃收机判 proxy），A2/A3 是进程内 logging.Handler 捕获的 observability 断言，A4 是源文本单点结构守卫（story_record_ctx_enter 先例同型）。零 sleep、限时只用 wait_for 6s 预算（RCL-A3/SCRF-B5 同款）。fake 只替代两端 socket（EQ-1/EQ-5）。零改既有冻结件。
3. **Contract/boundary safety**：日志是进程 journal 事件、非 wire 帧；`docs/contracts/**` 零触碰，S-F2.2 断连取消兜底语义（RCL-A3/SCRF-B5 已冻）零偏移；零 firmware / 零 wire。`NO_CONTRACT_CHANGE` 成立。
4. **Operability/security**：`corr_id=<session_id>` 与既有 `ws_pump_ended` 行形状一致；级别 info（正常收尾沿）vs warning（异常逃逸）分工清晰。无 secret / 权限 / 输入面新增。日志不泄敏感内容（仅 session_id + 枚举腿）。
5. **Maintainability/simplicity**：+8 行、局部、易懂；local 深模组（收尾归因在既有 try 块内单点，不引入新抽象）；deletion test = 删掉该行则 journal 归因能力消失、复杂度不转移到调用方（真观测价值）。单源纪律（token 恰 1 处）由 A4 结构守卫钉死。

## 9. Residual Risk

- **Known limitation**：GAP-1 设备腿真关闭 / GAP-2 journal 落盘 / GAP-3 外部取消边界（见 §5）；均已在冻结件显式申报、不当已兑现。
- **Follow-up recommended**：FTL-X5 live journal 顺带观察——下次 ECS 部署后 front journal 可见 `ws_session_teardown` 事件（主线程部署轮簿记，非 blocking 门，不挡合并）。
- **Human decision needed**：无新增人类决策——human 2026-12-06 已裁范围 A（选项 B 显式排除）；riskTier=medium 未达升级线（plan §9），合并门照常走 supervisor 复核 + 前置升级闸。
- **decisionCoverage 中 `landsIn: dropped` 且 `reason: risk-accepted` 条目**：
  - D4: 选项 B（显式 websocket.close / 1011 新用点）本包显式不做 — `landsIn: dropped` — reason: `risk-accepted` — human 2026-12-06 裁范围 A，正常路径设备腿关闭维持 handler 返回后 ASGI 隐式关闭；将来如需显式化另行 intake。

## 10. 回滚路径

- 全部改动在 `dev/pod-m2` 的本包 feature 提交内，未 push、未 merge main。
- 回滚 = 对本包 feature 提交执行 `git revert <sha>`（代码 + 冻结验收 + debt 闭账（含归档件/INDEX）+ task_plan/progress 簿记 + docs-delta/review-packet 一并回退），或合并前直接丢弃该提交。
- 无不可逆副作用：front_app 只增一行日志（行为零变更）；debt 可 `debt-render` 按 status 翻回 deferred 自动搬回顶层；无落库/迁移/线上文件改写。

## 11. 集成执行回报

- **final 终验圈定**：`test-scope-final.txt` = 40 条（FTL 新冻结件 ∪ blast radius 直接命中 acceptance 件 ∪ 全量 server acceptance 断言面 ∪ 命中 unit 件 `server/tests/test_reminder_units.py`）。detect_changes（project=C-AI-KidPal-pod-m2，base=main，merge_base=2965c94c）impacted_total=17、modules=server/acceptance 12 / server/gateway 2 / server/tests 3；per-Pod 专属图索引可用 → **正常圈定、未降级**。
- **final r3 实测**：十闸全绿 `observedGateExit=0`（firmware-build 真编译 pass）；unit 575 / acceptance 538 全绿；`verifier-evidence-check` factOk=true。test-scope 清单落盘路径一行记入本节 = `delivery/taskpackages/261206-front-teardown-first-leg/test-scope-final.txt`。
- **closeout**：`closeout-check.mjs --update-index` exit 0；两 blocking 制品 `docs-delta.md` / `review-packet.md`（本文件）在场。

## 12. Closeout

- 两个 blocking 制品：`docs-delta.md`、`review-packet.md`（本文件）在场。
- 承重机器件：`verifier-evidence/rounds/r3.json`（final round fact，authority=bearing）。`verdict.json` / `verification.json` = post-cutoff **advisory（non-bearing）**，包目录未产投影（advisory 缺省，不阻塞 closeout）。
- `closeout-check.mjs --update-index` 结果见提交前日志（exit 0）；等待 supervisor 合并门裁断；integrator 不 push、不 merge。