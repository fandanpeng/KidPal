# Review Packet — 261212-ops-alert-coverage

> integrator 合并门前审查包（2026-12-12）。rigor=lite / riskTier=low / sourceType=human-ad-hoc。包级 diff base ref = `288f1111ac4e62fb2667bfa09e8935d7a845ec67`。本件供 supervisor 机械闸复核；low 风险、闸全绿，不预期 ESCALATE。
> test-scope-final 清单落盘路径（一行）：`delivery/taskpackages/261212-ops-alert-coverage/test-scope-final.txt`（final 影响面圈定清单；detect_changes〔per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用，正常圈定，impacted_total=1〕+ 种子合成，6 件）。

## Change Size
- Files changed:
  - `server/deploy/openclaw-patch/ops_alert_gate.py`（M，+83/−9）
  - `server/deploy/README.md`（M，+23/−1）
  - `server/acceptance/test_ops_alert_coverage.acceptance.py`（A，489 行，冻结件 OAC-A1..A5）
  - `server/tests/test_ops_alert_gate_units.py`（A，211 行，17 条单测）
  - `delivery/workstreams/tech-debt-reduction/{progress.md,task_plan.md}`（簿记 append）
  - `delivery/taskpackages/261212-ops-alert-coverage/{plan.md, taskpackage.json, launch-card.md, input-brief.md, pod-events.jsonl, verify-runs.jsonl, verifier-evidence/**, test-scope-final.txt, docs-delta.md, review-packet.md}`（包目录制品）
- Net diff: 实现面 +106/−10（`ops_alert_gate.py` + README）；测试面 +700 行（新件）；簿记面 append-only。
- Scope: 服务端运维告警闸消费面扩展（新增 `engine-patch.json` / `tts-probe-alibl.json` 两来源）+ README 语义节 + 冻结验收 / 单测。零 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`.claude/**`、`firmware/**` 改动；`ops-alert.trigger.js` 与 `manifest.yaml` 零 diff。
- Split recommendation: 不拆——additive 两来源接入是同语义的一个内聚单元（实现 + 冻结验收 + 单测 + 文档同步），无可独立交付的子面。

## Verification Evidence
- Structural gates（final r2，`verifier-evidence/rounds/r2.json`，`ok:true`、`observedGateExit=0` 十闸全绿）：taskpackage-required / change-manifest（manifestSize=6，对账 4 面对账面全在清单内）/ firmware-build（lite 包 scoped 后置、final 实跑 pass）/ contract-lint / acceptance-coverage / mutation-check（无 DB/落库面，声明跳过）/ docs-sync / security / unit / acceptance。
- Acceptance/unit：
  - acceptance gate **42 passed / 2 deselected**（3 个 acceptance 冻结件：OAC-A1..A5 5/5、DOB-A9/A10 must-stay-green、cron trigger 门禁冻结件）。
  - unit gate **80 passed / 2 deselected / 2 subtests passed**（= 单测 38〔gate 17 + cron 7 + schedule-health 14〕+ acceptance 冻结件 42 因 PY_TEST_RE 同匹配再跑）。
  - 全量 acceptance 离线基线 **574 passed / 9 deselected / 45 subtests passed / 1 warning**（相对已知红底 569 新增 5 条 OAC，零新增红）。
  - scoped r1 绿（`verifier-evidence/rounds/r1.json`，`observedGateExit=0`）；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- Security gate: `securityReviewRequired=false`，gate pass；本包只读状态件 + 写确认状态件，无 secret / 出网 / 权限变更。
