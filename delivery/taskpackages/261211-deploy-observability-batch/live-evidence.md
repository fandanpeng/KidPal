# live-evidence · 261211-deploy-observability-batch

> 执行者：主线程（human 2026-12-11 授权设备断开）。ECS 实跑，时间 CST。
> 注：本包首铺时的新脚本存在默认路径缺陷（compose 相对路径按 deploy-clone 展开），由 `261212-deploy-observability-live-fix` 修复并重新部署；下列证据以修复后（部署 commit `78734b21`）为准，pre-fix 形态对照一并记录。

## DOB-L1 手动探针

- 2026-12-12 03:45（首铺后）：`systemctl start kidpal-tts-probe.service` → 主路径 **green**（edge 11952 bytes，edge-tts 7.3.1）；备份槽当时 red（`DASHSCOPE_API_KEY 为空`，根因 = 探针默认 secrets 路径指向 deploy-clone，已由 261212 修复）。
- 2026-12-12 07:26（修复部署后）：service `status=0/SUCCESS`；`tts-probe.json` edge **green** `11952` / `7.3.1`；`tts-probe-alibl.json` alibl **green** `96000`。
- timer：`kidpal-tts-probe.timer` next `2026-12-12 12:41:00 CST`（`OnCalendar=*-*-* 00/6:41:00`，`Persistent=true`）。

## DOB-L2 部署后自检 + engine-patch 机械断言

- **pre-fix**（03:42，deploy-clone @ e69919ca）：`deploy.sh --first-run` 自检 = 5 mount 假红 + 1 digest 假红 + 1 cron 漂移；`engine-patch.json` `drift 6`；`deploy-drift.json` drift 1。
- **post-fix**（07:25/07:26，deploy-clone @ 78734b21）：`deploy.sh --first-run` 后 engine-patch 段 **OK / drift 0**；创建 cron 后无 env 跑 `verify-deploy.sh` → **`VERIFY_RC=0` / `{"drift_count": 0}` / engine-patch OK**（挂载全在位、字节一致、edge-tts 7.3.1、标记行在场）。
- 每日 `kidpal-deploy-drift.timer`：04:17 的 pre-fix 运行 failed（预期）；下一跳 `2026-12-13 04:17:00 CST` 应绿。

## DOB-L3 timer 下一跳

- `systemctl list-timers kidpal-deploy-drift.timer kidpal-tts-probe.timer` 两条均在册，下一跳分别为 `2026-12-13 04:17:00` 与 `2026-12-12 12:41:00`（CST）。
- 首铺后 `kidpal-tts-probe.timer` 曾为 disabled（旧 `deploy.sh` 的 `2>/dev/null || true` 吞错）；主线程 03:46 手工 `enable --now`，现已 enabled/active。261212 包已让该失败可见（WARN）。

## DOB-L4 告警闸

- `kidpal-ops-alert` cron 已创建（id `28180914-a8c0-4151-ba6d-89044f40dbc6`，every 1h，isolated，delivery none），trigger = `ops-alert.trigger.js` 内联。
- 手工跑 `ops_alert_gate.py` → `{"fire":false,"state":{"notified":{},"checked_at":"2026-12-11T23:26:50+00:00"}}`（无未确认告警，符合预期）。
- **QQ 实际投递路径未演练**：fire:false 不触发消息；要验证 QQ 可达需人为制造一条真实告警，会向家长 QQ 发送一条真实通知。未在未征得 human 同意前做。归残余项（后续告警闸扩展小包的 live 验收一并覆盖）。

## 残余

- QQ 投递路径未实测（见 DOB-L4）。
- `launch-card` 申报行 advisory（supervisor 非阻断）。
- 告警闸目前只读 `deploy-drift.json` 与 edge 槽；engine-patch 真实漂移与 alibl 红不推送（human 2026-12-12 已裁另起小包扩接）。