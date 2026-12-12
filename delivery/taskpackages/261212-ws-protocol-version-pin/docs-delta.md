# docs-delta · 261212-ws-protocol-version-pin

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 契约面 / 架构面 / 需求面 / 债务账本的文档漂移与同步落点。**本包 docs-sync 责任 = integrator**（`docsOwner: integrator`）；spec 面（`docs/architecture.md` / `docs/requirements.md`）与契约面（`docs/contracts/**`）本包**零写权、零 diff**。
> 包级 diff 基准 = `0fa86e58`（Pod 点火时 HEAD）；本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。

## ① 本包实现面改动（changeManifest 内）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `firmware/main/protocols/websocket_protocol.h` | 修改：成员 `int version_ = 1;` → `static constexpr int kProtocolVersion = 1;`（带成因注释）；类内引用随常量改名；v2/v3 帧分支保留但不再可达 | 头文件注释即行为文档（「协议版本钉为代码常量 1，不再从存储读取覆写」），builder 随实现补齐、integrator 复核在场 |
| `firmware/main/protocols/websocket_protocol.cc` | 修改：删「存储非零即覆写版本」路径（原 :103-106），保留 `Settings settings("websocket", false);` 与 `settings.GetInt("version")` 读——读值仅作告警判据（非 0 且非 1 时 `ESP_LOGW` 说明已忽略，照常用版本 1 建连）；`Protocol-Version` 请求头与 hello `version` 字段改引用 `kProtocolVersion`；类内 7 处 `version_` 引用随常量改名 | 区段注释即行为文档（含历史事故成因与「忽略并告警」语义） |
| `firmware/main/provisioning/ws_provision.cc` | 修改：`Provision` 删 `version` 形参与 `SetInt("version")` 写入块（该函数全仓零调用方）；日志去掉 version 字段 | 行内注释即行为文档（「协议版本自 261212 起为固件常量 1，配网不再写 version 键」） |
| `firmware/main/provisioning/ws_provision.h` | 修改：`Provision` 签名删 `version` 形参；头注释与函数注释同步（版本不再是可配项） | 头注释即行为文档 |
| `firmware/main/test/host_app/main/CMakeLists.txt` | 修改：`HOST_ACCEPTANCE_SRCS` 登记新冻结验收件，置于 `host_infra_smoke.acceptance.c` 之前（登记序守卫） | 注释即落点说明（builder FIRST ACTION 语义） |

## ② 测试面（changeManifest 内）

| 路径 | 性质 |
|---|---|
| `firmware/main/test/ws_protocol_version_pinned.acceptance.c` | 新增冻结验收件（WPV-A1..A5，源码结构扫描 + 扫描器自检）——acceptance-author 冻结后 builder / fixer / integrator 只读禁改断言语义。刻意不写 `device-outcome:` / `host-uncompilable-path:` 标记（`websocket_protocol.cc` 不在 verify-gates 登记集，写标记会被合并闸判红；本包不设真机轮） |
| `firmware/main/test/acceptance/red-baseline/wpv_red_wrapper.sh` | 新增：红基线通道 1（独立 gcc + runner.c + unity.h stub）wrapper，从仓根 cwd 运行，exit code = 失败 TEST_CASE 数 |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- `docs/contracts/**` 本包零 diff。契约不描述「协议版本从哪来」的机制；上行 / 下行 / `Protocol-Version` 请求头与 hello `version` 字段的**线上格式零变化**（恒为版本 1）。四分类 = `NO_CONTRACT_CHANGE`（contractRefs 仅作「已核对、无需改」指针）。
- **跨批备注（不把契约写进文档追平批）**：契约 §四「Opus 二进制帧」行的既有漂移已由并行契约批 `261212-arch-review-contract-wording-calibration` 以**机制中立措辞**收口（该批已合并本地 main `172e956b`），其新文字不依赖「版本由设备配置决定」，对本包合并后的状态同样成立。契约改动不能走文档追平通道，本包对契约面的净影响为零。

## ④ 架构面漂移与文档同步方案

**漂移结论：有漂移（4 处），本包零写权，走文档追平通道。** `docs/architecture.md` 共四处在合并后过时——它们把 `version` 列为「从设备存储读取 / 配网写入的设备凭证」；合并后协议版本是固件常量，存储里的 `version` 键不再影响行为（只作告警判据）。`docs/requirements.md` 无对应条目（`git diff -- docs/requirements.md` 为空）。

**文档同步方案（逐条）**：

