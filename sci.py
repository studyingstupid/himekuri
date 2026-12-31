"""理系の「公式と解説」（sci.html とウィジェット「すきま学習」）に項目を足す。使い方: python3 -I sci.py 入力.json（項目の配列）。python3 -I sci.py list で、今ある項目の一覧
道すじ（2026-12-31の依頼「数学、物理、化学、生物の4つに絞り、数学は1Aから。別に図形も1から」）：sci/road.json。1回＝数学4つ（I・II・IIIの列から2つ、A・B・Cの列から2つ）・図形1つ・物理1つ・化学1つ・生物1つ。図形は中学の「角」から始めて、三角比と入試の図形まで。名前は sci/course.json。地学と情報Iは、もう増やさない
項目1つ = {id, s, n, k, f, t, g?, why, svg?, alt?, words, ex, miss, rel, d}
 id：科目の印-英小文字と数字（例 m2-deriv。必修は next が出す id をそのまま使う）。印は m1 数学I、ma 数学A、m2 数学II、mb 数学B、m3 数学III、mc 数学C、ch 化学、ph 物理、bi 生物、ge 地学、it 情報I、fg 図形。s：科目名
 n：項目の名前（20字まで）。k：公式・きまり・言葉・記号・計算。f：覚える形（ウィジェットの1枚。1〜3行、1行の幅9まで。分数は {上/下} で1行だけ、分数の中に x² などの小さい数字は使えない）
 t：短い説明（2行まで、1行の幅9.3まで。f が3行なら1行）。g：ページに大きく出す正式な形（f と違うときだけ）
 why：解説の段落（2〜4個、1つ30〜200字）。words：[{w,m}] 記号と言葉。ex：例題2つ [{q, s:[{p,m?}], a}]。miss：まちがえやすい所。rel：[{f,t}] いっしょに覚える公式（1〜4個）
 ck：確認の2択 [問い（28字まで）, 正解（12字まで）, まちがい（12字まで）, 理由（40字まで）]。ウィジェットで、公式のカードのすぐあとに出る。f と t を見れば解ける、いちばん大事な所を1つ。計算は小さな数で。まちがいは、よくあるまちがいから。答えは1つに決まるように。2026-12-31からの項目には必ず付ける
 pw：ウィジェットのカードに出す小さな図（図形の列の項目には必ず付ける。ほかは無くてよい）{r, d, e?, t?}。r＝横÷縦（0.8〜2.6）。d＝白い線の道 "M.1,.9 L.9,.9 L.5,.1 Z"（座標は0〜1。左上が0,0。円は "A中心x,中心y,半径,はじめの角,おわりの角"。半径は短い辺に対する割合、角は右が0で時計回り）。e＝目立たせる線（黄色）。t＝文字 [["a",x,y]]（1〜4字、5つまで。中心の位置）。高さ40ほどの小さな図でも分かるように、線は10本まで。pw のある項目は、f を2行までにする
 先取り：本人は日付ではなく、解いた分だけ先へ進む。python3 -I sci.py ahead 回数 で、道すじの列ごとに、まだ無い項目が早いほうから「回数」回ぶん出る（1回＝8つ）。書いて足すだけでよい
 d：足した日。書き出し先は sci/<印>.json（ページ用）と sci/keys.json（ウィジェット用の短い一覧）"""
