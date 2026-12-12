# PROPOSAL · 261212-gov-review-docs-sync-lane

> **状态：FROZEN v1.0 · 2026-12-12（主线程凭设计评审第 2 轮 GREEN 标注；冻结意图、边界、关键方案与验收标准，不冻结未来字节）**
> **gov-flow**: direct-implementation
> **范围：为「实现已合并、设计文档追平实现」这一类变更立一条常设的轻量通道（下称「实现追平通道」），并规定开发循环收口时如何留下可供直接照改的「文档同步方案」。改动只涉及流程文件与指令根的规则文字：`.claude/references/` 下的流程说明、对应的三个命令文件、integrator 的定义、一条路径规则，以及指令根和治理总览里的路由句。不改任何脚本、闸、scope-map、settings，不新建命令、制品类型或目录，不改 `docs/contracts/**` 的任何规定。**
> **设计依据：human 2026-12-12 原话（本批 `events.jsonl` seq=1）「简化，同时 优化gov 流程，定义补文档这种情况怎么处理，比如开发包过程种实现了和当前设计文档不一样的地方，开发过程种应该通过架构review了，review过程种就让他标出来文档哪里要同步，下一个文档同步批 就直接拿着当时的同步方案去修改文档」。本文引用的行号均为起草期在 `C:/AI/KidPal-gov-docs-sync`（基于本地 main `d5a5e754`）实读所得。**
> **修订 v0.2**：按设计评审的六条必改项（F1–F6）与七条建议项（S1–S7）修订了方案正文，逐条处置见 §8；开放问题已按评审结论改为已裁状态（§7）。

名词说明：「设计文档」指 `docs/architecture.md`（架构：怎么造）与 `docs/requirements.md`（需求：产品是什么）两份文件；「实现包」指开发循环（dev-loop）为一次实现工作建的任务包，家在 `delivery/taskpackages/<包编号>/`；「docs-delta」是每个实现包收口时必交的一份文档同步清单（`docs-delta.md`）；「spine」是触面不少于两面的变更在 `delivery/intake/` 下建的跨面登记文件；「architect-reviewer」是与起草者 architect 分离的独立审稿角色；「前置升级闸」是合并本地 main 之前必须通过的机械检查脚本 `pre-merge-escalation-gate.mjs`；「direct-implementation」是治理面常规批已经在用的一种流程标记，写在批记录头部，合并闸凭它核对评审结论与评审钉点后放行。

## 1. 目标与非目标

### 目标

1. 开发循环收口时，把「设计文档哪些位置会过时、应改成什么口径、依据是什么」写成一份能直接照着改文档的同步方案，落在既有制品 docs-delta 里，不新增制品类型。
2. 以后按同步方案修改设计文档的批次（下称「追平批」）有常设通道：入口是 `/arch-change`，architect 照方案直接改，architect-reviewer 只做一次独立评审，通过即合并。
3. 追平批不再需要：跨面登记文件（spine）、需求面单独走一遍档 1 流程、human 逐批冻结、第二独立核验（landing-verifier）、落地摘要与落地裁定两份文书、事后复盘。
4. 指令根里关于「架构+契约面沿用主路径、核验与复盘义务不变」的句子，为追平批写明例外，规则正文写进流程文件，指令根只留一句路由指引。

### 非目标

- 不改契约面的任何规定：涉及 `docs/contracts/**` 的变更仍只能走 `/arch-change` 的触契约分支，并过合并机械闸。
- 不改轻路径与主路径的判据与落地方式；追平通道是一条按「来源」判定的独立通道，不是把追平批并入轻路径（理由见 §2.5）。
- 不给开发期的同步方案加新的机械检查：是否写下方案、写得好不好，仍靠流程文字约束，并如实标明这一点（见 §3.1）。
- 不改 architect 与 architect-reviewer 两个角色的定义文件，不改 scope-map、settings、任何脚本与闸。
- 不改写现有批次 `261212-oneshot-marker-spec-sync` 的处置：它按 human 当日临时授权的简化方式收口，本批不为它补走任何流程，只为以后的同类情况立规则。

## 2. 现状与实证

### 2.1 同一天出现的两个实例

- **实例一（走了重流程）**：实现包 `261212-oneshot-wrapper-machine-marker` 合并并部署之后，只需把两份设计文档里几处与实现不一致的描述改成与实现一致。现行流程下的路径是：跨面入口落一份 spine（`delivery/intake/261212-oneshot-marker-spec-sync.md`，其 faceMap 记「触面 = 2（需求 + 架构）」），需求面走 `/requirement-change` 档 1，架构面走 `/arch-change` 主路径。架构面的起草稿自评「主路径」，理由是轻路径判据①「零语义变化」不满足——它要改的是消息形态的描述和一条残余申报的处置状态（起草稿见 `C:/AI/KidPal-pod-m2/delivery/review/261212-arch-review-oneshot-marker-spec-sync/PROPOSAL.md:26-29`；该文件在治理工作树所基于的提交里尚不存在，起草时读自 `C:/AI/KidPal-pod-m2`）。主路径的原定步骤是 human 盖 FROZEN、landing-verifier 核验、事后复盘。human 质疑流程过重后，选了「简化」：只做一次独立评审，后三步经 human 明示跳过、仅本次有效（同上 `:3-4`）。
- **实例二（没有经过评审）**：同日提交 `880965ee` 把另一批已部署的实现同步进 `docs/architecture.md`，提交说明逐字写着「跳过流程 + 授权方：human 2026-12-12 明示「架构文档只是同步，不用走那个流程了，改吧」——未走 /arch-change，未写 ADR」。
- 两个实例说明同一件事：现行规则下，「补文档」只有两端可选——完整重流程，或者经 human 授权跳过评审直接改。中间缺一条「做一次独立评审、其余环节不做」的常设通道。

### 2.2 开发循环里已有可复用的载体

- `delivery/taskpackages/<包编号>/docs-delta.md` 已经是每个实现包收口时的必交制品：哪些文件必交由 `.claude/scripts/lib/governance-gate-shared.mjs:56-60` 的 `closeoutRequiredFiles()` 定义（编号日期不早于现行起点的包返回 `docs-delta.md` 与 `review-packet.md` 两项），`.claude/scripts/closeout-check.mjs:258` 消费这份清单。检查只看文件是否存在，不看内容。流程文件对它的定义只有一句：「需要归档回 canonical docs 的变更，或无需更新理由」（`.claude/references/dev-loop.md:151`）。
- 触发实例的 docs-delta 已经把过时位置列全：第 ④ 节用四列表格逐条写了「路径:行、现在的过时内容、为何过时、去向」，并单列了两处「查过且不需改」的位置（`delivery/taskpackages/261212-oneshot-wrapper-machine-marker/docs-delta.md:23-36`）。它的不足有两点：一是「去向」列只写到「后续架构面 `/arch-change` 批次同步」，没有写「应改成什么口径」，下一个批次还得重新调查；二是没有逐条写明依据。这份文件头部还写着 integrator 对两份设计文档「零写权、零 diff」（同上 `:3`），这与既有裁定一致（integrator 定义第 2 步：「spec 面……漂移检出 → 交 architect 更新、零自改」，`.claude/agents/integrator.md:36`；`docs/DEV-GOVERNANCE.md:234`）。
- 结论：同步方案的载体用 docs-delta 即可，只需把「去向」一列升级为完整的同步方案，不需要新文件类型。

### 2.3 关于「由谁在开发期标出来」

开发循环里有三处 architect 参与的评审，时点都在实现之前或实现之中：开工前的分流评审（`.claude/references/change-triage.md`）、起包后的技术预评（`.claude/agents/planner.md` 第 1g 步）、纳米档的事后白盒复核（同文件第 10c 步，仅纳米档）。它们发生时最终代码还没有定型，只能预告哪些文档位置可能过时。对「最终改了什么」看得最全的时点是 integrator 收口：它此时执行文档同步核对并写 docs-delta。因此本设计把「写同步方案」的义务落在 integrator 收口这一步，架构评审的预告作为它的输入；方案内容本身在追平批由 architect-reviewer 独立审。这一点与 human 原话里「架构评审过程里标出来」的说法不完全相同；设计评审已采纳这个默认，结论与依据见 §7 第 1 条，另需 human 用一句话确认。

### 2.4 追平批可以直接复用的机械面（零脚本改动）

