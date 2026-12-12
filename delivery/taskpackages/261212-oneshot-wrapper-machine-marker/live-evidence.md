# live-evidence · 261212-oneshot-wrapper-machine-marker

> 执行者：主线程。human 2026-12-12「合并吧」批准合并 →「提pr」→「merged」→ 部署 →「完成后清理一下现有的脏记忆数据」→ AskUserQuestion 确认删除 29 条。ECS 实跑，时间 CST。

## 部署

- PR #78 合并（origin/main `9133b777`）后，本地 main 与 dev/pod-m2 均已追平到 `9133b777`。
- ECS `cd /opt/kidpal/deploy-clone && bash server/deploy/deploy.sh --dry-run`（11:4x）：变更集恰一条 `server/gateway/front/front_app.py -> /opt/kidpal/front/front/front_app.py [restart:front]`；引擎面无变更。
- **普通通道被部署前漂移拦截 REFUSE**：`front_app.py` 仓内 `e15f4012…` ≠ live `fc8b3c57…`。核对：live 的 md5 与上一已部署提交 `0a9a9e10` 中的该文件 md5 逐字相同——漂移就是本次待部署的改动本身，不是人工改动的线上文件。改用 `--first-run`（跳过部署前拦截，部署后自检照跑）。
- 结果（11:44）：铺放 `front_app.py` + `systemctl restart kidpal-front`；部署后自检 `{"drift_count": 0}` + engine-patch `OK`；`DEPLOY OK @ 9133b777…`（快照 `/opt/kidpal/deploy-backups/20261212-114429`）。
- 核验：live 与 deploy-clone 的 `front_app.py` md5 一致（`e15f4012…`）；live 文件内 `_ONESHOT_MACHINE_MARKER` 出现 4 次；`systemctl is-active kidpal-front` = active；journalctl 显示 11:44:35 `Application startup complete`，启动窗口无 traceback / error。
- 引擎未重启，设备会话不受影响。

## 部署前基线（记忆库，只读）

- 查询通道：ECS 上 `docker exec honcho-database-1 psql -U postgres -Atc "<sql>"`（表 `documents` / `messages`）。
- **owner 侧过程性结论 = 29 条**（`deleted_at is null`，内容为「owner 要求把内容忠实整理成文章」或「owner 要求在孩子停顿时给一句轻声引导」）：`observer=owner -> observed=owner` 19 条，`observer=agent-kidpal -> observed=owner` 10 条；时间跨 2026-10-24 至 2026-12-05（对应整理 / 引导回合发生日 10-20 至 12-05）。对照 debt 原登记的 10-26 实测 6 条——**一个月内增长到 29 条**，证实形成路径在持续产生新数据。
- **易混但不属于脏数据的 5 条**（10-24，内容为孩子故事情节里的「指示」句，如「owner instructed the agent to go out」）——逐条读过，不删。
- 另见 243 条 `peer_name=owner`、内容恰为一行 `[Chat messages since your last reply - for context]`（51 字符、无正文）的消息，集中在单个回灌会话（2026-09-24 至 10-23）：OpenClaw 在用户连发多条消息时插入的上下文分隔标记，无内容、不产生结论，**不属于脏数据，未处理**。
- 一次性回合包装消息存量 80 条（`孩子讲的内容：…` / `孩子到目前为止讲的内容：…`，最新 12-05）：承载孩子原话，是合法对话数据，**不得删除**。

## 清理（human 确认后执行，2026-12-12 11:51）

- 方式：经 Honcho 自身的删除接口 `DELETE /v3/workspaces/kidpal/conclusions/{conclusion_id}` 逐条删除（不直接改数据库；缓存与索引由服务处理）。删除前按 29 个 id 精确取行并导出备份。
- 备份：`/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-20261212-115128.json`（578,563 字节，sha256 前缀 `8fc48b678108d0e9`，权限 `600`）；内容 = 29 行完整记录（含向量文本）。
- 结果：29 条删除接口全部成功；数据库内这 29 行 `deleted_at` 均已置位（**服务做的是标记删除，数据行仍在**），仍为 live 的 = 0。
- 复查：全库 owner 侧同类过程性结论 live = 0；`POST /v3/workspaces/kidpal/peers/owner/representation` 文本中「organiz / gentle guid」出现次数 1 → 0；live 结论总数 3264 → 3235，标记删除行 0 → 29。
- 过程说明：清理脚本前三次运行都在备份导出一步自动中止（导出查询与解析的写法错误），均未执行任何删除；修正后一次跑通。

### 补充清理（同日 11:57）——首轮漏删 8 条

