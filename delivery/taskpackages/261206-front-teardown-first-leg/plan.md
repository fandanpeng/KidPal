---
changeId: 261206-front-teardown-first-leg
rigor: lite
riskTier: medium
sourceType: maintenance
reviewed-by: architect（/triage-change 快审，2026-12-06；human 触点①已确认 ②单包 Lite / medium，同日）
date: 2026-12-06
---

# 261206-front-teardown-first-leg — front 代理收尾反向（engine-leg-first）冻结齿补齐 + 收尾归因日志

## 0. 分流裁决记录（/triage-change，2026-12-06）

- 五档 = **② 单包 Lite**；riskTier = **medium**；human 触点①已确认（2026-12-06）。
- rationale 摘要：Lite 五判据全中（单一来源 = TECH-261011 debt 晋升 + human 范围 A 裁决；单 owning 子系统 = server/gateway/front；无悬挂契约/人类决策——范围 A 已裁、选项 B 是显式排除非 pending；无迁移删数；一轮可收）。不升 Full：medium 未达升级线；单向守卫信号（security 轴/迁移/跨包/core.*/触契约）零命中；debt 条目「riskTier: medium 须 Full 齿」针对**行为修复本体**——已由 261021-p3-record-cancel-lifecycle F1 落地并带 RCL-A3 行为齿，本包零控制流变更（只加一条日志），「齿」义务由新增**行为级**冻结验收承载（真 ws_gateway + 真双泵驱动、非 mock），Lite 不豁免任何一道闸。不判 nano：有验收语义净增（四条新齿 + 新日志 token）→ 命中 nano 排除清单「意图需要新行为验收语义承载」。非新机制批（既有收尾链补齐，无新子系统/新外部依赖/新数据迁移）。
- lite 判注（快路径资格）：**server pytest 可离线闭环**——零网络 I/O、fastapi 本地 stub、fake ws 双桩、`-m "not live"` 可跑，RCL/SCRF 同型 harness 先例在世；零 firmware 面，快路径适用（launch 面环境后置；firmware-build 相位天然 N/A，final 恒跑）。
- 逃生门：**NO_CONTRACT_CHANGE**（日志是进程 journal 非 wire 帧，docs/contracts 四节零触碰；设备端行为零变更；spec 面零改动——收尾语义 261021 批已冻，本包补反方向覆盖 + 可观测性）。单面实现，触面 = 1，不建 spine，无需先派 architect-reviewer 四分类。
- 本 plan 是 architect 审过的 reviewed plan，planner **只读消费、改需留痕**；§3/§6 可视作 Step 1g 前置技术预评的等价产出（留痕 = 本文件 reviewed-by 行），无需重派 architect 预评；实现中 builder/fixer 发现 changeManifest 范围不够 → 经 planner 带根因假设走扩单通道回评 architect（fixer.md 边界节），不得原地自扩。

## 1. 背景与来源

- debt 晋升：`docs/debt/tech/TECH-261011-front-half-open-proxy.md`（SHOULD / deferred，trigger「下个动 server/gateway/front 的包」）。原缺陷（`gather` 悬挂致半开会话）已由 261021-p3-record-cancel-lifecycle F1 修复（`asyncio.wait FIRST_COMPLETED`，commit e4b6847c）；本包 = 复核后残余补齐。
- human 裁决（2026-12-06，范围 A）：不做显式 `websocket.close`/1011（选项 B 排除，将来如需另行 intake）；补 engine-leg-first 方向冻结验收 + 收尾归因日志（零业务行为变更）+ TECH-261011 闭账。
- 总流：`delivery/workstreams/tech-debt-reduction/task_plan.md` W1 项 5；包归属 workstream = `261115-session-channel-resident`（其 PROPOSAL 已 FROZEN，本包零改动）。

## 2. 代码事实锚（triage 复核已核验）

