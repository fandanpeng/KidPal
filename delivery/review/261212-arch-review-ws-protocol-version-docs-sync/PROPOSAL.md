# PROPOSAL · 261212-arch-review-ws-protocol-version-docs-sync（架构文档追平 websocket 协议版本钉常量）

类型：实现追平

> **状态：FROZEN v1.0 · 2026-12-12**（实现追平批：architect-reviewer 一次独立评审 GREEN，五项全部通过、无必改项；FROZEN 状态行由主线程在评审结论为 GREEN 之后标注，只是合并闸核对的机读凭据，评审记录见文末。）
> **gov-flow**: direct-implementation
> **流程依据**：`.claude/references/arch-change.md`「实现追平通道」节（261212-gov-review-docs-sync-lane 立）。本批不建跨面登记文件，不进轻 / 主判档，不做 landing-summary / landing-verdict / landing-verifier / 事后复盘；评审 GREEN 后由主线程标 FROZEN、跑闸、合并本地 main。
> **启动依据**：human 2026-12-12 原话「启动 W4」（立项）与「立包后都由我后台拉起」（包的推进）；按通道规则，来源实现包合并进本地 main 之后由主线程主动启动，不另行询问 human。

```landing-manifest
docs/architecture.md | architect | ordinary | 四处协议版本表述同步与 §12 变更记录表首一行
```

## 1. 来源包与合并提交

- 来源实现包：`delivery/taskpackages/261212-ws-protocol-version-pin/`（单包 Lite / low；tech-debt W4 项 15，对应 `ARQ-260906-protocol-version-pinned-constant`）。
- 合并提交：`21942068`（Merge 261212-ws-protocol-version-pin，merge-driver）；实现提交 `ab4cb682`；`git merge-base --is-ancestor 21942068 main` 成立。
- 同步方案：该包 `docs-delta.md`「④ 架构面漂移与文档同步方案」表，共四条指向 `docs/architecture.md`。
- 本批改动文件只有 `docs/architecture.md`。`docs/requirements.md` 不改（来源包已核对需求文档无对应条目）；`docs/contracts/**`、`docs/decisions/ADR.md`、代码与 `.claude/**` 均未触碰。
- 来源包的事实边界：该包**未设真机轮**（human 2026-12-12 裁定），验证形态 = host 源码结构扫描（冻结验收件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c`，WPV-A1..A5）。因此本批文档只陈述代码事实，不写「真机已验证」一类结论。

## 2. 逐条同步条目

行号为改动后 `docs/architecture.md` 的当前行号。来源方案表里的节号标注有两处与现文件不符（方案写「§5.4 协议层行」「决策 24 正文」），下表按现文件的小节标题如实写：协议层行在 §5.1.1，决策 24 正文在 §10。

| # | 位置 | 改前 | 改后 | 依据 |
|---|---|---|---|---|
| T1 | `docs/architecture.md:187`（§5.1.1 设备端组件表「协议层」行） | `NVS namespace "websocket"（url/token/version）读用；hello 协商（…）` | `NVS namespace "websocket"（url/token）读用；\`version\` 键仅作告警判据、不再决定协议版本——协议版本为固件常量 \`kProtocolVersion = 1\`（存储值非 0 且非 1 时告警并忽略）；hello 协商（…）` | 来源包实现面 `firmware/main/protocols/websocket_protocol.h`（`static constexpr int kProtocolVersion = 1;`）与 `websocket_protocol.cc`（读存储 `version` 后仅在非 0 且非 1 时 `ESP_LOGW`，建连恒用 `kProtocolVersion`）；验收件 WPV-A1 / A2 / A3 |
| T2 | `docs/architecture.md:301`（§5.4 数据视图「设备凭证」行） | `\| 设备凭证（url/token/version） \| 设备 NVS namespace "websocket" \| 配网写入（token=24B CSPRNG） \| 持久 \| 掉电保持 \| 介质禁令白名单（决策 24） \|` | `\| 设备凭证（url/token） \| 设备 NVS namespace "websocket" \| 配网写入（token=24B CSPRNG；协议版本为固件常量 \`kProtocolVersion = 1\`、配网不写 version 键；存量 NVS 中残留的 \`version\` 键被忽略，仅作告警判据） \| 持久 \| 掉电保持 \| 介质禁令白名单（决策 24） \|` | 来源包实现面 `firmware/main/provisioning/ws_provision.{h,cc}`（`Provision(const std::string& url)`，已无 `version` 形参与 `SetInt("version")` 写入）；验收件 WPV-A4 |
| T3 | `docs/architecture.md:373`（§6.2 离线边界与介质禁令） | `板端非易失介质白名单 = 设备凭证（url/token/version）+ 预栅格化资产与字体 + 固件本体；` | `板端非易失介质白名单 = 设备凭证（url/token；协议版本为固件常量、不在其中）+ 预栅格化资产与字体 + 固件本体；` | 同 T2；与 T4 用同一句括注，保证两处枚举口径一致 |
| T4 | `docs/architecture.md:552`（§10 决策 24 正文「介质禁令（V4 定）」句） | `仅允许设备凭证与服务器地址（url/token/version）、预栅格化 1bpp 美术资产与字体、固件本体` | `仅允许设备凭证与服务器地址（url/token；协议版本为固件常量、不在其中）、预栅格化 1bpp 美术资产与字体、固件本体` | 同 T2；决策 24 的其余语义与历次例外注记一字未动 |

