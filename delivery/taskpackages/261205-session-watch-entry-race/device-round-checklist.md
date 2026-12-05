# SCR-A16-DEV 真机核对清单 · 261205-session-watch-entry-race

> 持板逐条勾。本包改动 = `application.cc` CLOCK_TICK 事件序门控（`state_change_pending`），host 只能做结构源锚（SCR-A16 a/b），**竞态真伪只能在真机上按不变量判分**。修复前形态 = "隔夜后按 K 起会话约 1s 秒退、说不了话、hard reset 才恢复"。

## 前置

- [ ] 烧入本包修复固件 `firmware/build/xiaozhi.bin`（ota_0 偏移 `0x20000`，NVS 保留；见 `kidpal-flash-device` skill）。**注意**：现 `dev/pod-m2` 工作树里这份 `xiaozhi.bin` 是 verify 时 `firmware-build` 闸真编译的产物，就是本包修复后的固件。
- [ ] 开机确认 boot-success 签名（无 7s reset loop、无黑屏）。
- [ ] 记下本轮起始时刻，便于逐条 grep KPLOG。

**KPLOG 取用**：`python tools/diag/kidpal_logs.py tail`（见 `kidpal-device-logs` skill）。

**判分锚（关键）**：
- 成功进入聆听 = `listening_diag ... src=enter ... quiet=0 asr=0`；
- 秒退 bug 形态 = `session_idle_timeout ... seconds=~2009 quiet=34905 asr=999 src=idle` **且无 `src=enter`、只有 `src=edge`**。

## ① 静置 60s 收尾（主项；同时是 TECH-261014 方向① 闭账凭据）

- [ ] 起会话后**静置 60s 不说话** → 日志出现 `session_idle_timeout ... src=idle`，随后 `listening -> idle`。
- [ ] 该超时约在最后一句语音后 **~60s** 触发（不是 1s 秒退）。
- 证据：`grep -n "session_idle_timeout"` 见 `src=idle`、`seconds` 合理、`quiet≈60`。

## ② 陈旧态 K 起会话不秒退

- [ ] 静置 **>10 分钟**（让 `quiet_s` 远超阈值 60）。
- [ ] 用 **K 键**起会话 **≥10 次** → 每次正常进聆听、说话有 ASR、**无 1s 内秒退**。
- 反例（修复前）：K 起后约 1s `session_idle_timeout seconds=2009 quiet=34905`。

## ③ 日志不变量（判分位）

- [ ] 每次进入聆听，`listening_diag src=enter` **先于**任何 `session_idle_timeout`。
- [ ] `src=enter` 行携带 `quiet=0 asr=0`。
- 反例（修复前）：只有 `src=edge`、`quiet=34905`，**根本没有 `src=enter`**。

## ④ 唤醒词入口同验

- [ ] 同一陈旧态下用**唤醒词**起会话，不秒退。

## ⑤ 记录会话（D3）

- [ ] 静置 >10 分钟后开录故事会话 → **不立即** `story_empty_session_timeout`。
- [ ] 讲一句后正常归档，已讲内容不丢。

## ⑥ 回归

- [ ] 正常问答多轮、连续追问零变化。
- [ ] 记录会话引导播报往返（Listening→Speaking→Listening 软复位保 `asr_seen`）零变化。

---

## 附录：PASS 后合并（human 批准时一键执行）

六项全过后，**由 human 明确批准**再执行下面两步（`--actor human` = 你本人批准；planner/自动化不得代签）。eventType 必须是 `human-decision`、`payload.decision` 必须精确等于 `approve-escalated-merge`（前置升级闸按此核验）：

```bash
# ① 落人批事件（返回 eventId）
node .claude/scripts/pod-events-append.mjs \
  --change-id 261205-session-watch-entry-race \
  --event-type human-decision \
  --actor human --source human \
  --payload '{"decision":"approve-escalated-merge","approvedVia":"real-device PASS","note":"SCR-A16-DEV 六项通过"}'

# ② 人批本地合并到 main（前置升级闸核验上面的 eventId；不 push）
node .claude/scripts/merge-driver.mjs --pod 261205-session-watch-entry-race --human-approval-ref <eventId>
```

合并后远程发布仍走主线程 `node .claude/scripts/release-pr.mjs --publish`（只推 `release/*` 开 PR），PR 合并归 human。

闭账联动：合并 + 真机 PASS 后，主线程把 `TECH-261203` 与 `TECH-261014`（方向①）status 由 `deferred` 翻 `accepted`（integrator 未擅翻）。