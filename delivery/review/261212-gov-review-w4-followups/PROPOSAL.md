# PROPOSAL · 261212-gov-review-w4-followups（W4 收尾两件：技能文档的 version 旧语义、追平通道一节的过闸写法补正）

> **状态：FROZEN v1.0 · 2026-12-12**（主线程冻结：architect-reviewer 设计评审 GREEN、判档常规流程、无附加加强；冻结的是意图、边界、关键方案与验收标准，不冻结字节；评审记录见文末。）
> **gov-flow**: direct-implementation
> **范围：只改三份普通治理文件的文字——`.claude/skills/kidpal-nvs-ops/SKILL.md` 与 `.claude/skills/kidpal-live-smoke-debug/SKILL.md` 里关于设备存储 `version` 键的描述，改成与已合并实现一致；`.claude/references/arch-change.md`「实现追平通道」一节里三处与合并闸实际要求不符或缺失的写法说明。不改任何脚本、闸、scope-map、settings，不改 `docs/contracts/**`，不改固件与云端代码。**

来源与依据：本批 `events.jsonl` 第 1 条（主线程立项）。第一件来自实现包 `261212-ws-protocol-version-pin` 的同步方案（`delivery/taskpackages/261212-ws-protocol-version-pin/docs-delta.md` 第 ④ 节表格最后一行），该方案把 `kidpal-nvs-ops` 技能文档列为「治理面事项、另批处理」；起草时发现 `kidpal-live-smoke-debug` 技能文档有同一条过时指引，主线程决定同一处过时指引同批修掉（见 §2.4）。第二件来自追平批 `261212-arch-review-ws-protocol-version-docs-sync` 第一次实际过合并闸时的实测。本文引用的行号与代码事实均为起草期在工作树 `C:/AI/KidPal-gov-w4`（基于本地 main `12439f9d`）实读所得。

名词说明：「实现包」是开发循环为一次实现工作建的任务包，家在 `delivery/taskpackages/<包编号>/`；「追平批」是指实现包合并之后，只把两份设计文档改成与实现一致的批次，流程写在 `.claude/references/arch-change.md` 的「实现追平通道」一节；「前置升级闸」是合并本地 main 之前必须通过的机械检查脚本 `.claude/scripts/pre-merge-escalation-gate.mjs`；「landing-manifest」是批记录里一个机读的围栏块，列出本批预计改动的文件；「direct-implementation」是治理面常规批的流程标记，写在批记录头部，合并闸凭它核对评审结论、评审钉点与改动范围；「NVS」是 ESP32 设备上的非易失存储分区。

## 1. 目标与非目标

### 目标

1. 读完 `kidpal-nvs-ops` 技能文档的人得到与现行固件一致的认识：websocket 协议版本是固件常量，设备存储里的 `version` 键被忽略；不再有人照这份文档去改存储里的 `version` 来「修」协议版本。
2. `kidpal-live-smoke-debug` 技能文档排障表里同一条「把存储里的 version 刷成 1」的过时指引一并改掉，不留下一处照旧说法行事的地方。
3. 下一个照「实现追平通道」一节做追平批的人，写出的批记录一次就能通过前置升级闸，不需要再靠被拦之后试错。

### 非目标

- 不改固件、不改 `ota.cc` 里仍会写入 `version` 键的代码（这是实现面，且 human 已裁定保留）。
- 不改前置升级闸与共享解析库的代码；本批只让文档迁就闸的现有行为。
- 不重写「实现追平通道」整节，也不改 `arch-change.md` 的其它节；其中「Track B 制品义务」一节写的「landing-manifest 一行一个目标路径」是旧落地流程的真实要求，那个流程仍然在用，不动。
- 不改 `gov-change.md`。它的轻量清单写法是对的；它同样没有写明状态行的带版本号形态，这一点记在 §7 供主线程知悉，不在本批处理。
- 债务条目 `ARQ-260906` 无需在本批结项：它已于 2026-12-12 结项并归档到 `docs/debt/tech/_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`（起草期确认该文件在场，frontmatter 的 `status` 为 `closed`）。本批只把技能文档里的指向改到这个归档路径。

## 2. 第一件：两份技能文档里的 version 旧语义

### 2.1 已核对的事实（两份技能文档共用）

- 协议版本是固件常量：`firmware/main/protocols/websocket_protocol.h` 第 30 行 `static constexpr int kProtocolVersion = 1;`，原成员 `version_` 已不存在。
- 建连时仍读存储里的 `version`，但只用来决定是否告警：`websocket_protocol.cc` 第 107 至 111 行，存储值不是 0 也不是 1 时打一条告警，日志文字含 `ignoring stored websocket protocol version`；无论存储值是什么，都用常量 1 建连。建连日志（第 234 行）打印的版本号就是这个常量，`Protocol-Version` 请求头（第 129 行）与 hello 消息的 `version` 字段（第 269 行）也都引用它。
- 版本 2 和版本 3 的帧解析代码还在，但常量恒为 1，这两个分支在现行固件上走不到。
- 配网函数不再写 `version`：`firmware/main/provisioning/ws_provision.h` 第 21 行的签名是 `Provision(const std::string& url)`。
- `version` 键今后仍可能出现在存储里：`firmware/main/ota.cc` 第 165 至 180 行在收到激活应答时，仍把 `websocket` 段里的每个键逐个写进存储。

### 2.2 依赖旧语义的段落与目标口径

该文档共 33 行，用英文写成。下列五处依赖「存储里的 `version` 决定协议版本」这一旧语义，需要改写；改写后的语言与全文一致，仍用英文。

