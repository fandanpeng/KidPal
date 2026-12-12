/*
 * Frozen acceptance tests — TaskPackage 261212-ws-protocol-version-pin
 * (subsystem: firmware/main/protocols·websocket_protocol + firmware/main/provisioning·
 * ws_provision + firmware host 验收; rigor=lite, riskTier=low, sourceType=maintenance).
 *
 * Story（taskpackage.json）: 让设备与云端之间的语音帧格式不再取决于设备存储里一个可能
 * 被写错的数字——固件把协议版本固定为 1，存储里存了别的值时给出告警并照常工作，一次
 * 误写不再让设备无声。
 *
 * 语义权威 = plan.md §2「设计」/ §4「验收断言」与 taskpackage acceptance[] WPV-A1..A5。
 * 债务条目 = docs/debt/tech/ARQ-260906-protocol-version-pinned-constant.md。
 * 方案 = 写死为 1 并加告警、删配网函数 version 形参、ota.cc 与 v2/v3 旧分支保留、不设
 * 真机轮（human 2026-12-12 裁定）。
 *
 * ===========================================================================
 * 断言形态说明（为何是源码结构扫描，不是行为断言）
 *   firmware/main/protocols/websocket_protocol.cc 依赖 FreeRTOS / esp_log / esp_heap_caps
 *   / cJSON / 板级 Network，不可在 host 上编译（plan §4 明示）。本文件因此在 host runner
 *   上对「真实工作树源码」做结构断言（读盘、非编入被测 TU），照 boot_auto_connect.
 *   acceptance.c 的 kac_* 扫描助手与 TEST_CASE/coverage 风格写就。
 *
 * 契约条目 ↔ 断言强度申报（冻结件头注落点）:
 *   - WPV-A1（头文件钉具名常量、退役 int 成员）→ 承载 = scan header 两 needle；
 *     性质档 = 源锚（机制级：常量在世的唯一可机判形态）。
 *   - WPV-A2（OpenAudioChannel 覆写已删 + 非 1 已忽略告警）→ 承载 = OpenAudioChannel
 *     函数区（签名 → GetHelloMessage）内「读存储 version 保留」+「零覆写形态」+「告警
 *     日志标记 ESP_LOGW」+「无赋值」三向；性质档 = 源锚代理（函数区切片，等价假设：覆写
 *     语义只能以「读到的 version 赋回协议版本成员」形态出现——该假设显式化于此）。
 *   - WPV-A3（Protocol-Version 请求头与 hello version 字段引用 kProtocolVersion）→
 *     承载 = 两处语句切片各含常量名；性质档 = 源锚代理（语句切片，等价假设：语句以
 *     `;` 结束、单语句内引用常量即视作「用常量」）。
 *   - WPV-A4（写入面 SetInt("version") 已删）→ 承载 = ws_provision.cc 全文零命中；
 *     性质档 = 机制级。
 *   - WPV-A5（扫描器自检防假绿）→ 承载 = 已知文件可读 + 不存在串零命中；性质档 =
 *     套件自检（非逐 AC 变异对象，kind:structural）。
 *   弱于契约处: 本包为纯结构收敛（wire 形状零变化，crossEnd exempt），A2 的「告警内容
 *   说明该值已被忽略」以 ESP_LOGW 标记承载、不钉具体文案（文案属实现自由，plan §2.1
 *   仅要求「打一条告警日志」）；A3 不钉 std::to_string 形态，只钉语句切片含常量名。
 *
 * 扫描 root 注入纪律（evidence 类扫描的 root 注入纪律）：root 由本文件自持 cwd 候选探测
 * （kac_locate_root，探 firmware/main/CMakeLists.txt），禁依赖调用点 cwd；运行约定见
 * 文件尾 Run protocol。test 目录排除——本冻结文件自身住 test 目录，其注释合法提及
 * needle，不进扫描（本文件只扫 protocols/ provisioning/ 两处实现面）。
 *
 * fixture 自含性声明: 断言集合只依赖三件真实工作树源文件 + 仓根可定位（无外部资产 /
 * 无时间真值 / 无环境前提，除「从仓根或 host_app 目录执行」一条路径前提）。host/真机
 * 近似: 无——本件不依赖被测实现编译，纯读盘。
 *
 * 设备结果标记: 本件**刻意不写** `device-outcome:` / `host-uncompilable-path:` 标记——
 * websocket_protocol.cc 不在 .claude/verify-gates.json 的 deviceOutcomeGate.
 * hostUncompilablePaths 登记集内，写标记会被合并闸判红（plan §4 末段）。本包不设真机轮。
 *
 * 变异敏感性映射（builder 用 A1–A4 做变异取证；编辑后对应断言必须转红）:
 *   - A1: 把头文件 A1 段还原为 `int version_ = 1;` → `kProtocolVersion = 1` 消失 → 红。
 *   - A2: 把 websocket_protocol.cc:103-106 的覆写（读存储 version 后赋回 version_）
 *         恢复回去 → 区内 `version_ = version` 命中 → 红。
 *   - A3: 把 SetHeader("Protocol-Version", ...) 或 hello version 字段改回 version_ /
 *         字面量 → 语句切片不含 kProtocolVersion → 红。
 *   - A4: 把 SetInt("version") 写回 ws_provision.cc → 红。
 *
 * RED baseline 判读口径（冻结相位，builder 未动工）:
 *   - WPV-A1..A4 各自因「行为缺失」而红：常量未落（A1/A3）、覆写与告警未改（A2）、
 *     写入面未删（A4）。
 *   - WPV-A5 绿（扫描器自检，设计态即绿）。
 *   - 红因全部 = 本 story 缺失的真实行为，不是环境/依赖/测试错误。
 *   - builder wiring: 本件登记进 host_app/main/CMakeLists.txt 的 HOST_ACCEPTANCE_SRCS
 *     （置于 host_infra_smoke 之前）后随 host runner 全量执行——这是 builder FIRST ACTION，
 *     登记前 host 套件不含本件（预期，非遗漏）。
 *
 * Run protocol（HOST_TEST_CONVENTIONS.md [C4.4]）:
 *   1) 红基线通道 1（独立 gcc，无被测实现链接）:
 *        bash firmware/main/test/acceptance/red-baseline/wpv_red_wrapper.sh
 *        wrapper 编译本文件 + runner.c（复用同目录 unity.h stub），从仓根 cwd 运行；
 *        exit code = 失败 TEST_CASE 数。
 *   2) 红基线通道 2（冷构建 host 套件，builder 登记后含本件）:
 *        MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build
 *        ./firmware/main/test/host_app/build/host_infra_test.elf
 * =========================================================================== */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <assert.h>

