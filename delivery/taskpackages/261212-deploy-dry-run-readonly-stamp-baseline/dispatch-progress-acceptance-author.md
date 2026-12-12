# dispatch-progress · acceptance-author · 261212-deploy-dry-run-readonly-stamp-baseline

状态：冻结完成（2026-12-12）

## 已完成段落

- 读完 input-brief / plan.md §3 §5 §6 / taskpackage.json / 先例三件（observability batch /
  live-fix / units）与 acceptance-evidence。
- 夹具在本机（Windows + Git Bash）实测跑通：裸远端 + `--depth 1` 部署克隆 + 真实
  deploy.sh / verify-deploy.sh 逐字节入夹具 + manifest dst 指向临时 live + python3 / docker /
  curl / install / systemctl / git 六类 PATH 垫片；正式部署路径以 git 包装在取码步钉停
  （`GITWRAP-CHECKOUT-BLOCKED`，退出 42），不越界写 `/opt/kidpal/**`。
- DRY-A1..A14 全部落为测试函数（一函数一条；A9 内含两个子场景）。
- 红基线实跑：`cd server && python -m pytest -q --import-mode=importlib -m "not live"
  acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py` →
  **11 failed / 3 passed in 27.65s**，零收集错误。
  设计态红 = A1 / A5 / A6 / A7 / A8 / A9 / A10 / A11 / A12 / A13 / A14；
  现态绿 = A2 / A3 / A4。逐条红因与 plan 预期一致（详见交付报告）。
- 既有三件回归（batch / live-fix / units）：**39 passed in 17.24s**。

## 已落盘路径

- `server/acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py`（唯一验收写点）
- 本进度快照

## 下一步

- 交 planner：冻结件 + 红基线报告；builder 按 plan §6 改 deploy.sh / verify-deploy.sh /
  README，并通过 DRY-X1 五条变异（A6/A7/A11/A13/A14 基准改回 HEAD 必须转红）。