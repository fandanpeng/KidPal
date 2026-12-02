# dispatch-progress · builder · 261128-pfd-cloud-deduct

## 已完成

- `server/gateway/points.py`：新增 `PointsReject(ValueError)`（结构化 code + balance/requested/shortfall）、
  `_deduct_shape_check` / `_deduct_balance_check` / `preview_deduct` / `deduct_points`（三护栏、任意金额
  任意名目、command_id 重放 → 短窗去重负 delta → 余额门）；退役 `redeem_points` / `_cmd_redeem` /
  `_CLI_COMMANDS["redeem"]` / usage redeem 两行；新增 `_cmd_deduct`（只旗标形
  `deduct --points N --reason TEXT --command-id ID`，`--command-id` **必填**（与 add/delete 一致，
  PDC-A5：缺 = usage error exit 2）；砍位置形）；C 类注释/docstring 刷新（历史 reason 快照保留）。
- `server/gateway/display_schema.py`：`VALID_VIEWS` 9→10 加 `points_confirm`；`POINTS_SOURCE_GATED_VIEWS`
  加 `points_confirm`；`GATEWAY_DECISION_CONTROL_ACTIONS` 成员换代 `redeem_points → deduct_points`；
  `SELF_PUSH_EXEMPT_CONTROL_ACTIONS` 零改动；`_points_floor` 收窄 `else`→`elif points_ledger`、新增
  `elif points_confirm`（五键校验）、末尾 fail-closed 默认分支。
- `server/gateway/front/front_app.py`：`_POINTS_CONTROL_ACTIONS` 加 `deduct_points`（保留 `redeem_points`
  供显式拒绝）；新增 `_POINTS_CONFIRM_PENDING`（WeakKeyDictionary + 属性回退）、`_inject_points_speech`
  注入单源、`_points_reject_speech`、`_consume_deduct_intent`（preview → pending → points_confirm +
  确认提示语，零落账）、`_handle_points_confirm`（本连接 pending 闭集校验 → deduct_points → 恰一帧
  points_home）、`_points_confirm_sweep(now=None)`；`kidpal_points_confirm` 挂 `_consume_kidpal_control`；
  redeem_points 一个版本显式拒绝 + 语音；sweep 挂 `_story_sweep_loop`。
- `server/deploy/` 五面：workspace-kidpal/AGENTS.md（:15/:66/:68 语义换向）、workspace-main/AGENTS.md
  （:250 加/扣/查/删）、write SKILL（deduct 子命令 + 扣分纪律 + 报错表 + 描述）、answer SKILL（进度线口径、
  删「兑换键」事实错误、add/deduct）、manifest.yaml（note 子命令 + :234 注释）。
- `server/tests/` 4 件：spike_units（DeductPointsTests 换代、白名单 10、C-5、deduct CLI）、cli_units
  （deduct 回执/护栏/重放/usage）、ledger_units（deduct 造数 + PDC-A4 LiveShapeReadSmokeTests）、
  goal_units（deduct CLI 动词）。

## 落盘文件（12 项，全部 ⊆ changeManifest 20 项）

server/gateway/{points.py, display_schema.py, front/front_app.py}、server/deploy 5 面、server/tests 4 件。

## 验证

- 全量（planner 复核补钉后）：`834 passed, 9 deselected, 137 subtests passed`（0 failed）。
- `grep -rn "redeem" server/deploy/` = 0；补盲轴 `兑(?!换|现)` = 0。
- 变异证据 9 条（PDC-A1/B1–B8）turnedRed=True / restoredGreen=True —— 文本见回执（mutation-evidence.md
  因 scope-map 拦截，由 planner 代存）。

## 最小修复（planner 复核后）

- 唯一修复点：`server/gateway/points.py::_cmd_deduct` 把 `--command-id` 从可选改为**必填**
  （`_require` 三旗标 + `opts["--command-id"]`）；docstring 与 `_cli_usage` 同步（`[--command-id ID]`
  → `--command-id ID`）。自家单测 `test_points_spike_units.py` 补一条「缺 --command-id → exit 2」并给
  非整数用例补 `--command-id`。仅触 `points.py` + 该单元件；acceptance-author 新增的
  `test_k0pts_a6_deduct_requires_command_id` 转绿。

## 下一步

- planner 代存 mutation-evidence.md 全文；verifier 复核。