| 编号 | 位置 | 现在写的什么 | 目标口径 |
|---|---|---|---|
| A | 第 3 行，frontmatter 的 `description` | 把「websocket 命名空间的 version 语义」「读写 NVS 的 url/token/version」「诊断协议版本问题」列为适用场景 | 适用场景改为：读取或修补 NVS 里的 `url` 与 `token`；理解页与条目布局及页状态字的误判教训；解读日志里的「已忽略存储的协议版本」告警。只改 `description` 这一个字段，`name` 不动 |
| B | 第 22 至 23 行，「websocket namespace (the keys that matter)」 | 把 `version`（i32）与 `url`、`token` 并列为「重要的键」；并说以单字节类型写入的 `version` 读不出来，固件因此保持默认的 `version_=1` | 重要的键只有 `url` 与 `token`。`version` 键单独说明：存储里可能有它（旧配网写入，或固件升级激活应答仍会逐键写入），固件忽略它。`version_=1` 这个成员名已不存在，必须去掉。类型可读性的说明不再作为行为解释，至多保留一句事实：只有当存储里的 `version` 能按 i32 读出、且值不是 0 或 1 时，才会出现告警 |
| C | 第 25 至 30 行，「Protocol version semantics (direction-B)」整节 | 说建连时读存储的 `version` 并在非零时覆写；给出「正确值是 1，看到 `with version: 2` 就把存储刷成 1」的修补指引；末尾说该键「是否保留为可配键待定」，指向债务条目的旧路径 | 分三层写。第一层，现行行为：协议版本是固件常量 `kProtocolVersion = 1`，建连日志恒为 `with version: 1`；存储里的 `version` 被忽略，值不是 0 或 1 时只打一条告警，语音正常。第二层，排障方向：看到那条告警说明存储里留着一个无关紧要的 `version` 值，不需要修补存储；如果串口出现 `with version: 2` 或别的值，说明设备跑的是钉常量之前的旧固件，处置方向是升级固件，不是改存储。第三层，历史成因：保留「存储曾被误写成 2，设备按版本 2 的帧头去解服务端发来的裸 Opus，导致崩溃或全部语音被丢弃」这段事故记录，以及「方向 B 网关讲版本 1」的背景，作为把版本钉成常量的理由；写明版本 2、3 的帧解析代码保留但在现行固件上走不到。债务条目改为「已于 2026-12-12 由实现包 `261212-ws-protocol-version-pin` 清偿并结项」，路径写归档后的路径 |
| D | 第 33 行，「Patch recipe」 | 配方的对象是「只改 version 条目的 i32 值」，收尾是「确认值等于 1」；还指向一个仓外的临时脚本 `c:/tmp/patch_nvs_version.py` | 配方不再以 `version` 为对象，也不再出现「把值改成 1」的收尾。保留通用的修补步骤：读出现场数据，只改目标条目，重算该条目的 CRC，写回，再读一次确认改动已落盘。原配方只在一个 i32 单条目上验证过，而 `url` 与 `token` 是跨多个条目的字符串类型，文档不得暗示这套步骤已在字符串条目上验证过。仓外临时脚本不在版本控制内，去掉对它的引用；它提醒的页状态字问题，文档前文「FALSE-POSITIVE LESSON」一条已经写着 |

### 2.3 保留不动的内容

以下内容与协议版本无关，是读取和修补 `url`、`token` 时仍然用得上的操作知识，保持原样：

- 「Partition」一节（NVS 分区的偏移、大小、读取命令）。
- 「Page & entry layout」一节，含页状态字的误判教训、条目起始位置与大小、条目各字节的布局、命名空间声明条目、类型码对照（`0x14` 为 i32、`0x21` 为字符串、`0x01` 为单字节或命名空间）。其中类型码一行提到 `Settings::GetInt` 读的是 i32 类型，这是通用事实，保留。
- 条目 CRC 的自校准公式 `zlib.crc32(e[8:32], zlib.crc32(e[0:4], 0xFFFFFFFF))`。
- 「改完必须重新读取确认」的做法。
- 技能名 `kidpal-nvs-ops` 不变。其它五个技能文档（`kidpal-ecs-gateway`、`kidpal-flash-device`、`kidpal-idf-env`、`kidpal-live-smoke-debug`、`kidpal-serial-monitor`）用技能名链接到这份文档，技能名不变则链接不受影响。

### 2.4 `kidpal-live-smoke-debug` 技能文档里的同一条指引

起草期通读了该文件全文（37 行，以中文为主）。依赖「存储里的 `version` 决定协议版本」这一旧说法的只有第 21 行一处。

| 位置 | 现在写的什么 | 目标口径 |
|---|---|---|
| 第 21 行，排障表里「连上但全程无声、崩溃或 `payload_size invalid` 刷屏」一行 | 根因写成「串口出现 `with version: 2`，是存储里的协议版本错了」；处置写成「把存储刷成 i32 的 1（见 kidpal-nvs-ops）」 | 症状描述保留。根因与处置改为：这个症状是协议版本被钉成常量之前的事故，当时设备会按存储里的版本 2 去解帧；现行固件把协议版本钉成常量 1，存储里的 `version` 不再决定协议版本，也不会再引起这个症状。排障时看两件事：一是日志里有没有「已忽略存储的协议版本」的告警，有这条告警是无害的，语音正常；二是串口建连日志打印的版本号是不是 1，不是 1 说明设备跑的是钉常量之前的旧固件，处置方向是确认并升级固件，不是改存储。对 `kidpal-nvs-ops` 的链接保留，只作为查看存储分区布局的指引，不再指向修补步骤 |

以下位置保留不动，起草期已逐处核对：

- 第 3 行的 `description`：讲的是三个日志源如何对齐与排障表的用途，不含版本修补的说法，不需要改。
- 第 12 行日志源表格里的标记清单（含 `with version: N`）与第 16 行「好的一轮」里设备打印 `version:1` 的判定：现行固件建连时恒打印版本 1，这些标记与判定仍然成立。
- 第 37 行的关联技能链接。

## 3. 第二件：`arch-change.md`「实现追平通道」一节的过闸写法

### 3.1 已核对的事实

前置升级闸对带 direct-implementation 标记的批记录有三项核对，解析逻辑大部分在共享库 `.claude/scripts/lib/governance-gate-shared.mjs`，状态行的识别在闸脚本自身。