- **更正**：首轮复查用的是较窄的检索词，据此写下的「全库同类剩余 0 条」不准确。把检索词加宽到 `instruct|prompt|asked|requested|organiz|guid` 后逐条读 126 条命中，发现另有 **8 条**同类的假结论（4 组、每组两条）：引导回合的指令被写成「soft spoken prompt」「quiet verbal prompt」「gentle prompt」，没有用到「引导」一词，时间在 2026-10-28 至 2026-12-05。
- 处置：与已确认的 29 条属同一类，经同一接口删除；备份 `/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-20261212-115731.json`（159,275 字节，sha256 前缀 `322ff977eed007ab`）。
- 结果：删除接口成功 8 / 8；累计标记删除 37 条；live 结论总数 3235 → 3227；默认检索词命中 0 条；孩子画像（最近 100 条结论口径）疑似措辞出现次数 0。
- 其余 118 条命中均判为非脏数据：孩子的真实对话（兑换积分、问天气、查字等）、孩子故事情节里的指示句（10-13、10-21 的会话）、以及 2026-09-25 至 09-29 用设备做测试留下的对话结论（如要求以「时间过得真快」开头告别）——测试对话未处理，已在汇报中告知 human。
- 本轮之后，清理流程固化为 `.claude/skills/kidpal-honcho-memory-cleanup/`（说明 + `cleanup.py`，三种模式均已在 ECS 实跑）。

### 9 月测试对话结论的清理（同日 12:05，human 指示「清理掉」）

- 范围核对：2026-09-25 至 09-29 的对话里，孩子的真实使用与测试话术混在同一会话，不能按会话删除。按关键词回查原话后，能确定为测试话术的只有两句——「请你以"时间过得真快"未来头，用富有感情、依依不舍的话来结束这场对话吧！」（告别功能测试）与「…这个你记下来，以后问课程你都要先查一下真实的课本…」（课表修复时的测试）。
- 删除：由这两句产生的结论共 **6 条**（告别 5 条、课表 1 条），经 skill 脚本 `cleanup.py` 按 id 清单备份后删除；备份 `/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-20261212-120542.json`（120,276 字节，sha256 前缀 `5680a1043b3f6528`）。live 结论总数 3227 → 3221。
- 未删除：「你去找小客户开会」相关 4 条与「转告第三方」1 条——前后文是孩子的语音闲聊（「你不要搞，我可贵了」「别把手指戳破了」「你跟他说」），无法确定为测试话术，保持原状并告知 human。
- **更正「标记删除可恢复」的说法**：复查时发现前两轮（11:51、11:57）删除的 37 行已被 Honcho 物理清除，库中仅剩 12:05 这一轮的 6 行处于标记删除状态。删除接口的「标记删除」只是过渡态，服务随后会清除这些行；恢复只能依靠备份文件，且该恢复路径未验证过。skill 说明已同步更正。
- 累计：本次共清理结论 43 条（过程性 37 条 + 测试对话 6 条）。
- **同日 12:17 追加（human 判为环境杂音，指示「删了吧」）**：上述来源无法确定的 5 条（「你去找小客户开会」相关 4 条、「转告第三方」1 条）也已删除；备份 `/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-20261212-121726.json`（99,723 字节，sha256 前缀 `ccec4e7497079999`）。live 结论总数 3221 → 3216；复查同类命中 0 条、孩子画像疑似措辞 0 次。累计清理 48 条。

## 成效判定（方案 A 本身）——未完成，观察中

- 观察窗自部署（2026-12-12 11:44）起约 7 天，截止约 2026-12-19。
- 待做（归主线程部署轮）：① 3–5 例真机记录会话，其中至少一次出现卡壳引导，核对整理与引导的产出质量（不过即回滚 `front_app.py`）；② 确认带标记的一次性回合消息入库 ≥ 5 条（整理回合 ≥ 3 条）；③ deriver 正向对照 ≥ 1 条关于孩子内容的结论；④ 来源为带标记消息的新增过程性结论 = 0 才判通过。
- 判定前 debt `TECH-261026` 维持 `deferred`，不翻 closed。
- **2026-12-12 判读口径补充（随架构文档同步批写入，architect-reviewer 评审采纳）**：上列第 ④ 项收紧为「新增的过程性结论按**全库**计数 = 0」，不限于来源为带标记消息的结论——消息库里还有 80 条不带标记的历史一次性回合消息，仍可能派生同类结论。判定时以 `docs/architecture.md` §6.7 残余第四条所列判据为准，本文件上列各项与其不一致处按该条执行。
