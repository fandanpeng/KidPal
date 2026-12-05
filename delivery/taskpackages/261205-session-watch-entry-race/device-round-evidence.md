# 设备轮证据 · 261205-session-watch-entry-race（SCR-A16-DEV）

device-round-evidence（JSON）：{"schemaVersion":1,"changeId":"261205-session-watch-entry-race","sourceCommit":"880a5a41fecc7fe82b541ecf50eeaf552e4fb4e1","binaryRef":"firmware/build/xiaozhi.bin","binarySha256":"1afe902d0b209d57d896c04c4ceb2bca98613f4c1c17a157877a47646ab7fc5c","observations":[{"acceptanceRef":"SCR-A16-DEV","result":"PASS","method":"human-visual","observer":"human","observedAt":"2026-12-05T22:05:00+08:00","note":"human持板目击六项全过：①静置60s收尾正常 ②久置后K键起会话多次不秒退 ③进聆听src=enter quiet=0 ④唤醒词入口正常 ⑤记录会话不误收 ⑥问答/引导回归正常；KPLOG佐证见下文散文段"}]}

> 真机持板，2026-12-05 22:05 烧入修复固件（app @ `0x20000`，NVS 保留、wifi 未重配），六项判分。测试期设备 uptime 到 ~42 分钟（远超"久置/隔夜"10 分钟阈值，quiet_s 达数百量级）。KPLOG 取用 = `tools/diag/kidpal_logs.py`。

## ① 60s 收尾 — PASS（method: kplog）

```
22:06:00 key_route_dispatch action=1(session_toggle)        → StateMachine idle -> listening
22:06:01 listening_diag … src=enter … quiet=0 asr=0          ← 入口复位生效（无陈旧 carryover）
22:07:01 session_idle_timeout … seconds=60 quiet=60 src=idle → StateMachine listening -> idle
```
恰 60 秒收尾、`quiet=60`（修复前 bug 形态是 `seconds=2009 quiet=34905` 秒退）。

## ② 久置 K 起会话不秒退 — PASS（method: kplog）

uptime ~42 min（22:47 起，quiet_s 已数百），多次 K 起会话每次入口干净：
```
22:47:25 K → idle->listening → 22:47:26 src=enter quiet=0；会话正常跑到 22:47:57 手动关（31s，非秒退）
22:49:40 K → 22:49:42 src=enter quiet=0；22:50:25 / 22:51:05 / 22:52:20 / 22:53:01 每次均 src=enter quiet=0
```
全程**无** `session_idle_timeout seconds=2009 quiet=34905`（修复前秒退形态）。

## ③ 日志不变量 — PASS（method: kplog）

每次进入聆听，`listening_diag src=enter` 均**先于**任何 `session_idle_timeout`，且该行 `quiet=0 asr=0`。修复前形态 = 只有 `src=edge`、无 `src=enter`、`quiet=34905`——已消失。

## ④ 唤醒词入口 — PASS（method: human observed）

固件对唤醒词触发无独立日志打点（WakeNet 在 AFE 层，仅见 `idle -> listening` 转换），以现场观察判：唤醒词起会话正常进聆听、不秒退。

## ⑤ 记录会话 D3 不误收 — PASS（method: kplog）

```
22:57:57 src=enter … quiet=0 rec_ctx=1        ← 进记录会话
22:58:00 story_vad_recording_enter consumed=1 ← 开始录音
22:58:05~ 多次 vad=1 run=1                      ← 说话（asr_seen 置真）
22:58:26→22:59:29 quiet 4→67，全程无 story_empty_session_timeout（有内容→正确不释放）
23:00:06 local_close_settle src=discard_record → listening -> idle（手动关，非误超时）
```

## ⑥ 回归 — PASS（method: human observed）

普通问答多轮、连续追问、记录会话引导播报往返均正常。

## 结论

六项全过。冻结验收 SCR-A16（host 结构源锚 a/b）绿 + 真机六项（SCR-A16-DEV）过。修复前"隔夜按 K 起会话约 1s 秒退、说不了话、hard reset 才恢复"在修复后不再出现。闭账联动：本设备轮第①项即 `TECH-261014-session-end-channels-unwired` 方向① 的闭账凭据。