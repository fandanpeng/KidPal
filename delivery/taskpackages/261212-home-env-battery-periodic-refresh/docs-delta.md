# docs-delta · 261212-home-env-battery-periodic-refresh

> integrator 收口制品（2026-12-12）。声明本包实现面 / 测试面 / 需求面 / 契约面 / 架构面的文档漂移与同步落点。**本包实现面 docs-sync 责任 = integrator**。
> 包级 diff base ref = `5aa32a9885ef01bac797196d11fe61ba2c1aa391`（= 建包提交，点火时本树 HEAD，`dev/pool-channel`）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，firmware 设备面）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `firmware/main/env_sensor.h` | 新增（41 行；C linkage `extern "C"` 守卫，四函数冻结签名与语义权威头注） | 本体头注即接口文档；语义权威 = 冻结验收件 `firmware/main/test/env_refresh.acceptance.c` 头注 [S1] |
| `firmware/main/env_sensor.c` | 新增（106 行；Sensirion CRC-8 / 六字节校验换算四舍五入 / 读失败计数封顶 / 陈旧判定；零芯片依赖、零 ESP-IDF include、零 libm 依赖） | 本文件注释 + `env_sensor.h` 头注；手册依据 datasheet §5.10/§5.11 已在注释点名 |
| `firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc` | 修改（+108/−12；`ReadShtc3` 读后睡眠 + `kidpal_env_decode` 校验换算 + 测量等待 20 ms + 注释纠正；新增 `RefreshEnv()` / `RefreshBattery()`；`TimeSyncPeriodicLoop` 内两调用排在 `ReinjectRtcTime();` 之后；旧截断写法与 0x7852 注释退役） | 函数注释即行为文档；周期接线语义见 `plan.md` §3.1 / §3.3 |
| `firmware/main/CMakeLists.txt` | 修改（+5；`SOURCES` 登记 `env_sensor.c`） | 无文档面，构建登记即接线 |
| `firmware/main/test/host_app/main/CMakeLists.txt` | 修改（+9；`HOST_ACCEPTANCE_SRCS` 登记 `../../../env_sensor.c` 与 `../../env_refresh.acceptance.c`，两行在 `host_infra_smoke.acceptance.c` 之前） | 无文档面，构建登记即接线 |

## ② 测试面（changeManifest 内）

| 路径 | 性质 |
|---|---|
| `firmware/main/test/env_refresh.acceptance.c` | 新增（740 行，冻结件 EBR-A1/A2/A3：CRC 与换算取整决策表 / 失败计数与陈旧判定决策表 / 板级接线结构断言）——acceptance-author 冻结（已在提交 `dbce1191`），builder / fixer / integrator 只读禁改断言语义 |
| `firmware/main/test/acceptance/red-baseline/ebr_red_wrapper.sh` | 新增（32 行，独立红基线通道一 wrapper；已在提交 `dbce1191`） |

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- `docs/contracts/**` 零 diff。本包是设备本地传感器读取（SHTC3 直读）与首页渲染节点的分钟级重注入，零 wire 形状变更、无云端 / front 消费面；`crossEnd.exempt` 已在 TaskPackage 申报。不派 `architect-reviewer` 四分类（plan §0 已裁定只触实现面）。

## ④ 架构面 / 需求面 / 债务账本零改动

- `docs/architecture.md` 零 diff；`docs/requirements.md` 零 diff。需求侧 S-F1.1 AC1 / AC4 只说「辅助条温湿度与电量为当前读数、断网本地照常显示」，未规定刷新周期；本包把既有传感器接到既有分钟节拍上，不改需求或架构文本。若要把「分钟级刷新」写成需求，需另走 `/requirement-change`（plan §6 规格边界）。
- `docs/debt/**` 零 diff：本包是 human-ad-hoc 小包，不清偿任何 debt 条目，也不新增条目。
- `docs/notes/board-hardware-esp32-s3-rlcd-4.2.md` 零 diff：该文件不在 Pod 内任何角色写权内，按纪律不改。

## ⑤ 簿记面与责任分工

| 路径 / 事项 | 落点 | 责任 |
|---|---|---|
| `delivery/workstreams/tech-debt-reduction/progress.md` | append 本包交付段（EBR 3/3、host 347/3、scoped r1、final r2、真机与 −4 °C 补偿待办） | integrator（本包已落，append-only 零删行） |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | 新增「附带小包（human-ad-hoc）」节，登记本包仓内交付态与剩余事项 | integrator（本包已落） |
| 包目录制品（`plan.md` / `taskpackage.json` / `launch-card.md` / `input-brief.md` / `pod-events.jsonl` / `verify-runs.jsonl` / `verifier-evidence/**` / `test-scope-final.txt` / `docs-delta.md` / `review-packet.md`） | 随本包提交 | integrator |
| spine imp anchors 回填（本包交付实态 + 建议 status） | 主线程按退出报告回写 | **主线程**（integrator 按边界不写 spine / `delivery/intake`） |
| 真机五项 EBR-X3 / EBR-A5-DEV、厂商 −4 °C 温度补偿裁定 | human 持板真机轮 + 产品裁定 | **planner + human**（planner 停等 `awaiting-human:real-device`） |

## 结论（文档同步结果）

**无需修改任何文档。** 理由：本包不触契约、需求、架构文本，也不触债务账本；实现面行为语义由 `env_sensor.h` 头注与冻结验收件头注承载，周期接线语义已由 `plan.md`（冻结技术输入）承载；`docs/notes` 硬件笔记无写权、按纪律未改。唯一需要更新的文档是工作流记录（progress / task_plan），已由 integrator 在本提交落盘。docs-sync 闸 scoped r1 绿、final r2 绿（见 `verifier-evidence/rounds/r2.json`）。