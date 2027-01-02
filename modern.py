"""最近の英文（著名な論者に限る。2027-01-02の依頼）。全文の引用と訳を載せてよいものだけ：アメリカ政府の公の演説（著作権なし）と、CC BY の論文・随筆
使い方: python3 -I modern.py list 日付 … その日の候補（まだ使っていないもの）を、論者ごとに少しずつ出す
        python3 -I modern.py get 印 原文のフォルダ … 原文を <フォルダ>/<印>/text.txt に置き、作者・題・年・許可・出典を出す
入力の id に、この印（fed-123 など）を書く。作者・年・許可・出典は long.py がここから付けるので、作らない
論者の表（WHO と ELIFE）に無い人の文章は使わない。足すときは、ノーベル賞などで広く知られた人だけ、原文のファイルに CC BY と書いてあることを確かめる"""
import sys, re, json, csv, io, zipfile, pathlib, urllib.request, random, html
R = pathlib.Path(__file__).parent; C = pathlib.Path('/tmp/modern-cache'); RAW = 'https://raw.githubusercontent.com/'
WHO = {'Randy Schekman': 'ノーベル生理学・医学賞', 'Ben S. Bernanke': 'ノーベル経済学賞、FRB議長', 'Alan Greenspan': 'FRB議長', 'Janet L. Yellen': 'FRB議長、財務長官', 'Jerome H. Powell': 'FRB議長'}
FIRST = {'Eisenhower': 'Dwight D. Eisenhower', 'Kennedy': 'John F. Kennedy', 'Johnson': 'Lyndon B. Johnson', 'Nixon': 'Richard Nixon', 'Ford': 'Gerald R. Ford', 'Carter': 'Jimmy Carter', 'Reagan': 'Ronald Reagan', 'Clinton': 'Bill Clinton', 'Obama': 'Barack Obama', 'Trump': 'Donald J. Trump', 'Biden': 'Joseph R. Biden, Jr.'}
ELIFE = {'44799': 'Randy Schekman'}  # ノーベル生理学・医学賞
def grab(path):
    f = C / re.sub(r'[^\w.]', '-', path); C.mkdir(exist_ok=True)
    if not f.exists(): f.write_bytes(urllib.request.urlopen(RAW + path, timeout=60).read())
    return f.read_bytes()
def fed():
    z = zipfile.ZipFile(io.BytesIO(grab('NatanMish/fed_speeches/master/fed_speeches_1996_2020.zip'))); csv.field_size_limit(10 ** 9); o = {}
    for i, r in enumerate(csv.DictReader(io.StringIO(z.read('fed_speeches_1996_2020.csv').decode('utf-8', 'replace')))):
        w = next((n for n in WHO if (r['speaker'] or '').endswith(n)), None)
        if w and len(r['text'] or '') > 9000: o[f'fed-{i}'] = dict(au=w, ti=re.sub(r'\s+', ' ', r['title']).strip(), y=int(r['date'][:4]), lic='米国政府の公の講演（著作権なし）', url=r['link'], t=r['text'])
    return o
def talks():
    o = {}
    for k, ti, f in (('inaugural', '“Inaugural Address”', 'inaug'), ('state_union', '“Address to the Congress”', 'union')):
        z = zipfile.ZipFile(io.BytesIO(grab(f'nltk/nltk_data/gh-pages/packages/corpora/{k}.zip')))
        for n in z.namelist():
            m = re.search(r'/(\d{4})-(\w+?)(-\d)?\.txt$', n)
            if not m or int(m[1]) < 1961: continue  # 最近のものに限る
            y = int(m[1]); au = ('George W. Bush' if y >= 2001 else 'George H. W. Bush') if m[2] in ('Bush', 'GWBush') else FIRST.get(m[2])
            if au: o[f'{f}-{m[1]}{m[3] or ""}'] = dict(au=au, ti=ti, y=y, lic='米国大統領の公の演説（著作権なし）', url='https://www.nltk.org/nltk_data/', t=z.read(n).decode('utf-8', 'replace'))
    return o
def elife(i):
    s = grab(f'elifesciences/elife-article-xml/master/articles/elife-{i}-v1.xml').decode('utf-8'); m = re.search(r'creativecommons\.org/licenses/by/([\d.]+)', s); assert m, 'CC BY ではない'
    b = re.search(r'<body>(.*?)</body>', s, re.S)[1]; b = re.sub(r'<(fig|table-wrap|xref[^>]*ref-type="bibr")\b.*?</(fig|table-wrap|xref)>', lambda z: '' if 'bibr' not in z[0][:60] else re.sub('<.*?>', '', z[0]), b, flags=re.S)
    t = html.unescape(re.sub(r'<.*?>', '', re.sub(r'</(p|title)>', '\n\n', b))); ti = re.sub('<.*?>', '', re.search(r'<article-title>(.*?)</article-title>', s, re.S)[1])
    return dict(au=ELIFE[i], ti=f'“{html.unescape(ti)}”', y=int(re.search(r'<pub-date.*?<year>(\d{4})', s, re.S)[1]), lic=f'CC BY {m[1]}', url=f'https://doi.org/10.7554/eLife.{i}', t=t)
def meta(k):
    a = k.split('-')[0]; return elife(k[6:]) if a == 'elife' else (fed() if a == 'fed' else talks())[k]
def used(): return [x['id'] for f in (R / 'lesson').glob('long-2*.json') for x in json.loads(f.read_text(encoding='utf-8'))['items'] if x.get('lic')]
if __name__ == '__main__':
    if sys.argv[1] == 'list':
        done = used(); g = {}; dice = random.Random(sys.argv[2])
        for k, x in {**fed(), **talks()}.items(): g.setdefault(x['au'], []).append((k, x['ti'], x['y']))
        for i, au in ELIFE.items():
            try: z = elife(i); g.setdefault(au, []).append((f'elife-{i}', z['ti'], z['y']))
            except Exception as e: print('取れない', i, e)
        for au, l in g.items():
            l = [z for z in l if z[0] not in done] or l; print(f'■ {au}（{WHO.get(au, "")}） 残り{len(l)}')
            for k, ti, y in sorted(dice.sample(l, min(5, len(l)))): print('  ', k, y, ti)
    if sys.argv[1] == 'get':
        x = meta(sys.argv[2]); d = pathlib.Path(sys.argv[3]) / sys.argv[2]; d.mkdir(parents=True, exist_ok=True); (d / 'text.txt').write_text(x.pop('t'), encoding='utf-8'); print(x, d)
