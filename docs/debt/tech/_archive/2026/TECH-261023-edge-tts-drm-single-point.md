---
id: TECH-261023-edge-tts-drm-single-point
title: TTS 单点外部依赖——Edge TTS DRM 参数被微软滚动收紧（7.2.6 全量 403、设备卡思考页），发现靠真机报障、无可用性探针、备选 TTS 未接通
domain: tech
status: closed
severity: SHOULD
owner: 主线程（运维面）+ human（备选 TTS 选型）
trigger: 下次动 server/deploy 部署面 / TTS 面选型前；或 edge-tts 再爆版本淘汰
opened: 2026-10-23
closed: 2026-12-12
closedBy: 261212-deploy-observability-live-fix
paths:
  - server/deploy/engine-patch/edge-tts-731/
  - server/deploy/docker-compose.yml
  - server/deploy/manifest.yaml
source: "261022-m5-k2b 部署轮 live 实测（human 持板报「卡在思考页」，2026-10-23）"
---

## 现象与根因

2026-10-23 14:48 起（P2 持久会话部署轮真机语音回合），Edge TTS 全量 403（`WSServerHandshakeError: 403 Invalid response status`，`speech.platform.bing.com`），每段语音 5 次重试全败 → 无音频回传 → 设备卡思考页。判别过程：ECS 时钟与 NTP 精准同步（排除时钟漂移）；edge-tts 7.2.6 容器内 3/3 稳定 403（排除瞬时抖动）；同日 13:40 P5 实测 TTS 正常（13:40–14:48 之间微软侧收紧了 `Sec-MS-GEC` 参数校验）；本地机器同库 7.3.1 合成成功 → 升级容器内 edge-tts 7.2.6 → 7.3.1 后 403 消失。**根因 = edge-tts DRM 参数被微软滚动收紧，旧版本参数集被拒**。

## 已落处置（20261023 live 热修，随批回流）

- 容器内 pip 升级 edge-tts 7.2.6 → 7.3.1 + 引擎重启（即时解除）。
- 耐久化载体：`server/deploy/engine-patch/edge-tts-731/`（wheel 原样解包，与 ECS 载体逐字节同源）+ docker-compose 两条 bind-mount 阴影容器 site-packages（`edge_tts` + `edge_tts-7.3.1.dist-info`）+ manifest 16 条 `restart: none` 登记——`docker compose up -d` 重建镜像不再回退 7.2.6。

## 风险余量（为什么本条保持 open）

1. **TTS 单点外部依赖**：微软可再次收紧 DRM（下一次版本淘汰只是时间问题）。carrier 只解决「重建不回退」，不解决「7.3.1 本身被淘汰」。
2. **发现路径靠真机报障**：日常无 TTS 可用性探针，故障发现 = 孩子卡思考页。
3. **备选 TTS 未接通**：box 上现有凭据（DashScope key / ALIYUN NLS appkey+token）均无可直插的 TTS 路径（compatible-mode /audio/speech 404；NLS TTS 要 AK/Secret 签名对）；备选切换需 human 选型新凭据。

## 候选修法（任一或组合）

- **可机判监控**：每日 drift timer 里加一条容器内 edge-tts 合成探针（3 秒内非 403 即绿），漂移告警先于人耳发现。
- **版本升级通道**：把 carrier 的 wheel 来源、升级步骤写进部署 runbook（本轮全靠现场判别，下次照方抓药 10 分钟内解除）。
- **备选 TTS 接通**：human 选型（DashScope CosyVoice WebSocket 新 provider / 腾讯 / 火山等），engine-patch 同款方式落第二 TTS 并在 .config.yaml 留热切换开关。

## 关联

- 部署形态先例：`docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md`（bind-mount + manifest 漂移护栏同族）
- 事件记账：`delivery/workstreams/device-memory-overhaul/progress.md` 2026-10-23 P2 部署轮节

---

**2026-12-11 包一仓内已交付（append）**：`261211-deploy-observability-batch` 落地主动探针与告警链路——`server/deploy/tts_probe.py` + 独立 `kidpal-tts-probe.service/.timer`（每 6h :41 错开整点、`Persistent=true`；容器内经 `docker exec` 调 `edge_tts.Communicate().stream()`，green/red/unknown 三态、连续 3 次 unknown 升级 red，落独立 `tts-probe.json`）；`server/deploy/openclaw-patch/ops_alert_gate.py` + `ops-alert.trigger.js` + manifest `cron_jobs` 增 `kidpal-ops-alert`（每小时，指纹去重 + 确认状态件，确认前不重复推送，经 QQ 告知家长）。这补上了「发现靠孩子卡思考页」的缺口：TTS 不可用由机械探针主动发现并经 QQ 通知，而非等真机报障。备选 TTS 接通（阿里云 DashScope）由包二 `261211-dashscope-tts-backup` 承接。**status 维持 `deferred`、不填 closedBy**——live 门只认 live 证据：DOB-L1 手动探针 green（edge 7.3.1）/ DOB-L3 list-timers 见下一跳 / DOB-L4 告警闸演练确认 QQ 可达落 `live-evidence.md` 后，由主线程翻 closed 或按证据降级。

