"""外国語8つの「道」（ウィジェット「今日の単語」とページ lang.html が読む）。日付ではなく、解いた分だけ次の課へ進む。
目標：360課（2027-01-01に120課からのばした）。1〜120課＝旅行とあいさつの土台、121〜240課＝くらしの話を広げる、241〜360課＝意見を言い、やさしい物語や記事を読む。
1言語に 単語2,880・文720・文法120項目。ラテン語と古代ギリシア語は、注を見ながら原文のやさしい所が読めるくらい。
課の番号・テーマ・その課の文法は lang/course.json。文法は1項目を3課で学ぶ（1課目：いちばん基本の形、2課目：残りの形、3課目：会話の文の中で使う）。
使い方: python3 -I lang.py next [課の数]  … まだ無い課の番号・テーマ・文法と、近い10課で使った単語を出す
        python3 -I lang.py used fr 語,語,…  … その言語で、もう使った語かどうか（何課か）を答える。全部の重なりは add も確かめる
        python3 -I lang.py add 入力.txt 番号 … 確かめて lang/src/番号.txt に入れる（×があれば何も書かない）
        python3 -I lang.py build            … lang/番号.json と lang/index.json を書き出す
入力は1課分（8言語ぜんぶ）。1行＝「言語|種|…」。言語は fr de es it zh ru la el。1言語につき：
 w が8行：fr|w|語|読み|意味|品詞   読み＝カタカナ、強い所を【】（中国語は「拼音 カタカナ」）。意味は8字まで。品詞＝名男・名女・名中・名・動・形・副・代・前・接・間・数
 p が2行：fr|p|文|読み|訳|ひとこと   そのまま使える短い会話の文（28字まで）。訳は14字まで。ひとこと＝使う場面か語の説明（6〜40字）
 g が1行：fr|g|この課の文法の題（16字まで）|説明1／説明2／説明3   説明は2〜3つ、1つ20〜110字。英語とくらべ、「なぜ・どう使う」を、小学生にも分かる言葉で
 t が2〜6行：fr|t|見出し|形|読み|意味   見出しは6字まで。形は変わる所を [ ] で囲む、[ ] をのぞき12字まで
 c が2行：fr|c|外国語（24字まで）|日本語の説明（34字まで）   ウィジェットの小さなカード
 q が2行：fr|q|問い（24字まで）|正解|まちがい1,まちがい2|理由（40字まで）   正解とまちがいは12字まで。表かカードを見れば解けるもの
正確さ：つづり・アクセント・性・声調は1つずつ見直し、自信のないものはウェブの辞書で確かめる。まちがいの選択肢が、正解にもならないかを見る。
        q は、答えが1つに決まるように主語や意味を書く。同じ言語の2つの p と8つの w は、訳や意味をはっきりちがうものにする（たがいに、まちがい選択肢になるため）。"""
