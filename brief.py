"""朝刊ブリーフのくわしいページ（brief.html）の中身を書き出す。使い方: python3 -I brief.py 日付 入力.json
先に python3 -I brief.py plan 日付 で、その日の本7冊の学問分野（28分野が4日で一巡）と、もう紹介した作者・作品が出る
入力 = 項目の配列。ウィジェット「朝刊ブリーフ」の data.json の items と、同じ順・同じ数・同じ k と t にする（番号で、ウィジェットからその項目へ飛ぶため）。
1項目 = {k:欄の名前（KS のどれか）, t:見出し（ウィジェットと同じ）,
 who:作者（必ず書く。本の著者、映画の監督、論者、発表した人や団体など。50字まで）, work:作品（必ず書く。『書名』・映画・論文・展覧会など。70字まで）, when:いつ（刊行・公開・発表の年月日。40字まで）,
 lead:何の話かを1〜2文（40〜160字）,
 bio:[{n:名前（ふりがな）, p:生没年と肩書（40字まで）, t:どんな人か（60〜330字）, u:確かめた https のページ}] を1〜3。作者についてくわしく知りたいという本人の希望（2027-01-02）で、ニュースと文化のほかは必ず書く（手本は brief/2027-01-02.json）。
  生まれと育ち、何を学んだか、仕事の歩み、代表作、人がらが分かる出来事、その人がなぜ今回の作品にたどり着いたかを、やさしい短い文で。secs と同じことは書かない。公の仕事だけで、結婚・病気・信仰などの私生活は書かない。
  大学・出版社の著者紹介や事典を検索して確かめた事実だけ。見つからないときは、分かることだけを書き、経歴は確かめられなかったと書く。調べるのは1人1回の検索でよい,
 secs:[{h:小見出し（18字まで。中身が分かる言い切りか問い）, t:本文（60〜420字。改行で段落）}] を3〜6,
 建築・音楽・美術・彫刻・美術館は、古典と最新を1日おきに交互に出す（本人の希望 2027-01-03「古典的なものと現代で最新のものを交互に」）。どちらの番かは plan が決める。
  古典の番：長く評価されてきた作品。when に年、phil に、その考えが後のだれに受けつがれたか、今の作り手がどう変えたかも1文。
  最新の番：いま活躍する作り手の新しい作品。when に完成・発表・会期の日付。phil に、どの古典から学び、何を変えようとしているかも1文。評価が固まっていないことは、そう書く。宣伝の言葉をそのまま使わない,
 phil:その哲学（100〜420字。改行で段落）。建築・音楽・美術・彫刻・美術館の5つの欄では必ず書く（本人の希望 2027-01-02「その哲学も」。手本は brief/2027-01-02.json のその5件）。作り手が、美・自然・人間・時間・素材・信仰などをどう考え、その考えが形や音のどこに出ているか。影響を受けた思想や宗教、ちがう考えの作り手との対比、批判も。本人の言葉は短く、出どころの確かなものだけ。secs には、作品の形や音、作られ方、見どころ・聴きどころを書き、phil と重ねない。links には、作品の写真や公式の演奏が見られるページ（美術館・財団・公式サイト）を入れる,
 now:{v:ひとことで（40字まで。例「大陸が動くのは正しかった。動くしくみは書きかえられた」）, t:本文（120〜420字。改行で段落）, l:[{n:リンクの名前（24字まで）, u:確かめた https のページ}] を1〜3}。本人の希望（2027-01-02「かつての名著は、もし現代の思想や発見で変わっていたり、現代の思想も別の視点があれば、それも追記で」）。手本は brief/2027-01-02.json。
  知の巨人・名著・名著新書では、ページに「いまはどう見られているか」と出る。その後の発見や研究で、何が確かめられ、何が書きかえられ、何がまだ議論の途中かを、分けて書く。大きく変わっていなければ、無理に変わったことにせず、「いまも支持されている」と書いて、その根拠を書く。古い本を今の考えだけで裁かない。
  論説・新鋭・最新新書・意識とAI・受賞作では「別の見方」と出る。ちがう立場の人が、だれで、どこが、なぜちがうのかを書き、できれば著者の側の答えも。どちらが正しいとは決めない。反対意見が見つからなければ、同じ問いに別の所から近づいた研究を紹介し、直接の反論ではないと断る。
  作品1つにつき「題名か人名＋批判・再評価・criticism・review・近年の研究」の検索を1回して、論文・書評・大学や公的な機関のページで確かめる。だれの意見かを必ず書き、secs にある批判とくり返さない。ほかの欄でも、大事な見直しがあれば書いてよい,
 works:[{a:作者, w:『作品』, y:年, t:どんな作品か（15〜160字）}] その項目に出てくるほかの作者と作品。0〜8,
 links:[{n:リンクの名前（24字まで）, u:開いて確かめた https のページ}] を1〜4}
だれでも見られるページなので、本人の名前・勤め先・研究とのつながり・ドキュメントのリンクは書かない。書き出し先は brief/日付.json と、日付の目次 brief/days.json"""
import datetime, json, re, sys, pathlib
R = pathlib.Path(__file__).parent / 'brief'
KS = ('ニュース', '論説', '文化', 'アングラ', '知の巨人', '新鋭', '名著', '名著新書', '最新新書', '意識とAI', '受賞作', '建築', '音楽', '美術', '彫刻', '美術館')
ART = KS[-5:]
NOW = ('知の巨人', '名著', '名著新書', '論説', '新鋭', '最新新書', '意識とAI', '受賞作')
FS = ('哲学・倫理学', '宗教学・神話学', '日本史', '世界史', '考古学・人類史', '文化人類学・民俗学', '社会学', '政治学・国際関係', '法学', '経済学', '経営学・労働', '心理学・精神医学', '教育学', '言語学', '美術史・建築', '音楽学', '映画・写真・メディア', '地理学・都市', '数学', '物理学', '化学・材料', '生物学・進化', '生態学・環境', '地学・気象', '天文学・宇宙', '医学・公衆衛生', '情報科学・AI・統計', '農学・食・技術史')
def plan(d):
    """28分野を、離れた分野どうしが並ぶ順にして、1日7つずつ使う。4日たつと、同じ分野が別の欄に当たる"""
    o = datetime.date.fromisoformat(d).toordinal(); q = [FS[i * 5 % 28] for i in range(28)]
    b, s = q[o % 4 * 7:][:7], o // 4 % 7; b = b[s:] + b[:s]
    for k, f in zip(('名著',) * 2 + ('名著新書',) * 2 + ('最新新書',) * 3, b): print(k, '＝', f)
    print('芸術の5つの欄の、今日の番（古典と最新を1日おきに交互。守る。地域と時代は目安で、合うものが無ければ近いもの）：')
    E, A = ('古代・中世', '16〜18世紀', '19世紀', '20世紀前半', '20世紀後半（1980年ごろまで）'), ('日本', 'アジア（日本以外）', 'ヨーロッパ', 'イスラム圏・アフリカ', '南北アメリカ・オセアニア')
    o = datetime.date.fromisoformat(d).toordinal()
    for g, k in enumerate(ART):
        c, a = (o + g) // 2, A[(o // 2 + o // 10 + 2 * g) % 5]
        if (o + g) % 2: print(k, '＝ 最新（', '直近1年に開館・改装した館か、いま開かれている展覧会' if k == '美術館' else '直近1年に完成・発表・初演・公開されたもの。無ければ直近3年', '）／', a)
        else: print(k, '＝ 古典（', '長く続く館か、時代を作った館' if k == '美術館' else E[c % 5], '）／', a)
    print('もう紹介した作者と作品（選ばない）：')
    for p in sorted(R.glob('????-??-??.json')):
        for x in json.loads(p.read_text(encoding='utf-8'))['items']:
            if x['k'] not in ('ニュース', '文化') and p.stem != d: print(' ', x['k'], x['who'], x['work'])
