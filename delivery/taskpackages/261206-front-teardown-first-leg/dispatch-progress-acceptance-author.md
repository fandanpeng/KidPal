# dispatch-progress · acceptance-author · 261206-front-teardown-first-leg

> 执行体：acceptance-author（Pod m2 worktree，分支 dev/pod-m2，包 base ref `2965c94c`）
> 日期：2026-12-08
> 任务：为「front 代理收尾反向（engine-leg-first）冻结验收补齐 + 收尾归因日志」包冻结可执行验收
> （新件一枚 FTL-A1..A4），跑红基线。

## 1. 做了什么

1. 消费封闭输入：input-brief.md（①契约/spec 锚点节、②跨端豁免、③无先例、④超读表）、
   plan.md（§2 代码事实锚 / §4 冻结验收设计种子 / §5 红基线策略 / §7 acceptance 权威）、
   taskpackage.json（acceptance / decisionCoverage / changeManifest / knownRedFloor）。
2. 反查 decisionCoverage 四条落点：D1→acceptance:FTL-A1（行为级真跑）、D2→acceptance:FTL-A2
   （日志）+A3（device 方向）+A4（单发射点守卫）、D3→exitCriteria:FTL-X3（integrator 落，不在
   本件验收面）、D4→dropped（risk-accepted：human 2026-12-06 范围 A，选项 B 显式排除）。四条
   承载齐备，无悬挂决策。
3. 真读代码实况定锚（plan §2/§3 行号逐条核对）：`server/gateway/front/front_app.py`
   - `ws_gateway` :3388-3533：auth→accept→session_id=uuid→try(ws_connect)→双泵 create_task
     →`asyncio.wait({pump_up,pump_dn}, FIRST_COMPLETED)`→cancel 对侧+限时 gather→`_done`
     异常检查循环（`ws_pump_ended` warning 仅异常逃逸命中）→finally 五步（心跳回收 /
     `_unregister_alert_legs` / `_unregister_session_legs` / `acc.cancel(reason="ws_disconnect")`
     / `_record_ctx_clear`）。**日志单发射点落位 = `_done` 检查循环之后、finally 之前**
     （现 :3508 后）——本件 A2/A3 断言的归因行即此位；builder 未落则设计态红。
   - 两泵各自吞异常：`pump_upstream_to_client` :2477 `except Exception: pass`；
     `pump_client_to_upstream` :2766 `except (WebSocketDisconnect, RuntimeError): pass`
     → engine 腿零帧即尽（`async for` 正常退出→return）；device 腿 receive 抛 RuntimeError
     （被捕获→return）。故两方向都能让对应泵进入 `_done`、对侧泵被 cancel，first_leg 可判。
   - 腿集：`_register_alert_legs`/`_unregister_alert_legs`（:3242/:3249）、
     `_register_session_legs`/`_unregister_session_legs`/`_session_legs`（:3265/:3275/:3286），
     `_session_legs_map` 按 device_ws 身份摘除——A1 腿摘除断言依据。
   - `DEVICE_TOKEN` :65 / `ENGINE_WS` :66 / `uuid` :38 / `_get_story_acc` :693 /
     `_ensure_alert_loop` :3373——_gateway_env 收窄对象在世。
4. 落冻结件一枚（见 §2），四齿 FTL-A1..A4。
5. 实跑红基线（见 §4）：**3 failed / 1 passed / exit 1 / 零 collection error**，与 plan §5 预期
   形态逐字一致。A1 must-stay-green 现树绿（确认 triage 复核：261021 F1 行为已在世）。
6. 偏离与边界（见 §6）、未覆盖面与风险（见 §7）、超读申报（见 §8）。

## 2. 冻结清单（新件）

### `server/acceptance/test_front_teardown_first_leg.acceptance.py`（FTL 前缀）