- **landing-manifest 的行形态**（共享库 `parseDirectImplementationProposal`）：围栏块标记必须恰为 `landing-manifest`；块内每个非空行按竖线切开，前三列依次是路径、实施归属、保护标记。实施归属只能是 `architect` 或 `main-thread`，保护标记只能是 `ordinary` 或 `protected`；第四列起不检查，可以写短理由。一行只写一个路径时，后两列为空，闸报「轻量 manifest 归属/保护标记非法」；因为合法行数为零，接着报「缺非空轻量 landing-manifest」；随后核对实际改动时再报「实际非证据 diff 出轻量 manifest」。这与追平批当时被拦的三条一致。
- **改动范围**：合并时取 `main...reviewedCommit` 的实际改动，去掉批目录内的文件后，每个文件都必须落在清单内（文件条目精确匹配，目录条目以斜杠结尾、按路径段前缀匹配）。清单里列了但最终没改的文件不报错。
- **FROZEN 状态行**（闸脚本 `readGovAnchors`，第 112 行）：正则要求行首（允许引用前缀）是 `**状态：FROZEN v`，后接「数字.数字」。也就是必须用中文的「状态」、带版本号，例如 `> **状态：FROZEN v1.0 · 2026-12-12`。只写 `FROZEN` 不带版本号，或用英文 `Status`，闸都判为未冻结，报「PROPOSAL Status 未标 FROZEN」。
- **gov-flow 标记**：全文恰有一行是 `> **gov-flow**: direct-implementation`，行内不能有别的内容；重复出现即报错。现行文档已经写对了这个形态，不需要改。
- **评审钉点**：评审结论行形如 `verdict: GREEN`，多行时以最后一行为准。评审钉点 `reviewedCommit` 与 `reviewedTree` 各占一行，值必须是 40 位小写哈希；`reviewedTree` 必须等于该提交对应的树对象；该提交必须是待合并分支的祖先；评审之后到待合并分支顶端之间，除批目录内的文件外不能再有改动。主线程在评审之后改状态行、跑变更索引，改的都是批目录内的文件，不影响钉点。

### 3.2 需要补正的三处

只改「实现追平通道」一节里与上述事实直接相关的句子。

| 编号 | 位置 | 现在写的什么 | 目标口径 |
|---|---|---|---|
| E | 「流程」第 2 步（第 49 行） | 「以及只含两份文档路径的 landing-manifest」 | 改为：批记录里有一个 landing-manifest 围栏块，每行写「路径、实施归属 `architect`、保护标记 `ordinary`」三列，可以再加一列短理由；只列本批要改的设计文档。补一句：行形态与治理面常规批相同，合并闸要求实际改动都落在清单内（指向 `gov-change.md` 的「轻量 scope 与机械凭据」一节，不复制解析细节） |
| F | 「流程」第 3 步末句（第 57 行） | 「结论行写 verdict，并各用一行写 reviewedCommit 与 reviewedTree」 | 在这句里补齐钉点的写法：两个值各是 40 位小写哈希，树哈希取该提交对应的树对象；评审之后只改批目录内的文件 |
| G | 「FROZEN 在这里的含义」一段的末句（第 60 行） | 「记号不换：合并闸按 `FROZEN` 字面识别状态行」 | 这句不准确。改为：记号不换，但状态行有固定写法——行首写 `**状态：FROZEN v` 加「数字.数字」的版本号，版本号后可以接日期与说明，并给出一个示例；只写 `FROZEN` 不带版本号、或用英文 `Status`，闸都不识别 |

文档中给出的 manifest 示例行与状态行示例，实施时要用闸的实际解析逻辑验证一次（见 §5），保证照示例写就能通过。

## 4. 保护边界

- 三份文件都是普通治理文件，实施归属是 architect；scope-map 里 architect 的可写范围已包含 `.claude/skills/**` 与 `.claude/references/**`。本批没有保护面文件，主线程不需要代写任何文件。
- 作者与最终审者分离不变：architect 起草并实施，architect-reviewer 做设计审与真实改动审。
- 不涉及契约面：`docs/contracts/**` 零改动，本批也不改变任何端云数据格式的规定。不涉及架构面：`docs/architecture.md` 与 `docs/requirements.md` 零改动，架构文档的追平已由追平批 `261212-arch-review-ws-protocol-version-docs-sync` 完成。不涉及实现面：固件与云端代码零改动，本批没有需要转开发循环的工作。
- 机械强制层不动：`.claude/scripts/**`、`.claude/hooks/**`、scope-map、settings、verify-gates 零改动。
- 本批不触发条件加强：改的是三份说明文档，可用 git 回退，不触及核心合并逻辑或评审角色的权限。唯一需要 reviewer 留意的是 `arch-change.md` 属于流程权威文件，改错会误导后续批次，这由设计审与真实改动审覆盖。

## 5. 验收标准

以下各条在实施后的工作树里检查，命令与输出记入本文件的实施记录。

**第一件（技能文档）**

