# redeem census · 261128-pfd-cloud-deduct（W1 的 1g 权威产物）

> 生成 = W1 Pod Step 1g（planner 派 architect 前置技术预评实跑，2026-12-02，HEAD `3c03a651`；planner 落盘）。**门 1 M1-01 条件逐字满足句**：FROZEN PROPOSAL §3.5 的 319 行 / 22 文件是起草期估算，本 1g 实跑（330 行 / 24 文件；W1 面 312 行 / 18 文件）为准，据 PROPOSAL §6 留根第 6 条 supersede。
> 落点依据 = PROPOSAL §6 留根第 6 条（census 是 changeManifest 派生物，随包生命周期走，不落 workstream 目录）。

## 口径（两轴 + 一个补盲轴）

```
git grep -I -E -n 'redeem|兑换' -- server 'firmware/main' ':(exclude)**/archive/**'
```

- 轴 1 = 裸 token `redeem`（大小写敏感）；轴 2 = 中文 `兑换`。
- **显式排除假阳性轴 `兑现`**（本仓测试散文中 = 「已兑现 / 未兑现」通用动词，不承载兑换语义；误纳会虚高到 377 行 / 47 文件，多出 25 个纯噪声文件）。
- **补盲轴（本次 1g 新增）**：单字缩写 `兑`（`git grep -nP '兑(?!换|现)'`，再滤掉已含 `redeem|兑换` 的行）。两轴模式对该写法完全失明，盲区 = 24 行 / 8 文件（server 23 / 7，firmware 1 / 1）；其中 7 个文件已在 changeManifest 内（C 类补刷），**1 个文件原不在**——`server/deploy/openclaw-skills/workspace-main/AGENTS.md:250`「一切积分写动作（加/**兑**/查/删/目标配置）」，是 manifest `:210-213` 登记、`verify: md5`、部署到 `/root/.openclaw/workspace/AGENTS.md` 的 live prompt 面，正是 D-11 的 QQ 家长侧 actor。已按 1g 扩单通道（PROPOSAL §3.4 逃生门第 6 条）加入 changeManifest（19 → 20 项）；全域 grep 实读确认 `server/acceptance` + `server/tests` 无任何断言引用该文件，**零授权风险**。

## 三方对账

| 时点 | 行数 | 文件数 | 备注 |
|---|---|---|---|
| PROPOSAL §3.5（起草期） | 319 | 22 | 起草期估算；在 `44d3041f` 上加 `:(exclude)firmware/main/display/**` 可精确复现，故起草期**未扫 `firmware/main/display/**`** |
| 拆包期实跑 `44d3041f` | 321 | 24 | 多出的 2 行 / 2 文件恰为 F-05 派给 W2 的两处固件 C 类注释（`points_page.h:41`、`view_router.c:97`），一件不多一件不少 |
| **1g 实跑 `3c03a651`（本件，权威）** | **330** | **24** | 较拆包期 +9 行 / 0 文件，全部来自 261124 合入 |
| — W1 `server/**` | **312** | **18** | 拆包期记 303/18 → +9 行 / 0 文件 |
| — W2 `firmware/main/**` | **18** | **6** | 与拆包期完全一致，零漂移 |

**+9 行逐行归因（261124 合入）**：

| 文件 | 净增 | 新增行（当前行号） | 性质 |
|---|---|---|---|
| `test_points_e2e_spike.acceptance.py` | +2 | `:254`、`:259` | 261124 REVISION LOG 条目正文（append-only，**合法保留、不得改写**）；`:259-260` 显式把一处失效契约指针移交 W1 |
| `test_points_ledger_core.acceptance.py` | +2 | `:882`、`:1334` | 活注释，内容以「`points.py` 目标门存在」为变异判别力依据 → W1 删门后成为事实错误，**C 类必刷** |
| `test_qq_points_channel.acceptance.py` | +2 | `:168`（REVISION LOG，保留）、`:512`（活注释，C 类必刷） | 混合 |
| `test_reward_goal_config.acceptance.py` | +1 | `:128` | REVISION LOG（保留） |
| `test_points_cli_units.py` | +2 | `:327`、`:328` | 活注释，引用目标门为假绿修复依据 → C 类必刷 |

## W1 逐文件 A/B/C 分类表（`server/**`，18 文件 / 312 行；行号 = HEAD 实读）

类定义：**A** 真退役（断言 redeem 门本身）｜**B** 换造数手段、断言语义等价保留｜**C** 文字刷新（docstring / 注释 / coverage）｜**留** 合法保留项（历史夹具与 append-only 记录，v1.73 下合法，不得当 A 清掉）

