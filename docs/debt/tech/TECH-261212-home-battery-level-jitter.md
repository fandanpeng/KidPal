---
id: TECH-261212-home-battery-level-jitter
title: 首页电量读数在相邻百分比之间抖动，偶发下跳约 10%
domain: tech
status: deferred
severity: COULD
owner: dev-loop
trigger: 下一个动电量读取（ReadBatteryLevel）或首页电量显示的固件包
opened: 2026-12-12
paths: [firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc]
source: [delivery/taskpackages/261212-home-env-battery-periodic-refresh/device-evidence/kplog-env-battery-refresh-261212-b.txt]
---

**证据**：设备日志中每分钟的电量刷新值在 2026-12-12 11:44 到 12:16 之间依次出现过 97、96、97、87、96、98、97、98、97、98、97、98、97、98、97、88、87、86、86、84、89、97。多数时候在 97 与 98 之间交替，间或有 84 到 89 的下跳。日志行 `battery_refresh` 因此几乎每分钟打印一次。

**影响面**：`261212-home-env-battery-periodic-refresh` 把首页电量改为每分钟更新后，这种抖动会直接体现在屏幕上，电量数字会在相邻两个数之间来回变化，偶尔明显下跳。此前首页电量停在开机值，所以看不到。这是电量测量本身的不稳定。

**建议改动**：对电量读数做平滑或设置变化死区（例如变化不足 3 个百分点时不更新显示），同时让 `battery_refresh` 日志只在越过死区时打印。

**风险**：riskTier: low——只影响首页显示的电量数字，不影响充电检测和低电处理；死区过大会让真实掉电显示滞后。