1. 全文不再出现旧语义的指引与名称：对下列字符串逐一检索，命中数均为 0——`Correct value = 1`、`flash it to i32`、`version_`、`patch_nvs_version`、`docs/debt/tech/ARQ-260906`（不带归档目录的旧路径）。
2. 出现新口径的说明：`kProtocolVersion` 至少出现一次；`ignoring stored websocket protocol version` 至少出现一次，且与 `websocket_protocol.cc` 里的日志文字逐字一致。
3. 债务条目指向归档路径 `_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`，且该路径的文件在工作树里存在。
4. frontmatter 完好：文件第一行是 `---`，`name: kidpal-nvs-ops` 原样保留，`description` 字段在场；`node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-nvs-ops` 输出 clean（起草期基线：扫描 1 个文件、标记 0）。
5. §2.3 列出的保留内容仍在：CRC 公式那一行、页状态字误判教训一条、类型码对照一行，逐条检索命中。
6. 文档语言仍是英文；对改动行检索，不含中文句子。
7. `kidpal-live-smoke-debug` 技能文档：全文检索「刷成 i32」，命中数为 0；第 21 行一带按 §2.4 的口径写明存储里的 `version` 不再决定协议版本、出现「已忽略存储的协议版本」告警是无害的、版本号不是 1 时应确认并升级固件，并且仍保留指向 `kidpal-nvs-ops` 的链接。`git diff main...HEAD -- .claude/skills/kidpal-live-smoke-debug/SKILL.md` 的改动行只在第 21 行，`description`、第 12 行、第 16 行与第 37 行未改。`node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-live-smoke-debug` 的结果与起草期基线一致：扫描 1 个文件、标记 1 条告警（`description` 含流程箭头且超长，351 个字符）。这条告警在本批之前就有，本批不改 `description`，不要求清掉，只要求不新增。

**第二件（追平通道一节）**

8. 三处目标口径落地：该节含「ordinary」的 manifest 行形态说明、含「40 位」的钉点说明、含「数字.数字」或等价表述的状态行写法说明及一个示例状态行。
9. 示例可用：把文档里的 manifest 示例行与示例状态行取出来，用闸的解析逻辑实跑一次——示例 manifest 行经共享库的 `parseDirectImplementationProposal` 解析后错误列表为空；示例状态行与闸脚本里的状态行正则匹配。实跑命令与输出记入实施记录。
10. 该节之外的内容没有变化：`git diff main...HEAD -- .claude/references/arch-change.md` 的改动行全部位于「实现追平通道」一节内；「Track B 制品义务」一节里「一行一个 canonical 目标路径」一句原样保留。

**整批**

11. 实际改动只有 landing-manifest 列出的三个文件与本批目录内的文件。
12. `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` 全部通过，与起草前一致；脚本本身零改动。

## 6. landing-manifest

```landing-manifest
.claude/skills/kidpal-nvs-ops/SKILL.md | architect | ordinary | 设备存储 version 键的描述改成与已合并实现一致
.claude/skills/kidpal-live-smoke-debug/SKILL.md | architect | ordinary | 排障表第 21 行去掉「把存储里的 version 刷成 1」的过时处置
.claude/references/arch-change.md | architect | ordinary | 实现追平通道一节补正清单行形态、状态行写法与评审钉点写法
```

说明：本批目录 `delivery/review/261212-gov-review-w4-followups/` 属于证据，不列入清单。清单是预计范围，实际改动必须落在上述三个路径内；实施时如果发现需要改其它文件，先回评审说明理由，不自行扩大。

## 7. 范围外的发现（不在本批改动，提请 reviewer 与主线程知悉）

起草时发现的 `kidpal-live-smoke-debug` 技能文档第 21 行同款过时指引，已由主线程决定并入本批（见 §2.4 与清单），不再列在这里。以下是其余几条，本批都不动，留作后续去向：

1. **`kidpal-serial-monitor` 技能文档第 26 行**写着「`with version: 1`（不是 2，见 kidpal-nvs-ops）」。现行固件恒打印 1，这句话本身仍然成立，本批不建议改。
2. **`gov-change.md` 同样没有写明状态行的带版本号形态**（它的常规流程第 3 步只说「标 FROZEN」）。治理面常规批目前靠先例写对。另起小批处理，使两份流程文件说法一致。
3. **两个解析器对状态行的宽严不一致。** 共享库的 `isFrozen` 较宽（英文 `Status`、不带版本号都认），闸脚本的状态行识别较严（只认带版本号的中文形态）。变更索引用宽的那个推导是否已落地，闸用严的那个决定能否合并，所以可能出现「索引显示已落地、闸却拦住」的情况。这是既有现象，本批只让文档写明严格形态，不改代码。

## 8. 实施时注意

- 改 `kidpal-nvs-ops/SKILL.md` 时不要破坏 frontmatter：只改 `description` 的内容，`name` 行与首尾的 `---` 定界符不动；正文从标题行开始改。
- 改 `description` 时遵守 `.claude/rules/authoring-agents-skills.md`：只写何时使用、职责边界与路由信号，不把流程步骤写进去；非空白字符数不超过 320（起草期现值 293）。
- 改 `kidpal-live-smoke-debug/SKILL.md` 时只动第 21 行一条；frontmatter（含 `description`）不改。该文件以中文为主，改写后的语言与所在那一行保持一致。
- 三份文件的正文遵守 `.claude/rules/prompt-authoring.md`：权限、门与升级条件类的句子不删；同一约束只在一处写，另一处用指向。
- 散文用简体中文通顺句子（`kidpal-nvs-ops` 按其全文体例保持英文），并遵守 `AGENTS.md`「输出标准」里对黑话用字的禁令。
- 关于检查脚本，起草期查 `.claude/scripts/` 的结果如下，如实列出：
  - `node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-nvs-ops`：与技能文档相关，改完必跑。该脚本默认只扫 `.claude/agents`，不递归子目录，所以要用 `--dir` 指到具体的技能目录。
  - `node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-live-smoke-debug`：改完跑一次，确认结果与基线相同。该文件的 `description` 不需要改，所以那条既有告警（含流程箭头、超长）会一直在；只要求不新增告警。
  - `node .claude/scripts/route-regression-check.mjs`：只读 `.claude/agents` 下的文件，本批不改那些文件，跑它只是确认基线未变。
  - `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check`：确认闸本身未受影响。
  - `node .claude/scripts/settings-lint.mjs`：只检查 settings 族文件的权限规则，与这三份文档的内容无关，跑了也不会检查到它们。
  - 没有针对 `.claude/references/` 下文档内容的 lint 脚本，也没有检查技能文档内部链接的脚本；第二件的正确性靠验收标准第 8、9 条的人工核对与实跑。
