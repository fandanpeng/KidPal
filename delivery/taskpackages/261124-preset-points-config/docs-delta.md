# docs-delta.md — 261124-preset-points-config

> 收口结论：**`docsSyncRequired = false` 成立，零 spec 语义漂移**。本包 `docs/**` 零 diff（机械核见下）。本文件记录 docs-sync 面核实、下游手递 seams、存量漂移与出 Pod 待办。承重人类判断 prose 见同目录 `review-packet.md`；本文件只在 docs-sync 面给结论与指针。

## 1. `docsSyncRequired = false` 核实结论

- **机械核**：`git diff --name-only bd6b6f54..HEAD -- docs/` = 空（本包 base ref = `bd6b6f54`，非 main——main 落后本树多个未合并批次）。本包从不写 `docs/requirements.md` / `docs/architecture.md` / `docs/contracts/**` / `docs/decisions/ADR.md` / `docs/glossary.md` / `docs/ui/**`。
- **三面 canonical 均已冻结 landed、本包只兑现实现与 prompt 承载**：requirements 现文 v1.73 frozen（`780f8973`；本包功能范围 = v1.72 立的 S-F6.5 AC5 与 S-F6.4 AC6，v1.73 只删「与兑换门槛」联动半句、S-F6.5 整条不退役）；architecture + ADR-020 + 契约随 261125 批 landed（`ec195ec5` / tree `31845120`，landing-verdict PASS）。
- **PPC-E3 改的是代码与测试注释里的陈旧架构引据，不是改 spec**：`server/gateway/points.py:70`（现文 `:71` 起）与 `server/acceptance/test_points_ledger_core.acceptance.py:53`（现文 `:52-53`）/`:1316`（相应位置）三处原引已撤除的 arch §5.3.2「预置四场景为实现内不可删常量」，本包改指 arch §5.4 数据行（`:294`）+ 尾段（`:309`）+ ADR-020。这是实现面引据的订正，spec 母版一字未动。
- **全仓「不可删常量」残留核**：`grep -rn "不可删常量" server/ docs/` 命中 = 仅 1 处文本 + 1 个 `.pyc` 二进制——命中的文本是 `server/acceptance/test_points_ledger_core.acceptance.py:249` 的 **REVISION LOG 说明行**（它引用该短语以描述「已把它改指 §5.4 + ADR-020、全仓该句已 0 命中」这件事本身），以及 `__pycache__/*.pyc`（gitignored 再生面）。**现役代码引据 0 处**。其余仍引 §5.3.2 的位置（`points.py:242` 区间、`ledger_core:6/:111/:139/:569`、`test_261022_honcho_memory` 的 `:31/:307/:480`）指的是「积分状态位置 / 进程间锁与原子写 / 五容器落位」，现行 §5.3.2 云端拓扑表确载，**仍有效、本包刻意不动**（plan §3.5）。

## 2. 下游手递三件（Step 1g 查出 plan §5.1 未列、但两批都会碰的面；均为 261128 W1 侧缺口，不是本包问题）

> 三条都是「本包与 W1 同文件内的行级交错」的边角，§5.1 表未逐行点到。本包只**显式手递、不改动**；W1 落地时须一并处理。

1. **`server/gateway/points.py` 的 `_cli_usage`** —— W1 必须删掉其中两行 `redeem` usage（现文 `:1191-1192` 区，本包插入后行号已漂）并加 `deduct` 行。§5.1 的 W1 列点了 `_CLI_COMMANDS` 的 `redeem` 条目摘除**但没点 `_cli_usage`**；而 `_cli_usage` 在本包列里（本包已加 `target-set-points` 一行，`@@ -1200,0 +1332 @@ def _cli_usage`）——单侧遗漏。W1 换向时两处须同批。
2. **`server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md:3`（frontmatter description）** —— 现文含「够不够兑换 XX」，与 `:32` 是同一门禁式口径；§5.1 的 W1 行只列了 `:32/:43/:49`。W1 换向时需同批改 `:3`。**本包未动 `:3`**（本包只动 `:22/:26/:30`——已实读 diff 确认 answer SKILL 的 `:3` 不在本包改动内；改 `:3` 的是 write SKILL 的 frontmatter，那是另一份文件）。
3. **W1 的全部 `points.py` 行锚都会漂移** —— W1 的 `plan.md` 与 `decisionCoverage` **D-16** / `PDC-A3`（载体 = W1 `plan.md:189`）钉了约 30 处 `points.py` 精确行号 + 13 个具名符号。本包落地后（新增 `_load_preset_points`、`_empty_full`/`_load_full` 各加一键、`_write_state` 加一分支、新增 `set_preset_target_points` 与 `_cmd_target_set_points`、`_CLI_COMMANDS` 加一条、`_cli_usage` 加一行、`:1385-1388` 注释块加一行、模块头 `:22-28` 加第四族键）**所有行号锚失效、所有符号名锚仍有效**（因为 Step 1g 裁定一律不重命名——这正是那条裁定的第二个理由）。**W1 的 planner Step 1f「拆包快照保鲜核验」必须对合并后的 `points.py` 重锚**（按符号名而非行号重定位）。