#include <unity.h>

/* -------------------------------------------------------------------------- *
 * 被扫文件（真实工作树，root 自持 cwd 定位）
 * ------------------------------------------------------------------------ */
#define WPV_WS_H      "firmware/main/protocols/websocket_protocol.h"
#define WPV_WS_CC     "firmware/main/protocols/websocket_protocol.cc"
#define WPV_PROV_CC   "firmware/main/provisioning/ws_provision.cc"

#define WPV_MAX_PATH 1024
#define WPV_MAX_READ (8u * 1024u * 1024u)

/* 冻结 needle（值 = 2026-12-12 冻结基线逐 needle 实证）：
 *   - `kProtocolVersion` 全仓零命中（设计态红前提）。
 *   - websocket_protocol.h 含 `int version_ = 1`（待退役的成员）。
 *   - websocket_protocol.cc OpenAudioChannel 区含 `version_ = version`（待删覆写）。
 *   - websocket_protocol.cc 全文无 `ESP_LOGW`（待加的告警标记缺失）。
 *   - ws_provision.cc 含 `SetInt("version"`（待删的写入面）。
 *   - `__wpv_no_such_needle__` 全仓零命中（扫描器负向自检串）。 */
#define WPV_CONST_ND           "kProtocolVersion = 1"
#define WPV_OLD_MEMBER_ND      "int version_ = 1"
#define WPV_STORE_READ_ND      "settings.GetInt(\"version\""
#define WPV_OVERWRITE_ND       "version_ = version"
#define WPV_OVERWRITE_INLINE_ND "version_ = settings"
#define WPV_WARN_MARK_ND       "ESP_LOGW"
#define WPV_PROV_SETINT_ND     "SetInt(\"version\""
#define WPV_SCANNER_SENTINEL   "__wpv_no_such_needle__"

