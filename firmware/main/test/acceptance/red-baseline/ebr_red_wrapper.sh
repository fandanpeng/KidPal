#!/usr/bin/env bash
# EBR red baseline channel 1 (acceptance-author, 2026-12-12; TaskPackage
# 261212-home-env-battery-periodic-refresh) — script-file form (WSL inline
# `bash -c` $? unreliable; same shape as ts_red_r4_wrapper.sh).
#
# Path is THIS worktree (the ts_red_r4 precedent hard-codes another pod's tree).
#   1a sentinel form (no impl linked)   = freeze-phase red baseline (behavior red).
#   1b strong-symbol form (env_sensor.c) = post-build green confirmation; runs only
#      once the builder has created firmware/main/env_sensor.c.
set -u
RB=/mnt/c/AI/KidPal-pod-channel/firmware/main/test/acceptance/red-baseline
ROOT=/mnt/c/AI/KidPal-pod-channel
cd "$RB" || exit 99

echo "=== channel 1a: sentinel form (no impl linked) ==="
gcc -std=c11 -Wall -Wextra -I. -o /tmp/ebr_red_r4 ../../env_refresh.acceptance.c runner.c
echo "COMPILE_1A_EXIT=$?"
cd "$ROOT" || exit 98
/tmp/ebr_red_r4
echo "RUN_1A_EXIT=$?"

if [ -f "$ROOT/firmware/main/env_sensor.c" ]; then
    echo "=== channel 1b: strong-symbol form (real env_sensor.c linked) ==="
    cd "$RB" || exit 97
    gcc -std=c11 -Wall -Wextra -I. -o /tmp/ebr_red_r4b \
        ../../env_refresh.acceptance.c ../../../env_sensor.c runner.c
    echo "COMPILE_1B_EXIT=$?"
    cd "$ROOT" || exit 96
    /tmp/ebr_red_r4b
    echo "RUN_1B_EXIT=$?"
else
    echo "=== channel 1b: skipped (firmware/main/env_sensor.c not yet created) ==="
fi