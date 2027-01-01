#!/usr/bin/env python3
"""日めくりの1日分を、軽い1枚のHTMLにする。
使い方: python3 -I build.py <day> <eng または -> <config>
入力は JSON か、db_get が保存した1行1JSONのファイル。index.html と d/日付.html を書く。"""
import sys, os, re, json, html
from urllib.parse import quote, unquote
def load(p):
    if p == '-' or not os.path.exists(p): return None
    s = open(p, encoding='utf-8').read()
    try: j = json.loads(s)
    except ValueError: j = next(json.loads(l) for l in s.splitlines() if l.startswith('{') and '"data"' in l)
    return j['data'] if isinstance(j, dict) and isinstance(j.get('data'), dict) else j
E = lambda x: html.escape(str(x if x is not None else ''), quote=True)
def url(u): return u if isinstance(u, str) and re.match(r'https://[^\s"\'<>]+$', u) else ''
def link(u, t): u = url(u); return f'<a href="{E(u)}" rel="noopener">{E(t)}</a>' if u else E(t)
def rich(t, ws=()):  # 用語・年代・作品名・見出し語に色をつける
    m = re.match(r'([^：。、「『（(\s]{2,14})[:：]\s*', t); head = ''
    if m and not t.startswith('http'): head = f'<b class="lb">{E(m[1])}</b>'; t = t[m.end():]
    ws = sorted({w for w in ws if len(w) > 1}, key=len, reverse=True)[:12]
    pat = '|'.join([r'(?P<u>https://[^\s／、。）)]+)', r'(?P<t>『[^』]{1,40}』)', r'(?P<y>(?:紀元)?前?\d{1,4}(?:〜\d{1,4})?(?:年代|年|世紀))'] + (['(?P<w>' + '|'.join(map(re.escape, ws)) + ')'] if ws else []))
    o, i, seen = '', 0, set()
    for m in re.finditer(pat, t):
        o += E(t[i:m.start()]).replace('\n', '<br>'); i = m.end(); k, x = m.lastgroup, m[0]
        if k == 'u': o += f'<a href="{E(x)}" rel="noopener">{E(x)}</a>'
        elif k == 'w': o += E(x) if x in seen else f'<mark>{E(x)}</mark>'; seen.add(x)
        else: o += f'<span class="{k}">{E(x)}</span>'
    return head + o + E(t[i:]).replace('\n', '<br>')
def paras(t, cls='d', ws=()):  # 「／」を段落の切れ目にする
    out, buf, dep = [], '', 0
    t = re.sub(r'(?<=[0-9A-Za-z])／(?=[0-9A-Za-z])|(?<=\))／(?=\()', '\1', str(t or ''))  # 分数の「／」は段落にしない
    for ch in re.sub(r'\n{2,}', '\0', t):
        dep = max(0, dep + (ch in '（(「『') - (ch in '）)」』'))
        if ch == '\0' or (ch == '／' and not dep): out.append(buf); buf = ''; dep = 0
        else: buf += '／' if ch == '\1' else ch
    return ''.join(f'<p class="{cls}">{rich(p.strip(), ws)}</p>' for p in out + [buf] if p.strip())
def linkify(t):
    return ''.join(f'<a href="{E(s)}" rel="noopener">{E(s)}</a>' if i % 2 else E(s).replace('\n', '<br>') for i, s in enumerate(re.split(r'(https://[^\s／、。）)]+)', str(t))))
SAY = ''  # 英文の読み上げは付けない
def photo(p):
    m = re.search(r'commons\.wikimedia\.org/wiki/(File:[^?#]+)', str((p or {}).get('link', '')))
    if not m: return ''
    name = quote(unquote(m.group(1))[5:].replace(' ', '_'))
    cap = ' '.join(x for x in [p.get('caption'), '／'.join(y for y in [p.get('credit'), p.get('license')] if y)] if x)
    return f'<figure><img loading="lazy" decoding="async" alt="{E(p.get("alt"))}" src="https://commons.wikimedia.org/wiki/Special:FilePath/{E(name)}?width=960"><figcaption>{link(p["link"], cap)}</figcaption></figure>'
def quiz(qs):
    return ''  # 問題はウィジェットで解く。ページは深く読む所（2026-12-26の依頼）
    o = ''
    for q in qs or []:
        c = q.get('choices') or []
        if len(c) < 2 or not isinstance(q.get('answer'), int): continue
        o += f'<div class="q" data-a="{q["answer"]}"><p class="qq">{E(q.get("q"))}</p>' + ''.join(f'<button type="button"><b>{"アイウエオ"[i]}</b>{E(x)}</button>' for i, x in enumerate(c[:5])) + f'<p class="ex" hidden>{E(q.get("explain"))}</p></div>'
    return o
