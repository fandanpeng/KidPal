/*
 * 纯逻辑环境传感器缝单源实现（TaskPackage 261212-home-env-battery-periodic-refresh,
 * seam [S1]）。零芯片依赖、零 ESP-IDF include、零数学库依赖（四舍五入用显式
 * +/-0.5 截断写法，独立红基线通道的裸 gcc 不链接 libm）。
 *
 * 消费者：boards/waveshare-s3-rlcd-4.2/waveshare-s3-rlcd-4.2.cc（ReadShtc3 的
 * CRC 校验/换算 + RefreshEnv 的失败计数/陈旧判定）。
 */
#include "env_sensor.h"

/* 手册依据：Sensirion SHTC3 datasheet v4 §5.10（CRC-8，多项式 0x31、初值 0xFF、
 * refin/refout=false、xorout=0；示例 CRC(0xBEEF)=0x92）与 §5.11（换算公式）。 */

/* 读失败计数封顶值。合法区间 [3,50]：>= 3 保证第 3 次连续失败可达应隐藏态；
 * 验收还要求 fail_step(50,0) == fail_step(100,0) 且有界（<= 50），故取 10。 */
#define KIDPAL_ENV_FAIL_CAP 10

int kidpal_env_crc8(const uint8_t *data, int len)
{
    uint8_t crc = 0xFF;
    int i;
    int bit;

    if (data == 0 || len <= 0) {
        return 0xFF; /* 无输入 = 初值（防御；调用点只用长度 2） */
    }
    for (i = 0; i < len; i++) {
        crc ^= data[i];
        for (bit = 8; bit > 0; --bit) {
            if (crc & 0x80) {
                crc = (uint8_t)((crc << 1) ^ 0x31);
            } else {
                crc = (uint8_t)(crc << 1);
            }
        }
    }
    return (int)crc;
}

/* 零依赖四舍五入到最近整数：正数 +0.5、负数 -0.5 后截断（C 截断朝零，故负数同样
 * 正确）。禁用 lroundf（裸 gcc 通道不链接 libm）。 */
static int env_round(float x)
{
    return (int)(x >= 0.0f ? x + 0.5f : x - 0.5f);
}

int kidpal_env_decode(const uint8_t rx[6], int *temp_c, int *rh_pct)
{
    uint16_t t_raw;
    uint16_t r_raw;
    int t;
    int r;

    if (rx == 0) {
        return 0;
    }
    /* CRC 先行：坏读数（总线噪声/半完成数据）不当有效值。 */
    if (kidpal_env_crc8(rx, 2) != (int)rx[2]) {
        return 0;
    }
    if (kidpal_env_crc8(&rx[3], 2) != (int)rx[5]) {
        return 0;
    }
    t_raw = (uint16_t)(((uint16_t)rx[0] << 8) | (uint16_t)rx[1]);
    r_raw = (uint16_t)(((uint16_t)rx[3] << 8) | (uint16_t)rx[4]);
    t = env_round(-45.0f + 175.0f * ((float)t_raw / 65535.0f));
    r = env_round(100.0f * ((float)r_raw / 65535.0f));

    /* 越界拒绝、不钳位：钳位会让「标记有效但数值是旧值」的陈旧显示出现
     * （kidpal_render_node_inject_env 对越域值忽略数值但仍写有效标志）。 */
    if (t < -40 || t > 60) {
        return 0;
    }
    if (r < 0 || r > 100) {
        return 0;
    }
    if (temp_c != 0) {
        *temp_c = t;
    }
    if (rh_pct != 0) {
        *rh_pct = r;
    }
    return 1;
}

int kidpal_env_fail_step(int prev_failures, int read_ok)
{
    int next;

    if (read_ok != 0) {
        return 0; /* 一次读成功即恢复显隐 */
    }
    if (prev_failures < 0) {
        prev_failures = 0; /* 防御非法计数 */
    }
    next = prev_failures + 1;
    if (next > KIDPAL_ENV_FAIL_CAP) {
        next = KIDPAL_ENV_FAIL_CAP; /* 封顶：失败计数不无界增长 */
    }
    return next;
}

int kidpal_env_stale(int consecutive_failures)
{
    return (consecutive_failures >= 3) ? 1 : 0;
}