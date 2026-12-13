# dispatch-progress-builder · 261213-qqbot-ask-user-question-patch

## 2026-12-13 · 实现完成（第一轮）

### 已落盘文件

- `server/deploy/261213-qqbot-ask-user-question-patch/qqbot-ask-user-patch-declaration.json`——声明工件（包名、声明版本 2.0.3、线上原始文件 sha256、定位 glob、标记串、备份命名、已应用标记路径、回滚脚本名；零凭据）。
- `server/deploy/261213-qqbot-ask-user-question-patch/apply_qqbot_ask_user_patch.py`——补丁应用脚本（定位恰一个 / 幂等 SKIP / 版本与哈希闸 / 锚点闸 / 写前备份 / 原子替换保留权限 / node --check 失败自动还原 / 写已应用标记；CLI 含 --dry-run、--node-bin 注入桩、--skip-syntax-check、--expected-sha256）。
- `server/deploy/261213-qqbot-ask-user-question-patch/rollback_qqbot_ask_user_patch.py`——回滚脚本（取同目录最新备份还原插件文件、删已应用标记；--dry-run 零写）。
- `server/deploy/261213-qqbot-ask-user-question-patch/qqbot_patch_check.py`——漂移核验脚本（normal / not_applied / drift 三态，状态件原子写，--no-alerts 透传）。
- `server/deploy/manifest.yaml`——新增本包四条登记（声明 / apply / rollback / 核验；owner=deploy.sh、verify=md5、restart=none），并在注释里写明被补丁的插件文件由 `qqbot_patch_check` 负责。
- `server/deploy/verify-deploy.sh`——引擎补丁核验段之后、最终 exit 之前新增本包核验段（非零置 VERIFY_RC=1、透传 --no-alerts、透传 --state-file；无网络合成调用字样）。
- `server/deploy/README.md`——新增「QQ 插件 ask_user 提问补丁」小节（是什么 / 怎么应用 / 怎么核验 / 怎么回滚 / 插件升级后怎么办）。
- `server/deploy/openclaw-patch/DEPLOY-RUNBOOK.md` §9——新增一条：OpenClaw 或 QQ 插件升级后必须跑补丁核验，判漂移先停。
- `server/deploy/openclaw-skills/workspace-main/qqbot-reply-diagnosis/SKILL.md` 第 6 条——改写为「提问会以文字送达、家长直接回复即是回答；`deliver kind=tool` 后无发送先跑核验脚本」。

### 自测结果

- 新冻结件：`10 passed`（QQP-A1..A10 全绿）。
- 相邻冻结件：`test_deploy_observability_batch.acceptance.py` + `test_deploy_dry_run_stamp_baseline.acceptance.py` 合计 `26 passed`。
- Python 3.6 兼容：本机无 3.6/3.7 解释器；用 Python 3.10 `py_compile` 三脚本通过，并用 `ast.parse(feature_version=(3,6))` 三脚本语法通过；人工逐项核对无 3.7+ API（无 capture_output / text= / walrus / reconfigure 直调 / dataclasses / fromisoformat）。