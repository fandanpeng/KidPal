# docs-delta · 261211-dashscope-tts-backup

> integrator 收口制品（2026-12-11）。声明本包实现面 / 需求面 / 契约面 / 架构面的文档漂移与同步落点。**本包实现面 docs-sync 责任 = integrator**；spec 面（`docs/requirements.md` / `docs/architecture.md`）本包零改动。
> 包级 diff base ref = `5a3bbb7b2c093a37856966726db294214d7e4d69`（= 点火时 HEAD，`dev/pod-m2`）。本件与 `review-packet.md`、`test-scope-final.txt`、`verifier-evidence/rounds/{r1,r2}.json` 同阅。

## ① 本包实现面改动（changeManifest 内，server/deploy 运维 + 配置面）

| 路径 | 性质 | docs-sync 落点 |
|---|---|---|
| `server/deploy/provider.config.yaml` | 修改（+13；备份 TTS 声明块 `type: alibl_stream` / model / voice / format / api_key_env，休眠态） | 本体自述注释 + README 切换手册引用 |
| `server/deploy/apply-xiaozhi-overlay.sh` | 修改（+34/−2；`selected_module.TTS` 由 `KIDPAL_TTS_SELECTED` 决定、默认 EdgeTTS、从 secrets.env 读；非法值 / 缺 key fail-closed 拒绝渲染；`TTS.AliBL` 块与 EdgeTTS 并存恒渲染） | README 切换 / 回切 / 回退手册 |
| `server/deploy/manifest.yaml` | 修改（+3/−2；`.config.yaml` 锚集增备份锚 `AliBL` / `qwen-audio-3.1-tts-flash`） | 自描述 note |
| `server/deploy/tts_probe.py` | 修改（+432/−76；第二目标 `--target alibl`、密钥经 `docker exec -e` 注入、`alibl_stream.py` 在位前置检查、主备同轮加探、独立状态件 `tts-probe-alibl.json`） | 本体 docstring + README 复验步 |
| `server/deploy/README.md` | 修改（+35；TTS 备份切换手册——切到 AliBL / 回切 EdgeTTS / 回退与登记） | 本体即 docRef |
| `server/tests/test_tts_backup_switch_units.py` | 新增（403 行，17 单测；overlay 离线渲染 + 假 docker 桩真跑） | 测试面 |
| `server/acceptance/test_dashscope_tts_backup.acceptance.py` | 新增（529 行，冻结件 DTB-A1..A8） | 测试面 |
| `delivery/workstreams/tech-debt-reduction/progress.md` | append（W2 项 9 包二交付段） | 本包簿记 |
| `delivery/workstreams/tech-debt-reduction/task_plan.md` | append 注（W2 项 9 行） | 本包簿记 |
| `docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md` | append「包二仓内已交付」段（status 维持 deferred、不填 closedBy） | debt 账本正文 |
| `docs/debt/tech/INDEX.md` | 渲染再生（status 未变 → 未变） | debt 生成件 |

tracked `server/deploy` 净值 = **`+517 insertions / −80 deletions`**；新增实现/测试件 = 932 行；docs-sync append 面为簿记。

## ② 需求面 v1.74 与包一均在 base 之前，**不计入本包 changeManifest**

- 需求面 commit `32adb759`（`feat(requirement): NFR-SEC-2 增补第⑥条出网路径（v1.74）`，改 `docs/requirements.md`）属 spine（`delivery/intake/261211-deploy-observability-batch.md`）**顺序 2 需求面**产物，**在 base ref `5a3bbb7b` 之前已落地**。
- 包一 `261211-deploy-observability-batch`（`7d2c4332` 实现 + `5f59c190` merge + 后续簿记）同样**在 base 之前**。
- **归属声明**：两者均**不是本包 `261211-dashscope-tts-backup` 的 changeManifest 成员、不计入本包实现 diff、不还原**。本包 story / changeManifestNotes 已明示「需求 / 架构 / 契约文本本包零改动」；`docs/requirements.md` 本包零 diff。

## ③ 契约面零改动（NO_CONTRACT_CHANGE）

- 设备下行仍为引擎既有 Opus 音频帧、wire 零新形状；TTS provider 选择是引擎内部配置（`selected_module.TTS`），不在 `docs/contracts/**` 任一节。新增 `tts-probe-alibl.json` 告警状态件与既有 `tts-probe.json` / `deploy-drift.json` 同族，是运维内部机器可读件、无固件或跨系统消费者。
- `docs/contracts/**` 零 diff。不派 `architect-reviewer` 四分类（无「疑似触契约」点，plan §0 已裁定）。

## ④ 架构面零改动（文档批另走 /arch-change）

- `docs/architecture.md` 零 diff。按 spine facePlan **顺序 4**，§1.2 外部依赖表（TTS 备份）/ §3.3 假设表（换 provider 的配置级路径）/ §5.3.3 运维面（切换手册 + 备份探针）/ §8.1 风险（备选 TTS 接通）在两包合并后由主线程另走 `/arch-change` 轻判档，同批建议一份 ADR。本包不触。
- `.claude/**` 零 diff。

## ⑤ 残余风险（如实申报，非 finding，入 review-packet Residual Risk）

- **a) 备份降级告警不接 QQ 告警闸**：备份目标红（`tts-probe-alibl.json` severity=`warning` + systemd unit failed）当前**不接入** `ops_alert_gate`——该闸只读 edge 主路径槽（`tts-probe.json`），属本包 changeManifest **清单外**、本包未扩。语义：备份降级 ≠ 服务中断（主路径 edge 正常时服务不中断，主路径失效另有包一探针 + QQ 覆盖）；扩接需另立包改 `ops_alert_gate.py`。
- **b) 真实 DashScope WS 合成只在 offline 用假 docker 桩验证控制流**：探针 `--target alibl` 的协议拼装 / 三态判定 / 状态件落盘由假 docker 桩真跑断言（真实退出码/输出）；真实出网合成由主线程 2026-12-11 live 只读探针先例背书（`qwen-audio-3.1-tts-flash / longanhuan_v3.1`、`format=pcm`、task-started 0.25s、音频 67,680 字节），**live 归切换演习**。
- **c) 双流 provider × display 剥离配合未验**：内置 `alibl_stream` 是双流接口（PCM 直接编码 opus），引擎 `connection.py` 补丁在 TTS 文本流上做 display 剥离，二者配合**从未验证**——切换演习**必须**触发一轮会出画面的对话（查字 / 课表 / 积分），确认画面下发正常、播报不混入 display 原文；失败则回退 Edge 并登记不兼容点。

## 结论

本包 docs-sync 仅涉 `server/deploy` 运维/配置面（provider.config.yaml 自述 + overlay 守卫 + manifest 锚 + tts_probe 双目标 + README 切换手册）与 tech-debt-reduction workstream 簿记 + `TECH-261023` 正文 append（status 维持 deferred）；契约 / 架构 / 需求文本本包零改动。docs-sync 闸 scoped r1 绿、final r2 绿（见 `verifier-evidence/rounds/r2.json`）。