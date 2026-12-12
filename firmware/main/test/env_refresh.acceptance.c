/*
 * Frozen acceptance tests — TaskPackage 261212-home-env-battery-periodic-refresh
 * (subsystem: firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc
 *  + firmware/main/env_sensor.{h,c} · rigor=lite, riskTier=medium).
 *
 * Story: S-F1.1 · 常显首页看「接下来干嘛」——AC1（辅助条温/湿度/电量为当前读数）
 * + AC4（断网时本地照常显示）。本包不改变版式/图标/布局优先级，只令辅助条的温湿度
 * 与电量从「开机一次快照」改为随周期节拍（分钟）本地重读重注入：温湿度与电量均为
 * 设备本地直读，刷新不依赖网络，断网时照常续鲜（AC4 语义落点）。语义权威 = plan.md
 * （/triage-change 2026-12-12，architect 比例化 review 裁 ②单包 Lite / medium /
 * human-ad-hoc + human 触点①确认），§7「技术方案（planner+architect 预评）」优先于
 * 前文（含对 §5.1 取整向量的更正：0x6666 无判别力，改用 0x6665）。
 *
 * ===========================================================================
 * Frozen seam contract pinned by this file（builder implements，本文件只读扫真实工作
 * 树 + weak 哨兵行为级验证；「home =」为冻结落点）:
 *
 *   [S1] 纯逻辑环境缝单源（home = firmware/main/env_sensor.h + firmware/main/env_sensor.c,
 *        新建；C linkage、零芯片依赖、零 ESP-IDF include——host_app linux target 与
 *        设备树同源，接线见两侧 CMakeLists）。冻结签名（本文件顶部原型为准，四函数）:
 *         int kidpal_env_crc8(const uint8_t *data, int len);
 *              -- Sensirion CRC-8：多项式 0x31、初值 0xFF、refin/refout=false、
 *                 xorout=0；对 data[0..len-1] 返回 0..255。{0xBE,0xEF} -> 0x92
 *                 （手册示例值）；len 必须被尊重（len=1 只算首字节）。
 *         int kidpal_env_decode(const uint8_t rx[6], int *temp_c, int *rh_pct);
 *              -- rx = {T_MSB,T_LSB,T_CRC,R_MSB,R_LSB,R_CRC}。先校验 rx[2]（覆盖
 *                 rx[0..1]）与 rx[5]（覆盖 rx[3..4]），任一 CRC 不过 -> 返回 0；
 *                 校验通过后按 T = -45 + 175*Traw/65535、RH = 100*Rraw/65535 换算并
 *                 四舍五入到最近整数（正负数皆正确）；温度超出 [-40,60] 或湿度超出
 *                 [0,100] -> 返回失败（非 1，不钳位）。成功返回 1。
 *         int kidpal_env_fail_step(int prev_failures, int read_ok);
 *              -- 读成功（read_ok!=0）归零 -> 0；读失败加一并封顶（有固定上界，达上界
 *                 后不再增长）。上界须 >= 3（否则第 3 次失败不可达应隐藏态）。
 *         int kidpal_env_stale(int consecutive_failures);
 *              -- 连续失败达到 3 返回 1（应隐藏）；< 3 返回 0。
 *        设备侧消费（真机接线，见 [S2]）: 板文件 ReadShtc3 经 kidpal_env_crc8 +
 *        kidpal_env_decode 完成校验与换算；RefreshEnv 经 kidpal_env_fail_step +
 *        kidpal_env_stale 维护 s_env_ok 显隐。
 *
 *   [S2] 板级周期刷新 + SHTC3 读后睡眠（home = waveshare-s3-rlcd-4.2.cc）:
 *        TimeSyncPeriodicLoop 循环体内、紧跟 ReinjectRtcTime(); 之后调用 RefreshEnv()
 *        与 RefreshBattery()；两者都经 Application::GetInstance().Schedule 按值捕获把
 *        kidpal_render_node_inject_env / kidpal_render_node_inject_battery 派回主循环
 *        task（渲染态写点只在主 task，无跨任务竞争，照搬 ReinjectRtcTime 先例）。
 *        ReadShtc3 读回成功后先发睡眠命令（0xB098），再调 kidpal_env_decode；测量等待
 *        由 12 ms 加大到 20 ms。温/湿/电三注入点计数下界见 TEST 3。
 *
 * ---------------------------------------------------------------------------
 * Coverage map (acceptanceRef -> test):
 *   coverage: EBR-A1（S-F1.1-AC1 辅助条温/湿度为当前读数）-> TEST 1：CRC 锚定向量
 *             + §7.1 全换算/取整向量（含判别新旧取整的 0x6665、湿度 0x48F6->29）+
 *             CRC 不符返回失败 + 换算越界返回失败且不钳位。行为级（host 可判）。
 *   coverage: EBR-A2（温湿度读失败保留/隐藏策略）-> TEST 2：读成功归零 + 失败递增并
 *             封顶 + 连续第 3 次判为应隐藏 + 读成功即恢复。行为级（host 可判）。
 *   coverage: EBR-A3（S-F1.1-AC1 辅助条值续鲜 + S-F1.1-AC4 断网本地续鲜）-> TEST 3：
 *             板文件周期刷新接线（循环区内、ReinjectRtcTime 之后）+ Schedule 派发 +
 *             ReadShtc3 消费 kidpal_env_decode + 睡眠命令在读回之后 + 旧截断写法与
 *             错误注释 0x7852 消失 + env_sensor.h 带 extern "C" 守卫。机制级/源锚代理
 *             （host 无法渲染真帧，真机行为 deferred EBR-A5-DEV）。
 *   coverage: EBR-A4 -> suiteGate（既有 host 套件零新增红；不写用例，由套件级判读承载）。
 *   coverage: EBR-A5-DEV -> 真机目检（live-manual），清单见 plan.md §5.2，不写用例。
 *
 * ---------------------------------------------------------------------------
 * 强度申报（契约条目 -> 承载断言 -> 性质档；acceptance-evidence 纪律）:
 *   S-F1.1 AC1（辅助条温/湿度/电量为当前读数）-> EBR-A1/A2 行为级（纯函数决策表，
 *     host 可判）+ EBR-A3 机制级（周期刷新接线结构在世）；真机渲染与数值随环境变化 =
 *     EBR-A5-DEV（证据缺口 = host 无法渲染 lvgl 真帧与驱动真实传感器，显式挂设备轮，
 *     不以 host 伪证顶替）。
 *   S-F1.1 AC4（断网本地照常显示）-> EBR-A3 机制级：刷新落在本地周期循环（不引用任何
 *     网络/SNTP/服务端符号），故不依赖联网即可续鲜；端到端「断网时数值仍在变」=
 *     EBR-A5-DEV。
 *   行为等价假设（显式化）:
 *     ① 「纯函数 kidpal_env_decode 的 CRC/换算/取整 = 板级 ReadShtc3 真实读路径的校验
 *        与换算」——若 builder 在板文件旁路自写换算而不经 kidpal_env_decode，TEST 3
 *        tooth ReadShtc3 消费断言红。
 *     ② 「Application::GetInstance().Schedule 派发 = 渲染态写点回到主循环 task（无跨
 *        任务竞争）」为结构代理（钉形态不钉措辞：Schedule( 与非 App 单例的自动变量形态
 *        都满足）；真机无竞争由 EBR-A5-DEV 串口日志（跨分钟边界无 I2C 报错）间接观察。
 *     ③ 温湿度「读失败保留上次值、连续 3 次隐藏、读成功即恢复」由 kidpal_env_fail_step +
 *        kidpal_env_stale 的决策表承载；板级把两函数接进 RefreshEnv 由 TEST 3 文件存在
 *        断言承载（不钉板级逐行逻辑，逻辑单源在纯函数）。
 *   弱于契约处缺口 = 真机「数值确实随环境每分钟变化」「电量与充电态随插拔变化」仅设备轮
 *     可证，显式挂账 EBR-A5-DEV。
 *
 * ---------------------------------------------------------------------------
 * DEFERRED（真机半，挂设备轮窗口，human 在场；plan.md §5.2 为唯一清单）:
 *   - EBR-A5-DEV：① 连续观察至少 3 个分钟边界，两种刷新日志出现、首页数值可变；
 *     ② 对传感器呼气/捏住，两分钟内温湿度对应变化并回落；③ 插拔 USB 电源，两分钟内
 *     充电态与百分比变化；④ 播放音频跨分钟边界，无 codec I2C 报错、无 ADC 读错误；
 *     ⑤ 与参考温度计对比读数偏差。
 *
 * ---------------------------------------------------------------------------
 * BUILDER DUTY 清单（接线 + 实现落点）:
 *   1) 新建 firmware/main/env_sensor.h（C linkage / extern "C" 守卫）+ env_sensor.c：
 *      按 [S1] 冻结四函数实现（纯逻辑、零芯片依赖、零 ESP-IDF include）。
 *      取整零依赖写法 (int)(x >= 0.0f ? x + 0.5f : x - 0.5f)，分母 65535.0f。
 *   2) firmware/main/CMakeLists.txt：SOURCES 加 "env_sensor.c"（设备构建接线）。
 *   3) waveshare-s3-rlcd-4.2.cc：ReadShtc3 读回成功后先发睡眠命令 0xB098、再调
 *      kidpal_env_decode；测量等待 esp_rom_delay_us(12000) -> esp_rom_delay_us(20000)；
 *      删除 static_cast<int>(tc) 与 static_cast<int>(rh + 0.5f)；修正注释里的 0x7852。
 *      新增私有 RefreshEnv()/RefreshBattery()：函数体放在 ReinjectRtcTime() 之后、
 *      R4-1 注释块与 #define KIDPAL_TS_INJECT_AFTER_BOUNDARY_MS 之前（勿插在
 *      TimeSyncPeriodicLoop 与 TimeSyncPeriodicTaskTramp 之间——会被既有切区吞入）。
 *      TimeSyncPeriodicLoop 循环体 ReinjectRtcTime(); 之后追加两调用。
 *   4) host 接线：firmware/main/test/host_app/main/CMakeLists.txt 的 HOST_ACCEPTANCE_SRCS
 *      加 "../../../env_sensor.c" 与 "../../env_refresh.acceptance.c"，两行都必须排在
 *      "../../host_infra_smoke.acceptance.c" 之前（smoke 末位 = 最先执行）。
 *   5) mutation 自证（mutationRequired=true）：变异名不得保留被测符号原字面为子串。
 *      建议最小变异见 taskpackage.mutationEvidence（planner 回填）。
 *
 * ---------------------------------------------------------------------------
 * RED baseline 判读口径（freeze 相位, acceptance-author 2026-12-12 实跑）:
 *   通道一（新验收文件独立红；C 类实编 + 实跑，DEV-GOVERNANCE 验收测试纪律 §4/§3）:
 *     cd firmware/main/test/acceptance/red-baseline
 *     gcc -std=c11 -Wall -Wextra -I. -o /tmp/ebr_red ../../env_refresh.acceptance.c runner.c
 *     cd <repo root>; /tmp/ebr_red   （exit code = 失败 TEST_CASE 数，期望 3 红）
 *     编译通道 error 为零（验收文件本身可编译）; 实跑红定性:
 *       - TEST 1/2 红 = [S1] 四函数 weak 哨兵（frozen seam not implemented，真实缺失）;
 *       - TEST 3 红 = 板文件尚无周期刷新接线（RefreshEnv/RefreshBattery 不存在、注入点
 *         计数不足、kidpal_env_decode 未消费、睡眠命令未落、旧截断/0x7852 仍在）且
 *         env_sensor.h 不存在——真实缺失行为红，非测试自身/环境错。
 *   通道二（既有 host 套件零偏移）:
 *     MSYS_NO_PATHCONV=1 wsl -d Ubuntu-24.04 -- bash firmware/main/test/host_app/espidf_wsl.sh build
 *     wsl -d Ubuntu-24.04 -- bash -lc 'cd /mnt/c/AI/KidPal-pod-channel && ./firmware/main/test/host_app/build/host_infra_test.elf'
 *     判读 = 已知存量红清单外的红为零（EBR-A4）。
 *
 * cwd 口径：结构断言以真实工作树扫描，root 自手持 cwd 定位（仓根 /
 * firmware/main/test/host_app 均可）。
 *
 * REVISION LOG（acceptance-author only; tighten-only discipline）:
 *   2026-12-12  initial freeze（acceptance-author, TaskPackage
 *               261212-home-env-battery-periodic-refresh）。三 TEST 钉 EBR-A1/A2/A3
 *               host 可判半；EBR-A4 suiteGate；真机半 deferred 设备轮（头注 DEFERRED，
 *               不伪造 host 证据）。取整判别向量用 0x6665（§7.1 更正，0x6666 无判别力）。
 * ------------------------------------------------------------------------ */