- **合并闸**：前置升级闸按批目录判定类型——存在 `delivery/review/<批编号>/` 即按治理类处理（`.claude/scripts/pre-merge-escalation-gate.mjs:879-883`）。批记录头部带 direct-implementation 标记时，闸核对四件事：状态行标了 FROZEN、最后一条评审结论为 GREEN、评审钉点（reviewedCommit 与 reviewedTree）与 Git 一致且是待合并分支的祖先、实际非证据改动全部落在批记录的 landing-manifest 范围内（同文件 `:173-205`、`:824-833`）。这套核对不依赖批目录名里的记号，也不要求 landing-verifier、landing-summary 或 landing-verdict 文件。
- **变更索引**：`changes-index.mjs` 对带 direct-implementation 标记的批，直接从批记录推导是否已落地，不读旧的 landing-verdict（`.claude/scripts/changes-index.mjs:203-208`）；目录名断言只要求含 `gov-review` 或 `arch-review` 记号（同文件 `:543`）。
- **写权**：architect 的可写范围已包含 `docs/requirements.md`、`docs/architecture.md` 和带 `arch-review` 记号的批目录（`.claude/scope-map.json:163-164`、`:168`）；architect-reviewer 可写带 `arch-review` 记号的批目录下的 `PROPOSAL.md`（同文件 `:260-266`）。触发实例的起草稿已经记录过一次由此产生的摩擦：派发路径不带记号时写不进去，只能落到带 `arch-review` 记号的目录（起草稿 `:18`）。
- **文字检查**：`node .claude/scripts/spec-anchor-check.mjs` 核对两份设计文档之间的锚引用不断裂，追平批落地前照跑。
- 结论：追平批只要落在 `delivery/review/<YYMMDD>-arch-review-<短名>/` 目录、批记录带 direct-implementation 标记，就能原样使用上述全部机械面。

### 2.5 与轻路径、主路径的关系

现行轻路径的判据是「零语义变化」，改动性质限于错字、排版、澄清、指针刷新（`.claude/references/arch-change.md:23-25`）。追平批改的是机制描述与处置状态，按这条判据必然落到主路径——触发实例的自评正是如此。轻路径即便适用，仍要求瘦制品五件，其中包括落地摘要与落地裁定（同文件 `:27-29`）。所以追平批并入轻路径解决不了问题：它要省的不是文书厚薄，而是评审前后的环节（跨面登记、需求面单独走流程、human 冻结、第二核验、复盘），并直接复用治理面常规批已经跑通的机械凭据。追平通道因此另立一条，按「来源」判定：来源是已合并实现包留下的同步方案，且满足 §3.4 的全部判据。

## 3. 关键方案

### 3.1 开发期：同步方案写进 docs-delta

integrator 在收口的文档同步核对（`.claude/agents/integrator.md` 第 2 步）里，对设计文档的每一处过时位置写一条同步方案，放在 docs-delta 的一个固定小节「文档同步方案」下。每条一行五列：

| 列 | 内容 |
|---|---|
| 文档位置 | 文件路径加节号，行号只作辅助（行号会随后续改动漂移） |
| 现在写的什么 | 引用现文的关键片段，供追平批落地前逐字核对 |
| 应改成什么口径 | 目标文字或口径，写成别人不看代码也能照改的程度 |
| 依据 | 本包编号，加一份开发期已过审的依据或证据：验收断言编号、评审包的某一节、计划文件的技术方案节、human 裁决的留痕位置 |
| 备注 | 可空；查过且不需改的位置也在这里单列一行并写明理由，避免下次重复调查 |

没有设计文档漂移时，该小节写 `none` 加一句理由，以区分「没写」和「没有」。

这份方案与开发期架构评审的衔接分两段：起包后的技术预评（planner 第 1g 步）应当在技术方案意见里预告哪些设计文档位置可能因本包而过时，这是应然的期望，不新增产出件，漏写不判红；integrator 收口时以这份预告为输入，逐条对照最终改动后写下定稿的同步方案。这样「评审时标出来」与「收口时定稿」各占其位，后者的依据是它对最终改动的完整视角。planner 定义文件里第 1g 步的文字本批不改，预告这一期望写在 docs-delta 的定义处（见 §3.5）。

需要如实说明的局限：docs-delta 只检查存在性、不检查内容，所以「是否按五列写了方案」没有机械检查，靠流程文字约束。本批不补这道检查，复查的触发条件写在 §7 第 2 条。

### 3.2 追平批的流程

1. **启动**：追平批不需要单独的 human 立项确认。依据是 human 原话「下一个文档同步批 就直接拿着当时的同步方案去修改文档」——立项意图已经由这句话给出，逐批再问一次确认没有新增信息。启动方式有两种：human 一句话启动；或者主线程在来源实现包合并进本地 main 之后主动启动，并在批记录里写明来源包与启动依据（引用上述原话和本节）。主线程建一个非 main 分支的工作树和批目录 `delivery/review/<YYMMDD>-arch-review-<短名>/`。追平批触面虽然是二（需求与架构），仍不建跨面登记文件；这是常设的例外，不依附于「human 明示跳过流程的一次性操作」那条免建条款。
2. **照方案改文档**：architect 逐条核对同步方案并直接修改两份设计文档，同一次提交里完成版本记录（见 §3.3）。它同时写一份瘦批记录：标题下一行固定写「类型：实现追平」（变更索引把带 `arch-review` 记号的批混列在同一个清单里，靠这一行人工区分）；头部标 direct-implementation；正文列来源包、逐条同步条目（沿用五列）、新鲜度核对结果、契约漂移核对结果、边界自查，以及只含两份文档路径的 landing-manifest。修改 `docs/requirements.md` 时按 write-story 技能的完稿自检执行。然后提交真实 commit。
3. **一次独立评审**：architect-reviewer 审真实改动，自写评审段，核对五项：
   - 来源与新鲜度：来源包已合并进本地 main；方案引用的现文仍在文档中原样存在；方案引用的实现位置（函数、常量、文件）现读仍成立，没有被回滚。
   - 依据可追溯：逐条核方案的「依据」列确实指向一份开发期已经过审的制品（验收断言、评审包的某一节、计划文件的技术方案节、human 裁决的留痕位置），而不是收口时补写的说辞。这是防止「未经评审的实现决定借补文档变成既成事实」的最后一道人工检查。
   - 忠实：改后的文字与实现事实一致，不写出证据支撑不了的结论（例如没有做线上验证的，不得写成「已闭合」）。
   - 边界：没有改验收标准、非功能需求、story 的增删与结构、触 UI 的需求，没有触及 §3.4 列出的承重章节，没有引入设计文档里原先没有的新决定；改后的设计文档没有与 `docs/contracts/**` 的现行规定产生新的不一致（见 §3.4 的契约漂移护栏）。
   - 牵连：架构文档与需求文档互指的句子、头部版本指针、版本记录行都已同步，锚引用检查通过。
   
   结论行写 verdict，并各用一行写 reviewedCommit 与 reviewedTree。评审不通过的条目按 §3.4 转出。
4. **合并**：主线程在批记录状态行标 FROZEN，跑 `node .claude/scripts/spec-anchor-check.mjs` 与前置升级闸，在落地提交之前跑 `node .claude/scripts/changes-index.mjs --upsert <批编号>`（与 `.claude/references/gov-change.md:29` 的顺序一致），放行后合并本地 main。

   关于 FROZEN 这个记号，需要说明两种用法不同。追平批的 FROZEN 状态行由主线程在评审结论为 GREEN 之后标注，只是合并闸核对的机读凭据，做法与治理面常规批相同（`.claude/references/gov-change.md:15`、`docs/DEV-GOVERNANCE.md:146`）。Track A 段里的「human 盖 FROZEN」（`.claude/references/arch-review-protocol.md:184`；该节 `:179` 标明只适用于 Track A 段）是 human 对方向的冻结，由人亲自标注。两者字面相同、分属不同流程，不互相援引：追平批不进 Track A 段，不适用那一节。记号本身不换，因为合并闸按 `FROZEN` 字面识别状态行（`.claude/scripts/lib/governance-gate-shared.mjs:63-97` 的 `isFrozen`），换记号就要改脚本，超出本批范围。

追平批不做的事：不建跨面登记文件；需求文档的修改不另走需求面档 1 流程，不派 story-author 与 requirement-reviewer；human 不盖 FROZEN；不写 landing-summary、landing-verdict；不派 landing-verifier；不做事后复盘；需求文档头部不进入 updating 在途状态（改动始终在非 main 分支上，主干上的文档一直是 frozen）。事件流文件不强制（合并闸与变更索引都不读它）。「Track B 制品义务」一节（`.claude/references/arch-change.md:31-44`）规定的落地摘要结构两件与验证集回填，对追平批不适用；这一句要写进新增的追平通道一节，以免同一文件里前后矛盾。

一批可以同时消费多个实现包留下的同步方案。

### 3.3 两份设计文档的版本记录

- **`docs/requirements.md`**（本批改了它时）：在第 9 节版本表最上方追加一行，版本号在当前最新版本上顺延加一；变更列以「实现追平」开头并写明来源包编号；依据列写追平批编号。头部「当前版本」行与状态行在同一个提交里改成新的 frozen 版本号与日期。版本表只追加、不改写旧行的纪律不变（表头说明见 `docs/requirements.md:945`）。
- **`docs/architecture.md`**：在第 12 节变更记录表最上方追加一行，批编号即定稿标记，改动面列写节号，依据列写来源包编号（该表纪律见 `docs/architecture.md:568`）。头部定名行里指向需求版本的那一处（`docs/architecture.md:7`），在本批改了需求文档时同步到新版本号。

### 3.4 适用判据与边界

