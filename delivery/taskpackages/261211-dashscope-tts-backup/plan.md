---
changeId: 261211-dashscope-tts-backup
rigor: lite
riskTier: medium
sourceType: planning-workstream
reviewed-by: architect（/triage-change 比例化 review + 2026-12-11 live 事实修订；human 2026-12-11「我们的备份方案…就用阿里的」定选型与出网路径）
date: 2026-12-11
---

# 261211-dashscope-tts-backup — 阿里 DashScope TTS 备份预接线 + 探针双目标 + 切换手册

## 0. 分流裁决记录

- 五档 = **② 单包 Lite**；riskTier = **medium**；sourceType = **planning-workstream**（挂 `tech-debt-reduction`）；`deliveryImpact: none`；`gateProfile: [test-quality, docs-sync]`。
- 修订事实（2026-12-11 live 实读）：引擎容器**已内置** `core/providers/tts/alibl_stream.py`（DashScope 双流 TTS，`type=alibl_stream`，默认 `format=pcm`）。引擎 `initialize_tts` 按 `TTS[selected_module.TTS].type` 装载 provider。因此备份**不需要新增 provider 文件、不需要新 bind-mount、不需要为备份重建容器**——只改 overlay 与配置。
- 新机制批判定：**命中**（首次接入 DashScope TTS 出网路径）。端到端最小验证已由主线程 2026-12-11 live 只读探针完成（容器内 + 宿主 venv）：`qwen-audio-3.1-tts-flash / longanhuan_v3.1` 与 `cosyvoice-v2 / longxiaochun_v2` 均合成成功；`format=pcm` 走标准 DashScope WS 协议，task-started 0.25s、音频 67,680 字节。消费者侧（设备实际出声 + 画面下发）归运维轮切换演习。
- 契约面：**NO_CONTRACT_CHANGE**（设备下行仍为引擎 Opus 帧；provider 选择是引擎内部配置）。
- **launch 前置**：spine `anchors.req` 必须已回填——需求面 NFR-SEC-2 增补第六条出网路径「回复文本 → 阿里云 DashScope TTS（备份，切换后生效）」。锚未回填 → planner 报 `awaiting-upstream`，不进 intake。
- **串行关系**：本包修改 `tts_probe.py`，须在 `261211-deploy-observability-batch` 合并之后开发。
- lite 判注：验收内循环在 host 侧闭环（overlay 离线渲染到临时目录 + 桩 `secrets.env`；探针用假 docker 桩），零固件编译面，快路径适用。

## 1. 目标

把备份 TTS 预先接好但保持休眠：edge-tts 失效时，切换只需改一个开关并重启引擎，不需要临时写代码。**人工切换 + 机械发现**，不做引擎内自动故障转移。

## 2. 设计

### 2.1 配置声明与渲染

- `server/deploy/provider.config.yaml`：增加备份 TTS 声明块——`type: alibl_stream`、`model: qwen-audio-3.1-tts-flash`、`voice: longanhuan_v3.1`、`format: pcm`、`api_key_env: DASHSCOPE_API_KEY`。
- `server/deploy/apply-xiaozhi-overlay.sh`：
  - `selected_module.TTS` 由开关环境变量 `KIDPAL_TTS_SELECTED` 决定，默认 `EdgeTTS`，从 `secrets.env` 读取（与其它密钥同法）。
  - 取值不在 `{EdgeTTS, AliBL}` 内 → **拒绝渲染**（非零退出、不写产物）。非法 provider 名会让每次建连的 TTS 初始化抛异常 = 语音全哑，必须在渲染时拦住。
  - 开关选中备份而 `DASHSCOPE_API_KEY` 为空 → **同样拒绝渲染**（内置 provider 在 key 为空时每次建连初始化失败）。
  - 渲染 `TTS.AliBL` 块（密钥注入 `$DASHSCOPE_API_KEY`）与既有 `TTS.EdgeTTS` 块并存。
- 开关放在 ECS 本地 `secrets.env`，不改仓库文件——切换不会在 deploy-clone 里制造漂移。

### 2.2 探针扩展（`server/deploy/tts_probe.py`，包一文件）

