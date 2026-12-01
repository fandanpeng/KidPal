---
id: ARQ-261130-branch-level-diff-baseline-device-outcome
title: 前置升级闸的 deviceOutcome 判据以分支级 diff（main...source）为基线而非包级，致 coveredDiffPaths 可被同分支其它包的 host 改动满足（向松：真设备轮包能用别人的改动「证明」自己申报的路径在 diff 里）
domain: gov
status: deferred
severity: SHOULD
owner: /gov-change loop
trigger: 下一个「真设备轮包与他包同分支并存」的合并（多 Pod 池模型下常态）；或任何一次实际发现某包的 deviceOutcome 申报路径仅由他包改动满足的案例；或 launch-card 的包级 base ref 需要被机械消费的任何其它场合
opened: 2026-11-30
closed: ""
closedBy: ""
paths: [".claude/scripts/pre-merge-escalation-gate.mjs", ".claude/skills/kidpal-pod-launch-prep/SKILL.md", ".claude/agents/planner.md", ".claude/references/dev-loop.md"]
source: ["delivery/review/261129-gov-review-device-outcome-marker-scoping/PROPOSAL.md §7 OQ4 与主线程注记", "delivery/review/261129-gov-review-device-outcome-marker-scoping/events.jsonl seq=15", "delivery/taskpackages/261124-preset-points-config/pod-events.jsonl（agent-escalation 965b8000-60e8-4dd5-8ede-40c4c2ab3d97）", "delivery/taskpackages/261124-preset-points-config/launch-card.md（本包 base ref 行）"]
---

**问题陈述**：`pre-merge-escalation-gate.mjs` 的 deviceOutcome 判据用 `sourceDiffPaths` 做两项承重判断——`:499` 的 `touched`（diff 是否触及已登记的 host 不可编路径，决定 `device-outcome-declaration-missing` 与 `:515` 的非可见理由审查是否触发）与 `:525-526` 的 `coveredDiffPaths`（申报的 host 不可编路径是否**出现在本次合并 diff**，为空即 `device-outcome-path-not-in-diff` BLOCK）。而 `sourceDiffPaths` 的取值是 **`git diff --name-only main...<source>`（`:799-801`），即分支级、不是包级**。在多 Pod 池模型下一条常驻分支会承载多个包（本仓常态：`dev/pod-m2` 上 261124 起包时 `main...HEAD` 已含 93 件、30 个 commit、横跨 261124/261125/261128 与两件直修），于是两项判断都被他包改动污染。

**双向失真，一向严一向松**：

- **`touched` 过度归属（向严，无实害但会误伤）**：261124-preset-points-config 是**零固件生产面改动**的纯云端包（其包级 diff `bd6b6f54...HEAD` 的 `touched` = **0**），但分支级 `touched` 实测 = **3 件**（`firmware/main/application.cc`、`firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc`、`firmware/main/display/kidpal_render_node.cc`），三件全部来自同分支更早批次。后果是该包被 `:515` 要求提供「非用户可见」的实质理由（≥12 字、非占位符）——本包恰好写了一段 526 字的理由才过关；**若某个同型包的理由写得简短，就会被一条不属于它的 host 改动误拦**。
- **`coveredDiffPaths` 可被他包满足（🔴 向松，这是本条的承重风险）**：一个**真的**需要设备轮的包，只要同分支上**别的包**改过它申报的那件 host 不可编路径，`:526` 就判它「申报路径在 diff 里」而放行——它自己的 diff 可能根本没碰那件。即**设备轮申报的路径相关性可以被邻居包代证**。

**为什么现在还没出事**：向松那一侧被四道硬要件部分回拦——`device-round-evidence.md` 必须在场（`:531-532`）、`binaryRef` + `binarySha256` 必须对账成功（`:546`）、`sourceCommit` 必须等于合并 HEAD 或是其祖先（`:540-545`）、每条 `requiredRefs` 都必须有 PASS 目击（`:562`）。所以伪造成本不低。但 `:526` 这一条判据本身**已经失去它想表达的语义**（「你申报的路径确实被你这次改动碰了」），它现在表达的是「你申报的路径被这条分支上的某次改动碰了」。architect-reviewer 于 2026-11-30 设计审独立确认此为**真向松**、severity 中。

**证据（2026-11-30 实跑，非推理）**：

- `pre-merge-escalation-gate.mjs:799-801` 逐字：`const sourceDiffPaths = kind === 'devloop' ? (() => { try { return execFn('git diff --name-only main...' + source)...`。
- 分支级 vs 包级实测对照（在 `C:/AI/KidPal-pod-m2`）：`git diff --name-only main...HEAD` = **93 件**，其中 ∩ `verify-gates.json` 的 `deviceOutcomeGate.hostUncompilablePaths`/`Prefixes` = **3 件**（上列三件）；`git diff --name-only bd6b6f54...HEAD`（bd6b6f54 = 261124 的包级 base ref）= **42 件**，∩ 同集 = **0 件**。
- 该 3 件的归属：`application.cc` 与 `kidpal_render_node.cc` 与 `waveshare-s3-rlcd-4.2.cc` 均由同分支更早的直修与 261128 批改动，261124 的 changeManifest 17 件里无任何 `firmware/main/**` 生产面路径（其 3 件 firmware 触点全是 `firmware/main/test/*.acceptance.c`，只在 host 测试构建里编译、不进设备镜像）。