- 在本文件追加实施记录时注意：不要单独成行地写「状态：」「结论：」后接通过或不通过的字样，也不要单独成行写评审钉点的字段名加冒号——合并闸会把这类行当作状态行、评审结论或钉点读进去。示例内容放在表格或句子里。

## 实施记录（实施期追加）

实施日期 2026-12-12，工作树 `C:/AI/KidPal-gov-w4`，分支 `gov/261212-gov-review-w4-followups`。本节由 architect 在实施期追加，放在评审记录之前；评审记录一节没有改动。

实现提交是 `735117e132c06986c442b7418cdce7054deee4cb`，只包含清单列出的三个文件。本节，以及 §2.3 与 §7 的两处笔误修正，另作一次只动本文件的提交（本文件在批目录内，属于证据）。

### 三份文件的改动摘要

| 文件 | 改了什么 |
|---|---|
| `.claude/skills/kidpal-nvs-ops/SKILL.md`（9 行新增、9 行删除） | 只改了 `description` 字段、命名空间一节、协议版本一节与修补配方一段。`description` 的适用场景改为读写 NVS 条目（websocket 的 url 与 token）、页状态字误判教训、解读「已忽略存储的协议版本」告警。协议版本一节按 §2.2 C 的三层写成五条：固件常量与建连日志、告警的条件、排障方向、钉成常量的历史成因、债务条目已清偿并指向归档路径。修补配方不再以 `version` 为对象，去掉仓外临时脚本的引用，并写明该步骤只在一个 i32 单条目上验证过 |
| `.claude/skills/kidpal-live-smoke-debug/SKILL.md`（1 行新增、1 行删除） | 只改第 21 行：症状描述保留，根因与处置改为「钉常量之前的事故；现行固件下存储里的 `version` 不再决定协议版本；告警无害；版本号不是 1 时先核对固件版本，再确认并升级固件」，对 `kidpal-nvs-ops` 的链接保留为查看存储分区布局的指引 |
| `.claude/references/arch-change.md`（3 行改动） | 只改「实现追平通道」一节的第 49、57、60 三行：清单行形态与一个示例行、评审钉点的写法、状态行的带版本号形态与一个示例状态行 |

### 设计评审两条建议项的采纳

- **建议项一（已采纳）**：两份技能文档里「建连日志的版本号不是 1」的处置，统一写成「通常说明设备跑的不是当前这版固件（多为钉常量之前的旧固件）；先核对固件版本，再确认并升级固件」。与冻结设计 §2.2 C、§2.4 的表述相比，只是把「非 1 就是旧固件」的确定程度放软，并把处置统一为「确认并升级固件」；排障方向（不改存储）没有变。
- **建议项二（已采纳）**：§2.3 的技能计数由「四个」改为「五个」，补列 `kidpal-serial-monitor`；§7 的编号由 1、3、4 重排为 1、2、3。两处都只改计数与编号，方案内容没有变。

### 验收标准逐条自测

以下命令都在实施提交之后的工作树里实跑。

| 条 | 检查内容 | 实际结果 |
|---|---|---|
| 1 | 在 `kidpal-nvs-ops` 里检索五个旧字符串 | `Correct value = 1`、`flash it to i32`、`version_`、`patch_nvs_version`、`docs/debt/tech/ARQ-260906` 命中数依次为 0、0、0、0、0 |
| 2 | 新口径的说明 | `kProtocolVersion` 命中 1 次；`ignoring stored websocket protocol version` 在技能文档里命中 2 次，在 `firmware/main/protocols/websocket_protocol.cc` 里命中 1 次，文字逐字相同 |
| 3 | 债务条目的归档路径 | 技能文档含 `_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`；该文件在工作树里存在 |
| 4 | `kidpal-nvs-ops` 的 frontmatter 与说明文字检查 | 文件第一行是 `---`，`name: kidpal-nvs-ops` 在第 2 行，`description` 字段 1 个；`lint-descriptions` 输出 `scanned 1, exempt 0, excluded 0 (architect.md), flagged 0` 与 `✓ clean`；`description` 非空白字符 294 个（上限 320） |
| 5 | 保留内容 | CRC 公式一行、`FALSE-POSITIVE LESSON` 一条、类型码对照一行，命中数依次为 1、1、1 |
| 6 | `kidpal-nvs-ops` 改动行的语言 | 新增的 9 行里含中文字符的行数为 0。第一次用 `grep -P` 检索时在本机环境下报「只支持单字节与 UTF-8 locale」，没有得出结论，改用 node 脚本逐行判断后得到上述结果 |
| 7 | `kidpal-live-smoke-debug` | 「刷成 i32」命中 0 次；「确认并升级固件」、告警的日志文字、「已忽略存储的协议版本」、指向 `kidpal-nvs-ops` 的链接都在；该文件的改动只有第 21 行一处（差异块的行号范围是 `-21 +21`）；`lint-descriptions` 输出 `scanned 1, exempt 0, excluded 0 (architect.md), flagged 1`，告警内容仍是 `workflow-chain arrow (→/->); over-length (351 chars > 320)`，与起草期基线相同，没有新增 |
| 8 | 追平通道一节的三处说明 | 该节在第 31 至 84 行；「路径 \| architect \| ordinary」「40 位小写 SHA」「数字.数字」三段文字都在；示例状态行是 `> **状态：FROZEN v1.0 · 2026-12-12` |
| 9 | 用闸的解析逻辑实跑文档里的示例 | 见下方的实跑输出：示例清单行解析后错误列表为空；示例状态行与闸脚本里的状态行正则匹配。三个反例（只写 `FROZEN`、英文 `Status` 形态、不带版本号的中文形态）都不匹配，说明这条检查有判别力 |
| 10 | `arch-change.md` 的改动范围 | 相对 `12439f9d` 的差异块只有三处，行号范围是 `-49 +49`、`-57 +57`、`-60 +60`，都在「实现追平通道」一节（第 31 至 84 行）内；「一行一个 canonical 目标路径」一句命中 1 次，原样保留 |
| 11 | 实际改动范围 | `git diff --name-only main...HEAD` 列出五个文件：清单里的三个，加上本批目录里的 `PROPOSAL.md` 与 `events.jsonl`（都属于证据） |
| 12 | 闸自检 | `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` 输出两组：`changeid-prefix` 4 条全过，`pre-merge-escalation-gate` 132 条全过，退出码 0；脚本本身零改动 |

