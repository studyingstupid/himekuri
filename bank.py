"""歴史の一問一答の問題集（ウィジェット「歴史200問」が読む）。山川「よくでる一問一答」と同じ数（日本史2300・世界史2700）が目標。問題文は全部自作。
問題は bank/j<周>.txt（日本史）と bank/w<周>.txt（世界史）。1行＝「章|種|問い|答え|年|解説|まちがい3つ（,で区切る）|場所|地図の年」
  1周＝30章×10問＝300問。1日分（1コマ）は、そのうち6章ずつ（章を5で割った余りが同じもの）。5日で全時代を1周する。
  場所：答えを押したときに地図で開く所。bank/places.json の名前。新しい所は「名前@緯度,経度」と書けば、add が places.json に足す
  地図の年：年が空のときだけ、地図で開く年を書く（だいたいでよい。前431 の形。範囲は 前2500〜2025）
  国（世界史だけ。10番目の欄として、行のおわりに「|国」を付ける）：その問いがどの国・地域の歴史か。NATION の名前から1つ。いくつもの国にまたがるもの（世界大戦・国際会議など）は 国際、ヨーロッパ全体のもの（教会・十字軍・封建制など）は ヨーロッパ。日本史は9欄のまま
  出す順（2026-12-31の依頼「ランダムでなく、古代から現代へ、各国別に」）：1周300問がそろうごとに bank/seq/ に書き出す。日本史は章の順（時代順）、世界史は NATION の国の順で、国の中は年の古い順。だから年と地図の年は、その用語の時代に合わせる
  年も地図の年も、ウィジェットの答えの横に出る（2026-12-31の依頼）。年が決まるものは、できるだけ「年」の欄に書く。地図の年は「17世紀ごろ」「1860年代」のように出るので、その用語が始まったか、さかんだった世紀に合わせる
  種：人 戦 条 法 文 制 役 所 語。年は西暦の数字だけ（前431 のように書く。無ければ空）
使い方: python3 -I bank.py next [コマ数]   … 次に書く周と章、もう使った答えを出す
        python3 -I bank.py add 入力.txt j|w 周 … 確かめて書き足す（×があれば何も書かない）
        python3 -I bank.py build            … bank/day/・bank/seq/（出す順）・bank/at/（問い → 地図の場所と年）・bank/index.json を書き出す
正確さの確かめ方（本人が正確さを気にしているので、必ず行う）：
  ① 書いた行ごとに、まちがい3つを1つずつ問いに当てはめ、「これも正解と言えないか」を見る。前任・後任・共同でした人・同じ時代の似た制度に注意（12/30の失敗例：連合国軍の最高司令官の誤答に、後任のリッジウェーが入っていた）
  ② 年・人数・割合・「最初の」「最大の」「唯一の」がある行は、WebSearch か WebFetch で確かめる。確かめられないものは、その言葉を外すか、別の問いにする
  ③ 前の日までの行から10行をくじ引きで選び（random）、ウェブで照らし合わせる。まちがいは直し、bank/check.txt に「日付|ファイル|見た数|直した数|直した問い」を1行足す"""
import sys, json, pathlib, re, random, datetime
B = pathlib.Path(__file__).parent / 'bank'; GOAL = dict(j=2300, w=2700); START = '2026-12-30'
CH = dict(j='旧石器・縄文・弥生|小国の分立とヤマト政権|飛鳥時代|奈良時代の政治|奈良・平安初期の文化と政治|摂関政治と地方|国風文化と武士のおこり|院政と平氏|鎌倉幕府の成立|鎌倉時代の社会と元寇|鎌倉文化|南北朝と室町幕府|室町時代の社会と一揆|室町文化と戦国大名|織豊政権と桃山文化|江戸幕府の成立|鎖国と江戸初期の外交|江戸時代の産業と経済|文治政治と元禄文化|三大改革と田沼政治|江戸後期の学問と化政文化|開国|幕末の動き|明治維新|自由民権運動と憲法|条約改正・日清・日露戦争|産業革命と明治の文化|大正デモクラシー|昭和の恐慌と戦争|戦後の日本'.split('|'),
 w='古代オリエント|ギリシアとヘレニズム|ローマ|古代インド|中国古代と諸子百家|秦・漢|魏晋南北朝|隋・唐|イスラームの成立|中世ヨーロッパの成立|十字軍と中世後期|宋と北方民族|モンゴル帝国と元|明|清の成立と繁栄|オスマン・サファヴィー・ムガル|東南アジア・アフリカ・古代アメリカ|大航海時代|ルネサンスと宗教改革|主権国家と絶対王政|産業革命とアメリカ独立|フランス革命とナポレオン|ウィーン体制と19世紀の欧州|イタリア・ドイツの統一、ロシア、アメリカ|アジア・アフリカの植民地化|中国の近代|第一次世界大戦とロシア革命|戦間期|第二次世界大戦|戦後の世界'.split('|'))
