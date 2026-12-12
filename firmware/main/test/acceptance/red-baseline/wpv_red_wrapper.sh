#!/usr/bin/env bash
# WPV red baseline channel 1 (acceptance-author, 2026-12-12; TaskPackage
# 261212-ws-protocol-version-pin) — script-file form (WSL inline `bash -c` $?
# unreliable; same shape as ebr_red_wrapper.sh / ts_red_r4_wrapper.sh).
#
# Path is THIS worktree (pod-m2). Compiles the frozen acceptance file standalone
# (no impl linked — pure source-tree scan) against the local unity stub, then runs
# it from the repo root so the file's cwd-based root locator finds the tree.
#
# Expected freeze-phase result: 5 Tests, 4 Failures (WPV-A1..A4 red = missing
# behavior; WPV-A5 green = scanner self-check). exit code = number of failed cases.
set -u
RB=/mnt/c/AI/KidPal-pod-m2/firmware/main/test/acceptance/red-baseline
ROOT=/mnt/c/AI/KidPal-pod-m2
cd "$RB" || exit 99

echo "=== channel 1: gcc standalone (source-tree scan, no impl link) ==="
gcc -std=c11 -Wall -Wextra -I. -o /tmp/wpv_red \
    ../../ws_protocol_version_pinned.acceptance.c runner.c
echo "COMPILE_EXIT=$?"
cd "$ROOT" || exit 98
/tmp/wpv_red
echo "RUN_EXIT=$?"