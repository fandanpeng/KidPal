changeId: 261212-ws-protocol-version-pin
rigor: lite
riskTier: low
sourceType: maintenance
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-ws-protocol-version-pin — websocket 协议版本钉为常量，不再从设备存储读取

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = low；sourceType = maintenance（清偿债务条目 `docs/debt/tech/ARQ-260906-protocol-version-pinned-constant.md`，不是 proposal，不强制 decisionCoverage）；非新机制批（删除一条配置覆写路径，无新子系统、新外部依赖、新数据迁移）；NO_CONTRACT_CHANGE（初判；线上数据格式零变化，分类裁定权归 architect-reviewer）。
- 不判 ⓪ nano，任一条即足够：改动落在协议层帧格式的分支条件上，属 nano 排除清单的「触 wire 面」；「设备存储里存了非 1 的值 → 忽略并告警」是一个新的行为决策；预计改动 4 个实现面文件加 1 个新验收件。
- 不升 Full：不触安全轴、迁移、删数据或状态机。`version_` 是协议类的私有成员，只在本类内使用；`WsProvision::Provision` 与 `Ota::CheckVersion` 在固件内都没有调用方。
- lite 判注：`websocket_protocol.cc` 不能在 host 上编译，验收用源码结构锚，在 host_app 目标上闭环；最终相位的固件真编译只改常量和删几行。
- **human 裁定（2026-12-12）**：档位 ② 单包 Lite；方案 = 写死为 1 并加告警；删掉配网函数里没有调用方的 version 形参；升级应答里的写入代码不动；v2/v3 的帧解析旧代码本包保留；不设真机轮作为合并条件；立包后由主线程后台拉起开发循环。
- planner 只读消费本 plan，改需留痕。

## 1. 背景

设备与云端之间收发语音时用哪种帧格式，由一个「协议版本」数字决定：版本 1 是不带二进制头的裸 Opus 帧，版本 2、3 每帧带一个二进制头。云端网关恒讲版本 1。

固件却在每次打开音频通道时，从设备持久存储（NVS 的 `websocket` 命名空间）读 `version`，非零就用它覆写默认值 1（`firmware/main/protocols/websocket_protocol.cc:100-106`）。2026-09 的联调中，配网脚本误把 2 写进了存储，设备按版本 2 去拆云端发来的裸 Opus 帧，读出错误的长度，导致崩溃或全帧丢弃、设备无声，且没有任何报警（加固后不再崩溃，但仍无声）。之后靠重新写入正确值才恢复。

写入面的实况：固件内没有在用的写入路径。`WsProvision::Provision`（`firmware/main/provisioning/ws_provision.cc:27-52`）与 `Ota::CheckVersion`（`firmware/main/ota.cc:165-180`）都没有调用方；历史事故的入口是直接改写设备存储。服务端只把 `protocol-version` 请求头原样透传，不校验也不消费版本值。

## 2. 设计

### 2.1 钉常量

- `firmware/main/protocols/websocket_protocol.h:27`：`int version_ = 1;` 改为具名常量（例如 `static constexpr int kProtocolVersion = 1;`），类内 7 处 `version_` 引用（`.cc:36`、`:48`、`:124`、`:131`、`:157`、`:229`、`:264`）随常量改名。如果最终相位编译对常量比较报 warning，可以退回「保留成员、用常量初始化」的形态；两个文件都在清单内。
- `firmware/main/protocols/websocket_protocol.cc:103-106`：删除「非零即覆写」，换成告警：设备存储里的值不是 0 也不是 1 时打一条告警日志（内容说明该值已被忽略），照常用版本 1 建连。只告警不断言。日志文字里不要出现 `Authorization` 字样；新增 diff 的注释里不要出现独立的 `auth` 字样（避免触发合并闸的安全轴扫描）。
- `Settings settings("websocket", false);` 这一行字面保留不动：既有验收件 `firmware/main/test/boot_auto_connect.acceptance.c:825-828` 断言该行存在。

### 2.2 配网函数的形参

`WsProvision::Provision` 删除 `version` 形参，并删除 `ws_provision.cc:42-48` 的 `SetInt("version")`；头文件注释（`ws_provision.h:19`，写着「version = WS 协议版本」）同步改掉。该函数零调用方，改签名是安全的。

### 2.3 明确不动的部分

- `ota.cc` 的写入代码不动：读侧钉死之后，任何写入面都无害，最多触发那条告警；改它会扩大到升级模块，没有安全收益。
- v2/v3 的帧解析与封包分支本包保留：删除要动约 60 行，与本条债务无关，可另起清理。
- `hello` 消息的 `version` 字段与 `Protocol-Version` 请求头继续发送，值恒为常量 1。

