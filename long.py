"""英文精読（論文と難文）を書き出す。使い方: python3 -I long.py 日付 入力.json 原文のフォルダ
入力 = 英文の配列。1本 = {g:"論文"か"難文", k:題（12字まで）, by:作者と作品, y:年, src:出典の説明, id:Gutenbergの番号, end:最後の数語,
 parts:[{s:その部分の最初の数語, ja:訳, n:読み方}], q:問い, c:[選択肢4つ], a:0〜3, w:理由, intro:場面, words:[{w,m}], point:[文],
 old:古い言い方の注 [{w:本文の中の表現（原文どおり。60字まで）, k:種, now:今の自然な英語で言うと（60字まで）, n:注（日本語60字まで。今も使うか、どこがちがうか）}] を3〜8つ。本人の希望で必ず付ける（2026-12-31）。
   種 k は OLD のどれか。必ず拾う順：①今は使わない・意味が変わった語（suffer＝許す、want＝欠けている、without＝外に） ②前置詞＋関係詞（to which など。今は前置詞を後ろに置くほうが自然か、that にはできないこと、も書く）、that which＝what、he that＝〜する人、離れた先行詞を受ける that ③倒置・省略・do を使わない否定・shall や should の古い使い方・仮定法の be ④固い書き言葉。
   今も正しくて書き言葉で使うものは「固い」、ほとんど見ないものは「古風」、使わないものは「廃れた」「古語」と、はっきり分ける。迷う語は辞書（archaic・dated・formal の印）をウェブで見て決める。並びは本文に出る順,
 deep:[{h,t,q,ja}] 深掘りを4〜5（手本は lesson/long-2026-12-26.json。lesson.py の dcheck の形。順番は ①作品や本のどの場面・どの部分の話か ②だれへの答えか・時代 ③たとえや語の、かくれた意味や引用 ④いまにつながる所。確かなことだけ）,
 prevja:この前の文章の要旨, nextja:この続きの文章の要旨（各20〜160字。前と続きの原文は、この道具が自動で切り出す。無いまま一度実行すると、その原文が表示されるので、読んで書く）,
 beforetr と aftertr:前と続きの原文の全訳 [{s:その段落の最初の数語（原文どおり）, ja:その段落の自然な全訳}]。はじめから終わりまで、抜かさず順に、2〜4文ずつ（続きは4〜6段落、前は2〜3段落）。原文が無い側は書かない,
 ew:{ja:英作のお題（45字まで。本文の文の形を使って、身近な内容で）, key:使う形（40字まで）, en:手本（130字まで）, n:コツと別の言い方（90字まで）, ex:くわしい解説 [{h:見出し（10字まで。組み立て／この形の意味／まちがえやすい所 など）, t:2〜3文（110字まで。日本語のお題を英文に組み立てる順番、語順のわけ、よくあるまちがいとその理由）}] を3つ}}
原文のフォルダ/<id>/ に、https://github.com/GITenberg/<題>_<id> を git clone しておく。本文は、その原文から s と end で切り出すので、写しまちがいが起きない。
最近の英文（id が fed-・inaug-・union-・elife- で始まるもの）は、modern.py で選んで原文を置く。by・y・src・許可・出典は自動で付くので書かない。old は 0〜8（今も使うが固い言い方や、論文らしい言い方だけ）。
書き出し先は lesson/long-日付.json。lesson/long.json は、日付の目次。lesson/longnow.json は、iPhoneのウィジェット「英文精読」が読む最新の分"""
import json, sys, re, pathlib, random
def head(by):
    """小さいウィジェットに出す、作者 au と題 ti。by は「作者, 題」"""
    m = re.match(r'(.+?(?:, (?:Sr|Jr)\.)?), (.+)$', by)
    if not m: return dict(au='', ti=by)
    au, t = m.groups()
    q = re.match(r'“(.+?)”', t)
    t = q[1] if q else re.split(r', (?=“|Book|vol\.|ch\.|sect\.|Part|Meditation|Discourse|Chapter|Essay|Letter|No\.)| \(', t)[0]
    return dict(au=au, ti=t)

sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from lesson import dcheck
R = pathlib.Path(__file__).parent
OLD = {'古語', '廃れた', '古風', '文語', '固い', '意味の変化', '前置詞＋関係詞', '古い関係詞', '関係詞のはなれ', '倒置', '省略', '語順', '古い否定', '古い do', '古い仮定法', '古いつづり', '古い句読点', 'イギリス'}
def ocheck(o, t, least=3):
    if not isinstance(o, list) or not least <= len(o) <= 8: return ['old（古い言い方の注）を3〜8つ']
    return ['old：' + str(z.get('w')) + '（本文どおりの表現・種・今の英語・注。各60字まで）' for z in o if z.get('w', '\0') not in t or z.get('k') not in OLD or not z.get('now') or not z.get('n') or max(len(z[f]) for f in ('w', 'now', 'n')) > 60]
def load(root, i):
    fs = [f for f in (pathlib.Path(root) / str(i)).rglob('*.txt') if 'LICENSE' not in f.name.upper()]
    b = max(fs, key=lambda f: f.stat().st_size).read_bytes()
    try: s = b.decode('utf-8')
    except UnicodeDecodeError: s = b.decode('latin-1')
    s = re.sub(r'\[\d+\]|\(\d+\)|_', '', s).replace('--', '—')
    return re.sub(r'\s+', ' ', s)
def cut(t, x):
    ps, at = x['parts'], []; k = t.find(ps[0]['s'])
    if k < 0 or t.find(ps[0]['s'], k + 1) >= 0: return 'はじめの語が原文に無いか、2か所ある'
    for p in ps:
        k = t.find(p['s'], k); 
        if k < 0: return '原文に無い: ' + p['s']
        at.append(k); k += 1
    e = t.find(x['end'], at[-1])
    if e < 0: return '終わりが原文に無い'
    at.append(e + len(x['end']))
    for i, p in enumerate(ps): p['t'] = t[at[i]:at[i + 1]].strip()
    return ''
def pairs(t, l):  # 前後の文章を、訳の段落ごとに切り分ける
    if not t: return [], '' if not l else '原文が無い'
    at = []; k = 0
    for z in l or []:
        k = t.find(z.get('s', '') or '\0', k)
        if k < 0: return [], '全訳の s が原文に無い: ' + str(z.get('s'))
        at.append(k); k += 1
    if not at or at[0] > 0: return [], '全訳が原文のはじめから始まっていない'
    o = [dict(t=t[a:b].strip(), ja=z.get('ja', '').strip()) for a, b, z in zip(at, at[1:] + [len(t)], l)]
    short = [p['t'][:30] for p in o if len(p['ja']) < .3 * len(p['t'])]
    return o, '全訳が短すぎる（抜けていないか）: ' + str(short) if short else ''
def round_(t, x, back=900, on=1500):  # 本文の前と後ろの文章を、文の切れ目で切り出す
    a = t.find(x['parts'][0]['t']); b = t.find(x['parts'][-1]['t'], a) + len(x['parts'][-1]['t'])
    if a < 0: return '', ''
    p, q = t[max(0, a - back):a].strip(), t[b:b + on].strip()
    p = re.sub(r'\s*FOOTNOTES?:.*', '', p)
    m = re.search(r'(?<=[a-z\)”"’][.!?])[”"’\']? +(?=[A-Z“"])', p); p = p[m.end():] if m and a > back else p
    ends = [m.end() for m in re.finditer(r'[a-z\)”"’][.!?][”"’\']?(?= |$)', q)]; q = q[:ends[-1]] if ends else ''
    q = ' ' + q; h = re.search(r' [A-Z][A-Z’\'"]+(?:[ ,.;:]+[A-Z’\'"]+){3,}', q)  # 次の章の題が来たら、そこまで
    return p, (q[:h.start()] if h else q).strip()