**走追平通道须同时满足**：

1. 来源是一个或多个已合并进本地 main 的实现包，其 docs-delta 留有逐条同步方案。
2. 改动对象只有 `docs/architecture.md` 与 `docs/requirements.md`：没有代码、没有 `docs/contracts/**`、没有 `docs/ui/**`、没有新增架构决策记录条目。
3. 每一条改动都能指回一份开发期已过审的依据（见 §3.1 的「依据」列），改文档时不需要做新的设计取舍。
4. 没有改验收标准、非功能需求、story 的增删与结构、触 UI 的需求；没有触及 `docs/architecture.md` 第 1.2 节外部依赖清单、第 2.2 节拓扑、第 2.3 节端云职责划分、第 9 节演进路线。
5. 落地前的新鲜度核对通过（见下）。
6. 改后的设计文档不与 `docs/contracts/**` 的现行规定产生新的不一致（见下文的契约漂移护栏）。

**不能走这条通道的情况与去向**：

| 情况 | 去向 |
|---|---|
| 涉及 `docs/contracts/**` | `/arch-change` 触契约分支，契约包随批原子落地，合并过机械闸；本通道不开放 |
| 改后的设计文档会与 `docs/contracts/**` 的现行规定不一致（典型：架构文档里对端云数据格式、display 响应块的描述） | `/arch-change` 触契约分支 |
| 实现时做了设计文档里没有、开发期也没有经过任何评审或裁决的新决定，补文档需要做设计取舍 | `/arch-change` 主路径；方向没有收敛的，进 Track A 段 |
| 需要改验收标准、非功能需求、story 结构，或涉及触 UI 的需求 | `/requirement-change` 对应的档 |
| 需要新增架构决策记录条目 | `/arch-change` 主路径 |
| 触及第 1.2、2.2、2.3、9 节等承重章节 | `/arch-change` 主路径 |
| 方案写下后，设计文档被别的批次改过（方案引用的现文找不到了） | 该条退出追平批：重写方案后另起追平批，或按上面几种情况转原流程 |
| 方案写下后，实现代码又改过或被回滚 | 该条作废；文档以现行实现为准，需要时重新评估走哪条流程 |

**新鲜度核对**：architect 动手前、architect-reviewer 评审时各做一次，核对三件事：来源包已合并；每条方案的现文仍在文档中原样存在；每条方案引用的实现位置现读仍成立。任一条不成立，该条不进入本批，并在批记录里写明去向；其余条目可以继续。同一个章节有多条方案，或者一批合并了多个实现包的方案时，条目按顺序逐条应用：每应用一条之前，都以已经被前面的条目改动后的文档为准重新核对现文，不拿改前的文本一次核完全部。

**契约漂移护栏**：追平改动只能让设计文档向实现看齐，不能让设计文档与契约文档之间出现新的不一致。本仓没有机械核对设计文档与契约文档是否一致的脚本（`.claude/rules/contracts.md` 已如实记录这一缺口，现行口径是人工核对并如实记录），所以这道护栏用人工核对加现有检查实现，不加脚本：architect 在批记录里写一行「契约漂移核对」，逐条说明改动是否涉及端云数据格式、shim API 等契约规定的内容；涉及的，写出核对的契约节号和一致的依据。现有的两个检查照跑：`node .claude/scripts/spec-anchor-check.mjs`（两份设计文档之间的锚引用）与 `node .claude/scripts/contract-lint.mjs`（契约文件自身的结构完整性）。architect-reviewer 评审时复核这一行；判定会产生新的不一致的条目，按上表转触契约分支。

### 3.5 需要同步的规则文字

| 位置 | 改法要点 |
|---|---|
| `.claude/references/arch-change.md` | 在「轻路径落地通道」一节之后新增「实现追平通道」一节，承载 §3.2 至 §3.4 的全部规则（启动方式、不做的事、FROZEN 两种用法的区别、版本记录、六条判据、转出去向、契约漂移护栏、新鲜度核对与按序应用）；该节显式写明「Track B 制品义务」一节（`:31-44`）对追平批不适用，消除同一文件内的矛盾；「角色分工」表前补一句：追平批由 architect 改、architect-reviewer 审一次、主线程标 FROZEN 并合并 |
| `.claude/commands/arch-change.md` | 第 1 步「立项」增加一个判别：输入是已合并实现包的同步方案且满足追平判据时，按追平通道推进，不需要单独的 human 立项确认（主线程可在来源包合并后主动启动，在批记录写明来源与依据），不建跨面登记文件；其余步骤前注明追平批不适用 |
| `.claude/references/requirement-change.md` | 三档判据表后补一句：文档向已合并实现看齐的修改不属于三档中的任何一档，随 `/arch-change` 实现追平通道一批落两份文档；头部状态机补一句：这类修改不进 updating |
| `.claude/commands/requirement-change.md` | 第 1 步「档位判定」补一句同上指向 |
| `.claude/references/change-intake.md` | 「免建例外」（`:12`，对象是 human 明示跳过流程的一次性操作）保持不动；在它旁边单列一条常设例外：实现追平批触面虽为二，仍不建跨面登记文件。常设的类别不并入一次性条款 |
| `.claude/references/change-triage.md` | 四面探测一条（`:11`）补半句：实现包合并后的文档追平不进本门，直接走 `/arch-change` 实现追平通道 |
| `.claude/commands/triage-change.md` | 第 1 步补同一句指向 |
| `.claude/references/dev-loop.md` | docs-delta 的定义（`:151`）扩写为：设计文档的过时位置逐条写同步方案（五列，见 §3.1），没有漂移写 `none` 加理由；并写明技术预评宜在技术方案意见里预告可能过时的文档位置，供 integrator 收口时对照（期望而非必交） |
| `.claude/agents/integrator.md` | 第 2 步（`:36`）在「交 architect 更新、零自改」之后补：同步方案由 integrator 写进 docs-delta 的「文档同步方案」小节；「交付证据」一节的文档同步结果一行补「含同步方案条数」 |
| `.claude/rules/repo-structure.md` | `:83` 一句中「架构+契约面与旧批仍用 landing-summary / verdict / retro 等既有制品」后加限定：实现追平批除外 |
| `.claude/references/architect-operating-model.md` | 「变更入口」一段（`:65-68`）补一句指向追平通道 |
| `AGENTS.md`（保护面） | 「四面入口」的架构+契约面一行（`:28`）末尾加半句路由指引；第 12 行「架构+契约面继续 Track B 后端」与第 19、20、21、33、40 行里关于架构+契约面沿用既有落地、核验、复盘义务的表述，共六处，各加「实现追平批除外」的限定 |
| `docs/DEV-GOVERNANCE.md`（保护面） | 「收口义务 → 承载写点映射」表的 spec 一行（`:234`）补：同步方案由 integrator 写进 docs-delta，落地走实现追平通道；「入口速查」表的系统 spec 一行（`:247`）补同一指向，并把批准列的「human 立项 ack」加一句例外：实现追平批不需要单独的 human 立项确认（与 §3.2 第 1 步一致）；第 187 行「架构+契约面走 Track B」与第 258 行「架构+契约面继续 Track B」两处各加「实现追平批除外」的限定 |

关于 `docs/DEV-GOVERNANCE.md` 另外三处提到 Track B 的句子为什么不动：第 8 行是 2026-10-29 治理面改版时留下的历史迁移注记，记录的是当时的事实，不是现行规则，改它等于改写历史；第 103 行是治理变更流程图里「流回该面 loop / Track B 落地后端」的节点，第 107 行讲的是进入 Track A 段的变更在方向收敛之后流向哪里，两处同属 Track A 段收敛后回流去向的描述。追平批不进 Track A 段，走不到这一步，这两处对追平批没有约束。

`CLAUDE.md` 经 `@AGENTS.md` 导入，不需要改。`.claude/agents/architect.md` 与 `.claude/agents/architect-reviewer.md` 有意不改：两个角色现有的职责与写权已经覆盖追平批。`.claude/agents/planner.md` 不改：技术预评里的文档位置预告写成期望，规则文字放在 docs-delta 的定义处，不给第 1g 步增加必交产出。`.claude/references/arch-review-protocol.md` 不改：第 184 行的「human 盖 FROZEN」只适用于 Track A 段，追平批不进那一段，两种用法的区别写在新增的追平通道一节里。

## 4. 保护边界

- 契约面的写防线、合并机械闸、触契约分支的规定一字不动。追平改动不得使设计文档与契约文档产生新的不一致，会产生的条目转触契约分支（§3.4 的契约漂移护栏）。
- 作者与最终审者分离不变：追平批的作者是 architect，审者是 architect-reviewer；主线程只做编排、状态标注与合并。
- 实现面代码仍然只能走开发循环：追平批不改代码，也不能借追平之名把未经评审的实现决定补成既成事实（§3.4 第 3 条判据、评审的「依据可追溯」一项与转出规则）。
- 不新造状态记号：追平批的 FROZEN 状态行沿用合并闸已识别的字面，两种用法的区别用文字说明（§3.2 第 4 步）。
- 不新增工程门：追平批复用前置升级闸的既有核对，闸的代码零改动。
- 不改 scope-map、settings、verify-gates、hooks、scripts。

