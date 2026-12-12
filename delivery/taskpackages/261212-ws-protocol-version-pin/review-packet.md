# Review Packet

> TaskPackage `261212-ws-protocol-version-pin` · ② 单包 Lite / riskTier=low / sourceType=maintenance / rigor=lite · workstream 包（`planningImpact: attach-existing`，planningRefs = `delivery/workstreams/tech-debt-reduction/`）。
> 包级 diff 基准 = `0fa86e58aa8bb1acb5364cf47714131bcf9fe47b`（Pod 点火时 HEAD；立包提交 27ad5377 已在历史内）。本件供 supervisor 机械闸复核；本 Packet 不代表 APPROVE，合并门由 supervisor 裁断，integrator 不 merge / 不 push。
> test-scope-final 清单落盘路径（一行）：`delivery/taskpackages/261212-ws-protocol-version-pin/test-scope-final.txt`（final 影响面圈定清单；detect_changes〔per-Pod 图索引 `C-AI-KidPal-pod-m2` 可用，正常圈定，changed_files=17 / seed_symbols=37 / impacted_total=2〕+ TaskPackage `impactedTestsSeed` + 共享 seam grep 圈定 + 安全余量合成，6 件）。

## Change Size

- Files changed（实现面）：4 件修改——`firmware/main/protocols/websocket_protocol.h`（+4/−1）、`websocket_protocol.cc`（+16/−11）、`firmware/main/provisioning/ws_provision.h`（+5/−4）、`ws_provision.cc`（+5/−11）；`firmware/main/test/host_app/main/CMakeLists.txt`（+9）；测试面 2 件新增——冻结验收件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c`（445 行，WPV-A1..A5）与红基线 wrapper `firmware/main/test/acceptance/red-baseline/wpv_red_wrapper.sh`（22 行）。
- Net diff（实现面）：+30/−27；测试面新增 467 行；簿记面 append-only（workstream `progress.md` +9 / `task_plan.md` +1、债务条目 `ARQ-260906` 正文追注 +2）；包目录制品另计（`taskpackage.json` 回填 acceptance 对象形态与 `mutationEvidence`、`verifier-evidence/**`、`verify-runs.jsonl`、`pod-events.jsonl`、`test-scope-final.txt`、`docs-delta.md`、本件、`current/` 投影）。
- Scope：仅 `firmware/main/protocols` / `firmware/main/provisioning` / 冻结验收与 host_app 登记 + 簿记面。零 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`.claude/**`、`server/**`、`firmware/ota.cc`、`firmware/sdkconfig` diff。
- Split recommendation：none（单包 7 文件、同一读侧钉常量语义的内聚小簇；不拆）。

## Verification Evidence

- **final r2 承重事实**：`verifier-evidence/rounds/r2.json`（artifactType=verifier-round-fact、phase=final、round=2、invocationId `fb379825-5f0e-440d-9c50-054ae569b4d1`、`ok:true`、observedGateExit=0，2026-12-12T08:41:53–08:42:49Z）。`verifier-evidence-check.mjs --change-id 261212-ws-protocol-version-pin --phase final --round 2 --invocation-id fb379825-…` → **factOk=true**。scoped 轮 = `verifier-evidence/rounds/r1.json`（ok:true）。
- **结构闸（final 十闸全绿）**：taskpackage-required / change-manifest（manifestSize=10，对账面 7 件全在清单内）/ **firmware-build 真编译通过**（venv `idf5.5_py3.10_env` + `idf_run.py build`；日志 = `ws_provision.cc` / `websocket_protocol.cc` / `application.cc` 重编 → `libmain.a` → `xiaozhi.elf` 链接 → `xiaozhi.bin` 生成，全程 0 warning / 0 error）/ contract-lint（仅一条既有 broken-link warning，非本包引入）/ acceptance-coverage（WPV-A1..A5 + WPV-A5 structural）/ mutation-check / docs-sync / security（`securityReviewRequired=false`）/ unit / acceptance。
- **验收（冻结件）**：两条通道在 final 树独立复跑——① 通道 1 独立 gcc（`wpv_red_wrapper.sh`）：`COMPILE_EXIT=0`、**5 Tests / 0 Failures / RUN_EXIT=0**；② host 全量 ELF（`host_infra_test.elf` 从仓根实跑）：**352 Tests / 3 Failures / 0 Ignored**（exit 3），WPV-A1..A5 逐条 PASS；3 红恰为既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1(:522) / AB-A2(:608) / AB-A4(:754)，零其它红；`boot_auto_connect` 既有锚保持绿（其在 `websocket_protocol.cc` 的 `Settings settings("websocket", false);` 断言 :825-828 逐字保留）。
- **final 两闸执行口径**：acceptance 闸 = oracle-pass（scope 内 6 件 firmware 验收文件结构对账通过）；unit 闸 = `executor-skipped`（scope 内 0 条可跑——unit 收集面是 `firmware/*.test.c`，本包零 diff；固件 host 真跑由同一 ELF 全量覆盖，见上）。scope-file 路径随两闸 stdout 的 `scopeFile` 字段进入 r2 fact 元数据。
- **变异检查**：`mutationRequired=true`，A1–A4 各单点变异实跑转红并立即还原（A1 还原 `int version_ = 1;`、A2 放回 `version_ = version;` 覆写、A3 请求头改 `std::to_string(1)`、A4 写回 `SetInt("version", 1)`；每条只翻红对应断言、复原后通道 1 复跑 5/0），已写入 `taskpackage.json.mutationEvidence`；WPV-A5 为套件级自检（kind:structural），非逐 AC 变异对象。
- **Docs sync**：pass；结论与逐条方案见 `docs-delta.md`——契约面净影响为零（NO_CONTRACT_CHANGE；§四 Opus 帧行由并行契约批 `261212-arch-review-contract-wording-calibration` 以机制中立措辞收口、已合 main `172e956b`，契约不进文档追平批）；`docs/architecture.md` 四处漂移走后续文档追平通道；workstream 两件与债务条目追注已由 integrator 落盘（债务 status 未翻、归主线程）。

## Simplicity Debt

| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| — | 本包实现面与验收件 grep `minimal:` 标记 = 0（6 文件计数全 0） | — | no-trigger |

## Findings

| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | Maintainability | v2/v3 帧分支保留但不再可达：`if (kProtocolVersion == 2)` / `== 3` 是常量比较、恒假，编译器不报 warning 但分支成为死代码。属 human 2026-12-12 明确裁定「v2/v3 旧分支保留、本包不删」（plan §2.3 / §7），删除约 60 行应另起清理包，不在本条处理。 | changed-code hunks `SendAudio` / `OpenAudioChannel::OnData` 的 `kProtocolVersion == 2/3` 比较；human 裁定逐字见 plan.md §0。 | 无需动作；后续如清理 v2/v3 帧分支另起小包并同批重锚本节验收。 |
| NIT | judgement-call | Operability | 告警判据用 `stored_version != 0 && stored_version != kProtocolVersion`——沿用 `GetInt` 非零语义（0 = 未设置）。若设备存储里 version 是不合法类型（如 u8 `0x14` 之外的编码），`nvs_get_i32` 读回 0 → 不告警。这正是 2026-09 事故的 NVS 类型坑在「告警可见性」上的残余：行为已正确（恒用版本 1），只是没有告警。 | changed-code hunk `OpenAudioChannel` 的 `int stored_version = settings.GetInt("version");`；heuristic = 既有 `Settings::GetInt` 类型语义（`kidpal-nvs-ops` skill :23 记载）。 | 无需动作——告警是附加可观测性、不是正确性前提；skill 语义更新列在 docs-delta ④ 后续治理面事项。 |
| NIT | judgement-call | Maintainability | `websocket_protocol.cc` 的告警段保留 `Settings settings("websocket", false);` 一行只为读 `version` 判据；`url` / `token` 同由该 settings 读取，故该行本就是建连必需，非本包新增负担。记录以免后续读者误以为它是遗留物。 | changed-code hunk `OpenAudioChannel` 开头三行；`boot_auto_connect.acceptance.c:825-828` 逐字断言该行存在（must-stay-green 种子）。 | 无需动作。 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review

1. **Correctness**：读侧协议版本从「NVS 非零即覆写」改为 `static constexpr int kProtocolVersion = 1`，`OpenAudioChannel` 不再有把存储值赋回版本的形态；存储值非 0 且非 1 时 `ESP_LOGW` 说明已忽略、照常用版本 1 建连——与 plan §2.1 / §2.4 逐条一致：存储 0/1 行为零变化，其它值从「全帧丢弃无声」变为「正常出声 + 一条告警」。`Protocol-Version` 请求头与 hello `version` 字段均引用常量（值恒 1，wire 形状零变化）；v2/v3 分支逻辑逐行未动、仅 `version_` → `kProtocolVersion` 标识符改名（plan §2.1 明定），`bp2->version = htons(kProtocolVersion)` 等封包字节不变。`WsProvision::Provision` 删 version 形参/写入，签名唯一调用面为零（全仓 grep 仅有定义与声明），删除安全。
2. **Test quality**：WPV-A1..A5 为源码结构锚（`websocket_protocol.cc` 不进 host 构建，plan §4 已申报），A2 用函数区切片（签名 → `GetHelloMessage`）+ 三向断言（零覆写形态 / 保留存储读 / `ESP_LOGW` 标记）代理「覆写已删且加告警」；A3 用两条语句切片钉常量引用；A5 以「不存在的串零命中 + 已知文件可读」防假绿。判别力由 A1–A4 单点变异实跑转红证明；A2 的等价假设（覆写语义只能以「读到值赋回版本」形态出现）已在冻结件头注释显式申报。弱于行为断言处已在头注释列明（不钉告警文案、不钉 `std::to_string` 形态），属本包纯结构收敛的合理承载。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff；线上格式（裸 Opus 帧 / 请求头 / hello 字段）零变化，`crossEnd.exempt` 成立；`server/**` 零 diff（front 仍按 `_ALLOWED_HEADERS` 透传 `protocol-version`，值恒 1，行为不变）；未新增依赖、未跨层调用、无本地类型绕过契约；`firmware/sdkconfig`、`ota.cc` 零 diff（真编译后也未弄脏 sdkconfig，`git status` 复核）。
4. **Operability/security**：新增告警走既有 `ESP_LOGW(TAG, ...)` 通道，内容说明存储值与钉定值、不包含 token；新增注释与日志无独立 `auth` 字样（合并闸安全轴扫描前提，plan §2.1 明示）；无 secret / 出网 / 权限 / 输入面变更（`securityReviewRequired=false`）。写入面收敛后，任何历史写入路径（含保留的 `ota.cc` 激活应答）最多触发告警、不再改变行为，运维侧语义单一。
5. **Maintainability/simplicity**：改动局部——常量替代成员、一段覆写换一段告警、一个未用形参删除；没有为未来用例抽象。deletion test = 删掉 `kProtocolVersion` 改回成员则 A1/A3 立刻红、语义退回可漂移状态，常量是该语义的单一载体，非空壳。v2/v3 死分支是本包有意保留的既有状态（human 裁定），已登记 NIT 供后续清理包。
- 附带观察：`application.cc` 的 5 处 `protocol_->OpenAudioChannel()` 调用点全部经基类虚接口，本包未改其契约与行为（图索引 inbound 对 `OpenAudioChannel` 解析为 0 callers 属虚分派未解析，非「无调用方」；实读 application.cc :805/:1247/:1306/:1456/:1787 五处调用均在，行为不变）。

## 覆盖对账（acceptance WPV-A1..A5 + exitCriteria WPV-X1..X4）

| ID | 要求 | 承载 | 结果 |
|---|---|---|---|
| WPV-A1 | 头文件含具名常量 `kProtocolVersion = 1`，不再含 `int version_ = 1;` | 冻结件 TEST 1（两 needle） | **PASS**（通道 1 + host ELF 双跑） |
| WPV-A2 | `OpenAudioChannel` 区零覆写形态 + 含「非 1 已忽略」告警标记 | 冻结件 TEST 2（区切片四向） | **PASS** |
| WPV-A3 | `Protocol-Version` 请求头与 hello `version` 字段均引用 `kProtocolVersion` | 冻结件 TEST 3（两语句切片） | **PASS** |
| WPV-A4 | `ws_provision.cc` 不含 `SetInt("version"` | 冻结件 TEST 4（全文计数 0） | **PASS** |
| WPV-A5 | 扫描器自检：不存在串零命中 | 冻结件 TEST 5（套件级防假绿） | **PASS** |
| WPV-X1 | A1..A5 全绿；host 零新增红（仅 3 条存量锚）；`boot_auto_connect` 保持绿 | host ELF 全量 352/3，3 红 = AB-A1/A2/A4；boot_auto_connect 无 FAIL | **PASS** |
| WPV-X2 | firmware 真编译通过、零新增 warning | final `firmware-build` 真编译，`xiaozhi.bin` 生成，0 warning / 0 error | **PASS** |
| WPV-X3 | 非证据 diff ⊆ changeManifest；ota.cc / v2-v3 分支 / sdkconfig / server / contracts / architecture / .claude 零改动 | `git diff HEAD --stat` 复核（见下） | **PASS** |
| WPV-X4 | docs-delta「文档同步方案」写明 architecture 四处；workstream 簿记与债务追注由 integrator 落 | `docs-delta.md` ④ / workstream 两件 / `ARQ-260906` 正文追注 | **PASS** |

**WPV-X3 明细核对**：实际非证据 diff = `websocket_protocol.{h,cc}`、`ws_provision.{h,cc}`、`ws_protocol_version_pinned.acceptance.c`（新）、`wpv_red_wrapper.sh`（新）、`host_app/main/CMakeLists.txt`、workstream 两件、债务条目——全部在 changeManifest（10 条）内；`firmware/main/ota.cc`、`firmware/sdkconfig`、`server/**`、`docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`、`.claude/**` 的 `git diff HEAD` 为空。**v2/v3 帧分支**：`SendAudio` 与 `OnData` 的 v2/v3 分支逻辑逐行未变，diff 仅含 `version_` → `kProtocolVersion` 的标识符改名（与 plan §2.1「7 处引用随常量改名」逐条对上）；若按「分支逻辑零改动」口径 = PASS。

## demo 对账（workstream 包必填）

- **demo 证据（本包形态）**：① 通道 1 独立 run（源码结构扫描，不链接被测实现）= **5 Tests / 0 Failures / exit 0**（integrator 在 final 树复跑确认，`COMPILE_EXIT=0`）；② 通道 2 全量 host 套件 = **352 Tests / 3 Failures / 0 Ignored**（3 红仅 `p1_auxbar_style` AB-A1/A2/A4 存量美术锚，零新增红）；③ 固件真编译 = **0 warning / 0 error，`xiaozhi.bin` 生成**（final `firmware-build` 闸）。
- **一致性结论**：**实现达标**。story 承诺「协议版本固定为 1，存储里存了别的值时给出告警并照常工作」——A1/A3 钉「版本恒为常量 1 且请求头 / hello 均引用它」、A2 钉「覆写路径不在、告警在、存储读作为判据保留」、A4 钉「配网不再写 version」，四条结构锚与设计口径一致；固件真编译证明常量形态在目标工具链成立（`static constexpr` 成员 + `std::to_string` / `cJSON_AddNumberToObject` 消费均合法）。demo 三件证据与 plan §2 设计无偏差。

## 未覆盖面申报（对照 acceptance[] + 引用契约条目 + 债务条目 / roadmap 效果段逐条列）

| 来源 | 本次无验收断言 / 未跑的设计性质 | 现状 | 去向 |
|---|---|---|---|
| 债务条目 ARQ-260906 效果段 + plan §2.4（**关键一条**） | 「存储 `version=2` → 设备告警且语音正常」的**真实设备行为**（含 `ESP_LOGW` 实际出现在 kplog、音频正常出声） | host 不可观测——`websocket_protocol.cc` 不进 host 构建，本包验收为源码结构锚；本包按 human 裁定**不设真机轮**（plan §0 / §7） | 留作可选真机轮（下次 human 持板时把设备存储 `version` 改 2，确认告警 `ignoring stored websocket protocol version` 出现且语音正常）；非合并前提 |
| `acceptance[]` WPV-A2 | 告警**文案**内容（只说「已忽略」而未钉具体字符串） | 冻结件只钉 `ESP_LOGW` 标记，不钉文案（文案属实现自由，plan §4 明示） | 无需动作；真机轮（如做）可肉眼核对文案可读性 |
| `acceptance[]` WPV-A3 | `Protocol-Version` 实际线缆值（服务端收到的 header 字符串） | 结构锚证明语句引用常量；wire 形状零变化由「常量 = 1」直接推出 | 无需动作；服务端本就只透传、不校验版本值（plan §1） |
| `contractRefs` = `docs/contracts/interface-contract.md` | 本包契约条目 | NO_CONTRACT_CHANGE——无契约验收断言需求；§四 Opus 帧行由并行契约批收口 | 无需动作（形状要求指针，已核对） |
| `exitCriteria` WPV-X4 / `docs/architecture.md` 四处 | 架构文档四处表述的实际改写 | 本包对 spec 面零写权；方案已逐条写入 `docs-delta.md` | 走后续文档追平通道（architect 照方案改，一次独立评审） |
| `.claude/skills/kidpal-nvs-ops/SKILL.md` | 治理面 skill 的 version 语义更新 | 本包对 `.claude/**` 零写权 | 后续 `/gov-change` 事项（`docs-delta.md` ④ 已列） |
| v2/v3 帧分支 | 死分支的行为（不可达） | human 裁定保留、本包不改（plan §2.3 / §7） | 后续可另起清理小包，非本包缺口 |

**结论**：除上述已申报项外，**无其它缺口（其余 = none）**——acceptance[] 五条与 exitCriteria 四条全部有承载或已申报去向；契约条目无需断言；债务效果段的设备侧半句是唯一「设计有、本次不验」项，已显式申报并归可选真机轮。

## Residual Risk

- **Known limitation**：存储 `version=2` → 告警且语音正常的真实设备行为在 host 不可观测（同上表关键一条），本包不设真机轮；告警文案未钉（只钉级别标记）；v2/v3 死分支保留（有意）。
- **Known limitation**：设备存储里若 `version` 类型不合法（非 i32），`GetInt` 读回 0 → 不触发告警；行为仍正确（恒用版本 1），只是少一条可观测性。与 2026-09 事故的 NVS 类型坑同族，已列 NIT。
- **Follow-up recommended**：① 合并后主线程把 `ARQ-260906-protocol-version-pinned-constant` 由 `deferred` 翻 `closed`（本包不翻转）；② `docs/architecture.md` 四处走文档追平通道；③ `.claude/skills/kidpal-nvs-ops/SKILL.md` 走后续 `/gov-change`；④（可选）下次真机轮做存储 `version=2` 实证。
- **Human decision needed**：本合并门无新增人类裁决项（riskTier=low；真机轮已由 human 2026-12-12 裁定不设为合并条件）。`decisionCoverage` 字段不在本包（sourceType=maintenance），无 `landsIn: dropped` + `reason: risk-accepted*` 条目需要列出。
- **回滚方式**：单 commit 反转（`git revert <pod-commit>`）即恢复「存储 version 覆写」旧行为；实现面无数据迁移、无 wire 改动，回滚零兼容成本。