| 文件路径 | 命中 | A 类行号 | B 类行号 | C 类行号 | 留 | 处置一句话 |
|---|---|---|---|---|---|---|
| `server/gateway/points.py` | 35 | 656,657,659,662,666,683,685,696,715（`redeem_points` 本体 :656-717）；1274,1322,1323（CLI 段头与 usage）；1408,1409,1411,1415,1416,1417,1420,1422（`_cmd_redeem` :1408-1422）；1620（`_CLI_COMMANDS` 表项） | — | 7,10,27,35,530,720,732,812,843,856,868,888,1636 | 983 | 新建 `deduct_points` + `_cmd_deduct`，删 `redeem_points`/`_cmd_redeem`/表项/usage；`:983` 历史 reason 快照不改写 |
| `server/gateway/front/front_app.py` | 7 | 91（`_POINTS_CONTROL_ACTIONS` 成员换代）；1068（redeem 调用 → PDC-B7 显式拒绝 + 语音） | — | 795,1031,1033,1034,1329 | — | 零漂移文件；2 处 A 类都是承重接线点 |
| `server/gateway/display_schema.py` | 6 | 57（`GATEWAY_DECISION_CONTROL_ACTIONS` 成员字面） | — | 17,53,62,148,169 | — | **census 扫不到的必改项**：`_points_floor:85-125` 须加 `points_confirm` 第三分支并收窄 `else` 兜底（见「技术方案」D-1） |
| `…/workspace-kidpal/AGENTS.md` | 3 | 15,66 | — | 68 | — | 语义换向（非 token 删除）；`:68` 禁令句扩「也不得代替设备宣布确认结果」+ 修通道口径错话 |
| `…/workspace-main/AGENTS.md`（**1g 扩单新增**） | 1（补盲轴） | 250（「加/兑/查/删」） | — | — | — | `兑` 单字改 `扣`；`grep -rn "redeem"` 对它结构性失明 |
| `…/kidpal-points-write/SKILL.md` | 13 | 36；106,107；135,139,141,142；156；175 | — | 3,9,59,87 | — | A 类 9 行语义密度最高；`:59`「事由由 CLI 取『兑换<激活目标名>』」必须删（F-07(b) 同源） |
| `…/kidpal-points-answer/SKILL.md` | 6 | 32,43 | — | 3,8,49,51 | — | `:32` 含「孩子按板子上的兑换键」存量事实错误（设备无此键），必须删 |
| `server/deploy/manifest.yaml` | 1（+补盲） | — | — | 240（note 子命令枚举）+ **234（补盲轴注释「加/兑/查/删」）** | — | 只动 note 与注释；`owner`/`verify`/`restart`/`dst` 四件零改动（K3Q-A7 看守） |
| `server/acceptance/test_points_e2e_spike.acceptance.py` | 41 | 172；701-746（K0PTS-A2 本体）；865（F-06）；920（C-1） | 1272,1275,1277,1280,1286,1288 | 3,16,54,55,82,99,123,124,125,145,146,147,152,208,326,861 | 254,259（261124 REVISION LOG） | 另有 census 扫不到的 D-14 义务：`:815`/`:816` 基数 9→10、守卫 (i) `:806-813`、守卫 (iv) `:779-780`、守卫 (v) `:856-860`、REVISION LOG append 点 `:227`（新条目 append 于 `:260` 之后） |
| `server/acceptance/test_points_ledger_core.acceptance.py` | 83 | 191；831-903（K1L-A4 本体）；914 | 702,703,747,750,769,771,772,773,775,776,807,815；966-977；1067-1090；1299-1340 | 4,22,28,34,64,81,108,109,121,137,149,169,218 | 706,770,1303,1304,1319,1329,1341,1342（历史名目快照） | B 类 39 行是主战场；`:882`/`:1334` 变异注释须重写（引用目标门将不存在） |
| `server/acceptance/test_reward_goal_config.acceptance.py` | 28 | 491-522（K4G-A5 门槛联动） | 539,540（K4G-A6 造数） | 5,9,10,28,29,30,64,77,78,98,116,527 | 128；535,551（历史快照） | 整文件不退役；`:702-758` K4G-A9 无 census token 但必须继续绿 |
| `server/acceptance/test_qq_points_channel.acceptance.py` | 28 | 504-540（K3Q-A1 本体）；800（C-2） | — | 4,15,20,56,64,65,78,104,105,106,117,149 | 168 | `:963-977` K3Q-A7 无 census token 但必须继续绿 |
| `server/tests/test_points_spike_units.py` | 26 | 202-262（RedeemPointsTests 五方法）；**532,534（C-5，D-14 v1.2 授权）** | 427,429,433,435,438,441；460,461,466 | 14,15,16 | — | 另有 D-14 义务：`:527` 方法名去 `_nine`、`:528` 基数 9→10、`:529` 守卫 (ii) |
| `server/tests/test_points_cli_units.py` | 15 | 324-337（`test_redeem_gate_rejects_zero_write`） | 136,138,143；281；477,479,484 | 235 | 147 | `:262-268` 缺 command_id 为 usage error 属 B 类同族 |
| `server/acceptance/test_points_device_ui.acceptance.py` | 9 | — | 436（造数） | 4,28,91,121,819,844 | 853,854（负锚保留 + 追加 deduct 平行负锚） | A 类 0；`:856-859` 正锚必须继续绿、`:860-865` 全模块 `add_points(` 计数 =1 必须继续绿 |
| `server/acceptance/test_session_end_intent.acceptance.py` | 4 | 90（C-4） | — | 12,336,368 | — | 消费循环 `:368-375`，须避免 vacuous 绿（建议同时判拒绝理由，见「技术方案」D-11） |
| `server/tests/test_points_ledger_units.py` | 3 | — | 262,325 | — | 185（夹具 reason="兑换"） | **PDC-A4 live-shape 读取冒烟建议落此文件**（与 `:432-437` ghost 负锚同文件） |
| `server/tests/test_points_goal_units.py` | 2 | — | 271 | — | 281 | 只在中文轴/裸 token 轴可见；整文件不退役 |
| `server/acceptance/test_record_dialogue_guide.acceptance.py` | 2 | — | — | 100,298 | — | 纯 C 类；已实读确认 RDG-A5 `:1259-1275` 不钉 redeem_points，无授权缺口 |
| `server/acceptance/test_points_deduct_confirm.acceptance.py` | 0 | — | — | — | — | 新建件（manifest 第 19 项），无 census 命中，归 acceptance-author |

