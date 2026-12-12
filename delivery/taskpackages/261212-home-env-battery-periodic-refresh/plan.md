---
changeId: 261212-home-env-battery-periodic-refresh
rigor: lite
riskTier: medium
sourceType: human-ad-hoc
reviewed-by: architect（/triage-change 比例化 review，2026-12-12；human 触点①确认）
date: 2026-12-12
---

# 261212-home-env-battery-periodic-refresh — 首页温湿度与电量周期刷新 + SHTC3 读后睡眠

## 0. 分流裁决记录

- 五档 = ② 单包 Lite；riskTier = medium；sourceType = human-ad-hoc；非新机制批（没有引入新子系统、
  新外部依赖或新数据迁移：SHTC3 驱动、周期 task、注入缝都是既有件，本包只是把既有传感器接到既有
  周期节拍上；新增的纯逻辑头文件是仓内既有模式，`firmware/main/time_sync.{h,c}` 先例，不是新依赖）。
- 四面探测 = 只触实现面：`docs/requirements.md`（S-F1.1）与 `docs/architecture.md`（传感器表「SHTC3
  仅本地直读上首页」）只规定本地直读上首页，没有规定刷新周期；`docs/contracts/**` 无温湿度条款；
  不涉及 agent 定义或 gate；`docs/debt/**` 与 `delivery/intake/` 无重复条目。不建 spine。
- 不判 nano：爆炸半径达标（`ReadShtc3(` 调用方 1 处、`kidpal_render_node_inject_env(` 调用方 1 处，
  均在板文件内），但本包新增行为决策（刷新周期、失败保留与隐藏阈值、取整规则、CRC 失败即判读失败、
  读后睡眠），需要新的验收断言承载，命中 nano 排除清单「意图需要新行为验收语义承载」。
- 不判 Full：不触契约、迁移、安全轴、状态机；单一 owning 文件簇；一轮 verifier/fixer 可收。
- 不判拆包：单切片，单 Pod。
- sourceType = human-ad-hoc：human 使用中提出的一次性任务，没有上游 proposal，也没有被冻结断言过的
  行为发生倒退（spec 从未规定刷新周期），不是 regression，也不是 proposal。
- lite 判注：CRC 校验、换算与取整、失败计数策略是零芯片依赖的 C 逻辑，host 验收可在 host_app
  target 闭环。**快路径不适用、按 full 环境备**：板文件是设备专有编译单元，host_app target 盖不住
  它的编译缝，final 相位的 firmware-build 照常执行。
- human 触点① 裁定（2026-12-12）：① 档位 ② 单包 Lite；② 温湿度读失败时保留上次值，连续 3 次
  失败后隐藏，之后读成功即恢复；③ SHTC3 读后睡眠一并处理；④ 首页电量周期刷新并入本包。
- planner 只读消费本 plan，改需留痕。

## 1. 背景

首页辅助条显示的温湿度与电量都来自板载传感器的真实读数，但两者都只在开机时读取并注入一次。
`ReadShtc3(` 全仓只有板文件 `firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc`
一个调用点（`InitializeSensors()` 内），`kidpal_render_node_inject_env(` 与
`kidpal_render_node_inject_battery(` 也各只有板文件内一个调用点（构造函数的开机装配点），没有任何
周期重读。显示值因此冻结在开机那一刻。

chrome 状态栏的电池段此前已摘除（`firmware/main/display/lvgl_display/lvgl_display.cc` 内注释说明
电量显示归 `home_p1`），首页是唯一的电量显示面；开机读失败时首页会一直显示保守默认的 100%。

历史串口日志里开机温湿度读数为 23.6–27.4 °C、湿度 28–37%，说明传感器工作正常；human 感知的
偏差来自「不刷新」，而不是数据源造假。

## 2. 建什么

1. **温湿度周期刷新**：每分钟重读 SHTC3 并重新注入，首页随环境更新。
2. **电量周期刷新**：每分钟重读电量与充电态并重新注入，首页不再停在开机快照。
3. **SHTC3 读后睡眠**：每次读完让传感器进入睡眠，下次读之前再唤醒，降低待机功耗。
4. **CRC 校验**：补上 `ReadShtc3` 两个 CRC 字节的校验，校验不过按读失败处理。
5. **取整统一**：温度与湿度统一四舍五入到最近整数，负数同样正确。
6. **注释纠正与延时裕量**：修正 `ReadShtc3` 注释里的命令字（写的是 0x7852，代码实际发 0x7866，
   代码正确），测量等待从 12 ms 加大到 20 ms。

