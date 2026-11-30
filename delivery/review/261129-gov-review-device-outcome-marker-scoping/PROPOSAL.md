# PROPOSAL · 261129-gov-review-device-outcome-marker-scoping

> **状态：FROZEN v1.0（2026-11-30 主线程冻结 —— architect-reviewer 设计审 verdict GREEN 在本文件 `:265`、四查全 PASS；判档 = 常规流程 + 条件加强两项〔landing-verifier 必启，依据 `gov-change.md:34` 核心落点「前置升级闸」；主线程代落 `verify-gates.json` 与 `.gitattributes` 两件保护面，依据 `:38`〕；reviewer 的 5 条非阻塞实施前条款中 R1/R2/R3 已由 architect 于冻结前落正文（主线程逐处亲核在场）、R4 留实施期、R5 归主线程簿记；OQ1 与 OQ5 经 reviewer 裁断已闭合，OQ2/OQ3/OQ4 经 human 2026-11-30 裁定已注记于 §7。冻结意图、边界、关键方案与验收标准，不冻结未来字节）**
> **gov-flow**: direct-implementation
> **范围：只改前置升级闸的设备结果 marker 输入层（归属判定 + 解析精度两修）、其归属表数据、marker 书写约定文面，以及 `delivery/workstreams/` 两件生成件的 `merge=union` 漏配。不改设备轮判定本体（`assessDeviceOutcome` 函数体零改动）、不改契约门、不改 dev-loop 流程、不改任何已合并的固件冻结验收件、不改 `merge-driver.mjs`。**
> **设计依据：human 2026-11-29 裁「先起 /gov-change 修闸」（本批 events.jsonl seq=1）；缺陷机理与影响面由主线程逐行实读定位并随派发抄录。本文全部行号、夹具名、计数与 baseline 输出均在 `C:/AI/KidPal-pod-m2` 起草期实读实跑复核（闸文件 blob dd79a500 / 108040 bytes，gov、pod-m2、main 三树同字节）。**

## 1. 目标与非目标

### 目标

把「谁引用了一件共享冻结验收件」与「谁拥有该件里的设备结果申报」分开，使前包留在冻结验收件里的 `device-outcome` / `host-uncompilable-path` marker 不再泄漏绑定后续包；同时修掉同一函数内两处 marker 解析精度缺陷，并补齐 `delivery/workstreams/` 两件生成件的 `merge=union` 漏配。

预期效果：`261124-preset-points-config`（云端包、零固件生产面改动、实现全绿）在前置升级闸上不再因 `device-outcome-declaration-conflict` 与 `device-round-evidence-missing` 两条被 BLOCK，也不再因 `delivery/workstreams/INDEX.md` 实撞被 `parallel-overlap-tier3` BLOCK；而任何**真有**设备轮义务的包，其判据、理由字符串与证据要件一字不松。

### 非目标

- 不改 `assessDeviceOutcome`（`:490-576`）的判定语义、不改任何 BLOCK 理由字符串、不改 `evaluate` 的消费方式。
- 不新增闸、不新增 blocking 制品、不放宽 `device-round-evidence.md` 的任何要件（三形态最小要件、`binaryRef` SHA-256 对账、sourceCommit 祖先判定、逐 ref PASS 目击）。
- 不引入 `userVisible` 的第三形态，也不改 launch-card 的申报 schema（那是 §7 OQ2 的独立批）。
- 不回填、不改写任何已合并的固件冻结验收件；本设计零 `firmware/**` 改动。
- 不修分支级 diff 带来的过度归属（§7 OQ4）、不修 `--project-dir` 与进程 cwd 可能不同树的上下文混用（§7 OQ5）、不扩 `delivery/milestones/STATUS.md` 的 union 面（§7 留根）。
- 不落 ARQ-261117 建议③与其耐久纪律文面（只在本次按建议①②消费，理由见 §4.3 第 4 条）。

## 2. 关键方案

### 2.0 根因一句话

`acceptanceDeviceMarkers`（`pre-merge-escalation-gate.mjs:474-487`，现未导出）遍历 `taskpackage.json.acceptanceTestsFile[]`，对每件**全文逐行**匹配 marker，且**不区分 marker 属于哪个 changeId**。冻结验收件是长寿命共享制品，marker 是它某一次作者包留下的永久注记；因此「引用该件」被错当成「拥有该件的设备结果申报」。下游 `assessDeviceOutcome` 拿到的 `markers` 输入本身就是错的——**缺陷在输入层，不在判定层**，这决定了本批的改动位置。

### 2.1 T1 · marker 归属表（根治泄漏）

**(a) 归属表（数据面，protected，main-thread 落）**：`.claude/verify-gates.json` 的 `deviceOutcomeGate` 下**新增** `markerOwnership` 数组，每行 `{ "file", "ownerChangeId", "note"? }`。`file` = 仓根相对路径，与该件在 `acceptanceTestsFile[]` 里的写法同形；比较前把反斜杠归一为正斜杠、去掉前导 `./`。既有键 `evidenceRef` / `hostUncompilablePaths` / `hostUncompilablePrefixes` 与 `_doc` 一字不改，只在 `_doc` 补一句该表语义与「文件级粒度」留根（§3.4）。首批四行：

| `file` | `ownerChangeId` | 该件 marker（行号实证） |
|---|---|---|
| `firmware/main/test/four_page_skeleton.acceptance.c` | `261104-k0a-four-page-skeleton` | `device-outcome: K0A-E3（…）` `:27` / `host-uncompilable-path: …kidpal_render_node.cc` `:29` |
| `firmware/main/test/reward_goal_config.acceptance.c` | `261104-k4-reward-goal-config` | `K4G-L1` `:14` / `…kidpal_render_node.cc` `:15` |
| `firmware/main/test/session_channel_resident.acceptance.c` | `261116-channel-resident-core` | `SCR-A8` `:19` / `…application.cc` `:20` |
| `firmware/main/test/session_end_intent_longretry.acceptance.c` | `261117-session-end-intent-longretry` | `SEI-A1 SEI-A2 SEI-A3 SEI-A4` `:7` / `…application.cc` `:8` / `…mcp_server.cc` `:9` |

四行的 `ownerChangeId` 不是推断，是起草期实跑各包 `taskpackage.json` 的 `acceptanceTestsFile[]` 得出的（证据见 §4.3 第 2 条）：`four_page_skeleton` 与 `session_end_intent_longretry` 各只被一个包列过；`reward_goal_config` 被 `261104-k4` 与 `261124` 同列、`session_channel_resident` 被 `261116` 与 `261117` 同列，两组均取更早者为 owner。

**(b) 归属解析（逻辑面，落点 = 闸脚本）**：`acceptanceDeviceMarkers(taskPackage, dir)` 增第三参 `ctx = { changeId, markerOwnership, loadOwnerAcceptanceFiles }`（末项是可注入的读取函数，供 self-check 用夹具替换真实 IO）。逐件解析时按件定 owner，再按 owner 决定是否绑定：

- 无归属行 → `owner = null` → **绑定本包**（与今日行为逐字一致，严格方向）；
- `owner === ctx.changeId` → **绑定本包**；
- `owner !== ctx.changeId` → 跑归属核验三条，**全过 → 不绑定（继承）**，任一不过 → **绑定** + advisory 点名被拒原因。

**(c) 归属核验三条**（全部只读文件系统：不跑 git、不读 diff、不联网，因此确定、廉价、可在临时目录夹具里直测）：

1. owner 包记录在场且可解析：`delivery/taskpackages/<ownerChangeId>/taskpackage.json` 存在且 JSON 可解析；
2. owner 确实拥有该件：其 `acceptanceTestsFile[]` 含该 `file`。**这条是决定性的防伪条**——一件新写的验收件不可能被一个更早的包列过，所以「把本包的新申报挂到旧包名下以躲真机轮」在此必被拒；
3. 时序：`ownerChangeId` 按字典序**严格小于**当前 `changeId`（changeId 形如 `YYMMDD-slug`，字典序即时间序；只允许向过去继承）。`ownerChangeId` 另须命中 `CHANGE_ID_PREFIX_RE`——具名导入单源 `.claude/scripts/lib/changeid-shared.mjs`，不在闸内另造正则。

**(d) 内部异常不得冒泡**：归属核验里任何读取/解析异常就地捕获，降级为「不采信该归属 → marker 绑定」+ advisory。**不得让它冒泡到 `collectDeviceOutcome` 的 catch（`:620-622`）**——那会把一件畸形的外包 `taskpackage.json` 放大成对所有合并的 `device-outcome-probe-fail-closed`，是比原缺陷更大的失效面。

**(e) 透明化（只进 advisory，永不进 reasons）**：结果对象新增 `inheritedDeviceMarkers[]`（件、owner、被继承的 refs/paths）与 `rejectedMarkerAttribution[]`（件、声称 owner、被拒原因）。`evaluate` 只消费 `reasons`（`:697-698`），故两者对放行/BLOCK 零影响；但 `--probe-out` 已整体序列化 `deviceOutcome`（`:1495`，merge-driver 落 `delivery/taskpackages/<changeId>/overlap-probe.json`），因此操作者撞 BLOCK 时能在探测面制品里看到「哪些 marker 被继承、哪些归属被拒及为何」。

**这两个新字段的落点写死（FROZEN 前补明，防与 (f) 自相矛盾）**：`inheritedDeviceMarkers` / `rejectedMarkerAttribution` 由 `acceptanceDeviceMarkers` 随 markers 一并回带，**在 `collectDeviceOutcome`（`:578-623`）内附加到它自己的返回对象上**（即 `assessDeviceOutcome` 调用返回之后、`return result` 之前的那一段），**不得写进 `assessDeviceOutcome` 的 return**。写进后者会直接违反 (f)「该函数体不改一行」，并令 §3.1 抓手一（该函数体在 diff 中零 hunk）转红。advisory 文本同理：push 进 `result.advisories`（`collectDeviceOutcome` 一侧），不改 `assessDeviceOutcome` 内部那个恒空的 `advisories`（`:492`）。

**(f) 判定层零改动（结构性保证）**：`assessDeviceOutcome`（`:490-576`）函数体**不改一行**；归属判断全部在它之前完成，喂给它的 `markers` 只含属于本包的申报。于是 §3.3 的回归红线不是「测过没坏」，而是「根本没被碰」——reviewer 与 landing-verifier 可直接核 diff 里该函数是否出现在任何 hunk 中。

**(g) 导出面扩大（显式申报）**：`acceptanceDeviceMarkers` 由 `function` 改为 `export function`（`:474`）。理由 = 归属判定必须能用临时目录夹具直测正反两面，否则只能靠端到端跑真 git 树才测得到，正是 ARQ-261117 点名的「等真实包撞」形态。消费方不变：起草期实跑 grep 确认全 `.claude/scripts` 与 `.claude/hooks` 内，除本闸自身外**无任何** `assessDeviceOutcome` / `acceptanceDeviceMarkers` / `deviceOutcome` 消费方，故导出面扩大不产生第二个调用点。

### 2.2 T2 · marker 解析精度两修（同一函数内，按 `gov-change.md:53` 属小 fix 随批搭车）

- **T2a 多 token 静默丢弃（向松失效）**：`:481` 的正则 `device-outcome:\s*([A-Za-z0-9][A-Za-z0-9_-]*)` 只捕获一个 token，故 `session_end_intent_longretry.acceptance.c:7` 的 `SEI-A1 SEI-A2 SEI-A3 SEI-A4` 只取到 `SEI-A1`，A2/A3/A4 在任何包里都不被 `requiredRefs` 要求。改为捕获「以空白分隔的 ref 连跑」再切分；连跑遇到非 `[A-Za-z0-9_-]` 字符即停，故 `K0A-E3（四页循环/四点页点…` 仍恰得 `K0A-E3`（不把中文说明吞成 ref）。`host-uncompilable-path` 是同族缺陷（`:483` 一行只取首条路径），同批改全局扫描。
- **T2b 文档引用被当活申报**：`session_channel_resident.acceptance.c:1753-1754` 是 REVISION LOG 里逐字引用 marker 字面的说明文字，却被 `:481`/`:483` 扫成活申报。改为**匹配前先剥离行内反引号包裹的片段**，并对每个「剥掉的片段里含 marker 字面」记一条 advisory（幻影可见、不静默）。这与本仓既有散文约定一致（`AGENTS.md`「输出标准」要求内部标识符用反引号包裹）。
- **方向诚实标注**：T2a 向严（多要求 ref），T2b 向松（少认一处幻影）。T2b 的残余面 = 未加反引号的文档引用仍会被当活申报，属严格方向，可接受；反向风险（真 marker 被写进反引号而被忽略）由书写约定禁止（T3）并在 advisory 里可见。
- **与 T1 的相互作用（必须一起看）**：T2a 使该件的继承集从 1 个 ref 变 4 个。因该件有归属行，四个 ref 全走继承面、不绑定任何后续包，故不会造出新的不可能满足的要求；但 advisory 会把「SEI-A2/A3/A4 从未被真机目击」这一**既有事实**显式化——起草期实读 `delivery/taskpackages/261117-session-end-intent-longretry/device-round-evidence.md` 确认其 PASS 记录只含 `SEI-A1` 与 `SCR-A8`，另有一条 `NOT_RUN`。这不是本批引入的缺陷，是本批照出的缺陷，处置见 §7 OQ3。

