---
id: TECH-261212-env-refresh-audio-boundary-unverified
title: 首页温湿度电量分钟刷新——「播放音频期间跨越分钟边界」真机确认未执行
domain: tech
status: deferred
severity: SHOULD
owner: dev-loop
trigger: 下一次涉及音频播放或 I2C 总线的固件包的真机轮，或 human 日常使用中做过一次跨整分钟的语音播放后
opened: 2026-12-12
paths: [firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc]
source: [delivery/taskpackages/261212-home-env-battery-periodic-refresh/review-packet.md, delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-round-evidence.md]
---

**证据**：`261212-home-env-battery-periodic-refresh` 的真机确认清单原含五项，其中「播放音频期间跨越分钟边界，日志无 codec 的 I2C 报错、无 ADC 读错误」没有测试。human 2026-12-12 决定不等这一项就合并（原话「现在不能测试语音，合并吧，先同步，其他pod有合并」），该项从验收条目 `EBR-A5-DEV` 移出。设备日志（`delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-evidence/kplog-env-battery-refresh-261212-b.txt`）覆盖 2026-12-12 11:44 到 12:16，期间只有一次 16 秒的聆听（12:01:18 到 12:01:34），没有跨过整分钟。

**影响面**：每分钟的 SHTC3 读取与音频 codec 共用一条 I2C 总线。同一条总线上每分钟一次的时钟读取已运行数月未与音频冲突，读失败时还会复位总线，理论上可能打断正在进行的 codec 事务。未验证前，这一风险只是未观察，不是已排除。

**建议改动**：在设备上播放一段超过一分钟的语音，同时看设备日志里这一分钟边界附近有没有 codec 的 I2C 报错或 `shtc3 read err`；有则给 SHTC3 读取加「音频播放期间跳过本次读取」的避让。

**风险**：riskTier: low——只是补一次真机确认，不确认期间的代价是潜在的音频中断没有被观察到。
