# 261212-gov-review-accepted-risk-folder · 已接受风险条目独立目录（轻设计 PROPOSAL）

> **状态：FROZEN v1.0 · 2026-12-12**（主线程凭设计评审第 1 轮 GREEN 标注，判档常规流程、不加条件加强；生效条件 F1 的文本修订已在 `589832c7` 落盘；冻结的是意图、边界、关键方案与验收标准，不冻结字节；评审记录见文末。）
> **gov-flow**: direct-implementation
> 作者：architect（起草）· 日期：2026-12-12 · 流程：`/gov-change` 常规流程（`.claude/references/gov-change.md`）
> 意图来源：human 2026-12-12 原话「已接受风险，建个文件夹把它挪进去，不要混在一起」（逐字见本批 `events.jsonl` 第 1 行）。

## 1. 目标

债务账本里 `status: accepted-risk`（已接受风险）的条目，在各自域目录下有自己的子目录，不再与「待拍板」「待触发」等未结条目混放在域目录顶层。搬动仍然只由渲染脚本 `debt-render.mjs` 执行（「位置 = 状态的纯函数，人不搬文件」的既有机制不变），本批只是把这条纯函数多接一个状态。

## 2. 非目标

- 不改任何条目的内容、状态或 ID；8 个条目文件是整文件移动，内容零改。
- 不新增 frontmatter 字段（例如「接受日期」），不按年分层。
- 不改状态闭集（`blocker` / `deferred` / `accepted-risk` / `closed`）和索引里的分节、列名。
- 不改前置升级闸 `pre-merge-escalation-gate.mjs`、共享闸库 `governance-gate-shared.mjs`、合并驱动、写权限钩子的任何判定语义。
- 不设计契约、架构或需求面的改动。
- 不为已接受风险条目新建独立的 `INDEX.md`（理由见 §4.3）。

## 3. 已核实事实（含对主线程所列事实的两处更正）

- 账本现共 253 条：已接受风险 8 条（全部在 tech 域，与主线程所列 8 个 ID 一致）、待触发 55 条、已结 190 条、待拍板 0 条。
- **更正一**：已结条目是 190 条而非 1 条；留在域目录顶层的已结条目只有 1 条，即 contract 域的 `CDQ-261022-diag-log-docs-sync-write-scope`，它没有结项日期，按现行规则合法留在顶层（`debt-doctor.mjs` 只出一条 `closed-no-date` 提醒）。所以不存在「待渲染归位」的欠账。
- **更正二**：本地 main 比当前分支多 3 个提交（需求文档勘误与 workstream 进度补记），这 3 个提交不碰账本与渲染脚本；合并前主线程需按常规回同步。
- 账本当前处于已同步状态：`node .claude/scripts/debt-render.mjs --check` 退出码 0，`node .claude/scripts/debt-doctor.mjs` 红项零命中。
- 归位规则只有一处定义：`debt-ledger-shared.mjs` 的 `expectedRel`（「已结且带结项年份 → `_archive/<年>/<ID>.md`，其余 → 域目录顶层」）。渲染器的搬迁计算、搬迁执行和 doctor 的「位置 == f(状态)」检查全部经过这一个函数。因此手工把 8 个条目搬进新目录不成立：下次渲染会被搬回顶层。
- `readItems` 目前只认两种位置：域目录顶层的 `.md` 文件，以及 `_archive/<年>/` 下的 `.md` 文件。新增子目录后必须扩展它，否则新目录里的条目读不到、索引里会消失。
- 历史制品（已落地的任务包、review 与 workstream 制品等）中有指向这 8 个条目旧顶层路径的引用。条目移入新目录后，这些引用会悬空，本批不回填，按「已知代价」记入账本说明；按条目 ID 在 `docs/debt/` 下递归检索即可找回到新位置。本设计不统计精确处数，也不列举具体文件清单，因为计数口径会变、清单容易漏项。当前在途包没有这类引用。

## 4. 关键方案

### 4.1 目录

每个域目录下新增 `_accepted-risk/`，即已接受风险条目的位置为 `docs/debt/<域>/_accepted-risk/<ID>.md`。

- 命名与 `_archive` 同风格：下划线前缀表示「这是渲染器管理的机器目录，不是条目」；目录名逐字取状态值 `accepted-risk`，让「位置 = 状态的纯函数」从名字上就能读出来，也便于按名字检索。
- 四个域都适用（规则按状态生效，不按域生效）；当前只有 tech 域有这类条目，其它三个域暂不出现该目录。
- 条目全部离开后，空目录不再被 git 跟踪，自然消失；渲染器不负责删除空目录。

### 4.2 归位规则

`expectedRel` 扩展为三条分支（状态是单值，三条分支互不重叠，不需要优先级）：

| 条件 | 应在位置 |
|---|---|
| `status` 为 `accepted-risk` | `_accepted-risk/<ID>.md` |
| `status` 为 `closed` 且 `closed` 带四位年份 | `_archive/<年>/<ID>.md`（不变） |
| 其余（`blocker`、`deferred`，以及无结项日期的 `closed`） | 域目录顶层 `<ID>.md`（不变） |

状态流转时的搬动全部由现有的 `computeRelocations` / `applyRelocations` 自动完成，无需为流转写专门逻辑：

