# live-evidence · 261211-dashscope-tts-backup

> 执行者：主线程 + human 持板（human 2026-12-11 授权「现在设备没人用，断了没关系」）。ECS 实跑，时间 CST。

## DTB-X5 切换演习（2026-12-12 03:47–03:50）

1. `secrets.env` 备份 → `/opt/kidpal/deploy-backups/secrets-20261212-034728.env`（600）；追加 `KIDPAL_TTS_SELECTED=AliBL`。
2. 重跑 `apply-xiaozhi-overlay.sh` → 渲染产物 `selected_module.TTS: AliBL`；`docker restart xiaozhi-esp32-server`（03:47:29 起，新容器 `d67ace1c…`，设备数秒后自动重连，四条 `patch active` 标记行在场）。
3. 备份探针（`KIDPAL_SECRETS` 指向 live secrets，绕开当时未修的默认路径缺陷）→ **alibl green，72,960 bytes**；两槽状态件均刷新为 green。
4. **human 持板验收（2026-12-12）**：设备出声、触发一轮出画面（查字/课表/积分）对话——**display 画面正常下发、播报未混入原始 display 内容**（双流 provider × display 剥离配合通过）；**音色 `longanhuan_v3.1` 判定「太叼，不适合产品定位」**。
5. 回切：`KIDPAL_TTS_SELECTED=EdgeTTS` → 重跑 overlay → `docker restart` → 探针 edge + alibl 双绿（edge 11952 / alibl 72960），标记行 8 条（两次建连 × 4）。

## 音色重选与二次部署（2026-12-12 04:00–07:26）

- 用同一模型 `qwen-audio-3.1-tts-flash` 生成 12 个官方候选音色样音（同句「你好呀，我是小伴，今天我们一起读个故事吧。」，容器内 DashScope 双流 WS 合成，24kHz mono PCM → WAV），human 试听后选定 **`longwan_v3.1`（龙婉，细腻柔声）**。
- `261212-deploy-observability-live-fix` 将 `provider.config.yaml` 与 overlay 渲染字面同步改为 `longwan_v3.1`，并入 `deploy.sh --first-run`（2026-12-12 07:25，deploy-clone @ 78734b21）。
- 渲染产物 `.config.yaml`：`voice: longwan_v3.1`（AliBL 块，休眠态）；`selected_module.TTS: EdgeTTS`（默认主路径不变）。
- 备份探针（默认调用形态，无 `KIDPAL_SECRETS` 覆盖）→ **alibl green，96,000 bytes**；说明新默认 secrets 路径与新音色均生效。

## 残余

- `longwan_v3.1` 的**设备端出声**未单独再跑一轮人工听音（human 听了同模型同音色样音并选定；provider 功能面已由 `longanhuan_v3.1` 切换演习 + 两次 alibl 探针 green 背书）。如需最终音色实物确认，可在下次窗口再切一次 AliBL 听音。
- 备份降级（`tts-probe-alibl.json` severity=warning + systemd failed）仍不进 QQ 告警闸；human 2026-12-12 已裁另起小包扩接 engine-patch 与 alibl 两来源。
- 切换仍为人工（改 `KIDPAL_TTS_SELECTED` + 重跑 overlay + 重启），不做自动故障转移——设计与需求一致。