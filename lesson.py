"""図形カードの「手順を追った解説」を書き出す。使い方: python3 -I lesson.py 入力.json（解説の配列）
解説1つ = {k, q, c:[選択肢4つ], a, goal, words:[{w,m}], steps:[{h,p,m?,svg?,alt?}], wrong:{"番号":文}, try:{q,a,how}}
p の中の改行は段落、m は式。式の {上/下} は分数になる。書き出し先は lesson/<番号>.json（番号は 題名|問い から決まる）
日めくりの理系の項目は python3 -I lesson.py --items 日付 入力.json（{"項目の番号": 解説}。q・c・a・wrong は要らない）→ lesson/items-日付.json"""
import json, sys, pathlib, xml.dom.minidom as X
R = pathlib.Path(__file__).parent
def hid(k, q):
    h = 2166136261
    for ch in k + '|' + q: h = ((h ^ ord(ch)) * 16777619) & 0xffffffff
    return str(h)
def check(l, item=False):
    e = []
    for f in ('k', 'goal') if item else ('k', 'q', 'goal'):
        if not isinstance(l.get(f), str) or not l[f].strip(): e.append(f + ' が無い')
    if not item and l.get('a') not in (0, 1, 2, 3): e.append('a が 0〜3 でない')
    if not item and (not isinstance(l.get('c'), list) or len(l['c']) != 4): e.append('c が4つでない')
    st = l.get('steps') or []
    if not 3 <= len(st) <= 8: e.append('steps は3〜8')
    for i, s in enumerate(st):
        if not s.get('h') or not s.get('p'): e.append(f'手順{i+1} に h か p が無い')
        if len(s.get('h', '')) > 24: e.append(f'手順{i+1} の h が長い')
        if len(s.get('p', '')) > 260: e.append(f'手順{i+1} の p が長い（分ける）')
    if not any(s.get('svg') for s in st): e.append('図が1つも無い')
    for v in [s['svg'] for s in st if s.get('svg')]:
        if not v.startswith('<svg xmlns=') or '<script' in v or 'foreignObject' in v or 'href' in v: e.append('svg の形')
        try: X.parseString(v)
        except Exception as x: e.append('svg が読めない ' + str(x))
    t = l.get('try') or {}
    if not item and not all(t.get(z) for z in ('q', 'a', 'how')): e.append('try が無い')
    if any(k not in '0123' or int(k) == l.get('a') for k in (l.get('wrong') or {})): e.append('wrong の番号')
    return e
def dcheck(d):  # 深掘り deep = [{h:見出し（18字まで）, t:本文（60〜200字）, q?:原文の引用（1928年までの作品。行の切れ目は ' / '）, ja?:その訳}] を3〜5
    d = d or []; e = [] if 2 <= len(d) <= 5 else ['deep は3〜5（漢文は2でもよい）']
    for x in d:
        if not x.get('h') or len(x['h']) > 18 or not 40 <= len(x.get('t', '')) <= 200 or bool(x.get('q')) != bool(x.get('ja')): e.append(f"deep「{x.get('h')}」 {len(x.get('h', ''))}字・{len(x.get('t', ''))}字")
    return e
def rcheck(l):
    e = [f + ' が無い' for f in ('k', 'intro') if not l.get(f)]; ps = l.get('parts') or []
    if not 2 <= len(ps) <= 14: e.append('parts は2〜14')
    for i, x in enumerate(ps):
        if not all(x.get(f) for f in ('t', 'ja', 'n')): e.append(f'{i+1}番目に t・ja・n のどれかが無い')
    if not 2 <= len(l.get('point') or []) <= 4: e.append('point は2〜4')
    e += dcheck(l.get('deep'))
    return e
if __name__ == '__main__' and sys.argv[1] == '--read':
    # python3 -I lesson.py --read 日付 入力.json … {"items": {"項目の番号": 解説}, "cards": [{k, q, …解説}]}。解説 = {k, intro, parts:[{t,ja,n}], words:[{w,m}], point:[文], ask:{q,a}}
    # items は lesson/read-日付.json に、日めくりに無い一節（cards）は lesson/read-<番号>.json に書く
    d = sys.argv[2]; new = json.load(open(sys.argv[3], encoding='utf-8')); f = R / 'lesson' / f'read-{d}.json'; bad = 0
    old = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}
    for n, l in (new.get('items') or {}).items():
        e = rcheck(l)
        if e or not n.isdigit(): bad += 1; print('×', n, l.get('k'), e)
        else: old[n] = l; print('○', n, l['k'])
    f.write_text(json.dumps(old, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    for l in new.get('cards') or []:
        e = rcheck(l) + ([] if l.get('q') else ['q が無い'])
        if e: bad += 1; print('×', l.get('k'), e); continue
        (R / 'lesson' / f'read-{hid(l["k"], l["q"])}.json').write_text(json.dumps(l, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', l['k'])
    sys.exit(1 if bad else 0)
if __name__ == '__main__' and sys.argv[1] == '--items':
    d = sys.argv[2]; new = json.load(open(sys.argv[3], encoding='utf-8')); f = R / 'lesson' / f'items-{d}.json'
    old = json.loads(f.read_text(encoding='utf-8')) if f.exists() else {}; bad = 0
    for n, l in new.items():
        e = check(l, True)
        if e or not n.isdigit(): bad += 1; print('×', n, l.get('k'), e)
        else: old[n] = l; print('○', n, l['k'])
    f.write_text(json.dumps(old, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('合計', len(old)); sys.exit(1 if bad else 0)
if __name__ == '__main__':
    ls = json.load(open(sys.argv[1], encoding='utf-8')); bad = 0
    for l in ls:
        e = check(l); n = hid(l['k'], l['q'])
        if e: bad += 1; print('×', l['k'], e); continue
        (R / 'lesson').mkdir(exist_ok=True); (R / 'lesson' / (n + '.json')).write_text(json.dumps(l, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', n, l['k'])
    f = R / 'lesson' / 'todo.json'
    if f.exists():
        t = [c for c in json.loads(f.read_text(encoding='utf-8')) if not (R / 'lesson' / (hid(c['k'], c['q']) + '.json')).exists()]
        f.write_text(json.dumps(t, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('残り', len(t))
    sys.exit(1 if bad else 0)
