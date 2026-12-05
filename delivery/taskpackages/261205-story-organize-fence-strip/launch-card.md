# Launch Card · 261205-story-organize-fence-strip

跑 261205-story-organize-fence-strip（workstream `tech-debt-reduction`，W0 lane A，mergeOrder n/a——本包 dependsOn=null；riskTier medium / rigor lite / sourceType regression）。

## 基线锚（launch-prep 差异判停协议）

- **server 面**：见 `delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-05「lane A 基线锚」带 SHA 五要素行（Pod intake 先跑 `git diff --quiet <anchor-sha> HEAD -- server`：零差异引用该行、有差异按同命令重跑）。
- firmware host 面：本包 subsystem=`server/gateway`、`firmware/**` 零触碰——不适用（如 verifier 意外触 fw 面，按协议现跑并如实记）。
- 本包验收红基线（acceptance-author 新冻结齿）恒现跑、无缓存。

## 本包 base ref

点火时本树 HEAD（`git rev-parse HEAD`）；常驻分支 `dev/pool-channel`。启动卡与基线锚提交在 `dev/pool-channel` 上，包级 diff（scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**。

## 上一包留根

`delivery/taskpackages/261116-channel-resident-core/pod-retro.md`（本树上一包，board status=merged）——intake 逐条评估；构成 blockingDecision → fail-closed 上报。

## 固件构建闸

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开）；lite 包 scoped 相位 firmware-build 闸按 `verify-gates` defer 短路优先，final 相位恒跑。本包 server 面，预期不触发 fw build。

## 验证形态申报（JSON）

{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":false,"acceptanceRefs":[],"hostUncompilablePaths":[],"reason":"server-only 归档解析与读回 sanitize，用户可见结果经退出标准 SDF-X3 的真机 live 两项承载，非本包 diff 直出设备可见"}}

## 会话标识

<pending——点火后由 launch 执行者回填 pid / 终端标识 / 启动时刻>

## 命令行（两形态并列）

① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）

## 交接注记

- `taskpackage.json` 的 `redBaselineCommand` 仍指 `C:/AI/KidPal-pod-m2/...`（拆包时假设的树）；本包实际运行时树 = `C:/AI/KidPal-pod-channel`，planner Step 8 finalize 时改正为 `C:/AI/KidPal-pod-channel/server/acceptance/test_story_organize_fence.acceptance.py`。
- 图索引：复用树沿用 `C-AI-KidPal-pod-channel`（launch 前 `list_projects` 在册）；本树刚从 main 复位、含 112 文件差，索引由 watcher 自动增量刷新，intake 「trace before edit」前若疑陈旧可 `index_status` 复核。
- 本包 server-only，无设备编译面；真机 live 两项为退出标准 SDF-X3、到真机门前停等。