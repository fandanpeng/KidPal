# 启动卡 · 261128-pfd-device-confirm

跑 `261128-pfd-device-confirm`（workstream `261128-points-freeform-deduct` 的 **W2**，mergeOrder **80**；rigor=full，riskTier=**high**，sourceType=proposal，gateProfile=`contract-drift / state-machine / security / ai-cost-audit / test-quality / evidence-integrity / docs-sync`）。**兼本 workstream 收口轮 owner**（PDD-E7，结构性归属）。

- **reviewed plan**：`delivery/taskpackages/261128-pfd-device-confirm/plan.md`（+ `taskpackage.json`，均已在 base ref 内）。设计权威 = `delivery/workstreams/261128-points-freeform-deduct/PROPOSAL.md`（**FROZEN v1.2**，pin `sha1:a23a86dd97897ce2`）与同目录 `review.md`（分流 review F-01–F-12 + 门 1 M1-01–M1-04，pin `sha1:e9328e09ae54465e`）；决策覆盖 = `decision-coverage.json`。
- **上游三面 anchors（全部已 landing，不等任何上游面）**：req = `docs/requirements.md` v1.73 frozen（`780f8973`）；arch = `docs/architecture.md` §12 changeId 行 `261128-arch-review-points-freeform-deduct`（landed `7e27fc63` / tree `982ee968`，landing-verifier PASS）；contract = `ACCOMPANIES_SPEC_CHANGE`，同批原子落 `7e27fc63`（§1.3⑨ `points_confirm`、§四 `kidpal_points_confirm`、§1.5.3 白名单 9→10）。spine = `delivery/intake/261128-points-freeform-deduct.md`，anchors **4/4**。
- **本包叠在 W1 之上开发（human 2026-12-02 指示「就在当前pod」并确认叠加）**：W1 = `261128-pfd-cloud-deduct`（mergeOrder 79，riskTier high，**尚停 status=`awaiting-human:merge-gate` / supervisor ESCALATE 待 human 裁**）。两包文件面 `server/**` 与 `firmware/**` **交集 = ∅**，`change-manifest` 对账面互不覆盖。**W1 的真机 live 只 gate 本包收口相位（PDD-E7），不 gate 开发相位**：host 注入帧可独立验证全部渲染、三手势与上行语义。**W1 合并门闭合前本包不得合并**（mergeOrder 结构性序）。
- **基线锚**（producer 五要素齐 = 计数 + 命令 + 日期 + 量测 HEAD SHA + 面域，落 `delivery/workstreams/261128-points-freeform-deduct/progress.md` 2026-12-02 段）：
  - **host 面（firmware）**：**324 passed, 3 failed**（failed = `AB-A1` / `AB-A2` / `AB-A4`，均在 `p1_auxbar_style.acceptance.c`，是既有存量红 RED / RED(infra) 库存美术锚，非本包责任；本包新增红才是本包责任）。命令：`wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build && cd firmware/main/test/host_app && wsl -d Ubuntu-24.04 -- ./build/host_infra_test.elf`（仓根起）；日期 2026-12-02；量测 HEAD `b4112a68`；面域 = host（firmware）。
  - **server 面**：本包 `changeManifest` 全在 `firmware/**`，`server/**` 交集 = ∅；server 面基线以 W1 的 `515 passed` 锚为参考，但 W1 的实现已把 `server` 面推进到 HEAD `b4112a68`，故本包不引用 server 面基线作本包判据（本包不写 server、不跑 server 验收）。
  - **consumer 差异判停**：点火先跑 `git diff --quiet <host-anchor-sha> HEAD -- firmware`——零差异 → 引 progress.md 本行（不重跑）；有差异 → 重跑 host 面。