- `server/gateway/front/front_app.py:3496-3508` — `asyncio.wait({pump_up, pump_dn}, FIRST_COMPLETED)` + 取消对侧泵 + 限时回收；`ws_pump_ended` warning 只在泵异常逃逸时触发。两泵各自吞异常（`:2477-2478` `except Exception: pass`；`:2766-2767` `except (WebSocketDisconnect, RuntimeError): pass`），异常从不逃逸 → `ws_pump_ended` 永不命中，引擎死时 front journal 零事件。
- `:3509-3530` finally 五步 — 心跳 cancel + 限时回收 → `_unregister_alert_legs` → `_unregister_session_legs`（`_session_legs_map` `:3262`，按 device_ws 身份摘除）→ `_get_story_acc().cancel(sid, reason="ws_disconnect")` → `_record_ctx_clear`。
- `:3531-3533` — 唯一 `close(1011)` 只在建连失败分支；正常收尾路径无显式 close，依赖 handler 返回后 ASGI 层关闭（本批不显式化 = 选项 B 排除面）。
- logger = `logging.getLogger("kidpal-front")`（`:62`）。
- 现有齿只覆盖**设备腿先断**方向：RCL-A3（`test_record_cancel_lifecycle.acceptance.py`，`_SilentUpstream` 永静默 + 设备腿断）/ SCRF-B5（`test_session_channel_resident.acceptance.py`，harness = `_gateway_env` + `_fake_engine_connect` + `_SilentUpstream`）。engine-leg-first 方向（pump_up 先结束 + 设备腿空闲）无冻结覆盖；`_GatewayDeviceSocket.closed_with` 有记录但无人断言。
- 心跳默认开（env 未设 → True），loop sleep-first（约 120s），毫秒级测试内零 keepalive 帧；finally 首行 cancel + 限时回收为既有承重行为（`:3472-3477` 注释锚「绝不进 FIRST_COMPLETED 集合」）。

## 3. 修法（实现面 = front_app.py 单点，零控制流变更）

ws_gateway try 块内、`_done` 异常检查循环之后、finally 之前（现 `:3508` 后）加**恰一处**结构化日志：

```python
log.info("ws_session_teardown corr_id=%s first_leg=%s", session_id, first_leg)
```

- `first_leg` ∈ {`engine`, `device`, `both`}：按 pump_up / pump_dn 在 `_done` 中的成员判定（FIRST_COMPLETED 保证 `_done` 非空；双泵同拍齐 = both）。
- 级别 info（正常收尾沿事件）；**不动 `ws_pump_ended`**（warning、异常逃逸语义保持）——两 token 分工：pump_ended = 异常逃逸，session_teardown = 正常收尾归因。corr_id = session_id，与既有行形状一致。
- 单源纪律（`story_record_ctx_enter` 先例）：冻结 token `ws_session_teardown` 在 front_app.py 内恰 1 处；注释/文档不得复述该字面（稀释区分力）。
- 已知边界（诚实申报）：ws_gateway 自身被外部取消（如进程关停）时 CancelledError 从 wait 抛出、走 finally 但本行不落——本行只覆盖双泵等待正常返回的收尾沿，不扩；将来如需另行 intake。

## 4. 冻结验收设计（种子；定稿细化 = acceptance-author 唯一写点）

新文件 `server/acceptance/test_front_teardown_first_leg.acceptance.py`（id 前缀 FTL；fixture 自含，双桩照 RCL/SCRF 既有形态重建；**零改任何既有冻结件**）。

