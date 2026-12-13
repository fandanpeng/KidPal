# Review Packet

> 包：`261213-qqbot-ask-user-answer-bypass-patch`（tech-debt-reduction 工作流 W3 项 13 子项·第二版；rigor=lite / riskTier=medium / sourceType=regression）。
> base ref = HEAD `5ccbeb83`（前序包冻结验收改写为第二版契约的提交；常驻分支 `dev/pool-channel`）。风险档 = medium（无安全轴、无真库、无迁移、无接口契约决策；零 wire、零固件）。

## Change Size

- 非证据 diff（工作树未提交，6 件）：`server/deploy/261213-qqbot-ask-user-question-patch/` 四件原地演进（apply +185/−61、声明 +2/−1、核验 +108/−37、回滚只改说明 +12/−3）+ `server/deploy/README.md` 补丁小节改写为两版演进 +57/−28 + 排障 `qqbot-reply-diagnosis` SKILL.md 第 6 条 +1/−1。合计 **+365 / −131**。
- 冻结验收：`server/acceptance/test_261213_qqbot_ask_user_question_patch.acceptance.py` 已被 acceptance-author 在 HEAD `5ccbeb83` 原地改写为第二版契约（QQB-A1..A10，1441 行，文件名不变），本包不再改它。
- docs-sync / 簿记：`docs/debt/tech/TECH-261030-qqbot-ask-user-block.md` 追加第二版入库段（+9 行 append）；`delivery/workstreams/tech-debt-reduction/{task_plan.md,progress.md}` 各追加一段（append-only）；任务包目录 `docs-delta.md` / `test-scope-final.txt` / `review-packet.md` / `verifier-evidence/` / `verify-runs.jsonl` / `verdict.json` / `verification.json` 及 `current/` 投影。
- Scope: OpenClaw 托管第三方 QQ 插件 `@tencent-connect/openclaw-qqbot` 2.0.3 部署副本 `dist/index.cjs` 的第二版补丁工作台（叠加在第一版之上的回答放行）+ 部署说明两版演进 + 排障知识接线。零固件、零契约、零需求、零架构、零 `.claude/**`、零 `deploy.sh`、零 `verify-deploy.sh`、零 `manifest.yaml`、零 OpenClaw 本体 / `openclaw.json`、零告警闸脚本。
- Split recommendation: 不拆。第二版是叠加在第一版之上的同一条链路（提问送达 + 回答认领），与第一版共用同一个工作台目录、同一份声明与同一套核验；拆开会留下互不闭合的半成品，且并排新建第二套工作台会让第一版核验脚本误判第二版文件漂移。

## Verification Evidence

- Structural gates: `taskpackage-required` pass、`change-manifest` pass（对账面改动全部在 changeManifest 内，reconciledFaceCount=6）、`contract-lint` pass（仅 1 条既有契约相对链接 warning，非本包引入）。
- Acceptance / unit（final r2，`--scope-file` 影响面圈定）：`unit` 闸 **288 passed / 5 deselected**（104.31s；scope 19 件 = 17 验收 seam 件 + 2 单测，pytest 收集口径把 scope 内验收件一并纳入）；`acceptance` 闸 **258 passed / 5 deselected**（77.88s；scope 17 件验收冻结件，含本包 QQB-A1..A10 全绿）。
- Security gate: pass（`securityReviewRequired=false`，本包无安全轴申报；声明工件零密钥）。
- Mutation check: pass（`mutationRequired=false`）。理由：补丁每条分支（三落点替换结果、三态输入识别、放行与登记行为、过期、幂等、自动还原、回滚、核验六种判定）都由冻结验收对临时目录里的副本与代码切片真跑并断言退出码、文件字节与运行时行为；放行分支的负向行为（无登记、非文字、过期、已消费）另有专门断言；无 DB / 事件存储面。
- Docs sync: pass。README 补丁小节已改写为两版演进（含「部署当天须在同一次操作里完成升级应用」）、排障 SKILL 第 6 条已补、声明 / apply / 核验脚本已原地演进；`docs-delta.md` 记契约 / 需求面零漂移（`none`），架构文档三处追平面写成为覆盖两版补丁的完整口径并指明并入第一版包的同一次实现追平（`/arch-change` 实现追平通道）。
- Firmware-build: pass（真编译 `build-pass`，工具链可用，8.7s 增量）。
- Bearing fact: final round 2 · `invocationId=acc8df76-f42e-4370-b325-9fb569882889` · `observedGateExit=0` · `ok:true` · 证据 `delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/verifier-evidence/rounds/r2.json`；`verifier-evidence-check.mjs --phase final --round 2 --invocation-id acc8df76-...` → `factOk=true`。总耗时 3m17s。
- **test-scope 清单落盘路径**：`delivery/taskpackages/261213-qqbot-ask-user-answer-bypass-patch/test-scope-final.txt`（19 件）。圈定依据：detect_changes（project=`C-AI-KidPal-pod-channel`, since=HEAD）changed_files=10、seed_symbols=0、impacted_total=0——部署脚本与 delivery 制品不在图符号面，图无真实调用者（非误报，是零种子）；故按「哪些验收件 / 单测直接读取本包改动的共享文件」起步圈定——读补丁工作台目录 / `server/deploy/README.md` / `server/deploy/manifest.yaml` / `server/deploy/verify-deploy.sh` 的验收件并集 = 17 件验收 + 2 件部署单测，图结果作补充（无新增）。三分法判定：索引在册、detect_changes 可用，正常圈定（非降级）。
- Structural / suiteGates 豁免枚举：`acceptance-coverage` 输出 `structural:[]`、`suiteGates:[]`（10 条验收全部落到可断言测试，无豁免条目、无人读确认项）。

