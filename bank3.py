"""毎日ちがう単元の問題（ウィジェット「歴史200問」が読む）。2027-01-02の依頼「歴史ウィジェットも新しい設定に（毎日、別の単元になるように回す）」
単元＝章（bank.py と bank2.py の CH。各科目30章）。1組は約30問。章の順に1組ずつ回り、30章を回ったら、また最初の章の続きへ進む。同じ章は続かない。歴史は、章の中で年の古い順
出す順は bank/order.json で固定する（中身は「ファイルの番号:行の番号」。y が付くものは「何年？」の問い）。だから bank/*.txt の行は、消したり並べかえたりせず、その場で書き直す。直した文は、build で問題に反映される
使い方: python3 -I bank3.py build … bank/u/<科目><番号>.json と bank/u/index.json を書き出す
照合（2027-01-02の依頼「問題をふやすより、今ある問題を毎日照合して直す」）：
  python3 -I bank3.py look j 30 … 日本史(j)・世界史(w)・地理(g)・政経(s) の、まだ照合していない問いを、本人に出る順に30行出す。「ファイル:行番号（1から）」と、その行の全部
  python3 -I bank3.py done j 30 … 照合が終わった行数だけ、しるし（bank/checked.json）を進める。全部終わったら、また最初から2回目に入る"""
import sys, json, pathlib, random
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import bank, bank2
B = pathlib.Path(__file__).parent / 'bank'; SIZE = 30
def table(s):  # 行の印 → 行
    M = bank if s in 'jw' else bank2
    return {f'{r}:{i}': l for r, q in M.book(s).items() for i, l in enumerate(q)}
def units(s, T):  # 章ごとの問いの並び
    out = []
    for c in range(1, 31):
        k = [i for i, l in T.items() if int(l[0]) == c]
        if s in 'jw':
            if not (s == 'j' and c == 1): k.sort(key=lambda i: bank.yr(T[i][4] or T[i][8]))
            o = k[:]; seen = set()
            for n, i in enumerate(k):  # 「何年？」は、その用語の5問ほどあと
                l = T[i]
                if l[4] and l[1] in '戦条法' and l[3] not in seen: seen.add(l[3]); o.insert(min(len(o), o.index(i) + 6), i + 'y')
            k = o
        out.append(k)
    return out
def order(s, T):
    U = units(s, T); n = [max(1, round(len(u) / SIZE)) for u in U]; laps = max(3, sorted(n)[-3]); pos = []
    for c, u in enumerate(U):
        for i in range(n[c]):
            lap = i * laps // n[c] if n[c] > laps else i; twin = sum(1 for j in range(i) if (j * laps // n[c] if n[c] > laps else j) == lap)
            pos.append((lap * 30 + (c + 15 * twin) % 30 + .5 * twin, c, u[i * len(u) // n[c]:(i + 1) * len(u) // n[c]]))
    return [[c + 1, p] for _, c, p in sorted(pos)]
def line(s, T, i):
    l = T[i.rstrip('y')]
    if s in 'gs': return '|'.join([l[2], l[3], l[5], bank2.NAME[s] + '・' + l[1], l[4], ''])
    g = random.Random(s + l[2]); tag = '日本史・' + bank.age(l) if s == 'j' else '世界史・' + l[9]
    if i[-1] != 'y': return '|'.join([l[2], l[3], ','.join(bank.wrong(l, ALL[s], g)), tag, l[5], l[4] or 'c' + l[8]])
    if not l[4]: return None
    w = bank.yr(l[4]); ys = sorted({bank.yr(z[4]) for z in ALL[s] if z[4]} - {w}, key=lambda z: abs(z - w))[:7]; f = lambda z: ('前' if z < 0 else '') + str(abs(z)) + '年'
    return '|'.join([l[3] + 'は何年？', f(w), ','.join(map(f, g.sample(ys, 3))), tag, l[5], l[4]])
ALL = {s: bank.allrows(s) for s in 'jw'}
def make():
    p = B / 'order.json'; O = json.loads(p.read_text()) if p.exists() else {}; ix = {}; (B / 'u').mkdir(exist_ok=True)
    for s in 'jwgs':
        T = table(s)
        if s not in O: O[s] = order(s, T)
        have = {i for _, q in O[s] for i in q}; new = {}
        for i, l in T.items():
            if i not in have: new.setdefault(int(l[0]), []).append(i)
        for c, q in new.items():  # あとから足した行は、章の最後の組へ（多いときは新しい組に）
            if len(q) >= 20: O[s].append([c, q])
            else: [x for x in O[s] if x[0] == c][-1][1].extend(q)
        for n, (c, q) in enumerate(O[s]):
            (B / 'u' / f'{s}{n:03}.json').write_text(json.dumps([x for x in (line(s, T, i) for i in q) if x], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        M = bank if s in 'jw' else bank2; ix[s] = [M.CH[s][c - 1] for c, _ in O[s]]
    p.write_text(json.dumps(O, separators=(',', ':'))); (B / 'u' / 'index.json').write_text(json.dumps(ix, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('○ 毎日の単元', {s: len(v) for s, v in ix.items()}, '同じ章が続く所', {s: sum(a == b for a, b in zip(v, v[1:] + v[:1])) for s, v in ix.items()})
def look(s, n, move=False):
    p = B / 'checked.json'; D = json.loads(p.read_text()) if p.exists() else {}; at = D.get(s, 0); T = table(s)
    L = [i for _, q in json.loads((B / 'order.json').read_text())[s] for i in q if i[-1] != 'y']; now = [L[k % len(L)] for k in range(at, at + n)]
    if move: D[s] = at + n; p.write_text(json.dumps(D)); print(f'○ {s} 照合 {at + n}／{len(L)}'); return
    print(f'■ {s} 照合ずみ {at}／{len(L)}')
    for i in now: r, k = i.split(':'); print(f'bank/{s}{r}.txt:{lines(s, r)[int(k)]}', '|'.join(T[i]))
def lines(s, r): return [n + 1 for n, l in enumerate((B / f'{s}{r}.txt').read_text(encoding='utf-8').split('\n')) if l.strip()]
if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['build']: make()
    elif a and a[0] in ('look', 'done'): look(a[1], int(a[2]), a[0] == 'done')
