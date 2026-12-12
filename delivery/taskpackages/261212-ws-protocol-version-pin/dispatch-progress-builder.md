# 进度快照 — 261212-ws-protocol-version-pin / builder

> 自包含进度记录（Write 覆盖式）。不载 tokens / gates / rounds / verdict。

## 已完成段落

1. 输入面读取：input-brief.md（①/④/⑥）、plan.md（§2 设计 / §3 改动清单 / §5 红基线）、
   冻结验收件 `ws_protocol_version_pinned.acceptance.c`（照确切 needle 实现）、
   被改源 `websocket_protocol.{h,cc}` / `ws_provision.{h,cc}`、既有锚
   `boot_auto_connect.acceptance.c:825-828`（`Settings settings("websocket", false)` 逐字保留）。
   影响面核对：`WsProvision::Provision` 与 `version_` 均无外部调用方（Grep 全仓，仅本类/本文件内使用）。
2. FIRST ACTION — 登记验收件：在 `firmware/main/test/host_app/main/CMakeLists.txt` 的
   `HOST_ACCEPTANCE_SRCS` 加 `"../../ws_protocol_version_pinned.acceptance.c"`，置于
   `host_infra_smoke.acceptance.c` 之前（登记后新件进入 host runner，非空转假绿）。
3. 实现最小垂直切片（严格照 plan §2）：
   - `websocket_protocol.h`：`int version_ = 1;` → `static constexpr int kProtocolVersion = 1;`。
   - `websocket_protocol.cc`：类内 7 处 `version_` 引用（含 v2/v3 分支与日志）改名 kProtocolVersion；
     删除「非零即覆写」（原 :103-106），保留 `Settings settings("websocket", false);` 逐字不动，
     改读 `settings.GetInt("version")` 为告警判据——存储值非 0 且非 kProtocolVersion 时打
     `ESP_LOGW` 说明已忽略，照常用 kProtocolVersion 建连。OpenAudioChannel 区零覆写形态。
   - `Protocol-Version` 请求头与 hello `version` 字段均改用 kProtocolVersion（A3）。
   - `ws_provision.{h,cc}`：`Provision` 删除 `version` 形参与 `SetInt("version")` 写入块，
     头文件注释同步（该函数零调用方）。
4. 通道 1（新件独立 gcc）：实跑 5 Tests / 0 Failures（A1–A5 全绿）。
5. 通道 2（host 冷构建 + 全量跑）：登记后实跑 352 Tests / 3 Failures / 0 Ignored；
   3 红恰为存量 p1_auxbar_style AB-A1 / AB-A2 / AB-A4，零其它红；WPV-A1..A5 在 runner 内全 PASS；
   boot_auto_connect 既有锚保持绿。
6. 固件真编译（WPV-X2）：以 ESP-IDF v5.5.1 + xtensa-esp-elf 增量构建 firmware，
   websocket_protocol.cc / ws_provision.cc 重编、xiaozhi.elf 链接、xiaozhi.bin 生成成功；
   force-recompile 两 TU 后全日志 0 warning / 0 error。
7. 变异取证 A1–A4（见下表），每条单点变异 → 仅对应断言翻红 → 立即还原 → 复跑通道1 5/0。

## 变异取证记录（mutationEvidence）

| acceptance | target | mutation | observed | sensitive | turnedRed | restored |
|---|---|---|---|---|---|---|
| WPV-A1 | 头文件具名常量 kProtocolVersion = 1 | 还原为 `int version_ = 1;` | 通道1：仅 WPV-A1 红（「无具名常量 kProtocolVersion = 1」），A2–A5 绿 | true | true | true |
| WPV-A2 | OpenAudioChannel 区零覆写形态 | 区内放回 `version_ = version;`（等效覆写） | 通道1：仅 WPV-A2 红（「区仍含覆写形态 'version_ = version'」），A1/A3/A4/A5 绿 | true | true | true |
| WPV-A3 | Protocol-Version 请求头/hello 引用 kProtocolVersion | 请求头语句改 `std::to_string(1)`（去常量引用） | 通道1：仅 WPV-A3 红（「请求头语句未引用 kProtocolVersion」），A1/A2/A4/A5 绿 | true | true | true |
| WPV-A4 | ws_provision.cc 零 `SetInt("version"` | 写回 `settings.SetInt("version", 1);` | 通道1：仅 WPV-A4 红（「仍含 1 处 'SetInt("version"'」），A1/A2/A3/A5 绿 | true | true | true |

每条复原后复跑通道1 均为 5 Tests / 0 Failures。

## 已落盘文件（实现面，均在 changeManifest 内）

- `firmware/main/protocols/websocket_protocol.h`
- `firmware/main/protocols/websocket_protocol.cc`
- `firmware/main/provisioning/ws_provision.h`
- `firmware/main/provisioning/ws_provision.cc`
- `firmware/main/test/host_app/main/CMakeLists.txt`（登记行）

未触碰：`firmware/main/ota.cc`、v2/v3 帧解析/封包分支（仅改名引用，逻辑保留）、
`firmware/sdkconfig`（构建未弄脏）、`server/**`、`docs/contracts/**`、`docs/**`、`.claude/**`。

## 下一步

交 verifier：跑冻结验收 + 全量 host 套件 + firmware-build 闸；核对实际 diff ⊆ changeManifest。
integrator 负责 docs-delta「文档同步方案」（docs/architecture.md 四处把 version 列为存储读取
参数的表述 + workstream 簿记 + 债务条目追注）。