def terms(ts, label='用語'):
    ts = [t for t in ts or [] if isinstance(t, dict) and t.get('w')]
    return f'<h4>{E(label)}</h4><dl>' + ''.join(f'<dt>{E(t["w"])}{"（"+E(t["r"])+"）" if t.get("r") else ""}</dt><dd>{E(t.get("m"))}</dd>' for t in ts) + '</dl>' if ts else ''
def sources(ss):
    ss = [s for s in ss or [] if isinstance(s, dict) and url(s.get('url'))]
    return '<p class="s">出典：' + '、'.join(link(s['url'], s.get('label') or s['url']) for s in ss) + '</p>' if ss else ''
def folded(label, body): return f'<details><summary>{E(label)}</summary>{body}</details>' if body else ''
def passage(x):
    if not isinstance(x, dict) or not str(x.get('text') or '').strip(): return ''
    kan = x.get('lang') == '漢文'
    ja = f'<p class="ja">{E(x.get("ja"))}</p>' if x.get('ja') else ''
    return f'<div class="ps"><p class="t{" k" if kan else ""}"{"" if kan else " lang=en"}>{E(x["text"])}</p>' + ('' if kan else SAY) + (ja if kan else folded('和訳を見る', ja)) + (f'<p class="s">{E(x["src"])}</p>' if x.get('src') else '') + '</div>'
ICON = {'英単語':'🔤','英文法':'🧩','イディオム':'💬','語源':'🌱','英詩':'🪶','シェイクスピア':'🎭','英文学の一節':'📖','英文学':'📚','聖書・神話':'🕊️','ギリシア神話':'🏺','日本の文学作品':'📜','和歌':'🌸','百人一首':'🎴','短歌':'🖌️','漢文の名言':'🐉','現代文学':'📕','植物':'🌿','鉱物':'💎','星座':'✨','科学史・医学史':'🔬','理数の読みもの':'🧠','公民':'⚖️','心理学':'💭','言語学':'🗣️','社会学':'👥','哲学':'🦉','名言':'🖋️','美術':'🎨','寺社・城':'🏯','都道府県':'🗾','アメリカの州':'🗽','フランス語':'🥐','ドイツ語':'🏰','スペイン語':'💃','中国語':'🏮','ロシア語':'❄️','ラテン語':'🏛️','古代ギリシア語':'🫒','数学I':'📐','数学A':'🎲','数学II':'📈','数学B':'🔢','数学III':'♾️','数学C':'🧮','化学':'🧪','物理':'🧲','生物':'🧬','地学':'🌋','情報I':'💻','日本史':'🏯','世界史':'🌍','地理':'🧭','音楽史':'🎼','芸術史':'🖼️','仏教':'🪷','イスラーム教':'🕌'}
def ico(n): return ICON.get(n) or ICON.get(re.sub(r'（.*', '', str(n)), '📝')
MAP = {'日本史': 'jhistory', '世界史': 'world', '地理': 'geo', '都道府県': 'geo', '寺社・城': 'geo'}
MAPS = [('🌏 世界史 時代地図', 'map/#world'), ('🏯 日本史 時代地図', 'map/#jhistory'), ('🗾 日本の地理 名所マップ', 'map/#geo'), ('🇬🇧 イギリス地名の由来マップ', 'map/uk.html')]
def maplink(x, base):
    v = MAP.get(x.get('subject'))
    if not v: return ''
    y = re.search(r'(前?)(\d{3,4})年(?!代?前|間)', str(x.get('desc'))) if v != 'geo' else None
    h = f'/{"-" if y[1] else ""}{int(y[2])}' if y else ''
    return f'<p><a class="go" href="{base}map/#{v}{h}">🗺️ 地図で見る{"（" + y[0] + "）" if y else ""}</a></p>'
DATE = r'\d{4}-\d\d-\d\d'
def extra(date):  # extra/日付.json = {"quiz": {"番号": [{q, choices, answer, explain}]}, "rel": {"番号": [{date, n, key, why}]}, "items": [[科目, 見出し], ...]}
    p = f'extra/{date}.json'
    try: j = json.load(open(p, encoding='utf-8')) if re.fullmatch(DATE, date) and os.path.exists(p) else {}
    except ValueError: j = {}
    return j if isinstance(j, dict) else {}
