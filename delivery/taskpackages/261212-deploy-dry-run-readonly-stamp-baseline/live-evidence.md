# 线上核对证据 · 261212-deploy-dry-run-readonly-stamp-baseline

> 执行者 = 主线程（plan §5.2 的 DRY-L1..L5 归部署轮，loop 内不执行）。时间 2026-12-12 21:08–21:10（北京时间），ECS 主机。
> 发布路径 = 本地 main `39bed017` 经 `release-pr.mjs --publish` 推 `release/261212-14`、PR #86 由 human 在 GitHub 合并（合并提交 `effd0a01`）、本地 main `--sync` 追平。

## 部署

- 部署前核对：`/opt/kidpal/deploy-clone` HEAD = `3c70c8d2`，等于 `/opt/kidpal/.deployed-commit` 记录的提交；部署前漂移核验 `drift_count: 0`。
- 执行 `bash server/deploy/deploy.sh`（不带参数，未带 `--dry-run`、未带 `--first-run`）。承载本次修复的这一次部署，其部署前核验运行在旧版脚本上；部署后自检运行在新版脚本上。
- 结果：`deploying commit effd0a01a06a22d925b407ea60b0152ed3455321`；铺放清单「无变更条目」（两个脚本不在 manifest 内，直接从克隆工作树运行）；引擎面无变更，前端与引擎均未重启。部署后自检输出 `核验基准：戳记录的已部署提交（/opt/kidpal/.deployed-commit）effd0a01…`，`drift_count: 0`，engine-patch 核验通过；`DEPLOY OK @ effd0a01…（快照 /opt/kidpal/deploy-backups/20261212-210815）`。

## 逐项核对

| 编号 | 核对内容 | 实测 | 结论 |
|---|---|---|---|
| DRY-L1 | 新脚本跑 `deploy.sh --dry-run`，克隆 HEAD 前后一致、戳不变、无服务重启 | 空跑前 HEAD `effd0a01`；输出「dry-run：目标提交 effd0a01…；部署克隆 HEAD 保持 effd0a01… 不变（不 checkout）」与「预览基于目标提交 effd0a01…（origin/main）」；空跑后 HEAD `effd0a01`，戳 `commit=effd0a01…`；`kidpal-front.service` 的启动时间仍是 14:26:55（未重启） | PASS |
| DRY-L2 | 空跑之后紧接不带参数的正式部署，部署前核验不报漂移 | 部署前核验 `{"drift_count": 0}`，输出无 `REFUSE`，`DEPLOY OK @ effd0a01…`（快照目录 `20261212-210910`） | PASS |
| DRY-L3 | 不带参数跑 `verify-deploy.sh --no-alerts`，输出显示基准来自戳记录且漂移为 0 | `核验基准：戳记录的已部署提交（/opt/kidpal/.deployed-commit）effd0a01…`；`{"drift_count": 0}`；engine-patch 核验通过 | PASS |
| DRY-L4 | 手动触发 `kidpal-deploy-drift.service`，报告里的基准提交等于戳里的提交，漂移为 0，告警闸不发送 | 服务退出码 0；`deploy-drift.json` = `{"checked_at": "2026-12-12T13:10:08+00:00", "repo_commit": "effd0a01a06a22d925b407ea60b0152ed3455321", "base_source": "stamp", "drift_count": 0, "findings": []}`，与戳记录的提交一致；`ops_alert_gate.py` 输出 `{"fire":false, …}`（运行时把它的通知记录位置改指到临时文件并已删除，未改动真实的通知记录） | PASS |
| DRY-L5 | 当晚 04:17 巡检后的 `deploy-drift.json` 同样为 0 | 尚未到巡检时间，待次日确认 | 待确认 |

## 说明

- 本次发布区间（`3c70c8d2..effd0a01`）内 manifest 清单条目零变化，所以部署没有铺放任何文件，也没有重启前端或引擎，设备连接不受影响。
- 部署前没有在服务器上跑旧版脚本的空跑预览：旧版的空跑会移动部署克隆的提交，正是本次修复的起因。部署影响范围改为在本地比对两个提交之间的清单条目得出。
- DRY-L5 由当晚的定时巡检产生，次日查看 `/opt/kidpal/alerts/deploy-drift.json` 的 `drift_count` 是否为 0 即可确认。
