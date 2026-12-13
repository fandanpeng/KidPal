# Review Packet

> 包：`261213-qqbot-ask-user-question-patch`（tech-debt-reduction 工作流 W3 项 13 子项；rigor=lite / riskTier=medium / sourceType=regression）。
> base ref = `72f6c0ee26a317402cf36fc5bd4317a894e95df5`（启动卡提交；常驻分支 `dev/pool-channel`）。风险档 = medium（无安全轴、无真库、无迁移、无接口契约决策）。

## Change Size

- Files changed: 实现/测试面 10 件（新增 `server/deploy/261213-qqbot-ask-user-question-patch/` 四件——声明工件 + apply / rollback / 核验三脚本；新增冻结验收 `server/acceptance/test_261213_qqbot_ask_user_question_patch.acceptance.py`；改 `server/deploy/manifest.yaml`、`server/deploy/verify-deploy.sh`、`server/deploy/README.md`、`server/deploy/openclaw-patch/DEPLOY-RUNBOOK.md`、`server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md`）；另 docs-sync 面 `docs/debt/tech/TECH-261030-qqbot-ask-user-block.md` 追加一段；delivery 簿记（任务包目录制品、`current/` 投影、workstream task_plan/progress）。
- Net diff: server 实现面 **+2026 / −1**（新增声明 19、apply 371、rollback 200、核验 260、冻结验收 1076；README +49、manifest +24、DEPLOY-RUNBOOK +7、verify-deploy +19、SKILL +1/−1）；docs 债务条目 +8（append）。
- Scope: OpenClaw 托管第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 部署副本 `dist/index.cjs` 的 ask_user 提问文字补丁工作台 + 部署清单 / 部署核验 / 说明文档 / 排障知识接线。零固件、零契约、零需求、零架构、零 `.claude/**`、零 `deploy.sh`、零 OpenClaw 本体 / `openclaw.json`、零告警闸脚本。
- Split recommendation: 不拆。补丁工作台、三脚本、四处接线与冻结验收同属「让提问文字在 QQ 插件侧被发送并被部署核验盯住」的单一闭环，拆开会留下互不闭合的半成品。

## Verification Evidence

- Structural gates: `taskpackage-required` pass、`change-manifest` pass、`contract-lint` pass（仅 1 条既有契约相对链接 warning，非本包引入）。
- Acceptance / unit（final r3，`--scope-file` 影响面圈定）：`unit` 闸 **288 passed / 5 deselected**（scope 19 件 = 17 验收 seam 件 + 2 单测；pytest 收集口径把 scope 内验收件一并纳入）；`acceptance` 闸 **258 passed / 5 deselected**（scope 17 件验收冻结件，含本包 QQP-A1..A10 全绿）。
- Security gate: pass（`securityReviewRequired=false`，本包无安全轴申报；声明工件经 A1 扫描无任何密钥字样）。
- Mutation check: pass（`mutationRequired=false`）。理由：补丁的每条分支（放行 / 拒绝 / 幂等 / 自动还原 / 回滚 / 核验五态）都由冻结验收对临时目录里的副本**真跑**并断言退出码与文件字节；QQP-A2 另断言「其余部分逐字节不变」，等价于对替换范围的负向取证；无 DB / 事件存储面。
- Docs sync: pass。README 应用 / 核验 / 回滚小节、DEPLOY-RUNBOOK §9、排障 SKILL 第 6 条、manifest 四条登记、verify-deploy 尾部段均已随实现落盘；`docs-delta.md` 记契约 / 需求面零漂移（`none`），架构文档三处追平面逐条列全并指明实现追平通道（`docs/architecture.md` §5.1 / §5.3.3 / §8.1）。
- Firmware-build: pass（真编译 `build-pass`，63.5s，工具链可用）。
- Bearing fact: final round 3 · `invocationId=ccb40fc2-a9c6-48da-b405-eb85df15cd2a` · `observedGateExit=0` · `ok:true` · 证据 `delivery/taskpackages/261213-qqbot-ask-user-question-patch/verifier-evidence/rounds/r3.json`；`verifier-evidence-check.mjs --phase final --round 3` → `factOk=true`。总耗时 4m10s。
- **test-scope 清单落盘路径**：`delivery/taskpackages/261213-qqbot-ask-user-question-patch/test-scope-final.txt`（19 件；detect_changes 经 `C-AI-KidPal-pod-channel` 图索引可用、圈定正常，impacted_total=9 全为 builtins / 同名方法噪声——本包为脚本面 + 文档接线，图无真实调用者；真实共享 seam = `manifest.yaml` 与 `verify-deploy.sh`，scope 取直读这两处的验收件 + 同 seam 单测）。
- Structural / suiteGates 豁免枚举：`acceptance-coverage` 输出 `structural:[]`、`suiteGates:[]`（本包 10 条验收全部落到可断言测试，无豁免条目、无人读确认项）。