def related(rs, base):
    o = ''
    for y in rs or []:
        if isinstance(y, dict) and re.fullmatch(DATE, str(y.get('date'))) and isinstance(y.get('n'), int) and os.path.exists(f'd/{y["date"]}.html'):
            o += f'<li><a href="{base}d/{y["date"]}.html#item-{y["n"]}">{E(y.get("key"))}</a>：{E(y.get("why"))}</li>'
    return f'<h4>つながり</h4><ul>{o}</ul>' if o else ''
def review(date, base):  # 1・3・7・14・30日前の問題から5問
    import datetime, random
    pool = []
    for g in (1, 3, 7, 14, 30):
        d = (datetime.date.fromisoformat(date) - datetime.timedelta(g)).isoformat(); x = extra(d)
        for n, qs in (x.get('quiz') or {}).items():
            for q in qs[:2]: pool.append((d, n, q))
    random.Random(date).shuffle(pool); names = {}
    o = ''
    for d, n, q in pool[:5]:
        it = (names.setdefault(d, extra(d)).get('items') or []); t = it[int(n)] if str(n).isdigit() and int(n) < len(it) else ['', '']
        o += f'<article><p class="sub">{int(d[5:7])}/{int(d[8:])}の{E(t[0])}</p><h3>{E(t[1])}</h3>{quiz([q])}<p class="s"><a href="{base}d/{d}.html#item-{E(n)}">この日の欄を読み返す</a></p></article>'
    return o
AV = {'フランス語':'fr','ドイツ語':'de','スペイン語':'es','イタリア語':'it','中国語':'zh','ロシア語':'ru','ラテン語':'la','古代ギリシア語':'el'}
def av(s, base, key=''):
    h = 'gram.html#av-' + AV[s] if s in AV else 'video.html#' + quote(str(s)) + ('~' + quote(str(key)[:60]) if key else '')
    return f'<a class="avi" href="{base}{h}">▶ 動画</a>' if s else ''
