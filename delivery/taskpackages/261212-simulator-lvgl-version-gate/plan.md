changeId: 261212-simulator-lvgl-version-gate
rigor: lite
riskTier: low
sourceType: maintenance
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-simulator-lvgl-version-gate — 模拟器与固件 LVGL 版本的构建期机械校验

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = low；sourceType = maintenance；非新机制批（只是对既有依赖版本做读取比对，没有新子系统、新外部集成、新数据迁移）；NO_CONTRACT_CHANGE；lite 判注 = node 脚本可在 host 上闭环验收。
- 不判 ⓪ nano：本包的交付物本身就是一套新的通过 / 失败行为（校验脚本的三值退出码 + 让模拟器构建失败的目标），「无验收语义净增」不成立；`tools/simulator` 下也没有可兜底的既有版本校验；`tools/` 不在 CodebaseMemory 图索引内，nano 的爆炸半径判据无法用图工具量。
- 不升 Full：单一来源、紧耦合小簇（`tools/simulator`），预计改 4 个既有或新增文件，无迁移删数、无状态机、无安全轴、不触契约；最坏后果是本地模拟器构建被误拦，回滚只需还原一个提交。
- sourceType = maintenance：来源是未结债务条目 `docs/debt/tech/ARQ-260831-simulator-lvgl-version-drift.md` 的清偿，不是 proposal，不强制 decisionCoverage。
- 触面 = 单面实现，只动 `tools/`；不触规格面（`docs/architecture.md:130` 的约束不变）、契约面、治理面（不做 `.claude` 机检闸）。
- **human 触点①（2026-12-12）三项裁定，原话逐字**：「1.同意，2按你的建议，3.完全对齐吧」——
  1. 档位确认为 ② 单包 Lite、riskTier low；
  2. 保留 MSBuild 构建前目标，接受它的实跑证据后置到合并之后在主 checkout 取；
  3. 版本比对三段（主版本、次版本、修订号）完全相等，不放宽到只比 9.3。
- architect 另给出的技术默认值（human 未反对，按默认执行）：文件缺失或无法解析时退出码 2、不算通过；比对基准取固件依赖锁定文件；`regenerate-vcxproj-lvgl.mjs` 在版本不一致时直接拒绝运行、不设跳过开关。
- planner 只读消费本 plan，改需留痕。

## 1. 背景

模拟器与固件的 LVGL 版本必须对齐（`docs/architecture.md:130`，锁 9.3.x）。2026-09-01 的 260831 包把模拟器从 9.5 降到 9.3 之后，两侧目前一致，但「版本对齐」只靠人工记得：模拟器的 LVGL 源码目录 `tools/simulator/LvglPlatform/` 不入库（`tools/.gitignore` 忽略，每台机器本地各有一份），固件每次升 LVGL 组件锁时，模拟器一侧可能无声地再次漂移。原风险有实证：9.5 的软件渲染会绕过调色板，「模拟器结论不直接当真机结论」。

当前实测：模拟器 `tools/simulator/LvglPlatform/lvgl/lv_version.h` = 9.3.0；固件 `firmware/dependencies.lock` 的 `lvgl/lvgl` = 9.3.0。

## 2. 设计

### 2.1 校验落点：一个脚本，三个调用时机

| 时机 | 调用方 | 作用 |
|---|---|---|
| 升降级后同步工程文件 | `tools/simulator/regenerate-vcxproj-lvgl.mjs`（在任何写入之前） | 版本不一致或无法校验即非零退出，不写工程文件 |
| 快照回归取证 | `tools/simulator/tests/verify_p1_regression.mjs`（在像素比对之前） | 版本校验失败计入既有 failures 计数，让快照证据与「版本已对齐」绑定 |
| 模拟器构建 | `LvglWindowsSimulator.vcxproj` 新增构建前目标 | 唯一能在「按 F5 构建模拟器」那一刻拦截的落点，能拦住「只升了固件锁、模拟器没动」的原始事故形态 |

不做 `.claude` 治理机检闸：dev-loop 的 Pod 工作树里没有 `LvglPlatform`，闸要么恒跳过、要么恒红，覆盖面对不上；而且会变成治理面变更。

### 2.2 判定规则

- **基准**：`firmware/dependencies.lock` 里 `lvgl/lvgl` 的版本（入库件，任何 checkout 都存在）。不取 `firmware/main/idf_component.yml:43` 的版本范围（那是意图，不是实际版本，无法做相等比较），不单独依赖 `firmware/managed_components/lvgl__lvgl/lv_version.h`（被忽略的本地构建产物，全新 checkout 在首次构建前不存在）。
- **严格度**：MAJOR、MINOR、PATCH 三段完全相等，与 260831 冻结验收 A2.1 的判据一致。脚本只做「模拟器 == 固件锁」的关系比对，不把「9.3」写死进脚本（规格与脚本不做成两个事实源）。
- **三值退出**，恒不把「无法校验」当「通过」：
  - 退出 0：三段一致，打印两边版本；
  - 退出 1：不一致，打印两边版本与两个文件路径；
  - 退出 2：无法校验（模拟器头文件不存在、锁文件缺失或解析不到 `lvgl/lvgl` 条目）。
