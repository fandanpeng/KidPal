# 启动卡 · 261128-pfd-cloud-deduct

跑 `261128-pfd-cloud-deduct`（workstream `261128-points-freeform-deduct` 的 **W1**，mergeOrder **79**；rigor=full，riskTier=**high**，sourceType=proposal，gateProfile=`contract-drift / state-machine / security / ai-cost-audit / test-quality / evidence-integrity / docs-sync`）。

- **reviewed plan**：`delivery/taskpackages/261128-pfd-cloud-deduct/plan.md`（+ `taskpackage.json`，均已在 base ref 内）。设计权威 = `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`（**FROZEN v1.2**，pin `sha1:a23a86dd97897ce2`；v1.2 = 2026-12-02 human 裁 C-5 同型授权后的 D-14 amend，v1.1 内容逐字未动）与同目录 `review.md`（分流 review F-01–F-12 + 门 1 M1-01–M1-04，pin `sha1:e9328e09ae54465e`）；决策覆盖 = `decision-coverage.json`（38 条决策 / 10 条跨包行为）。
- **上游三面 anchors（全部已 landing，不等任何上游面）**：req = `docs/requirements.md` v1.73 frozen（`780f8973`）；arch = `docs/architecture.md` §12 changeId 行 `261128-arch-review-points-freeform-deduct`（landed `7e27fc63` / tree `982ee968`，landing-verifier PASS）；contract = `ACCOMPANIES_SPEC_CHANGE`，同批原子落 `7e27fc63`（§1.3⑨ `points_confirm` 新增、§1.4 redeem 行删除 + deduct 行新增、§1.5.3 白名单 9→10、§1.5 第 7 条结构化拒绝回执）。spine = `delivery/intake/261128-points-freeform-deduct.md`，anchors **4/4**、`status: in-flight`。
- **本包是 261124 的语义后继，方向正好相反**：261124 启动卡写下「不得创建 `deduct_points`、不得删 `redeem_points`、不得碰 `front_app.py` / `display_schema.py`」——**本包的全部正式工作就是拆掉这三条禁令**：建 `deduct_points` 三护栏、退役 `redeem_points` 与目标锁、改 front 确认环与白名单。已 landed 的 spec 此刻超前于 code，本包落地后该漂移窗口关闭。**但计划面/冻结验收的换代授权边界必须逐条照 plan.md §「冻结验收处置」执行**（A 类授权反转 2 条 / B 类 must-stay-green additive 守卫 (i)–(v) / C 类三条同型对撞的裁定 / D 类 F-06 成员换代），不得顺手扩大。
- **基线锚**（producer 五要素齐 = 计数 + 命令 + 日期 + 量测 HEAD SHA + 面域，落 `delivery/workstreams/261128-points-freeform-deduct/progress.md` 2026-12-01 段）：
  - **server 面**：`515 passed, 9 deselected, 1 warning, 43 subtests passed`（**0 failed**）。命令：`python -m pytest -q --import-mode=importlib -m "not live" "C:/AI/KidPal-pod-m2/server/acceptance"`；日期 2026-12-01；量测 HEAD `c4a21d50`。**零已知红。**
  - **host 面（firmware）**：本轮**未量测**——本包 changeManifest 全在 `server/**`，与 `firmware/**` 交集为 ∅；host 面基线留待 W2 点火时现测。
  - **consumer 差异判停**：点火先跑 `git diff --quiet c4a21d50 HEAD -- server`——零差异 → 引 progress.md 本行（不重跑）；有差异 → 重跑 server 面。
- **本包 base ref**：`c4a21d50`（= 点火时目标树 `git rev-parse HEAD`、包首提交父；常驻分支 `dev/pod-m2`，运行时 worktree `C:/AI/KidPal-pod-m2`；专用基准 ref `base/261128-points-freeform-deduct` 同指此提交）——包级 diff（终验 scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**。本卡自身的 commit 是该 ref 的直接子提交、属 launch 面制品（非实现面）：integrator 做 scope 圈定时按 `delivery/taskpackages/261128-pfd-cloud-deduct/**` 与 `delivery/workstreams/261128-points-freeform-deduct/progress.md` 归入包制品，不计入实现负向 scope 命中。同型先例 = `261124-preset-points-config/launch-card.md`。
- **上一包留根**：`delivery/taskpackages/261124-preset-points-config/pod-retro.md`（本树最近一个 dev Pod，同 workstream 前序包，同文件面 `points.py` + 四份 deploy 声明面）。intake 逐条评估，构成 blockingDecision → fail-closed 上报。**该 retro 的三条最直接可用**：①「实跑优先于推理」要进派单模板（下游实测抓上游推理的教训）；② `acceptance[]` id 与冻结件 coverage marker 无机械前置检查，落盘后立即自查；③ `mutation-check` 判据是「每个 functional acceptance id 各一条带敏感信号记录」，id 是整条 prose。
- **图索引**：复用树沿用既有项目 `C-AI-KidPal-pod-m2`（`index_status` = ready，22747 节点 / 68699 边，随树自动增量刷新；ARQ-260905 launch 面必办项已满足）。**注意 `server/deploy`、`docs/`、`delivery/` 在 `not_indexed` 内**（`.cbmignore` 设计排除）——本包 4 份声明面（`workspace-kidpal/AGENTS.md`、`kidpal-points-write/SKILL.md`、`kidpal-points-answer/SKILL.md`、`manifest.yaml`）与 redeem census 的全部活文档不在图内，查它们**降级 Grep**，不得凭图查询结果做「零残留」类负向断言。
- **固件严格模式默认开**：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开，260909 T3/T5 OQ1=(b)；本包 rigor=full，无 defer 短路）。**本包零固件改动**：changeManifest **20 项**全在 `server/**`（生产面 3 件 + deploy 声明面 5 件 + 测试面 11 件 + 新验收件 1 件；其中 `openclaw-skills/workspace-main/AGENTS.md` 为 1g 按逃生门第 6 条扩单），`firmware/**` 零路径。**注意**：`VERIFY_FW_BUILD_REQUIRED=1` 下 `firmware-build` 闸会真跑 `idf.py build`（工具链在本机可得），该闸验的是固件树整体仍可编译、不是本包改动的验证；本包不烧板。
- **验证形态申报**（机器消费行，闸按顶格前缀解析）：

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"本包 changeManifest 19 项全部落在 server/**（生产面 points.py / front/front_app.py / display_schema.py、deploy 声明面 4 件、server 测试面 12 件），与 firmware/** 交集为空，diff 零触已登记的 host 不可编路径；本包也不产出固件 binary，deviceOutcome 闸结构上不适用。申报 false 不减免真机义务归属：设备端确认覆盖层的渲染与三手势、上行回执链路归 W2（261128-pfd-device-confirm），其真机与 live 取证由 W2 收口轮承载——但本包的 PDC-E3 须以 W2 可消费的 wire 帧与 pending 超时记数为交付物，文件写入或 pytest 读回不得单独作为通过依据。同型先例 = 261104-k3-qq-points-channel（server 面单包，同申报 false）。"}}

