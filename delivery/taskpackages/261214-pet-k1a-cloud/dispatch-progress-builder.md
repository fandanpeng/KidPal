# dispatch-progress-builder · 261214-pet-k1a-cloud（第 2 轮）

快照时间：2026-12-15 · builder（第 2 轮，同型派发；第 1 轮动工前升级已闭环：fixture 修订六对矛盾全修、红基线 29 failed / 605 passed / 零 error）

## 消费面

- input-brief.md 全读（①a 锚点节 + ①b story 投影 + ② 跨端对端面 + ③ 先例 + ④ 申报段）。
- 冻结验收 server/acceptance/test_electronic_pet.acceptance.py 全文 2640 行（含 REVISION LOG fixture 修复修订段——fixture 已改部分缺席形态 / wall-relative / 增量式断言）。
- plan.md（预评 11 点路线）+ taskpackage.json（changeManifest 20 条、mutationEvidence 9 点）。

## 实施进度

- [x] 输入消费 + 实现面现状勘查（points.py 1735 行 / front_app.py 关键接缝 / display_schema.py / connection.py 摘要管道 / 部署声明面四件 / story_cover_nav 宽断言定位）
- [ ] points.py：pet 双白名单 + derive_pet_state + 冬眠冻结/唤醒/回拨钳零 + PET_ITEMS + preview/buy + award_story_points + _delete_entry_locked fail-closed
- [ ] display_schema.py：决定类五值 + data.pet/points_award/delete_refused floor + front 专属键来源门禁 + points_confirm item_name
- [ ] front_app.py：buy_pet_item 薄意图 + pending 种类分派 + 成交三帧序 + 巡检双基线 + pet 摘要注入六页与成交重注 + delete_refused 对账帧 + 连接期 bootstrap + _story_finish_session 加分接线
- [ ] connection.py：kidpal_pet_summary 认领缝 + {{pet_summary}} 占位 + change_system_prompt 三段串联
- [ ] prompt.txt / AGENTS.md / QQ SKILL.md / manifest.yaml 部署声明面
- [ ] story_cover_nav 收窄（len(up.sent)==0 → 无 kidpal_record_context；POINTS_STATE_PATH 隔离）
- [ ] 单元测试三件补新行为
- [ ] 转绿全量 acceptance
- [ ] 变异证据 9 点实跑（写权不在 builder——全文回执交 planner 代存）

## 中途发现

（随进度追加）

## 第 3 轮（同型续派收尾，2026-12-15）

### 本轮完成项

- **EP-D1 顺序污染修复（实现侧）**：整文件跑时 `_front_with_state`（验收件 529-530 行）在
  stories_dir 分支把模块级 `_story_acc` 整个 `pop` 掉，后续 `_get_story_acc()` 直接全局名
  查找触发 `NameError`。`front_app.py` 的 `_get_story_acc` 改经 `globals().get("_story_acc")`
  读取并按「缺席 = 未初始化」惰性重建——语义不变、不依赖模块属性永驻。EP-D1 全文件跑恢复绿。
- **manifest.yaml YAML 语法修复**：上一轮把 `{{pet_summary}}` 原样写进一条 flow mapping 的
  plain scalar `note`，令 `yaml.safe_load` 在 204 行报 `expected ',' or '}'`，连带
  honcho / prompt-carrier / memory-isolation / openclaw-tools / deploy-observability 等
  十余条全量回归失败。改为不裸写花括号的文字「宠物摘要第三占位」后，manifest 93 条可解析，
  相关回归全部转绿。
- **三件单元测试补新行为**（`server/tests/`）：
  - `test_points_spike_units.py`：buy_pet_item 决定类成员（非 FORWARDABLE、拒绝理由非
    unknown 兜底）；home.data.pet / story_text.points_award / points_ledger.delete_refused
    的 relay 拒转与 self_push 放行；face/act 闭集与 points_award/delete_refused 类型 floor。
  - `test_points_ledger_units.py`：read_pet_state 缺席初值不落盘、bootstrap 幂等、pet 在
    add/deduct/target/delete 写入中存活、畸形 pet fail-loud；derive 分档边界（1/2/3 天、
    2/4 天、玩 2 次、洗澡 3 天）与回拨、优先级；preview 只读、购买一次原子写、牛奶连买
    短窗豁免（60 秒间隔）、command_id 重放、五类拒绝零写入、未知商品、故事 saved_id 幂等、
    购买分录删除拒绝与故事/未登记分录可删。
  - `test_points_cli_units.py`：CLI 删除购买分录 exit 0 + `deleted=false` +
    `undeletable=pet_purchase` 且零写入；故事 +1 分录 CLI 可删且余额减 1。
- **临时调试文件清理**：删除 `server/tests/_tmp_ep_c4_repro.py`（第二轮 scratch）。
- **回归**：三件单测 161 passed；聚焦件实跑 25 passed / 5 failed（零收集错误）；全量验收
  实跑 **614 passed / 6 failed / 14 skipped / 9 deselected / 45 subtests passed / 1 warning
  / 零收集错误**。6 红 = 本件 5 条 fixture 自相矛盾红 + `test_story_cover_nav` C8 一条
  需 acceptance-author 收窄的假红。

### 剩余红与归属（需 planner 派 acceptance-author 修订窗口）

1. **EP-A6**（验收 1269、1279 行）：fixture `_seed_points(pts, state, 0, ...)` 调用
   `add_points(0)`，与同一 changeManifest 回归件 `test_points_e2e_spike.acceptance.py`
   780-782 行「points=0 必须拒绝」直接冲突，实现侧无法同时满足。两处紧接的
   `_write_raw_state` 已能建零余额状态，建议直接删除这两次 `_seed_points(0)`。
