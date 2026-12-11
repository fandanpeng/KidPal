---
changeId: 261212-ops-alert-coverage
rigor: lite
riskTier: low
sourceType: human-ad-hoc
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-ops-alert-coverage — 告警闸消费面扩展（engine-patch 漂移 + 备份探针红接入 QQ）

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = low；sourceType = human-ad-hoc；非新机制批；
  NO_CONTRACT_CHANGE；lite 判注 = host 侧闭环（临时 alerts 目录 + 真跑 `ops_alert_gate.py`
  子进程 + `compute` 纯函数单测，零网络、零 OpenClaw、零 QQ）。
- 不判 nano / ①：新增两类告警来源的判定与去重语义是新的行为决策，需行为级验收测试 case。
- 不升 Full / medium：告警闸不参与部署拦截、不碰数据、无安全轴变更；最坏后果是多推一条 QQ，
  可重新部署回滚。
- sourceType = human-ad-hoc：human 一次性指派的小任务，不在既有 delivery / planning 内；
  不是 proposal（无决策集），不强制 decisionCoverage。
- planner 只读消费本 plan，改需留痕。

## 1. 背景

`ops_alert_gate.py` 目前只读 `deploy-drift.json` 与 `tts-probe.json`（edge 主槽）。261211 落地的
两类机械核验各自写独立状态件，但都不被告警闸消费：

- `engine-patch.json`（`engine_patch_check.py` 写；`status = ok / drift / pending`，带
  `drift_count` 与 `findings[]`）。`verify-deploy.sh` 的 engine-patch 段判红只置 `VERIFY_RC=1`，
  不写 `deploy-drift.json`。
- `tts-probe-alibl.json`（`tts_probe.py` 写；`state = green / red / unknown`，
  `severity = none / warning`）。

结果：引擎补丁真实漂移与备份 TTS 判红都只能靠人看状态件或 `systemctl --failed` 发现。
human 2026-12-12 裁定：两类都推 QQ。

## 2. 设计

### 2.1 新增两个只读输入（env 口与既有同法）

- `KIDPAL_ENGINE_PATCH_JSON` | `KIDPAL_ENGINE_PATCH_FILE`，缺省 `<alerts>/engine-patch.json`
- `KIDPAL_TTS_ALIBL_JSON` | `KIDPAL_TTS_ALIBL_FILE`，缺省 `<alerts>/tts-probe-alibl.json`

### 2.2 判定与指纹

- `engine-patch.json`：仅 `status == "drift"` 产生告警。逐 finding 一枚指纹（前缀 `engine:`，
  内容哈希与漂移告警同法），message = 「引擎补丁挂载漂移（drift_count=N）：<kind> <id> —— <detail>」，
  N 取当前状态件的 `drift_count`。`status == "drift"` 但 findings 为空（形态异常）时以整件指纹
  兜底报一次，与漂移告警既有分支同法。`status` 为 `ok` 或 `pending` 不产生告警。
- `tts-probe-alibl.json`：仅 `state == "red"` 产生告警。指纹 = `state + reason +
  consecutive_unknown` 的内容哈希（前缀 `tts-alibl:`），message = 「TTS 备份探针判红
  （警告 warning，target=alibl）：<reason>」。`unknown` 与 `green` 不产生告警（连续 unknown
  升级后 `state` 即为 red，自然被覆盖）。
- 四个来源的告警合并后走既有去重：指纹不在 `state.notified` 即 `fire:true` 并写入；全部已通知
  则 `fire:false`；无活动告警时 `notified` 清空（恢复后再次出现会重新推送）。

### 2.3 不变项

- `deploy-drift.json` 与 `tts-probe.json`（edge）的判定、指纹前缀、message 文案零改动。
- stdout 恒为严格单行 JSON `{fire, message?, state?}`；退出码 0 / 2 语义不变。
- 确认状态件路径与结构（`state.notified`）不变，旧状态件无需迁移。
- `ops-alert.trigger.js` 与 `manifest.yaml` 的 `kidpal-ops-alert` 作业条目预计零改动。

