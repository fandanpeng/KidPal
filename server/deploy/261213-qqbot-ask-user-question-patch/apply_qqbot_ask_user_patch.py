#!/usr/bin/env python3
"""KidPal 261213-qqbot-ask-user-question-patch —— 补丁应用脚本。

给 OpenClaw 托管的第三方 QQ 插件 @tencent-connect/openclaw-qqbot 2.0.3 的
部署副本 dist/index.cjs 打一处窄补丁：kind=tool 且载荷带 channelData.askUser
的消息不再「只转发附件后返回」，而是落到紧随其后的通用投递路径，把提问文字
发给家长。补丁后的整文件不入仓，只有本脚本里的替换文本与声明工件入库。

执行顺序（任一步失败即停，失败时不留下半成品）：

  ① 定位：在 --plugin-root 下按声明 locate.glob 查找 index.cjs，必须恰好命中
     一个；零个或多个 → 拒绝，退出码 3。
  ② 幂等预检：标记串在场时核对替换块恰一次、原始块零次 → 打印 SKIP、退出码 0，
     不写文件、不再备份。
  ③ 版本闸：插件 package.json 的 version != 声明版本，或文件 sha256 != 期望
     原始哈希 → 拒绝，退出码 3，零写入零备份。
  ④ 锚点闸：原始代码块在文件里必须恰好出现一次，否则退出码 3。
  ⑤ 备份：同目录写时间戳备份 index.cjs.bak-kidpal-qqbot-ask-user-<UTC 时间戳>，
     内容 = 原始文件。
  ⑥ 替换：用补丁块逐字节精确替换原始块（唯一一次），先写同目录临时文件再原子
     替换，保留原文件权限。
  ⑦ 语法检查：对补丁后文件执行 `<node-bin> --check <file>`；失败 → 自动用备份
     还原 → 退出码 1。找不到 node 且未显式 --skip-syntax-check 时按失败处理。
  ⑧ 写已应用标记：记录补丁后 sha256、UTC 时间、插件版本。

外部命令注入（离线测试用）：--node-bin 以 .py 结尾时经当前解释器
（sys.executable）调起，沿用 apply_honcho_plugin.py 的注入桩先例；否则直接
执行。脚本只操作传入路径上的文件，不对服务器做任何操作。

CLI:
    python apply_qqbot_ask_user_patch.py [--plugin-root DIR] [--decl FILE]
        [--applied-marker FILE] [--expected-sha256 HEX] [--node-bin PATH]
        [--skip-syntax-check] [--dry-run]

退出码：0 = 已应用 / 已达标 SKIP / dry-run 预检通过；1 = 语法检查失败并已还原；
3 = 定位歧义 / 版本不符 / 哈希不符 / 锚点不符（拒绝，零写入）；2 = 脚本自身错误。

python 3.6-safe 写法（ECS 系统 python = 3.6.8；不得用 3.7+ 语法 / 库参数）。
"""

import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

DECL_NAME = "qqbot-ask-user-patch-declaration.json"
BACKUP_INFIX = ".bak-kidpal-qqbot-ask-user-"

# 逐字原文（线上 dist/index.cjs 第 13439-13442 行；20/22 空格缩进，禁改）。
ORIGINAL_BLOCK = (
    '                    if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
# 补丁后替换块（与冻结验收逐字一致；apply 须逐字节产出）。
PATCHED_BLOCK = (
    '                    if (kind === "tool" && payload?.channelData?.askUser) {\n'
    '                      dlog?.info("[KidPal] ask-user question passthrough textLen=" + text.length);\n'
    '                    } else if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
MARKER = "[KidPal] ask-user question passthrough"


# --------------------------------------------------------------------------- #
# 通用小工具
# --------------------------------------------------------------------------- #

def _reconfigure_stdio():
    """跨平台输出稳定：被捕获/重定向时也按 UTF-8 写字（3.6 无 reconfigure 时跳过）。"""
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if reconf is not None:
            try:
                reconf(encoding="utf-8", errors="replace")
            except (AttributeError, ValueError):
                pass


def _load_decl(path):
    if not os.path.isfile(path):
        sys.stderr.write("ERR: 声明工件不存在: %s\n" % path)
        return None
    try:
        with open(path, "r", encoding="utf-8") as fh:
            decl = json.load(fh)
    except (OSError, ValueError) as exc:
        sys.stderr.write("ERR: 声明工件不可解析: %r\n" % (exc,))
        return None
    if not isinstance(decl, dict):
        sys.stderr.write("ERR: 声明工件顶层须为 JSON object。\n")
        return None
    return decl


def _locate(plugin_root, glob_pattern):
    """在 plugin_root 下按 glob 查找插件文件；返回存在的文件路径列表。"""
    pattern = os.path.join(plugin_root, glob_pattern)
    return sorted(p for p in glob.glob(pattern) if os.path.isfile(p))


def _sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _read_plugin_version(index_path):
    """插件 package.json（dist 的上一级）里的 version；不可读返回 None。"""
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(index_path)))
    pkg_path = os.path.join(pkg_dir, "package.json")
    try:
        with open(pkg_path, "r", encoding="utf-8", errors="replace") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return None
    version = doc.get("version") if isinstance(doc, dict) else None
    return version if isinstance(version, str) else None


