# dispatch-progress · fixer · 261205-story-list-screen-y

## 已完成段落

- 读取 plan.md（冻结技术输入，只读消费）与 taskpackage，确认唯一改点 = `KSTORY_LIST_SCREEN_Y`（`story_page.c:67`）。
- 定位消费点 `story_page.c:1361-1362`（`ksy_label(scr, sbuf, LV_HOR_RES/2-60, KSTORY_LIST_SCREEN_Y, ...)`），确认直接引用该宏、无硬编码 262，无需改动。
- 落地单常量上移：`KSTORY_LIST_SCREEN_Y` 数值 `262` → `244`，同步把注释语义改准（`244 避键帽条上沿 262 裁切`）。
- `git diff firmware/main/display/story_page.c` 复核：**仅此一行**，`KSTORY_LIST_FOOTER_Y` / 其它常量 / 逻辑 / 文案 / 行流几何均未动。

## 已改文件

- `firmware/main/display/story_page.c`（唯一改动，`:67` 单常量数值 + 注释语义）

## 未做（按边界）

- 未改 footer 常量、未改第二个常量、未新增测试、未跑全量固件编译（由 planner 的 verify.mjs / 固件真编译承载）。
- 坐标依据（plan.md 已冻结）：`font_puhui_14_1.line_height=18`，键帽条上沿 262，footer 占 226..244，可容区间 `y∈[244,244]`（244+18=262 恰好贴边）。取 244。

## 下一步

- 交回 planner：跑 verify.mjs 轮（must-stay-green：`story_page_v2.acceptance.c` + `story_typography.acceptance.c` 全件）与固件真编译；10c 白盒复核（nano 强制）；真机目检「第 x 屏 · 共 y 屏」完整可见、不被键帽条裁切、翻屏随动。
- 若真机看屏觉得与 footer 太挤：回退方案需改 footer 226→220 且指示 244→240（两常量）→ 属出界，回 `/triage-change` 重判，本包不预防性改。