## 5. 验收标准

**机械检查**（实施后在实施工作树运行，输出贴进批记录）：

1. 五项自检与基线一致，且脚本本身零改动（landing-manifest 里没有任何脚本路径）：
   - `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check`：132 条全过（起草期基线）。
   - `node .claude/scripts/changes-index.mjs --self-check`：退出码 0（基线共 57 条）。
   - `node .claude/scripts/landing-fidelity-check.mjs --self-check`：各分组 `ok: true`。
   - `node .claude/scripts/route-regression-check.mjs`：失败数为 0（基线 52 过 0 失）。
   - `node .claude/scripts/spec-anchor-check.mjs`：`ok: true`。
2. `node .claude/scripts/lint-descriptions.mjs` 的结果不因本批变红（命令文件的说明文字有改动，实施前后各跑一次对比）。
3. 文字核对（每条给出命令与输出）：
   - `grep -n "实现追平通道" .claude/references/arch-change.md` 命中新增的小节标题，且该节含以下内容：「不做」、「新鲜度」、「转出」、「依据可追溯」、「契约漂移核对」、对「Track B 制品义务」一节「不适用」的声明、对 Track A 段「human 盖 FROZEN」两种用法区别的说明、条目按序应用前重核现文的规定。
   - `AGENTS.md` 中含「架构+契约面继续 Track B 后端」「架构+契约面仍按既有 landing-lane 落地」「架构+契约面旧核验义务不变」「架构+契约面 retro 义务不变」「架构+契约面仍按既有 landing / verdict / retro 义务闭环」五句的行，同一行都含「实现追平」；「四面入口」的架构+契约面一行含指向 `.claude/references/arch-change.md` 实现追平通道的半句。
   - `AGENTS.md` 第 33 行（landing 通道）分两半核对：前一句「`/arch-change` 继续既有 packet-bound / author-implementation 与 landing-verifier 规则，不随治理面减法改变」之后带「实现追平批除外」；后半句「两条面都不改 author≠judge、契约凭据、合并闸和 remote 发布边界」保持原样，不含「实现追平批除外」。后半句对追平批同样成立，是有意不加限定。
   - `docs/DEV-GOVERNANCE.md` 中含「架构+契约面走 Track B」「架构+契约面继续 Track B」两句的行，同一行都含「实现追平」；「入口速查」表的系统 spec 一行含「不需要单独的 human 立项确认」或同义表述；第 8、103、107 行保持原样。
   - `grep -rn "文档同步方案" .claude/references/dev-loop.md .claude/agents/integrator.md` 命中 §3.1 的五列写法。
   - `.claude/references/change-intake.md` 含一条不依附于一次性免建条款的常设例外；`.claude/references/requirement-change.md`、`.claude/rules/repo-structure.md` 各有一处写明追平批的例外。

**一次人工核对**：以 `delivery/taskpackages/261212-oneshot-wrapper-machine-marker/docs-delta.md` 第 ④ 节的四条过时面条目为样本，对照 §3.4 的判据逐条判。预期结论：四条都满足追平判据，可以走追平通道；同时该表每条都缺「应改成什么口径」一列，说明新增这一列确有必要。

**后续观察（不作为本批的完成条件）**：第一个真实追平批按新流程走通并通过前置升级闸后，由主线程在对应批记录里记一笔；如果发现规则文字与实际操作不符，再起小的治理批修订。前 2 到 3 个真实追平批所依据的 docs-delta 是否都写了「文档同步方案」小节一并观察，触发条件见 §7 第 2 条。

## 6. landing-manifest

```landing-manifest
.claude/references/arch-change.md | architect | ordinary | 追平通道的流程单一权威，新增一节（含对 Track B 制品义务节不适用的声明）
.claude/commands/arch-change.md | architect | ordinary | 入口增加追平判别
.claude/references/requirement-change.md | architect | ordinary | 三档之外的例外与头部状态机例外
.claude/commands/requirement-change.md | architect | ordinary | 档位判定补一句指向
.claude/references/change-intake.md | architect | ordinary | 单列一条常设例外：追平批不建跨面登记文件
.claude/references/change-triage.md | architect | ordinary | 四面探测补半句指向
.claude/commands/triage-change.md | architect | ordinary | 第 1 步补一句指向
.claude/references/dev-loop.md | architect | ordinary | docs-delta 定义扩写（五列写法与技术预评预告的期望）
.claude/agents/integrator.md | architect | ordinary | 普通非评审角色定义：收口时写同步方案
.claude/rules/repo-structure.md | architect | ordinary | 证据层一句加限定
.claude/references/architect-operating-model.md | architect | ordinary | 变更入口补一句指向
AGENTS.md | main-thread | protected | 指令根：一句路由指引与六处例外限定
docs/DEV-GOVERNANCE.md | main-thread | protected | 治理总览：写点映射表与入口速查表各补一处，另有第 187、258 两行的例外限定
```

说明：本批目录 `delivery/review/261212-gov-review-docs-sync-lane/` 属于证据尾，不列入清单。清单是预计范围，实际非证据改动必须落在上述路径内；实施时发现需要改其它文件，先回评审说明理由。

## 7. 开放问题的结论（已按设计评审裁定）

五个开放问题评审均已给出结论，全部采纳方案默认；结论与依据如下，方案正文已按这些结论修订。

1. **同步方案由 integrator 在收口时写——采纳。** 依据：human 的目标是「留一份可照改的方案，下一批流程轻」，integrator 收口时看得全最终改动，方案更准；技术预评里的文档位置预告写成应然期望（§3.1），与收口定稿两段衔接，仍然兑现了「评审时标出来」的意思。因为措辞与 human 原话（说的是评审环节）不完全相同，主线程在把评审结果交给 human 时，请 human 用一句话确认；如果 human 坚持在评审环节当场写，需要给 architect 增加一个开发循环内的派发时点，回评审重新讨论。这次确认是一次性的，确认的对象是通道的机制设计；它与 §3.2 第 1 步规定的「追平批不需要单独的 human 立项确认」是两件事，不表示以后每个追平批都要再问一次 human。
2. **不补同步方案的存在性机械检查——采纳，复查的触发条件写死。** 依据：加检查要改 `closeout-check.mjs`，超出本批零脚本的范围；内容的好坏无法机械判断。触发条件：前 2 到 3 个真实的追平批所依据的 docs-delta 中，只要有一份缺「文档同步方案」小节，就回评审，评估在 closeout-check 里加一道存在性检查。
3. **需求文档的追平修改只由 architect-reviewer 一人审——采纳，附一个硬前提。** 前提是 §3.4 的边界（不改验收标准、非功能需求、story 结构、触 UI 的需求）被严格执行并由 reviewer 逐条核对；一旦触及，必须转 `/requirement-change` 对应的档，不得留在本通道。architect 修改需求文档时按 write-story 的完稿自检执行，这一点不变。
4. **批目录沿用 `arch-review` 记号——采纳。** 依据：新增记号要改 scope-map 与索引脚本的断言，超出本批范围。副作用是变更索引里追平批与架构评审批混列在同一个清单，用批记录里的「类型：实现追平」一行消解（§3.2 第 2 步）。
5. **一批可以同时消费多个实现包的同步方案——采纳。** 每条方案各自保留来源、依据和新鲜度核对；同一批里条目按顺序逐条应用，每条应用前重新核对现文（§3.4）。

## 8. 修订记录（v0.2，按设计评审处置）

| 评审项 | 处置 | 落在哪 |
|---|---|---|
| F1（证据引用失真） | 已改：docs-delta 的必交由 `closeoutRequiredFiles()` 定义、`closeout-check.mjs` 消费，删去不存在的文件名与行号 | §2.2 |
| F2（指令根第 12 行漏例外） | 已纳入限定目标，并加进文字核对 | §3.5、§5 |
| F3（治理总览第 187、258 行漏例外） | 已纳入限定目标并加进文字核对；写明第 8 行是历史迁移注记、第 107 行是 Track A 段回流专述，两处不动的理由 | §3.5、§5 |
| F4（与「Track B 制品义务」一节冲突） | 已在新节写明该节对追平批不适用，并加进文字核对 | §3.2、§3.5、§5 |
| F5（FROZEN 两种用法同词异义） | 已补说明：主线程据评审 GREEN 标注的是合并闸的机读凭据，与 Track A 段的 human 冻结分属不同流程；记号不换 | §3.2 第 4 步、§4 |
| F6（是否需要 human 立项确认） | 已写明追平批不需要单独的 human 立项确认，依据 human 原话；两种启动方式；入口速查表该行的批准列同步补例外 | §3.2 第 1 步、§3.5 |
| S1（免建条款的语义拉伸） | 采纳：在 change-intake.md 单列一条常设例外，不并入一次性免建条款 | §3.2 第 1 步、§3.5 |
| S2（依据可追溯） | 采纳：评审由四项增为五项 | §3.2 第 3 步、§4 |
| S3（契约漂移护栏） | 采纳：人工核对加现有检查，不加脚本；判据增为六条，转出表增加一行 | §3.2、§3.4、§4 |
| S4（技术预评的预告写成应然期望） | 采纳：预告是期望而非必交，planner 定义不改 | §3.1、§3.5 |
| S5（批记录标明类型） | 采纳：批记录标题下一行固定写「类型：实现追平」 | §3.2 第 2 步 |
| S6（索引更新顺序） | 采纳：与 `gov-change.md:29` 对齐，索引更新在落地提交之前运行 | §3.2 第 4 步 |
| S7（多条目按序重核） | 采纳：条目按顺序逐条应用，每条应用前重核现文 | §3.4 |

