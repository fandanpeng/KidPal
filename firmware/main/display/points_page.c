/*
 * points_page.c — KidPal P3 星星积分本设备消费面（TaskPackage
 * 261104-k0-points-e2e-spike；契约 §1.3⑦⑧ + §四 kidpal_points_page）。
 *
 * 语义与形状以冻结验收 firmware/main/test/points_spike.acceptance.c 文件头
 * [G2]/[G3] seam contract 为准，不得偏移（本文件只在 host runner / 设备树引用它们；
 * 冻结件自带 weak 哨兵，本文件的强符号在 host runner 覆盖之）。
 *
 * 纯逻辑、零芯片/FreeRTOS/LVGL/外部 JSON 库依赖 -> host_app linux target 与设备树
 * 两侧同源可编。降级语义：畸形 / 缺必带键 / 超容量一律 -1，调用方必须显式降级、
 * 绝不盲渲染 (V27)。
 *
 * 「数据未达不显示数字」（S-F6.1 AC4）不属本纯逻辑面：它 = 设备从未收到权威帧时的
 * RAM 初态，由 mcp_server 消费接线层承载。
 */

#include "points_page.h"

#include <assert.h>
#include <string.h>

/* -------------------------------------------------------------------------- *
 * 自足式最小 JSON 扫描（无外部 JSON 库；只需覆盖 producer 下发的 data 对象形状
 * 与 skip 未知扩展值）。与 story_page.c 的 ksy_* 扫描器同族、前缀独立（kpt_）。
 * ------------------------------------------------------------------------ */

#define KPT_KEY_BUF 32

typedef struct {
    const char *s;
    size_t pos;
} kpt_cursor;

static void kpt_ws(kpt_cursor *c)
{
    while (c->s[c->pos] == ' ' || c->s[c->pos] == '\t' ||
           c->s[c->pos] == '\n' || c->s[c->pos] == '\r') {
        c->pos++;
    }
}

static char kpt_peek(const kpt_cursor *c)
{
    return c->s[c->pos];
}

/* safe-truncate 拷贝：恒 NUL 结尾、绝不溢出。 */
static void kpt_copy_str(char *dst, size_t cap, const char *src)
{
    size_t i;

    if (dst == NULL || cap == 0) {
        return;
    }
    for (i = 0; src != NULL && src[i] != '\0' && i + 1 < cap; i++) {
        dst[i] = src[i];
    }
    dst[i] = '\0';
}

static int kpt_hex4(kpt_cursor *c, unsigned *out)
{
    unsigned v = 0;
    int i;

    for (i = 0; i < 4; i++) {
        char ch = c->s[c->pos];
        unsigned d;

        if (ch >= '0' && ch <= '9') {
            d = (unsigned)(ch - '0');
        } else if (ch >= 'a' && ch <= 'f') {
            d = (unsigned)(ch - 'a' + 10);
        } else if (ch >= 'A' && ch <= 'F') {
            d = (unsigned)(ch - 'A' + 10);
        } else {
            return 0;
        }
        v = v * 16u + d;
        c->pos++;
    }
    *out = v;
    return 1;
}

static int kpt_utf8_encode(unsigned cp, char *tmp)
{
    if (cp < 0x80u) {
        tmp[0] = (char)cp;
        return 1;
    }
    if (cp < 0x800u) {
        tmp[0] = (char)(0xC0u | (cp >> 6));
        tmp[1] = (char)(0x80u | (cp & 0x3Fu));
        return 2;
    }
    if (cp < 0x10000u) {
        tmp[0] = (char)(0xE0u | (cp >> 12));
        tmp[1] = (char)(0x80u | ((cp >> 6) & 0x3Fu));
        tmp[2] = (char)(0x80u | (cp & 0x3Fu));
        return 3;
    }
    tmp[0] = (char)(0xF0u | (cp >> 18));
    tmp[1] = (char)(0x80u | ((cp >> 12) & 0x3Fu));
    tmp[2] = (char)(0x80u | ((cp >> 6) & 0x3Fu));
    tmp[3] = (char)(0x80u | (cp & 0x3Fu));
    return 4;
}

static void kpt_put(char byte, char *out, size_t cap, size_t *used)
{
    if (out != NULL && *used + 1 < cap) {
        out[(*used)++] = byte;
    }
}

/* 解析 JSON 字符串到 out（cap 含 NUL 位; out 可为 NULL = 仅校验）。成功 1 / 畸形 0。 */
static int kpt_string(kpt_cursor *c, char *out, size_t cap)
{
    size_t used = 0;

    if (out != NULL && cap > 0) {
        out[0] = '\0';
    }
    if (c->s[c->pos] != '"') {
        return 0;
    }
    c->pos++;
    for (;;) {
        unsigned char ch = (unsigned char)c->s[c->pos];

        if (ch == 0) {
            return 0; /* 未闭合字符串 */
        }
        if (ch == (unsigned char)'"') {
            c->pos++;
            break;
        }
        if (ch == (unsigned char)'\\') {
            char e;
            c->pos++;
            e = c->s[c->pos];
            c->pos++;
            if (e == 'u') {
                unsigned cp;
                char tmp[4];
                int n, i;

                if (!kpt_hex4(c, &cp)) {
                    return 0;
                }
                if (cp >= 0xD800u && cp <= 0xDBFFu) {
                    unsigned lo;
                    if (c->s[c->pos] == '\\' && c->s[c->pos + 1] == 'u') {
                        c->pos += 2;
                        if (!kpt_hex4(c, &lo)) {
                            return 0;
                        }
                        if (lo < 0xDC00u || lo > 0xDFFFu) {
                            return 0;
                        }
                        cp = 0x10000u + ((cp - 0xD800u) << 10) + (lo - 0xDC00u);
                    } else {
                        return 0;
                    }
                } else if (cp >= 0xDC00u && cp <= 0xDFFFu) {
                    return 0;
                }
                n = kpt_utf8_encode(cp, tmp);
                for (i = 0; i < n; i++) {
                    kpt_put(tmp[i], out, cap, &used);
                }
                continue;
            }
            {
                char plain;
                switch (e) {
                    case '"':  plain = '"';  break;
                    case '\\': plain = '\\'; break;
                    case '/':  plain = '/';  break;
                    case 'b':  plain = '\b'; break;
                    case 'f':  plain = '\f'; break;
                    case 'n':  plain = '\n'; break;
                    case 'r':  plain = '\r'; break;
                    case 't':  plain = '\t'; break;
                    default:   return 0;
                }
                kpt_put(plain, out, cap, &used);
            }
            continue;
        }
        kpt_put((char)ch, out, cap, &used);
        c->pos++;
    }
    if (out != NULL) {
        out[used] = '\0';
    }
    return 1;
}

