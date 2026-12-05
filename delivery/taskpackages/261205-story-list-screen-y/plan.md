---
id: 261205-story-list-screen-y
title: P3 列表分屏指示 y 262→244（避开键帽条上沿裁切）
rigor: nano
riskTier: low
sourceType: regression
reviewed-by: architect
date: 2026-12-05
status: pending
---

# plan · 列表分屏指示单常量上移（261205-story-list-screen-y）

> 来源：/triage-change 2026-12-05，architect 比例化 review 判 **⓪ 档 0 nano**（riskTier=low，sourceType=regression），human 触点①已确认。四面探测触面 = 1（纯实现面），逃生门 = `NO_CONTRACT_CHANGE`（恢复 S-F2.1 AC1（v1.28）的屏指示可见性；纯设备端渲染坐标）。

## 改动意图（一句）

把 P3 故事列表分屏指示「第 x 屏 · 共 y 屏」的绘制纵坐标从 262（与键帽条上沿重合、真机被裁不可见）上移到 **244**，恢复 S-F2.1 AC1 要求的屏指示可见性。

## 目标符号 / 文件锚

- `firmware/main/display/story_page.c` 的 `#define KSTORY_LIST_SCREEN_Y`（`:67`，唯一消费点 `:1362`）。
- 闭账 `docs/debt/tech/TECH-261105-p3-list-screen-label-clipped.md`。

## 坐标裁决（更正 debt 的「240-248 带」）

- `font_puhui_14_1.line_height = 18`、`base_line = 4`（`firmware/managed_components/78__xiaozhi-fonts/src/font_puhui_14_1.c:43727-43728`）；`ksy_label` 恒用该字体（`story_page.c:1076-1082`）。
- 同文件先例：`story_page.c:1566-1567`「第 4 行 y=250 底缘 268 被键位条上沿 262 裁切」→ 250+18=268 ✓。
- 键帽条上沿 = 262；footer `KSTORY_LIST_FOOTER_Y = 226`（`:66, 1354-1355`）占 226..244。
- ⇒ 可容区间只有 `y ∈ [244, 244]`（244+18=262 恰好贴边）。**取 244**。debt 建议的 248 会到 266 仍被裁。
- 回退方案（若真机看屏觉得与 footer 太挤）：footer 226→220 且指示 244→240（**两个常量**，属出界，按 nano 越界升档规则回 `/triage-change` 重判，不得原地扩）。builder 不得预防性一次改两个。

## 预期行为差

- before：列表超一屏时设备屏上看不到分屏指示（host 帧上却看得到，host/真机不等价接缝）。
- after：指示完整可见于 footer 之下、键帽条之上，文案与逐字形状零变化。

## 覆盖态申报

- 目标区域**有既有齿但只覆盖文案与在世，不覆盖纵向位置**——host runner 不画键帽条（设备专属渲染叠层），像素探针在 host 帧上看得到 262 处的标签。
- 「不被键帽条裁切」这一半无齿可覆盖，**由 human 真机目检兜底**。本判档以 human 履行目检为前提；若 human 不愿目检，按 nano 排除项升 Lite。

## 爆炸半径预估

- inbound = 1（`story_page.c:1362`），单文件单常量；预估 diff = 1 个实现面文件。
- 收口由 10c 白盒复核以 `detect_changes` 实测（nano 档强制）。

## changeManifest

```
firmware/main/display/story_page.c
docs/debt/tech/TECH-261105-p3-list-screen-label-clipped.md
```

## 验收

- **不新增齿**（保持「无验收语义净增」）。可选的几何不变量齿（`KSTORY_LIST_SCREEN_Y + 18 <= 262`）会把 nano 推成 Lite，本包不做；建议作为 follow-up 候选记在 debt 闭账注记里。
- must-stay-green：`story_page_v2.acceptance.c` 全件（重点 SPV2-A2 分屏指示逐字 `:1138-1145`、SPV2-B1 真帧 `:1762-1826`、`story_list_rows4` 复用键）+ `story_typography.acceptance.c` 全件（重点 `:884-907`「列表分屏不随动」与 `:1195-1239` 复用键守卫）。已核对两件像素探针带（`:320-332` 带常量与 `:747..1179` 探针）**无一探 226..262 底带**，预计零冲突；仍须实跑确认。
- **真机项（承重判分位）**：故事列表 ≥2 屏（16 条）时屏上可见「第 x 屏 · 共 y 屏」，完整不被键帽条裁切、不与 footer「说『我要讲故事』/『帮我记下来』开录新的」视觉粘连；翻屏时指示随动。可搭提醒包持板会话顺带看屏。
- **10c 白盒复核**：nano 档强制——fixer 落补丁且 verify 绿后、integrator 前必派，复核「改的是不是这件事 / 有无顺手出界 / 覆盖态申报是否属实（本包无齿区域 → human 目检兜底未履行不得 PASS）」。

## 风险 / 顺序

- riskTier low；lane B 最后（搭包 2 的持板会话，省一次真机轮）。