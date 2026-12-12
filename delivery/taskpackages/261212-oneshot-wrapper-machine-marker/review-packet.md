# Review Packet — 261212-oneshot-wrapper-machine-marker

> integrator 合并门前审查包（2026-12-12）。rigor=lite / riskTier=medium / sourceType=arch-review。包级 diff base ref = `9dc8c89640b021b9637bda6401b28d9ab895711b`（立包提交，非 main）。本件供 supervisor 机械闸复核；闸全绿、改动面窄，不预期 ESCALATE。
> **test-scope-final 清单落盘路径（一行）**：`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/test-scope-final.txt`（final 影响面圈定清单；detect_changes〔per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用，**正常圈定**，changed_files=15 / seed_symbols=50 / impacted_total=15〕+ TaskPackage `impactedTestsSeed` 种子 + OMM-A7 must-stay-green 7 件 + 安全余量合成，9 件）。
> 设备轮证据：`none`——`deviceOutcome` 未触发（纯服务端 front 内部提示词包装，host 可离线全闭环、零固件消费面）。

## Change Size
- Files changed（实现 + 测试 + docs-sync，changeManifest manifestSize=8）：
  - `server/gateway/front/front_app.py`（M，+43/−5）——模块级常量 `_ONESHOT_MACHINE_MARKER` + 写侧防护 `_strip_oneshot_machine_marker`；两处一次性回合消息拼装并标记；两处回复侧剥标记
  - `server/acceptance/test_261022_memory_isolation.acceptance.py`（M，+29/−2）——K3 两包装常量与三处整条消息逐字相等断言随包装换代重锚（强度不变）
  - `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py`（A，526 行，冻结件 OMM-A1..A6 六个测试方法）
  - `docs/debt/tech/TECH-261026-oneshot-wrapper-prompt-derived-facts.md`（M，正文 append 方案 A 落代码段；status 维持 deferred）
  - `docs/debt/tech/INDEX.md`（无 change——debt-render 再生报「未变」）
  - `delivery/workstreams/tech-debt-reduction/{task_plan.md, progress.md}`（M，簿记 append）
  - `delivery/workstreams/device-memory-overhaul/progress.md`（M，簿记 append）
  - `delivery/taskpackages/261212-oneshot-wrapper-machine-marker/{taskpackage.json, plan.md, input-brief.md, launch-card.md, pod-events.jsonl, verify-runs.jsonl, verifier-evidence/**, test-scope-final.txt, docs-delta.md, review-packet.md}`（包目录制品）
