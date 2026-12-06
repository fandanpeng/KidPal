# pod-retro · 261205-reminder-popup-idle-persist（W0 lane B · 提醒弹窗 idle 后驻留）

> **第一人称热记忆**（planner，2026-12-06 收尾相位）。只记我全程在场的主观体感：卡在哪、为什么绕、哪些规则帮了倒忙、下次怎么改。**不复述也不冠权威**任何机器件内容——tokens / gates / rounds / verdict / test results 一律以 pod-events、verifier-evidence、closeout 制品为权威，本文不载。

## 一、这轮最顺的一步：实现一次过，红全是环境/记账面

builder 按 plan §修法 一次落到位——守全仓唯一 `g_kidpal_mid_mode = 2` 写点 + 提醒层置顶时重断言外壳与内容，host 套件当场回到只剩存量美术红、RM-A10 三条结构锚全绿，还实跑了变异 A1（还原旧形态→双红→还原回绿）证判别力。**没有一轮 fixer**。真正的摩擦全在 verifier 闸的外围：固件构建环境、验收 id 形态、docRefs 记账。体感：**当修法本身被 plan 钉到逐字，实现期反而最不费神；贵的是把「绿」的机械凭据凑齐**。

## 二、我自己犯/差点犯的坑（两条，和同批 lane A 几乎同款）

1. **acceptance[] 的 id 形态三面不一**：coverage 闸用「冒号紧贴」的短名提取（`RM-A10: 描述` 才抠得出 `RM-A10`），mutation 闸用整串 raw、docs-sync 用整串包含。我最初写的 `RM-A10 正锚 a: ...`（冒号在中文描述之后）让 coverage 抠成了 `RM-A10 正锚 a`，三闸对不上号。且原计划 id `RM-A9` 与既有 suite-gate 撞名——acceptance-author 改名 `RM-A10` 是对的，但我回填时又漏对齐冒号位。**下次起包：acceptance[] 一律对象条目 `{id, summary}`，让 id 与描述物理分离**，三闸口径一次性对齐，省掉一整轮。
2. **docRefs 与 integrator 相位的错位（和 lane A 同教训，这次换了处置）**：docRefs 放了上游两条 debt 条目，但它们要等 integrator 闭账才回引 RM-A10；scoped 先于 integrator，于是 docs-sync 在 scoped 就红。lane A 的处置是「docRefs 只留 plan.md、debt 归 sourceRefs+manifest」；我这次用了 `docsSyncReason` 记录「同步交付点在 integrator closeout」把闸放行。**更干净的还是 docRefs 只放「此刻已能回引 id 的文档」**——`docsSyncReason` 能过闸但语义偏「无需同步」，与「需同步但后置」不完全贴。

## 三、环境面踩到的两个真坑（本包最费时、且都可复用教训）

1. **复用树的 gitignored `dependencies.lock` 陈旧漂移**：lane B 串行复用 pod-m2 树，`firmware/dependencies.lock` 是 gitignore 的、ff 同步带不动它，里面 `dl_fft` 还是旧版本号，而实际 `managed_components` 已是 main 的新版本——于是固件真编译报「某 .c missing and no known rule」。launch-prep 步骤 4 的「复用树沿用环境」默认 trees 一致，但**跨包跑过多次后 gitignore 的 lock 会悄悄脱节**。修法 = 从 main 拷 `dependencies.lock` + 清陈旧 `build/` 冷重生成。**下次 launch 面复用树，第 0 步先 diff 一下 `dependencies.lock` 与 main**。
2. **`firmware/sdkconfig` 装饰性回写**（仓库已登记 `TECH-261014-sdkconfig-decorative-empty-section` NIT 债）：任何一次 `idf.py build` 都把「Image Effects Configuration」空节剪掉，让 tracked 文件常驻脏，于是 `change-manifest` 判出界。利用闸序（change-manifest 在 firmware-build 之前）在 running verify 前 `git checkout -- firmware/sdkconfig` 即可，commit 前再还原一次、显式路径 add。**这条债一直挂着没修源头（某组件 Kconfig 注册空菜单项），每次固件包都要人工排除一遍——该排进某个固件构建治理批顺手消掉**。

## 四、帮倒忙 / 别扭的地方（如实记）

- **三闸对 acceptance id 的三种口径**（coverage 短名、mutation raw、docs-sync 包含）是这轮最大的隐形成本来源，一张「id 形态三面表」值得进 task-intake 的起包自检。
- **firmware-build 闸在 scoped 相位就跑真编译（Full 档不 defer）**：本包虽是固件、该编译，但贵且会动 sdkconfig；对纯记账红（如当时的 coverage 红）不值——early 红时它已经编译过一轮、把工作树弄脏。闸序上 change-manifest 在前算救了场，但「先记账后重编译」的顺序其实反了，理想是便宜闸先跑。
- **integrator 的 closeout-check `--update-index` 增量 upsert 只换 closed 行、不删既有 open 行**，导致 INDEX 出现本包 open+closed 双行；全量重建才收敛。这是 closeout 写路径的已知边角，建议 closeout-check 直呼 changes-index 全量、或 upsert 时同时收敛 open 行。

## 五、人工纠偏体感

全程 human 只在开场给了一句「啥情况呀」问进度（我把环境/记账红与实现绿分开讲清），没有任何方向性改判需要。设计细节（RM-A9→RM-A10 改名、负锚 c 基线即绿的定性、docsSyncReason 的用法）都在 plan 冻结面内，planner + acceptance-author 在职权内裁定并留痕，未升级。粒度舒适。

## 六、escalation themes（cross-ref pod-events）

- 无 agent-escalation 事件。acceptance-author（4 行）与 integrator（多行）的超读申报各落一条 `over-scan` friction（advisory，均为冻结/先例/闸口径的必要定位）。
- 待合并门：本包 riskTier=high，预计 supervisor 机械闸 ESCALATE 到人类（设计内，非缺陷）；真机门 RM-A10-DEV 五项 + TECH-261014 提醒轮四项待 human 持板。

## 七、下次改进（我的 checklist）

1. **acceptance[] 一律对象条目 `{id, summary}`**——物理分离 id 与描述，对齐 coverage 短名 / mutation raw / docs-sync 包含三种口径。
2. **docRefs 只放「此刻已能回引验收 id 的文档」**；后置更新的源 debt 条目归 sourceRefs + changeManifest，不塞 docRefs。
3. **复用树 launch 第 0 步**：diff `firmware/dependencies.lock`（及 host_app 同款）与 main，脱节即先同步再点火。
4. **固件包收尾固定动作**：verify 前 / commit 前各 `git checkout -- firmware/sdkconfig`，显式路径 add，避开装饰性回写。该债的源头修复排进固件构建治理批。