harness 要点：
- 新 double `_IdleDeviceSocket` — headers/accept/send_text/send_bytes 照 `_GatewayDeviceSocket` 形态，但 `receive()` 永久阻塞（`asyncio.Event().wait()`，设备空闲形态），且在被取消（CancelledError）时记录 `receive_cancelled=True`（front 弃收设备腿的机判 proxy）。
- 引擎腿关闭形态 = `_FakeUpstream(frames=[])`（迭代即尽 → pump_up 正常收场）；设备腿先断形态（A3）= receive 即抛 RuntimeError 的 double + `_SilentUpstream`（SCRF-B5 同形）。
- 会话键 = uuid 注入（EQ-7 同款，sid = "sess-" + 固定 hex）；acc 预先 start+feed（cancel 断言有意义 + 可验会话 pop）；cancel 走 spy 包装（EQ-6 同款——真实 StoryAccumulator 取消语义真跑，reason 断言不替代行为断言）。
- ws_gateway 前置收窄照 `_gateway_env` 同形（DEVICE_TOKEN / SCHEDULE_MD 指向不存在文件 / `_ensure_alert_loop` 静默 / uuid）；引擎腿 connect patch 照 `_fake_engine_connect` 同形（EQ-5：`from websockets.asyncio.client import connect` import 形态在世为前提，漂移 = infra 红报出重钉，builder/fixer 不改齿）。
- 心跳维持代码默认开（忠实生产），无需特殊处理（sleep-first + finally 首行回收，见 §2）。
- 日志捕获 = `logging.Handler` 挂 logger `kidpal-front`（进程内真实 logging 事件），非读文件 / 非 stdout grep。

四齿：
- **FTL-A1（行为，must-stay-green 回归齿）**：engine-leg-first → `asyncio.wait_for(ws_gateway(dev), timeout=6.0)` 限时内返回（TimeoutError → RED）；cancel spy 记 `(sid, "ws_disconnect")`；`sid not in acc.active_sessions()`；`_alert_legs` 不含本连接腿；`_session_legs(sid) == []`；idle socket `receive_cancelled is True`。**不断言 `closed_with`**——正常路径无显式 close，fake 不建模 ASGI 隐式关闭（恒 None）；设备腿真关闭 = handler 限时返回后 ASGI 层行为，归 live 面（EQ-5 / GAP-2 同款申报）。
- **FTL-A2（日志，engine 方向）**：A1 同驱动 + 捕获 → 恰一行含 `ws_session_teardown` + `corr_id=<sid>` + `first_leg=engine`。**现树红（红基线驱动齿）**。
- **FTL-A3（日志，device 方向）**：SCRF-B5 同形驱动 → 限时收尾 + 恰一行 `first_leg=device` + corr_id。腿摘除 / cancel 断言不在此重复钉（该方向已由 RCL-A3/SCRF-B5 冻结，防冻结面重复膨胀）。**现树红（日志半）**。
- **FTL-A4（结构，源文本单源探针）**：token `ws_session_teardown` 在 front_app.py 源文本恰 1 处。**现树红（count 0）**。

防假绿三条：① 行为断言为主、日志为观测锚（A1 承载行为重量，A2/A3 是 observability 齿，A4 是结构守卫，三层不互替）；② 全部经真实 ws_gateway + 真双泵驱动，fake 只替代两端 socket（EQ-1/EQ-5 口径）；③ 限时 = wait_for 预算上限（6s，RCL-A3/SCRF-B5 同款），无 sleep、无墙钟 fixture 依赖。

## 5. 红基线策略

- 单文件：`cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance/test_front_teardown_first_leg.acceptance.py`
- 现树预期：**3 failed（FTL-A2/A3/A4，日志 token 不在世）/ 1 passed（FTL-A1，F1 行为已在世 = must-stay-green 申报）/ exit 1**，零 collection error。A1 若现树红 = 事实与 triage 复核不符，planner 停并回报（不派 fixer「修」在世行为）。
- 全量：`cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance` 录 pass 基线；实现后要求新文件 4/4 绿 + 全量零新增红。
- 形态 = 行为驱动为主（真跑 ws_gateway 捕日志）；A4 源文本负锚仅作单源守卫，不互替。

## 6. changeManifest

实现 + 测试面（builder/fixer 文件级硬边界）：
1. `server/gateway/front/front_app.py`
2. `server/acceptance/test_front_teardown_first_leg.acceptance.py`（新建）

