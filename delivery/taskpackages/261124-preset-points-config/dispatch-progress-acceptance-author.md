# dispatch-progress · acceptance-author · 261124-preset-points-config

（进度快照，非门。被中断时最后一份快照即断点。）

## 状态：全部落盘 + 两面红基线已跑完（DONE）

## 已落盘（8 件验收 + 本快照）
- server/acceptance/test_points_e2e_spike.acceptance.py（A 类文本/常量刷 100；C1 簇 K0PTS-A2 充值 50→100+成功路径 150→兑100→余50；C2 簇 K0PTS-A6 加150→兑100→余53；REVISION LOG append）
- server/acceptance/test_points_ledger_core.acceptance.py（A 类文本/常量刷 100 + 陈旧 arch 引据 §5.3.2→§5.4；C3 簇整簇改算 150/100/−100/−95；C4 簇 826 假绿改兑100 + 123/100/23；C5 两处刻意不动兑40；隐藏簇 A5/A6/A8 加额≥100 改算；display floor −100；新增 PpcPresetOverrideAcceptance 类 PPC-A1/A3/A4/B6；REVISION LOG append）
- server/acceptance/test_points_device_ui.acceptance.py（:86 漏网 −95；C6 簇 K2D-A1 种子 150/100/55 + 后续 −95 改算；C7 簇 K2D-A2 摘要 100；REVISION LOG append）
- server/acceptance/test_qq_points_channel.acceptance.py（C8 簇 show 100/充值150/兑100/delta−100/余额50/假绿518改兑100；REVISION LOG append）
- server/acceptance/test_reward_goal_config.acceptance.py（:70 A 类；:474/:477/:489/:505/:506 B 类换代；新增 PpcPresetConfigCommandAcceptance 类 PPC-A2/A5/B1-B5/C4/C5；REVISION LOG append）
- firmware/main/test/points_spike.acceptance.c（C14 12 行：样例帧 100/−100/123−23 + 配对断言 + 注释；REVISION LOG append）
- firmware/main/test/points_device_ui.acceptance.c（仅 :1316 → −100/123/23；k2p_make_home 处加 in-file 注释；C16 十处 + 15 行刻意不动；无 REVISION LOG 节 → 不新造，依据入 review-packet）
- firmware/main/test/reward_goal_config.acceptance.c（C17 七行含 :460 断言消息；无 REVISION LOG 节 → 不新造）

## 红基线（实跑）
- server: `python -m pytest -q --import-mode=importlib -m "not live" server/acceptance server/tests` → **26 failed, 793 passed, 9 deselected, 137 subtests passed**（上游 806/0/137；+13 新 PPC 测试 = 819 收集；26 红 = 13 新能力设计态红 + 13 换代红，全部逐条核实为预期）。
- host: build 编译 3 件 .c 全绿（编译通道 error 零）；elf → **327 Tests / 3 Failures / 0 Ignored**（与上游 327/3/0 完全相同，3 红全为 p1_auxbar_style AB-A1/A2/A4 上游先存红，零新增）。

## 下一步：回执（acceptance[] 字符串数组 / acceptanceTestsFile / redBaselineResult / 逐行处置表 / 变异判据 / builder 交接 / 超读申报 / §4.3 复核）——见最终 SubagentHandback。

## 追补（Step 8b 后）：三处「防退化」就地注释（纯 additive、零断言/零数值改动）
- ledger_core K1L-A4（:881 上方）+ K1L-A8（:1328 上方）各 4 行、qq `redeem --points 20`（:510 上方）5 行，说明「40/20 刻意不随出厂种子换代 + 变异判别力机理 + 指针 plan §12/notes 14(3)」。
- git diff vs HEAD(0430c4ba)：ledger_core +8/0、qq +5/0（零删除）。server 红基线复跑仍 **26 failed / 793 passed / 9 deselected / 137 subtests**（注释不改变任何结果）。

## 追补 2（acceptance-coverage-check 门）：3 处 marker（纯注释、零断言/零数值）
- PPC-C3 marker 加到 qq `test_k3q_a1_redeem_active_target_gate_negative`（:503）与 ledger_core `test_k1l_a4...`（:841）。
- PPC-D marker（`coverage: PPC-D — live-manual …`）加到 reward_goal_config.acceptance.py 文件级 docstring（K4G-L1 下方）。
- PPC-C4 / PPC-C5 marker 本就存在（`# coverage: PPC-C4` / `# coverage: PPC-C5`）；`PPC-C4C5` 是 planner 转录合并，拆回 C4/C5 两条文本已回执。
- git diff vs HEAD(18ce8c5f)：ledger_core +1/0、qq +1/0、reward_goal_config +2/0（零删除）。acceptance-coverage-check 现只剩 stale `PPC-C4C5`（待 planner 代落拆分）。15 个 id（含 C3/C4/C5/D）全部 MARKED；拆 C4/C5 后 AC 闭集仍精确相等。

## 追补 3（B4 判别力补强，tighten-only additive）
- `test_ppc_b4_*` 追加返回值形状断言（首次/重放回执均不含 unchanged + 两次回执逐键相等），闭合「删 receipts 载荷 target 键 → 重执行 → 同值 no-op 吸收 → revision 判据抓不到」缺口；REVISION LOG append 一条。git diff vs HEAD：reward_goal_config.acceptance.py **+32/0**（零删除）。
- 实跑：B4 单测 **1 passed**；全量 server **819 passed / 0 failed / 9 deselected / 137 subtests**（pristine 树 `014dec9b`，有效信号）。