## 3. 验收

### 3.1 单元测试（新件 `server/tests/test_ops_alert_gate_units.py`）

直接调 `compute` 纯函数：engine drift 产生告警、pending / ok 不产生；alibl red 产生、unknown
不产生；四来源混合时去重与 `notified` 清空。

### 3.2 冻结验收：OAC-A1..A5（见 §4）

### 3.3 live 段（loop 外，主线程，证据落 live-evidence.md）

- OAC-L1：部署后用隔离的临时 alerts 目录与**隔离的确认状态件**构造红状态，手工跑闸确认
  `fire:true` 与文案，再回灌确认 `fire:false`（不发 QQ）。
- OAC-L2：真实 alerts 目录手工跑闸 `fire:false`；下一次整点 trigger 自然运行无异常。
- OAC-L3（human 2026-12-12 已批准）：构造带「测试」标识的告警状态件，经真实 `kidpal-ops-alert`
  trigger → main agent → QQ 发一条消息给家长；演练后立即恢复状态文件并清理该指纹。只做一次，
  文案自带测试标识。

## 4. 冻结验收（新件 `server/acceptance/test_ops_alert_coverage.acceptance.py`，OAC-A1..A5）

行为级用例一律在临时目录内构造状态件并真跑 `ops_alert_gate.py` 子进程，状态件路径与确认状态件
都通过 env 指向临时目录。

| 编号 | 可机判断言 | 冻结时点 |
|---|---|---|
| OAC-A1 | engine-patch 接入：`engine-patch.json` 为 `status=drift`、`drift_count=2`、两条 findings，其余三源干净 → 退出 0，`fire:true`；`message` 含 `drift_count=2` 与两条 finding 的 id；`state.notified` 含两枚 engine 前缀指纹 | 设计态红 |
| OAC-A2 | alibl 接入：`tts-probe-alibl.json` 为 `state=red`、`severity=warning`，其余三源干净 → `fire:true`；`message` 含 `alibl`、`warning` 与 reason 原文 | 设计态红 |
| OAC-A3 | 去重与恢复对新来源成立：run1（engine drift + alibl red）`fire:true`；run2 同输入并回灌 run1 的 state → `fire:false`；run3 仅 alibl 的 reason 改变（新指纹）→ `fire:true` 且 message 只含这一条；run4 两个新来源转绿 → `fire:false` 且 `state.notified` 为空 | 设计态红 |
| OAC-A4 | 既有行为不回归：deploy-drift 与 edge 的告警、去重、文案与改动前一致（DOB-A9 作为 must-stay-green 回归护栏，不改其断言） | 现态绿 |
| OAC-A5 | fail-safe：两个新状态件缺失 → 退出 0、不崩溃、不误报（其余三源干净时 `fire:false`）；新状态件内容为非 JSON 垃圾 → 按缺失处理，退出 0；`engine-patch.json` 为 `status=pending` 或 `ok` → 不产生告警；`deploy-drift.json` 缺失而 engine-patch 为 drift → 仍为该来源 `fire:true`（各来源相互独立） | 设计态红 |

强度说明：OAC-A4 不在新件里重写漂移与 edge 的断言，直接引用 DOB-A9 作为回归护栏，避免两份
冻结件对同一语义各写一套。

## 5. exit criteria 与 changeManifest

### exit criteria

- OAC-X1：OAC-A1..A5 全绿；DOB-A9、DOB-A10 保持绿；server 全量离线基线零新增红（动工前实测）。
- OAC-X2：实际非证据 diff ⊆ changeManifest；`ops-alert.trigger.js` 与 `manifest.yaml` 零改动
  （若 builder 发现薄壳必须改，走扩单通道回评，不就地扩）；零 `docs/contracts/**`、
  `docs/architecture.md`、`.claude/**` 改动。