#include <unity.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <ctype.h>
#include <dirent.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <assert.h>
#include <stdarg.h>

/* -------------------------------------------------------------------------- *
 * [S1] 冻结签名原型（env_sensor.h 落地后语义一致；本文件先以原型 + weak 哨兵冻结，
 * builder 的 env_sensor.c 强定义覆盖哨兵。接线前哨兵返回专用值，红基线读作
 * 「frozen seam not implemented」——真实缺失行为红，绝非链接错误）。
 * ------------------------------------------------------------------------ */
int kidpal_env_crc8(const uint8_t *data, int len);
int kidpal_env_decode(const uint8_t rx[6], int *temp_c, int *rh_pct);
int kidpal_env_fail_step(int prev_failures, int read_ok);
int kidpal_env_stale(int consecutive_failures);

/* weak 哨兵（专用哨兵值落在各函数合法返回域之外）：
 *   crc8 合法 0..255 -> 哨兵 -1；decode 合法 {0,1} -> 哨兵 -2；
 *   fail_step 合法 0..cap -> 哨兵 -2；stale 合法 {0,1} -> 哨兵 -1。 */
__attribute__((weak)) int kidpal_env_crc8(const uint8_t *data, int len)
{
    (void)data; (void)len;
    return -1;
}
__attribute__((weak)) int kidpal_env_decode(const uint8_t rx[6], int *temp_c,
                                            int *rh_pct)
{
    (void)rx; (void)temp_c; (void)rh_pct;
    return -2;
}
__attribute__((weak)) int kidpal_env_fail_step(int prev_failures, int read_ok)
{
    (void)prev_failures; (void)read_ok;
    return -2;
}
__attribute__((weak)) int kidpal_env_stale(int consecutive_failures)
{
    (void)consecutive_failures;
    return -1;
}