**修法方向（不预设结论，留给治理批裁）**：核心障碍是**包级 base ref 目前不是机读字段**——它只以散文形式存在于 `launch-card.md` 的「本包 base ref」行（`.claude/skills/kidpal-pod-launch-prep/SKILL.md` 步骤 7 的七要素之三，261124 的实例逐字为「`bd6b6f541720b267fa1f7397555d26bfbcec3381`（= 点火时 `git rev-parse HEAD`、包首提交父；常驻分支 `dev/pod-m2`）」）。候选：

1. **把包级 base ref 机读化**（`taskpackage.json` 新增字段，或 `board` 条目新增字段），闸的 `sourceDiffPaths` 改按 `<baseRef>...<source>` 计算。牵动面 = launch-card schema + `planner.md` 起包步骤 + `task-intake-and-slicing.md` 字段定义 + 闸；**须同时裁「base ref 缺失或不可解析时 fail-open 还是 fail-closed」**（存量包全部无该字段，fail-closed 会拦死所有存量包，fail-open 则回到今日行为）。
2. **只对 `coveredDiffPaths` 收窄**：保留分支级 `touched`（向严无实害），但 `:525-526` 改用包级 diff。改动面小，但需要先有 1 的机读字段。
3. **维持现状 + 显式记账**：在 `launch-card` 与 `planner.md` 写明「`coveredDiffPaths` 是分支级判据，同分支多包时不具包级判别力」，靠 reviewer/verifier 人工兜。成本最低但不消除向松。

**建议优先级**：中。不阻塞任何已知包（261124 的阻塞由 `261129-gov-review-device-outcome-marker-scoping` 的 T1 归属表解决，与本条不同根），但它是**向松**方向、且随多 Pod 池模型常态使用而暴露面持续存在。**建议与 `261129` 批 PROPOSAL §7 OQ2 的候选 (ii)（为「用户可见但零固件 diff」的包增加可诚实申报形态、把申报轴从「可见/不可见」布尔值改成「验证通道 = 固件真机轮 / live 冒烟 / 不适用」）**合批**——两者都要动 launch-card schema，合批可省一次 schema 变更与一轮文面同步。human 2026-11-30 已裁 OQ2「等下次实际撞再起」，故本条同为 deferred、不催办。

**邻域互指（同族但不同根，不得合并为一条）**：

- `ARQ-261129-frozen-expectations-outside-acceptance-glob`（同目录，2026-11-29 由 261124 包的 integrator 于 commit `d2321c61` 登记）治**写者侧**的机械边界与语义边界失配（scope-map 用路径 glob 代理「冻结验收」）；本条治**读者侧**的 diff 基线粒度失配（分支级当包级用）。两者同属「机械判据的粒度/代理与它要表达的语义不重合」族，修法面不相交。
- `261129-gov-review-device-outcome-marker-scoping`（gov 批，FROZEN v1.0）治**同一函数族的另一个缺陷**：`acceptanceDeviceMarkers` 不区分 marker 归属致前包 marker 泄漏绑定后包。该批**明确不修本条**（其 PROPOSAL §7 OQ4 判「feature 级会弄脏本批 diff 审与回滚边界」，reviewer 同判，human 裁「登记 debt、另批修」）。本条登记在该批之外、不在其 landing-manifest 内，以免实际 diff 超出已 FROZEN 的 manifest。

**登记位置说明（为何在 `dev/pod-m2` 而非 gov 树）**：`docs/debt/**` 不在 architect 的 scope-map allow 内（账本条目登记权归主线程，DEV-GOVERNANCE §6「收口义务 → 承载写点映射」表首行），且把本条加进 `261129` 批会让其实际 diff 超出已 FROZEN 的 landing-manifest（6 行，无 `docs/debt/**`）。故由主线程登记在发现它的树（`dev/pod-m2`），与同族的 `ARQ-261129` 相邻，随该分支合并进 main。

---

**2026-12-01 追记（append-only；来源 = `261129-gov-review-device-outcome-marker-scoping` 批的 landing-verifier 第二独立核验）**

本条原只记「闸的 diff 基线是分支级而非包级」。261129 批的 landing-verifier 在做**证伪尝试**时查出同一判据族里的第二个缺陷，主线程裁定挂进本条而非另立（同闸、同 `deviceOutcome` 判据族、human 已裁 OQ2/OQ4「等下次实际撞再起、可合批」），使升级触发条件进入可跟踪账本而不是只留在一份 FROZEN PROPOSAL 的留根里（那不是被跟踪的队列，会被遗忘）。

