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