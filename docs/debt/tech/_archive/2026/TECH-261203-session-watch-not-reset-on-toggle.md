---
id: TECH-261203-session-watch-not-reset-on-toggle
title: 久置后 K/唤醒起会话瞬间超时——voice watch 的 quiet_s 未在会话入口复位，idle→listening 后约 1s 即 session_idle_timeout、零 ASR、说不了话（隔夜后早上"打不开嘴"，须复位设备才恢复）
domain: tech
status: closed
severity: SHOULD
owner: dev-loop（固件面）
trigger: 独立小修（/triage-change 路由，architect 判档——若纯一行复位且 host 可锚，可能 nano/①直接修）；或下个动 session_voice_watch / 会话入口状态分发的包顺带承接
opened: 2026-12-03
closed: 2026-12-05
closedBy: 主线程（2026-12-05 闭账——修复包 261205-session-watch-entry-race 经 PR #65 合入 main `8eba32b0`；真机六项 SCR-A16-DEV 全 PASS，device-round 第①项「静置 60s → session_idle_timeout src=idle」通过；证据见收口节）
paths: ["firmware/main/application.cc", "firmware/main/session_voice_watch.c", "firmware/main/session_voice_watch.h", "firmware/main/mcp_server.cc"]
source: 2026-12-03 08:18 真机（261128-pfd-device-confirm 收口轮）CST 时间线：`08:18:35 key_route_dispatch action=session_toggle`（K 起会话）→ `StateMachine: idle -> listening` → `08:18:36 listening_diag src=edge state=5 quiet=34905 asr=999 ticks=2009` → `08:18:36 session_idle_timeout corr_id=… seconds=2009 quiet=34905 asr=999 src=idle` → `listening -> idle`；同轮引擎 `docker logs` 零 ASR。hard reset 后（fresh boot、计数器归零）立即恢复正常。
handoff: 未 triage、未建包；本条只登记方向与方案，未进入任何面 loop。
---

**现象**：设备静置约 10h（隔夜）后，用 **K 键（key_route_dispatch action=session_toggle）** 起会话，设备 `idle -> listening` 并在约 1 秒内立即 `session_idle_timeout` 秒退回 idle，全程 **零 ASR**（引擎收不到任何语音），表现为"按了/说了没反应、打不开嘴"。对设备 hard reset（计数器归零）后立即恢复正常。同轮另一现象：同一设备在同一持久会话里之前能正常对话（wake-word 起的会话），故是"久置 + K 起会话"这一入口路径的条件触发。

**根因（待实读确认，高置信假设）**：`session_voice_watch` 的静默累加器 `quiet_s`（判据本体在 `session_voice_watch.c`：`quiet_s` 累加至 `idle_timeout_s` 即 `KVW_ACT_IDLE_FIRE`）在 **K session_toggle 起会话的 listening 入口**没有被复位，继承了隔夜累积的大值（实测 `quiet_s=34905`），于是进入 listening 的第一个 tick 就满足 `quiet_s >= idle_timeout_s` → 立即秒退。对照：wake-word 入口在 `application.cc:1622-1626` 有明确的复位分派（`s_watch_prev_state == Speaking` → `kidpal_voice_watch_reset_soft`；否则 → `kidpal_voice_watch_reset` 七字段全清），推测 **K session_toggle 的 listening 入口绕过了这段复位**，或复位与该分支的 tick 存在竞态/顺序问题。`seconds=2009` 为 `clock_ticks_`，`quiet=34905`/`asr=999` 均为陈旧累计值（非本会话），佐证"未复位"。

**影响面**：
- 隔夜/长时间静置后，凡走 K（session_toggle）起会话即说不了话，须复位设备才恢复——对"早上开机就能用"是硬阻塞。
- 需确认 **wake-word 入口是否同样漏**（本轮只复现了 K 入口；wake-word 入口代码上有复位，但若复位点分散、其它 listening 入口未覆盖则同族复发）。
- 无数据后果（不误扣、不误归档），纯可用性/会话入口缺陷。

