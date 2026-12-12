---
id: TECH-261212-power-source-switch-reboot
title: 设备在插上或拔掉电源时都会重启
domain: tech
status: deferred
severity: SHOULD
owner: human
trigger: human 决定是否处理；下一个涉及供电或电源管理的固件包
opened: 2026-12-12
paths: []
source: [delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-round-notes.md]
---

**证据**：human 2026-12-12 实测反馈「重启是每次电源方式变化就会重启，插上电源，拔掉电源都会重启」。设备日志同段时间内有两次开机，分别发生在 11:43:48（数据线拔掉约 17 秒后）和 12:15 左右，两次开机之前都没有崩溃或错误日志。设备日志不保存复位原因。

**影响面**：每次改变供电方式，设备都会中断当前行为（播放、对话）并重新启动。这是供电切换时的复位行为，不是 `261212-home-env-battery-periodic-refresh` 引入的。

**建议改动**：先取证再定方向——在启动日志里打印复位原因寄存器，插拔电源各复现一次，看是欠压复位还是看门狗等其它原因；若确认是供电切换瞬间的欠压，再由 human 决定走硬件供电设计还是软件侧的欠压阈值配置。

**风险**：riskTier: medium——取证本身没有风险；软件侧若调欠压阈值，阈值不当会让设备在低电量时失去保护。是否处理由 human 裁定。