docs-sync 面（integrator 收口落；debt 写槽 scope-map 已授）：
3. `docs/debt/tech/TECH-261011-front-half-open-proxy.md`（闭账：`status: closed` + `closed` / `closedBy: 261206-front-teardown-first-leg` + 正文 append 闭账注记）
4. `docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md`（debt-render 归位终态，机械后果、人不搬文件）
5. `docs/debt/tech/INDEX.md`（debt-render 再生件，不手改）
6. `docs/debt/tech/_archive/2026/INDEX.md`（debt-render 再生件，不手改）
7. `delivery/workstreams/tech-debt-reduction/task_plan.md`（W1 项 5 销账行，含范围 A 口径收窄注记）
8. `delivery/workstreams/tech-debt-reduction/progress.md`（进度 append）
9. `delivery/workstreams/261115-session-channel-resident/progress.md`（进度 append）

注：`delivery/taskpackages/261206-front-teardown-first-leg/**` 为包证据面（不入 manifest 违例判定）；workstream hook 若再生 `delivery/workstreams/INDEX.md` / `index.jsonl` 属机械再生面，按既有闸口径处理。

闭账注记种子（integrator 正文 append-only）：「2026-12-xx 结项（consumed-by: 261206-front-teardown-first-leg）：悬挂语义本体已由 261021 F1 修复（FIRST_COMPLETED + 限时回收，RCL-A3 齿）；本包补齐反方向（engine-leg-first + 设备空闲）冻结齿 FTL-A1 与收尾归因日志 ws_session_teardown first_leg=engine|device|both（journal 零事件缺陷闭环）；human 2026-12-06 裁范围 A——显式 websocket.close/1011（选项 B）不做，正常路径设备腿关闭维持 handler 返回后 ASGI 隐式关闭，将来如需显式化另行 intake。」（2026-12-xx 由 integrator 落实际日期。）

W1 销账行口径：task_plan W1 项 5 原文「泵收场时主动收设备腿」的读法经 human 范围 A 裁决收窄 = F1 FIRST_COMPLETED 收尾 + ASGI 隐式关闭；显式 close 属选项 B、已排除——销账行须记此句，防后续 agent 按字面认为显式 close 仍欠。

## 7. intake 字段种子（planner 落盘 taskpackage.json 照抄，本节为权威）

