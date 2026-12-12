# arch-change · 架构+契约面变更流程（review loop）

> 权威面：本文件是架构+契约面变更的流程 SSOT（261015-gov-review-face-loop-unify 立）；其中「Track B 制品义务」节为 `/arch-change` 与 `/gov-change` **两面 lane 共用的制品义务单源**（261026-gov-review-p2-anchor-template-cluster 批立，gov lane 经其流程文件指针消费，不复制）。入口命令 = `.claude/commands/arch-change.md`；对偶流程 = requirement-change.md（需求面）、gov-change.md（治理面）。统一元结构：**每面 = 起草/审稿对偶 + 纯编排主线程**。

## 立项与收敛度判断

1. **human 裁意图**——原话即起草依据（独立发起）；graph 发起（spine）则开场消费 faceMap / facePlan，不得要求 human 重述意图。
2. **收敛度判断**（human 立项时）：方向清晰（该变、收益与成本明确）→ 直接进起草审稿；方向未收敛（该不该变、收益与影响看不清楚）→ **Track A 段**（见下）。
3. **触契约探测**：变更是否改变端云数据格式 / shim API / 课表 MD 结构 / display 响应块——是则本批必须携带契约包三节（见「触契约分支」）。

## Track A 段判据（命中任一 → 走 Track A 段）

① human 立项时判断方向未收敛——该不该变、变更的收益与影响还看不清楚，需要先把方向讨论定下来；② architect-reviewer 评审中发现方向级缺口——方案存在未裁的根本分叉、收益与影响无法从方案判定（cover 不全），升级（只升不降）；③ 声明红队（human 或 architect 任一方）。**判据只看收敛度，不看触及面**：触及 §2.2 端云四层链路拓扑 / §2.3 端云职责划分 / 阶段划分 / §1.2 外部依赖增删等承重节，若方向清晰，走主路径即可——这些节由轻路径判据④保证必落主路径。

**Track A 段流程**（对抗机器，SSOT = arch-review-protocol.md）：主线程派 review-moderator 编排——architect 起草候选 → scenario-author 冻 charter → challenger↔defender 辩论 → adjudicator 裁定 → **human 拍方向**；收敛后流回起草审稿，内容不再重复四查（对抗机器已审得更深），落地走 Track B 后端。

## 起草与审稿

- **起草 = architect**（主线程派发；输入 = human 原话 / spine sources / 讨论记录，裸 prompt 停下反问）：Track B PROPOSAL（改法集）或 Track A 候选。
- **审稿 = architect-reviewer 四查**（**恒定，改一个字也审**）：① 意图保真（human 原话 → 文本表述）② 纪律合规（arc42 骨架 / 锚稳定规则 / 三份分工句——「指针不抄细节」「决策本体归 ADR.md」「数据格式归 contracts/」「需求与阈值归 requirements.md」）③ 撞车复核（与既有节 / ADR.md 既有条目 / 决策历史档冲突）④ 牵连面完整（反向锚牵连、联动文件、契约指针刷新、镜像句边界）。否回循环至过（architect 再改，状态留痕 PROPOSAL）。
- **判档 = architect-reviewer**（四查后）：轻路径 / 主路径，判据见下；**只升不降**。

## 轻路径判据（全部满足才可走轻）

① 零语义变化（不改任何机制/行为/拓扑/边界/阶段/阈值的含义）；② 改动性质限于：错字、排版、表述澄清、语言润色（可挂 `design-doc-polish` skill 执行）、锚行格式、指针刷新（版本号/日期/链接）、旧→新节号映射维护；③ 不触 `docs/contracts/**`；④ 不触 architecture.md §1.2 外部依赖清单、§2.2 拓扑图、§2.3 端云职责划分、§5.x 视图结构、§9 演进路线。**命中任一否定 → 主路径；评审中发现语义成分 → 只升不降。**

## 轻路径落地通道（R1-F3 / R2-F1）

轻路径批同样建 change 目录（token 同 `gov-review` / `arch-review` 命名槽），含**瘦制品五件**——瘦 PROPOSAL（Status 行 + 改法清单表 + 判档依据节）、§7 评审 GREEN、landing-manifest（数行）、瘦 architect-landing-summary（packet-id + manifest 复述 + claimed 清单，数行——landing-fidelity-check.mjs 结构门硬要求件）、landing-verdict PASS；升级闸 kind=gov 机锚（FROZEN + GREEN + verdict）全数在场、**闸零改动**；retro 豁免（瘦 PROPOSAL 尾节一行记由，复盘并入 cadence loop-retro）。**轻的是文书重量，不是核验重量**——独立核验与过闸纪律对轻批一分不减。

## 实现追平通道（文档追平已合并的实现）