- `deferred` 或 `blocker` 翻成 `accepted-risk`：从顶层搬入 `_accepted-risk/`。
- `accepted-risk` 重开为 `deferred` 或 `blocker`：从 `_accepted-risk/` 搬回顶层（双向）。
- `accepted-risk` 结项且填了结项年份：从 `_accepted-risk/` 直接搬入 `_archive/<年>/`。
- 已在正确位置：不动（幂等，重跑渲染不产生差异）。
- 有人把不该在此的条目手工放进 `_accepted-risk/`（例如一条 `deferred`）：读取后算出的应在位置是顶层，渲染器搬回、doctor 报「位置不符」红项。这是与归档目录相同的双向保护。

「没有日期字段」的处理：已接受风险条目本来就没有也不需要日期字段，位置只由状态决定，不存在无法归位的情形。`readItems` 需要增加对 `_accepted-risk/` 的扫描（与 `_archive` 分支同形，防御性地跳过 `INDEX.md`），并把条目的相对位置记为 `_accepted-risk/<文件名>`。

### 4.3 索引形态

主索引 `docs/debt/<域>/INDEX.md` 的「已接受风险（N）」一节**保留完整行**（ID / 严重度 / 标题 / 复议触发四列不变），只把该节条目的链接目标从 `<ID>.md` 改为 `_accepted-risk/<ID>.md`，并在该节有条目时加一行位置说明（条目文件在 `_accepted-risk/`，由渲染器自动归位，重开或结项时自动搬走）。摘要行的计数方式不变，已接受风险仍计入「未结」。

不采用「薄行加子目录独立索引」（已结条目的形态），理由有三点：

1. 「复议触发」列是读者判断何时重开这条风险所需的信息；做成指针会把触发条件藏进第二级索引，重新制造「翻不到」的问题。
2. 已接受风险仍是未结条目，主索引需要让读者在一页内看全未结项。
3. 独立索引会新增一份同名 `INDEX.md`、一个新的漂移检查面和一条 `.gitattributes` 合并配置，对 8 条条目而言得不偿失。

由于其它三个域没有已接受风险条目，位置说明行只在有条目的域输出；实施后只有 tech 域的主索引有变化。

### 4.4 相关文件逐个结论

必须修改：

| 文件 | 改动要点 |
|---|---|
| `.claude/scripts/debt-ledger-shared.mjs` | 新增目录常量；`expectedRel` 增加已接受风险分支；`readItems` 扫描新目录；文件头注释同步约定文字 |
| `.claude/scripts/debt-render.mjs` | 主索引已接受风险一节的链接目标改为按条目实际相对位置输出；加位置说明行；文件头注释；自检夹具（见 §6） |
| `.claude/scripts/debt-doctor.mjs` | 自检增加「已接受风险条目在位置判据下红与不红」的夹具；检查逻辑本身不用改（位置检查已通用） |
| `.claude/scripts/landing-fidelity-check.mjs` | 目标文件解析的归位兜底目前只补找 `_archive/<年>/`；对称地补找 `_accepted-risk/`，并加一具自检夹具。不补的话，引用了这 8 个条目旧路径的提案在落地核验时会把引文判为找不到 |
| `.claude/rules/repo-structure.md` | `docs/debt/` 一行的归位约定补上已接受风险子目录半句；「四种同名物消歧」表不用改（没有新增索引文件） |
| `.claude/references/task-intake-and-slicing.md` | 「docRefs / sourceRefs 指向 debt 条目时的归档形态」一节现在写「两种合法形态」，改为三种，并在起包自查里补一句：条目翻成已接受风险时同样会被搬走 |
| `docs/templates/debt-item.template.md` | 「三条纪律」第 2 条补一句已接受风险条目的位置约定；第 3 条的查重命令由不递归的 `docs/debt/*/*.md` 改为对 `docs/debt/` 的递归检索（理由见下） |
| `.claude/skills/gov-arq/SKILL.md` | 第 5 步「查重（登记前纪律）」的查重命令同样由不递归形态改为对 `docs/debt/` 的递归检索（理由见下） |
| `docs/debt/README.md` | 「去哪里找」「结项」两处补已接受风险条目的位置；追加一条迁址记录，写明历史制品中指向旧顶层路径的引用会悬空、属已知代价，按条目 ID 递归检索即可找回到新位置（不写精确处数，不列文件清单） |
| `docs/debt/tech/` 下的条目与索引 | 8 个条目文件由渲染器移入 `_accepted-risk/`（内容零改），主索引重渲染；全部由运行渲染器产生，不手工改写 |

查重命令必须改成递归检索的理由：现行写法 `grep -l "<关键词>" docs/debt/*/*.md` 只匹配域目录下一层的文件，搜不到 `_archive/<年>/` 里的已结条目，新目录建成后也搜不到 `_accepted-risk/` 里的已接受风险条目。登记新条目时的查重如果看不到已接受风险的条目，就可能把同一问题重复登记成两条。

确认不用修改：

