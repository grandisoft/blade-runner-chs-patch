# -*- coding: utf-8 -*-
"""字幕译文统一与排版修整（术语、人名、标点、空格）。

    python zh_polish.py [--apply]
    默认演练：只输出统计与样例；--apply 才写回 MIX。
"""
import os
import re
import sys

sys.path.insert(0, r"G:\BladeRunner_CN_work")
from build_mix import read_mix, write_mix, parse_tre, make_tre, mix_hash

MIX = r"G:\BladeRunner_CN_patch\SUBTITLES_CN.MIX"
CUTSCENE = ["INTRO", "MW_A", "MW_B01", "MW_B02", "MW_B03", "MW_B04", "MW_B05",
            "MW_C01", "MW_C02", "MW_C03", "MW_D", "INTRGT",
            "END01A", "END01B", "END01C", "END01D", "END01E", "END01F",
            "END03", "END04A", "END04B", "END04C", "END06"]

# 人名 / 术语统一（左：旧写法，右：KIA 界面口径）
TERMS = [
    ("泰里尔", "泰瑞尔"),
    ("萨蒂克", "萨迪克"),
    ("埃森德拉", "艾森杜勒"),
    ("艾森德拉", "艾森杜勒"),
    ("厄里", "厄利"),
    ("刀锋跑者", "银翼杀手"),
    ("泽米战争", "双子座战役"),
    ("泽米战场", "双子座战场"),
    ("泽米", "双子座"),
]
RE_NAME = [
    (re.compile(r"豪威\s*[·・]?\s*李"), "豪伊·李"),
    (re.compile(r"西巴斯汀|塞巴斯蒂安"), "塞巴斯蒂安"),
    (re.compile(r"克洛維斯"), "克洛维斯"),
]

FULL = {",": "，", ".": "。", "!": "！", "?": "？", ":": "：",
        ";": "；", "(": "（", ")": "）"}
CJK = r"\u4e00-\u9fff\u3000-\u303f"

# 明显的机翻骨折句，逐条人工修正（已核对英文原文）
MANUAL = {
    5100: "是，那阵子真是险象环生。",
    140180: "给我“退休”几个皮囊货，也许能给你个折扣。",
    990350: "闪电小队。复制人分队。双子座战役。",
    30600: "还有包含它们的整个类别。",
    30610: "是关于厄利的吗？我可以告诉你——",
    30660: "如果是关于厄利，我可以用你要的任何方式帮你。",
    30680: "听着，我愿意指证厄利。",
    3520: "嘿，厄利。",
    3555: "正是像你这样的人让这个国家伟大，厄利。",
    8513: "厄利，最近怎么样？",
    645: "他在拐角的豪伊·李店里干过。",
}

# 纯音效占位符
PLACEHOLDER = {"(boop)": "（哔）", "(boop).": "（哔）"}

# 全局最终统一（昵称、异体字）
POST = [("瘦子", "斯莱姆"), ("斯林", "斯莱姆"), ("什麽", "什么"), ("甚麽", "什么")]

# 逐句精翻（已核对英文原文，见 subfix.json）
import json
_p = r"G:\BladeRunner_CN_work\subfix.json"
if os.path.exists(_p):
    MANUAL.update({int(k): v for k, v in json.load(open(_p, encoding="utf-8")).items()})


def norm(s):
    """标点与空格规范化：中文旁边的半角标点转全角，去掉汉字间多余空格"""
    out = []
    for i, ch in enumerate(s):
        prev = s[i - 1] if i else ""
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if ch in FULL and (re.match("[%s]" % CJK, prev) or re.match("[%s]" % CJK, nxt)):
            out.append(FULL[ch])
        else:
            out.append(ch)
    t = "".join(out)
    t = re.sub(r"(?<=[%s])\s+(?=[%s])" % (CJK, CJK), "", t)
    t = re.sub(r"(?<=[%s])\s+(?=[，。！？：；、）])" % CJK, "", t)
    t = re.sub(r"(?<=[，。！？：；（、])\s+(?=[%s])" % CJK, "", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t.strip()


def main(apply=False):
    ents = read_mix(MIX)
    stat = {"term": 0, "manual": 0, "punct": 0}
    samples = []
    for key in ["INGQUO_E.TRE"] + ["%s_E.TRE" % c for c in CUTSCENE]:
        h = mix_hash(key)
        if h not in ents:
            continue
        cnt = 0
        new = []
        for tid, raw in parse_tre(ents[h]):
            s = raw.decode("utf-8", "replace")
            old = s
            if tid in MANUAL:
                s = MANUAL[tid]
                stat["manual"] += 1
            elif s.strip() in PLACEHOLDER:
                s = PLACEHOLDER[s.strip()]
            else:
                for a, b in TERMS:
                    if a in s:
                        s = s.replace(a, b)
                        stat["term"] += 1
                for rx, rep in RE_NAME:
                    s = rx.sub(rep, s)
                n = norm(s)
                if n != s:
                    stat["punct"] += 1
                    s = n
            for a, b in POST:
                s = s.replace(a, b)
            if s != old and len(samples) < 40:
                samples.append((key, tid, old, s))
            new.append((tid, s))
            cnt += 1
        ents[h] = make_tre(new)
        print("%-14s %d 条" % (key, cnt))
    print("改术语 %d 处 / 手改 %d 条 / 排版 %d 条" %
          (stat["term"], stat["manual"], stat["punct"]))
    for k, tid, o, n in samples[:15]:
        print("  %s %s\n    旧 %s\n    新 %s" % (k, tid, o, n))
    if apply:
        write_mix(MIX, ents)
        print("已写入", MIX, "%.2f MB" % (os.path.getsize(MIX) / 1e6))


if __name__ == "__main__":
    main("--apply" in sys.argv)
