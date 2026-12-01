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

## 6. 收口第三项：设备端推送（机器侧已证，屏上待目击）

front 观察缝在 22:19:00 推出**恰一帧**：

```
points_observe pushed corr_id=13f1b21fbc394c7fb560704c1c1003c0 revision=54 entries=6 deleted=False
```

即 `_observe_points_revision` 检测到 revision 变化、经 `_push_display_payload` 推一帧 `points_home`（`data.restore=True` = **后台更新、不抢前台**，S-F6.4-AC5），`deleted=False`（entries 未减，故不另推 ledger）。PPC-B6 在 live 上成立。

`corr_id=13f1b21fbc394c7fb560704c1c1003c0` 是本帧的可追溯锚。

**仍未取得**：设备屏上「积分页进度线刻度显示到 100」的人工目击。arch §5.3.3 逐字「**三项齐备才算收口**，「已经改过文件」不是证据」——故本件到此为止只闭环前两项，第三项与 PPC-E7 待真机轮。

## 7. 未完成项（如实申报）

| 项 | 状态 | 归谁 |
|---|---|---|
| PPC-E6 收口第三项：设备端进度线刻度显示到 100（恢复推送、不抢前台） | 推送已发（`corr_id=13f1b21f…`），**屏上未目击** | human 持板 |
| PPC-E7 前两半：真机改**激活项**分值后刻度画到新值/场景标落新值位/不抢前台；改**非激活项**后画面不变只 revision 变 | **未做** | human 持板 |
| PPC-E7 后半：真实 QQ 四条（成功改值 / 歧义 / 越界 / 改回同值 no-op）回执与报错话术原文 | **未做** | human（真实家长通道） |

判据纪律照 PPC-E7 逐字：「**文件写入或 pytest 读回不得单独作为本条通过依据**」——上表三项均须真实目击/真实通道回执，本件已有的推送日志不足以替代。

## 8. 回滚路径

1. **账本配置**：`cp -p /opt/kidpal/points/state.json.bak-261124-20261201-221426 /opt/kidpal/points/state.json` → `systemctl restart kidpal-front.service`（恢复到部署前：active = 临时自定义项、预置游乐场 40）
2. **代码与声明面**：`/opt/kidpal/deploy-backups/20261201-221656/` 内有 deploy.sh 铺放前的旧文件快照；或把 deploy-clone 退回 `b65d76e7` 后重跑 `deploy.sh --ref b65d76e7 --first-run`
3. 回滚后须复跑 `verify-deploy.sh` 确认 `drift_count: 0`