# Review Packet — 261124-preset-points-config

> 产物方 = integrator（Step 11 收口 + Step 4 final 终审）。合并门 = Step 12 `supervisor-verdict-gate.mjs`（planner invoke），riskTier = **high**，预期 ESCALATE 到 human，属单向守卫正常行为。本包**未执行 merge、未 push**。
> 承重 human 判断 prose = 本文件；docs-sync 面结论见同目录 `docs-delta.md`。

## Change Size
- Files changed（实现面，`git diff --name-only bd6b6f54..HEAD -- firmware server`）= **17 件**，与正式 `changeManifest`（17 件，Step 1g 定稿零增删）**逐件完全相等**：3 件 firmware host 验收 `.c` + 5 件 server 冻结验收 `.py` + 4 件 server units `.py` + `server/gateway/points.py` + 4 件 deploy 声明面。
- Net diff（实现面）：**+964 / −167**（17 files）。其中 `points.py` +191/−，冻结验收换代主要落在 ledger_core（+367/−）与 reward_goal_config.acceptance.py（+308/−），units 四件改动小（spike +8/−6、ledger +6/−6、cli +14/−10、goal +2/−2）。
- Scope：纯云端包（server/gateway + server/deploy + server 冻结验收/units + firmware/main/test 的 3 件 host 验收夹具）。固件生产面（`firmware/main/display/**`、`mcp_server.cc`、`protocols/**`）零改动、不进设备镜像、不需烧板（notes 第 8 条）。
- Split recommendation：**不拆**。单切片（积分目标配置面）；`points.py` 状态模型与 40→100 换代须同批相等（ADR-001 渲染面==声明面==被测面），拆开制造漂移窗口（plan §1）。

**test-scope 圈定清单落盘路径**（final 相位范围锚）：`delivery/taskpackages/261124-preset-points-config/test-scope-final.txt`（47 条：44 件 server 测试 + 3 件 firmware acceptance + 1 件 CMakeLists host 构建守卫；合成源 = `detect_changes` project `C-AI-KidPal-pod-m2` since `bd6b6f54` inbound depth 2 = 30 changed_files / 174 seed / impacted_total 194，impacted_modules server/tests 89 / server/acceptance 70 / server/gateway 32 / firmware/main 3）。

