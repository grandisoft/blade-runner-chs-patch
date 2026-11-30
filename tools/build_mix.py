"""Build a ScummVM Blade Runner SUBTITLES.MIX patch with Chinese subtitles.

Usage:
  python build_mix.py --mapping <alignment.json> --out <SUBTITLES.MIX> [--font <ttf>] [--limit N]
"""
import argparse, json, os, shutil, struct

GAME = 'G:/SteamLibrary/steamapps/common/Blade Runner Enhanced Edition/Classic'
ORIG_MIX = os.path.join(GAME, 'SUBTITLES.MIX')

def mix_hash(name):
    b = (name.upper() + '\0' * 12)[:12]
    h = 0
    for i in range(0, 12, 4):
        t = (ord(b[i+3]) << 24) | (ord(b[i+2]) << 16) | (ord(b[i+1]) << 8) | ord(b[i])
        h = ((h << 1) | ((h >> 31) & 1)) + t
        h &= 0xffffffff
    return h

def read_mix(path):
    d = open(path, 'rb').read()
    n = struct.unpack_from('<H', d)[0]
    base = 6 + 12 * n
    ents = {}
    for i in range(n):
        h, off, ln = struct.unpack_from('<III', d, 6 + 12 * i)
        ents[h] = d[base+off:base+off+ln]
    return ents

def write_mix(path, ents):
    def signed(h):
        return h - (1 << 32) if h >= (1 << 31) else h
    items = sorted(ents.items(), key=lambda kv: signed(kv[0]))
    n = len(items)
    header = bytearray(6 + 12 * n)
    struct.pack_into('<H', header, 0, n)
    # total data size will be filled after we know offsets
    data = bytearray()
    off = 0
    for i, (h, blob) in enumerate(items):
        struct.pack_into('<III', header, 6 + 12*i, h, off, len(blob))
        data += blob
        off += len(blob)
    struct.pack_into('<I', header, 2, len(data))
    with open(path, 'wb') as f:
        f.write(header)
        f.write(data)

def make_tre(entries):
    """entries: list of (id:int, text:str). Text encoded as UTF-8."""
    n = len(entries)
    blobs = [(t if isinstance(t, bytes) else t.encode('utf-8')) + b'\x00' for _, t in entries]
    base = 4 + 4 * n + 4 * n  # absolute offset used by the engine for the first string
    offs = []
    cur = base
    for b in blobs:
        offs.append(cur)
        cur += len(b)
    offs.append(cur)
    out = bytearray()
    out += struct.pack('<I', n)
    for id_, _ in entries: out += struct.pack('<I', id_)
    for o in offs: out += struct.pack('<I', o)
    for b in blobs: out += b
    return bytes(out)

def parse_tre(blob):
    n = struct.unpack_from('<I', blob)[0]
    ids = struct.unpack_from('<' + 'I'*n, blob, 4)
    offs = struct.unpack_from('<' + 'I'*(n+1), blob, 4 + 4*n)
    out = []
    for i in range(n):
        raw = blob[offs[i]+4:offs[i+1]+4]
        out.append((ids[i], raw.rstrip(b'\x00')))
    return out

def build(mapping_path, out_path, font_path=None, limit=None):
    ents = read_mix(ORIG_MIX)
    data = json.load(open(mapping_path, encoding='utf-8'))
    ids = data['ids']; eng = data['english']; chn = data['chinese']; mp = data['mapping']
    tre = parse_tre(ents[mix_hash('INGQUO_E.TRE')])
    assert len(tre) == len(ids)
    changed = 0; samples = []
    for i, (tid, raw) in enumerate(tre):
        j = mp[i] if i < len(mp) else None
        if j is None or j >= len(chn): continue
        zh = chn[j]
        if not zh: continue
        e = eng[i]
        if e in ('', '(boop)') and '？' not in zh and '！' not in zh:
            continue
        tre[i] = (tid, zh)
        changed += 1
        if len(samples) < 5: samples.append((e[:40], zh[:40]))
    ents[mix_hash('INGQUO_E.TRE')] = make_tre(tre)

    # Version resource for TTF font mode
    version_entries = [
        'Chinese patch based on 1997 official Simplified Chinese edition',
        '1.0', '2026-11-29', 'ZH', 'ttf', 'BRCN.TTF', 'GPL', ''
    ]
    ents[mix_hash('SBTLVERS.TRE')] = make_tre(list(enumerate(version_entries)))

    if font_path and os.path.isfile(font_path):
        ents[mix_hash('BRCN.TTF')] = open(font_path, 'rb').read()
    write_mix(out_path, ents)
    print('replaced', changed, 'of', len(tre))
    for s in samples: print(' ', s)
    print('wrote', out_path, os.path.getsize(out_path))

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--mapping', default='G:/BladeRunner_CN_work/alignment.json')
    ap.add_argument('--out', default='G:/BladeRunner_CN_work/SUBTITLES_CN.MIX')
    ap.add_argument('--font', default='C:/Windows/Fonts/simhei.ttf')
    args = ap.parse_args()
    build(args.mapping, args.out, args.font)
