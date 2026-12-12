---
changeId: 261211-deploy-observability-batch
sources:
  humanVerbatim:
    - "启动deploy-observability-batch"
    - "你再试一下阿里的 TTS，我们的备份方案：如果那个 edge-tts 坏了，我们就用阿里的"
    - "https://www.qianwenai.com/models/qwen-audio-3.1-tts-flash"
    - "分析完你就建包，然后开始 build feature 去开发，就在这个 pod 做，可以 headless 也可以不 headless，你看怎么方便怎么来。"
    - "写好之后你就去部署，现在设备没人用，断了没关系，"
  refs:
    - docs/debt/tech/TECH-261023-edge-tts-drm-single-point.md（TTS 单点：每日探针 + 备选未接通）
    - docs/debt/tech/ARQ-260907-engine-deploy-patch-drift.md（engine-patch 缺机械漂移门）
    - docs/debt/tech/TECH-261012-edgetts-403-hotpatch.md（容器重建后 TTS 出声证据未落）
    - delivery/workstreams/tech-debt-reduction/task_plan.md W2 项 9（deploy-observability-batch）
    - 主线程 2026-12-11 live 只读实测：deploy-clone @ f7b2aef5、drift_count 0、五条 engine-patch/edge-tts bind-mount 在位、容器内 edge_tts 7.3.1、近 24h 四条 patch-active 标记行
    - 主线程 2026-12-11 TTS 连通性探针（ECS 容器内 + 宿主 venv）：DashScope `qwen-audio-3.1-tts-flash`（longanhuan_v3.1）与 `cosyvoice-v2`（longxiaochun_v2）均合成成功；`qwen-audio-3.1-tts-flash + format=pcm` 走标准 DashScope WS 协议 task-started 0.25s、音频 67,680 字节；旧 NLS appkey/token 已失效（400 token invalid）
    - 主线程 2026-12-11 实读：live 容器内置 `core/providers/tts/alibl_stream.py`（DashScope 双流 TTS，type=alibl_stream，默认 format=pcm）；引擎 `initialize_tts` 按 `TTS[selected_module.TTS].type` 装载 provider
faceMap:
  requirements: 动（仅包二）——NFR-SEC-2「儿童数据出网记账」增补第六条路径「回复文本 → 阿里云 DashScope TTS（备份，切换后生效）」；档 1 轻流程，human 2026-12-11 已以「我们的备份方案…就用阿里的」显式接受该路径。包二 launch 的前置 = 本面回填。
  architecture: 动（两个实现包合并之后）——§1.2 外部依赖表（TTS 备份）、§3.3 假设表（换 provider 的配置级路径）、§5.3.3 运维面（部署后核验三件改述为机械核验 + 探针 timer + 切换手册）、§8.1 风险 1（标记行机械锚真正落地）；走 `/arch-change` 轻判档，同批建议一份 ADR（为什么选 DashScope、为什么人工切换、为什么主备都探）。
  contract: 不动——NO_CONTRACT_CHANGE。依据：设备下行仍是引擎既有 Opus 音频帧，wire 零新形状；TTS provider 选择是引擎内部配置（`selected_module.TTS`），不在 `docs/contracts/**` 任一节；新增告警状态件与既有 `deploy-drift.json` / `schedule-parse-error.json` 同族，是运维内部机器可读件，无固件或跨系统消费者。
  implementation: 动——两个 Lite 包：① `261211-deploy-observability-batch`（engine-patch 机械断言 + TTS 探针 + timer + 告警通知接线）；② `261211-dashscope-tts-backup`（DashScope TTS 备份预接线 + 探针双目标 + 切换手册）。两包同属 `server/deploy` owning 面，串行 `/build-feature`；live 运维执行不入包，合并后由主线程在 human 窗口执行。
  governance: 不动。
facePlan:
  - 顺序1 实现面包一：`/build-feature 261211-deploy-observability-batch`——engine-patch 机械断言、TTS 合成探针（edge 目标）、独立 timer、告警通知闸、README/bootstrap/manifest/deploy.sh 接线；合并后主线程可先部署包一。
  - 顺序2 需求面（本会话内联）：`/requirement-change` 档 1——story-author 在 `docs/requirements.md` 的 NFR-SEC-2 增补第六条出网路径，requirement-reviewer 四查，主线程翻 frozen + §9 记账。
  - 顺序3 实现面包二：`/build-feature 261211-dashscope-tts-backup`——备份 TTS 预接线（复用容器内置 alibl_stream）、探针双目标、切换手册；launch 前置 = 顺序2 anchors 回填。
  - 顺序4 架构面文档批：按已落地事实改 §1.2 / §3.3 / §5.3.3 / §8.1。排在两个实现包合并之后。（2026-12-12 实际执行：human 明示「架构文档只是同步，不用走那个流程了，改吧」，跳过 `/arch-change` 由主线程直改，未写 ADR。）
  - 顺序5 运维轮（主线程，human 持板/窗口）：ECS `deploy.sh` → 容器重建（TECH-261012 复证）→ 探针与 engine-patch 断言 live 绿 → 切换演习（改 `KIDPAL_TTS_SELECTED` + 重跑 overlay + 重启）→ live 证据落 `live-evidence.md` → 三条 debt 按证据翻 closed / 降级。