- **W1 特有交付义务（plan.md 已写死，派单时逐条带上）**：
  1. **redeem census 三类处置**（plan.md「redeem census 三类处置义务」节）：A/B/C 三类逐行分类（两轴并集实跑 321 行 / 24 文件，排除假阳性轴「兑现」），是 W1 的 1g 交付物，**不得推给下游**。
  2. **F-07 两条残余形态与三条处置** = 本批最大实现陷阱（plan.md 同名节），须在 builder 派单里逐条点名。
  3. **prompt 四面语义换向是「语义换向」不是「token 清零」**（plan.md 「F-02 / F-03」节）：AGENTS.md 两类薄意图 + 判据边界 + 不预宣强化；write SKILL 加 deduct 子命令并反转「不提供惩罚性扣分入口」；answer SKILL 门禁复述换向并删「孩子按板子上的兑换键」存量错话；manifest.yaml 子命令注记。
  4. **结构性拒绝回执**（D-06/D-07）：reason code + 可播报数值，执行器单源产生，front 只装配话术；**不得返回裸异常字符串**（缺陷 1「拒绝静默」的收口判据）。
  5. **确认环云端半**（D-03/D-08）：front 建 pending → 下发 `points_confirm` → 消费上行 `kidpal_points_confirm` → 执行 → 推 `points_home` + 播报；`timeout_sec` 键入契约、缺省示意 10 秒；bootstrap 不恢复 pending。
  6. **新验收件** `server/acceptance/test_points_deduct_confirm.acceptance.py` 归 acceptance-author（本包唯一 Draft 态写点），builder 只读消费。
- **合并与发布边界**：riskTier=**high** → supervisor 合并门升级 human（预期停 status=`awaiting-human:merge-gate`，属单向守卫正常行为）。合并序 W1（79）→ W2（80）；远程发布仍主线程按 `release-pr.mjs --publish` 推 `release/*`、PR 合并归 human。**本包无 live 部署门**（server 侧行为验证的 live 取证随 W1 部署窗口，由主线程在 W2 收口前安排；本包 Pod 不得自行部署 ECS）。
- **会话标识**：VS Code 扩展内交互会话（planner 主线程，2026-12-01 点火，worktree `C:/AI/KidPal-pod-m2`，分支 `dev/pod-m2`；human 明确「就在这个 pod 做，别新建」）——叫停时核「进程确实已死」。

## 命令行

① 人在场交互式（CLI 形态）：

```
claude --settings .claude/dev-loop.settings.json --agent planner
```

② 无人值守 headless：

```
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner "/build-feature 261128-pfd-cloud-deduct —— 开场即读 delivery/taskpackages/261128-pfd-cloud-deduct/{taskpackage.json,plan.md,launch-card.md} + workstream PROPOSAL/review/decision-coverage + spine delivery/intake/261128-points-freeform-deduct.md；riskTier=high 合并门到 human 即停（status=awaiting-human:merge-gate），见本启动卡"
```

**非 CLI 形态（VS Code 扩展会话 / IDE 内会话）降级面**：本次实际形态即此。该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 `supervisor-gate-check` 门、PostToolUse 的 portfolio-sync 自动 reconcile、`permissions.ask` 的 git merge/rebase 三件**按缺席处理**，per-agent allow/deny 对主线程恒不生效（`enforce-scope.mjs:9`）。故本包须在 pod-events 记 `settings-presence`（`declaredForm=extension-session`），并在收尾相位**手工**跑 `supervisor-gate-check.mjs`、board **手跑** `portfolio-reconcile.mjs`。先例 = `261117-session-end-intent-longretry/launch-card.md` 与 `261124-preset-points-config/launch-card.md`（同形态、同处置）。