- **FTL-A1**（行为；must-stay-green 回归齿）→
  `test_ftl_a1_engine_leg_first_teardown_completes_and_releases`
  engine-leg-first（引擎腿零帧即尽 `_FakeUpstream(frames=[])` + 设备腿空闲 `_IdleDeviceSocket`
  receive 永久阻塞）→ `asyncio.wait_for(ws_gateway(dev), timeout=6.0)` 限时内返回；
  cancel spy 记 `(sid, "ws_disconnect")`；`sid not in acc.active_sessions()`；
  `_alert_legs` 不含本连接腿；`_session_legs(sid) == []`；idle socket `receive_cancelled is True`。
  **不断言 `closed_with`**（正常路径无显式 close，ASGI 隐式关闭归 live 面 GAP-1）。
- **FTL-A2**（日志，engine 方向；设计态红）→
  `test_ftl_a2_engine_leg_first_emits_teardown_log`
  A1 同驱动 + `logging.Handler` 挂 logger `kidpal-front` → 恰一行含 token `ws_session_teardown`
  + `corr_id=<sid>` + `first_leg=engine`。
- **FTL-A3**（日志，device 方向；设计态红）→
  `test_ftl_a3_device_leg_first_emits_teardown_log`
  device-leg-first（设备腿 receive 即断 `_GatewayDeviceSocket` + 引擎腿永静默 `_SilentUpstream`，
  SCRF-B5 同形）→ 限时收尾 + 恰一行 `first_leg=device` + corr_id。腿摘除/cancel 断言不重复钉
  （RCL-A3/SCRF-B5 已冻）。
- **FTL-A4**（结构单源守卫；设计态红）→
  `test_ftl_a4_teardown_token_single_emit_point`
  token `ws_session_teardown` 在 front_app.py 源文本恰 1 处（story_record_ctx_enter 先例同型）。

fixture 自含；双桩（`_IdleDeviceSocket` / `_GatewayDeviceSocket` / `_FakeUpstream` /
`_SilentUpstream` / `_fake_engine_connect` / `_gateway_env` / `_spy_cancel`）照 RCL-A3 / SCRF-B5
既有形态重建；**零改任何既有冻结件**。无 sleep、无墙钟 fixture；限时只用 wait_for 6s 预算。
冻结件头注含：契约条目↔断言强度申报表（行为级/日志行为级/源锚代理）、GAP-1..GAP-4 弱于契约缺口、
EQ-1/EQ-5/EQ-6/EQ-7/EQ-8 行为等价假设、fixture 自含性、coverage map、run protocol、REVISION LOG。

## 3. per-acceptance 覆盖映射（FTL-Ax → test function）

| acceptance | test function | 现树判定 | 红因 |
|---|---|---|---|
| FTL-A1 | `test_ftl_a1_engine_leg_first_teardown_completes_and_releases` | **PASS（绿）** | —（261021 F1 行为已在世，must-stay-green） |
| FTL-A2 | `test_ftl_a2_engine_leg_first_emits_teardown_log` | FAIL（红） | 日志 token `ws_session_teardown` 不在世（0 行） |
| FTL-A3 | `test_ftl_a3_device_leg_first_emits_teardown_log` | FAIL（红） | 日志 token 不在世（0 行） |
| FTL-A4 | `test_ftl_a4_teardown_token_single_emit_point` | FAIL（红） | front_app.py `count("ws_session_teardown")` = 0（冻结恰 1） |

## 4. 红基线（如实，逐字）

### 单文件（taskpackage.redBaselineCommand 逐字）

命令：`python -m pytest -q --import-mode=importlib -m "not live" C:/AI/KidPal-pod-m2/server/acceptance/test_front_teardown_first_leg.acceptance.py`

逐字摘要：
```
FAILED server\acceptance\test_front_teardown_first_leg.acceptance.py::FtlEngineLegFirstLogAcceptance::test_ftl_a2_engine_leg_first_emits_teardown_log
FAILED server\acceptance\test_front_teardown_first_leg.acceptance.py::FtlDeviceLegFirstLogAcceptance::test_ftl_a3_device_leg_first_emits_teardown_log
FAILED server\acceptance\test_front_teardown_first_leg.acceptance.py::FtlTeardownTokenSourceGuardAcceptance::test_ftl_a4_teardown_token_single_emit_point
3 failed, 1 passed in 0.14s
```
PYTEST_EXIT=1；collection 无 error（4 tests collected）。A1（FTL-A1）= 唯一 passed；
A2/A3/A4 = 3 failed，红因全部为「日志 token 不在世 / 源文本 count 0」= 实现缺席。

