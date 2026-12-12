---
id: TECH-261212-shtc3-self-heat-compensation-decision
title: 首页温度读数是否对模组自身发热做补偿（厂商驱动减 4 °C），待 human 裁定
domain: tech
status: deferred
severity: COULD
owner: human
trigger: 拿到设备读数与参考温度计的对比数据之后
opened: 2026-12-12
paths: [firmware/main/env_sensor.c]
source: [delivery/taskpackages/261212-home-env-battery-periodic-refresh/plan.md]
---

**证据**：参考树厂商驱动 `C:/AI/KidPal/ESP32-S3-RLCD-4.2-Demo/02_ESP-IDF/05_I2C_SHTC3/components/port_bsp/i2c_equipment.cpp` 的 `Shtc3_CalcTemperature` 在换算时减去固定补偿量 `SHTC3_PETP_VOL = 4`，即把读到的温度减 4 °C，说明厂商认为模组自身发热会使读数偏高约 4 °C。本仓固件不做补偿。human 2026-12-12 口头确认室内温度读数合理，但没有与参考温度计做定量对比。

**影响面**：如果模组自发热确实使读数偏高几度，首页显示的「屋里多少度」会偏暖。

**建议改动**：把设备放在室温稳定的环境里与参考温度计并排放置半小时，比较两者读数；若设备持续偏高 2 °C 以上，再决定是否加固定补偿或按工作时间做补偿。是否补偿由 human 决定。

**风险**：riskTier: low——目前不改代码；补偿量选错会让读数偏低，所以先取数据后决定。
