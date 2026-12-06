# pod-retro · 261205-story-list-screen-y（planner 第一人称热记忆）

> 第一人称过程体感，非第二事实源。不含 tokens / gates / rounds / verdict / test results（那些以机器件为权威）。

**这包在手感上是什么**：一个「一行常量」的 nano，本该是最轻的收尾包，却因为判档把它钉在「承重判分位 = 真机目检」上，落成一个必须停在 human 持板门前的包——这其实是对的：host 帧看不到键帽条，唯一能证伪「不被裁切」的只有人眼在板子上看屏。

**卡点与绕行（按体感排序）**：

1. **launch 面天然缺位**。包是从 triage 直接落的 plan + taskpackage，board / 启动卡 / 本包 spine 一概没有。按 `/build-feature` 预检被路由去补 launch-prep，再回 intake。这层不讨厌——复用空闲树 pod-m2、上一包刚 merged、图索引在册，补齐很快。真正花心思的是启动卡的 deviceOutcome 申报：`story_page.c` 是 host 可编译单元，不在设备轮 hostUncompilablePaths 登记集，所以机械设备轮对它是 `userVisible:false`；可它又明摆着有真机可见语义。这个「机械门不绑、但语义承重」的缝，只能靠 SLSY-X3 人工目检兜——我在卡里如实这么写了，没有为了过门去硬套 userVisible=true（那样会因缺 host 不可编路径 in-diff 被闸 BLOCK）。

2. **r1 红得有点冤**：nano 的 acceptance 我沿用了 triage 原稿带 `note` 的对象形态，taskpackage-required 闸判「夹带其它键即非 nano」，一句把 round 1 判红。根因是「nano 恰一条纯 `{id,suiteGate:true}`」这个形态约束我没先对闸核。修得很快（去 note、把语义挪进 notes），但那是一次本可在 intake 就避开的重跑。教训：nano 形态是逐字节的纯形态，别在 acceptance 条目上顺手带描述字段。

3. **verify 闸不跑固件 host ELF**——这是本包最值得记的一条。scoped/final 的 acceptance/unit 闸对 firmware 面只做结构性 oracle（有 runner 即过，不执行 ELF），所以 SLSY-A1「既有套件零新增红」不是 verify.mjs 能担保的。我得自己 WSL 冷构建 host_infra_test.elf 实跑，才对上「零新增红」——结果 344/3，3 红是既有 auxbar 美术锚，两族全绿。这层如果只信 verify 全绿就宣告 must-stay-green，会是静默假绿。以后 firmware 包的 suiteGate 一律自己实跑，不靠闸。

4. **白盒复核的边界感很好**：architect 的 10c 结论是「白盒层 PASS、最终验收 PASS 挂起待真机」。它没有替我把人眼那一步判掉，也没因为缺人眼就把整包否了——正是 nano 档想要的那种「可判的判、不可判的挂门」。

**别扭 / 帮倒忙**：
- 启动卡里 firmware-build 那一行，我一开始写成「scoped 与 final 两相位均需固件真编译」，漏了 nano 的 defer>required 口径，自己发现后改回。这类模板句的记忆性错误，写卡时容易复述旧文。
- 我预判 Windows 扩展会话拿不到 idf.py、firmware-build 会 fail-open 降级；结果 integrator 经 venv 真编绿了（更严、更好）。环境事实别凭记忆猜，交给实际执行更准。

**下一次改进（写给下一包）**：
- nano 包 intake 第一件事：把 acceptance 条目对 taskpackage-required 的纯形态校一遍，别带描述键。
- firmware 包的 suiteGate：预算里直接留一轮 host ELF 冷构建实跑，别指望 verify 闸代跑。
- 「语义承重但机械门不绑」的观感类判分位（host 不可暴露、设备叠加层裁切等），启动卡 deviceOutcome 照实申报 userVisible=false + 理由，真机目检列独立 exitCriteria，别把车开进机械门的岔道。

**escalation theme（按 pod-events eventId 交叉引用）**：本包无 agent-escalation；唯一「人门」= SLSY-X3 真机目检（计划内），非异常升级。