## 评审（architect-reviewer）

verdict: BLOCK(F1..F6)

### 设计评审结论

**不通过（BLOCK F1–F6）**。设计的骨架成立：立一条「追平已合并实现」的常设轻通道、以既有 docs-delta 为载体、复用前置升级闸的 direct-implementation 机读凭据，方向与 human 原话的目标（留一份可照改的同步方案、下一批直接照改且流程轻）一致，§2.4 的机械论断经我逐条实核全部属实。但本批的落点是把「架构+契约面继续走 Track B、第二核验、事后复盘」这句全局断言打开一个例外，而我实核发现仓内还有多处同类断言不在 §3.5 的改动清单里，改完之后会与新通道并存自相矛盾的句子；另外 §2.2 的一处证据引用指向不存在的脚本，arch-change.md 内部 Track B 制品义务节也与新通道的「不做」清单冲突。这些是设计完备性问题，不是方向分叉，由作者修订后我按真实 diff 复验即可闭合，不升级 human。

### 四查逐项

**1. 意图保真：成立，唯 OQ1 需 human 一句话确认。**
human 两个要点——开发过程留下可照改的同步方案、下一个文档同步批按方案直接改——分别由 §1 目标 1、2 与 §3.1、§3.2 承载，载体复用每个包必交的 `docs-delta.md`（我确认它是 post-cutoff 包 closeout 的必交件，见下文 §2.2 更正），不新增制品类型，合理。§2.3 把「谁写」从架构评审环节移到 integrator 收口，我判断仍在意图之内：目标保真、且因收口时看得全最终改动而更准确；并且设计实际保留了 architect 在评审环节的预告（§3.1「planner 第 1g 步可以预告」），形成「评审时预告 + 收口时定稿」两段衔接，比 §2.3 的措辞更贴近原意。§2.3 关于三处 architect 触点都在实现定型前的论断我核实成立：`planner.md` 的 Step 1g 是前置评估、Step 10c（`:110`）仅 nano 档白盒复核、`change-triage.md` 是开工前分流。但这毕竟改动了 human 明说的「review 过程里标出来」「他」，属机制细化而非目标改变，按 gov-change 纪律不构成方向分叉、可继续，但建议主线程在 GREEN 交接时请 human 用一句话确认（见文末）。

**2. 纪律合规：机械面实核全部属实，仅 §2.2 一处引用失真（F1）；契约面未削弱；FROZEN 语义需补调和（F5）。**
逐条核对 §2.4：前置升级闸按 `delivery/review/<批编号>/` 目录判治理类，见 `pre-merge-escalation-gate.mjs:879-883`；direct-implementation 分支的四项核对（状态行 FROZEN、最后 verdict GREEN、reviewedCommit/reviewedTree 与 Git 一致且为 source 祖先、实际非证据 diff ⊆ manifest）见同文件 `:173-205` 与 `:824-833`；FROZEN 是否成立由 `governance-gate-shared.mjs:63-97` 的 `isFrozen` 判定，我按「`> **状态：FROZEN v1.0**`」实测该正则判真（状态行须落在头 15 行内）；变更索引对 direct 批从批记录现推 landed、不读旧 landing-verdict，见 `changes-index.mjs:202-210`，目录名记号断言见 `:543`；写权覆盖——architect 可写 `docs/requirements.md`、`docs/architecture.md` 与 `delivery/review/*arch-review-*/**`（`scope-map.json:161-198`），architect-reviewer 可写 arch-review 批目录下的 `PROPOSAL.md`（`:260-266`），manifest 里其余普通文件（`integrator.md`、`rules/repo-structure.md`、`commands/*`、`references/*`）都落在 architect 的 allow 内且不在其 deny（`:179-197`），而 `AGENTS.md`、`docs/DEV-GOVERNANCE.md` 在 architect deny 内、manifest 正标 main-thread/protected，一致。作者≠最终审者保持（architect 改文档，architect-reviewer 审，主线程编排、标 FROZEN、合并）。契约面未削弱：§3.4 与 §4 把触 `docs/contracts/**` 一律转触契约分支，写防线、合并闸、scope-map 均未动。唯一失真是 §2.2 的证据引用（F1）。FROZEN 作机械凭据本身可用，但需补一句与既有「human 盖 FROZEN」含义的调和（F5）。

**3. 撞车复核：§3.5 逐处位置与现文属实，但漏了三处同类矛盾句与一处内部冲突。**
§3.5 表中每一处我都打开核对、位置与现文属实：`arch-change.md:27-29`（轻路径落地通道，新节插在其后）与 `:23-25`（轻路径判据）；`requirement-change.md:7-11`（三档表）与 `:15-22`（头部状态机）；`change-intake.md:12`（免建例外）；`change-triage.md:11`（四面探测）；`commands/triage-change.md:21`（第 1 步）；`dev-loop.md:151`（docs-delta 定义）；`integrator.md:36`（spec 漂移交 architect 零自改）与 `:122`（交付证据的 docs-sync 结果行）；`repo-structure.md:83`；`architect-operating-model.md:65-68`；`AGENTS.md:28` 及 `:19/:20/:21/:33/:40`；`DEV-GOVERNANCE.md:234/:247`。但残留矛盾有四处：`AGENTS.md:12`「架构+契约面继续 Track B 后端」未加例外（F2）；`DEV-GOVERNANCE.md:187`「架构+契约面走 Track B」与 `:258`「架构+契约面继续 Track B」未加例外（F3）；`arch-change.md:31-44` 的「Track B 制品义务」节声明「两面 lane……轻/主路径同义务」，与 §3.2.3「追平批不写 landing-summary / landing-verdict、不派 landing-verifier」直接冲突（F4）。另 `DEV-GOVERNANCE.md:8` 是 2026-10-29 历史迁移注记、`:107` 是 Track A 收敛回流 Track B 的专述，二者可不动，理由应在改动时写明。manifest 的文件集合本身完整（`AGENTS.md`、`DEV-GOVERNANCE.md` 都已列入），缺的是 §3.5 的改法要点没有覆盖上述行；`commands/gov-change.md` 与 `CLAUDE.md` 确不需改（追平非 gov 批；CLAUDE.md 经 `@AGENTS.md` 导入）。

**4. 牵连面完整：主要消费方已覆盖，防滥用闸靠判据 3/4 与评审边界，建议补两道人工护栏。**
需求面把「向已实现看齐」从三档外挑为追平，改 `requirement-change.md` 与命令，边界（追平批在非 main 分支、主干 docs 一直 frozen）写清即可。跨面入口把它列入「免建例外」可行，但现有免建条款的对象是「human 明确说跳过流程的一次性操作」，把常设类塞进一次性条款属语义拉伸（建议 S1）。开发循环侧 integrator 写 docs-delta 小节、对两份 spec 仍零写权（`integrator.md:36`），closeout 只查 docs-delta 存在性不查内容（§3.1 已如实标注）；变更索引与 debt 账本无副作用。防「未经评审的实现决定借补文档成既成事实」的主闸是 §3.4 判据 3（须能指回开发期已过审的依据、不需新设计取舍）与判据 4（不碰 AC/NFR/story 结构/UI 与 architecture §1.2/2.2/2.3/9），配 §3.2.3「没有引入设计文档原先没有的新决定」的边界自查。这套闸可行，但「依据」是否真是已过审制品，现文只让 reviewer 核「来源与新鲜度、忠实」，没有明确要求逐条验证依据的可追溯性（建议 S2）；另缺一条「不得使设计文档与 `docs/contracts/**` 现存规定产生新漂移」的护栏（建议 S3）。新鲜度三查（来源包已合并、方案现文仍原样在、引用实现位置现读仍成立）足以防按过期方案改，多包/同节多条目时需按序重核（建议 S7）。

### 必改项

- **F1（§2.2 证据失真）**：第二段「其存在性由机械检查核对（`.claude/scripts/closeout-check.mjs` 与 `supervisor-gate-check.mjs:169`、`supervisor-verdict-gate.mjs:695`）」在 gov 工作树（`d5a5e754`）实核失真——`.claude/scripts/` 下不存在 `supervisor-gate-check.mjs` 与 `supervisor-verdict-gate.mjs`，`closeout-check.mjs` 内也无 docs-delta 直串；`changes-index.mjs:695` 处的 docs-delta 只是自检夹具（`mkDevFix`），不是存在性检查。应改成：docs-delta 的「必交」由 `.claude/scripts/lib/governance-gate-shared.mjs:56-60` 的 `closeoutRequiredFiles()` 定义（post-cutoff 返回 `docs-delta.md` 与 `review-packet.md` 两项）、由 `closeout-check.mjs` 消费；删除两个不存在的文件名与行号。

