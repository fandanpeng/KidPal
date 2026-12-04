# mutation-evidence · 261128-pfd-cloud-deduct（W1 · builder 落盘，planner 代存全文）

> builder 在 scope-map 下无本路径写权（仅 `dispatch-progress-*.md`），按派单「不重试、全文回执、planner 代存」纪律，由 planner 原样代存。变异经自动化 harness 施加（备份 → 单点文本替换（断言锚点唯一命中）→ 跑目标 test → finally 原字节复原 → 复跑确认绿）。运行目录 = `C:/AI/KidPal-pod-m2/server`。全部 9 条 = turnedRed=True / restoredGreen=True，无一条「假红」或「复原后仍红」。

命令模板（逐条同形，仅 `<NODE>` 不同）：
```
cd server && python -m pytest -q --import-mode=importlib -m "not live" <NODE>
```

## 汇总

| Acceptance | 变异（单点） | turnedRed | sensitive | restored |
|---|---|---|---|---|
| PDC-A1 | `points.py` `_deduct_balance_check`：`if requested > balance:` → `if False:`（删余额护栏） | ✅ rc=1 `1 failed` | 余额 3 扣 5 不再拒绝 | ✅ rc=0 `1 passed` |
| PDC-B1 | `front_app._consume_deduct_intent`：删 `await _push_display_payload(websocket, confirm)`（不下发确认帧） | ✅ rc=1 `1 failed` | 设备腿零 points_confirm 帧 | ✅ rc=0 `1 passed` |
| PDC-B2 | `front_app._points_pending_get`：改为返回 WeakDict 中首个非空 pending（跨连接共享） | ✅ rc=1 `1 failed` | 换连接迟到回执仍落账 | ✅ rc=0 `1 passed` |
| PDC-B3 | `front_app._points_confirm_sweep`：删 `pending.pop(cid, None)`（超时不丢弃） | ✅ rc=1 `1 failed` | 超时后迟到 ok 仍落账（把超时当确认） | ✅ rc=0 `1 passed` |
| PDC-B4 | `front_app._points_reject_speech`：首行 `return ""`（拒绝静默） | ✅ rc=1 `1 failed` | 拒绝沿语音注入 0 次 | ✅ rc=0 `1 passed` |
| PDC-B5 | `front_app._inject_points_speech`：`if upstream is None: return` → `raise RuntimeError`（无腿外抛） | ✅ rc=1 `1 failed` | 无引擎腿时外抛炸连接/未消费 | ✅ rc=0 `1 passed` |
| PDC-B6 | `display_schema._points_floor`：`elif view=="points_confirm":` 改写为不命中分支（只进集合不进 floor） | ✅ rc=1 `1 failed` | 合法五键 self_push 被拒（确认环死路） | ✅ rc=0 `1 passed` |
| PDC-B7 | `front_app._consume_points_intent` redeem 分支插 `gw_points.deduct_points(POINTS_STATE_PATH, points, "mutation")` | ✅ rc=1 `1 failed` | redeem_points 落账 | ✅ rc=0 `1 passed` |
| PDC-B8 | `front_app._points_reject_speech`：首行 `return str(exc)`（回显裸异常串） | ✅ rc=1 `1 failed` | 语音 == 裸异常字符串 | ✅ rc=0 `1 passed` |

## 逐条 node 全路径

1. PDC-A1：`acceptance/test_points_deduct_confirm.acceptance.py::PdcA1DeductGuardrailsAcceptance::test_pdc_a1_deduct_points_three_guardrails`
2. PDC-B1：`...::PdcB1ConfirmRoundtripAcceptance::test_pdc_b1_full_confirm_roundtrip`
3. PDC-B2：`...::PdcB2PendingEphemeralAcceptance::test_pdc_b2_pending_ephemeral_no_persist_cross_connection`
4. PDC-B3：`...::PdcB3TimeoutAcceptance::test_pdc_b3_timeout_discard_not_confirm`
5. PDC-B4：`...::PdcB4RejectPathsAcceptance::test_pdc_b4_reject_paths_visible_zero_write`
6. PDC-B5：`...::PdcB5InjectionDegradeAcceptance::test_pdc_b5_injection_degrade_not_blocking`
7. PDC-B6：`...::PdcB6SourceGateAcceptance::test_pdc_b6_points_confirm_source_gate_and_decision_reject`
8. PDC-B7：`...::PdcB7RedeemRejectAcceptance::test_pdc_b7_redeem_points_explicit_reject`
9. PDC-B8：`...::PdcB8StructuredRejectAcceptance::test_pdc_b8_structured_reject_executor_single_source`

## 复原后全量复跑

```
cd C:/AI/KidPal-pod-m2 && python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance" "C:/AI/KidPal-pod-m2/server/tests"
```
结果：`831 passed, 9 deselected, 1 warning, 137 subtests passed`（0 failed）。

## 实现内自带变异判别力（review 参考）

- PDC-A4 `LiveShapeReadSmokeTests`：删 `_load_full` 的 `known_ids` 自定义并集 → 自定义那份红；让 `_preset_targets()` 不应用 `preset_points` 稀疏覆盖 → preset-playground 那份红。