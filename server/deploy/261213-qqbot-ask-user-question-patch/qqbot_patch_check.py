#!/usr/bin/env python3
"""KidPal 261213-qqbot-ask-user-question-patch —— 补丁漂移核验脚本。

供 verify-deploy.sh（部署前前置 / 部署后自检 / 每日 timer）与人工排障调用。
判定（plan §2.1「如何发现补丁丢失」）：

  · 文件缺失或定位到多个                                  → drift
  · 插件版本 != 声明版本                                  → drift（插件已升级，补丁须重新评估）
  · 标记串在场且替换块恰一次、原始块零次                  → normal
  · 标记串不在场且已应用标记存在                          → drift（补丁丢失）
  · 标记串不在场、已应用标记不存在、文件哈希 == 期望原始哈希 → not_applied（尚未应用，不算漂移）
  · 其余                                                  → drift（文件被别的改动改过）

退出码：0 = normal 或 not_applied；1 = drift；2 = 脚本自身错误。

状态件（除非 --no-alerts）：--state-file 指定的 JSON，缺省
/opt/kidpal/alerts/qqbot-plugin-patch.json，原子写。字段至少含
verdict（normal|not_applied|drift）、drift（bool）、reason（字符串）。

脚本只读传入路径上的文件（除状态件外零写入）；不对服务器做任何操作。

python 3.6-safe 写法（ECS 系统 python = 3.6.8）。
"""

import argparse
import glob
import hashlib
import json
import os
import sys
from datetime import datetime, timezone

DECL_NAME = "qqbot-ask-user-patch-declaration.json"
DEFAULT_STATE_FILE = "/opt/kidpal/alerts/qqbot-plugin-patch.json"

# 逐字原文 / 补丁后替换块 / 标记串（与冻结验收逐字一致）。
ORIGINAL_BLOCK = (
    '                    if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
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
    pattern = os.path.join(plugin_root, glob_pattern)
    return sorted(p for p in glob.glob(pattern) if os.path.isfile(p))


def _sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def _read_plugin_version(index_path):
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(index_path)))
    pkg_path = os.path.join(pkg_dir, "package.json")
    try:
        with open(pkg_path, "r", encoding="utf-8", errors="replace") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return None
    version = doc.get("version") if isinstance(doc, dict) else None
    return version if isinstance(version, str) else None


def _atomic_write_json(path, doc):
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


# --------------------------------------------------------------------------- #
# 判定
# --------------------------------------------------------------------------- #

def _evaluate(plugin_root, glob_pattern, declared_version, expected_sha, marker_path):
    """返回 (verdict, reason, details)。verdict ∈ {normal, not_applied, drift}。"""
    details = {}
    matches = _locate(plugin_root, glob_pattern)
    details["locate_count"] = len(matches)
    if not matches:
        return ("drift",
                "定位到 0 个插件文件（root=%s glob=%s）——文件缺失或插件未安装"
                % (plugin_root, glob_pattern), details)
    if len(matches) > 1:
        return ("drift",
                "定位到 %d 个插件文件，必须恰好一个（root=%s）"
                % (len(matches), plugin_root), details)
    index_path = matches[0]
    details["plugin_path"] = index_path

    version = _read_plugin_version(index_path)
    details["plugin_version"] = version
    if version != declared_version:
        return ("drift",
                "插件版本 %r != 声明版本 %r（插件已升级，补丁须重新评估）"
                % (version, declared_version), details)

    with open(index_path, "rb") as fh:
        raw = fh.read()
    patched_count = raw.count(PATCHED_BLOCK.encode("utf-8"))
    original_count = raw.count(ORIGINAL_BLOCK.encode("utf-8"))
    marker_present = MARKER.encode("utf-8") in raw
    details["patched_block_count"] = patched_count
    details["original_block_count"] = original_count
    details["marker_present"] = marker_present

    if marker_present and patched_count == 1 and original_count == 0:
        return ("normal",
                "补丁在位：标记串在场、替换块恰一次、原始块零次", details)
    if marker_present:
        return ("drift",
                "标记串在场但代码块形态异常（替换块 %d 次 / 原始块 %d 次）"
                % (patched_count, original_count), details)

    applied_marker_present = os.path.isfile(marker_path)
    details["applied_marker_present"] = applied_marker_present
    if applied_marker_present:
        return ("drift",
                "补丁丢失：已应用标记存在，但插件文件里没有补丁标记串"
                "（插件被重装或升级覆盖）", details)

    live_sha = _sha256_bytes(raw)
    details["sha256"] = live_sha
    if live_sha == expected_sha:
        return ("not_applied",
                "尚未应用：文件哈希与声明的原始哈希一致、无已应用标记"
                "（不算漂移，首次部署不会被自己拦住）", details)

    return ("drift",
            "文件被别的改动改过：sha256 %s… != 期望原始哈希 %s…"
            % (live_sha[:8], str(expected_sha)[:8]), details)


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def main(argv=None):
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description="QQ 插件 ask_user 提问补丁漂移核验（只读插件文件，状态件原子写）。")
    parser.add_argument("--plugin-root", default=None, dest="plugin_root",
                        help="插件定位根目录（默认 = 声明 locate.root）")
    parser.add_argument("--decl", default=None,
                        help="声明工件路径（默认 = 本脚本目录下 %s）" % DECL_NAME)
    parser.add_argument("--applied-marker", default=None, dest="applied_marker",
                        help="已应用标记文件路径（默认 = 声明 applied_marker）")
    parser.add_argument("--expected-sha256", default=None, dest="expected_sha256",
                        help="覆盖期望的原始文件 sha256（默认 = 声明 original_sha256）")
    parser.add_argument("--state-file", default=DEFAULT_STATE_FILE, dest="state_file",
                        help="核验状态件输出路径（默认 %s）" % DEFAULT_STATE_FILE)
    parser.add_argument("--no-alerts", action="store_true", dest="no_alerts",
                        help="不写状态件（部署前调用透传）")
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
    marker_path = args.applied_marker or decl.get("applied_marker")
    if not isinstance(marker_path, str) or not marker_path.strip():
        sys.stderr.write("ERR: 缺已应用标记路径（--applied-marker 或声明 applied_marker）。\n")
        return 2

    verdict, reason, details = _evaluate(
        plugin_root, glob_pattern, decl.get("declared_version"), expected_sha, marker_path)
    drift = verdict == "drift"

    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "case": decl.get("case"),
        "verdict": verdict,
        "drift": drift,
        "reason": reason,
        "declared_version": decl.get("declared_version"),
    }
    report.update(details)

    print("QQBOT-PATCH [%s] %s" % (verdict, reason))
    print(json.dumps({"verdict": verdict, "drift": drift}, ensure_ascii=False))

    if not args.no_alerts:
        _atomic_write_json(args.state_file, report)
        print("QQBOT-PATCH 状态件: %s" % args.state_file)

    return 1 if drift else 0


if __name__ == "__main__":
    sys.exit(main())