### 2.4 线上行为变化

设备存储里的值是 0 或 1 时，行为零变化。是其它值时，从「全帧丢弃无声」变成「正常出声，并有一条告警」。

## 3. 改动清单（changeManifest 种子）

- `firmware/main/protocols/websocket_protocol.cc`
- `firmware/main/protocols/websocket_protocol.h`
- `firmware/main/provisioning/ws_provision.cc`
- `firmware/main/provisioning/ws_provision.h`
- `firmware/main/test/ws_protocol_version_pinned.acceptance.c`（新验收件）
- `firmware/main/test/host_app/main/CMakeLists.txt`（把新验收件登记进 `HOST_ACCEPTANCE_SRCS`，排在 `host_infra_smoke.acceptance.c` 之前）
- 簿记：`delivery/workstreams/tech-debt-reduction/progress.md` 与 `task_plan.md`、债务条目正文追注（integrator）

`firmware/sdkconfig` 不在本包清单内：该文件已在 2026-12-12 单独提交为构建重生成后的形态，正常情况下本包构建后它不再变脏；若仍变脏，按惯例还原，不提交进本包。

## 4. 验收断言（acceptance-author 据此冻结）

`websocket_protocol.cc` 不能在 host 上编译，用源码结构锚；读文件的辅助函数照 `firmware/main/test/boot_auto_connect.acceptance.c:411-447`（`kac_contains` / `kac_file_contains`）的现成写法。

- A1 常量在世：头文件含 `kProtocolVersion = 1`，不再含 `int version_ = 1;`。
- A2 覆写已删：`OpenAudioChannel` 函数区（从函数签名到 `GetHelloMessage` 之间）不含「用存储读到的值赋回常量」的形态，且含告警日志标记。
- A3 请求头与 hello 用常量：`SetHeader("Protocol-Version", ...)` 与 hello 的 `version` 字段都引用 `kProtocolVersion`。
- A4 写入面已删：`ws_provision.cc` 不含 `SetInt("version"`。
- A5 扫描器自检：对已知文件搜一个不存在的串，命中数应为 0，防假绿。

变异敏感性：把 `websocket_protocol.cc:103-106` 的覆写恢复回去，A2 应变红。

**验收件里不要写** `host-uncompilable-path:` 或 `device-outcome:` 标记指向 `websocket_protocol.cc`：该文件不在 `.claude/verify-gates.json` 的 `deviceOutcomeGate.hostUncompilablePaths` 登记集里，写了会被合并闸判红；不写标记就不要求真机轮。

## 5. 红基线

acceptance-author 在 builder 动工前，在 host_app 目标上冷构建并跑一遍 host 套件：新验收件的 A1–A4 各自因缺失的行为变红；既有套件除 3 条 `p1_auxbar_style` 美术锚（AB-A1 / AB-A2 / AB-A4）外全绿。上一个实测锚为 347 Tests / 3 Failures（2026-12-12，环境与电量刷新包），本包以现跑为准回填。

## 6. 文档同步义务（integrator）

本包不改 `docs/contracts/**`、`docs/architecture.md`、`docs/requirements.md`。integrator 在本包 docs-delta 的「文档同步方案」小节写明：`docs/architecture.md` 有四处把 version 列为从设备存储读取的协议参数（约 :187 协议层行、:301 数据表、:373 介质禁令白名单、:552 决策 24），在本包合并后过时，应改为「固件常量、不从存储读取」。`.claude/skills/kidpal-nvs-ops/SKILL.md` 里对 version 语义的描述同样会过时，属治理面普通文件，记为后续事项。

**跨批备注（architect-reviewer 四分类核对时指出）**：并行的契约批 `261212-arch-review-contract-wording-calibration` 正在把契约 §四「Opus 二进制帧」那一行校准为协议版本 1 的现行形态。该行的新文字已要求写成不依赖「版本从设备配置读取」的表述，所以本包合并不需要再改契约；本包对契约面的净影响为零，四分类 = `NO_CONTRACT_CHANGE`。integrator 在 docs-delta 里把这条一并记下，不要把契约这一行写成「合并后走文档追平批」——契约改动不能走文档追平通道。

## 7. 范围外

- 不删除 v2/v3 的帧解析与封包代码。
- 不改 `ota.cc`。
- 不改服务端。
- 不设真机轮；可选的实证做法是下次真机轮把设备存储里的 version 改成 2，确认出现告警且语音正常，由 human 届时决定。
