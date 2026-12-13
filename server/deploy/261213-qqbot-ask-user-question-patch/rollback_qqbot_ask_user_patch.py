#!/usr/bin/env python3
"""KidPal 261213-qqbot-ask-user-question-patch —— 补丁回滚脚本（两级回滚）。

主用法（缺省）= 「退回上一个状态」：取插件文件同目录下按声明 backup.pattern
匹配、mtime 最新的备份，还原到插件文件原位，并删除已应用标记。第二版是叠加在
第一版之上的，所以第二版升级时留下的备份就是第一版内容——缺省回滚会让你从第二
版退回第一版；此时核验脚本会按「只检测到第一版」判漂移，提醒你「要么重新 apply
升级到第二版、要么继续回滚」。

一步回到原始文件（第二级）= 在应用第一版时留下的原始备份上用 `--backup FILE`
指定它，即直接把插件文件还原成未打补丁的原始形态。

两种模式都删除已应用标记（回滚后插件回到无标记状态）；--dry-run 只打印意图、
零写。

CLI:
    python rollback_qqbot_ask_user_patch.py [--plugin-root DIR] [--decl FILE]
        [--applied-marker FILE] [--backup FILE] [--dry-run]

脚本只操作传入路径上的文件；回滚后同样需要重启 openclaw-gateway 才生效
（归人在部署窗口执行）。

退出码：0 = 已还原 / dry-run 预演；2 = 脚本自身错误；3 = 定位歧义或找不到备份
（拒绝，零写入）。

python 3.6-safe 写法（ECS 系统 python = 3.6.8）。
"""

import argparse
import glob
import json
import os
import sys
import tempfile
from datetime import datetime, timezone

DECL_NAME = "qqbot-ask-user-patch-declaration.json"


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


def _latest_backup(index_path, pattern):
    directory = os.path.dirname(os.path.abspath(index_path))
    candidates = [p for p in glob.glob(os.path.join(directory, pattern))
                  if os.path.isfile(p)]
    if not candidates:
        return None
    return max(candidates, key=lambda p: (os.path.getmtime(p), p))


def _atomic_write_bytes(path, data, mode):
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


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def main(argv=None):
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description="QQ 插件 ask_user 提问文字补丁回滚器（只操作传入路径上的文件）。")
    parser.add_argument("--plugin-root", default=None, dest="plugin_root",
                        help="插件定位根目录（默认 = 声明 locate.root）")
    parser.add_argument("--decl", default=None,
                        help="声明工件路径（默认 = 本脚本目录下 %s）" % DECL_NAME)
    parser.add_argument("--applied-marker", default=None, dest="applied_marker",
                        help="已应用标记文件路径（默认 = 声明 applied_marker）")
    parser.add_argument("--backup", default=None,
                        help="指定备份文件（缺省 = 插件文件同目录按 backup.pattern 取最新）")
    parser.add_argument("--dry-run", action="store_true", dest="dry_run",
                        help="只打印意图，零写")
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
    marker_path = args.applied_marker or decl.get("applied_marker")
    if not isinstance(marker_path, str) or not marker_path.strip():
        sys.stderr.write("ERR: 缺已应用标记路径（--applied-marker 或声明 applied_marker）。\n")
        return 2

    matches = _locate(plugin_root, glob_pattern)
    if len(matches) != 1:
        sys.stderr.write(
            "REFUSE: 插件文件定位命中 %d 个（必须恰好一个，零写入）。\n" % len(matches))
        for hit in matches:
            sys.stderr.write("  - %s\n" % hit)
        return 3
    index_path = matches[0]

    backup = args.backup
    if backup:
        if not os.path.isfile(backup):
            sys.stderr.write("REFUSE: 指定的备份文件不存在: %s（零写入）。\n" % backup)
            return 3
    else:
        backup_cfg = decl.get("backup") if isinstance(decl.get("backup"), dict) else {}
        pattern = backup_cfg.get("pattern")
        if not isinstance(pattern, str) or not pattern.strip():
            pattern = "index.cjs.bak-kidpal-qqbot-ask-user-*"
        backup = _latest_backup(index_path, pattern)
        if not backup:
            sys.stderr.write(
                "REFUSE: 插件文件同目录未找到匹配 %r 的备份（零写入）。\n" % pattern)
            return 3

    if args.dry_run:
        exists_note = "存在" if os.path.isfile(marker_path) else "不存在"
        print("DRY-RUN: 将用备份还原插件文件，并删除已应用标记。")
        print("  plugin:        %s" % index_path)
        print("  backup:        %s" % backup)
        print("  applied marker: %s（%s）" % (marker_path, exists_note))
        print("DRY-RUN: 零写入。")
        return 0

    with open(backup, "rb") as fh:
        backup_bytes = fh.read()
    mode = None
    if os.path.exists(index_path):
        mode = os.stat(index_path).st_mode & 0o7777
    _atomic_write_bytes(index_path, backup_bytes, mode)
    print("ROLLBACK: 已用备份还原插件文件: %s" % index_path)

    if os.path.isfile(marker_path):
        os.remove(marker_path)
        print("ROLLBACK: 已删除已应用标记: %s" % marker_path)
    else:
        print("ROLLBACK: 已应用标记不在场（无需删除）: %s" % marker_path)

    print("ROLLBACK: 完成于 %s。生效须重启 openclaw-gateway（归人在部署窗口执行）。"
          % datetime.now(timezone.utc).isoformat())
    return 0


if __name__ == "__main__":
    sys.exit(main())