def item(n, x, ex={}, base=''):
    o = f'<article id="item-{n}"><p class="sub"><i>{ico(x.get("subject"))}</i>{E(x.get("subject"))}{av(x.get("subject"), base, x.get("key"))}</p><h3>{E(x.get("key"))}</h3>' + passage(x.get('passage'))
    if x.get('passage'): o += f'<div class="rd" data-l="{E(ex.get("date"))}/{n}" data-b="{base}"></div>'
    if re.match('数学|化学|物理|生物|地学|情報|公民|心理学|言語学|社会学|哲学|技術と人間|科学史|評価|学習科学|第二言語', str(x.get('subject'))): o += f'<div class="les" data-l="{E(ex.get("date"))}/{n}" data-b="{base}"></div>'
    fg = (ex.get('fig') or {}).get(str(n)) or {}
    if isinstance(fg, dict) and str(fg.get('svg') or '').startswith('<svg'):
        sv = fg['svg'] if 'xmlns=' in fg['svg'][:300] else fg['svg'].replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
        o += f'<figure class="fig"><img alt="{E(fg.get("alt"))}" src="data:image/svg+xml,{quote(sv)}"><figcaption>{E(fg.get("caption"))}</figcaption></figure>'
    o += paras(x.get('desc'), ws=[t.get('w') for t in x.get('terms') or [] if isinstance(t, dict) and isinstance(t.get('w'), str)])
    for p in ([x['photo']] if isinstance(x.get('photo'), dict) else []) + list(x.get('photos') or [])[:2]: o += photo(p)
    f = [y for y in x.get('facts') or [] if isinstance(y, dict) and y.get('t')]
    if f: o += '<dl class="f">' + ''.join(f'<dt>{E(y.get("l"))}</dt><dd>{linkify(y["t"])}</dd>' for y in f) + '</dl>'
    if str(x.get('fig') or '').startswith('<svg'):
        svg = x['fig'] if 'xmlns=' in x['fig'][:400] else x['fig'].replace('<svg', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
        o += f'<figure class="fig"><img alt="{E(x.get("key"))}の図" src="data:image/svg+xml,{quote(svg)}"></figure>'
    if x.get('why'): o += '<h4>なぜそうなる？</h4>' + paras(x['why'] if isinstance(x['why'], str) else '／'.join(map(str, x['why'])))
    o += terms(x.get('terms'), x.get('termsLabel') or '用語')
    sy = x.get('senya') or []
    for y in [sy] if isinstance(sy, dict) else sy:
        o += f'<p class="s">千夜千冊 {link(y.get("url"), str(y.get("no", "")) + str(y.get("title", "")))}（{E(y.get("rel"))}）：{E(y.get("note"))}</p>'
    qs = (ex.get('quiz') or {}).get(str(n))
    o += related((ex.get('rel') or {}).get(str(n)), base)
    o += maplink(x, base)
    return o + '</article>'
def marked(t):  # {{種類:語句}} を色つきに
    return ''.join(f'<p class="t">{re.sub(r"{{(vocab|idiom|expr|quote|number|story|metaphor):(.*?)}}", lambda m: f"<mark class={m[1]}>{m[2]}</mark>", E(p), flags=re.S)}</p>' for p in str(t or '').split('\n\n') if p.strip())
def english(e):
    o = ''
    art = lambda i, sub, h, b: f'<article id="{i}"><p class="sub">{sub}</p><h3>{E(h)}</h3>{b}</article>'
    r = e.get('reading') or {}
    if r.get('paragraphs'):
        b = ''.join(f'<div class="ps"><p class="t" lang="en">{E(p.get("en"))}</p>{SAY}{folded("和訳を見る", "<p class=ja>" + E(p.get("ja")) + "</p>")}</div>' + quiz([p.get('question') or {}]) for p in r['paragraphs'])
        o += art('reading', 'リーディング', r.get('title'), b + terms(r.get('glossary'), '語注') + sources(r.get('sources')))
    s = e.get('speech') or {}
    if s.get('text'):
        o += art('speech', 'スピーチ', s.get('title'), f'<div class="ps" lang="en">{marked(s["text"])}{SAY}</div>' + folded('表現の解説', terms([{'w': n.get('text'), 'm': n.get('note')} for n in s.get('notes') or []], '表現')))
    def listen(l, sub, i):
        a = l.get('audio') or {}; mp3 = url(a.get('mp3'))
        b = paras(l.get('intro')) + (f'<audio controls preload="none" src="{E(mp3)}"></audio>' if mp3 else '')
        b += f'<p class="s">{E(a.get("source"))}　{E(a.get("variety"))}　{E(a.get("level"))}　{link(a.get("episode") or a.get("page"), "配信元のページ")}{"　" + link(l.get("transcript"), "英語の文字起こし（配信元）") if url(l.get("transcript")) else ""}</p>'
        b += quiz(l.get('questions'))
        for t in l.get('timed') or []:
            m = lambda v: f'{int(v)//60}:{int(v)%60:02d}'
            b += f'<h4>{m(t.get("start", 0))}〜{m(t.get("end", 0))}　{E(t.get("label"))}</h4>' + quiz([t.get('question') or {}]) + folded('内容を確かめる', f'<p class="ja">{E(t.get("ja"))}</p>')
        return art(i, sub, l.get('title'), b + terms(l.get('glossary'), '語注') + sources(l.get('sources')))
    l = e.get('listening') or {}
    for k, x in enumerate(l.get('real') or []): o += listen(x, '精聴（本物の音声）', f'real-{k}')
    if l.get('title'): o += listen(l, 'リスニング（ニュース番組）', 'listening')
    w = e.get('writing') or {}
    if w.get('prompt'):
        o += art('writing', 'ライティング', w['prompt'], folded('模範解答を見る', marked(w.get('answer')) + terms([{'w': n.get('text'), 'm': n.get('note')} for n in w.get('notes') or []], '表現')))
    return o
def words(sub, groups): return ''.join(f'<article><p class="sub">{sub}</p><h3>{E(g.get("name"))}</h3>{terms(g.get("items"), "").replace("<h4></h4>", "")}</article>' for g in groups or [])
def page(day, eng, cfg, base, days):
    G = [re.sub(r'（.*?）', '', g) for g in cfg['groups']]; sec = {i: '' for i in range(len(G))}; ex = dict(extra(day['date']), date=day['date'])
    gr = {s['name']: s.get('group', len(G) - 1) for s in cfg['subjects']}
    for n, x in enumerate(day.get('items') or []):
        if x.get('key') != '（準備中）': sec[gr.get(x.get('subject'), len(G) - 1)] += item(n, x, ex, base)
    tabs = [(f'g{i}', G[i], sec[i]) for i in sec if sec[i]]
    if eng: tabs.insert(1, ('eng', '英語', english(eng))); tabs.insert(2, ('voc', '英単語', words('英語の語彙', (eng.get('vocab') or {}).get('groups'))))
    if day.get('goi'): tabs.append(('goi', '国語の語彙', words('国語の語彙', day['goi'].get('groups'))))
    p = day.get('prayer') or {}
    if p.get('text'): tabs.append(('pray', 'お祈り', f'<article><p class="sub">今日のお祈り</p><h3>{E(p.get("title"))}</h3><div class="ps"><p class="t">{E(p["text"])}</p></div><p class="ja">{E(p.get("ja"))}</p><p class="s">{E(p.get("source"))}</p>{paras(p.get("note"))}</article>'))
    s = day.get('senyaDaily') or {}
    if s.get('url'): tabs.append(('senya', '千夜千冊', f'<article><p class="sub">{E(s.get("no"))}</p><h3>{E(s.get("author"))}{E(s.get("title"))}</h3><p class="s">{E(s.get("pub"))}　{link(s["url"], "原文を読む")}</p>{paras(s.get("summary"))}<h4>松岡正剛の評価</h4>{paras(s.get("view"))}</article>'))
    tabs.append(('maps', '地図', ''.join(f'<article><h3><a href="{base}{u}">{t}</a></h3></article>' for t, u in MAPS)))
    rv = ''  # 復習もウィジェットで
    if rv: tabs.insert(1, ('review', '復習', rv))
    d = day['date']; y, m, dd = d.split('-'); import datetime
    wd = '月火水木金土日'[datetime.date.fromisoformat(d).weekday()]
    i = days.index(d); prev = days[i - 1] if i else ''; nxt = days[i + 1] if i + 1 < len(days) else ''
    nav = (f'<a href="{base}d/{prev}.html">前の日</a>' if prev else '') + (f'<a href="{base}d/{nxt}.html">次の日</a>' if nxt else '<!--next-->') + f'<a href="{base}long.html">英文精読</a><a href="{base}gram.html">文法</a><a href="{base}video.html">動画</a><a href="{base}sci.html">理数</a><a href="{base}lang.html">外国語</a><a href="{base}bank.html">社会</a>'
    chips = ''.join(f'<button type="button" class="c{i % 9}" data-g="{k}">{E(t)}</button>' for i, (k, t, b) in enumerate(tabs))
    body = ''.join(f'<section id="{k}" class="c{i % 9}" hidden>{b}</section>' for i, (k, t, b) in enumerate(tabs))
    here = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(here, f), encoding='utf-8').read()
    return f'<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="referrer" content="no-referrer"><meta name="color-scheme" content="light dark"><title>日めくり {int(m)}月{int(dd)}日</title><style>{rd("style.css")}</style></head><body><header><h1>{int(m)}<small>月</small>{int(dd)}<small>日（{wd}）</small></h1><nav>{nav}</nav></header><div id="tabs">{chips}</div><main>{body}</main><script src="{base}lesson.js"></script><script>{rd("app.js")}</script></body></html>'