| 文件 | 理由 |
|---|---|
| `.claude/scripts/pre-merge-escalation-gate.mjs` 与 `.claude/scripts/lib/governance-gate-shared.mjs` | 见 §4.5；共享闸库里没有账本路径谓词 |
| `.claude/scripts/planning-index.mjs`、`.claude/hooks/planning-sync.mjs`、`.claude/scripts/brief-inputs.mjs` | 它们提到的 `_archive` 是 workstream 的归档目录，与账本无关 |
| `.claude/scripts/retro-efficiency.mjs` | 按前缀 `docs/debt/` 判定，新子目录天然覆盖 |
| `.gitattributes` | 本批不新增索引文件；现有 `docs/debt/*/INDEX.md merge=union` 继续覆盖主索引 |
| `.claude/skills/merge-to-main/SKILL.md` | 账本类路径清单是域目录前缀，新子目录天然覆盖；「合并后重跑渲染」的说法不变 |
| `.claude/skills/kidpal-idf-env/SKILL.md`、`.claude/skills/kidpal-nvs-ops/SKILL.md` | 引用的是已结条目的归档路径，不受影响 |
| `.claude/references/dev-loop.md`、`dev-loop-operating-system.md`、`requirement-change.md`、`arch-review-protocol.md`、`architect-operating-model.md`、`change-intake.md`、`contract-change-evidence.md`、`escalation-playbook.md`、`change-triage.md` | 只泛指账本目录或登记动作，没有陈述归位约定 |
| `docs/DEV-GOVERNANCE.md`（保护面） | 没有归位约定的文字，本批不需要动 |
| `.claude/scripts/crq-migrate.mjs` | 留存的一次性迁移历史件，不再运行 |

### 4.5 前置升级闸的覆盖确认

「变更集全部落在账本类制品时报 `NOT_APPLICABLE`」的判定用的是 `LEDGER_ARTIFACT_PREFIXES`，内容是 `delivery/intake/` 与四个域目录前缀（如 `docs/debt/tech/`）。新路径 `docs/debt/tech/_accepted-risk/<ID>.md` 以 `docs/debt/tech/` 开头，按目录前缀匹配，天然被覆盖，该判定的语义和代码都不用动。闸里另一处读取账本的地方（契约类硬违规的核销检索）是对 `docs/debt/contract/` 的递归遍历，同样天然覆盖。本批不改这个闸，也不为它新增夹具。

## 5. 保护边界

- 本批不触及任何保护面：`scope-map.json`、settings、指令根、architect 与评审角色定义都在改动范围之外。
- 账本侧的落盘（8 个条目移动、主索引重渲染、`docs/debt/README.md`）在清单里归主线程：architect 的写权限范围不含 `docs/debt/**`。实际动作是在脚本改动提交之后运行一次 `node .claude/scripts/debt-render.mjs`，移动和索引都由渲染器产生。
- 归位规则的扩展属于判定变更，但本批就是这个变更的专属批，不是搭车改动。
- 按流程文件列出的「核心合并保护逻辑」落点核对，本批一处未碰，作者判断走常规流程即可，不需要第二独立核验；是否加强由评审判断。
- 实施会话须以 architect 身份运行；如果实施时写脚本被会话级的权限设置拦截，按流程交回主线程处理，不绕过。

## 6. 自测与验收标准

自检夹具（实施时新增，每条都要在反转实现时变红）：

- 渲染器自检新增：已接受风险条目在顶层时应搬入 `_accepted-risk/`；`deferred` 条目误在 `_accepted-risk/` 时应搬回顶层；已接受风险条目已在位时不动；已接受风险条目结项并带年份时应从 `_accepted-risk/` 搬入 `_archive/<年>/`。
- 渲染器自检新增：主索引里已接受风险一行的链接指向 `_accepted-risk/<ID>.md`，同域 `deferred` 行的链接仍指向 `<ID>.md`。
- 渲染器自检现有「`expectedRel` 与搬迁计算同源」一条补已接受风险分支；自检通过提示里的条数随实际夹具数更新。
- doctor 自检新增：已接受风险条目在顶层时报「位置不符」红项，在新目录里时不报。
- 落地核验脚本自检新增：目标文件在新目录里时兜底命中。

真实账本上的验收（全部满足才算通过）：

1. 三个脚本的自检都通过：`node .claude/scripts/debt-render.mjs --self-check`、`node .claude/scripts/debt-doctor.mjs --self-check`、落地核验脚本的自检入口。
2. 运行渲染器后，8 个条目都在 `docs/debt/tech/_accepted-risk/` 下，tech 域顶层不再有已接受风险条目；`git status` 显示 8 个文件为重命名，内容零改。
3. `node .claude/scripts/debt-render.mjs --check` 退出码 0，`node .claude/scripts/debt-doctor.mjs` 红项零命中（没有「待重渲染」也没有「位置不符」）。
4. `docs/debt/tech/INDEX.md` 摘要行仍是「未结 28（待拍板 0 / 待触发 20 / 已接受风险 8）；已结 52」，已接受风险一节的 8 行链接指向新目录；其它三个域的索引没有差异。
5. 再跑一次渲染器，所有索引输出「未变」（幂等）。

## 7. 实施方式与顺序

1. architect 修改 §4.4「必须修改」里归 architect 的脚本与文档文件，跑三个自检并提交。
2. 主线程运行一次渲染器，产生 8 个条目的移动和 tech 域主索引的更新，并修改 `docs/debt/README.md`，提交。
3. 按 §6 在真实账本上验收，证据追加到本批记录。

