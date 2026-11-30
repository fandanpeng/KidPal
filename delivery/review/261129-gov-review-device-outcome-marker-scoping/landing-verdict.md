verdict: PASS

# Landing 第二独立核验 · 261129-gov-review-device-outcome-marker-scoping

核验者：landing-verifier（条件加强第二独立核验；依据 `gov-change.md:34` 核心落点「前置升级闸」，本批改的正是 `.claude/scripts/pre-merge-escalation-gate.mjs`）。
核验对象：gov 树 `C:/AI/KidPal-gov`，分支 `gov/kidpal`；`reviewedCommit = 4ada910b`、`reviewedTree = f8111212`。
本核验未采信主线程与 architect-reviewer 的任何结论，全部 file:line、Git 事实、计数与测试输出均由本核验亲跑亲算。主线程与 reviewer 给出的具体数字若与本核验不一致，以本核验实跑为准并已注明分歧（见第 8 节）。

## 独立失败判据（先写，再验）

本批若无下列任一情形即判 PASS：① `assessDeviceOutcome` 函数体在真实 diff 中出现任何 hunk（即判定层被碰）；② `--self-check` 既有用例名有减、断言被松、计数不符；③ 归属核验的任一失败形态冒泡为 `device-outcome-probe-fail-closed` 或方向向松（真设备轮包可逃真机证据）；④ 落地代码与 architect 验证过的仓外原型存在逻辑差异（转录失真）；⑤ 实际非证据 diff 出 manifest；⑥ 保护面（verify-gates.json / .gitattributes / 指令根 agent 定义）被越界或既有内容被改。
本核验结论：①②③（机制失败形态维度）④⑤⑥ 全部不成立；仅第③项存在一条**设计已显式披露并 defer 的文件级粒度残余**（非隐藏缺陷、非转录失真），详见第 5 节。

## 1. Git 事实（亲核）

- `4ada910b^{tree} = f8111212e1827d3af039f731fd9d6258ff95b7a9`，逐字等于 `reviewedTree`。
- `4ada910b` 是 HEAD（`81892ad4`）的祖先；`4ada910b..HEAD` 只含 `delivery/review/261129-…/PROPOSAL.md` 一件证据尾，无实现尾改。
- `main...4ada910b` 共 8 件：闸 / `verify-gates.json` / `.gitattributes` / `acceptance-author.md` / 本批 `PROPOSAL.md` + `events.jsonl`（证据尾）/ `delivery/intake/INDEX.md` / `delivery/review/261120-…/events.jsonl`。
- 工作树闸文件 `git hash-object` 与 `4ada910b` blob 逐字节相同（`CLEAN-MATCH`）；`git status` 仅 `.codebase-memory/*` 两件可再生漂移（`merge=ours` 常态），被验实现无未提交改动。Git 未降级（`gitDegraded=false`）。
- 前包版本基线：`40e31884` = `c33864e1^`，其闸 blob = `dd79a500`，与 main 侧同 blob。

## 2. 六个抓手（逐个本核验实跑结果）

**抓手一 · `assessDeviceOutcome` 零改动（结构锚）**：从 `40e31884` 与 `4ada910b` 各自抽取该函数（花括号配对提取），CRLF 归一到 LF 后 **87 行、6482 字节、`sha256` 前缀 525113bdd66283e6 两侧相同，BYTE-IDENTICAL: true**；落地后位于 `:576-662`（`export function assessDeviceOutcome` 起、`collectDeviceOutcome` @:664 前止）。`git diff -U0 main...4ada910b` 的 9 个 hunk 新侧区间 = `[42],[475-525],[528-530],[534-564],[567-573],[670-676],[706-717],[869-876],[1533-1578]`，与 `[576,662]` **零相交**（最近两 hunk 分别止于 573、起于 670）。
  - **分歧（次要，不影响结论）**：主线程与 reviewer 称 body「5868 字节」；本核验以同一提取法测得 **6482 字节**。差异属提取口径（是否含函数签名行）不同，非事实错误；load-bearing 的「87 行 + 逐字节相同」两方一致。

