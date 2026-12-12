verdict: PASS

# landing-verdict · 261212-arch-review-contract-wording-calibration

> 第二独立核验（packet-bound 架构+契约面落地）。核验对象 = FROZEN PROPOSAL v1.1（§2 改法集 T1–T4，9 条「原文 / 替换后·追加」承重围栏块 + §5 验证集；评审轮次 R1 GREEN → 修订 v1.1 → R2 GREEN）对落地提交 `3c09003d` 的逐字节兑现。本 verdict 只判落地保真、范围、语义与 wire 形状，不改 §2、不改 canonical、不改 reviewer 评审段、不钉 reviewedCommit 之外的任何东西。落地方（主线程）与判官（architect-reviewer）自述与我一致与否只作旁证；字节、Git 事实、断言计数、真实 diff 全部由我亲跑重算。

reviewedCommit: 3c09003d305b265c75efb9a5e3689019c1c05343
reviewedTree: 01222410ff6175840bbf1a6a4b843f93dd9644c2

核验时点：工作树 `C:/AI/KidPal-gov-w4`，分支 `gov/261212-contract-wording-calibration`，`git rev-parse HEAD` = `3c09003d305b265c75efb9a5e3689019c1c05343`，`git rev-parse HEAD^{tree}` = `01222410ff6175840bbf1a6a4b843f93dd9644c2`（逐字等于 reviewedTree）。父提交 = `d32897b1`（= FROZEN v1.1 提交，其父 `c53adbb` = PROPOSAL v1.1 + R1/R2 评审记录）。落地提交之后本分支无后续提交，canonical 无未提交改动（`git status` 干净）。Git 可用，无 degraded。

---

## 证伪判据先写（任一命中即 BLOCK）

F1. 装配副本与已提交 canonical 字节不等（行尾口径一致前提下）→ BLOCK。
F2. `landing-edits.json` 的 newStr 夹带 PROPOSAL §2 围栏块以外的文字 → BLOCK。
F3. 落地提交改动越出 landing-manifest 两件（`docs/contracts/interface-contract.md` / `docs/architecture.md`）+ landing-summary，或夹带实现面、需求文档、ADR、`.claude/**` → BLOCK。
F4. T1 不只改 §1.5 第 3 条开头，第 3 条其余长段（schema 白名单 / schedule 薄载荷 / story floor / 积分门禁 / 控制类分流）被改动 → BLOCK。
F5. T2 示例表头、分隔行、示例行三处未全补第 7 节或未对齐；或 §2.3 新增句发明了新的格式规则（超出既有解析行为）→ BLOCK。
F6. T3 / T4 的新文字出现「版本值由设备配置、存储或固件常量决定」一类依赖来源的表述 → BLOCK。
F7. 架构协议层行的「NVS namespace "websocket"（url/token/version）读用」半句被改动 → BLOCK。
F8. §12 原首行（`261212-changelog-row-repair` 一行）的行首单元格被挤掉，或新行未插在表首 → BLOCK。
F9. 契约既有「契约变更记录」段缺失（落地前后应为 16→19），或架构 §12 既有各行被改写 → BLOCK。
F10. wire 形状漂移：display 响应块、各 view data 形状、控制动作枚举、§四各消息字段定义出现增删 → BLOCK。
F11. 落地后检查（contract-lint / spec-anchor-check / cite-check landing / §5 landing 后各断言）不合预期 → BLOCK。
F12. 合并闸三件联立在排除「本 verdict 尚未写盘」后仍不齐备 → BLOCK。
F13. 评审钉点后出现非证据实现尾改 → BLOCK。

以上十三条我逐条独立实跑，全部未命中，逐项证据见下。

---

## 证据（逐条亲跑，编号对判据）

### F1 · 字节保真：装配副本 == 已提交 canonical（真跑）

我的做法独立于主线程自述：先按父提交 `d32897b1` 取出两件 canonical 的 blob，按 `.gitattributes`/`core.autocrlf=true` 的实况（`i/lf w/crlf`）把 LF 转成 CRLF，重建「落地前」工作树副本 `/c/tmp/lv-pre`。重建后两件的 sha256 恰为留痕 ③ 的 `beforeSha256`：