## 8. 请评审或 human 留意的事项

- **目录命名**：`_accepted-risk` 是推荐名，理由见 §4.1。其它合理选项有 `_accepted/`（更短，但与状态值不逐字对应）和 `_risks/`（偏离下划线加状态名的风格）。如果 human 对名字有偏好，请在冻结前指定；改名只影响一个常量。
- **索引形态**：本设计选择在主索引保留完整行，不为新目录建独立索引（理由见 §4.3）。如果 human 的「不要混在一起」还包括希望主索引里也只留指针，需要改选薄行加独立索引的形态，那会多出一份索引文件和一条合并配置。
- **历史引用悬空**：历史制品中指向旧顶层路径的引用会悬空，本批不回填，按「已知代价」登记在账本说明里，按条目 ID 递归检索即可找回到新位置。
- **main 领先 3 个提交**：与本批无交集，合并前照常回同步。

## 9. 轻量 landing-manifest

预计范围（实际非证据改动必须是它的子集；允许目录；允许计划内文件最终未改）：

```landing-manifest
.claude/scripts/debt-ledger-shared.mjs | architect | ordinary
.claude/scripts/debt-render.mjs | architect | ordinary
.claude/scripts/debt-doctor.mjs | architect | ordinary
.claude/scripts/landing-fidelity-check.mjs | architect | ordinary
.claude/rules/repo-structure.md | architect | ordinary
.claude/references/task-intake-and-slicing.md | architect | ordinary
docs/templates/debt-item.template.md | architect | ordinary
.claude/skills/gov-arq/SKILL.md | architect | ordinary
docs/debt/README.md | main-thread | ordinary
docs/debt/tech/ | main-thread | ordinary
docs/debt/gov/ | main-thread | ordinary
docs/debt/requirement/ | main-thread | ordinary
docs/debt/contract/ | main-thread | ordinary
```

## 10. 评审记录

（本节由 architect-reviewer 自写；architect 不在此落任何内容。）

### R1 设计评审（architect-reviewer，2026-12-12）

#### 一、四查逐项结论

**意图保真 — 通过。** human 原话「已接受风险，建个文件夹把它挪进去，不要混在一起」的落点是「账本里 `status: accepted-risk` 的条目与未结条目物理分离、且继续由渲染器自动归位」。方案（§4.1 每域新增 `_accepted-risk/`、§4.2 `expectedRel` 加一条分支、§4.3 主索引保留完整行只改链接）正对这条意图，未多做也未少做：非目标明确排除了改状态闭集、加 frontmatter 字段、改索引分节/列名、动契约/架构/需求面；8 个条目整文件移动、内容零改（已核对 8 个文件的 `status: accepted-risk` 全部在 `docs/debt/tech/`，据此独立确认对象域正确）。主索引保留完整行、不建独立子索引的选择与 human「不要混在一起」（指条目文件物理分离）一致，未越界去改「索引里也只留指针」——后者 human 未要求，architect 已在 §8 留作可选项待 human。

**纪律合规 — 通过。** 头部 `> **gov-flow**: direct-implementation` 在场；轻量 landing-manifest 每行均合 `路径 | 归属 | 保护标记` 三列，目录条目以 `/` 结尾，保护标记全为 `ordinary`，未写逐行改法，符合 gov-change「常规流程」第 1 步。归属标注经 scope-map 亲核无误：`docs/debt/**` 的写权只在 integrator / adjudicator（`.claude/scope-map.json` 的 `agents.integrator.allow`、`agents.adjudicator.allow`），architect 无此写权，故 manifest 把 `docs/debt/README.md` 与四个 `docs/debt/<域>/` 归 `main-thread` 正确；其余 `.claude/{scripts,rules,references,skills}/**`、`docs/templates/**` 均在 architect allow 内、且不落任何 deny 保护面（`scope-map.json` / settings / 指令根 / 自身与 review-loop 定义），故归 `architect | ordinary` 正确。本批不碰 `docs/contracts/**`，不触发契约包。§5 已预置「会话级权限拦截则交回主线程、不绕过」的兜底，合流程。

**撞车复核 — 通过。** 实检 `delivery/review/` 近批：无其它**在途**批修改 `debt-ledger-shared.mjs` / `debt-render.mjs` / `debt-doctor.mjs` / `landing-fidelity-check.mjs`（其余命中这些字样的 PROPOSAL 均为已落地历史批，仅引用不复改）。最接近的并行批 `261212-gov-review-release-pr-title-summary` 只**运行** `debt-render.mjs` 把 gov 域 `ARQ-261206` 结项归档，不动脚本判定；它与本批在账本上的交叠限于生成件 `docs/debt/*/INDEX.md`，已有 `merge=union` + 合并后重跑渲染自愈（`.gitattributes` 第 28–29 行）——git 层面无同文件同 hunk 冲突。`docs/debt/gov/` 立项前检索亦无同题条目（events 第 1 行已记，我复核 `docs/debt` 下无 `_accepted`/已接受风险子目录相关条目）。

**牵连面完整 — 大体通过，附一条须修订的事实错误（见 F1）。** 我按「读取路径 / 位置检查 / 归位兜底 / 闸证 / 文档约定」五个面独立普查：