> 来源：261212-gov-review-docs-sync-lane。对象是一种特定的变更：实现包（开发循环为一次实现工作建的任务包）已经合并进本地 main，设计文档（`docs/architecture.md` 与 `docs/requirements.md`）对这次实现的描述已经落后，只需要把文档改成与实现一致。本节是这条通道的流程单一权威，其它文件只放一句指向或例外。它按「来源」判定，不经过轻 / 主判档：轻路径要求零语义变化，而追平通常要改机制描述与处置状态。「Track B 制品义务」一节规定的落地摘要结构两件与验证集回填，对追平批不适用。

**同步方案从哪来**：实现包收口时，integrator 在该包 `docs-delta.md` 的「文档同步方案」小节逐条写下设计文档的过时位置与改法（五列：文档位置 / 现在写的什么 / 应改成什么口径 / 依据 / 备注；写法见 [dev-loop.md](dev-loop.md) 的 docs-delta 条目）。追平批直接照这份方案改文档。

**适用判据（全部满足才可走）**：

1. 来源是一个或多个已合并进本地 main 的实现包，其 docs-delta 留有逐条同步方案。
2. 改动对象只有 `docs/architecture.md` 与 `docs/requirements.md`：没有代码、没有 `docs/contracts/**`、没有 `docs/ui/**`、没有新增架构决策记录条目。
3. 每一条改动都能指回一份开发期已经过审的依据（验收断言、评审包的某一节、计划文件的技术方案节、human 裁决的留痕位置），改文档时不需要做新的设计取舍。
4. 没有改验收标准、非功能需求、story 的增删与结构、触 UI 的需求；没有触及 `docs/architecture.md` 第 1.2 节外部依赖清单、第 2.2 节拓扑、第 2.3 节端云职责划分、第 9 节演进路线。
5. 落地前的新鲜度核对通过（见下）。
6. 改后的设计文档不与 `docs/contracts/**` 的现行规定产生新的不一致（见下文的契约漂移护栏）。

**流程**：

1. **启动**：追平批不需要单独的 human 立项确认——立项意图已由 human 2026-12-12 的原话给出（「下一个文档同步批 就直接拿着当时的同步方案去修改文档」），逐批再问一次没有新增信息。启动方式有两种：human 一句话启动；或者主线程在来源实现包合并进本地 main 之后主动启动，并在批记录里写明来源包与启动依据。主线程建一个非 main 分支的工作树和批目录 `delivery/review/<YYMMDD>-arch-review-<短名>/`。追平批触面虽然是二（需求与架构），仍不建跨面登记文件（spine，触面不少于两面的变更通常要建的登记文件）。
2. **照方案改文档**：architect 逐条核对同步方案，直接修改两份设计文档，同一次提交里完成版本记录（见下）。它同时写一份瘦批记录：标题下一行固定写「类型：实现追平」（变更索引把带 `arch-review` 记号的批混列在同一个清单里，靠这一行人工区分）；头部标 `> **gov-flow**: direct-implementation`；正文列来源包、逐条同步条目、新鲜度核对结果、契约漂移核对结果、边界自查，以及一个 landing-manifest 围栏块：每行写「路径 | architect | ordinary」三列（路径、实施归属、保护标记），可以再加一列短理由，只列本批要改的设计文档，例如 `docs/architecture.md | architect | ordinary | 本批只改架构文档`。行形态与治理面常规批相同（见 [gov-change.md](gov-change.md)「轻量 scope 与机械凭据」一节），合并闸要求实际改动都落在清单内。修改 `docs/requirements.md` 时按 write-story 技能的完稿自检执行。然后提交真实 commit。
3. **一次独立评审**：architect-reviewer 审真实改动，自写评审段，核对五项：
   - 来源与新鲜度：来源包已合并；方案引用的现文仍在文档中原样存在；方案引用的实现位置（函数、常量、文件）现读仍成立，没有被回滚。
   - 依据可追溯：逐条核方案的「依据」列确实指向一份开发期已经过审的制品，而不是收口时补写的说辞。这是防止未经评审的实现决定借补文档变成既成事实的最后一道人工检查。
   - 忠实：改后的文字与实现事实一致，不写出证据支撑不了的结论（例如没有做线上验证的，不得写成「已闭合」）。
   - 边界：没有改验收标准、非功能需求、story 的增删与结构、触 UI 的需求，没有触及判据 4 列出的承重章节，没有引入设计文档里原先没有的新决定，也没有与 `docs/contracts/**` 的现行规定产生新的不一致。
   - 牵连：架构文档与需求文档互指的句子、头部版本指针、版本记录行都已同步，锚引用检查通过。

   结论行写 verdict，并各用一行写 reviewedCommit 与 reviewedTree（两个值各是 40 位小写 SHA，树哈希取该提交对应的 Git tree）；评审之后只改批目录内的文件。评审不通过的条目按下表转出。
