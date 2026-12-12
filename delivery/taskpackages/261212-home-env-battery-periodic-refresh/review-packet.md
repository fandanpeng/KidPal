# Review Packet — 261212-home-env-battery-periodic-refresh

> integrator 合并门前审查包（2026-12-12）。rigor=lite / riskTier=medium / sourceType=human-ad-hoc。包级 diff base ref = `5aa32a9885ef01bac797196d11fe61ba2c1aa391`。本件供 supervisor 机械闸复核。
> test-scope-final 清单落盘路径（一行）：`delivery/taskpackages/261212-home-env-battery-periodic-refresh/test-scope-final.txt`（final 影响面圈定清单；detect_changes〔per-Pod 图索引 `C-AI-KidPal-pod-channel` 可用，正常圈定，changed_files=22 / seed_symbols=43 / impacted_total=4〕+ TaskPackage `impactedTests` 种子 + plan §5.3 相邻冻结锚 + host_infra_smoke 登记序守卫合成，19 件）。

## Change Size
- Files changed:
  - `firmware/main/env_sensor.h`（A，41 行，[S1] 纯逻辑环境缝头文件）
  - `firmware/main/env_sensor.c`（A，106 行，四函数实现）
  - `firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc`（M，+108/−12）
  - `firmware/main/CMakeLists.txt`（M，+5）
  - `firmware/main/test/host_app/main/CMakeLists.txt`（M，+9）
  - `firmware/main/test/env_refresh.acceptance.c`（A，740 行，冻结件 EBR-A1/A2/A3；已在提交 `dbce1191`）
  - `firmware/main/test/acceptance/red-baseline/ebr_red_wrapper.sh`（A，32 行；已在提交 `dbce1191`）
  - `delivery/taskpackages/261212-home-env-battery-periodic-refresh/taskpackage.json`（M，mutationEvidence 回填 +12/−1）
  - `delivery/workstreams/tech-debt-reduction/{progress.md,task_plan.md}`（簿记：+9 / +4，append-only）
  - 包目录制品：`pod-events.jsonl`、`verify-runs.jsonl`、`verifier-evidence/rounds/{r1,r2}.json`、`test-scope-final.txt`、`docs-delta.md`、`review-packet.md`
- Net diff: 实现面 +122/−12（板文件 + 两侧 CMakeLists）+ 新建纯逻辑模块 145 行；测试面 772 行（冻结件 + 红基线 wrapper）；簿记面 append-only。
- Scope: 设备本地 SHTC3 温湿度与电量并入既有分钟节拍（`TimeSyncPeriodicLoop`）重读重注入；`ReadShtc3` 补 CRC 校验、四舍五入取整、读后睡眠 0xB098、测量等待 12 ms→20 ms。零 `docs/contracts/**`、`docs/requirements.md`、`docs/architecture.md`、`docs/debt/**`、`docs/notes/**`、`.claude/**`、`server/**` 改动；渲染层（`kidpal_render_node.*` / `home_p1.*` / `lvgl_display.cc` / `application.cc` / `adc_battery_monitor.*`）零 diff。
- Split recommendation: 不拆——温湿度刷新、电量刷新、CRC/取整、读后睡眠共用同一分钟节拍与同一纯逻辑缝，是可独立验收的一个内聚单元。

## Verification Evidence
- Structural gates（final r2，`verifier-evidence/rounds/r2.json`，`ok:true`、`observedGateExit=0`，十闸全绿）：taskpackage-required / change-manifest（manifestSize=9，对账面改动全在清单内）/ **firmware-build 真编译通过**（venv `idf5.5_py3.10_env` + `idf_run.py build`，约 123 s，exit 0）/ contract-lint（仅既有 broken-link warning）/ acceptance-coverage / mutation-check / docs-sync / security / unit / acceptance。构建后重生成的 `firmware/sdkconfig` 无关改动已 `git checkout --` 还原，未入提交。
- Acceptance/unit：
  - 冻结件 **EBR-A1 / EBR-A2 / EBR-A3 3/3 PASS**（host `host_infra_test.elf` 实跑输出逐条 PASS）。
  - host 全量套件 **347 Tests / 3 Failures / 0 Ignored**（exit 3）：3 红 = `p1_auxbar_style.acceptance.c` 的 AB-A1(:522) / AB-A2(:608) / AB-A4(:754) 存量美术锚，与本包无关；EBR-A4 套件级判读成立（红清单无第四项）。
  - final acceptance 闸 = oracle-pass：scope 内 **19 件** firmware 验收文件结构对账通过；unit 闸 scope 内 0 条可跑（`executor-skipped`，诚实绿跳过——固件 host 真跑由同一 ELF 全量覆盖，见上）。
  - scoped r1 绿（`verifier-evidence/rounds/r1.json`，`observedGateExit=0`）；`verifier-evidence-check.mjs --phase final --round 2` → **factOk=true**。