- **本包 base ref**：`b4112a68`（= 点火时目标树 `git rev-parse HEAD`、包首提交父；常驻分支 `dev/pod-m2`，运行时 worktree `C:/AI/KidPal-pod-m2`；专用基准 ref `base/261128-pfd-device-confirm` 同指此提交）——包级 diff（终验 scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**。本卡自身的 commit 是该 ref 的直接子提交、属 launch 面制品（非实现面）：integrator scope 圈定时按 `delivery/taskpackages/261128-pfd-device-confirm/**` 与 `delivery/workstreams/261128-points-freeform-deduct/progress.md` 归入包制品，不计入实现负向 scope 命中。同型先例 = `261128-pfd-cloud-deduct/launch-card.md`。
- **上一包留根**：`delivery/taskpackages/261128-pfd-cloud-deduct/pod-retro.md`（同 workstream W1，同树最近一个 dev Pod）。intake 逐条评估，构成 blockingDecision → fail-closed 上报。**该 retro 的三条最直接可用**：①「实跑优先于推理」进派单模板（下游实测抓上游推理）；② `acceptance[]` id 与冻结件 coverage marker 无机械前置检查，落盘后立即自查；③ `mutation-check` 判据是「每个 functional acceptance id 各一条带敏感信号记录」。
- **图索引**：复用树沿用既有项目 `C-AI-KidPal-pod-m2`（`ready`，随树自动增量刷新；ARQ-260905 launch 面必办项已满足）。本包改动面 `firmware/main/**` 在图内；`docs/`、`delivery/`、`server/deploy` 在 `not_indexed` 内——查它们**降级 Grep**，不得凭图查询做「零残留」类负向断言。
- **固件严格模式默认开**：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开，260909 T3/T5 OQ1=(b)）。本包 rigor=full、无 defer 短路：`firmware-build` 闸真跑 `idf.py build`（工具链本机可得），验固件树整体可编译。
- **验证形态申报**（机器消费行，闸按顶格前缀解析）：