### 2.3 T3 · marker 书写约定文面（ordinary，architect 落）

`.claude/agents/acceptance-author.md:36` 是 marker 约定的唯一文面来源（起草期实跑 grep 确认：除闸脚本自身外，全 `.claude` 只有这一处描述该约定）。补三点、不改其现有义务：① marker 的归属语义 =「谁写这件、谁的设备结果」，后续包引用同一件**不继承**其设备轮义务，归属表住在 `.claude/verify-gates.json` 的 `deviceOutcomeGate.markerOwnership`；② 一行可写多个 ref（空白分隔），全部会被要求，不得用「只写第一个」的方式缩水申报；③ 文档里引用 marker 字面必须用反引号包裹，裸写会被当成活申报。另在 `.claude/references/dev-loop.md:156`（设备轮证据义务节）补一句归属语义与归属表指针，使 planner/integrator 撞 BLOCK 时能自解——该行若实施时判定冗余可最终未改（轻量 manifest 允许计划内文件未改）。

### 2.4 T4 · `delivery/workstreams/` 两件生成件补 `merge=union`（protected，main-thread 落）

实证：baseline 跑（§4.3 第 1 条）里 `parallel-overlap-tier3` 点名的实撞件恰为 1 件 `delivery/workstreams/INDEX.md`。该件与**同一次 `reconcile()` 写出的** `delivery/workstreams/index.jsonl`（`.claude/scripts/planning-index.mjs:205-206`）都是全量再生成投影，由 `.claude/hooks/planning-sync.mjs` 在编辑 `delivery/workstreams/` 后触发重建，`repo-structure.md:71` 明写「hook 自动生成（编辑 workstreams/ 即重建），勿手改」。两条分支各自再生成 = 结构性双追加，与 `.gitattributes:34-36`（三条 lane INDEX，261026 批 T5）和 `:28-29`（`docs/debt/*/INDEX.md`）完全同型，唯独这两件漏配——起草期 `git check-attr merge` 实测两件均 `unspecified`。

改法：补两行，路径分别为 `delivery/workstreams/INDEX.md` 与 `delivery/workstreams/index.jsonl`，属性 `merge=union`；注释按同文件既有体例写清先例、失效模式与合并后归位手段（`node .claude/scripts/planning-index.mjs` 幂等重渲染）。

诚实标注：union 会先产出内部不自洽的中间态（重复行、计数陈旧），靠重渲染归位——与 `:24-27` 对 debt INDEX 的既有注记同款。闸侧 `parallelOverlapProbe` 的 `union-safe` 判定依赖「union 件不出现在 `conflictedFiles`」（`:444-449` 已核查并在案，无需为 union 件加显式豁免），故本节是**纯数据面改动、零代码改动**，`overlap-tradeoff-block`（`:1229`）/ `overlap-probe-fail-block`（`:1231`）/ `overlap-projection-plus-other-tradeoff`（`:1354`）三条「真实撞仍 BLOCK」的用例不受影响。

**为什么带 `index.jsonl`**：它与 `INDEX.md` 由同一次 `reconcile()` 同时重写、同为已跟踪文件、同一失效模式；只补 `INDEX.md` 会把同一个缺陷留在紧邻的一行上（牵连面完整）。它是工具只读投影，起草期实跑 grep 未发现任何严格解析它的消费方。

### 2.5 已排除的候选（附实证理由，供 reviewer 复核取舍）

1. **marker 内联归属（`device-outcome: <ref>@<changeId>`）+ 回填存量四件** — 排除，两条实证理由：
   - 内联归属是**作者自供**的放宽凭据。现实失效模式不是恶意而是复制粘贴：acceptance-author 往一件旧冻结验收件追加新验收条时，照抄件头既有 marker 行（连同 `@旧包`），新申报就被静默挂到旧包名下、永不要求真机轮。要堵它就得要求「被继承的 ref 必须在 owner 包的 `device-round-evidence.md` 里有 PASS 目击」（ref 级对账），而下一条证明这在本仓不可满足。
   - ref 级对账在本仓**结构性不可满足**：实读 261117 的证据件，只有 `SEI-A1` 有 PASS，`SEI-A2/A3/A4` 从未被要求也从未被目击（正是 T2a 那个缺陷的后果）。若把 ref 级对账设为采信归属的前提，该件的归属永远被拒 → 任何后续包列它即 BLOCK 且无从修（261117 已合并，不会有人再去补目击）= 把今日的可解阻塞换成永久死结。
   - 回填存量还需改四件**已合并的固件冻结验收件**（分属 261104-k0a / 261104-k4 / 261116 / 261117），各自要 REVISION LOG append 与跨包授权载体，且 `firmware/**` 不在 architect 的 scope-map allow 内。归属表方案零固件改动、零跨包授权问题。
2. **按「该件是否在本包 diff 里」定归属** — 排除，实证不成立：闸的 `sourceDiffPaths` 是 `git diff --name-only main...<source>`（`:799-800`），是**分支级**而非包级。起草期实跑确认 261124 的 `main...HEAD` 含 93 件，其中 `firmware/main/test/reward_goal_config.acceptance.c` 在列（同分支更早批的改动），于是「在 diff 里 = 我拥有」会把泄漏原样保留。同一事实还照出分支级 diff 自身是另一处缺陷，见 §7 OQ4。
3. **由闸自动推导 owner（扫全部 `delivery/taskpackages/*/taskpackage.json` 取最早列该件者）** — 排除：changeId 日期前缀只保证跨日的序，同日多包（本仓常态）会按 slug 误判 owner，方向是**向松**（真 owner 的 marker 反而不再绑定它）；且每次合并都要解析全部历史包记录，任何一件畸形即 fail-closed，等于把新失效面加到所有合并上。
4. **`userVisible` 第三形态（云端数据驱动的用户可见结果如何诚实申报）** — 不在本批，见 §7 OQ2：它是判定层新分支 + launch-card 申报 schema 变更 + 一个 human 取舍（什么证据替代固件真机轮），属 `gov-change.md:53` 的 feature 级；且 T1 落地后 261124 已可放行，不构成阻塞。
5. **维持现状 + 写成已知限制** — 排除：闸照 BLOCK，人批不豁免 deviceOutcome（自检 `device-human-approval-does-not-waive` `:1365` 钉死，`planner.md:131` 明写），不解决实际阻塞。

## 3. 保护边界与条件加强

### 3.1 条件加强：第二独立核验（landing-verifier）必启

本批改 `.claude/scripts/pre-merge-escalation-gate.mjs` = `gov-change.md:34` 明列的核心落点「前置升级闸」，故 landing-verifier **必须启用**，不属常规批可省面。我对此无异议（§7 回执第 5 项），并为其准备三个可直接机核的抓手：

- **抓手一（最强，结构性）**：`assessDeviceOutcome`（`:490-576`）函数体在真实 diff 中**零改动**。§3.3 第 3–6 条红线全住在这个函数里，因此它们的保持方式是「根本没被碰」而非「测过没坏」。核验 = 读 diff 看该函数是否落进任何 hunk。**故 §2.1(e) 那两个新字段（`inheritedDeviceMarkers` / `rejectedMarkerAttribution`）的落点受本抓手机械保护**：它们只能附加在 `collectDeviceOutcome`（`:578-623`）一侧，一旦写进 `assessDeviceOutcome` 的 return，该函数体就出现 hunk、本抓手即转红——落点错误不可能悄悄过关。
- **抓手二（计数基线）**：起草期实跑基线 = `{"selfCheck":"pre-merge-escalation-gate","pass":117,"fail":0,"total":117,"ok":true}`（blob dd79a500）。改后要求 `fail=0`、`total ≥ 117 + 新增条数`、既有用例名一条不减、断言一条不松。
- **抓手三（失效方向）**：归属核验的失败方向必须是「绑定」（严格），且新增代码路径**不得**能把异常冒泡成 `device-outcome-probe-fail-closed`。对应用例 `marker-owner-read-throw-degrades-to-bind`（§4.2 第 7 条）。

### 3.2 保护面与实施归属

- `.claude/verify-gates.json`（归属表数据）与 `.gitattributes` 均不在 architect 的 scope-map allow 内 → **main-thread 按本设计处理**（`gov-change.md:16`「保护面由主线程按同一份设计处理」）。归属表是数据行，判定逻辑全在闸脚本内。
- **零固件改动**：本设计不需要触碰任何 `firmware/**` 冻结验收件，因此不产生「gov 批改已合并包的冻结验收」这一授权问题，也不产生 REVISION LOG append 义务。
- 不改 `docs/contracts/**`，不触契约门；本批 PROPOSAL 不含契约包三节。
- 不改 `evaluate`、不改任何 BLOCK 理由字符串、不改 `parallelOverlapProbe` / `DERIVED_STATE_CARVE_OUT` / `VERSIONED_ARTIFACT_RE_LOCAL`、不改 `collectDeviceOutcome` 的 fail-closed catch 语义（只在其内部新增「把继承/被拒归属写进 advisories 与结果字段」）。
- 不改 `merge-driver.mjs`：它已用 `--project-dir <pod worktree>` + `cwd: <同一 worktree>` 调闸（`:1424-1429`），归属表因此从**被合并分支的树**里读——落地顺序见 §4.3 第 3 条。

### 3.3 不得削弱的既有保护（回归红线，逐条 must-stay-green）

1. `device-human-approval-does-not-waive`（`:1365`）：ESCALATE + 人批事件核验 ok 仍不豁免 deviceOutcome。
2. `device-required-missing-evidence-block`（`:1358`）、`device-probe-error-detail-surfaced`（`:1359`）、`device-probe-prefix-not-duplicated`（`:1363`）：缺证与探测异常仍 fail-closed BLOCK，前缀不重复。
3. `device-outcome-declaration-missing`（`:506-508`）：**真的**触了已登记 host 不可编路径而 launch-card 与 acceptance 两面无申报，仍 BLOCK（夹具 `device-host-diff-without-declaration-block` `:1404`）。
4. `:521-526` 四条对真设备轮包全部生效：refs 非空、paths 非空、未登记路径 BLOCK（`device-unregistered-host-path-fail-closed` `:1421`）、申报路径不在 diff BLOCK（**起草期实跑 grep 确认此条现无专属夹具**，本批补，见 §4.2 第 14 条）。
5. `:546` 的 `binaryRef` + SHA-256 对账与 `:540-545` 的 sourceCommit 祖先判定不得放宽（由抓手一结构性保证；**此条现亦无专属夹具**，本批补，见 §4.2 第 15 条）。抓手一的保证范围**含落点约束**：§2.1(e) 的 `inheritedDeviceMarkers` / `rejectedMarkerAttribution` 两个新字段只能落在 `collectDeviceOutcome`（`:578-623`）一侧，不得写进 `assessDeviceOutcome` 的 return（写了即该函数体出现 hunk、抓手一转红）。
6. `device-acceptance-marker-overrides-false-declaration`（`:1418`）：**无归属**的 marker 仍能推翻虚假的 `userVisible:false` 申报并 BLOCK。这条钉死「归属表缺席时行为与今日逐字一致」，是本批最重要的向松防线。
7. `collectDeviceOutcome`（`:578-623`）的 try/catch fail-closed 语义不变；新增的归属读取异常不得冒泡至此（抓手三）。
8. 并行相交分级：`overlap-tradeoff-block`（`:1229`）、`overlap-probe-fail-block`（`:1231`）、`overlap-projection-derived-state-pass`（`:1352`）、`overlap-projection-plus-other-tradeoff`（`:1354`）行为不变；`parallelOverlapProbe` 与 `union-safe` 判定（`:442-452`）零代码改动。
9. 全量 `--self-check`：`fail=0`，`total ≥ 117 + 新增条数`；既有用例名集合是改后用例名集合的子集（不删、不改名、不松断言）。
10. `device-evidence-{human-visual,serial-capture,kplog}-pass` 三形态（`:1387-1390`）与 `device-kplog-*`、`device-wrong-commit-block`、`device-missing-acceptance-coverage-block`、`device-unregistered-host-path-fail-closed`、`device-board-wiring-prefix-covered`、`device-nonvisible-with-reason-pass`、`device-default-none-*`、`device-placeholder-reason-*` 全簇（`:1391-1421`）逐条仍绿。

### 3.4 诚实残余面（convention-only / 已知松点，本批不闭）

