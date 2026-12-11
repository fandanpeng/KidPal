# live-evidence · 261212-deploy-observability-live-fix

> 执行者：主线程（human 授权「现在设备没人用，断了没关系」，2026-12-11）。所有命令在 ECS（8.137.91.16）实跑，时间 = CST（UTC+8），除标注 UTC 者。
> 部署源：`/opt/kidpal/deploy-clone`；部署 commit = `78734b21c250b816fb5174af8ea980eaae75500a`（PR #74 merge）。

## DOL-L1 干净 verify（默认调用形态，无任何 env）

- 2026-12-12 07:25 部署：`cd /opt/kidpal/deploy-clone && bash server/deploy/deploy.sh --first-run`
  - checkout `78734b21`；铺放 `provider.config.yaml`（restart:engine）与 `apply-xiaozhi-overlay.sh`；overlay 重渲染 `.config.yaml`（2874 bytes）；`docker restart xiaozhi-esp32-server`。
  - 部署后自检：`{"drift_count": 1}`（仅 `[cron] kidpal-ops-alert` 缺失）→ deploy 以 fail-loud 退出 1，符合 plan §6 预期。
  - **engine-patch 段：`OK engine-patch: 挂载全在位、字节一致、edge-tts 7.3.1、标记行在场` / `{"status":"ok","drift_count":0}`**——路径修复在默认形态生效。
- 2026-12-12 07:26 创建 `kidpal-ops-alert` cron 后，无 env 跑：
  `cd /opt/kidpal/deploy-clone && bash server/deploy/verify-deploy.sh`
  → `{"drift_count": 0}`、`OK engine-patch ...`、`{"status":"ok","drift_count":0}`、**`VERIFY_RC=0`**。
  （原包 DOB-L2 至此真正闭合。）

## DOL-L2 探针双槽

- `systemctl start kidpal-tts-probe.service` → `Process ... (code=exited, status=0/SUCCESS)`；
  `tts-probe.json`：edge **green**，`audio_bytes=11952`，`edge_tts_version=7.3.1`；
  `tts-probe-alibl.json`：alibl **green**，`audio_bytes=96000`，`reason=""`（密钥走新默认路径 `DEFAULT_ENGINE_DEPLOY_DIR/secrets.env`，无需 `KIDPAL_SECRETS` 覆盖）。
- timer：`kidpal-tts-probe.timer` next `2026-12-12 12:41:00 CST`；`kidpal-deploy-drift.timer` next `2026-12-13 04:17:00 CST`。

## DOL-L3 timer 启用面

- 本次部署由旧 `deploy.sh` 执行（checkout 后新脚本未在本轮加载），timer 段无输出；`kidpal-tts-probe.timer` 在 03:42 首铺后为 disabled，主线程已手工 `systemctl enable --now`（2026-12-12 03:46），当前 enabled/active。
- 新 `deploy.sh` 的 WARN 可见分支已入仓（DOL-A5 源锚）；真实失败路径待下一次首铺复现时按 WARN 排查。

## DOL-L4 告警闸与渲染产物

- `openclaw cron list` 见 `kidpal-ops-alert`（id `28180914-a8c0-4151-ba6d-89044f40dbc6`，every 1h，isolated，delivery none），trigger 内联 `ops-alert.trigger.js`（806 chars），与盘上文件一致。
- `/opt/kidpal/venv/bin/python3 /opt/kidpal/openclaw-patch/ops_alert_gate.py` → **`{"fire":false,"state":{"notified":{},"checked_at":"2026-12-11T23:26:50+00:00"}}`**。
- 渲染产物 `.config.yaml`：`selected_module.TTS: EdgeTTS`；AliBL 块 `voice: longwan_v3.1`；注释行为字面 `# ... 密钥经 secrets.env 注入 $DASHSCOPE_API_KEY。`；真密钥出现次数 **2**（AliBL `api_key:` + Qwen3ASRFlash `api_key:`），含密钥的注释行数 **0**。

## 前后对照（同一 live，pre-fix → post-fix）

- 03:42（旧脚本）自检：5 条 mount 假红 + 1 条 digest 假红；`engine-patch.json` `drift 6`；`deploy-drift.json` drift 1（缺 cron）。
- 04:17 每日检查（旧脚本）：drift service failed；`deploy-drift.json` drift 1（cron）；`engine-patch.json` 仍 drift 6。
- 07:25/07:26（新脚本）：engine-patch OK / drift 0；干净 verify exit 0；两槽探针 green；告警闸 fire false。

## 残余

- `launch-card` 验证形态申报行 advisory 1 条（supervisor 非阻断）。
- DOL-A1/A3 的 host 路径假设只在开发机成立，ECS 不跑离线验收。
- alibl 红仍不进 QQ 告警闸（human 2026-12-12 已裁另起小包扩接 engine-patch 与 alibl 两来源）。