def check(x):
    e = []; n = lambda f: len(str(x.get(f) or ''))
    if x.get('k') not in KS: e.append('k')
    if not 1 <= n('t') <= 16: e.append('t は16字まで')
    if not 1 <= n('who') <= 50: e.append('who（作者。50字まで）')
    if not 1 <= n('work') <= 70: e.append('work（作品。70字まで）')
    if n('when') > 40: e.append('when は40字まで')
    if not 40 <= n('lead') <= 160: e.append(f"lead は40〜160字（いま{n('lead')}）")
    s = x.get('secs') or []
    if not 3 <= len(s) <= 6: e.append('secs は3〜6')
    e += [f"secs「{z.get('h')}」 {len(z.get('h', ''))}字・{len(z.get('t', ''))}字" for z in s if not 1 <= len(z.get('h', '')) <= 18 or not 60 <= len(z.get('t', '')) <= 420]
    b = x.get('bio') or []
    if len(b) > 3 or not b and x.get('k') not in ('ニュース', '文化'): e.append('bio（作者の紹介）は1〜3')
    e += [f"bio「{z.get('n')}」 {len(z.get('p', ''))}字・{len(z.get('t', ''))}字" for z in b if not z.get('n') or not 1 <= len(z.get('p', '')) <= 40 or not 60 <= len(z.get('t', '')) <= 330 or not str(z.get('u')).startswith('https://')]
    p = len(x.get('phil') or '')
    if p and not 100 <= p <= 420 or not p and x.get('k') in ART: e.append(f'phil（その哲学）は100〜420字（いま{p}）')
    o = x.get('now') or {}
    if o or x.get('k') in NOW:
        v, t, m = len(o.get('v') or ''), len(o.get('t') or ''), o.get('l') or []
        if not 1 <= v <= 40 or not 120 <= t <= 420 or not 1 <= len(m) <= 3 or any(not z.get('n') or len(z['n']) > 24 or not str(z.get('u')).startswith('https://') for z in m): e.append(f'now（いまの見方・別の見方）v {v}字・t {t}字・l {len(m)}')
    w = x.get('works') or []
    if len(w) > 8: e.append('works は8まで')
    e += [f"works「{z.get('w')}」" for z in w if not z.get('a') or not z.get('w') or not 15 <= len(z.get('t', '')) <= 160]
    l = x.get('links') or []
    if not 1 <= len(l) <= 4 or any(not z.get('n') or len(z['n']) > 24 or not str(z.get('u')).startswith('https://') for z in l): e.append('links')
    if 'docs.google.com' in json.dumps(x): e.append('ドキュメントのリンクは書かない')
    return e
if __name__ == '__main__':
    if sys.argv[1] == 'plan': sys.exit(plan(sys.argv[2]))
    d, new = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')); bad = 0
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', d): sys.exit('日付は YYYY-MM-DD')
    for i, x in enumerate(new):
        e = check(x); bad += bool(e); print('×' if e else '○', i, x.get('t'), *e)
    if bad or not new: sys.exit(1)
    R.mkdir(exist_ok=True)
    (R / f'{d}.json').write_text(json.dumps({'date': d, 'items': new}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (R / 'days.json').write_text(json.dumps(sorted((f.stem for f in R.glob('????-??-??.json')), reverse=True)), encoding='utf-8')
    print('書き出し', d, len(new), '件')
