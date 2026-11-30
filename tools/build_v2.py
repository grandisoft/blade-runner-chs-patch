"""Build the final Chinese SUBTITLES.MIX.

Correctness first:
  * subtitle IDs are copied verbatim from the English TREs -> timing is exact
  * every line has a Chinese text derived from *that* line
  * official 1997 wording is used only where the line is confirmed by a
    monotonic anchor chain plus a local 1:1 alignment
"""
import json, os, re, struct, collections
import argostranslate.translate as tr
from build_mix import read_mix, write_mix, make_tre, mix_hash, parse_tre, ORIG_MIX, GAME

WORK = 'G:/BladeRunner_CN_work'
POOL_A, POOL_B = 0x2175a, 0x44e03          # in-game dialogue + narration
CUT_A, CUT_B = 0x1e3cb, 0x216a8            # cutscene subtitles
FONT_SRC = 'C:/Windows/Fonts/simhei.ttf'
FONT_NAME = 'BRCN.TTF'
PREFIXES = ['WSTLGO', 'BRLOGO', 'INTRO', 'MW_A', 'MW_B01', 'MW_B02', 'MW_B03', 'MW_B04',
            'MW_B05', 'INTRGT', 'MW_C01', 'MW_C02', 'MW_C03', 'MW_D', 'END04A', 'END04B',
            'END04C', 'END06', 'END01A', 'END01B', 'END01C', 'END01D', 'END01E', 'END01F',
            'END03', 'TB_FLY']

CJK = re.compile(r'[\u4e00-\u9fff]')
BAD = re.compile(r'[\u0400-\u04ff\u3100-\u312f\uac00-\ud7af\ue000-\uf8ff\u0600-\u06ff]')

# machine translation gets normalised to the 1997 official names
GLOSSARY = [
    ('麦考伊', '麦考依'), ('提利尔', '泰里尔'), ('克洛维斯', '克罗维斯'),
    ('萨迪克', '萨蒂克'), ('伊佐', '艾索'), ('玛姬', '麦琪'), ('豪伊', '豪威'),
    ('露西', '露茜'), ('德克托拉', '迪托拉'), ('霍尔登', '霍顿'),
    ('布赖恩特', '布兰德'), ('布莱恩特', '布兰德'), ('莫拉吉', '莫拉奇'),
    ('塞巴斯蒂安', '赛巴斯第安'), ('塞巴斯蒂安', '赛巴斯第安'), ('厄尔', '厄里'),
    ('鲍勃', '鲍伯'), ('汉森', '哈桑'), ('拉沙尔', '瑞佳'), ('德克', '戴卡德'),
    ('格里戈里', '哥瑞高兰'), ('卢瑟', '鲁泽'), ('兰斯', '兰斯'),
]

# argos occasionally returns garbage for very short lines
MANUAL = {
    "She.": '她。',
    "She...": '她……',
    'Wait, I just-- Argh!': '等等，我刚刚——呃啊！',
    'You pour yourself a drink.': '你给自己倒了杯酒。',
    'Just a sec.': '等一下。',
    'Wait a minute.': '等等。',
    'Sounds like a plan. Set it up.': '听起来不错，就这么办。',
    "That's fine, kid. Just walk away. I knew you didn't have the cojones.": '算了，小子，走吧。我就知道你不敢。',
    'Help! Help! He tried to touch me.': '救命！救命！他想摸我。',
    "You for real I'm thinking.": '你是认真的吧，我想。',
    'I know, I know!': '我知道，我知道！',
    'Aah, police...': '啊，警察……',
    'Hey! I got eyes.': '嘿！我有眼睛。',
    "And maybe I'd done him a favor too, since his animals were all dead.": '也许我还帮了他一个忙，因为他的动物全都死了。',
    'And now it was dogs. Three of them.': '现在是狗了，三条。',
    'I...': '我……',
    'Run! Run!': '快跑！快跑！',
}


def norm(s):
    return ''.join(CJK.findall(s))


def bigrams(s):
    s = norm(s)
    return {s[i:i + 2] for i in range(len(s) - 1)} if len(s) > 1 else set(s)


def dice(a, b):
    if not a or not b:
        return 0.0
    return 2.0 * len(a & b) / (len(a) + len(b))


