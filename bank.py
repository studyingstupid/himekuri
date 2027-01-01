"""歴史の一問一答の問題集（ウィジェット「歴史200問」が読む）。山川「よくでる一問一答」と同じ数（日本史2300・世界史2700）が目標。問題文は全部自作。
問題は bank/j<周>.txt（日本史）と bank/w<周>.txt（世界史）。1行＝「章|種|問い|答え|年|解説|まちがい3つ（,で区切る）|場所|地図の年」
  深さを先にする（2027-01-01の依頼「ローマの問題が少ない。大学入試の知識には不足」）：章ごとの目標の数（PER）まで埋めてから、次の章へ進む。書く順は PRI。1つの章を、基本 → 共通テスト → 私立大・国公立大の標準 → 難関大の順に、政治・制度・経済・社会・文化・宗教まで広げて書く
  場所：答えを押したときに地図で開く所。bank/places.json の名前。新しい所は「名前@緯度,経度」と書けば、add が places.json に足す
  地図の年：年が空のときだけ、地図で開く年を書く（だいたいでよい。前431 の形。範囲は 前2500〜2025）
  国（世界史だけ。10番目の欄として、行のおわりに「|国」を付ける）：その問いがどの国・地域の歴史か。NATION の名前から1つ。いくつもの国にまたがるもの（世界大戦・国際会議など）は 国際、ヨーロッパ全体のもの（教会・十字軍・封建制など）は ヨーロッパ。日本史は9欄のまま
  出す順（2026-12-31の依頼「ランダムでなく、古代から現代へ、各国別に」）：日本史は章の順、世界史は NATION の国の順で、国の中は年の古い順。bank/seq/ に33問ほどずつ書き出す。全部の章が目標に届いた所までの組は bank/fixed.json で固定し、あとから変えない（本人が解いた所がずれないように）。だから年と地図の年は、その用語の時代に合わせる
  年も地図の年も、ウィジェットの答えの横に出る（2026-12-31の依頼）。年が決まるものは、できるだけ「年」の欄に書く。地図の年は「17世紀ごろ」「1860年代」のように出るので、その用語が始まったか、さかんだった世紀に合わせる
  種：人 戦 条 法 文 制 役 所 語。年は西暦の数字だけ（前431 のように書く。無ければ空）
使い方: python3 -I bank.py next [問数]   … 日本史と世界史それぞれ、次に書く章・あと何問・もう使った問いと答えを出す（はじめは120問）
        python3 -I bank.py add 入力.txt j|w … 確かめて書き足す（×があれば何も書かない）
        python3 -I bank.py build            … bank/seq/（出す順）・bank/at/（問い → 地図の場所と年）・bank/index.json を書き出す
  （前の説明の「コマ」は 60 問のこと。next 2 なら 120 問。章ごとに示した数だけ、next の順に書く。60問ごとに build と push をする）
正確さの確かめ方（本人が正確さを気にしているので、必ず行う）：
  ① 書いた行ごとに、まちがい3つを1つずつ問いに当てはめ、「これも正解と言えないか」を見る。前任・後任・共同でした人・同じ時代の似た制度に注意（12/30の失敗例：連合国軍の最高司令官の誤答に、後任のリッジウェーが入っていた）
  ② 年・人数・割合・「最初の」「最大の」「唯一の」がある行は、WebSearch か WebFetch で確かめる。確かめられないものは、その言葉を外すか、別の問いにする
  ③ 前の日までの行から10行をくじ引きで選び（random）、ウェブで照らし合わせる。まちがいは直し、bank/check.txt に「日付|ファイル|見た数|直した数|直した問い」を1行足す"""