## 3. 方案

### 3.1 接入点与周期

接入点 = `TimeSyncPeriodicLoop()` 循环体内、紧跟 `ReinjectRtcTime();` 之后；周期 = 复用该循环的
分钟节拍（60 秒）；不新建 task、不新建定时器、不动渲染层。

- 该 task（`ts_periodic`，栈 4096，优先级 1）本来就是为承载阻塞式 I2C 事务而设的。
- 两种刷新都必须排在 `ReinjectRtcTime();` 之后：RTC 重注入有时序含义（边界后约 2 秒），而一次
  SHTC3 读最少占约 12.5 ms，失败时最坏约 600 ms（三步各 200 ms 超时），排在其后就不会推迟时间注入。
- 注入方式照搬 `ReinjectRtcTime()` 先例：周期 task 里读传感器，再经
  `Application::GetInstance().Schedule([...]{ ... })` 按值捕获派回主循环 task。开机注入发生在主
  task，且周期 task 在其后才创建，渲染态的写点始终只在主循环 task，没有跨任务竞争。
- 渲染层零改动：`kidpal_render_node_tick()` 每秒把当前注入值组装进 `hp1_state_t` 重渲首页。
- 首个周期读数发生在开机后第一个分钟边界加 2 秒，最坏约 62 秒。

### 3.2 新增纯逻辑模块

新建 `firmware/main/env_sensor.h` 与 `firmware/main/env_sensor.c`：C linkage、零芯片依赖、
零 ESP-IDF include，与 `time_sync.{h,c}` 同一纪律，host_app 与设备树同源。建议函数（签名可由
acceptance-author 与 builder 微调，语义不变；这些名字在仓内无占用）：

- `int kidpal_env_crc8(const uint8_t *data, int len)`：Sensirion CRC-8，多项式 0x31、初值 0xFF
  （待 builder 对手册核对）。
- `int kidpal_env_decode(const uint8_t rx[6], int *temp_c, int *rh_pct)`：先校验 `rx[2]`（覆盖
  `rx[0..1]`）与 `rx[5]`（覆盖 `rx[3..4]`），再按 `-45 + 175 * raw / 65535` 与 `100 * raw / 65535`
  换算并四舍五入到最近整数；温度超出 -40..60 或湿度超出 0..100 时返回失败。成功返回 1，任一校验
  不过返回 0。
- `int kidpal_env_fail_step(int prev_failures, int read_ok)`：读成功归零，读失败加一并封顶。
- `int kidpal_env_stale(int consecutive_failures)`：连续失败达到 3 返回 1，表示应隐藏。

### 3.3 板文件改动

文件：`firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc`。

**`ReadShtc3`**

- 测量等待 `esp_rom_delay_us` 从 12000 改为 20000（现状注释写的「约 4.5 ms」是低功耗模式的测量
  时长，而 0x7866 是正常功耗模式；正常功耗模式的测量时长典型值与最大值待 builder 对手册核对）。
- 读回成功后先发睡眠命令（0xB098，待 builder 对手册核对），再调用 `kidpal_env_decode` 完成校验
  与换算；删除 `static_cast<int>(tc)` 与 `static_cast<int>(rh + 0.5f)` 两处。
- CRC 不符时返回失败，但不调用 `RecoverI2cBus()`（总线此时是健康的）。
- 睡眠命令发送失败不否定本次测量：数据已经取到，读结果照常有效；发送失败时打 warn 并调用
  `RecoverI2cBus()` 保持总线干净。
- 三条 I2C 失败路径（唤醒失败、测量命令失败、读回失败）行为不变，不发睡眠命令（此时总线状态不明）。
- 唤醒步骤不用改：函数第一步就是强制唤醒（0x3517），对周期读同样成立；唤醒后的等待是 250 µs
  （手册唤醒恢复时间上限 240 µs，待核对）。
