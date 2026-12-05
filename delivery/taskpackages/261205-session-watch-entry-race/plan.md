---
id: 261205-session-watch-entry-race
title: 会话入口秒退——producer 门控「无未处理状态迁移」，堵住复位落地前的陈旧 quiet_s 裁决
rigor: full
riskTier: high
sourceType: regression
reviewed-by: architect
date: 2026-12-05
status: pending
---

# plan · 会话入口 voice watch 事件序竞态（261205-session-watch-entry-race）

> 来源：/triage-change 2026-12-05，architect 比例化 review 判 **②单包 Full / riskTier high**，human 触点①已确认。四面探测触面 = 1（纯实现面），逃生门 = `NO_CONTRACT_CHANGE`（恢复 requirements §2.1 结束通道①的既有规定行为；`[S8]` 是验收件冻结文本、非 `docs/contracts/**`，且主选修法连 `[S8]` 都不需要修订）。

## 判档理由

触冻结缝邻接面 + 会话生命周期计时器 + 两个 producer 在 1s 热路径上；改错两个方向都伤用户（永不收尾 = 麦克风常开 + AI 成本；过早收尾 = 孩子说不了话）。命中 riskTier「schedulers/state machines with user impact」→ high，禁止配 lite。这正是 261014 系列「一行级误判」的同型陷阱：debt 条目自己写「若纯一行复位可能 nano」，但实读证明「复位」不是缺的那件事。

## 根因（debt 高置信假设是错的）

- 复位**没有**被 K 入口绕过：复位就在唯一单点上——`application.cc:1611-1627`，`HandleStateChangedEvent` 的 `case kDeviceStateListening` 内，按 `s_watch_prev_state` 分派 `reset_soft` / `reset`。所有聆听入口都汇入这个 case。「收敛到进入 Listening 的唯一单点」**已经是现状**。
- 真正病灶是**事件序**：`HandleStateChangedEvent` 只在 `Run` 的 `xEventGroupWaitBits` 快照（`:399`）含 `MAIN_EVENT_STATE_CHANGED` 时才跑（`:418-420`）。状态迁移本身同步（`SetDeviceState` → 监听 lambda 置位），**该位下一轮才被取走**。于是存在窗口：`GetDeviceState()` 已返回 Listening，复位还没跑。
- 两个 producer 只门控「可观测态」：60s producer（`:585-592`）与 D3 空素材 producer（`:605-613`）都在同一轮更靠后的 `MAIN_EVENT_CLOCK_TICK` 块里（`:493` 起、tick 在 `:535`）。K 路径 `ToggleChatState` → `SetListeningMode` → `SetDeviceState(Listening)`；若 CLOCK_TICK 恰在同一快照里，tick 就在复位之前用陈旧累加器判出 `KVW_ACT_IDLE_FIRE` → 秒退。
- **日志双证**：① `HandleStateChangedEvent` 第一行把 `clock_ticks_ = 0`（`:1478`），而超时行报 `seconds=2009`；② Listening case 尾部有**无条件** `listening_diag src=enter`（`:1628-1645`），而 08:18:35-36 只有 `src=edge`、没有 `src=enter`。两者都只在「handler 从未跑过」时成立。`quiet=34905` / `asr=999` 同理。
- 为什么隔夜才暴露：`kidpal_voice_watch_tick` 在 CLOCK_TICK 块里**无状态守卫地每秒调用**（`:535`），`quiet_s` 是设备生命周期级累加器，只被「有效语音证据」或「Listening 入口复位」清零。静置超过 60s 后 `quiet_s >= 60` 就是常态——隔夜只是让它必然成立，race 窗口一旦命中就必炸。
- 为什么 hard reset 才恢复：秒退后状态直接回 Idle，`STATE_CHANGED` 位被 Idle 迁移复用，Listening case 永远没跑过 → `quiet_s` 保持陈旧 → 之后每次尝试同样条件成立。

## 修法（architect 裁决）

**主选（根因级、零缝改动）：producer 门控「无未处理的状态迁移」。** 在 CLOCK_TICK 块顶部取一次，两个 producer 共用：

```c
const int state_change_pending =
    (xEventGroupGetBits(event_group_) & MAIN_EVENT_STATE_CHANGED) ? 1 : 0;
...
if (!state_change_pending && GetDeviceState() == kDeviceStateListening && ...) { /* 60s producer */ }
if (!state_change_pending && GetDeviceState() == kDeviceStateListening && ...) { /* D3 producer */ }
```