### 全量（同命令指 server/acceptance，录 pass 基线）

```
3 failed, 535 passed, 9 deselected, 1 warning, 45 subtests passed in 64.72s (0:01:04)
```
- 3 红 = 本包 A2/A3/A4 设计态红（无其它存量红）。
- 535 passed = launch-card 基线 534 passed + 本包 A1 绿，零新增红。
- 既有冻结件（RCL / SCRF / M4K1 / M4K3 等）零回退。

## 5. 红基线驱动机制（为何红、转绿路径存在）

- **A1 绿（行为）**：真跑 `ws_gateway` + 真双泵。engine 腿 `_FakeUpstream(frames=[])` 迭代即尽
  → `pump_up` `async for` 正常退出 → `_done={pump_up}` → `pump_dn` 被 cancel（idle receive
  抛 CancelledError→`_IdleDeviceSocket` 记 `receive_cancelled=True`）→ finally 链落
  cancel(ws_disconnect)/腿双摘除/会话 pop。这是 261021 F1「FIRST_COMPLETED 收尾」行为的真实回归，
  与 triage 复核一致，非设计态红。
- **A2/A3 红（日志）**：同一真驱动 + `_log_capture` 挂 logger `kidpal-front`；现树无
  `ws_session_teardown` emit 点 → 捕获零匹配行 → `assertEqual(len(lines), 1)` 红。转绿路径 =
  builder 在 `_done` 检查循环后、finally 前加**恰一处**
  `log.info("ws_session_teardown corr_id=%s first_leg=%s", session_id, first_leg)`
  （first_leg 按 pump_up/pump_dn 是否在 `_done` 判 engine/device/both）。两方向均经该单点，
  A2（engine）/A3（device）各得恰一行。
- **A4 红（结构）**：`src.count("ws_session_teardown")` 现树 = 0（既有 `story_session_teardown`
  warning 是**另一 token**，子串不匹配——`"ws_session_teardown"` 不是 `"story_session_teardown"`
  的子串）。转绿 = 同一单点日志行落地后 count = 1；注释/文档不得复述该字面（>1 即红，区分力守卫）。
- **三层不互替**：A1 承载行为重量（收尾/取消/腿摘除/弃收）；A2/A3 是 observability（进程内
  logging 逐字捕获，非读文件/非 stdout grep）；A4 是结构单源守卫（源文本计数，辅助信号）。
  任一单独绿不足判做完。
- **无假绿路径**：fake 只替代两端 socket（EQ-1/EQ-5），ws_gateway 真跑真双泵；A1 前置含
  `dev.accepted` infra 断言（排除鉴权门假绿）；A2/A3 含 `not timed_out` infra 断言（收尾未完成
  时日志断言不可判，先归因驱动面）。

## 6. 偏离与理由

- **D1（scope 限制，交回 planner）**：派发单要求回填 `taskpackage.json`（acceptanceTestsFile /
  redBaselineCommand / redBaselineResult）并刷新 `delivery/taskpackages/current/taskpackage.json`。
  但 `enforce-scope.mjs` 强制拒绝——acceptance-author 写面仅
  `server/**/acceptance/**` / `firmware/**/*.acceptance.c(pp)` / `firmware/**/acceptance/**` /
  `tools/**` / `delivery/taskpackages/*/dispatch-progress-*.md`，不含 taskpackage.json / current/。
  **未绕闸**（不 Write、不 Bash 重定向改写）。→ 交回 planner 应用 §9 的精确回填块（taskpackage.json
  两字段已在位正确、仅 redBaselineResult 需替换；current/ 由 planner 字节级复制）。
- **D2**：A1 不含 `closed_with` 断言（plan §4 明确：正常路径无显式 close，fake 不建模 ASGI 隐式
  关闭，恒 None）。设备腿真关闭 = live 面 GAP-1；不造显式 close 假齿（选项 B human 已裁排除）。
- **D3**：A3 不重复钉腿摘除/cancel（RCL-A3/SCRF-B5 已冻同方向），防冻结面重复膨胀（plan §4）。