**抓手二 · `--self-check` + 用例名单调**：实跑 `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` → `{"pass":132,"fail":0,"total":132,"ok":true}` 且 `changeid-prefix {pass:4,fail:0}`。本核验**自建提取器**（扫描 `expect("…")` / `add("…")` / `push("…")` / `name:"…"`）比对 `main` 版 vs `4ada910b` 版用例名字面：old 137 / new 152，**MISSING=0，ADDED=15**，15 条新增逐条等于 FROZEN §4.2 的 1–15（含判别力锚 `marker-inherited-not-required-pair` 与两条红线补夹具 `device-declared-path-not-in-diff-block` / `device-round-evidence-binary-mismatch-block`）。计数基线 117→132（+15）与 MISSING=0 双证。

**抓手三 · 归属失败方向 + 不冒泡**：读 `markerAttributionHonored:503-518`，全逻辑包在 try/catch，`reject()` push 后返回 false；三条 reject 分支：ownerChangeId 不命中 `CHANGE_ID_PREFIX_RE`（`:506`）、owner 未严格早于当前（`:508`）、owner 包不在场/不可解析/未列该件（`:510-513`）；catch（`:515-517`）就地降级。本核验**自建三形态夹具**直调落地 `acceptanceDeviceMarkers`，并喂真 `assessDeviceOutcome`（正确 `declaration.deviceOutcome` 形状）：
  - form1 注入 loader 抛错 → `threw=none bound=true rejected=1 probeFail=false conflict=true`；
  - form2 owner 包目录不存在 → 同上（reject 原因「不在场或不可解析」）；
  - form3 owner `taskpackage.json` 畸形 JSON → 同上（reject 原因「归属核验异常，降级为绑定：Expected property name…」）；
  - 反向正例（owner 确实列该件）→ `inherited=true required=false noConflict=true`。
  三形态均**不冒泡** into `device-outcome-probe-fail-closed`（该字符串唯一来源是 `collectDeviceOutcome` 的 catch `:724-726`，owner 读取异常在归属层已捕获，永不到达）；失败方向一律「绑定」（向严）。抓手三 PASS。

**抓手四（追加）· 转录保真度独立复核**：先亲核 `C:/tmp/peg-verify/` 四件的 import 行确为 `file:///C:/AI/KidPal-gov/.claude/scripts/pre-merge-escalation-gate.mjs`（`assessDeviceOutcome` / `acceptanceDeviceMarkers` 均指落地真闸），再实跑：
  - `run.mjs` part1 夹具 **15/15 PASS**；
  - `part2.mjs` 261124 真案：AFTER `required=false ok=true reasons=(none)`、inherited 1 组（`reward_goal_config.acceptance.c ← 261104-k4`，refs=["K4G-L1"]）；反向短路①（归属表失效）`required=true ok=false`，逐字复现两条 BLOCK（`device-outcome-declaration-conflict` + `device-round-evidence-missing`）；`discriminating=true`；
  - `part3.mjs` 真实件 T2a：`session_end_intent_longretry.acceptance.c` refs OLD `["SEI-A1"]` → NEW `["SEI-A1","SEI-A2","SEI-A3","SEI-A4"]`；T2b：`session_channel_resident.acceptance.c` 剥 2 处反引号引用、合成孪生件 `OLD=["PHANTOM-X1"] → NEW=[]` `discriminating=true`；另两件零 delta；
  - `part4.mjs` 归属四行双向全 `OK=true`（后续包 `inherited=true bindingRefs=[]`；owner 自身 `binds=true` 且 refs 正确）。
  **逐行语义比对**：将落地 `acceptanceDeviceMarkers` + 三辅助（`defaultLoadOwnerAcceptanceFiles` / `normalizeRepoRelPath` / `markerAttributionHonored`，闸 `:487-574`）与原型 `newimpl.mjs`（`:6-75`）去注释/去空白归一后逐语句比对：**唯一差异是 `return {…}` 由单行展开为多行**（键名、键序、取值全同：acceptanceRefs / hostUncompilablePaths / inheritedDeviceMarkers / rejectedMarkerAttribution / advisories），其余为注释与 import 路径差异（原型绝对 `file://` vs 落地相对 `./lib/changeid-shared.mjs`，均预期）。**无逻辑差异，转录保真成立。**