**architect reviewed plan（方案，待 triage 判档后细化）**：
1. **定位（第一步）**：实读 K session_toggle 从 board key dispatch 到 `application.cc` 状态机 Listening 的完整入口链，确认它是否经过 `application.cc:1622-1626` 的 reset 分派；若绕过，在该入口补"新会话 full reset"。
2. **收敛（推荐根治）**：把 voice watch 的**会话边界复位收敛到"进入 Listening"的唯一单点**（现复位分散在 wake-word 分支尾部），任何 listening 入口进入后 `quiet_s` 必从 0 起算；加一条结构/行为负锚：listening 进入首 tick 不得带陈旧 `quiet_s`。
3. **兜底加固**：`kidpal_voice_watch_tick` 的 idle-fire 判定加"进入 listening 的首个 tick 不 fire（或先强制 reset）"的防卫，避免再漏一条入口即复发。
4. **验收**：真机复现——静置足够久（或注入 stale 计数器）后分别用 wake-word 与 K 起会话，均须能正常 ASR、不秒退；host 侧 voice watch 为纯逻辑可编源，加断言"进入 listening 后 `quiet_s == 0`、首 tick 不 fire"。
5. **档位**：单包/小修（architect triage 判；若仅一行复位 + host 可锚，倾向 nano/①直接修，不单开重包）。

**与 261128-pfd-device-confirm（W2）的关系**：本条是**独立的既有 infra bug**，根在 `session_voice_watch.c/.h`（**不在 W2 changeManifest**），由 W2 真机收口轮**附带发现**，不阻塞 W2 确认环交付（确认环本身真机已验证通过）；应作为独立小修处理，不塞进 W2。

**收口方式**：本条目只登记方向与方案；未建包、未进入任何面 loop，待 human 排期或由 trigger 条件顺带承接。

**收口注记（`261205-session-watch-entry-race`，integrator 2026-12-05，append、status 维持 deferred、不结项）**：本方向已由修复包 `261205-session-watch-entry-race` 承担。根因实读更正确认为**事件序竞态**：状态迁移在同步点置位，但 `MAIN_EVENT_STATE_CHANGED` 位要下一轮 WaitBits 才被 `HandleStateChangedEvent` 取走，该窗口内 `GetDeviceState()` 已 `Listening` 而复位（Listening case 尾部）还没跑——两个 producer 不得用陈旧 `quiet_s` 做收尾裁决。修复落 `firmware/main/application.cc` 主循环 CLOCK_TICK 块：块顶取 `state_change_pending`（`xEventGroupGetBits(event_group_) & MAIN_EVENT_STATE_CHANGED`），60s `session_idle_timeout` 与 D3 `story_empty_session_timeout` 两个 producer 的 if 条件各加 `!state_change_pending` 门控；`session_voice_watch.c/.h` 零 diff（负锚）。冻结验收 = `SCR-A16`（正锚 a/b 结构源锚 + `SCR-A16-DEV` 真机六项）；红基线 341/4 → 修复后 341/3（仅 3 条 auxbar 存量红）。闭账条件 = 该包 device-round 第①项「静置 60s → `session_idle_timeout src=idle`」真机通过，闭账由主线程在真机 PASS 后处理。
---

## 收口（2026-12-05 主线程，修复包 261205-session-watch-entry-race）

**结项**：本条目单一方向（`quiet_s` 入口事件序竞态）已由 `261205-session-watch-entry-race` 修复并真机验证。实现 = `firmware/main/application.cc` 主循环 CLOCK_TICK 块顶取 `state_change_pending`，60s `session_idle_timeout` 与 D3 `story_empty_session_timeout` 两个 producer 的 if 各加 `!state_change_pending` 门控；`session_voice_watch.c/.h` 零 diff（负锚）。host 红基线 `341 Tests/4 Failures` → 修复后 `341/3`（仅 3 条 auxbar 存量红，SCR-A16 转绿）。真机六项 `SCR-A16-DEV` 全 PASS（human 持板；①②③⑤ kplog 实证、④⑥ human observed），其中第①项「静置 60s → `session_idle_timeout src=idle`」= 本条目闭账凭据。修复包经 supervisor ESCALATE（riskTier=high）→ human 批准（eventId `86055e02`）→ PR #65 合入 main（`8eba32b0`）。设备证据 = `delivery/taskpackages/261205-session-watch-entry-race/device-round-evidence.md`（固件 sha256 `1afe902d…`、sourceCommit `880a5a41`）。