## Verification Evidence
- **Structural gates**（final round r3，`observedGateExit=0`）：taskpackage-required / change-manifest / firmware-build（真编译 build-pass）/ contract-lint / acceptance-coverage / mutation-check / docs-sync / security —— **8 闸全 PASS**。承重机器件 = `verifier-evidence/rounds/r3.json`（`ok:true`，`verifier-evidence-check` 复核 `factOk:true`）。
- **Acceptance/unit（final 相位，scope 圈定）**：unit 闸 44 文件 **721 passed / 9 deselected / 132 subtests**（0 failed）；acceptance 闸 31 server 验收件 **417 passed / 9 deselected / 38 subtests**（0 failed）。scope = 47 条清单（blast radius 覆盖 server 44/50 件，排除 6 件无关子系统）。
- **全量 server 面（reference，非 final 闸）**：`python -m pytest -q --import-mode=importlib -m "not live" server/acceptance server/tests` = **819 passed / 0 failed / 9 deselected / 137 subtests**（红基线曾是 26 failed / 793 passed，全绿、零新增红）。
- **firmware host 面（known-red floor，非 verify 闸，planner/verifier 实跑）**：`espidf_wsl.sh build` + `host_infra_test.elf` = **327 Tests / 3 Failures / 0 Ignored，exit 3**。3 红**全为上游先存红**（`firmware/main/test/p1_auxbar_style.acceptance.c` 的 AB-A1 `ic_batt_15` / AB-A2 `ic_thermo_12` / AB-A4 `ic_wifi_14`），与本包起包前基线逐字相同（该文件不在 changeManifest 内、不得去修）。**零新增红**——即本包对 host 面套件数字的贡献 = 0（见下方「C 类换代性质」：这不是「已被测试证明」，是换代件自洽恒绿）。
- **Security gate**：`securityReviewRequired=false`，gate ok。
- **Mutation check**：14 条 perAcceptance 全覆盖（`ok:true` / functional 14 / **structural=[] / suiteGates=[]（未动用任何豁免通道）** / warnings=[]）。见下方「变异证据总账」。
- **Docs sync**：`docsSyncRequired=false`（docs/** 零 diff，PPC-E3 是实现面引据订正非 spec 改动）。详见 `docs-delta.md`。

## Simplification Debt
| File:Line | Simplified | Ceiling | Upgrade trigger |
|---|---|---|---|
| —— | （无 `minimal:` 简化标记） | —— | no-trigger |

> 本包无 `minimal:` 标记。`points.py` 的派生收口（`DEFAULT_TARGET = dict(next(...))`）是消除双字面缺陷类本体，不是简化债务；新增 `_load_preset_points` / `set_preset_target_points` / `_cmd_target_set_points` 是需求要求的一等功能，无投机抽象（五轴第 5 轴见下，无 yagni/delete 命中）。

## Findings
| Severity | Kind | Area | Finding | Basis | Required action |
|---|---|---|---|---|---|
| NIT | judgement-call | maintainability | `_resolve_active` 的 `return dict(DEFAULT_TARGET)  # pragma: no cover` 回退返回的是**种子**而非合并值；其不可达性完全依赖 `_load_full` 对未知 `active_target` 的拒绝。本包落地后仍保留它（未走真实路径），是可复用的警告位。 | 本包合并/回退相关 hunk（`_all_targets` 唯一合并位） + reachability/deletion-test 透镜：删掉该回退不会泄漏复杂度到调用方，但会去掉一条「校验被弱化时静默报旧值」的显式兜底，故保留并注记。 | 无（document-only）。日后任何弱化 `_load_full` 未知 id 校验的变更，须同步复核此回退——否则它立刻变成静默报旧值的路径。 |

> **无 BLOCKING / 无 SHOULD finding**。无 hard-violation finding（无契约/spec 漂移、无负向 scope 越界、无越界实现 261128 W1 工作）。结构闸 PASS/FAIL 不复述为 finding（归 verifier evidence）。

## Five-Axis Review
1. **Correctness**：满足 S-F6.5 AC1/AC3/AC4/AC5 与 S-F6.4 AC4/AC5/AC6、S-F6.1 AC2。14 个 PPC acceptance id（A1–A5 / B1–B6 / C3 / C4 / C5）逐条有可转红变异证据；边界 5–200、非预置 id 拒、零分录只 bump revision、同 `command_id` 重放不二次 bump、同值 no-op 逐条有断言。合并点唯一（`_all_targets`）使 list_targets/get_active_target/build_points_home 三处同值（PPC-A2）。
2. **Test quality**：断言验真实行为（state 字节不变、revision 增量、回执键集/形状、front 观察缝推帧），非「没报错就算过」。三条假绿陷阱（cli_units:326 / qq:518 / ledger_core:826）以「删 points.py:638 余额门 → 三条齐转红」复证判别力（MUT1），不以「用例绿了」为凭。发现并闭合了一处落在冻结验收自身的 vacuous 断言（PPC-B4，见下）。
3. **Contract/boundary safety**：零 `docs/contracts/**` diff、零 spec diff（docs/** 空）。`redeem_points` 与 `_cmd_redeem` **函数体逐字节零改动**（AST 比对证，见下）；`front_app.py` / `display_schema.py` / `firmware/main/display/**` / `mcp_server.cc` / `protocols/**` 零 diff；`len(set(views))==9`（现 :815）与 `len(ds.VALID_VIEWS)==9`（现 :528）两处基数断言未动（9→10 归 261128 W1 的 D-14）。wire 形状零改动。
4. **Operability/security**：覆盖键损坏 **fail-loud 拒绝加载**（不静默退回种子、不静默删键——静默退回会把家长配的值与本应联动的进度线刻度一起悄悄改掉）；改值走单一 writer（`points.py`），回执单行 key=value 禁带 `delta=`/`entry_id=`；`securityReviewRequired=false`（无新增外部输入面/secret）。live 部署与真机/真实 QQ 取证不在本 Pod（PPC-E6/E7 到门即停）。
5. **Maintainability/simplicity**：改动局部（`points.py` 单文件 + 声明面 + 验收换代）；合并单源（`_all_targets`）消除「双字面必然漂移」缺陷类本体；新增符号 `_load_preset_points` / `set_preset_target_points` / `_cmd_target_set_points` 为 additive、未重命名既有符号（Step 1g 裁定：保 W1 的符号锚稳定）；区间常量直接引用现有 `CUSTOM_TARGET_MIN/MAX_POINTS`（不复制第二份 5/200 字面）。无 yagni/delete/native/shrink 命中。

## Residual Risk
- **Known limitation**：C 类 20 行换代是契约 §1.3⑦⑧ 示例的**自包含 C 字符串镜像**，帧字面与配对断言同源自洽，**产不出任何红**（host 面 327/3 与基线逐字相同即为此故）。故 C 类的正确性判据 = 对已 landed 契约母版的**内容比对**（100 / −100 / `balance_before` 123 / `balance_after` 23，与契约 `:184`/`:211` 精确对应），**不是测试转红**——把「host 零新增红」读成「C 类被测试证明」是误读。
- **Known limitation**：`_resolve_active` 的 `# pragma: no cover` 回退返回种子而非合并值（见 NIT finding）；不可达性依赖 `_load_full` 校验。
- **Known limitation / 出 Pod 待办**：live 部署、线上收口三步、真机刻度、真实 QQ 改值取证全部未做（PPC-D1–D5 / PPC-E6/E7 到门即停，需 human 持板与线上写动作）。
- **Follow-up recommended**：① 261128 W1 须处理三条 `docs-delta.md` 手递（`_cli_usage` 两行 redeem usage、answer SKILL `:3` frontmatter、points.py 行锚对合并后重锚）；② `points.py` K3 段头「六子命令」存量漂移随下一触碰批勘误；③ 治理债 `docs/debt/gov/ARQ-261129-frozen-expectations-outside-acceptance-glob.md`（units 文件冻结期望在 glob 代理外）。
- **Human decision needed**：合并门（riskTier=high → 预期 ESCALATE）；live 部署窗口与真机轮时序（本包独立部署，只重启 `kidpal-front.service`，不与 261128 共享窗口）。
- **decisionCoverage `landsIn: dropped` 且 `reason` 以 `risk-accepted` 开头的条目**（Residual Risk 节）：
  - D1: 本包不结项任何既有 ARQ / TECH / CDQ 条目，也不登记新 debt 条目 — `landsIn: dropped` — reason: `risk-accepted`（沿 261125 PROPOSAL 承接口径：账本条目登记归主线程、不归 dev-loop 包；本包对两条 261126 debt〔REQ-261126-custom-target-points-edit / TECH-261126-preset-override-seed-equal-semantics〕只引用不写不结项）— human accepted 2026-11-28（触点① 授权沿该承接口径）。

---

## 本包特有条目（申报义务逐条）

### 1. 负向 scope 零命中核（PPC-E8）

- `git diff --name-only bd6b6f54..HEAD` 过滤负向面 = **零命中**：`front_app.py` / `display_schema.py` / `firmware/main/display/**` / `firmware/main/mcp_server.cc` / `firmware/main/protocols/**` / `docs/**` / `.claude/**` / `firmware/main/test/host_app/main/CMakeLists.txt` 全部零 diff（`grep -E` 实跑返回「none — clean」）。
- **`redeem_points` 与 `_cmd_redeem` 两个函数体内无任何 diff hunk 的改动行**——**按函数体归属判，不按行号判**：AST 抽取两版本函数体，逐字节比对 `identical: True`。行号已漂移（`redeem_points` base `:600-661` → HEAD `:656-717`；`_cmd_redeem` base `:1276-1290` → HEAD `:1408-1422`，本包在其上方插入新函数导致），**按旧行号判会产假红**。故判据取函数体归属。
- `len(set(views)) == 9`（e2e_spike 现 `:815`，原 `:798`，因上方插行漂移）与 `len(ds.VALID_VIEWS) == 9`（spike_units 现 `:528`）两处基数断言未动；其 9→10 反转归 261128 W1 的 D-14 授权。

### 2. 实际 diff ⊆ 正式 changeManifest（17 件，Step 1g 定稿零增删）

`git diff --name-only bd6b6f54..HEAD -- firmware server` = 下列 17 件，与 `taskpackage.json.changeManifest`（17 件）**逐件完全相等、零新增零删除**：

| # | 文件 | 类 | 改动提交 |
|---|---|---|---|
| 1 | `server/gateway/points.py` | E 代码本体 | builder `014dec9b` |
| 2 | `server/acceptance/test_points_e2e_spike.acceptance.py` | A+B | acceptance-author `0430c4ba` |
| 3 | `server/acceptance/test_points_ledger_core.acceptance.py` | A+B | `0430c4ba`（+ `2c334691` marker / `478b04e3` B4 补强） |
| 4 | `server/acceptance/test_points_device_ui.acceptance.py` | B | `0430c4ba` |
| 5 | `server/acceptance/test_qq_points_channel.acceptance.py` | B | `0430c4ba` |
| 6 | `server/acceptance/test_reward_goal_config.acceptance.py` | A+B | `0430c4ba` |
| 7 | `server/tests/test_points_spike_units.py` | A+B | builder `014dec9b` |
| 8 | `server/tests/test_points_ledger_units.py` | B | `014dec9b` |
| 9 | `server/tests/test_points_cli_units.py` | B | `014dec9b` |
| 10 | `server/tests/test_points_goal_units.py` | B | `014dec9b` |
| 11 | `firmware/main/test/points_spike.acceptance.c` | C | `0430c4ba` |
| 12 | `firmware/main/test/points_device_ui.acceptance.c` | C | `0430c4ba` |
| 13 | `firmware/main/test/reward_goal_config.acceptance.c` | C | `0430c4ba` |
| 14 | `server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md` | D | `014dec9b` |
| 15 | `server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md` | D | `014dec9b` |
| 16 | `server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md` | D | `014dec9b` |
| 17 | `server/deploy/manifest.yaml` | D′ | `014dec9b` |

**「未动的 8 件 = 8 件冻结验收（由 acceptance-author 在更早的 commit 里改，属授权面内）」**：builder 实现提交 `014dec9b` 只改 9 件实现文件（points.py + 4 units + 4 deploy，`git diff --name-only 014dec9b^ 014dec9b` 实跑证实）；8 件冻结验收（5 `.py` + 3 `.c`）由 acceptance-author 在更早的 `0430c4ba` 改（`git diff --name-only 0430c4ba^ 0430c4ba` 实跑证实），属 plan §4 授权面内。故在 builder 相位看，「未动的 8 件」= 已由更早授权提交改定的 8 件冻结验收，非越界或遗漏。

### 3. 🔴 C 类换代的覆盖性质（如实写，防误读）

- C 类实际改动 **20 行**：`points_spike.acceptance.c` **12** 行（607/608/612/613/616/623/633/636/776/782/787/857，含 Step 1g 补漏计的 :616/:636/:787 `balance_before` 63→123）/ `points_device_ui.acceptance.c` **仅 1** 行（`:1316`→现 `:1321`）/ `reward_goal_config.acceptance.c` **7** 行（32/77/446/450/459/460/469，含 C17 的 :460 断言消息）。
- **这 20 行换代产不出任何红**：它是契约 §1.3⑦⑧ 示例的**自包含 C 字符串镜像**，帧字面与配对断言**同源自洽**——无论 `points.py` 种子为何值都恒绿（host 面 327/3 与基线逐字相同即为此故）。plan §4.1 定性为「种子换代后**不红但语义陈旧**」，Step 1g §12.4 指出其价值是**声明面同步（documentation-grade anchor）而非跨面一致性检查**。
- 故 **C 类的正确性判据 = 对已 landed 契约母版的内容比对**（已核：`100` / `−100` / `balance_before` 123 / `balance_after` 23，与契约 `:184`/`:211` 精确对应；`reward_goal_config.acceptance.c:460` 断言消息「须 40」→「须 100」已同改），**不是测试转红**。**把「host 面零新增红」读成「C 类已被测试证明」是误读。**

### 4. `points_device_ui.acceptance.c` 的「刻意不动」登记面 15 行

- 行集（原行号）= `{414, 903, 910, 916, 919, 925, 932, 936, 946, 959, 973, 986, 991, 1153, 1154}`（因 `:814` 上方新增 7 行 in-file 注释，现各 +7）。其中 `k2p_make_home` 的十处调用 = `{903,910,916,919,925,932,936,959,973,991}`（现 `{910,917,923,926,932,939,943,966,980,998}`，实读确认**全部仍传 target=40**）；`:946` 是配对断言 `TEST_ASSERT_EQUAL_INT_MESSAGE(40, pg.target_points, …)`，同样不动；`:414` 是 `K2P_ENTRY_AT_CAP` 分录条数上限、与分值无关。
- 三条依据：① `kidpal_points_scale_x` 只按 `target_points` 比例换算，40 与 100 同样合法；② `:919`/`:959` 是 `k2p_make_home(55,40,1)` 的 overshoot 用例（`:963` 断 `pg.pos==55`、`:966` 断 `pg.solid_len==55`、`:968` 断 `pg.overshoot==1`），target 改 100 后 55<100 → overshoot 必为 0 → **断言翻红，等于本包自己改掉 S-F6.1 AC2「超目标只是线上位置关系、页面结构不变」的判据**；③ 出厂默认漂移由 `reward_goal_config.acceptance.c` 的 K4G-H4（`:455-462`，同时断 parse/target_name/target_points/target_asset）专职承载，是固件 host 面唯一出厂默认镜像，覆盖无缺口。
- 收缩依据 = 261125 FROZEN PROPOSAL §3.2 C 类处置栏原文已点名 `:925/:973/:986`「可不动但须核注记」；in-file 注释已在 `k2p_make_home` 定义处（`:814` 上方 7 行）就地登记理由。

### 5. 授权行数双向变动的申报口径（防被读成「超出 human 授权」）

- human 触点① evidence 逐字引了「C 类 21 行」，实际 = **21 → 20**，逐文件双向变动：`points_spike` 9→**12**（补 plan 漏计的 `:616`/`:636`/`:787`，均 `balance_before` 63→123）；`points_device_ui` 6→**1**（仅 `:1316`）；`reward_goal_config` 6→**7**（补 C17 已点出的 `:460` 断言消息）。
- 两处校正各自上游依据：**收缩依据** = PROPOSAL §3.2 C 类 carve-out 原文（点名 `:925/:973/:986` 可不动）；**扩张依据** = C14 簇自陈处置「123→23」+ 契约 §1.3⑦⑧ 现文实测（balance_before 123 在 `:184`/`:211`；`:616`/`:787` 是帧与断言配对行必须同改，只改一边 = 帧说 123 断言断 63 → 真红）。
- **授权是上界不是下界**；且 PPC-E4 判据是「三类逐行有**处置**」，而「刻意不动 + 显式记录」是 C16 自己确立的合法处置形态。净行数下降、文件集不变、契约不触、验收语义方向不改。

### 6. 89 个授权行 + 15 行刻意不动的逐行处置表（汇编自 plan §4.1/§4.2 + acceptance-author 回执）

> 授权口径 = A 类 18 行 / B 类 50 行 / C 类 21 行 = 89 行。实现落地：A/B 类逐行有处置；C 类实际改 20 行（见上「C 类性质」与「授权行数变动」），`points_device_ui` 15 行刻意不动（见上「刻意不动」）。

| 文件 | A 类（18，刷 100 / 改算 / 符号派生） | B 类（50，行为耦合字面，按簇改算） | C 类（授权 21 → 实际 20） |
|---|---|---|---|
| `test_points_e2e_spike.acceptance.py` | 37/38/276/699/715/722/1255（+ `:36` Step 1g 补「值冻结」措辞） | C1 簇 :696/:705(充值 50→≥80)/:709/:723(充值 50→150)/:724/:730/:731；C2 簇 :1255/:1256(50→≥100)/:1258/:1263(余 13 改算) | — |
| `test_points_ledger_core.acceptance.py` | 32/57/148/264/272/1196/1214/1223/1227（`:53`/`:1316` 陈旧引据改指 §5.4+ADR-020；`:59` 值冻结措辞；`:92` docstring 镜像） | C3 簇 :683/:724/:736/:740/:741/:752/:782/:791/:800/:826/:829/:831/:832/:837/:855/:858/:860/:941/:942/:1043/:1044/:1056/:1274/:1306/:1307（C4 簇 123/100/23） | — |
| `test_reward_goal_config.acceptance.py` | 70（coverage 行刷 100） | 474/477/506（+ :489/:505 区） | — |
| `test_points_device_ui.acceptance.py` | — | 424/427/430/556/584/585（C6 整簇 150/100/55 + 后续 −95 改算；C7 摘要 100） | — |
| `test_qq_points_channel.acceptance.py` | — | 468/501/505/508/518（C8；`:504` 注释同改；`:498` redeem 20 刻意不改） | — |
| `test_points_spike_units.py` | **288**（DEFAULT_TARGET 40→100，本包红基线最直接单点红） | C12 簇 :213(错额集改符号派生 target±1)/:426(add 50→≥100)/:428/:442 | — |
| `test_points_ledger_units.py` | — | B 类 C3 片段 :262/:265/:271/:325（redeem 40→100 + 前置充值改算） | — |
| `test_points_cli_units.py` | — | C9 :138/:144 / C10 :326（假绿 redeem 40→100）/:183/:194 / C11 :475/:479 | — |
| `test_points_goal_units.py` | — | C13 :271（redeem 40→100） | — |
| `firmware/main/test/points_spike.acceptance.c` | — | — | C14：12 行（含 :616/:636/:787） |
| `firmware/main/test/points_device_ui.acceptance.c` | — | — | C15：仅 :1316→:1321；C16 十处 + 15 行刻意不动 |
| `firmware/main/test/reward_goal_config.acceptance.c` | — | — | C17：7 行（含 :460 断言消息） |

- 三条假绿陷阱（cli_units:326 / qq:518 / ledger_core:826）改后**仍测余额门而非目标门**（判别力复证见 §9）。
- 6 件带 REVISION LOG 的冻结件各 append（`grep 2026-11-29` 实证：e2e_spike 1 / ledger_core 1 / device_ui.py 1 / qq 1 / reward_goal_config.py ≥1 / points_spike.c 1），既有条目零改写；2 件无 REVISION LOG 节的 `.c`（points_device_ui / reward_goal_config）**未新造该节**，依据在本文件记。

### 7. `server/tests/*_units.py` 四件的授权行集对账表 + 「无断言被删除或放宽」声明

> 承重事实（planner 实证、integrator 复核）：这 4 件承载冻结期望值但 **builder/fixer 机械可写**（scope-map 的 deny 只覆盖 `**/acceptance/**` 与 `**/*.acceptance.c`），「冻结验收 builder 改不动」这条不变量在它们身上**没有机器牙**。本包用四条零新门处置：授权行集对账 + 禁删禁松断言规则 + `dispatch-progress-builder.md` 留痕 + 本节对账表。

| units 文件 | 改动行数（numstat） | 映射授权行号（plan §4.1 B / §4.2 C） | 无断言删除或放宽 | 假绿行 mutation 指针 |
|---|---|---|---|---|
| `test_points_spike_units.py` | +8 / −6 | A 类 :288（→100）；C12 簇 :213（错额集→符号派生 target±1）/:426/:428/:442（add 50→≥100、余额改算） | **是**（assert 调用 112=112 Δ=0；assertRaises 16=16；循环成员数守恒） | 非假绿站点；由全量绿 + PPC-A1 等整体承载 |
| `test_points_ledger_units.py` | +6 / −6 | B 类 :262/:265/:271/:325（redeem 40→100 + 前置充值改算） | **是**（assert 调用 103=103 Δ=0；assertRaises 15=15） | 非假绿站点 |
| `test_points_cli_units.py` | +14 / −10 | B 类 :138/:144/:183/:194/:326/:475/:479；C9/C10/C11 簇 | **是**（assert 调用 120=120 Δ=0；回执键集断言原样保留） | :326 是假绿陷阱第 1 条 → **MUT1**（删 points.py:638 余额门 → 转红） |
| `test_points_goal_units.py` | +2 / −2 | B 类 :271（C13 redeem 40→100） | **是**（assert 调用 66=66 Δ=0） | 非假绿站点 |

- **显式声明：四件的断言均无删除或放宽**——逐文件断言调用计数全 Δ=0、`assertRaises` 合计 **31→31 零减少**、11 处删除行全部有配对替换、循环成员数守恒（planner 实测 + integrator 复核一致）。授权操作只有两种 = 改期望值、把字面换成符号派生。

### 8. PPC-B4 判别力缺口的发现与闭合（notes 17 全文要点）

- builder 实测：**单删回执的 `"target": dict(updated)` 一行，B4 仍 1 passed**——重执行被「合并值 no-op」吸收（120 == 当前生效值，`:1121`）→ 不 bump revision → 原 B4 三条断言（revision 不再 +1 / 零分录 / balance 不变）照过。即原 B4 对 Step 1g 点名的「本包最容易静默出货缺陷」（receipts 缺 target 键 → `_replay_target_receipt` 恒返 None → 同 command_id 重试再执行再 bump）是 **vacuous** 的。
- 已由 acceptance-author 做 **tighten-only 补强**（提交 `478b04e3`，+32/−0、`git diff -U0` 删除行数 0、落 DEV-GOVERNANCE §6 收紧窗口、**无需新授权**）；判别面改为**返回值形状**：正常重放走 `return dict(replayed["target"])`（4 键不含 unchanged）；缺 target 键则重执行命中同值 no-op、执行器返回带 `unchanged: True`（5 键）。新增三条断言：首次回执不含 unchanged（前置）/ 重放回执不含 unchanged（核心 `:937`）/ 首次与重放逐键相等。
- 补强后 builder 复测：**单点变异 → 1 failed**（命中 `:937` 的 `assertNotIn("unchanged", r2, …)`）；还原自证四条全过（git status 仅余既有 pod-events、`git diff --stat 478b04e3 -- server/gateway/points.py` 空、`grep -c '"target": dict(updated)'` = 1、B4 复跑 1 passed）。**缺口闭合有实跑证据。**

### 9. 三条假绿陷阱的判别力复证（PPC-C3）

- **MUT1** = 删 `points.py:638` 余额门（保留 `:625` 目标门）→ `cli_units:326` / `qq_points_channel:518` / `ledger_core:826` 三条假绿陷阱用例**齐转红**（变异后 3 failed → 复原后 3 passed）。**判据是「复证判别力」，不是「用例绿了」**。
- 第三站点 `cli_units:326` 在 `server/tests/`、不在 `acceptanceTestsFile[]`，故 `acceptance-coverage` 闸不扫它，它靠**变异证据**（MUT1）而非 coverage marker 承载——**不是漏，是设计如此**（notes 15(4)）。

### 10. 变异证据总账

- **14 条 = `acceptance[]` 全部在册 id 各一条**（PPC-A1..A5 / B1..B6 / C3 / C4 / C5；PPC-D 按 261104-k4 先例移出 acceptance[]，见 notes 16，不需变异记录）。
- **12 次变异打点**（MUT1–MUT7 + MUT9–MUT13，MUT8 未用）：MUT1 = C3 三假绿（删余额门）；MUT2 = A2/A5（`_all_targets` 不合并）；MUT3 = A4（非预置 id 不 fail-loud）；MUT4 = A1/A3（稀疏谓词恒写）；MUT5 = B3（改值顺手加分录）；MUT6 = B6（不 bump revision）；MUT7 = B5（同值 write-through）；MUT9 = B1（下界放宽）；MUT10 = B2（不校验预置 id）；MUT11 = B4（两阶段，见 §8）；MUT12 = C4（answer skill 键名改坏）；MUT13 = C5（write skill 动词改坏）。
- `mutation-check`：`ok:true` / functional 14 / **structural=[] / suiteGates=[]（未动用任何豁免通道）** / warnings=[]。
- **还原彻底性**（planner 独立核验）：9 件实现面对 `014dec9b` 零 diff、8 件冻结验收自 `2c334691` 零改动、`points.py` 四处关键结构（回执 target 键 `:1138` / no-op 守卫 `:1121` / 稀疏谓词 `:503` / 预置 id 校验 `:1115` 区）俱在、两份 SKILL 的变异名 `preset_override_mut`/`target-edit-mut` 残留 0、还原后全量 819 passed。

### 11. 未覆盖面申报（对照 acceptance[] 14 条 + contractRefs + plan §8 的 PPC-D 组，逐条列「本次无验收断言 / 未跑的设计性质 + 现状 + 去向」）

| 未覆盖项 | 现状 | 去向 |
|---|---|---|
| PPC-D1 收口三步三项齐备（live 只读列举 100 在场 + show active=preset-playground + 设备端刻度到 100） | **未做**（需 live 部署 + 真机） | 归 live 部署轮（PPC-E6），到门即停 |
| PPC-D2 部署前 live state 备份 + md5；四面仓内 vs live md5 | **未做**（部署面） | 归 live 部署轮（PPC-E6）；`verify-deploy.sh` 只证部署保真不证语义 |
| PPC-D3 真机改值后刻度画到新分值/场景标落位/非激活项不变/不抢前台 | **未做**（需真机） | 归真机轮（PPC-E7） |
| PPC-D4 真实 QQ 改值取证（成功/歧义/越界/同值 no-op） | **未做**（需线上 QQ） | 归真机轮（PPC-E7） |
| PPC-D5 全程 balance/entries 守恒 | **未做**（与 D1/D4 同轮） | 归 live 轮 |
| `kidpal-points-answer/SKILL.md` 的模型**实际读源行为**（模型真去读 state.json 并按「种子+覆盖」解释） | 只有**静态文本守卫**（PPC-C4 断言 skill 文本含 preset_points、无「缺键 = 游乐场 40」），**无模型行为断言** | 出 Pod 观察项（静态面已钉，运行时模型行为留 live 观察） |
| 四份声明面的 live md5 核验（仓内 vs ECS） | **未做**（部署面） | 归 live 部署轮（`verify-deploy.sh` norm_md5，只证保真） |

- 无其他设计面缺口（`none` beyond the above）。

### 12. 里程碑完工度判定

- `deliveryImpact = milestone-affecting`，但 `delivery/milestones/milestones.jsonl` **无本包专属条目**；积分族现有 `M7-star-points-cover`（state `in_delivery`）与 `M9-points-freeform-deduct`（state `planning`，= 261128 批）。
- **判定（integrator 独立复核，采纳 planner 结论）**：本包既非 M7 首刀、也非任何里程碑收尾，属**中段 change → 不动 state、`STATUS.md` 不手改**（`STATUS.md` 是派生件，绝不手改；改 state 才跑 `delivery-status.mjs`）。本包不触发任何里程碑阶段跳变。**结论 = 不改 `milestones.jsonl`、不跑 `delivery-status.mjs`。**

### UI design-review 证据

`none`——`uiuxRequired=false` / `uiuxLevel=0` / `designRefs=[]` / `sharedUiRefs=[]`（进度线刻度 40→100 是数据驱动、无新设计语义、无新页/态/覆盖层，L0）。本包不产出 viewport/a11y/design-drift 证据（无 UI 面）。

### 集成执行回报（merge-chain）

`none`——本 Pod 未触发 merge-driver 冲突消解（Merge-Chain Execution 条件未命中）；integrator 未 rebase/merge、未 push、未合并主干。