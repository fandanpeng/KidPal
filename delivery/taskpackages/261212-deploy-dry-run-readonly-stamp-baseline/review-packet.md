# Review Packet

> 包：`261212-deploy-dry-run-readonly-stamp-baseline`（tech-debt-reduction 附带小包；rigor=lite / riskTier=medium / sourceType=regression）。
> base ref = `4138009feb513862696368c8ce996977090f3377`（启动卡提交的父提交）。风险档 = medium（无安全轴、无真库、无迁移、无契约决策）。

## Change Size

- Files changed: 实现/测试面 6 件（`server/deploy/deploy.sh`、`server/deploy/verify-deploy.sh`、`server/deploy/README.md`、`server/deploy/ecs-bootstrap.md` 4 改 + 新增 `server/tests/test_deploy_dry_run_units.py`、新增冻结验收 `server/acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py`）；另 delivery 簿记（任务包目录制品、`current/` 指针、workstream progress/task_plan）。
- Net diff: 实现面 +157 / −41（README +2/−2、ecs-bootstrap +1/−1、deploy.sh +81/−15、verify-deploy.sh +73/−23）；新增冻结验收 872 行、新增单测 360 行。
- Scope: `server/deploy` 两脚本的「空跑只读」与「漂移核验基准改为戳记录的已部署提交」两处缺陷；文档只动 README 部署入口/核验段与 ecs-bootstrap 一句。零固件、零契约、零需求、零架构、零 `.claude/**`、零 systemd 单元、零 `manifest.yaml` diff。
- Split recommendation: 不拆。两处缺陷同属「空跑/核验隐含依赖克隆 HEAD = 已部署提交」的同一故障域（方向 A + 方向 C，human 触点①裁定并入），拆开会产生半修复的中间态。

## Verification Evidence

- Structural gates: `taskpackage-required` pass、`change-manifest` pass、`contract-lint` pass（仅 1 条既有契约相对链接 warning，非本包引入）、`firmware-build` **真编译 pass**（工具链 venv 可用，102845 ms，退出 0）。
- Acceptance / unit（final r3，`--scope-file` 影响面圈定）：`acceptance` 闸 **86 passed**（6 件验收冻结件，含本包 DRY-A1..A14）；`unit` 闸 **135 passed / 2 subtests passed**（scope 9 件 = 3 单测 + 6 验收件，unit 闸按 pytest 收集口径把 `server/acceptance/test_*.py` 也纳入，故 135 = 49 单测 + 86 验收）。
- Security gate: pass（`securityReviewRequired=false`，本包无安全轴申报）。
- Mutation check: pass。14 条功能性验收（DRY-A1..A14）全部带敏感变异证据：M1–M5（「基准改回 HEAD」对 A6/A7/A11/A13/A14 实测转红，DRY-X1 强化条件满足）＋ N1–N9（其余九条）。每次变异前实跑冻结验收确认 14 passed，还原为原文件全文写回 + `sha256` 前后一致。
- Docs sync: pass。README「部署入口」「核验」两段与 ecs-bootstrap 一句已由 builder 随实现更新、integrator 复核与实现逐条一致（DRY-X4 三要点：空跑只读 / 核验以戳记录的已部署提交为基准 / 戳缺失处置）；`docs-delta.md` 记 spec 面零漂移（`none` + 逐条查证说明）。
- Bearing fact: final round 3 · `invocationId=b6434417-7bff-4e5b-b7fa-d894906462c9` · `observedGateExit=0` · `ok:true` · 证据 `delivery/taskpackages/261212-deploy-dry-run-readonly-stamp-baseline/verifier-evidence/rounds/r3.json`；`verifier-evidence-check.mjs --phase final --round 3` → `factOk=true`。总耗时 3m51s。
- Structural / suiteGates 豁免枚举：`acceptance-coverage` 输出 `structural:[]`、`suiteGates:[]`（本包 14 条验收全部落到可断言测试，无豁免条目）；`firmware-build` 在 final 相位实跑未跳过。

## 演示对账行（本包目标 ↔ 演示证据）

