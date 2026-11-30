verdict: PASS

# landing-verdict · 261125-arch-review-preset-points-config

> 第二独立核验（packet-bound arch+契约面落地）。核验对象 = FROZEN PROPOSAL v1.2（§2 改法集 T1–T7 + §5 验证集，评审 R1 GREEN + R2 靶向复核）对落地提交 `ec195ec5` 的逐字节兑现。本 verdict 只判落地保真与范围，不改 §2、不改 canonical、不改 reviewer 评审段。**证伪判据先写**：装配副本与已提交 canonical 字节不等即 BLOCK；非证据 diff 越出 manifest 三件（除同批携带的 requirements v1.72）即 BLOCK；契约 wire 形状漂移即 BLOCK；ADR 非纯 append 即 BLOCK；requirements 哈希偏离基线 B 即 BLOCK；存在真实落地块缺失即 BLOCK（见第 6 项）。

reviewedCommit: ec195ec500cc41141ff0b64681d62309ba06104b
reviewedTree: 31845120c22c3ec3c9e57e8c9473f308266c2d17

核验时点：HEAD = `ec195ec5`（`git rev-parse HEAD`），tree = `31845120c22c3ec3c9e57e8c9473f308266c2d17`（`git rev-parse HEAD^{tree}`），父提交 = `32534a67`。Git 可用，无 degraded。

---

## 合并闸实测（重要，须主线程处置）

我不仅做了核验，还以只读方式实跑了 `node .claude/scripts/pre-merge-escalation-gate.mjs 261125-arch-review-preset-points-config --source-ref HEAD`，实测 **BLOCK（exit 1）**，两条理由：

1. `docs/contracts/** diff 且同批无契约合并凭据（… 261125-arch-review-preset-points-config … frozen:true, verdict:false, covered:true）`。其中 `verdict:false` 仅因本 `landing-verdict.md` 核验时尚不在盘；本文件写出后该件的"FROZEN + PASS landing-verdict + manifest 覆盖"三件联立即齐备，此理由随之消解（下方已复跑确认）。
2. `Track B：最后 verdict 非 GREEN`。**此条为真实阻断，非落地缺陷，须 reviewer 处置**：闸的 `isGreenVerdict` 取 PROPOSAL §7 逐行 `VERDICT_STATUS_RE` 命中的**最后一个 token**，要求 = `GREEN`；本批 §7 末条为 R2 的 `verdict: PASS（R1 GREEN 维持）`（第 709 行），末 token = `PASS` ≠ `GREEN`，故 `green=false`。经我用闸内同一正则在 §7 上实跑确认：命中序列 = [`GREEN`（R1，第 669 行）、`PASS`（R2，第 709 行）]，末 token = `PASS`，`isGreenVerdict=false`。旁证：本仓全部既有 arch/gov 批的复核轮 verdict 行均书写为 `verdict: GREEN`，未见 `verdict: PASS` 用于复核轮成例。**处置**：主线程须请 architect-reviewer 把 §7 R2 的 verdict 行改写/追加为 `verdict: GREEN`（append-only 加一行即可，属 reviewer 区，我无权改），重跑闸后方可放行合并。本条不改变落地字节与我的落地保真结论，但会使合并闸以现 §7 恒 BLOCK——请勿在改正前尝试自动合并。

（落地保真 8 项全绿；唯一合并阻断 = 上述第 2 条 §7 token 形态问题。）

---

## 逐项结论与证据

### 第 1 项 · §2 ↔ 实际 diff 逐字一致（PASS）

`assemble-edits.mjs` 的输入是"落地前工作树"（baseline H：`HEAD^` 之上已含 requirements v1.72 的两处 architecture 镜像、尚未提交），直接对现工作树（已落地=after 态）或裸 `HEAD^` 跑都会因 oldStr 早已不在而 0 命中——这是脚本语义（对 pre-landing base 施加），不是落地失效。为独立复现，我做了双向闭环：

- **反向重建 base**：把已提交 canonical 用"反转编辑清单"（per-file 逆序、oldStr/newStr 互换）经同一 `assemble-edits.mjs` 反推，得 base 三件 sha256 = architecture `71a0c1b4…5a1c` / ADR `b7b99eaf…7273` / contract `966cfc3f…dbc1`——**逐字等于 FROZEN PROPOSAL §5③ 记录的 after→before 三件值**。
- **base 对照 HEAD^**：反推 base 与 `HEAD^` 裸文件相比，ADR 与 contract **完全一致**（零差异）；architecture **仅差 2 处**，即 requirements v1.72 同批镜像（§5.4 数据行"预置四场景为实现内不可删常量，出厂激活游乐场 40"→"预置四场景不可删除、分值可经家长通道配置（出厂默认 20/30/100/50），出厂激活游乐场 100"；§5.5.2 `sc-wheel`（游乐场 40→100））。除此以外无任何第三方差异。
- **正向装配复现**：以重建 base 跑 `assemble-edits.mjs <landing-edits.json> <仓外输出根>` → `ok:true`、16 条 oldStr 各恰命中 1 次，三件 after sha256 = architecture `47c6ed1d…ca48` / ADR `1b63ed7a…4edd` / contract `395f822a…4793`，**与已提交 canonical 工作树文件的 sha256 逐字节相等**（`sha256sum` 亲算 = 上述三值）。