4. **合并**：主线程在批记录状态行标 FROZEN，跑 `node .claude/scripts/spec-anchor-check.mjs` 与前置升级闸，在落地提交之前跑 `node .claude/scripts/changes-index.mjs --upsert <批编号>`，放行后合并本地 main。

**FROZEN 在这里的含义**：追平批的 FROZEN 状态行由主线程在评审结论为 GREEN 之后标注，只是合并闸核对的机读凭据，做法与治理面常规批相同（[gov-change.md](gov-change.md) 常规流程第 3 步）。Track A 段里的「human 盖 FROZEN」（[arch-review-protocol.md](arch-review-protocol.md)「定稿 → 冻结 → 核验 → landing」一节，该节只适用于 Track A 段）是 human 对方向的冻结。两者字面相同、分属不同流程，不互相援引；追平批不进 Track A 段。记号不换，但状态行有固定写法：行首写 `**状态：FROZEN v` 加「数字.数字」的版本号，版本号后面可以接日期与说明，例如 `> **状态：FROZEN v1.0 · 2026-12-12`。前置升级闸只认这个形态：只写 `FROZEN` 而不带版本号，或者用英文 `Status`，都不会被识别为已冻结。

**追平批不做的事**：不建跨面登记文件；需求文档的修改不另走需求面流程，不派 story-author 与 requirement-reviewer；human 不盖 FROZEN；不写 landing-summary 与 landing-verdict；不派 landing-verifier；不做事后复盘；需求文档头部不进入 updating 在途状态（改动始终在非 main 分支上，主干上的文档一直是 frozen）。事件流文件不强制（合并闸与变更索引都不读它）。

**两份设计文档的版本记录**：

- `docs/requirements.md`（本批改了它时）：在第 9 节版本表最上方追加一行，版本号在当前最新版本上顺延加一，变更列以「实现追平」开头并写明来源包编号，依据列写追平批编号；头部「当前版本」行与状态行在同一个提交里改成新的 frozen 版本号与日期。版本表只追加、不改写旧行。
- `docs/architecture.md`：在第 12 节变更记录表最上方追加一行，批编号即定稿标记，改动面列写节号，依据列写来源包编号。头部定名行里指向需求版本的那一处，在本批改了需求文档时同步到新版本号。

**不能走这条通道的情况与去向**：

| 情况 | 去向 |
|---|---|
| 涉及 `docs/contracts/**` | 本文件的触契约分支：契约包随批原子落地，合并过机械闸；本通道不开放 |
| 改后的设计文档会与 `docs/contracts/**` 的现行规定不一致（典型：架构文档里对端云数据格式、display 响应块的描述） | 本文件的触契约分支 |
| 实现时做了设计文档里没有、开发期也没有经过任何评审或裁决的新决定，补文档需要做设计取舍 | 本文件的主路径；方向没有收敛的，进 Track A 段 |
| 需要新增架构决策记录条目，或需要触及第 1.2、2.2、2.3、9 节等承重章节 | 本文件的主路径 |
| 需要改验收标准、非功能需求、story 结构，或涉及触 UI 的需求 | `/requirement-change` 对应的档 |
| 方案写下后，设计文档被别的批次改过（方案引用的现文找不到了） | 该条退出追平批：重写方案后另起追平批，或按上面几种情况转原流程 |
| 方案写下后，实现代码又改过或被回滚 | 该条作废；文档以现行实现为准，需要时重新评估走哪条流程 |

**契约漂移护栏**：追平改动只能让设计文档向实现看齐，不能让设计文档与契约文档之间出现新的不一致。本仓没有机械核对设计文档与契约文档是否一致的脚本（[contracts.md](../rules/contracts.md) 已记录这一缺口，现行口径是人工核对并如实记录），所以这道护栏用人工核对加现有检查实现：architect 在批记录里写一行「契约漂移核对」，逐条说明改动是否涉及端云数据格式、shim API 等契约规定的内容，涉及的写出核对的契约节号和一致的依据；现有的两个检查照跑——`node .claude/scripts/spec-anchor-check.mjs`（两份设计文档之间的锚引用）与 `node .claude/scripts/contract-lint.mjs`（契约文件自身的结构完整性）。architect-reviewer 评审时复核这一行。