- 归属表是**文件级**粒度：若日后一件冻结验收件承载两个不同 owner 的 marker，文件级归属表达不了，该行必须拆或起批设计内联归属。触发条件写进 `verify-gates.json` 的 `_doc`，作为留根。
- 归属表行的 owner 包必须在**被合并分支的树内可见**（`delivery/taskpackages/<owner>/` 在场）；分支落后于 main 而 owner 包是近期合并的，核验①会失败 → fail-closed 绑定 → BLOCK，remedy = 先把 main 同步进分支（本就是常规做法）。advisory 点名此原因。
- 运行时**不**复核「owner 包是否真的真机目击过该 ref」（理由见 §2.5 已排除候选 1 第二条）。归属表的正确性因此由治理批本身承载：本批四行的核验证据写在 §4.3 第 2 条，landing-verifier 可逐行复核。
- T2b 只剥反引号片段；未加反引号的文档引用仍会被当活申报（严格方向）。
- **归属表的信任锚 = scope-map，不是本批新引入的信任假设**：闸是从**被合并分支的树**读 `verify-gates.json` 的（`:580` `resolve(projectDir, '.claude/verify-gates.json')`；`merge-driver.mjs:205` 的 `projectDir = process.env.CLAUDE_PROJECT_DIR || process.cwd()`，`:1424` 又以 `--project-dir projectDir` 传给闸），所以理论上分支侧改归属表就能自我放宽。挡住它的是 scope-map 对 `.claude/**` 的 per-agent 写边界（实现面各 agent 与 dev-loop 会话无权改 `verify-gates.json`）——这与既存 `hostUncompilablePaths` 登记表（`:595` 同一 `config` 对象读出）**完全同一信任面**：本批没有新增一类信任假设，只是往一个已被同样信任的配置对象里多加一个键。若哪天 scope-map 对 `.claude/**` 的牙松动，两处同时失效，不是本批独有的暴露面。
- 分支级 diff（`main...source`）带来的 `touched` 与 `coveredDiffPaths` 过度归属，本批不修（§7 OQ4）。

## 4. 验收标准

### 4.1 结构性验收（reviewer / landing-verifier 可直接机核）

1. 真实 diff 中 `assessDeviceOutcome`（`:490-576`）函数体零改动（抓手一）。
2. 真实 diff 中无任何 BLOCK 理由字符串被改写；新增字符串只出现在 advisory 面。
3. 非证据 diff ⊆ §5 轻量 manifest；`firmware/**`、`docs/contracts/**`、`delivery/taskpackages/**` 三处**零改动**（261124 的包制品是本批的证据，不是改动对象）。
4. `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` 满足 §3.3 第 9 条。

### 4.2 新增自检用例（每条新判据都要正反两面；沿用既有两种形态：`expect(name, ctx, blocked, reasonFragment)` 与 `cases.push({ name, ok, got })`）

T1 归属（用临时目录夹具直调**导出后的** `acceptanceDeviceMarkers`，注入 `loadOwnerAcceptanceFiles`，不跑 git）：

1. `marker-owner-registry-inherited-not-binding`：归属行 owner ≠ 当前包且核验三条全过 → 该件 refs/paths 不进 `acceptanceRefs` / `hostUncompilablePaths`，进 `inheritedDeviceMarkers`。
2. `marker-owner-self-binds`：owner === 当前包 → 绑定（与今日同）。
3. `marker-unattributed-binds`：无归属行 → 绑定（严格默认；红线 6 的函数级版本）。
4. `marker-owner-not-listing-file-rejected`：归属行声称的 owner 其 `taskpackage.json` 未列该件 → 拒绝归属 → 绑定 + advisory（**决定性防伪条的反面**）。
5. `marker-owner-not-prior-rejected`：`ownerChangeId` 字典序不早于当前 changeId → 拒绝 → 绑定。
6. `marker-owner-malformed-row-rejected`：归属行缺 `ownerChangeId`、或其值不命中 `CHANGE_ID_PREFIX_RE` → 拒绝 → 绑定，且 `probed` 仍为 true（不转 probe-fail）。
7. `marker-owner-read-throw-degrades-to-bind`：注入的读取函数抛错 → 绑定 + advisory，`probed:true`，`reasons` 不含 `device-outcome-probe-fail-closed`（抓手三）。
8. `marker-inherited-not-required-pair`：把用例 1 产出的 markers 喂给**未改动的** `assessDeviceOutcome`，配 `userVisible:false` + ≥12 字 reason → `required=false, ok=true`；同一夹具仅删掉归属行 → BLOCK 且含 `device-outcome-declaration-conflict`。**这一对是本批的判别力锚**：把归属逻辑删掉，反向那半即转红（对齐 `:1337` 那条「手注夹具无判别力属假绿」的既有教训）。

T2a 多 token：

9. `marker-multi-token-all-refs-captured`：`device-outcome: SEI-A1 SEI-A2 SEI-A3 SEI-A4` → 四个 ref 全收。
10. `marker-ref-run-stops-at-non-ref-char`：`device-outcome: K0A-E3（四页循环/四点页点…` → 恰一个 ref `K0A-E3`。
11. `marker-multi-path-single-line-captured`：一行两条 `host-uncompilable-path` → 两条全收。

T2b 反引号：

12. `marker-backtick-quoted-not-honored`：REVISION LOG 形状（marker 字面在反引号内）→ 不产 ref/path，且记一条 advisory。
13. `marker-bare-outside-header-still-binds`：文件中部裸写 marker（不在反引号内）→ 仍绑定（钉死 T2b 不是向松的口子）。

既有红线补夹具（两条判据现无任何专属用例，起草期实跑 grep 确认）：

14. `device-declared-path-not-in-diff-block`：`userVisible:true` + 申报路径已登记但不在 `sourceDiffPaths` → BLOCK 含 `device-outcome-path-not-in-diff`（红线 4 第四条）。
15. `device-round-evidence-binary-mismatch-block`：`deps.verifyBinary` 注入返回 false → BLOCK 含 `binary-mismatch`（红线 5）。

### 4.3 端到端演练与实证（消费 ARQ-261117）

`docs/debt/gov/ARQ-261117-new-gate-dry-run-rehearsal.md` 的 trigger 逐字为「下一个新立闸 / 闸链改动（含 merge-driver、deviceOutcome 校验、pre-merge 闸）的治理批」——本批正是该 trigger，故按其建议①②消费：

**第 1 条 · baseline 已实跑留证**（起草期 2026-11-29，cwd = `C:/AI/KidPal-pod-m2`，只读、未带 `--probe-out`，跑后 `git status --short` 为空）：

```
[pre-merge-escalation-gate] BLOCK (changeId=261124-preset-points-config, kind=devloop):
  - device-outcome-declaration-conflict：launch-card 申报非用户可见，但 acceptance 含 device-outcome/host-uncompilable-path 标记
  - device-round-evidence-missing：合并前必须有 device-round-evidence.md 的结构化真机目击记录
  - parallel-overlap-tier3：并行 Pod 相交有取舍，需 architect 消解评审（pod-coordination.md §10d）——实撞 1 件（delivery/workstreams/INDEX.md）
  - riskTier=critical（supervisor 升级）
  - supervisor verdict=ESCALATE（非 APPROVE）
```

同次实跑还确认：`git diff --name-only main...HEAD` 在 261124 分支上含 93 件，其中 `firmware/main/application.cc`、`firmware/main/display/kidpal_render_node.cc`、`firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc` 三件属已登记 host 不可编路径，且**均来自同分支更早批次**——即 `touched` 非空。故 T1 落地后 261124 的放行路径是「`hasAcceptanceDeclaration=false` → `required=false` → 走 `:513-518` 的 reason 实质审查」，而它的 launch-card reason 是一段实质说明（非 `none`、非占位符、远超 12 字），满足 `:515`。**这一点必须在演练里实测确认，不能只按推理宣称。**

**第 2 条 · 归属表四行的核验实证**（起草期实跑各包 `taskpackage.json` 的 `acceptanceTestsFile[]`）：`four_page_skeleton.acceptance.c` 仅 `261104-k0a-four-page-skeleton` 列它；`reward_goal_config.acceptance.c` 由 `261104-k4-reward-goal-config` 与 `261124-preset-points-config` 同列（owner 取更早者，且 owner 确实列它 → 核验②过）；`session_channel_resident.acceptance.c` 由 `261116-channel-resident-core` 与 `261117-session-end-intent-longretry` 同列（owner 取 261116）；`session_end_intent_longretry.acceptance.c` 仅 `261117-session-end-intent-longretry` 列它。四行的 owner 包目录均在场、`taskpackage.json` 均可解析（核验①过），且四个 owner changeId 均字典序早于任何后续包（核验③过）。

**第 3 条 · 改后端到端演练**（实施期作者自测，落地后 main-thread 复核；两步都必须把原始输出追加进本批记录）：

- 在 gov 树跑 `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check`，要求满足 §3.3 第 9 条与 §4.1 第 4 条。
- 归属表与 `.gitattributes` 属保护面，须先由 main-thread 在 gov 树落、随本批合并进 main，再由 pod-m2 同步 main（闸从被合并分支的树读 `verify-gates.json` 与验收件，git 上下文取进程 cwd）。同步后在 pod-m2 里跑 `node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD`（cwd 必须等于被检树，不带 `--probe-out`，零写入）。验收判据：输出中**不再出现** `device-outcome-declaration-conflict`、`device-round-evidence-missing`、`parallel-overlap-tier3` 三条；剩余 `riskTier=critical` 与 `supervisor verdict=ESCALATE` 两条属 261124 自己的人批通道（`approve-escalated-merge`），不由本批处置、也不应被本批影响。

**第 4 条 · ARQ-261117 建议③与耐久纪律文面不随本批落**：其 `paths` 指向 `gov-change.md` / `dev-loop.md` / `merge-to-main` SKILL，属常设流程义务。把一条常设义务混进闸语义修复，会同时弄脏 diff 审与回滚边界，故建议另起小批；本批只按①②消费这一次。此为 scope 判断，交 reviewer 复核——若 reviewer 判应随批，属可升不可降的加强，我按裁定执行。

### 4.4 文面与配置一致性

- `.claude/agents/acceptance-author.md` 的 marker 段与闸的实际解析行为一致（归属语义、多 ref 写法、反引号引用规则）。改后跑 `node .claude/scripts/route-regression-check.mjs --self-check` 与 `node .claude/scripts/lint-descriptions.mjs` 仍绿（本批不动任何 description，预期无变化，跑一次留证）。
- `.claude/verify-gates.json` 改后仍是合法 JSON；`deviceOutcomeGate` 既有键与 `_doc` 原文一字不改，只**新增** `markerOwnership` 与一句 `_doc` 说明。
- `.gitattributes` 新增两行不与既有任一条目路径相交（实查：`:12` 是 `delivery/workstreams/_archive/2026/kidpal-mvp/progress.md`，与两件新路径不同；git 属性按最长匹配生效，无覆盖关系）。改后 `git check-attr merge -- delivery/workstreams/INDEX.md delivery/workstreams/index.jsonl` 两件均返回 `union`，且既有五件（三条 lane INDEX + 两件 debt INDEX）返回值不变。

## 5. 轻量 scope

预计 scope，非逐字节授权：`main...reviewedCommit` 的实际非证据 diff 必须是下表子集，允许计划内文件最终未改（`.claude/references/dev-loop.md` 即为此类，见 §2.3）。目录条目以 `/` 结尾并按路径段前缀匹配。

```landing-manifest
.claude/scripts/pre-merge-escalation-gate.mjs | architect | protected | T1 归属解析 + T2 解析精度两修 + 导出 acceptanceDeviceMarkers + 新增自检用例；核心落点「前置升级闸」→ landing-verifier 必启
.claude/verify-gates.json | main-thread | protected | deviceOutcomeGate.markerOwnership 四行归属数据 + _doc 一句留根（数据面，非判定逻辑）
.gitattributes | main-thread | protected | delivery/workstreams/INDEX.md 与 index.jsonl 补 merge=union（同型生成件漏配，纯数据面）
.claude/agents/acceptance-author.md | architect | ordinary | marker 书写约定三点：归属语义、多 ref 写法、反引号引用规则
.claude/references/dev-loop.md | architect | ordinary | 设备轮义务节补一句归属语义与归属表指针（可最终未改）
delivery/review/261129-gov-review-device-outcome-marker-scoping/ | architect | ordinary | 本批批记录与演练证据（证据尾）
delivery/intake/INDEX.md | main-thread | ordinary | **非本批作者产出，先于本批滞留在 gov/kidpal**：来自 40e31884（main → gov/kidpal 回同步 merge）在 gov 侧重跑 changes-index.mjs 的生成件漂移，main 上该件已存在、差异属内容漂移而非新建。本批 commit c33864e1 对其**零改动**（git show --name-only 实证）。列出仅为满足 pre-merge-escalation-gate.mjs:198 的子集判定（该件不被 isEvidenceTailPath(本 changeId) 豁免）；按 gov-change.md:27「出 scope 时补理由并由 reviewer 回审」补入，**请 reviewer 明确裁可否定为「非本批 scope 的滞留件」**。
delivery/review/261120-gov-review-verify-gate-integrity-cluster/events.jsonl | main-thread | ordinary | **非本批作者产出，先于本批滞留在 gov/kidpal**：来自 682ea01a（261120 批「合并与发布事件补记」，该批已 landed、其 ff 合 main 与 PR #57 已发生），是**另一个 changeId 的证据尾**，故 isEvidenceTailPath(本 changeId) 不豁免它（判据只认 delivery/review/INDEX.md、.changes-index-state.json 与 delivery/review/<本 changeId>/ 前缀）。改动 = 2 行 append。本批 commit c33864e1 对其**零改动**。列出仅为满足 :198 子集判定；按 gov-change.md:27 补入并交 reviewer 回审。
```

