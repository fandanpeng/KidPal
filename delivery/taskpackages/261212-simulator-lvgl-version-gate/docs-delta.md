# docs-delta · 261212-simulator-lvgl-version-gate

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 契约面 / 架构面 / 需求面 / 债务账本的文档漂移与同步落点。**本包 docs-sync 责任 = integrator**（`docsOwner: integrator`）；spec 面（`docs/architecture.md` / `docs/requirements.md`）本包**零写权、零 diff**。
> 包级 diff 基准 = 立包提交 `bd69f2d1` 的父 `eab42e04`（`detect_changes since`）；实现面 diff 实为工作树 vs `62365191`（含 `tools/simulator` 5 件）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2,r3}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，tools/simulator）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `tools/simulator/tests/check_lvgl_version.mjs` | 新增（183 行）：导出 `checkLvglVersion()` / `formatMessage()`；三段版本 MAJOR.MINOR.PATCH 完全相等才通过；三值退出（0 一致 / 1 不一致 / 2 无法校验）；只读 `firmware/dependencies.lock` 的 `lvgl/lvgl` 条目与模拟器 `lv_version.h`；路径经 `KIDPAL_LVGL_LOCK` / `KIDPAL_LVGL_HEADER` 覆盖；仓根由脚本位置推导 | 文件头注释即用途 / 基准 / 退出码语义文档（builder 随实现补齐，integrator 复核在场） |
| `tools/simulator/regenerate-vcxproj-lvgl.mjs` | 修改（+11）：在任何目录遍历与写入之前调用判定，不一致 / 无法校验非零退出（1 / 2），不写工程文件 | 头注释新增「版本校验」段（builder 随实现补齐） |
| `tools/simulator/tests/verify_p1_regression.mjs` | 修改（+13）：像素比对之前调用判定，失败先输出 `FAIL` 行（含两边版本）并计入 failures | 头注释新增「版本门」段（builder 随实现补齐） |
| `tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj` | 修改（+8）：末尾新增 `PropertyGroup`（`KidpalLvglVersionLock` / `KidpalLvglVersionHeader` 可覆盖属性）+ `BeforeTargets="Build"` 的 `Exec` 目标；BOM + CRLF 保持 | XML 注释即行为文档；路径覆盖命令示例见 review-packet「demo 对账」 |

## ② 测试面（changeManifest 内）

| 路径 | 性质 |
|---|---|
| `tools/simulator/tests/lvgl_version_gate.acceptance.mjs` | 新增（505 行，冻结件 LVG-A1a/A1b/A2a/A2b/A3/A4a/A4b/A5/A6）——acceptance-author 冻结后 builder / fixer / integrator 只读禁改断言语义；LVG-A7（MSBuild 绿 / 红）不在本文件、合并后主 checkout 实跑（plan §6） |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- `docs/contracts/**` 零 diff。本包是纯本地开发工具变更：校验脚本只读两个文件并打印结果，不触 wire、不触设备、不触云端；`crossEnd.exempt` 已在 TaskPackage 申报。四分类 = `NO_CONTRACT_CHANGE`（`contractRefs` 仅作「已核对、无需改」指针，ARQ-261028 形状要求）。

## ④ 架构面 / 需求面漂移与文档同步方案

**漂移结论：`none`。** 理由：`docs/architecture.md:130`（§3.2 硬约束）现行文字「模拟器与固件 LVGL 版本必须对齐（锁 9.3.x）」描述的是**约束本身**，本包只给它配机械校验、约束语义未变；`docs/requirements.md` 无对应条目；两份 spec 文件本包零 diff（`git diff -- docs/architecture.md docs/requirements.md` 为空）。

**文档同步方案（逐条）**：

| 文档位置 | 现在写的什么 | 应改成什么口径 | 依据 | 备注 |
|---|---|---|---|---|
| `docs/architecture.md:130`（§3.2 硬约束） | 「模拟器与固件 LVGL 版本必须对齐（锁 9.3.x）。」 | （可选补强，非漂移）可追加一句「该对齐由 `tools/simulator/tests/check_lvgl_version.mjs` 在工程同步 / 快照回归 / MSBuild 构建三处机械校验」 | 本包实现面（plan §7 亦把此列为范围外可选项） | 约束文字本身不陈旧、不改也正确；若主线程认为需在架构文档留机械落点，走后续实现追平通道由 architect 照本行改，integrator 零写权 |

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md` | 正文 append「2026-12-12 追注（机械校验已落仓内，待合并后实跑）」段；**status 维持 `accepted-risk`、closed / closedBy 不填** | integrator（本包已落） |
| `docs/debt/tech/INDEX.md` | `debt-render.mjs` 再生（生成件，不手改）——本次 status 未变 | integrator（status 未变，无需重渲染；如需可重跑） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | W4 项 16 追加「仓内已交付」进展注记与剩余 A7 实跑 | integrator（本包已落） |
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（实现 / 验证 / docs-sync / A7 后置） | integrator（本包已落，append-only 零删行） |
| 包目录制品（`plan.md` / `taskpackage.json` / `input-brief.md` / `pod-events.jsonl` / `verify-runs.jsonl` / `verifier-evidence/**` / `test-scope-final.txt` / `docs-delta.md` / `review-packet.md`） | 随本包提交 | integrator |
| LVG-A7（MSBuild 绿 / 红各一次）+ `live-evidence.md` + 债务 status 翻转 | 合并后在主 checkout 实跑，证据落包 | **主线程 / human**（合并后轮；integrator 不执行 merge） |

## ⑥ 残余风险

见 `review-packet.md`「Residual Risk」与「未覆盖面申报」节。要点：A7（MSBuild 构建前目标）本机不可跑（Pod 无 `LvglPlatform`）、MSBuild 的 `Exec` 未实跑；A5 只能证明「校验先于写入」而不能区分「walk 之前 vs walk 之后写入之前」；A6 用合成快照（版本校验与像素内容正交假设）；A1b 依赖主 checkout 存在（缺失即 SKIP）。

## 结论

本包 docs-sync 仅涉债务条目正文追注 + 两 workstream 簿记（三件）；契约面零改动（NO_CONTRACT_CHANGE）；架构 / 需求两份 spec 本包**零 diff**、无真实漂移（可选补强行见 ④，归后续追平通道）。docs-sync 闸 scoped r2 与 final r3 均绿（见 `verifier-evidence/rounds/r3.json`）。