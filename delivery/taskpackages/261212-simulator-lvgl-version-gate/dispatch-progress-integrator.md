# dispatch-progress · integrator · 261212-simulator-lvgl-version-gate

## 已完成段落

- [x] 读齐输入（input-brief / plan §6 §7 / taskpackage / scoped 证据 / 冻结验收件）。
- [x] 影响面圈定 → `test-scope-final.txt` 落包目录（detect_changes 已跑；tools 面不在图索引覆盖内 → 降级圈定留痕；
      圈定 = 本包 acceptanceTestsFile ∪ 同目录先例冻结验收母本；unit/acceptance 闸对该 scope 求交后诚实跳过）。
- [x] 冻结验收件本机实跑（LVG-A1a/A1b/A2a/A2b/A3/A4a/A4b/A5/A6 全 PASS）。
- [x] final 相位 bearing verification 与证据复核（均通过）。
- [x] docs-sync：workstream progress / task_plan 追注、债务条目正文追注（status 维持 accepted-risk 未动）。
- [x] docs-delta / review-packet 落盘（含 demo 对账行与未覆盖面申报两段）。
- [x] closeout-check 只读通过。
- [x] pod-closed 事件已追加。
- [x] 构建产物漂移 `firmware/sdkconfig`（真编译再生，非本包面）已还原，未入提交。

## 待办

- Pod 分支 commit 冻结 diff（不 push / 不 merge）→ 交 planner 跑 supervisor 闸。
- 合并后主 checkout 实跑 LVG-A7（MSBuild 绿 / 红），证据落 `live-evidence.md`（主线程 / human）。