/* 互递归前置声明（skip_value <-> skip_object/skip_array）。 */
static int kpt_skip_value(kpt_cursor *c);

/* 跳过一个 object（仅结构校验，不取字段）。成功 1 / 畸形 0。 */
static int kpt_skip_object(kpt_cursor *c)
{
    if (kpt_peek(c) != '{') {
        return 0;
    }
    c->pos++;
    kpt_ws(c);
    if (kpt_peek(c) == '}') {
        c->pos++;
        return 1;
    }
    for (;;) {
        char d;
        kpt_ws(c);
        if (!kpt_string(c, NULL, 0)) {
            return 0;
        }
        kpt_ws(c);
        if (kpt_peek(c) != ':') {
            return 0;
        }
        c->pos++;
        if (!kpt_skip_value(c)) {
            return 0;
        }
        kpt_ws(c);
        d = kpt_peek(c);
        if (d == ',') {
            c->pos++;
            continue;
        }
        if (d == '}') {
            c->pos++;
            return 1;
        }
        return 0;
    }
}

/* 跳过一个数组（仅结构校验）。成功 1 / 畸形 0。 */
static int kpt_skip_array(kpt_cursor *c)
{
    if (kpt_peek(c) != '[') {
        return 0;
    }
    c->pos++;
    kpt_ws(c);
    if (kpt_peek(c) == ']') {
        c->pos++;
        return 1;
    }
    for (;;) {
        char d;
        if (!kpt_skip_value(c)) {
            return 0;
        }
        kpt_ws(c);
        d = kpt_peek(c);
        if (d == ',') {
            c->pos++;
            continue;
        }
        if (d == ']') {
            c->pos++;
            return 1;
        }
        return 0;
    }
}

/* 跳过任意一个 JSON 值（string/object/array/number/true/false/null），兼做结构
 * 合法性校验。成功 1 / 畸形 0。 */
static int kpt_skip_value(kpt_cursor *c)
{
    char ch;
    kpt_ws(c);
    ch = kpt_peek(c);
    if (ch == '"') {
        return kpt_string(c, NULL, 0);
    }
    if (ch == '{') {
        return kpt_skip_object(c);
    }
    if (ch == '[') {
        return kpt_skip_array(c);
    }
    if (strncmp(&c->s[c->pos], "true", 4) == 0) {
        c->pos += 4;
        return 1;
    }
    if (strncmp(&c->s[c->pos], "false", 5) == 0) {
        c->pos += 5;
        return 1;
    }
    if (strncmp(&c->s[c->pos], "null", 4) == 0) {
        c->pos += 4;
        return 1;
    }
    if (ch == '-' || (ch >= '0' && ch <= '9')) {
        c->pos++;
        while ((c->s[c->pos] >= '0' && c->s[c->pos] <= '9') ||
               c->s[c->pos] == '.' || c->s[c->pos] == 'e' || c->s[c->pos] == 'E' ||
               c->s[c->pos] == '+' || c->s[c->pos] == '-') {
            c->pos++;
        }
        return 1;
    }
    return 0;
}

/* 严格解析一个有符号 JSON 整数（无小数点 / 无指数）。成功 1 且 *out 为值；否则 0
 * （游标还原，交调用方按畸形处理）。 */
static int kpt_int(kpt_cursor *c, long *out)
{
    long v = 0;
    size_t start;
    int neg = 0;
    int digits = 0;

    kpt_ws(c);
    start = c->pos;
    if (c->s[c->pos] == '-') {
        neg = 1;
        c->pos++;
    }
    while (c->s[c->pos] >= '0' && c->s[c->pos] <= '9') {
        if (v > 100000000L) { /* 防溢出的饱和处理（仍要求整数结构） */
            v = 100000000L;
        } else {
            v = v * 10 + (c->s[c->pos] - '0');
        }
        digits++;
        c->pos++;
    }
    if (digits == 0) {
        c->pos = start;
        return 0;
    }
    {
        char after = c->s[c->pos];
        if (after == '.' || after == 'e' || after == 'E') {
            c->pos = start;
            return 0;
        }
    }
    *out = neg ? -v : v;
    return 1;
}

/* 解析 JSON 布尔（true/false）到 *out（1/0）。成功 1 / 畸形 0。 */
static int kpt_bool(kpt_cursor *c, int *out)
{
    kpt_ws(c);
    if (strncmp(&c->s[c->pos], "true", 4) == 0) {
        c->pos += 4;
        *out = 1;
        return 1;
    }
    if (strncmp(&c->s[c->pos], "false", 5) == 0) {
        c->pos += 5;
        *out = 0;
        return 1;
    }
    return 0;
}

/* -------------------------------------------------------------------------- *
 * 分录六键解析（契约 §1.3⑦⑧ 共用形状）
 * ------------------------------------------------------------------------ */

