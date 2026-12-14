---
id: TECH-261122-vad-edge-recording-enter
title: 记录会话「切录音态」判据直接吃 AFE VAD 电平沿——无人说话时 VAD 也出 speech 沿，引导气泡数秒内被切走、孩子在没开口时就看到 REC 界面（需求 S-F2.2-AC1「开口即进」的实现偏差）；P1 只修了素材门（asr_seen），UI/转移门仍是坏信号
domain: tech
status: accepted-risk
severity: SHOULD
owner: dev-loop（固件面）
trigger: human 2026-12-10 裁「不改，接受现状」→ accepted-risk；重开条件 = 观感反馈升级 / 需求重评 / 记录会话入口或页态转移面再次动工时顺带评估
opened: 2026-11-22
paths: ["firmware/main/application.cc", "firmware/main/display/story_page.c", "firmware/main/display/story_page.h", "firmware/main/test/record_session_live.acceptance.c", "firmware/main/test/record_dialogue_guide.acceptance.c"]
source: 2026-11-21 22:30 真机 KPLOG（human 持板，噪音环境、无识别文字）+ 2026-11-18 P1 轮 B 设备证据（`delivery/taskpackages/261116-channel-resident-core/device-evidence/round-b/kplog-excerpt.txt`，180ms / 700ms 假沿两次实测）
handoff: 已过 `/triage-change` 比例化 review（architect 2026-11-22）：档位 = ② 单包 Full、riskTier = high、sourceType = regression、lite 快路径不适用；**未建包、未动工**。开工前需 human 先裁 AC1 读法（见下方「待裁」）
---

**现象**：从星星记录本按 KEY 进记录会话后，设备的「引导态」（气泡「需要我帮你记点什么？」）只持续数秒就切进 REC 录音界面，即使孩子一个字都没说。2026-11-21 22:30 实测：22:30:15 按键进会话 → 22:30:20 `story_vad_recording_enter consumed=1 page=2`（约 5 秒），现场只有噪音、ASR 无文字；随后 22:31:16 `story_empty_session_timeout quiet=60 src=empty_story` 自动收尾、未归档（数据侧正确）。

**根因**：`application.cc` 的 `MAIN_EVENT_VAD_CHANGE` 区把 AFE 电平沿 `s_vad_speaking` 直接当作「开口」传给冻结决策缝 `kidpal_story_recording_enter`（`display/story_page.c`），决策为 1 即经 `KidpalStoryVadEnterRecording()`（`mcp_server.cc` 视图桥）切 REC 页、`rec_seconds=0`、并**弹掉 VOICE 层**（= 引导气泡消失的物理动作）。而 AFE 在无人说话时也会让出 speech 沿——P1 轮 B 已实测该事实并据此重锚 SCR-A8（素材门换 `asr_seen`），但**只修了数据侧，UI/转移侧仍是同一个坏信号**。

**影响面**：
- 观感：引导气泡一闪而过，孩子没开口就看到 REC；需求 S-F2.2-AC1 原文「孩子开口即进记录会话」与实况不符（architect 核过：AC1 逐字无「第一句」，被引的「第一句即进」是实现侧注释转述）。
- 语义一致性：三个消费者读不同事实——设备 REC 界面读 `s_story_rec_entered`（VAD 沿）、设备空素材收尾读 `asr_seen`、云端累积器只吃 `stt`。可能出现「界面在录音、按键语义已是收尾保存、云端零素材」的错配态。
- **无数据后果**：不会误归档（P1 的 D3 门已兜住），素材不丢。

**architect reviewed plan 摘要（方案 A，推荐）**：把切 REC 的调用从 VAD 沿区搬进既有 `stt` lambda 的 `if (kidpal_story_session_ctx_active())` 块（第三参恒 1），VAD 区保留 `clock_ticks_=0` 与 `led->OnStateChanged()`（SCR-A5 保绿）。收益 = 引导气泡留到孩子真正说出第一句；三个消费者对「有没有素材」统一到 `stt`。代价 = REC 页晚 3~8 秒出现、REC 大时长少计首句（素材与首句回显不丢：音频自会话建立即上行、front 累积器只吃 stt、设备 echo 推入只看记录语境不看页态）。
- 否决方案：B（VAD 持续 N 帧）挡不住电平卡死与 TTS 自漏且撞 SCR-A8/A15 负锚；C（A OR B）把假阳性装回；D（最短驻留）只是推迟错误；E（暖机黑窗）只治部分形态，保留为退路。
- 验收面：`record_session_live.acceptance.c` 需重锚头注 + RSL-A4 新增正/负结构锚（stt 区 `kidpal_story_recording_enter(` ≥1、VAD 区恰 0）；`record_dialogue_guide.acceptance.c` 预期仅头注一句；`session_channel_resident.acceptance.c` 预期零 diff（builder 自证）。承重判据在真机（L1 空素材全程不切 REC / L2 首句时延实测 / L4 键语义随 REC 一起移动 / L8 唤醒词入口回归）。

**待裁（开工前置，按承重排序）**：
1. **AC1 读法**——读法一（时间义，「开口即进」须近同刻）⇒ 先走 `/requirement-change` 做最小修订（AC1 兑现为「引擎听清第一句即进」+ 负锚「不得以本地电平沿为判据」），触面 = 2；读法二（主动权义，钉的是触发者是孩子的话而非手动动作、定时精度归实现）⇒ 需求零改动、纯实现面单面。architect 倾向读法一。
2. REC 大时长少计首句：接受并写需求注记（推荐）vs 回拨计时起点（碰 `kidpal_story_on_control` 冻结决策 D2 区与归档断言）。
3. 引导态拉长后「录音期间提醒排队延后」门（`mcp_server.cc` RM-A3 只看 REC 页态）：先只观测（推荐）vs 同批扩成 `page == RECORDING || 记录语境`（动 S-F1.4-AC6 语义）。
4. `KidpalStoryVadEnterRecording` 命名失实：保符号 + REVISION LOG（推荐）vs 改名 + 重锚 RSR-A2 字面区锚。
5. 22:30 那次 +4~5 秒假沿的形态分类（启动闩锁 / TTS 自漏 / 真实噪声段）尚未定；建包前应把完整 `listening_diag` 窗落成 append-only 设备证据。

**收口方式**：本条目只登记改进方向；human 2026-11-22 口径 = 「先记录一个 debt，这是一个改进方向，后面再开工」——未建包、未进入任何面 loop。

---

**2026-12-10 human 裁决（append-only，status: deferred → accepted-risk）**：human 原话「这个不改了，就当前这种实现方式行了。我觉得影响不大」。据此：

- **不改实现**：切 REC 判据维持现状（VAD 电平沿驱动 `kidpal_story_recording_enter`），不采 architected 方案 A，不建包、不进任何面 loop。
- **不改需求**：AC1 读法之争不再裁——需求文本零改动。
- **风险接受理由**：观感影响（引导气泡提前切走）被 human 判为可接受；数据侧无后果（不误归档、素材不丢，P1 的 D3 门与 `asr_seen` 素材门兜住）。
- **重开条件**：观感反馈升级、需求重评、或记录会话入口 / 页态转移面再次动工时按新需求重新评估；重开 = 新 changeId 引本条目，不原地改本条目。