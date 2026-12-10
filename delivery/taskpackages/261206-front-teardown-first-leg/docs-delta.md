# docs-delta · 261206-front-teardown-first-leg

> 本文记录本包附带的 docs 变更与 docs-sync 结论。本包 `docsSyncRequired=true`、`docsOwner=integrator`、`docRefs=[docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md, delivery/taskpackages/261206-front-teardown-first-leg/plan.md]`。

## docs 变更

### 1. `docs/debt/tech/TECH-261011-front-half-open-proxy.md` — 结项（写者 = integrator）

- **frontmatter**：`status: deferred` → **`closed`**；`closed: ""` → **`"2026-12-08"`**；`closedBy: ""` → **`"261206-front-teardown-first-leg"`**。其余字段（severity/opened/trigger/paths/source）不动。
- **正文**：末尾 **append-only** 闭账注记（不覆盖既有行）：记「悬挂语义本体已由 261021 F1 修复（`asyncio.wait FIRST_COMPLETED` + 限时回收，RCL-A3 行为齿）；本包补齐 engine-leg-first 反向冻结齿 FTL-A1..A4 + 收尾归因日志 `ws_session_teardown first_leg=engine|device|both`（journal 零事件缺陷闭环）；human 2026-12-06 裁**范围 A**——显式 `websocket.close`/1011（**选项 B**）不做，正常路径设备腿关闭维持 handler 返回后 ASGI 隐式关闭，将来如需显式化另行 intake」。

### 2. `docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md` — 机械归位（debt-render 后果）

- `node .claude/scripts/debt-render.mjs` 按「位置 = 状态的纯函数」自动把已结条目从 `docs/debt/tech/` 顶层归位到 `docs/debt/tech/_archive/2026/`（**人不搬文件**）。顶层原件现为删除态，归档件为新增态。

### 3. `docs/debt/tech/INDEX.md` + `docs/debt/tech/_archive/2026/INDEX.md` — 渲染再生（不手改）

- 两处 INDEX 由 `debt-render.mjs` 再生：主 INDEX 的未结清单移除 TECH-261011（未结计数相应减一）、已结指针计数 +1；归档 INDEX 新增薄行「TECH-261011-front-half-open-proxy | … | 2026-12-08 | 261206-front-teardown-first-leg」。

### 4. `delivery/workstreams/tech-debt-reduction/task_plan.md` — W1 项 5 销账行

- 原「泵收场时主动收设备腿」行以 **~~删除线~~ + 销账单行** 形态改（对齐本文件既有 item 4 superseded 写法，保留原字面）：写清经 human 2026-12-06 范围 A 裁决读法**收窄** = 261021 F1 `asyncio.wait FIRST_COMPLETED` 收尾 + 正常路径设备腿 **ASGI 隐式关闭**；显式 `websocket.close`/1011 属**选项 B、已排除**，防后续 agent 按原字面认为显式 close 仍欠。consumed-by = `261206-front-teardown-first-leg`。

### 5. `delivery/workstreams/tech-debt-reduction/progress.md` + `delivery/workstreams/261115-session-channel-resident/progress.md` — 收口簿记（append-only）

- 两处 progress 末尾追加本包收口段（实现 / 验证 / 闭账 / 证据指针），不改既有行。

## docs-sync 结论

- **契约面**（`docs/contracts/**`）：**零触碰**。本包零 wire 帧新增/变更（日志是进程 journal 事件，非 wire 帧），契约 §四 listen/会话语义零偏移，`NO_CONTRACT_CHANGE`。
- **需求面**（`docs/requirements.md`）：**零改动**。S-F2.2 断连取消兜底语义（RCL-A3 / SCRF-B5 已冻）零偏移，本包属实现细化。
- **架构面**（`docs/architecture.md`）：**零改动**。无新子系统 / 新外部依赖 / 新数据迁移；既有 front 收尾链补齐。
- **spec 面漂移**：无（无需交 architect；本包对 `docs/requirements.md` / `docs/architecture.md` 零写权接触）。
- **docRefs 终态**：闭账跑 `debt-render.mjs` 生成归档件后，同批把 `docRefs` 回填为归档终态路径 `docs/debt/tech/_archive/2026/TECH-261011-front-half-open-proxy.md`（字节级刷新 `current/taskpackage.json` 投影），final 轮 docs-sync 闸对场上文件在场校验通过。
- `verdict.json` / `verification.json`：post-cutoff 包按机器产线状态为 **advisory（non-bearing）**；本轮 final 承重机器件 = `verifier-evidence/rounds/r3.json`（final round fact）。包目录未产 verdict/verification 投影（advisory 缺省，不阻塞 closeout）。