def read_pool(a, b):
    d = open('G:/BLADE RUNNER/95blade.dll', 'rb').read()
    out = []
    for chunk in d[a:b].split(b'\x00'):
        try:
            s = chunk.decode('gb18030')
        except Exception:
            s = ''
        out.append(s if all(ord(c) >= 32 or c in '\r\n\t' for c in s) else '')
    while out and not out[-1].strip():
        out.pop()
    return out


def translate(text):
    if text in MANUAL:
        return MANUAL[text]
    try:
        out = tr.translate(text, 'en', 'zh') or ''
    except Exception:
        out = ''
    if BAD.search(out) or not CJK.search(out):
        out = ''
    return out


def polish(zh):
    for a, b in GLOSSARY:
        zh = zh.replace(a, b)
    return zh


def seg_align(lo_i, hi_i, lo_j, hi_j, bg_i, bg_j):
    """Needleman-Wunsch over short segments; returns list of (i, j)."""
    n = hi_i - lo_i
    m = hi_j - lo_j
    if n <= 0 or m <= 0:
        return []
    if n == m:
        return [(lo_i + k, lo_j + k) for k in range(n)]
    GAP = -0.30
    NEG = -9.0
    dp = [[NEG] * (m + 1) for _ in range(n + 1)]
    tb = [[0] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0.0
    for x in range(1, n + 1):
        dp[x][0] = dp[x - 1][0] + GAP; tb[x][0] = 1
    for y in range(1, m + 1):
        dp[0][y] = dp[0][y - 1] + GAP; tb[0][y] = 2
    for x in range(1, n + 1):
        bi = bg_i[lo_i + x - 1]
        for y in range(1, m + 1):
            sc = dice(bi, bg_j[lo_j + y - 1])
            best = dp[x - 1][y - 1] + sc
            bt = 0
            if dp[x - 1][y] + GAP > best:
                best = dp[x - 1][y] + GAP; bt = 1
            if dp[x][y - 1] + GAP > best:
                best = dp[x][y - 1] + GAP; bt = 2
            dp[x][y] = best; tb[x][y] = bt
    pairs = []
    x, y = n, m
    while x > 0 and y > 0:
        t = tb[x][y]
        if t == 0:
            pairs.append((lo_i + x - 1, lo_j + y - 1)); x -= 1; y -= 1
        elif t == 1:
            x -= 1
        else:
            y -= 1
    pairs.reverse()
    return pairs


def anchors_for(mt_list, pool, post_min_score=0.42, margin=0.08):
    pool_bg = [bigrams(s) for s in pool]
    df = collections.Counter()
    for s in pool:
        for c in set(norm(s)):
            df[c] += 1
    postings = collections.defaultdict(list)
    for j, s in enumerate(pool):
        for c in set(norm(s)):
            if df[c] <= 600:
                postings[c].append(j)
    best_j = [None] * len(mt_list)
    best_s = [0.0] * len(mt_list)
    second = [0.0] * len(mt_list)
    for i, m in enumerate(mt_list):
        bg = bigrams(m)
        if not bg:
            continue
        chars = sorted(set(norm(m)), key=lambda c: df[c])[:4]
        cand = collections.Counter()
        for c in chars:
            for j in postings.get(c, ()):
                cand[j] += 1
        if not cand:
            continue
        scored = sorted(((dice(bg, pool_bg[j]), j) for j, _ in cand.most_common(300)), reverse=True)
        best_s[i], best_j[i] = scored[0]
        if len(scored) > 1:
            second[i] = scored[1][0]
    cand = [(i, best_j[i]) for i in range(len(mt_list))
            if best_j[i] is not None and best_s[i] >= post_min_score and best_s[i] - second[i] >= margin]
    # longest monotone chain on j
    n = len(cand)
    if not n:
        return [], pool_bg
    dp = [1] * n; prev = [-1] * n
    for a in range(n):
        for b in range(max(0, a - 80), a):
            if cand[b][1] < cand[a][1] and dp[b] + 1 > dp[a]:
                dp[a] = dp[b] + 1; prev[a] = b
    k = max(range(n), key=lambda x: dp[x])
    chain = []
    while k >= 0:
        chain.append(cand[k]); k = prev[k]
    chain.reverse()
    return chain, pool_bg


def build_track(en_list, mt_list, pool, label):
    """Return list of final Chinese strings, one per en entry."""
    chain, pool_bg = anchors_for(mt_list, pool)
    bounds = [(-1, -1)] + chain + [(len(en_list), len(pool))]
    out = []
    for i in range(len(en_list)):
        m = (mt_list[i] or '').strip()
        if not m or BAD.search(m) or not CJK.search(m):
            m = translate(en_list[i]) or m
        out.append(polish(m))
    official = 0; mtc = 0
    for (i0, j0) in chain:
        out[i0] = polish(pool[j0])
        official += 1
    for a in range(len(bounds) - 1):
        li, lj = bounds[a]
        hi, hj = bounds[a + 1]
        n = hi - li - 1
        m = hj - lj - 1
        pairs = seg_align(li + 1, hi, lj + 1, hj,
                          [bigrams(x) for x in mt_list], pool_bg)
        # equal, short segments between two verified anchors can be paired by
        # position even when the machine translation is too poor to score
        positional = (n == m and 0 < n <= 12)
        for i, j in pairs:
            zh = pool[j].strip()
            if not zh:
                continue
            if positional or dice(bigrams(mt_list[i]), pool_bg[j]) >= 0.10:
                out[i] = polish(zh); official += 1
    for i, s in enumerate(en_list):
        if not out[i]:
            out[i] = polish(translate(s)); mtc += 1
    print(f'{label}: entries {len(en_list)} official {official} mt {mtc} chain {len(chain)}', flush=True)
    return out


def main():
    src = GAME + '/SUBTITLES.MIX.bak'
    base = read_mix(src)
    ents = read_mix(src)

    # ---------- in-game dialogue ----------
    en_raw = parse_tre(base[mix_hash('INGQUO_E.TRE')])
    ids = [i for i, _ in en_raw]
    en = [s.decode('latin1') for _, s in en_raw]
    mt = json.load(open(WORK + '/mt_zh.json', encoding='utf-8'))
    pool = read_pool(POOL_A, POOL_B)
    zh = build_track(en, mt, pool, 'dialogue')

    final = []
    for i, tid in enumerate(ids):
        e = en[i]
        if not e.strip() or e == '(boop)':
            final.append((tid, e))          # keep engine behaviour unchanged
        else:
            final.append((tid, zh[i] or polish(translate(e))))
    ents[mix_hash('INGQUO_E.TRE')] = make_tre(final)

    # ---------- cutscene subtitles ----------
    cut_pool = read_pool(CUT_A, CUT_B)
    print('cutscene pool', len(cut_pool), flush=True)
    cut_en, cut_mt, cut_ids = [], [], []
    for p in PREFIXES:
        h = mix_hash(p + '_E.TRE')
        if h not in ents:
            continue
        for tid, raw in parse_tre(ents[h]):
            s = raw.decode('latin1')
            cut_en.append(s); cut_ids.append((h, tid))
            cut_mt.append(translate(s))
    czh = build_track(cut_en, cut_mt, cut_pool, 'cutscene')
    idx = 0
    for p in PREFIXES:
        h = mix_hash(p + '_E.TRE')
        if h not in ents:
            continue
        entries = parse_tre(ents[h])
        new = []
        for tid, raw in entries:
            s = cut_en[idx]
            if not s.strip() or s == '(boop)':
                new.append((tid, s))
            else:
                new.append((tid, czh[idx] or polish(translate(s))))
            idx += 1
        ents[h] = make_tre(new)

    version = [
        'Chinese patch: 1997 official wording + complete translation',
        '1.1', '2026-11-30', 'ZH', 'ttf', FONT_NAME, 'GPL', ''
    ]
    ents[mix_hash('SBTLVERS.TRE')] = make_tre(list(enumerate(version)))

    if os.path.isfile(FONT_SRC):
        ents[mix_hash(FONT_NAME)] = open(FONT_SRC, 'rb').read()

    out = WORK + '/SUBTITLES_CN.MIX'
    write_mix(out, ents)
    print('wrote', out, os.path.getsize(out), flush=True)


if __name__ == '__main__':
    orig = tr.apply_packaged_translation

    class Dummy:
        def split_sentences(self, text):
            return [text]

    def patched(pkg, text, translator, sentencizer, num_hypotheses=4):
        return orig(pkg, text, translator, Dummy(), num_hypotheses)

    tr.apply_packaged_translation = patched
    main()
