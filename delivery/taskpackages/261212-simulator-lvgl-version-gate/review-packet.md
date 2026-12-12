# Review Packet

> TaskPackage `261212-simulator-lvgl-version-gate` · ② 单包 Lite / riskTier=low / sourceType=maintenance / rigor=lite · workstream 包（`planningImpact: attach-existing`，planningRefs = `delivery/workstreams/tech-debt-reduction/`）。
> 包级 diff 基准 = 立包提交 `bd69f2d1` 的父 `eab42e04`；实现面 = 工作树 vs `62365191`。合入由 supervisor 复核；本 Packet 不代表 APPROVE。

## Change Size

- Files changed（实现面）：5 件——新增 `tools/simulator/tests/check_lvgl_version.mjs`（183 行）与冻结验收件 `tools/simulator/tests/lvgl_version_gate.acceptance.mjs`（505 行）；修改 `regenerate-vcxproj-lvgl.mjs`（+11）、`verify_p1_regression.mjs`（+13）、`LvglWindowsSimulator.vcxproj`（+8，BOM+CRLF 保持）。
- Net diff（实现面）：新增 688 行 + 修改 32 行 / 0 删。簿记面另计：`docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md` 正文追注、workstream `progress.md` / `task_plan.md` 各一段、包目录收口制品。
- Scope：仅 `tools/simulator/**`。零 `docs/contracts/**`、零 `docs/architecture.md` / `docs/requirements.md`、零 `firmware/**`、零 `server/**`、零 `.claude/**` diff。
- Split recommendation：none（单包 5 文件、紧耦合小簇；不拆）。

## Verification Evidence

- **结构闸**：final r3 的 `firmware-build` **真编译**（工具链可用，`via venv:…idf5.5_py3.10_env + idf_run.py`，`idf.py build` exit 0；日志含 `LVGL version: 9.3.0`）；`contract-lint` pass（一条既有 broken-link warning，非本包引入）。
- **验收（冻结件）**：`node tools/simulator/tests/lvgl_version_gate.acceptance.mjs` **9/9 PASS / 0 FAIL，exit 0**——LVG-A1a（一致夹具 exit 0，输出 `firmware=9.3.0 simulator=9.3.0`）、A1b（主 checkout 真实头文件 `C:\AI\KidPal\tools\simulator\LvglPlatform\lvgl\lv_version.h` 实跑，exit 0）、A2a（MINOR 9.5.0 → exit 1，含两边版本与两路径）、A2b（PATCH 9.3.1 → exit 1）、A3（头文件缺失 → exit 2）、A4a（锁缺失 → exit 2）、A4b（锁无 `lvgl/lvgl` 条目 → exit 2）、A5（真实 `regenerate-vcxproj-lvgl.mjs` 遇 mismatch 非零退出 1 且带 mismatch 标记，vcxproj / .filters sha256 前后不变）、A6（真实 `verify_p1_regression.mjs` 遇 mismatch 先输出版本 `FAIL` 行、位于首个像素行之前、进程非零）。
- **unit / acceptance 闸（final）**：按 `--scope-file` 求交后**诚实绿跳过**（`executor-skipped`，reason = scope 内 0 条可跑）——本仓两闸收集面 = `firmware/*.acceptance.*`（Unity）与 server pytest，本包验收件是 `tools/*.mjs`，不经 pytest / Unity；其执行覆盖由上面的冻结件本机实跑与 `acceptance-coverage` 闸（断言原语识别）承担。scope-file 路径随两闸 stdout 的 `scopeFile` 字段进入 r3 fact 元数据。
- **安全闸**：pass（`securityReviewRequired=false`，纯本地只读比对工具）。
- **变异检查**：skipped（TaskPackage 申报 `mutationRequired=false`：只读版本比对器、三值退出由夹具文件真跑子进程覆盖，无适用变异算子面）。
- **docs-sync**：pass（`docRefs` 3 件在场；契约 / 架构 / 需求零改动，见 `docs-delta.md`）。
- **final 承重事实**：`verifier-evidence/rounds/r3.json`（phase=final、round=3、invocationId `051cf419-3248-44b6-84a3-4545ae89a05f`、`ok:true`、observedGateExit=0）；`verifier-evidence-check.mjs --phase final --round 3` → **factOk=true**。scoped 轮 = `verifier-evidence/rounds/r2.json`（ok:true）。
- **test-scope 清单**：`delivery/taskpackages/261212-simulator-lvgl-version-gate/test-scope-final.txt`（圈定法：per-Pod 图索引可用但 `tools/` 不在覆盖内 → 降级圈定留痕；清单 = 本包 acceptanceTestsFile ∪ 同目录先例冻结验收母本 `test_lvgl_align.acceptance.md`）。

