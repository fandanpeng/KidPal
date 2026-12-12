# docs-delta · 261212-deploy-dry-run-readonly-stamp-baseline

> 变更：`server/deploy/deploy.sh` 空跑分支改为只读、`verify-deploy.sh` 漂移核验基准改以 `.deployed-commit`
> 戳记录的已部署提交为据（`--base`）。契约四分类 = NO_CONTRACT_CHANGE（零 wire、零契约）。

## 一、随本包更新的文档（仓内）

| 文档 | 改动 | 与实现一致性核对 |
|---|---|---|
| `server/deploy/README.md` | 「部署」段补 `--dry-run` 只读预览（只 fetch 不 checkout、不建工作树、不写文件，清单与源内容从目标提交 `git show` 读取，HEAD 不变）；「核验」段补核验基准 = 戳记录的已部署提交（`--base COMMIT` 显式覆盖、`KIDPAL_DEPLOYED_COMMIT` 单源、不依赖 HEAD）、戳缺失/坏戳报错退出且不回落、每日巡检与手工调用同基准 | 与 `deploy.sh` 第 0/1 步、`verify-deploy.sh` 基准解析三态逐条对照一致（DRY-X4 三要点齐：空跑只读 / 核验以戳记录的已部署提交为基准 / 戳缺失处置） |
| `server/deploy/ecs-bootstrap.md` | 「日常此后」节一句短注：`--dry-run` 起为只读预览、不动克隆 HEAD、核验以戳记录的已部署提交为基准 | 与 README 口径一致；落在 plan §6 允许的「至多一个短句」范围内 |

## 二、文档同步方案（`docs/architecture.md` / `docs/requirements.md`，本 Pod 无写权）

结论：**none（无漂移）**。本包只改服务端运维脚本的空跑行为与漂移核验的仓库侧基准来源，不改核验的运行时机、
不改 systemd 单元、不改 wire 形状、不改引擎面。逐条查过且不需改的位置如下：

| 文档位置 | 现在写的什么 | 应改成什么口径 | 依据 | 备注 |
|---|---|---|---|---|
| `docs/architecture.md` §5.3.3（约 :279）「部署后机械核验」行 | 「`verify-deploy.sh` 在部署前拦截、部署后自检与每日 04:17 … 三个时机运行，尾部调 `engine_patch_check.py`，期望值以仓库内 compose 副本为准 …」 | 无需改 | 本包 `261212-deploy-dry-run-readonly-stamp-baseline`；architect 在 `/triage-change` 比例化 review 中的判断、`taskpackage.docsNoChangeReason` | 三个核验时机不变（仍是部署前/部署后/每日 04:17）；engine-patch 段按 plan §3.3 仍读克隆工作树里的 compose 副本（本包未改该段），故「期望值以仓库内 compose 副本为准」这句话依然成立。本修复改变的是「清单/条目/触发器源文件」的仓库侧读取基准（改为戳记录的已部署提交），该事实不推翻此行的任何陈述 |
| `docs/requirements.md` 全文 | 无 `verify-deploy.sh` / `deploy.sh` / `.deployed-commit` / 漂移核验 / 空跑的描述 | 无需改 | 本包 `261212-deploy-dry-run-readonly-stamp-baseline` | 需求面不描述服务端运维脚本的内部基准来源，零需求语义变化 |

## 三、簿记面（随收口提交）

- `delivery/workstreams/tech-debt-reduction/progress.md`：追加本包交付段（append-only，不覆盖既有行）。
- `delivery/workstreams/tech-debt-reduction/task_plan.md`：在附带小包登记区补本包交付/剩余（live 核对 DRY-L1..L5 归主线程部署轮）。
- 本包不涉及里程碑状态跳变（`delivery/milestones` 零改）。

## 四、残余（不随本包处理的文档面）

- `plan.md` §3.2 要求改 `verify-deploy.sh` 尾部 engine-patch 段脱困口提示措辞，与 §6 / DRY-X2「该段零改动」冲突；
  按较窄范围处理（本包不碰该段），已记入 `taskpackage.json` 的 `notes` 与 `pod-events`（escalation `3bc98da6` 及 resolved `67eb3fa2`）。
  此措辞不构成文档漂移（是脚本内提示文字），无需进上方同步方案。