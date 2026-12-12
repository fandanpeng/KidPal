# live-evidence · 261212-ops-alert-coverage

> 执行者：主线程（human 2026-12-12 批准 Lite/low 与一次带测试标识的真实 QQ 端到端投递）。ECS 实跑，时间 CST。

## 部署

- PR #75 合并（origin/main `0a9a9e10`）后跑**普通通道** `cd /opt/kidpal/deploy-clone && bash server/deploy/deploy.sh`（2026-12-12 08:08）：
  - 部署前漂移核验 `{"drift_count": 0}` + engine-patch `OK`；
  - 铺放 `server/deploy/openclaw-patch/ops_alert_gate.py`（restart:none）；引擎面无变更，不跑 overlay、不重启引擎；
  - 部署后自检 `{"drift_count": 0}` + engine-patch `OK`；`DEPLOY OK @ 0a9a9e10…`（快照 `/opt/kidpal/deploy-backups/20261212-080838`）。
- live 与 deploy-clone 的 `ops_alert_gate.py` md5 一致（`285ff437…`）。
- 普通 `deploy.sh`（不带 `--first-run`）自 PR #74 的路径修复后首次走通，部署自锁解除。

## OAC-L1 隔离演练（零 QQ）

临时目录构造状态件 + 隔离确认状态件（`KIDPAL_ALERTS_DIR` / `KIDPAL_OPS_ALERT_STATE` 指向临时目录），真跑部署后的闸：

| 步骤 | 结果 |
|---|---|
| L1a `engine-patch.json` drift（2 findings） | `fire:true`，message 含 `drift_count=2` 与 `eng-1` / `eng-2`；`notified` 含两枚 `engine:` 指纹 |
| L1b 同输入回灌 state | `fire:false`（去重成立） |
| L1c `tts-probe-alibl.json` red / warning | `fire:true`，message 含「TTS 备份探针判红（警告 warning，target=alibl）」与 reason |
| L1d 两新来源转绿 + 回灌旧 state | `fire:false`，`notified` 清空 |
| L1e 两个新状态件缺失 | `fire:false`，退出 0 |

`SUMMARY pass=6 fail=0`（L1a 两项断言 + L1b/L1c/L1d/L1e）。注：L1c 复用了 L1a 的目录，message 同时带 engine 两条，属演练脚本目录复用，非闸缺陷。

## OAC-L2 真实 alerts 目录

- `/opt/kidpal/venv/bin/python3 /opt/kidpal/openclaw-patch/ops_alert_gate.py` → `{"fire":false,"state":{"notified":{},"checked_at":"2026-12-12T00:09:58+00:00"}}`。

## OAC-L3 真实 QQ 端到端（human 已批准，带测试标识）

- 备份真实 `engine-patch.json` 与 `ops-alert-state.json` → `/opt/kidpal/deploy-backups/oac-l3-20261212-081054/`。
- 写入合成 `engine-patch.json`：`status=drift` / `drift_count=1` / finding `test oac-e2e-test`，detail =「【测试】告警闸端到端投递演练（2026-12-12 OAC-L3），非真实故障，请忽略」。
- 闸预检 → `fire:true`，message 即上述测试文案。
- `openclaw cron run 28180914-a8c0-4151-ba6d-89044f40dbc6`（手动触发）。
  - 第一次尝试：入队后 3 秒即恢复状态件，trigger 评估时已看到干净状态，agent 回合结论「All monitored signals are green / NO_REPLY」，未发消息——属演练时序竞态，不是闸缺陷。
  - 第二次尝试（等回合跑完再恢复）：run `manual:…:1797034353026:2`，`status=ok` / `completionStatus=succeeded`；agent 回合摘要 =「判决 fire:true，唯一告警来自 engine-patch.json 的演练条目 oac-e2e-test……已按告警闸正常流程经 QQ 私聊发给爸爸（accounts.dad），消息中明确标注为测试演练、非故障」。
  - **human 2026-12-12 确认「收到 qq 消息」**。
- 演练后恢复两份真实状态件；闸复核 → `{"fire":false,"state":{"notified":{}}}`，测试指纹未残留。
- `kidpal-ops-alert` 作业状态 ok，下一次自然运行按 every 1h 继续。

## 残余

- 状态件新鲜度：`engine-patch.json` 每日 04:17 与部署时刷新、`tts-probe-alibl.json` 每 6 小时刷新；恢复后到下一次刷新前文件仍为旧值，但指纹已记入 notified 不会重复推送。
- 手动 `openclaw cron run` 是 debug 通道，即使 trigger 不 fire 也会跑一个 agent 回合（消耗一次模型调用）；端到端演练应等回合结束再恢复状态件。
- 架构文档批（spine 顺序4）仍待 `/arch-change`。