**缺陷（文件级粒度残余）**：261129 批的 T1 归属表是**按文件**归属的（`markerOwnership` 每行一个 `file` → 一个 `ownerChangeId`）。因此若晚包 B 把**自己的** `device-outcome: B-OWN` 追加进一件更早包 O 拥有的冻结验收件 X（X 已在归属表内 owner=O，且 O 的 `acceptanceTestsFile[]` 确列 X），则归属核验三条全过 → 整件被判「继承」→ **B-OWN 也一起被继承掉，B 逃掉自己的真机证据义务**。landing-verifier 实跑对照：WITH 归属表 `bindingRefs=[]`；WITHOUT（本批之前的行为）`bindingRefs=[OLD-1, B-OWN]`。

**可达性与主线程裁定**：landing-verifier 定性为「设计层已接受的已知残余、非落地缺陷、非转录失真」，并把「若判据是『任何可达逃逸即 BLOCK』则须 human 决定是否升级」交回不越权自裁。主线程裁**不 BLOCK、261129 批照常合并**，三条理由：① 该残余在 FROZEN 设计 §3.4 已被显式披露并 defer，且 §7 留根已写死升级触发条件（「一件冻结验收件承载两个不同 owner 的 marker」），reviewer 设计审与 landing-verifier 双独立核验均确认它不是落地偏差；② 触发需要后包**主动往一件已有归属的冻结件里追加自己的 device-outcome marker**，而同批落地的 `acceptance-author.md:36` T3 书写约定已明写「marker 属于写它的那个包」，正常流程下作者不会把自己的申报写进别人的件；③ 与该批实际治的缺陷相比方向相反——那批治的是**已经实际发生**的泄漏（261124 被 k4 的 `K4G-L1` 绑定，机械复现），而本残余是**尚未发生、需违反书写约定才可达**的假设面，为它 delay 一个已双重核验绿的修复不成比例。

**升级触发条件（本条的 trigger 因此扩为两事）**：(a) 原 trigger —— 下一个「真设备轮包与他包同分支并存」的合并，或任何一次实际发现 `coveredDiffPaths` 被他包改动满足的案例，或 launch-card 的包级 base ref 需要被机械消费的任何其它场合；(b) **新增** —— 任何包需要往一件**已在 `markerOwnership` 归属表内**的冻结验收件追加自己的 `device-outcome` marker 时（即一件件承载两个不同 owner 的 marker），此时文件级粒度不够，须升级为**行级归属**（261129 批 PROPOSAL §3.4 已 flag 的两条候选：拆行，或内联 `@changeId` 归属并配 ref 级对账）。

**修法方向候选（承 261129 批 PROPOSAL §3.4 与 landing-verifier 结论，不预设）**：① 行级归属（marker 语法扩为 `device-outcome: <ref>@<changeId>`）——注意 261129 批已排除过「内联 `@changeId` + 回填存量」的组合，其承重理由是 ref 级对账在本仓结构性不可满足（`261117` 的 `device-round-evidence.md` 只有 `SEI-A1` 与 `SCR-A8` 有 PASS，`SEI-A2/A3/A4` 从未被目击，若把「被继承的 ref 必须在 owner 证据件里有 PASS」设为前提，该件归属永远被拒 → 把可解阻塞换成永久死结）；故行级归属若要做，**对账判据必须重新设计**，不能照搬那条被排除的形态。② 归属表扩为 `{file, ownerChangeId, refs[]}` 三元（按 ref 而非按件归属），存量四行补 refs 即可，无需改 marker 语法、无需动任何冻结件。③ 与本条原有的「包级 base ref 机读化」合并处理（两者都要动 launch-card schema 与闸）。

**建议优先级**：中（与本条原有一致）。不阻塞任何已知包。与本条原有的分支级基线缺陷、以及 261129 批 PROPOSAL §7 OQ2 的候选 (ii)（为「用户可见但零固件 diff」的包增加可诚实申报形态、把申报轴从「可见/不可见」布尔值改成「验证通道 = 固件真机轮 / live 冒烟 / 不适用」）三者同族，**建议合为一批**（都要动 launch-card schema + 闸的 deviceOutcome 判据面）。

**SHA 追溯注记（2026-12-01）**：本条正文与 `ARQ-261129` 里引用的 `dev/pod-m2` 侧 commit SHA（如 `d2321c61`）在 261124 合并时已被 `merge-driver` 的强制 rebase 重写（rebase 会展平 `dev/pod-m2` 上那个 main→pod 的 merge commit 并重放全部非 merge 提交），旧 SHA 现为游离对象、不再是 main 的祖先。按 commit message 检索可定位新 SHA（如 `chore(261124): Step 11 收口`）。承重机器件不受影响：`verifier-evidence/rounds/r1-r3.json` 经核实**不含任何 40 位 SHA**，故 rebase 未使其失效。

**行号订正注记（2026-12-01 追加；来源 = `ARQ-261201` 比例化 review 的实读，主线程对 `:585`/`:611-612`/`:617-618` 三处做过复核）**：本条正文引用的闸行号是 261129 批插入约百行**之前**的旧号，现树已整体下移，逐条对应为 `:499`→`:585`、`:515`→`:599-604`、`:525-526`→`:611-612`、`:531-532`→`:617-618`、`:540-545`→`:626-631`、`:546`→`:632`、`:562`→`:648`、`:799-801`→`:910-912`。条文语义与定性不受影响，仅引用定位失效；后续执行按新号。
