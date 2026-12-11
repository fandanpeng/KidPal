# pod-retro · 261211-dashscope-tts-backup

- 日期：2026-12-11
- 包：`261211-dashscope-tts-backup`（tech-debt-reduction W2 项 9 包二）
- 结果：scoped r1 绿、final r2 绿（`observedGateExit=0`）、commit `5bc7c063`、closeout-check 绿；待 supervisor 合并门。
- 生命周期：acceptance-author 冻结 8 条（8 红）→ builder 实现 6 件 + 17 条单测（DTB 8/8 绿、全量 563 passed 零新增红、包一 18 条单测回归绿）→ integrator 圈定 22 测试件 + docs-sync + commit。

## 经验

1. **复用镜像内置 provider，避免新增部署副本**：live 引擎容器已内置 `alibl_stream.py`（DashScope 双流 TTS），只需 `.config.yaml` 的 `selected_module.TTS: AliBL` + `TTS.AliBL` 块。比初版「新增 provider 文件 + bind-mount」小一个数量级，且不需要为备份重建容器。设计前先 `docker exec ls core/providers/tts/` 的价值再次验证。
2. **备份块必须恒渲染（默认 Edge 态也在场）**：manifest 的 `.config.yaml` 是 marker 锚核验件，若备份块只在选中态渲染，默认 live 会因缺锚恒报漂移。验收件 DTB-A2/A6 把这条钉死了——设计 overlay 时「配置声明的完整性」优先于「运行时最小化」。
3. **开关校验必须前置于写产物**：非法 `KIDPAL_TTS_SELECTED` 或选中备份但缺 key，都会让引擎每次建连的 TTS 初始化抛异常 = 语音全哑；overlay 在写 `.config.yaml` 前 fail-closed，避免半成品配置落地。
4. **探针双目标的接线选择**：未改 systemd service（不在 changeManifest），实现为「默认 edge 运行且 live config 在位时同轮加探备份」；live 每 6h 两槽都探，离线无 config 时退回 edge-only。代价是备份告警只落 `tts-probe-alibl.json` + systemd failed，不推 QQ（`ops_alert_gate` 只读 edge 槽，属清单外）。
5. **NIT：overlay 注释里的 `$DASHSCOPE_API_KEY` 会被未加引号 heredoc 插值**（渲染产物注释里出现真实 key）。密钥本已在同文件 api_key/ASR 行明文存在（secret 承载件属设计），非新暴露面；建议后续触碰该文件时把注释改为不插值写法，本包因 final fact 已出未修。
6. **final 的 firmware-build 再次改写 `firmware/sdkconfig`**，integrator 已 `git checkout --` 还原；与包一同型，后续包沿用「提交前还原」动作。

## 遗留

- live 切换演习（DTB-X5，非 blocking 合并）：改 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart` → 探针 alibl green → human 听音 → **触发出画面对话（查字/课表/积分）确认 display 下发正常** → 切回 Edge 复验；失败回退 Edge、登记不兼容点。
- R1 备份降级不推 QQ；R2 真实 WS 合成未 live 跑；R3 双流 provider × display 剥离配合未验。
- 架构文档批（§1.2 / §3.3 / §5.3.3 / §8.1 + ADR）按 spine 顺序 4 另走 `/arch-change`。
- 三条 debt（TECH-261023 / ARQ-260907 / TECH-261012）均待运维轮 live 证据后由主线程翻 closed/降级。