## 演示对账行（本包目标 ↔ 演示证据）

| 任务包目标（story / acceptance） | 演示证据（对临时目录里的插件副本真跑三脚本） | 一致性结论 |
|---|---|---|
| 声明工件在位、schema 齐、哈希钉线上值、零密钥（QQP-A1） | `test_qqp_a1_declaration_present_and_schema`：直读声明并断言必需键 / package / 版本 / 64 位哈希 == 线上值 / rollback 脚本在位 / 无密钥字样 | 一致 |
| 补丁结果逐字节精确、其余不变、预检零写（QQP-A2） | `test_qqp_a2_apply_transforms_only_target_region`：dry-run 零写零备份零标记；正式 apply 产物 == 原件 `replace(original, patched)`，替换块恰一次、原始块零次、标记在场、建备份、写标记 | 一致（行为级真跑 + 负向逐字节） |
| 补丁后分支行为：提问→文字投递并登记，非提问→只转发附件（QQP-A3） | `test_qqp_a3_patched_branch_behavior`：把 PATCHED_BLOCK 包进自含 JS 模块，用真实 `node` 跑两种输入，断言 deliverReply / deliveredTexts / forwardMedia 与日志 | 一致（`node` 真执行补丁后代码） |
| 重复执行幂等（QQP-A4） | `test_qqp_a4_second_apply_idempotent`：二次 apply rc 0、文件逐字节不变、零新增备份、标记保留 | 一致 |
| 版本 / 哈希不符拒绝、零写零备份（QQP-A5） | `test_qqp_a5_version_or_hash_mismatch_exit3`：版本 2.0.4 与错哈希两子场景均 rc 3、文件不变、无备份无标记 | 一致 |
| 定位 0 个 / 2 个均拒绝零写（QQP-A6） | `test_qqp_a6_locate_ambiguity_refused`：空 root 与双插件两场景均 rc 3、文件不变、无标记 | 一致 |
| 语法检查失败自动还原（QQP-A7） | `test_qqp_a7_syntax_fail_restores_original`：注入总是失败的语法桩，rc 1、文件回到原始字节、无标记 | 一致 |
| 回滚 dry-run 零写 / 正式还原 + 删标记（QQP-A8） | `test_qqp_a8_rollback_dry_run_then_restore`：先 apply 造补丁态；dry-run 文件仍补丁态、标记在；正式回滚还原原始字节并删标记 | 一致 |
| 核验五态各对应退出码与状态件（QQP-A9） | `test_qqp_a9_check_five_verdicts`：normal / not_applied / patch_lost / version_changed / locate_ambiguity 五场景断言 rc 与状态件 verdict/drift | 一致 |
| 接线：manifest 四条 + verify-deploy 调用 + 无网络合成（QQP-A10） | `test_qqp_a10_wiring`：解析 manifest 四条（owner/verify/restart/dst/源存在）、verify-deploy 尾部调用 + `VERIFY_RC=1` + `--no-alerts` + 位于最终 exit 前 + 无网络合成 token | 一致 |
| **线上 QQ 效果：家长收到提问文字、回复即答案、助手继续**（plan §4） | **未覆盖**——本包演示证据仅证明脚本对临时副本的行为正确，未证明网关加载被改动插件后 QQ 侧的真实投递 | **未覆盖，去向 = 主线程部署轮**（`QQP-X5`）：部署铺放 → 预检 → 应用前手工 `node --check` → apply → 重启网关 → QQ 上验证；证据落包目录，通过后翻 debt `closed` |

