# builder 进度快照 · 261212-oneshot-wrapper-machine-marker

## 已完成
- [x] 模块级常量 `_ONESHOT_MACHINE_MARKER = "【设备自动指令，不是孩子说的话】"` + 写侧剥离单源核 `_strip_oneshot_machine_marker()`（front_app.py 常量区，`_ORGANIZE_LLM_TIMEOUT_S` 之后）。
- [x] 整理回合 user 消息末行 = 标记 + 「请按指令把这段话忠实整理成一篇。」（首行标签与素材不动，只加不挪）。
- [x] 引导回合 user 消息末行 = 标记 + 「孩子停顿了，请按指令给一句轻声引导。」。
- [x] 写侧防护：整理回合在 `strip_fenced_blocks` 同点先剥标记再切分/落盘；引导回合在截断与播报之前剥标记（truncated 日志比较基线改为剥后文本）。
- [x] 验证四条全绿：OMM 冻结件 6 passed；memory_isolation 12 passed / 3 deselected；全量离线基线 580 passed / 0 failed / 9 deselected / 45 subtests；OMM-A7 两件 75 passed / 3 subtests。
- [x] 图工具 inbound 复核：`_organize_and_archive` 生产调用方 1（`_organize_and_archive_offloop`），`_story_guide_round` ← `_story_timeout_sweep`，与 plan 文本搜索结果一致；两函数签名未改。

## 已落盘路径
- `server/gateway/front/front_app.py`（唯一实现改动，+48/-2 之内）
- 验收件为上一相位改动，本相位未触碰。

## 下一步
- 交 verifier；本相位无遗留实现项。