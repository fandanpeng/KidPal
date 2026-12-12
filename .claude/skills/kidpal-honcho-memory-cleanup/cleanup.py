#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""KidPal Honcho 记忆库「脏结论」清理工具（在 ECS 上运行；兼容 Python 3.6）。

用法（ECS 主机，root）：
    python3 cleanup.py scan    [--pattern RE] [--exclude RE] [--ids-file FILE]
    python3 cleanup.py delete  --ids-file FILE [--dry-run]
    python3 cleanup.py verify  [--ids-file FILE] [--needle RE]

约束：
  - scan / verify 只读；delete 必须给出显式 id 清单（不做「按检索词直接删」），
    删除前自动导出备份，经 Honcho 删除接口逐条删除，不直接写数据库。
  - 只处理 documents 表的结论；messages 表承载孩子原话，本工具永不删除消息。
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

DB_CONTAINER = 'honcho-database-1'
API_BASE = 'http://127.0.0.1:18100/v3/workspaces/kidpal'
PEER = 'owner'
BACKUP_DIR = '/opt/kidpal/deploy-backups'
# 一次性回合（整理 / 引导）机器指令被 deriver 抽成过程性结论的典型措辞。
# 引导回合的措辞变体多（gentle guidance / soft spoken prompt / quiet verbal prompt /
# gentle prompt …）：2026-12-12 首次清理只用了前几种写法，漏了 8 条，故把已见变体列全。
DEFAULT_PATTERN = ('faithfully organiz|gentle guid|guiding prompt|organize a passage'
                   '|organized into an article|organized one passage'
                   '|spoken prompt|verbal prompt|gentle prompt')
DEFAULT_NEEDLE = 'organiz|gentle guid|spoken prompt|verbal prompt|gentle prompt'
ID_RE = re.compile(r'^[A-Za-z0-9_-]+$')
DOC_COLUMNS = ('id,internal_metadata,content,embedding::text as embedding,created_at,'
               'workspace_name,session_name,observer,observed,level,times_derived,'
               'source_ids,deleted_at,sync_state,last_sync_at,sync_attempts')


def psql(sql):
    """跑一条只读 SQL，返回 stdout；出错时抛异常（调用方不得带着错误继续）。"""
    r = subprocess.run(['docker', 'exec', DB_CONTAINER, 'psql', '-U', 'postgres', '-Atc', sql],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
    if r.returncode != 0 or (r.stderr or '').strip():
        raise RuntimeError('psql 失败: %s' % ((r.stderr or '').strip()[:300]))
    return r.stdout.strip()


def api(path, method='GET', payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(API_BASE + path, data=data, method=method,
                                 headers={'Content-Type': 'application/json'})
    try:
        r = urllib.request.urlopen(req, timeout=90)
        return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:300]
    except Exception as e:  # 网络层错误：返回 None 状态，调用方按失败处理
        return None, '%s %s' % (type(e).__name__, str(e)[:160])


def sql_list(ids):
    for i in ids:
        if not ID_RE.match(i):
            raise SystemExit('非法 id（只允许字母、数字、下划线、连字符）: %r' % i)
    return ','.join("'%s'" % i for i in ids)


def read_ids(path):
    with open(path, encoding='utf-8') as f:
        return [x.strip() for x in f.read().split(',') if x.strip()]


def fetch_live(ids):
    """按 id 精确取仍为 live 的整行（含向量文本），返回 list[dict]。"""
    raw = psql('select coalesce(json_agg(row_to_json(d)), \'[]\') from '
               '(select %s from documents where id in (%s) and deleted_at is null) d'
               % (DOC_COLUMNS, sql_list(ids)))
    return json.loads(raw)


def owner_side_count(pattern, exclude):
    sql = ("select count(*) from documents where deleted_at is null and content ~* '%s' "
           "and (observer='owner' or observed='owner')" % pattern)
    if exclude:
        sql += " and content !~* '%s'" % exclude
    return int(psql(sql) or 0)


def representation_text(max_conclusions):
    st, body = api('/peers/%s/representation' % PEER, 'POST',
                   {'max_conclusions': max_conclusions})
    if st != 200:
        raise SystemExit('读取画像失败: status=%s %s' % (st, body[:200]))
    return json.loads(body).get('representation', '')


def cmd_scan(args):
    pattern = args.pattern or DEFAULT_PATTERN
    where = ("deleted_at is null and content ~* '%s' and (observer='owner' or observed='owner')"
             % pattern)
    if args.exclude:
        where += " and content !~* '%s'" % args.exclude
    raw = psql("select id||' | '||to_char(created_at at time zone 'Asia/Shanghai','YYYY-MM-DD HH24:MI')"
               "||' | '||observer||'>'||observed||' | '||left(regexp_replace(content,E'[\\n\\r]+',' ','g'),160)"
               " from documents where %s order by created_at desc" % where)
    rows = [x for x in raw.split('\n') if x.strip()]
    print('owner 侧 live 结论总数 = %s' % psql(
        "select count(*) from documents where deleted_at is null and (observer='owner' or observed='owner')"))
    print('命中候选 = %d 条（检索词: %s）' % (len(rows), pattern))
    for n, row in enumerate(rows, 1):
        print('%2d. %s' % (n, row))
    print('提示：逐条读过再定删除清单；孩子故事情节里的「指示」句与过程性结论措辞相近，不属于脏数据。')
    if args.ids_file:
        ids = [r.split(' | ')[0].strip() for r in rows]
        with open(args.ids_file, 'w', encoding='utf-8') as f:
            f.write(','.join(ids))
        print('id 清单已写入 %s（%d 个）' % (args.ids_file, len(ids)))


def cmd_delete(args):
    ids = read_ids(args.ids_file)
    rows = fetch_live(ids)
    print('待删除 id = %d 个；数据库中仍为 live 的 = %d 个' % (len(ids), len(rows)))
    for r in rows:
        print('  %s | %s>%s | %s' % (r['id'], r.get('observer'), r.get('observed'),
                                     re.sub(r'[\r\n]+', ' ', r.get('content') or '')[:120]))
    if len(rows) != len(ids):
        raise SystemExit('中止：live 行数与 id 清单不一致（有 id 已被删除或不存在），请先重新 scan。')
    if args.dry_run:
        print('dry-run：未备份、未删除。')
        return
    if not os.path.isdir(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, 0o700)
    path = os.path.join(BACKUP_DIR, 'honcho-conclusions-cleanup-%s.json' % time.strftime('%Y%m%d-%H%M%S'))
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps(rows, ensure_ascii=False))
    os.chmod(path, 0o600)
    size = os.path.getsize(path)
    digest = hashlib.sha256(open(path, 'rb').read()).hexdigest()
    print('备份已写入 %s（%d 字节，sha256 %s）' % (path, size, digest[:16]))
    if size < 1000:
        raise SystemExit('中止：备份文件异常地小，未执行删除。')
    ok = 0
    for i in ids:
        st, body = api('/conclusions/%s' % i, 'DELETE')
        if st not in (200, 202, 204):
            print('删除失败，停止：id=%s status=%s %s' % (i, st, body[:160]))
            break
        ok += 1
    print('删除接口成功 = %d / %d' % (ok, len(ids)))
    remaining = psql('select count(*) from documents where id in (%s) and deleted_at is null' % sql_list(ids))
    print('这些 id 中仍为 live 的行 = %s' % remaining)