- 修正注释里的 0x7852 与「约 4.5 ms」。

**新增私有成员函数 `RefreshEnv()`**

- 调用 `ReadShtc3`；成功时失败计数归零并更新 `s_env_ok / s_env_temp / s_env_rh`；失败时计数加一，
  达到 3 次把 `s_env_ok` 置 0。无论成败都经 `Application::GetInstance().Schedule` 按值捕获注入
  `kidpal_render_node_inject_env`。

**新增私有成员函数 `RefreshBattery()`**

- 调用既有的 `ReadBatteryLevel(&pct)` 和 `battery_monitor_->IsCharging()`，经
  `Application::GetInstance().Schedule` 按值捕获，派回主循环 task 执行
  `kidpal_render_node_inject_battery(pct, chg)`。
- 读失败时保留上一次注入值，不套用温湿度的隐藏策略：`home_p1.c` 没有电量「隐藏」的表现手段；
  唯一可用的回退值是渲染节点的保守默认 100，而「没读到就显示 100%」是假值。这与开机装配点
  「读失败不注入、保持原值」的既有先例一致。充电态随有效读数一起注入。

**循环体**

- 在 `TimeSyncPeriodicLoop()` 的 `ReinjectRtcTime();` 之后依次追加对 `RefreshEnv()` 与
  `RefreshBattery()` 的调用。

**日志**

- 温湿度与电量都只在「有效状态或显示的整数值」变化时打 info。读失败沿用 `ReadShtc3` 既有的
  warn（持续失败时每分钟最多三条，量有界）。

### 3.4 构建登记

- `firmware/main/CMakeLists.txt` 的 `SOURCES` 是显式登记，加上 `env_sensor.c`。
- `firmware/main/test/host_app/main/CMakeLists.txt` 的 `HOST_ACCEPTANCE_SRCS` 加上 `env_sensor.c`
  与新验收文件，且必须排在 `host_infra_smoke.acceptance.c` 之前。

### 3.5 不动的部分

`kidpal_render_node.{h,cc}`、`home_p1.{h,c}`、`lvgl_display.cc`、`application.cc`、
`adc_battery_monitor.{h,cc}`、`ReadBatteryLevel` 与 `GetBatteryLevel` override 的函数体、
`ReinjectRtcTime()` 函数体、`TimeSyncPeriodicLoop` 的延迟表达式、
`KIDPAL_TS_INJECT_AFTER_BOUNDARY_MS`、task 创建处、`ReadShtc3` 的唤醒/测量/读回三步时序结构。

### 3.6 changeManifest 种子

- `firmware/main/env_sensor.h`（新建）
- `firmware/main/env_sensor.c`（新建）
- `firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc`
- `firmware/main/CMakeLists.txt`
- `firmware/main/test/env_refresh.acceptance.c`（新建）
- `firmware/main/test/host_app/main/CMakeLists.txt`

impactedTests 种子：`firmware/main/test/time_sync.acceptance.c`、
`firmware/main/test/p1_home_battery.acceptance.c`、`firmware/main/test/schedule_grid.acceptance.c`、
`firmware/main/test/font_assets_runtime.acceptance.c`（它读取 host 的 CMakeLists）。

## 4. 行为变化前后对比

| 方面 | 改动前 | 改动后 |
|---|---|---|
| 温湿度刷新 | 开机读一次后永不更新 | 每分钟重读并重注入，最坏滞后约 62 秒加 1 秒重渲 |
| 温湿度开机读失败 | 永久隐藏 | 最迟约 62 秒后由周期读接管，读成功即显示 |
| 温湿度周期读失败 | 不适用 | 保留上次值；连续 3 次失败后隐藏；读成功即恢复 |
| 电量刷新 | 开机注入一次后不再更新 | 每分钟重读并重注入 |
| 电量开机读失败 | 首页一直显示默认 100 | 最迟约 62 秒后由周期读接管 |
| 电量周期读失败 | 不适用 | 保留上一次注入值，不回退到 100 |
| SHTC3 功耗 | 开机唤醒后一直处于空闲态 | 每次读完进入睡眠，下次读前唤醒 |
| 测量等待 | 12 ms | 20 ms |
| CRC | 不校验 | 校验不过按读失败处理 |
| 温度取整 | 截断（23.6 显示 23） | 四舍五入（23.6 显示 24） |
| 湿度取整 | 四舍五入 | 不变（走同一函数） |
| 时间注入 | 每分钟边界后约 2 秒 | 不变，两种刷新都排在其后 |
| 低电弹窗 | 每秒读一次 ADC 判定 | 不变 |

