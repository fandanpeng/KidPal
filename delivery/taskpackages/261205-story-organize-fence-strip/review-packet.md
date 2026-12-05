# Review Packet · 261205-story-organize-fence-strip

> 包形：dev-loop / workstream `tech-debt-reduction`（W0 lane A）· sourceType=regression · rigor=lite · riskTier=medium（planner 声明；合并门以 `supervisor-verdict-gate.mjs` 从 `main...HEAD` 机械重派生为准）· gateProfile=[docs-sync, test-quality, evidence-integrity]
> 分支 `dev/pool-channel` · base ref = 本树 HEAD（6a2c73c7，火焰前）· 本包 diff 见本包 feature 提交（尚未 push）。
> 收口说明：review-packet / closeout / commit 由 planner 在 integrator 被中途停止后补完（integrator 已实跑 final r4 全绿并落 docs-delta/debt 注记）。

## 1. 变更清单（实现面）

| 文件 | 变更 |
|---|---|
| `server/gateway/story.py` | 新增单源纯函数 `strip_fenced_blocks(text)`（行首锚定、成对剥整块/无闭栏剥到结尾、无 fence 同对象返回保 CRLF）；`read_story_file()` 读侧调用 sanitize |
| `server/gateway/front/front_app.py` | `_organize_and_archive()` 在标题/正文切分前对整条 reply 剥 fence；剥空显式区分 `empty_body`（静默释放）vs `empty_reply`（空白 reply 既有语义） |
| `server/gateway/front/prompts/faithful-organize.v1.md` | 输出格式节补「不要输出 display 块或任何代码块，只输出标题行 + 正文」（软措施） |
| `server/tests/test_story_units.py` | 新增 `StripFencedBlocksUnits` 7 例（成对/无闭栏/json/裸 fence/同对象 CRLF/非 str/行内反引号不误剥） |
| `server/acceptance/test_story_organize_fence.acceptance.py`（新） | 冻结验收 SDF-A1..A7 |

零 `docs/contracts/**`、零固件、零 wire 形状变更（`story_text` 字段形状逐字不变，仅 `text` 内容卫生）。`firmware/sdkconfig` 在 final 编译时被 idf.py 再生出 5 行空节噪声，收口时已 revert（不纳入本包 diff）。

## 2. 验收与验证证据

- **scoped**：round 1 红（docs-sync：docRefs 含尚未提 SDF id 的上游 debt 条目）→ planner 修正为 docRefs 仅列 plan.md（debt 仍由 sourceRefs + changeManifest 承载、由 integrator 闭账）→ round 2 绿（fact `verifier-evidence/rounds/r2.json`，ok:true）。
- **final**：权威 fact = `verifier-evidence/rounds/r4.json`（round 4，invocationId `d6a09df0-83a4-45e8-9ea8-d09ec8bebc1e`，**十闸全绿**）。round 3 曾因 `firmware-build` 一次 transient ninja 失败（`Could NOT find Git` / `ninja failed exit 1`，非代码错误）判红，round 4 复跑转绿。
- **冻结验收**：`server/acceptance/test_story_organize_fence.acceptance.py` → **7 passed + 2 subtests**（A1..A7 全绿）。红基线（实现前）= 8 failed / 1 passed，七条均红于实现缺失的真实行为（见 taskpackage `redBaselineResult`）。
- **must-stay-green**：`test_record_front_polish` / `test_m4k1_story_cloud_link` / `test_story_fetch` / `test_story_units` / `test_archive_guard_units` + cancel-lifecycle / dialogue-guide / cover-nav / session-channel-resident / 261022_memory-isolation → 零新增红（与 server 基线 527 passed/0 red 对比）。
- **mutation 证据**（`taskpackage.mutationEvidence`，7 条）：M1 去写侧 strip → A1/A2/A3/A4 红；M2 去读侧 sanitize → A5 红；M3 纯函数无 fence 也重建 → A6 红（CRLF→LF / 同对象断言失败）；M4 删 prompt 句 → A7 红。变异后已全部恢复、复跑全绿。

## 3. docs-sync

- `docs/debt/tech/TECH-261205-story-body-display-fence.md`：正文 **append 闭账注记**，回引 SDF-A1..A7（含 SDF-A5），`status` 保 `deferred`；关键注记「`2026-12-05-s82f52925.md` 文件本体仍含 fence、读侧恒 sanitize，ECS grep 仍命中 1 篇属预期留证，勿当新缺陷重开」。
- 机械结项（status 翻转 + `debt-render.mjs` 重生成 `docs/debt/tech/INDEX.md` + `_archive/2026/` 归位）**不在包内做**，待 SDF-X3 真机 live 通过后单独闭环（见 docs-delta.md）。
- docRefs 仅含 plan.md（已提 SDF id）；spec / architecture / contracts 零触碰。

## 4. demo 对账（workstream 包必填）

- **本包效果段锚**：`delivery/workstreams/tech-debt-reduction/task_plan.md:36`——「整理回合尾随 ```display 块在归档前剥离 + 读侧 sanitize + 回归断言；存量脏篇不改线上文件」。
- **demo 证据形态**：离线 host runner 输出（pytest）——冻结验收 7 绿 + must-stay-green 零新红（见 §2）。
- **一致性结论**：写侧剥离（A1/A2/A4）、剥空静默释放（A3）、读侧 sanitize 且不改文件（A5）、无 fence 逐字节恒等（A6）、制品软措施（A7）逐条对上效果段；**设备侧效果（第 2 屏无 JSON）不在离线 demo 内承载，归 SDF-X3 真机 live（见 §5）**。

## 5. 未覆盖面申报（对照 acceptance[] + 契约条目 + 效果段）

| 未覆盖性质 | 现状 | 去向 |
|---|---|---|
| SDF-X3 真机 live 两项：新录一篇第 2 屏无 JSON；打开存量脏篇无 JSON | 离线无法承载，closeout 未执行 | 退出标准，**真机门前停等**；live 通过后才做 debt 机械结项 |
| ECS `grep -c '\`\`\`' /opt/kidpal/stories/*.md` 仍命中 1 篇 | 预期留证（存量脏篇文件本体不改，读侧恒 sanitize） | 写入证据防误判，不重开 |
| GAP-1：`strip_fenced_blocks`「行首锚定 vs 全文 substring」内部写法 | 验收不钉实现分支，由 A6 逐字节恒等反证 | 已在冻结件显式申报 |
| GAP-2：先成对块、后无闭栏块的混合序 | plan 未裁、验收不钉；现实现按序自洽 | 已在冻结件显式申报 |

其余设计面均有验收承载；**无其它未覆盖面**。

## 6. 回滚路径

- 全部改动在 `dev/pool-channel` 的单个本包提交内，未 push、未 merge main。
- 回滚 = 对本包 feature 提交执行 `git revert <sha>`（代码、验收、debt 注记、docs-delta 一并回退），或合并前直接丢弃该提交。
- 无不可逆副作用：线上 `stories/*.md` 未被改写；debt `status` 仍 `deferred`（未做机械结项）。

## 7. closeout

- 两个 blocking 制品：`docs-delta.md`、`review-packet.md`（本文件）在场。
- `closeout-check.mjs --update-index` 结果见提交前日志（须 exit 0）。