结论：已提交 canonical = 重建 base + §2 编辑集，二者字节恒等；§2 改法集与实际 diff 逐字一致。行尾证据：三件工作树 CR 字节计数 = `wc -l`（578 / 176 / 380），零混合行尾。

### 第 2 项 · 范围无夹带（PASS）

`git diff --name-only HEAD^..HEAD` 共 15 件，逐件分类：

- **manifest 三件**（本批装配目标）：`docs/architecture.md`、`docs/decisions/ADR.md`、`docs/contracts/interface-contract.md`。
- **同批携带的 requirements v1.72 冻结批**：`docs/requirements.md`（见第 5 项，内容 = 冻结 v1.72，不越出语义）。
- **证据面**：`delivery/review/261125-…/{PROPOSAL.md, architect-landing-summary.md, events.jsonl, landing-edits.json}`、`delivery/intake/261124-preset-points-config.md` + `delivery/intake/INDEX.md`、`delivery/review/INDEX.md`。
- **主线程账本簿记**（PROPOSAL §3.1 / §6 明列、非本批 manifest）：`docs/debt/requirement/REQ-261126-custom-target-points-edit.md` + `INDEX.md`、`docs/debt/tech/TECH-261126-preset-override-seed-equal-semantics.md` + `INDEX.md`（条目字段 `status: deferred` / severity SHOULD、COULD / owner 均与 OQ-1(c)、OQ-3 裁定及 ADR-020 备选⑦③ 一致）。

`git diff --name-only HEAD^..HEAD | grep -E '^(firmware/|server/|docs/glossary\.md|docs/ui/|\.claude/)'` → **无命中**。glossary / `docs/ui/**` / `.claude/**` / `firmware/**` / `server/**` 实现面零改动。范围干净。

### 第 3 项 · 契约面（PASS）

- **严格 JSON 解析**：契约文件 12 个 ```json 围栏；`json.loads` 解析失败集合恰为第 1、2 块（占位/省略号，与基线 D 同口径、未扩大）。
  - `points_home`（第 9 块）：`target.id=preset-playground`、`target.points=100`、`balance=23`、`recent[0]` = `delta −100 / before 123 / after 23`、`restore=true`、`coherent=true`。
  - `points_ledger`（第 10 块）：`items[0]` = `delta −100 / before 123 / after 23`、`page.total=25`、`coherent=true`。
  - 自洽：`123 − 100 = 23` 机器验证。
- **contract-lint**：`{"ok":true,"gate":"contract-lint","warnings":["contract-link-broken:…260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md"]}`——恰为基线 E 单条既有 warning，未新增。
- **wire 形状零改动**：亲读契约 diff，仅 §1.3⑦ `target.points` 40→100、⑦ `recent[0]` 与 ⑧ `items[0]` 的 `delta −40→−100`/`balance_before 63→123`（`balance_after`=23 不动）、§1.3⑦ 字段约束补"当前生效分值 + 预置分值可由家长通道配置 + 消费方不得硬编"一句、§1.3 末追加契约变更记录一段、§1.4 `redeem_points` 示例 40→100。无新增字段 / view / 控制动作 / 私有消息，`target` 四键与分录六键形状、`asset` 闭集、restore 语义、分页规则全不变。

### 第 4 项 · ADR append-only（PASS）

`git diff --numstat HEAD^..HEAD -- docs/decisions/ADR.md` = `8 0`（删除列 = 0，纯 append）。`^## ADR-020 ·`=1、`^## ADR-`=20、`^## ADR-021`=0。ADR-020 五小节（日期 / 决策 / 理由 / 备选与放弃原因 / 关联）以 `sed -n '/^## ADR-020/,$p'` 切片后各恰 1 次。新增恰落文件尾、ADR-001~019 零改。

### 第 5 项 · 需求面保护（PASS）

`git hash-object docs/requirements.md` = `2e285aeb6d2decb5d35776ad1d7d92eaf14350a4`，逐字等于基线 B（FROZEN 冻结值）。本批把 requirements v1.72 冻结内容一并首次提交（`HEAD^` 为 v1.71 态 `e775822a`），提交后内容 = 冻结 v1.72、哈希不变——属"同批携带 v1.72 冻结批"，**非本批二次改写**。亲读 requirements diff：仅 v1.72 known 变更（头部 v1.71→v1.72、S-F6.1/F6.2/F6.3 数值示例随 100 分默认同步、S-F6.4 新增 AC6 与 AC5/补充规则事件枚举、S-F6.5 新增 AC5 与 AC1 种子句、§9 新增 v1.72 行），均在冻结语义内，无夹带。