/* -------------------------------------------------------------------------- *
 * 被扫文件（真实工作树，root 自手持 cwd 定位）。只扫板文件与明确点名的文件，不做
 * 全树计数（plan §7.3）。
 * ------------------------------------------------------------------------ */
#define ER_BOARD_CC "firmware/main/boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc"
#define ER_ENV_H    "firmware/main/env_sensor.h"

#define ER_MAX_PATH 1024
#define ER_MAX_READ (8u * 1024u * 1024u)

static char er_root[ER_MAX_PATH];
static int er_root_ready;

static int er_is_regular(const char *path)
{
    struct stat st;
    return stat(path, &st) == 0 && S_ISREG(st.st_mode);
}

static int er_locate_root(void)
{
    static const char *const cands[] = {
        ".", "..", "../..", "../../..", "../../../..", "../../../../..",
        "../../../../../.."
    };
    char probe[ER_MAX_PATH];

    if (er_root_ready) {
        return 1;
    }
    for (size_t i = 0; i < sizeof(cands) / sizeof(cands[0]); i++) {
        snprintf(probe, sizeof(probe), "%s/firmware/main/CMakeLists.txt", cands[i]);
        if (er_is_regular(probe)) {
            snprintf(er_root, sizeof(er_root), "%s", cands[i]);
            er_root_ready = 1;
            return 1;
        }
    }
    return 0;
}

static int er_rel(char *out, size_t cap, const char *rel)
{
    if (!er_locate_root()) {
        return 0;
    }
    if (rel[0] == '\0') {
        snprintf(out, cap, "%s", er_root);
        return 1;
    }
    snprintf(out, cap, "%s/%s", er_root, rel);
    return 1;
}

static int er_exists(const char *rel)
{
    char p[ER_MAX_PATH];
    return er_rel(p, sizeof(p), rel) && er_is_regular(p);
}

