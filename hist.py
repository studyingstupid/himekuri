"""歴史の出来事の説明を書き足す（地図のページ map/index.html の下に出る）。
使い方: python3 -I hist.py need data.json … ウィジェット「歴史200問」の data.json のうち、まだ説明の無い組を出す
        python3 -I hist.py add 入力.txt data.json … 書き足す
入力は1行に1つ「年|出来事|きっかけ|何が起きたか|その後|用語：意味；用語：意味」。年と出来事は data.json のまま（紀元前は 前490）。
書き出し先は map/ev/j<世紀>.json（日本史）と map/ev/w<世紀>.json（世界史）。世紀は年÷100の切り捨て"""
import json, sys, pathlib
R = pathlib.Path(__file__).parent / 'map' / 'ev'
def yr(y): return -int(y[1:]) if y.startswith('前') else int(y)
def side(d): return {tuple(x.split('|')[:2]): ('j' if d['tags'][int(x.split('|')[2])].startswith('日本史') else 'w', d['tags'][int(x.split('|')[2])]) for x in d['items']}
def book(s, y):
    f = R / f'{s}{yr(y) // 100}.json'
    return f, (json.loads(f.read_text(encoding='utf-8')) if f.exists() else [])
if __name__ == '__main__':
    if sys.argv[1] == 'need':
        d = json.load(open(sys.argv[2], encoding='utf-8'))
        for (y, e), (s, g) in side(d).items():
            if not any(x['y'] == yr(y) and x['e'] == e for x in book(s, y)[1]): print(f'{y}|{e}|{g}')
        sys.exit()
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
