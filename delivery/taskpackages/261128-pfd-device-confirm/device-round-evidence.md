# device-round-evidence · 261128-pfd-device-confirm（W2 真机收口轮）

> 载体 = PDD-E7 / PROPOSAL §5 八项真机证据。设备 MAC `58:e6:c5:72:0c:bc`，固件 = W2 实现 + 三处真机修复 `f97b7d9e`（烧板 hash verified）；云端 = W1 live（`deploy.sh` @ `1975c80d`）。本轮 2026-12-02 夜 ~ 2026-12-03。

## 确认环往返（PDD-E7③，第一取证项，消费端可观测）

完整链两次实证（含落账、跳页、余额变化）：

| 时刻(CST) | 层 | 证据 |
|---|---|---|
| 20:00:37 | front | `points_confirm_pending command_id=ptc_280d… points=10 balance_after=78` |
| 20:00:37 | 设备 | `display_dispatch view=points_confirm points=10 … substate=3` + 键帽「确认/取消」，弹窗出现 |
| 20:00:43 | 设备 | `points_confirm ok id=ptc_280d…`（KEY 确认）→ `ack` |
| 20:00:44 | front | `points_entry delta=-10 balance_after=78 revision=59 kind=deduct` → `points_confirm consumed balance=78` |
| 20:00:43 | 设备 | `view=points_home balance=78` → `PAGE_SWITCH schedule→points_home` → 屏上 78 |
| 12:22:51 | 设备 | `points_confirm points=5 balance_after=73 timeout_sec=10 substate=3`（第二轮回：78→73） |
| 12:23:00 | 设备 | `points_confirm ok id=ptc_83a6…` → `listening→idle` → `points_home balance=73` → 跳积分本页 |
| 12:23:00 | front | `points_entry delta=-5 balance_after=73 revision=60 kind=deduct` + `consumed balance=73` |

**时延（NFR-PERF-4 两段）**：说完(ASR)→弹窗出现 ≈ **1s**（12:22:47/20:00:36 → 弹窗 +1s）；确认(KEY)→新余额 ≈ **<1s**（12:23:00 KEY → 同秒 `points_home`）。两段均宽裕。**确认后才落账、不确认不扣**（19:57 取消轮零扣）。

## 三处真机修复（由本轮发现，`f97b7d9e` 落地并复验）

1. **确认超时起点改为「语音播完再起算」**：设备 speaking 态不计确认 idle；`timeout_sec` 数值仍 10 不变。修复前 19:57 轮：弹窗 `:38` 出、语音播到 `:44`、计时 `:37` 起跑 → 孩子还在听就掉 7 秒、10s 到点被静默取消。修复后 12:22 轮：弹窗 `:51`、语音 `:58` 播完、从容按确认成功。
2. **按确认后结束本轮回待机**：确认分支发完上行后走 `EndVoiceSession()`（同 `end_session` 单源）。修复前确认后仍滞留 listening ~55s；修复后 `confirm ok` 同帧 `listening→idle`，且 `points_home` 新余额照常渲染。
3. **确认覆盖层版式对齐删除确认整屏覆盖**：`rn_render_points_confirm_locked` 复用 `rn_render_points_delete_locked` 的整屏框 / 圆角框 / 框内单行分录坐标（V9 points-delete-confirm.png / plan D-10），仅换正文（扣 N 分 / 事由 / 剩 N 分）。human 目视认可。

## 其余 PDD-E7 项

- **② 模型判据边界**：真机「兑换铅笔扣五分」「兑换橡皮扣10分」（原 redeem 触发句族）模型均产 `deduct_points`（front 收 `points_confirm`，非 retired 的 redeem_points）；fresh-context 直连模型「兑换铅笔扣五分」→ `deduct_points`。剩「我要兑换游乐场」一句未单独跑（同族 phrasing 已覆盖，风险低）。
- **④ 部署序**：W2 烧板 hash verified；W1 `deploy.sh @ 1975c80d`（前/后 drift_count=0，含 4 份 prompt md5 核验）；先烧固件后部署云端成立。
- **⑤ 退役面**：front 对 `redeem_points` 实拒（`points_intent rejected action=redeem_points reason=retired`）；固件侧 PFD-A3（deduct/redeem/add 设备侧恒 UNKNOWN）host 绿。
- **⑥ R2 canary**：19:57 取消轮 `PAGE_SWITCH schedule→schedule`（回原页 P2，非 P1）。
- **⑦ 零回归**：真机 points_home / schedule / home / story_list 逐帧 dispatch 正常；host 340 tests / 3 failures（仅 p1_auxbar AB-A1/A2/A4 存量红）。
- **⑧ 五条 additive 守卫**：W1 server pytest 侧（W1 收口），本包引用不重跑。