static int kpt_parse_entry(kpt_cursor *c, kidpal_points_entry_t *slot)
{
    int has_id = 0, has_delta = 0, has_reason = 0;
    int has_at = 0, has_before = 0, has_after = 0;
    char id_buf[KPTS_ENTRY_ID_CAP];
    char reason_buf[KPTS_ENTRY_REASON_CAP];
    char at_buf[KPTS_ENTRY_AT_CAP];
    long delta = 0, before = 0, after = 0;

    id_buf[0] = '\0';
    reason_buf[0] = '\0';
    at_buf[0] = '\0';

    kpt_ws(c);
    if (kpt_peek(c) != '{') {
        return -1;
    }
    c->pos++;
    kpt_ws(c);
    if (kpt_peek(c) == '}') {
        return -1; /* 空分录 = 缺必带键 */
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(c);
        if (!kpt_string(c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(c);
        if (kpt_peek(c) != ':') {
            return -1;
        }
        c->pos++;
        kpt_ws(c);
        if (strcmp(key, "id") == 0) {
            if (kpt_peek(c) != '"') {
                return -1;
            }
            if (!kpt_string(c, id_buf, sizeof(id_buf))) {
                return -1;
            }
            has_id = 1;
        } else if (strcmp(key, "delta") == 0) {
            if (!kpt_int(c, &delta)) {
                return -1;
            }
            has_delta = 1;
        } else if (strcmp(key, "reason") == 0) {
            if (kpt_peek(c) != '"') {
                return -1;
            }
            if (!kpt_string(c, reason_buf, sizeof(reason_buf))) {
                return -1;
            }
            has_reason = 1;
        } else if (strcmp(key, "occurred_at") == 0) {
            if (kpt_peek(c) != '"') {
                return -1;
            }
            if (!kpt_string(c, at_buf, sizeof(at_buf))) {
                return -1;
            }
            has_at = 1;
        } else if (strcmp(key, "balance_before") == 0) {
            if (!kpt_int(c, &before)) {
                return -1;
            }
            has_before = 1;
        } else if (strcmp(key, "balance_after") == 0) {
            if (!kpt_int(c, &after)) {
                return -1;
            }
            has_after = 1;
        } else {
            /* 未知扩展字段忽略、不消费（additive）。 */
            if (!kpt_skip_value(c)) {
                return -1;
            }
        }
        kpt_ws(c);
        d = kpt_peek(c);
        if (d == ',') {
            c->pos++;
            continue;
        }
        if (d == '}') {
            c->pos++;
            break;
        }
        return -1;
    }
    if (!has_id || id_buf[0] == '\0' || !has_delta || !has_reason ||
        !has_at || at_buf[0] == '\0' || !has_before || !has_after) {
        return -1; /* 六键必带（契约统一分录形状） */
    }
    kpt_copy_str(slot->id, sizeof(slot->id), id_buf);
    slot->delta = (int)delta;
    kpt_copy_str(slot->reason, sizeof(slot->reason), reason_buf);
    kpt_copy_str(slot->occurred_at, sizeof(slot->occurred_at), at_buf);
    slot->balance_before = (int)before;
    slot->balance_after = (int)after;
    return 0;
}

/* -------------------------------------------------------------------------- *
 * kidpal_points_home_parse — [G2]（契约 §1.3⑦）
 * ------------------------------------------------------------------------ */

static int kpt_parse_target(kpt_cursor *c, kidpal_points_home_t *out,
                            int *name_seen, int *points_seen)
{
    long points = 0;

    kpt_ws(c);
    if (kpt_peek(c) != '{') {
        return -1; /* target 必为对象 */
    }
    c->pos++;
    kpt_ws(c);
    if (kpt_peek(c) == '}') {
        return -1; /* 空 target = 缺 name/points */
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(c);
        if (!kpt_string(c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(c);
        if (kpt_peek(c) != ':') {
            return -1;
        }
        c->pos++;
        kpt_ws(c);
        if (strcmp(key, "name") == 0) {
            if (kpt_peek(c) != '"') {
                return -1;
            }
            if (!kpt_string(c, out->target_name, sizeof(out->target_name))) {
                return -1;
            }
            *name_seen = 1;
        } else if (strcmp(key, "points") == 0) {
            if (!kpt_int(c, &points)) {
                return -1;
            }
            out->target_points = (int)points;
            *points_seen = 1;
        } else if (strcmp(key, "asset") == 0) {
            if (kpt_peek(c) == '"') {
                if (!kpt_string(c, out->target_asset, sizeof(out->target_asset))) {
                    return -1;
                }
            } else if (!kpt_skip_value(c)) {
                return -1;
            }
        } else {
            /* id 与未知扩展字段：忽略、不消费（设备只显示 name/points/asset）。 */
            if (!kpt_skip_value(c)) {
                return -1;
            }
        }
        kpt_ws(c);
        d = kpt_peek(c);
        if (d == ',') {
            c->pos++;
            continue;
        }
        if (d == '}') {
            c->pos++;
            break;
        }
        return -1;
    }
    return 0;
}

int kidpal_points_home_parse(const char *data_json, kidpal_points_home_t *out)
{
    kpt_cursor c;
    int seen_rev = 0, seen_bal = 0, seen_target = 0;
    int target_name_seen = 0, target_points_seen = 0;
    long v = 0;

    if (data_json == NULL || out == NULL) {
        return -1; /* NULL 载荷 / NULL out -> 显式降级 */
    }
    memset(out, 0, sizeof(*out)); /* 复用缓冲不残留上一帧权威值 */

    c.s = data_json;
    c.pos = 0;
    kpt_ws(&c);
    if (kpt_peek(&c) != '{') {
        return -1;
    }
    c.pos++;
    kpt_ws(&c);
    if (kpt_peek(&c) == '}') {
        return -1; /* {} 缺 revision/balance/target */
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(&c);
        if (!kpt_string(&c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(&c);
        if (kpt_peek(&c) != ':') {
            return -1;
        }
        c.pos++;
        kpt_ws(&c);
        if (strcmp(key, "revision") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->revision = (int)v;
            seen_rev = 1;
        } else if (strcmp(key, "balance") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->balance = (int)v;
            seen_bal = 1;
        } else if (strcmp(key, "target") == 0) {
            if (kpt_parse_target(&c, out, &target_name_seen, &target_points_seen) != 0) {
                return -1;
            }
            seen_target = 1;
        } else if (strcmp(key, "recent") == 0) {
            int count = 0;
            if (kpt_peek(&c) != '[') {
                return -1;
            }
            c.pos++;
            kpt_ws(&c);
            if (kpt_peek(&c) == ']') {
                c.pos++; /* 空 recent 合法（权威空账） */
            } else {
                for (;;) {
                    if (count >= KPTS_RECENT_MAX) {
                        return -1; /* recent 超过三条 = 载荷违反契约 */
                    }
                    if (kpt_parse_entry(&c, &out->recent[count]) != 0) {
                        return -1;
                    }
                    count++;
                    kpt_ws(&c);
                    d = kpt_peek(&c);
                    if (d == ',') {
                        c.pos++;
                        continue;
                    }
                    if (d == ']') {
                        c.pos++;
                        break;
                    }
                    return -1;
                }
            }
            out->recent_count = count;
        } else if (strcmp(key, "restore") == 0) {
            if (!kpt_bool(&c, &out->restore)) {
                /* 非布尔 restore：按缺省语义归一为 0（front 侧 floor 已拒非布尔帧）。 */
                if (!kpt_skip_value(&c)) {
                    return -1;
                }
                out->restore = 0;
            }
        } else {
            /* 未知扩展字段忽略（additive 纪律，story_list_parse 同款）。 */
            if (!kpt_skip_value(&c)) {
                return -1;
            }
        }
        kpt_ws(&c);
        d = kpt_peek(&c);
        if (d == ',') {
            c.pos++;
            continue;
        }
        if (d == '}') {
            c.pos++;
            break;
        }
        return -1;
    }
    kpt_ws(&c);
    if (c.s[c.pos] != '\0') {
        return -1; /* 尾部垃圾 = 畸形 JSON */
    }
    if (!seen_rev || !seen_bal || !seen_target) {
        return -1; /* revision / balance / target 必带 */
    }
    if (!target_name_seen || !target_points_seen) {
        return -1; /* target 缺 name 或 points = 载荷违反契约 */
    }
    return 0;
}

int kidpal_points_home_takeover(const kidpal_points_home_t *frame)
{
    if (frame == NULL) {
        return -1;
    }
    /* restore=true -> 0 = 只填缓存不抢前台（D-07 / 契约 §1.3⑦）；
     * 缺省/false -> 1 = 主动展示 P3 积分主页（接管前台）。 */
    return (frame->restore != 0) ? 0 : 1;
}

/* -------------------------------------------------------------------------- *
 * kidpal_points_ledger_parse — [G3]（契约 §1.3⑧）
 * ------------------------------------------------------------------------ */

static int kpt_parse_page(kpt_cursor *c, kidpal_points_ledger_t *out,
                          int *total_seen, int *cursor_seen,
                          int *more_seen, int *reset_seen)
{
    long total = 0;

    kpt_ws(c);
    if (kpt_peek(c) != '{') {
        return -1; /* page 必为对象 */
    }
    c->pos++;
    kpt_ws(c);
    if (kpt_peek(c) == '}') {
        return -1; /* 空 page = 缺四键 */
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(c);
        if (!kpt_string(c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(c);
        if (kpt_peek(c) != ':') {
            return -1;
        }
        c->pos++;
        kpt_ws(c);
        if (strcmp(key, "total") == 0) {
            if (!kpt_int(c, &total) || total < 0) {
                return -1;
            }
            out->page_total = (int)total;
            *total_seen = 1;
        } else if (strcmp(key, "next_cursor") == 0) {
            if (kpt_peek(c) == '"') {
                if (!kpt_string(c, out->next_cursor, sizeof(out->next_cursor))) {
                    return -1;
                }
            } else if (strncmp(&c->s[c->pos], "null", 4) == 0) {
                c->pos += 4;
                out->next_cursor[0] = '\0';
            } else {
                return -1; /* next_cursor 只允许 string 或 null */
            }
            *cursor_seen = 1;
        } else if (strcmp(key, "has_more") == 0) {
            if (!kpt_bool(c, &out->has_more)) {
                return -1;
            }
            *more_seen = 1;
        } else if (strcmp(key, "reset") == 0) {
            if (!kpt_bool(c, &out->reset)) {
                return -1;
            }
            *reset_seen = 1;
        } else {
            if (!kpt_skip_value(c)) {
                return -1;
            }
        }
        kpt_ws(c);
        d = kpt_peek(c);
        if (d == ',') {
            c->pos++;
            continue;
        }
        if (d == '}') {
            c->pos++;
            break;
        }
        return -1;
    }
    return 0;
}

int kidpal_points_ledger_parse(const char *data_json, kidpal_points_ledger_t *out)
{
    kpt_cursor c;
    int seen_rev = 0, seen_bal = 0;
    int total_seen = 0, cursor_seen = 0, more_seen = 0, reset_seen = 0;
    long v = 0;

    if (data_json == NULL || out == NULL) {
        return -1;
    }
    memset(out, 0, sizeof(*out));

    c.s = data_json;
    c.pos = 0;
    kpt_ws(&c);
    if (kpt_peek(&c) != '{') {
        return -1;
    }
    c.pos++;
    kpt_ws(&c);
    if (kpt_peek(&c) == '}') {
        return -1;
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(&c);
        if (!kpt_string(&c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(&c);
        if (kpt_peek(&c) != ':') {
            return -1;
        }
        c.pos++;
        kpt_ws(&c);
        if (strcmp(key, "revision") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->revision = (int)v;
            seen_rev = 1;
        } else if (strcmp(key, "balance") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->balance = (int)v;
            seen_bal = 1;
        } else if (strcmp(key, "items") == 0) {
            int count = 0;
            if (kpt_peek(&c) != '[') {
                return -1;
            }
            c.pos++;
            kpt_ws(&c);
            if (kpt_peek(&c) == ']') {
                c.pos++; /* 权威空账 items:[] */
            } else {
                for (;;) {
                    if (count >= KPTS_LEDGER_ITEMS_MAX) {
                        return -1; /* items 超设备容量 = 降级（不静默截断） */
                    }
                    if (kpt_parse_entry(&c, &out->items[count]) != 0) {
                        return -1;
                    }
                    count++;
                    kpt_ws(&c);
                    d = kpt_peek(&c);
                    if (d == ',') {
                        c.pos++;
                        continue;
                    }
                    if (d == ']') {
                        c.pos++;
                        break;
                    }
                    return -1;
                }
            }
            out->item_count = count;
        } else if (strcmp(key, "page") == 0) {
            if (kpt_parse_page(&c, out, &total_seen, &cursor_seen,
                               &more_seen, &reset_seen) != 0) {
                return -1;
            }
        } else if (strcmp(key, "restore") == 0) {
            if (!kpt_bool(&c, &out->restore)) {
                if (!kpt_skip_value(&c)) {
                    return -1;
                }
                out->restore = 0;
            }
        } else {
            if (!kpt_skip_value(&c)) {
                return -1;
            }
        }
        kpt_ws(&c);
        d = kpt_peek(&c);
        if (d == ',') {
            c.pos++;
            continue;
        }
        if (d == '}') {
            c.pos++;
            break;
        }
        return -1;
    }
    kpt_ws(&c);
    if (c.s[c.pos] != '\0') {
        return -1;
    }
    if (!seen_rev || !seen_bal) {
        return -1; /* revision / balance 必带 */
    }
    if (!total_seen || !cursor_seen || !more_seen || !reset_seen) {
        return -1; /* page 四键必带（契约 §1.3⑧） */
    }
    return 0;
}

int kidpal_points_ledger_apply(kidpal_points_ledger_view_t *v,
                               const kidpal_points_ledger_t *f)
{
    if (v == NULL || f == NULL) {
        return -1;
    }
    if (f->reset != 0) {
        /* 丢掉旧分页缓存再装入（缓存计数被帧内容替换，不叠加）。 */
        v->revision = f->revision;
        v->cached_count = f->item_count;
        v->has_more = f->has_more;
        return 0;
    }
    if (f->revision != v->revision) {
        /* 契约 §四「不得跨版本追加」：拒绝且缓存零扰动。 */
        return -1;
    }
    v->cached_count += f->item_count;
    v->has_more = f->has_more;
    return 0;
}

/* ========================================================================== *
 * K2 正式积分本 additive seam 实现（TaskPackage 261104-k2-points-device-ui；
 * seam 权威 = firmware/main/test/points_device_ui.acceptance.c [P1]-[P7]）。
 * 上方 K0 [G2]/[G3] 实现零触碰——只增不改/移。
 * ========================================================================== */

/* ---- [P1] 积分主页四态（S-F6.1 AC1/AC4/AC5） ---- */
int kidpal_points_home_state(const kidpal_points_home_t *frame)
{
    if (frame == NULL) {
        /* 数据未达 = 设备从未收到权威帧（RAM 初态）。判据只落「有无权威帧」，
         * 不落「断网与否」——不用伪造 0 / balance:null 混同确认空账。 */
        return KPTS_HOME_STATE_NODATA;
    }
    if (frame->balance < 0) {
        return KPTS_HOME_STATE_NEGATIVE;
    }
    if (frame->balance == 0 && frame->recent_count == 0) {
        return KPTS_HOME_STATE_EMPTY;
    }
    return KPTS_HOME_STATE_NORMAL;
}

/* ---- [P2] 进度线画法数据面（S-F6.1 AC2/AC3/AC5） ---- */
int kidpal_points_progress(const kidpal_points_home_t *frame,
                           kidpal_points_progress_t *out)
{
    if (frame == NULL || out == NULL) {
        return -1;
    }
    out->valid = 1;
    out->target_points = frame->target_points;
    if (frame->balance < 0) {
        /* V9 points-home-negative.png：小伴钳位画在起点、全线虚线。数字的负值仍由
         * frame.balance 如实承载——本函数只读 frame，绝不回写（不把负数藏成 0）。 */
        out->pos = 0;
        out->solid_len = 0;
        out->overshoot = 0;
    } else {
        out->pos = frame->balance;
        out->solid_len = frame->balance;
        /* 超目标 = 线上位置关系（实线/小伴越场景标继续延伸），同页结构不换页。 */
        out->overshoot = (frame->balance > frame->target_points) ? 1 : 0;
    }
    return 0;
}

/* ---- [P3] 键位决策表（§2.3 P3 积分主页行 / P3 详细账本行） ---- */
int kidpal_points_home_key_action(int gesture)
{
    switch (gesture) {
        case KPTS_GESTURE_KEY_SHORT:   return KPTS_ACT_VOICE_SESSION;
        case KPTS_GESTURE_KEY_DOUBLE:  return KPTS_ACT_OPEN_LEDGER; /* S-F6.2 AC1 */
        case KPTS_GESTURE_KEY_LONG:    return KPTS_ACT_BACK;
        /* BOOT 页循环 = P1→P2→P3→P4 四页骨架，归 K0a 冻结域（four_page_skeleton），
         * 不落本表——绝不零偏移接管。 */
        case KPTS_GESTURE_BOOT_SHORT:
        case KPTS_GESTURE_BOOT_DOUBLE:
        case KPTS_GESTURE_BOOT_LONG:
        default:
            return KPTS_ACT_NONE;
    }
}

int kidpal_points_ledger_key_action(int gesture)
{
    switch (gesture) {
        case KPTS_GESTURE_KEY_SHORT:   return KPTS_ACT_VOICE_SESSION;
        case KPTS_GESTURE_KEY_DOUBLE:  return KPTS_ACT_NONE; /* 账本无双击语义 */
        case KPTS_GESTURE_KEY_LONG:    return KPTS_ACT_BACK; /* 回积分主页 */
        case KPTS_GESTURE_BOOT_SHORT:  return KPTS_ACT_CURSOR_DOWN;
        case KPTS_GESTURE_BOOT_DOUBLE: return KPTS_ACT_NEXT_SCREEN;
        case KPTS_GESTURE_BOOT_LONG:   return KPTS_ACT_DELETE_ENTER;
        default:                       return KPTS_ACT_NONE; /* BOOT 永不离页 */
    }
}

/* [P3b] 消歧门：仅积分主页挂起（§2.3 消歧注记第二处）；故事域归 KSPV2 自己的门。 */
int kidpal_points_debounce_gate(int page)
{
    return (page == KPTS_PAGE_POINTS_HOME) ? 1 : 0;
}

/* ---- [P4] 删除确认子态 + 隐式 ack（S-F6.2 AC3/AC4/AC5 + 契约 §四） ---- */
int kidpal_points_delete_confirm_decide(int gesture)
{
    switch (gesture) {
        case KPTS_DEL_GESTURE_KEY_SHORT:   return KPTS_DEL_ACT_CONFIRM;
        case KPTS_DEL_GESTURE_BOOT_SHORT:
        case KPTS_DEL_GESTURE_BOOT_DOUBLE:
        case KPTS_DEL_GESTURE_BOOT_LONG:   return KPTS_DEL_ACT_CANCEL;
        default:                           return KPTS_DEL_ACT_NONE; /* 其余不响应 */
    }
}

int kidpal_points_delete_idle_step(unsigned long *idle_ms, unsigned long dt_ms)
{
    if (idle_ms == NULL) {
        return -1;
    }
    *idle_ms += dt_ms;
    return (*idle_ms >= KPTS_DELETE_IDLE_MS) ? 1 : 0;
}

int kidpal_points_delete_resend_due(int tries, uint32_t age_ms)
{
    if (tries >= KPTS_DELETE_RESEND_MAX) {
        return 0; /* 上限后放弃，静默停发——不假删 */
    }
    return (age_ms >= KPTS_DELETE_RESEND_MS) ? 1 : 0;
}

int kidpal_points_delete_reconcile_hit(const char *pending_id,
                                       const kidpal_points_ledger_t *frame)
{
    int i;

    if (pending_id == NULL || frame == NULL) {
        return -1;
    }
    if (pending_id[0] == '\0') {
        return 0; /* 无 pending，无需冲销 */
    }
    for (i = 0; i < frame->item_count && i < KPTS_LEDGER_ITEMS_MAX; i++) {
        if (strcmp(frame->items[i].id, pending_id) == 0) {
            return 1; /* 权威重推仍含该分录 = 删除未生效，不冲销 */
        }
    }
    /* 不在窗口（含 items 空 = 权威空账重推）-> 冲销 pending（隐式 ack）。
     * 注意：缓存更新恒经 kidpal_points_ledger_state_apply 权威帧纪律；确认动作本身
     * 绝不移除缓存分录（「未收到权威对账不假删」）。 */
    return 0;
}

/* ---- [P5] keyset 全量分页客户端状态（S-F6.2 AC1 + 契约 §四） ---- */
int kidpal_points_ledger_state_apply(kidpal_points_ledger_state_t *st,
                                     const kidpal_points_ledger_t *f)
{
    if (st == NULL || f == NULL) {
        return -1;
    }
    if (f->reset != 0) {
        /* 版本变化或显式打开：先清旧分页再装首页（全字段随帧替换，不叠加）。 */
        st->revision = f->revision;
        st->cached_count = f->item_count;
        st->has_more = f->has_more;
        st->page_total = f->page_total;
        kpt_copy_str(st->next_cursor, sizeof(st->next_cursor), f->next_cursor);
        return 0;
    }
    if (f->revision != st->revision) {
        /* 契约 §四「不得跨版本追加」：拒绝且缓存零扰动（K0 [G3] 同纪律）。 */
        return -1;
    }
    st->cached_count += f->item_count;
    st->has_more = f->has_more;
    st->page_total = f->page_total;
    kpt_copy_str(st->next_cursor, sizeof(st->next_cursor), f->next_cursor);
    return 0;
}

int kidpal_points_ledger_next_request(const kidpal_points_ledger_state_t *st,
                                      char *cursor_out, size_t cap,
                                      int *known_revision_out, int *limit_out)
{
    size_t n;

    if (st == NULL || cursor_out == NULL || cap == 0 ||
        known_revision_out == NULL || limit_out == NULL) {
        return -1;
    }
    if (st->has_more && st->next_cursor[0] != '\0') {
        n = strlen(st->next_cursor);
        if (n + 1 > cap) {
            return -1; /* 游标缓冲不足：显式拒绝，绝不截断半游标 */
        }
        memcpy(cursor_out, st->next_cursor, n + 1);
        *known_revision_out = st->revision;
        *limit_out = KPTS_PAGE_REQ_LIMIT;
        return 1; /* 有续页可取 */
    }
    cursor_out[0] = '\0'; /* 首页请求语义 */
    *known_revision_out = (st->revision > 0) ? st->revision : -1; /* 无缓存不带版本键 */
    *limit_out = KPTS_PAGE_REQ_LIMIT;
    return 0;
}

int kidpal_points_ledger_screen_total(const kidpal_points_ledger_state_t *st,
                                      int rows_per_screen)
{
    if (st == NULL || rows_per_screen <= 0) {
        return -1;
    }
    if (st->page_total <= 0) {
        return 0;
    }
    /* 以全量 page_total 为准（未取完的页也可见屏数），绝不以 cached_count 顶替。 */
    return (st->page_total + rows_per_screen - 1) / rows_per_screen;
}

/* ---- [P6] selected_id 只读注入决策（D-08 + 契约 §四） ---- */
int kidpal_points_selected_id_injectable(const kidpal_points_ledger_t *frame,
                                         const char *selected_id)
{
    int i;

    if (frame == NULL) {
        return -1;
    }
    if (selected_id == NULL || selected_id[0] == '\0') {
        return 0; /* 不附带 */
    }
    for (i = 0; i < frame->item_count && i < KPTS_LEDGER_ITEMS_MAX; i++) {
        if (strcmp(frame->items[i].id, selected_id) == 0) {
            return 1;
        }
    }
    return 0; /* 设备不造 id——非权威值绝不上行 */
}

/* ---- 积分 UI 当前语境（RAM 单例） ---- */
static int  s_points_ui_substate = KPTS_SUBSTATE_NONE;
static char s_points_ui_selected_id[KPTS_ENTRY_ID_CAP] = {0};

void kidpal_points_ui_set_substate(int substate)
{
    /* 上界 = KPTS_SUBSTATE_DEDUCT_CONFIRM（261128-pfd-device-confirm additive 放宽：
     * 新增扣分确认子态=3；不放宽上界会把 3 静默归零为 NONE，弹窗永不出现、键帽画错
     * 且不报红）。既有越界防御保留：< NONE 或 > 最新子态 -> 归 NONE。 */
    if (substate < KPTS_SUBSTATE_NONE || substate > KPTS_SUBSTATE_DEDUCT_CONFIRM) {
        substate = KPTS_SUBSTATE_NONE; /* 越界防御：绝不画错键帽 */
    }
    s_points_ui_substate = substate;
}

int kidpal_points_ui_substate(void)
{
    return s_points_ui_substate;
}

void kidpal_points_ui_set_selected_id(const char *id)
{
    s_points_ui_selected_id[0] = '\0';
    if (id != NULL && id[0] != '\0') {
        kpt_copy_str(s_points_ui_selected_id, sizeof(s_points_ui_selected_id), id);
    }
}

const char *kidpal_points_ui_selected_id(void)
{
    return s_points_ui_selected_id;
}

/* ========================================================================== *
 * K4 奖励场景 additive seam 实现（TaskPackage 261104-k4-reward-goal-config；
 * seam 权威 = firmware/main/test/reward_goal_config.acceptance.c [G1]/[G2]）。
 * 上方 K0/K2 实现零触碰——只增不改/移。
 * ========================================================================== */

/* ---- [G1] 契约逻辑标识 -> assets.h 符号名（落盘 <name>.bin 根名） ----
 * 唯一单源映射表：契约 §1.3⑦ asset 闭集五值。表内全是编译期字符串字面量，
 * 直接返回指针合法（调用方不 free）。未知 / NULL / 空串 -> NULL（绝不猜图；
 * 已淘汰标识 sc-castle 同样落空，不得回用）。 */
const char *kidpal_points_scene_asset(const char *target_asset)
{
    if (target_asset == NULL || target_asset[0] == '\0') {
        return NULL;
    }
    if (strcmp(target_asset, "sc-choco") == 0) {
        return "sc_choco_42_42";
    }
    if (strcmp(target_asset, "sc-movie") == 0) {
        return "sc_movie_42_42";
    }
    if (strcmp(target_asset, "sc-wheel") == 0) {
        return "sc_wheel_42_42";
    }
    if (strcmp(target_asset, "sc-gift") == 0) {
        return "sc_gift_42_42";
    }
    if (strcmp(target_asset, "sc-flag") == 0) {
        return "sc_flag_42_42";
    }
    return NULL;
}

/* ---- [G2] 刻度几何：分值 -> 进度线横坐标 ----
 * 非法入参返回 -1（调用方不画）；points <= 0 钳在起点；其余按比例整数除。
 * 用 long long 计算中间积，避免大分值 × 大轨道宽溢出 int。 */
int kidpal_points_scale_x(int target_points, int points, int track_w, int *x_out)
{
    if (target_points <= 0 || track_w <= 0 || x_out == NULL) {
        return -1;
    }
    if (points <= 0) {
        *x_out = 0;
        return 0;
    }
    *x_out = (int)(((long long)points * (long long)track_w) /
                   (long long)target_points);
    return 0;
}

/* ========================================================================== *
 * 扣分确认环 additive seam 实现（TaskPackage 261128-pfd-device-confirm；契约
 * §1.3⑨ points_confirm + §四 kidpal_points_confirm；seam 权威 = firmware/main/test/
 * points_deduct_confirm.acceptance.c [A2]/[B2]/[B3]/[B7]）。
 * 上方 K0/K2/K4 实现零触碰——只增不改/移。设备零本地算余额、零本地扣分、零乐观更新。
 * ========================================================================== */

/* [A2] points_confirm 载荷 shape fail-closed（契约 §1.3⑨ 五键）。 */
int kidpal_points_confirm_parse(const char *data_json, kidpal_points_confirm_t *out)
{
    kpt_cursor c;
    int seen_id = 0, seen_points = 0, seen_reason = 0, seen_bal = 0, seen_tmo = 0;
    long v = 0;

    if (data_json == NULL || out == NULL) {
        return -1; /* NULL 载荷 / NULL out -> 显式降级 */
    }
    memset(out, 0, sizeof(*out));

    c.s = data_json;
    c.pos = 0;
    kpt_ws(&c);
    if (kpt_peek(&c) != '{') {
        return -1; /* 非 JSON 对象（标量 / 数组）一律拒收 */
    }
    c.pos++;
    kpt_ws(&c);
    if (kpt_peek(&c) == '}') {
        return -1; /* {} 缺全部五键 */
    }
    for (;;) {
        char key[KPT_KEY_BUF];
        char d;

        kpt_ws(&c);
        if (!kpt_string(&c, key, sizeof(key))) {
            return -1;
        }
        kpt_ws(&c);
        if (kpt_peek(&c) != ':') {
            return -1;
        }
        c.pos++;
        kpt_ws(&c);
        if (strcmp(key, "command_id") == 0) {
            if (kpt_peek(&c) != '"') {
                return -1; /* command_id 必须为字符串 */
            }
            if (!kpt_string(&c, out->command_id, sizeof(out->command_id))) {
                return -1;
            }
            seen_id = 1;
        } else if (strcmp(key, "points") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1; /* 必须为整数（字符串/小数/非数一律拒） */
            }
            out->points = (int)v;
            seen_points = 1;
        } else if (strcmp(key, "reason") == 0) {
            if (kpt_peek(&c) != '"') {
                return -1; /* reason 必须为字符串 */
            }
            if (!kpt_string(&c, out->reason, sizeof(out->reason))) {
                return -1;
            }
            seen_reason = 1;
        } else if (strcmp(key, "balance_after") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->balance_after = (int)v;
            seen_bal = 1;
        } else if (strcmp(key, "timeout_sec") == 0) {
            if (!kpt_int(&c, &v)) {
                return -1;
            }
            out->timeout_sec = (int)v;
            seen_tmo = 1;
        } else if (strcmp(key, "restore") == 0) {
            /* restore 不适用：points_confirm 是前台覆盖层演出帧，不属恢复性数据更新
             * （契约 §1.3⑨「restore 不适用」——出现 data.restore 键即拒收）。 */
            return -1;
        } else {
            /* 未知扩展字段忽略、不消费（additive 纪律）。 */
            if (!kpt_skip_value(&c)) {
                return -1;
            }
        }
        kpt_ws(&c);
        d = kpt_peek(&c);
        if (d == ',') {
            c.pos++;
            continue;
        }
        if (d == '}') {
            c.pos++;
            break;
        }
        return -1;
    }
    kpt_ws(&c);
    if (c.s[c.pos] != '\0') {
        return -1; /* 尾部垃圾 = 畸形 JSON */
    }
    if (!seen_id || out->command_id[0] == '\0') {
        return -1; /* command_id 必带且非空（front 建立的唯一键） */
    }
    if (!seen_points || out->points <= 0) {
        return -1; /* points 必须为正整数（扣分绝对值） */
    }
    if (!seen_reason || out->reason[0] == '\0') {
        return -1; /* 事由必填（非空） */
    }
    if (!seen_bal || out->balance_after < 0) {
        return -1; /* 预览余额护栏保证不为负，负值 = 违反契约 */
    }
    if (!seen_tmo || out->timeout_sec <= 0) {
        return -1; /* timeout_sec 必须为正整数 */
    }
    return 0;
}

/* [B2] 三手势闭集（与 kidpal_points_delete_confirm_decide 同族同形）。 */
int kidpal_points_confirm_decide(int gesture)
{
    switch (gesture) {
        case KPTS_CONFIRM_GESTURE_KEY_SHORT:   return KPTS_CONFIRM_ACT_OK;
        case KPTS_CONFIRM_GESTURE_BOOT_SHORT:
        case KPTS_CONFIRM_GESTURE_BOOT_DOUBLE:
        case KPTS_CONFIRM_GESTURE_BOOT_LONG:   return KPTS_CONFIRM_ACT_CANCEL;
        default:                               return KPTS_CONFIRM_ACT_NONE; /* 其余不响应 */
    }
}

/* [B3] timeout_sec 静默取消（timeout_ms 由调用方取帧内 timeout_sec*1000 注入）。 */
int kidpal_points_confirm_idle_step(unsigned long *idle_ms, unsigned long dt_ms,
                                    unsigned long timeout_ms)
{
    if (idle_ms == NULL) {
        return -1;
    }
    *idle_ms += dt_ms;
    return (*idle_ms >= timeout_ms) ? 1 : 0;
}

/* [B3] 超时决策恒 CANCEL——超时绝不能等于确认（fail-dangerous 守卫）。 */
int kidpal_points_confirm_timeout_decision(void)
{
    return KPTS_CONFIRM_ACT_CANCEL;
}

/* [B7] 有界重发（镜像 delete 族：tries<MAX && age>=RESEND_MS -> 1）。 */
int kidpal_points_confirm_resend_due(int tries, uint32_t age_ms)
{
    if (tries >= KPTS_CONFIRM_RESEND_MAX) {
        return 0; /* 上限后停发，不假删 */
    }
    return (age_ms >= KPTS_CONFIRM_RESEND_MS) ? 1 : 0;
}

/* [B7] 隐式 ack 对账：权威 points_home 帧到达即冲销 pending、停重发。 */
int kidpal_points_confirm_reconcile_hit(const char *pending_command_id,
                                        const kidpal_points_home_t *frame)
{
    if (pending_command_id == NULL || frame == NULL) {
        return -1;
    }
    if (pending_command_id[0] == '\0') {
        return 0; /* 无 pending，无需冲销 */
    }
    /* pending 非空且收到权威 points_home 帧 = 隐式 ack 到达（落账结果由 points_home
     * 承载）——停止重发并冲销 pending。设备不据 preview balance_after 自证，只认帧。 */
    return 1;
}
