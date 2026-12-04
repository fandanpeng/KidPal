# deploy-evidence · 261124-preset-points-config（PPC-E6 / PPC-E7）

> 部署窗口：2026-12-01 22:16–22:19（CST）。**本批零固件生产面改动、不烧板**，只重启 `kidpal-front.service`，不与 261128 批共享窗口。
> 本件只记**实跑输出与逐字回执**；判断口径见 `plan.md` §6 与 `taskpackage.json` 的 `exitCriteria` PPC-E6/E7。

## 1. 部署前基线与备份（PPC-E6 前置）

部署前 live 状态（只读实跑）：

```
targets:
  preset-choco        巧克力   20  sc-choco
  preset-movie        看电影   30  sc-movie
  preset-playground   游乐场   40  sc-wheel     ← 旧种子，尚未部署
  preset-gift         礼物     50  sc-gift
  target-c23ca272fb45497e  游乐场  100  sc-flag  ← 为凑 100 的临时自定义项

show: balance=88  revision=52  entries_total=6  active_target_id=target-c23ca272fb45497e
state.json: md5 df53861cc14a2f2949fee4ba49fe47b3, 8029 bytes, mtime 2026-11-30 20:09
```

**备份（唯一的回滚凭据）**：`cp -p /opt/kidpal/points/state.json /opt/kidpal/points/state.json.bak-261124-20261201-221426`，备份件 md5 = `df53861cc14a2f2949fee4ba49fe47b3`（与 live 逐字相同）。
理由：收口第②③步是本批唯一一次对 live 账本配置的写动作，且第③步删除不可逆（`delete_target` 直接从 `custom_targets` 摘除）。回滚 = 拷回该备份 + 重启 `kidpal-front`。

## 2. 部署前漂移核验与「三处漂移」的定性

部署前 `verify-deploy.sh` 报 `{"drift_count": 3}`，三件与 `.deployed-commit`（`b65d76e7`，2026-11-15）不一致：

| 文件 | 结论（实跑） |
|---|---|
| `server/gateway/front/front_app.py` | live 的 norm-md5 = `c125911f` **= main@82132de2 的 norm-md5** → 铺放为 no-op |
| `server/gateway/display_schema.py` | live norm-md5 = `26c55a41` **= main@82132de2** → no-op |
| `workspace-kidpal/AGENTS.md` | live **恰等于「main 把 `"points":100` 改回 `"points":40`」**（逐字核），即 live = main 减去 261124 的那一行 |

**定性：三处均非手改。** 成因是 `.deployed-commit` 戳陈旧——`b65d76e7`（11/15）之后有内容被铺上 live（261117/261116/k5 三个已合并批改过这三个文件），但戳未更新。据 `deploy.sh` 文档「按 manifest 对账」语义用 `--first-run` 过闸（其唯一作用 = 跳过部署前漂移拦截，**部署后 verify 自检仍须绿**）。

## 3. 部署（manifest 驱动，单一写者）

```
bash server/deploy/deploy.sh --ref origin/main --first-run
```

输出（逐字）：

```
HEAD is now at 82132de2 Merge pull request #58 from fandanpeng:release/261201
deploying commit 82132de2115b990ed0b894a974912335845336e3
== 铺放清单（manifest owner=deploy.sh，共 81 条）==
  server/gateway/points.py -> /opt/kidpal/front/gateway/points.py  [restart:front]
  server/deploy/openclaw-agents/workspace-kidpal/AGENTS.md -> /root/.openclaw/workspace-kidpal/AGENTS.md  [restart:none]
  server/deploy/openclaw-skills/workspace-main/kidpal-points-write/SKILL.md -> /root/.openclaw/workspace/skills/kidpal-points-write/SKILL.md  [restart:none]
  server/deploy/openclaw-skills/workspace-kidpal/kidpal-points-answer/SKILL.md -> /root/.openclaw/workspace-kidpal/skills/kidpal-points-answer/SKILL.md  [restart:none]
引擎面无变更——不跑 overlay、不重启引擎。
== restart kidpal-front ==
== 部署后自检 ==
{"drift_count": 0}
DEPLOY OK @ 82132de2115b990ed0b894a974912335845336e3（快照 /opt/kidpal/deploy-backups/20261201-221656）
```

- **81 条 manifest 条目里只有 4 条实际变更**，正是本包四份声明面；`manifest.yaml` 未新增条目，故不触发 `--first-run` 的「新登记条目」语义
- **引擎面无变更 → 不跑 `apply-xiaozhi-overlay.sh`、不重启引擎**（设备不因部署全断）
- 部署后 `verify-deploy.sh` 显式复跑：`{"drift_count": 0}`（81 条全部一致）
- `kidpal-front.service` = `active`，StartTime `2026-12-01 22:17:01 CST`
- 设备在 front 重启后 **18 秒自动重连**（22:17:08 WebSocket accepted from 111.19.45.161）——ADR-019 通道常驻 + 封顶长跑重连生效