**备选写法的选择理由**

- T1：方案只给了一种写法，照写；行尾「Opus 二进制帧按协议版本封装——现行 version=1……（契约 §四）」是今天的契约措辞校准批（`261212-arch-review-contract-wording-calibration`）刚改过的，本批一字未动。T1 新增的「告警并忽略」描述放在行首读用语义处，与行尾「现行 version=1」不矛盾：前者讲版本值从哪来，后者讲该版本下的帧格式。
- T2：方案给了一个可选备注「存量设备 NVS 里残留的 version 键自本批起被忽略」。本批选择写入，但换了落点和措辞——放在「配网写入」列与「配网不写 version 键」并排，并把「自本批起」改为「存量 NVS 中残留的 `version` 键被忽略，仅作告警判据」。理由：(a) 代码事实是读侧忽略存储值（`websocket_protocol.cc` 的 `OpenAudioChannel`），忽略行为不取决于文档批次的先后，「自本批起」容易被读成由文档决定生效时点；(b) `firmware/main/ota.cc` 的激活应答仍会把它收到的 `websocket` 段逐键写进 NVS，`version` 键今后仍可能被写入，写「存量」加「被忽略」比只说存量设备更不容易被读窄；(c) 「介质禁令白名单」列是对决策 24 的指针，不在那里塞备注。
- T3 / T4：两处方案都给了「去掉 version」或「保留 version 并注明其为固件常量」两种写法。本批取「去掉 version + 括注协议版本为固件常量、不在其中」：括注保留了读者原先从 `version` 一词得到的信息（协议版本与这组凭证有关但性质不同），同时把凭证枚举收窄到与 T2 的行首一致；三处枚举现在同为 `url/token`。

## 3. 版本记录

在 §12 变更记录表表首（表头分隔线下）追加一行：changeId = `261212-arch-review-ws-protocol-version-docs-sync`，日期 2026-12-12，改动面 = §5.1.1 / §5.4 / §6.2 / §10 决策 24 / §12 本行，依据列写来源包编号 `261212-ws-protocol-version-pin`、合并提交与本批记录路径。

插入后核对：表的数据行由 18 行变为 19 行（多 1）；原首行 `261212-arch-review-contract-wording-calibration` 整行与改动前逐字一致（改动前第 572 行 = 改动后第 573 行，全文精确匹配命中一次），末行 `261015-gov-review-changes-taxonomy` 完整；全文件行数 588 → 589，换行符与相邻行一致。

头部定名行里指向需求版本的那一处（v1.76 frozen，2026-12-12）本批未动——本批不改 `docs/requirements.md`，通道规则只要求改需求文档时才同步该指针。

## 4. 新鲜度核对（architect 动手前）