static char wpv_root[WPV_MAX_PATH];
static int wpv_root_ready;

static int wpv_is_regular(const char *path)
{
    struct stat st;
    return stat(path, &st) == 0 && S_ISREG(st.st_mode);
}

static int wpv_locate_root(void)
{
    static const char *const cands[] = {
        ".", "..", "../..", "../../..", "../../../..", "../../../../..",
        "../../../../../..", "../../../../../../.."
    };
    char probe[WPV_MAX_PATH];

    if (wpv_root_ready) {
        return 1;
    }
    for (size_t i = 0; i < sizeof(cands) / sizeof(cands[0]); i++) {
        snprintf(probe, sizeof(probe), "%s/firmware/main/CMakeLists.txt", cands[i]);
        if (wpv_is_regular(probe)) {
            snprintf(wpv_root, sizeof(wpv_root), "%s", cands[i]);
            wpv_root_ready = 1;
            return 1;
        }
    }
    return 0;
}

static int wpv_rel(char *out, size_t cap, const char *rel)
{
    if (!wpv_locate_root()) {
        return 0;
    }
    snprintf(out, cap, "%s/%s", wpv_root, rel);
    return 1;
}

static int wpv_exists(const char *rel)
{
    char p[WPV_MAX_PATH];
    return wpv_rel(p, sizeof(p), rel) && wpv_is_regular(p);
}

static char *wpv_read(const char *rel)
{
    char p[WPV_MAX_PATH];
    FILE *f;
    long sz;
    char *buf;

    if (!wpv_rel(p, sizeof(p), rel)) {
        return NULL;
    }
    f = fopen(p, "rb");
    if (f == NULL) {
        return NULL;
    }
    if (fseek(f, 0, SEEK_END) != 0 || (sz = ftell(f)) < 0 ||
        (unsigned long)sz > WPV_MAX_READ || fseek(f, 0, SEEK_SET) != 0) {
        fclose(f);
        return NULL;
    }
    buf = (char *)malloc((size_t)sz + 1);
    assert(buf != NULL); /* logic guard: host OOM must fail loudly, not read as "red" */
    if (sz > 0 && fread(buf, 1, (size_t)sz, f) != (size_t)sz) {
        fclose(f);
        free(buf);
        return NULL;
    }
    buf[sz] = '\0';
    fclose(f);
    return buf;
}

static int wpv_contains(const char *hay, const char *needle)
{
    assert(hay != NULL && needle != NULL); /* logic guard: NULL needle is a test bug */
    return strstr(hay, needle) != NULL;
}

static int wpv_file_contains(const char *rel, const char *needle)
{
    char *buf = wpv_read(rel);
    int r;

    if (buf == NULL) {
        return 0;
    }
    r = wpv_contains(buf, needle);
    free(buf);
    return r;
}

static int wpv_count_in_file(const char *rel, const char *needle)
{
    char *buf;
    int count = 0;
    const char *h;
    size_t n;

    assert(needle != NULL);
    buf = wpv_read(rel);
    if (buf == NULL) {
        return 0;
    }
    n = strlen(needle);
    for (h = buf; (h = strstr(h, needle)) != NULL; h += (n ? n : 1)) {
        count++;
    }
    free(buf);
    return count;
}

static int wpv_count_in_slice(const char *slice, const char *needle)
{
    int count = 0;
    const char *h;
    size_t n;

    if (slice == NULL) {
        return 0;
    }
    n = strlen(needle);
    for (h = slice; (h = strstr(h, needle)) != NULL; h += (n ? n : 1)) {
        count++;
    }
    return count;
}