def _atomic_write_bytes(path, data, mode):
    """同目录临时文件 + os.replace 原子替换，替换后显式设权限。"""
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp_path = tempfile.mkstemp(
        prefix=os.path.basename(path) + ".tmp-", dir=directory or ".")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        if mode is not None:
            try:
                os.chmod(tmp_path, mode)
            except OSError:
                pass
        os.replace(tmp_path, path)
    except Exception:
        try:
            os.remove(tmp_path)
        except OSError:
            pass
        raise


def _write_json(path, doc):
    directory = os.path.dirname(os.path.abspath(path))
    if directory and not os.path.isdir(directory):
        os.makedirs(directory)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp_path, path)


def _syntax_check(node_bin, index_path):
    """执行 <node-bin> --check <file>；返回 (ok, detail)。"""
    node_bin = node_bin or "node"
    if str(node_bin).lower().endswith(".py"):
        cmd = [sys.executable, str(node_bin), "--check", index_path]
    else:
        cmd = [str(node_bin), "--check", index_path]
    try:
        proc = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            universal_newlines=True, encoding="utf-8", errors="replace",
            timeout=180)
    except OSError as exc:
        return False, ("无法执行语法检查命令 %r: %r（未传 --skip-syntax-check "
                       "时按失败处理）" % (cmd, exc))
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        return False, "node --check 失败（rc=%d）：%s" % (proc.returncode, detail[:500])
    return True, "ok"


def _backup_path(index_path, timestamp):
    base = index_path + BACKUP_INFIX + timestamp
    candidate = base
    counter = 1
    while os.path.exists(candidate):
        candidate = base + "-" + str(counter)
        counter += 1
    return candidate


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def main(argv=None):
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description="QQ 插件 ask_user 提问文字补丁应用器（只操作传入路径上的文件）。")
    parser.add_argument("--plugin-root", default=None, dest="plugin_root",
                        help="插件定位根目录（默认 = 声明 locate.root）")
    parser.add_argument("--decl", default=None,
                        help="声明工件路径（默认 = 本脚本目录下 %s）" % DECL_NAME)
    parser.add_argument("--applied-marker", default=None, dest="applied_marker",
                        help="已应用标记文件路径（默认 = 声明 applied_marker）")
    parser.add_argument("--expected-sha256", default=None, dest="expected_sha256",
                        help="覆盖期望的原始文件 sha256（默认 = 声明 original_sha256）")
    parser.add_argument("--node-bin", default=None, dest="node_bin",
                        help="语法检查所调外部 node（默认 PATH 上的 node；.py 结尾经 "
                             "当前解释器调起）")
    parser.add_argument("--skip-syntax-check", action="store_true",
                        dest="skip_syntax_check", help="显式跳过语法检查")
    parser.add_argument("--dry-run", action="store_true", dest="dry_run",
                        help="只预检（定位 + 版本 + 哈希 + 锚点），零写、零备份、零标记")
    args = parser.parse_args(argv)

    try:
        return _run(args)
    except Exception as exc:  # noqa: BLE001 — fail-loud：脚本异常 → exit 2
        sys.stderr.write("ERR: 脚本自身错误: %r\n" % (exc,))
        return 2