def cmd_verify(args):
    needle = re.compile(args.needle or DEFAULT_NEEDLE, re.I)
    print('owner 侧 live 过程性结论（默认检索词）= %d' % owner_side_count(DEFAULT_PATTERN, None))
    print('live 结论总数 = %s；标记删除行总数 = %s' % (
        psql('select count(*) from documents where deleted_at is null'),
        psql('select count(*) from documents where deleted_at is not null')))
    if args.ids_file:
        ids = read_ids(args.ids_file)
        print('清单内 %d 个 id：仍为 live = %s，已标记删除 = %s' % (
            len(ids),
            psql('select count(*) from documents where id in (%s) and deleted_at is null' % sql_list(ids)),
            psql('select count(*) from documents where id in (%s) and deleted_at is not null' % sql_list(ids))))
    text = representation_text(args.max_conclusions)
    hits = needle.findall(text)
    print('孩子画像（最近 %d 条结论口径，%d 字符）中疑似过程性措辞出现次数 = %d' % (
        args.max_conclusions, len(text), len(hits)))
    if hits:
        for m in re.finditer(r'[^.\n]{0,80}(%s)[^.\n]{0,80}' % (args.needle or DEFAULT_NEEDLE), text, re.I):
            print('  残留: %s' % m.group(0).strip()[:200])


def main():
    p = argparse.ArgumentParser(description='KidPal Honcho 记忆库脏结论清理工具')
    sub = p.add_subparsers(dest='cmd')
    s = sub.add_parser('scan', help='只读：列出 owner 侧可疑的过程性结论')
    s.add_argument('--pattern')
    s.add_argument('--exclude')
    s.add_argument('--ids-file')
    s.set_defaults(fn=cmd_scan)
    d = sub.add_parser('delete', help='按 id 清单备份并删除')
    d.add_argument('--ids-file', required=True)
    d.add_argument('--dry-run', action='store_true')
    d.set_defaults(fn=cmd_delete)
    v = sub.add_parser('verify', help='只读：复查残留与画像')
    v.add_argument('--ids-file')
    v.add_argument('--needle')
    # 画像接口上限 max_conclusions=100（2026-12-12 实测：传 200 被拒 422）
    v.add_argument('--max-conclusions', type=int, default=100)
    v.set_defaults(fn=cmd_verify)
    args = p.parse_args()
    if not getattr(args, 'fn', None):
        p.print_help()
        return 2
    args.fn(args)
    return 0


if __name__ == '__main__':
    sys.exit(main())