import sys, json, pathlib, re, random, datetime
B = pathlib.Path(__file__).parent / 'bank'; GOAL = dict(j=2300, w=2700); START = '2026-12-30'
CH = dict(j='旧石器・縄文・弥生|小国の分立とヤマト政権|飛鳥時代|奈良時代の政治|奈良・平安初期の文化と政治|摂関政治と地方|国風文化と武士のおこり|院政と平氏|鎌倉幕府の成立|鎌倉時代の社会と元寇|鎌倉文化|南北朝と室町幕府|室町時代の社会と一揆|室町文化と戦国大名|織豊政権と桃山文化|江戸幕府の成立|鎖国と江戸初期の外交|江戸時代の産業と経済|文治政治と元禄文化|三大改革と田沼政治|江戸後期の学問と化政文化|開国|幕末の動き|明治維新|自由民権運動と憲法|条約改正・日清・日露戦争|産業革命と明治の文化|大正デモクラシー|昭和の恐慌と戦争|戦後の日本'.split('|'),
 w='古代オリエント|ギリシアとヘレニズム|ローマ|古代インド|中国古代と諸子百家|秦・漢|魏晋南北朝|隋・唐|イスラームの成立|中世ヨーロッパの成立|十字軍と中世後期|宋と北方民族|モンゴル帝国と元|明|清の成立と繁栄|オスマン・サファヴィー・ムガル|東南アジア・アフリカ・古代アメリカ|大航海時代|ルネサンスと宗教改革|主権国家と絶対王政|産業革命とアメリカ独立|フランス革命とナポレオン|ウィーン体制と19世紀の欧州|イタリア・ドイツの統一、ロシア、アメリカ|アジア・アフリカの植民地化|中国の近代|第一次世界大戦とロシア革命|戦間期|第二次世界大戦|戦後の世界'.split('|'))
PER = dict(j=[40,45,50,60,60,60,65,65,70,75,70,70,75,80,75,75,70,80,75,85,85,75,75,90,90,95,100,100,130,115],
 w=[50,55,70,70,75,60,75,85,85,85,100,85,70,85,85,80,90,80,95,100,95,95,100,100,110,105,105,115,110,185])
PRI = dict(j=list(range(1, 31)), w=[3,1,2,9,16,4,25,17,13,5,6,7,8,12,14,15,26,10,11,18,19,20,21,22,23,24,27,28,29,30])
DEP = {'オリエント': [1], 'ギリシア': [2], 'ローマ': [3], 'イスラーム': [9], 'トルコ': [16], 'インド': [4, 16, 25], '東南アジア': [17, 25], 'モンゴル': [13], '中国': [5, 6, 7, 8, 12, 13, 14, 15, 26]}
def count(s):
    n = [0] * 31
    for l in allrows(s): n[int(l[0])] += 1
    return n