**抓手五 · 261124 端到端 CLI 演练**：**本核验不执行**（见第 9 节），记为 **outstanding post-merge obligation，owner = 主线程**。理由：该演练要求 cwd == 被检树（pod-m2），而 pod-m2 的闸与 `verify-gates.json` 在本批进 main 并同步到 `dev/pod-m2` 前均为旧，现跑必复现旧五条 BLOCK，不构成有效证据。assessor 级等价证据已由 part2（真案 dry-run）取得。

**抓手六 · 两次反向短路**：**经 part2/part3 覆盖**（非另行独立构造）：part2 短路 T1 归属 → 261124 的 `declaration-conflict`/`round-evidence-missing` 转红回来（discriminating=true）；part3 T2b 合成孪生 → 去掉剥反引号则幻影 `PHANTOM-X1` 被认（OLD 认、NEW 不认）。两件判别力成立。

## 3. 十条 must-stay-green（逐条核验）

`assessDeviceOutcome` 逐字节相同且零 hunk 使第 3–6 条为「根本没被碰」；`--self-check` 132 全绿 + MISSING=0 使全部用例层红线仍绿。
1. `device-human-approval-does-not-waive`（现 `:1476`）：用例在场且绿（humanApproval ok 仍因 deviceOutcome BLOCK）。
2. `device-required-missing-evidence-block`（`:1469`）/ `device-probe-error-detail-surfaced`（`:1470`）/ `device-probe-prefix-not-duplicated`（`:1474`）：在场且绿，前缀不重复（`split` 计数=1）。
3. `device-outcome-declaration-missing` 逻辑在 `assessDeviceOutcome:592`（旧 `:506-508`），函数逐字节相同；夹具 `device-host-diff-without-declaration-block`（`:1515`）绿。
4. `:521-526`（旧行号，落地后落于逐字节相同的函数内）四条对真设备轮包全生效：refs 非空、paths 非空、未登记路径 BLOCK（`device-unregistered-host-path-fail-closed` `:1532` 绿）、申报路径不在 diff BLOCK（新夹具 `device-declared-path-not-in-diff-block` 绿）。
5. `:546` `binaryRef`+SHA-256 与 `:540-545` 祖先判定：均在逐字节相同函数内、零 hunk；新夹具 `device-round-evidence-binary-mismatch-block`（注入 verifyBinary=false → `binary-mismatch`）绿。
6. `device-acceptance-marker-overrides-false-declaration`（`:1530`）：**最关键的向松防线**。用例直接向 `assessDeviceOutcome` 喂 `markers`（函数级、不经归属层），userVisible:false 仍 BLOCK；因判定函数逐字节相同，行为结构性不变。`marker-unattributed-binds`（part1）从归属层同证「缺归属行即绑定」。
7. `collectDeviceOutcome` fail-closed catch（`:724-726`）语义未变：该 catch 不在任何 hunk（hunk [706-717] 止于 717）；其 `if (parsed.error)` 块（`:718-722`）为未改上下文。
8. 并行相交分级 `overlap-tradeoff-block`（`:1340`）/ `overlap-probe-fail-block`（`:1342`）/ `overlap-projection-derived-state-pass`（`:1463`）/ `overlap-projection-plus-other-tradeoff`（`:1465`）全绿；`parallelOverlapProbe`（`:422-457`）与 `union-safe`（`:450-451`）、`DERIVED_STATE_CARVE_OUT`（`:381`）、`VERSIONED_ARTIFACT_RE_LOCAL`（`:376`）均落在无 hunk 区间，**零代码改动**。
9. `--self-check` `fail=0 total=132≥117+15`、既有名 MISSING=0：见抓手二。
10. `device-evidence-{human-visual,serial-capture,kplog}-pass`、`device-kplog-*`、`device-wrong-commit-block`、`device-missing-acceptance-coverage-block`、`device-unregistered-host-path-fail-closed`、`device-board-wiring-prefix-covered`（`:1529`）、`device-nonvisible-with-reason-pass`、`device-default-none-*`、`device-placeholder-reason-*` 全在用例集且绿（MISSING=0）。

