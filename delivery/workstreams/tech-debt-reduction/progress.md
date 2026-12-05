# progress · tech-debt-reduction（append-only）

## 2026-12-05 · 立项

- human 裁：新建 `tech-debt-reduction` 总流；W0 三件全上（故事 display 块 / 提醒弹窗驻留 / 固件小修批）；`261024-qa-session-timeout-producer` 与 W0 并行点火。
- 同日真机清理轮已把 tech 未结从 42 降到 39，并落两条 MAJOR 新债（TECH-261205 两件）；账本已提交 `f034a833`。
- 下一步：W0 三包走 `/triage-change` 判档与拆包；261024 包做 intake 复核对齐 261117 的 `EndVoiceSession` 扩展后点火。

## 2026-12-05 · 261024 包核实：已被 261116 替代（不点火）

- 实读 `firmware/main/application.cc:570-593`：60s 无语音超时已在 `261116-channel-resident-core` P1 T2 落地（`session_voice_watch` + `KVW_ACT_IDLE_FIRE` + `session_idle_timeout` → `HandleEndVoiceSessionEvent`）；`firmware/main/qa_session_timeout.*` 不存在。
- 结论：`delivery/taskpackages/261024-qa-session-timeout-producer` 是陈旧重复包，**不点火**（待主线程按 superseded 关闭）；TECH-261014-session-end-channels-unwired 方向①的剩余问题 = TECH-261203 的 quiet_s 入口复位，修好后 60s 收尾可同轮真机复验。

## 2026-12-05 · W0 拆包落盘（architect review + human 触点①）

- 四包落盘：`261205-story-organize-fence-strip`（Lite/medium）、`261205-reminder-popup-idle-persist`（Full/high）、`261205-session-watch-entry-race`（Full/high）、`261205-story-list-screen-y`（nano/low）。
- 两处根因更正已写入各 plan：3a = 事件序竞态（不是入口漏复位）；2 = 三处 mid_mode 门控 + TTS 覆写 answer label。
- 261024 包判 superseded（261116 P1 T2 已交付 60s 超时）；plan.md append 裁决、不点火、目录保留。
- 执行 lane：A（front 包 1）与 B（固件 3a→2→3b 串行）可同时起；各包到真机门前停等。
- 四包 + 261024 superseded 裁决 + INDEX 重建已 `6a68d578` 提交；剩触点③ `/build-feature` 点火。