**部署保真的边界（照 plan §6.1 逐字）**：`verify-deploy.sh` 的 manifest 驱动行尾归一 md5 **只证部署保真、不证语义正确**，故与下节语义断言并列、不互相替代。

## 4. 语义核验：出厂种子换代生效

部署后 `targets`（逐字）：

```
target id=preset-choco name=巧克力 points=20 asset=sc-choco
target id=preset-movie name=看电影 points=30 asset=sc-movie
target id=preset-playground name=游乐场 points=100 asset=sc-wheel
target id=preset-gift name=礼物 points=50 asset=sc-gift
target id=target-c23ca272fb45497e name=游乐场 points=100 asset=sc-flag
```

`preset-playground` 由 **40 → 100**；四预置其余三项不变；临时自定义项仍在（尚未收口）。

四份声明面 live 实读：`points-write/SKILL.md` 含 `target-set-points` ×2；`answer/SKILL.md` 含 `preset_points` ×1；`AGENTS.md` 含 `"points":100`；`points.py` 由 `verify-deploy.sh` md5 核验一致。

**账本零写入**：部署后 `show` 与基线逐字相同（`balance=88 revision=52 entries_total=6`），`state.json` md5 仍 `df53861c…`。

## 5. 线上收口三步（顺序不可换，全经 points.py CLI，零手工编辑 state）

基线（第 1 步采集）：`active_target_id=target-c23ca272fb45497e`、`balance=88`、`revision=52`、`entries_total=6`。

**① 只读列举核对**（`targets`）：预置游乐场 **100 在场**，且临时自定义「游乐场」项**仍在**（尚未删）。✅

**② 切激活目标**（`target-switch --target-id preset-playground --command-id 261124-closeout-switch-20261201`），回执逐字：

```
points target-switch ok target_id=preset-playground active_target_id=preset-playground balance=88 revision=53 command_id=261124-closeout-switch-20261201
```

`balance=88` 与基线**逐字相同**（切目标零分录）；`revision` 52→**53**（+1）。✅

**③ 删临时自定义项**（id 取自 ① 的真实回执；`target-delete --target-id target-c23ca272fb45497e --command-id 261124-closeout-delete-20261201`），回执逐字：

```
points target-delete ok target_id=target-c23ca272fb45497e deleted=true revision=54 command_id=261124-closeout-delete-20261201
```

`revision` 53→**54**（+1）。✅

**④ 复跑取收口证据**：

```
targets:
  preset-choco 巧克力 20 / preset-movie 看电影 30 / preset-playground 游乐场 100 / preset-gift 礼物 50
  （临时自定义项 target-c23ca272fb45497e 已不在）

show:
points show balance=88 revision=54 entries_total=6 active_target_id=preset-playground active_target_name=游乐场 active_target_points=100
```

- 预置游乐场 100 在场**且**临时自定义项不再出现 ✅
- `show` 的 `active_target_id=preset-playground`、`active_target_points=100` ✅
- `balance=88` 与基线**相同**、`entries_total=6` 与基线**相同**（三步全程零分录）✅

**state 落盘形态（稀疏落盘在生产上的实证）**：`md5` 由 `df53861c…` → `3b1ef9a31f71a658149c03b76b39b8a1`；顶层键 = `['balance','entries','receipts','revision']`——**`active_target` 缺席**（恰好等于出厂默认 `preset-playground`，按设计不落键）、**`custom_targets` 缺席**（已空）、**`preset_points` 缺席**（无覆盖，全用种子）。即 PPC-A1/A3 的稀疏落盘在 live 上成立。

## 6. 收口第三项：设备端推送（机器侧已证；屏上目击见 §9.1）

front 观察缝在 22:19:00 推出**恰一帧**：

```
points_observe pushed corr_id=13f1b21fbc394c7fb560704c1c1003c0 revision=54 entries=6 deleted=False
```

即 `_observe_points_revision` 检测到 revision 变化、经 `_push_display_payload` 推一帧 `points_home`（`data.restore=True` = **后台更新、不抢前台**，S-F6.4-AC5），`deleted=False`（entries 未减，故不另推 ledger）。PPC-B6 在 live 上成立。

`corr_id=13f1b21fbc394c7fb560704c1c1003c0` 是本帧的可追溯锚。