- Mutation check: 声明跳过——交付物为纯只读告警判定器，行为断言用临时状态件 + 真跑子进程 + `compute` 纯函数单测覆盖，无适用变异算子面。
- Docs sync: `server/deploy/README.md` 告警闸四来源语义节（builder 补齐 + integrator 复核在场）；workstream 两件簿记 integrator 已落；`docs-delta.md` 声明契约/架构/需求零改动。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| （无 `minimal:` 标记） | — | — | no-trigger |

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| OPTIONAL | judgement-call | Correctness | `_engine_patch_alerts` 的「drift 但无 findings」整件指纹兜底用 `{"count": N}` 形态，与逐 finding 指纹形态不同：一旦状态件从「drift 无 findings」变为「drift 有 findings」，整件指纹让位给逐 finding 新指纹 → 会再 fire 一次（多推一次 QQ）。 | changed-code hunk `_engine_patch_alerts` 的 `if not alerts:` 兜底分支；heuristic = 状态迁移语义（形态异常 → 明细出现 = 新信息）。 | 无需动作；这是「宁可多报一次也不静默」的刻意取法，plan §2.2 已明确。若将来要求「明细出现不重复报」，另起小包加稳定整件指纹。 |
| NIT | judgement-call | Maintainability | `_tts_alibl_alerts` 文案硬编码中文+英文混排「（警告 warning，target=alibl）」，与 plan §2.2 文案逐字一致，但属文案常量内联、非配置化。 | changed-code hunk `_tts_alibl_alerts` 的 message 构造；heuristic = 文案内联（与既有 `_drift_alerts`/`_tts_alerts` 同风格）。 | 无需动作；与既有两源文案写法同构，保持一致性优先。 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review
1. **Correctness**：两新来源判定与 plan §2.2 逐条对齐——`engine-patch.json` 仅 `status=="drift"` 告警、逐 finding 一枚 `engine:` 指纹、`drift_count` 取当前件值（非 int 退 findings 条数）、drift 但 findings 空时整件指纹兜底；`tts-probe-alibl.json` 仅 `state=="red"` 告警、`tts-alibl:` 指纹含 state+reason+consecutive_unknown；`ok`/`pending`/`unknown`/`green` 不告警。`compute()` 四来源合并后走既有去重，`engine_doc`/`alibl_doc` 缺省 None = 该来源无告警（fail-safe）。OAC-A1..A5 用临时 alerts 目录 + 真跑子进程覆盖退出码 / stdout 单行 JSON / 状态件往返，覆盖设计全部边界（含「deploy-drift 缺失而 engine drift 仍独立 fire」）。
2. **Test quality**：冻结件为行为级（真跑子进程 + 状态往返 + 恢复清空），非 mock 断言；单测直调 `compute` 纯函数覆盖判定、指纹前缀、文案、四来源混合去重、fail-safe（None / 非 dict / findings 形态异常）。OAC-A4 不重写 DOB-A9 断言、引用其为 must-stay-green 护栏，避免两份冻结件对同一语义各写一套，强度合理。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff；stdout 单行 JSON `{fire, message?, state?}` 与退出码 0/2 语义不变；确认状态件路径与结构（`state.notified`）向后兼容、旧状态件无需迁移；不触 wire / 设备 / front。`ops-alert.trigger.js` 薄壳零改动（只透传 fire/message/state，无字段白名单或截断），`manifest.yaml` md5 登记零改动。
4. **Operability/security**：闸仍只读四份状态件、只写确认状态件、不发送消息、不调用 OpenClaw；四来源各管各的、互不压制，任一状态件缺失/非 JSON/形态异常只让该来源静默（不崩溃不误报）；env 口与既有同法（`KIDPAL_ENGINE_PATCH_JSON|FILE`、`KIDPAL_TTS_ALIBL_JSON|FILE`）。无 secret / 出网 / 权限面变更。
5. **Maintainability/simplicity**：新增两个纯函数与既有 `_drift_alerts` / `_tts_alerts` 同构，`compute()` 以带默认值的新参向后兼容扩展（既有调用方零改），deletion test = 删掉这两个函数则对应来源告警复杂度直接消失（叶节点、非转移型），深模组判断成立、无空壳抽象。改动局部、无过早抽象、无重复实现（两新来源各一函数、各自独立判定）。

## Residual Risk
- Known limitation: 状态件新鲜度不在本包范围——`engine-patch.json` 每日 04:17 与部署时刷新、`tts-probe-alibl.json` 每 6 小时刷新；问题恢复后到下一次刷新前状态件仍红，但指纹已记入 notified 不会重复推送。message 逐 finding 拼接、多 finding 时较长但有界，不设截断。
- Follow-up recommended: 若需按 `checked_at` 年龄做陈旧判定，另起小包；「确认」语义沿用既有机制（已推送即记入 notified、无需人工回执、恢复后清除），如 human 的 ack 另有所指需另行裁定。
- Human decision needed: 无 blocking。**live 运维轮（OAC-L1/L2/L3）不在本包、由主线程合并后执行**——OAC-L3 一次带测试标识的真实 QQ 端到端投递 human 2026-12-12 已批准，演练后须立即恢复真实状态件并清理该指纹。
- decisionCoverage：无（sourceType=human-ad-hoc，无决策集；无 `landsIn: dropped` / `risk-accepted` 条目）。