## 4. 保护面核验（两件主线程落地）

- `.claude/verify-gates.json`：`JSON.parse` 退出 0；`deviceOutcomeGate` 既有键序 `_doc,evidenceRef,hostUncompilablePaths,hostUncompilablePrefixes` 不变、逐键值与 main 版**逐字节相同**（`_doc` 为前缀追加新句），仅尾部新增 `markerOwnership`；工作树 `w/crlf`（CRLF 保持）。
- `markerOwnership` 四行本核验**自读四个 owner 包 `taskpackage.json` 核**（非信 PROPOSAL 表）：`four_page_skeleton.acceptance.c → 261104-k0a`、`reward_goal_config.acceptance.c → 261104-k4`、`session_channel_resident.acceptance.c → 261116`、`session_end_intent_longretry.acceptance.c → 261117`，各自在对应 owner 的 `acceptanceTestsFile[]` 中（核验②过）；遍历全 `delivery/taskpackages/*` 确认所选 owner 是字典序最早列该件者（`session_channel` 另有 `261117` 与 `current` 镜像=同 261117、`session_end` 另有 `current` 镜像——均晚于所选 owner）。
- `.gitattributes`：`git check-attr merge` 实测 `delivery/workstreams/INDEX.md` 与 `index.jsonl` 两件均 `union`，既有五件（review/taskpackages/intake INDEX + docs/debt/{gov,contract}/INDEX）仍 `union`（无回归）；diff 为 +2 数据行 +6 注释行纯追加，`w/crlf` 保持。
- `.claude/agents/acceptance-author.md`：diff 仅 `:36`（第 5b 行）行末追加归属语义三点（1 insertion/1 deletion 单行改写），frontmatter `description`/`name`/`tools` 与既有义务零改动。

## 5. 「失效方向单向向严」证伪尝试（唯一命中 = 已披露的文件级粒度残余）

机制本身的失败形态（缺行 / owner 等于当前包 / 三条核验任一不过 / 读取异常，共三形态实跑）**全部退化为绑定（向严）**，无一可让真设备轮包逃证据（第 2 节抓手三）。
**证伪尝试确实找到一条可达构造，但它是 FROZEN 设计 §3.4 已显式披露并 defer 的「文件级粒度」残余**，非隐藏缺陷、非转录失真：构造 = 包 B（晚）把**自己的**新 marker `device-outcome: B-OWN` 追加进一个**更早包 O 拥有**的共享冻结验收件 X（X 已在归属表中 `owner=O`、且 O 的 `taskpackage.json` 列了 X）。本核验用临时目录夹具实跑：WITH 归属 → `bindingRefs=[]`、`B-OWN` 计入 inherited（绑定 B 的义务被继承掉）；WITHOUT（本批之前）→ `bindingRefs=["OLD-1","B-OWN"]`（B 被要求）。即该构造下的确存在「B 的真设备轮义务被归属表继承掉」。
该构造的定性：① 它要求作者**违反 T3 书写约定**（把本包 marker 写进他包拥有的文件）才可达；② FROZEN §3.4 明写「归属表是文件级粒度：若日后一件冻结验收件承载两个不同 owner 的 marker，文件级归属表达不了，该行必须拆或起批设计内联归属」，且 §2.5 已把「复制粘贴把新申报挂旧包名下」列为该方案的已知代价并在 §3.4 留根；③ 归属表由保护面 main-thread 独占维护、marker 所在件受 `delivery/taskpackages/**` 写保护，故正常流程下 B 无法往 O 的件追加。**本核验判定：这是设计层已接受的已知残余，不构成本批落地代码的缺陷或对 FROZEN 的背离**；若主线程/human 的判据是「任何可达逃逸即 BLOCK」，则该条唯一命中此项，须由 human 决定是否升级到 §3.4 已 flag 的「拆行或内联归属」后续批。本核验不越权判方向，如实上报。
附带注记（非阻塞）：`_doc` 未显式写该「一件两 owner 表达不了」留根句（reviewer N1 已记），留根现存于代码注记 `:535` 与 PROPOSAL §3.4 两处，实质未丢。