| 任务包目标（story / acceptance） | 演示证据（本机临时 git 仓库夹具真跑两个真实脚本） | 一致性结论 |
|---|---|---|
| 空跑不改动部署克隆 HEAD 与工作树（方向 A） | `test_dry_a1_dry_run_keeps_head_and_worktree`：夹具内 depth-1 克隆 + 裸远端，真跑 `deploy.sh --dry-run`，断言前后 `git rev-parse HEAD` 与 `git status --porcelain` 相同；`test_a5` 断言空跑全程无 `git checkout` 调用（git 包装调用日志） | 一致：证据直接观测「空跑只读」行为不变式，非源文本断言 |
| 空跑预览内容来自目标提交 | `test_dry_a2_preview_reads_target_commit`：目标提交 B 变更 `one.txt`、未变 `two.txt`，断言 one 列出、two 不列 | 一致 |
| 漂移核验以戳记录的已部署提交为基准（方向 C；事故复现） | `test_dry_a6`（显式 `--base A`、HEAD 在 B → 零漂移、报告 `repo_commit==A`）、`test_dry_a7`（缺省读戳、输出显示基准来自戳）、`test_dry_a10`（无戳回落 HEAD + 提示 + 基准来源字段）、`test_dry_a14`（空跑后正式部署不被误拦、进入取码） | 一致：正对 12-12 事故形态「HEAD 在未部署提交、live 等于已部署提交 → 误报漂移 REFUSE」 |
| 戳缺失/坏戳 fail-loud、不回落 HEAD | `test_dry_a8`（坏 `--base` rc2）、`test_dry_a9`（坏戳/未知提交 rc2、无 drift_count）、`test_dry_a12`（deploy 戳缺失报错、不核验不取码） | 一致 |
| 部署前核验接线与正式部署顺序不变 | `test_dry_a3`（核验失败 rc1/REFUSE/未取码）、`test_dry_a4`（`--first-run` 跳过核验进取码）、`test_dry_a11`/`a13`（核验桩记录 argv：`--no-alerts` + `--base`==戳提交；HEAD≠戳只提示不拦） | 一致 |
| 新增逻辑的纯逻辑覆盖 | `server/tests/test_deploy_dry_run_units.py` 9 条：基准解析四态 + `repo_commit`/`base_source` 字段 + 空跑只读 + 戳缺失不取码 | 一致（与冻结验收互为正交补充，不重复断言同一路径） |

结论：演示证据是「以真实 `deploy.sh` / `verify-deploy.sh` 逐字节进夹具仓库、真 bash + 真 git 运行」的行为级结果，与任务包目标（修掉空跑移动 HEAD 与核验基准隐含依赖 HEAD 的两处缺陷）逐条对应、方向一致；夹具自含（零网络、零真实 `/opt/kidpal` 写入、`/opt/kidpal` 真实存在时整模块 SkipTest）。

## 未覆盖面申报（对照 `acceptance[]` 与 plan §5.2）

| 项 | 现状 | 去向 |
|---|---|---|
| DRY-L1..DRY-L5（plan §5.2，ECS 线上核对五项：空跑前后 HEAD/戳不变、空跑后正式部署 drift 0、缺省 verify 基准来自戳、手动触发 drift timer 的基准提交与 fire:false、当晚 04:17 巡检 drift 0） | 未执行——只能部署后在 ECS 核对，loop 内不做 | 非 blocking 本包合并；归主线程在部署轮完成，证据落 `live-evidence.md`（DRY-X5） |
| DRY-X3「server 全量离线基线零新增红」的全量复跑 | 本轮 final `--scope-file` 走影响面圈定（unit 135 / acceptance 86），非全量；builder 实现阶段已实跑全量离线 `974 passed, 9 deselected, 141 subtests`（mutation-evidence §1 基线）作为 must-stay-green 锚 | 已由 builder 全量实跑背书 + final 圈定绿收口；如需，主线程可对 `server/acceptance server/tests` 全量复跑一次补证 |
| `verify-deploy.sh` 尾部 engine-patch 段脱困口提示措辞（plan §3.2 末句） | 未改——plan §3.2 与 §6 / DRY-X2 冲突，取较窄范围（该段零改动） | 已记 `taskpackage.json` notes 与 pod-events（escalation `3bc98da6` / resolved `67eb3fa2`）；见残余风险① |
| 真实 DashScope / 真 docker / 真 systemd 面 | 不涉及——本包不碰 tts_probe、engine_patch、systemd 单元（零改动） | 无 |

零缺口项：`acceptance[]` DRY-A1..A14 全部有对应测试函数且 final 绿；不存在「有验收但未跑」的可断言缺口。

## Simplification Debt

