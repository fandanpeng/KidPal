/*
 * 纯逻辑环境传感器缝单源（TaskPackage 261212-home-env-battery-periodic-refresh,
 * seam [S1] 冻结签名）。
 *
 * 纪律：C linkage、零芯片依赖、零 ESP-IDF include——host_app linux target 与设备树
 * 同源（接线见 firmware/main/CMakeLists.txt 设备侧 + firmware/main/test/host_app/main/
 * CMakeLists.txt 的 HOST_ACCEPTANCE_SRCS host 侧）。语义权威 = 冻结验收件
 * firmware/main/test/env_refresh.acceptance.c 头注 [S1]；SHTC3 手册依据见
 * Sensirion SHTC3 datasheet v4 §5.10（CRC）与 §5.11（换算）。
 */
#ifndef KIDPAL_ENV_SENSOR_H
#define KIDPAL_ENV_SENSOR_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/* Sensirion CRC-8：多项式 0x31、初值 0xFF、refin/refout=false、xorout=0。
 * 对 data[0..len-1] 逐字节计算（len 被尊重）；返回 0..255。{0xBE,0xEF} -> 0x92。 */
int kidpal_env_crc8(const uint8_t *data, int len);

/* SHTC3 六字节读回 {T_MSB,T_LSB,T_CRC,R_MSB,R_LSB,R_CRC} 校验 + 换算 +
 * 四舍五入到最近整数。先校验 rx[2]（覆盖 rx[0..1]）与 rx[5]（覆盖 rx[3..4]），
 * 任一 CRC 不过 -> 返回 0；换算 T = -45 + 175*Traw/65535、RH = 100*Rraw/65535，
 * 温度越 [-40,60] 或湿度越 [0,100] -> 返回 0（不钳位）。成功返回 1。 */
int kidpal_env_decode(const uint8_t rx[6], int *temp_c, int *rh_pct);

/* 读失败计数步进：read_ok != 0 -> 归零；否则 prev_failures + 1 并对齐封顶
 * KIDPAL_ENV_FAIL_CAP（>= 3，保证第 3 次连续失败可达应隐藏态）。 */
int kidpal_env_fail_step(int prev_failures, int read_ok);

/* 连续失败达到 3 -> 1（应隐藏温湿度）；否则 0。 */
int kidpal_env_stale(int consecutive_failures);

#ifdef __cplusplus
}
#endif

#endif /* KIDPAL_ENV_SENSOR_H */