```jsonc
{
  "changeId": "261206-front-teardown-first-leg",
  "rigor": "lite",
  "sourceType": "maintenance",
  "origin": {
    "type": "maintenance",
    "upstreamType": "maintenance",
    "upstreamRef": "docs/debt/tech/TECH-261011-front-half-open-proxy.md",
    "upstreamFrozen": "reviewed plan = delivery/taskpackages/261206-front-teardown-first-leg/plan.md（/triage-change 2026-12-06：architect 快审判 ②单包 Lite / riskTier medium，human 触点①同日确认；范围 A = human 裁决、选项 B 显式排除）。plan 即冻结输入，只读消费。",
    "workstream": "261115-session-channel-resident"
  },
  "subsystem": "server/gateway/front（ws_gateway 收尾归因日志单发射点，零控制流变更）+ server/acceptance（新冻结件 FTL 四齿）",
  "planRef": "delivery/taskpackages/261206-front-teardown-first-leg/plan.md",
  "story": "TECH-261011-front-half-open-proxy（SHOULD，debt 晋升）· front 代理收尾反向（engine-leg-first + 设备空闲）冻结验收补齐 + 收尾归因日志 ws_session_teardown；S-F2.2 断连取消兜底语义（RCL-A3/SCRF-B5 已冻）零偏移，属实现细化，需求/契约文本零改动。",
  "sourceRefs": [
    "docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md",
    "delivery/workstreams/tech-debt-reduction/task_plan.md",
    "delivery/taskpackages/261206-front-teardown-first-leg/plan.md"
  ],
  "acceptance": [
    "FTL-A1: engine-leg-first（引擎腿零帧即尽 + 设备腿空闲 receive 永久阻塞）→ ws_gateway 6s 限时内完整收尾：handler 返回、cancel spy 记 (sid, \"ws_disconnect\")、sid not in acc.active_sessions()、_alert_legs 不含本连接腿、_session_legs(sid) == []、idle socket receive_cancelled=True；不断言 closed_with（正常路径无显式 close，ASGI 隐式关闭归 live 面申报）。must-stay-green 回归齿（261021 F1 行为已在世，设计态绿；设计态红 = 事实与 triage 复核不符，planner 停并回报）",
    "FTL-A2: A1 同驱动 + logging.Handler 挂 logger kidpal-front → 恰一行含 token ws_session_teardown + corr_id=<sid> + first_leg=engine。设计态红：token 不在世",
    "FTL-A3: device-leg-first（设备腿 receive 即断 + 引擎腿永静默，SCRF-B5 同形）→ 限时收尾 + 恰一行 ws_session_teardown + corr_id=<sid> + first_leg=device；腿摘除/cancel 断言不重复钉（RCL-A3/SCRF-B5 已冻）。设计态红：日志半",
    "FTL-A4: 冻结 token ws_session_teardown 在 front_app.py 源文本恰 1 处（单发射点守卫，story_record_ctx_enter 先例同型；注释不得复述该字面）。设计态红：count 0"
  ],
  "acceptanceTestsFile": [
    "server/acceptance/test_front_teardown_first_leg.acceptance.py"
  ],
  "requiredLayers": ["acceptance-offline"],
  "redBaselineCommand": "cd server && python -m pytest -q --import-mode=importlib -m \"not live\" acceptance/test_front_teardown_first_leg.acceptance.py",
  "redBaselineResult": "（acceptance-author 冻结实跑后填；triage 审预期形态：3 failed（FTL-A2/A3/A4）/ 1 passed（FTL-A1）/ exit 1、零 collection error；全量 acceptance 基线 pass 数另录，本包除设计态红外零新增红）",
  "exitCriteria": [
    "FTL-X1: 新冻结件 FTL-A1..A4 四齿全绿；server 全量离线基线零新增红（pass 数不降；红基线按 plan §5 预期形态先录）",
    "FTL-X2: front_app.py 实际 diff = 单发射点日志行（+必要局部变量/注释），零控制流变更、ws_pump_ended 语义零偏移、不触 websocket.close/1011 面；实际非证据 diff ⊆ changeManifest",
    "FTL-X3: docs-sync 落盘：TECH-261011 结项（status: closed + closedBy: 261206-front-teardown-first-leg + 正文 append 闭账注记，记 human 2026-12-06 范围 A 裁决与选项 B 排除）+ 重跑 node .claude/scripts/debt-render.mjs 归位与 INDEX 再生核验 + tech-debt-reduction task_plan W1 项 5 销账行（含范围 A 口径收窄注记）+ 两处 progress 簿记；责任 = integrator；docs-delta 显式声明契约/需求/架构面零改动",
    "FTL-X4: Lite 不豁免任何闸——verifier 证据、closeout 两 blocking 制品（docs-delta.md、review-packet.md）、pod-retro、supervisor 合并门 + 前置升级闸照常",
    "FTL-X5: 部署后 live journal 顺带观察（非 blocking 门）：下次 ECS 部署后 front journal 可见 ws_session_teardown 事件——归主线程部署轮簿记，不挡本包合并"
  ],
  "iterationBudget": 2,
  "fixBudget": 2,
  "supervisorBlockBudget": 2,
  "deliveryImpact": "none",
  "planningImpact": "attach-existing",
  "planningRefs": [
    "delivery/workstreams/261115-session-channel-resident/",
    "delivery/workstreams/tech-debt-reduction/"
  ],
  "riskTier": "medium",
  "gateProfile": ["test-quality", "docs-sync"],
  "contractRefs": ["docs/contracts/interface-contract.md"],
  "docRefs": [
    "docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md",
    "delivery/taskpackages/261206-front-teardown-first-leg/plan.md"
  ],
  "docsSyncRequired": true,
  "docsOwner": "integrator",
  "docsNoChangeReason": "契约/需求/架构零改动（NO_CONTRACT_CHANGE；日志为进程 journal 非 wire 帧，契约 §四 listen/会话语义零偏移）；docs 侧仅 TECH-261011 debt 闭账注记 + debt-render 再生 + 两 workstream 簿记。",
  "securityReviewRequired": false,
  "securityAxes": [],
  "adrRequired": false,
  "planningWorkstreamRequired": false,
  "mutationRequired": false,
  "mutationSkipReason": "无 DB/落库/事件存储面；行为断言即 fixture 内真实进程内对象（StoryAccumulator cancel/pop、_alert_legs/_session_legs_map 摘除、receive_cancelled 标记）的 before/after 状态变异，日志断言经进程内 logging.Handler 捕获，无另行 mutation 取证面。口径同 261017-prompt-v11-schedule-recall。",
  "crossEnd": {
    "counterparts": [],
    "exempt": "纯 server 侧 front 代理收尾观测与回归齿补齐：零 wire 帧新增/变更、零 firmware 消费面；设备腿关闭维持既有 handler 返回后 ASGI 隐式关闭行为（显式 close = 选项 B，human 2026-12-06 裁排除）。"
  },
  "decisionCoverage": [
    {
      "decision": "D1",
      "summary": "engine-leg-first 反向冻结验收补齐（完整 ws_gateway 收尾 + 限时 + 两腿摘除 + cancel reason + 设备腿弃收）",
      "sourceRefs": ["docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md"],
      "landsIn": "acceptance:FTL-A1"
    },
    {
      "decision": "D2",
      "summary": "收尾归因日志 ws_session_teardown first_leg=engine|device|both 单发射点（journal 零事件缺陷闭环；A3/A4 随行承载 device 方向与单源守卫）",
      "sourceRefs": ["docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md"],
      "landsIn": "acceptance:FTL-A2"
    },
    {
      "decision": "D3",
      "summary": "TECH-261011 闭账注记（integrator 落，含 human 范围 A 裁决记录）+ W1 项 5 销账",
      "sourceRefs": ["docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md"],
      "landsIn": "exitCriteria:FTL-X3"
    },
    {
      "decision": "D4",
      "summary": "选项 B（显式 websocket.close / 1011 新用点）本包显式不做",
      "sourceRefs": ["delivery/taskpackages/261206-front-teardown-first-leg/plan.md"],
      "landsIn": "dropped",
      "reason": "risk-accepted: human 2026-12-06 裁范围 A，正常路径设备腿关闭维持 handler 返回后 ASGI 隐式关闭；将来如需显式化另行 intake。"
    }
  ],
  "changeManifest": [
    "server/gateway/front/front_app.py",
    "server/acceptance/test_front_teardown_first_leg.acceptance.py",
    "docs/debt/tech/TECH-261011-front-half-open-proxy.md",
    "docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md",
    "docs/debt/tech/INDEX.md",
    "docs/debt/tech/_archive/2026/INDEX.md",
    "delivery/workstreams/tech-debt-reduction/task_plan.md",
    "delivery/workstreams/tech-debt-reduction/progress.md",
    "delivery/workstreams/261115-session-channel-resident/progress.md"
  ],
  "impactedTestsSeed": [
    {
      "path": "server/acceptance/test_front_teardown_first_leg.acceptance.py",
      "kind": "new",
      "note": "新冻结件：FTL-A2/A3/A4 设计态红→绿；FTL-A1 must-stay-green（前后皆绿）"
    },
    {
      "path": "server/acceptance/test_record_cancel_lifecycle.acceptance.py",
      "kind": "must-stay-green",
      "note": "RCL-A3 同路径收尾齿；WS_DISCONNECT_REASON / _alert_legs 断言字面共享，本包零改既有冻结件"
    },
    {
      "path": "server/acceptance/test_session_channel_resident.acceptance.py",
      "kind": "must-stay-green",
      "note": "SCRF-B5 同方向 + 心跳承重约束（绝不进 FIRST_COMPLETED 集合）；零改"
    },
    {
      "path": "server/acceptance/",
      "kind": "must-stay-green",
      "note": "全量离线基线零新增红（pass 数不降）"
    }
  ],
  "notes": "非新机制批（既有 front 收尾链补齐；无新子系统/外部依赖/数据迁移）。快路径适用（lite 判注：server pytest 离线闭环，零 firmware 面）。human 触点① 2026-12-06 已确认 ②单包 Lite / medium。debt 闭账时序（ARQ-261025）：sourceRefs/docRefs 直接写归档终态路径、upstreamRef 维持 intake 时点顶层路径（261017 先例终形）；如 planner 起包改用顶层形态，须同批回填终态，不得留到 final 轮 docs-sync 红。planner intake 时顺核 261115-session-channel-resident 的 decision-coverage.json launchPreconditions 有无 scope=workstream 未 verified 条目涉本包（--check-launch 同口径，文面自查非新门）。scope-map 已核：builder/fixer allow server/**、integrator allow docs/debt/** 与 delivery/**，changeManifest 目标路径全覆盖、无需扩单；扩单需求经 planner 回评 architect。部署不挡合并：server 变更随常规发布列车到 live，FTL-X5 顺带观察。UIUX L0（纯后端，无 uiux 键）。"
}
```

