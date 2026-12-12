# PROPOSAL · 261212-gov-review-w4-followups（W4 收尾两件：NVS 技能文档的 version 语义过时、追平通道一节的过闸写法补正）

> **状态：pending-design-review**
> **gov-flow**: direct-implementation
> **范围：只改两份普通治理文件的文字——`.claude/skills/kidpal-nvs-ops/SKILL.md` 里关于设备存储 `version` 键的描述，改成与已合并实现一致；`.claude/references/arch-change.md`「实现追平通道」一节里三处与合并闸实际要求不符或缺失的写法说明。不改任何脚本、闸、scope-map、settings，不改 `docs/contracts/**`，不改固件与云端代码。**

来源与依据：本批 `events.jsonl` 第 1 条（主线程立项）。第一件来自实现包 `261212-ws-protocol-version-pin` 的同步方案（`delivery/taskpackages/261212-ws-protocol-version-pin/docs-delta.md` 第 ④ 节表格最后一行），该方案把这份技能文档列为「治理面事项、另批处理」；第二件来自追平批 `261212-arch-review-ws-protocol-version-docs-sync` 第一次实际过合并闸时的实测。本文引用的行号与代码事实均为起草期在工作树 `C:/AI/KidPal-gov-w4`（基于本地 main `12439f9d`）实读所得。

名词说明：「实现包」是开发循环为一次实现工作建的任务包，家在 `delivery/taskpackages/<包编号>/`；「追平批」是指实现包合并之后，只把两份设计文档改成与实现一致的批次，流程写在 `.claude/references/arch-change.md` 的「实现追平通道」一节；「前置升级闸」是合并本地 main 之前必须通过的机械检查脚本 `.claude/scripts/pre-merge-escalation-gate.mjs`；「landing-manifest」是批记录里一个机读的围栏块，列出本批预计改动的文件；「direct-implementation」是治理面常规批的流程标记，写在批记录头部，合并闸凭它核对评审结论、评审钉点与改动范围；「NVS」是 ESP32 设备上的非易失存储分区。

## 1. 目标与非目标

### 目标

1. 读完 `kidpal-nvs-ops` 技能文档的人得到与现行固件一致的认识：websocket 协议版本是固件常量，设备存储里的 `version` 键被忽略；不再有人照这份文档去改存储里的 `version` 来「修」协议版本。
2. 下一个照「实现追平通道」一节做追平批的人，写出的批记录一次就能通过前置升级闸，不需要再靠被拦之后试错。

### 非目标

- 不改固件、不改 `ota.cc` 里仍会写入 `version` 键的代码（这是实现面，且 human 已裁定保留）。
- 不改前置升级闸与共享解析库的代码；本批只让文档迁就闸的现有行为。
- 不重写「实现追平通道」整节，也不改 `arch-change.md` 的其它节；其中「Track B 制品义务」一节写的「landing-manifest 一行一个目标路径」是旧落地流程的真实要求，那个流程仍然在用，不动。
- 不改 `gov-change.md`。它的轻量清单写法是对的；它同样没有写明状态行的带版本号形态，这一点记在 §7 供主线程知悉，不在本批处理。
- 债务条目 `ARQ-260906` 无需在本批结项：它已于 2026-12-12 结项并归档到 `docs/debt/tech/_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`（起草期确认该文件在场，frontmatter 的 `status` 为 `closed`）。本批只把技能文档里的指向改到这个归档路径。

## 2. 第一件：`kidpal-nvs-ops` 技能文档

### 2.1 已核对的事实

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
- 技能名 `kidpal-nvs-ops` 不变。其它四个技能文档（`kidpal-ecs-gateway`、`kidpal-flash-device`、`kidpal-idf-env`、`kidpal-live-smoke-debug`）用技能名链接到这份文档，技能名不变则链接不受影响。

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

- 两份文件都是普通治理文件，实施归属是 architect；scope-map 里 architect 的可写范围已包含 `.claude/skills/**` 与 `.claude/references/**`。本批没有保护面文件，主线程不需要代写任何文件。
- 作者与最终审者分离不变：architect 起草并实施，architect-reviewer 做设计审与真实改动审。
- 不涉及契约面：`docs/contracts/**` 零改动，本批也不改变任何端云数据格式的规定。不涉及架构面：`docs/architecture.md` 与 `docs/requirements.md` 零改动，架构文档的追平已由追平批 `261212-arch-review-ws-protocol-version-docs-sync` 完成。不涉及实现面：固件与云端代码零改动，本批没有需要转开发循环的工作。
- 机械强制层不动：`.claude/scripts/**`、`.claude/hooks/**`、scope-map、settings、verify-gates 零改动。
- 本批不触发条件加强：改的是两份说明文档，可用 git 回退，不触及核心合并逻辑或评审角色的权限。唯一需要 reviewer 留意的是 `arch-change.md` 属于流程权威文件，改错会误导后续批次，这由设计审与真实改动审覆盖。

## 5. 验收标准

以下各条在实施后的工作树里检查，命令与输出记入本文件的实施记录。

**第一件（技能文档）**

1. 全文不再出现旧语义的指引与名称：对下列字符串逐一检索，命中数均为 0——`Correct value = 1`、`flash it to i32`、`version_`、`patch_nvs_version`、`docs/debt/tech/ARQ-260906`（不带归档目录的旧路径）。
2. 出现新口径的说明：`kProtocolVersion` 至少出现一次；`ignoring stored websocket protocol version` 至少出现一次，且与 `websocket_protocol.cc` 里的日志文字逐字一致。
3. 债务条目指向归档路径 `_archive/2026/ARQ-260906-protocol-version-pinned-constant.md`，且该路径的文件在工作树里存在。
4. frontmatter 完好：文件第一行是 `---`，`name: kidpal-nvs-ops` 原样保留，`description` 字段在场；`node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-nvs-ops` 输出 clean（起草期基线：扫描 1 个文件、标记 0）。
5. §2.3 列出的保留内容仍在：CRC 公式那一行、页状态字误判教训一条、类型码对照一行，逐条检索命中。
6. 文档语言仍是英文；对改动行检索，不含中文句子。

