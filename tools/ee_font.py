# -*- coding: utf-8 -*-
"""把增强版 fonts.kpf 里的界面字体换成「澹雅明体A」，并按实际用字子集化。

用法:
    python ee_font.py            # 生成子集字体并写入 fonts.kpf
    python ee_font.py --restore  # 从 ee_bak 还原 fonts.kpf

说明:
    - 引擎按文件名加载 fonts/NotoSans-Regular.ttf / NotoSans-Bold.ttf / Montserrat-Regular.ttf
    - 子集 = 全部中文文本用字 + ASCII + Latin-1 + 通用标点 + 全角 + GB2312 全字表
    - 子集后单个字体约 2.5MB（原字体 24.7MB），三份共约 7.6MB
"""
import json
import os
import shutil
import sys
import zipfile

sys.path.insert(0, r"G:\BladeRunner_CN_work")
from build_mix import read_mix, parse_tre, mix_hash
from fontTools import subset
from fontTools.ttLib import TTFont

G = r"G:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
BAK = r"G:\BladeRunner_CN_work\ee_bak\fonts.kpf"
FONT_SRC = r"F:\Font\简中字体\澹雅明体A.ttf"
CN_MIX = r"G:\BladeRunner_CN_patch\SUBTITLES_CN.MIX"
UI_ZH = r"G:\BladeRunner_CN_work\ui_zh_manual.json"
WORK = r"G:\BladeRunner_CN_work\ee_work"

TARGETS = ["fonts/NotoSans-Regular.ttf", "fonts/NotoSans-Bold.ttf",
           "fonts/Montserrat-Regular.ttf"]

CUTSCENE = ["INTRO", "MW_A", "MW_B01", "MW_B02", "MW_B03", "MW_B04", "MW_B05",
            "MW_C01", "MW_C02", "MW_C03", "MW_D", "INTRGT",
            "END01A", "END01B", "END01C", "END01D", "END01E", "END01F",
            "END03", "END04A", "END04B", "END04C", "END06"]


def used_chars():
    """只统计游戏真正会显示的中文（英文字幕 TRE + 过场 TRE + 界面词条）"""
    names = {mix_hash("INGQUO_E.TRE"): "dlg"}
    for c in CUTSCENE:
        names[mix_hash("%s_E.TRE" % c)] = c
    out = set()
    d = read_mix(CN_MIX)
    for h, tag in names.items():
        if h not in d:
            print("  ! 缺少条目", tag)
            continue
        for i, s in parse_tre(d[h]):
            out |= set(s.decode("utf-8", "replace"))
    for v in json.load(open(UI_ZH, encoding="utf-8")).values():
        out |= set(v)
    return {c for c in out if ord(c) >= 0x20}


def gb2312():
    out = set()
    for hi in range(0xB0, 0xF8):
        for lo in range(0xA1, 0xFF):
            try:
                out.add(bytes([hi, lo]).decode("gb2312"))
            except Exception:
                pass
    return out


def build_subset(path):
    cs = used_chars()
    print("  文本用字 %d" % len(cs))
    cs |= {chr(c) for c in range(0x20, 0x7F)}            # ASCII
    cs |= {chr(c) for c in range(0xA0, 0x180)}           # Latin-1 / 扩展
    cs |= {chr(c) for c in range(0x2010, 0x2030)}        # 通用标点
    cs |= {chr(c) for c in range(0x3000, 0x3040)}        # 中日韩标点
    cs |= {chr(c) for c in range(0xFF00, 0xFFF0)}        # 全角
    cs |= gb2312()

    cmap = set(TTFont(FONT_SRC, fontNumber=0).getBestCmap())
    miss = [c for c in used_chars() if ord(c) not in cmap]
    if miss:
        print("  ! 字体缺字:", "".join(miss))
    else:
        print("  字体完整覆盖，无缺字")

    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.name_legacy = True
    opts.hinting = True
    opts.drop_tables = []
    opts.recalc_bounds = True
    fo = subset.load_font(FONT_SRC, opts)
    ss = subset.Subsetter(options=opts)
    ss.populate(unicodes=[ord(c) for c in cs])
    ss.subset(fo)
    subset.save_font(fo, path, opts)
    print("  子集 %s  %.2f MB (%d 字符)" % (os.path.basename(path),
                                          os.path.getsize(path) / 1e6, len(cs)))
    return path


def apply():
    os.makedirs(WORK, exist_ok=True)
    sub = build_subset(os.path.join(WORK, "DYmingA_sub.ttf"))
    data = open(sub, "rb").read()

    src = zipfile.ZipFile(BAK)
    target = os.path.join(G, "fonts.kpf")
    tmp = target + ".new"
    with zipfile.ZipFile(tmp, "w") as dst:
        for info in src.infolist():
            if info.filename in TARGETS:
                dst.writestr(info.filename, data, compress_type=zipfile.ZIP_DEFLATED)
            else:
                dst.writestr(info, src.read(info.filename),
                             compress_type=info.compress_type)
    src.close()
    shutil.move(tmp, target)
    print("写入 %s  %.1f MB" % (target, os.path.getsize(target) / 1e6))


def restore():
    shutil.copy2(BAK, os.path.join(G, "fonts.kpf"))
    print("已还原 fonts.kpf")


if __name__ == "__main__":
    restore() if "--restore" in sys.argv else apply()