- **F2（指令根残留矛盾）**：`AGENTS.md:12`「架构+契约面继续 Track B 后端」未加例外，§3.5 只列 `:19/:20/:21/:28/:33/:40`。应把 `:12` 也纳入「实现追平批除外」的限定目标（manifest 已含 `AGENTS.md`，只补改法要点与 §5 的文字核对命令）。

- **F3（治理总览残留矛盾）**：`docs/DEV-GOVERNANCE.md:187`「架构+契约面走 Track B」与 `:258`「架构+契约面继续 Track B」未加例外，§3.5 只列 `:234/:247`。应把 `:187`、`:258` 纳入限定目标；同时说明 `:8`（历史注记）与 `:107`（Track A 专述）为何不动。manifest 已含该文件，只补改法要点与文字核对。

- **F4（arch-change 内部自相矛盾）**：`arch-change.md:31-44`「Track B 制品义务」节声明本节是「两面 lane……Track B 落地的制品义务单源」「轻/主路径同义务」，与追平批「不写 landing-summary / landing-verdict、不派 landing-verifier、不做事后复盘」直接冲突。应在新「实现追平通道」节显式声明其适用序位压过本节两件，或在该节首句加「实现追平通道批不适用本节」。

- **F5（FROZEN 语义需调和）**：§3.2 第 4 步由主线程标 FROZEN 作机械凭据，但架构面另有 `.claude/references/arch-review-protocol.md:184`「冻结（freeze，human）：human 盖 FROZEN」（其 `:179` 标明该节 Track A 段适用），同词异义。应在追平节明确一句：追平批的 FROZEN 由主线程据评审 GREEN 标注、是合并闸的机读凭据（与 `gov-change.md:15`、`DEV-GOVERNANCE.md:146` 的实务同构），与 Track A 段 `arch-review-protocol.md:184` 的 human 冻结分属不同流程、不互相援引；不必换记号（闸把 `FROZEN vX.Y` 字面写死，换记号反而要动脚本，超出本批零脚本范围）。

- **F6（启动权限与既有批准列不一致）**：§3.2 第 1 步「human 一句话启动，或主线程在实现包合并后提出」与 `DEV-GOVERNANCE.md:247`「系统 spec 入口批准 = architect-reviewer 审稿 + human 立项 ack」存在歧义——追平批是否仍需 human 立项 ack。应明确二者择一并写死：或 (a) 保留 human 立项 ack（则第 1 步写清「主线程提出后仍需 human 一句话 ack」，`:247` 不改）；或 (b) 允许主线程在闸内自动立项（则同步修订 `:247` 该行批准列并注明追平批例外）。不得留白。

### 建议项

- **S1（change-intake.md:12）**：现「免建例外」的对象是「human 明确说跳过流程的一次性操作」；把常设的追平类并入属语义拉伸。建议单列一条：追平批触面虽为二，仍不建跨面登记文件（永久类，不依附一次性例外）。
- **S2（§3.2.3 评审四项）**：建议在「来源与新鲜度」后增一条「依据可追溯」——逐条核方案的依据列确系一份开发期已过审制品（验收断言、评审包某一节、计划技术方案节、human 裁决留痕），不得是收口期倒填的说辞。这是防「未经评审的实现决定借补文档成既成事实」的最后一道人工闸。
- **S3（§3.4 / §3.2.3）**：增加漂移护栏——追平改动不得使设计文档与 `docs/contracts/**` 现存规定产生新漂移（典型：架构文档里对 wire 形态、display 响应块的描述）；若会，转 `/arch-change` 触契约分支。
- **S4（§3.1）**：human 原话要点是「review 时标出来」；建议把 planner Step 1g 的「文档位置预告」写成应然期望（仍不新增产出件），与 integrator 收口的最终方案两段衔接，更贴合原意。
- **S5（批记录）**：沿用 arch-review 记号会使变更索引 review lane 把追平批与架构评审批混列；建议追平批 PROPOSAL 首行固定标「类型：实现追平」，便于人工区分。
- **S6（§3.2 第 4 步顺序）**：本步「放行后合并本地 main，再跑 changes-index --upsert」与 `gov-change.md:29`「`--upsert` 在落地 commit 前运行」不齐；建议对齐既有顺序，或注明因 landed 由批记录现推、先后不影响结果。
- **S7（多包/同节多条目）**：§3.4 新鲜度按「architect 动手前」一次核；同节多条目时必须按已被前条目改动后的文档评估。建议在追平节写明「条目按序应用、每条应用前重核现文」。

### 判档结论

**常规流程**（不作条件加强）。逐项对 `gov-change.md`「条件加强」的触发面：本批零脚本、零 scope-map、零 settings、零闸改动，未触「核心合并保护逻辑」；`architect-reviewer` 写权未扩（scope-map 未动），未触「自身/review-loop 权限」；改的是流程文字，git 可回滚，通道产出的 doc 改动受 §3.4 判据与一次独立评审约束且版本记录 append-only 可追溯，未构成「高影响难回滚」；无「实现评审争议」。关于「改指令根 `AGENTS.md` 与 integrator 定义」：`AGENTS.md` 是保护面（按 write 权归主线程处理，属「谁来写」的区分而非风险触发项），`integrator` 是普通非评审角色定义、不在保护面之列；按「触及承重机器不自动升级」的口径，二者不自动构成加强情形。我另行评估了第二独立核验与新鲜 reviewer 实例，因本批为规则文字、可 git 回滚、且 doc 改动有边界与一次独立评审兜底，均不落。条件变更点：若实施中发现必须触碰 scope-map / settings / scripts / hooks，判档随之改变，须回审；若 human 指定加强，按 gov-change 由 human 裁定。

### 开放问题结论

1. **同步方案由 integrator 在收口时写——采纳**。理由：human 的目标是「留可照改的方案 + 下一批流程轻」，integrator 收口时看得全最终改动，方案更准；且 architect 在 Step 1g 的预告被保留，形成「评审预告 + 收口定稿」，实质仍兑现了「review 时标出来」的精神。因措辞偏离 human 原话（说的是评审环节），建议主线程在 GREEN 交接时请 human 一句话确认（见文末）。
2. **是否加存在性机械检查——同意默认不加**。理由：加检查要改 `closeout-check`（脚本），超出本批零脚本范围；内容无法机械判好坏。建议把观察触发条件写死：前 2–3 个真实追平包的 docs-delta 若有任一缺「文档同步方案」小节，回评审评估加一道存在性检查。
3. **需求文档追平只由 architect-reviewer 一人审——同意采纳，附硬前提**。前提是 §3.4 判据 4（不碰 AC、NFR、story 结构、触 UI）被严格执行、reviewer 逐条核；一旦触及边界，必须转 `/requirement-change` 对应档，不得留在这条通道。architect 改需求文档时按 write-story 完稿自检（方案已含）保持不变。
4. **批目录沿用 arch-review 记号——采纳**。新增记号要改 scope-map 与索引断言，超本批范围；副作用（INDEX 混列）用批记录标「类型：实现追平」消解（S5）。
5. **一批可消费多个实现包——采纳**。每条目各自保留来源、依据与新鲜度（§3.4「任一条不成立，该条不进入本批，其余继续」）；需补一句同节多条目按序重核现文（S7）。

### 必须由 human 决定 / 确认的事项

- **OQ1 的机制偏离**：本设计不构成必须 human 裁定的方向分叉，可继续；但「由 integrator 在收口时写、而非在架构评审当场标出」与 human 原话「review 过程里就让他标出来」有别，建议主线程在 GREEN 交接时请 human 用一句话确认采纳 integrator 默认（若 human 坚持评审当场写，则需要给 architect 一个开发循环内的新派发时点，成本更高，回评审重议）。除此之外，本批其余取舍（需求文档单审、不加存在性检查、沿用 arch-review 记号、多包合批）均可在本设计与本评审判断内推进，无需 human 另行裁定。

### 复验轮（v0.2，第 2 轮设计评审）

verdict: GREEN

**结论：GREEN。** 六条必改项 F1–F6 逐条闭合且落点如实，建议项 S1–S7 采纳得当、未引入阻断性新问题；新增文字只让架构侧多写一行「契约漂移核对」、reviewer 多一项检查，无新制品、新脚本、新闸、无 human 触点，未背离 human 的「简化」意图。判档维持常规流程。下列 B1–B4 为实施时顺带处理的小项，不阻断冻结。

