"""High-precision alignment of the 1997 official Chinese script to EE subtitle entries.

Strategy
--------
1. Machine translation (already produced) acts as a bridge: it is Chinese and is
   derived from the correct English line, so it shares vocabulary with the
   official Chinese line.
2. Rare-character inverted index narrows candidates, Dice coefficient on Chinese
   character bigrams scores them.
3. Confident, unique matches become anchors; anchors are filtered to a monotonic
   chain.
4. Between anchors a small Needleman-Wunsch DP pairs entries 1:1.
5. Only dense, consistent 1:1 blocks are accepted for official wording.
"""
import json, re, struct, collections, sys

GAME_BAK = 'G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition/Classic/SUBTITLES.MIX.bak'
WORK = 'G:/BladeRunner_CN_work'
POOL_A, POOL_B = 0x2175a, 0x44e03

CJK = re.compile(r'[\u4e00-\u9fff]')


def norm(s):
    return ''.join(CJK.findall(s))


def bigrams(s):
    s = norm(s)
    if len(s) < 2:
        return set(s)
    return {s[i:i+2] for i in range(len(s)-1)}


def dice(a, b):
    if not a or not b:
        return 0.0
    inter = len(a & b)
    return 2.0 * inter / (len(a) + len(b))


def load_en():
    from build_mix import read_mix, mix_hash, parse_tre
    o = read_mix(GAME_BAK)
    return [s.decode('latin1') for _, s in parse_tre(o[mix_hash('INGQUO_E.TRE')])]


def load_pool():
    d = open('G:/BLADE RUNNER/95blade.dll', 'rb').read()
    out = []
    for chunk in d[POOL_A:POOL_B].split(b'\x00'):
        try:
            s = chunk.decode('gb18030')
        except Exception:
            s = ''
        if all(ord(c) >= 32 or c in '\r\n\t' for c in s):
            out.append(s)
        else:
            out.append('')
    # drop trailing empties
    while out and not out[-1].strip():
        out.pop()
    return out


def main():
    en = load_en()
    mt = json.load(open(WORK + '/mt_zh.json', encoding='utf-8'))
    pool = load_pool()
    print('en', len(en), 'mt', len(mt), 'pool', len(pool), flush=True)

    pool_bg = [bigrams(s) for s in pool]
    # inverted index on rare chinese chars
    df = collections.Counter()
    for s in pool:
        for c in set(norm(s)):
            df[c] += 1
    postings = collections.defaultdict(list)
    for j, s in enumerate(pool):
        for c in set(norm(s)):
            if df[c] <= 600:
                postings[c].append(j)

    # ---- stage 1: candidate scoring -------------------------------------
    best_j = [None] * len(mt)
    best_s = [0.0] * len(mt)
    second_s = [0.0] * len(mt)
    for i, m in enumerate(mt):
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
        scored = []
        for j, _ in cand.most_common(300):
            scored.append((dice(bg, pool_bg[j]), j))
        scored.sort(reverse=True)
        if scored:
            best_s[i], best_j[i] = scored[0]
            if len(scored) > 1:
                second_s[i] = scored[1][0]

    strong = 0
    for i in range(len(mt)):
        if best_s[i] >= 0.42 and best_s[i] - second_s[i] >= 0.08:
            strong += 1
    print('candidates', sum(1 for x in best_j if x is not None), 'strong', strong, flush=True)

    anchors = [(i, best_j[i], best_s[i]) for i in range(len(mt))
               if best_j[i] is not None and best_s[i] >= 0.42 and best_s[i] - second_s[i] >= 0.08]
    # monotone chain via LIS on j (weighted by score)
    anchors.sort()
    n = len(anchors)
    dp = [1] * n
    prev = [-1] * n
    for a in range(n):
        for b in range(max(0, a - 60), a):
            if anchors[b][1] < anchors[a][1] and dp[b] + 1 > dp[a]:
                dp[a] = dp[b] + 1
                prev[a] = b
    if n:
        k = max(range(n), key=lambda x: dp[x])
        chain = []
        while k >= 0:
            chain.append(anchors[k])
            k = prev[k]
        chain.reverse()
    else:
        chain = []
    print('anchors', n, 'chain', len(chain), flush=True)
    if chain:
        print('chain head', chain[:3])
        print('chain tail', chain[-3:])

    json.dump({'en': en, 'pool': pool, 'mt': mt,
               'chain': chain,
               'best_j': best_j, 'best_s': best_s},
              open(WORK + '/align_v2.json', 'w', encoding='utf-8'), ensure_ascii=False)


if __name__ == '__main__':
    main()