**新鲜度核对与按序应用**：architect 动手前、architect-reviewer 评审时各做一次，核对三件事：来源包已合并；每条方案的现文仍在文档中原样存在；每条方案引用的实现位置现读仍成立。任一条不成立，该条不进入本批，并在批记录里写明去向，其余条目可以继续。同一个章节有多条方案，或者一批合并了多个实现包的方案时，条目按顺序逐条应用：每应用一条之前，都以已经被前面的条目改动后的文档为准重新核对现文，不拿改前的文本一次核完全部。

## Track B 制品义务（landing-summary 结构两件 + 验证集实跑回填）

> 本节 = 两面 lane（`/arch-change` 与 `/gov-change`）Track B 落地的**制品义务**单源；本面恒由主线程 packet-bound 执行，gov 的受限作者通道见 `gov-change.md`。轻/主路径同义务——轻批的瘦 summary 不豁免本节两件。

**① landing-summary 结构两件**（`landing-fidelity-check.mjs` 硬失败条目 3 / 7，缺一即核验 FAIL）：

- 引字面 `packet-id` token，且同文引被批 review id（`gov-review-<id>` / `arch-review-<id>`；A9 packet-binding）。
- 含 `landing-manifest` 围栏块：一行一个 canonical 目标路径，恰 = FROZEN PROPOSAL §2 各 T 目标文件锚清单并集（条件锚按裁断裁剪）。

骨架 = `docs/templates/architect-landing-summary.template.md`（复制勿手写；七步第 4 步与本文件同指针）。两件原只活在门脚本与先例文件里——260928 / 261021 两批 summary 首跑各 FAIL 一轮（ARQ-260928 / ARQ-261021），成文即消。

**② 验证集预期值实跑回填（ARQ-261021-proposal-assert-expectations）**：human 2026-10-26 裁适用范围扩至本 PROPOSAL 内所有实测数字。

§5 每条断言的预期值 = 起草期**实跑输出**回填（命令 + 关键输出 verbatim 留痕），禁止推算；适用范围 = 本 PROPOSAL 内所有实测数字（§5 断言、脚本与表格数字、census 计数一律现算，不得由另一套原型代跑）。落地期实跑若与预期有字节差异，以落地实跑为准覆写 §5 并在 PROPOSAL §7 留痕。

## 触契约分支

架构变更改变端云数据格式 / shim API / 课表 MD 结构 / display 响应块 → PROPOSAL 改法集必须含**契约包三节**（proposedContractDiff / impact / validationPlan，字段名沿 architect-reviewer 输出格式），契约 diff 与架构改动随批原子落地；纯契约变更（无架构配套）同样以本 loop 为入口。四分类枚举权威 = `.claude/rules/contracts.md`（五值）。**无人类签字门**——契约防线 = Bash 重定向写恒拦 + 实现面 agent 与 dev-loop 会话禁写不变 + architect 起草 / review-moderator 编排写权维持 scope-map 现状（落地恒归主线程 packet-bound）+ 合并机械凭据闸（`pre-merge-escalation-gate.mjs`：契约 diff 须有 FROZEN PROPOSAL + PASS verdict + manifest 覆盖三件联立凭据）。

## 定稿载体

- 架构内容变更的定稿标记 = **`docs/architecture.md` 文末「变更记录」节的 changeId 行**（不引入文档版本号；无状态行——PROPOSAL 模式下评审期架构文件不被触碰）。
- 消费保护：`launchPreconditions` 的「支撑语义 → `docs/architecture.md` 已冻结」判据 = 变更记录节对应 changeId 行在场（文句约定，机械齿留根）。
- 镜像句接缝：需求面批的**逐字镜像**句随需求面流程审、本 loop 不重复审（spine `anchors.arch` 记一笔）；超出逐字镜像（改了机制描述）→ 升格为架构面变更，走本 loop。

追平批的角色分工是：architect 照同步方案改文档并写批记录，architect-reviewer 做一次独立评审，主线程标 FROZEN 状态行、跑闸并合并（见「实现追平通道」节）。

## 角色分工

| 角色 | 职责 | 禁止 |
|---|---|---|
| 主线程 | 派发 + packet-bound landing + 状态翻转 + 记账（四面纯编排） | 不起草变更内容；不改 reviewer 判决；不跳否回循环 |
| architect | 起草（PROPOSAL / 候选 / 契约包三节） | 不落 canonical（写入 ≠ 冻结）；不自评；自改递归须 human |
| architect-reviewer | 四查 + 轻/主判档 + Track A 段升级判定 + Track B 评审循环 | 不落 canonical；不批内容；与 architect 不得互兼；判档不自证 |
| review-moderator | Track A 段编排（对抗机器） | 不判档、不落地 |
| human | 立项裁意图与收敛度 + Track A 段拍方向 + 例外升级 | — |

语义权威恒 = human。尾句：触 `docs/contracts/**` 的变更是本 loop 的触契约分支，不再有独立契约门。