static char *er_read(const char *rel, size_t *out_len)
{
    char p[ER_MAX_PATH];
    FILE *f;
    long sz;
    char *buf;

    if (!er_rel(p, sizeof(p), rel)) {
        return NULL;
    }
    f = fopen(p, "rb");
    if (f == NULL) {
        return NULL;
    }
    if (fseek(f, 0, SEEK_END) != 0 || (sz = ftell(f)) < 0 ||
        (unsigned long)sz > ER_MAX_READ || fseek(f, 0, SEEK_SET) != 0) {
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
    if (out_len != NULL) {
        *out_len = (size_t)sz;
    }
    return buf;
}

static int er_count_in_file(const char *rel, const char *needle)
{
    char *buf;
    int count = 0;
    const char *h;
    size_t n;

    assert(needle != NULL);
    buf = er_read(rel, NULL);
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

/* Slice of rel from the FIRST occurrence of start_needle up to (exclusive) the first
 * occurrence of end_needle AFTER it (or EOF if absent). malloc'd, caller frees. */
static char *er_region_between(const char *rel, const char *start_needle,
                               const char *end_needle)
{
    char *buf = er_read(rel, NULL);
    char *s, *e;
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
    e = strstr(s + strlen(start_needle), end_needle);
    if (e == NULL) {
        e = buf + strlen(buf);
    }
    span = (size_t)(e - s);
    slice = (char *)malloc(span + 1);
    assert(slice != NULL);
    memcpy(slice, s, span);
    slice[span] = '\0';
    free(buf);
    return slice;
}

/* Slice from start_needle to the EARLIEST of several end needles after it (order-
 * independent region cut; used when two sibling function bodies can appear in any
 * order but both must be isolated). malloc'd, caller frees. */
static char *er_region_between_any(const char *rel, const char *start_needle,
                                   const char *const *end_needles, int nends)
{
    char *buf = er_read(rel, NULL);
    char *s;
    const char *after;
    const char *e = NULL;
    char *slice;
    size_t span;
    int i;

    if (buf == NULL) {
        return NULL;
    }
    s = strstr(buf, start_needle);
    if (s == NULL) {
        free(buf);
        return NULL;
    }
    after = s + strlen(start_needle);
    for (i = 0; i < nends; i++) {
        const char *c = strstr(after, end_needles[i]);
        if (c != NULL && (e == NULL || c < e)) {
            e = c;
        }
    }
    if (e == NULL) {
        e = buf + strlen(buf);
    }
    span = (size_t)(e - s);
    slice = (char *)malloc(span + 1);
    assert(slice != NULL);
    memcpy(slice, s, span);
    slice[span] = '\0';
    free(buf);
    return slice;
}

#define ER_REQUIRE_ROOT() TEST_ASSERT_TRUE_MESSAGE(er_locate_root(), \
    "EBR RED(infra): repo root not located from cwd — run the ELF from the repo root " \
    "or from firmware/main/test/host_app")

/* printf-style helper（动态诊断先格式化进静态缓冲再进单串断言宏）。 */
static char er_fm_buf[1024];
static const char *er_fm(const char *fmt, ...) __attribute__((format(printf, 1, 2)));
static const char *er_fm(const char *fmt, ...)
{
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(er_fm_buf, sizeof(er_fm_buf), fmt, ap);
    va_end(ap);
    return er_fm_buf;
}

/* weak 哨兵红统一判读：返回哨兵值 = frozen seam NOT implemented（builder 未落 [S1]），
 * 区别于行为表真红（实现落地但语义漂移）。 */
static void er_require_implemented(int v, int sentinel, const char *what)
{
    if (v == sentinel) {
        TEST_ASSERT_TRUE_MESSAGE(0, er_fm(
            "EBR RED(frozen seam): %s 未实现（weak 哨兵 %d）——builder 须落 "
            "firmware/main/env_sensor.{h,c} [S1] 四函数并接线 HOST_ACCEPTANCE_SRCS "
            "（BUILDER DUTY 1)/4)）", what, v));
    }
}

/* -------------------------------------------------------------------------- *
 * §7.1 冻结输入向量（CRC 按多项式 0x31 / 初值 0xFF 实算，acceptance-author 2026-12-12
 * 用独立脚本复核；换算是 -45+175*Traw/65535 与 100*Rraw/65535）。rx = 六字节
 * {T_MSB,T_LSB,T_CRC,R_MSB,R_LSB,R_CRC}。
 * ------------------------------------------------------------------------ */
/* 湿度填充 0x51EB（CRC 0xB9）换算 31.9997 -> 32。 */
static const uint8_t ER_RX_ROUND_DISC[6] = { 0x66, 0x65, 0xC0, 0x51, 0xEB, 0xB9 }; /* 24.9973 -> 25(截断24) */
static const uint8_t ER_RX_NORMAL[6]     = { 0x66, 0x67, 0xA2, 0x51, 0xEB, 0xB9 }; /* 25.0027 -> 25 */
static const uint8_t ER_RX_NEG_TOWARD[6] = { 0x41, 0x33, 0x6A, 0x51, 0xEB, 0xB9 }; /* -0.4295 -> 0 */
static const uint8_t ER_RX_NEG_AWAY[6]   = { 0x40, 0xE8, 0x70, 0x51, 0xEB, 0xB9 }; /* -0.6298 -> -1 */
static const uint8_t ER_RX_NEG_INT[6]    = { 0x1E, 0xB8, 0x84, 0x51, 0xEB, 0xB9 }; /* -24.0005 -> -24 */
/* 温度填充 0x6667（CRC 0xA2）换算 25.0027 -> 25。 */
static const uint8_t ER_RX_HUM_51EC[6]   = { 0x66, 0x67, 0xA2, 0x51, 0xEC, 0x2E }; /* 32.0012 -> 32 */
static const uint8_t ER_RX_HUM_48F6[6]   = { 0x66, 0x67, 0xA2, 0x48, 0xF6, 0x1B }; /* 28.5008 -> 29(截断28) */
/* 越界（温度 -45 / 130，越 [-40,60]）。 */
static const uint8_t ER_RX_TEMP_LO[6]    = { 0x00, 0x00, 0x81, 0x51, 0xEB, 0xB9 }; /* -45 -> fail */
static const uint8_t ER_RX_TEMP_HI[6]    = { 0xFF, 0xFF, 0xAC, 0x51, 0xEB, 0xB9 }; /* 130 -> fail */
/* CRC 不符（各改一个 CRC 字节）。 */
static const uint8_t ER_RX_CRC_T_BAD[6]  = { 0x66, 0x67, 0xA3, 0x51, 0xEB, 0xB9 }; /* T_CRC 错 */
static const uint8_t ER_RX_CRC_H_BAD[6]  = { 0x66, 0x67, 0xA2, 0x51, 0xEB, 0xB8 }; /* R_CRC 错 */

/* -------------------------------------------------------------------------- *
 * TEST 1 — EBR-A1 行为半：CRC-8 校验 + 温湿度换算取整决策表。
 * RED today: env_sensor.c 未落（weak 哨兵 -1 / -2）。
 * ------------------------------------------------------------------------ */
/* coverage: EBR-A1 -- S-F1.1-AC1 辅助条温/湿度为当前读数：CRC 锚定 {0xBE,0xEF}->0x92 + len 尊重 + §7.1 全换算/取整向量(0x6665 判别新旧取整/湿度 0x48F6->29) + CRC 不符返回 0 + 越界返回失败不钳位 */
TEST_CASE("环境刷新: CRC校验+温湿度换算取整决策表 (EBR-A1)",
          "[env_refresh][EBR-A1][behavior]")
{
    static const uint8_t cn_anchor[2] = { 0xBE, 0xEF };
    static const uint8_t cn_anchor1[1] = { 0xBE };
    static const struct {
        const uint8_t *rx;
        const char *name;
        int temp;
        int rh;
    } ok_tbl[] = {
        { ER_RX_ROUND_DISC, "0x6665 取整判别(旧截断=24)", 25, 32 },
        { ER_RX_NORMAL,     "0x6667 正常值",              25, 32 },
        { ER_RX_NEG_TOWARD, "0x4133 负数向零侧",           0, 32 },
        { ER_RX_NEG_AWAY,   "0x40E8 负数离零侧",          -1, 32 },
        { ER_RX_NEG_INT,    "0x1EB8 负整数",             -24, 32 },
        { ER_RX_HUM_51EC,   "湿度 0x51EC 32.0012",        25, 32 },
        { ER_RX_HUM_48F6,   "湿度 0x48F6 28.5008->29",    25, 29 },
    };
    size_t i;
    int t, r, rc;

    /* tooth 0: 哨兵判读（frozen seam 在世义务）。 */
    er_require_implemented(kidpal_env_crc8(cn_anchor, 2), -1, "kidpal_env_crc8");
    er_require_implemented(kidpal_env_decode(ER_RX_NORMAL, &t, &r), -2,
                           "kidpal_env_decode");

    /* tooth 1: CRC 锚定向量 {0xBE,0xEF} -> 0x92（手册示例值）+ len 被尊重。 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_crc8(cn_anchor, 2) == 0x92,
        er_fm("EBR-A1 RED: crc8({0xBE,0xEF})=%d 期望 0x92——Sensirion CRC-8(0x31/"
              "初值0xFF) 语义漂移", kidpal_env_crc8(cn_anchor, 2)));
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_crc8(cn_anchor1, 1) == 0x0C,
        er_fm("EBR-A1 RED: crc8({0xBE},len=1)=%d 期望 0x0C——len 未生效（多算了字节或"
              "长度未传入）", kidpal_env_crc8(cn_anchor1, 1)));

    /* tooth 2: 换算+四舍五入决策表（§7.1 全向量；成功返回 1 且值正确）。 */
    for (i = 0; i < sizeof(ok_tbl) / sizeof(ok_tbl[0]); i++) {
        t = -999;
        r = -999;
        rc = kidpal_env_decode(ok_tbl[i].rx, &t, &r);
        TEST_ASSERT_TRUE_MESSAGE(rc == 1,
            er_fm("EBR-A1 RED: decode(%s) 返回 %d 期望 1（CRC 应通过、值应有效）——"
                  "校验或换算失败", ok_tbl[i].name, rc));
        TEST_ASSERT_TRUE_MESSAGE(t == ok_tbl[i].temp,
            er_fm("EBR-A1 RED: decode(%s) temp=%d 期望 %d——温度换算/取整语义漂移",
                  ok_tbl[i].name, t, ok_tbl[i].temp));
        TEST_ASSERT_TRUE_MESSAGE(r == ok_tbl[i].rh,
            er_fm("EBR-A1 RED: decode(%s) rh=%d 期望 %d——湿度换算/取整语义漂移",
                  ok_tbl[i].name, r, ok_tbl[i].rh));
    }

    /* tooth 3: 取整判别（显式；0x6665 换算 24.9973，旧截断得 24、新取整得 25）。 */
    t = -999; r = -999;
    rc = kidpal_env_decode(ER_RX_ROUND_DISC, &t, &r);
    TEST_ASSERT_TRUE_MESSAGE(rc == 1 && t == 25,
        er_fm("EBR-A1 RED: 0x6665 得 temp=%d（rc=%d）期望 25——四舍五入未落，仍是旧"
              "截断（24）；取整规则是 story 明示的显示变化点", t, rc));

    /* tooth 4: CRC 不符 -> 返回 0（温 CRC / 湿 CRC 各一）。 */
    t = -999; r = -999;
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_decode(ER_RX_CRC_T_BAD, &t, &r) == 0,
        "EBR-A1 RED: 温度 CRC 不符未返回 0——坏读数被当有效（CRC 校验未落/未生效）");
    t = -999; r = -999;
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_decode(ER_RX_CRC_H_BAD, &t, &r) == 0,
        "EBR-A1 RED: 湿度 CRC 不符未返回 0——坏读数被当有效（CRC 校验未落/未生效）");

    /* tooth 5: 换算越界 -> 返回失败（非 1），不钳位为边界值当有效。 */
    t = -999; r = -999;
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_decode(ER_RX_TEMP_LO, &t, &r) != 1,
        er_fm("EBR-A1 RED: 温度下限越界(-45) 被当成功（返回 1）——越界未拒、可能钳到 "
              "-40 当有效（陈旧显示陷阱）"));
    t = -999; r = -999;
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_decode(ER_RX_TEMP_HI, &t, &r) != 1,
        er_fm("EBR-A1 RED: 温度上限越界(130) 被当成功（返回 1）——越界未拒、可能钳到 "
              "60 当有效（陈旧显示陷阱）"));
}

