# dispatch-progress · acceptance-author · 261212-oneshot-wrapper-machine-marker

## 已完成

- 新冻结件 `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py`：逐条实现 OMM-A1..A5（A4 拆归档/播报两法）。A6/A7 按任务说明不重复造（分别由重锚后的 memory_isolation 既有断言、全量基线承载），已在件头 docstring 声明覆盖去向。
- 重锚 `server/acceptance/test_261022_memory_isolation.acceptance.py`：`K3_ONESHOT_ORGANIZE_WRAP` / `K3_ONESHOT_GUIDE_WRAP` 两常量并入机器指令显式标记（新增本件独立字面 `K3_ONESHOT_MACHINE_MARKER`，不从 front_app 导入）；三处整条消息逐字相等断言（①整理 / ②引导 / ④空制品回退）保持整串 assertEqual 强度，各加一行 261212 重锚注释；device-id 缺席降级路径断言未动；件头补一段重锚说明。
- 红基线实跑：新件 `-m "not live"` = 5 failed（A1/A2/A3/A4×2）+ 1 passed（A5），exit 1，零 collection error；全量 `server/acceptance` = 6 failed / 574 passed / 9 deselected / 45 subtests passed，6 条红 = 5 条新件设计态红 + 1 条重锚设计态红（memory_isolation，正是标记未加导致整串不等），零意外新增红。
- A7 出圈两文件另跑：`deploy/honcho/backfill/test_backfill_honcho_unit.py` + `tests/test_story_cancel_lifecycle_units.py` = 75 passed / 3 subtests，exit 0。

## 已落盘路径

- `server/acceptance/test_261212_oneshot_machine_marker.acceptance.py`（新增）
- `server/acceptance/test_261022_memory_isolation.acceptance.py`（重锚）

## 下一步

- 交 planner：核对验收对 story 的忠实度与 decisionCoverage 承载（D1→OMM-A1、D2→OMM-A4 + 本件 A4；D3/D4→exitCriteria；D5→dropped）。
- builder 按 plan §2 在 `front_app.py` 两处消息拼装加 `_ONESHOT_MACHINE_MARKER` + 写侧标记剥离；改后重跑两条红基线应转绿（A1..A4 绿、全量无红）。