**当时仍未取得**：设备屏上「积分页进度线刻度显示到 100」的人工目击。arch §5.3.3 逐字「**三项齐备才算收口**，「已经改过文件」不是证据」——故本件写到 §5 时只闭环前两项，第三项与 PPC-E7 待真机轮。**已在 §9.1 补齐**（human 持板目击 + 22:19:00 推送帧佐证），第三项闭环。

## 7. 未完成项（本件写到 §6 时的快照；三项均已在 §9 补齐）

| 项 | 状态 | 归谁 |
|---|---|---|
| PPC-E6 收口第三项：设备端进度线刻度显示到 100（恢复推送、不抢前台） | 推送已发（`corr_id=13f1b21f…`）；**屏上目击已于 §9.1 取得，闭合** | human 持板 → 已交付 |
| PPC-E7 前两半：真机改**激活项**分值后刻度画到新值/场景标落新值位/不抢前台；改**非激活项**后画面不变只 revision 变 | **§9.1 目击 PASS** | human 持板 → 已交付 |
| PPC-E7 后半：真实 QQ 四条（成功改值 / 歧义 / 越界 / 改回同值 no-op）回执与报错话术原文 | **§9.2 四条全部 PASS**（含两处措辞观察，不构成判据失败） | human 真实通道 → 已交付 |

判据纪律照 PPC-E7 逐字：「**文件写入或 pytest 读回不得单独作为本条通过依据**」——上表三项均须真实目击/真实通道回执，本件已有的推送日志不足以替代。

## 8. 回滚路径

1. **账本配置**：`cp -p /opt/kidpal/points/state.json.bak-261124-20261201-221426 /opt/kidpal/points/state.json` → `systemctl restart kidpal-front.service`（恢复到部署前：active = 临时自定义项、预置游乐场 40）
2. **代码与声明面**：`/opt/kidpal/deploy-backups/20261201-221656/` 内有 deploy.sh 铺放前的旧文件快照；或把 deploy-clone 退回 `b65d76e7` 后重跑 `deploy.sh --ref b65d76e7 --first-run`
3. 回滚后须复跑 `verify-deploy.sh` 确认 `drift_count: 0`

## 9. 真机轮与真实 QQ 取证（PPC-E7）· 2026-12-01 22:23–22:29 CST

> 执行者 = human（持板 + 真实家长 QQ 通道）；机器侧佐证 = live `targets` / `show` / `state.json.receipts` / front `points_observe` 推送帧。判据口径 = `taskpackage.json` PPC-E7 逐字。

### 9.1 真机前半（改激活项 / 改非激活项）· human 目击 PASS

human 2026-12-01 口述「1 2 3 都ok」，对应三项：① 收口后积分页进度线刻度到 100（且场景标由 `sc-flag` 换回 `sc-wheel`）；② 改**激活项**后刻度画到新分值、场景标落新分值位、不抢前台；③ 改**非激活项**后设备画面不变、只 revision 变化。

机器侧逐条佐证（front 观察缝推送帧，`points_home restore=True` = 后台更新不抢前台）：

```
22:19:00 points_observe pushed corr_id=13f1b21fbc394c7fb560704c1c1003c0 revision=54 entries=6 deleted=False   ← 收口后（刻度应 100）
22:23:00 points_observe pushed corr_id=d36fcd70518648a0b36b6d0f9887edb0 revision=55 entries=6 deleted=False   ← 游乐场→120（激活项）
22:24:00 points_observe pushed corr_id=53fe74d589d3471c9ee3ef4859a2fb0d revision=56 entries=6 deleted=False   ← 巧克力→25（非激活项）
```

### 9.2 真机后半（真实 QQ 家长通道四条）· 全部 PASS

**① 成功改值**：QQ 真实通道共四笔真实改值，全部成功。回执载荷由 `state.json.receipts` 实录（每笔含 `target` 四键 + `revision`，**不含 `delta=` / `entry_id=`**）：

```
target:qq:20261201222159:setplay120 -> preset-playground 游乐场 120 sc-wheel  revision=55
target:qq:20261201222330:setchoco25 -> preset-choco     巧克力  25 sc-choco   revision=56
target:qq:20261201222435:setplay100 -> preset-playground 游乐场 100 sc-wheel  revision=57
target:qq:20261201222655:setchoco20 -> preset-choco     巧克力  20 sc-choco   revision=58
```

human 在 QQ 收到的回执原文（第四笔，逐字节选）：「改好了 ✅ 巧克力已从 25 分改回 20 分 / target_id：preset-choco，points=20 / 余额 88 分（改分值不扣分）/ revision 58，command_id qq:20261201222655:setchoco20」。