## Simplification Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 本包实现面与验收件 grep `minimal:` 标记 = 0 | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| — | — | — | 无 BLOCKING / SHOULD / NIT finding | 五轴逐条审读（见下）未发现需修复项 | — |

## Five-Axis Review

- **Correctness / 正确性**：判定函数只做「模拟器 == 固件锁」的关系比对、不写死版本号；三段严格相等与 plan §2.2 / 260831 冻结验收 A2.1 判据一致；三值退出 fail-closed（无法校验 ≠ 通过）。三处调用共用同一 `checkLvglVersion()` 与同一组环境变量路径入口，无第二套判定。`regenerate-vcxproj-lvgl.mjs` 的调用位于 `walk()` 之前（diff hunk `:52-58` 在 `const files = walk(...)` 之上），A5 以真实脚本 + 真实工程文件 sha256 前后不变实证「先拦后写」。`verify_p1_regression.mjs` 的调用位于 `readRaw(SNAPSHOT)` 与像素检查之前，A6 以行序实证。
- **契约 / 接口**：NO_CONTRACT_CHANGE——只读两个本地文件、打印文本、三值退出；不触 wire / 设备 / 云端。三值退出码与 `firmware=<ver> simulator=<ver>` 输出形态在脚本头注释、冻结件头注释与 plan 三处一致，构成单一口径。
- **边界 / 副作用**：A5 运行真实脚本时若被测脚本意外写入工程文件，验收件先备份原字节、断言失败后还原，保证工作树不被验收动作污染（实测 sha256 未变）。夹具全部建在 `os.tmpdir()` 并递归清理，不改真实 `LvglPlatform`、`dependencies.lock` 与工程文件。vcxproj 编辑保持 BOM + CRLF、仅 +8 行、位于 `regenerate` 重写区之外（三个锚点插入区不重叠），互不干扰。
- **可运维性 / 可诊断性**：不一致时打印两边版本与两个文件路径（`lock:` / `header:` 两行）；无法校验时打印具体原因（锁缺失 / 无条目 / 头文件缺失 / 无版本宏）。MSBuild 目标经属性 `KidpalLvglVersionLock` / `KidpalLvglVersionHeader` 可覆盖，便于本地验红与主 checkout 实跑 A7。纯 node 内置模块、Git Bash 可跑、无第三方依赖、无新增依赖。
- **安全 / 数据**：无网络、无子进程注入面（验收件 `spawnSync` 只用 `process.execPath` 与仓内脚本）、无密钥、无持久化写（唯一写入 = 临时夹具目录）。`environmentVariables` 仅透传两个路径。

## demo 对账（workstream 包必填）

- **demo 证据（本包形态）**：① 冻结验收件 `lvgl_version_gate.acceptance.mjs` 本机实跑 **9 PASS / 0 FAIL / exit 0**（逐 case 输出见上「Verification Evidence」；A1b 直接读主 checkout 真实头文件 9.3.0）；② final 相位 `verifier-evidence/rounds/r3.json` `ok:true`、observedGateExit=0，含 ESP-IDF 真编译 exit 0。
- **LVG-A7（MSBuild 绿 / 红实跑）**：**未运行·合并后由主线程 / human 执行**——工程在求值期即导入 `LvglPlatform` 下属性文件（`vcxproj:27`），Pod 工作树无此目录，Pod 内连「只跑单个目标」都做不到（plan §6，human 2026-12-12 触点①已接受证据后置）。执行口径：正常构建应 exit 0；用 `-p:KidpalLvglVersionHeader=<不一致夹具头文件>` 再构建应非零退出并打印两边版本；证据落 `live-evidence.md`。
- **一致性结论**：本包效果段承诺「版本不一致或无法校验时，工程同步、快照回归与模拟器构建都会明确失败并打印两边版本」——前两者（工程同步 / 快照回归）由 A5 / A6 行为级实跑对账；「模拟器构建」这一落点的**接线**已由 vcxproj diff（`BeforeTargets="Build"` + `Exec` + 属性映射）与 MSBuild XML 结构审查确认，其**运行时行为**（A7）属未运行项、已显式申报，不宣称已验。三项合起来与效果段一致：离线可证的两项已证，第三项的结构在场且行为待合并后实跑，无「验了却与效果不符」的偏差。

