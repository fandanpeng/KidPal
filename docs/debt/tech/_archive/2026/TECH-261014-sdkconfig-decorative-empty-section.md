---
id: TECH-261014-sdkconfig-decorative-empty-section
title: firmware/sdkconfig 每次固件构建被追加装饰性空节（「Image Effects Configuration」块）——Kconfig 构建期回写使跟踪文件常驻脏、git status 噪音与误提交风险
domain: tech
status: closed
severity: NIT
owner: 主线程（human 明示跳过流程的一次性提交）
trigger: 下个固件 sdkconfig / 构建治理批顺带；或 sdkconfig 脏噪再次干扰收口对账（人工排除复现）时
opened: 2026-10-14
closed: 2026-12-12
closedBy: "一次性提交（human 2026-12-12 选「一次性提交并留记录」，如实记录跳过流程）"
paths: ["firmware/sdkconfig"]
source: TECH-261013-lang-config-thinking-key-regen-landmine 收口（261013-lang-config-thinking-fix，dev-loop integrator closeout 2026-10-14）连带第 6 条划出——原条目收口时按范围帽不进本包 commit，残留单独立账
---

**证据**（2026-10-14 本 worktree 实测）：`git diff firmware/sdkconfig` = 恒定 5 行追加——`# Image Effects Configuration` 空节（节头 + 注释行 + `# end of` 行 + 空行），落在 `CONFIG_CODEC_CJC8910_SUPPORT` 与 `# ESP IO Expander` 节之间。任何一次 IDF 固件构建（含增量）都会触发该回写：某组件 Kconfig 新注册的菜单项无任何用户可见选项，`sdkconfig` 重生成时以空节形态落盘。非功能缺陷——零运行时影响，代价纯工程卫生：跟踪文件常驻脏 → git status 对账干扰、`git add -A` 误提交风险（261013-lang-config-thinking-fix 收口即人工排除该文件，为本雷触发面的现场实例）。

**影响面**：仅仓库卫生面；不影响固件行为、不影响其它任何构建产物。

**建议改动**（候选，交 dev 批 review、不自批）：① 源头消除 = 定位注册「Image Effects Configuration」菜单的组件 Kconfig，补齐其条目默认值定义使回写收敛为空（正解，随下次动固件构建链的批顺带）；② 或评估 sdkconfig 治理惯例（`sdkconfig.defaults` 路线 / 构建后 checkout 还原脚本化），把「每构建必脏」收敛为可预期态；③ 短期纪律 = 收口/commit 前人工排除 `firmware/sdkconfig` 装饰性差异（本条目即为其留痕锚）。

**风险**：riskTier: low——仓库卫生问题，零功能面；不处理也只是持续脏噪。owner = dev 批（固件面）。

**复核（2026-12-12，主线程，tech-debt-reduction W4 项 15，只读实测）**：噪声方向已反转。提交 `6a360ecf`（2026-10-28，字号复测轮一次性操作）把构建再生出的 5 行空节顺手提交进了跟踪文件；而当前依赖锁定下（`firmware/dependencies.lock` 与主工作树一致）已没有任何组件登记「Image Effects Configuration」菜单，构建重生成时反而会**删掉**这 5 行。2026-12-12 在 `C:/AI/KidPal-pod-m2` 实跑 `idf.py reconfigure`（配置完成，退出 0）后 `git diff firmware/sdkconfig` = 恰 5 行删除，实测后已还原。结论：源头（空菜单）已消失，剩下的只是跟踪文件落后于构建产物；把重生成后的形态提交进去即可让「每次构建必脏」收敛，不需要再定位组件或改构建治理。固件实现面不由主线程直改，建议随下一个固件包顺带提交（候选 = 协议版本常量包，同属 W4）。status 维持 `deferred`。

**闭账（2026-12-12，主线程，tech-debt-reduction W4 项 15）**：按上一段复核结论处理——把构建重生成后的形态提交进 `firmware/sdkconfig`，恰删 5 行空注释节，零行为变化。提交内容与真实构建产物逐字节一致：删节后的文件 blob 为 `f44008de`，等于 2026-12-12 在 `C:/AI/KidPal-pod-m2` 实跑 `idf.py reconfigure` 后 git 为该文件算出的 blob，也等于提交 `6a360ecf` 之前的入库版本。**流程说明（如实记录）**：这是 human 明示跳过流程的一次性操作，未经 architect 评审、未走开发循环与合并闸。分流评审时 architect 给过三个选项（单独一个最小包 / 一次性提交并记录跳过流程 / 并入协议版本包），并说明 `firmware/sdkconfig` 在合并闸的关键路径清单里，并入别的包会让那个包被升级成人工合并；human 2026-12-12 选「一次性提交并留记录」。此后固件构建不再改动该文件，各开发包收尾前无须再手工还原。
