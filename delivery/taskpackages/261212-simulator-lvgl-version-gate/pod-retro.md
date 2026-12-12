# pod-retro · 261212-simulator-lvgl-version-gate

> 第一人称热记忆（planner）。只记过程体感，不复述机器权威事实（tokens / gates / rounds / verdict / test results 以 machine artifacts 为准）。

## 这次顺的地方

- 起包时 TaskPackage 与 plan 已经由 triage 期备好（changeManifest、验收断言、human 三裁都落在盘上），我这边主要做的是核指针、补 intake 注记、刷新 current 投影，然后直接推进。省掉了从自由文本归一的来回。
- acceptance-author 把「路径覆盖机制」在冻结件里钉成了环境变量契约，这直接消除了 builder 二选一时可能出现的验收—实现错位。A5 那条「仅非零退出不算数、必须区分 ENOENT 与版本拒绝」的判据也写得很扎实，builder 因此知道要在目录遍历之前打印版本标记。
- builder 一次交付就走通，改的都是 changeManifest 里的四个面，vcxproj 的 BOM/CRLF 也自己核过了。A6 用 Node 内置 zlib 手搓合成快照这个做法我事先没想到，它让「无法拿到真机快照」没有变成降级借口。
- integrator 的 scope-file 降级路径处理得诚实：tools/ 不在图索引里，它没有硬造全量，而是走 detect_changes + diff + 符号抽查，并把降级留了痕。

## 卡点与别扭的地方

- 这一轮唯一的返工来自验收件的**形态**，不是行为：我的验收件跑得全绿，但机械闸识别不到断言原语——自定义 `record()` 不被认作断言，且 coverage 标记要逐 case 写。补轮把 `assert.ok` 接进 `record()` 就好了，语义零变化。体感是：对 `.mjs` 验收件的机械识别面偏窄，写新形态验收件时容易先撞一次墙。这是闸的既有语义，不是本包要改的事，但下次派 acceptance-author 给 JS 验收件时，我会提前在派单里点名「必须有可被 acceptance-coverage 识别的断言原语 + 逐 case coverage 标记」。
- `firmware-build` 在 final 相位对 lite 包是后置恒跑的，这次工具链在场，真编译了几分钟。对纯 tools/ 变更来说，这次编译并不针对改动面；它提供的只是「固件没被碰坏」的旁证。机器在跑，我就不猜时长，但对低风险包的性价比值得后续观察。
- final 真编译顺手重生了 `firmware/sdkconfig`（W4 项 15 已知形态），integrator 用 `git checkout --` 还原了。这类「验证动作产生副作用文件」的噪声，下次 if 再遇到，也算既定处理方式。

## 人工纠偏与升级

- 本轮没有升级事件：没有 agent-escalation 落盘，human 的裁定全部发生在 triage 期，起包时已按原文回填成一条 human-decision 记录（含 `approx` 标注）。过程里没有任何一次需要打断 human。
- A7（MSBuild 绿/红实跑）按 plan 与 human 约定后置到合并后的主 checkout。我全程把它当「非 blocking 但必须留痕」的待办，Review Packet 里的 demo 对账行也没有把它写成已完成——这点我认可 integrator 的诚实口径。

## 下次改进

- 派 acceptance-author 时，若验收载体不是仓库既有形态（C/Unity、pytest），提前给出机械闸的识别要求，能省掉一轮补轮。
- 起包 checklist 的「核 current 指针」这次真的救了场：进包时 current 还指着另一个包，按纪律先刷新投影再开工，避免了簿记污染。