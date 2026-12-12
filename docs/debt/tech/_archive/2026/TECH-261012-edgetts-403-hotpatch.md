---
id: TECH-261012-edgetts-403-hotpatch
title: Edge TTS 微软端全线 403（speech.platform.bing.com 2026-10 拒旧宿主）致设备语音全哑——容器热补丁切 api.msedgeservices.com 端点已恢复，耐久化（补丁进部署源）未落
domain: tech
status: closed
severity: MAJOR
owner: 主线程/dev 批（耐久化补丁进部署源：engine-patch 载体或镜像 requirements 钉 edge-tts>=7.2.9+patch）
trigger: 下一次部署面 / 容器重建轮跑 TTS 合成探针——绿即核销（7.3.1 carrier 已在仓，旧端点热补丁已非耐久化载体）；或 edge-tts 再现 403
opened: 2026-10-12
closed: 2026-12-12
closedBy: 261212-deploy-observability-live-fix
paths: ["server/deploy/engine-patch"]
source: 2026-10-12 真机轮三源对账：设备侧零语音（串口 c:/tmp/hv5-realtime-round.log）+ 引擎 Edge TTS 403 ×25（docker logs 13:30:38-13:31:11 每句 5 重试全败）+ rany2/edge-tts issue #491（2026-10-12 开，定位微软端变更）
---

**事件**：2026-10-12 08:36（最后一次成功）至 13:30:38（首次 403）之间，微软端 `speech.platform.bing.com` 开始对合成 WebSocket 全线 403（`Invalid response status`）——EdgeTTS 的 `Sec-MS-GEC` 令牌校验被微软侧作废（2026-10 起多国生效、10-12 起美国也挂，rany2/edge-tts #490/#491）。引擎每句语音 5 重试全败 → **设备零语音输出**（孩子问天气，答案卡在 TTS 层，与 261012-kidpal-realtime-facts 的 prompt 改动无关——该批未触 TTS 面）。最新发布版 7.2.8 同样 403。

**热补丁（2026-10-12 已生效）**：按 issue #491 修法，容器内 `edge_tts/constants.py` 的 `WSS_URL` 从 `wss://speech.platform.bing.com/consumer/speech/synthesize/readaloud/edge/v1?TrustedClientToken=...` 改为 `wss://api.msedgeservices.com/tts/cognitiveservices/websocket/v1?Ocp-Apim-Subscription-Key=...`（Edge 155 新合成通道，接受旧令牌走 Ocp-Apim-Subscription-Key 头；VOICES 列表仍在旧宿主，不动）——容器内探针出声 11232 字节、引擎重启加载后真机语音恢复（14:27 轮语音生成成功 ×8）。

**耐久化缺口（本条目主体）**：热补丁在容器层，**容器重建/镜像更新即丢失**。修法候选：① `server/deploy/engine-patch/` 载体加 constants.py 补丁（overlay 应用时落）；② 镜像构建 requirements 钉 `edge-tts @ fix 版`（等 #491 发版后钉 >=修复版）；③ 两手都要（patch 兜底 + 版本钉追新）。验收 = 容器重建后 TTS 探针仍出声。

---

**对账注记（2026-11-22，主线程，append）**：耐久化的事实面已变——2026-10-23 起入仓的 7.3.1 DRM-fix carrier 已成为兜底（`server/deploy/engine-patch/edge-tts-731/` 全包 + `server/deploy/manifest.yaml:104` 起 16 条登记 + docker-compose 两条 site-packages bind-mount 阴影），其 `constants.py` 仍走 `speech.platform.bing.com`；即本条 2026-10-12 的端点热补丁（改 `api.msedgeservices.com`）**已不是耐久化的载体**，真正兜底 = 版本升级 + 载体重铺。本条不结项：缺一次「容器重建后 TTS 合成仍出声」的执行证据。trigger 已刷新为下一次部署 / 容器重建轮跑探针；若同批落 TECH-261023-edge-tts-drm-single-point 的每日探针，两条可一并闭账。

---

**2026-12-11 包一仓内已交付（append）**：`261211-deploy-observability-batch` 落地了「容器重建后 TTS 合成复证」的机械执行面——`server/deploy/tts_probe.py` + 独立 `kidpal-tts-probe.timer`（每 6h :41 错开整点）在引擎容器内经 `docker exec` 调 `edge_tts.Communicate().stream()` 合成一小段，green/red/unknown 三态落 `tts-probe.json`；同时 `server/deploy/engine_patch_check.py` 核容器内 `edge_tts.__version__` 与 `__file__` 遮蔽是否仍在被挂载 site-packages。即本条「验收 = 容器重建后 TTS 探针仍出声」的执行载体与证据面已就绪，重建轮可直接复证。**status 维持 `deferred`、不填 closedBy**——live 门只认 live 证据：容器重建 + 探针 green 的执行证据落 `live-evidence.md`（DOB-L1/L2）后，由主线程将本条与 `TECH-261023-edge-tts-drm-single-point` 一并翻 closed。

**2026-12-12 live 结项（append）**：容器重建 + 探针 green 的执行证据已落。
- 2026-12-12 03:45 强制重建 `docker compose up -d --force-recreate`（容器 3081820c… → d67ace1c…）；容器内 `edge_tts.__version__ = 7.3.1`、`__file__ = /usr/local/lib/python3.10/site-packages/edge_tts/__init__.py`（遮蔽生效）；四条 `patch active` 标记行在场。
- 重建后 `tts_probe.py`（容器内经 `docker exec` 真合成）edge **green 11,952 bytes**；2026-12-12 07:26 修复部署后再次 green（11,952 bytes / 7.3.1）。
- 部署面证据：`deploy.sh --first-run` 与无 env `verify-deploy.sh` 的 engine-patch 段 `OK`（挂载全在位 / 字节一致 / edge-tts 7.3.1 / 标记行在场），`drift 0`。
- 结论：7.3.1 DRM-fix carrier 在容器重建后仍生效，TTS 合成复证通过；本条 closed，closedBy = `261212-deploy-observability-live-fix`（机制由 `261211-deploy-observability-batch` 提供）。证据：`delivery/taskpackages/261212-deploy-observability-live-fix/live-evidence.md`、`delivery/taskpackages/261211-deploy-observability-batch/live-evidence.md`。
