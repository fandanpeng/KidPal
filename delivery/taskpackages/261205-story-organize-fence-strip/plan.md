---
id: 261205-story-organize-fence-strip
title: 故事归档正文剥离整理回合尾随的 fenced 块（写侧 strip + 读侧 sanitize）
rigor: lite
riskTier: medium
sourceType: regression
reviewed-by: architect
date: 2026-12-05
status: pending
---

# plan · 故事归档正文剥 fenced 块（261205-story-organize-fence-strip）

> 来源：/triage-change 2026-12-05，architect 比例化 review 判 **②单包 Lite**（riskTier=medium，sourceType=regression），human 触点①已确认。四面探测触面 = 1（纯实现面），不建 spine；逃生门 = `NO_CONTRACT_CHANGE`（`docs/contracts/**` 零触碰；story_text 字段形状与 wire 逐字不变）。
> **lite 判注**：host 验收断言可闭环——全部改动在 server/gateway，pytest 闭环（`_openclaw_chat_once` 桩缝与 `STORIES_DIR` 隔离夹具已在 `server/acceptance/test_record_front_polish.acceptance.py:294-344` 在世），无设备编译面。

## 根因

- OpenClaw kidpal agent 的全局回复格式 = 口语正文 + 末尾一个 ```` ```display ```` fenced JSON（`server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md`「回复格式」节，**每次回复都必须携带**）。整理回合是一次性 LLM 调用，但由同一 agent 产出，模型照全局格式在正文后追加 display 块。
- `server/gateway/front/front_app.py:561-661` `_organize_and_archive()` 只做「首行 = 标题、其余行 = 正文」（`:612-623`），**从不剥 fenced 块**；整段交 `gw_story.archive_story` 落盘。
- 读侧 `server/gateway/story.py:350-381` `read_story_file()` 取 `<!-- kidpal-body-start -->` 之后全文作 body、`story_text()` 原样下发，无 sanitize。
- 现象：设备阅读页第 2 屏把 `{"view":"text","data":…}` 原文显示给孩子。现存 20 篇中仅 `2026-12-05-s82f52925.md` 受影响（11-17 及更早干净）；机制上每次新录都可能复现。
- **额外形状（debt 未覆盖）**：若模型只吐一个 display 块，现行切分会把 `lines[0] = "```display"` 当标题。写侧必须在**标题/正文切分之前**对整条 reply 调用剥离。

## 修法（architect 裁决）

1. **写侧 + 读侧都做**：
   - 写侧：`_organize_and_archive` 在切分前对整条 `reply` 调 `gw_story.strip_fenced_blocks(...)`。
   - 读侧：`read_story_file()` 对 body 调同一函数——`read_story_file` 是全仓唯一故事正文读取 choke point（`list_stories` / `delete_story` / `fetch_story` / `story_text` 全部下穿它），改一处覆盖设备 `story_text` 下发与 `kidpal_story_fetch`。唯一受影响字段 = `text`。
2. **strip 判据 = 任意 fenced 块（不限 info string），单源一个纯函数** `story.py::strip_fenced_blocks(text)`；front 经 `gw_story.strip_fenced_blocks` 消费（与 `strip_trailing_finish_words` 同款跨模块单源先例）。成对 fence 剥整块；**只有开栏无闭栏 → 剥到结尾**（尾部是机器产物，孩子正文恒在前）。这条边界必须写成断言。
3. **存量脏篇不动线上文件**：靠读侧 sanitize 恒兜底，守「front 单写者」纪律。闭账注记须写明「`2026-12-05-s82f52925.md` 文件本体仍含 fence，读侧恒 sanitize」，防后人 grep 到当新缺陷重开。
4. **制品补一句（软措施）**：`server/gateway/front/prompts/faithful-organize.v1.md` 输出格式节补「不要输出 display 块 / 任何代码块，只输出标题行 + 正文」。
5. **明确否决**：改 OpenClaw kidpal agent 全局回复格式（AGENTS.md「每次回复都必须携带 display 块」）——那是设备渲染链承重件，动它是跨面变更，不在本包。

## 包边界

- **动**：`_organize_and_archive` 的 reply 预处理（一处调用）、`read_story_file` 的 body 后处理（一处调用）、`story.py` 新增纯函数、prompt 制品一句、新验收件。
- **不动**：`archive_story` / `_render_record` / `story_text` / `list_stories` / `fetch_story` 的字段形状与 wire；`_organize_body_reject_reason` 判序与 R1–R4 语义；`_guard_compact`；引导回合链路（`guide-round.v1.md` / 三个节奏参数）；OpenClaw agent 定义；`docs/contracts/**`。
- 注：`read_story_file` 住在 `story.py` 的 `FROZEN OFFLINE CONTRACT — 归档 / 读回 / 下发` 区（`:295-297`）。这是**代码侧离线验收契约**，不是 `docs/contracts/**`——处置 = 包内同步复核/扩既有验收断言，不走 `/arch-change`。
- 剥完为空的下游行为由既有守卫承接：`_organize_body_reject_reason("")` → `empty_body` → 静默释放、不写文件、不涨 seq（`archive_story` 先 `_assign_seq` 后写 MD 的零盖章不变式）。

## changeManifest

```
server/gateway/front/front_app.py
server/gateway/story.py
server/gateway/front/prompts/faithful-organize.v1.md
server/acceptance/test_story_organize_fence.acceptance.py   （新）
server/tests/test_story_units.py                            （可选：纯函数单元测）
docs/debt/tech/TECH-261205-story-body-display-fence.md      （闭账）
```

不新建 `server/acceptance/archive/**`（退役面，`server/pytest.ini` 已排除）。

## 验收断言（SDF-A1..A7）

- **SDF-A1**（写侧，真实形状 fixture）：桩返回 2026-12-05 真机 reply 逐字形状（标题行 + 正文 + ```display JSON）→ `_organize_and_archive` → 归档 MD 原文不含 "```"、`record["text"]` == 纯正文、`record["title"]` == 首行。
- **SDF-A2**：```json、裸 ``` 尾块同样被剥（判据不限 info string）。
- **SDF-A3**：reply 只有一个 display 块 → 返回 `None`、`reason_sink == ["empty_body"]`、目录零新文件、`.seq.json` 不涨。
- **SDF-A4**：只有开栏无闭栏 → 从开栏剥到结尾（钉死裁量）。
- **SDF-A5**（读侧）：按 `2026-12-05-s82f52925.md` 逐字形状造 fixture → `read_story_file(...)["text"]` 与 `story_text(rec)["data"]["text"]` 均不含 "```"，正文逐字保留。
- **SDF-A6**（负锚，承重）：无 fence 的多段正文（含空行、中文标点、孩子原话引号）经 `archive_story → read_story_file → story_text` 往返**逐字节不变**。
- **SDF-A7**（制品）：`faithful-organize.v1.md` 含「不要输出 display 块」类字面（源锚）。

must-stay-green：`test_record_front_polish.acceptance.py`、`test_record_cancel_lifecycle.acceptance.py`、`test_record_dialogue_guide.acceptance.py`、`test_m4k1_story_cloud_link.acceptance.py`（`read_story_file` 正文逐字断言）、`test_story_fetch.py`（`:414` 帧等价断言）、`test_story_cover_nav.acceptance.py`、`test_session_channel_resident.acceptance.py`、`test_261022_memory_isolation.acceptance.py`、`server/tests/test_story_units.py`。

## 真机 / live 项

1. 录一篇 → 整理归档 → 设备阅读态翻到第 2 屏**无 JSON**、标题与正文正常。
2. 打开存量脏篇 `2026-12-05-s82f52925` → 设备端不再出现 display/view/text/data 字样（验读侧 sanitize 在 live 生效，不改文件）。
3. ECS `grep -c '```' /opt/kidpal/stories/*.md` 仍命中 1 篇属**预期**（读侧兜底形态），记进证据防误判。

## 风险

- riskTier medium：改动落归档解析与下发 sanitize，不误删孩子正文的唯一机械保障 = SDF-A6。
- 顺序：lane A 可立即起；与固件 lane 并行。

## 技术方案（planner+architect 预评）— 2026-12-05 · ARCH-ADVISORY Step 1g（Lite 简版）

> 来源：architect 只读预评（Step 1g）。效力 = advisory：不豁免 verify.mjs 任何闸、不改验收与 TaskPackage 事实、不构成通过判据；最终落锤归 acceptance-author（冻结 SDF-Ax）+ builder（实现）+ verifier（判绿）。

### 两条承重接缝（acceptance-author / builder 必须落，否则当场红）

1. **剥空后的 reason token（护 SDF-A3）**：`_organize_and_archive` 在 body 守卫之前先有 `lines=[...]; if not lines: reason_sink.append("empty_reply")`。若模型只吐一个 fenced 块，整条 reply 剥后为空 → `lines==[]` → 朴素接线命中 **`empty_reply`**（丢稿类，`_ORGANIZE_SILENT_RELEASE_REASONS` 不含它 → 会对孩子播固定安抚句），而 SDF-A3 期望 **`empty_body`**（静默释放类）。必须显式区分：`reply.strip()` 非空但剥后空 → `empty_body` 静默释放；本为空白 reply → 维持 `empty_reply` 丢稿语义。例：`stripped = gw_story.strip_fenced_blocks(reply)`；`if reply.strip() and not stripped.strip(): reason_sink.append("empty_body"); return None`。
2. **无 fence 恒等返回（护 SDF-A6 逐字节）**：`strip_fenced_blocks` 无 fence 命中时必须 `return text`（同一对象、不 splitlines/join 重建），否则 CRLF→LF、无 fence 正文原字节被抹，SDF-A6 红。fence 检测行首锚定（`line.strip().startswith("```")`，非全文 substring）；仅真命中 fence 才逐行重建（`splitlines()` 天然吃 `\r\n`/`\r`/`\n`）。读侧调用处可在确有剥除时 `strip()` 收尾空行（干净篇 no-op，不破逐字节恒等）。

### 已确认

- **changeManifest 六条全部保留**，无新增代码/测试面条目（`gw_story` 别名已在 front_app.py 引入）。server-only、零 `docs/contracts/**`、零固件不变。
- **impactedTests 种子**（integrator Step 4 final scope 输入）：must-stay-green = `test_record_front_polish.acceptance.py`、`test_m4k1_story_cloud_link.acceptance.py`、`test_story_fetch.py`、`server/tests/test_story_units.py`，并**补入** `server/tests/test_archive_guard_units.py`（直测 `_organize_body_reject_reason` R1–R4，接缝 1 的 token 归属判据）。`server/acceptance/archive/**` = 退役面（pytest.ini 已排除），不纳入。
- **debt 闭账形态**：包内只对条目正文 **append 闭账注记**（写者 = integrator，scope-map 授 `docs/debt/**`；builder 无 docs 写权），`status` 暂留 `deferred`；机械结项（状态翻转 + `debt-render.mjs` 重生成 `docs/debt/tech/INDEX.md` + `_archive/2026/` 归位）待 **SDF-X3 真机 live 通过后**单独处理，避免包内扩 manifest 出界。闭账注记须写明「`2026-12-05-s82f52925.md` 文件本体仍含 fence，读侧恒 sanitize」，防后人 grep 误重开。