- `docs/contracts/interface-contract.md` = `ce13e13a33794770af3d273901358ed2655c35ae6da929fd096acd8d40291367`（397 行）
- `docs/architecture.md` = `0d3a9158631ddccd8e33bd2cab0cb558fb96ec5719a19ea087b9b5b7304c31e4`（587 行）

说明我的「落地前」重建与主线程当初装配所用基线逐字节相同。再以 `CLAUDE_PROJECT_DIR=/c/tmp/lv-pre` 对真实清单 `landing-edits.json` 亲跑官方装配器：

```
node .claude/scripts/assemble-edits.mjs <批目录>/landing-edits.json C:/tmp/lv-out
→ {"ok":true, ... "files":[
   {"path":"docs/contracts/interface-contract.md", "edits":[9 条全列], "beforeSha256":"ce13e13a…", "afterSha256":"b1b94ed1369ee0d372de40581f6317dc0d0e700cc06a16e4e3388839c5bbfe86", "afterLines":403},
   {"path":"docs/architecture.md", "edits":["T4 协议层行尾","T4 §12 表首新行"], "beforeSha256":"0d3a9158…", "afterSha256":"82f1ab2bce2f449024c8d02d69ed92031c196d0260cc84874960eaa77a5a837b", "afterLines":589}]}
```

9 条旧串各恰命中 1 次（0/多命中即中止不写盘），装配产物两件 sha256 = `b1b94ed1…` / `82f1ab2b…`。对已提交 canonical 做双重比较：

- `cmp` 装配产物 vs `3c09003d` 工作树两件 → 均 `IDENTICAL`（字节相等）。
- 取 `git show 3c09003d:<path>` 的 blob（LF）按 CRLF 归一后与装配产物逐字节比较 → 两件 `EQUAL=true`，sha256 同为 `b1b94ed1…` / `82f1ab2b…`。
- 工作树 `sha256sum` 两件亦为 `b1b94ed1…` / `82f1ab2b…`，与 `wc -l` 402 / 588 一致。

结论：装配副本与已提交 canonical 逐字节相等，**未命中 F1**。

### F2 · 清单 newStr 无夹带（真跑）

我用行锚定正则从 PROPOSAL §2 抽出 18 个 `text` 围栏块，逐条把 `landing-edits.json` 的 newStr（LF 归一）映射回围栏块：

- 5 条纯替换逐字等于对应块：`[T1 §1.5第3条]`=块 T1-b、`[T2 示例表]`=块 T2-b、`[T2 §2.3]`=块 T2-d、`[T3 Opus行]`=块 T3-b、`[T4 协议层行尾]`=块 T4-b。
- 3 条追加 = 对应锚块 + 分隔 + 记录块：`[T1 记录段]`=T1-c+CRLFCRLF+T1-d、`[T2 记录条]`=T2-f+CRLF+T2-e、`[T3 记录段]`=T3-c+CRLFCRLF+T3-d。
- 1 条前置 = 记录块 + CRLF + 锚块：`[T4 §12 表首]`=T4-d+CRLF+T4-c。

