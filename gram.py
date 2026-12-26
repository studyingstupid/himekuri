"""外国語の文法（gram.html とウィジェット「今日の単語」）。
使い方: python3 -I gram.py add 入力.json … 回を書き足す。  python3 -I gram.py now 日付 … その日の分 gram/now.json を作る
入力 = 回の配列。1回 = {l:"fr|de|es|zh|ru|la|el", d:日付, k:題（18字まで）, s:短い題（9字まで）, goal:何が分かるようになるか（1〜2文）,
 fig:{cap:図の説明, cols:列の数（2列なら3行＝6つまで、3〜5列なら2行まで、1列なら4行までで見出しは3字・形は[ ]をふくめ15字まで）, cells:[{h:見出し（6字まで。私は・〜の など）, f:形。変わる所を [ ] で囲む（amō なら am[ō]）, p:カタカナの読み（強い所を【】）, ja:意味, ex:例文, exp:例文の読み, exja:訳, n:その形の説明（1〜2文）}]},
 pron:{n: 発音とアクセントの決まり（40〜180字。強く読む場所がどう決まるか、英語とちがう音）, list:[{w:語, ipa:発音記号（/ は付けない）, p:カタカナの読み（強い所を【】）, n:気をつける所（45字まで）}] を4〜6語（その回の形から。決まりの例になるように）},
 cards:ウィジェット用の小さなカード [{b:外国語（24字まで）, t:日本語（27字まで）} か {fig:1}（図を出す所に1枚だけ）] を4〜6枚,
 steps:[{h:見出し, t:説明}] を3〜5（Webの本文。例 → 英語とのちがい → 決まり → 気をつける所）,
 en:{a:英語の文, b:その言語の文, n:くらべて分かること},
 quiz:[{q:問い（22字まで）, c:[選択肢4つ、各14字まで], a:0〜3, w:理由（40字まで）}] を4〜6}
gram/<言語>.json に古い順で並べる。now は、曜日の言語（月fr 火de 水es 木zh 金ru 土la 日el）の最新の回と、ほかの言語の復習の問題を入れる"""
import json, sys, pathlib, random, datetime, re
R = pathlib.Path(__file__).parent / 'gram'
L = {'fr': 'フランス語', 'de': 'ドイツ語', 'es': 'スペイン語', 'zh': '中国語', 'ru': 'ロシア語', 'la': 'ラテン語', 'el': '古代ギリシア語'}
DAY = ['fr', 'de', 'es', 'zh', 'ru', 'la', 'el']
def book(l):
    f = R / f'{l}.json'
    return json.loads(f.read_text(encoding='utf-8')) if f.exists() else []
def check(x):
    e = [f + ' が無い' for f in ('d', 'k', 's', 'goal') if not x.get(f)]
    if x.get('l') not in L: e.append('l')
    if len(x.get('k', '')) > 18 or len(x.get('s', '')) > 9: e.append('k・s が長い')
    g = x.get('fig') or {}; cs = g.get('cells') or []
    if not g.get('cap') or g.get('cols') not in (1, 2, 3, 4, 5) or not 2 <= len(cs) <= 12: e.append('fig')
    n, rows = g.get('cols') or 1, -(-len(cs) // (g.get('cols') or 1))  # ウィジェットの小さな面に入る大きさ
    if n == 1 and (rows > 4 or any(len(c.get('h', '')) > 3 or len(c.get('f', '')) > 15 for c in cs)): e.append('図: 1列は4行まで、見出し3字・形は15字（[ ]をふくむ）まで')
    if n > 1 and rows > (3 if n == 2 else 2): e.append('図: 2列は3行まで、3〜5列は2行まで')
    for i, c in enumerate(cs):
        m = [f for f in ('h', 'f', 'p', 'ja', 'ex', 'exp', 'exja', 'n') if not c.get(f)]
        if m or len(c.get('h', '')) > 6 or c.get('f', '').count('[') != c.get('f', '').count(']'): e.append(f'図の{i+1}番目 {m}')
    cards = x.get('cards') or []
    if not 4 <= len(cards) <= 6 or sum(1 for c in cards if c.get('fig')) != 1: e.append('cards は4〜6枚、fig は1枚')
    if any(not c.get('fig') and (not c.get('b') or not c.get('t') or len(c['b']) > 24 or len(c['t']) > 27) for c in cards): e.append('cards の長さ ' + str([(len(c.get('b', '')), len(c.get('t', ''))) for c in cards]))
    if not 3 <= len(x.get('steps') or []) <= 5 or not all((x.get('en') or {}).get(f) for f in 'abn'): e.append('steps・en')
    pr = x.get('pron') or {}; pl = pr.get('list') or []
    if not 40 <= len(pr.get('n', '')) <= 180 or not 4 <= len(pl) <= 6 or any(not all(v.get(f) for f in ('w', 'ipa', 'p', 'n')) or len(v['n']) > 45 for v in pl): e.append('pron ' + str((len(pr.get('n', '')), [len(v.get('n', '')) for v in pl])))
    q = x.get('quiz') or []
    if not 4 <= len(q) <= 6: e.append('quiz は4〜6問')
    for i, z in enumerate(q):
        if len(z['q']) > 22 or len(z['c']) != 4 or len(set(z['c'])) != 4 or any(len(v) > 14 for v in z['c']) or z['a'] not in (0, 1, 2, 3) or len(z['w']) > 40: e.append(f'quiz {i+1}')
    return e
if __name__ == '__main__':
    R.mkdir(exist_ok=True)
    if sys.argv[1] == 'add':
        bad = 0
        for x in json.load(open(sys.argv[2], encoding='utf-8')):
            e = check(x)
            if e: bad += 1; print('×', x.get('l'), x.get('k'), e); continue
            b = [y for y in book(x['l']) if y['d'] != x['d']] + [x]; b.sort(key=lambda y: y['d'])
            (R / f"{x['l']}.json").write_text(json.dumps(b, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', L[x['l']], x['k'])
        sys.exit(1 if bad else 0)
    d = sys.argv[2]; dice = random.Random(d); l = DAY[datetime.date.fromisoformat(d).weekday()]; b = book(l)
    if not b: sys.exit('その言語の回が無い')
    x = b[-1]; rv = []
    for m in L:
        for y in book(m):
            if (m, y['d']) != (l, x['d']): rv += [{'l': L[m], 'u': m + '-' + y['d'], 'k': y['s'], **z} for z in y['quiz']]
    dice.shuffle(rv); one = []
    while rv and len(one) < 14:  # 言語が片よらないように、1つずつ順に取る
        for m in list(dict.fromkeys(z['l'] for z in rv)):
            z = next((z for z in rv if z['l'] == m), None)
            if z and len(one) < 14: one.append(z); rv.remove(z)
    now = {'date': d, 'l': L[l], 'u': l + '-' + x['d'], 'k': x['k'], 's': x['s'], 'cards': x['cards'], 'fig': {'cols': x['fig']['cols'], 'cells': [[c['h'], c['f'], c['p'], c['ja']] for c in x['fig']['cells']]}, 'quiz': x['quiz'], 'rv': one}
    (R / 'now.json').write_text(json.dumps(now, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', d, L[l], x['k'], '復習', len(one))
