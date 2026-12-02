# dispatch-progress · acceptance-author · 261128-pfd-cloud-deduct

（进度快照，非门。被中断时最后一份快照即断点。）

## 状态：全部落盘 + server 红基线已跑完（DONE）

## 已落盘（1 新建 + 7 改写验收件 + 本快照）
- **新建** `server/acceptance/test_points_deduct_confirm.acceptance.py`（changeManifest 第 20 项）：PDC-A1（deduct 三护栏）+ PDC-B1..B8（确认环云端半 + 四条拒绝沿 + 来源门禁 + redeem 显式拒绝 + 结构化拒绝）。自含 I/O doubles（_FakeUpstream/_FakeDeviceSocket/_FakeEngineLeg）+ 两拍真泵（pump_upstream_to_client + pump_client_to_upstream 同一 device socket 贯穿 pending）+ 直调 EQ-1 缝。
- `server/acceptance/test_points_e2e_spike.acceptance.py`：① D-14 A 组白名单基数 9→10（RED 消息同步）+ points_confirm 正锚；② C-1 AGENTS.md 薄意图锚 (add,redeem)→(add,deduct) + deduct 正锚 + redeem 退役负锚；③ F-06 GATEWAY_DECISION 循环成员换代；④ K0PTS-A2 兑换门语义换代（A 类）→ 扣分三护栏；⑤ K0PTS-A6 CLI redeem→deduct（B 类）；⑥ REVISION LOG append（符号名，无裸行号）。守卫 (i)/(iv)/(v) 零触碰。
- `server/acceptance/test_qq_points_channel.acceptance.py`：C-2 needle (redeem 子命令,redeem)→(deduct 子命令,deduct)；K3Q-A1 兑换目标门本体语义换代（A→新扣分护栏，单笔≤余额 + 事由必填）；K3Q-A7 零触碰。
- `server/acceptance/test_session_end_intent.acceptance.py`：C-4 POINTS_ACTIONS (add,redeem)→(add,deduct) + :12/:336 docstring；消费循环加**拒绝理由判别**（含 "gateway intent decision"、不含 "unknown"，防 C-4 vacuous 绿）。
- `server/acceptance/test_points_device_ui.acceptance.py`：B 类造数 redeem_points→deduct_points（K2D-A1 种子）；单写入口结构锚追加 deduct_points 计数 = 1 平行正锚（**未**施加 assertNotIn 负锚——扣分写账正落在 _consume_kidpal_control 私有上行段（与 delete_entry 内联同型），负锚会把合法内联实现钉反；改以正锚守单 writer）；redeem 负锚保留。
- `server/acceptance/test_points_ledger_core.acceptance.py`：A 类 K1L-A4 兑换目标门→扣分三护栏（test_k1l_a4_deduct_guardrails_target_independent）+ K1L-A8 末段「兑换跟随目标」整段退役；B 类 K1L-A3/A5/A6/A8 造数 redeem→deduct（负 delta/余额链/去重/重放/快照断言等价保留）；C 类 K1L-A5 fn_name 循环与注释刷新；REVISION LOG append。
- `server/acceptance/test_reward_goal_config.acceptance.py`：A 类 K4G-A5 切后兑换只认新分值→扣分与激活目标无关（test_k4g_a5_post_switch_deduct_target_independent）；B 类 K4G-A6 造数 redeem→deduct（历史名目快照等价保留）；C 类 prose 刷新；REVISION LOG append。
- `server/acceptance/test_record_dialogue_guide.acceptance.py`：纯 C 类 docstring 刷新（add/redeem→add/deduct），无断言改动。

## 未动（非本角色写域）
- `server/tests/**`（test_points_spike_units / cli_units / ledger_units / goal_units）：builder 落——含 D-14 第二条基数 9→10、C-5 集合成员换代、PDC-A4 live-shape 读取冒烟。
- `firmware/**`（W2 写域）：含 points_spike.acceptance.c 的 redeem 负锚等。

## 红基线（实跑，仓根绝对路径）
- 命令：`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"`
- 结果：**24 failed, 500 passed, 9 deselected, 1 warning, 43 subtests passed in 61.62s**，EXIT_CODE=1。
- 24 红逐条核实为预期「新能力缺失」红：新件 9（PDC-A1/B1..B8）+ device_ui 2（K2D-A1 造数 deduct 缺、K2D-A4 deduct 计数 0）+ e2e_spike 3（A2 deduct 缺、A3 points_confirm/deduct 未落、A6 deduct CLI 缺）+ ledger_core 5（A3/A4/A5/A6/A8 deduct_points 缺）+ qq 2（K3Q-A1 deduct CLI 缺、K3Q-A5 SKILL 缺 deduct）+ reward_goal 2（A5/A6 deduct 缺）+ session_end 1（deduct 未进 GATEWAY_DECISION → 理由非「网关决定类」）。无一条来自语法/依赖/测试写错。
- 守卫零回归：story_cover_nav（守卫 iii）10 passed；其余相邻冻结件全绿；record_dialogue 17 passed。

## 下一步：回执（acceptance[] / acceptanceTestsFile / redBaselineCommand+Result / 来源 refs / 变异点建议 / 超读申报 / 归属说明）——见最终 SubagentHandback。

## 追补（plan 复核 builder 回执后 4 条覆盖面缺口；acceptance 唯一写点补钉 · 仅 `server/acceptance/**`）
- 改动文件：`server/acceptance/test_points_e2e_spike.acceptance.py`（K0ptsQqCliAcceptance 类 + 新增 PdcE7AnswerSkillSemanticsAcceptance 类 + ANSWER_SKILL 路径常量 + REVISION LOG append）。
- ① K0PTS-A6 两条 deduct 调用补 `--command-id`（dd-ok / dd-over），测语义（扣分 / 超余额）而非 usage。
- ② 新增 `test_k0pts_a6_deduct_requires_command_id`：deduct 缺 `--command-id` = usage error（exit 2 + usage + state 零写）。**该条现为红**（builder 当前 `--command-id` 可选，将改必填）。
- ③ 新增 `test_k0pts_a6_redeem_subcommand_retired`：`redeem --points 100` = 未知子命令 usage error（rc 非 0 + `unknown subcommand` + 非 `Traceback` + state 零写）。现绿。
- ④ 新增 `PdcE7AnswerSkillSemanticsAcceptance`：读 `kidpal-points-answer/SKILL.md` 现文机器断言——「兑换键」0 / 门禁「够」口径 0 / 「只报」「能不能兑换」0；进度线「还差」「进度线」在；「只读」「零写权」在。现绿；已 mutation 探针（临时加「够 / 不够」→ 转红）验证后复原（SKILL 零残留，git diff 仅剩 builder 自身未提交改动 6/6）。
- 实跑（仓根绝对路径）：`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"` → **1 failed, 526 passed, 9 deselected, 1 warning, 43 subtests passed in 60.48s**，EXIT_CODE=1。仅第 ② 条红（=plan 预期），其余全绿。