**2026-12-11 包二仓内已交付（append）**：`261211-dashscope-tts-backup` 把「备选 TTS 未接通」这条风险从「需 human 临时写代码」降为「人工改一个开关 + 重启」——① `server/deploy/provider.config.yaml` 增备份 TTS 声明块（`type: alibl_stream` / `model: qwen-audio-3.1-tts-flash` / `voice: longanhuan_v3.1` / `format: pcm`，休眠态）；② `server/deploy/apply-xiaozhi-overlay.sh` 的 `selected_module.TTS` 改由 `KIDPAL_TTS_SELECTED` 开关决定（默认 `EdgeTTS`，从 `secrets.env` 读；非法值 / 选中备份但 `DASHSCOPE_API_KEY` 为空 → 写产物前 fail-closed 拒绝渲染，避免语音全哑），`TTS.AliBL` 块与 `EdgeTTS` 并存恒渲染；③ `server/deploy/manifest.yaml` 的 `.config.yaml` 锚集增备份锚（`AliBL` / `qwen-audio-3.1-tts-flash`）；④ `server/deploy/tts_probe.py` 扩第二目标（`--target alibl`，模型/音色/格式从 live 渲染产物读、密钥经 `docker exec -e` 注入不进命令行、先验容器内 `core/providers/tts/alibl_stream.py` 在位、主备同轮加探，主路径红=urgent / 备份红=warning）；⑤ `server/deploy/README.md` 切换/回切/回退手册。消费方 = 引擎 TTS provider + systemd 探针；切换语义 = **人工切换 + 机械发现**（不做自动故障转移），切换需重跑 overlay + `docker restart` 引擎（设备断连几秒自愈，human 2026-12-11 已授权）。**status 维持 `deferred`、不填 closedBy**——**剩余 live 切换演习**（改 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart` → 探针 alibl green → human 听音 → 触发一轮出画面对话确认 display 下发正常 → 切回 Edge 复验）证据落 `live-evidence.md` 后，由主线程评估本条**结项 / 降级**（另注：本包备份降级告警写 `tts-probe-alibl.json`（severity=warning）+ systemd failed，但**未接入 QQ 告警闸**——`ops_alert_gate` 当前只读 edge 主路径槽，属本包清单外、未扩）。live 门只认 live 证据。

**2026-12-12 live 结项（append）**：探针、告警闸与备份切换的 live 证据已落。
- 探针：`kidpal-tts-probe.service` 两次 exit 0（03:45 首铺后 / 07:26 修复部署后）；`tts-probe.json` edge green 11,952 bytes / edge-tts 7.3.1；`tts-probe-alibl.json` alibl green（切换演习 72,960 bytes；longwan 重钉后 96,000 bytes）。timer next 2026-12-12 12:41（6h 间隔）。
- 告警闸：`kidpal-ops-alert` cron 已创建（every 1h，trigger 内联，delivery none）；手工 `ops_alert_gate.py` → `fire:false`（无未确认告警）。
- 切换演习（2026-12-12 03:47）：`KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart` → alibl green；**human 持板确认设备出声、display 画面正常下发、播报未混入原始 display 内容**（双流 provider × display 剥离配合通过）；音色 `longanhuan_v3.1` 不合产品定位，已回切 EdgeTTS。
- 音色重选：12 个官方候选样音试听，human 选定 `longwan_v3.1`；`261212-deploy-observability-live-fix` 已把 provider.config / overlay 同步重钉并部署（2026-12-12 07:25），渲染产物 `voice: longwan_v3.1`，alibl 探针 green 96,000 bytes。
- 结论：「TTS 单点、发现靠孩子、备选未接通」三项均已闭合：主动探针 + 独立 timer + 告警闸；备份路径人工切换已验证功能面；音色按 human 听音定选。本条 closed，closedBy = `261212-deploy-observability-live-fix`（含 `261211-deploy-observability-batch` + `261211-dashscope-tts-backup`）。残余：alibl 红与 engine-patch 真实漂移仍不进 QQ（human 2026-12-12 已裁另起小包扩接）；`longwan_v3.1` 的设备端出声未单独再跑人工听音（human 已听同模型同音色样音并选定；provider 功能面已由切换演习 + 两次探针 green 背书）。
