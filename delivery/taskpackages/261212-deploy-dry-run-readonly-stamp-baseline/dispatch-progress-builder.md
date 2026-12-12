# dispatch-progress · builder · 261212-deploy-dry-run-readonly-stamp-baseline

状态：实现完成，冻结验收 14/14 全绿（2026-12-12）

## 已完成段落

- 读完 input-brief / plan.md / 冻结验收文件 / taskpackage.json / 先例三件与现有脚本。
- 方向 A（deploy.sh 空跑只读）：
  - `--dry-run` 只 fetch、不 checkout；目标提交用 `git rev-parse --verify "${REF}^{commit}"`
    解析，失败非零退出并明确报错（HEAD 不变）。
  - 铺放清单与各条目源内容从目标提交 `git show` 读取（不建 worktree、不写文件）；
    缺源文件明确报错；判同口径沿用行尾归一后比 md5 的同一段表达式。
  - 空跑结束输出「预览基于目标提交 X、克隆 HEAD 保持不变」；头部 `--dry-run` 说明同步改述。
- 方向 C（verify-deploy.sh 以已部署提交为基准）：
  - 新增 `--base COMMIT`；基准解析顺序 = 显式（不可解析退出 2）→ 戳（env
    `KIDPAL_DEPLOYED_COMMIT`，缺省 `/opt/kidpal/.deployed-commit`；坏戳/不存在退出 2）→
    HEAD（打印提示）。仓库侧清单/条目源/触发器源一律 `git show <基准>:<路径>` 读取。
  - 报告 `repo_commit` 记实际基准，新增 `base_source` 字段（explicit/stamp/head）。
  - deploy.sh 第 0 步：`STAMP` 定义上移；读戳、导出 env、传 `--base <戳提交>`（并带
    `--no-alerts`）；戳缺失/坏戳在调用核验前退出 2（含两种处置）；HEAD 与戳不一致只提示；
    REFUSE 提示改写为「基准=已部署提交 + 首选手工回流 + --first-run 仅首次」。
- 文档：README 部署入口/核验两节写明空跑只读、核验基准=戳记录、戳缺失处置；
  ecs-bootstrap「日常此后」加一句短注。
- 单测：`server/tests/test_deploy_dry_run_units.py`（9 条，基准解析五态 + 报告字段 +
  空跑只读/ref 失败 + 戳缺失不取码）。
- 未改：verify-deploy.sh 第 310 行附近 engine-patch 段脱困口提示（硬边界「engine-patch 段
  零改动」/ DRY-X2 优先，已在交付报告 Red Flag 说明与 plan §3.2 的措辞）；
  timer/备份/积分/overlay/重启/落戳/第 5 步自检调用方式零改动。

## 自测（实跑）

- 冻结验收：`cd server && python -m pytest -q --import-mode=importlib -m "not live"
  acceptance/test_deploy_dry_run_stamp_baseline.acceptance.py` → **14 passed**。
- 新单测：`tests/test_deploy_dry_run_units.py` → **9 passed**。
- 回归三件：**39 passed**。
- 全量离线：`server/acceptance server/tests` → **974 passed, 9 deselected, 141 subtests passed**，0 failed。
- 变异验证（DRY-X1）：M1(A6)/M2(A7)/M3(A11)/M4(A13)/M5(A14) 五条「基准改回 HEAD」均实测
  转红，已用原文件全文写回 + sha256 前后一致还原。全文见交付报告。
- 补做变异（第一轮 mutation-check 证据缺口，9 条，实现未改）：N1(A1 空跑恢复 checkout)、
  N2(A5 去掉预解析直接 checkout)、N3(A8 坏 --base 静默回落 HEAD)、N4(A9 坏戳静默回落 HEAD)、
  N5(A10 去掉 HEAD 提示与 base_source 字段)、N6(A12 去掉戳缺失守卫)、N7(A2 空跑判同改用工作树)、
  N8(A3 核验失败退出码 1→0)、N9(A4 去掉 --first-run 跳过)——九条均实测转红并字节还原。
  【偏离说明】N2 用「直接 checkout（旧空跑行为）」而非「静默回落」，因原实现里 ref 会回显在
  `== git fetch + checkout $REF ==` 段头、且回落分支后续仍会非零退出，两种写法都未能让 A5 转红，
  故改用旧行为 checkout 触发 A5 明确守护的「空跑不得调用 checkout」断言；N8 用 exit 1→0 而非
  「继续取码」，因本机 `/` 可写、`/opt` 不存在（映射进 Git 安装目录），真「继续取码」会在临时目录外
  创建 `/opt/kidpal/**`，违反不得越界写约束。两条断言均对所选等价变异敏感（实测转红）。
- 收尾复跑：冻结验收 + 新单测 = `23 passed in 54.79s`；两脚本 sha256 与基线一致
  （deploy `b707723a…a73` / verify `bd6466af…f603`），LF 保持。

## 下一步

- 交 planner：实现 + 自测 + 变异报告（A6/A7/A11/A13/A14 基准改回 HEAD 实测转红）。