# dispatch-progress · acceptance-author · 261205-story-organize-fence-strip

## 已完成

- 读封闭输入面：`input-brief.md` + `plan.md`（验收断言 SDF-A1..A7、修法、两条承重接缝）+ debt 条目
  `docs/debt/tech/TECH-261205-story-body-display-fence.md`；对照既有冻结件
  `server/acceptance/test_record_front_polish.acceptance.py` 的桩缝与隔离夹具形态。
- 新建冻结验收件 `server/acceptance/test_story_organize_fence.acceptance.py`，覆盖 SDF-A1..SDF-A7
  全部七条，复用同款缝：`_llm_round_stub`（`_openclaw_chat_once` 模块全局、整理回合 timeout=60s
  分派）、`_front_with_stories`（front.STORIES_DIR 指 tempdir）、`_ensure_fastapi_stub`。
- 两条承重接缝已落为断言：SDF-A3 钉 `reason_sink == ["empty_body"]` + 目录零新篇 + `.seq.json`
  不涨；SDF-A6 钉无 fence 多段正文 archive→read→story_text 逐字节恒等 + `strip_fenced_blocks`
  对无 fence CRLF 正文原样返回同一对象。
- 红基线已跑（实现未做，全件设计态红）；绿路径可满足性已用仓外临时脚本对候选 strip 实现推演
  通过（不落仓、不改实现）。
- 非污染核验：新件与 `test_record_front_polish` + `test_story_units` 同一 pytest 会话，
  其余 49 条仍全绿；未写真实 `/opt/kidpal/stories`（临时目录隔离）。

## 已落盘文件

- `server/acceptance/test_story_organize_fence.acceptance.py`（新增冻结验收件）
- `delivery/taskpackages/261205-story-organize-fence-strip/dispatch-progress-acceptance-author.md`（本文件）

## 红基线

- 命令：`python -m pytest -q --import-mode=importlib -m "not live" server/acceptance/test_story_organize_fence.acceptance.py`
- 结果：8 failed / 1 passed（A2 两条 subtest 失败、父函数计 passed）；SDF-A1..A7 全部红，
  失败原因均为「实现缺失的真实行为」（归档含三反引号 / display-only reply 被归档成
  title=```display 的垃圾篇 / `strip_fenced_blocks` 缺席 / 制品缺字面），非环境或测试自身错误。

## 下一步

- 交 builder 按 plan.md「修法」+ 本件 FROZEN OFFLINE CONTRACT A–D 落地实现。
- 落地后 verifier 复跑本件应全绿，并跑 must-stay-green 面确认零新增红。
- 真机 live 两项（SDF-X3）不由本件承载。