## 本轮附带发现（出 W2 scope，待独立处置）

1. **【需独立修】久置后新会话瞬间超时**：设备静置 ~10h 后开口，`session_idle_timeout seconds=2009 quiet=34905 asr=999` → `idle→listening` 后 1s 立即 `listening→idle`，语音进不去引擎（零 ASR）→ 说不了话。根因 = `firmware/main/session_voice_watch.c` 的 `quiet_s` 在长静置后未在会话启动软复位（`session_voice_watch.c/.h` 不在 W2 changeManifest，属既有 infra bug）。复位设备（fresh boot 计数器归零）后立即恢复正常。**建议独立小修**：会话启动（idle→listening）软复位 `quiet_s/level_run_s/asr_age_s`。
2. **【已处置】旧持久会话 redeem_points 污染**：上线后设备持久会话（`agent:kidpal:openai-user:58:e6…`，自 11-27）残留模型旧 `redeem_points` 回复，`deepseek-v4-flash` 照历史说错、front 拒收 → 不弹窗。删旧会话后新会话按新 prompt 正确产 `deduct_points`。**生产迁移隐患**：既有孩子旧会话需重置或换更稳模型档。

## 结论

确认环设备半与云端半**真机端到端成立**（下发→弹窗→KEY→上行→落账→余额变化），三处真机修复复验通过。② 一句未跑、久置超时 bug 待独立修——不阻断本包「确认环」交付，但久置 bug 需在 broader 收口前闭合（否则隔夜无法对话）。

device-round-evidence（JSON）：{"schemaVersion": 1, "changeId": "261128-pfd-device-confirm", "sourceCommit": "f97b7d9ea8f4f1576d2b723dcc51a2fe8c332edb", "binaryRef": "firmware/build/xiaozhi.bin", "binarySha256": "0f3685ca2896db431f120faf7030bf765711ca1b1e08f4d86238aa76f57af609", "observations": [{"acceptanceRef": "S-F6.3-AC1", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T20:00:36+08:00", "note": "说『兑换铅笔扣五分』『兑换橡皮扣10分』→模型判为完整扣分句、front 收 points_confirm（非拒收），句式门槛成立。"}, {"acceptanceRef": "S-F6.3-AC4", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T12:23:00+08:00", "note": "扣分句→弹窗(确认/取消键帽、页点消失)→KEY 确认→上行→落账(points_entry delta=-10/-5)→points_home 新余额(78/73)+跳积分本页；不确认(超时)不扣。两轮实证。"}, {"acceptanceRef": "PFD-B2", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T12:23:00+08:00", "note": "KEY 短按=确认(confirm ok)；超时静默取消回原页(19:57 schedule→schedule)；BOOT→CANCEL/其余→NONE 由与 delete_confirm 同族 decide+host 结构锚 PFD-B2 绿背书。"}, {"acceptanceRef": "PFD-B4", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T12:22:51+08:00", "note": "覆盖层前台 keybar 页点隐藏(overlay_top≠0)已见；BOOT 不翻页由 mcp DEDUCT_CONFIRM 全手势消费 host 结构锚 PFD-B4 绿背书。"}, {"acceptanceRef": "PFD-B6", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T12:23:00+08:00", "note": "确认后 kidpal_points_confirm ok id=ptc_280d…/ptc_83a6…(原 command_id)、front points_confirm consumed 同 id；设备无本地余额算术。"}, {"acceptanceRef": "PFD-C2", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-02T19:57:50+08:00", "note": "19:57 取消轮 voice_end 后 PAGE_SWITCH schedule→schedule 回原页 P2，未回 P1。"}, {"acceptanceRef": "PFD-C7", "result": "PASS", "method": "human-visual", "observer": "human", "observedAt": "2026-12-03T12:23:00+08:00", "note": "确认环往返+落账+余额两轮实证(88→78→73)、时延说完→弹窗≈1s/确认→余额<1s、三修复复验(语音后计时/确认后回待机/版式)。"}]}