## 5. 验收要点

以下为种子，由 acceptance-author 定稿。

> **验收 id 定稿（2026-12-12，acceptance-author 冻结，planner 回填）**：`EBR-A1` 承载 CRC 校验与换算取整
> 的纯函数行为；`EBR-A2` 承载读失败计数与陈旧判定的纯函数行为；`EBR-A3` 承载板级接线结构断言
> （对应 §3 的接线、读后睡眠、延时与旧写法退役）；`EBR-A4` 为套件级条目（既有套件零新增红）；
> `EBR-A5-DEV` 为真机结构条目，清单见 §5.2。冻结件 = `firmware/main/test/env_refresh.acceptance.c`。

### 5.1 host 侧可测断言

- CRC 向量：数据 `{0xBE, 0xEF}` 的 CRC 为 0x92（手册示例值，待 builder 对手册核对）。
- 换算与取整：温度原始值 0x6666 取整后为 25（旧截断会得 24，这条能区分新旧实现）；湿度原始值
  0x8000 为 50；23.6 得 24、23.4 得 23、-0.4 得 0、-0.6 得 -1；湿度 28.5 得 29。
- CRC 不符的 6 字节输入返回失败；换算越界的输入返回失败。
- 失败计数：读成功归零；失败递增并封顶；连续失败第 3 次起判为应隐藏。
- 温湿度接线：板文件中 `ReadShtc3(&` 调用点不少于 2 处、`kidpal_render_node_inject_env(` 调用点
  不少于 2 处；板文件消费 `kidpal_env_decode`，不再出现 `static_cast<int>(tc)` 与 0x7852 字面。
- 睡眠接线：`ReadShtc3` 函数区内，睡眠命令字面出现在读回调用之后。
- 电量接线：板文件中 `kidpal_render_node_inject_battery(` 调用点不少于 2 处、`ReadBatteryLevel(&`
  调用点不少于 3 处。
- 循环区次序：`TimeSyncPeriodicLoop` 函数区内两种刷新调用都位于 `ReinjectRtcTime(` 之后。
- 回归守卫：`time_sync`、`p1_home_battery`、`schedule_grid` 既有验收测试 case 零新增红。

### 5.2 需要真机确认的部分（host 无法闭环）

> **2026-12-12 留痕（human 决定）**：真机轮执行后，human 决定不等第 4 项（播放音频期间跨越分钟边界）
> 就合并，原话「现在不能测试语音，合并吧，先同步，其他pod有合并」。该项从本包真机清单移出、转为后续
> 事项，未在本包验证；其余四项的观察结果见 `device-round-evidence.md` 与 `device-round-notes.md`。

1. 开机后连续观察至少 3 个分钟边界，两种刷新的日志出现，首页数值可变。
2. 对传感器呼气或用手捏住，两分钟内温湿度发生对应变化并回落。
3. 插拔 USB 电源，两分钟内首页充电态与百分比发生变化。
4. 播放音频期间跨越分钟边界，日志里没有 codec 的 I2C 报错，也没有 ADC 读错误。
5. 与参考温度计对比读数偏差；如有系统性偏高，另起包处理。

### 5.3 相邻冻结锚扫查

结论：本包并入周期注入后，没有任何既有断言会变红，不需要改锚，也不需要规避写法。

**温湿度部分**

- `time_sync.acceptance.c` TEST 8 的两条断言以 `void TimeSyncPeriodicLoop()` 到
  `static void TimeSyncPeriodicTaskTramp` 切取循环区，要求区内第一个 `vTaskDelay` 出现在第一个
  `ReinjectRtcTime(` 之前。循环区新增的代码和注释里，不得在真正的 `vTaskDelay` 之前出现
  `ReinjectRtcTime(` 或 `vTaskDelay` 字面，否则会误红。