/* Slice of rel from the FIRST occurrence of start_needle up to (exclusive) the first
 * occurrence of end_needle AFTER it. Returns a malloc'd NUL-terminated slice or NULL.
 * Caller frees. end_needle == NULL -> slice to EOF. */
static char *wpv_region_between(const char *rel, const char *start_needle,
                                const char *end_needle)
{
    char *buf = wpv_read(rel);
    const char *s, *e;
    char *slice;
    size_t span;

    if (buf == NULL) {
        return NULL;
    }
    s = strstr(buf, start_needle);
    if (s == NULL) {
        free(buf);
        return NULL;
    }
    if (end_needle == NULL) {
        e = buf + strlen(buf);
    } else {
        e = strstr(s + strlen(start_needle), end_needle);
        if (e == NULL) {
            e = buf + strlen(buf);
        }
    }
    span = (size_t)(e - s);
    slice = (char *)malloc(span + 1);
    assert(slice != NULL);
    memcpy(slice, s, span);
    slice[span] = '\0';
    free(buf);
    return slice;
}

/* printf-style helper: 动态诊断先格式化进静态缓冲，再进单串断言宏（K1a 先例）。 */
static char wpv_fm_buf[1024];
static const char *wpv_fm(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static const char *wpv_fm(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(wpv_fm_buf, sizeof(wpv_fm_buf), fmt, ap);
    va_end(ap);
    return wpv_fm_buf;
}

#define WPV_REQUIRE_ROOT() TEST_ASSERT_TRUE_MESSAGE(wpv_locate_root(), \
    "WPV RED(infra): repo root not located from cwd — run the ELF from the repo root " \
    "or from firmware/main/test/host_app (see HOST_TEST_CONVENTIONS.md [C4.4])")

/* -------------------------------------------------------------------------- *
 * TEST 1 — WPV-A1 常量在世：协议头文件含具名常量 kProtocolVersion = 1，且不再含
 * `int version_ = 1;`（协议版本从可漂移成员改为代码钉死常量）。
 * RED today：两 needle 均未落（kProtocolVersion 全仓零命中；int version_ = 1 在世）。
 * ------------------------------------------------------------------------ */
/* coverage: WPV-A1 -- 头文件具名常量 kProtocolVersion = 1 在世 + 成员 int version_ = 1 退役（变异敏感：还原成员 → 常量消失/成员回归双红） */
TEST_CASE("协议版本钉常量: 头文件具名常量在世 (WPV-A1)",
          "[ws_protocol_version_pin][WPV-A1][structural]")
{
    WPV_REQUIRE_ROOT();

    TEST_ASSERT_TRUE_MESSAGE(wpv_exists(WPV_WS_H),
        "WPV RED(infra): websocket_protocol.h not found under repo root — 扫描器失灵");

    TEST_ASSERT_TRUE_MESSAGE(wpv_file_contains(WPV_WS_H, WPV_CONST_ND),
        "WPV-A1 RED: websocket_protocol.h 无具名常量 kProtocolVersion = 1——协议版本仍未"
        "钉为代码常量（story 缺失：版本正确性仍可被存储漂移）");

    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_file(WPV_WS_H, WPV_OLD_MEMBER_ND) == 0,
        "WPV-A1 RED: websocket_protocol.h 仍含 int version_ = 1;——可漂移成员未退役"
        "（须改为具名常量 kProtocolVersion）");
}

/* -------------------------------------------------------------------------- *
 * TEST 2 — WPV-A2 覆写已删 + 告警标记：OpenAudioChannel 函数区（函数签名 → 首次
 * GetHelloMessage 调用之间）不再用存储读到的 version 赋回协议版本成员，且该区含
 * 告警日志标记 ESP_LOGW（「非 1 已忽略」告警）。
 * RED today：区仍含 `version_ = version;`（覆写在世）+ 全文无 ESP_LOGW（告警缺失）。
 * ------------------------------------------------------------------------ */