## 7. 未覆盖面 / 风险

- **GAP-1**：设备腿真关闭（ASGI 隐式关闭行为）= live 面，非本件——与 plan 范围 A 一致。
- **GAP-2**：收尾日志落盘面（ECS journal 保留 / kplog 轮转）不钉，只钉进程 logger 一行。
- **GAP-3**：ws_gateway 自身被外部取消（进程关停）时归因行不落（plan §3 已知边界，不扩）。
- **GAP-4**：live journal 可见 `ws_session_teardown`（FTL-X5）= 部署后主线程顺带观察，非 blocking。
- **first_leg=both（双泵同拍齐）**：本件未钉（plan §4 四齿未要求；deterministic 双桩难构造真同拍）。
  若 review 判定需覆盖 both 分支，回派补齿——现逻辑第一版 first_leg∈{engine,device,both}，engine/
  device 两向已由 A2/A3 承载，both 为边缘归因取值。

## 8. input-brief §④ 清单外阅读 + 原因（原样回传，供 planner 记 over-scan）

| 清单外文件 | 原因（一句话） |
|---|---|
| `server/acceptance/test_record_cancel_lifecycle.acceptance.py` | plan §4 指名「双桩照 RCL 既有形态」，重建 `_GatewayDeviceSocket`/`_SilentUpstream`/`_fake_engine_connect`/`_spy_cancel`/EQ-5/6/7 口径依据。 |
| `server/acceptance/test_session_channel_resident.acceptance.py` | plan §4 指名「照 SCRF 既有形态」，重建 `_gateway_env`/`_log_capture`/`_fake_engine_connect` 与 SCRF-B5 同形驱动依据。 |
| `server/gateway/front/front_app.py`（ws_gateway :3388-3533、pump 两函数、腿集映射、DEVICE_TOKEN/_get_story_acc） | 断言目标符号实况，钉 FIRST_COMPLETED 收尾链 / first_leg 语义 / 腿摘除 / 日志单发射点落位（plan §2/§3 行锚逐条核对）。 |
| `server/gateway/story.py`（StoryAccumulator start/feed/cancel/active_sessions/routing/has_accum 签名） | acc 预置与 cancel/pop 断言前提（确认方法在世与签名）。 |
| `server/acceptance/conftest.py` | 确认 `-m "not live"` / live marker 收集语义，红基线命令正确性前提。 |
| `delivery/taskpackages/261206-front-teardown-first-leg/launch-card.md` | 基线锚（534 passed）与验证形态申报核对。 |
| `delivery/taskpackages/261104-k5-story-cover-nav/dispatch-progress-acceptance-author.md` | dispatch-progress 交接形态先例（scope 不让写 taskpackage.json 时的正式回传通道）。 |

## 9. 交回 planner 的精确回填块（taskpackage.json + current/）

`acceptanceTestsFile` 与 `redBaselineCommand` 在 taskpackage.json 中**已在位正确**，无需改。
仅 `redBaselineResult` 需由占位替换为下值（单行字符串）：

```
acceptance-author 2026-12-08 冻结轮实跑（仓根 C:/AI/KidPal-pod-m2）。单文件命令逐字结果：3 failed / 1 passed / exit 1 / 零 collection error —— FTL-A2、FTL-A3、FTL-A4 红（冻结 token ws_session_teardown 不在世，front_app.py count 0）；FTL-A1 绿（must-stay-green 确认：261021 F1 FIRST_COMPLETED 收尾行为已在世，与 triage 复核一致，非设计态红）。全量 acceptance 离线基线（同命令指 server/acceptance）：3 failed（仅本包 A2/A3/A4 设计态红）/ 535 passed / 9 deselected / 45 subtests passed / exit 1 —— 上游基线 534 passed + 本包 A1 绿 = 535 passed，除本包三条设计态红外零新增红，既有冻结件（RCL/SCRF 等）零回退。
```

回填后请将 `delivery/taskpackages/261206-front-teardown-first-leg/taskpackage.json` 字节级
复制覆盖 `delivery/taskpackages/current/taskpackage.json`（禁 Write 重打全文）。当前两件起点
字节级一致（已核 diff 为空）。