NATION = 'オリエント ギリシア ローマ イスラーム トルコ インド 東南アジア モンゴル 中国 朝鮮 アフリカ 中南米 ヨーロッパ ビザンツ イギリス フランス ドイツ イタリア スペイン ポルトガル オランダ 東欧 ロシア アメリカ 国際'.split()
def age(l):  # 日本史の時代の名前
    c = int(l[0]); y = l[4] or l[8]
    if c == 5: return '平安' if yr(y) >= 794 else '奈良'
    return {1: '縄文弥生', 2: '古墳', 3: '飛鳥', 4: '奈良', 15: '安土桃山', 22: '幕末', 23: '幕末', 28: '大正', 29: '昭和', 30: '戦後'}.get(c) or ('平安' if c < 9 else '鎌倉' if c < 12 else '室町' if c < 15 else '江戸' if c < 22 else '明治')
def order(s, l, n):  # 出す順。日本史の1章は発見の年が混ざるので、書いた順のまま
    y = yr(l[4] or l[8])
    return (int(l[0]), y if int(l[0]) > 1 else 0, n) if s == 'j' else (NATION.index(l[9]), y, n)
def era(s, c):
    if s == 'j': return '日本史・' + ('古代' if c < 9 else '中世' if c < 15 else '近世' if c < 22 else '近代' if c < 30 else '現代')
    return '世界史・' + {**{c: '中国' for c in (5, 6, 7, 8, 12, 13, 14, 15, 26)}, **{c: '西亜' for c in (1, 9, 16)}, 4: '南亜', 17: 'アジア', 25: 'アジア', 21: '欧米', 24: '欧米', **{c: '現代' for c in (27, 28, 29, 30)}}.get(c, '欧州')
def rows(p): return [l.split('|') for l in p.read_text(encoding='utf-8').split('\n') if l.strip()] if p.exists() else []
def book(s): return {r: rows(B / f'{s}{r}.txt') for r in range(1, 10) if (B / f'{s}{r}.txt').exists()}
def spots(): return json.loads((B / 'places.json').read_text(encoding='utf-8'))
def spot(v):
    n, _, p = v.partition('@'); m = re.fullmatch(r'(-?\d{1,2}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)', p)
    return n, ([float(m[1]), float(m[2])] if m and -60 <= float(m[1]) <= 75 and -180 <= float(m[2]) <= 180 else None) if p else spots().get(n)
def shard(q):
    h = 2166136261
    for c in q: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return '0123456789abcdef'[(h ^ h >> 16) & 15]
def yr(y): return -int(y[1:]) if y[:1] == '前' else int(y)
def bad(l, old, s):
    m = ['国：' + ' '.join(NATION)] if s == 'w' and len(l) == 10 and l[9] not in NATION else []
    if len(l) != (10 if s == 'w' else 9): return ['欄は、世界史は10こ（最後は国：' + ' '.join(NATION) + '）、日本史は9こ']
    c, k, q, a, y, n, x, p, w = l[:9]
    if not spot(p)[1] or len(spot(p)[0]) > 14: m.append('場所（places.json に無い名前は、名前@緯度,経度）')
    if not re.fullmatch(r'前?\d{1,4}', y or w) or not -3500 <= yr(y or w) <= 2025: m.append('地図の年')
    if not (c.isdigit() and 1 <= int(c) <= 30): m.append('章')
    if k not in '人戦条法文制役所語' or len(k) != 1: m.append('種')
    if not (6 <= len(q) <= 24 and q.endswith('？')): m.append(f'問い{len(q)}字（24字まで、？で終える）')
    if not 1 <= len(a) <= 16: m.append(f'答え{len(a)}字')
    if y and not re.fullmatch(r'前?\d{1,4}', y): m.append('年')
    if not 6 <= len(n) <= 28: m.append(f'解説{len(n)}字（6〜28字）')
    v = x.split(',') if x else []
    if len(v) != 3 and not (not v and k in '人戦条法文'): m.append('まちがいは3つ')
    if len(set(v)) != len(v) or a in v or any(len(t) > 16 for t in v): m.append('まちがいの中身')
    if a.strip('『』') in q: m.append('問いに答えが入っている')
    if q in old: m.append('同じ問いがある')
    return m