/* coverage: WPV-A2 -- OpenAudioChannel 区保留存储读 + 零覆写形态（version_=version / version_=settings）+ 告警日志标记 ESP_LOGW（变异敏感：恢复覆写 → 红） */
TEST_CASE("协议版本钉常量: 覆写已删且加非1告警 (WPV-A2)",
          "[ws_protocol_version_pin][WPV-A2][structural]")
{
    char *seam;

    WPV_REQUIRE_ROOT();

    seam = wpv_region_between(WPV_WS_CC,
                              "bool WebsocketProtocol::OpenAudioChannel()",
                              "GetHelloMessage");
    TEST_ASSERT_NOT_NULL_MESSAGE(seam,
        "WPV RED(infra): websocket_protocol.cc 未找到 OpenAudioChannel 函数签名或其后"
        " GetHelloMessage 尾锚——扫描区间无法定位（文件被大改则回 planner 重冻结）");

    /* tooth 1（RED today）: 覆写形态已删——存储读到的 version 不得赋回协议版本成员。
     * 变异：把 websocket_protocol.cc:103-106 恢复回去 → 命中 → 红。 */
    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_slice(seam, WPV_OVERWRITE_ND) == 0,
        wpv_fm("WPV-A2 RED: OpenAudioChannel 区仍含覆写形态 '%s'——存储读到的 version 仍会"
               "覆写协议版本（story 根因未修）", WPV_OVERWRITE_ND));

    /* tooth 2（RED today）: 覆写的单行内联形态同样禁止。 */
    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_slice(seam, WPV_OVERWRITE_INLINE_ND) == 0,
        wpv_fm("WPV-A2 RED: OpenAudioChannel 区仍含内联覆写形态 '%s...'——版本仍取自存储",
               WPV_OVERWRITE_INLINE_ND));

    /* tooth 3（MUST-STAY, 行为前提）: 存储 version 仍被读取——告警按「非 0/1」触发需先
     * 读该键；此读保留不属覆写。删掉读会让告警无依据（plan §2.1「存储里的值不是 0 也
     * 不是 1 时打一条告警」）。 */
    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_slice(seam, WPV_STORE_READ_ND) >= 1,
        wpv_fm("WPV-A2 RED: OpenAudioChannel 区无存储 version 读取 '%s...'——告警缺少判据"
               "（plan §2.1 要求存储值非 0/1 时告警）", WPV_STORE_READ_ND));

    /* tooth 4（RED today）: 告警日志标记 ESP_LOGW——「该值已被忽略」告警的日志级别载体。
     * 文案属实现自由，本断言只钉告警级别标记（plan §4「含告警日志标记」）。 */
    TEST_ASSERT_TRUE_MESSAGE(wpv_contains(seam, WPV_WARN_MARK_ND),
        "WPV-A2 RED: OpenAudioChannel 区无告警日志标记 ESP_LOGW——非 1 已忽略告警未加"
        "（story：存储存了别的值时给出告警）");

    free(seam);
}

/* -------------------------------------------------------------------------- *
 * TEST 3 — WPV-A3 请求头与 hello 用常量：`SetHeader("Protocol-Version", ...)` 与
 * hello 消息 `"version"` 字段所在语句都引用 kProtocolVersion。
 * RED today：两语句均仍引用 version_（常量零命中）。
 * ------------------------------------------------------------------------ */