验证形态申报（JSON）：{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":true,"acceptanceRefs":["S-F6.1-AC1","S-F6.1-AC2","S-F6.1-AC3","S-F6.1-AC5","S-F6.2-AC1","S-F6.2-AC3","S-F6.2-AC4","S-F6.3-AC1","S-F6.3-AC4","S-F6.3-AC6"],"hostUncompilablePaths":["firmware/main/application.cc","firmware/main/mcp_server.cc","firmware/main/display/kidpal_render_node.cc","firmware/main/display/lcd_display.cc"],"reason":"本包是设备可见行为（扣分确认覆盖层压在孩子当前页之上、三手势、静默取消、上行回执与积分页刷新新余额），userVisible=true。host 不可编路径四处 = 已登记表内且均在 changeManifest：application.cc（积分语境消费 kidpal_points_ui_substate）、mcp_server.cc（手势分派 :385）、kidpal_render_node.cc（覆盖层演出与 voice_end 回落）、lcd_display.cc（键帽三槽 LVGL 标签唯一写点 kidpal_keybar_sync_locked，扣分确认「确认/取消」只能真机目击）；protocols/protocol.cc 沿 K0 先例归 host 可编面（上行发送缝由 host 注入帧覆盖），display/*.c（.c 非 .cc）全 host 可编。真机 WS 往返时序 host 假设备夹具验不出，故 PDD-E7 真机轮为消费端可观测第一取证项，且结构上要求 W1 已 live。"}}

- **W2 特有交付义务（plan.md 已写死，派单逐条带上）**：
  1. **PDD-E1** 第 10 view `points_confirm` additive 分支（既有 9 view 数值码零偏移）+ shape 五键校验（command_id 字符串 / points 正整数 / reason 非空 / balance_after 整数且非负 / timeout_sec 正整数），缺键 / 类型错 / balance_after 为负 / 出现 restore 一律拒收不画不崩。
  2. **PDD-E2** `points-deduct-confirm` 覆盖层子态（复用 points-delete-confirm 同族布局与坐标、V9 不升版）：KEY 短按确认 / BOOT 任一取消回原页 / timeout_sec 秒静默取消回原页，其余手势不响应；覆盖层内页点消失、BOOT 不翻页；取消与超时都不落账、不跳页、给一句轻回应。
  3. **PDD-E3** 上行 `kidpal_points_confirm`：原样回传 front 的 command_id（不解析不改造），沿 `SendKidpalPointsDelete` 同族原语；确认后收 points_home 权威帧重画并跳积分本页，设备不本地算余额 / 不本地扣分 / 不乐观更新。
  4. **PDD-E4** R2 回归 canary（additive，落本包新验收件，不改 `record_session_repair.acceptance.c`）：语音轮结束回落原页而非首页，不得回退 `32534a67`；真机轮从 P2 发起扣分 → 取消 → 必须回 P2。
  5. **PDD-E5** 零回归守卫全绿（窄读收益）：`kidpal_points_home_parse` / `kidpal_points_home_state` / `kidpal_points_progress` / `kidpal_points_scale_x` / 场景美术映射 / 删除确认三手势与 10 秒静默 / keyset 分页与删除重算 / target 必带校验一律不动、四场景美术不动。
  6. **PDD-E6** 固件侧 redeem 的 C 类两处注释（`points_page.h:41` delta 注释、`view_router.c:97` 失效契约指针）+ F-06 平行负锚（`points_spike.acceptance.c:693-694` 保持绿并追加 `deduct_points == VRT_CTRL_UNKNOWN`），零行为改动、不扩 changeManifest。
  7. **PDD-E7** 收口轮 owner 八项（**相位前置 = W1 已 merged 且 live**）：①七条业务目的真机可观察 ②三句式模型判据边界取证 ③确认环真机往返消费端可观测 + 时延记数 ④部署序三件证据 ⑤退役面机械清零 ⑥R2 canary 实跑 ⑦零回归守卫 ⑧五条 additive 守卫全绿。
  8. **PDD-E8** 实际 diff ⊆ changeManifest；`HOST_ACCEPTANCE_SRCS`（`firmware/main/test/host_app/main/CMakeLists.txt:25`）既有登记只追加不摘除、新登记行置于 host smoke acceptance 之前；host runner build 与 device build 双绿；不写 `server/**` 任何文件（F-09）。
  - **六条跨文件承重事实（plan.md「跨包事实」）**：① 新子态须同时接进四处同源消费点（`points_page.h:232-234` 枚举 / **`points_page.c:1143` 硬编子态上界须同步放宽，否则静默归零不报红** / `keybar.c:292` 三槽 case / `kidpal_render_node.cc:1543-1545` 子态分派 + `:1643-1644` front_is_overlay 闭集；另 `application.cc:1571-1573` 积分语境须纳入）；② `kidpal_render_node_voice_end` 有字面结构锚（`chrome_ghost.acceptance.c:1069-1080` 逐字锚 `void kidpal_render_node_voice_end(void)` + 窗口内须有 `kidpal_keybar_scene_reset(`），签名与调用不得漂移；③ 上行帧丢失兜底须显式裁定（有界重发/对账 ∨ accepted residual），**不得设备侧「超时即确认」**。
- **合并与发布边界**：riskTier=**high** → supervisor 合并门升级 human（预期停 status=`awaiting-human:merge-gate`，属单向守卫正常行为）。合并序 W1（79）→ W2（80）；**W1 合并门未闭合前本包不得合并**。远程发布仍主线程按 `release-pr.mjs --publish` 推 `release/*`、PR 合并归 human。本包 Pod 不得自行部署 ECS。
- **会话标识**：VS Code 扩展内交互会话（planner 主线程，2026-12-02 点火，worktree `C:/AI/KidPal-pod-m2`，分支 `dev/pod-m2`；human 明确「启动W2开发，就在当前pod」+ AskUserQuestion 确认「当前 pod，叠 W1 之上」与「本会话直接驱动 dev loop」）——叫停时核「进程确实已死」。

## 命令行

① 人在场交互式（CLI 形态）：

```
claude --settings .claude/dev-loop.settings.json --agent planner
```

② 无人值守 headless：

```
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner "/build-feature 261128-pfd-device-confirm —— 开场即读 delivery/taskpackages/261128-pfd-device-confirm/{taskpackage.json,plan.md,launch-card.md} + workstream PROPOSAL/review/decision-coverage + spine delivery/intake/261128-points-freeform-deduct.md；本包叠 W1 之上、rigor=full，riskTier=high 合并门到 human 即停（status=awaiting-human:merge-gate），见本启动卡"
```

**非 CLI 形态（VS Code 扩展会话 / IDE 内会话）降级面**：本次实际形态即此。该形态不能传 `--settings` / `--agent` ⇒ 不加载 `dev-loop.settings.json`：Stop 的 `supervisor-gate-check` 门、PostToolUse 的 portfolio-sync 自动 reconcile、`permissions.ask` 的 git merge/rebase 三件**按缺席处理**，per-agent allow/deny 对主线程恒不生效（`enforce-scope.mjs:9`）。故本包须在 pod-events 记 `settings-presence`（`declaredForm=extension-session`），并在收尾相位**手工**跑 `supervisor-gate-check.mjs`、board **手跑** `portfolio-reconcile.mjs`。先例 = `261128-pfd-cloud-deduct/launch-card.md`。