def wrong(l, every, g):
    c, k, q, a, y, n, x = l[:7]; v = x.split(',') if x else []
    if v: return v
    for z in sorted((z for z in every if z[1] == k and z[3] != a and z[3] not in q and z[3] not in n), key=lambda z: (abs(int(z[0]) - int(c)), g.random())):
        if z[3] not in v: v.append(z[3])
        if len(v) == 3: break
    return v
def seq():
    d = B / 'seq'; d.mkdir(exist_ok=True); size = {}; f = lambda z: ('前' if z < 0 else '') + str(abs(z)) + '年'
    for s in 'jw':
        bk = book(s); every = [l for r in bk for l in bk[r]]; ys = sorted({yr(l[4]) for l in every if l[4]}); size[s] = 0
        for r in sorted(bk):
            # そろっていない周は、まだ出さない（順番に穴があくため）。目標の数に届いたら、残りも出す
            if any(sum((int(l[0]) - 1) % 5 == t for l in bk[r]) < 40 for t in range(5)) and len(every) < GOAL[s]: break
            g = random.Random(f'seq{s}{r}'); rs = [l for _, l in sorted(enumerate(bk[r]), key=lambda e: order(s, e[1], e[0]))]
            tag = lambda l: '日本史・' + age(l) if s == 'j' else '世界史・' + l[9]
            out = [['|'.join([l[2], l[3], ','.join(wrong(l, every, g)), tag(l), l[5], l[4] or 'c' + l[8]]), tag(l)] for l in rs]  # c＝だいたいの年（ウィジェットは「17世紀ごろ」と出す）
            # 「何年？」は、その用語の5問ほどあと（同じ時代・同じ国の中）に入れる
            ev = [(n, l) for n, l in enumerate(rs) if l[4] and l[1] in '戦条法']; ev = sorted(g.sample(ev, min(30, len(ev))), key=lambda e: -e[0])
            for n, l in ev:
                w = yr(l[4]); v = g.sample(sorted((z for z in ys if z != w), key=lambda z: abs(z - w))[1:8], 3); at = n + 1
                while at < len(out) and at < n + 6 and out[at][1] == tag(l): at += 1
                out.insert(at, ['|'.join([l[3] + 'は何年？', f(w), ','.join(map(f, v)), tag(l), l[5], l[4]]), tag(l)])
            k = max(1, round(len(out) / 32))
            for i in range(k):
                (d / f'{s}{size[s]:03}.json').write_text(json.dumps([o[0] for o in out[i * len(out) // k:(i + 1) * len(out) // k]], ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); size[s] += 1
    return size
def make():
    day, i = B / 'day', {}; day.mkdir(exist_ok=True); D = []; L = spots(); at = {c: {} for c in '0123456789abcdef'}
    for s in 'jw':
        bk = book(s); every = [l for r in bk for l in bk[r]]
        for r in bk:
            for t in range(5):
                part = [l for l in bk[r] if (int(l[0]) - 1) % 5 == t]
                if len(part) >= 40: i.setdefault((r, t), {})[s] = (part, bk, every)
    for (r, t) in sorted(i):
        out = {}
        for s, (part, bk, every) in i[r, t].items():
            o = []; g = random.Random(f'{s}{r}{t}')
            for l in part:
                c, k, q, a, y, n, x = l[:7]; v = x.split(',') if x else []
                if not v:
                    ok = lambda z: z[3] != a and z[3] not in q and z[3] not in n and z[3] not in v
                    near = sorted((z for z in every if z[1] == k and ok(z)), key=lambda z: (abs(int(z[0]) - int(c)), g.random()))
                    for z in near:
                        if z[3] not in v: v.append(z[3])
                        if len(v) == 3: break
                o.append('|'.join([q, a, ','.join(v), era(s, int(c)), n, y]))
            ev = [l for l in bk[r] if l[4] and l[1] in '戦条法' and (int(l[0]) - 1) % 5 == (t + 2) % 5]; g.shuffle(ev)
            ys = sorted({yr(l[4]) for l in every if l[4]})
            for l in ev[:6]:
                w = yr(l[4]); v = g.sample(sorted((z for z in ys if z != w), key=lambda z: abs(z - w))[1:8], 3); f = lambda z: ('前' if z < 0 else '') + str(abs(z)) + '年'
                o.append('|'.join([l[3] + 'は何年？', f(w), ','.join(map(f, v)), era(s, int(l[0])), l[5], l[4]]))
            out[s] = o
        for s, (part, bk, every) in i[r, t].items():
            for l in bk[r]:
                g = L[l[7]]; v = 'jhistory' if s == 'j' and 95 <= g[1] <= 160 and -10 <= g[0] <= 55 else 'world'; e = [v, yr(l[4] or l[8]), *g, l[7]]
                for q in [l[2]] + ([l[3] + 'は何年？'] if l[4] and l[1] in '戦条法' else []): at[shard(q)][q] = e
        if len(out) < 2 and r <= 7: continue
        (day / f'{len(D):03}.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); D.append([r, t])
    (B / 'at').mkdir(exist_ok=True); [(B / 'at' / f'{c}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8') for c, v in at.items()]
    n = {s: sum(map(len, book(s).values())) for s in 'jw'}
    (B / 'index.json').write_text(json.dumps(dict(start=START, days=len(D), n=n, goal=GOAL, seq=seq()), ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', len(D), '日分', n)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': make()
    elif c == 'next':
        for s in 'jw':
            bk = book(s); left = int(sys.argv[2]) if len(sys.argv) > 2 else 1; n = sum(map(len, bk.values())); print(f'\n■ {s}：いま {n}／{GOAL[s]} 問')
            for r in range(1, 10):
                for t in range(5):
                    if left and n < GOAL[s] and sum((int(l[0]) - 1) % 5 == t for l in bk.get(r, [])) < 40:
                        if left == int(sys.argv[2] if len(sys.argv) > 2 else 1) and s == 'j': print('場所の名前：' + '、'.join(spots()))
                        left -= 1; print(f'● {s} {r}周目（ファイル {s} {r}）')
                        for h in range(t + 1, 31, 5): print(f'  章{h} {CH[s][h - 1]}：もう使った答え＝' + '、'.join(l[3] for q in bk.values() for l in q if int(l[0]) == h))
    elif c == 'add':
        s, r = sys.argv[3], int(sys.argv[4]); new = rows(pathlib.Path(sys.argv[2])); old = {l[2] for q in book(s).values() for l in q}; e = 0
        ans = {}; [ans.__setitem__(l[3], ans.get(l[3], 0) + 1) for q in book(s).values() for l in q]
        for l in new:
            m = bad(l, old, s)
            if not m and ans.get(l[3], 0) >= 2: m = ['答えがもう2回出ている']
            if m: print('×', '|'.join(l)[:50], m); e += 1
            else: old.add(l[2]); ans[l[3]] = ans.get(l[3], 0) + 1
        if e: print('×', e, '行。直してもう一度'); sys.exit(1)
        L = spots()
        for l in new:
            n, g = spot(l[7]); L.setdefault(n, g); l[7] = n
        (B / 'places.json').write_text(json.dumps(L, ensure_ascii=False, indent=0), encoding='utf-8')
        p = B / f'{s}{r}.txt'; p.write_text((p.read_text(encoding='utf-8') if p.exists() else '') + '\n'.join('|'.join(l) for l in new) + '\n', encoding='utf-8'); print('○', len(new), '問')
