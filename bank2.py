"""地理（g）と政治・経済（s）の一問一答の問題集（ウィジェット「歴史200問」が読む）。目標は 地理2400・政治経済2500。問題文は全部自作。
深さを先にする（2027-01-01の依頼「大学入試の知識には不足しすぎる」「膨大な学習データベースを」）：1・2周目は今のまま残し、これからは3のファイル（g3・s3）に、章ごとの目標の数（PER）まで埋めてから次の章へ、章の順に書く。add で足した順に30問ずつ組になり、あとから変わらない。1つの章を 基本 → 共通テスト → 私立大・国公立大 の順に広げて書く
問題は bank/g<周>.txt と bank/s<周>.txt。1行＝「章|分野|問い|答え|解説|まちがい3つ（,で区切る）|場所」
  1周＝30章×10問＝300問。1日分（1コマ）は3章ずつ30問（章を10で割った余りが同じもの）。10日で全範囲を1周する。地理の1周目だけは、前からある289問を決まった順に並べたもの。
  分野：画面に出る短い名前（4字まで。例 地形・気候・農業・憲法・金融）。解説：4〜28字。問い：26字まで。答え・まちがい：16字まで
  場所（地理だけ。政治・経済は空）：答えを押したときに地図で印をつける所。「名前@緯度,経度」。用語の問いは代表的な所を「例：名前@緯度,経度」。場所を決められない問い（図法・時差など）は空
使い方: python3 -I bank2.py next [問数]（30の倍数。はじめは60）／ add 入力.txt g|s ／ build（bank/g/・bank/s/・bank/at2/・bank/index2.json を書き出す）
  （前の説明の「コマ」は 30 問のこと。next 2 なら 60 問。章ごとに示した数だけ、next の順に書く。30の倍数で足す）
正確さの確かめ方（本人が正確さを気にしているので、必ず行う）：
  ① 書いた行ごとに、まちがい3つを1つずつ問いに当てはめ、「これも正解と言えないか」を見る。前任・後任・共同でした人・同じ時代の似た制度に注意（12/30の失敗例：連合国軍の最高司令官の誤答に、後任のリッジウェーが入っていた）
  ② 年・人数・割合・「最初の」「最大の」「唯一の」がある行は、WebSearch か WebFetch で確かめる。確かめられないものは、その言葉を外すか、別の問いにする
  ③ 前の日までの行から10行をくじ引きで選び（random）、ウェブで照らし合わせる。まちがいは直し、bank/check.txt に「日付|ファイル|見た数|直した数|直した問い」を1行足す"""
import sys, json, pathlib, re
B = pathlib.Path(__file__).parent / 'bank'; GOAL = dict(g=2400, s=2500); START = '2026-12-30'; NAME = dict(g='地理', s='政経')
CH = dict(g='地図と地理情報|プレートと大地形|小地形|気候の要素と因子|気候区分|植生・土壌・水|日本の自然と災害|環境問題|農業|林業・水産業・食料問題|資源・エネルギー|工業|交通・通信・観光|貿易と投資|人口|村落|都市|衣食住・宗教・言語|民族・領土・国家|東アジア|東南アジア|南アジア|西アジア・中央アジア|アフリカ|ヨーロッパ|ロシアと周辺|北アメリカ|中南アメリカ|オセアニアと両極|日本の地誌'.split('|'),
 s='民主政治の思想|人権のあゆみ|各国の政治制度|日本国憲法の成立と原理|平等権と自由権|社会権と新しい人権|平和主義と安全保障|国会|内閣と行政|裁判所|地方自治|選挙|政党と世論|経済思想と資本主義|企業|市場|国民所得と成長|通貨と金融|財政と租税|戦後の日本経済|物価・中小企業・農業|消費者と公害|労働|社会保障|国際法と国際連合|戦後の国際政治|軍縮と民族紛争|貿易と国際収支|国際経済と地域統合|地球の課題'.split('|'))
PER = dict(g=[50,60,70,60,70,60,80,70,100,70,90,100,70,70,70,40,70,80,60,110,100,80,90,100,130,70,110,100,90,80], s=[60,60,60,70,90,80,70,100,90,90,80,80,70,80,80,100,80,100,100,100,80,80,90,90,90,100,80,80,100,70])
def book(s): return {r: [l.split('|') for l in (B / f'{s}{r}.txt').read_text(encoding='utf-8').split('\n') if l.strip()] for r in range(1, 12) if (B / f'{s}{r}.txt').exists()}
def slot(s, r, c): return (c - 1) // 3 if (s, r) == ('g', 1) else (c - 1) % 10
def shard(q):
    h = 2166136261
    for c in q: h = ((h ^ ord(c)) * 16777619) & 0xffffffff
    return '0123456789abcdef'[(h ^ h >> 16) & 15]
