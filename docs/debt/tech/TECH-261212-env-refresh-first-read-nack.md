---
id: TECH-261212-env-refresh-first-read-nack
title: SHTC3 供电切换复位后的第一次定时读取被传感器拒绝（两次实测，原因未查明）
domain: tech
status: deferred
severity: SHOULD
owner: dev-loop
trigger: 下一个动 SHTC3 读取路径（ReadShtc3）的固件包；或真机日志中 shtc3 read err 再次出现
opened: 2026-12-12
paths: [firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc, firmware/main/env_sensor.c]
source: [delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-evidence/kplog-env-battery-refresh-261212-b.txt, delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-round-notes.md]
---

**证据**：设备日志中两次出现 `i2c.master: I2C transaction unexpected nack detected` 后跟 `shtc3 read err=ESP_ERR_INVALID_STATE`，时间分别是 2026-12-12 11:44:02（开机后 14.8 秒）和 12:16:00（开机后 59.7 秒）。两次都是设备因供电切换复位之后的第一次定时读取；同一时段其余约 30 次定时读取全部成功。两次设备都保留了上一次读数，没有隐藏温湿度，下一分钟恢复。日志时间显示这两次拒绝出现在时钟重注入日志之后约 10 毫秒，早于代码中 20 毫秒等待走完的时刻，这一点没有得到解释。

**影响面**：目前对使用没有影响。若拒绝变得频繁，首页温湿度会较多时间停留在上一次读数；连续三次失败才会隐藏。

**建议改动**：读取被拒绝时再等待一段时间（约 15 毫秒）重试一次，两次都失败才计为一次失败；改之前先在真机上确认拒绝到底发生在唤醒命令还是读命令上。

**风险**：riskTier: low——改动限于 `ReadShtc3` 一个函数，失败计数与隐藏规则不变；代价是每分钟多占用一次主循环任务片刻。
