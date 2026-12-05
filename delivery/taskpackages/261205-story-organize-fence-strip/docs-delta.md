# docs-delta · 261205-story-organize-fence-strip

> 本文记录本包附带的 docs 变更与 docs-sync 结论。本包 `docsSyncRequired=true`，`docsOwner=integrator`，`docRefs=[delivery/taskpackages/261205-story-organize-fence-strip/plan.md]`（已提 SDF id 的 plan）。

## docs 变更

### 1. `docs/debt/tech/TECH-261205-story-body-display-fence.md` — append 闭账注记（写者 = integrator）

- **形态**：正文**仅 append**，不改既有行、不改 frontmatter 既有字段；`status` 保 `deferred`。
- **内容要点**：
  - 修复已落：写侧 strip（`front_app._organize_and_archive` 切分前对整条 reply 剥 fence + `empty_body` / `empty_reply` 语义区分）+ 读侧 sanitize（`read_story_file` 单源），双保险、零 wire / 零契约 diff。
  - **单源 = `server/gateway/story.py::strip_fenced_blocks`**（行首锚定、成对剥整块 / 无闭栏剥到结尾、无 fence 同对象返回保 CRLF）。
  - 验收承载 `SDF-A1..A7` 全绿，其中 **SDF-A5** 钉「读侧对 `2026-12-05-s82f52925` 逐字形状 sanitize 后正文逐字保留」。
  - **关键注记（防误重开）**：`2026-12-05-s82f52925.md` 文件本体仍含 fence，读侧恒 sanitize；ECS `grep` 仍命中 1 篇属预期留证，不当新缺陷重开。
  - **机械结项不在包内做**：`status` 翻转 + `debt-render.mjs` 重生成 `docs/debt/tech/INDEX.md` + `_archive/2026/` 归位，待 **SDF-X3 真机 live** 两项目击通过后单独闭环。

### 2. 机械结项（out-of-scope，显式延后）

- 本包**不**翻转 debt `status`、**不**重跑 `debt-render.mjs`、**不**把条目归位 `_archive/2026/`。
- 理由：SDF-X3 真机 live（新录一篇第 2 屏无 JSON；打开存量脏篇无 JSON）是退出标准，真机门前停等；机械结项待 live 通过后单独处理，避免包内扩 manifest 出界。

## docs-sync 结论

- **spec 面**（`docs/requirements.md` / `docs/architecture.md`）：零漂移、零触碰。本包零 wire / 零契约 diff（`NO_CONTRACT_CHANGE`），story_text 字段形状与 wire 逐字不变，仅 `text` 内容卫生，无需 spec/architecture 同步。
- **契约面**（`docs/contracts/**`）：零触碰。
- **docRefs 消费**：仅 `plan.md`；本包验收断言已在冻结验收件承载，plan 无需改动。