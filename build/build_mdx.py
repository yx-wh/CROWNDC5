#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把译好的 sample.txt 打包成 GoldenDict / 词悦 可直接加载的 .mdx + .mdd。

用法: python3 build_mdx.py out/hymt3/sample.txt out/hymt3/CROWNDC5.mdx
"""
import os
import sys
import tempfile

from mdict_utils.reader import MDD
from mdict_utils.writer import pack, pack_mdd_file, pack_mdx_txt

# 原词典目录：只在本地需要从原 mdd 抽资源时用环境变量指定，
# 不写死路径（仓库里走 assets/，CI 里根本用不到）
DICT_DIR = os.environ.get("CROWNDJ5_DIR", "")
# 优先用随仓库提交的 assets/（CI 走这条），没有才回落到本机原词典
def _find_assets():
    """assets/ 可能与脚本同级，也可能在上一级（产物仓里脚本放在 build/）。"""
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "assets"),
              os.path.join(os.path.dirname(here), "assets")):
        if os.path.isdir(p):
            return p
    return os.path.join(here, "assets")


ASSETS = os.environ.get("CROWNDC5_ASSETS") or _find_assets()
SRC_MDD = os.path.join(DICT_DIR, "CROWNDJ5.mdd")
NEED = {"sound.png"}
LOCAL_FILES = ["CROWNDJ5.css"]

# 性标记配色（♂ 蓝 / ♀ 红 / ∅ 绿）
EXTRA_CSS = """
.kg_hinsi.g-m{color:#0068B7;font-weight:bold}
.kg_hinsi.g-f{color:#D0101F;font-weight:bold}
.kg_hinsi.g-n{color:#3E9B00;font-weight:bold}
"""

TITLE = "克劳恩德汉词典 第5版（语模试作版）"
DESC = ("据《克劳恩德日词典 第5版》的日文释义，经本地腾讯Hy-MT3-30B-A3B译为简体中文，"
        "HTML 结构（标签树 / class / 层级 / 例句德语原文）100% 保留。")


def collect_resources():
    """收集要打进 mdd 的资源；找不到就返回空（只出 mdx，不让构建失败）。

    assets/ 里是成品实际引用到的 8 个图标 + CSS（约 64 KB），
    CI 没有原词典，靠这份资源也能打出完整的造型。
    """
    out = {}
    if os.path.isdir(ASSETS):
        for f in sorted(os.listdir(ASSETS)):
            p = os.path.join(ASSETS, f)
            if os.path.isfile(p):
                out[f] = open(p, "rb").read()
    else:
        if DICT_DIR and os.path.isfile(SRC_MDD):
            for name, content in MDD(SRC_MDD).items():
                n = name.decode("utf-8", "ignore") if isinstance(name, bytes) else name
                n = n.lstrip("\\")
                if n in NEED:
                    out[n] = content
        for f in LOCAL_FILES:                  # 词典目录里的外部资源
            p = os.path.join(DICT_DIR, f)
            if os.path.isfile(p):
                out[f] = open(p, "rb").read()
    for k in list(out):                        # 性标记配色，只追加一次
        if k.lower().endswith(".css"):
            out[k] += EXTRA_CSS.encode("utf-8")
    if not out:
        print("（未找到词典资源，跳过 mdd：图标与 CSS 由用户自备）")
    return out


def main(src_txt, out_mdx):
    d = pack_mdx_txt(src_txt)
    print("词条数:", len(d))
    pack(out_mdx, d, title=TITLE, description=DESC, encoding="UTF-8")
    print("MDX ->", out_mdx, os.path.getsize(out_mdx), "bytes")

    res = collect_resources()
    if not res:
        return

    # CSS 额外落到 mdx 同目录一份：GoldenDict-ng 里「本地松散文件优先于 mdd」，
    # 词悦里外部 .css 直接覆盖 mdd 内的副本。用户把原版 mdd 改名覆盖掉我们
    # 那个小 mdd 之后，排版和性标记配色仍然跟着生效。
    out_dir = os.path.dirname(out_mdx) or "."
    for name, data in res.items():
        if name.lower().endswith(".css"):
            open(os.path.join(out_dir, name), "wb").write(data)
            print("CSS ->", os.path.join(out_dir, name), len(data), "bytes")

    with tempfile.TemporaryDirectory() as td:
        for k, v in res.items():
            open(os.path.join(td, k), "wb").write(v)
        md = pack_mdd_file(td)
        out_mdd = out_mdx.rsplit(".", 1)[0] + ".mdd"
        pack(out_mdd, md, encoding="UTF-16", is_mdd=True)
    print("MDD ->", out_mdd, "资源:", list(res))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