- 语义精确：状态迁移已发生但 handler 尚未跑期间，不得基于会话级累加器做任何收尾裁决。
- 零新持久态、零缝 API 改动、**零 `[S8]` 冻结文本修订**、零结构体镜像同步（`:219,244` 七字段不动）。
- 关闭整类风险：该块内未来 producer 自动继承门控。
- 无误伤：`quiet_s` 是 sticky 累加器，跳过一拍只延后 1s；`MAIN_EVENT_STATE_CHANGED` 在 WaitBits 出口被清（`pdTRUE`），迁移发生在迭代中 → 本迭代读到置位、下迭代 handler 跑完 → 恢复。

**备选**（若 planner 偏好显式会话簿记）：应用层 `s_voice_watch_settled` 标志——状态监听 lambda 迁移到 Listening 时清 0，Listening case 复位之后置 1，两个 producer 要求为真。两者取一，不必叠。

**明确否决**：给缝加 `kidpal_voice_watch_armed()` / `*_due()` 谓词——把应用层会话簿记塞进纯逻辑缝，代价是 `[S8]` 冻结文本修订 + 验收件镜像同步 + 重冻结。也**否决** debt 建议的「首 tick 不 fire 防卫」：任何由 reset 派生的 arming 信号（`tick_s` / 新增 `armed`）在本故障里都不存在（reset 没跑）。

**必须同包覆盖 D3**：`story_empty_session_timeout` producer（`:605-613`）读 `s_voice_watch.quiet_s` 本体，同一 race 下「静置后开录故事会话」会被立即判空素材释放（丢孩子已讲内容）。尚未真机观测到，但结构同型 → 同包一行门控 + 影响面如实申报「机制性风险、未观测」。

## 包边界

- **动**：`application.cc` CLOCK_TICK 块的两个 producer 条件（+ 一行 `xEventGroupGetBits` 取值 + 注释记根因）；`session_channel_resident.acceptance.c` 新增 SCR-A16 源锚（含 REVISION LOG）。
- **不动**：`session_voice_watch.c/.h` 全部（判据本体、七字段、六个头宏字面 3/25/100/10/3/999）；`application.cc:1611-1627` 复位分派与 `s_watch_prev_state` 语义；`kSessionIdleTimeoutS` / `kStoryEmptySessionTimeoutS` 常量与单源注入点（`:308-309`）；两个审计 token 字面；`docs/contracts/**`；`docs/requirements.md`。
- **条件扩单通道**：若 builder 判定必须动缝，按 architect 扩单通道带根因假设回评，不得原地自扩。

## changeManifest

```
firmware/main/application.cc
firmware/main/test/session_channel_resident.acceptance.c
docs/debt/tech/TECH-261203-session-watch-not-reset-on-toggle.md
docs/debt/tech/TECH-261014-session-end-channels-unwired.md
```

## 验收断言（SCR-A16）

- **正锚 a**：CLOCK_TICK 消费区内 `xEventGroupGetBits(` >= 1 且 `MAIN_EVENT_STATE_CHANGED` >= 1。
- **正锚 b**：两个 producer 的 if 条件各自含门控（以 `session_idle_timeout` / `story_empty_session_timeout` 两个审计 token 为区锚，各断言门控符号 >= 1）。
- **负锚 c**：`session_voice_watch.c/.h` 零 diff（交 change-manifest 闸承载）。
- must-stay-green：SCR-A15 六件、SCR-A8、SCR-A9/A10/A11/A13（含「reset 后首 tick quiet_s=1 / tick_s=1」）、SCR-A4。新增门控不触碰任何计数。

## 真机项（race 不可靠复现，靠不变量判分）

1. **主要项（附带闭账）**：起会话后**静置 60s 不说话** → 必须 `session_idle_timeout ... src=idle` → `listening -> idle`。这是合法 60s 收尾的负锚，同时是 `TECH-261014-session-end-channels-unwired` 方向①的真机复验。
2. **陈旧态项**：静置 > 10 分钟（`quiet_s` 远超 60）后用 **K 键**起会话，重复 ≥10 次 → 每次正常进聆听、能 ASR、不秒退。
3. **日志不变量（判分位）**：每次会话进入，`listening_diag src=enter` 必须**先于**任何 `session_idle_timeout`，且 `src=enter` 行 `quiet=0 asr=0`。修复前形态 = 只有 `src=edge`、`quiet=34905`、无 `src=enter`。
4. **同轮覆盖 wake-word 入口**：同一陈旧态下用唤醒词起会话，不得秒退。
5. **记录会话（D3）**：静置 > 10 分钟后开录故事会话 → 不得立即 `story_empty_session_timeout`；讲一句后正常归档。
6. 回归：正常问答多轮、连续追问、记录会话引导播报往返（Listening→Speaking→Listening 软复位保 `asr_seen`）零变化。

## 风险 / 顺序

- riskTier high → supervisor 升级 human，设计内。
- lane B 首包（优先级最高：早上打不开嘴且 hard reset 才恢复）。