## 6. 验证计划（聚焦命令）

| 命令 | cwd | 可判别预期 |
|---|---|---|
| `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` | gov 树 | `fail:0`，`total ≥ 117 + 新增`，既有用例名一条不减 |
| `node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD` | pod-m2（同步 main 后） | 三条 device/overlap 理由消失；`riskTier` 与 `supervisor verdict` 两条仍在（反向输入：证明本批没有顺手放宽人批通道） |
| `git check-attr merge -- delivery/workstreams/INDEX.md delivery/workstreams/index.jsonl` | 任一树（同步后） | 两件均 `union` |
| `node -e "JSON.parse(require('fs').readFileSync('.claude/verify-gates.json','utf8'))"` | gov 树 | 退出 0（JSON 合法） |
| `node .claude/scripts/route-regression-check.mjs --self-check` | gov 树 | 绿（文面改动未伤路由信号） |
| `node .claude/scripts/planning-index.mjs` | pod-m2（仅在需要归位 union 中间态时） | 重渲染后 `INDEX.md` / `index.jsonl` 无重复行 |

**cwd 一列是硬约束，不是提示**：闸的 git 上下文取自**进程 cwd**（`:767` 的 execFn 不传 `cwd`），`--project-dir` 只决定读哪棵树的配置与制品（`:580` 等）。两者同树是 merge-driver 的调用不变量（`:1424-1429` 传 `--project-dir projectDir` 且 `cwd: wt`，而 `projectDir` 即该 worktree）；**手工跑闸时 cwd 必须等于被检树**，否则会用一棵树的文件配另一棵树的 git 历史（§7 OQ5）。实施期在 `buildCtx` / `execFn`（`:765-767`）补一行同旨不变量注记，文本以本段为单源（零行为改动、在 manifest 既有 scope 内）。

反向判别力锚（必须做，否则新增用例可能是假绿）：把 T1 归属判定临时短路（让所有 marker 一律绑定），`marker-inherited-not-required-pair` 的正向半与 261124 演练必须转红；把 T2b 反引号剥离临时去掉，`marker-backtick-quoted-not-honored` 必须转红。两次短路实验的结果写进批记录后还原。

## 7. 拆批裁定、留根与待裁取舍

**拆批裁定（(i) 与 (ii) 不同批）**：主线程倾向正确——(i) 治「前包 marker 泄漏绑定后包」，(ii) 治「一类真实形态无可诚实申报取值」，是两个缺陷。但只有 (i) 属本批：(i) 是输入层的归属修正，改动 confined 到一个未导出的收集函数，判定层零改动；(ii) 要给 `deviceOutcome` 增加新的可申报形态，必然动判定层、动 launch-card 申报 schema、动 `kidpal-pod-launch-prep` SKILL 与 integrator/planner 文面，并且需要一个 human 取舍（什么证据能替代固件真机轮）。按 `gov-change.md:53`「判定重写等 feature 级改动单独成批」，(ii) 独立起批。T2 两修与 T4 一行属同函数内小 fix 与同型数据漏配，随本批搭车。

**OQ1（reviewer 判，必要时回 human）· 归属载体只用归属表、不用内联 `@changeId`**：代价是将来每出现一次新的跨包继承，都要起一个小治理批加一行数据（保护面、main-thread 落）。我认为这个代价值得——换来的是零作者自供放宽、零固件回填、零 ref 级对账死结（§2.5 候选 1 的三条实证）。但它是流程成本取舍，若 reviewer 判应至少为内联形态预留接口，我按裁定加（预留不等于启用）。

**OQ2（human）· (ii) 是否起批、何时起批**：T1 落地后 261124 可放行，不阻塞。但「用户可见结果来自云端数据、零固件生产面 diff、不产 binary」这一类包，今天只能申报 `userVisible:false` 并在 reason 里说明真义务由 live 证据承载——261124 的 launch-card 正是这么写的（原文已自陈「申报 userVisible:true 会构成虚假申报或强制 BLOCK」），布尔值与事实不符是词汇缺陷。建议起批时把申报轴从「可见/不可见」改成「验证通道 = 固件真机轮 / live 冒烟 / 不适用」并要求对应证据件。请裁优先级；若起批，建议同时把 `kidpal-pod-launch-prep` SKILL 的申报行说明一并改。**〔主线程注记 · human 2026-11-30 裁定 = 「等下次实际撞再起」〕**：本批不做 (ii)，也不现在另起批。理由采 reviewer 意见——T1 落地后 261124 已放行、(ii) 不阻塞任何已知包，且属 feature 级（须先由 human 定「什么证据能替代固件真机轮」），在无频次证据前起批是扩面。将来起批时把申报轴从「可见 / 不可见」布尔值改成「验证通道 = 固件真机轮 / live 冒烟 / 不适用」，并**与 OQ4 合批**（两者都要动 launch-card schema）。

**OQ3（human）· SEI-A2 / SEI-A3 / SEI-A4 从未被真机目击**：这是 T2a 缺陷的实际后果（261117 已合并；其证据件只有 `SEI-A1` 与 `SCR-A8` 有 PASS，另有一条 `NOT_RUN`）。本批把它们照出来，但不处置。请裁：在后续某个真机轮补目击，还是 accept-risk 并在该件 REVISION LOG 注明（改固件件需 dev-loop 或主线程授权载体）。建议由主线程登记 debt 条目（登记权归主线程，architect 不登记）。**〔主线程注记 · human 2026-11-30 裁定 = 「补真机目击」，不采 architect 与 reviewer 建议的 accept-risk〕**：须为 261117 的 `SEI-A2` / `SEI-A3` / `SEI-A4` 补真机目击证据。**执行不属本批 scope**——本批不改 261117 的任何制品、不改任何已合并冻结验收件（§范围行明写）。归主线程在本批之外单独安排：需 human 持板，产出以 append-only 形态补进 `delivery/taskpackages/261117-session-end-intent-longretry/device-round-evidence.md`（其现有 `SEI-A1` 与 `SCR-A8` 的 PASS 记录与那条 `NOT_RUN` 一律零改写）。主线程将与 261124 的 PPC-E7 真机轮合并成一次持板窗口以省人力（两批都要持板），但**证据分别归各自包**、不混记。

**OQ4（human / 主线程登记）· 闸的 diff 基线是分支级而非包级**：`sourceDiffPaths` 取 `git diff --name-only main...<source>`（`:799-800`）。实证见 §4.3 第 1 条：261124 的 `main...HEAD` 含 93 件与三件已登记 host 不可编路径，全部来自同分支更早批次。两个方向都失真——`touched` 过度归属（向严，本批后 261124 仍需在 reason 里解释，无实害）；`coveredDiffPaths`（`:525-526`）可被别的包的改动满足（**向松**：一个真设备轮包能用同分支其它包的 host 改动来「证明」自己申报的路径在 diff 里）。修法需把包级 base ref 机读化（launch-card 现有「本包 base ref」只是散文行），动 launch-card schema + planner/launch-prep 文面 + 闸，属独立批。建议先登记 debt。**〔主线程注记 · human 2026-11-30 裁定 = 「登记 debt、另批修」〕**：不随本批。主线程登记 debt 条目（severity 中 / priority 中 / status deferred），记清「闸的 diff 基线是分支级 `main...source` 而非包级，致 `coveredDiffPaths`（`:525-526`）可被同分支其它包的 host 改动满足 = 向松」与修法方向（launch-card 的包级 base ref 机读化 + schema + 文面 + 闸四处同批）。实证锚：261124 的 `touched` 实测为 3 件（`application.cc` / `boards/waveshare-s3-rlcd-4.2.cc` / `display/kidpal_render_node.cc`）全来自同分支更早批次，而本包自身 `bd6b6f54...HEAD` 的 `touched` = 0。

**OQ5（reviewer 判）· `--project-dir` 与进程 cwd 可能不同树**：`:767` 的 execFn 不传 cwd，故 git 上下文取进程 cwd，而文件读取取 `--project-dir`；两者不同树时会用一棵树的文件配另一棵树的 git 历史。merge-driver 两者同树（`:1424-1429`）故无实害。我倾向本批不动：改 git 上下文归属是独立的语义决定，且 Windows 路径归一化不当会造出假 FATAL 拦合并；本批只在演练命令里规定 cwd 必须等于被检树。是否另起小批交 reviewer / 主线程裁。**〔本条已由 architect-reviewer 设计审「④ OQ1 与 OQ5 裁断」节裁断（非 R1——R1 讲的是 §2.1(e) 两个新字段的落点；原注记误标为 R1，主线程 2026-11-30 订正此交叉引用，裁断内容一字未改），作者接受，不再是开放项〕**：本批**不改代码**（merge-driver 两者同树故无实害；改 git 上下文归属是独立语义决定，Windows 路径归一化不当会造假 FATAL 拦合并）；演练命令的 cwd == 被检树要求见 §4.3 第 3 条与 §6 表后注；实施期在 `buildCtx` / `execFn`（`:765-767`）加一行不变量注记（零风险、在 scope 内，文本以 §6 表后注为单源）。若日后出现真实分叉调用方，另立小批或先登记 debt。

**留根（不属任何 OQ，记录以免遗忘）**：

- 归属表文件级粒度的升级触发 = 一件冻结验收件承载两个不同 owner 的 marker（§3.4）。
- `delivery/milestones/STATUS.md` 同为生成件（`delivery-status.mjs` 从 `milestones.jsonl` 全量再生成）且 `git check-attr merge` 实测 `unspecified`，但无实撞记录、生成器输出不含时间戳（冲突频率显著低于 workstreams INDEX），本批不扩。触发 = 首次实撞。同目录 `milestones.jsonl` 是人维护的状态源、非 append-only 生成件，**不应**配 union（union 会静默保留两侧互相矛盾的状态编辑）。
- **邻域互指（防后续合并 / 去重混淆）· `GOV-261129-frozen-expectations-outside-acceptance-glob`**：全路径 `C:/AI/KidPal-pod-m2/docs/debt/gov/GOV-261129-frozen-expectations-outside-acceptance-glob.md`，由 261124 包的 integrator 于 commit `d2321c61` 登记在 **`dev/pod-m2` 分支**，**随该包合并进 main 后 gov 树方可见**（本批起草与实施期在 gov 树读不到它，故此处写全路径与登记出处，不写相对路径）。两者经实查**不同根**：GOV-261129 治**写者侧**——scope-map 的 per-agent deny 用 `**/acceptance/**` 与 `**/*.acceptance.c` 两个路径 glob 作为「冻结验收」的代理，而承载出厂默认分值等冻结期望的 `server/tests/*_units.py` 落在该代理之外，于是「builder 改不动冻结验收」这条不变量在其上只有 convention、没有机械牙；本批治**读者侧**——共享冻结验收件里的 marker 归属被错绑到引用它的后包。修法面不相交（前者动 scope-map / mutation-check / dev-loop 文面，后者动 pre-merge 闸 / `verify-gates.json` / `.gitattributes`），**无 dedupe 冲突、不得合并为一条**；但同属「机械边界与语义边界失配」族（代理与它要表达的语义不重合），故互指备查，将来任一侧再出同族缺陷时两条一并读。
- ARQ-261117 建议③（时序型判据固定夹具）与其耐久纪律文面（§4.3 第 4 条）。

## 评审与实施记录

（以下由 architect-reviewer 自写设计审；主线程冻结后由 architect 追加实际改动、测试命令与结果；再由 reviewer 自写真实 diff 审并按 `gov-change.md:17` 追加最后 verdict 行与 reviewedCommit / reviewedTree 两行 40 位小写 SHA 钉点。本行以上为 architect 起草面，architect 不改 reviewer 段、不自评、不自签。events.jsonl 由主线程实时追加，architect 不写。）

---

### 设计审 · R1（architect-reviewer 自写，2026-11-29）

verdict: GREEN

判据：所有 file:line、计数、grep 结论均由本审在 gov 树（`C:/AI/KidPal-gov`，分支 `gov/kidpal` @`40e31884`）实读实跑亲核，未采信 PROPOSAL 二手事实。闸文件 blob 实测 `dd79a500`（与 §2.1(g)/§3.1 所载一致）；`--self-check` 实跑 `{"pass":117,"fail":0,"total":117,"ok":true}`（与 §3.1 抓手二一致）。

#### ① 意图保真 —— PASS

human 2026-11-29 裁的两件（闸 deviceOutcome marker 输入层泄漏 + `delivery/workstreams/` 生成件 `merge=union` 漏配）都被恰好覆盖，无夹带无关重构。未做窄：同函数内两处解析精度缺陷（T2a 多 token、T2b 反引号）与同一次 `reconcile()` 的同型 sibling（`index.jsonl`）都按「同函数小 fix / 同型漏配」纳入，判据合 `gov-change.md:53`。未做宽：`userVisible` 第三形态（ii）拆批、分支级 diff（OQ4）留债、`STATUS.md` 不扩——都在 §7 显式留根并有实证理由。根因定位（缺陷在输入层 `acceptanceDeviceMarkers:474-488`，不在判定层）经实读成立：该函数逐行匹配 marker 全文且不分 changeId，是「引用即拥有」误判的唯一来源。

