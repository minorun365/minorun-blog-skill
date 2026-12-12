#!/usr/bin/env python3
"""記事の Markdown の文字の量を、多すぎと少なすぎの両側から測る。

  python3 check-density.py article.md [--line 25] [--para-lines 4] [--sentence 90] [--section-min 80]
                                      [--general-tags AI,AWS,生成AI]

行数は、スマホで読んだときの1行の字数（--line。既定は25字）で数える。
当たりを出し、1件でもあれば終了コード 1 を返す。超えたら、段落を割る前に情報を削る。

見るもの
  段落    : スマホで --para-lines 行（既定は4行＝100字）を超える段落
  文      : --sentence 字を超える文
  薄い節  : 図の無い節の本文が --section-min 字に満たない
            （冒頭の節・「おまけ」・子見出しを持つ節は除く）
  かたまり: 見出し・図・リンクカードの間に段落が3つ以上続く。
            2段落がどちらも2行なら行数を変える（3行＋2行など）。同じ行数が並ぶと単調に見える
  平均    : 段落の平均が80字を超える
  呼びかけ: 「〜よね」で終わる文が3段落以内に2回、または記事全体で3回以上
  見出し  : 「？」で終わる見出しが2つ続く。問いの形（〜のか・〜ですか）なのに「？」が無い
  略語    : 「略して ◯◯」で導入した略語が、離れた節の見出しに再登場するのに、
            その節でフルの綴りを添え直していない
  タグ    : --general-tags を渡したとき、流入の多い一般タグがどれも入っていない
見出し・画像・リンク・箇条書き・表・コード・ノートは数えない。
"""
import re
import sys

SKIP = ('#', '!', 'http', ':::', '|', '```', '-', '>', '<')


def opts(argv):
    o = {'--line': 25, '--para-lines': 4, '--sentence': 90, '--section-min': 80, '--general-tags': ''}
    files, it = [], iter(argv)
    for a in it:
        if a == '--general-tags':
            o[a] = next(it)
        elif a in o:
            o[a] = int(next(it))
        else:
            files.append(a)
    return o, files


def main(argv):
    o, files = opts(argv)
    if not files:
        print(__doc__)
        return 0
    line, para_max = o['--line'], o['--line'] * o['--para-lines']
    full = open(files[0], encoding='utf-8').read()
    s = re.sub(r'\A---.*?---\n', '', full, flags=re.S)
    s = re.sub(r'```.*?```', '```', s, flags=re.S)
    chunks = [c.strip() for c in s.split('\n\n') if c.strip()]
    paras = [c.replace('\n', '') for c in chunks if not c.startswith(SKIP)]
    hits = []
    for p in paras:
        if len(p) > para_max:
            hits.append(f'段落 {len(p)}字（{para_max}字まで）: {p[:40]}…')
        for x in re.findall(r'[^。！？]+[。！？]', p):
            if len(x) > o['--sentence']:
                hits.append(f'文 {len(x)}字（{o["--sentence"]}字まで）: {x[:40]}…')
    secs = re.split(r'\n(?=#{1,3} )', s)[1:]
    for k, sec in enumerate(secs):
        ls = sec.split('\n')
        h = ls[0]
        lv = len(h) - len(h.lstrip('#'))
        nxt = secs[k + 1] if k + 1 < len(secs) else ''
        has_child = bool(nxt) and len(nxt) - len(nxt.lstrip('#')) > lv
        if k == 0 or 'おまけ' in h or has_child or any(l.startswith(('!', '<img')) for l in ls):
            continue
        body = ''.join(l for l in ls[1:] if l.strip() and not l.startswith(('!', 'http', ':::', '|', '```')))
        if len(body) < o['--section-min']:
            hits.append(f'節が薄い {len(body)}字（図なし・{o["--section-min"]}字以上）: {h}')
    blk, blocks = [], []
    for c in chunks:
        if c.startswith(SKIP):
            blocks.append(blk)
            blk = []
        else:
            blk.append(len(c.replace('\n', '')))
    blocks.append(blk)
    for b in blocks:
        rows = [-(-n // line) for n in b]
        if len(b) > 2:
            hits.append(f'かたまりに{len(b)}段落（2段落まで）: 行数 {rows}')
        elif len(b) == 2 and rows[0] == rows[1] == 2:
            hits.append(f'2段落が同じ{rows[0]}行ずつ（3行＋2行のように変える）: 字数 {b}')
    # 同じ呼びかけの文末（〜よね）が近くで続くと、くどく読める
    yone = [i for i, p in enumerate(paras) if re.search(r'よね[。？！]', p)]
    for i, j in zip(yone, yone[1:]):
        if j - i <= 3:
            hits.append(f'「よね」が近くで続く: {paras[i][-18:]} ／ {paras[j][-18:]}')
    if len(yone) > 2:
        hits.append(f'「よね」で終わる文が{len(yone)}回（記事全体で2回まで）')
    heads = re.findall(r'^#{1,3} .*$', s, flags=re.M)
    for h1, h2 in zip(heads, heads[1:]):
        if h1.rstrip().endswith(('？', '?')) and h2.rstrip().endswith(('？', '?')):
            hits.append(f'「？」で終わる見出しが続く: {h1} ／ {h2}')
    for h in heads:
        if re.search(r'(のか|ですか|ますか|るの|なの|何か)$', h.rstrip()):
            hits.append(f'問いの形の見出しに「？」が無い: {h}')
    # 略語は、離れた節の見出しで再登場するとき、その節でフルの綴りを1回添え直す
    parts = re.split(r'^(#{1,3} .*)$', s, flags=re.M)
    secs = list(zip(parts[1::2], parts[2::2]))
    for ab in dict.fromkeys(re.findall(r'略して ?([A-Z][A-Z0-9]{1,})', s)):
        seen, done = False, False
        for h, body in secs:
            if re.search(r'略して ?' + ab, body):
                seen = True
                continue
            if not seen or done or not body.strip():
                continue
            if re.search(ab + r' ?[（(][A-Za-z]', body):
                done = True
            elif ab in h:
                hits.append(f'略語 {ab} が見出しに再登場する節に、フルの綴りの添え直しが無い: {h}')
                done = True
    # 流入の多い一般タグを1つ入れる（--general-tags を渡したときだけ見る）
    general = {t for t in o['--general-tags'].split(',') if t}
    m = re.search(r'^tags: *(.+)$', full, flags=re.M)
    if general and m and not set(m.group(1).split()) & general:
        hits.append(f'タグに一般タグ（{"・".join(sorted(general))}）が無い: {m.group(1)}')
    avg = sum(map(len, paras)) // max(len(paras), 1)
    if avg > 80:
        hits.append(f'段落の平均 {avg}字（80字以下）')
    print('\n'.join(hits) if hits else f'OK（段落の平均 {avg}字）')
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
