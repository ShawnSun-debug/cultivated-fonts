#!/usr/bin/env python3
"""构建开源版「Claude 观感」字体：Inter + Newsreader + JetBrains Mono + 思源
输出：整字 TTFs（供手机/桌面）+ 站点 woff2 子集
"""
import glob
import os
import sys

from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables.O_S_2f_2 import calcCodePageRanges, intersectUnicodeRanges

ROOT = os.path.dirname(os.path.abspath(__file__))
OFL = os.path.join(ROOT, "_ofl")
RAW = os.path.join(ROOT, "_raw")
OUT = os.path.join(ROOT, "open")
SITE = "/sdcard/CultivatED/site"

DROP = ["GSUB", "GPOS", "GDEF", "BASE", "VORG", "vhea", "vmtx", "VVAR", "HVAR",
        "STAT", "avar", "fvar", "gvar", "cvar", "MVAR", "gasp", "prep", "cvt ",
        "fpgm", "DSIG", "LTSH", "hdmx", "VDMX"]


def gb2312_level1():
    s = set()
    for hi in range(0xB0, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                s.add(bytes([hi, lo]).decode("gb2312"))
            except UnicodeDecodeError:
                pass
    return s


def site_chars():
    chars = set("　、。，．·；：？！…—～《》〈〉「」『』【】〔〕（）［］｛｝“”‘’·"
                "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~ "
                "←→↑↓↔✓✔✕✖★☆•◦►▶◀▲▼◆◇○●※§¶†‡‰′″€£¥₹©®™")
    for pat in ("*.html", "assets/*.js", "assets/*.css"):
        for p in glob.glob(os.path.join(SITE, pat)):
            try:
                chars.update(open(p, encoding="utf-8", errors="ignore").read())
            except OSError:
                pass
    chars |= gb2312_level1()
    return {c for c in chars if ord(c) >= 0x20 and not (0x7F <= ord(c) <= 0x9F)}


def do_subset(font, unicodes):
    opts = subset.Options()
    opts.drop_tables += DROP
    opts.layout_features = ["kern", "liga", "calt"]
    opts.notdef_outline = True
    s = subset.Subsetter(options=opts)
    s.populate(unicodes=unicodes)
    s.subset(font)
    for t in DROP:
        if t in font:
            del font[t]
    return font


def norm(font, family, style, weight, chars):
    if font["head"].unitsPerEm != 1000:
        scale_upem(font, 1000)
    do_subset(font, [ord(c) for c in chars])
    ps = f"{family.replace(' ', '')}-{style}"
    name = font["name"]
    name.names = []
    for pid, eid, lid in [(3, 1, 0x409), (1, 0, 0)]:
        for nid, val in ((0, "Cultivated Open Fonts"), (1, family), (2, style),
                         (3, f"{ps};Version 1.000"), (4, f"{family} {style}"),
                         (5, "Version 1.000"), (6, ps), (16, family), (17, style)):
            name.setName(val, nid, pid, eid, lid)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    if style == "Bold":
        os2.fsSelection = (os2.fsSelection & ~0x40) | 0x20
        font["head"].macStyle |= 0x01
    else:
        os2.fsSelection = (os2.fsSelection & ~0x20) | 0x40
        font["head"].macStyle &= ~0x01
    hhea = font["hhea"]
    hhea.ascent, hhea.descent, hhea.lineGap = 1160, -320, 0
    os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap = 880, -120, 0
    os2.usWinAscent, os2.usWinDescent = 1160, 320
    codes = set(font.getBestCmap().keys())
    os2.ulUnicodeRange1 = os2.ulUnicodeRange2 = os2.ulUnicodeRange3 = os2.ulUnicodeRange4 = 0
    os2.ulCodePageRange1 = os2.ulCodePageRange2 = 0
    for b in intersectUnicodeRanges(codes):
        attr = f"ulUnicodeRange{b // 32 + 1}"
        setattr(os2, attr, getattr(os2, attr) | (1 << (b % 32)))
    for b in calcCodePageRanges(codes):
        attr = f"ulCodePageRange{b // 32 + 1}"
        setattr(os2, attr, getattr(os2, attr) | (1 << (b % 32)))
    return font


def site_only_chars():
    chars = set("　、。，．·；：？！…—～《》〈〉「」『』【】〔〕（）［］｛｝“”‘’·"
                "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
                "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~ ")
    for pat in ("*.html", "assets/*.js", "assets/*.css"):
        for p in glob.glob(os.path.join(SITE, pat)):
            try:
                chars.update(open(p, encoding="utf-8", errors="ignore").read())
            except OSError:
                pass
    return {c for c in chars if ord(c) >= 0x20}


def build_one(latin_path, cjk_path, family, style, weight, chars, out_name):
    latin = TTFont(latin_path)
    cjk = TTFont(cjk_path)
    cjk.flavor = None
    latin = norm(latin, family, style, weight, chars)
    cjk = norm(cjk, family, style, weight, chars)
    tmp = []
    for f, tag in ((latin, "latin"), (cjk, "cjk")):
        p = os.path.join(OUT, f"_tmp_{out_name}_{tag}.ttf")
        f.save(p)
        tmp.append(p)
    merged = Merger().merge(tmp)
    for p in tmp:
        os.remove(p)
    merged.save(os.path.join(OUT, f"{out_name}.ttf"))
    # woff2 子集
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.drop_tables += DROP
    opts.layout_features = ["kern", "liga", "calt"]
    wf = TTFont(os.path.join(OUT, f"{out_name}.ttf"))
    s = subset.Subsetter(options=opts)
    s.populate(unicodes=[ord(c) for c in site_only_chars()])
    s.subset(wf)
    wf.flavor = "woff2"
    web = os.path.join(OUT, "web")
    os.makedirs(web, exist_ok=True)
    wf.save(os.path.join(web, out_name.replace("-", "-") + ".woff2"))
    print(f"  {out_name}: ttf={os.path.getsize(os.path.join(OUT, out_name + '.ttf'))/1e6:.1f}MB "
          f"woff2={os.path.getsize(os.path.join(web, out_name + '.woff2'))/1024:.0f}KB "
          f"glyphs={wf['maxp'].numGlyphs} cmap={len(wf.getBestCmap())}", flush=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    chars = site_chars()
    print(f"站点字符 {len(chars)} 个", flush=True)
    jobs = [
        (f"{OFL}/newsreader-400.woff", f"{RAW}/NSSC400.woff", "Cultivated Serif", "Regular", 400, "cultivated-serif-400"),
        (f"{OFL}/newsreader-700.woff", f"{RAW}/NSSC700.woff", "Cultivated Serif", "Bold", 700, "cultivated-serif-700"),
        (f"{OFL}/inter-400.woff", f"{RAW}/NHSC400.woff", "Cultivated Sans", "Regular", 400, "cultivated-sans-400"),
        (f"{OFL}/inter-700.woff", f"{RAW}/NHSC700.woff", "Cultivated Sans", "Bold", 700, "cultivated-sans-700"),
    ]
    for latin, cjk, fam, style, w, name in jobs:
        print(f"[{name}] 构建中…", flush=True)
        build_one(latin, cjk, fam, style, w, chars, name)

    # mono：只有西文（JetBrains Mono），中文回退系统
    mono = TTFont(f"{OFL}/jbmono-400.woff")
    mono.flavor = None
    mono = norm(mono, "Cultivated Mono", "Regular", 400, chars)
    mono.save(os.path.join(OUT, "cultivated-mono-400.ttf"))
    opts = subset.Options()
    opts.flavor = "woff2"
    wf = TTFont(os.path.join(OUT, "cultivated-mono-400.ttf"))
    s = subset.Subsetter(options=opts)
    s.populate(unicodes=[ord(c) for c in chars])
    s.subset(wf)
    wf.flavor = "woff2"
    wf.save(os.path.join(OUT, "web", "cultivated-mono-400.woff2"))
    print(f"  cultivated-mono-400: woff2={os.path.getsize(os.path.join(OUT, 'web', 'cultivated-mono-400.woff2'))/1024:.0f}KB")
    print("OPEN_BUILD_DONE")


if __name__ == "__main__":
    main()
