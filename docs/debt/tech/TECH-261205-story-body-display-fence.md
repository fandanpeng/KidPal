---
id: TECH-261205-story-body-display-fence
title: P3 故事归档正文混入整理回合尾随的 ```display JSON 块——设备阅读页第 2 屏把 {"view":"text","data":…} 原文显示给孩子
domain: tech
status: deferred
severity: MAJOR
owner: dev-loop（front 故事归档面）
trigger: 下一个动 P3 故事整理/归档 / story_text 下发面的包；或排期小修（写侧一行级 strip + 一条回归断言，倾向 nano/①直接修）；在修前每次录故事都会产出新脏篇
opened: 2026-12-05
paths: ["server/gateway/front/front_app.py", "server/gateway/front/prompts/faithful-organize.v1.md", "server/gateway/story.py"]
source: 2026-12-05 20:08-20:09 真机 G 轮（story 2026-12-05-s82f52925）——human 持板目击阅读页含 display/view/text/data 字样；证据 = ECS 归档文件原文 + 设备 `story_open_fetch` / `story_text_dispatch screens=2` / `STORY_RENDER page=1` + 引擎 20:08:52 `story_text` 帧
handoff: 修后须清理已落盘的脏篇 2026-12-05-s82f52925（写侧修复只防新篇；存量篇二选一：读侧 sanitize 或一次性改文件）；本条目只登记缺陷与根因，未建包
---

**现象（2026-12-05 真机，human 原话）**：「现在设备端看到的内容里边有 display、view、text、data 这种 JSON 格式的数据在里边，这个不应该展示出来呀。」

**证据（ECS `/opt/kidpal/stories/2026-12-05-s82f52925.md` 原文尾段）**：

```
<!-- kidpal-body-start -->
今天上完英语课，我们去了少儿图书馆。我在图书馆里边看了四个小时书，真是开心。爸爸都困得不行，坐在一楼的椅子上睡了一大觉。
```display
{"view":"text","data":{"text":"图书馆四小时\n\n今天上完英语课，…睡了一大觉。"}}
```
```

设备侧一致：20:09:17 `story_open_fetch id=2026-12-05-s82f52925` → `story_text_dispatch screens=2` → `STORY_RENDER page=1`；第 1 屏是正文、第 2 屏就是上述 JSON 块。front `alert_deliver` / 归档链路本身正常（20:08:50 `story_saved_stamp` + `story_sd_write ok bytes=432`）。

**根因（代码锚）**：

- OpenClaw kidpal agent 的全局回复格式是「口语正文 + 末尾一个 ```` ```display ```` fenced JSON」（[AGENTS.md](../../../server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md)「回复格式」节：**每次回复都必须携带**）。整理回合虽然是一次性 LLM 调用，仍由同一 agent 产出，模型照全局格式在正文后追加了 display 块。
- [front_app.py](../../../server/gateway/front/front_app.py) `_organize_and_archive()` 的解析只有「首行 = 标题、其余行 = 正文」两步：`body = "\n".join(lines[1:]).strip()`——**从不剥 fenced 块**，整段（含 ```display）交 `archive_story` 落盘。
- 制品 [faithful-organize.v1.md](../../../server/gateway/front/prompts/faithful-organize.v1.md) 写着「本回合不使用主 agent 共享 system prompt，只遵守本制品」，但 R2 修正案已实证 request 级 system 不被 OpenClaw openai-http 跟随（live 证伪回退，2026-10-24），故该声明对模型无强制力；prompt 也未显式要求「不要输出 display 块」。
- 读侧 [story.py](../../../server/gateway/story.py) `read_story_file()` 取 `<!-- kidpal-body-start -->` 之后全文作 body、`story_text()` 原样下发，无 sanitize。

**爆炸半径**：仅 `2026-12-05-s82f52925` 一篇（ECS 现存 20 篇中 `grep display` 只命中它；2026-11-17 及更早的 19 篇均干净）。触发条件猜测 = 模型在本次整理回合恰好服从了全局 display 纪律（11-17 那篇未带）；机制上只要模型继续带，**每次新录都会复现**——不能靠 prompt 自觉，须机械剥离。

**修法方向（交 triage 判档，不自批）**：

- ① 写侧（正解）：`_organize_and_archive()` 在「首行标题 / 其余行正文」之后追加一步——剥掉正文尾部的 fenced 代码块（至少 ```` ```display ````，建议任何以 ``` 开头的块），再进占位守卫与 `archive_story`。判据单源、可离线测（用本次真实 reply 形状做 fixture）。
- ② 读侧兜底（可选）：`read_story_file()` / `story_text()` 对存量脏篇做同名 sanitize——能一并修好已落盘的 1 篇，避免人工改线上文件；若做，须明确「只剥 fenced 块、不动正文其它行」。
- ③ 制品补一句：`faithful-organize.v1.md` 输出格式节显式写「**不要输出 display 块 / 任何代码块**，只输出标题行 + 正文」（降低复发概率，但不作唯一防线）。
- ④ 验收：归档产物断言 `"```" not in record["text"]`（或至少不含 ` ```display `）+ `story_text` 下发块同断言；回归面 = 标题取首行、正文忠实度、占位守卫（`placeholder_body` / `insignificant_body`）零偏移。

**风险**：riskTier low-medium——改动落在 front 归档解析与可能的下发 sanitize；爆炸半径 = 故事正文内容，须确保不误删孩子正文（正文里出现三反引号的可能性趋零，且只剥尾部块）。修后真机复验一次「录一篇 → 阅读态翻到第 2 屏无 JSON、正文与标题正常」。