- OAC-X3：闸仍不发送任何消息、不调用 OpenClaw、不写除确认状态件以外的任何文件；stdout 单行
  JSON 契约不变。
- OAC-X4：docs-sync——README 告警语义节写明四个来源与去重口径；workstream 簿记由 integrator 落。
- OAC-X5：live 段 OAC-L1/L2/L3 证据落 live-evidence.md（非 blocking 合并）。

### changeManifest

- `server/deploy/openclaw-patch/ops_alert_gate.py`（修改）
- `server/deploy/README.md`（告警语义节）
- `server/tests/test_ops_alert_gate_units.py`（新增）
- `server/acceptance/test_ops_alert_coverage.acceptance.py`（新增）
- `delivery/workstreams/tech-debt-reduction/progress.md`、`task_plan.md`（簿记，integrator）

不在清单内且预期零 diff：`ops-alert.trigger.js`（薄壳只透传 fire / message / state，无字段白名单
或长度截断才成立，builder 开工时实读确认一次）、`manifest.yaml`（`ops_alert_gate.py` 已按 md5
登记，cron 作业条目不动）。

回归种子：

- `server/acceptance/test_deploy_observability_batch.acceptance.py`（DOB-A9 / A10）
- `server/acceptance/test_261031_openclaw_cron_trigger_gating.acceptance.py`
- `server/tests/test_cron_triggers_units.py`
- `server/tests/test_schedule_health_gate_units.py`
- `server/acceptance` 全量离线基线零新增红（动工前实测 @ 288f1111 = 569 passed）

## 6. live 验收策略（不刷屏）

关键事实：**告警闸本身不发消息**。它只读状态件、写确认状态件、向 stdout 打一行 JSON；QQ 是
OpenClaw 的 `kidpal-ops-alert` trigger 在 `fire:true` 时拉起 main agent 回合才发出的。所以手工
从 shell 跑闸天然不会发 QQ，不需要给闸加 `--dry-run`，也不设计任何自动发测试消息的机制。

1. **默认做（零 QQ）**：在 ECS 上建一个临时目录，写入构造的 `engine-patch.json`（drift）与
   `tts-probe-alibl.json`（red），用 `KIDPAL_ALERTS_DIR` 指向该临时目录、
   `KIDPAL_OPS_ALERT_STATE` 指向该目录内的状态件，手工跑闸两次：第一次 `fire:true` 且文案正确，
   回灌 state 后第二次 `fire:false`。随后对真实 alerts 目录手工跑一次确认 `fire:false`，再观察
   一次整点 trigger 自然运行无异常。**必须同时隔离确认状态件**：若演练写进真实
   `ops-alert-state.json`，演练指纹会进入真实 notified 集合，之后真实同类告警会被误抑制。
2. **human 已批准做一次（2026-12-12）**：构造带「测试」标识的 finding detail（如
   「【测试】告警闸端到端投递演练，请忽略」），经真实 `kidpal-ops-alert` trigger → main agent →
   QQ 发一条消息给家长；演练后立即恢复真实状态文件并清理该指纹。只做一次；建议用
   `openclaw cron run <automation-id>` 手动触发，不等整点。

## 7. 残余风险

1. 状态件新鲜度不在本包范围：`engine-patch.json` 每日 04:17 与部署时刷新，
   `tts-probe-alibl.json` 每 6 小时刷新；问题恢复后到下一次刷新前，状态件仍红，但指纹已记入
   notified 不会重复推送。若要按 `checked_at` 年龄做陈旧判定，另起小包。
2. 「确认」语义沿用既有机制（已推送即记入 notified，无需人工回执；恢复后清除，再次出现重新
   推送）；human 所说的 ack 若另有所指，需要另行裁定。
3. 文案长度：engine-patch 判红时逐 finding 拼接 message，finding 多时文案较长但有界；不设截断。
4. live QQ 端到端演练会向家长发一条真实消息（human 已批准，带测试标识）。