第 9 条的实跑方式：用 node 从 `arch-change.md` 里取出示例清单行与示例状态行，从闸脚本源码里取出状态行正则原文，再把示例清单行拼进一个最小的批记录，调用共享库的 `parseDirectImplementationProposal`。输出如下。

```text
{"manifestLine":"docs/architecture.md | architect | ordinary | 本批只改架构文档","statusLine":"> **状态：FROZEN v1.0 · 2026-12-12","errors":[],"scopeSize":1,"statusRegexSource":"/^[>\\s]*\\*\\*状态：FROZEN v\\d+\\.\\d+/m","statusMatches":true}
negative controls: [["FROZEN",false],["**Status: FROZEN v1.0**",false],["**状态：FROZEN · 2026-12-12**",false]]
```

另外跑了一次 `node .claude/scripts/route-regression-check.mjs`，输出 `52 ok, 0 fail`，退出码 0，与基线一致。

### 合并闸对本批的当前结果

实施提交之后运行 `node .claude/scripts/pre-merge-escalation-gate.mjs 261212-gov-review-w4-followups --source-ref HEAD`，退出码 1，输出如下。

```text
[pre-merge-escalation-gate] BLOCK (changeId=261212-gov-review-w4-followups, kind=gov):
  - direct-implementation：最后一组 reviewedCommit/reviewedTree 不在场
  - direct-implementation：Git 合并范围重算失败（fail-closed）
  → 升级 human，不得自动 merge。
```

这时真实改动审还没有做，评审钉点尚未产生，所以被拦是预期结果。第二条理由是第一条的连带结果：闸的代码在评审钉点缺失时不去做合并范围的计算，直接按失败处理（`collectDirectImplementationGate` 里，钉点为空时合并范围记为空，随后报这条理由）。清单行形态、状态行与评审结论这三项没有出现在拦截理由里。等真实改动审写下最后一条评审结论与两个钉点之后，再跑一次才能看到完整结果。

## 评审记录

（设计审与真实改动审由 architect-reviewer 自写。）

**architect-reviewer · 设计审 · 2026-12-12**（本轮只做设计审，四查与判档；不写实现钉点）

#### ① 意图保真

逐条亲核代码事实与来源同步方案，三件事的目标口径均忠实，未发现夹带与三件事无关的改动（landing-manifest 仅列三份目标文件）。
- 常量：`firmware/main/protocols/websocket_protocol.h:30` 为 `static constexpr int kProtocolVersion = 1;`，原成员 `version_` 已不存在。
- 告警分支：`websocket_protocol.cc:107-111` 读存储 `version`，仅当值非 0 且非常量时打 `ignoring stored websocket protocol version %d; pinned to %d`（:109-110），与 §2.1、§2.2 B「至多保留一句事实：能按 i32 读出且值非 0/1 才告警」一致（u8 写入→`GetInt` 得 0→不告警，代码相符）。
- 建连日志 `:234` 打印 `kProtocolVersion`；`Protocol-Version` 头 `:129`、hello `version` 字段 `:269` 均引用常量。
- 配网签名 `ws_provision.h:21` 为 `Provision(const std::string& url)`，不再带 version 形参。
- `ota.cc:165-180` 仍逐键写 websocket 段（含 version），与「存储里仍可能出现 version 键」相符。
- 债务条目：`docs/debt/tech/_archive/2026/ARQ-260906-protocol-version-pinned-constant.md` 在场，frontmatter `status: closed`，旧路径不存在。
- 来源：`docs-delta.md` 第 ④ 节表格最后一行把 `kidpal-nvs-ops` 列为「治理面事项、本批零写权」，与 §1/§2 一致；第三份 `kidpal-live-smoke-debug` 第 21 行确为同一过时指引，主线程并入记录在 events 第 3 条。
- 「现在写的什么」与实读一致：`kidpal-nvs-ops:22-23/25-30/33`、`kidpal-live-smoke-debug:21`、`arch-change.md:49/57/60`。

关于「串口 `with version` 非 1 → 设备跑的是钉常量之前的旧固件」这句推断：核对 git 历史，钉常量前的 `websocket_protocol.cc` 从存储读 version、非零时覆写 `version_`，建连日志打印 `version_`（提交 a88c61a6 的版本实证）；现行固件 `:234` 恒打印常量 1。故「非 1 ⟹ 非当前固件」在现行代码上逻辑成立，排障方向（不改存储、看版本号）正确。唯一保留见 ④ 的建议项一。

#### ② 纪律合规

通过。
- `.claude/rules/prompt-authoring.md` 三原则与修剪硬边界：本批改的是事实与排障指引，不含权限、门、升级条件类句子，不存在误删保全语义；同一约束单点——「实现追平通道」节新增的清单说明以指针指向 `gov-change.md`「轻量 scope 与机械凭据」，不复制解析细节，符合「引用不复制」。
- `authoring-agents-skills.md`：`kidpal-nvs-ops` description 现值非空白 293 字符（起草期实跑核定，与 §8 一致），上限 320；`lint-descriptions.mjs --dir` 两份基线为 nvs-ops clean、live-smoke 1 条既有告警（351 字符超长 + 流程箭头），与 §5 第 7、13 条与 §8 所述一致。§8 明确「只动 description、name 不动、逐字段隔离」，description 写的是何时使用，不概括 workflow。
- 语言一致：§2.2 标示 nvs-ops 全文英文、改写仍英文；live-smoke 第 21 行中文、改写保持中文；§5 第 6、7 条据此可查。
- `arch-change.md` 边界：目标 E/F/G 仅对应「实现追平通道」节第 49、57、60 行三句；「Track B 制品义务」节第 92 行「一行一个 canonical 目标路径」（旧 Track B 的真实要求）保留不动，与 §3 非目标与 §5 第 10 条一致。