- 读取路径：`readItems`（`debt-ledger-shared.mjs:165-192`）确只认顶层与 `_archive/<年>/`，新目录不扩展则搬入后条目会从索引**消失**——architect 的判断成立，且我确认它是**唯一**的条目读取路径（`debt-render` / `debt-doctor` 的 `expectedIndexes`、`--check`、doctor 偏移检测全部经由它派生；无第二处 `readdirSync` 扫域目录）。
- 位置检查：doctor 的 `mislocated`（`debt-ledger-shared.mjs:250-253`）已通用地走 `expectedRel`，`expectedRel` 加分支后检查逻辑自动继承、无需改 `checkItems`——与 §4.4 一致。
- 归位兜底：`landing-fidelity-check.mjs:513-523` 的 `targetCandidates` 现只在 `_archive/<年>/` 补找，新目录须对称补探 `_accepted-risk/`，否则引用旧顶层路径的批落地核验会把引文判 missing——architect 判断成立（自检夹具在 `:863-867`）。
- 闸证：`pre-merge-escalation-gate.mjs:389` 的 `LEDGER_ARTIFACT_PREFIXES` 以 `docs/debt/tech/` 等**目录前缀**匹配，新路径 `docs/debt/tech/_accepted-risk/<ID>.md` 天然被覆盖；另一处读账本 = contract 域递归遍历（`:320-334`），同样天然覆盖。**前置升级闸零改动结论成立**；`governance-gate-shared.mjs` 内不含任何账本路径谓词，亦无须改。
- 其它消费方：`retro-efficiency.mjs:68` 按 `docs/debt/` 前缀，覆盖；`crq-migrate.mjs` 为留存不跑的历史件，不构成影响；`docs-sync-check.mjs` / `closeout-check.mjs` 的 `docRefs` 存在性核验是**按单包**运行（`taskPackagePath()` 单上下文），不全局回扫历史包，故历史引用悬空不会在闸链上翻红（我确认引用涉及的 `261028-m6-k2a-p1-home-16px`、`261117-session-end-intent-longretry` 两包均已落地，带 `supervisor-verdict.json` / `verdict.json`，不会被重跑核验）。
- 文档约定：`repo-structure.md:21`、`task-intake-and-slicing.md:134-135`、`debt-item.template.md:56`、`debt/README.md:17/19/27` 均陈述归位约定、须同步，architect 已列入「必须修改」。`repo-structure.md:64-73` 的「四种同名物消歧」表不新增索引文件故不动——正确。`docs/glossary.md:47` 有一句摘要式定义提到「已结条目自动归位 `_archive/<结项年>/`」，因改动不移除已结→归档语义、未断言「其余恒留顶层」，故**不构成事实冲突**（见 F2，非必须）。

#### 二、问题清单（按严重度）

**F1（须在 FROZEN 前修订 / 事实错误，非方向问题）** — §3 对「历史旧路径引用」的分布陈述不准，且会被写进 `docs/debt/README.md` 迁址记。architect 写「共 9 处……全部位于已落地的任务包 `261117-session-end-intent-longretry` 与 intake 记录 `261115-session-channel-resident`」。亲核实测（`grep -rn "docs/debt/tech/<id>.md"`）：指向的两个条目是 `ARQ-261029-home-temp-marker-producer` 与 `TECH-261014-autoconnect-gives-up-silently`；按行计 9 处、按实际出现计 10 处（`261117/input-brief.md` 2 行内出现 3 次）。位置除所列外，还包括 **`delivery/taskpackages/261028-m6-k2a-p1-home-16px/{docs-delta,review-packet}.md`**（引 ARQ-261029，architect 完全未提）、以及 `delivery/review/261115-arch-review-session-channel-resident/PROPOSAL.md`、`delivery/workstreams/261115-session-channel-resident/PROPOSAL.md`（均非「intake 记录」）。**处理**：architect 修订 §3 该条与 README 迁址记措辞——建议改成「历史制品（已落地任务包 / review 与 workstream 制品）中的旧顶层路径引用悬空，属已知代价，按 ID 递归 grep 即可寻回」，不写会随计数口径漂移的精确处数、不列会漏项的白名单；设计结论（不回填、作已知代价登记）不受影响。此为一般完备性修订，由 architect 改，不升级 human。

**F2（可选 / 非阻断）** — `docs/glossary.md:47` 摘要定义可顺手补半句「已接受风险条目归位 `_accepted-risk/`」，使「位置=状态纯函数」在全仓术语面完整；但因该句未断言「未结恒留顶层」、未与改动冲突，不补亦不影响正确性。若补，须同步进 manifest（现未列），否则属出 scope。

**F3（可选 / 非阻断）** — `debt-item.template.md:57` 与 `.claude/skills/gov-arq/SKILL.md:46` 的查重命令 `grep -l "…" docs/debt/*/*.md` 是**非递归**形态，本就够不到 `_archive/<年>/`（190 条已结）与新增 `_accepted-risk/`（8 条）。此为既有缺口的延伸、非本批引入，architect 已列「可选提法更新」（manifest 已含 gov-arq、模板本就在改）。建议顺手改成递归 `docs/debt/`（模板既已在改，零额外成本，且能实际降低漏查重概率），但不作冻结条件。