- Security gate: `securityReviewRequired=false`，gate pass；无 secret / 出网 / 权限 / 输入面变更。
- Mutation check: `mutationRequired=true`，9 条实跑转红并还原（EBR-A1 四条：CRC 多项式、取整改截断、湿度 CRC、越界拒绝；EBR-A2 两条：成功不归零、阈值 3→4；EBR-A3 三条：调用次序、睡眠位置、`extern "C"` 守卫），写入 `taskpackage.json.mutationEvidence`；真机条目 EBR-A5-DEV 单列 `N/A (live-manual)`，不造伪断言。
- Docs sync: `docs-delta.md` 结论 = **无需修改任何文档**（本包不触契约 / 需求 / 架构 / 债务账本；`docs/notes` 硬件笔记无写权未改）；工作流两件簿记已由 integrator 落盘。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| （本包改动未新增 `minimal:` 标记） | — | — | no-trigger |

注：板文件 `waveshare-s3-rlcd-4.2.cc:515` 的 `minimal:` 字面属既有 RTC 写回注释，本包未触碰该行。

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | Maintainability | 测量等待写成字面量 `esp_rom_delay_us(20000)`，未按 plan §7.3 建议落 `#define`。冻结验收 TEST 3 tooth 5 恰好以该字面为断言对象，改成宏反而会红，故实现取字面是正确取舍；仅记录 plan 建议与冻结形态的差异。 | changed-code hunk `ReadShtc3` 的 `esp_rom_delay_us(20000)`；plan §7.3「以 `#define` 写在板文件里」；冻结件 `env_refresh.acceptance.c` tooth 5 钉字面。 | 无需动作；若将来要常量可读性，须同批改冻结断言，另起小包。 |
| NIT | judgement-call | Operability | SHTC3 读数经 `kidpal_env_decode` 后已取整为整数，`InitializeSensors` 的 `shtc3 ... temp_c=%.2f rh_pct=%.1f` 日志与周期日志因此只显示整数，失去小数位诊断精度；真机第⑤项（与参考温度计对比）与 −4 °C 补偿裁定将基于整数读数。 | changed-code hunk `ReadShtc3` 的 `*temp_c = static_cast<float>(temp_i)` 与 `InitializeSensors` 原日志格式；heuristic = 诊断精度（量级 1 °C 足够判别约 4 °C 系统偏差，故不升级）。 | 无需动作；真机对比可直接用参考温度计读数，若需小数位诊断另起小包。 |
| NIT | judgement-call | Maintainability | `RefreshEnv` 与 `RefreshBattery` 各自内联 5 行 `corr_id` 生成（`char corr_id[24]` + `snprintf("kdp-%u", ...)`），与板文件内多处既有写法重复。 | changed-code hunks 两处 `snprintf(corr_id, ...)`；heuristic = 重复代码；同文件既有 8 处同构（`key_route_dispatch` / `rtc_pcf85063` / `time_restore` 等），抽 helper 反而偏离既有风格。 | 无需动作；保持与既有日志写法一致。 |
| NIT | judgement-call | Maintainability | 新建的 `env_sensor.h` / `env_sensor.c` 末尾无换行（git 显示 `\ No newline at end of file`），与同目录 `time_sync.{h,c}` 等文件的行尾惯例不一致。仅格式问题，不影响编译与断言。 | changed-code hunk 文件尾部；heuristic = 行尾惯例（sibling 文件以换行结束）。 | 无需动作——final r2 证据已钉当前字节，事后改一字节会使证据与提交树不一致；下次触碰该文件时顺手补齐。 |

无 BLOCKING / SHOULD finding。