#### ③ 撞车复核

通过。逐条核对闸与共享库实际行为，PROPOSAL §3.1 的事实陈述可验：
- manifest 行形态（`governance-gate-shared.mjs` 的 `parseDirectImplementationProposal`，:193-206）：前三列为路径、归属、保护标记，归属只认 `architect`/`main-thread`、保护只认 `ordinary`/`protected`（:200-201），第四列起不校验；单路径行报「轻量 manifest 归属/保护标记非法」并连带「缺非空轻量 landing-manifest」（:206），实际改动核对时闸再报「实际非证据 diff 出轻量 manifest」（`pre-merge-escalation-gate.mjs:200`）。与 §3.1 首条、§3.2 E 一致。
- FROZEN 状态行（`pre-merge-escalation-gate.mjs:112`）正则要求行首（容 `>`）写加粗的「状态」、冒号、`FROZEN v` 加「数字.数字」；不带版本号或英文 `Status` 均不识别。与 §3.1、§3.2 G 一致；亦与 §7 第 4 条「共享库 isFrozen 较宽、闸较严」的分叉判读一致。
- gov-flow 标记（`DIRECT_FLOW_RE` :148）恰一行；钉点（`REVIEWED_PIN_RE` :149 + `SHA40_RE` :150）各一行 40 位小写；verdict 后出者胜（:163-168）。均与 §3.1 相符。
- 与参考批对照：追平批 `261212-arch-review-ws-protocol-version-docs-sync` 的 PROPOSAL 实际采用「状态」加粗接「FROZEN v1.0 · 2026-12-12」的状态行、四列 manifest、reviewedCommit/reviewedTree 钉点，正是 E/F/G 要补记的实过闸形态。
- 跨文件单一源：追平通道的清单与状态行写法在其他消费者（`commands/arch-change.md` 第 15 步、`architect-operating-model.md:69/120`、`gov-change.md` 轻量 scope 节、`change-intake.md` 等）只作指针，无同形副本，故只改 `arch-change.md` 一处即可，无新增矛盾。
- 范围外保留项：`kidpal-serial-monitor:26`「with version: 1（NOT 2 — see kidpal-nvs-ops）」在现行固件仍成立，整批不改技能名、链接不受影响，保留合理；§7 第 4 条的宽/严解析器分叉属实（`isFrozen` 对 `pre-merge-escalation-gate.mjs:112`），本批只文档化严格形态、不改代码，与「不改闸」边界一致。

#### ④ 牵连面完整

通过，附两条建议项（非必改）。
- 消费方：`kidpal-nvs-ops` 被五个技能按技能名链接（ecs-gateway、flash-device、idf-env、live-smoke-debug、serial-monitor），name 不变则链接不受影响；`arch-change.md` 追平节被 `commands/arch-change.md` 与 architect-operating-model、gov-change、change-intake、requirement-change 等以节名指针消费，正文改写不破指针。
- 验收可查性与判别力：§5 第 9 条要求用闸的解析逻辑实跑文档示例行——示例 manifest 行经 `parseDirectImplementationProposal` 解析、示例状态行对闸状态行正则，能挡住「示例写错但看着对」：非法行会在 `governance-gate-shared.mjs:200-201` 报错，错误状态行不匹配 `pre-merge-escalation-gate.mjs:112`。§5 第 11、12 条把实际 diff 限在三文件并复核闸 self-check 未变，闭环充分。
- 建议项一：「with version 非 1 ⟹ 钉常量之前的旧固件」在现行代码上成立，但把「非 1」绝对等同于「钉常量之前的旧固件」，在未来协议合法升版（`kProtocolVersion` 改为 2）时会失真——届时现行固件也会打印 2。建议在 `kidpal-nvs-ops` 第二层与 live-smoke 第 21 行统一软化为「不是 1 通常说明设备跑的不是当前钉常量的这版固件（多为钉常量之前的旧固件）；先核对固件版本再定升级」，并把 nvs-ops 的「处置方向是升级固件」补成「确认并升级固件」，与 live-smoke 的「确认并升级」措辞统一。此项不阻断设计审。
- 建议项二：§7 编号从 1 跳到 3、4（原第 2 条为并入本批的 live-smoke 项），建议顺次重排为 1、2、3；§2.3 提到「其它四个技能文档」链接本文件，实为五个（漏列 `kidpal-serial-monitor`，虽已在 §7 单列且改名无碍），可补正表述。

#### 判档

常规流程（direct-implementation），不需条件加强。事实依据：
- 三份均为 ordinary 治理文件；实读 scope-map，architect 的 allow 已含 `.claude/skills/**`、`.claude/references/**`，目标三文件不在 deny，无 protection 面；无脚本、闸、scope-map、settings、agent 定义、契约或固件改动，manifest 与实际范围相符。
- 唯一语义敏感面是流程权威文件 `arch-change.md`，但改动是向闸的既有行为看齐、doc-only、可 git 回退，且 §5 第 9、12 条要求实跑解析逻辑与闸 self-check 未变，真实风险被验收覆盖，未达「核心合并保护逻辑 / 权限 / 高影响难回滚」的加强门槛。
- 范围从两份扩到三份：第三份同为 ordinary 技能文件、同作者同 scope，不改变判档；events 第 3 条已如实记录「立项前应全库检索同类过时指引」的摩擦，以实时事件流沉淀即可，不构成需独立 retro 的事故或明显偏离。
- 作者≠最终审者、契约/权限边界、机械合并检查均保留；方向清晰（events 第 2 条收敛度判断），不进 Track A 段；本次非评审争议，无需新鲜 reviewer。

verdict: GREEN