**第二件（追平通道一节）**

7. 三处目标口径落地：该节含「ordinary」的 manifest 行形态说明、含「40 位」的钉点说明、含「数字.数字」或等价表述的状态行写法说明及一个示例状态行。
8. 示例可用：把文档里的 manifest 示例行与示例状态行取出来，用闸的解析逻辑实跑一次——示例 manifest 行经共享库的 `parseDirectImplementationProposal` 解析后错误列表为空；示例状态行与闸脚本里的状态行正则匹配。实跑命令与输出记入实施记录。
9. 该节之外的内容没有变化：`git diff main...HEAD -- .claude/references/arch-change.md` 的改动行全部位于「实现追平通道」一节内；「Track B 制品义务」一节里「一行一个 canonical 目标路径」一句原样保留。

**整批**

10. 实际改动只有 landing-manifest 列出的两个文件与本批目录内的文件。
11. `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check` 全部通过，与起草前一致；脚本本身零改动。

## 6. landing-manifest

```landing-manifest
.claude/skills/kidpal-nvs-ops/SKILL.md | architect | ordinary | 设备存储 version 键的描述改成与已合并实现一致
.claude/references/arch-change.md | architect | ordinary | 实现追平通道一节补正清单行形态、状态行写法与评审钉点写法
```

说明：本批目录 `delivery/review/261212-gov-review-w4-followups/` 属于证据，不列入清单。清单是预计范围，实际改动必须落在上述两个路径内；实施时如果发现需要改其它文件，先回评审说明理由，不自行扩大。

## 7. 范围外的发现（不在本批改动，提请 reviewer 与主线程知悉）

1. **`kidpal-live-smoke-debug` 技能文档有同款旧语义。** `.claude/skills/kidpal-live-smoke-debug/SKILL.md` 第 21 行仍写着「连上但无声或崩溃时，把存储里的 version 刷成 1（见 kidpal-nvs-ops）」。本批改完之后，这条指引会指向一份已经没有该修补步骤的文档。它是普通的治理文件，改法只有一行。按主线程给本批定的范围，清单没有列它。起草建议是把这个文件加入本批清单、随批改掉这一行；是否加入由设计审决定，加入前需先改本文件的清单。
2. **`kidpal-serial-monitor` 技能文档第 26 行**写着「`with version: 1`（不是 2，见 kidpal-nvs-ops）」。现行固件恒打印 1，这句话本身仍然成立，本批不建议改。
3. **`gov-change.md` 同样没有写明状态行的带版本号形态**（它的常规流程第 3 步只说「标 FROZEN」）。治理面常规批目前靠先例写对。本批不改它；如果希望两份流程文件说法一致，可另起小批。
4. **两个解析器对状态行的宽严不一致。** 共享库的 `isFrozen` 较宽（英文 `Status`、不带版本号都认），闸脚本的状态行识别较严（只认带版本号的中文形态）。变更索引用宽的那个推导是否已落地，闸用严的那个决定能否合并，所以可能出现「索引显示已落地、闸却拦住」的情况。这是既有现象，本批只让文档写明严格形态，不改代码。

## 8. 实施时注意

- 改 `kidpal-nvs-ops/SKILL.md` 时不要破坏 frontmatter：只改 `description` 的内容，`name` 行与首尾的 `---` 定界符不动；正文从标题行开始改。
- 改 `description` 时遵守 `.claude/rules/authoring-agents-skills.md`：只写何时使用、职责边界与路由信号，不把流程步骤写进去；非空白字符数不超过 320（起草期现值 293）。
- 两份文件的正文遵守 `.claude/rules/prompt-authoring.md`：权限、门与升级条件类的句子不删；同一约束只在一处写，另一处用指向。
- 散文用简体中文通顺句子（技能文档按其全文体例保持英文），并遵守 `AGENTS.md`「输出标准」里对黑话用字的禁令。
- 关于检查脚本，起草期查 `.claude/scripts/` 的结果如下，如实列出：
  - `node .claude/scripts/lint-descriptions.mjs --dir .claude/skills/kidpal-nvs-ops`：与技能文档相关，改完必跑。该脚本默认只扫 `.claude/agents`，不递归子目录，所以要用 `--dir` 指到具体的技能目录。
  - `node .claude/scripts/route-regression-check.mjs`：只读 `.claude/agents` 下的文件，本批不改那些文件，跑它只是确认基线未变。
  - `node .claude/scripts/pre-merge-escalation-gate.mjs --self-check`：确认闸本身未受影响。
  - `node .claude/scripts/settings-lint.mjs`：只检查 settings 族文件的权限规则，与这两份文档的内容无关，跑了也不会检查到它们。
  - 没有针对 `.claude/references/` 下文档内容的 lint 脚本，也没有检查技能文档内部链接的脚本；第二件的正确性靠验收标准第 7、8 条的人工核对与实跑。
- 在本文件追加实施记录时注意：不要单独成行地写「状态：」「结论：」后接通过或不通过的字样，也不要单独成行写评审钉点的字段名加冒号——合并闸会把这类行当作状态行、评审结论或钉点读进去。示例内容放在表格或句子里。

## 评审记录

（设计审与真实改动审由 architect-reviewer 自写。）