- **路径覆盖入口**：脚本提供命令行参数或环境变量（builder 二选一）覆盖两个文件路径，供验收用夹具构造红基线，不改动真实的第三方目录与真实的锁文件；MSBuild 目标通过一个属性把覆盖值透传给脚本。
- 只用 `fs` 与正则，不引第三方依赖，可在 Git Bash 下跑。

## 3. 改动清单（changeManifest 种子）

1. 新增 `tools/simulator/tests/check_lvgl_version.mjs`：导出判定函数（输入锁文件路径与模拟器头文件路径，输出状态与两边版本）；被直接执行时作为命令行入口，按三值退出。
2. `tools/simulator/regenerate-vcxproj-lvgl.mjs`：在任何写入之前调用校验；头注释同步用途说明。
3. `tools/simulator/tests/verify_p1_regression.mjs`：在像素比对之前加版本校验，沿用其 `check` 函数（约 :48-51）计入 failures。
4. `tools/simulator/LvglWindowsSimulator/LvglWindowsSimulator.vcxproj`：在文件末尾、`Mile.Project.Cpp.targets` 导入（约 :7313）附近新增一个 `BeforeTargets="Build"` 的目标，用 `Exec` 调用同一脚本；模拟器头文件路径经属性给出默认值以便覆盖。该位置不在 `regenerate-vcxproj-lvgl.mjs` 重写的区域内（它只在三个锚点前插入条目，约 :137-139），两者互不干扰。
5. 新增冻结验收件 `tools/simulator/tests/lvgl_version_gate.acceptance.mjs`（归 acceptance-author）。
6. 簿记：`delivery/workstreams/tech-debt-reduction/progress.md` 与 `task_plan.md`（integrator）。

**实现注意**：`vcxproj` 有 7314 行，带 BOM 与 CRLF（`regenerate-vcxproj-lvgl.mjs:91-98` 专门保留这两点）；builder 编辑后要用 `git diff --stat` 确认只多了几行。

## 4. 验收断言（acceptance-author 据此冻结）

- A1 绿：模拟器头文件指向主 checkout 的真实文件（`C:/AI/KidPal/tools/simulator/LvglPlatform/lvgl/lv_version.h`，只读）或等价夹具，退出 0，输出含 `firmware=9.3.0` 与 `simulator=9.3.0`。
- A2 红：临时夹具头文件（修订号改为 1，或复现原事故的次版本 5），退出 1，输出同时含两边版本。
- A3 无法校验：模拟器头文件路径指向不存在的文件，退出 2。
- A4 锁不可解析：夹具锁文件里没有 `lvgl/lvgl` 条目，退出 2。
- A5 先拦后写：用覆盖参数指向不一致的夹具运行 `regenerate-vcxproj-lvgl.mjs`，应在校验处非零退出（此时它尚未走到需要 `LvglPlatform` 的目录遍历）；运行前后 `vcxproj` 与 `.filters` 的哈希完全不变。
- A6 快照脚本接线：`verify_p1_regression.mjs` 在版本不一致的夹具下输出一条 FAIL。这条需要一张快照图；若手头没有 260831 留下的快照，可降为代码审确认，并在验收件里如实标注。
- A7 MSBuild 绿与红（合并后在主 checkout 实跑，见 §6）：正常构建退出 0；用属性覆盖把头文件路径指向不一致的夹具再构建，应非零退出并打印两边版本。

红基线全部用临时夹具加路径覆盖来构造，不改真实的 `LvglPlatform` 与真实的 `dependencies.lock`。

## 5. 红基线

Pod 工作树里没有 `LvglPlatform`，A1 的绿态要靠覆盖参数指向主 checkout 的真实头文件取得。acceptance-author 在 builder 动工前于立包提交上跑一遍验收件：A1–A6 因校验脚本尚不存在而红，属设计态红；`tools/` 面没有其它既有测试套件，不存在存量红。

## 6. 合并后的实跑（非 blocking 合并）

MSBuild 工程文件的改动只能在合并后、于主 checkout 验证：工程在求值期就导入 `LvglPlatform` 下的属性文件（`vcxproj:27`），Pod 工作树里连「只跑单个目标」都做不到。由 human 或主线程在合并后执行 A7（绿、红各一次），证据落本包 `live-evidence.md`，之后债务条目才结项。

## 7. 范围外

- 不改 `docs/architecture.md:130` 的约束文字；收口时若想在该行加一句「已由某脚本机械校验」，走文档同步通道。
- 不引入入库的「模拟器平台版本声明文件」加治理闸的变体（需要 `/gov-change`，体量超出本波次）。
- 不升级模拟器或固件的 LVGL 版本。