#### ② 纪律合规 —— PASS（附两处非阻塞注记）

- **判定层零改动链条可信（本批最重要的可审事实，已逐环亲核）**：`acceptanceDeviceMarkers:474-488` 只产 `{acceptanceRefs, hostUncompilablePaths}`，在 `:584` 单点被 `collectDeviceOutcome` 调用，结果作 `markers` 喂 `assessDeviceOutcome`（`:592-613`）；`assessDeviceOutcome:490-576` 只读 `markers.acceptanceRefs` / `markers.hostUncompilablePaths`（`:495/500/503`），加 extra 键无害。`advisories` 在 `:492` 初始化、`:569` 返回，但 `evaluate` 的 device 分支（`:691-698`）只消费 `probed`/`reasons`/`required`/`ok`，**不消费 advisories**。`--probe-out` 整体序列化 `deviceOutcome`（`:1495`），而 `merge-driver` 只读该 JSON 的 `.overlap`（`:1435`），**不读 `.deviceOutcome`**——无第二处消费新字段。故在归属层过滤 markers、判定层零 hunk，即得「根本没被碰」的结构性回归保证，抓手一成立。
- **导出面扩大**：grep 实核 `acceptanceDeviceMarkers` 全店仅两处——定义 `:474` 与调用 `:584`，无第二生产消费方，`assessDeviceOutcome`/`deviceOutcome` 亦无旁路消费方（`verifier-evidence-check` / `supervisor-verdict-gate` / `closeout-check` / `devloop-artifact-check` 均未命中）。导出结论成立、无第二调用点。**注记（非阻塞）**：§2.1(g) 称「否则只能靠端到端跑真 git 树才测得到」略 overstated——新增夹具落在同文件 `selfCheck()` 内可直接调非导出函数（现有 self-check 即在同文件直调 `assessDeviceOutcome`）。导出本身无害且与 `assessDeviceOutcome` 的既存导出惯例对称，保留即可，理由措辞可收紧。
- **`verify-gates.json` 新增 `markerOwnership` 数据面（压力测试点）**：把归属放进保护面数据行、判定逻辑留闸内，边界正当。**该数据面本身不是新绕过口**——任何误配都单向劣化为「绑定（向严）」：缺行→绑定；owner 与当前相同→绑定；owner 未列该件→拒绝→绑定；owner 不符 `CHANGE_ID_PREFIX_RE` 或读取异常→拒绝→绑定。唯一能放宽的分支必须同时满足防伪条②（owner 的 `taskpackage.json` 确实列该件）与时序条③（owner 字典序严格早于当前），而伪造它需同时改保护面归属表（main-thread 独占）与伪造一件被旧包列过的验收件（`delivery/taskpackages/**` 受 scope 写保护）——双锁。**残余面（§3.4 未记，建议补一行）**：闸从**被合并分支的树**读 `verify-gates.json`（`:580` `resolve(projectDir,...)`；merge-driver 传 `cwd=wt=projectDir`），故归属的信任锚 = scope 机械牙挡住分支改 `.claude/**`，与既存 `hostUncompilablePaths`（`:595`）同面、非本批新增风险类别。
- **`.gitattributes` 补 `merge=union`（含 `index.jsonl` 同型）**：实查两件 `git check-attr merge` 均 `unspecified`；`planning-index.mjs` 的 `reconcile()`（`:204-205`）一次 `writeFileSync` 同写 `INDEX.md` 与 `index.jsonl`，确为同函数同型 sibling。`merge=union` 对 `.jsonl` **安全**：每行独立 JSON 对象，union 保双侧冲突行后仍为合法 JSONL；唯一消费方 = `planning-sync.mjs`（触发重建）/`planning-index.mjs`（写），全 `.claude` 无严格整读解析方；中间态重复行靠 `node .claude/scripts/planning-index.mjs` 幂等重渲染归位（§2.4/§6 已条款化）。`workstreams/INDEX.md`/`index.jsonl` 不在 `DERIVED_STATE_CARVE_OUT`（该集仅 `delivery/taskpackages/current/{taskpackage,verdict}.json`），故确需 union 而非 carve-out。
- **存量 marker 零回填 / ref 级对账死结**：亲读 `delivery/taskpackages/261117-session-end-intent-longretry/device-round-evidence.md` 确认 PASS 仅含 `SEI-A1`（及 `docs/requirements.md#§2.1`、`S-F1.4`、`SCR-A8`），`docs/requirements.md#S-F1.4-b2b8` 为 `NOT_RUN`，**无 `SEI-A2/A3/A4` PASS**。若把「被继承 ref 须有 owner PASS 目击」设为采信前提，该件归属永远被拒 → 261117 已合并无从补 → 永久死结，排除内联+回填的承重理由成立。
- **T2 两修搭车合 `gov-change.md:53`**：T2a（向严，多 token 全收）/T2b（向松，剥反引号幻影）都住在同一未导出函数 `acceptanceDeviceMarkers`、不触判定层、不新增判定分支，属「同函数内小 fix 随批搭车」，非判定重写。四件真实 marker 亲核：`reward_goal_config.acceptance.c:14-15`（K4G-L1 单 token）、`session_end_intent_longretry.acceptance.c:7-9`（`SEI-A1..A4` 多 token + 两行 `host-uncompilable-path`）、`session_channel_resident.acceptance.c:19-20`（头注裸写）+`:1753-1754`（REVISION LOG 反引号包裹）、`four_page_skeleton.acceptance.c:27`（`K0A-E3（` 恰停于全角括号）。现行 `:481`/`:483` 确只取首个 token / 首条路径，T2a 判别力锚（case 10 `K0A-E3`）凭真实形态成立。T2b 在本仓现有件上是 dup 无害（SCR-A8 已存在），属一般正确性收敛，非纠真错案，可接受。

#### ③ 撞车复核 —— PASS（附一条口径更正 + 一条建议补引）

- **ARQ-261117-new-gate-dry-run-rehearsal**（PROPOSAL §4.3 引的就是这件）：trigger 逐字「下一个新立闸 / 闸链改动（含 merge-driver、deviceOutcome 校验、pre-merge 闸）的治理批」经亲核成立，本批正是该 trigger。建议①②（端到端演练 + 演练记录入落地制品）随批消费、③（时序型判据固定夹具）另起，scope 切分成立——③ 针对 `--source-ref` 归一化 / `sourceCommit` 与 rebase 关系，而这些判据本批一字不动（`assessDeviceOutcome:540-545` 时间判定、`buildCtx` source 归一化均不改），故 ③ 不属本批回归面。**口径更正**：派单文字把该 trigger 归到 `ARQ-261117-frozen-acceptance-satisfiability-discipline`，实为另一件（其 trigger = 「动 acceptance-author 派单模板 / 冻结纪律文面」、建议 1-5 是 satisfiability 自检 / 预判窗 / 度量合理性，**不含** deviceOutcome/闸链），PROPOSAL 正文引的 `new-gate-dry-run-rehearsal` 才是对的。
- **ARQ-261117-frozen-acceptance-satisfiability-discipline**：本批 T3 触 `acceptance-author.md:36`，字面擦过其 trigger（动派单模板/纪律文面），但其建议实体（跨用例自检 / 预判窗实测 / 度量合理性 / 端到端行为断言）本批一未处置；文件触点 ≠ 建议消费，不构成「应随批消费」。无需 dedupe。
- **GOV-261129-frozen-expectations-outside-acceptance-glob**（本日 261124 integrator 于 pod-m2 树登记）：实查两者**不同根**——GOV-261129 是**写者侧**（scope-map glob 代理冻结期望、builder 机械可写 `server/tests/*_units.py`），本批是**读者侧**（共享冻结件 marker 归属绑定后包）；修法面不相交（前者 scope-map/mutation-check/dev-loop 文面，后者 pre-merge 闸/verify-gates/.gitattributes）。无 dedupe 冲突。**但 PROPOSAL 正文实际未引用 GOV-261129**（派单所称「已交叉引用邻域关系」在 PROPOSAL 文本中查无），建议 §3.4/§7 补一句同族邻域互指，防后续合并/去重混淆。
- **261128 W1/W2**（`261128-pfd-cloud-deduct`/`261128-pfd-device-confirm`）：实查两包 `acceptanceTestsFile:[]`、无 `deviceOutcome`、验收尚未撰写。本批闸改动对其 launch/merge 无影响；将来其自写 firmware marker 若无归属行 → 绑定（严格方向），行为不变。PASS。

#### ④ 牵连面完整 —— PASS

- **消费方普查已在本设计审内实跑完成**（满足 `gov-change.md:36` 的完整普查义务，无需另起普查轮）：`acceptanceDeviceMarkers` 单点调用；无第二脚本独立读 marker 或独立算 deviceOutcome（五个疑点脚本全部未命中 grep）；`merge-driver` 只读 `.overlap`。不存在「只改一处致判据双源分叉」。
- **launch-card 申报轴 / SKILL / planner 文面**：T1 只改 marker 归属过滤，不改申报有效取值语义（(i)），故 `kidpal-pod-launch-prep/SKILL.md` 与 `planner.md` 无需随批同步；申报轴重设计属 (ii) 独立批，PROPOSAL 判定正确。`integrator.md:49`/`planner.md` 消费的是「deviceOutcome 触发时」的通用义务，T1 只减少触发面、不改义务文义，无需同批改。
- **landing-manifest 6 行**覆盖全部实际改动面（闸 / verify-gates / .gitattributes / acceptance-author / dev-loop〔可未改〕/ 批记录），无漏项；保护面两行均标 main-thread，合 `gov-change.md:16`。

#### 判档 —— 常规流程 + 条件加强（确认主线程预判，并记录逐项依据）

- **第二独立核验（landing-verifier）必启**：本批改 `.claude/scripts/pre-merge-escalation-gate.mjs` = `gov-change.md:34` 核心落点「前置升级闸」，独立触发，不可省。
- **主线程代落地保护面**：`.claude/verify-gates.json`（归属表）与 `.gitattributes` 不在 architect scope-map allow，合 `gov-change.md:38`，manifest 已标 main-thread。
- **完整普查**：已由本设计审实跑消费方 grep + 归属表逐行核 + 117 基线核完成，不另立。
- **不升项**：新鲜 reviewer 不必要（非作者、无争议）；独立 retro 不必要（events.jsonl 实时流足，无事故）；Track A 不必（方向已由 human 收敛、无根本分叉）。无降项可降（landing-verifier 独立触发且 human 已预判）。
- **三个 verifier 抓手**：① `assessDeviceOutcome` 零 hunk（最深结构锚）② 117 基线 + 用例名单调 ③ 失败方向为绑定且不冒泡 probe-fail-closed——三抓手充分。**附加要求**：landing-verifier 须自己实跑 `--self-check` 与 `node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD`（打真实 CLI 消费层，非只读作者转录），并独立复跑 §6 两次短路实验（短路 T1 → `marker-inherited-not-required-pair` 正向半与 261124 演练必须转红；去掉 T2b 剥反引号 → `marker-backtick-quoted-not-honored` 必须转红）。

#### OQ1 裁断（reviewer 定）：接受「只用归属表、不给内联留接口」，不预留接口

代价（每遇新继承起小批加一行保护面数据）低、收益（零作者自供放宽、零固件回填、零 ref 级死结）高，且防伪条② + 保护面独占结构性挡住自服务。现在「预留内联接口」＝加一个未启用的参数/死路径，违反 prune、且会制造「内联已支持」的错觉。文件级粒度局限（§3.4 触发＝一件承载两 owner marker）应由那次真触碰的批**一并**设计内联 + ref 级对账，不在无实例时前塞。

#### OQ5 裁断（reviewer 定）：本批不改代码修上下文归属；以演练纪律 + 一行不变量注记兜底

`--project-dir`（文件读）与进程 cwd（git 上下文，`:767` execFn 不传 cwd）确可不同树；merge-driver 两者同树（`:1424-1429`）无实害。改 git 上下文归属是独立语义决定、Windows 路径归一化不当会造假 FATAL 拦合并，故本批不动代码。要求：① 演练命令显式规定 cwd 必须等于被检树（§4.3/§6 已写）；② 建议在 `buildCtx`/`execFn`（`:765-767`）处加一行不变量注记「git 上下文取进程 cwd，调用方必须保证 cwd == --project-dir 树」（零风险、在 scope 内）。若日后出现真实分叉调用方，另立小批或先登记 debt。

#### OQ2 / OQ3 / OQ4 意见（供主线程呈 human，reviewer 不裁）