#### 三、对 architect 待确认事项（§8）的意见

- 目录命名 `_accepted-risk`：命名与「位置=状态值」自洽、与 `_archive` 同风格，可作默认；改名的确只动一常量，不阻塞。
- 索引形态（主索引保留完整行、不建子索引）：理由成立（复议触发列须让读者一页可见、8 条不值得新增索引与合并配置、已接受风险仍计未结）。除非 human 明确要求索引也只留指针，否则维持本方案。
- 历史引用悬空作已知代价：结论成立（见牵连面关于无全局回扫的核查），但**措辞须按 F1 修订**。
- main 领先 3 个提交：与本批无交集，合并前照常回同步属主线程职责。

#### 四、判档结论

**常规流程，不加条件加强。** 事实依据：归位规则（`expectedRel`）位于 `debt-ledger-shared.mjs`，**不属于**「条件加强」节列举的六个核心落点——前置升级闸（`pre-merge-escalation-gate.mjs`）判定零改动、共享闸库（`governance-gate-shared.mjs`）无账本谓词零改动、merge-driver 不动、deny-main-push 不动、enforce-scope 不动、INDEX landed 推导（`changes-index.mjs`）不动。`landing-fidelity-check.mjs` 的改动是 `targetCandidates` 的**纯增量兜底**（仅在旧精确路径不存在、且文件确在 `_accepted-risk/` 时命中），不放宽既有判定、不产生非已接受风险文件的假命中，故不构成「核心合并保护逻辑」变更。变更可逆（回退即恢复）、自愈（重跑渲染重推位置、doctor 抓错位）、无方向分叉，不进 Track A。据此无需第二独立核验 / 新鲜评审实例 / 详细普查。若实施中发现 `landing-fidelity` 兜底需改共享闸库或闸判定语义，属设计外扩，须回本评审。

#### 五、实施阶段提醒（自测须覆盖的判别力）

- `readItems` 新分支务必防御性跳过 `INDEX.md`、rel 记 `_accepted-risk/<文件名>`；其判别力 = 反转（不扫新目录）时应出现条目消失/`index-stale` 红。
- `renderIndex` 已接受风险行链接须取**实际位置**、其余行仍 `<ID>.md`；判别力 = 反转回 `<ID>.md` 时链接夹具变红。位置说明行只在有条目时输出。
- `expectedRel` 三分支互斥、无需优先级；渲染器自检夹具 7（`:177`）须补 accepted-risk 用例，搬迁夹具须覆盖「顶层→`_accepted-risk`」「`_accepted-risk`→顶层（重开）」「`_accepted-risk`→`_archive/<年>`（结项带年份）」「已在位不动（幂等）」四种。
- `debt-doctor` 只需加夹具（`checkItems` 逻辑不改）：accepted-risk 在顶层→`mislocated` 红、在 `_accepted-risk/`→不红（正控）。
- 自检通过提示的条数串（`debt-render.mjs:186` 的 `10/10`、`debt-doctor.mjs:124` 的 `17/17`）须随夹具数更新，避免假计数。
- `landing-fidelity` 自检须建 `docs/debt/<域>/_accepted-risk/` 目录与文件，断言旧顶层路径经兜底命中**新落点**、且非债务路径/非已接受风险文件不误回退。
- **落地顺序**：commit 1（architect 改脚本+规则/引用/模板）后 `debt-doctor` 会在旧位置报 8 条 `mislocated`、`debt-render --check` 报待重渲染——这是预期中间态，**只有**主线程跑完 `node .claude/scripts/debt-render.mjs`（移动 8 文件 + 重渲染 tech INDEX）并改 README（commit 2）后验收 3/4/5 才可判绿；`reviewedCommit` 钉点须落在**含 render 的最终 commit**。验收 4 的摘要行「未结 28（…已接受风险 8）；已结 52」我已在 `docs/debt/tech/INDEX.md:10` 亲核与现盘一致。
- 合并回同步其它批（如 release-pr-title 批）后须重跑 `debt-render.mjs` 使 union 中间态自愈。

#### 六、verdict

verdict: GREEN

（GREEN 生效条件：F1 的 §3 事实更正与 README 迁址记措辞修订须在标 FROZEN 前落盘；此为文本精度修订，不改设计、scope 或验收标准。F2/F3 为可选、不作条件。若修订中暴露 scope 或设计变化，回本评审。设计层面无须第二独立核验。）

### R2 实现评审（architect-reviewer 真实 diff 审，2026-12-12）

区分于 R1 设计评审：本节审 `main...HEAD` 的真实实现（HEAD = `c8d95f24`），核对意图、scope、消费方与测试判别力。所有计数、命令行为与 file:line 均为我亲核，未采信作者/主线程报告。

一、scope 与归属：`git diff --name-only main...HEAD` 的非证据改动共 18 个文件，全部落在 FROZEN §9 manifest 内——architect 归属 = 四个 `.claude/scripts/*.mjs`、`repo-structure.md`、`task-intake-and-slicing.md`、`debt-item.template.md`、`gov-arq/SKILL.md`（提交 `f1ecf163`）；main-thread 归属 = `docs/debt/README.md`、`docs/debt/tech/INDEX.md` 与 8 个 `_accepted-risk/*.md`（提交 `c8d95f24`）；证据尾 = 本批 `PROPOSAL.md`/`events.jsonl`（属 `delivery/review/<changeId>/`，`isEvidenceTailPath` 识别）。无出界文件；`docs/debt/{gov,requirement,contract}/` 零改动（manifest 内未用，合规）；`docs/glossary.md` 未动（F2 可选、且不在 manifest，未越界即正确）。作者≠最终审者维持。