| 核对项 | 结果 |
|---|---|
| 来源包已合并本地 main | 成立：`21942068` 是 main 的祖先 |
| T1 现文（`:187` 行首「NVS namespace "websocket"（url/token/version）读用」）原样存在 | 成立；行尾与方案写下时不同（契约措辞校准批改过），该半句不在本条改动范围内 |
| T2 现文（`:301` 整行）原样存在 | 成立 |
| T3 现文（`:373` 白名单枚举句）原样存在 | 成立 |
| T4 现文（`:552`「（url/token/version）」）原样存在 | 成立 |
| 实现位置：`websocket_protocol.h` 的 `kProtocolVersion = 1` | 现读成立（`:30`），原成员 `int version_ = 1` 已不在 |
| 实现位置：`websocket_protocol.cc` 读存储 `version` 仅作告警判据 | 现读成立（`:107-111`，非 0 且非 `kProtocolVersion` 时 `ESP_LOGW`「ignoring stored websocket protocol version …; pinned to …」）；`Protocol-Version` 请求头（`:129`）与 hello `version` 字段（`:269`）均引用 `kProtocolVersion`；v2 / v3 帧分支仍在（`:36`、`:48`、`:136`、`:162`） |
| 实现位置：`ws_provision.cc` 不再写 version | 现读成立：`Provision(const std::string& url)` 只写 `url` 与 `token`，头文件签名同步 |
| 实现位置：`ota.cc` 写入仍在 | 现读成立（`:165-180`，激活应答 `websocket` 段逐键写入 `Settings("websocket", true)`，未改动） |
| 冻结验收件在场 | 成立：`firmware/main/test/ws_protocol_version_pinned.acceptance.c`，含 WPV-A1..A5 |

四条全部进入本批，没有退出或作废的条目。同章节按序应用：T2（§5.4）与 T3（§6.2）分属不同节，T3 与 T4 是同一句式在两节出现，每条应用前都以已改文本重新核对了现文。

## 5. 契约漂移核对

逐条结论：T1–T4 改的都是「协议版本值由什么决定」以及「设备凭证包含哪些键」，这两件事契约都没有规定；四条改动都不涉及端云数据格式、shim API、课表 MD 结构或 display 响应块。

- 线上格式：hello 的 `version` 字段与 `Protocol-Version` 请求头的取值恒为 1，改动前后相同（来源包 docs-delta ③ 记四分类 = `NO_CONTRACT_CHANGE`）。
- 对照契约 §四「Opus 二进制帧」行（`docs/contracts/interface-contract.md:367`，现行措辞「现行协议版本为 1……BinaryProtocol v2 / v3 的二进制头分别对应协议版本 2 / 3，现行固件不使用」）：该行只陈述帧格式与协议版本号的对应关系，其变更记录（`:390`）明写「本行不涉及协议版本值的来源」。改后的 §5.1.1 协议层行说「协议版本为固件常量 `kProtocolVersion = 1`」，与该行「现行协议版本为 1」一致，没有新的不一致。
- 契约全文只有 `:367` 一处提到协议版本号，没有关于 NVS、配网写入或设备凭证枚举的规定；T2–T4 改动的凭证枚举不在契约任何条款的范围内。
- 结论：改后的 `docs/architecture.md` 与 `docs/contracts/**` 现行规定之间没有新的不一致。

现有两项检查（改动后实跑，工作树 `C:/AI/KidPal-gov-w4`）：

- `node .claude/scripts/contract-lint.mjs` → exit 0，输出 `"ok": true`，带一条 warning：`contract-link-broken:相对链接目标不存在 ../../delivery/changes/arch/260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md`。这是契约文件里既有的悬空相对链接，本批没有改契约文件，不是本批引入。
- `node .claude/scripts/spec-anchor-check.mjs` → exit 0，`"errors": []`、`"ok": true`（anchorLines 44、archSectionCount 48、storyCount 20、designIdCount 78）。

本仓没有机械核对设计文档与契约文档是否一致的脚本（`.claude/rules/contracts.md` 已记录），以上一致性结论来自人工核对。

## 6. 边界自查

- 没有改验收标准、非功能需求、story 的增删与结构，也没有触 UI 的需求；`docs/requirements.md` 零改动。
- 没有触及 `docs/architecture.md` 的 §1.2 外部依赖清单、§2.2 拓扑、§2.3 端云职责划分、§9 演进路线。
- 没有新增架构决策记录条目，`docs/decisions/ADR.md` 零改动；T4 只校准决策 24 正文里的凭证枚举，不改决策语义。
- 没有引入设计文档里原先没有的新决定：四处文字都可以指回来源包已过审的实现与冻结验收件，改文档时没有做新的设计取舍（两处备选写法的选择见 §2，均未超出方案给出的范围）。
- 没有写出证据支撑不了的结论：本批未使用「真机已验证」「已实证」一类标注。

## 7. 范围外