**W1 合计 312 行 / 18 文件：A ≈ 124、B ≈ 67、C ≈ 102、留 ≈ 19。**

## W2 简表（`firmware/main/**` 6 文件 / 18 行，供 W2 消费，本包不得写入）

| 文件路径 | 命中 | 行号 | 性质 |
|---|---|---|---|
| `firmware/main/test/points_spike.acceptance.c` | 11 | 13,41,61,166,608,614,634,646,693,694,784 | `:693-694` 负锚归 W2；`:783` 单字「负=兑」属补盲轴 |
| `firmware/main/test/points_device_ui.acceptance.c` | 3 | 272,387,1323 | C 类为主 |
| `firmware/main/test/reward_goal_config.acceptance.c` | 1 | 9 | docstring |
| `firmware/main/test/host_app/main/CMakeLists.txt` | 1 | 381 | `HOST_ACCEPTANCE_SRCS` 既有登记，只追加不摘除 |
| `firmware/main/display/view_router.c` | 1 | 97 | C 类（F-05）；失效契约指针 |
| `firmware/main/display/points_page.h` | 1 | 41 | C 类（F-05）；`int delta; /* 正数 = 加分、负数 = 兑换 */` |

## 性质声明（PDC-C4 必载）

330 行 / 24 文件（W1 面 312 行 / 18 文件）是**引用面规模，不是退役规模，更不是改动规模**。B 类（67 行）换造数手段后断言语义等价保留；历史夹具 `兑换游乐场` / `兑换礼物` 与儿童口语名目「兑换铅笔」在 v1.73 下是**合法保留项**（契约 §1.4 `reason="兑换铅笔"` 就是新语义正例）；C 类（102 行）只是文字刷新；19 行属 append-only 或历史快照，**不得清掉**。真正的 A 类真退役集中在 `redeem_points` 函数本体、`_cmd_redeem`、K1L-A4、K0PTS-A2、K3Q-A1 五个连续区块（约 100 行），即「五处成块删除」，抽样估算 10–20 行量级指单点语义面。**riskTier 不因这个行数升级为 critical**——它是工作量而非不可逆性。

## 特别点名（防误读）

- `firmware/main/display/points_page.h` **只有中文轴**命中（`:41`，无任何英文 token）；`server/tests/test_points_goal_units.py` 在**裸 token** 英文轴下命中（`:271` 的 `["redeem",`，逗号不跟空格，故 PROPOSAL 用的窄模式漏计）。两句不要混用。
- `view_router.c:97` 含裸 `redeem_points`，**不是**中文轴独有。
- 机械面 `grep -rn "redeem" server/deploy/` → 0 **不能**替代补盲轴（它对该单字失明），两条并列核验。

## 与 PDC-C4 的对应

PDC-C4 要求逐行 A/B/C 分类表（一文件一行、行号区间与处置）、与上游 319/22 的差集解释、性质声明 —— 本件全部承载；另补了 1g 新发现的**补盲轴与 manifest 扩单**（已按逃生门第 6 条落 changeManifest）。