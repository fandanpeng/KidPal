---
id: TECH-261023-story-voice-discard-no-text-carrier
title: S-F2.2 AC4「或说『讲错啦』Then 取消」语音丢弃路径零文本检出载体——真实丢弃链 = 取消键/BOOT → kidpal_story_discard 契约帧 → front acc.cancel，记录语境引擎不派发 LLM，「讲错啦」作为语音输入在当前链路无落点
domain: tech
status: closed
severity: SHOULD
owner: human（/triage-change 分流：spec 侧澄清 or 实现侧补检出通道）
trigger: 已结项——2026-12-13 human 裁该语音取消场景不做，需求面档 1 修订 261213-story-voice-cancel-removed 定稿（requirements v1.78）
opened: 2026-10-23
closed: 2026-12-13
closedBy: 261213-story-voice-cancel-removed
paths:
  - server/gateway/front/front_app.py
  - server/gateway/story.py
  - firmware/main
  - docs/requirements.md
source: "261023-agents-md-static-semantics-alignment B2 对账项（plan.md §5 + review-packet 对账节，builder 静态对账留证）；architect advisory 同判（2026-10-23）；主线程代登记"
---

## 缺口本体（builder 静态对账，离线可判）

- `docs/requirements.md` S-F2.2 AC4 原文含「**或说「讲错啦」，Then 取消**」——但 `server/gateway/front/front_app.py`、`server/gateway/story.py`、`firmware/main/**` 对「讲错啦 / 不对不对 / 重说」**零文本检出**（全仓唯一命中 = red-baseline 历史 md 文档行，非运行期载体）。
- **真实丢弃链**：设备取消键/BOOT → 契约 §四 `kidpal_story_discard`（`protocol.cc:116-134`、`mcp_server.cc:751`）→ front `acc.cancel`（`front_app.py:647-659`，:653）——丢弃由**按键通道**承载；记录语境下引擎不派发 LLM，「讲错啦」作为**语音**输入在当前链路无落点。
- AGENTS.md 故事节（批 A+B 改后）诚实处理：保留「讲错啦」原词与 AC4 对齐，但机制归属写「丢弃由板子的取消键和网关的丢弃链承载」，不承诺模型执行动作。

## 对 spec 的影响

这是 **spec↔实现的既有缺口**（非 261023 批引入，prompt 不可修复）：AC4 的「说『讲错啦』Then 取消」分支没有实现载体。孩子真说「讲错啦」时，语音进不了记录语境的取消通路（引擎不派发），行为退化为素材入缓冲（若窗口过滤未拦）——取消动作实际只能靠按键。

## 候选修法（立项时裁）

- **spec 侧（轻）**：`/requirement-change` 档 1 一句话——AC4 丢弃触发改为「按取消键（或 BOOT）」，删「或说『讲错啦』」或标注为按键通路的口语引导语而非独立触发。
- **实现侧（重）**：front STT 素材入口在记录语境加 discard 短语检出（词表单源可测、与既有 is_finish_phrase/is_stuck_phrase 同族）——需评估误触发面（孩子正常讲述含这些词）。

## 关联

- 批 A+B 包 `delivery/taskpackages/261023-agents-md-static-semantics-alignment/`（review-packet 对账节 = 证据）。
- `REQ-261023-family-arrangement-scope-clarification`（同日另一笔 spec 张力，不同条目）。

---

## 2026-12-13 结项（append-only，status: deferred → closed）

human 2026-12-13 原话：「讲错了的场景取消掉吧，不做了，需求里面把它取消掉」。两条候选修法里选了**规格侧**：需求不再承诺语音取消，不补语音检出通道。

- **落地载体**：需求面变更 `261213-story-voice-cancel-removed`（`/requirement-change` 档 1，requirements v1.78，2026-12-13 定稿）。S-F2.2 AC4 的取消触发只保留按 BOOT 取消；§2.3 破坏性动作口径同步为「录音态取消只由 BOOT 键承载」；§8 已砍清单登记本项。story-author 起草，requirement-reviewer 四查通过，零否回项。
- **缺口本身的处置**：本条登记的是「需求写了语音取消、实现没有载体」。现在需求与实现一致（都只有按键取消），缺口关闭。按键丢弃链 `kidpal_story_discard` 没有改动，契约与架构文档没有改动。
- **随结项如实记录、尚未处理的实现面描述**（都是文字，不影响行为，后续有包触及这些文件时顺手对齐）：
  - `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md:59` 仍把孩子说「讲错啦 / 不对不对 / 我重说」写成会触发丢弃的情形，实际丢弃只靠按键。
  - `server/deploy/openclaw-system-prompt.v10.md:57` 与 `v11.md:57` 的「回退四条」仍写着「讲错啦 = 丢弃刚录的、回闲聊态」。
  - 两份验收文件的说明文字（`server/acceptance/test_record_cancel_lifecycle.acceptance.py:3`、`test_record_dialogue_guide.acceptance.py:198`）和一份红线基线摘要（`firmware/main/test/acceptance/red-baseline/story-p3-red-baseline-summary.md:140`）仍按旧口径描述。
- **审稿顺带发现、与本条无关的过时描述**：`docs/ui/UIUX-DESIGN-BRIEF.md:33` 把录音态的取消丢弃写在 KEY 长按名下，与需求 §2.3（KEY 长按 = 收尾保存，丢弃住 BOOT）不一致，是 v1.47 之前的遗留，待另行勘误。
- **重开条件**：human 改主意要支持语音取消时，另立需求变更并引本条目。
