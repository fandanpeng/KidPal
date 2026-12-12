---
name: kidpal-honcho-memory-cleanup
description: "Use when: 需要在 KidPal 线上记忆库（ECS 上的 Honcho）里查找并清理被误记成「孩子说过的话」的假结论——例如整理回合 / 引导回合的机器指令被抽成过程性结论之后、方案 A 观察期复查、或 human 说「清理脏记忆」「记忆里有孩子没说过的话」。触发词：清理脏记忆, 脏记忆, 假结论, 过程性结论, Honcho 清理, 记忆库清理。边界：只处理结论（documents 表）的查找、备份、删除与复查；永不删除承载孩子原话的消息，不改 Honcho 配置、镜像或 deriver 提示词，不修复产生脏数据的代码（那走 /triage-change）。"
---

# KidPal Honcho 记忆库脏结论清理

线上记忆库（ECS 上的 Honcho，PostgreSQL 容器 `honcho-database-1` + HTTP 接口 `127.0.0.1:18100`）会把进入它的 user 消息当成「孩子说的」并提炼结论。程序写给大模型的指令一旦混在这类消息里，就会被抽成「孩子要求把内容整理成文章」这类孩子从未说过的话。本 skill 负责把这类假结论找出来、备份后删除、并复查。

## 工具

脚本 [cleanup.py](cleanup.py) 在 **ECS 主机**上运行（Python 3.6 兼容）。三种模式：

| 命令 | 作用 | 是否写数据 |
|---|---|---|
| `scan [--pattern RE] [--exclude RE] [--ids-file FILE]` | 列出孩子一侧（`observer` 或 `observed` 为 `owner`）仍有效的可疑结论 | 只读 |
| `delete --ids-file FILE [--dry-run]` | 按 id 清单导出备份，再经 Honcho 删除接口逐条删除 | 写（先备份） |
| `verify [--ids-file FILE] [--needle RE]` | 复查残留条数与孩子画像里的疑似措辞 | 只读 |

ECS 命令统一经 `python c:/tmp/ssh_helper.py "<remote cmd>"` 执行（见 kidpal-ecs-gateway）。脚本随仓库走：在 `/opt/kidpal/deploy-clone` 内运行 `python3 .claude/skills/kidpal-honcho-memory-cleanup/cleanup.py <模式>`。若 deploy-clone 还没有这份脚本（skill 尚未进入 origin/main），把本地文件 base64 后送到 `/tmp` 再运行：

```
b=$(base64 -w0 .claude/skills/kidpal-honcho-memory-cleanup/cleanup.py)
python c:/tmp/ssh_helper.py "echo $b | base64 -d > /tmp/kp_cleanup.py && python3 /tmp/kp_cleanup.py scan"
```

## 步骤

1. **扫描**：运行 `scan --ids-file /tmp/kp_ids.txt`。再用更宽的检索词复查一遍，例如 `scan --pattern 'instruct|prompt|asked|requested|organiz|guid'`——默认检索词只覆盖已经见过的措辞，引导回合的指令有多种说法。
   终点：两份候选清单都在手上；`--ids-file` 里是默认检索词的命中。
2. **逐条分类**：读每一条的内容，分成「假结论」与「不是脏数据」。把确认要删的 id 写进清单文件（逗号分隔），删掉不该删的。
   终点：一份只含假结论 id 的清单，以及你能对每一条说出它为什么是（或不是）假结论。
3. **请 human 确认**：报告要删的条数和内容类别。删除前必须得到明确同意；条数或类别与之前确认过的不同，就重新确认。
   终点：human 明确同意删除这 N 条。
4. **预演后删除**：先 `delete --ids-file FILE --dry-run`，核对打印出的清单与第 2 步一致；再不带 `--dry-run` 运行。脚本会先导出备份（`/opt/kidpal/deploy-backups/honcho-conclusions-cleanup-<时间>.json`，权限 600），备份异常时自动中止；任一条删除失败即停止。
   终点：输出「删除接口成功 = N / N」且「仍为 live 的行 = 0」。