def spot(v):
    m = re.fullmatch(r'((?:例：)?[^@]{1,16})@(-?\d{1,2}(?:\.\d+)?),(-?\d{1,3}(?:\.\d+)?)', v)
    return m and abs(float(m[2])) <= 85 and abs(float(m[3])) <= 180 and [m[1], float(m[2]), float(m[3])]
def bad(s, l, old):
    if len(l) != 7: return ['欄は7つ']
    c, k, q, a, n, x, p = l; v = x.split(','); m = []
    if not (c.isdigit() and 1 <= int(c) <= 30): m.append('章')
    if not 1 <= len(k) <= 4: m.append('分野（4字まで）')
    if not (6 <= len(q) <= 26 and q.endswith(('？', '？（冬）'))): m.append(f'問い{len(q)}字（26字まで、？で終える）')
    if not 1 <= len(a) <= 16: m.append(f'答え{len(a)}字')
    if not 2 <= len(n) <= 28: m.append(f"解説{len(n)}字（2〜28字）")
    if len(v) != 3 or len(set(v)) != 3 or a in v or not all(1 <= len(t) <= 16 for t in v): m.append('まちがいは3つ（各16字まで）')
    if a in q: m.append('問いに答えが入っている')
    if q in old: m.append('同じ問いがある')
    if p and (s == 's' or not spot(p)): m.append('場所（名前@緯度,経度）')
    return m
def make():
    out = dict(start=START); at = {c: {} for c in '0123456789abcdef'}
    for s in 'gs':
        bk = book(s); d = B / s; d.mkdir(exist_ok=True); k = 0
        for r in bk:
            for t in range(10 if r < 3 else len(bk[r]) // 30):
                part = [l for l in bk[r] if slot(s, r, int(l[0])) == t] if r < 3 else bk[r][t * 30:t * 30 + 30]
                if len(part) < 18: continue
                (d / f'{k:03}.json').write_text(json.dumps(['|'.join([l[2], l[3], l[5], NAME[s] + '・' + l[1], l[4], '']) for l in part], ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); k += 1
                for l in part:
                    if l[6]:
                        n, a, b = spot(l[6]); jp = 24 <= a <= 45.7 and 122.8 <= b <= 154 and not (b < 129.2 and a > 34.75) and not (a > 43.4 and b > 145.9)
                        at[shard(l[2])][l[2]] = ['geo' if jp else 'world', 2025, a, b, n]
        out[s] = dict(days=k, n=sum(map(len, bk.values())), goal=GOAL[s])
    (B / 'at2').mkdir(exist_ok=True); [(B / 'at2' / f'{c}.json').write_text(json.dumps(v, ensure_ascii=False, separators=(',', ':')), encoding='utf-8') for c, v in at.items()]
    (B / 'index2.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')), encoding='utf-8'); print('○', out)
if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'build': make()
    elif c == 'next':
        for s in 'gs':
            al = [l for q in book(s).values() for l in q]; want = int(sys.argv[2]) if len(sys.argv) > 2 else 60; want = want * 30 if want < 10 else want; print(f'\n■ {s} {NAME[s]}：いま {len(al)}／{GOAL[s]} 問')
            for h in range(1, 31):
                old = [l for l in al if int(l[0]) == h]; m = min(want, PER[s][h - 1] - len(old))
                if m > 0: want -= m; print(f'● 章{h} {CH[s][h - 1]}：あと {m} 問（いま {len(old)}／目標 {PER[s][h - 1]}）。もう使った問い→答え＝' + '、'.join(l[2] + '→' + l[3] for l in old))
    elif c == 'add':
        s, r = sys.argv[3], 3; new = [l.split('|') for l in pathlib.Path(sys.argv[2]).read_text(encoding='utf-8').split('\n') if l.strip()]
        old = {l[2] for q in book(s).values() for l in q}; e = 0; ans = {}
        for q in book(s).values():
            for l in q: ans[l[3]] = ans.get(l[3], 0) + 1
        for l in new:
            m = bad(s, l, old)
            if not m and ans.get(l[3], 0) >= 9 + 6 * (l[3] in ('中国', 'アメリカ', '違憲', '合憲')): m = ['答えがもう9回出ている']
            if m: print('×', '|'.join(l)[:50], m); e += 1
            else: old.add(l[2]); ans[l[3]] = ans.get(l[3], 0) + 1
        if e: print('×', e, '行。直してもう一度'); sys.exit(1)
        p = B / f'{s}{r}.txt'; p.write_text((p.read_text(encoding='utf-8') if p.exists() else '') + '\n'.join('|'.join(l) for l in new) + '\n', encoding='utf-8'); print('○', len(new), '問')
