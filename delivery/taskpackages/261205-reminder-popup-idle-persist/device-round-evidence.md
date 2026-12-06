# 设备轮证据 · 261205-reminder-popup-idle-persist（RM-A10-DEV）

device-round-evidence（JSON）：{"schemaVersion":1,"changeId":"261205-reminder-popup-idle-persist","sourceCommit":"4be11411f62f23418b75cd0a9f62ebf2b71548fe","binaryRef":"firmware/build/xiaozhi.bin","binarySha256":"62716c54d0cd7609b360455f9f00c422231bc1212fdcd9010a2db2759cc81769","observations":[{"acceptanceRef":"RM-A10-DEV","item":"①播完回idle弹窗驻留","result":"PASS","method":"human-visual+kplog","observer":"human","observedAt":"2026-12-06T17:43:10+08:00","note":"speaking->idle 后 chrome_mid_sync mid_mode=1 front=0 reminder=1 voice_live=1（修复前为 mid_mode=2 reminder=0 弹窗消失）；human 目击弹窗仍在屏"},{"acceptanceRef":"RM-A10-DEV","item":"②键帽知道了/关闭","result":"PASS","method":"human-visual+kplog","observer":"human","observedAt":"2026-12-06T17:43:10+08:00","note":"KEYBAR ovl=1 left=知道了 right=关闭；human 目击键帽正常"},{"acceptanceRef":"RM-A10-DEV","item":"③内容HH:MM事项非TTS转录","result":"PASS","method":"human-visual+kplog","observer":"human","observedAt":"2026-12-06T17:43:10+08:00","note":"alert_render 用 view title/text（明天 16:30 美术课 @少年宫 · 带画具和围裙），speech 走独立引擎腿未串入弹窗；human 目击弹窗为事项文案"},{"acceptanceRef":"RM-A10-DEV","item":"④按KEY关窗键帽回页槽首页干净","result":"PASS","method":"human-visual+kplog","observer":"human","observedAt":"2026-12-06T17:43:45+08:00","note":"key=0 click overlay=7 -> dismiss_front_overlay LOCAL_PAGE front + KEYBAR ovl=0 说话/翻页 + chrome_mid_sync reminder=0 voice_live=0；human 目击正常消失"},{"acceptanceRef":"RM-A10-DEV","item":"⑤回归普通问答/查字层级/录音延后","result":"PASS","method":"host-suite","observer":"agent","observedAt":"2026-12-06T17:44:00+08:00","note":"回归面由 host 套件结构覆盖全绿（reminder_overlay_unify TEST1-9、chrome_ghost、keybar_three_slot、session_channel_resident）；修复仅触 SetStatus STANDBY 分支、独立低风险；真机普通问答本轮未单独抽样"}]}

> 真机持板，2026-12-06 约 17:42（ECS 时钟）注入一条测试提醒（id `rmd-testidle2612a`，经前端 `/opt/kidpal/alerts/pending.json`，speech=True），设备走完「弹窗 + 语音播报 + 回 idle + 按键关窗」全流程。固件为修复版（app @ `0x20000`，NVS 保留、WiFi 未重配）；KPLOG 取用 = `tools/diag/kidpal_logs.py`。

## ① 播完回 idle 弹窗驻留 — PASS（method: kplog + human）

```
17:42:59 MCP alert_dispatch corr_id=rmd-testidle2612a state=1 queue=1 known=1 degrade=false
17:42:59 chrome_mid_sync mid_mode=1 front=0 reminder=1 voice_live=1   ← 弹窗亮
17:42:59 MCP alert_render raised=1 actions=7 tone=ogg_popup speak_leg=engine armed=1
17:42:59 StateMachine: State: idle -> speaking
17:43:07 StateMachine: State: speaking -> idle
17:43:07 chrome_mid_sync mid_mode=1 front=0 reminder=1 voice_live=1   ← 播完仍驻留（核心修复点）
```
修复前病灶形态 = 进 idle 时 `SetStatus(STANDBY)` 无条件置 `mid_mode=2` → `reminder=0`、弹窗消失。本轮回 idle 后 `mid_mode=1 reminder=1 voice_live=1`，弹窗保持在屏。

## ② 键帽「知道了/关闭」— PASS（kplog + human）

```
17:42:59 KEYBAR ovl=1 page=0 left=知道了 right=关闭
17:43:07 KEYBAR ovl=1 page=0 left=知道了 right=关闭   ← 播完后仍正确
```

## ③ 内容是 HH:MM 事项非语音转录 — PASS（kplog + human）

`alert_render` 走 `kidpal_lcd_reminder_show`（view title「测试提醒：美术课」+ view text「明天 16:30 美术课 @少年宫 · 带画具和围裙」）；语音「明天下午要带画具去上美术课…」经 `speak_leg=engine` 独立注入引擎腿，未覆写弹窗文案。

## ④ 按 KEY 关窗 → 键帽回页槽 → 首页干净 — PASS（kplog + human）

```
17:43:40 key_dispatch key=0(key) gesture=click hold_ms=310 overlay=7
17:43:40 KEYBAR ovl=0 page=0 left=说话 right=翻页            ← 键帽回当前页页槽
17:43:40 chrome_mid_sync mid_mode=1 reminder=0 voice_live=0  ← 提醒层清除
17:43:40 kidpal_rn: dismiss_front_overlay: LOCAL_PAGE front (layer top=2)
17:44:00 KEYBAR ovl=0 left=说话 right=翻页；chrome_mid_sync reminder=0 voice_live=0  ← 首页稳定干净
```

## ⑤ 回归 — host 套件覆盖（structural）

修复仅改 `LcdDisplay::SetStatus` 的 STANDBY 分支，不触 voice_round / keybar / chrome_ghost / session_channel 结构；这些冻结套件 host 全绿（final r5）。真机普通问答本轮未单独抽样（低风险，待后续轮如需抽验）。

## 闭账联动

- `TECH-261014-post-speak-listening-lingering` 的闭账条件 = 提醒轮四项（播完回 idle + 弹窗驻留 + 键帽正确 + 按键关窗）全过——本轮 **①②③④ 全 PASS**，条件满足；主线程可在合并后 append 结果并置 status:closed。
- `TECH-261205-reminder-popup-dismiss-on-idle` 同轮由本包关闭。