## 6. scope 与两行滞留件的独立裁断

- 实际非证据 diff = 6 件（闸 / verify-gates / .gitattributes / acceptance-author / `delivery/intake/INDEX.md` / `delivery/review/261120-…/events.jsonl`），全部 ⊆ manifest 8 行；`.claude/references/dev-loop.md` 计划内未改（manifest 允许）；零 `firmware/**`、`server/**`、`docs/**`、`delivery/taskpackages/**`、`merge-driver.mjs` 改动。
- 两行滞留件本核验**独立核 provenance**：`delivery/intake/INDEX.md` 最后改动来自 `40e31884`（main→gov 回同步、gov 侧重跑生成件的日计数漂移）；`delivery/review/261120-…/events.jsonl` 来自 `682ea01a`（261120 批 landed 证据 2 行 append）；`git show --name-only c33864e1` 与 `4ada910b` **均不含**这两件（本批零触碰），且二者先于本批存在于 `main...40e31884`。**本核验裁断：接受为「非本批 scope 的滞留件」并放行**（(a)），与 reviewer 一致——内容均可再生/append-only 无害、本批零改动，manifest 补行 + reviewer 回审即 `gov-change.md:27` 正确形态，未自判自过。

## 7. 导出面

`grep -rn "acceptanceDeviceMarkers\|assessDeviceOutcome" .claude`（闸自身除外）**零命中**；引用 `pre-merge-escalation-gate` 的其余文件（`governance-gate-shared.mjs` 注释、`merge-driver.mjs` 以子进程 CLI 调用、`settings-lint.mjs` 注释）均非该函数的进程内消费方。`acceptanceDeviceMarkers` 改 `export` 后仍仅闸内单点（`collectDeviceOutcome:670`）+ 自检调用，导出面扩大不产生第二个调用点。

## 8. 与主线程 / reviewer 结论的分歧

- 唯一实质分歧：抓手一体量「5868 字节」vs 本核验「6482 字节」，属提取口径差异，不影响「87 行 + 逐字节相同」结论，非事实错误。
- 其余（钉点、9 hunk、132/0、MISSING=0、四件变体全绿、scope、保护面、失效方向）与本核验实跑一致，无分歧。
- 派单 reviewedTree 候选 `f811212e…` 有误，实测与 reviewer 更正后的 `f8111212…` 相符（reviewer N3 已更正，本核验复核认可）。

## 9. 未验项清单及理由

1. **抓手五 · 261124 端到端 CLI 演练**：未执行。cwd==被检树硬约束下，pod-m2 树闸与配置在本批合 main + 同步前为旧，现跑必复现旧 BLOCK，非有效证据。**outstanding post-merge obligation，owner = 主线程**：合 main + pod-m2 同步 main 后、261124 重跑合并门前，跑 `node .claude/scripts/pre-merge-escalation-gate.mjs 261124-preset-points-config --source-ref HEAD`，判据 = `device-outcome-declaration-conflict` / `device-round-evidence-missing` / `parallel-overlap-tier3` 三条消失、`riskTier=critical` 与 `supervisor verdict=ESCALATE` 两条仍在（反向输入），结果须留证。assessor 级等价证据已由 part2 取得，功能上已证。
2. `.claude/references/dev-loop.md` 未改属计划内（manifest 允许「可最终未改」），仍按接受处理，非未验项。

核验结论：落地代码忠实实现 FROZEN 设计，转录保真成立，判定层零改动，红线全绿，机制失效方向单向向严且不冒泡；scope 与保护面合规。**PASS**（文件级粒度残余为 §3.4 已披露 defer 项，交 human 知悉，非本批落地缺陷）。