## 未覆盖面申报（对照 acceptance[] + 引用契约条目 + roadmap 效果段逐条列）

| 来源 | 本次无验收断言 / 未跑的设计性质 | 现状 | 去向 |
|---|---|---|---|
| `acceptance[]` LVG-A7 / `exitCriteria` LVG-X4 | MSBuild 构建前目标的绿 / 红两态 | 未运行（Pod 无 `LvglPlatform`，工程求值期即导入） | 合并后主 checkout 实跑，证据落 `live-evidence.md`；之后 `ARQ-260831` 才结项（主线程） |
| 实现面 `LvglWindowsSimulator.vcxproj` 的 `Exec` 目标 | MSBuild `Exec` 命令的真实执行（含 `EnvironmentVariables` 透传与退出码传播） | 未实跑，仅有 XML 结构审查 | 同上（A7 一并覆盖） |
| 冻结件已知缺口 1（A5） | 「校验放在 walk 之前」与「校验放在 walk 之后、写入之前」不可区分 | A5 只证行为结果（先于写入拒绝、哈希不变）；在 Pod 无 `LvglPlatform`，walk 本身 ENOENT，无法区分位置 | 主 checkout 有 `LvglPlatform`，A7 的构建路径可间接覆盖；若需强证可在合并后人工核读 diff 位置（现 diff 已可见在 `walk()` 之上） |
| 冻结件已知缺口 4（A6） | 合成快照与真实快照的等价性 | 假设 = 版本校验与快照像素内容正交（校验在像素比对前执行，断言次序已证）；仓内无 260831 留存真机快照 | 接受该行为等价假设（冻结件头注释已申报）；不影响版本门本身的正确性 |
| 冻结件已知缺口 3（A1b） | 主 checkout 头文件缺失时的绿态 | 本机在场、实跑 PASS；异机缺失即 SKIP（留痕，不计失败） | 由全自含 A1a 覆盖同一行为；A7 在主 checkout 天然有真实头文件 |
| `contractRefs` = `docs/contracts/interface-contract.md` | 本包契约条目 | NO_CONTRACT_CHANGE——无契约验收断言需求 | 无需动作（形状要求指针，已核对） |
| roadmap / workstream 效果段（「构建期校验自动化」） | 「构建期」的运行时落点 = MSBuild 构建门 | 校验函数与两处脚本调用已交付并实跑；构建门接线在场、行为待 A7 | 合并后 A7 实跑即补齐效果段的运行时半边 |

**结论**：本包无「本次应验却漏验且无申报」的缺口；所有未跑 / 不可区分的性质均已列明现状与去向，A7 与 MSBuild `Exec` 行为是唯一的合并后待验项（已在 plan §6 与 human 触点①中显式接受）。

## Residual Risk

- **Known limitation**：① LVG-A7（MSBuild 构建门绿 / 红）未运行，只能在合并后主 checkout 实跑；本包「构建期拦截」的运行时行为在合并前未证。② A5 无法区分校验在 walk 前 / walk 后（行为结果已证先于写入）。③ A6 用合成快照，依赖版本校验与像素内容正交假设。④ A1b 依赖主 checkout 存在，缺失即 SKIP。
- **Follow-up recommended**：合并后在主 checkout 跑 A7 绿 / 红各一次（红用属性覆盖指向不一致夹具），证据落 `live-evidence.md`；之后由主线程把 `ARQ-260831-simulator-lvgl-version-drift` 由 `accepted-risk` 翻 `closed`（本包不翻转 status）。
- **Human decision needed**：本合并门无人类裁决项（riskTier=low）；A7 实跑与债务结项归合并后运维 / 主线程轮。`decisionCoverage` 不在册（sourceType=maintenance，无强制），无 `landsIn: dropped` + `risk-accepted` 条目需列。