## 演示对账行（本包目标 ↔ 演示证据）

| 任务包目标（story / acceptance） | 演示证据（对临时目录里的插件副本与代码切片真跑三脚本） | 一致性结论 |
|---|---|---|
| 声明在位、schema 齐、patch_level=2、零密钥（QQB-A1） | `test_qqb_a1_declaration_present_and_schema_v2`：直读声明断言必需键 / package / 版本 / patch_level / 原始哈希 / 无密钥字样 | 一致 |
| 全新应用逐字节精确、其余不变（QQB-A2） | `test_qqb_a2_fresh_apply_byte_exact`：对含原始四行块与三个第二版锚点的副本 apply，产物 == 原件「第一版块替换 + 三落点插入」的逐字节结果；三插入块各一次、原始块零次、其余逐字节不变 | 一致（行为级真跑 + 负向逐字节） |
| 从第一版升级（QQB-A3） | `test_qqb_a3_upgrade_from_v1`：对第一版形态副本 apply，产物与全新应用逐字节相同；备份=执行前第一版内容；反向替换哈希不符时拒绝 | 一致 |
| 放行分支行为（QQB-A4） | `test_qqb_a4_bypass_branch_behavior`：用真实 `node` 跑补丁后并发保护切片——有登记+文字立即放行且不清缓冲 / 无登记照常缓冲 / 非文字不消费登记 / 过期清除并缓冲 / 消费后恢复缓冲 / 不忙时登记不被触碰 | 一致（`node` 真执行补丁后代码，正负向） |
| 登记分支行为（QQB-A5） | `test_qqb_a5_registration_branch_behavior`：提问放行投递后映射出现会话键、过期 ≈ 当前+180s；私聊 `c2c:<id>` / 群聊 `group:<id>` 与并发保护键同形；`parseTarget` 抛错不中断投递 | 一致（`node` 真执行 + 容错） |
| 重复执行幂等（QQB-A6） | `test_qqb_a6_second_apply_idempotent`：第二版在位二次 apply rc 0、文件逐字节不变、零新增备份 | 一致 |
| 拒绝路径（QQB-A7） | `test_qqb_a7_refusal_paths`：版本不符 / 原始哈希不符 / 三锚点不是各恰一次，均 rc 3、文件不变、零备份零标记 | 一致 |
| 语法检查失败自动还原（QQB-A8） | `test_qqb_a8_syntax_fail_restores`：注入总是失败的语法桩，文件回到执行前内容（升级场景回到第一版）、rc 1、不写标记 | 一致 |
| 回滚（QQB-A9） | `test_qqb_a9_rollback`：预演零写；正式还原最新备份并删标记；`--backup` 指向原始备份一步回原始 | 一致 |
| 核验判定 + 部署接线（QQB-A10） | `test_qqb_a10_check_verdicts_and_wiring`：normal / not_applied / 只含第一版 drift / 补丁丢失 drift / 版本变化 drift / 定位零个两个 drift 各断言 rc 与状态件；manifest 四条 + verify-deploy 尾部调用（VERIFY_RC=1 / --no-alerts / 位于最终 exit 前）+ 无网络合成调用 | 一致 |
| **线上 QQ 效果：回复几秒内被网关认领、助手继续**（plan §4） | **未覆盖**——演示证据只证明脚本对临时目录里的合成副本与代码切片行为正确，未证明部署后在 QQ 上回复真被网关认领 | **未覆盖，去向 = 主线程部署轮**（`QQB-X5`）：部署 → 预检 → 手工 `node --check` → apply → 重启网关 → 重跑核验 → QQ 上验证；证据落包目录，通过后翻 debt `closed` |

**演示证据与本包目的的一致性结论**：离线演示证据在「脚本行为 + 部署接线」轴与本包目的逐条对应、方向一致（第一版让提问送达的行为由前序包沿用、第二版让回答被认领的行为由 QQB-A4/A5 在 `node` 真执行下正向与负向断言）；**线上 QQ 效果尚未验证，不伪造为已解决**，已如实列为未覆盖面并指明去向（主线程部署轮 / `QQB-X5`）。