**F1–F6 复验（逐条亲核）**
- F1 已闭合：§2.2 改为「必交由 governance-gate-shared.mjs:56-60 的 closeoutRequiredFiles() 定义、closeout-check.mjs:258 消费」。亲核：共享库 56-60 确为 closeoutRequiredFiles()；closeout-check.mjs:258 为 `const requiredFiles = closeoutRequiredFiles(changeId);`，其后 :260 取缺件、:261 缺件即 fail；两处行号与语义均属实，原两个不存在的文件名与行号已删除。
- F2 已闭合：§3.5 指令根一行已把第 12 行「架构+契约面继续 Track B 后端」纳入，与 19/20/21/33/40 共六处；§5 文字核对新增「架构+契约面继续 Track B 后端」一句。亲核 AGENTS.md:12 现文即此句，行号对应。
- F3 已闭合：§3.5 治理总览一行已把第 187 行「架构+契约面走 Track B」与第 258 行「架构+契约面继续 Track B」纳入；§5 核对含两句并要求第 8、107 行保持原样。亲核 :187 与 :258 现文对应；不动 :8（2026-10-29 历史迁移注记）与 :107（Track A 收敛回流专述）的理由成立。
- F4 已闭合：§3.2 明写「Track B 制品义务」一节（arch-change.md:31-44）的落地摘要结构两件与验证集回填对追平批不适用，并要求写入新增追平节；§3.5、§5 同步。
- F5 已闭合：§3.2 第 4 步新增整段区分两种 FROZEN——主线程据 GREEN 标的机读凭据（引 gov-change.md:15、DEV-GOVERNANCE.md:146）与 Track A 段 human 盖 FROZEN（arch-review-protocol.md:184，:179 标明 Track A 适用）分属不同流程、不互相援引；记号不换的理由（isFrozen 按 FROZEN 字面，governance-gate-shared.mjs:63-97）准确。
- F6 已闭合：按主线程裁定，§3.2 第 1 步写明追平批不需要单独的 human 立项确认（依据 human 原话「下一个文档同步批 就直接拿着当时的同步方案去修改文档」），给出两种启动方式并要求批记录写明来源与依据；§3.5 与 §5 让 DEV-GOVERNANCE.md:247 的批准列同步加此例外。两处一致，且与 §4 作者≠审者、合并闸不动相容。

**S1–S7 采纳方式复验**
- S1 准确：change-intake.md 单列常设例外、不并入一次性免建条款，避免语义拉伸。S2 准确：评审增「依据可追溯」一项，共五项，是防既成事实的关键人工闸。S3 准确：判据增为第六条的契约漂移护栏、转出表增一行；护栏如实写明本仓无 spec 与 contract 之间的机械门（与 .claude/rules/contracts.md 记录一致），用人工「契约漂移核对」行加 spec-anchor-check.mjs 与 contract-lint.mjs 两个既有检查实现，不加脚本；两个脚本均实存。S4 准确且轻：技术预评的文档位置预告写成「期望而非必交」，规则落 docs-delta 定义处、planner.md 不改。S5 准确：批记录固定写「类型：实现追平」。S6 已核：upsert 改到落地提交之前，与 gov-change.md:29 对齐。S7 已核：按序应用、每条前重核现文，写入 §3.4。
- 总体：这些新增只让架构侧多写一行核对、reviewer 多一项检查；相对需求面档 1 加架构主路径加 human 冻结加第二核验加复盘的基线，仍显著更轻，不违背「简化」。

**landing-manifest 与 §3.5 一致性**
§6 清单 13 条，与 §3.5 表 13 行逐一对应；保护面为 AGENTS.md 与 docs/DEV-GOVERNANCE.md（均 main-thread/protected），其余 11 条 architect/ordinary，与 scope-map 写权一致。一致。

**§7 开放问题**
已改写为「已按设计评审裁定」，五条均采方案默认并写明依据；第 2 条复查触发条件可判（前 2 到 3 个真实追平批的 docs-delta 只要有一份缺「文档同步方案」小节即回评审评估加检查），可执行。

**仍建议在实施时顺带处理（不阻断）**
- B1（第 33 行的限定范围）：AGENTS.md:33 含两句——「/arch-change 继续既有 packet-bound / author-implementation 与 landing-verifier 规则」需要加例外，但同行的「两条面都不改 author≠judge、契约凭据、合并闸和 remote 发布边界」不得加例外。建议在 §3.5 写明只对前一句加限定，避免实施时整行加「实现追平批除外」而误伤保护面。
- B2（§5 核对未覆盖第 33 行）：§5 的五句 grep 落在第 12/19/20/21/40 行，第 33 行不含这五句中的任何一句，故该核对抓不到第 33 行是否已改。建议补一条针对第 33 行的文字核对（例如核「landing-verifier 规则」子句含「实现追平批除外」）。
- B3（第 103 行的理由覆盖）：DEV-GOVERNANCE 里 Track A 图的「Track B 落地后端」节点（:103）与第 107 行同属 Track A 收敛回流专述，§3.5 的「不动」理由只点名了 :107；建议顺带把 :103 纳入同一理由，使「不动」的理由完整。
- B4（机制确认与逐批立项两事分清）：§7 第 1 条让 human 一次性确认「integrator 写」这一机制，与 F6 的「逐批不需要 human 立项确认」是两件事；建议一句话点明二者不同，避免读者误以为又要逐批问 human。

判档：维持常规流程。理由不变——修订只增人工核对文字与评审检查项，零脚本、零 scope-map、零 settings、零闸改动；作者≠审者与机械合并凭据保持；「改指令根 AGENTS.md 与 integrator 定义」不落条件加强的枚举触发面。

## 实施记录（architect）

实施日期 2026-12-12，工作树 `C:/AI/KidPal-gov-docs-sync`，分支 `gov/docs-sync-lane`，起点为主线程提交保护面的 `495dc1f8`。本节由 architect 追加，评审节未作任何改动；实施提交只含 landing-manifest 里的 11 个普通治理文件与本文件的 B2–B4 修订。

### 改了哪些文件及各自要点

| 文件 | 要点 |
|---|---|
| `.claude/references/arch-change.md` | 在「轻路径落地通道」之后新增「实现追平通道」一节，作为这条通道的流程单一权威，完整承载同步方案来源、六条适用判据、四步流程、FROZEN 两种用法的区别、不做的事、两份设计文档的版本记录、七行转出去向表、契约漂移护栏、新鲜度核对与按序应用。该节写明它按来源判定、不经轻 / 主判档，「Track B 制品义务」一节对追平批不适用。「角色分工」一节前补一句追平批的角色分工 |
| `.claude/commands/arch-change.md` | 第 1 步「立项」下增加「追平判别」一条，写明命中判据时按追平通道推进、第 2 至 7 步不适用，并概述四步与「不需要单独的 human 立项确认」 |
| `.claude/references/requirement-change.md` | 三档判据表后新增「三档之外的例外——实现追平」一段；头部状态机新增「实现追平不进状态机」一条 |
| `.claude/commands/requirement-change.md` | 第 1 步「档位判定」末尾补一句：实现追平不属于三档，转 `/arch-change` |
| `.claude/references/change-intake.md` | 「免建例外」之后单列一条「常设例外（实现追平）」，不并入一次性免建条款 |
| `.claude/references/change-triage.md` | 四面探测一条末尾补半句：实现包合并后的文档追平不进本门、不建跨面登记文件 |
| `.claude/commands/triage-change.md` | 第 1 步末尾补同一句指向 |
| `.claude/references/dev-loop.md` | docs-delta 的定义扩写：同步方案五列写法、无漂移写 `none`、技术预评宜预告过时位置（期望而非必交） |
| `.claude/agents/integrator.md` | 第 2 步在「交 architect 更新、零自改」之后补写同步方案的写法与去向；「交付证据」的文档同步结果一行补「含同步方案条目数」 |
| `.claude/rules/repo-structure.md` | 「工作产物去哪」第一条加限定：实现追平批只用批记录与评审记录 |
| `.claude/references/architect-operating-model.md` | 「变更入口」补一条指向追平通道；第 5 节「判档与 landing」一句加「实现追平批除外」 |

本文件的三处修订（复验轮 B2–B4）：§3.5 把不动的理由扩展到 `docs/DEV-GOVERNANCE.md` 第 103 行；§5 新增针对 `AGENTS.md` 第 33 行分两半的文字核对；§7 第 1 条点明一次性确认与逐批不需要立项确认是两件事。

### 自检命令与输出

| 命令 | 实施后输出 | 与基线对比 |
|---|---|---|
| `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` | `{"selfCheck":"pre-merge-escalation-gate","pass":132,"fail":0,"total":132,"ok":true}`，退出码 0 | 一致（132 条全过） |
| `node .claude/scripts/changes-index.mjs --self-check` | `"pass": 57, "fail": 0, "total": 57`，退出码 0 | 一致 |
| `node .claude/scripts/landing-fidelity-check.mjs --self-check` | 13 个分组全部 `"fail":0,"ok":true` | 一致 |
| `node .claude/scripts/route-regression-check.mjs` | `route-regression-check: 52 ok, 0 fail`，退出码 0 | 一致 |
| `node .claude/scripts/spec-anchor-check.mjs` | `"errors": [], "ok": true` | 一致 |
| `node .claude/scripts/lint-descriptions.mjs` | 实施前 `scanned 16, exempt 0, excluded 1 (architect.md), flagged 0`；实施后相同 | 一致 |