- `time_sync.acceptance.c` TEST 5 中两条调用点数目断言是下界，本包只增不减。
- `time_sync.acceptance.c` 的切区自检与 `p1_home_battery.acceptance.c` 都以 `kidpal_render_node.cc`
  中 `void kidpal_render_node_inject_env(` 作为 `inject_rtc` 区的结束锚。本包不改渲染节点。

**电量部分**

- `p1_home_battery.acceptance.c` 统计 `kidpal_render_node_inject_battery(` 在 `firmware/main` 下的
  引用**文件数**，断言是「不少于 3」：数的是文件而不是调用点，方向是下界，板文件新增调用点不增加
  文件数。
- 该文件在 `kidpal_render_node.cc` 里切取 `kidpal_render_node_inject_battery` 区，要求区内出现
  `s_battery_pct` 与 `s_charging`；另一条断言要求该文件中 `s_battery_pct` 出现不少于 5 次。两条都
  指向渲染节点文件，本包不改。
- 要求板文件包含 `GetBatteryLevel` 与 `AdcBatteryMonitor`，以及 `adc1_handle`、`cali_handle`、
  `vbat_status` 各出现不少于 2 次的断言，全部是下界，本包不改这些成员。
- 全部验收文件里没有对 `kidpal_render_node_inject_battery(` 调用点位置或 `s_battery_pct` 写入点数
  的上限或恰等断言。

## 6. 风险与边角

- **手册依据**：睡眠命令字、唤醒恢复时间、正常功耗模式测量时长、CRC 参数与示例向量均来自记忆，
  builder 须先核对手册再定数值。仓内旁证：`docs/notes/board-hardware-esp32-s3-rlcd-4.2.md`
  记有「命令字 0x7866 修复」。
- **ADC 并发读取**：主循环 task 现在每秒读一次 ADC（供低电弹窗判定，没有节流），估计库另有一个
  1 秒周期的定时器；本包让周期 task 成为同一 ADC1 通道的第三个读取方，每分钟一次，暴露面原本
  就存在。
- **`vbat_status` 的短暂影响**：`ReadBatteryLevel` 读失败时会把共享成员 `vbat_status` 置假，周期读
  失败后的最长 1 秒内，低电弹窗判定可能跳过一拍，下一秒自愈。
- **传感器持续失败时保持唤醒**：与改动前相同，没有变差。
- **温湿度持续失败的成本**：每分钟最多约 600 ms 的超时阻塞（优先级 1 的 task）与最多三条 warn。
- **总线复位**：周期读失败会触发 `i2c_master_bus_reset`，可能打断正在进行的 codec 事务。这是
  周期任务引入时就存在的暴露面，列入真机确认项 4。
- **负温度显示**：`home_p1.c` 注明字体没有负号字形，负温度按幅度显示。取整方式变化会让 -0.6 到
  -1 之间的值从显示 0 变成显示 1，这是既有显示缺陷在边界上的位移。`home_p1.c` 不在本包范围。
- **规格边界**：spec 没有规定刷新周期，本包不修改需求或架构文档。如果希望把「分钟级刷新」写成
  需求，需另走 `/requirement-change`。
- **范围外注记**：板文件 `GetBatteryLevel` override 上方的注释称 chrome「每 10s 轮询电量」，实际
  是每秒读取、没有节流。本包声明该函数体不动，默认不修改这条注释。

## 7. 技术方案（planner+architect 预评）

> 留痕：2026-12-12，planner Step 1g「ARCH-ADVISORY 前置技术预评」档（architect 只读 advisory）。
> 效力：不豁免任何门、不改验收与 TaskPackage 事实、不构成通过判据；与上文冲突处以本节为准。

### 7.1 对 §5.1 验收要点的更正与补充