/* coverage: WPV-A3 -- Protocol-Version 请求头语句切片与 hello version 字段语句切片均含 kProtocolVersion（变异敏感：改回 version_/字面量 → 红） */
TEST_CASE("协议版本钉常量: 请求头与hello用常量 (WPV-A3)",
          "[ws_protocol_version_pin][WPV-A3][structural]")
{
    char *hdr;
    char *hello;

    WPV_REQUIRE_ROOT();

    hdr = wpv_region_between(WPV_WS_CC, "SetHeader(\"Protocol-Version\"", ";");
    TEST_ASSERT_NOT_NULL_MESSAGE(hdr,
        "WPV RED(infra): websocket_protocol.cc 未找到 SetHeader(\"Protocol-Version\", ...) "
        "语句——请求头行消失");

    hello = wpv_region_between(WPV_WS_CC, "cJSON_AddNumberToObject(root, \"version\"", ";");
    TEST_ASSERT_NOT_NULL_MESSAGE(hello,
        "WPV RED(infra): websocket_protocol.cc 未找到 hello 的 version 字段语句——"
        "hello 版本字段消失");

    TEST_ASSERT_TRUE_MESSAGE(wpv_contains(hdr, "kProtocolVersion"),
        "WPV-A3 RED: Protocol-Version 请求头语句未引用 kProtocolVersion——仍用可漂移值/"
        "字面量发送协议版本（plan §2.3：请求头值须恒为常量）");

    TEST_ASSERT_TRUE_MESSAGE(wpv_contains(hello, "kProtocolVersion"),
        "WPV-A3 RED: hello 消息 version 字段语句未引用 kProtocolVersion——仍用可漂移值/"
        "字面量（plan §2.3：hello version 恒为常量）");

    free(hdr);
    free(hello);
}

/* -------------------------------------------------------------------------- *
 * TEST 4 — WPV-A4 写入面已删：ws_provision.cc 不再写 NVS 的 version 键
 * （`SetInt("version"` 零命中）；Provision 的 version 形参路径退役。
 * RED today：ws_provision.cc:47 仍 SetInt("version", version_int)。
 * ------------------------------------------------------------------------ */
/* coverage: WPV-A4 -- ws_provision.cc 全文零 SetInt("version"（变异敏感：写回 SetInt("version") → 红） */
TEST_CASE("协议版本钉常量: 配网写入面已删 (WPV-A4)",
          "[ws_protocol_version_pin][WPV-A4][structural]")
{
    WPV_REQUIRE_ROOT();

    TEST_ASSERT_TRUE_MESSAGE(wpv_exists(WPV_PROV_CC),
        "WPV RED(infra): ws_provision.cc not found under repo root — 扫描器失灵");

    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_file(WPV_PROV_CC, WPV_PROV_SETINT_ND) == 0,
        wpv_fm("WPV-A4 RED: ws_provision.cc 仍含 %d 处 '%s'——配网仍把 version 写进设备存储"
               "（plan §2.2：删 SetInt(\"version\")）",
               wpv_count_in_file(WPV_PROV_CC, WPV_PROV_SETINT_ND), WPV_PROV_SETINT_ND));
}

/* -------------------------------------------------------------------------- *
 * TEST 5 — WPV-A5 扫描器自检（kind:structural, 套件级防假绿）：对已知文件搜一个永不
 * 存在的串，命中数应为 0。设计态即绿；若扫描器读不到文件或匹配错位，此 case 转红，
 * 从而任何「因读盘失败而空过」的 A1–A4 不会被误读为真通过。
 * ------------------------------------------------------------------------ */
/* coverage: WPV-A5 -- 扫描器自检：已知文件可读 + 不存在的串零命中（防假绿；现态绿） */
TEST_CASE("协议版本钉常量: 扫描器自检 (WPV-A5)",
          "[ws_protocol_version_pin][WPV-A5][structural]")
{
    WPV_REQUIRE_ROOT();

    TEST_ASSERT_TRUE_MESSAGE(wpv_exists(WPV_WS_H) && wpv_exists(WPV_WS_CC) &&
                                 wpv_exists(WPV_PROV_CC),
        "WPV RED(infra): scanner cannot see known-good files — 扫描器失灵");

    TEST_ASSERT_TRUE_MESSAGE(wpv_count_in_file(WPV_WS_CC, WPV_SCANNER_SENTINEL) == 0,
        wpv_fm("WPV RED(infra): scan matched sentinel '%s' that cannot exist — "
               "负向断言会假绿", WPV_SCANNER_SENTINEL));
}