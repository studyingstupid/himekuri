"""歴史の出来事の説明を書き足す（地図のページ map/index.html の下に出る）。
使い方: python3 -I hist.py need data.json … ウィジェット「歴史200問」の data.json のうち、まだ説明の無い組を出す
        python3 -I hist.py add 入力.txt data.json … 書き足す
入力は1行に1つ「年|出来事|きっかけ|何が起きたか|その後|用語：意味；用語：意味」。年と出来事は data.json のまま（紀元前は 前490）。
        python3 -I hist.py avoid 日付 … 使わない組（本人が「理解した」もの全部と、直近7日に出した組）
        python3 -I hist.py seal data.json 日付 … data.json に done（「理解した」問題の印）を足し、組が重なっていないかを確かめ、hist/used.json に今日の組を記録する
書き出し先は map/ev/j<世紀>.json（日本史）と map/ev/w<世紀>.json（世界史）。世紀は年÷100の切り捨て"""
import json, sys, pathlib
R = pathlib.Path(__file__).parent / 'map' / 'ev'
def yr(y): return -int(y[1:]) if y.startswith('前') else int(y)
def side(d): return {tuple(x.split('|')[:2]): ('j' if d['tags'][int(x.split('|')[2])].startswith('日本史') else 'w', d['tags'][int(x.split('|')[2])]) for x in d['items']}
U = pathlib.Path(__file__).parent / 'hist' / 'used.json'; D = pathlib.Path(__file__).parent / 'done.json'
def marks(p): return [k[2:] for k in (json.loads(D.read_text(encoding='utf-8')) if D.exists() else {}) if k.startswith(p + '/')]
def used(day):
    import datetime as t; j = json.loads(U.read_text(encoding='utf-8')) if U.exists() else {}; a = t.date.fromisoformat(day)
    return j, [x for d, v in j.items() if 0 < (a - t.date.fromisoformat(d)).days <= 7 for x in v]
def sign(s):
    h = 2166136261
    for c in s: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    o = ''
    while h: h, r = divmod(h, 36); o = '0123456789abcdefghijklmnopqrstuvwxyz'[r] + o
    return o or '0'
def book(s, y):
    f = R / f'{s}{yr(y) // 100}.json'
    return f, (json.loads(f.read_text(encoding='utf-8')) if f.exists() else [])
if __name__ == '__main__':
    if sys.argv[1] == 'need':
        d = json.load(open(sys.argv[2], encoding='utf-8'))
        for (y, e), (s, g) in side(d).items():
            if not any(x['y'] == yr(y) and x['e'] == e for x in book(s, y)[1]): print(f'{y}|{e}|{g}')
        sys.exit()
    if sys.argv[1] == 'avoid':
        a = marks('h'); print('理解した', len(a), '組（二度と使わない）：', '、'.join(a) or 'なし'); u = used(sys.argv[2])[1]; print('直近7日', len(u), '組（使わない）：', '、'.join(u) or 'なし'); sys.exit()
    if sys.argv[1] == 'seal':
        p, day = sys.argv[2:4]; d = json.load(open(p, encoding='utf-8')); now = ['|'.join(x.split('|')[:2]) for x in d['items']]; j, u = used(day); h = marks('h')
        bad = [x for x in now if x in h]; old = [x for x in now if x in u]; two = sorted({x for x in now if now.count(x) > 1})
        d['done'] = [sign(x) for x in marks('q')[-300:] + h[-300:]]; s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
        while len(s.encode()) > 15900 and d['done']: d['done'].pop(); s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
        print('理解したのに入っている', bad, '／直近7日と同じ', len(old), old, '／同じ組', two, '／', len(s.encode()), 'バイト')
        if bad or two or len(s.encode()) > 15900 or len(old) > 20: print('× 直して、もう一度'); sys.exit(1)
        pathlib.Path(p).write_text(s, encoding='utf-8'); j[day] = now; j = {k: j[k] for k in sorted(j)[-14:]}; U.parent.mkdir(exist_ok=True); U.write_text(json.dumps(j, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', len(now), '組'); sys.exit()
    S, bad, n = side(json.load(open(sys.argv[3], encoding='utf-8'))), 0, 0; R.mkdir(exist_ok=True)
    for l in open(sys.argv[2], encoding='utf-8').read().split('\n'):
        if not l.strip(): continue
        f = l.split('|'); m = []
        if len(f) != 6: print('×', l[:30], '欄は6つ'); bad += 1; continue
        if (f[0], f[1]) not in S: m.append('年と出来事が data.json に無い')
        if not all(20 <= len(v) <= 170 for v in f[2:5]): m.append('文は20〜170字 ' + str([len(v) for v in f[2:5]]))
        w = [t.split('：', 1) for t in f[5].split('；') if t]
        if any(len(t) != 2 for t in w): m.append('用語は「語：意味」')
        if m: print('×', f[0], f[1], m); bad += 1; continue
        s, g = S[(f[0], f[1])]; p, b = book(s, f[0]); b = [x for x in b if not (x['y'] == yr(f[0]) and x['e'] == f[1])]
        b.append(dict(y=yr(f[0]), e=f[1], g=g, a=f[2], b=f[3], c=f[4], w=w)); b.sort(key=lambda x: x['y'])
        p.write_text(json.dumps(b, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); n += 1
    print('○', n, '×', bad); sys.exit(1 if bad else 0)