- **取整判别向量更正**：§5.1 写的温度原始值 0x6666 没有判别力（它恰好换算成 25.0000，截断与四舍五入
  都得 25）。应改用 **0x6665**（换算 24.9973：截断得 24、四舍五入得 25）。完整向量如下，CRC 按
  多项式 0x31、初值 0xFF 实算：

  | 用途 | 温度字节（高、低） | 该两字节 CRC | 换算结果 | 旧截断 | 新取整 |
  |---|---|---|---|---|---|
  | 判别新旧取整 | 0x66、0x65 | 0xC0 | 24.9973 | 24 | 25 |
  | 正常值 | 0x66、0x67 | 0xA2 | 25.0027 | 25 | 25 |
  | 负数向零侧 | 0x41、0x33 | 0x6A | -0.4295 | 0 | 0 |
  | 负数离零侧 | 0x40、0xE8 | 0x70 | -0.6298 | 0 | -1 |
  | 负的整数 | 0x1E、0xB8 | 0x84 | -24.0005 | -24 | -24 |

  湿度向量：0x51EB（CRC 0xB9）换算 31.9997 取整 32；0x51EC（CRC 0x2E）换算 32.0012 取整 32。
  CRC 锚定向量：数据 `{0xBE, 0xEF}` 的 CRC 为 0x92。六字节输入按「温度两字节、其 CRC、湿度两字节、
  其 CRC」拼成；CRC 不符用例只需改动其中一个 CRC 字节。

- **AC 回引**：`sourceRefs` 声明了 `S-F1.1-AC1` 与 `S-F1.1-AC4`，任务包进入定稿态时机械闸要求
  `acceptance[]` 文本里出现的 `S-F1.1-AC<n>` 号集与 `sourceRefs` 完全相等。验收定稿时须让这两个号
  都出现，且不出现其它 AC 号。
- **真机结构条目与变异证据**：真机条目的 note 写明「真机目检（live-manual）：① … ⑤ …；planner 到
  真机门前停等（awaiting-human:real-device），不自行烧录」；变异证据表为它单列一行「N/A (live-manual)」。
  真机清单以 §5.2 为唯一版本。

### 7.2 红基线通道与新验收文件的可编译性

- 新验收文件 `firmware/main/test/env_refresh.acceptance.c` 的红基线走两条通道。通道一：只把验收文件与
  `firmware/main/test/acceptance/red-baseline/runner.c` 用 `gcc -std=c11 -Wall -Wextra -I.` 独立编译，
  在仓库根运行，行为用例全部为红。通道二：builder 把 `env_sensor.c` 与验收文件登记进
  `HOST_ACCEPTANCE_SRCS` 之后，用既有 host 套件命令验证强符号覆盖哨兵后转绿。
- 验收文件照 `time_sync.acceptance.c` 的做法自带四个函数的原型与弱符号哨兵，不包含 `env_sensor.h`，
  这样头文件尚不存在时也能编译。哨兵值必须落在各函数合法返回域之外：`kidpal_env_crc8` 签名用
  `int`、哨兵 -1（合法值 0..255）；`kidpal_env_decode` 哨兵 -2；`kidpal_env_fail_step` 哨兵 -2；
  `kidpal_env_stale` 哨兵 -1。
- 独立通道的最小 unity 桩只有这些断言宏：`TEST_ASSERT_TRUE_MESSAGE`、`TEST_ASSERT_FALSE_MESSAGE`、
  `TEST_ASSERT_NOT_NULL_MESSAGE`、`TEST_ASSERT_NULL_MESSAGE` 及其无消息版本，以及
  `TEST_ASSERT_EQUAL_INT_MESSAGE`、`TEST_ASSERT_EQUAL_STRING_MESSAGE`。验收文件只用现有宏；确需新增
  时按 2026-10-17 的追加先例只增不改。
- 先例 wrapper `ts_red_r4_wrapper.sh` 写死了另一棵工作树的路径，本包不能直接复用，需新建
  `firmware/main/test/acceptance/red-baseline/ebr_red_wrapper.sh`（或手工执行等价命令）。
- 构建清单登记属于 builder 的接线职责：host 侧写 `"../../../env_sensor.c"` 与新验收文件，两行都必须
  排在 `host_infra_smoke.acceptance.c` 之前；设备侧 `firmware/main/CMakeLists.txt` 写 `"env_sensor.c"`。

### 7.3 板文件改动的避让点

- `RefreshEnv()` 与 `RefreshBattery()` 的函数体定义放在 `ReinjectRtcTime()` 函数之后、R4-1 注释块与
  `#define KIDPAL_TS_INJECT_AFTER_BOUNDARY_MS` 之前，不要插在 `TimeSyncPeriodicLoop` 与
  `TimeSyncPeriodicTaskTramp` 之间，以免函数体落进被既有验收切取的循环区。
