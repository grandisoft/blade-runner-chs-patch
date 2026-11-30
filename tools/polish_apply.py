"""把人工精翻结果写回 SUBTITLES_CN.MIX（对白 5495 条）。"""
import json
import re
import sys

sys.path.insert(0, r'G:\BladeRunner_CN_work')
from build_mix import read_mix, write_mix, make_tre, parse_tre, mix_hash

MIX = r'G:\BladeRunner_CN_patch\SUBTITLES_CN.MIX'
POL = r'G:\BladeRunner_CN_work\polish_final.json'

MARK = re.compile(r'[<>$%]')


def strip_marks(s):
    return MARK.sub('', s)


def main():
    pol = {int(k): v for k, v in json.load(open(POL, encoding='utf-8')).items()}
    ents = read_mix(MIX)
    key = mix_hash('INGQUO_E.TRE')
    rows = parse_tre(ents[key])

    changed = 0
    for tid, raw in rows:
        if tid in pol:
            new = strip_marks(pol[tid]).strip()
            if new != raw.decode('utf-8', 'replace'):
                changed += 1
    print('将替换', changed, '条（清单', len(pol), '条）')

    ents[key] = make_tre([(tid,
                           (strip_marks(pol[tid]).strip() if tid in pol
                            else raw.decode('utf-8', 'replace')).encode('utf-8'))
                          for tid, raw in rows])

    ver = [
        'Chinese patch: 1997 official wording + hand-polished translation',
        '1.4', '2026-12-01', 'ZH', 'ttf', 'BRCN.TTF', 'GPL', ''
    ]
    ents[mix_hash('SBTLVERS.TRE')] = make_tre(list(enumerate(ver)))

    write_mix(MIX, ents)
    print('已写入', MIX)


if __name__ == '__main__':
    main()