def _run(args):
    decl_path = args.decl or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), DECL_NAME)
    decl = _load_decl(decl_path)
    if decl is None:
        return 2

    locate = decl.get("locate") if isinstance(decl.get("locate"), dict) else {}
    plugin_root = args.plugin_root or locate.get("root")
    glob_pattern = locate.get("glob")
    if not isinstance(plugin_root, str) or not plugin_root.strip():
        sys.stderr.write("ERR: 缺插件定位根（--plugin-root 或声明 locate.root）。\n")
        return 2
    if not isinstance(glob_pattern, str) or not glob_pattern.strip():
        sys.stderr.write("ERR: 缺插件定位规则（声明 locate.glob）。\n")
        return 2
    expected_sha = args.expected_sha256 or decl.get("original_sha256")
    if not isinstance(expected_sha, str) or not expected_sha.strip():
        sys.stderr.write("ERR: 缺期望原始哈希（--expected-sha256 或声明 original_sha256）。\n")
        return 2
    declared_version = decl.get("declared_version")
    marker_path = args.applied_marker or decl.get("applied_marker")
    if not isinstance(marker_path, str) or not marker_path.strip():
        sys.stderr.write("ERR: 缺已应用标记路径（--applied-marker 或声明 applied_marker）。\n")
        return 2

    # ① 定位：恰好一个才继续
    matches = _locate(plugin_root, glob_pattern)
    if len(matches) != 1:
        sys.stderr.write(
            "REFUSE: 插件文件定位命中 %d 个（必须恰好一个；root=%s glob=%s）。"
            "不执行任何写入。\n" % (len(matches), plugin_root, glob_pattern))
        for hit in matches:
            sys.stderr.write("  - %s\n" % hit)
        return 3
    index_path = matches[0]
    print("[apply] 定位: %s" % index_path)

    with open(index_path, "rb") as fh:
        raw = fh.read()

    # ② 幂等预检：已打过补丁 → 核对后跳过
    marker_bytes = MARKER.encode("utf-8")
    if marker_bytes in raw:
        patched_count = raw.count(PATCHED_BLOCK.encode("utf-8"))
        original_count = raw.count(ORIGINAL_BLOCK.encode("utf-8"))
        if patched_count == 1 and original_count == 0:
            print("SKIP: 补丁已在位（标记串在场、替换块恰一次、原始块零次）——"
                  "不写文件、不再备份。")
            return 0
        sys.stderr.write(
            "REFUSE: 标记串在场但代码块形态异常（替换块 %d 次 / 原始块 %d 次）——"
            "文件可能被别的改动改过，不执行任何写入。\n"
            % (patched_count, original_count))
        return 3

    # ③ 版本闸
    version = _read_plugin_version(index_path)
    live_sha = _sha256_bytes(raw)
    if version != declared_version:
        sys.stderr.write(
            "REFUSE: 插件版本 %r != 声明版本 %r（未知版本不打补丁，零写入零备份）。\n"
            % (version, declared_version))
        return 3
    if live_sha != expected_sha:
        sys.stderr.write(
            "REFUSE: 文件 sha256 %s != 期望原始哈希 %s（零写入零备份）。\n"
            % (live_sha, expected_sha))
        return 3
    print("[apply] 版本闸通过: version=%s sha256=%s" % (version, live_sha))

    # ④ 锚点闸
    original_bytes = ORIGINAL_BLOCK.encode("utf-8")
    anchor_count = raw.count(original_bytes)
    if anchor_count != 1:
        sys.stderr.write(
            "REFUSE: 原始代码块在文件里出现 %d 次（必须恰好一次；零写入零备份）。\n"
            % anchor_count)
        return 3
    print("[apply] 锚点闸通过: 原始代码块命中恰一次")

    if args.dry_run:
        print("DRY-RUN OK: 定位到一个文件、版本 %s、哈希与声明一致、锚点命中恰一次；"
              "零写、零备份、零标记。" % version)
        return 0

    # ⑤ 备份（内容 = 原始文件）
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    backup_path = _backup_path(index_path, timestamp)
    with open(backup_path, "wb") as fh:
        fh.write(raw)
        fh.flush()
        os.fsync(fh.fileno())
    print("[apply] 备份: %s" % backup_path)

    # ⑥ 替换：逐字节精确替换唯一一次；原子替换并保留原文件权限
    original_mode = os.stat(index_path).st_mode & 0o7777
    patched = raw.replace(original_bytes, PATCHED_BLOCK.encode("utf-8"), 1)
    _atomic_write_bytes(index_path, patched, original_mode)
    print("[apply] 已替换（原文件 %d 字节 → 补丁后 %d 字节，权限 %o）"
          % (len(raw), len(patched), original_mode))

    # ⑦ 语法检查；失败自动用备份还原
    if args.skip_syntax_check:
        print("[apply] 语法检查已按 --skip-syntax-check 跳过。")
    else:
        ok, detail = _syntax_check(args.node_bin, index_path)
        if not ok:
            sys.stderr.write("FAILED: 语法检查未通过 —— %s\n" % detail)
            with open(backup_path, "rb") as fh:
                backup_bytes = fh.read()
            with open(index_path, "wb") as fh:
                fh.write(backup_bytes)
                fh.flush()
                os.fsync(fh.fileno())
            try:
                os.chmod(index_path, original_mode)
            except OSError:
                pass
            sys.stderr.write("FAILED: 已用备份还原原始文件，不写已应用标记（备份保留：%s）。\n"
                             % backup_path)
            return 1
        print("[apply] 语法检查通过: %s" % detail)

    # ⑧ 写已应用标记
    with open(index_path, "rb") as fh:
        patched_sha = _sha256_bytes(fh.read())
    applied_doc = {
        "case": decl.get("case"),
        "plugin_path": index_path,
        "plugin_version": version,
        "original_sha256": expected_sha,
        "patched_sha256": patched_sha,
        "applied_at": datetime.now(timezone.utc).isoformat(),
        "backup": backup_path,
    }
    _write_json(marker_path, applied_doc)
    print("[apply] APPLIED: 补丁已应用，已应用标记: %s" % marker_path)
    print("[apply] 生效提醒：插件代码在网关进程启动时加载，须重启 openclaw-gateway 才生效"
          "（归人在部署窗口执行）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())