### 第 6 项 · cite-check `--phase landing` 诚实注记（PASS，判"无真实缺失"）

`node .claude/scripts/landing-fidelity-check.mjs --cite-check … --phase landing` → `ok:false`、`phase:"landing"`、`checkedCount:18`、`unverified:[]`。18 块 role=result 中 **16 个真实落地块全部 `matched`**（T1×3、T2×1、T3×2、T4×1、T5×1、T6×6、T7×2 = 16，逐块 matched 到 manifest 三文件）。`missing` 恰 2 条：

- 第 80 行 = `server/gateway/points.py:72-77` 的现状代码块（`PRESET_TARGETS` 元组）——**实现面证据引用，非 manifest 目标**，PROPOSAL §5 第 2 项明确刻意排除出 cite 对账。
- 第 115 行 = `preset_points` 状态形状示意 JSON——PROPOSAL 标签行自陈"示意，非落地文本、不进 canonical、不参与 cite 对账"，交实现面的设计载荷。

两条均为脚本 landing 相位把"无 cue 块"归入 result 而产生的形态误计（draft 相位它们是 notChecked），**均非落地块，不存在真实落地块缺失**。另 13 个 `notChecked` 为 role=original 的"原文"块（落地后本应消失，归 notChecked 属正确形态）。据此判"无真实缺失"，支持 PASS；不改判 BLOCK。

### 第 7 项 · §5 其余项抽样复核（PASS）

- **spec-anchor**（`spec-anchor-check.mjs`）：`designIdCount=78`、`archSectionCount=48`、`storyCount=20`、`anchorLines=44`、`errors:[]`、`ok:true`——逐字等于基线 A（§5.3.3 加 bullet、§12 加表行，未增小节，故 48 守恒）。
- **architecture 正反配对**（`grep -cF`）：正向 `预置分值覆盖`=4、`ADR-020`=4、`合并点唯一在 points.py`=1、`只接受预置目标 id`=1、`代码内出厂种子 + state 内稀疏覆盖`=1、changeId=2、`（需求 = requirements.md，v1.72 frozen，2026-11-24）`=1；负向 `预置四场景为实现内不可删常量`=0、`出厂激活游乐场 40`=0、`ADR-021`=0；第 7 行 `v1.71`=0；白名单 `v1.71 frozen`=1，定点确认唯一命中在 §12 的 `261103-star-points-story-cover` 历史行（第 569 行），非法残留零。
- **契约正反配对**：旧值 `"points": 40|"delta": -40|"balance_before": 63|points":40` = 0 行；正向 `"points": 100,`=1、`"delta": -100,`=2、`"balance_before": 123,`=2、`"balance_after": 23`=2、`points":100}`=1、本批契约变更记录=1。

### 第 8 项 · 下游未落边界（PASS）

本批零实现面改动（第 2 项已证无 firmware/server/… 命中）。PROPOSAL §5 第 14–18 项是交 `/triage-change` + dev-loop 的实现 validationPlan（points.py 状态模型与改值命令、12 件冻结验收/host 夹具换代、真机联动、prompt/skill 三面相等、线上收口三步），不构成本批落地项。线上收口（切回 `preset-playground`、删自定义"游乐场 100"）未执行属预期（部署后由实现批/运维面执行）。

---

## 诚实注记与 advisory

- **合并闸 §7 token 阻断**（见首节）：非落地缺陷，须 reviewer 把 §7 R2 verdict 行改为 `verdict: GREEN`。这是本批唯一影响"能否自动合并"的问题，落地保真全绿。
- **工作树未提交漂移**：`git status --porcelain` 现显 `M delivery/intake/261124-preset-points-config.md`、`M delivery/review/261125-…/events.jsonl`、`M delivery/taskpackages/INDEX.md`——均为证据/记账面主线程在途簿记，不属本批 commit、不影响 `ec195ec5` 的 canonical 状态。
- **F3（5–200 重复）明确不改**；OQ-2 恢复出厂默认本批不做（§6 留根）；OQ-1 自定义改值挂 `REQ-261126-custom-target-points-edit`；OQ-3 覆盖等种子语义挂 `TECH-261126-preset-override-seed-equal-semantics`，均与 ADR-020 备选⑦③ 及账本条目字段一致，我亲核无矛盾。

## 给主线程的结论

落地保真 PASS：§2 改法集与已提交 canonical（tree `31845120…`）逐字节一致、范围无夹带、契约 wire 零漂移、ADR 纯 append、requirements = 基线 B；但**合并闸实测 BLOCK，阻断点 = PROPOSAL §7 末条 R2 写 `verdict: PASS` 非 `GREEN`（`Track B：最后 verdict 非 GREEN`）**——请先请 architect-reviewer 把 §7 R2 verdict 行改为 `verdict: GREEN`（append-only 一行），再重跑 `pre-merge-escalation-gate.mjs`（届时 contract-evidence 三件联立随本文件齐备、Track B GREEN 机锚也恢复），方可放行本地合并。