/* -------------------------------------------------------------------------- *
 * TEST 2 — EBR-A2 行为半：读失败计数 + 陈旧判定决策表。
 * RED today: weak 哨兵 -2 / -1。
 * ------------------------------------------------------------------------ */
/* coverage: EBR-A2 -- 读失败计数与陈旧判定：读成功归零(任意 prev) + 失败递增(0->1,1->2) + 封顶(大 prev 恒定不增) + stale 阈值(<3=0,>=3=1) + 3 次连续失败进入应隐藏、读成功即恢复 */
TEST_CASE("环境刷新: 失败计数+陈旧判定决策表 (EBR-A2)",
          "[env_refresh][EBR-A2][behavior]")
{
    int f;
    int s50, s100;

    /* tooth 0: 哨兵判读。 */
    er_require_implemented(kidpal_env_fail_step(0, 0), -2, "kidpal_env_fail_step");
    er_require_implemented(kidpal_env_stale(3), -1, "kidpal_env_stale");

    /* tooth 1: 读成功归零（无论此前累计多少失败）。 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_fail_step(0, 1) == 0 &&
                                 kidpal_env_fail_step(1, 1) == 0 &&
                                 kidpal_env_fail_step(9, 1) == 0,
        "EBR-A2 RED: fail_step(_,成功) 未归零——一次读成功不能恢复显隐（温湿度持续"
        "隐藏不恢复）");

    /* tooth 2: 失败递增（上界 >= 3，故 0->1、1->2 必须精确）。 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_fail_step(0, 0) == 1,
        er_fm("EBR-A2 RED: fail_step(0,失败)=%d 期望 1——失败未计数",
              kidpal_env_fail_step(0, 0)));
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_fail_step(1, 0) == 2,
        er_fm("EBR-A2 RED: fail_step(1,失败)=%d 期望 2——失败递增断裂",
              kidpal_env_fail_step(1, 0)));

    /* tooth 3: 封顶（大 prev 处恒定，不再增长——无界增长会溢出/失真）。 */
    s50 = kidpal_env_fail_step(50, 0);
    s100 = kidpal_env_fail_step(100, 0);
    TEST_ASSERT_TRUE_MESSAGE(s50 == s100 && s50 >= 1 && s50 <= 50,
        er_fm("EBR-A2 RED: fail_step 未封顶 fail_step(50)=%d fail_step(100)=%d——"
              "失败计数无界增长", s50, s100));

    /* tooth 4: stale 阈值（<3 不隐藏，>=3 应隐藏）。 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_stale(0) == 0 && kidpal_env_stale(1) == 0 &&
                                 kidpal_env_stale(2) == 0,
        "EBR-A2 RED: stale(<3) 被判应隐藏——读数一失败就隐藏（尚无保留策略）");
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_stale(3) == 1 && kidpal_env_stale(4) == 1 &&
                                 kidpal_env_stale(100) == 1,
        "EBR-A2 RED: stale(>=3) 未判应隐藏——连续失败超过 3 次仍显示陈旧值（human "
        "触点①：连续 3 次失败后隐藏）");

    /* tooth 5: 集成——3 次连续失败进入应隐藏，一次读成功即恢复。 */
    f = 0;
    f = kidpal_env_fail_step(f, 0); /* 1 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_stale(f) == 0, "EBR-A2 RED: 第 1 次失败即隐藏");
    f = kidpal_env_fail_step(f, 0); /* 2 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_stale(f) == 0, "EBR-A2 RED: 第 2 次失败即隐藏");
    f = kidpal_env_fail_step(f, 0); /* 3 */
    TEST_ASSERT_TRUE_MESSAGE(kidpal_env_stale(f) == 1,
        er_fm("EBR-A2 RED: 连续第 3 次失败后 fail_step=%d 但 stale 未判应隐藏——"
              "3 次隐藏阈值未落地（或封顶 < 3 不可达）", f));
    f = kidpal_env_fail_step(f, 1); /* 成功归零 */
    TEST_ASSERT_TRUE_MESSAGE(f == 0 && kidpal_env_stale(f) == 0,
        er_fm("EBR-A2 RED: 隐藏后读成功未恢复（fail_step=%d）——温湿度无法自愈再现",
              f));
}