（本轮为设计审，未写 reviewedCommit/reviewedTree 钉点；实施后由真实改动审按最后一组钉点收口。）

#### 实现评审（architect-reviewer · 2026-12-12，真实改动审）

被审对象 = 实现提交 735117e132c06986c442b7418cdce7054deee4cb（`git show 735117e1`）。其后 2bdba3b7 只改本批 `PROPOSAL.md`（实施记录与两处笔误修正）、15fdc046 只追加 `events.jsonl`，均在批目录内属证据尾；已核 `git diff --stat 735117e1 -- <三份目标文件>` 为空，三份目标文件自实现提交后未再变。

**（1）意图保真——逐条兑现 FROZEN 设计，无夹带。**
- `kidpal-nvs-ops`：`description` 改为读取或修补 url/token、页状态字误判教训、解读「已忽略存储的协议版本」告警（§2.2 A）；命名空间一节把 version 单列为「可能存在、固件忽略」并去掉 `version_=1`（§2.2 B）；协议版本一节按三层写成五条，含常量与建连日志、告警条件、排障方向、钉成常量的历史成因、v2/v3 分支保留不可达、债务已清偿并指向归档（§2.2 C）；修补配方不再以 version 为对象、去掉仓外临时脚本引用、写明只在 i32 单条目上验证过（§2.2 D）。
- `kidpal-live-smoke-debug`：只第 21 行一处改动（§2.4），且与 nvs-ops 统一为「先核对固件版本，再确认并升级固件」。
- `arch-change.md`：只第 49、57、60 三句（§3.2 E/F/G），未动「Track B 制品义务」节。
- 设计评审的两条建议项均已采纳：建议项一（软化「非 1 ⟹ 钉常量之前的旧固件」并把处置统一为「确认并升级」）落到两份技能；建议项二（§2.3 技能计数由四个改五个、§7 编号重排为 1、2、3）在 2bdba3b7 落实。

**（2）scope——落在 landing-manifest 三行之内。** `git diff --name-only main...735117e1` 的非证据改动恰为清单三份目标文件；另有 `PROPOSAL.md` 与 `events.jsonl`，均在本批目录内、由 `isEvidenceTailPath` 识别为证据尾。实际非证据 diff ⊆ 三行清单，无出界。

**（3）忠实——新文字的事实陈述与代码一致。**
- 常量名与位置：`static constexpr int kProtocolVersion = 1;` 在 `firmware/main/protocols/websocket_protocol.h:30`；建连日志恒打印 `with version: 1`（`:234`）；`Protocol-Version` 请求头（`:129`）与 hello 的 version 字段（`:269`）引用同一常量。
- 告警文字 `ignoring stored websocket protocol version` 与 `websocket_protocol.cc:109` 逐字一致；告警条件「`GetInt` 返回非 0 且非 1」与 `:107-111` 一致；「u8 写入不可读则不告警」与 `nvs_get_i32` 只读 0x14 一致。
- 债务归档路径 `docs/debt/tech/_archive/2026/ARQ-260906-protocol-version-pinned-constant.md` 在场，`status: closed`、`closedBy: 261212-ws-protocol-version-pin`。
- 历史成因（配网曾写 2、按 v2 头解裸 opus、崩溃或丢音、v2/v3 分支保留且不可达）与代码注释及 `:148` 的 `WS v2 frame payload_size invalid` 一致。
- 「OTA 激活应答仍逐键写出」与 `ota.cc:165-180` 逐键写 websocket 段一致。
关于历史背景的概括化：可接受，且比原文更准确。冻结设计 §2.2 C 第三层要求保留的是事故记录、方向 B 网关讲版本 1 的背景、v2/v3 不可达、债务已清偿，这些都在；被去掉的「官方 xiaozhi 服务端 0.9.6」只是具体服务端版本号（易随版本漂移），被去掉的「OTA 应答不含 version 字段」在 `ota.cc:165-180` 逐键写出面前已过时甚至误导，新文改成「OTA 激活应答仍逐键写出」才是准确表述。这不是信息丢失，是纠偏。

**（4）消费方与判别力——自测如实，我亲跑以下诸项均与作者报告一致。**
- `lint-descriptions.mjs --dir`：nvs-ops 输出 `scanned 1, flagged 0 / clean`；live-smoke 输出 `flagged 1`（`workflow-chain arrow (→/->)` + `over-length (351 chars > 320)`），与基线相同、无新增。
- 示例行实跑：从 `arch-change.md` 取示例清单行 `docs/architecture.md | architect | ordinary | 本批只改架构文档` 拼入最小批记录，`parseDirectImplementationProposal` 得 errors=[]、scope 一条；取示例状态行（行内代码）对闸状态行正则匹配为真。我另加反例——只写路径、去掉归属与保护列——得到「轻量 manifest 归属/保护标记非法」与「缺非空轻量 landing-manifest」，证明该检查有判别力；英文 Status 反例不匹配状态行正则。
- 闸自检：`pre-merge-escalation-gate.mjs --self-check` 输出 `pre-merge-escalation-gate` 132/132、`changeid-prefix` 4/4，退出码 0，脚本零改动。
- 条目级：五条旧字符串命中均为 0；`刷成 i32` 命中 0；`live-smoke` 差异块仅 `-21 +21` 一处；`arch-change` 差异块仅 `-49`/`-57`/`-60` 三处、且「Track B 制品义务」节第 92 行「一行一个 canonical 目标路径」原样保留。
- frontmatter 完好：`kidpal-nvs-ops` 首行 `---`、`name: kidpal-nvs-ops` 在场、`description` 单字段、非空白 294 字符（≤320）；语言一致——nvs-ops 全文零中文字符，live-smoke 该行为中文。

**（5）以下为最后一组评审钉点与结论。**

reviewedCommit: 735117e132c06986c442b7418cdce7054deee4cb
reviewedTree: de906aea5a615e838a66f8c7eff362a7a5a01b61

verdict: GREEN