- `.claude/skills/kidpal-nvs-ops/SKILL.md:22-30`（来源方案表第五行）：该文件把 `version` 描述为 NVS 里可读写的键、「正确值 = 1，刷错就改成 1」，并说 ARQ-260906「是否保留为可配键待定」，合并后已过时。它是治理面普通文件，不属本通道的改动对象，本批未改；去向 = 之后走 `/gov-change`，由主线程按来源包 docs-delta ④ 第五行的「应改成什么口径」处理。
- 债务条目 `ARQ-260906` 的状态翻转：来源包已约定归主线程在合并后处理，不在本批。

## 8. 提交

实现提交（只含 `docs/architecture.md` 与本文件）：见本批 git log；提交说明用简体中文。评审通过的结论行、reviewedCommit 与 reviewedTree 由 architect-reviewer 自写。

## 评审记录

（独立评审 · architect-reviewer · 2026-12-12；工作树 `C:/AI/KidPal-gov-w4`，被审提交 `e68c819d`，对磁盘实读，不采信本 PROPOSAL 自述）

**1. 来源与新鲜度 — 通过。** 来源包 `261212-ws-protocol-version-pin` 已合并：`git merge-base --is-ancestor 21942068 main` 成立，实现提交 `ab4cb682` 亦为 `main` 祖先。方案引用的四处在改前版本（`git show e68c819d^:docs/architecture.md`）原样存在：T1 `:187`、T2 `:301`、T3 `:373`、T4 `:552` 逐条命中。实现位置现读仍成立：`firmware/main/protocols/websocket_protocol.h:30` `static constexpr int kProtocolVersion = 1;`（原 `int version_` 已不在）；`websocket_protocol.cc:107-110` 读 `GetInt("version")` 后仅 `stored_version != 0 && stored_version != kProtocolVersion` 时 `ESP_LOGW("ignoring stored websocket protocol version…; pinned to…")`、建连恒用 `kProtocolVersion`；`Protocol-Version` 请求头 `:129` 与 hello `version` 字段 `:269` 均引用 `kProtocolVersion`；v2 / v3 帧分支仍在 `:36`/`:48`/`:136`/`:162`。`firmware/main/provisioning/ws_provision.h:21` `Provision(const std::string& url)`、`.cc:27-45` 只写 url / token，无 `version` 形参与 `SetInt("version")`。`firmware/main/ota.cc:165-180` 激活应答仍逐键写 `websocket` 段（未改动）。冻结验收件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c` 在场，WPV-A1..A5 齐全（且 `main` 树内存在）。

**2. 依据可追溯 — 通过。** 四条改动逐条指回开发期已过审制品：来源包 `delivery/taskpackages/261212-ws-protocol-version-pin/docs-delta.md` ④ 文档同步方案表（T1↔行1、T2↔行2、T3↔行3、T4↔行4；替代文字取方案给出口径、或取方案并列选项之一）、冻结验收件 WPV-A1..A4（常量 / 告警 / 请求头与 hello / 删除写入面）、实现代码——均为开发期制品，非收口时补写。docs-delta ④ 对行 187 的节号标注（「§5.4 协议层行」）有误，实为 §5.1.1；本批按现文件小节标题如实写 §5.1.1 / §10，属准确性改善，未改方案口径。

**3. 忠实 — 通过。** 四处改后文字与实现事实一致：`kProtocolVersion = 1`、存储值非 0 且非 1 时告警并忽略、配网不写 version、ota 逐键写入未动——均可指回代码。未写出证据支撑不了的结论：§12 变更行明写「该包未设真机轮，验证形态 = host 源码结构扫描」，全批无「真机已验证 / 已实证」类标注。
- **(a) T2 设备凭证行 — 在方案口径之内、更准确。** 方案该备注本就是可选补充；把「……自本批起被忽略」改写为「存量 NVS 中残留的 `version` 键被忽略，仅作告警判据」，因代码事实是读侧恒忽略存储值，「自本批起」易被读成由文档批次决定生效时点，改后陈述代码事实、更准确。「存量……残留」略窄于「任何 version 键都被忽略」，但同句「仅作告警判据」已把 version 键的通用角色讲清，配合 T1 行首「`version` 键仅作告警判据、不再决定协议版本」读不致误导；`ota.cc` 后续仍可能再写 version 键这一点 PROPOSAL §2 已如实记录，正文未误称其被采用。结论：可选改善，无必改。
- **(b) T3 / T4 介质白名单与决策 24 正文 — 不改变决策 24 的白名单语义。** 取「去掉 version + 括注协议版本为固件常量、不在其中」，这正是 docs-delta ④ 行 3、行 4 的**首选**文字（行 4 逐字照写；行 3 在其首选「设备凭证（url/token）」上加同句括注），非本批自创的第三种写法。决策 24 的操作性禁令（业务 / 身份 / 事项状态只驻 RAM、禁落非易失介质）一字未动；本处只把「设备凭证」枚举从含 version 校准为 url/token，并明示协议版本是固件常量、已非可配的设备凭证字段，不改「哪些业务数据被允许 / 禁止落盘」。可断言的残余张力：`ota.cc` 仍可能把 version 键写入 NVS，故物理上仍可能有 version 键落非易失介质；但该键是固件常量遮蔽下的惰性键、非业务状态，不在决策 24 保护的「业务 / 身份 / 事项」范畴，故不构成语义变更。如需更强一致，可在其它批补一句 ota 写入的无害性，超出本批方案，不作必改。

**4. 边界 — 通过。** 本提交只改 `docs/architecture.md` 与本 PROPOSAL（`git show --name-only e68c819d` 仅两件）。未改 `docs/requirements.md`（头部定名行 `v1.76 frozen` 指针未动）、`docs/contracts/**`、`docs/decisions/ADR.md`、代码或 `.claude/**`。未触及 §1.2 / §2.2 / §2.3 / §9。§10 决策 24 正文仅校准凭证枚举，未引入新决定。与契约现行规定无新不一致：契约 §四「Opus 二进制帧」行（`docs/contracts/interface-contract.md:367`）「现行协议版本为 1……BinaryProtocol v2 / v3……现行固件不使用」，其变更记录 `:390` 明写「本行不涉及协议版本值的来源，固件侧如何确定协议版本不影响本行」；改后 §5.1.1「协议版本为固件常量 `kProtocolVersion = 1`」与该行「现行协议版本为 1」一致。契约全文仅 `:367` 一处提协议版本号，无 NVS / 配网写入 / 设备凭证枚举的规定，T2–T4 不在契约范围内。

**5. 牵连 — 通过（附一处计数勘误注，不影响结论）。** §12 新行在数据区表首（第 `572` 行，位于原首行 `261212-arch-review-contract-wording-calibration` 之上），倒序纪律符合。原首行整行与改前逐字一致（改前该行 vs 改后第 `573` 行，`diff` 零字节差异）；末行 `261015-gov-review-changes-taxonomy` 完整在场；全文件 `588`→`589` 行。头部定名行需求版本指针（`v1.76 frozen`，2026-12-12）未动（内容逐字一致，仅 CRLF 渲染差异）。全文检索 `version` 共 5 行（`187` / `301` / `342` / `572` / `573`）：`187` / `301` 为本批改动句、`342` 为 UI 版次（无关）、`572` / `573` 为本批与前一变更记录行；无其它处把 `version` 写成从设备存储读取的协议参数——本批无漏改。两个脚本亲跑：`node .claude/scripts/contract-lint.mjs` → exit 0，`"ok": true`，一条既有 warning（`contract-link-broken:…260923-arch-review-schedule-grid-cold-boot/CONTRACT-CHANGE-PACKET.md`，本批未改契约文件、非本批引入）；`node .claude/scripts/spec-anchor-check.mjs` → exit 0，`"errors": []`、`"ok": true`（anchorLines 44、archSectionCount 48、storyCount 20、designIdCount 78），与 PROPOSAL §5 所记一致。
- 勘误注：PROPOSAL §3 自述「表的数据行由 18 行变为 19 行」；亲核以 changeId 起首的数据行实为 **17→18**（若把表头行一并计入 `^| ` 开头行为 18→19，PROPOSAL 似把表头计入「数据行」）。不变式——行数较改前 +1、原首行逐字无损、末行完整——全部成立，故不影响本批结论；建议起草方顺手把该措辞改为「数据行 17→18（较改前 +1）」，以免今后读者误判。

结论：五项全部通过。改后架构文档忠实反映已合并实现，四条依据全部可追溯至开发期制品，边界与契约护栏守稳，牵连面完整；两处备选写法的选择均在来源方案给出的口径之内。

verdict: GREEN
reviewedCommit: e68c819df6771e93c5decd8d8502d18ef59aa0e4
reviewedTree: c14938d64bb30922501e0c167149d717648fb5c2