## 未被验收断言覆盖的设计面清单（逐条）

| # | 未覆盖的设计面 | 现状 | 去向 / 说明 |
|---|---|---|---|
| 1 | 网关收到放行的回复后是否一定走认领（`claimPendingAgentQuestionAnswer`） | 未证——放行只保证「回复及时到达网关」，认领逻辑在网关里，按代码阅读判断会认领，但未线上实测 | 线上观测项（plan §6）；主线程部署轮 QQ 实测确认 |
| 2 | 同一会话两条入站处理并发进行的副作用（提问那一轮仍挂着，回答又开一条新处理链） | 未证——本补丁有意引入；与插件自带 `/stop` 紧急分支同构，但提问频率更高；后置中间件若按会话维护「正在输入」/流式/去抖状态可能短暂交错 | 线上观测项（plan §6）；出异常时回滚 |
| 3 | 群聊会话键的形态（`group:<id>`） | 未证——私聊 `c2c:…` 有线上日志旁证，群聊按代码阅读成立；冻结验收只在 `node` 切片断言 `parseTarget` 对 `qqbot:group:<id>` 的解析与并发保护键同形 | 线上观测项；部署轮可行时补一次群聊提问验证（plan §4 第 7 条） |
| 4 | 在真实线上插件文件（非 fixture 副本）上执行 apply / rollback | 未执行——loop 不自行上 ECS | 主线程部署轮 |
| 5 | `node --check` 对真实线上整份打包文件的可解析性 | 未执行——离线只用合成夹具与 stub | 部署前**手工步骤**（README 应用顺序第 2 步） |
| 6 | `parseTarget` 在投递回调处可引用、其 scope 取值与并发保护键一致（两个未实证点） | 部分覆盖——冻结验收在切片里断言引用与键形，但切片是对线上摘录的转写、线上文件才是权威 | plan §6 / 保真度申报；登记已包 try/catch，最坏退回现状 |
| 7 | 提问被别的途径回答 / 取消 / 超时结束时插件记录不被主动清除（残留登记最多 180s 内放行一条消息） | 有意接受——用 180s 时间上界兜底，不另加第四落点 | plan §2.2 / §5；有界、接受 |
| 8 | server 全量离线基线（`QQB-X1` 的「pass 数不降」） | 本轮 final 走 `--scope-file` 圈定（288 + 258），非全量；builder 实现阶段已实跑全量 604 passed 作 must-stay-green 锚 | 已由 builder 全量实跑背书 + acceptance 文件已在 HEAD 提交；如需主线程可对 `server` 全量复跑补证 |
| 9 | 变异取证 | 未做——`mutationRequired=false` | 已声明理由：每分支由冻结验收真跑 + A2/A3 负向逐字节，无 DB/事件存储面 |

零缺口项：`acceptance[]` QQB-A1..A10 全部有对应测试函数且 final 绿；不存在「有验收但未跑」的可断言缺口。

## Simplification Debt

changed code 内无 `minimal:` 标记。

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| `apply_qqbot_ask_user_patch.py:72` / `qqbot_patch_check.py:43` | `ORIGINAL_BLOCK` / `PATCHED_BLOCK` / `LOG_LINE` / `INSERT_A..C` 常量在 apply 与 check 各存一份（冻结验收里也有，属有意夹具） | 两脚本在 ECS 独立铺放、需自包含；抽共享模块要新增部署文件并把声明与代码块耦合 | no-trigger（若出现第二个第三方面向 dist 补丁复用同一工作台形态，再抽声明驱动的共享常量模块；验收 QQB-A6 normal / 幂等已机械防两处常量漂移） |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| OPTIONAL | judgement-call | Correctness（边界） | 核验脚本的 `normal` 判据只验「三个插入块各恰一次 + 第一版日志行恰一次」，不比对已应用标记里记录的 `patched_sha256`；补丁块以外的文件其它部分被改动时不会判漂移 | changed-code hunk `qqbot_patch_check.py:212-217`；plan §2.3 明定 normal = 这三条，故属按 plan 实现的有界限制 | 非必须。若需整文件完整性，可后续把 check 的 normal 分支加一条与已应用标记 `patched_sha256` 的比对；当前记录值已在标记中，改动局部 |
| NIT | judgement-call | Robustness | apply 第 ⑧ 步写已应用标记在补丁与语法检查之后；若该写盘抛错，`main` 兜底返回 2，但插件文件已处于第二版补丁态、标记未落盘 | changed-code hunk `apply_qqbot_ask_user_patch.py:472-491` + 异常兜底 `:316-318`；robustness 启发式（deletion test：此路径非半成品——文件已完整打过补丁且语法检查通过） | 非必须。当前后果可自愈：重跑 apply 命中幂等 SKIP 退出 0，核验按形态判 normal、回滚凭备份可用；后续可包一层更清晰的失败文案或恢复 |
| NIT | judgement-call | Test hygiene | 冻结验收里 `_ok_node_stub` / `_fail_node_stub` 用 `tempfile.mkdtemp` 起 stub 目录但未清理，多次运行会残留临时目录 | changed-code hunk `test_...acceptance.py:640 / :710 / :777 / :938 / :1042 / :1085 / :1136 / :1190 / :1264`；测试卫生启发式 | 非必须（冻结件不由本包改）。后续验收修订可改为用 `TemporaryDirectory` 托管 stub 目录 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review