- 新增备份目标：模型、音色、格式从 live 渲染产物 `.config.yaml` 的 `TTS.AliBL` 块读取；密钥经 `docker exec -e` 传入，不进命令行参数；协议 = 标准 DashScope WS（`wss://dashscope.aliyuncs.com/api-ws/v1/inference/`，`run-task` → `continue-task` → `finish-task`）。
- **前置检查**：先确认容器内 `core/providers/tts/alibl_stream.py` 存在。备份可用性依赖镜像保留该 provider，按协议直连的探针抓不到「文件被镜像升级改没」；缺失 = 「备份降级」。
- 主备**都要探**：一个从不演练的备份会悄悄失效（旧 NLS 凭据 400 就是现成例子）。主路径红 = 紧急；备份红 = 警告；任一红探针退出码 1，状态件按 target 分槽区分「主路径故障」与「备份降级」。

### 2.3 README 切换手册

写明：改 `secrets.env` 的 `KIDPAL_TTS_SELECTED` → 重跑 `apply-xiaozhi-overlay.sh` → `docker restart xiaozhi-esp32-server`；切换期间设备全断、几秒后自动重连；含回切步骤与切后验证（探针 green + 持板听音 + 触发画面确认 display 下发正常）。

### 2.4 双流 provider 与 display 剥离的配合风险

内置 `alibl_stream` 是双流接口（PCM 流直接编码 opus），而 Edge 是非流式。本仓 `connection.py` 补丁在 TTS 文本流上做 display 剥离，它与双流 provider 的配合**从未验证**。切换演习除听音外，必须触发一轮会出画面的对话（如问「X 怎么写」或课表/积分页面），确认画面下发正常、播报里不混入原始 display 内容。若演习发现不兼容，回退 Edge 并登记具体缺陷，不强行上线备份。

## 3. 验收（DTB-A1 起）

| 编号 | 断言 |
|---|---|
| DTB-A1 | `provider.config.yaml` 有备份声明块，`type` 为 `alibl_stream` |
| DTB-A2 | overlay 开关默认 `EdgeTTS`，从 `secrets.env` 读取 |
| DTB-A3 | 开关为非法值时拒绝渲染：非零退出、不写产物 |
| DTB-A4 | 选中备份而密钥为空时拒绝渲染 |
| DTB-A5 | 备份块渲染出模型、音色、格式三键 |
| DTB-A6 | manifest 里 `.config.yaml` 的锚集含备份锚 |
| DTB-A7 | 探针含备份目标、`alibl_stream.py` 在位前置检查、密钥不进参数 |
| DTB-A8 | README 有切换手册（需重启引擎 + 回切步骤） |

红基线：冻结前以上行为均不存在，A1–A8 冻结即红。A2–A5 用离线渲染 + 临时目录 + 桩 `secrets.env` 测（仓库已有离线渲染测试先例）。

## 4. changeManifest 种子

```text
server/deploy/provider.config.yaml                          修改（备份 TTS 声明块）
server/deploy/apply-xiaozhi-overlay.sh                      修改（开关 + 备份块 + 拒渲染守卫）
server/deploy/manifest.yaml                                 修改（.config.yaml 锚集加备份锚）
server/deploy/tts_probe.py                                  修改（加备份目标）
server/deploy/README.md                                     修改（切换手册）
server/tests/test_tts_backup_switch_units.py                新增（overlay 离线渲染行为）
server/acceptance/test_dashscope_tts_backup.acceptance.py   新增
```

**回归种子**：`server/acceptance/test_261010_engine_decision21_overlay_persist.acceptance.py`、`test_261022_m5_k1_prompt_carrier_migration.acceptance.py`、`test_char_meaning_merge.acceptance.py`（读 `provider.config.yaml` 或渲染产物）、包一的 `test_deploy_observability_units.py`。

## 5. 运维轮切换演习（合并后，主线程 + human 持板）

1. 记录当前 `KIDPAL_TTS_SELECTED`（缺省 = EdgeTTS）与引擎容器启动时间。
2. 改 `secrets.env` 为 `AliBL`，重跑 overlay，`docker restart xiaozhi-esp32-server`。
3. 探针备份目标 green；human 持板听音，确认出声、音色可接受。
4. **触发一轮会出画面的对话**（查字 / 课表 / 积分），确认画面下发正常、播报不混入 display 原文。
5. 切回 `EdgeTTS`，重跑 overlay，重启，复验一遍。
6. 证据落 `live-evidence.md`；切换失败则回退 Edge，登记具体不兼容点，不强行上线。

## 6. 边界

- 不新增 provider 文件、不改 `docker-compose.yml`、不为备份重建容器。
- 不做自动故障转移；不做引擎内 provider 动态切换。
- 不触碰 `docs/contracts/**`、`docs/architecture.md`（架构文档批另走 `/arch-change`）、`.claude/**`。
- 需求面回填是 launch 硬前置；spine `anchors.req` 未回填不得进 intake。