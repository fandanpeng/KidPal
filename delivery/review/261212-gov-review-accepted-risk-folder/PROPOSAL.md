# 261212-gov-review-accepted-risk-folder · 已接受风险条目独立目录（轻设计 PROPOSAL）

> **状态：DRAFT**（待 architect-reviewer 设计审 GREEN 后由主线程标 FROZEN）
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
- 对这 8 个条目旧顶层路径的完整路径引用共 9 处，指向其中 2 个条目，全部位于历史制品（已落地的任务包 `261117-session-end-intent-longretry` 与 intake 记录 `261115-session-channel-resident`）。当前在途包 `261212-deploy-dry-run-readonly-stamp-baseline` 没有引用。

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
| `docs/templates/debt-item.template.md` | 「三条纪律」第 2 条补一句已接受风险条目的位置约定 |
| `docs/debt/README.md` | 「去哪里找」「结项」两处补已接受风险条目的位置；追加一条迁址记录，说明指向旧顶层路径的历史引用悬空属于已知代价（按 ID 检索即可找到） |
| `docs/debt/tech/` 下的条目与索引 | 8 个条目文件由渲染器移入 `_accepted-risk/`（内容零改），主索引重渲染；全部由运行渲染器产生，不手工改写 |

可选的提法更新（不改也不影响本批正确性）：

- `.claude/skills/gov-arq/SKILL.md` 与条目模板里的查重命令写作 `grep -l "<关键词>" docs/debt/*/*.md`，这个通配形态本来就够不到 `_archive/<年>/` 和新增的 `_accepted-risk/` 里的条目；可以顺手改成递归检索 `docs/debt/`。这是既有缺口的延伸，不是本批引入的。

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
- **历史引用悬空**：9 处指向旧顶层路径的引用在历史制品里，本批不回填，按「已知代价」登记在账本说明里。
- **main 领先 3 个提交**：与本批无交集，合并前照常回同步。

## 9. 轻量 landing-manifest

预计范围（实际非证据改动必须是它的子集；允许目录；标记为可选的条目最终未改也合规）：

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

## 11. 实施记录

（设计评审通过后，architect 在此追加实际改动与测试证据。）
