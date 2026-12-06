---
id: TECH-261105-p3-list-screen-label-clipped
title: P3 故事列表分屏指示「第 x 屏 · 共 y 屏」真机不可见——绘制 y=262 撞键帽条上沿 262 被裁
domain: tech
status: closed
severity: SHOULD
owner: 主线程（固件 P3 列表渲染面，按包分流）
trigger: 下个动 story_page 列表渲染 / 键帽条布局的包顺手修（一行常量位移动）；或 human 指定并入观感快环
opened: 2026-11-05
closed: "2026-12-06"
closedBy: "261205-story-list-screen-y"
paths: ["firmware/main/display/story_page.c"]
source: 2026-11-05 真机轮（261104-k0a-four-page-skeleton K0A-E3 验收轮附带发现，human 看屏照片 + 代码坐标核对）；同轮发现者 = planner，human 裁「记 debt 后收口 K0a」
handoff: 修复 = 把 KSTORY_LIST_SCREEN_Y 从 262 移到键帽条上沿之上（如 240-248 带与 footer 226 的间距核对）；改动触 story_page.c 冻结齿面（SPV2 像素齿不探该标签位，预计零齿冲突但须复跑 story_page_v2/story_typography 确认）；host 齿探不到此缺陷（host 不画键帽条）——修复后须真机看屏验证
---

**现象**（human 看屏照片，2026-11-05 10:47）：故事列表 4 屏 16 条时，屏上看不到「第 x 屏 · 共 y 屏」分屏指示；requirements S-F2.1 AC1（v1.28）要求「列表超一屏时底部显示『第 x 屏 · 共 y 屏』」。

**根因（已钉到代码）**：分屏指示实现存在（`story_page.c:1352-1358`，`v->screens > 1` 即画），但绘制纵坐标 `KSTORY_LIST_SCREEN_Y = 262`（`story_page.c:67`）恰好落在**键帽条上沿 262**，被键帽条渲染覆盖/裁切——真机不可见。同案前科在案：`story_page.c:1562` 注释「268 被键位条上沿 262 裁切（真机照片实证）」（同类撞键帽条问题在该元素上修过，列表分屏指示漏改）。

**为什么 host 齿探不到**：host runner 不画键帽条（设备专属渲染叠层），像素探针在 host 帧上能看到 262 处的标签——host/真机不等价接缝的又一实例（K0A-E3 真机轮价值实证）。

**修复建议**：`KSTORY_LIST_SCREEN_Y` 上移至键帽条上沿之上（与 footer 226 行距核对，建议 240-248）；改动为单常量位移，须复跑 story_page_v2 / story_typography 冻结齿确认零冲突 + 真机看屏验证。

---

**对账注记（2026-11-22，主线程，append）**：本条 frontmatter 原为 `status: open` / `severity: MINOR`，两者都在 debt 账闭集之外（status 闭集 = blocker/deferred/accepted-risk/closed；severity 闭集 = BLOCKING/MAJOR/SHOULD/COULD/NIT/OPTIONAL/FYI），致 `debt-render` 不收录、主 INDEX 完全看不到本条。对账归一：status → `deferred`（等触发，尚未修）；severity → `SHOULD`（原 MINOR 按 rubric 取最近上档，理由是缺陷直接违反 S-F2.1 AC1 的屏指示要求，不静默降级；如 human 认为应按 NIT 计，可再改）。同日代码复核：`story_page.c:67` 的 `KSTORY_LIST_SCREEN_Y` 仍为 262，缺陷未修，本条继续在册。

---

**修复落地（2026-12-06，integrator，append · 包 `261205-story-list-screen-y`）**：

- **实现**：`firmware/main/display/story_page.c:67` 的 `KSTORY_LIST_SCREEN_Y` 由 `262` 上移至 **`244`**（单常量数值 + 注释语义「244 避键帽条上沿 262 裁切」；`KSTORY_LIST_FOOTER_Y=226` 及其它常量、逻辑、文案、行流几何均未动）。坐标依据（plan.md 冻结）：`font_puhui_14_1.line_height=18`，键帽条上沿 262，footer 占 226..244，可容区间 `y∈[244,244]`（244+18=262 恰好贴边），取 244。
- **host 套件（SLSY-A1 must-stay-green）**：`344 Tests / 3 Failures / 0 Ignored`；3 红 = 既有存量美术锚 `p1_auxbar_style.acceptance.c` AB-A1/AB-A2/AB-A4（非本包责任）；`story_page_v2.acceptance.c`（SPV2-A2 分屏指示逐字 / SPV2-B1 真帧 / story_list_rows4 复用键）与 `story_typography.acceptance.c`（STY-A1/A7 + 列表分屏不随动 + 复用键守卫）两族全 PASS、零新增红。改动文件真实编译进 `host_infra_test.elf`。证见 `delivery/taskpackages/261205-story-list-screen-y/host-suite-evidence.md`。
- **final bearing verify（r3）**：绿（`verifier-evidence/rounds/r3.json`，`ok:true` / `observedGateExit:0`；firmware-build 闸真编译 exit 0，acceptance 闸结构性 oracle-pass，unit scope 内 0 条可跑诚实绿跳过）。
- **仍待（承重判分位 SLSY-X3）**：真机目检——故事列表 ≥2 屏（16 条）时屏上「第 x 屏 · 共 y 屏」完整可见、不被键帽条上沿 262 裁切、不与 footer「说『我要讲故事』/『帮我记下来』开录新的」视觉粘连、翻屏随动（human 持板；**未履行不得 PASS / 不得合并**）。host 齿探不到此缺陷（host runner 不画键帽条），此半由人工目检兜底。
- **账本状态**：`status` 维持 `deferred`、`closed` 留空。真机目检 PASS 后由主线程翻 `closed` 并跑 `debt-render` 归位（integrator 不翻 closed、不跑归位）。
- **follow-up 候选（可选，本包未做）**：几何不变量齿 `KSTORY_LIST_SCREEN_Y + 18 <= 262`——加入会把本 nano 包推成 Lite，本包不做，留作后续候选。

---

**闭账（2026-12-06，主线程，append）**：**SLSY-X3 真机目检 PASS**。包 `261205-story-list-screen-y` 合并本地 main（merge `7f619b29`）后，human 持板目检——故事列表 ≥2 屏时「第 x 屏 · 共 y 屏」完整可见、不被键帽条上沿 262 裁切、不与 footer 粘连、翻屏随动（human 原话「可以了」；pod-events human-decision eventId `16179d63-346f-40a7-84e3-198ca20453c1`）。承重判分位履行，缺陷闭环。frontmatter 翻 `status: closed` / `closed: 2026-12-06` / `closedBy: 261205-story-list-screen-y`，由渲染脚本归位 `_archive/2026/`。