结论：离线演示证据与本包目的在「脚本行为 + 部署接线」轴逐条对应、方向一致；**线上 QQ 效果尚未验证，不伪造为已解决**，已如实列为未覆盖面并指明去向。

## 未覆盖面申报（对照 `acceptance[]` 与 plan §4）

| 性质 | 现状 | 去向 |
|---|---|---|
| 线上 QQ 投递效果（家长几秒内收到提问文字、回复即被认领为答案、助手继续完成任务、普通对话回归） | 未执行——只能部署后在 QQ 上验证，loop 内不做 | 主线程部署轮（`QQP-X5`），证据落本包 `live-evidence` 类记录后翻 debt `closed` |
| 网关对「被改动过的插件文件」是否照常加载 | 未证——OpenClaw 2026.8.1 dist 未检索到完整性校验，但检索不等于证伪 | 线上观测项（plan §6）；部署后按 `DEPLOY-RUNBOOK` §9 核对插件已加载 |
| 在真实线上插件文件（非 fixture 副本）上执行 apply / rollback | 未执行——loop 不自行上 ECS | 主线程部署轮 |
| `node --check` 对真实线上整份打包文件的可解析性 | 未执行——离线只用合成夹具与 stub | 部署前**手工步骤**（README 应用顺序第 2 步，planner 裁决：预检不改写、不执行语法检查，故人先手工跑） |
| 流式回复开启时补丁失效的情形 | 未覆盖——在工具类分支之前有流式收尾拦截，线上该账号未开流式 | 明确接受不覆盖（plan §6）；开启流式前需重评 |
| server 全量离线基线（`QQP-X1` 的「pass 数不降」） | 本轮 final 走 `--scope-file` 圈定（288 + 258），非全量；builder 实现阶段已实跑全量 594 passed 作 must-stay-green 锚 | 已由 builder 全量实跑背书 + 本包纯新增文件（不删改既有测试）；如需主线程可对 `server/acceptance server/tests` 全量复跑补证 |
| 变异取证 | 未做——`mutationRequired=false` | 已声明理由：每分支由冻结验收真跑 + A2 负向逐字节，无 DB/事件存储面 |

零缺口项：`acceptance[]` QQP-A1..A10 全部有对应测试函数且 final 绿；不存在「有验收但未跑」的可断言缺口。

## Simplification Debt

changed code 内无 `minimal:` 标记。

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| `apply_qqbot_ask_user_patch.py:54` / `qqbot_patch_check.py:36` | `ORIGINAL_BLOCK` / `PATCHED_BLOCK` / `MARKER` 三个常量在 apply 与 check 各存一份（冻结验收里也有第三份，属有意夹具） | 两脚本在 ECS 独立铺放、需自包含；抽共享模块要新增第四个部署文件并把声明与代码块耦合 | no-trigger（若出现第二个第三方面向 dist 补丁复用同一工作台形态，再抽声明驱动的共享常量模块；验收 QQP-A9 normal 已机械防两处常量漂移） |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | Robustness | apply 第 ⑧ 步写已应用标记（`_write_json`）在补丁与语法检查之后；若该写盘抛错，`main` 兜底返回 2，但插件文件已处于补丁态、标记未落盘 | changed-code hunk `apply_qqbot_ask_user_patch.py:351-366` + 异常兜底 `:220-224`；robustness 启发式（deletion test：此路径非半成品——文件已完整打过补丁且语法检查通过） | 非必须。当前后果可自愈：重跑 apply 命中幂等 SKIP 退出 0，核验按标记串判 normal、回滚凭备份可用；后续可包一层更清晰的失败文案或恢复 |
| OPTIONAL | judgement-call | Correctness（边界） | 核验脚本的 `normal` 判据只验「标记串在场 + 替换块恰一次 + 原始块零次」，不比对已应用标记里记录的 `patched_sha256`；补丁块以外的文件其它部分被改动时不会判漂移 | changed-code hunk `qqbot_patch_check.py:154-160`；plan §2.1 明定 normal = 这三条，故属按 plan 实现的有界限制 | 非必须。若需整文件完整性，可后续把 check 的 normal 分支加一条与已应用标记 `patched_sha256` 的比对；当前记录值已在标记中，改动局部 |
| NIT | judgement-call | Test hygiene | 冻结验收里 `_ok_node_stub` / `_fail_node_stub` 用 `tempfile.mkdtemp` 起 stub 目录但未清理，多次运行会残留临时目录 | changed-code hunk `test_...acceptance.py:502 / :807 / :887`；测试卫生启发式 | 非必须（冻结件不由本包改）。后续验收修订可改为用 `TemporaryDirectory` 托管 stub 目录 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review