anchors:
  req: "requirements.md v1.74（2026-12-11 frozen，§9 v1.74 版本行在位）——NFR-SEC-2 阈值行「五条出网路径」→「六条」+ ⑥ 回复文本 → 阿里云 DashScope TTS（模型 qwen-audio-3.1-tts-flash；仅运维切换后生效、非自动故障转移；默认仍走 ③、备份休眠；与 ① ASR / ⑤ embedding 同供应商同信任域）+ 接受记录「⑥ 2026-12-11 human 裁接受」+ 验证行 human 原话证据。流程留痕 = §9 v1.74 依据列（story-author 盘上起草 spec-anchor-check 绿 + requirement-reviewer 四查 PASS 零必改项 + 两个歧义点裁定）；架构镜像（§1.2 / §3.3 / §5.3.3 / §8.1）待顺序4 /arch-change 回填。"
  arch: "architecture.md §12 行 `261211-deploy-observability-batch（架构文档同步）`（2026-12-12，主线程直改）：头部需求指针 v1.74 / §1.2 新增阿里云 DashScope TTS 备份行 = 出网路径⑥、镜像行与 edge-tts 行改述 / §1.1 与 §2 上下文图 TTS 标注补备份 / §3.1 儿童数据出网六条 / §3.3 edge-tts 行与引擎镜像行 / §4 NFR-SEC-2 六条 / §5.1 引擎部署副本补丁行 / §5.3.3 新增 TTS 备份切换条、部署后机械核验条、告警闸条 / §6.6 日志源行 / §8.1 风险 1。**跳过流程 + 授权方**：human 2026-12-12 明示「架构文档只是同步，不用走那个流程了，改吧」——本面按已合 main 并部署 live 的事实同步，未经 architect 起草与 architect-reviewer 四查，`spec-anchor-check` 绿。未写 ADR（人工切换、DashScope 选型、主备都探三项理由留痕在本 spine faceMap.architecture 与 q4 / q6）。"
  contract: "NO_CONTRACT_CHANGE（主线程 2026-12-11 判定：设备下行不变、provider 选择不属契约面、告警件非跨系统消费形状）"
  imp: "两个 ② 单包 Lite / riskTier medium / rigor lite / sourceType planning-workstream / planningImpact attach-existing（tech-debt-reduction）/ deliveryImpact none / gateProfile [test-quality, docs-sync]。包一 id = `261211-deploy-observability-batch`；包二 id = `261211-dashscope-tts-backup`。spike-first：包一未命中；包二命中（首次接入 DashScope TTS），端到端最小验证已由主线程 2026-12-11 live 只读探针完成（生产者侧），消费者侧（设备实际出声）归运维轮切换演习。**包一交付（2026-12-11）**：DOB-A1..A12 冻结验收 12/12 绿；scoped r1 绿（round 1）+ final r2 绿（`observedGateExit=0`，firmware-build 真编译 PASS / unit 370 passed / acceptance 20 件 327 passed）；closeout-check 绿；commit `7d2c4332`；待 supervisor 合并门。剩余 live 运维轮 DOB-L1..L4（首铺 `deploy.sh --first-run`、探针 green、engine-patch 段挂载全在位、`systemctl list-timers` 下一跳、告警闸演练）。包二待开发（复用 live 容器内置 `alibl_stream`，不新增 provider 文件/挂载）。**包二交付（2026-12-11）**：DTB-A1..A8 冻结验收 8/8 绿；scoped r1 + final r2 绿（`observedGateExit=0`，unit 331 passed / acceptance 296 passed，十闸全绿）；closeout-check 绿；commit `5bc7c063`；待 supervisor 合并门。剩余 live 切换演习（改 `KIDPAL_TTS_SELECTED=AliBL` → 重跑 overlay → `docker restart` → 探针 alibl green → human 听音 → 触发出画面对话确认 display 下发正常 → 切回 Edge 复验）；残余风险 R1 备份降级不推 QQ / R2 真实 WS 未 live 跑 / R3 双流 provider × display 剥离未验。 **2026-12-12 live 收口**：`261212-deploy-observability-live-fix`（② 单包 Lite / medium / regression，commit `5380b672`，PR #74 merge `78734b21`）修复三处 live 首铺缺陷（engine-patch 默认基目录 / tts_probe 默认 secrets 路径 / deploy.sh timer 失败可见）+ 备份音色 `longanhuan_v3.1`→`longwan_v3.1` + overlay 注释密钥插值；DOL-A1..A6 6/6、重钉 DTB-A1..A8 8/8、单测 40、全量 acceptance 569 passed、final r3 十闸绿。live 轮：`deploy.sh --first-run`（07:25）→ engine-patch OK；建 `kidpal-ops-alert` → 无 env `verify-deploy.sh` exit 0 / drift 0；探针 edge green 11,952 / alibl green 96,000（longwan）；容器重建 3081820c→d67ace1c 复证 TECH-261012；三条 debt 均已 closed 并归档。告警闸消费面扩展小包 `261212-ops-alert-coverage`（Lite/low）已于 2026-12-12 合并（PR #75 merge `0a9a9e10`）并 live 闭环：OAC-L1 隔离演练 6/6、OAC-L2 `fire:false`、OAC-L3 带测试标识的真实 QQ 端到端投递成功（human 确认收到）。**架构文档批（顺序4）已于 2026-12-12 完成**（human 明示跳过 `/arch-change`，见 anchors.arch），四面全部收口。"
