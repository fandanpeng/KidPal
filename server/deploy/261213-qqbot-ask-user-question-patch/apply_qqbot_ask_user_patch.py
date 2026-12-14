#!/usr/bin/env python3
"""KidPal 261213-qqbot-ask-user-question-patch —— 补丁应用脚本（第二版）。

给 OpenClaw 托管的第三方 QQ 插件 @tencent-connect/openclaw-qqbot 2.0.3 的
部署副本 dist/index.cjs 打两版叠加的窄补丁：

  · 第一版（patch_level 1）：kind=tool 且载荷带 channelData.askUser 的消息不再
    「只转发附件后返回」，而是落到紧随其后的通用投递路径，把提问文字发给家长。
  · 第二版（patch_level 2）：再加三个落点——模块级映射 kidPalAskUserPending、
    提问放行投递时登记会话键、并发保护「忙」分支里对未过期登记的非空文字消息
    立即放行——让家长的回答及时到达网关被认领。

补丁后的整文件不入仓，只有本脚本里的替换 / 插入文本与声明工件入库。

执行顺序（plan §2.3；任一步失败即停，失败时不留下半成品）：

  ① 定位：在 --plugin-root 下按声明 locate.glob 查找 index.cjs，必须恰好命中
     一个；零个或多个 → 拒绝，退出码 3。
  ② 版本闸：插件 package.json 的 version != 声明版本 → 拒绝，退出码 3，零写入。
  ③ 状态识别（按文件内容，三种合法输入态）：
       · 第二版已在位（三个插入块各恰一次、第一版日志行恰一次）→ 打印 SKIP、
         退出码 0，不写文件、不再备份（幂等保证）。
       · 第一版在位（第一版标记串在场、第一版六行替换块恰一次、三个第二版插入
         块零次）→ 升级路径：先把六行替换块反向替换回四行原始块，对结果算整文件
         sha256，必须等于期望原始哈希，否则退出码 3（文件被别的改动改过）。
       · 原始文件（无任何标记串、整文件 sha256 == 期望原始哈希）→ 全新应用路径：
         先做第一版块替换，再与升级路径合流。
       · 其余形态 → 退出码 3，零写零备份，并打印识别到的事实。
  ④ 锚点闸：在（已完成第一版替换的）内容里，三个第二版锚点各恰一次，否则退出码 3。
  ⑤ 备份：同目录写 index.cjs.bak-kidpal-qqbot-ask-user-<UTC 时间戳>，内容 =
     执行前的当前文件（升级路径备份第一版内容，全新应用路径备份原始文件）。
  ⑥ 替换：三个落点各逐字节精确替换一次，先写同目录临时文件再原子替换，保留原
     文件权限。
  ⑦ 语法检查：对补丁后文件执行 `<node-bin> --check <file>`；失败 → 自动用备份
     还原（升级路径还原回第一版、全新应用路径还原回原始文件）→ 退出码 1。找不到
     node 且未显式 --skip-syntax-check 时按失败处理。
  ⑧ 写已应用标记：记录 patch_level、补丁后 sha256、UTC 时间、插件版本、备份路径。
     apply 是这个标记文件的唯一写者。

外部命令注入（离线测试用）：--node-bin 以 .py 结尾时经当前解释器
（sys.executable）调起，沿用 apply_honcho_plugin.py 的注入桩先例；否则直接
执行。脚本只操作传入路径上的文件，不对服务器做任何操作。

CLI:
    python apply_qqbot_ask_user_patch.py [--plugin-root DIR] [--decl FILE]
        [--applied-marker FILE] [--expected-sha256 HEX] [--node-bin PATH]
        [--skip-syntax-check] [--dry-run]

退出码：0 = 已应用 / 已达标 SKIP / dry-run 预检通过；1 = 语法检查失败并已还原；
3 = 定位歧义 / 版本不符 / 哈希或形态不符 / 锚点不是各恰一次（拒绝，零写入）；
2 = 脚本自身错误。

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
PATCH_LEVEL = 2
V2_MARKER = "[KidPal] answer bypass"

# 逐字原文（线上 dist/index.cjs 第 13439-13442 行；20/22 空格缩进，禁改）。
ORIGINAL_BLOCK = (
    '                    if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
# 第一版补丁后替换块（与冻结验收逐字一致；apply 须逐字节产出）。
PATCHED_BLOCK = (
    '                    if (kind === "tool" && payload?.channelData?.askUser) {\n'
    '                      dlog?.info("[KidPal] ask-user question passthrough textLen=" + text.length);\n'
    '                    } else if (kind === "tool") {\n'
    '                      await forwardMediaUrls(payload, deliverCtx, deliveredMediaUrls, dlog);\n'
    '                      return;\n'
    '                    }'
)
MARKER = "[KidPal] ask-user question passthrough"
# 第一版日志行（落点 B 锚点；22 空格缩进）。
LOG_LINE = ('                      dlog?.info('
            '"[KidPal] ask-user question passthrough textLen=" + text.length);')

# ---- 第二版三落点逐字插入块（plan §2.1，禁改） ----
INSERT_A = (
    '/* [KidPal] answer bypass (TECH-261030): scope:targetId → 过期时刻；'
    '提问发出时登记，并发保护据此放行'
    '家长的回答 */\n'
    'const kidPalAskUserPending = new Map();\n'
)
INSERT_B = (
    '                      try {\n'
    '                        const kidPalAnswerTarget = parseTarget(deliverCtx.qualifiedTarget);\n'
    '                        if (kidPalAnswerTarget) {\n'
    '                          kidPalAskUserPending.set(kidPalAnswerTarget.scope + ":" + '
    'kidPalAnswerTarget.targetId, Date.now() + 180000);\n'
    '                          dlog?.info("[KidPal] answer bypass armed: " + '
    'kidPalAnswerTarget.scope + ":" + kidPalAnswerTarget.targetId);\n'
    '                        }\n'
    '                      } catch (kidPalAnswerError) {\n'
    '                        dlog?.warn?.("[KidPal] answer bypass arm failed: " + '
    'String(kidPalAnswerError));\n'
    '                      }\n'
)
INSERT_C = (
    '        if ((ctx.message.content ?? "").trim() !== "" && '
    'kidPalAskUserPending.has(key)) {\n'
    '          const kidPalAnswerExpireAt = kidPalAskUserPending.get(key);\n'
    '          kidPalAskUserPending.delete(key);\n'
    '          if (kidPalAnswerExpireAt > Date.now()) {\n'
    '            ctx.log.info?.("[KidPal] answer bypass for " + key);\n'
    '            await next();\n'
    '            return;\n'
    '          }\n'
    '        }\n'
)

# 三个第二版锚点（逐字；落点 A 含前导换行，钉「顶格 / 模块作用域」）。
FUNC_LINE = "function concurrencyGuard(options = {}) {"
ANCHOR_A = "\n" + FUNC_LINE
ANCHOR_B = LOG_LINE
ANCHOR_C = "        if (urgentPredicate?.(ctx)) {"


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


def _detect_state(text, live_sha, expected_sha):
    """按文件内容识别输入态，返回 (state, facts)。

    state ∈ {"second", "first", "original", "other"}：
      · second  = 第二版已在位（三个插入块各恰一次、第一版日志行恰一次）
      · first   = 第一版在位（标记串在场、六行替换块恰一次、三个第二版插入块零次）
      · original= 原始文件（无任何标记串、哈希等于期望原始哈希）
      · other   = 其余（拒绝）
    """
    ins_a = text.count(INSERT_A)
    ins_b = text.count(INSERT_B)
    ins_c = text.count(INSERT_C)
    log_count = text.count(LOG_LINE)
    v1_marker = MARKER in text
    v2_marker = V2_MARKER in text
    patched_count = text.count(PATCHED_BLOCK)
    original_count = text.count(ORIGINAL_BLOCK)
    facts = {
        "insert_a": ins_a, "insert_b": ins_b, "insert_c": ins_c,
        "log_line": log_count, "v1_marker": v1_marker, "v2_marker": v2_marker,
        "patched_block": patched_count, "original_block": original_count,
        "live_sha256": live_sha,
    }

    if ins_a == 1 and ins_b == 1 and ins_c == 1 and log_count == 1:
        return "second", facts
    if v1_marker and patched_count == 1 and ins_a == 0 and ins_b == 0 and ins_c == 0:
        return "first", facts
    if (not v1_marker) and (not v2_marker) and original_count == 1 and live_sha == expected_sha:
        return "original", facts
    return "other", facts


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #

def main(argv=None):
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description="QQ 插件 ask_user 提问 / 回答放行补丁应用器（只操作传入路径上的文件）。")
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
                        help="只预检（定位 + 版本 + 状态识别 + 哈希 + 锚点），零写、"
                             "零备份、零标记、不执行语法检查")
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
    live_sha = _sha256_bytes(raw)

    # ② 版本闸
    version = _read_plugin_version(index_path)
    if version != declared_version:
        sys.stderr.write(
            "REFUSE: 插件版本 %r != 声明版本 %r（未知版本不打补丁，零写入零备份）。\n"
            % (version, declared_version))
        return 3
    print("[apply] 版本闸通过: version=%s sha256=%s" % (version, live_sha))

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        sys.stderr.write(
            "REFUSE: 插件文件不是合法 UTF-8，无法做逐字节补丁（零写入）：%r\n" % (exc,))
        return 3

    # ③ 状态识别
    state, facts = _detect_state(text, live_sha, expected_sha)

    if state == "second":
        print("SKIP: 第二版补丁已在位（三个插入块各恰一次、第一版日志行恰一次）——"
              "不写文件、不再备份。")
        return 0

    if state == "first":
        # 升级前整文件核对：六行替换块反向换回四行原始块后整文件哈希须等于原始哈希
        reverse_text = text.replace(PATCHED_BLOCK, ORIGINAL_BLOCK, 1)
        reverse_sha = _sha256_bytes(reverse_text.encode("utf-8"))
        if reverse_sha != expected_sha:
            sys.stderr.write(
                "REFUSE: 检测到第一版补丁，但反向替换（六行块→四行块）后整文件 sha256 %s "
                "!= 期望原始哈希 %s —— 文件被别的改动改过（零写入零备份）。\n"
                % (reverse_sha, expected_sha))
            return 3
        mode = "upgrade"
        base_text = text
        state_desc = "第一版在位（将升级到第二版）"
        print("[apply] 状态识别: %s；反向替换后整文件哈希与原始哈希一致。" % state_desc)
    elif state == "original":
        mode = "fresh"
        base_text = text.replace(ORIGINAL_BLOCK, PATCHED_BLOCK, 1)
        state_desc = "原始文件（将全新应用第二版）"
        print("[apply] 状态识别: %s。" % state_desc)
    else:
        sys.stderr.write(
            "REFUSE: 无法识别的文件形态，按拒绝处理（零写入零备份）。识别到的事实: %r\n"
            % (facts,))
        return 3

    # ④ 锚点闸（对已完成第一版替换的内容）
    anchor_a = base_text.count(ANCHOR_A)
    anchor_b = base_text.count(ANCHOR_B)
    anchor_c = base_text.count(ANCHOR_C)
    if anchor_a != 1 or anchor_b != 1 or anchor_c != 1:
        sys.stderr.write(
            "REFUSE: 三个第二版锚点须各恰一次（落点 A=%d / B=%d / C=%d；零写入零备份）。\n"
            % (anchor_a, anchor_b, anchor_c))
        return 3
    print("[apply] 锚点闸通过: 三个第二版锚点各命中一次")

    if args.dry_run:
        print("DRY-RUN OK: 识别状态 = %s；三个第二版锚点各命中一次；"
              "零写、零备份、零标记、不执行语法检查。" % state_desc)
        return 0

    # ⑤ 备份（内容 = 执行前当前文件）
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    backup_path = _backup_path(index_path, timestamp)
    with open(backup_path, "wb") as fh:
        fh.write(raw)
        fh.flush()
        os.fsync(fh.fileno())
    print("[apply] 备份: %s（内容 = 执行前的%s）"
          % (backup_path, "第一版" if mode == "upgrade" else "原始文件"))

    # ⑥ 三落点各逐字节精确替换一次
    patched_text = base_text
    patched_text = patched_text.replace(ANCHOR_A, "\n" + INSERT_A + FUNC_LINE, 1)
    patched_text = patched_text.replace(ANCHOR_B + "\n", ANCHOR_B + "\n" + INSERT_B, 1)
    patched_text = patched_text.replace(ANCHOR_C + "\n", INSERT_C + ANCHOR_C + "\n", 1)
    patched_bytes = patched_text.encode("utf-8")
    original_mode = os.stat(index_path).st_mode & 0o7777
    _atomic_write_bytes(index_path, patched_bytes, original_mode)
    print("[apply] 已应用第二版三落点（%s：原文件 %d 字节 → 补丁后 %d 字节，权限 %o）"
          % (mode, len(raw), len(patched_bytes), original_mode))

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
            sys.stderr.write(
                "FAILED: 已用备份还原到执行前内容（%s），不写已应用标记（备份保留：%s）。\n"
                % ("第一版" if mode == "upgrade" else "原始文件", backup_path))
            return 1
        print("[apply] 语法检查通过: %s" % detail)

    # ⑧ 写已应用标记
    with open(index_path, "rb") as fh:
        patched_sha = _sha256_bytes(fh.read())
    applied_doc = {
        "case": decl.get("case"),
        "patch_level": PATCH_LEVEL,
        "mode": mode,
        "plugin_path": index_path,
        "plugin_version": version,
        "original_sha256": expected_sha,
        "patched_sha256": patched_sha,
        "applied_at": datetime.now(timezone.utc).isoformat(),
        "backup": backup_path,
    }
    _write_json(marker_path, applied_doc)
    print("[apply] APPLIED: 第二版补丁已应用（patch_level=%d），已应用标记: %s"
          % (PATCH_LEVEL, marker_path))
    print("[apply] 生效提醒：插件代码在网关进程启动时加载，须重启 openclaw-gateway 才生效"
          "（归人在部署窗口执行）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())