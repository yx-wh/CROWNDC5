#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分片工具：把词典源文本切成可在 GitHub 上评审的小文件，或拼回去。

为什么分片：单个 book.txt 有 132MB，超过 GitHub 单文件 100MB 硬限，
而且改一个词条就要在 diff 里翻整本书。切成 1MB 左右的片后，
每次改动只落在某个 part-NNN.txt 里，PR 里能直接看。

用法：
  python3 tools/parts.py split --src book_hans.txt --out parts --size 1000
  python3 tools/parts.py join  --dir parts --out dist/book.txt
  python3 tools/parts.py check --dir parts
"""
import argparse
import glob
import hashlib
import os
import re
import sys

SEP = b"\r\n</>\r\n"


def read_blocks(path):
    data = open(path, "rb").read()
    blocks = data.split(SEP)
    if blocks and blocks[-1] == b"":
        blocks.pop()
    return blocks


def cmd_split(args):
    blocks = read_blocks(args.src)
    os.makedirs(args.out, exist_ok=True)
    for f in glob.glob(os.path.join(args.out, "part-*.txt")):
        os.remove(f)
    n = 0
    for i in range(0, len(blocks), args.size):
        chunk = blocks[i:i + args.size]
        p = os.path.join(args.out, "part-%03d.txt" % n)
        with open(p, "wb") as f:
            f.write(SEP.join(chunk) + SEP)
        n += 1
    sizes = [os.path.getsize(os.path.join(args.out, "part-%03d.txt" % i))
             for i in range(n)]
    print("记录 %d 条 -> %d 片（单片最大 %.1f MB，平均 %.2f MB）"
          % (len(blocks), n, max(sizes) / 1048576, sum(sizes) / n / 1048576))


def cmd_join(args):
    files = sorted(glob.glob(os.path.join(args.dir, "part-*.txt")))
    if not files:
        sys.exit("没有找到分片：%s/part-*.txt" % args.dir)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    h = hashlib.sha256()
    with open(args.out, "wb") as f:
        for p in files:
            data = open(p, "rb").read()
            h.update(data)
            f.write(data)
    print("%d 片 -> %s（%.1f MB，sha256 %s）"
          % (len(files), args.out, os.path.getsize(args.out) / 1048576,
             h.hexdigest()[:16]))


def cmd_check(args):
    files = sorted(glob.glob(os.path.join(args.dir, "part-*.txt")))
    if not files:
        sys.exit("没有找到分片：%s/part-*.txt" % args.dir)
    seen, dup, total, bad, kana = set(), 0, 0, [], 0
    for p in files:
        data = open(p, "rb").read()
        if not data.endswith(SEP):
            bad.append("%s 结尾缺少分隔符（可能被编辑器去掉了换行）" % os.path.basename(p))
        blocks = data.split(SEP)
        if blocks and blocks[-1] == b"":
            blocks.pop()
        for b in blocks:
            total += 1
            nl = b.find(b"\r\n")
            if nl <= 0:
                bad.append("%s 第 %d 条缺少「词头 + 换行」结构" % (os.path.basename(p), total))
                continue
            key = b[:nl].decode("utf-8", "replace")
            body = b[nl + 2:]
            if not body.startswith(b"@@@LINK=") and b"<" not in body:
                bad.append("%s 第 %d 条「%s」正文没有 HTML 标签（可能被洗成纯文本）"
                           % (os.path.basename(p), total, key))
            if key in seen:
                dup += 1
            seen.add(key)
            if re.search(r"[\u3040-\u309f\u30a0-\u30ff]", key):
                kana += 1
    print("分片 %d，记录 %d，唯一词头 %d，重复词头 %d，含假名词头 %d"
          % (len(files), total, len(seen), dup, kana))
    for m in bad[:10]:
        print("  !!", m)
    if bad:
        sys.exit("结构校验未通过：%d 处" % len(bad))
    print("结构校验通过")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("split")
    s.add_argument("--src", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--size", type=int, default=1000, help="每片记录数")
    s.set_defaults(func=cmd_split)
    j = sub.add_parser("join")
    j.add_argument("--dir", required=True)
    j.add_argument("--out", required=True)
    j.set_defaults(func=cmd_join)
    c = sub.add_parser("check")
    c.add_argument("--dir", required=True)
    c.set_defaults(func=cmd_check)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