/* -------------------------------------------------------------------------- *
 * TEST 3 — EBR-A3 结构半：板级周期刷新接线 + SHTC3 读后睡眠 + CRC 消费 + 旧写法
 * 退役 + env_sensor.h C-linkage 守卫。
 * RED today: 板文件无 RefreshEnv/RefreshBattery、注入/读点计数不足、kidpal_env_decode
 * 未消费、睡眠命令未落、旧截断 static_cast<int>(tc) 与 0x7852 仍在；env_sensor.h 不存在。
 * ------------------------------------------------------------------------ */
/* coverage: EBR-A3 -- S-F1.1-AC1 辅助条值续鲜 / S-F1.1-AC4 断网本地续鲜：TimeSyncPeriodicLoop 区内 RefreshEnv/RefreshBattery 位于 ReinjectRtcTime 之后 + Schedule 派发走 App 单例 + ReadShtc3 区消费 kidpal_env_decode + 睡眠命令(0xB098)在 i2c_master_receive 之后 + 旧截断/0x7852 零命中 + env_sensor.h extern"C" 守卫 + 读点/注入点计数下界 */
TEST_CASE("环境刷新: 板级周期刷新接线+读后睡眠+CRC消费+旧写法退役 (EBR-A3)",
          "[env_refresh][EBR-A3][structural]")
{
    static const char *const env_ends[] = {
        "void RefreshBattery(",
        "#define KIDPAL_TS_INJECT_AFTER_BOUNDARY_MS",
        "void TimeSyncPeriodicLoop(",
    };
    static const char *const bat_ends[] = {
        "void RefreshEnv(",
        "#define KIDPAL_TS_INJECT_AFTER_BOUNDARY_MS",
        "void TimeSyncPeriodicLoop(",
    };
    char *loop, *envf, *batf, *readf, *hbuf;
    const char *re, *env, *bat, *recv;
    int n;

    ER_REQUIRE_ROOT();

    /* tooth 0: 扫描器自检（防假绿）。 */
    TEST_ASSERT_TRUE_MESSAGE(er_exists(ER_BOARD_CC),
        "EBR-A3 RED(infra): scanner cannot see the board file — 扫描器失灵");
    TEST_ASSERT_FALSE_MESSAGE(er_exists("firmware/main/__ebr_no_such__.cc"),
        "EBR-A3 RED(infra): scanner reports a nonexistent file as present");
    TEST_ASSERT_TRUE_MESSAGE(er_count_in_file(ER_BOARD_CC, "__ebr_no_such_needle__") == 0,
        "EBR-A3 RED(infra): count matched a needle that cannot exist — 负向断言会假绿");

    /* tooth 1: 循环区——RefreshEnv/RefreshBattery 在 TimeSyncPeriodicLoop 区内、
     * 且都排在 ReinjectRtcTime( 之后（刷新不得抢在 RTC 重注入之前）。 */
    loop = er_region_between(ER_BOARD_CC, "void TimeSyncPeriodicLoop()",
                             "static void TimeSyncPeriodicTaskTramp");
    TEST_ASSERT_NOT_NULL_MESSAGE(loop,
        "EBR-A3 RED(infra): TimeSyncPeriodicLoop 函数区切取失败——节拍循环被改动"
        "（锚漂移须复核; 本齿禁整函数退役绕过）");
    if (loop != NULL) {
        re  = strstr(loop, "ReinjectRtcTime(");
        env = strstr(loop, "RefreshEnv(");
        bat = strstr(loop, "RefreshBattery(");
        TEST_ASSERT_NOT_NULL_MESSAGE(re,
            "EBR-A3 RED: TimeSyncPeriodicLoop 区内无 ReinjectRtcTime(——既有 RTC 重注入"
            "被移出循环（本包零触碰既有时间注入）");
        TEST_ASSERT_NOT_NULL_MESSAGE(env,
            "EBR-A3 RED: TimeSyncPeriodicLoop 区内未调用 RefreshEnv——温湿度未接上分钟"
            "节拍（首页温湿度仍冻结在开机值）");
        TEST_ASSERT_NOT_NULL_MESSAGE(bat,
            "EBR-A3 RED: TimeSyncPeriodicLoop 区内未调用 RefreshBattery——电量未接上"
            "分钟节拍（首页电量仍冻结在开机值）");
        if (re != NULL && env != NULL && bat != NULL) {
            TEST_ASSERT_TRUE_MESSAGE(re < env && re < bat,
                "EBR-A3 RED: 两种刷新未排在 ReinjectRtcTime( 之后——SHTC3 读最坏约 600ms,"
                "排在其前会推迟 RTC 时间重注入（plan §3.1 时序裁定）");
        }
        free(loop);
    }

    /* tooth 2: 注入经 Application::GetInstance().Schedule 派发回主循环 task（渲染态
     * 写点只在主 task，无跨任务竞争）——两个刷新函数体内各自 [App 单例 + Schedule( +
     * 对应 inject 调用] 同区出现。钉形态不钉措辞（自动变量形态 `auto& app` 亦满足）。 */
    envf = er_region_between_any(ER_BOARD_CC, "void RefreshEnv(", env_ends, 3);
    TEST_ASSERT_NOT_NULL_MESSAGE(envf,
        "EBR-A3 RED: 板文件无 RefreshEnv() 函数体——温湿度周期刷新函数未落"
        "（BUILDER DUTY 3)）");
    if (envf != NULL) {
        TEST_ASSERT_TRUE_MESSAGE(strstr(envf, "Application::GetInstance()") != NULL &&
                                     strstr(envf, "Schedule(") != NULL,
            "EBR-A3 RED: RefreshEnv 未经 Application::GetInstance().Schedule 派发——"
            "渲染态注入不在主循环 task, 周期 task 直接写渲染态（跨任务竞争）");
        TEST_ASSERT_TRUE_MESSAGE(strstr(envf, "kidpal_render_node_inject_env(") != NULL,
            "EBR-A3 RED: RefreshEnv 未注入 kidpal_render_node_inject_env——温湿度重读"
            "后不回首页（值不续鲜）");
        TEST_ASSERT_TRUE_MESSAGE(strstr(envf, "kidpal_env_fail_step(") != NULL &&
                                     strstr(envf, "kidpal_env_stale(") != NULL,
            "EBR-A3 RED: RefreshEnv 未消费 kidpal_env_fail_step/kidpal_env_stale——"
            "读失败保留/隐藏策略未接进板级（陈旧值不会隐藏、不会恢复）");
        free(envf);
    }
    batf = er_region_between_any(ER_BOARD_CC, "void RefreshBattery(", bat_ends, 3);
    TEST_ASSERT_NOT_NULL_MESSAGE(batf,
        "EBR-A3 RED: 板文件无 RefreshBattery() 函数体——电量周期刷新函数未落"
        "（BUILDER DUTY 3)）");
    if (batf != NULL) {
        TEST_ASSERT_TRUE_MESSAGE(strstr(batf, "Application::GetInstance()") != NULL &&
                                     strstr(batf, "Schedule(") != NULL,
            "EBR-A3 RED: RefreshBattery 未经 Application::GetInstance().Schedule 派发——"
            "电量注入不在主循环 task（跨任务竞争）");
        TEST_ASSERT_TRUE_MESSAGE(
            strstr(batf, "kidpal_render_node_inject_battery(") != NULL &&
                strstr(batf, "ReadBatteryLevel(") != NULL,
            "EBR-A3 RED: RefreshBattery 未重读 ReadBatteryLevel 并注入 "
            "kidpal_render_node_inject_battery——电量不续鲜");
        free(batf);
    }

    /* tooth 3: ReadShtc3 区间内消费 kidpal_env_decode（CRC 校验 + 换算单源；旁路
     * 自写换算会令纯函数行为表失去对真读路径的约束力）。 */
    readf = er_region_between(ER_BOARD_CC, "bool ReadShtc3(", "void InitializeSensors()");
    TEST_ASSERT_NOT_NULL_MESSAGE(readf,
        "EBR-A3 RED(infra): ReadShtc3 函数区切取失败——读路径被改动（锚漂移须复核）");
    if (readf != NULL) {
        TEST_ASSERT_TRUE_MESSAGE(strstr(readf, "kidpal_env_decode(") != NULL,
            "EBR-A3 RED: ReadShtc3 未消费 kidpal_env_decode——CRC 校验与换算未接线"
            "（旁路自写换算, 行为等价假设 ①破坏）");

        /* tooth 4: 睡眠命令字面在 i2c_master_receive( 之后（读后才睡, 读前睡会读不到）。
         * 用切片位置而非全文计数。接受数组形态 {0xB0,0x98} 或字面 0xB098。 */
        recv = strstr(readf, "i2c_master_receive(");
        TEST_ASSERT_NOT_NULL_MESSAGE(recv,
            "EBR-A3 RED: ReadShtc3 区内无 i2c_master_receive(——读回结构被改（锚漂移）");
        if (recv != NULL) {
            const char *word = strstr(recv, "0xB098");
            const char *msb  = strstr(recv, "0xB0");
            const char *lsb  = strstr(recv, "0x98");
            TEST_ASSERT_TRUE_MESSAGE(word != NULL || (msb != NULL && lsb != NULL),
                "EBR-A3 RED: ReadShtc3 读回后未见睡眠命令 0xB098（0xB0+0x98 或 0xB098）"
                "——SHTC3 读后未进睡眠（待机功耗未降）");
        }

        /* tooth 5: 测量等待从 12ms 加大到 20ms（正常功耗模式测量时长）。 */
        TEST_ASSERT_TRUE_MESSAGE(strstr(readf, "esp_rom_delay_us(20000)") != NULL,
            "EBR-A3 RED: ReadShtc3 测量等待未改为 esp_rom_delay_us(20000)——12ms 对"
            "正常功耗模式测量时长不足（可能读到半完成数据）");
        TEST_ASSERT_TRUE_MESSAGE(strstr(readf, "esp_rom_delay_us(12000)") == NULL,
            "EBR-A3 RED: ReadShtc3 仍保留 esp_rom_delay_us(12000)——测量等待未加大");
        free(readf);
    }

    /* tooth 6: 读点/注入点计数下界（支撑『周期重读重注入』真实发生）。 */
    n = er_count_in_file(ER_BOARD_CC, "ReadShtc3(&");
    TEST_ASSERT_TRUE_MESSAGE(n >= 2,
        er_fm("EBR-A3 RED: 板级 ReadShtc3(& 调用点仅 %d 处（期望 >= 2: 开机 + 周期"
              "重读）——温湿度仍只开机读一次", n));
    n = er_count_in_file(ER_BOARD_CC, "kidpal_render_node_inject_env(");
    TEST_ASSERT_TRUE_MESSAGE(n >= 2,
        er_fm("EBR-A3 RED: 板级 kidpal_render_node_inject_env( 仅 %d 处（期望 >= 2: 开机"
              "+ 周期重注入）——首页温湿度仍吃开机快照", n));
    n = er_count_in_file(ER_BOARD_CC, "kidpal_render_node_inject_battery(");
    TEST_ASSERT_TRUE_MESSAGE(n >= 2,
        er_fm("EBR-A3 RED: 板级 kidpal_render_node_inject_battery( 仅 %d 处（期望 >= 2: "
              "开机 + 周期重注入）——首页电量仍吃开机快照", n));
    n = er_count_in_file(ER_BOARD_CC, "ReadBatteryLevel(&");
    TEST_ASSERT_TRUE_MESSAGE(n >= 3,
        er_fm("EBR-A3 RED: 板级 ReadBatteryLevel(& 调用点仅 %d 处（期望 >= 3: 开机注入 + "
              "chrome 轮询 + 周期重读）——电量周期读未接", n));

    /* tooth 7: 旧截断写法退役（static_cast<int>(tc) / static_cast<int>(rh ...) 零命中）。 */
    n = er_count_in_file(ER_BOARD_CC, "static_cast<int>(tc)");
    TEST_ASSERT_TRUE_MESSAGE(n == 0,
        er_fm("EBR-A3 RED: 板级 static_cast<int>(tc) 仍 %d 处——温度旧截断写法未删除"
              "（取整统一归 kidpal_env_decode）", n));
    n = er_count_in_file(ER_BOARD_CC, "static_cast<int>(rh");
    TEST_ASSERT_TRUE_MESSAGE(n == 0,
        er_fm("EBR-A3 RED: 板级 static_cast<int>(rh ...) 仍 %d 处——湿度旧换算写法未"
              "删除（取整统一归 kidpal_env_decode）", n));

    /* tooth 8: 错误注释字面 0x7852 消失（读路径命令字是 0x7866）。 */
    n = er_count_in_file(ER_BOARD_CC, "0x7852");
    TEST_ASSERT_TRUE_MESSAGE(n == 0,
        er_fm("EBR-A3 RED: 板级 0x7852 仍 %d 处——错误命令字注释未修正（实际发 0x7866）",
              n));

    /* tooth 9: env_sensor.h 世界 + extern "C" 守卫（C linkage，host/设备同源）。 */
    TEST_ASSERT_TRUE_MESSAGE(er_exists(ER_ENV_H),
        "EBR-A3 RED: firmware/main/env_sensor.h 不存在——[S1] 纯逻辑环境缝头文件未落"
        "（BUILDER DUTY 1)）");
    hbuf = er_read(ER_ENV_H, NULL);
    if (hbuf != NULL) {
        TEST_ASSERT_TRUE_MESSAGE(strstr(hbuf, "extern \"C\"") != NULL,
            "EBR-A3 RED: env_sensor.h 缺 extern \"C\" 守卫——C/C++ 链接不一致（板文件是 "
            ".cc，host 是 C，符号会被名字修饰错配）");
        free(hbuf);
    }
}