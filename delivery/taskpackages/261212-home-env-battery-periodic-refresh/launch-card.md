# Launch Card · 261212-home-env-battery-periodic-refresh

跑 261212-home-env-battery-periodic-refresh（workstream `tech-debt-reduction`，附带小包，mergeOrder n/a——本包 dependsOn=null；riskTier medium / rigor lite / sourceType human-ad-hoc）。

## 基线锚（launch-prep 差异判停协议）

- **firmware / host 面**：上次 producer 锚 = HEAD `add8e8c6` / **340 Tests / 3 Failures**（3 红 = `p1_auxbar_style.acceptance.c` 存量美术锚 AB-A1 / AB-A2 / AB-A4；见 `delivery/workstreams/tech-debt-reduction/progress.md` 2026-12-05 行）。firmware 自该锚起有差异（`git diff --stat add8e8c6 HEAD -- firmware` 非空）→ **差异判停结论 = 须重跑**，由 acceptance-author 冻结轮红基线现跑实测回填 `redBaselineResult` / `knownRedFloor`，不在 launch 面重复重头跑。重跑命令（仓根起）：`MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build && (cd /mnt/c/AI/KidPal-pod-channel && ./firmware/main/test/host_app/build/host_infra_test.elf)`。
- **server 面**：本包 `changeManifest` ∩ `server/**` = ∅，不引用不跑。
- 本包验收红基线（acceptance-author 新冻结断言）恒现跑、无缓存。

## 本包 base ref

`5aa32a9885ef01bac797196d11fe61ba2c1aa391`（= 点火时本树 HEAD，即建包提交；常驻分支 `dev/pool-channel`）。包级 diff（scope 圈定 / `detect_changes` / 白盒复核 / 合并范围）恒用此 ref，**不用 main**。

## 上一包留根

`delivery/taskpackages/261205-story-organize-fence-strip/pod-retro.md`（本树上一包，board status=merged）——intake 逐条评估；构成 blockingDecision → fail-closed 上报。

## 固件构建闸

固件严格模式默认开：`VERIFY_FW_BUILD_REQUIRED=1`（无关闭留痕即开）；lite 包 scoped 相位 firmware-build 闸按 `verify-gates` defer 短路优先，final 相位恒跑。本包触设备专有编译单元（板文件），**快路径不适用、按 full 环境备**。

## 验证形态申报（JSON）

{"schemaVersion":1,"precedents":{},"deviceOutcome":{"userVisible":true,"acceptanceRefs":["EBR-A3","EBR-A5-DEV"],"hostUncompilablePaths":["firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc"],"reason":"首页辅助条温湿度与电量改为每分钟刷新，属用户可见结果；板文件为设备专有编译单元，host_app target 盖不住其编译缝，行为验收由 host 可测的纯逻辑断言与结构断言承载，真机确认五项为退出标准 EBR-X3"}}

## 会话标识

VS Code 扩展会话（human 在场，2026-12-12 执行 `/build-feature 261212-home-env-battery-periodic-refresh`）；pid / 终端标识由 launch 执行者按需回填。

## 命令行（两形态并列）

① 人在场交互式：`claude --settings .claude/dev-loop.settings.json --agent planner`
② 无人值守 headless：`claude -p --dangerously-skip-permissions --settings .claude/dev-loop.settings.json --agent planner`（另加 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`）

## 交接注记

- 启动面预检补齐过程：本包由 `/triage-change` 自建，起跑时 board 条目与启动卡缺席，按 `kidpal-pod-launch-prep` 补齐——复用空闲树 `C:/AI/KidPal-pod-channel`（该树上既有两包均 merged，无活跃 Pod）；换包卫生已删除过期的 `firmware/main/test/host_app/sdkconfig`（gitignored 再生面，下次 host 构建自 tracked defaults 重生成）；`settings-lint.mjs` = 3 files / 0 RED / 0 WARN；`--check-launch` = GREEN（blocking ∅；warn = 既有 `tech-debt-reduction/decision-coverage.json` 在册提示）。
- 图索引：复用树沿用 `C-AI-KidPal-pod-channel`（launch 前 `list_projects` 在册）；本树刚快进同步 main 的 102 个提交，索引由 watcher 自动增量刷新，intake「trace before edit」前若疑陈旧可 `index_status` 复核。
- 非 CLI 形态（VS Code 扩展会话）降级面：该形态不能传 `--settings` / `--agent`，不加载 `dev-loop.settings.json`——Stop 的 `supervisor-gate-check` 门、PostToolUse 的 `portfolio-sync` 自动 reconcile、`permissions.ask` 的 git merge/rebase 三件按缺席处理；已在 pod-events 记 `settings-presence`（declaredForm=extension-session），收尾相位手工跑 `supervisor-gate-check.mjs`，board 用 `portfolio-reconcile.mjs` 手跑。
- 真机轮：退出标准 EBR-X3 的五项需烧板确认，planner 到真机门前停等，不自行烧录。