## Five-Axis Review
1. **Correctness**：温湿度侧 `ReadShtc3` 唤醒→测量（0x7866，20 ms）→读回→睡眠（0xB098）→`kidpal_env_decode`（双 CRC + 换算 + 四舍五入 + 越界拒绝）与 plan §3.3 / §7 逐条一致；`RefreshEnv` 用 `kidpal_env_fail_step` / `kidpal_env_stale` 实现「失败保留上次值、连续 3 次隐藏、成功即恢复」，注入经 `Application::GetInstance().Schedule` 按值捕获回主 task；`RefreshBattery` 仅在读成功时注入、失败保留上次注入值，与开机装配点「读失败不注入」同语义。两调用排在 `ReinjectRtcTime();` 之后（SHTC3 最坏约 600 ms 不推迟时间注入），循环区新增代码未引入既有 `time_sync` 切区锚所禁字面（host 冻结件实跑为证）。纯函数行为表覆盖取整判别向量 0x6665（截断 24 vs 取整 25）、负数向零/离零、湿度 0x48F6→29、CRC 不符、越界不钳位。
2. **Test quality**：EBR-A1/A2 为行为级决策表（真调四函数，weak 哨兵只用于红基线定性）；EBR-A3 为结构断言 + 扫描器自检（不存在的文件/needle 负向自检防假绿），切区位置断言睡眠在读回之后、刷新在 RTC 重注入之后；9 条变异实跑转红还原，判别力已证。EBR-A4 以套件级判读承担（347/3，红清单只含既有三锚）；EBR-A5-DEV 明示 deferred 到真机轮，不以 host 伪证顶替。
3. **Contract/boundary safety**：`docs/contracts/**` 零 diff；零 wire、零云端 / front 消费面（crossEnd exempt）；不新增依赖（`env_sensor.c` 只 include 自身头文件，零 ESP-IDF / libm 依赖）；两侧 CMakeLists 登记与既有 `time_sync.c` 同源先例一致，host 侧两行置于 `host_infra_smoke.acceptance.c` 之前（登记序守卫）。
4. **Operability/security**：日志 K6 结构化 + `corr_id`，只在有效状态或显示整数变化时打 info；读失败 warn 有界（每分钟最多三条）。睡眠失败不否定本次测量（数据已取到，warn + 总线复位后照常换算）；CRC 失败不复位总线；三条 I2C 失败路径行为不变。无 secret / 出网 / 权限面。
5. **Maintainability/simplicity**：纯逻辑四函数与 `time_sync.{h,c}` 同纪律（C linkage、零芯片依赖、host/设备同源），板级只做接线；deletion test = 删掉 `env_sensor.{h,c}` 则 CRC/换算/失败计数逻辑全部回流板文件且 host 验收失去单源，深模组信号成立，非空壳抽象；改动静止面（渲染层、ADC、apply 层）零 diff。

## Residual Risk
- Known limitation: **真机五项（EBR-X3 / EBR-A5-DEV，plan.md §5.2）尚未执行**——需 human 持板烧录，planner 停等 `awaiting-human:real-device`；本审查包不把真机条目记为已通过。
- Known limitation: 周期读失败会触发 `i2c_master_bus_reset`，理论上可能打断正在进行的 codec 事务；这是周期任务引入时既有的暴露面，列入真机第④项观察（播放音频跨分钟边界无 I2C/ADC 报错）。
- Known limitation: 电量读失败保留上一次注入值；若开机读失败，首页在首个成功周期读之前（最坏约 62 s）仍显示保守默认 100，随后自愈。
- Known limitation: `home_p1.c` 字体无负号字形，负温度按幅度显示；取整方式改变会让 −0.6~−1 区间从显示 0 变为显示 1，属既有显示缺陷在边界上的位移（`home_p1.c` 不在本包范围）。
- Follow-up recommended: 参考树厂商驱动减 4 °C 温度补偿（`SHTC3_PETP_VOL`）提示模组自发热可能使读数偏高约 4 °C；是否采用需参考温度计真机数据并由 human 另行裁定（plan.md §7.6 范围外线索）。
- Human decision needed: 上述 −4 °C 补偿；真机五项的执行与判读。本包无 BLOCKING finding。

## 设备轮补记（planner，2026-12-12，合并门前追加）

以上「真机五项尚未执行」一条已被下文取代，原文按 append-only 保留。

- **已执行并记录**：2026-12-12 11:42 烧录，观察到 12:16。四项经 human 目视与设备日志确认，证据见 `device-round-evidence.md` 与 `device-evidence/kplog-env-battery-refresh-261212-b.txt`。
- **移出本包的一项（后续事项）**：「播放音频期间跨越分钟边界」没有测试。human 决定不等这一项就合并（原话「现在不能测试语音，合并吧，先同步，其他pod有合并」），该项不记为通过。
- **后续事项（本包不处理）**：
  1. 播放音频期间跨越分钟边界的行为待真机确认。
  2. 传感器定时读取在供电切换导致复位后的第一次读取时被拒绝过两次（共约 35 次定时读取），设备保留上次读数并在下一分钟恢复；原因未查明，可考虑读取被拒绝时稍等后重试。
  3. 设备在插上或拔掉电源时都会重启（human 发现，日志吻合）；属供电切换时的复位行为，非本包引入。
  4. 电量读数在相邻的一到两个百分比之间抖动，首页电量会随之变化；可考虑平滑或设死区。
  5. 厂商驱动减 4 °C 的温度补偿是否采用，仍待 human 裁定。
- decisionCoverage：无（sourceType=human-ad-hoc，TaskPackage 无 decisionCoverage 字段；无 `landsIn: dropped` / `risk-accepted` 条目）。