1. **Correctness**：QQB-A1..A10 逐条满足。apply 执行顺序（定位 → 版本闸 → 三态识别 → 锚点闸 → 备份 → 三落点原子替换保留权限 → `node --check` 失败还原 → 写 patch_level 标记）与 plan §2.3 一致；升级路径以「六行块反向替换回四行块后整文件哈希 == 原始哈希」钉住整个文件而不只是代码块；核验「只含第一版 → drift」与 plan §2.3 有意判定一致；回滚两级（缺省退回第一版、`--backup` 一步回原始）与 plan 一致。
2. **Test quality**：行为级非源文本——apply / rollback / check 三脚本在临时目录副本上真跑、断言退出码与文件字节；A4/A5 用真实 `node` 执行补丁后并发保护切片与投递回调，正向行为与负向（无登记 / 非文字 / 过期 / 已消费）都断言；夹具对线上摘录逐字转写并在文件头申报保真度限制（线上文件才是权威）；A2/A3 负向逐字节。变异闸按声明跳过并附理由（每分支已由真跑覆盖）。
3. **Contract / boundary safety**：`docs/contracts/**`、`docs/requirements.md`、`docs/architecture.md` 零改动（`NO_CONTRACT_CHANGE`）；`deploy.sh`、`verify-deploy.sh`、`manifest.yaml`、OpenClaw 本体 / `openclaw.json`、告警闸脚本零改动；新增段未引入网络合成调用（保留既有 DOB-A2 约束）。
4. **Operability / security**：fail-closed——定位歧义 / 版本不符 / 原始哈希不符 / 三态外形态 / 锚点不是各恰一次均 exit 3 零写入零备份；写前备份 + 原子替换 + 保留权限；语法检查失败自动还原到执行前（升级场景回到第一版）；部署前核验调用透传 `--no-alerts` 不写状态件；声明工件零密钥；`--node-bin` 注入桩仅测试用。核验「只含第一版判漂移」是有意的运维安全网（把只修一半的状态叫回来）。残余：网关是否照常加载改动插件、回复是否真被认领为线上观测项。
5. **Maintainability / simplicity**：改动局部、三脚本仅标准库、Python 3.6-safe；两处小限制与一处测试卫生见 Findings（均 NIT/OPTIONAL，不阻塞）；常量重复有验收（幂等 / normal）机械防漂移。

## Residual Risk

- **Known limitation ①（plan §2.3 边界）**：核验脚本只验补丁区块形态与版本，不比对整文件哈希；补丁块以外被别的改动修改不会判漂移（见 Findings OPTIONAL）。定位是「发现补丁丢失/被覆盖 / 只含第一版」，非整文件完整性。
- **Known limitation ②（live 门）**：线上 QQ 效果（回复几秒内被认领）、真实插件文件上的 apply / rollback、网关加载改动插件后的行为均未在 loop 内验证，归主线程部署轮（见未覆盖面申报）。
- **Known limitation ③（plan §6）**：放行后同一会话并发处理两条入站消息的副作用、残留登记 180s 内放行一条消息、群聊键无线上日志旁证、网关认领若仍不发生——均为线上观测项，都有回滚出口（缺省退回第一版 / `--backup` 回原始）。
- **上线注意（运维顺序，非残余缺陷）**：部署当天须在同一次操作里完成「部署 → 预检 → 手工 `node --check` → 应用 → 重启网关 → 重跑部署核验」——未升级前新版核验会报「只含第一版」漂移、下一次部署被拦（README 已写明）。
- **Follow-up recommended**：架构文档三处追平（`docs/architecture.md` §5.1 / §5.3.3 / §8.1）由后续 `/arch-change` 实现追平通道照 `docs-delta.md` 一次改齐（两版合记）；本 Pod 对 spec 面零写权。
- **Human decision needed**：合并门侧无（本包无 BLOCKING、无安全轴、无契约/边界裁决）。部署轮的线上应用、网关重启与 QQ 验证本身即人工动作（plan §4），不属合并门槛。
- **decisionCoverage 中 `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**：无（本包 `decisionCoverage` 为空）。