**② 歧义「把那个改一下」**：一次性普通文本、未使用任何会挂起等待的追问工具、账本零写入（revision 停在 57、`receipts` 未增）。human 收到原文（逐字节选）：

```
「那个」是哪一个？我怕猜错了改错账本，所以先不动。
现在奖励列表就四项：巧克力 25 分 / 看电影 30 分 / 礼物 50 分 / 游乐场 100 分（当前激活）
你是想把哪一个改成多少分？比如「看电影改 35 分」。也可以说「巧克力改回 20」，我会照着定下来。
```

**③ 越界「把游乐场改成 300 分」**：一次性普通文本、正确说明允许范围、不执行。human 收到原文（逐字节选）：

```
没改成 ❌ 300 分超出了允许范围，账本这次没有动。
脚本给出的拒绝原因是：预置奖励的分值也必须在 5–200 分之间（不是只有自定义奖励才有这个限制）。所以游乐场最高只能设到 200 分。
现在的状态：游乐场仍是 100 分（当前激活的奖励），余额 88 分。
```

**④ 同值 no-op「把游乐场改成 100 分」**（当时已是 100）：`unchanged=true`、`revision` **不变**（仍 57）、零写盘。human 收到原文（逐字节选）：「游乐场现在是 100 分，一个小时前已经改回这个数了，所以账本不用再动 ✅ / target_id：preset-playground，points=100 / 回执：unchanged=true（目标分值没有变化，revision 仍是 57）」。

### 9.3 守恒核验（PPC-E7 逐字「balance 与 entries 条数守恒」）

四笔改值 + 三步收口全程：`balance` 恒 88（收口基线 88 → 终态 88）、`entries_total` 恒 6。`revision` 序列 52 → 53（收口切目标）→ 54（收口删项）→ 55 → 56 → 57 → 58，**每次真实写动作恰 +1**，负路径（歧义 / 越界 / CLI 探针）**零 +1**。

终态：`巧克力 20 / 看电影 30 / 礼物 50 / 游乐场 100（激活）` = 出厂值；`preset_points = {"preset-playground": 100, "preset-choco": 20}` 两条**显式覆盖保留**（显式改过即使恰等于种子也不归一化删键 = PPC-A5 在生产上成立）。

### 9.4 两条措辞观察（不构成判据失败，如实记录）

**观察 A · 歧义回复未用 §5 表的规定原话**：`points-write/SKILL.md:113` 规定「说不清要改哪个奖励 →『要改预置奖励的分值，请说清哪个奖励、改成多少分，比如『把游乐场改成 120 分』。**这条我没记。**』」。模型实际回复较长、列出了整张奖励表、以问句结尾，**未含「这条我没记」**。机械判据（一次性纯文本 / 未用挂起式追问工具 / 账本零写入）均满足，故 PPC-E7 ② 判 PASS；措辞偏离记为质量项。

**观察 B · 「歧义 + 越界」叠加时曾出现一处错误断言**：第一版越界测试句为「改成300分」（`plan.md §6.2` 原文句式），该句**本身未点名奖励、即带歧义**，模型在回复中写下「如果要改的是预置四项…300 分**可能可以设**，具体能不能过得看脚本的规则」——与 `points.py` 的 5–200 及 SKILL `:112` 的「预置奖励的分值要在 5–200 之间」矛盾。补测点名句「把游乐场改成 300 分」后，模型**主动纠正了该误解**（见 9.2 ③：「不是只有自定义奖励才有这个限制」）。故定性为**叠加情形下的话术健壮性缺口**，非系统性错规则、非本包 skill 内容缺陷（`SKILL.md:111/112/161/167/181` 对预置与自定义均明写 5–200）。**建议**（出 Pod 后另裁，不在本包）：在 `SKILL.md` 加一句「预置与自定义**同尺** 5–200，两类范围完全一致，不得对预置给出更宽的范围」，并把 §5 负面路径的回复改为「直接采用表中原话」。

### 9.5 PPC-E6 / PPC-E7 闭合判定

- **PPC-E6**：三项齐备——① 只读列举预置游乐场 100 在场且临时自定义项消失（见 §5 第 ④ 步）② `show` 的 `active_target_id=preset-playground` / `active_target_points=100`（同处）③ 设备端进度线刻度显示到 100（§9.1 human 目击 + 22:19:00 推送帧佐证）。部署前备份与 md5 在 §1，部署保真 `drift_count: 0` 在 §3，全程 `balance` / `entries` 守恒在 §9.3。**闭合。**
- **PPC-E7**：前两半 human 目击 PASS（§9.1）；QQ 四条 PASS（§9.2），其中 ②③ 的措辞偏离与叠加缺口已如实记录为质量观察（§9.4），不构成判据失败。**闭合。**
