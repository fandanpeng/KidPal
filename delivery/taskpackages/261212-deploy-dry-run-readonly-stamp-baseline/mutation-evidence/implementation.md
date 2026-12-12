# 变异取证 · 261212-deploy-dry-run-readonly-stamp-baseline

> 执行者 = builder（dispatch `aa081b4ca7d0d21d1`，implementation 相位）；落盘 = planner（builder 对 `delivery/taskpackages/**` 无写权，按派发书硬约定③代落）。
> 还原方式 = 原文件全文写回（`cp /tmp/kpt-mut-261212/<file>.orig`）+ `sha256sum` 前后比对；未用 `git checkout`。
> 命令基准：冻结验收 `cd server && python -m pytest -q --import-mode=importlib -m "not live" acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py`。

## 一、实现落点基线

- `server/deploy/deploy.sh` sha256（变异前 / 还原后）= `b707723af188093028e6ad52f4e2f7c421756202350e7f59266cc5387d642a73`
- `server/deploy/verify-deploy.sh` sha256（变异前 / 还原后）= `bd6466affbab3adac03883edcb7be0c59d27dde432b53a815401dfd56044f603`
- 基线测试：冻结验收 `14 passed in 37.92s`；新增单测 `9 passed in 20.59s`；回归三件 `39 passed in 21.42s`；全量离线 `server/acceptance server/tests` = `974 passed, 9 deselected, 1 warning, 141 subtests passed in 160.15s`。
- 每条变异前均再次实跑冻结验收确认全绿（M1 前 50.85s / M2 前 37.18s / M3 前 45.29s / M4 前 36.98s / M5 前 34.12s，均 14 passed）。变异互不叠加，每次前序已还原。

## 二、变异表（DRY-X1：「把核验基准改回 HEAD」）

| # | Acceptance | 文件 | 精确变异 | 运行命令（仅目标用例） | 转红测试 | 结果 | 还原 |
|---|---|---|---|---|---|---|---|
| M1 | DRY-A6 | `verify-deploy.sh` | 显式 `--base` 分支：把「校验并解析 `${BASE_ARG}^{commit}`」整段替换为 `BASE_COMMIT="$(git rev-parse HEAD)"`（忽略 `--base`，基准改回 HEAD） | `pytest ... ::DeployDryRunStampBaselineAcceptance::test_dry_a6_base_option_uses_deployed_commit` | `test_dry_a6_base_option_uses_deployed_commit` | `1 failed in 2.34s`：退出码 1 != 0，drift_count 1 | sha256 = `bd6466af…f603` 一致 |
| M2 | DRY-A7 | `verify-deploy.sh` | 戳分支：在 `BASE_SOURCE="stamp"` 前插入 `BASE_COMMIT="$(git rev-parse HEAD)"`（基准改回 HEAD） | 同上，`...::test_dry_a7_default_base_reads_stamp` | `test_dry_a7_default_base_reads_stamp` | `1 failed in 2.57s`：退出码 1 != 0，drift_count 1 | sha256 = `bd6466af…f603` 一致 |
| M3 | DRY-A11 | `deploy.sh` | 第 0 步：`--base "$STAMP_COMMIT"` 改为 `--base HEAD` | 同上，`...::test_dry_a11_deploy_precheck_passes_no_alerts_and_base` | `test_dry_a11_deploy_precheck_passes_no_alerts_and_base` | `1 failed in 2.05s`：`--base` 值 `HEAD` != 戳提交 | sha256 = `b707723a…a73` 一致 |
| M4 | DRY-A13 | `deploy.sh` | 第 0 步：`--base "$STAMP_COMMIT"` 改为 `--base "$(git rev-parse HEAD)"`（HEAD = 较新提交） | 同上，`...::test_dry_a13_head_stamp_mismatch_hint_uses_stamp_base` | `test_dry_a13_head_stamp_mismatch_hint_uses_stamp_base` | `1 failed in 2.61s`：`--base` 取到 HEAD 的提交 != 戳记录的提交 | sha256 = `b707723a…a73` 一致 |
| M5 | DRY-A14 | `verify-deploy.sh` | 同 M1 改法（显式 `--base` 分支改回 HEAD）；部署前核验由 `deploy.sh` 传 `--base <已部署提交>`，被变异忽略后落到 HEAD | 同上，`...::test_dry_a14_dry_run_then_deploy_no_false_drift` | `test_dry_a14_dry_run_then_deploy_no_false_drift` | `1 failed in 5.23s`：输出出现 `REFUSE`（drift_count 1） | sha256 = `bd6466af…f603` 一致 |

还原后最终复跑冻结验收 + 新单测 = `23 passed in 51.68s`（14 + 9）。

## 三、判读