脚本本身零改动：实施提交的 diff 不含 `.claude/scripts/**`、`.claude/hooks/**`、scope-map、settings。

### 文字核对结果

1. 新增小节：`## 实现追平通道（文档追平已合并的实现）` 位于 `.claude/references/arch-change.md:31`，下一节「Track B 制品义务」顺延到 `:85`。该节内各关键词的命中次数：「不做」2、「新鲜度」4、「转出」1、「依据可追溯」1、「契约漂移核对」2、「不适用」1、「human 盖 FROZEN」1、「按顺序逐条应用」1、「不需要单独的 human 立项确认」1。
2. `AGENTS.md` 五句各在第 12、19、20、21、40 行，同一行都含「实现追平」；第 28 行含指向 `.claude/references/arch-change.md` 实现追平通道的半句。第 33 行分两半核对通过：前一句带「（实现追平批除外）」，后半句「两条面都不改 author≠judge、契约凭据、合并闸和 remote 发布边界。」不含「实现追平」。
3. `docs/DEV-GOVERNANCE.md`：「架构+契约面走 Track B」在第 187 行，「架构+契约面继续 Track B」在第 8、258 行，其中第 258 行含例外，第 8 行按设计保持原样；第 247 行含「不需要单独的 human 立项确认」；第 8、103、107 行都不含「实现追平」，保持原样。
4. `grep -c "文档同步方案"`：`dev-loop.md` 1 处，`integrator.md` 2 处，均为五列写法。
5. `change-intake.md:13` 有单列的常设例外；`requirement-change.md` 第 15、24 行、`repo-structure.md:83` 各有追平批的例外。
6. 其余指向：`change-triage.md`、`commands/triage-change.md`、`commands/requirement-change.md`、`commands/arch-change.md` 各 1 处「实现追平」，`architect-operating-model.md` 2 处。
7. 新增的行里没有「齿」这个字（对 diff 的新增行检索，命中 0）。

### 实施中发现的摩擦与偏差

- **范围内的两处增补**：`architect-operating-model.md` 第 5 节「判档与 landing」那一句也写着架构+契约面仍按轻 / 主判档与 Track B 后端，与指令根里被加了例外的句子同类，实施时顺手加了「实现追平批除外」。该文件在 landing-manifest 内，§3.5 对它的描述是「补一句指向」，实际改了两处，特此说明，请 reviewer 复核。
- **小节内的指向没有写行号**：`arch-change.md` 新节引用 `gov-change.md` 与 `arch-review-protocol.md` 时写的是节名与步骤名而不是行号，避免以后行号漂移。
- **保护面无需调整**：实施中没有发现主线程已提交的 `AGENTS.md` 与 `docs/DEV-GOVERNANCE.md` 改法需要调整。

## 真实 diff 审（architect-reviewer，第 3 轮）

verdict: GREEN

核对范围 `main...HEAD`（HEAD `ffca1e79`）。被审实现提交 `23442836`；其后的 `ffca1e79` 只追加事件流第 8 行（证据尾），不改变实现内容，故钉点取 `23442836` 的 tree。

**结论：GREEN。** 实现忠实、完整且落在预计范围内；保护面改法与设计一致；自检可复现；无脚本、闸、scope-map、settings、hooks、契约改动。判档维持常规流程。无必改项。

### 1. 意图与设计一致
- `.claude/references/arch-change.md` 新增「实现追平通道」一节（`:31`，其后「Track B 制品义务」顺延到 `:85`），完整承载 §3.2 至 §3.4：同步方案来源、按来源判定不经轻/主判档、六条适用判据、四步流程、FROZEN 两种用法的区别、「不做的事」、两份设计文档的版本记录、七行转出去向表、契约漂移护栏、新鲜度核对与按序应用；并明写「Track B 制品义务」一节对追平批不适用（消除同文件内的 F4 矛盾）、「角色分工」表前补一句追平批分工。我把新节与 FROZEN PROPOSAL 的 §3.2–§3.4 逐段对照，无缺项、无走样。
- 其余文件只放指向或例外，未重复新节正文：commands/arch-change.md 第 1 步加「追平判别」摘要（与 SSOT 一致）；requirement-change.md 与其命令、change-intake.md、change-triage.md 与其命令、dev-loop.md、integrator.md、repo-structure.md、architect-operating-model.md 各加一句指向或例外。新节引用 gov-change.md 与 arch-review-protocol.md 时用节名与步骤名而非行号，避免行号漂移。

### 2. 范围
实际非证据改动 13 个文件，与 landing-manifest 13 条逐一对应，路径级 scope 不破；PROPOSAL.md 与 events.jsonl 属证据尾。对作者申报的范围内增补的判断：`.claude/references/architect-operating-model.md` 除设计所述「变更入口（:65-68）补一句指向」（实测新增「实现追平」条目）外，还在第 5 节「判档与 landing」一句加了「实现追平批除外」。这处增补**恰当**：该句原文写着「架构+契约面仍按 arch-change.md 的轻/主判档与 Track B 后端，只升不降」，若不加例外，会与本批立的新通道在同一文件内并列矛盾（正是本批要消除的 F2/F3 同类问题）；文件在 manifest 内，路径级 scope 不破，作者已在实施记录如实申报。属于同一类必要例外，不是私货。

### 3. 保护面
- AGENTS.md 七处（12/19/20/21/28/33/40）：第 12 行「继续 Track B 后端」、第 19/20/21/40 行的 landing/核验/retro 义务句各加「实现追平批除外」，第 28 行加指向追平通道的半句。第 33 行**只对前一句**「/arch-change 继续既有 packet-bound / author-implementation 与 landing-verifier 规则」加了「（实现追平批除外）」，后半句「两条面都不改 author≠judge、契约凭据、合并闸和 remote 发布边界。」原样未动——我逐字核对，符合 B1 的要求，保护面未被误伤。
- docs/DEV-GOVERNANCE.md 四处（187/234/247/258）：第 187 与 258 行加「实现追平批除外」，第 234 行补写点指向，第 247 行补指向并把批准列的「human 立项 ack」加例外。第 8 行（历史迁移注记）、第 103 行（Track A 流程图节点）、第 107 行（Track A 回流专述）保持原样，不含「实现追平」——这三处均属历史或 Track A 段专述，不改成立。
- 两份文件里未再发现遗漏的同类「架构+契约面走 Track B」表述；其余命中的都是 Track A 段专述或历史注记，可不动。

### 4. 消费方
主线程（arch-change.md 合并步骤、commands/arch-change.md 的追平判别）、architect（新节第 2 步）、integrator（integrator.md 第 2 步与 dev-loop.md 的 docs-delta 定义）、architect-reviewer（新节第 3 步五项核对）、planner（dev-loop.md 写明技术预评预告是期望而非必交，planner.md 不改）都能按新文字无歧义执行。新节的交叉引用（gov-change.md、arch-review-protocol.md、dev-loop.md、contracts.md）都指向存在的文件与节/步名，无悬空引用、无失效行号。

### 5. 测试判别力（我已亲自复跑）
- `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check`：`pre-merge-escalation-gate pass 132 fail 0 total 132 ok true`，与基线一致。
- `node .claude/scripts/route-regression-check.mjs`：`52 ok, 0 fail`。
- `node .claude/scripts/spec-anchor-check.mjs`：`errors` 空，`ok` 为 true。
- 文字核对我另跑几条：`grep -n` 在 `.claude/references/arch-change.md` 命中「实现追平通道」在 `:31`、「Track B 制品义务」在 `:85`；`grep -n 实现追平 AGENTS.md` 命中 12/19/20/21/28/33/40 行，第 33 行前半带例外、后半「两条面都不改……」不含例外；`grep` docs/DEV-GOVERNANCE.md 在 187/234/247/258 命中、第 8/103/107 行不含「实现追平」；`grep -c 文档同步方案` dev-loop.md 1、integrator.md 2；change-intake.md:13、requirement-change.md:15 与 :24、repo-structure.md:83 各有追平批例外。全部与实施记录一致、可复现。
- 脚本零改动已核：`main...HEAD` 的非证据改动全为 `.md`，无 `.mjs`、无 scope-map、无 settings、无 hooks、无 `docs/contracts/**`。

### 6. 判档
维持常规流程。本批零脚本、零 scope-map、零 settings、零闸改动；作者（architect）与最终审者（architect-reviewer）分离；主线程只做保护面、FROZEN 标注与编排；契约面与机械合并凭据不动。条件加强的触发面均未命中。

（钉点：实现提交 `23442836`，其 tree 见下行；其后的 `ffca1e79` 为事件流证据尾，不改被审实现内容。）

reviewedCommit: 23442836c1f7d3fe0a3fedb6e18aacaddfa461ed
reviewedTree: 8b9b14b5803af2605333b2ef04580e9cfa1d7521