import json, re, sys, pathlib, xml.dom.minidom as X
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).parent; S = R / 'sci'
SUB = dict(m1='数学I', ma='数学A', m2='数学II', mb='数学B', m3='数学III', mc='数学C', ch='化学', ph='物理', bi='生物', ge='地学', it='情報I', fg='図形')
def wide(s): return sum((.3 if c == ' ' else .62) if c < '\u2000' else 1 for c in s)
def bank(p): f = S / f'{p}.json'; return json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
def check(x):
    e = []; p = str(x.get('id', '')).split('-')[0]
    if not re.fullmatch(r'[a-z0-9]{2}-[a-z0-9]+', str(x.get('id'))) or SUB.get(p) != x.get('s'): e.append('id と s')
    if not x.get('n') or len(x['n']) > 20: e.append('n')
    if x.get('k') not in ('公式', 'きまり', '言葉', '記号', '計算'): e.append('k')
    f, t = str(x.get('f') or ''), str(x.get('t') or ''); fl = [re.sub(r'\{([^{}/]+)/([^{}/]+)\}', lambda g: max(g[1], g[2], key=wide), y) for y in f.split('\n')]
    if not f or len(fl) > 3 or max(map(wide, fl)) > 9: e.append(f'f が長い {[round(wide(y), 1) for y in fl]}')
    if any(y.count('{') > 1 and '/' in y for y in f.split('\n')): e.append('f の1行に分数は1つまで（多いときは a/b と書き、g に正式な形）')
    if re.search(r'\{[^{}]*[⁰¹²³⁴-ⁿ₀-₉][^{}]*\}', f): e.append('f の分数の中に小さい数字')
    if not t or len(t.split('\n')) > (1 if len(fl) == 3 else 2) or max(map(wide, t.split('\n'))) > 9.3: e.append(f't が長い {[round(wide(y), 1) for y in t.split(chr(10))]}')
    w = x.get('why') or []
    if not 2 <= len(w) <= 4 or any(not 15 <= len(y) <= 220 for y in w): e.append(f'why {[len(y) for y in w]}')
    if not x.get('words') or not all(y.get('w') and y.get('m') for y in x['words']): e.append('words')
    q = x.get('ex') or []
    if len(q) != 2 or not all(y.get('q') and y.get('a') and y.get('s') and all(z.get('p') for z in y['s']) for y in q): e.append('ex は2つ')
    if not x.get('miss') or not x.get('rel') or not all(y.get('f') and y.get('t') for y in x['rel']): e.append('miss か rel')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', str(x.get('d'))): e.append('d')
    c = x.get('ck')
    if c or str(x.get('d')) >= '2026-12-31':
        if not isinstance(c, list) or len(c) != 4 or not all(c) or len(c[0]) > 28 or max(len(c[1]), len(c[2])) > 12 or c[1] == c[2] or len(c[3]) > 40: e.append('ck（確認の2択）は [問い28字, 正解12字, まちがい12字, 理由40字]')
    g = x.get('pw')
    if p == 'fg' and not (g and x.get('svg')): e.append('図形には pw（カードの図）と svg（ページの図）')
    if g:
        num = lambda v: all(re.fullmatch(r'M-?[\d.]+,-?[\d.]+|L-?[\d.]+,-?[\d.]+|A[\d.]+,[\d.]+,[\d.]+,-?[\d.]+,-?[\d.]+|Z', y) for y in v.split())
        if not .8 <= g.get('r', 0) <= 2.6 or not g.get('d') or not num(g['d']) or not num(g.get('e') or '') or len(g['d'].split()) > 40 or len(g.get('t') or []) > 5 or any(len(y) != 3 or not 1 <= len(y[0]) <= 4 or not (0 <= y[1] <= 1 and 0 <= y[2] <= 1) for y in g.get('t') or []): e.append('pw の形')
        if len(fl) > 2: e.append('pw のある項目の f は2行まで')
    if x.get('svg'):
        v = x['svg']
        if not v.startswith('<svg xmlns=') or re.search('<script|foreignObject|href', v) or not x.get('alt'): e.append('svg の形')
        try: X.parseString(v)
        except Exception as z: e.append('svg が読めない ' + str(z))
    return e
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        for p in SUB: print(p, SUB[p], '、'.join(x['id'][3:] + ' ' + x['n'] for x in bank(p)))
        sys.exit()
    if sys.argv[1] in ('next', 'must'): print('日付ごとの必修は、2026-12-31に終わりました（道すじ sci/road.json と ahead に変わった）。することはありません'); sys.exit()
    if sys.argv[1] == 'ahead':
        C = json.loads((S / 'course.json').read_text(encoding='utf-8')); name = {i: n for v in C.values() for i, n in v}; got = {x['id'] for p in SUB for x in bank(p)}; k = int(sys.argv[2]) if len(sys.argv) > 2 else 1; out = 0
        for t, m, l in json.loads((S / 'road.json').read_text(encoding='utf-8')):
            left = [i for i in l if i not in got][:k * m]; out += len(left); print(f'■ {t}の列（{len(l)}個のうち {sum(i in got for i in l)}個ある）')
            for i in left: u = l.index(i); print('  書く', i, SUB[i[:2]], name[i], f'{u + 1}/{len(l)}', '｜前は', '・'.join(name[z] for z in l[max(0, u - 2):u]) or 'なし', '｜次は', name[l[u + 1]] if u + 1 < len(l) else 'おわり')
        if not out: print('全部ある')
        sys.exit()
    S.mkdir(exist_ok=True); bad = 0; new = 0
    for x in json.load(open(sys.argv[1], encoding='utf-8')):
        e = check(x)
        if e: bad += 1; print('×', x.get('id'), x.get('n'), e); continue
        p = x['id'].split('-')[0]; b = [y for y in bank(p) if y['id'] != x['id']] + [x]; new += 1
        (S / f'{p}.json').write_text(json.dumps(b, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    al = [[x['id'], x['s'], x['n'], x['k'], x['f'], x['t']] + ([x.get('ck') or 0, x['pw']] if x.get('pw') else [x['ck']] if x.get('ck') else []) for p in SUB for x in bank(p)]
    (S / 'keys.json').write_text(json.dumps(al, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('○', new, '×', bad, '全部で', len(al), '項目'); sys.exit(1 if bad else 0)