| 文档位置 | 现在写的什么 | 应改成什么口径 | 依据 | 备注 |
|---|---|---|---|---|
| `docs/architecture.md:187`（§5.4 协议层行） | 「NVS namespace "websocket"（url/token/version）读用；……Opus 二进制帧按协议版本封装——现行 version=1……」 | 「NVS namespace "websocket"（url/token）读用；`version` 键仅作告警判据、不再决定协议版本——协议版本为固件常量 `kProtocolVersion = 1`（存储值非 0 且非 1 时告警并忽略）；……Opus 二进制帧按协议版本封装——现行 version=1……」 | 本包实现面 `websocket_protocol.{h,cc}`；`firmware/main/test/ws_protocol_version_pinned.acceptance.c` WPV-A1/A2/A3 | 同句后半「BinaryProtocol2/3 现行固件不使用」仍成立、不必动 |
| `docs/architecture.md:301`（§5.4 数据表「设备凭证」行） | 「设备凭证（url/token/version）｜设备 NVS namespace "websocket"｜配网写入（token=24B CSPRNG）｜持久｜掉电保持｜介质禁令白名单（决策 24）」 | 「设备凭证（url/token）｜设备 NVS namespace "websocket"｜配网写入（token=24B CSPRNG；协议版本自 261212 起为固件常量，配网不写 version）｜持久｜掉电保持｜介质禁令白名单（决策 24）」 | 本包实现面 `ws_provision.{h,cc}`（Provision 删 version 形参与写入）；WPV-A4 | 若主线程倾向前后一致也可在备注列一句「存量设备 NVS 里残留的 version 键自本批起被忽略」 |
| `docs/architecture.md:373`（§6.2 离线边界与介质禁令） | 「板端非易失介质白名单 = 设备凭证（url/token/version）+ 预栅格化资产与字体 + 固件本体」 | 「板端非易失介质白名单 = 设备凭证（url/token）+ 预栅格化资产与字体 + 固件本体」（如需保留 `version` 一词，注明其为固件常量、不再是设备凭证字段） | 同上 | 该段其余例外（story 正文镜像 / 诊断日志）不动 |
| `docs/architecture.md:552`（决策 24 正文） | 「板端非易失介质（16MB Flash / SD / NVS）仅允许设备凭证与服务器地址（url/token/version）、预栅格化 1bpp 美术资产与字体、固件本体」 | 「……仅允许设备凭证与服务器地址（url/token；协议版本为固件常量、不在其中）……」（或保留 `version` 并注「固件常量，已非设备配置」） | 同上 | 决策 24 的其余语义与历次例外注记不动；本处仅校准凭证枚举 |
| `.claude/skills/kidpal-nvs-ops/SKILL.md:22-30`（治理面普通文件） | 描述 `version` 为 NVS 里可读写的 i32「正确值 = 1，刷错就改成 1」，并引 ARQ-260906 说明「是否该保留为可配键待定」 | 改为「协议版本已是固件常量 `kProtocolVersion = 1`；NVS `version` 键自 261212 起被忽略（非 0/1 时仅告警）。修 NVS `version` 不再能改变协议版本；排障方向改看日志 `ignoring stored websocket protocol version`」；ARQ-260906 由「待定」改「已清偿」 | 本包实现面；WPV-A2 | **治理面事项、本包零写权（`.claude/**` 禁写）**——记后续治理面事项，由主线程按 `/gov-change` 处理 |

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `docs/debt/tech/ARQ-260906-protocol-version-pinned-constant.md` | 正文 append「2026-12-12 追注（本包已清偿）」段：读侧钉常量 + 告警、配网写入面删除、ota.cc 写入面保留无害；**status 维持 `deferred`、`closed` / `closedBy` 不填**——翻转归主线程（合并后） | integrator（本包已落） |
| `docs/debt/tech/INDEX.md` | `debt-render.mjs` 再生（生成件，不手改）——本次 status 未变，无需重渲染 | integrator（status 未变） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | W4 项 15 追加本包仓内交付注记（实现 / 验证 / 剩余主线程翻账），append-only | integrator（本包已落） |
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（实现 / 验证 / docs-sync / 债务追注） | integrator（本包已落） |
| 包目录制品（`test-scope-final.txt` / `docs-delta.md` / `review-packet.md` / `verifier-evidence/**` / `verify-runs.jsonl` / `pod-events.jsonl` / dispatch 进度） | 随本包 commit | integrator |
| 债务 status 翻转 + spine imp anchors 回填 | 合并后主线程 | 主线程 |

## ⑥ 残余风险

见 `review-packet.md`「Residual Risk」与「未覆盖面申报」节。要点：存储 `version=2` → 告警且语音正常的真实设备行为在 host 不可观测（`websocket_protocol.cc` 不进 host 构建），本包不设真机轮（plan §7，human 2026-12-12 裁定）；可选实证 = 下次真机轮把设备存储 `version` 改成 2，确认告警出现且语音正常。

## 结论

本包 docs-sync 落点 = 债务条目正文追注 + 两 workstream 簿记（三件，已落）；契约面零改动（NO_CONTRACT_CHANGE，§四 Opus 帧行由并行契约批以机制中立措辞收口）；架构文档四处漂移写入本件「文档同步方案」表、走后续文档追平通道（integrator 对 `docs/architecture.md` 零写权）；`.claude/skills/kidpal-nvs-ops/SKILL.md` 的过时语义记为后续治理面事项。docs-sync 闸在 final r2 绿（见 `verifier-evidence/rounds/r2.json`）。