---
id: ARQ-260906-protocol-version-pinned-constant
title: websocket 协议 version 是可漂移的 NVS 数据键，但方向 B 网关恒讲 version=1——它该是代码钉死的常量（或配网写入面强校验），不是能被刷错/刷漂移的运维数据
domain: tech
status: closed
severity: SHOULD
owner: architect（定方向）+
trigger: 下个动 websocket_protocol/ws_provision 的包 / 下次架构治理批
opened: 2026-09-06
closed: 2026-12-12
closedBy: "261212-ws-protocol-version-pin（tech-debt-reduction W4 项 15）"
paths: []
source: 260903-device-ws-switch 联调实测（2026-09-06，pod-retro「卡点」节）
---

**2026-12-12 追注（仓内已清偿，status 翻转归主线程）**：本条目由 `261212-ws-protocol-version-pin`（② 单包 Lite / low / maintenance，human 裁定「写死为 1 并加告警、删配网函数的 version 形参、ota.cc 不动、v2/v3 旧分支保留、不设真机轮」）清偿。落地形态：① 读侧钉常量——`websocket_protocol.h` 的 `int version_ = 1;` 改为 `static constexpr int kProtocolVersion = 1`，`OpenAudioChannel` 删除「存储非零即覆写」路径，改为「存储值非 0 且非 1 时 `ESP_LOGW` 说明已忽略、照常用版本 1 建连」（`Protocol-Version` 请求头与 hello `version` 字段均引用该常量）；② 写入面删一半——`WsProvision::Provision` 删 `version` 形参与 `SetInt("version")`（函数零调用方），`ota.cc` 激活应答的写入面按裁定保留（读侧钉死后任何写入最多触发告警、无害）；③ v2/v3 帧分支保留但不再可达。线上行为：存储 0/1 零变化；其它值从「全帧丢弃无声」变为「正常出声 + 一条告警」。验证 = 冻结件 WPV-A1..A5 5/5 绿（host runner 实跑）+ 全量 host 套件 352/3（3 红 = `p1_auxbar_style` AB-A1/A2/A4 存量美术锚）+ firmware 真编译 0 warning / 0 error（`xiaozhi.bin` 生成）；integrator final r2 十闸绿、`factOk=true`。证据指针 = `delivery/taskpackages/261212-ws-protocol-version-pin/{review-packet.md,docs-delta.md,verifier-evidence/rounds/r2.json}`。**status 维持 `deferred`，合并后由主线程翻 `closed`**；可选真机实证（存储 `version=2` → 告警且语音正常）归下次真机轮由 human 决定。

**证据**（260903-device-ws-switch 联调实测，2026-09-05/06）：早前 NVS CSV 误写 version=2，设备按 v2 二进制头去解官方服务端 0.9.6 在 ws 腿上发的**裸 opus**（v2 头只走 MQTT 网关）→ 垃圾 payload_size →（固件加固前）`bad_alloc` 崩溃、（加固后）全帧丢弃无声；真值 version=1 由后续一次刷写落进去才恢复。**影响面**：任何一次配网/NVS 写入把 version 写成非 1 即全链无声或崩溃，且无门报警；`websocket_protocol.cc` 默认 1、仅 NVS 非零才覆写，等于把「正确性」押在一个可被写错的运行时键上。**建议改动**（候选，交 review，不自批）：① 固件侧把方向 B 的 version 钉为常量（1）、删掉 NVS 覆写路径；② 或配网写入面（`ws_provision.Provision`）对 version 强制只接受 1；③ 保留可配但加启动断言/高声日志报警。涉及 `firmware/main/protocols/websocket_protocol.cc` + `firmware/main/provisioning/ws_provision.*`，属自有实现面设计变更，交 dev-loop 包承接。**riskTier: low**。owner=architect（定方向）+ dev-loop（落地）。

**闭账（2026-12-12，主线程，tech-debt-reduction W4 项 15）**：采纳候选 ① 并加告警。实现包 `261212-ws-protocol-version-pin`（② 单包 Lite / low）已合并本地 main（合并提交 `21942068`）：固件把协议版本钉为常量 `kProtocolVersion = 1`，不再用设备存储里的 `version` 覆写；存储值不是 0 也不是 1 时打一条告警并照常用版本 1 建连；配网函数 `WsProvision::Provision` 删除了没有调用方的 `version` 形参与写入。按 human 2026-12-12 的裁定，升级应答里的写入代码不动（读侧钉死后无害，最多触发告警），v2/v3 的帧解析旧代码保留。验收件 `firmware/main/test/ws_protocol_version_pinned.acceptance.c`（WPV-A1..A5）全绿，既有 host 套件 352 条通过、仅剩 3 条已知存量红，固件真编译零警告。没有安排真机轮（human 裁定不作为合并条件）。合并后的文档同步（`docs/architecture.md` 四处把 version 列为设备存储读取参数的表述）另走文档追平通道；`.claude/skills/kidpal-nvs-ops/SKILL.md` 里对 version 语义的描述属治理面，另行处理。
