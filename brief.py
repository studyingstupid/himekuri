"""朝刊ブリーフのくわしいページ（brief.html）の中身を書き出す。使い方: python3 -I brief.py 日付 入力.json
入力 = 項目の配列。ウィジェット「朝刊ブリーフ」の data.json の items と、同じ順・同じ数・同じ k と t にする（番号で、ウィジェットからその項目へ飛ぶため）。
1項目 = {k:欄の名前（KS のどれか）, t:見出し（ウィジェットと同じ）,
 who:作者（必ず書く。本の著者、映画の監督、論者、発表した人や団体など。50字まで）, work:作品（必ず書く。『書名』・映画・論文・展覧会など。70字まで）, when:いつ（刊行・公開・発表の年月日。40字まで）,
 lead:何の話かを1〜2文（40〜160字）,
 secs:[{h:小見出し（18字まで。中身が分かる言い切りか問い）, t:本文（60〜420字。改行で段落）}] を3〜6,
 works:[{a:作者, w:『作品』, y:年, t:どんな作品か（15〜160字）}] その項目に出てくるほかの作者と作品。0〜8,
 links:[{n:リンクの名前（24字まで）, u:開いて確かめた https のページ}] を1〜4}
だれでも見られるページなので、本人の名前・勤め先・研究とのつながり・ドキュメントのリンクは書かない。書き出し先は brief/日付.json と、日付の目次 brief/days.json"""
import json, re, sys, pathlib
R = pathlib.Path(__file__).parent / 'brief'
KS = ('ニュース', '論説', '文化', 'アングラ', '知の巨人', '新鋭', '名著新書', '最新新書', '意識とAI', '受賞作')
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
    w = x.get('works') or []
    if len(w) > 8: e.append('works は8まで')
    e += [f"works「{z.get('w')}」" for z in w if not z.get('a') or not z.get('w') or not 15 <= len(z.get('t', '')) <= 160]
    l = x.get('links') or []
    if not 1 <= len(l) <= 4 or any(not z.get('n') or len(z['n']) > 24 or not str(z.get('u')).startswith('https://') for z in l): e.append('links')
    if 'docs.google.com' in json.dumps(x): e.append('ドキュメントのリンクは書かない')
    return e
if __name__ == '__main__':
    d, new = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')); bad = 0
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', d): sys.exit('日付は YYYY-MM-DD')
    for i, x in enumerate(new):
        e = check(x); bad += bool(e); print('×' if e else '○', i, x.get('t'), *e)
    if bad or not new: sys.exit(1)
    R.mkdir(exist_ok=True)
    (R / f'{d}.json').write_text(json.dumps({'date': d, 'items': new}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    (R / 'days.json').write_text(json.dumps(sorted((f.stem for f in R.glob('????-??-??.json')), reverse=True)), encoding='utf-8')
    print('書き出し', d, len(new), '件')