五条断言对「基准改回 HEAD」的修复均敏感：A6 与 A14 落在 `verify-deploy.sh` 的显式 `--base` 分支，A7 落在戳分支，A11 与 A13 落在 `deploy.sh` 到 `verify-deploy.sh` 的接线。M1 与 M5 共用同一处缺陷（A14 的部署前核验由 `deploy.sh` 显式传 `--base`，所以它的敏感性在于核验脚本是否尊重 `--base`），两条测试共享这一处属于如实归因。

## 四、补做变异表 N1–N9（其余九条功能性验收；第一轮验证闸 mutation-check 要求每条都有敏感证据）

执行者仍为 builder（同一 dispatch `aa081b4ca7d0d21d1` 续跑）；实现未改动，补做前后两个脚本的 sha256 与第一节基线逐字一致。每条变异前均实跑完整冻结验收确认 14 passed，变异互不叠加，还原方式同上。

| # | Acceptance | 文件 | 精确变异 | 转红测试 | 结果 | 还原 |
|---|---|---|---|---|---|---|
| N1 | DRY-A1 | `deploy.sh` | 第 1 步空跑分支：去掉 `rev-parse --verify` 预解析，恢复 `git checkout "$REF"` 再 `rev-parse HEAD`（空跑移动 HEAD） | `test_dry_a1_dry_run_keeps_head_and_worktree` | `1 failed in 4.57s`：HEAD 被移动 | `b707723a…a73` 一致 |
| N2 | DRY-A5 | `deploy.sh` | 第 1 步空跑分支：去掉目标提交预解析，直接 `git checkout "$REF"` | `test_dry_a5_unresolvable_ref_fails_without_checkout` | `1 failed in 1.90s`：git 日志含 `ARGV checkout does-not-exist-zzz` | `b707723a…a73` 一致 |
| N3 | DRY-A8 | `verify-deploy.sh` | 显式 `--base` 分支：去掉「解析失败即退出」，改为静默回落 HEAD | `test_dry_a8_bad_base_fails_loud_no_fallback` | `1 failed in 2.15s`：退出码 `0 != 2` | `bd6466af…f603` 一致 |
| N4 | DRY-A9 | `verify-deploy.sh` | 戳分支：去掉「读不出提交 / 提交不存在即退出」两段守卫，改为静默回落 HEAD | `test_dry_a9_stamp_unreadable_or_unknown_commit_exits_2` | `1 failed in 2.12s`：退出码 `0 != 2` | `bd6466af…f603` 一致 |
| N5 | DRY-A10 | `verify-deploy.sh` | 无戳分支：删除「本次核验以克隆 HEAD 为基准」提示行，并从报告删除基准来源字段 | `test_dry_a10_no_stamp_falls_back_to_head_with_notice` | `1 failed in 2.78s`：输出不含 `HEAD` 提示 | `bd6466af…f603` 一致 |
| N6 | DRY-A12 | `deploy.sh` | 第 0 步：删除「戳缺失 / 坏戳即退出」两段守卫，改为直接以 HEAD 为基准继续 | `test_dry_a12_missing_stamp_errors_before_verify_and_fetch` | `1 failed in 1.68s`：核验被调用并进入取码 | `b707723a…a73` 一致 |
| N7 | DRY-A2 | `deploy.sh` | 空跑逐条目判同：不读目标提交的内容，改为读工作树内容与 live 比对 | `test_dry_a2_preview_reads_target_commit` | `1 failed in 3.54s`：有变化的条目未被列出 | `b707723a…a73` 一致 |
| N8 | DRY-A3 | `deploy.sh` | REFUSE 分支：`exit 1` 改为 `exit 0` | `test_dry_a3_deploy_precheck_refusal_keeps_head` | `1 failed in 2.53s`：退出码 `0 != 1` | `b707723a…a73` 一致 |
| N9 | DRY-A4 | `deploy.sh` | 第 0 步条件去掉 `FIRST_RUN` 判断，`--first-run` 不再跳过核验 | `test_dry_a4_first_run_skips_precheck_enters_fetch` | `1 failed in 2.73s`：出现部署前漂移核验段头 | `b707723a…a73` 一致 |

补做后收尾复跑冻结验收 + 新单测 = `23 passed in 54.79s`。

两处改用等价变异的原因（builder 如实报告）：

- N2（DRY-A5）：先按「去掉预解析、静默回落 HEAD 继续」做，断言仍通过，因为取码步的段头本身就回显了坏的引用，且后续仍以非零退出。这条断言真正守护的是「空跑全程不调用 checkout」，所以改用恢复旧空跑行为的变异。
- N8（DRY-A3）：没有采用「核验失败后继续进入取码步」的变异，因为在本机继续执行会在临时目录之外创建 `/opt/kidpal/**` 路径下的目录；改用只改变退出码的等价变异。
