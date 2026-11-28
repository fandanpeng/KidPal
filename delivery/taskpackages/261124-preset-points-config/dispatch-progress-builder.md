# builder 进度快照 — 261124-preset-points-config

> 惯例非门：每完成一个可交付段落覆盖一次本快照；被中断时最后一份即断点。

## 已完成段落

1. **points.py 实现落地**（`server/gateway/points.py`）
   - PRESET_TARGETS 游乐场 40→100；DEFAULT_TARGET 由 `next(id=='preset-playground')` + `dict(...)` 派生（双字面收口，PPC-E3）。
   - `_load_preset_points` 七条 fail-loud 校验（load 时）；`_all_targets` 为唯一合并位；`_empty_full`/`_load_full`/`_write_state` 接线 `preset_points` 稀疏键（出厂态不落键）；`read_state` 保持 5 键。
   - `set_preset_target_points` 执行器 + `_cmd_target_set_points` + `_CLI_COMMANDS`/`_cli_usage`/`:1385-1388` 注释块接线；回执带 target dict（重放守卫）、禁 delta=/entry_id=、同值 no-op 标 unchanged。
   - `redeem_points` 与 `_cmd_redeem` 函数体零改动（diff hunk 446→856 与 1198→1386 全不触及）。

2. **四件 server/tests/*_units.py 换代**（spike/ledger/cli/goal）
   - spike :288→100；C12 :213 改符号派生(target±1)、:426/:428/:442 改算。
   - ledger C3/C-前置 :261/:262/:265/:271、:324/:325 改算。
   - cli C9/C10/C11：:137/:138/:144/:145、:183/:194 符号派生、:326 假绿重钉 redeem 100、:474/:475/:479。
   - goal C13 :270/:271。
   - 无断言被删除或放宽（11 处删除行全部有配对替换，循环成员数守恒）。

3. **四份声明面**（write SKILL / answer SKILL / workspace-kidpal AGENTS.md / manifest.yaml）
   - write SKILL：:3 description 加改值触发词；:29 九→十；:36 redeem 40→100/delta −100；:105 报错行 40→100；:160 游乐场 100；§2 加 target-set-points 行；§5 加「越界/说不清」两行；§9 加改值 bullet。
   - answer SKILL：:22/:26/:30 改「种子+覆盖」合并解释（键名 preset_points）、出厂刷 100、示例话术自洽；:3/:32/:43/:49 W1 独占行零改动。
   - AGENTS.md :66 redeem 薄意图 points 40→100（redeem_points token 原样保留）。
   - manifest.yaml :240 note 六→十子命令枚举（redeem 原样列出；owner/verify/restart/dst 零改动）。
   - 四面「40」字面零残留（grep 实证）。

## 实测

- server 面：`819 passed / 0 failed / 9 deselected / 137 subtests`（全绿）。
- host 面：`327 Tests / 3 Failures / exit 3`（3 红全为 p1_auxbar_style 上游先存红，与基线一致）。
- 变异证据 8 处逐条执行并还原，均按预期转红；还原后 points.py 与备份逐字节相同、复跑 819 passed。

## 下一步

- 交 verifier / planner 复核（不自评通过）。
- 变异证据六处 + 三条假绿复证结果由 planner 代落 mutation-evidence/（builder 无写权）。