changed code 内无 `minimal:` 标记。

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| `server/deploy/deploy.sh`（空跑铺放清单分支） | manifest 解析以 `python -c` 内联重写了一遍（与非空跑分支的 heredoc 版本同构） | 两版本输入源不同（stdin vs 文件），不宜强并 | no-trigger（后续出现第三处清单解析消费方时再抽单源） |
| `server/deploy/deploy.sh`（空跑逐条目判同） | dry-run 与正常分支各写一份「行尾归一 md5」片段的 python 片段 | 计划 §3.1 要求「沿用现有表达式」，输入字节来源不同 | no-trigger |
| `server/deploy/verify-deploy.sh`（`git_show`） | 每次仓库侧读取都起一次 `git show` 子进程 | 深度 1 浅克隆下对象已在位、读取次数有限 | no-trigger（性能非本包关注面） |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| OPTIONAL | judgement-call | Maintainability | 空跑分支的 manifest 解析（`deploy.sh` 内联 `python -c`）与非空跑分支的 heredoc 版本逻辑同构、各存一份，清单结构若演进需两处同步 | changed-code hunk `deploy.sh` 空跑 `PLAN=` 分支；重复实现 / `shrink` 启发式（deletion test：并入单一解析器会让两种输入形态耦合进一个函数，复杂度转移而非消失 → 留，不现在并） | 非必须。留待出现第三处清单解析消费方时再抽单源 |
| NIT | judgement-call | Robustness | 空跑分支用 `git show "$COMMIT:server/deploy/manifest.yaml"` 硬编码仓内相对路径；目标提交缺 manifest 时 python 以 traceback 非零退出（逐条目源缺失已用 `git cat-file -e` 干净报错，唯独整体 manifest 缺失未给干净措辞） | changed-code hunk `deploy.sh` 空跑清单读取行；robustness 启发式 | 非必须，非本包验收要求。后续可改 `git show "$COMMIT:$(realpath --relative-to="$REPO_ROOT" "$MANIFEST")"` 并对缺失补一行干净 ERROR |

无 BLOCKING / SHOULD finding。

## Five-Axis Review

1. **Correctness**：DRY-A1..A14 逐条满足。空跑路径（`git fetch` 只更新远端跟踪引用、`rev-parse --verify` 解析目标提交、`git show` 读清单与条目内容、无 checkout/无写）符合 plan §3.1；基准解析三态（显式 `--base` / 戳 / 无戳回落 HEAD）与 plan §3.2 一致；边界（坏戳 rc2 不回落、HEAD≠戳只提示不拦）逐条对照实现无误。
2. **Test quality**：行为级（真 bash + 真 git 状态 diff），非源文本；14/14 变异敏感（DRY-X1 强化的五条基准相关断言实测转红）；夹具自含、无网络、无真实 `/opt/kidpal` 写入、疑似 ECS 时整模块 SkipTest；新增单测与冻结验收正交。
3. **Contract / boundary safety**：`docs/contracts/**`、`docs/requirements.md`、`docs/architecture.md` 零改动（NO_CONTRACT_CHANGE）；`manifest.yaml` / systemd 单元 / `engine_patch_check.py` / `tts_probe.py` / `ops_alert_gate.py` 零改动（DRY-X2 边界守住）。
4. **Operability / security**：无 secret 面变化；fail-closed（坏基准/坏戳 rc2、不回落到 HEAD）；REFUSE 提示把「热修回流仓 / 按清单对账」列首选、明确 `--first-run` 仅限首铺；告警写入与最终退出逻辑零改；零新依赖（沿用 PyYAML / git）。
5. **Maintainability / simplicity**：改动局部、注释密度与既有风格一致；两处小重复与一处硬编码路径见 Findings（均为 OPTIONAL/NIT，不阻塞）。

## Residual Risk

- **Known limitation ①（plan §3.2 与 §6 冲突）**：`verify-deploy.sh` 尾部 engine-patch 段的脱困口提示措辞本包**未改**——changeManifest 与 DRY-X2 规定该段零改动，取较窄范围。已记 `taskpackage.json` notes 与 pod-events（escalation `3bc98da6` / resolved `67eb3fa2`）。后续如需统一措辞，另起小包。
- **Known limitation ②（plan §3.3、§4）**：基准与克隆 HEAD 不一致时，engine-patch 段仍读**工作树里的 compose 副本**（不随基准切换）；Honcho 段是纯 live 状态断言。`engine_patch_check.py` 只接受 compose 文件路径一种覆盖方式，显式指定会牵动挂载基准目录、影响已冻结验收语义，故不在本包处理。
- **Known limitation ③（plan §5.2）**：服务器线上核对五项（DRY-L1..DRY-L5）本包**未执行**，归主线程在 ECS 部署轮完成，证据落 `live-evidence.md`。
- **上线注意（非残余缺陷，运维顺序）**：承载修复的那次部署仍跑旧逻辑（部署前核验用取码前的旧脚本、基准仍是 HEAD）；**修复部署完成前不要在 ECS 上跑 `--dry-run`**；部署前核对 `git -C /opt/kidpal/deploy-clone rev-parse HEAD` 等于 `.deployed-commit` 记录的提交；用不带参数的正式部署，不要带 `--first-run`。
- **Follow-up recommended**：Findings 两处 OPTIONAL/NIT 可并入后续部署脚本打磨；DRY-X3 全量基线若需独立复证可主线程跑一次 `server/acceptance server/tests`。
- **Human decision needed**：无（本包无 BLOCKING、无安全轴、无契约/边界裁决；live 核对属主线程运维轮，不需要额外人工签字）。