def allrows(s): return [l for q in book(s).values() for l in q]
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
    if not re.fullmatch(r'前?\d{1,5}', y or w) or not -40000 <= yr(y or w) <= 2025: m.append('地図の年')
    if not (c.isdigit() and 1 <= int(c) <= 30): m.append('章')
    if k not in '人戦条法文制役所語' or len(k) != 1: m.append('種')
    if not (6 <= len(q) <= 26 and q.endswith('？')): m.append(f'問い{len(q)}字（26字まで、？で終える）')
    if not 1 <= len(a) <= 16: m.append(f'答え{len(a)}字')
    if y and not re.fullmatch(r'前?\d{1,4}', y): m.append('年')
    if not 2 <= len(n) <= 28: m.append(f"解説{len(n)}字（2〜28字）")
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
    fx = B / 'fixed.json'; fixed = json.loads(fx.read_text()) if fx.exists() else dict(j=1, w=1)
    for s in 'jw':
        every = allrows(s); ys = sorted({yr(l[4]) for l in every if l[4]}); k0 = fixed[s]; n = count(s)
        now = {l[2]: l for l in every}; when = {l[3] + 'は何年？': l for l in every if l[4]}; h = random.Random('fix'); have = set()
        for i in range(k0):  # 固定した組も、直した文を反映する（問いの並びは変えない。問いの文が変わったものは、先の組へ）
            w0 = d / f'{s}{i:03}.json'; keep = []
            for q in json.loads(w0.read_text(encoding='utf-8')):
                z = q.split('|'); l = now.get(z[0])
                if l: z = [l[2], l[3], l[6] or (z[2] if z[1] == l[3] else ','.join(wrong(l, every, h))), z[3], l[5], l[4] or 'c' + l[8]]
                elif z[0] in when and z[1] == f(yr(when[z[0]][4])): z[4] = when[z[0]][5]
                else: continue
                keep.append('|'.join(z)); have.add(z[0])
            w0.write_text(json.dumps(keep, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        g = random.Random(f'deep{s}'); tag = lambda l: '日本史・' + age(l) if s == 'j' else '世界史・' + l[9]
        rs = [l for _, l in sorted(enumerate(every), key=lambda e: order(s, e[1], e[0]))]
        full = lambda l: all(n[c] >= PER[s][c - 1] for c in (range(1, int(l[0]) + 1) if s == 'j' else [c for z in NATION[:NATION.index(l[9]) + 1] for c in DEP.get(z, range(1, 31))]))
        out = [['|'.join([l[2], l[3], ','.join(wrong(l, every, g)), tag(l), l[5], l[4] or 'c' + l[8]]), tag(l), full(l)] for l in rs if l[2] not in have]  # c＝だいたいの年（ウィジェットは「17世紀ごろ」と出す）
        # 「何年？」は、その用語の5問ほどあと（同じ時代・同じ国の中）に入れる
        pos = {o[0].split('|')[0]: i for i, o in enumerate(out)}; ins = []
        for l in rs:
            q = l[3] + 'は何年？'
            if l[4] and l[1] in '戦条法' and q not in have and l[2] in pos and q not in {x[1][0].split('|')[0] for x in ins}:
                w = yr(l[4]); v = g.sample(sorted((z for z in ys if z != w), key=lambda z: abs(z - w))[1:8], 3); at = pos[l[2]] + 1
                while at < len(out) and at < pos[l[2]] + 6 and out[at][1] == tag(l): at += 1
                ins.append((at, ['|'.join([q, f(w), ','.join(map(f, v)), tag(l), l[5], l[4]]), tag(l), full(l)]))
        for at, x in sorted(ins, key=lambda e: -e[0]): out.insert(at, x)
        k = max(1, round(len(out) / 33)); ok = True
        for i in range(k):
            part = out[i * len(out) // k:(i + 1) * len(out) // k]
            (d / f'{s}{k0 + i:03}.json').write_text(json.dumps([o[0] for o in part], ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
            ok = ok and all(o[2] for o in part); fixed[s] = k0 + i + 1 if ok else fixed[s]
        size[s] = k0 + k
        for p in d.glob(f'{s}*.json'):
            if int(p.stem[1:]) >= size[s]: p.unlink()
    fx.write_text(json.dumps(fixed)); return size
def make():
    L = spots(); at = {c: {} for c in '0123456789abcdef'}
    for s in 'jw':
        for l in allrows(s):
            g = L[l[7]]; v = 'jhistory' if s == 'j' and 95 <= g[1] <= 160 and -10 <= g[0] <= 55 else 'world'; e = [v, max(-2500, yr(l[4] or l[8])), *g, l[7]]
            for q in [l[2]] + ([l[3] + 'は何年？'] if l[4] and l[1] in '戦条法' else []): at[shard(q)][q] = e
    (B / 'at').mkdir(exist_ok=True); [(B / 'at' / f'{c}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8') for c, v in at.items()]
    n = {s: len(allrows(s)) for s in 'jw'}
    (B / 'index.json').write_text(json.dumps(dict(start=START, n=n, goal=GOAL, seq=seq()), ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', n, '固定', (B / 'fixed.json').read_text())
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': make()
    elif c == 'next':
        print('場所の名前：' + '、'.join(spots()))
        for s in 'jw':
            want = int(sys.argv[2]) if len(sys.argv) > 2 else 120; want = want * 60 if want < 10 else want; n = count(s); print(f'\n■ {s}：いま {sum(n)}／{GOAL[s]} 問')
            for h in PRI[s]:
                m = min(want, PER[s][h - 1] - n[h])
                if m > 0: want -= m; print(f'● 章{h} {CH[s][h - 1]}：あと {m} 問（いま {n[h]}／目標 {PER[s][h - 1]}）。もう使った問い→答え＝' + '、'.join(l[2] + '→' + l[3] for l in allrows(s) if int(l[0]) == h))
    elif c == 'add':
        s, r = sys.argv[3], 2; new = rows(pathlib.Path(sys.argv[2])); old = {l[2] for q in book(s).values() for l in q}; e = 0
        ans = {}; [ans.__setitem__(l[3], ans.get(l[3], 0) + 1) for q in book(s).values() for l in q]
        for l in new:
            m = bad(l, old, s)
            if not m and ans.get(l[3], 0) >= 3: m = ['答えがもう3回出ている']
            if m: print('×', '|'.join(l)[:50], m); e += 1
            else: old.add(l[2]); ans[l[3]] = ans.get(l[3], 0) + 1
        if e: print('×', e, '行。直してもう一度'); sys.exit(1)
        L = spots()
        for l in new:
            n, g = spot(l[7]); L.setdefault(n, g); l[7] = n
        (B / 'places.json').write_text(json.dumps(L, ensure_ascii=False, indent=0), encoding='utf-8')
        p = B / f'{s}{r}.txt'; p.write_text((p.read_text(encoding='utf-8') if p.exists() else '') + '\n'.join('|'.join(l) for l in new) + '\n', encoding='utf-8'); print('○', len(new), '問')