## 8. 相邻冻结锚扫查预注（planner 在 manifest 定稿后照程序实扫；本节为 triage 已知命中，扫查结果含零命中项须显式记）

- `WS_DISCONNECT_REASON = "ws_disconnect"`（RCL/SCRF 两冻结件钉死）→ 处置 = 沿用，本包零改动该 reason。
- `_alert_legs` / `_session_legs` 断言形态（RCL-A3/A4、SCRF-B5）→ 沿用同型，不另造断言字面。
- `story_record_ctx_enter` 源文本恰 1 处计数先例（`_inject_record_context_enter` docstring）→ FTL-A4 同型复用。
- 心跳承重约束注释锚（「绝不进 FIRST_COMPLETED 集合」，front_app.py:3472-3477 + RCL-A3 6s 限时齿）→ 本包日志行落在 wait 之后、不触该约束。
- 新 token `ws_session_teardown` 预期零冲突；`ws_pump_ended` 语义零偏移（不改不删不挪）。
- 既有冻结件一个都不改；发现锚漂移（EQ-5 等）= infra 红报出重钉，builder/fixer 不改齿。

## 9. exitCriteria 与责任分工

- FTL-X1..X5 见 §7 JSON `exitCriteria`（同文，不重列）。
- 责任分工：实现 + 新冻结件 = builder/fixer（Pod 内）；debt 闭账 + debt-render + workstream 簿记 = integrator（scope-map 写槽已授）；live journal 顺带观察 = 主线程部署轮（非 blocking）；合并 = supervisor 门 + 前置升级闸（medium 不自动升级人类，照常）。

## 10. 非目标（越界即走扩单通道或回 /triage-change 重判）

显式 `websocket.close()`、close code 1011 新用点（既有建连失败分支不动）、设备端任何行为、wire 帧形变、`docs/contracts/**`、需求/架构文本、261115 PROPOSAL、既有冻结验收件改动、`ws_pump_ended` 语义变更、`ping_interval`/`ping_timeout` 覆盖（front_app.py:3420 事项不在本包，如需另行登记）、选项 B 全部（human 已裁排除）。

## 11. 测试纪律（硬约束）

- 不得只断言日志：A1 承载行为重量、A2/A3 是 observability 齿、A4 是结构守卫——三层不互替。
- 不得依赖墙钟：无 sleep；限时只用 wait_for 预算上限（6s，既有冻结件同款）。
- 不改既有冻结件；红基线先录后实现，A1 现树红 = planner 停并回报（事实不符通道，不派 fixer）。