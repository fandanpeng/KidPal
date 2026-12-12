# architect-landing-summary · 261212-arch-review-contract-wording-calibration

packet-id：FROZEN PROPOSAL §2 改法集（T1–T4，9 条「原文 / 替换后」编辑）+ §5 验证集 · 评审轮次 R1 GREEN（落地前订正分类字面）→ 修订 v1.1 → R2 **GREEN**（无必改项；主路径 Track B；契约四分类逐项 = T1 `SPEC_CONTRACT_DRIFT` / T2 `CONTRACT_CHANGE_REQUIRED` / T3 `ACCOMPANIES_SPEC_CHANGE`；不进 Track A）· change-id `arch-review-261212-contract-wording-calibration`

落地执行者 = 主线程（packet-bound）。落地依据 = 本 review 目录 `PROPOSAL.md` v1.1 **FROZEN**（头部 Status 行 + FROZEN 留痕）与 `landing-edits.json`（9 条，由 §2 围栏块机械翻译）。立项依据 = human 2026-12-12 原话「启动 W4」（tech-debt-reduction W4 项 14）；债务条目 = `docs/debt/tech/ARQ-260907-contract-1-5-strip-wording.md`。本批零代码、零部署、零线上数据。

## 1. 落地点 ↔ 改法对应

| 改法（FROZEN §2） | 落地文件 | 结果 |
|---|---|---|
| T1 · §1.5 第 3 条开头的切分职责表述校准为实况（物理剥离在引擎部署副本，机械校验与下发的唯一权威在网关，网关另留一层正则剥离作纵深防御）+ §1.5 末契约变更记录行 | `docs/contracts/interface-contract.md` | 已落。第 3 条其余内容逐字未动；记录行四分类字面 = `SPEC_CONTRACT_DRIFT` |
| T2 · §2.2 学校课程表示例由 6 节补到 7 节 + §2.3「学校课程表」条补「节数不固定」说明 + §2.3 末记录行 | `docs/contracts/interface-contract.md` | 已落。记录行四分类字面 = `CONTRACT_CHANGE_REQUIRED` |
| T3 · §四「Opus 二进制帧」行校准为协议版本 1 的现行形态（机制中立措辞，不写版本值的来源）+ 记录行 | `docs/contracts/interface-contract.md` | 已落。记录行四分类字面 = `ACCOMPANIES_SPEC_CHANGE` |
| T4 · 架构文档协议层行尾半句同步为同一口径 + §12 变更记录表首新行 | `docs/architecture.md` | 已落。该行「NVS namespace “websocket”（url/token/version）读用」半句按范围约束未动；§12 原首行 `261212-changelog-row-repair` 行首完整保留 |

## 2. 验证证据

落地方式：主线程在 FROZEN 之后用 `node .claude/scripts/assemble-edits.mjs <landing-edits.json> <仓外输出根>` 重新装配一次（`ok: true`，9 条旧串各恰命中 1 次），再把装配产物逐字节覆盖到 canonical。落地后 canonical 的 sha256 与装配产物一致：

- `docs/contracts/interface-contract.md`：`b1b94ed1369ee0d372de40581f6317dc0d0e700cc06a16e4e3388839c5bbfe86`（落地前 `ce13e13a33794770af3d273901358ed2655c35ae6da929fd096acd8d40291367`）
- `docs/architecture.md`：`82f1ab2bce2f449024c8d02d69ed92031c196d0260cc84874960eaa77a5a837b`（落地前 `0d3a9158631ddccd8e33bd2cab0cb558fb96ec5719a19ea087b9b5b7304c31e4`）

两个落地后哈希与 architect-reviewer 在 R2 独立装配得到的值逐字相同。

落地后检查（2026-12-12 在 `C:/AI/KidPal-gov-w4` 实跑）：

| 检查 | 结果 |
|---|---|
| `node .claude/scripts/contract-lint.mjs` | `ok: true`；1 条既有 warning（`contract-link-broken` 指向已归档的 260923 批变更包，与本批无关，落地前已在） |
| `node .claude/scripts/spec-anchor-check.mjs` | `ok: true`，`errors: []`（设计稿 78 个 id / 架构 48 节 / story 20 条 / 锚行 44） |
| `landing-fidelity-check.mjs --cite-check <PROPOSAL> --phase landing` | `ok: true`，新文字围栏块全部在落地文件中命中，无未核项 |
| §5 第 6 项（契约 Opus 行）：负向 `BinaryProtocol v2/v3` / `由设备侧配置决定` / `设备侧协议版本配置` 各 0；正向 `现行协议版本为 1` / `不带二进制头的裸 Opus 帧` / `现行固件不使用` / `上行 16kHz/60ms 单声道` 各 2 | 与预期逐项相等 |
| §5 第 7 项（记录行）：契约全文 `261212-arch-review-contract-wording-calibration` 3 处、`（契约变更记录` 19 处（落地前 16 处，新增 3 条记录行） | 与预期相等 |
| §5 第 8 项（架构文档）：负向 `BinaryProtocol3 二进制帧` / `设备侧协议版本配置` 各 0；正向 `不带二进制头的裸 Opus 帧` 2、`现行固件不使用` 2、批编号 1、原首行 `261212-changelog-row-repair` 1 | 与预期逐项相等 |
| 行数 | 契约 397 → 402，架构 587 → 588；`git diff --stat` = 契约 +11/−6、架构 +2/−1 |

说明：以上命令都在落地后的 canonical 上实跑，输出为实际结果；没有用推算值代替。

## 3. 诚实注记

- 契约批与并行的固件包 `261212-ws-protocol-version-pin`（协议版本钉为固件常量）有先后关系：本批 Opus 帧行与架构协议层行的新文字已写成不依赖「版本从设备配置读取」的表述，该固件包合并后契约无需再改。架构文档里把 `version` 列为设备存储读取参数的四处表述（协议层行前半句，以及约 :301、:373、:552 三处）在该固件包合并后才会过时，去向 = 该包 docs-delta 的文档同步方案，之后走实现追平通道；本批不动。
- 债务条目 `ARQ-260907-contract-1-5-strip-wording` 的结项（状态改 closed）与债务索引重渲染归主线程，在本批合并后于 main 上执行，不在本批改动内。
- reviewer 在 R2 记了一条非阻断观察：§四 hello 握手行没有枚举 hello 顶层 `version` 字段，属既有不完整，不是本批引入；可在以后触及该行时顺手补全。
- 本批不改 `docs/requirements.md`、不改 `docs/decisions/ADR.md`、不改任何实现面文件。

```landing-manifest
docs/contracts/interface-contract.md
docs/architecture.md
```