if __name__ == '__main__':
    d, new, bad, out = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')), 0, []
    for x in new:
        mo = not str(x['id']).isdigit()
        if mo:
            import modern; z = modern.meta(x['id']); x.update(by=f"{z['au']}, {z['ti']}", y=z['y'], src='', lic=z['lic'], url=z['url'])
        m = cut(load(sys.argv[3], x['id']), x); n = sum(len(p.get('t', '')) + 1 for p in x['parts']); e = [m] if m else []
        if not 300 <= n <= 1000: e.append(f'本文が {n} 字（300〜1000）')
        if len(x['c']) != 4 or len(set(x['c'])) != 4 or x['a'] not in (0, 1, 2, 3) or any(len(v) > 12 for v in x['c']): e.append('選択肢')
        if len(x['q']) > 20 or len(x['w']) > 40 or len(x['k']) > 12 or x['g'] not in ('論文', '難文') or (int(x['y']) > 1928 and not mo): e.append('q・w・k・g・y')
        if not 2 <= len(x['parts']) <= 10 or not all(p.get('ja') and p.get('n') for p in x['parts']): e.append('parts')
        if not x.get('intro') or not 2 <= len(x.get('point') or []) <= 4: e.append('intro・point')
        e += dcheck(x.get('deep')) + ([] if m else ocheck(x.get('old'), ' '.join(p['t'] for p in x['parts']), 0 if mo else 3))
        if not m:
            x['before'], x['after'] = round_(load(sys.argv[3], x['id']), x)
            for f in ('before', 'after'):
                x[f + 'p'], z = pairs(x[f], x.pop(f + 'tr', None))
                if z: e.append(f + 'tr：' + z); print(f + ' の原文：', x[f])
            if not all(20 <= len(x.get(f, '')) <= 160 for f in ('prevja', 'nextja')): e.append('prevja・nextja（各20〜160字）'); print('前の文章：', x['before'], '\n続きの文章：', x['after'])
        w = x.get('ew') or {}
        if len(w.get('ex') or []) != 3 or any(not z.get('h') or not 20 <= len(z.get('t', '')) <= 110 for z in w['ex']): e.append('ew の ex（解説を3つ、各20〜110字）')
        if not all(w.get(f) for f in ('ja', 'key', 'en', 'n')) or len(w['ja']) > 45 or len(w['key']) > 40 or len(w['en']) > 130 or len(w['n']) > 90: e.append('ew')
        if e: bad += 1; print('×', x['k'], e); continue
        for p in x['parts']: p.pop('s')
        x.pop('end'); out.append(x); print('○', x['g'], x['k'], n, '字')
    if bad: sys.exit(1)
    (R / 'lesson' / f'long-{d}.json').write_text(json.dumps({'date': d, 'items': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    now = [{**{f: x[f] for f in 'gkyqcaw'}, 'n': i, **head(x['by']), 'od': [[z['w'], z['now']] for z in x['old']], 'ps': ' '.join(p['t'] for p in x['parts']).split(' '), 'tr': re.findall(r'[^、。]+[、。]*[」』）]*|[、。]', ''.join(p['ja'] for p in x['parts']))} for i, x in enumerate(out)]
    # 英作は、英文のあいだのでたらめな場所に入れる（1本目は英文）
    dice = random.Random(d); ews = [{'g': '英作', 'k': x['k'], 'n': i, 'ew': {f: v for f, v in x['ew'].items() if f != 'ex'}} for i, x in enumerate(out)]; dice.shuffle(ews)
    room = [i for i in range(len(now)) for _ in range(2)]; dice.shuffle(room)  # 1本の英文のあとに、続けて2つまで
    for i, w in sorted(zip(room, ews), key=lambda x: -x[0]): now.insert(i + 1, w)
    (R / 'lesson' / 'longnow.json').write_text(json.dumps({'date': d, 'items': now}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    days = sorted((f.stem[5:] for f in (R / 'lesson').glob('long-*.json')), reverse=True)
    (R / 'lesson' / 'long.json').write_text(json.dumps({'days': days}), encoding='utf-8')
