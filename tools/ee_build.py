# -*- coding: utf-8 -*-
"""增强版中文化构建：把经典版中文 + UI 词条写入 BladeRunnerEngine.kpf 的 loc_en.txt"""
import json
import os
import re
import shutil
import sys
import zipfile

sys.path.insert(0, r"G:\BladeRunner_CN_work")
from build_mix import read_mix, parse_tre, mix_hash

G = r"G:\SteamLibrary\steamapps\common\Blade Runner Enhanced Edition"
BAK = r"G:\BladeRunner_CN_work\ee_bak\BladeRunnerEngine.kpf"
CN_MIX = r"G:\BladeRunner_CN_patch\SUBTITLES_CN.MIX"
UI_ZH = r"G:\BladeRunner_CN_work\ui_zh_manual.json"   # 人工精翻词条

CUTSCENE = ["INTRO", "MW_A", "MW_B01", "MW_B02", "MW_B03", "MW_B04", "MW_B05",
            "MW_C01", "MW_C02", "MW_C03", "MW_D", "INTRGT",
            "END01A", "END01B", "END01C", "END01D", "END01E", "END01F",
            "END03", "END04A", "END04B", "END04C", "END06"]

SECTIONS_UI = ["actors", "clues", "cluetypes", "crimes", "dlgmenu", "scenes",
               "scorers", "spindest", "vk", "ui"]

# 机翻明显翻错的，人工覆盖
FIX = {
    "spindest|POLICE STATION": "警察局",
    "spindest|MCCOY'S APARTMENT": "麦考依的公寓",
    "spindest|RUNCITER'S ANIMALS": "拉尼特动物店",
    "spindest|CHINATOWN": "唐人街",
    "spindest|ANIMOID ROW": "动物街",
    "spindest|TYRELL BUILDING": "泰里尔大厦",
    "spindest|BRADBURY BUILDING": "布莱德伯里大厦",
    "cluetypes|PHOTOGRAPH": "照片",
    "cluetypes|VIDEO CLIP": "视频片段",
    "cluetypes|AUDIO RECORDING": "录音",
    "cluetypes|OBJECT": "物品",
    "ui|ui_clues_label": "线索：",
    "ui|ui_crime_label": "案件：",
    "ui|ui_source_label": "来源：",
    "ui|ui_type_label": "类型：",
    "ui|ui_unknown": "未知",
    "ui|ui_none": "无",
    "ui|ui_filter_phototgraphs": "照片",
    "ui|ui_filter_video_clips": "视频片段",
    "ui|ui_filter_audio_recordings": "录音",
    "ui|ui_filter_objects": "物品",
    "ui|ui_off": "关",
    "ui|ui_on": "开",
    "ui|ui_apply": "应用",
    "ui|ui_paused": "已暂停",
}


def load_cn():
    d = read_mix(CN_MIX)
    out = {}
    for name, blob in d.items():
        try:
            ents = parse_tre(blob)
        except Exception:
            continue
        if not ents:
            continue
        for cand in ["INGQUO_E.TRE"] + ["%s_E.TRE" % c for c in CUTSCENE]:
            if mix_hash(cand) == name:
                out[cand] = {i: s.decode("utf-8", "replace") for i, s in ents}
                break
    return out


def parse_loc(text):
    """返回 [(行类型, key, value, 原始行)]，便于原样重写"""
    rows = []
    cur = None
    for line in text.split("\n"):
        s = line.rstrip("\r")
        t = s.strip()
        if t.startswith("[") and t.endswith("]"):
            cur = t[1:-1]
            rows.append(("sec", cur, "", s))
            continue
        if cur is None:
            rows.append(("raw", "", "", s))
            continue
        m = re.match(r'^([A-Za-z0-9_]+)(\s*=\s*)"(.*)"(\s*)$', t)
        if m:
            rows.append(("ent", m.group(1), m.group(3), s))
        else:
            rows.append(("raw", "", "", s))
    return rows


def build():
    cn = load_cn()
    dlg = cn.get("INGQUO_E.TRE", {})
    cuts = {c + "_E": cn.get("%s_E.TRE" % c, {}) for c in CUTSCENE}
    ui = json.load(open(UI_ZH, encoding="utf-8"))
    for k, v in FIX.items():
        ui[k] = v

    src = zipfile.ZipFile(BAK)
    loc = src.read("loc_en.txt").decode("utf-8", "replace")
    rows = parse_loc(loc)

    out = []
    cur = None
    stat = {}
    for kind, key, val, raw in rows:
        if kind == "sec":
            cur = key
            out.append(raw)
            continue
        if kind != "ent":
            out.append(raw)
            continue
        zh = None
        if cur == "subtitles":
            zh = dlg.get(int(key)) if key.isdigit() else None
        elif cur in cuts:
            zh = cuts[cur].get(int(key)) if key.isdigit() else None
        elif cur in SECTIONS_UI:
            zh = ui.get("%s|%s" % (cur, key))
        if zh:
            zh = zh.replace("\\", "\\\\").replace('"', '\\"')
            out.append('%s = "%s"' % (key, zh))
            stat[cur] = stat.get(cur, 0) + 1
        else:
            out.append(raw)

    newloc = "\n".join(out)
    print("各段替换行数：")
    for k, v in sorted(stat.items(), key=lambda kv: -kv[1]):
        print("   %-12s %d" % (k, v))
    print("合计 %d 行" % sum(stat.values()))

    target = os.path.join(G, "BladeRunnerEngine.kpf")
    tmp = target + ".new"
    with zipfile.ZipFile(tmp, "w") as dst:
        for info in src.infolist():
            data = src.read(info.filename)
            if info.filename == "loc_en.txt":
                data = newloc.encode("utf-8")
            dst.writestr(info, data, compress_type=info.compress_type)
    src.close()
    shutil.move(tmp, target)
    print("写入 %s %.1f MB" % (target, os.path.getsize(target) / 1e6))


def restore():
    for n, s in (("BladeRunnerEngine.kpf", BAK), ("fonts.kpf", r"G:\BladeRunner_CN_work\ee_bak\fonts.kpf")):
        shutil.copy2(s, os.path.join(G, n))
        print("还原", n)


if __name__ == "__main__":
    if "--restore" in sys.argv:
        restore()
    else:
        build()