- **OQ2（(ii) 申报轴重设计何时起）**：建议**不现在起、等下一次实际撞再起**。T1 落地后 261124 放行，(ii) 不阻塞；其需 human 取舍（何证据替代固件真机轮）+ 动判定层/schema/SKILL/integrator/planner，属 feature 级，speculative 起批＝在无频次证据前扩面。可与 OQ4 合并评估（二者都涉 launch-card/schema 相邻面），待「云数据驱动可见」类包再次 BLOCK 或出现真实误用时一并起。
- **OQ3（SEI-A2/A3/A4 从未目击）**：建议 **accept-risk + 登记 debt**（建议 TECH 或 gov 域一条，主线程登记权），**不补目击、不盲改已合并冻结件**。理由：261117 已合并、A2/A3/A4 在 T2a 前从未被要求；T2a 后它们只对 261117 自身重评生效（永不复跑），后续包引用该件走继承（不绑定），故无实活强制。REVISION LOG 注明可作附加 honesty，但改固件冻结件需授权载体，成本高于收益——debt 一条写清「T2a 照出的既有缺口 + 决策=补目击或 accept-risk」即够，若将来有包再触 session-end-intent 面，把目击折进该包真机轮。优先级中低。
- **OQ4（分支级 diff，`coveredDiffPaths:525-526` 向松）**：这是**真向松**（真设备轮包可用同分支别的包的 host 改动满足 path-in-diff），但被后续硬要件部分回拦（仍须真 `device-round-evidence.md` + `binaryRef` SHA-256 + sourceCommit 祖先 + 逐 ref PASS），故 severity 中。建议**先登记 debt、priority 中**，暂不随本批（修它需 launch-card 包级 base ref 机读化 + schema + planner/launch-prep 文面 + 闸，feature 级，会弄脏本批紧凑 diff/回滚边界）。可与 OQ2 后续合并批一起做。

#### 跨树派发裁断（reviewer 定）

**不构成纪律问题。** 依据逐条亲核：gov 树 `git status` 净（仅本批未跟踪目录 + codebase-memory 可再生漂移，后者 `merge=ours` 常态）；分支 `gov/kidpal` 非 main；闸文件 blob 实测 `dd79a500`（events seq=4 所报三树同字节可复核，我已验 gov 侧一致）；无并发会话。events.jsonl seq=4 的承重论证成立——261015 D 事故的承重语义是「双会话同树互踩」，本批 gov 树无第二会话，且**实际实施落点仍在 gov worktree**（gov-change.md:16 的字面要求由「architect cwd=gov 树、在 gov/kidpal 提交」满足，非由会话根树位置决定）。**护栏**：① architect 全程须 cwd=gov 树实施、只写 gov 树；② 本批在途期间主线程须确保无任何其它会话触 gov 树；③ 本条评审段的写入（reviewer 从 pod-m2 根树经绝对路径 append 到 gov 树 PROPOSAL）是同形的**批内局部制品追加**（非 canonical、非闸、非 events），授权来自派单且已备回执代落退路——若主线程求严格字面合规，可由 gov-cwd 上下文代落，制品无重做成本。

#### 实施前须满足的非阻塞条款（不升 BLOCK，grip① 为机械兜底）

1. **[R1 正文澄清]** §2.1(e) 的「结果对象新增 `inheritedDeviceMarkers`/`rejectedMarkerAttribution`」须明确**在 `collectDeviceOutcome` 内**由 markers 回带后附加，**不得**写进 `assessDeviceOutcome` 的 return——否则与 §2.1(f)「函数体零改动」矛盾且触发抓手一红。grip① 会在 diff 审兜底，但建议 FROZEN 前把落点写明一句。
2. **[R2 §3.4 补残余]** 记一句：归属信任锚 = scope 机械牙挡分支改 `.claude/**`（与既存 `hostUncompilablePaths` 从分支树读同面）。
3. **[R3 §3.4/§7 补互指]** 补一句与本日同族 `GOV-261129-frozen-expectations-outside-acceptance-glob` 的邻域互指（不同根、无 dedupe）。
4. **[R4 可选]** 在 `buildCtx`/`execFn`（`:765-767`）加 OQ5 不变量注记一行。
5. **[R5 主线程簿记]** ARQ-261117-new-gate-dry-run-rehearsal 记「①② 已由 261129 消费、③ 仍 outstanding」（entry 保持 deferred）。

以上均不影响目标效果与正确性，R1-R5 不构成 BLOCK。**结论：设计可 FROZEN。** 真实实现后由 reviewer 另起实现评审，以 `reviewedCommit`/`reviewedTree` 两行 40 位小写 SHA 钉点（本段为设计审，不出 SHA 钉点）。

### 实施记录 · 步骤 4 受阻（architect 自写，2026-11-30；append-only，未改上方任何段落）

**一句话状态**：`gov-change.md:16` 的步骤 4（作者实施）**未完成**——本批 **零仓库文件改动、零 commit**（gov 树 `.claude/scripts/pre-merge-escalation-gate.mjs` 仍为 blob `dd79a500`，`git status --short .claude/scripts/` 为空，被拦的 Edit 未留任何残字节）。实现代码已按 FROZEN 设计写完，并在**仓外原型**里跑通全部验收判据；证据见下。

**阻塞事实（机械依据，非主观判断）**：对 `C:/AI/KidPal-gov/.claude/scripts/pre-merge-escalation-gate.mjs` 的 Edit 被 `enforce-scope.mjs` 在 PreToolUse 拦下，原文：

```
scope(architect): scripts/hooks 作者实现只允许当前 gov worktree，禁止跨树或不可识别树写入。
```

依据链：`enforce-scope.mjs:301-303` 对 `agentKey === 'architect'` 且 `rel` 命中 `^\.claude\/(?:scripts|hooks)\//` 的写入调用 `architectNonMainViolation(abs, projectDir)`；`:168-172` 要求 `locateGitTree(homeProjectDir).treeRoot` 与 `locateGitTree(absPath).treeRoot` **同一棵树**，否则 fail-closed；`:223` 的 `projectDir = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd()`。本 architect 会话的根树是 `C:/AI/KidPal-pod-m2`（承载被阻塞的 261124 包），目标文件在 `C:/AI/KidPal-gov` → 两树 treeRoot 不同 → 拦。子 agent 会话无法改自己的 project dir，故这是本会话**不可绕过**的硬边界（`.claude/agents/**`、`.claude/references/**` 不受此条约束——`:301` 只管 scripts/hooks——但只落两个文面而闸不动，会造出「文面承诺归属语义、闸仍照旧绑定」的半截不一致状态，故本轮一律不写）。

**与 reviewer 護栏① 的精度差（记录备查，不改上方评审段）**：设计审跨树节要求「architect 全程须 cwd=gov 树实施」。机械层锚的是**会话根树**（`CLAUDE_PROJECT_DIR` / 工具入参 cwd），不是 Bash 工具每条命令的 `cd`；因此「cwd=gov 树」在从 pod-m2 根树派发的子会话里无法满足。这不构成纪律问题（设计审已如此判），只说明護栏措辞与机械锚的口径差，建议日后在治理文面澄清「作者实施须以 gov 树为**会话根**」。

**未尝试绕过（三条，逐条说明为何不走）**：① Bash 重定向写 `.claude/**` = universal.bashDenyWrite 恒拦，且属刻意规避机械边界；② `git -C <gov 树> add/commit` 被 `enforce-scope.mjs:245` 明拦；③ 改写 pod-m2 树的同名文件 = 跨树污染在途 dev 包（261124 仍 `awaiting-human:merge-gate`），且改动会落在错误分支上。

**原型验证证据（read-only，零仓库写入；原型目录 `C:/Users/15802/AppData/Local/Temp/peg-proto-261129/`，可由 landing-verifier 独立复跑）**：原型 = 待落地代码的逐字副本（`newimpl.mjs`）+ 四组跑批（`run.mjs` / `part2.mjs` / `part3.mjs` / `part4.mjs`）；`assessDeviceOutcome` 与 `readGateDeclaration` 均**从 gov 树原文件 import**（即判定层确为零改动的原件），`markerOwnership` 读主线程已落地的 `verify-gates.json`，验收件与 taskpackage 读 pod-m2 真实文件。

1. **§4.2 的 15 条新增用例全绿**（临时目录夹具，纯 fs、不跑 git）：`part1: pass=15 fail=0 total=15`。含判别力锚 `marker-inherited-not-required-pair`：有归属行 → `required=false ok=true reasons=[]`；删归属行 → `required=true ok=false` 且含 `device-outcome-declaration-conflict`。
2. **261124 真案 assessor 级 dry-run（等价于端到端演练的可提前部分）**：`sourceDiffPaths(main...HEAD)=94 件`，`touched=[application.cc, boards/waveshare-s3-rlcd-4.2.cc, display/kidpal_render_node.cc]`（三件均来自同分支更早批次，印证 OQ4）；launch-card `userVisible=false`、reason 长 526 字；无 `device-round-evidence.md`。
   - **AFTER（归属表如主线程所落）**：binding refs=`[]`、paths=`[]`；inherited 1 组 = `reward_goal_config.acceptance.c <- 261104-k4-reward-goal-config refs=["K4G-L1"]`；rejected 0；`required=false ok=true reasons=(none)` → 设备门放行。
   - **BEFORE（反向短路①：归属表失效 = 本批之前的归属行为）**：binding refs=`["K4G-L1"]`、paths=`["…kidpal_render_node.cc"]` → `required=true ok=false`，reasons 恰为 baseline 那两条 `device-outcome-declaration-conflict` + `device-round-evidence-missing`。判别力 = true。
3. **T2a / T2b 在四件真实冻结验收件上的 before/after**（old = blob `dd79a500` `:480-485` 两个正则的逐字复刻）：
   - `session_end_intent_longretry.acceptance.c`：OLD refs=`["SEI-A1"]` → NEW refs=`["SEI-A1","SEI-A2","SEI-A3","SEI-A4"]`（T2a 静默丢弃实证修复）。
   - `session_channel_resident.acceptance.c`：OLD 命中 marker 行 `[19,20,1753,1754]` → NEW 只认 19/20，剥掉 2 处反引号引用并各记一条 `marker-quoted-not-honored` advisory；ref 集不变（`SCR-A8` 在 `:19` 本就是活申报，故该件的 T2b 效果体现为「不再重复认幻影行」而非 ref 集变化——如实记录）。
   - 另两件（`four_page_skeleton` / `reward_goal_config`）零 delta，符合预期（无多 token、无反引号引用）。
   - **反向短路②（T2b 判别力）**：合成一件「marker 只出现在反引号内」的文件 → OLD refs=`["PHANTOM-X1"]`（认幻影）、NEW refs=`[]` + 1 条 advisory → 判别力 = true。
4. **归属表四行的双向核验（真实 taskpackage.json 数据）**：四个 owner 包对「后续包 `261130-probe-pkg`」全部 inherited=1 / bindingRefs=`[]` / rejected=0；对「owner 包自身」全部 binds=true 且 refs 正确（`K0A-E3` / `K4G-L1` / `SCR-A8` / `SEI-A1..A4`）。即红线「真设备轮包仍被要求」在四件真实文件上成立。附带事实：T2a 修好后，261117 若被重评将要求四条 ref 全有 PASS 目击（其证据件只有 `SEI-A1`）——该包已合并、永不重评，但此事实正是 OQ3（human 裁「补真机目击」，执行不属本批）的量化依据。

**剩余工作（一步不缺，等落地通道确定后执行）**：① 闸脚本 6 处改动（新增 `CHANGE_ID_PREFIX_RE` 具名导入 / `defaultLoadOwnerAcceptanceFiles` + `normalizeRepoRelPath` + `markerAttributionHonored` 三个新符号 / `acceptanceDeviceMarkers` 改 `export` 并重写为归属版 / `collectDeviceOutcome:584` 传 ctx / `:613` 后附加两字段与 advisory / `:765` buildCtx 的 R4 不变量注记）；② 15 条自检用例进 `selfCheck()`（插在 `:1421` 之后、`:1423` 作者实现 lane 之前）；③ `.claude/agents/acceptance-author.md:36` marker 段补三点；④ `--self-check` 实跑（预期 `total ≥ 132`、`fail=0`、既有 117 条用例名一条不减）；⑤ 真实 commit 于 `gov/kidpal`。完整代码已随本轮回执交主线程，主线程若走代落地通道即为逐字粘贴件。

**演练处置（§4.3 第 3 条的端到端 CLI 复跑）**：**推迟**，不由本批作者完成。理由 = 该复跑必须在 pod-m2 树内跑（cwd 必须等于被检树，§6 表后注），而 pod-m2 树里的闸脚本与 `verify-gates.json` 在本批合并进 main、再同步到 `dev/pod-m2` 之前都还是旧的；且**不得**为让演练变绿而改 pod-m2 树任何文件（在途 dev 包，跨树污染）。判据已在 §4.3 第 3 条：复跑输出中不再出现 `device-outcome-declaration-conflict`、`device-round-evidence-missing`、`parallel-overlap-tier3` 三条，而 `riskTier=critical` 与 `supervisor verdict=ESCALATE` 两条仍在。接手人 = 主线程，时点 = 本批合并进 main 且 pod-m2 同步 main 之后、261124 重跑合并门之前。assessor 级等价证据已由上方第 2 项提前取得。

