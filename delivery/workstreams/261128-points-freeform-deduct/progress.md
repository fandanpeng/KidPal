# progress · 261128-points-freeform-deduct

> append-only 调度与 launch 面记录。设计权威 = [PROPOSAL.md](PROPOSAL.md)；拆包评审 = [review.md](review.md)；分波计划 = [task_plan.md](task_plan.md) / [roadmap.md](roadmap.md)。

## 2026-12-01 · W1 `261128-pfd-cloud-deduct` launch 面准备

**调度判定**：本批单包 = W1（`261128-pfd-cloud-deduct`，mergeOrder 79，riskTier high / rigor full / sourceType proposal）。依据 = 依赖图 `dependsOn: ["261124-preset-points-config"]` 已满足（261124 于 2026-12-01 全四面闭环：实现合本地 main `c12d445c`、PR #58 由 human 网页合并 `82132de2`、live 部署与真机轮四条 PASS、spine `closed`）。W2（`261128-pfd-device-confirm`，mergeOrder 80）本次不点火——human 2026-12-01 指示先起 W1；W2 的 launch 前置已只余相位前置（W1 live 后收口），开发相位随时可起。

**worktree**：就地复用 `C:/AI/KidPal-pod-m2`（常驻分支 `dev/pod-m2`；human 2026-12-01 指示「就在这个 pod 做，别新建」）。上一包 261124 已 merged，树内 tracked 干净、无 untracked 残留；`firmware/managed_components` 软链与 `firmware/main/test/host_app/sdkconfig` 在位。本包 `server/**` 单面，不需要固件环境等价化（步骤 4 对复用树本就跳过）。专属图索引 `C-AI-KidPal-pod-m2` 在册（status=ready，22747 nodes / 68699 edges）。

**专用 base ref**：`base/261128-points-freeform-deduct` @ `c4a21d50`（自 main 建出；main 已含 261124 实现与四件套拆包产物）。`dev/pod-m2` 已 ff 至同一提交，点火时 `git rev-parse HEAD` = `c4a21d50`。**包级 diff（终验 scope 圈定 / detect_changes / 白盒复核 / 合并范围）恒用此 ref，不用 main。**

**门结果**：
- `node .claude/scripts/portfolio-reconcile.mjs --check-launch 261128-pfd-cloud-deduct --base-ref base/261128-points-freeform-deduct` = `ok:true / blocking:[] / warn:[]`。四条 launchPreconditions 已在 `dev/pod-m2` 头提交（本文件所在 launch commit，= base ref 的直接子提交）回填 verified；`--check-launch` 的 warning 通道读的是 base ref 树内快照（`c4a21d50`），故仍会把四条列成 pending——这是「基准 ref 先于 launch commit」的既设计形态（同型先例 261124 启动卡），**不是未核**；以 taskpackage.json 的 `status: verified` 与各条 evidence 为准。
- `node .claude/scripts/settings-lint.mjs` = 3 files, 0 RED, 0 WARN。
- board 预填：`devloop/pods/261128-pfd-cloud-deduct.json` = `status: queued / mergeOrder: 79 / worktreePath: C:/AI/KidPal-pod-m2`（`running` 归 planner intake 翻）。

**上游已知红基线（producer 记锚，五要素）**：

- **server 面**：`515 passed, 9 deselected, 1 warning, 43 subtests passed`（0 failed）。
  - 命令：`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"`（仓根起）
  - 日期：2026-12-01 ｜ 量测 HEAD：`c4a21d50` ｜ 面域：`server`
- **host 面（firmware）**：本轮未量测——本包 changeManifest 全在 `server/**`，与 `firmware/**` 交集为 ∅（门 1 程序化比对结论）；host 面基线留待 W2 点火时现测。
- **consumer 差异判停**：Pod 起包 HEAD = `c4a21d50`；引用本锚前先跑 `git diff --quiet c4a21d50 HEAD -- server`，零差异 → 引用本行（SHA + 命令 + 本落盘锚三件齐），有差异 → 重跑该面。

**契约判定**：`NO_CONTRACT_CHANGE`——契约 §1.3⑨ / §1.4 / §1.5 已随架构+契约批 landed（`7e27fc63`，review id `261128-arch-review-points-freeform-deduct`）；本包 = 纯实现兑现，零契约 diff。

**启动卡**：`delivery/taskpackages/261128-pfd-cloud-deduct/launch-card.md`（七要素；Git-tracked，随本批 commit 进 base ref）。

**遗留 human 项**：① launch 命令由 human 自跑（本 skill 不代跑）；② 本包为 server 单面包，正常开发相位不涉真机；收口部署与 live 验证在合并后按既有发布边界（`release-pr.mjs --publish` 推 `release/*`，PR 合并归 human）。

## 2026-12-02 · W1 intake：1g 前置技术预评 + D-14 v1.2 amend

- **1g 派发**：planner 派 architect 做只读前置技术预评（技术方案意见 / changeManifest 复核 / redeem 两轴 census + 新增补盲轴 / 相邻冻结锚复扫 / 行号漂移修正）。回执三件最高优先：① `display_schema._points_floor` 是 `POINTS_SOURCE_GATED_VIEWS` 的第二消费点（plan 未记）——不加 `points_confirm` 分支会让每帧确认帧被 `points_ledger` 兜底拒掉、front 静默零帧；② 第五个部署面 `openclaw-skills/workspace-main/AGENTS.md:250`（单字「兑」）原不在 manifest；③ 新查出未授权冻结断言对撞 C-5。
- **C-5 human 裁定**：Pod 内以 AskUserQuestion 显式提问（未自裁），human 原文「同型授权，amend D-14 到 v1.2（推荐）」，决策入 pod-events `human-decision`（`8bf5d4be-c9f0-4a1a-9573-a0fe4480a754`）。PROPOSAL 已 amend：状态行 v1.1 → v1.2 + D-14【v1.2 amend】段 + §7 末条；**v1.1 内容与其余各节逐字未动**，不重过门 1。
- **pin 同步**：PROPOSAL 新 pin `sha1:a23a86dd97897ce2`；两包 `origin.upstreamFrozen` 与 workstream `decision-coverage.json` 已重算回填（机制性同步，无设计变更）。
- **changeManifest 19 → 20**：按 PROPOSAL §3.4 逃生门第 6 条（1g 唯一扩单通道）增补 `server/deploy/openclaw-skills/workspace-main/AGENTS.md`；评估依据 = 补盲轴 census + 全域 grep 确认无冻结断言引用（零授权风险）。
- **census 权威产物** = `delivery/taskpackages/261128-pfd-cloud-deduct/census-redeem.md`（1g 实跑 330 行 / 24 文件；W1 面 312/18；M1-01 supersede 句已载）。
- **plan.md 回填**：新增「技术方案（planner+architect 预评）」节（含 D-1 最高优先项与行号漂移全表）、C 节补 C-5 行、prompt 面 4 → 5、§9 复扫零命中记录、census 落点改指 census-redeem.md。
- **CLI 形态裁定（planner）**：`_cmd_deduct` 只保留旗标形 `deduct --points N --reason TEXT [--command-id ID]`，砍 legacy 位置形（位置形可绕过事由必填护栏）。