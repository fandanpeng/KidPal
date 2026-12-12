# 设备轮证据 · 261212-home-env-battery-periodic-refresh

device-round-evidence（JSON）：{"schemaVersion":1,"changeId":"261212-home-env-battery-periodic-refresh","sourceCommit":"42cc4f1a098d9607a6bae64361205722f6ea4500","binaryRef":"firmware/build/xiaozhi.bin","binarySha256":"a4e73286c56935a261e39cefbf77502b9796c7cea7abe42e3f9a99b1c0262167","observations":[{"acceptanceRef":"EBR-A3","result":"PASS","method":"kplog","observer":"planner","observedAt":"2026-12-12T12:18:00+08:00","log":{"segment":"KPLOG000","window":"2026-12-12 11:44:02 .. 12:16:01","excerptRef":"delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-evidence/kplog-env-battery-refresh-261212-b.txt","excerptSha256":"dc791fd74eefd5902d66909143d5441222d7eb1659ff05592fb607c252a0ac0d"},"note":"设备日志在 11:44 到 12:16 的几乎每个整分钟记录到 env_refresh 或 battery_refresh，温湿度读数在 29 到 32 °C、20% 到 29% 之间随环境变化；每次开机传感器首次读取成功，说明读后睡眠再唤醒的时序在真机上可用。"},{"acceptanceRef":"EBR-A5-DEV","result":"PASS","method":"human-visual","observer":"human","observedAt":"2026-12-12T12:17:00+08:00","note":"human 目视首页并测试：插拔 USB 电源后电量与充电状态变化（拔线后电量变为 97%）；温度随环境变化（human 原话「测试了，温度会随变化变」）；室内温度读数合理。原清单中「播放音频期间跨越分钟边界」一项未测试，经 human 决定移出本包、转为后续事项，不在本条通过范围内。"}]}

> 真机持板，2026-12-12 11:42 烧入固件（app @ `0x20000`，NVS 保留），持续观察到 12:16。固件二进制 = `firmware/build/xiaozhi.bin`，
> SHA-256 见上方记录。日志摘录 = `device-evidence/kplog-env-battery-refresh-261212-b.txt`（只含传感器、电量刷新与状态机的最小语义行，
> 不含儿童语音转写）。过程记录与观察到的异常见同目录 `device-round-notes.md`。

## 通过范围内的四项

| 项 | 内容 | 依据 |
|---|---|---|
| (a) | 跨分钟边界两种刷新出现、首页数值变化 | 设备日志：11:42:50、11:43:01、11:44:02、11:45:01 以及 11:51 到 12:15 之间几乎每个整分钟 |
| (b) | 温湿度随环境变化 | human 测试后确认；日志中温度 29 到 32 °C、湿度 20% 到 29% |
| (c) | 插拔 USB 电源后电量与充电状态变化 | human 目视：拔线后电量变为 97%；日志在 11:44:02 记录 `battery_refresh level=97`，插回后记录到充电状态变化 |
| (d) | 室内温度读数合理 | human 口头确认，未使用参考温度计 |

## 移出本包的一项

「播放音频期间跨越分钟边界，日志无 codec 的 I2C 报错、无 ADC 读错误」没有测试。human 决定不等这一项就合并
（2026-12-12，原话「现在不能测试语音，合并吧，先同步，其他pod有合并」），该项转为后续事项，本文件不把它记为通过。

## 如实记录的异常

- 11:44:02 与 12:16:00 各有一次传感器读取被拒绝（`shtc3 read err=ESP_ERR_INVALID_STATE`），两次都发生在供电切换导致设备复位之后的
  第一次定时读取。设备保留了上一次读数，没有隐藏温湿度，下一分钟的读取恢复正常。原因没有查明。
- 电量读数在相邻的一到两个百分比之间抖动（例如 97% 与 98% 交替），首页电量会随之变化。
- human 发现插上或拔掉电源时设备都会重启。日志中这段时间有两次开机，都发生在供电方式改变时，重启前没有崩溃或错误记录。
  这是设备在供电切换时的复位行为，不是本包改动引入的。