openQ:
  - id: q1-包形
    question: 两个 Lite 包还是并成一个？
    ruling: 主线程按 architect 推荐取两包（风险隔离 + 包二依赖需求面回填可先走包一），human 2026-12-11「你看怎么方便怎么来」全权委托。
    status: resolved
  - id: q2-告警通知
    question: 是否把告警通知通道（QQ 推送）并入包一？
    ruling: 并入。只写文件没有人看等于没解决「发现靠孩子」；复用 261031 的 trigger + gate 模式，带去重与确认状态件。
    status: resolved
  - id: q3-探针频率
    question: 探针频率？
    ruling: 每 6 小时（错开整点，Persistent=true）。每日一次的历史盲区可长达 24 小时，两次事故都在数小时内被孩子撞上。
    status: resolved
  - id: q4-备份选型
    question: 备份 TTS 选哪个？
    ruling: `qwen-audio-3.1-tts-flash`（voice `longanhuan_v3.1`）。human 2026-12-11 给出模型页并定「edge-tts 坏了就用阿里的」；实测容器内合成 0.75s，比 cosyvoice-v2 快；音色在切换演习时 human 听过再定，模型/音色均为配置项；2026-12-12 切换演习 human 听音后定选 `longwan_v3.1`（龙婉，细腻柔声），经 `261212-deploy-observability-live-fix` 同步重钉 provider.config / overlay 并部署。
    status: resolved
  - id: q5-出网记账
    question: 是否接受「回复文本 → 阿里云 DashScope TTS」新出网路径？
    ruling: human 2026-12-11 原话「我们的备份方案：如果那个 edge-tts 坏了，我们就用阿里的」即显式接受；与 ASR 同供应商同信任域，数据类型为 TTS 回复文本。需求面按档 1 记账。
    status: resolved
  - id: q6-切换策略
    question: 自动故障转移还是人工切换？
    ruling: 人工切换 + 机械发现。本批不做引擎内自动转移（侵入深、费用与音色突变风险）；切换 = 改 `secrets.env` 开关 + 重跑 overlay + 重启引擎，切换期间设备全断几秒后自动重连。human 2026-12-11 已授权设备断开；2026-12-12 03:47 已实跑切换演习（AliBL green、human 确认声音与 display 下发正常、播报不混入原始 display 内容），音色不合后回切 EdgeTTS。
    status: resolved
  - id: q7-运维窗
    question: 容器重建与切换演习窗口？
    ruling: human 2026-12-11 原话「现在设备没人用，断了没关系」——窗口开放，主线程在合并后执行。
    status: resolved
status: closed（2026-12-12：实现面四包均合 main 并 live 闭环〔PR #72–#76〕、需求面 v1.74 frozen、架构文档面同日同步〔human 明示跳过 /arch-change〕、三条 debt closed；契约面与治理面不动。程序外遗留 = loop-retro 阈值已达待主线程发起、状态件新鲜度判定另起小包、备份 TTS 未写 ADR）
---