1. **Correctness**：QQP-A1..A10 逐条满足。apply 执行顺序（定位 → 幂等预检 → 版本/哈希闸 → 锚点闸 → 备份 → 原子替换保留权限 → `node --check` 失败还原 → 写标记）与 plan §2.1 一致；核验五态与 plan §2.1「如何发现补丁丢失」逐条对照一致；回滚取最新备份还原并删标记。
2. **Test quality**：行为级非源文本——apply / rollback / check 三脚本在临时目录副本上真跑、断言退出码与文件字节结果；A3 用真实 `node` 执行补丁后分支；夹具自含（零网络、零真实 `/opt/kidpal` / `/root/.openclaw` 写入，`node` 缺则 A3 skip）；A2 负向逐字节。变异闸按声明跳过并附理由（每分支已由真跑覆盖）。
3. **Contract / boundary safety**：`docs/contracts/**`、`docs/requirements.md`、`docs/architecture.md` 零改动（`NO_CONTRACT_CHANGE`）；`deploy.sh`、OpenClaw 本体 / `openclaw.json`、告警闸脚本零改动；新增段未引入网络合成调用（保留既有 DOB-A2 约束）。
4. **Operability / security**：fail-closed——定位歧义 / 版本不符 / 哈希不符 / 锚点不符均 exit 3 零写入零备份；写前备份 + 原子替换 + 保留权限；语法检查失败自动还原；部署前核验调用透传 `--no-alerts` 不写状态件；声明工件零密钥（A1 扫描）；`--node-bin` 注入桩仅测试用。残余：网关是否照常加载改动插件为线上观测项。
5. **Maintainability / simplicity**：改动局部、三脚本仅标准库、Python 3.6-safe；两处小限制与一处测试卫生见 Findings（均 NIT/OPTIONAL，不阻塞）；常量重复有验收机械防漂移。

## Residual Risk

- **Known limitation ①（plan §2.1 边界）**：核验脚本只验补丁区块形态与版本，不比对整文件哈希；补丁块以外被别的改动修改不会判漂移（见 Findings OPTIONAL）。补丁目标核验的定位是「发现补丁丢失/被覆盖」，非整文件完整性。
- **Known limitation ②（live 门）**：线上 QQ 效果、真实插件文件上的 apply、网关加载改动插件后的行为均未在 loop 内验证，归主线程部署轮（见未覆盖面申报）。
- **Known limitation ③（plan §6）**：家长账号若开启流式回复，提问可能在流式收尾拦截处仍被吞；本包不覆盖该组合。
- **上线注意（运维顺序，非残余缺陷）**：部署铺放四个工作台文件后，人先在部署窗口跑 apply `--dry-run`，再**手工**对目标插件文件跑一次 `node --check`（预检不代劳），然后正式 apply、选窗口重启 `openclaw-gateway`；插件升级会覆盖 `dist/index.cjs`、补丁随之丢失，升级后先跑核验脚本判漂移再决定重打或回滚。
- **Follow-up recommended**：架构文档三处追平（`docs/architecture.md` §5.1 / §5.3.3 / §8.1）由后续 `/arch-change` 实现追平通道照 `docs-delta.md` 改；本 Pod 对 spec 面零写权。
- **Human decision needed**：合并门侧无（本包无 BLOCKING、无安全轴、无契约/边界裁决）。部署轮的线上应用、网关重启与 QQ 验证本身即人工动作（plan §4），不属合并门槛。
- **decisionCoverage 中 `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：无（本包 `decisionCoverage` 为空）。