二、8 个条目内容零改：`git diff -M --summary` 显示 8 个文件均为 100% 相似度的纯重命名，0 行内容变化，符合「整文件移动、内容零改」。

三、与冻结意图/边界/方案一致，逐条对照 R1 §5 的实施提醒：`readItems` 新分支用 `withFileTypes` 只收文件、跳过 `INDEX.md` 与子目录、rel 记 `_accepted-risk/<文件名>`（`debt-ledger-shared.mjs:181-190`）；`renderIndex` 局部变量行链接取 `x.rel || <id>.md`、仅在已接受风险一节有条目时输出位置说明行（`debt-render.mjs` 内），未结/无日期已结行仍 `<ID>.md`；四种流转夹具齐全（`debt-render` 夹具 10 覆盖 顶层→新目录 / 重开→顶层 / 结项带年份→`_archive` / 已在位不动，另含无日期已结→顶层）；`landing-fidelity` 的 `targetCandidates` 对称补探 `_accepted-risk/` 并修正了旧「归档目录缺失即早退」的分支（`landing-fidelity-check.mjs:513-529`）；自检条数提示改为计数式现推（`debt-render` 输出 `${total}/${total}` = 23/23、`debt-doctor` = 29/29），不再手填。

四、独立复跑（非采信）：`debt-render --self-check` 23/23、`debt-doctor --self-check` 29/29、`debt-render --check` 退出码 0、`debt-doctor` 红项零命中（253 条，gov152/tech80/requirement5/contract16；advisory `closed-no-date=1` 即 contract 域无结项日期的那条，合法）、`landing-fidelity --self-check` 全过（verbatim-quotes 13/13、dir-anchor-expansion 7/7、isFrozen 19/19）；再跑 `debt-render` 八个索引全部「未变」、`git status` 仍干净（幂等）。

五、核心合并保护逻辑零改动：`git diff main...HEAD` 对 `pre-merge-escalation-gate.mjs`、`lib/governance-gate-shared.mjs`、`merge-driver.mjs`、`scope-map.json`、`settings.json`、`verify-gates.json`、`AGENTS.md`、`CLAUDE.md`、`DEV-GOVERNANCE.md`、`architect.md`、`architect-reviewer.md` 合计 0 行差异，与设计「闸零改动」结论一致。

六、测试判别力（反转实测，非只看测试名）：在临时副本上逐项反转后复跑自检，均如预期变红——①删 `expectedRel` 的 accepted-risk 分支 → `expectedRel-accepted-risk` 与 `accepted-risk-relocation` 红；②禁用 `readItems` 的 `_accepted-risk` 分支 → `readItems-accepted-risk-dir` 红；③把索引链接还原为恒 `<ID>.md` → `accepted-risk-link-actual-location` 红；④去掉 `landing-fidelity` 的 accepted-risk 兜底探针 → `已接受风险兜底·命中新目录` 红（got null）。四条关键夹具确具判别力。

七、发现的问题与处置：

- OBS-1（轻微，不阻断，本批不要求修）：渲染器运行期逐条提示仍写「归档归位：… → `_accepted-risk/…`」（`debt-render.mjs:275`），已接受风险搬移用「归档」措辞不贴切。我判断不改：该串是控制台一次性输出、不落盘、不被任何闸或消费者解析，零行为影响；本批的非证据 diff、scope 与验收均不受其影响。若日后触碰该脚本，可顺手改成中性的「归位」；不列为冻结/落地条件。
- OBS-2（很轻微，不阻断）：`debt-doctor` 夹具 16 的 `accepted-risk-index-false-positive` 子断言是自指的（`have` 由同一 `expectedIndexes` 派生），即便链接写错也不会红，属弱断言；但真正的链接正确性由 `debt-render` 夹具 11 承接，且我反转实测其可红，故净覆盖充分，无须改。
- F1（设计评审须修订项）：已在 `589832c7` 落盘——§3 与 README 迁址记改为非穷举措辞（不写精确处数、不列文件清单、按 ID 递归检索寻回），措辞准确。
- F3（可选提法更新）：已采纳——`debt-item.template.md:57` 与 `.claude/skills/gov-arq/SKILL.md:46` 的查重改为递归 `grep -rl … docs/debt/`。F2（glossary）按可选未动，合规。

结论：实现与冻结意图、边界、方案一致，scope 未超，消费方覆盖完整，测试判别力经反转实测成立；无阻断问题。判档维持常规流程（设计评审已裁、实现未引入核心落点变更，事实不变）。

verdict: GREEN
reviewedCommit: c8d95f24b2487319f2a259438d003896e17addbb
reviewedTree: 234401dde9888fbc1861b1eb2d72dd44fa301dfa

## 11. 实施记录

### 11.1 实施提交（architect，2026-12-12）