5. **复查**：运行 `verify --ids-file FILE`。
   终点：默认检索词命中 0 条；孩子画像中疑似措辞出现次数为 0；有残留就回到第 1 步加宽检索词。
6. **记录**：把备份路径、删除条数、复查结果追加到相关 debt 条目或包的 `live-evidence.md`。
   终点：仓内留有这一轮的证据记录。

## 哪些是脏数据，哪些不是

| 类别 | 处置 |
|---|---|
| 整理回合或引导回合的机器指令被抽成的结论（「owner 要求把内容忠实整理成文章」「owner 要求给一句轻声 / 安静的提示」） | 脏数据，删除。通常成对出现：一条记在孩子视角（`owner>owner`），一条记在小伴视角（`agent-kidpal>owner`） |
| 记忆巩固（dreaming）生成的叙事被抽成的结论 | 脏数据。生成器已于 2026-10-25 全局关闭、存量于 10-26 清理；重开 dreaming 会复发 |
| 一次性回合的消息本身（`孩子讲的内容：…` / `孩子到目前为止讲的内容：…`） | **不是**。它们承载孩子的原话，永不删除 |
| 内容只有一行 `[Chat messages since your last reply - for context]` 的消息 | **不是**。是程序插入的空分隔标记（按其固定文本判断），没有正文、不产生结论 |
| 孩子讲的故事情节里的「指示」句（如「owner 让对方把东西放进库里」） | **不是**。是故事内容，措辞与假结论相近，容易误删 |
| 用设备做测试时留下的对话结论（如要求以「时间过得真快」开头结束对话） | 测试对话。只删能追溯到明确测试话术的结论；与孩子闲聊混在一起、无法确定来源的，交 human 判断 |
| 麦克风收进去的环境杂音（如「你去找小客户开会」「转告第三方」这类不像孩子会说的话） | 杂音。来源靠推断，**不要自行删除**：列给 human，由 human 判断后再删 |

## 行为与限制

- **删除实际上不可逆**：Honcho 的删除接口先把该行的 `deleted_at` 置位，但服务随后（2026-12-12 实测：约十几分钟内）会把这些行物理清除——11:51 与 11:57 删除的 37 条，到 12:10 复查时数据库里已经不存在。恢复只能依靠删除前导出的备份文件重新写入，这条恢复路径没有验证过。因此第 3 步的人工确认是唯一的把关点，清单必须逐条读过。
- **只按显式 id 删除**：脚本不接受「按检索词直接删」，防止把故事情节里的相似句子一并删掉。
- **不直接写数据库**：删除一律走 Honcho 接口，缓存与索引由服务处理。
- **孩子画像接口**：`POST /v3/workspaces/kidpal/peers/owner/representation`，`max_conclusions` 最大 100（传更大会被拒绝）。

## 环境注意

- ECS 的系统 Python 是 3.6：`subprocess.run` 不支持 `capture_output` / `text=`，用 `stdout=PIPE` 与 `universal_newlines=True`。
- 导出结论行时向量列要写成 `embedding::text`，否则 `row_to_json` 的结果无法解析。
- `ssh_helper.py` 只接受一条命令字符串，不读标准输入；传脚本用上面的 base64 方式。
- 密钥与连接信息都在 `ssh_helper.py` 内部，不要打印或抄进文档。

## 方案 A 观察期（2026-12-12 起）

整理回合与引导回合的机器指令已加显式标记「【设备自动指令，不是孩子说的话】」。观察期内用 `scan` 确认没有新增的过程性结论；样本量与正向对照的判定标准见 `delivery/taskpackages/261212-oneshot-wrapper-machine-marker/plan.md` §5。

相关：kidpal-ecs-gateway（ECS 访问方式）。
