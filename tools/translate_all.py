import json, sys
import argostranslate.translate as t

orig = t.apply_packaged_translation
class Dummy:
    def split_sentences(self, text):
        return [text]
def patched(pkg, text, translator, sentencizer, num_hypotheses=4):
    return orig(pkg, text, translator, Dummy(), num_hypotheses)
t.apply_packaged_translation = patched

def main():
    data = json.load(open('G:/BladeRunner_CN_work/alignment.json', encoding='utf-8'))
    eng = data['english']
    out = []
    for i, e in enumerate(eng):
        if not e or e == '(boop)':
            out.append(e)
        else:
            try:
                out.append(t.translate(e, 'en', 'zh'))
            except Exception as ex:
                out.append('')
        if i % 500 == 0:
            print(i, flush=True)
    json.dump(out, open('G:/BladeRunner_CN_work/mt_zh.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('done', len(out), flush=True)

if __name__ == '__main__':
    main()