9 条 100% 落在 §2 围栏块（含其组合），无方案外文字，**未命中 F2**。（旁证：一次首轮正则误把 T1-b 内联的 ` ```display ` 三连反引号当围栏收尾做了截断，改用行锚定收尾后 T1-b 完整匹配，属我的解析器瑕疵、非清单缺陷。）

### F3 · 改动范围 = manifest 两件 + landing-summary（真跑）

`git diff-tree --name-status -r 3c09003d` 恰为三件：

```
A  delivery/review/261212-arch-review-contract-wording-calibration/architect-landing-summary.md
M  docs/architecture.md
M  docs/contracts/interface-contract.md
```

`git diff --numstat 3c09003d^..3c09003d` = 契约 `11	6`、架构 `2	1`、summary `49	0`。`server/**`、`firmware/**`、`docs/requirements.md`、`docs/decisions/ADR.md`、`.claude/**` 零改动。**未命中 F3**。

### F4 · T1 只动开头、其余长段逐字未动（真跑）

取父提交与落地提交的 §1.5 第 3 条整行比较：父 1571 字符、落地 1708 字符，二者**公共后缀 1533 字符**，起始于 `**机械 schema 校验**（view ∈ 白名单 char/schedul…`，且「后缀 == 父行尾」为 `true`。即从 `**机械 schema 校验**（` 起（schema 白名单、schedule 薄载荷、story floor、积分门禁、§1.4 控制类分流、白名单 9→10）到行尾全部逐字节不变；改动只在行首子句（把「拿到回复文本用正则切出」换成引擎剥离 / 网关校验 / 网关纵深防御的实况表述）。**未命中 F4**。

### F5 · T2 示例表三行齐补第 7 节且对齐；新句不发明格式规则（真跑）

落地后契约 `323–325` 三行：

```
323: | 星期 | 第1节 | 第2节 | 第3节 | 第4节 | 第5节 | 第6节 | 第7节 |
324: |------|-------|-------|-------|-------|-------|-------|-------|
325: | 周一 | 语文 | 数学 | 英语 | 体育 | 美术 | 自习 | 兴趣课 |
```

表头 8 列、分隔 8 组、示例行 8 格，第 7 节 = 兴趣课，三行对齐。§2.3 新增句「列为『星期 + 第 1 节起逐节』，**节数不固定**——解析按表头实际列数逐格取值、对列数不敏感；现行课表为 7 节（第 7 节 = 下午第三节课 = 兴趣课）」是对既有解析行为的**陈述**：我实读 `server/gateway/schedule.py` 的 `_parse_school_row`，其 `"periods": list(cells[1:])` 把首列之后的全部单元格原样收进 `periods`，确为列数不敏感。故新句只描述既有行为、未发明新的格式规则、B1 表体结构与解析规则零改动。**未命中 F5**。

### F6 · T3 / T4 机制中立、不写版本值来源（真跑）

对两件 canonical 全量检索依赖来源措辞，命中全 0：`由设备配置` / `版本由` / `存储决定` / `由固件常量决定` / `由设备侧配置决定` / `设备侧协议版本配置` / `从设备存储` / `仅在设备`。T3 新行（§四）与 T4 新写入半句（协议层行尾）只陈述「现行协议版本为 1、上下行均为不带二进制头的裸 Opus 帧；BinaryProtocol v2 / 3 二进制头对应协议版本 2 / 3、现行固件不使用」，未援引任何版本值来源。**未命中 F6**。

### F7 · 架构协议层行 NVS 半句原样保留（真跑）

架构 `187` 行前半句 `NVS namespace "websocket"（url/token/version）读用；hello 协商（features: aec?/mcp:true，audio_params opus/16k/60ms）` 逐字未动，只替换其后的「BinaryProtocol3 二进制帧」半句为新表述。`NVS namespace "websocket"（url/token/version）读用` 命中恰 1 次；`url/token/version` 全档 4 处（协议层行 + 三处范围外表述 `:301` / `:373` / `:552`）守恒、未被顺手改。**未命中 F7**。

### F8 · §12 表首插入完整、原首行行首未丢（真跑）

落地后 §12 以 `| 26` 开头的数据行由 16 → 17；紧邻新行之下（`sed -n '573p'`）仍为 `| 261212-changelog-row-repair（变更记录表勘误） | 2026-12-12 | …`（命中 1）；新行本身以 `| 261212-arch-review-contract-wording-calibration |` 开头、整行完整。**未命中 F8**。

### F9 · 历史 Append-only 不改写（真跑）

- 契约 `（契约变更记录` 计数：落地前（重建副本）16 → 落地后 19（+3，即本批 T1/T2/T3 三条），既有记录段全在。
- 架构 §12：父提交数据行 16，落地 17；把落地表**去掉新插首行**后与父提交逐行列表比较 → `JSON.stringify` 全等，即既有 16 行行行未改，新行只作前置插入。
三条新记录的四分类字面逐条实核（对 `changeId；四分类` 组合检索）：T1 = `SPEC_CONTRACT_DRIFT`、T2 = `CONTRACT_CHANGE_REQUIRED`、T3 = `ACCOMPANIES_SPEC_CHANGE`，与 R2 正式裁定逐条一致；旧的主次合写 `主 \`SPEC_CONTRACT_DRIFT\` + 次 \`ACCOMPANIES_SPEC_CHANGE\`` 命中 0。**未命中 F9**。

### F10 · wire 形状零变化（真跑 + 人读）

真实 diff 中仅两类「含结构 token」的改动：其一为 §1.5 第 3 条整行（行级替换，但如 F4 所证，`**机械 schema 校验**（` 之后含 view 白名单 / data 形状 / 各 `data:{}` 薄载荷的整段为公共后缀、逐字节不变，故无语义新增）；其二为 §2.2 示例表多一列（示例刷新，非格式规则，见 F5）。display 响应块、char/schedule/story_list/story_text/text/home/control/points_home/points_ledger/points_confirm 各 view 的 data 形状、控制动作枚举、§四各消息（hello / stt / tts / abort / listen / mcp / llm / kidpal_*）字段定义均无增删。§2.3「解析规则文字」本轮新增一句描述性说明，实质未改（见 F5）。**未命中 F10**。

### F11 · 落地后检查与 §5 断言逐项（真跑）

| 检查 / 断言 | 实测 |
|---|---|
| `contract-lint.mjs` | `ok:true`，1 条既有 warning（`contract-link-broken` 指向已归档 260923 变更包，落地前已在），无新增 |
| `spec-anchor-check.mjs` | `ok:true`，`errors:[]`，designIdCount 78 / archSectionCount 48 / storyCount 20 / anchorLines 44，逐字段等于基线 B |
| `landing-fidelity-check.mjs <批目录> HEAD~2` | `ok:true`，frozen/packetBinding 真，`unauthorized:[]`、`claimedNotLanded:[]`、`plannedNotLanded:[]`、`dirAnchorExpansions:[]` |
| `--cite-check PROPOSAL --phase landing` | `ok:true`、`checkedCount:9`、`missing:[]`、`unverified:[]`；9 条改后块全命中，9 个原文块进不检清单（正确形态） |
| §5 第 4 项（契约 T1） | 负 `拿到回复文本用正则切出`=0；正 `3. 切分与校验：回复文本流里`=1、`机械校验与下发的唯一权威在网关`=2、`正则剥离作纵深防御`=2 |
| §5 第 5 项（契约 T2） | 负 行尾 `\| 第5节 \| 第6节 \|`=0；正 `\| 第6节 \| 第7节 \|`=1、`\| 美术 \| 自习 \| 兴趣课 \|`=1、`节数不固定`=2、新分隔行=1 |
| §5 第 6 项（契约 T3） | 负 `BinaryProtocol v2/v3`=0、`由设备侧配置决定`=0、`设备侧协议版本配置`=0；正 `现行协议版本为 1`=2、`不带二进制头的裸 Opus 帧`=2、`现行固件不使用`=2、`上行 16kHz/60ms 单声道`=2 |
| §5 第 7 项（记录/总量） | changeId=3、`（契约变更记录`=19、`wc -l`=402 |
| §5 第 8 项（架构） | 负 `BinaryProtocol3 二进制帧`=0、`设备侧协议版本配置`=0；正 `不带二进制头的裸 Opus 帧`=2、`现行固件不使用`=2、changeId=1、`NVS …读用`=1、`url/token/version`=4 |
| §5 第 9 项（§12） | `^\| 26` 数据行=17、第 573 行=`| 261212-changelog-row-repair…`、`wc -l`=588 |
| §5 第 13 项（需求零触） | `git hash-object docs/requirements.md` = `d7dbdb1b96bdcb14b9d04befc74d37302e4201a3`（逐字等于基线 C；注：`sha256sum` 得 `65da20d6…` 是不同算法，基线 C 口径为 `git hash-object`） |

全部与 PROPOSAL §5 landing 后的预期值逐项相等，**未命中 F11**。

### F12 · 合并闸三件联立（真跑 + 逻辑核读）

闸内契约凭据单源逻辑（`hasArchLoopContractEvidence`）：FROZEN + manifest 取自 source 侧 PROPOSAL（`git show`），PASS verdict 取自工作树 `delivery/review/<changeId>/landing-verdict.md`。我用同一份共享解析器对已提交 PROPOSAL 实跑：`isFrozen` = `true`、`extractManifestBlock` = `{docs/contracts/interface-contract.md, docs/architecture.md}`（覆盖契约 diff 路径）、`parseDirectImplementationProposal().direct` = `false`（不被直接实现批豁免逻辑排除）。

在**本 verdict 写盘前**只读实跑闸：

```
node .claude/scripts/pre-merge-escalation-gate.mjs 261212-arch-review-contract-wording-calibration --source-ref HEAD
→ BLOCK（exit 1），仅两条同源理由：
  - docs/contracts/** diff 且同批无契约合并凭据（contract-evidence … 已检查 = [{"dir":"delivery/review/261212-arch-review-contract-wording-calibration","refUsed":"HEAD","frozen":true,"verdict":false,"covered":true}]）
  - Track B：landing-verdict 不在产
```

`frozen:true`、`covered:true`，唯 `verdict:false`（因本文件尚未写盘）。三件里两件已硬证齐备，第三件即本文件。本 verdict 写出后重跑结果见文末「结论」节。**未命中 F12**。

### F13 · 无钉点后非证据尾改（真跑）

本分支 HEAD 即落地提交 `3c09003d`，其后无提交；R2 设计评审钉的是 PROPOSAL 变更，落地提交只动两件 canonical + summary，无实现尾改。**未命中 F13**。

---

## 结论

- **verdict: PASS**。FROZEN PROPOSAL v1.1 的 §2 改法集 T1–T4 与 §5 验证集被落地提交 `3c09003d` 逐字节兑现；范围恰为 manifest 两件 + landing-summary；wire 形状、解析规则实质与职责语义零改动；13 条证伪判据全部未命中。
- reviewedCommit = `3c09003d305b265c75efb9a5e3689019c1c05343`；reviewedTree = `01222410ff6175840bbf1a6a4b843f93dd9644c2`。
- 我亲核的关键数字：装配 afterSha256 契约 `b1b94ed1…8839c5bbfe86` / 架构 `82f1ab2b…a77a5a837b`（与 beforeSha256 `ce13e13a…` / `0d3a9158…` 同源于我重建的落地前副本）；`cmp` 两件 IDENTICAL；T1 公共后缀 1533 字符；记录 16→19；契约行 402、架构行 588；§12 既有 16 行逐行不变、新行前置。
- 诚实边界：§5 第 11、12 项（contract-lint / spec-anchor）我在落地后的真实 canonical 上真跑，输出如上；未在仓外装配副本上跑（与 PROPOSAL §5 的申报一致）。装配沙盘在仓外临时目录执行、已删除，未落 canonical。
- 合并闸在本 verdict 写盘前的唯一拦截理由（`verdict:false` / `landing-verdict 不在产`）随本文件写盘即消解；写盘后只读重跑结果：

```
node .claude/scripts/pre-merge-escalation-gate.mjs 261212-arch-review-contract-wording-calibration --source-ref HEAD
→ PASS (changeId=261212-arch-review-contract-wording-calibration, kind=gov) — 无例外命中，可交给 merge-driver。（exit 0）
```

即：写盘前三件中 `frozen:true` + `covered:true` 已硬证齐备、唯 `verdict:false`；本 verdict 落盘后 `verdict` 转为真，三件联立齐备、闸退出 0。我只做只读判定，未执行任何合并。