2. **EP-B1**（1394 行）：`now=EP_T0 + 60` 是 `datetime + int`，测试代码自身 TypeError；
   应为 `EP_T0 + timedelta(seconds=60)`。
3. **EP-C4**（1879-1908 行）：phase 2 的 `run_points_observe_once()` 落在
   `_registered_alert_legs` with 块**之外**，此时 `_unregister_alert_legs` 已把假腿移出
   `_alert_legs`；实现按契约只遍历已登记在线腿，故 0 帧。建议把状态变化段并回 with 块
   （或 phase 2 前重新登记）。
4. **EP-C6**（2087 行 seed vs 2153-2155 行断言）：fixture 把 `purchase_ids=["pt_legacy"]`
   写进 pet，后文却断言确认扣分后 `len(_purchase_entry_ids)==0`；建议 seed 改 `[]`，或
   把断言改为「不新增登记 id」（快照对比）。
5. **EP-E1**（2498-2500 行）：算术不可满足——10 −5（买罐头）+1（故事）−1（删故事）= 5，
   `deduct_points(5)` 恰好清零，再 `deduct_points(2)` 被冻结余额护栏拒绝。建议加大种子
   （如 20 分）或把 legacy2 改成 ≤ 剩余余额。
6. **`test_story_cover_nav` C8**（557-560 行）：EP-D1 要求 story_cover 也注入
   `kidpal_pet_summary` 引擎腿帧，旧的 `len(up.sent)==0` 宽断言因此假红；1g 预评已要求
   收窄为「无 kidpal_record_context 帧」，并在 `_front_with_stories` 里把
   `POINTS_STATE_PATH` 钉到临时目录。该文件在 `server/**/acceptance/**`，builder 写权被
   scope-map 拒绝，只能由 acceptance-author 落。

### 变异证据 9 点（逐点实跑；改动均已还原、cmp 逐文件确认、无 MUTATION 残留）

| # | 变异内容 | 对应验收条目实跑结果 | 复原确认 |
|---|---|---|---|
| 1 | 购买与故事加分支改走 `_find_duplicate`（去短窗豁免） | **EP-A5b 仍绿**（fixture 两笔牛奶间隔 1 小时 > 600 秒窗口，无判别力）；补证：新增单元测试「60 秒连买牛奶」「60 秒两篇故事」均红；EP-B1 本身为 fixture 红 | `cmp` points.py OK |
| 2 | `buy_pet_item` 回执重放检查短路 | EP-A7b 红（重放绕过回执落第二笔，触发判据拒绝） | `cmp` points.py OK |
| 2b | `award_story_points` 回执重放检查短路 | 单元测试「同 saved_id 重放 awarded=False」红；EP-B1 本身为 fixture 红 | `cmp` points.py OK |
| 3 | 购买在 `_write_state` 前先直接落「分录已写、宠物未写」半成品 | EP-A7a 红（异常后 `after != before`，单边写入） | `cmp` points.py OK |
| 4a | 冬眠唤醒删 `_pet_apply_wake_shift` | EP-A3 红（醒后 face=dirty，非 happy） | `cmp` points.py OK |
| 4b | `_pet_elapsed` 去 `max(0.0, raw)`（负流逝不钳零） | **EP-A2b 仍绿**：未来时间戳的负流逝按原值仍落满档，断言只要求「不变差」，无判别力 | `cmp` points.py OK |
| 5 | 删成交第二帧（空 data home） | EP-C3 红（收到 2 帧，应 3 帧） | `cmp` front_app.py OK |
| 6 | `_delete_entry_locked` 不查 `pet.purchase_ids` | EP-E2 红（带 delete_refused 的账本帧 0 帧） | `cmp` points.py OK |
| 7a | `kidpal-agent-prompt.txt` 删 `{{pet_summary}}` 行 | EP-D2b 红（占位缺席） | `cmp` prompt.txt OK |
| 7b | `connection.py` 删 `change_system_prompt` 的 pet 填充串联 | EP-D2 红（AST 未见 pet 填充调用） | `cmp` connection.py OK |
| 8 | 把积分/宠物基线更新移到三帧推送之后 | **EP-C4 仍在 1912 行同一 fixture 红**；phase 1 断言无判别力（成交前未建立基线，成交后首次巡检只建基线） | `cmp` front_app.py OK |
| 9 | `buy_pet_item` 从决定类移入 `FORWARDABLE_CONTROL_ACTIONS` | EP-C5 红（决定类集合缺成员 / relay 放行） | `cmp` display_schema.py OK |

结论：可判别的变异点（2、3、4a、5、6、7a、7b、9）均确实转红；1、4b、8 三点暴露验收
判别力缺口（见上表），建议 acceptance-author 在修订窗口顺带加强：A5b 两笔牛奶改 60 秒
间隔；A2b 增「时间戳远在未来（如 +5 天）」样例；EP-C4 在成交前先跑一次巡检建立基线。

### 本轮改动文件（⊆ changeManifest）

- `server/gateway/front/front_app.py`（`_get_story_acc` 健壮性）
- `server/deploy/manifest.yaml`（flow mapping note 语法修复）
- `server/tests/test_points_spike_units.py`
- `server/tests/test_points_cli_units.py`
- `server/tests/test_points_ledger_units.py`
- 删除 `server/tests/_tmp_ep_c4_repro.py`（非交付面 scratch）

前两轮实现（points.py / display_schema.py / connection.py / prompt.txt / AGENTS / SKILL /
manifest 其余行）原样保留，本轮只在其上收尾。