def main():
    day, eng, cfg = map(load, sys.argv[1:4])
    if not day or not re.fullmatch(r'\d{4}-\d\d-\d\d', day.get('date', '')) or not day.get('items'): sys.exit('day の中身がありません')
    os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('d', exist_ok=True)
    days = sorted({f[:-5] for f in os.listdir('d') if re.fullmatch(r'\d{4}-\d\d-\d\d\.html', f)} | {day['date']})
    open(f'd/{day["date"]}.html', 'w', encoding='utf-8').write(page(day, eng, cfg, '../', days))
    i = days.index(day['date'])
    if i:  # 前の日のページに「次の日」を足す
        p = f'd/{days[i - 1]}.html'; t = open(p, encoding='utf-8').read()
        if '<!--next-->' in t: open(p, 'w', encoding='utf-8').write(t.replace('<!--next-->', f'<a href="../d/{day["date"]}.html">次の日</a>', 1))
    al = {f[6:16]: [y for y in extra(f[6:16]).get('items') or []] for f in sorted(__import__('glob').glob('extra/????-??-??.json'))}  # rest.html（まだの項目）用の全部の一覧
    open('d/all.json', 'w', encoding='utf-8').write(json.dumps(al, ensure_ascii=False, separators=(',', ':')))
    if day['date'] == days[-1]:
        s = page(day, eng, cfg, '', days); open('index.html', 'w', encoding='utf-8').write(s); print(day['date'], len(day['items']), '欄', len(s.encode()), 'バイト')
main()