- 新增代码与注释不得出现以下字面：`vTaskDelay(pdMS_TO_TICKS(KIDPAL_TS_PERIODIC_PERIOD_MS))` 与
  `vTaskDelay(pdMS_TO_TICKS((uint32_t)next_ms))`（既有验收要求板文件零命中）；真正的 `vTaskDelay` 之前
  不得出现 `ReinjectRtcTime(` 字面。
- 错误注释字面 `0x7852` 在板文件里出现两次（都在 `ReadShtc3` 上方注释），两处都要改；
  `static_cast<int>(tc)` 与 `static_cast<int>(rh + 0.5f)` 各出现一次，都要删除。
- 睡眠接线的结构断言用切片位置而不是全文计数：切取 `bool ReadShtc3(` 到 `void InitializeSensors()`
  的区间，要求睡眠命令字面的位置晚于 `i2c_master_receive(`。
- 验收文件的辅助函数全部带 `static` 并使用本包前缀，避免与其他验收文件在同一个 host 可执行文件里
  重名；接线断言只扫板文件，不做全树计数。
- 新增的测量等待时长以 `#define` 写在板文件里靠近使用处，不进 `config.h`。

### 7.4 取整与越界的写法

- `kidpal_env_decode` 对越界值返回失败，不钳位。原因：`kidpal_render_node_inject_env` 对越域的数值
  采取忽略并保持原值，但仍会写入有效标志；若不拒绝越界值，就会出现「标记为有效、数值却是旧值」的
  陈旧显示。两个界值（温度 -40..60、湿度 0..100）与注入缝保持一致。
- 四舍五入不用 `lroundf`（独立红基线通道用裸 gcc 编译且没有链接数学库）。用零依赖写法
  `(int)(x >= 0.0f ? x + 0.5f : x - 0.5f)`，对正负数都成立。换算公式分母保留 65535.0f。

### 7.5 电量相关的确切签名

- `bool AdcBatteryMonitor::IsCharging()`，无参数；`battery_monitor_` 在开机注入与周期任务创建之前已
  创建，`RefreshBattery()` 不需要判空，与开机装配点写法一致。
- `bool ReadBatteryLevel(int *level_out)`：读失败时不写输出，调用方在返回假时不得使用输出值，
  局部变量调用前初始化为 0。

### 7.6 参考树的 SHTC3 旁证（交叉核对用，不替代手册）

参考文件：`C:/AI/KidPal/ESP32-S3-RLCD-4.2-Demo/02_ESP-IDF/05_I2C_SHTC3/components/port_bsp/i2c_equipment.h`
与同目录 `i2c_equipment.cpp`（只读）。

- 命令字与方案一致：睡眠 0xB098、唤醒 0x3517、测量 0x7866（先测温度、禁用时钟拉伸）；注释里的
  0x7852 在参考驱动里不存在。
- CRC：`Shtc3_CheckCrc` 初值 0xFF，多项式写法为 0x131，算法等价于多项式 0x31；对温度两字节校验
  `bytes[2]`、对湿度两字节校验 `bytes[5]`，与板文件读回顺序一致。
- 厂商在发出测量命令后等待 20 ms 再读，是 §2 第 6 条的仓内旁证。厂商在唤醒后等 50 ms，板文件只等
  250 µs（已有数月开机读数证明可用），本包不动唤醒等待。
- 厂商驱动有两处不要照抄：其睡眠分支与方案相反（读成功不发睡眠、读失败反而发睡眠）；温度换算减去
  固定补偿量 4 °C（`SHTC3_PETP_VOL`）。
- **范围外线索**：厂商减 4 °C 的做法说明模组自身发热可能使读数偏高约 4 °C。是否加温度补偿是产品
  层面的决定，需对照参考温度计的真机数据并由 human 另行裁定，不在本包范围。

builder 核对手册时仍需确认：睡眠命令字、唤醒恢复时间上限、正常功耗模式的测量时长典型值与最大值、
睡眠态与空闲态的电流、CRC 参数与示例值。