- Net diff：实现面 +43/−5（单文件，无函数签名改动）；测试面 +526 行（新冻结件）+ 重锚 +29/−2；docs 面 append-only。
- Scope：服务端 front 两条一次性回合（忠实整理 / 卡壳引导）user 消息的机器指令显式标记 + 回复侧写侧剥离。**零** `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`firmware/**`、`server/deploy/**`、`.claude/**` diff（`git diff 9dc8c896 -- docs/architecture.md docs/requirements.md docs/contracts/` 为空）。
- Split recommendation：不拆——单文件实现 + 冻结验收 + 重锚 + docs-sync 是同语义（方案 A）的一个内聚单元，无可独立交付的子面。

## Verification Evidence
- 结构 / 功能十闸（final r3，`verifier-evidence/rounds/r3.json`，`ok:true`、`observedGateExit=0`）：taskpackage-required / change-manifest（manifestSize=8）/ **firmware-build（工具链可用、真编译 `ninja all` 通过）** / contract-lint / acceptance-coverage（OMM-A1..A7 全覆盖，suiteGates=[OMM-A7]）/ mutation-check（声明跳过）/ docs-sync / security / unit / acceptance，全绿。
- 圈定范围（final scoped）：
  - acceptance gate：serverAcceptanceFiles=7（.acceptance.py 7 件，scope 求交）——**101 passed / 3 deselected / 12 subtests passed**。
  - unit gate：structuralCollected=176（含 7 件 acceptance 因 `PY_TEST_RE` 同匹配 + 2 件单测）——**176 passed / 3 deselected / 15 subtests passed**。
- scoped r1 红→r2 绿：r1（`rounds/r1.json`）acceptance-coverage 缺 OMM-A6/A7 标记红（exit 1）；acceptance-author 补 OMM-A6 coverage 注记 + OMM-A7 显式 `suiteGate:true` 后 r2（`rounds/r2.json`）八闸绿（`ok:true`、`observedGateExit=0`）。
- 设计态红基线（acceptance-author 冻结实跑）：新件改前 5 failed / 1 passed（OMM-A1/A2/A3/A4 归档面红、A4 播报面红、A5 绿），memory_isolation K3 整串断言 1 条设计态红；全量离线基线 6 failed / 574 passed / 9 deselected / 45 subtests（6 红全为设计态红）。builder 相位实测新冻结件 6 passed、memory_isolation 12 passed / 3 deselected、全量 580 passed / 0 failed。
- `verifier-evidence-check.mjs --change-id 261212-oneshot-wrapper-machine-marker --phase final --round 3 --invocation-id fafdc593-bb81-4181-84cb-12af1e6f3e37` → **`{"ok":true,"factOk":true,"observedGateExit":0,"phase":"final","round":3}`**（exit 0）。
- Security gate：`securityReviewRequired=false`，gate pass；无 secret / 出网 / 权限面变更。
- Mutation check：声明跳过——标记的加入位置与回复侧防护都由冻结断言直接读两态结果（改前红、改后绿），OMM-A4 以含标记字面的桩回复作输入、断言播报与归档不含标记（正负向取证等价）；无 DB / 事件存储面，不另设变异算子。
- Docs sync：`docs/debt/tech/TECH-261026` 方案 A 落代码段（integrator append）+ debt-render 再生（未变）+ 两 workstream 三件簿记（integrator 已落）；`docs-delta.md` 列全四处规格过时面并指明去向（本包对两份 spec 零写权、零 diff）。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
（无 `minimal:` 标记）| — | — | no-trigger |

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | Correctness（写侧防护边界） | 引导回合回复「**仅含标记**」（剥离后空串）时，代码进入 `if reply:` 分支后 `cleaned_reply=""`，经 `_speak_to_engine_legs("")` 落到既有 `not text.strip()` 零注入守卫（不空播、不漏标记、不计为整条抑制）。此边界由实现路径推导 + 既有守卫保证，**无独立冻结断言**（OMM-A4 只覆盖含标记 + 干净正文的回复）。 | changed-code hunk `_story_guide_round` 的 `cleaned_reply = _strip_oneshot_machine_marker(reply)` + `_speak_to_engine_legs` 的 `if not isinstance(text,str) or not text.strip(): return 0`；heuristic = deletion test（去掉 `_strip` 则标记随前缀漏出，A4 会红）。 | 无需动作；空串落到既有零注入守卫，语义安全。若要钉死该边界，另起极小包补一条「仅含标记回复 → 零播报帧」断言（非本包 blocker）。 |
| NIT | judgement-call | Maintainability（标记字面双写） | 标记字面「【设备自动指令，不是孩子说的话】」在 `front_app.py`（生产常量）与两份冻结验收件（`K3_ONESHOT_MACHINE_MARKER` / `OMM_MARKER`）各写一份字面，非共享导入。 | changed-code hunk 常量定义 + 冻结件 `OMM_MARKER` / `K3_ONESHOT_MACHINE_MARKER`；heuristic = 冻结件独立判分（不从被测模块导入常量，防「改实现即改判据」的假绿）。 | 无需动作；这是刻意取法——冻结件字面独立于实现，正是其判别力来源（plan §3 明列「字面写在测试里、不从 front_app 导入」）。 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review
1. **Correctness**：`_ONESHOT_MACHINE_MARKER` 紧贴指令句之前、与指令句同行并入两处 user 消息（「只加不挪」：首行标签与素材逐字不动，指令句原文不改、仍在末尾，守 2026-10-24 修正案 R2）。写侧 `_strip_oneshot_machine_marker`（`str.replace`，无标记零改写、非 str 原样返回不抛）在整理回合「剥 fence → 切标题正文 → 落盘」链的同点先剥、在引导回合「截断 → 播报」之前先剥，两处均改在「消费」而非「生产」——标记不进孩子输出、内容不丢。OMM-A1 三重（整串相等 + count==1 + 前缀不含标记）钉死位置，A2 钉「同行且在前 / 尾段外零出现」，A3 钉素材含相似字面时不错切，A4 以含标记桩回复断言归档 title/text/落盘文件 + 播报帧均不含标记且干净内容仍在，A5 钉正常回复消费链不变，逐项对齐 plan §4。
2. **Test quality**：冻结件为行为级（离线装载 front_app + provider 单源 spy + urlopen SSE 桩真跑两回合，断言实际出站 payload 与归档/播报产物），非 mock 断言；标记字面/期望包装字面写在测试内、不导入实现（独立判分）。OMM-A6 不重复造——由重锚后的 memory_isolation `test_k3_e2_front_oneshot_payload_carries_device_user` 三处整条消息逐字相等断言 + `user=<device_id>` 断言承载；OMM-A7 以显式 `suiteGate:true` 走全量离线回归门（非逐条可测断言，类别正确）。重锚保持「整串 assertEqual」强度、未降级成「包含标记」。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff（NO_CONTRACT_CHANGE，architect-reviewer 四分类）；`user=<device_id>` 携带语义与设备 session 键族不变；不改函数签名（`_organize_and_archive` / `_story_guide_round` 签名与调用点零改，builder 图 inbound 复核：两函数生产调用方各一，唯一实参）；设备不感知该消息（只送 OpenClaw 不下发设备），零 wire。
4. **Operability/security**：无 secret / 出网 / 权限变更；写侧剥离在「播报 / 落盘」前完成，标记不会进入孩子可听/可见面；降级安全——非 str 入参原样返回不抛，空串落既有零注入守卫。日志 `truncated=true` 比较基线改为剥后文本（语义更准，无行为回退）。
5. **Maintainability/simplicity**：标记与剥离各为单一源（常量 + 一个纯函数），两处拼装与两处剥离都消费同一常量/函数，无内联字面量、无重复实现、无过早抽象；deletion test = 删掉 `_strip_oneshot_machine_marker` 则 A4 两面直接红（判别力真实）；改动局部（+43/−5），深模组判断成立、无空壳。

## Demo 对账（plan §4 六条验收要点 ↔ 离线证据 ↔ 一致性结论）

> workstream `device-memory-overhaul/roadmap.md` §③ 无本包条目，以 `plan.md` §1/§4 为等效效果段锚（taskpackage notes 已注记）。

| plan §4 要点 | 离线证据（测试函数 + 通过数） | 一致性结论 |
|---|---|---|
| 1. 机械可区分：出站 user 消息 = 常量头 + 素材逐字 + 常量尾；标记只在尾段、恰一次 | `test_omm_a1_machine_split_organize_and_guide`（1 passed，两回合各断言整串相等 + 标记 count==1 + 前缀不含标记） | 一致：改前无标记设计态红、改后绿，实现与验收口径逐字对齐 |
| 2. 非文末追加式：标记与指令句同行且在其前；指令句不在尾段以外 | `test_omm_a2_marker_inline_with_instruction_not_appended`（1 passed，末行 == 常量尾、标记在指令句前、指令句全消息 count==1、尾段外零出现） | 一致：排除「只在消息最后补一行标记」的表面修复 |
| 3. 素材含标记字面 / 整句指令时仍正确切分 | `test_omm_a3_material_with_similar_literals_still_cuts_correctly`（1 passed，素材含标记字面与整句指令两态、常量尾之前逐字等于「常量头 + 素材」） | 一致：素材相似字面不错切 |
| 4. 桩回复含标记字面时，引导播报与归档故事标题/正文都不含标记 | `test_omm_a4_story_output_excludes_marker` + `test_omm_a4_guide_broadcast_excludes_marker`（2 passed，归档 title/text/落盘文件 + 播报帧均 assertNotIn，且干净内容仍在、播报未整条抑制） | 一致：写侧防护「去掉标记、保留内容」正负向取证 |
| 5. 桩回复正常时整理仍成功归档、标题正文与桩回复一致（消费链未变） | `test_omm_a5_normal_reply_archives_unchanged`（1 passed，must-stay-green） | 一致：消费链零回退 |
| 6. 指令仍在 user 消息内；payload 仍带 `user=<device_id>` | 重锚后 `test_261022_memory_isolation::test_k3_e2_front_oneshot_payload_carries_device_user`（含 OMM-A6 coverage 注记；整串相等断言 + `user` 断言）+ OMM-A1/A2/A3 亦断言指令句仍在 | 一致：两条历史约束不被推翻 |

- **离线不可证、归部署轮 §5 抽检**：整理 / 引导的**产出质量**（故事是否「首行标题 + 正文分段」、忠实、无聊天腔；引导语是否 ≤20 字）与 **deriver 是否真的停止把机器指令抽成过程性结论**——离线桩不产生 deriver 行为，只能线上抽检（plan §4 尾注 / §5）。本包不据此宣称方案 A 成效。

## 未覆盖面申报（覆盖断言 vs 设计面的差集，逐条一行）

| # | 差集（设计面 vs 已被覆盖面） | 现状 | 去向 |
|---|---|---|---|
| ① | live 产出质量 + deriver 是否停止派生过程性结论 | 离线桩不产生 deriver 行为、也不产生真实整理/引导文本；离线测试只证「指令句还在 / 位置还在 / 消费链没变 / 标记被去掉」 | **只能线上抽检**——plan §5，主线程部署轮（观察窗约 7 天，3–5 例真机 + deriver 正向对照） |
| ② | 「回复仅含标记」剥离后空串边界 | 无独立冻结断言；实现上引导回合落 `_speak_to_engine_legs` 的 `not text.strip()` 零注入守卫（不空播/不漏标记），整理回合落既有 `empty_body` 静默释放路径（`reply` 非空但剥后空 → empty_body，见 front_app 承重接缝 1） | 已在 review-packet Findings 记为 NIT（judgement-call），语义安全；如需钉死另起极小包补断言，非本包 blocker |
| ③ | 引导播报「截断 ↔ 去标记」的相对顺序 | OMM-A4 播报面用「标记在 `GUIDE_SPEECH_MAX_CHARS`(30) 之内」的桩回复覆盖（标记会随前缀漏出的面），但「标记跨截断边界」的组合只由「先剥后截」的代码顺序保证、无独立断言 | 顺序由 changed-code 结构保证（`cleaned_reply` 先算、再切片、再 `spoken=`），A4 桩已覆盖标记落在截断窗内的主路径；极端跨边界组合非 blocking，留根观察 |

**零缺口说明**：除上述三条外，plan §2/§4 的设计面（标记文本与位置、写侧剥离四目标面〔归档标题/正文/落盘文件/播报帧〕、素材相似字面不错切、消费链未变、两条历史约束）均已被冻结断言覆盖，无第四类缺口。

## Residual Risk
- Known limitation：方案 A **可能无效**（human 已知情）——deriver 是语言模型，标记只提高正确归因概率、无机械保证；成效只能线上抽检（plan §6）。历史存量过程性结论不因本包消失，仍可能占画像窗口、经 `honcho_search_conclusions` 被召回；是否清理属主线程运维轮。
- Follow-up recommended：部署轮按 plan §5 执行（基线取数 → 3–5 例真机含一次卡壳引导 → 产出质量核对「不过即回滚」→ deriver 正向对照 → 观察窗约 7 天判定三种结果）；通过后把证据追加回 `TECH-261026` 并翻 closed，不通过回 human 选剩余路径。
- Human decision needed：无 blocking。**live 抽检不在本包、由主线程合并后部署轮执行**；本包不翻 debt closed（合并 ≠ 部署，live 门只认 live 证据）。
- decisionCoverage（`landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头）：
  - D5: 不清理已入库的过程性结论存量（数据删除，属主线程运维轮） — `landsIn: dropped` — reason: `risk-accepted` — human 接受依据：删数据会使包风险等级升级、且本就是主线程运维动作，不属代码修复（TaskPackage `decisionCoverage` D5；human 2026-12-12 同批确认）。

## 设备轮证据
`none` —— `deviceOutcome` 未触发（纯服务端 host 可测、零固件消费面）。

---

**合并门状态**：本包实现与离线验收全绿、final r3 fact 承重有效（`ok:true`、`observedGateExit=0`、`factOk=true`）；已 commit 冻结于 `dev/pod-m2`，**未 push / 未合并**。等 planner 跑 `supervisor-verdict-gate.mjs` 机械闸与 `pre-merge-escalation-gate.mjs` 前置升级闸。