**`.claude/references/dev-loop.md` 裁定 = 最终未改**（manifest 允许计划内文件未改）。理由：marker 归属语义的**唯一作者面**是 `acceptance-author.md`（写 marker 的人），撞 BLOCK 时的**唯一读者面**是 probe-out 里的 advisory（已自带件名、owner、被拒原因）与 `verify-gates.json` 的 `_doc`（主线程已落地的那段已完整说明归属表语义与失效方向）；在 `dev-loop.md:156` 再写一遍会把同一语义铺到第三处，属 `repo-structure.md`/`prompt-authoring.md` 都反对的复制型漂移源，且该节讲的是证据要件（本批未变）。

**改名指针**：邻域条目 `GOV-261129-frozen-expectations-outside-acceptance-glob` 已于 2026-11-30 由主线程改名为 **`ARQ-261129-frozen-expectations-outside-acceptance-glob`**（`debt-ledger-shared.mjs:36` 的 `ID_RE` 值域不含 `GOV` 前缀，gov 域前缀为 `ARQ`；`debt-doctor` 两条 RED 已清，pod-m2 commit `db37d483`）。本文 §7 留根那条与 reviewer 评审段内的旧名**一律按新名读**，详见本批 `events.jsonl` seq=19；两处旧名均不回改（PROPOSAL 已 FROZEN，且 reviewer 段作者≠审者不得互改）。

### 实施记录 · 主线程代落地（gov-change.md:38「主线程代落地：写权不足」；2026-11-30）

**为何是主线程落地而非作者落地**：上一节 architect 申报的受阻成立且经主线程复核——`.claude/hooks/enforce-scope.mjs:301-303` 对 agentKey 为 architect 且目标命中 `^\.claude\/(?:scripts|hooks)\/` 的写入调 `architectNonMainViolation`，其 `:168-172` 要求 `locateGitTree(homeProjectDir).treeRoot` 与 `locateGitTree(abs).treeRoot` 同树，而 `:223` 的 `projectDir = process.env.CLAUDE_PROJECT_DIR || input.cwd || process.cwd()` = **会话根树** `C:/AI/KidPal-pod-m2`，目标在 `C:/AI/KidPal-gov` → 两树不同 → fail-closed。**机械层锚的是会话根树，不是 bash 每条命令的 `cd`**，故 reviewer 護栏①「architect 全程 cwd=gov 树」的措辞对 scripts/hooks 不成立（对 `.claude/agents/**` 与 `.claude/references/**` 成立，因 `:301` 只管 scripts/hooks）——该精度差已由 architect 记入上一节，建议日后把護栏措辞改为「须以 gov 树为**会话根**」。处置取 `gov-change.md:38` 明列的条件加强项「主线程代落地：保护面、**写权不足**或 human 明确选择」，作者身份仍是 architect（设计与代码皆其产出、且已在仓外原型验证），主线程只做手；reviewer 照常审真实 diff、landing-verifier 照常独立核验，作者≠最终审者不破。

**落地方式（防转录失真）**：architect 的七个逐字粘贴件先各自写成仓外独立文件（`c:/tmp/peg-block{A..G}.txt`，规避 shell 与 JS 模板字符串对反引号与 `${}` 的转义破坏），再由一个 fail-loud 补丁脚本按**十处精确行锚**自下而上 splice（F@1421 → E@765 → D@613 → C@584 → B@474-488 → A@41），任一锚不符即抛错零写入。换行形态按目标文件探测后重新 join，两件均保持 CRLF（`git ls-files --eol` = `i/lf w/crlf`）。

**实际改动（4 件，均在 landing-manifest 内）**：

| 文件 | 改动 | 归属 |
|---|---|---|
| `.claude/scripts/pre-merge-escalation-gate.mjs` | 1519 → 1676 行（108040 → 126118 bytes）：A 具名导入 `CHANGE_ID_PREFIX_RE`（单源 `lib/changeid-shared.mjs`，不在闸内另造正则）；B 整块替换 `acceptanceDeviceMarkers`（:474-488 → 100 行，T1 归属解析 + T2a 多 token 连跑与同行多路径 + T2b 剥反引号 + 导出）；C 调用点传 `ctx`（changeId + 本树 markerOwnership）；D 在 `collectDeviceOutcome` 内附加两个新字段与 advisory；E `buildCtx` 不变量注记（R4）；F 新增 15 条自检用例 | architect 设计+代码 / 主线程代落 |
| `.claude/agents/acceptance-author.md` | `:36` 行末追加归属语义三点（+333 字，1 insertion / 1 deletion = 单行改写）；frontmatter description 与既有义务零改动 | architect |
| `.claude/verify-gates.json` | `deviceOutcomeGate.markerOwnership` 四行 + `_doc` 句末追加归属表说明；7296 → 9748 bytes，CRLF 保持，既有键序与内容零改动 | main-thread（保护面） |
| `.gitattributes` | `delivery/workstreams/INDEX.md` 与 `index.jsonl` 两行 `merge=union` + 六行理由注记；4076 → 4822 bytes，+8/-0 纯追加 | main-thread（保护面） |

**`.claude/references/dev-loop.md` 最终未改**（manifest 允许「计划内文件最终未改」）。architect 的裁定理由（主线程采纳）：归属语义的唯一作者面是 `acceptance-author.md`（写 marker 的人）、撞 BLOCK 时的唯一读者面是 probe-out 的 advisory（自带件名/owner/被拒原因）与 `verify-gates.json._doc`；在 `dev-loop.md:156` 再写一遍等于把同一语义铺到第三处、属复制型漂移源，且该节讲的是证据要件（本批未变）。

**测试证据（全部实跑，非转录）**：

1. `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` → `{"selfCheck":"pre-merge-escalation-gate","pass":132,"fail":0,"total":132,"ok":true}`。= 基线 117 + 新增 15，**既有用例名一条不减**（新增全部走 `cases.push`，未触任何既有 case）。另 `changeid-prefix` 自检 `{pass:4,fail:0}`。
2. **抓手一机械证明（最强，结构性）**：`assessDeviceOutcome` 落地后位于 `:576-662`（被上方插入推移），行数仍 **87**，与 `git show HEAD:` 版**逐字节相同**；`git diff -U0` 的 9 个 hunk 新区间 = `[[42,42],[475,525],[528,530],[534,564],[567,573],[670,676],[706,717],[869,876],[1533,1578]]`，与该函数区间**零相交**。即 §3.3 的回归红线不是「测过没坏」而是「根本没被碰」。
3. **转录保真度机械证明**：把 architect 保留的仓外原型套件（`peg-proto-261129/`）四件的 `acceptanceDeviceMarkers` import 由 `./newimpl.mjs` 改指**落地后的真闸文件**，四件全部重跑通过 —— part1 夹具 15 条 `pass=15 fail=0`；part2 真案与反向短路① `discriminating=true`；part3 真实文件 T2a/T2b 与合成孪生 `discriminating=true`；part4 归属表四行双向核验全 `OK=true`。故主线程的转录与 architect 验证过的原型功能等价。
4. **反向短路①（归属表失效）用 261124 真实制品跑**：归属表如主线程所落时 `binding refs=[] / inherited 1 组（reward_goal_config.acceptance.c ← 261104-k4-reward-goal-config，refs=["K4G-L1"]）/ rejected=0`，`assessDeviceOutcome` 得 `required=false ok=true reasons=(none)`；把 `markerOwnership` 短路成空数组后 `binding refs=["K4G-L1"]`、`required=true ok=false`，并**逐字复现**基线那两条 BLOCK（`device-outcome-declaration-conflict` 与 `device-round-evidence-missing`）。`discriminating = true`。
5. **T2a 真实文件实证**：`session_end_intent_longretry.acceptance.c` 的 refs 由 OLD `["SEI-A1"]` → NEW `["SEI-A1","SEI-A2","SEI-A3","SEI-A4"]`（旧正则只取首 token、三个真机条目曾被静默丢弃的向松缺陷已闭合）。另两件 `four_page_skeleton` 与 `reward_goal_config` 零 delta（符合预期，各只有一个 ref）。
6. **T2b 真实文件实证（如实记，不夸大）**：`session_channel_resident.acceptance.c` 的 marker 命中行由 OLD `[19,20,1753,1754]` → NEW 只认 `19/20`，`:1753-1754` 两处反引号引用被剥掉并各记一条 `marker-quoted-not-honored` advisory；**ref 集不变**（`SCR-A8` 在 `:19` 本就是活申报）。合成孪生件（marker 只出现在反引号内）证明判别力：OLD 认幻影 `["PHANTOM-X1"]`、NEW `refs=[]` + 1 条 advisory → `discriminating=true`。
7. **红线「真设备轮包仍被要求」在四件真实文件上成立**：四个 owner 包对自身件全部 `binds=true` 且 refs 正确（`K0A-E3` / `K4G-L1` / `SCR-A8` / `SEI-A1..A4`），对后续包（探针 `261130-probe-pkg`）全部 `inherited=true / bindingRefs=[] / rejected=0`。附带量化了 OQ3：T2a 修好后 261117 若被重评将要求四条 ref 全有 PASS，而其证据件只有 `SEI-A1`（该包已合并永不重评）。
8. **中间态安全性**：保护面先落、脚本后改的中间态下 `--self-check` 仍 `{pass:117,fail:0,total:117}`，证明 `markerOwnership` 对未改的旧闸是无害未知键（落地顺序无窗口风险）。

**端到端演练：推迟，接手人 = 主线程**。必须在 `C:/AI/KidPal-pod-m2` 内跑（cwd 硬约束，见 §6 表后注），而 pod-m2 树的闸脚本与 `verify-gates.json` 在本批进 main 并同步到 `dev/pod-m2` 之前都是旧的；architect 与主线程均**未**为让演练变绿去改 pod-m2 任何文件（那是另一棵树的在途 dev 包，改它等于跨树污染）。时点 = 本批合并进 main + pod-m2 同步后、261124 重跑合并门前。命令与判据照 §4.3 第 3 条：`cd C:/AI/KidPal-pod-m2 && node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD`（不带 `--probe-out`，零写入）→ 判据 = `device-outcome-declaration-conflict`、`device-round-evidence-missing`、`parallel-overlap-tier3` 三条**消失**，`riskTier=critical` 与 `supervisor verdict=ESCALATE` 两条**仍在**（反向输入，证明本批没顺手放宽人批通道）。assessor 级等价证据已由上述第 4 项提前取得。

**scope 核**：实际非证据 diff = 上表 4 件，全部 ⊆ landing-manifest 6 行（`delivery/review/261129-…/` 为证据尾；`.claude/references/dev-loop.md` 计划内未改）。**零 `firmware/**`、零 `server/**`、零 `docs/**`、零 `delivery/taskpackages/**`、零 `merge-driver.mjs`**——存量 marker 零回填的设计结论被遵守。

---

### 真实 diff 审 · R2（architect-reviewer 自写，2026-12-01）

审对象：`main...reviewedCommit`，reviewedCommit 候选 = `4ada910b`（实施 `c33864e1` + manifest 补行 `4ada910b`）。**钉点 SHA 由本审用 git 自行复核后再钉，未照抄派单**；并已发现派单给的 reviewedTree 候选 `f811212e…` 有误（见末节钉点说明，实际取 `f8111212…`）。所有 hunk 区间、计数、字节对账均本审实跑亲核，主线程与 architect 的结论一律作待验断言。

#### ① 意图保真 —— PASS