范围 = §4.4「必须修改」表里归属 architect 的 8 个文件，全部在轻量清单内；`docs/debt/**` 下的条目移动、索引重渲染和账本说明没有动，按 §7 归主线程在本提交之后运行渲染器完成。

| 文件 | 实际改动 |
|---|---|
| `.claude/scripts/debt-ledger-shared.mjs` | 新增目录常量 `_accepted-risk`；归位函数增加「已接受风险」分支；账本读取增加对新目录的扫描（防御性跳过 `INDEX.md` 与子目录，相对位置记为 `_accepted-risk/<文件名>`）；文件头注释同步约定文字 |
| `.claude/scripts/debt-render.mjs` | 主索引未结各行的链接改为按条目实际相对位置输出；已接受风险一节有条目时输出一行位置说明；自检改为计数式断言并新增夹具 10（四种流转）、11（链接、位置说明、摘要计数）、12（读取新目录）；文件头注释同步 |
| `.claude/scripts/debt-doctor.mjs` | 检查逻辑没有改；自检改为计数式断言并新增夹具 16（已接受风险条目在顶层报位置不符、在新目录不报、在位时索引比对不误报） |
| `.claude/scripts/landing-fidelity-check.mjs` | 目标文件解析的归位兜底对称补找 `_accepted-risk/`，既有 `_archive/<年>/` 补找不变；自检新增两具（命中新目录、文件不在新目录时不误命中） |
| `.claude/rules/repo-structure.md` | `docs/debt/` 一行补「已接受风险条目由渲染脚本自动归位 `_accepted-risk/`，主索引仍留完整行、不设子索引」 |
| `.claude/references/task-intake-and-slicing.md` | 引用 debt 条目的合法路径形态由两种改为三种；起包自查补「裁为已接受风险时同样要预留归位形态」 |
| `docs/templates/debt-item.template.md` | 纪律第 2 条补已接受风险条目的位置约定；第 3 条查重命令改为对 `docs/debt/` 的递归检索 |
| `.claude/skills/gov-arq/SKILL.md` | 第 5 步查重命令改为对 `docs/debt/` 的递归检索 |

### 11.2 自检输出（实施后终态）

| 自检 | 输出 |
|---|---|
| `node .claude/scripts/debt-render.mjs --self-check` | `debt-render --self-check: ok (23/23)`，退出码 0 |
| `node .claude/scripts/debt-doctor.mjs --self-check` | `debt-doctor --self-check: ok (29/29)`，退出码 0 |
| `node .claude/scripts/landing-fidelity-check.mjs --self-check` | 13 组自检全部通过，退出码 0；其中 cite-check 组由 22 项增至 23 项并通过 |

两个脚本原先手填的通过提示条数（「10/10」「17/17」）与实际断言数不符，现改为按实际执行的断言数现推，终态数字 23 与 29 即由此得出。

### 11.3 反转验证

做法：每一点实现临时改回反向形态，跑对应自检确认只有指向该点的新夹具变红，然后恢复并重跑确认全绿。共做 7 次，结果如下。

| 临时反转 | 变红的夹具 |
|---|---|
| 归位函数去掉已接受风险分支 | 渲染器 `expectedRel-accepted-risk`、`accepted-risk-relocation`；doctor `accepted-risk-mislocated`、`accepted-risk-placed-false-positive` |
| 账本读取不扫描新目录 | 渲染器 `readItems-accepted-risk-dir`（条目从账本消失） |
| 新目录扫描去掉 `INDEX.md` 防御 | 渲染器 `readItems-skips-index-in-accepted-risk-dir` |
| 主索引链接改回恒为 `<ID>.md` | 渲染器 `accepted-risk-link-actual-location`（其余夹具不红） |
| 位置说明改为无条件输出 | 渲染器 `accepted-risk-note-absent-when-empty` |
| 位置说明整行移除 | 渲染器 `accepted-risk-location-note` |
| 落地核验兜底去掉新目录补找 | 落地核验 `已接受风险兜底·命中新目录`；既有归档兜底夹具不红 |

恢复后四个脚本里没有残留临时标记，三个自检重跑结果与 11.2 一致。

### 11.4 临时账本全流程演练与真实账本的中间状态

在系统临时目录里建了一个两条条目的夹具账本做全流程演练，没有碰真实账本：已接受风险条目在顶层时 doctor 报 1 条位置不符；运行归位和渲染后，条目落在 `_accepted-risk/`，主索引摘要为「未结 2（待拍板 0 / 待触发 1 / 已接受风险 1）」，该行链接指向 `_accepted-risk/<ID>.md`，四域索引齐备时 doctor 红项为 0；把条目改回待触发后自动搬回顶层；再裁为已接受风险并带年份结项后，直接从 `_accepted-risk/` 搬入 `_archive/2026/`。

真实账本在本提交之后、主线程运行渲染器之前处于设计评审第五节预告的中间状态：`debt-doctor.mjs` 对 8 个仍在 tech 域顶层的已接受风险条目报位置不符，另有 1 条「待重渲染」指向 `docs/debt/tech/INDEX.md`。本提交没有为了消除这个中间状态去动任何账本文件；§6 的真实账本验收第 2 至第 5 项要等主线程运行渲染器之后才能判。