import json, sys, pathlib, re
sys.dont_write_bytecode = True
R = pathlib.Path(__file__).parent / 'lang'; S = R / 'src'; C = json.loads((R / 'course.json').read_text(encoding='utf-8'))
L = dict(fr='フランス語', de='ドイツ語', es='スペイン語', it='イタリア語', zh='中国語', ru='ロシア語', la='ラテン語', el='ギリシャ語')
POS = {'名男', '名女', '名中', '名', '動', '形', '副', '代', '前', '接', '間', '数'}; N = len(C['themes'])
def topic(l, n): return C['gram'][l][(n - 1) // 3] + '（' + ['基本の形', '残りの形', '会話で使う'][(n - 1) % 3] + '）'
def rows(p): return [x.split('|') for x in p.read_text(encoding='utf-8').split('\n') if x.strip()]
def have(): return sorted(int(p.stem) for p in S.glob('*.txt'))
def used(skip=0):
    o = {l: {} for l in L}
    for n in have():
        if n != skip:
            for r in rows(S / f'{n:03}.txt'):
                if r[1] in 'wp': o[r[0]][r[2]] = n
    return o
def check(R_, n):
    e = []; old = used(n); size = dict(w=(8, 8, 6), p=(2, 2, 6), g=(1, 1, 4), t=(2, 6, 6), c=(2, 2, 4), q=(2, 2, 6))
    for i, r in enumerate(R_, 1):
        if len(r) < 2 or r[0] not in L or r[1] not in size: e.append(f'{i}行目: 言語か種 {r[:2]}'); continue
        a, b, k = size[r[1]]; t = f'{i}行目 {"|".join(r)[:40]}: '
        if len(r) != k or not all(x.strip() for x in r): e.append(t + f'欄の数 {len(r)}（{k}）か、空の欄'); continue
        if r[1] in 'wp' and r[2] in old[r[0]]: e.append(t + f'{old[r[0]][r[2]]}課で使った')
        if r[1] in 'wpt' and r[0] != 'zh' and '【' not in r[3] and r[1] != 't': e.append(t + '読みに【】が無い')
        if r[1] == 'w' and (len(r[4]) > 8 or r[5] not in POS): e.append(t + '意味8字・品詞')
        if r[1] == 'p' and (len(r[2]) > 28 or len(r[4]) > 14 or not 6 <= len(r[5]) <= 40): e.append(t + f'文{len(r[2])}・訳{len(r[4])}・ひとこと{len(r[5])}')
        if r[1] == 'g' and (len(r[2]) > 16 or not 2 <= len(r[3].split('／')) <= 3 or any(not 20 <= len(x) <= 110 for x in r[3].split('／'))): e.append(t + f'題{len(r[2])}・説明{[len(x) for x in r[3].split("／")]}')
        if r[1] == 't' and (len(r[2]) > 6 or len(re.sub(r'[\[\]]', '', r[3])) > 12 or r[3].count('[') != r[3].count(']')): e.append(t + '見出し6字・形12字・[ ]')
        if r[1] == 'c' and (len(r[2]) > 24 or len(r[3]) > 34): e.append(t + f'カード {len(r[2])}・{len(r[3])}')
        if r[1] == 'q':
            c = [r[3]] + r[4].split(',')
            if len(r[2]) > 24 or len(c) != 3 or len(set(c)) != 3 or max(map(len, c)) > 12 or len(r[5]) > 40: e.append(t + f'問い{len(r[2])}・選択肢{[len(x) for x in c]}・理由{len(r[5])}')
    for l in L:
        for k, (a, b, _) in size.items():
            m = [r for r in R_ if len(r) > 2 and r[0] == l and r[1] == k]
            if not a <= len(m) <= b: e.append(f'{l} の {k} が {len(m)}（{a}〜{b}）')
            if k in 'wp' and len({r[4] for r in m if len(r) > 4}) != len(m): e.append(f'{l} の {k} に同じ意味')
    return e
def build():
    for n in have():
        d = dict(n=n, k=C['themes'][n - 1], l={})
        for l in L:
            m = lambda k: [r[2:] for r in rows(S / f'{n:03}.txt') if r[0] == l and r[1] == k]; g = m('g')[0]
            d['l'][l] = dict(t=C['gram'][l][(n - 1) // 3], k=g[0], s=g[1].split('／'), tab=m('t'), c=m('c'), q=[[x[0], x[1], x[2].split(','), x[3]] for x in m('q')], w=m('w'), p=m('p'))
        (R / f'{n:03}.json').write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    h = have(); k = 0
    while k + 1 in h: k += 1
    (R / 'index.json').write_text(json.dumps(dict(n=k, goal=N, themes=C['themes'][:k]), ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('○', k, '課まで（目標', N, '課）')
if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'next':
        left = [n for n in range(1, N + 1) if n not in have()][:int(sys.argv[2]) if len(sys.argv) > 2 else 1]
        for n in left:
            print(f'■ {n}課「{C["themes"][n - 1]}」')
            for l in L: print(f'  {l} {L[l]}：{topic(l, n)}')
        if left:
            print('■ 近い10課で使った単語と文（もっと前のものは used で確かめる。同じものは add が×にする）')
            for l, u in used().items(): print(f'  {l}（全部で{len(u)}）：' + '、'.join(w for w, n in u.items() if n > max(have()) - 10))
    elif a == 'used':
        u = used()[sys.argv[2]]
        for w in sys.argv[3].split(','): print(w.strip(), f'→ {u[w.strip()]}課で使った' if w.strip() in u else '→ まだ')
    elif a == 'add':
        n = int(sys.argv[3]); r = rows(pathlib.Path(sys.argv[2])); e = check(r, n)
        if e: print('\n'.join('× ' + x for x in e)); sys.exit(1)
        S.mkdir(exist_ok=True); (S / f'{n:03}.txt').write_text('\n'.join('|'.join(x) for x in r) + '\n', encoding='utf-8'); print('○', n, '課')
    elif a == 'build': build()