落地代码逐件对 FROZEN 设计的 T1/T2a/T2b/T4/T3/R4 亲核，均实现：
- **T1 归属（`:520-574` + 三条核验 `:503-518`）**：`acceptanceDeviceMarkers` 改为 `export`，按 `markerOwnership` 查件定 owner；`binds = owner===null || owner===changeId || !markerAttributionHonored(...)`（`:558-559`）——缺行/同包/核验不过全部绑定（向严），只「owner 确列该件 + 字典序更早 + 命中 `CHANGE_ID_PREFIX_RE`」三全过才继承。ⓑ 是决定性防伪条（`:511-513`）。✅
- **T2a 多 token + 同行多路径（`:552-555`）**：`device-outcome` 正则改「空白分隔 ref 连跑」再 split；`host-uncompilable-path` 改 `matchAll` 全局扫。「`K0A-E3（…`」因续 token 需 `[ \t]+`、全角括号不满足而恰停于 `K0A-E3`。✅
- **T2b 剥反引号（`:544-549`）**：先对行内 `` `…` `` 片段记 `marker-quoted-not-honored` advisory，再 `replace(/`[^`]*`/g,'')` 后匹配；裸写仍当活申报（向严）。✅
- **T4 union（.gitattributes）**：`delivery/workstreams/INDEX.md` 与 `index.jsonl` 两行 `merge=union` + 六行理由注记，纯数据面。✅
- **T3 文面（acceptance-author.md:36）**：单行末追加归属语义 / 多 ref 写法 / 反引号引用三点，既有义务零改。✅
- **R4 注记（buildCtx `:869-876`）**：「git 上下文取进程 cwd、手工跑闸 cwd 必须等于被检树、OQ5 已裁」成文。✅

#### ② 纪律合规 + 三抓手独立复算 —— PASS

- **🔴 抓手一（独立复算）**：从 `40e31884` 与 `4ada910b` 各提取 `assessDeviceOutcome`，均为 **87 行**、body **5868 字节逐字节相同**（`BYTE-IDENTICAL: true`）；落地后位于 `:576-662`。`git diff -U0` 实测 9 hunk 新区间 `[42],[475-525],[528-530],[534-564],[567-573],[670-676],[706-717],[869-876],[1533-1578]`，与 `[576,662]` **零相交**。函数体内 `const advisories = [];` 仍在、`inheritedDeviceMarkers`/`rejectedMarkerAttribution` **不出现**于其 body——**R1 落点约束被遵守**：两个新字段与 advisory 只在 `collectDeviceOutcome:709-711` 附加到 result、push 进 result.advisories，判定层零碰。`parallelOverlapProbe`（~:375-457）与 `evaluate`（~:736-868）均无 hunk（对照上述 9 区间）。
- **抓手二（独立实跑）**：`node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` → `{pass:132, fail:0, total:132}`（+ `changeid-prefix` 4/4）。用例名单调性：本审自建提取器比对 `40e31884` vs `4ada910b` 的 `expect('…')` 与 `cases.push({name:'…'})` 字面名，**MISSING=0**（既有用例名一条不减）；15 条新增用例经 `add(name,…)` 变量名写入（`:1533-1578`），逐条对得上 FROZEN §4.2 的 1-15，含判别力锚 `marker-inherited-not-required-pair`（正半 required=false ok=true、负半 BLOCK 含 declaration-conflict）与 3 异常降级用例 `marker-owner-read-throw-degrades-to-bind`。
- **抓手三（独立核）**：`markerAttributionHonored:503-518` 全逻辑包在 try/catch，catch 走 `reject(...降级为绑定)`；三条 reject 分支——① `ownerChangeId` 不命中 `CHANGE_ID_PREFIX_RE`（`:506`）② owner 未严格早于当前（`:508`）③ owner 包不在场/不可解析（`:510`）或未列该件（`:511-513`）。**异常不冒泡**：owner 读取/JSON 解析异常就地 catch→reject→返回 false→`binds=true`，绝不进入 `collectDeviceOutcome` 的 fail-closed catch（`:724-726` 保持原样，只兜 config/taskPackage/readGateDeclaration 级错误）。自检 case 7 用「注入 loader 抛错 / 畸形 JSON 包 / owner 目录不存在」三形态实证：全部 `acceptanceRefs=LEG-A1`（绑定）且各自 reject 原因含 `fixture boom`/`归属核验异常`/`不在场或不可解析`，无一冒泡为 `device-outcome-probe-fail-closed`。✅
- **§3.3 十条 must-stay-green**：`--self-check` 132 全绿 + 既有名 MISSING=0 ⇒ 全部既有红线用例（`device-human-approval-does-not-waive` `:1365`、`device-acceptance-marker-overrides-false-declaration`（现 `:1418` 区，function-level 直接喂 markers、不经归属层，故 T1 不影响）、`device-required-missing-evidence-block`、`:521-526` 四条、`:546` binaryRef+SHA-256、`:540-545` 祖先判定、`collectDeviceOutcome` fail-closed catch、并行相交分级与 `union-safe`）逐条仍绿；`parallelOverlapProbe`/`DERIVED_STATE_CARVE_OUT`/`VERSIONED_ARTIFACT_RE_LOCAL` 零 hunk。

#### scope 核 —— PASS（含第 7 条两行补行的裁断）

`git diff --name-only main...4ada910b` = 8 件：`gate.mjs` / `verify-gates.json` / `.gitattributes` / `acceptance-author.md` / 本批 `PROPOSAL.md` + `events.jsonl`（证据尾）/ `delivery/intake/INDEX.md` / `delivery/review/261120-…/events.jsonl`。剔除证据尾（本 changeId 的 `delivery/review/261129-…/`）后非证据 diff = 6 件，全部 ⊆ manifest 8 行。`git show --name-only c33864e1` 与 `4ada910b` 均证实本批两 commit **零改动**两件滞留件；两件均已存在于 `main...40e31884`（本批 commit 之前）。

**第 7 条裁断 = (a) 接受为「非本批 scope 的滞留件」并放行**，依据（本审亲核）：
- `delivery/intake/INDEX.md`：来自 `40e31884`（main→gov 回同步 merge 在 gov 侧重跑 changes-index 的生成件漂移），与 main 差异仅 `261014…` 行「滞留 36d→37d」一个派生日计数——纯可再生投影，重跑 `changes-index.mjs` 即自愈。
- `delivery/review/261120-…/events.jsonl`：来自 `682ea01a`（261120 批自身 landed 证据的 2 行 append），是**另一 changeId 的证据尾**，`isEvidenceTailPath(本 changeId)` 不豁免，属 append-only 无害证据。
- 两件均先于本批滞留、本批零触碰、内容均可再生/append-only 无害；manifest 补行 + 本审回审即 `gov-change.md:27`「出 scope 补理由交 reviewer 回审、作者不得自扩自过」的正确形态（主线程补行、未自判通过）。判 (b) 会为两件无害滞留制造额外 cherry-pick/分支操作、收益不抵风险，故不取。**注**：本批合 main 会一并带入这两件（intake 日计数由重渲染自愈、261120 证据为迟到但正确的 append）——可接受。

#### 转录保真度独立复核 —— PASS（新风险面，已独立复跑）

主线程代落地 = 手抄代码进核心合并闸，转录失真为本批新增风险面。本审**未采信**主线程结论，独立执行两层核验：
1. **结构层**：抓手一已证 `assessDeviceOutcome` 与基线逐字节相同；新增块逐一对照 FROZEN 设计亲读（上文 ①）。若转录失真，下列功能层必出偏差。
2. **功能层**：独立实跑 `C:/tmp/peg-verify/` 四件变体——它们 `import { acceptanceDeviceMarkers, assessDeviceOutcome } from 'file:///C:/AI/KidPal-gov/.claude/scripts/pre-merge-escalation-gate.mjs'`（**指向落地真闸**，已本审亲核 import 行）：`run.mjs` part1 `pass=15 fail=0`；`part2.mjs` 261124 真案 `AFTER blocked=false / BEFORE blocked=true（conflict 复现）discriminating=true`；`part3.mjs` 真实件 T2a `NEW refs=[SEI-A1..A4]`、T2b 合成孪生 `discriminating=true`；`part4.mjs` 归属表四行双向 `OK=true`（含 owner 自身 binds SEI-A1..A4）。**落地代码与 architect 验证过的原型功能等价，转录保真成立。**

#### 第 8、9 条裁断

- **第 8 条（dev-loop.md 最终未改）= 接受**。manifest 第 5 行已标「可最终未改」；归属语义唯一作者面 = `acceptance-author.md`（写 marker 的人）、唯一读者面 = probe-out advisory + `verify-gates.json._doc`；第三处复制属 `prompt-authoring.md`/`repo-structure.md` 反对的漂移源，且该节讲证据要件（本批未变）。符合「允许计划内文件最终未改」。
- **第 9 条（端到端 CLI 演练推迟）= 接受，但列为**合 main 后的**硬验收义务**，非可省。理由成立：该 CLI 复跑须在 `C:/AI/KidPal-pod-m2` 内跑（cwd 硬约束），而 pod-m2 的闸与 verify-gates 在本批进 main 并同步前皆为旧，且不得为让演练变绿改 pod-m2（跨树污染）。assessor 级等价证据已由 `part2.mjs` 用 261124 真实制品取得（两条 BLOCK 逐字复现→归属生效后消失，discriminating=true），功能上已证；CLI 层额外经 buildCtx + parallelOverlapProbe，后者受 T4 union 影响的验证只能待合 main + rebase 后。**义务**：主线程在 261124 重跑合并门之前，于 pod-m2 跑 `node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD`，判据 = 三条（`device-outcome-declaration-conflict`/`device-round-evidence-missing`/`parallel-overlap-tier3`）消失、`riskTier=critical` 与 `supervisor verdict=ESCALATE` **仍在**（反向输入）。此义务不属本 diff 审的绿条件（代码正确性与它无关），但属本批「目标效果」的终验，须在 retro/INDEX 留证。

#### 第 10 条 —— 给 landing-verifier 的抓手清单（含追加项）

主线程代落地是新事实，故在原三抓手外**必须追加转录保真核验项**。landing-verifier 清单：
1. 独立复算 `assessDeviceOutcome` 与 `40e31884` 版 **87 行 / 5868 字节逐字节相同**、9 hunk 与 `:576-662` 零相交（结构锚）。
2. 独立实跑 `--self-check` 得 `pass=132/fail=0/total=132`，自行提取既有用例名集合并证 MISSING=0。
3. 独立核 `markerAttributionHonored` 三条 reject + try/catch 降级为绑定、不冒泡 `:724`。
4. **【追加】独立复跑 architect 原型套件或自建等价夹具对落地文件**，证转录保真（本审已跑 `run/part2/part3/part4` 全绿，verifier 可复跑或另建）。
5. **【追加】独立实跑第 9 条的 261124 CLI 演练**（合 main + pod-m2 同步后），不得只读转录。
6. 独立复跑 §6 两次反向短路（短路 T1 → `marker-inherited-not-required-pair` 正半与演练转红；去 T2b 剥反引号 → `marker-backtick-quoted-not-honored` 转红）。

#### 非阻塞注记（不影响 GREEN，供后续小修/留痕）

- **N1（_doc 留根）**：FROZEN §2.1(a) 曾要求把「文件级粒度」留根写进 `verify-gates.json._doc`；落地 `_doc` 补了归属语义但未显式写「一件承载两 owner 时本表表达不了」的留根句。该留根现存于代码注记 `gate.mjs:535` 与 PROPOSAL §3.4（两处），实质未丢；建议后续顺手把该句补进 `_doc`，无需回改本批。
- **N2（護栏①措辞精度）**：本审设计审護栏①「architect 全程 cwd=gov 树实施」对 `.claude/{scripts,hooks}/**` **不成立**——`enforce-scope.mjs:301-303` 锚的是**会话根树**（`CLAUDE_PROJECT_DIR`/工具 cwd），非 bash 每条 `cd`；from pod-m2 根树派发的子会话对 scripts/hooks 机械不可写。正确措辞 =「作者实施 `.claude/{scripts,hooks}/**` 须以 gov 树为**会话根**」；`.claude/agents/**`/`.claude/references/**` 因 `:301` 只管 scripts/hooks，cd 到 gov 即可。architect 未绕过、主线程取 `gov-change.md:38` 代落地，作者≠审者不破，处置正确；建议日后治理文面澄清此措辞（小事，另起或顺手）。
- **N3（reviewedTree 候选更正）**：派单给的 `reviewedTree` 候选 `f811212e…` 与实际不符；`git cat-file -p 4ada910b` 的 tree 行 = `f8111212e1827d3af039f731fd9d6258ff95b7a9`。下方钉点取实测值。

#### ③ 撞车复核（实现面）

设计审已办撞车面复审，实现未引入新撞车：无新增文件、无新增生产 consumer（`acceptanceDeviceMarkers` 导出后仍仅闸内 `:670` 单点 + 自检调用）、零契约面触碰、零 `firmware/**`/`server/**`/`delivery/taskpackages/**`/`merge-driver.mjs` 改动（`git show --name-only` 实证）。`GOV-261129` 邻域互指与 ARQ 消费维持设计审结论（同族不同根、无 dedupe）。

#### 判档复核

设计审「常规 + 条件加强」维持：landing-verifier 必启（本批改前置升级闸核心落点）。现发生「主线程代落地（写权不足）」这一新事实，使 landing-verifier 的**转录保真核验**上升为必核项（第 10 条追加项 4），且第 9 条 261124 CLI 演练须在合 main + pod-m2 同步后由主线程完成并留证。作者≠最终审者、契约/权限边界、机械合并检查均未削弱。

#### 结论

实现忠实落地 FROZEN 设计；三抓手独立复核全绿（grip① `assessDeviceOutcome` 87 行逐字节相同、9 hunk 零相交；grip② self-check 132 全绿、既有名 MISSING=0、15 新例对齐 §4.2；grip③ 三异常降级为绑定不冒泡）；转录保真独立复跑四件变体全绿；scope 6 件非证据 ⊆ manifest 8 行（两件滞留件按第 7 条 (a) 接受）；§3.3 十条红线逐条仍绿；R1 落点约束（两新字段与 advisory 只在 `collectDeviceOutcome:709-711` 附加、判定层零碰）被遵守。N1-N3 为非阻塞注记。**GREEN，设计意图达成。**

（本段为最终实现评审；钉点如下，任何后续实现变化使本钉点失效，后出者胜。）

verdict: GREEN
reviewedCommit: 4ada910b2cbf0cd67cc4d1cd4d1114a0d35e2c4b
reviewedTree: f8111212e1827d3af039f731fd9d6258ff95b7a9
