# builder 进度快照 · 261212-home-env-battery-periodic-refresh

## 段落 1：输入阅读（完成）

- 已读：input-brief.md、plan.md（§7 优先）、env_refresh.acceptance.c（只读）、time_sync.{h,c}、板文件、两处 CMakeLists、red-baseline wrapper/runner、参考树 i2c_equipment.{h,cpp}。
- 已从 Sensirion 官网取到 SHTC3 datasheet v4（2022-12）并提取文本，五项参数核对完成（见回执）。

## 段落 2：实现落盘（完成）

- 新建 `firmware/main/env_sensor.h`（extern "C" 守卫、四函数声明）。
- 新建 `firmware/main/env_sensor.c`（CRC-8 / decode 校验换算取整 / fail_step 封顶 10 / stale 阈值 3，零芯片依赖、零数学库）。
- 改板文件：ReadShtc3 读后睡眠 + kidpal_env_decode + 20ms 等待 + 注释修正；新增 RefreshEnv/RefreshBattery 与成员；循环体追加两调用；删除两处 static_cast 取整。
- 登记设备侧与 host 侧 CMakeLists（env_sensor.c + env_refresh.acceptance.c，均在 host_infra_smoke 之前）。

## 段落 3：验证（完成）

- 通道一（ebr_red_wrapper.sh）最终实跑：1a 哨兵形 3 Tests 2 Failures（A1/A2 哨兵红预期；A3 结构齿因工作树已实现而绿）；**1b 强符号形 3 Tests 0 Failures（EXIT=0）**。
- 通道二 host 构建 exit 0；ELF 实跑 **347 Tests 3 Failures 0 Ignored**，3 红仅 AB-A1 / AB-A2 / AB-A4（已知存量红）。
- 固件设备构建：两次（实现后 + 变异还原后）均 `Project build complete`，xiaozhi.bin 0x32ad80 字节、app 分区余 8%；每次构建后 `git checkout -- firmware/sdkconfig` 还原重新生成的 sdkconfig。

## 段落 4：变异取证（完成，9 条全部验证并还原）

1. crc8 多项式 0x31->0x07 → EBR-A1 红；2. 取整改截断 → EBR-A1 红；3. 去湿度 CRC → EBR-A1 红；4. 去越界拒绝 → EBR-A1 红；5. fail_step 成功不归零 → EBR-A2 红；6. stale 阈值 3->4 → EBR-A2 红；7. 两刷新挪到 ReinjectRtcTime 之前 → EBR-A3 红；8. 睡眠命令挪到读回之前 → EBR-A3 红；9. env_sensor.h 去外链守卫 → EBR-A3 红。每条做完即还原，还原后两条通道复跑全绿。

## 状态

全段落完成，待 planner 安排 verifier。未提交 git。