## 3. spec 超前于 code 的漂移窗口（如实申报，非本包造成、非本包能修）

261128 架构批 `7e27fc63` 已把 `redeem_points` 退役写成规范（契约 §1.4 删 `redeem_points` 行、增 `deduct_points`；§1.5.3 白名单 9→10；§1.6 prompt 换向；ADR-021/ADR-022 已立）而代码未改。本包在途期间存在这段 **spec 超前于 code** 的漂移窗口，且它是 261128 的架构批先落地造成的。**本包范围内 `redeem` 动作名与 §5.1 表右列的 W1 独占行零改动**（PPC-E5 判据）——本包只刷分值字面，不拆目标门、不建 `deduct_points`、不动 `front_app.py`/`display_schema.py`。`points.py:625` 的「金额必须等于当前激活目标分值」目标门在本包落地后仍为真，且门禁值随覆盖自动跟随（`:623` `_resolve_active(full)` 取合并结果）。

## 4. 一条存量漂移（builder 申报，未在本包范围内动）

- `server/gateway/points.py` 的 K3 段头注释仍写「六子命令」，是**先于本批存在**的漂移（K4 加三个 target 动词时就已未更新），本包 plan 未列该行，**本包未改**。
- 本包只订正了 **`server/deploy/manifest.yaml:240`** 的同类漂移（`六子命令`→`十子命令`，且把 `target-add/switch/delete/set-points` 列全、`redeem` 原样保留）——因为它在本包授权行集内（`@@ -237,7 +237,7 @@`，属声明面 D′ 类）。
- **记为待后续批订正项**：`points.py` K3 段头「六子命令」应在下一次触碰该段头的批次（多半是 261128 W1 换向 `redeem`→`deduct` 时）随批勘误，不在本包顺手改（不在授权行集内，越界即可能撞 W1 独占行）。

## 5. 治理债登记（本包已落，非出 Pod 待办）

- 已按 `docs/debt/gov/` 既有条目格式登记一条（`repo-structure.md`：`docs/debt/` 的 integrator 有 scope-map 已授写槽；DEV-GOVERNANCE §6 包内收口可落 = integrator）：
  - 条目 = **`docs/debt/gov/GOV-261129-frozen-expectations-outside-acceptance-glob.md`**（`severity: SHOULD` / `status: deferred` / `owner: /gov-change loop`）。主题 = 承载冻结期望值的 `server/tests/*_units.py` 落在 scope-map `**/acceptance/**` glob 代理之外，「builder 改不动冻结验收」在其上无机械牙。正文含问题陈述、证据（本包四件实测对账）、三条候选修法与 Step 1g 倾向。
  - 已跑 `node .claude/scripts/debt-render.mjs` 重生成该域 `docs/debt/gov/INDEX.md`（生成件，未手改；新条目已渲染进 deferred 段，`deferred`/`SHOULD` 就位）。本次渲染仅 gov/INDEX.md 变更（+1 条目），其余域 INDEX 未变。
  - 口径说明：taskpackage notes 13(15)/(21) 原写「登记动作归主线程」，但 integrator 派单明确授权本 Pod 内登记（integrator 的 `docs/debt/**` 写槽 + DEV-GOVERNANCE §6「包内收口可落」）；本 Pod 按派单落，草稿要点与倾向全量取自 notes 13(15)，未新增未改判。

## 6. spine 与 INDEX 归属划分（别越权）

- **spine `delivery/intake/261124-preset-points-config.md`**：`anchors.req/arch/contract/imp` 三+一副已回填（imp 于 `a1856940` 回填）。其 `status` 由 `in-flight` 推 `closed` **归 merged + live 收口三项齐备之后的主线程**——无任何 agent 的 scope-map allow 覆盖 `delivery/intake/**`（integrator 也无）。**记为 Pod 外待办**，本 Pod 不动。
- **INDEX 投影**：dev 段本包行在 triage 期 `a1856940` 已由裸全量重建 `node .claude/scripts/changes-index.mjs` 落位（status `open`）。收口期按派单用**裸全量重建**（`node .claude/scripts/changes-index.mjs`，不带 `--upsert`——`--upsert` 走 review-lane 且对本包 id 实跑报 `ok:false`「缺写槽 token」）；另跑 `closeout-check.mjs --update-index`（integrator 授权的 closeout index projection 写路径）。两个写路径本次均幂等，未手改 `delivery/taskpackages/INDEX.md`。

## 7. 结论

`docsSyncRequired=false` 成立：零 spec 文件 diff、三面 canonical 已冻结 landed、PPC-E3 是实现面引据订正而非 spec 改动。pod 内 docs-sync 义务 = 本文件 + docs-debt 登记；其余（spine status、经验记录 docs/notes）出 Pod 后由主线程直落。