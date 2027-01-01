// 手順を追った解説。card.html（数学カード）と、日めくりの理系の項目（lesson/items-日付.json）で使う
const E=(t,c,x)=>{const n=document.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;return n};
// 式の {上/下} を分数にする
function fm(x){const n=E('div','fm');for(const t of x.split(/(\{[^{}\/]+\/[^{}\/]+\})/)){const g=/^\{(.+)\/(.+)\}$/.exec(t);if(g){const f=E('span','fr');f.append(E('span','',g[1]),E('span','',g[2]));n.append(f)}else n.append(t)}return n}
const pic=(v,alt)=>{const f=E('figure','fig'),i=E('img');i.src='data:image/svg+xml,'+encodeURIComponent(v);i.alt=alt||'';f.append(i);return f};
const paras=(b,x)=>{for(const p of String(x).split('\n'))b.append(E('p','',p))};
// 手順を追った解説（lesson/番号.json）。1手ずつ開く
// まず覚える（公式・言葉）と、例題（1つ目は開いたまま、2つ目は考えてから開く）
function keys(l,box){if(!l.keys||!l.keys.length)return;box.append(E('h4','','まず覚える'));const g=E('div','ks');for(const x of l.keys){const a=E('div','k1');a.append(E('span','kk',x.k),fm(x.f),E('p','kt',x.t.replace(/\n/g,'')));if(x.m)a.append(E('p','',x.m));g.append(a)}box.append(g)}
function exs(l,box){if(!l.ex||!l.ex.length)return;box.append(E('h4','','例題を解く'));l.ex.forEach((x,i)=>{const a=E('section','ex'),q=E('p','exq');q.append(E('b','','例題'+(i+1)),x.q);a.append(q);const w=i?E('details'):E('div');if(i)w.append(E('summary','','解き方を見る'));const o=E('ol');for(const s of x.s){const y=E('li');paras(y,s.p);if(s.m)y.append(fm(s.m));o.append(y)}const r=E('p','exa');r.append(E('b','','答え'),x.a);w.append(o,r);a.append(w);box.append(a)})}
function lesson(l,box){keys(l,box);box.append(E('h4','',l.c?'手順を追って解く':l.keys?'解説':'順を追って分かる'));const g=E('div','goal');g.append(E('b','','ねらい：'),l.goal);box.append(g);
if(l.words&&l.words.length){const d=E('details'),w=E('dl');d.append(E('summary','','ことばと記号の意味'));for(const x of l.words)w.append(E('dt','',x.w),E('dd','',x.m));d.append(w);box.append(d)}
const st=l.steps.map((x,i)=>{const s=E('section','step'),h=E('h5');if(l.keys)h.append(x.h);else h.append(E('i','',i+1),x.h);s.append(h);if(x.svg)s.append(pic(x.svg,x.alt));paras(s,x.p);if(x.m)s.append(fm(x.m));s.hidden=!l.keys&&i>0;box.append(s);return s});
if(l.keys){exs(l,box);const m=E('p'),a=E('a','go',(l.sub||'理系')+'の公式をもっと学ぶ');a.href=(box.dataset.b||'')+'sci.html#'+encodeURIComponent(l.sub||'');m.append(a);box.append(m);return}
const nx=E('button','nx'),al=E('button','al','全部いっぺんに見る'),end=E('div');let n=1;end.hidden=true;nx.type=al.type='button';
const lab=()=>{nx.textContent='次の手順へ（'+n+'／'+st.length+'）';if(n>=st.length){nx.hidden=al.hidden=true;end.hidden=false}};
nx.onclick=()=>{const s=st[n++];s.hidden=false;lab();s.scrollIntoView({behavior:'smooth',block:'start'})};al.onclick=()=>{st.forEach(s=>s.hidden=false);n=st.length;lab()};lab();box.append(nx,al,end);exs(l,box)}

// 「かくして覚える」：右下のボタン。かくせる所（HK）があるページにだけ出る。中身は pad.js（押したときだけ読みこむ）
const PADJS=new URL('pad.js?v='+Math.floor(Date.now()/3e5),document.currentScript.src).href,HK='.tb>div>b,.gt>button>b,.rw>.ex,.pr>div>.ex,.big>.fm,.k1>.fm,a.li>span,dl:not(.f)>dt,.wd,.hk'.split(',').map(x=>'main '+x).join(',');
addEventListener('DOMContentLoaded',()=>{const M=document.querySelector('main');if(!M)return;const c=E('style','',`#pdb{position:fixed;right:12px;bottom:max(14px,env(safe-area-inset-bottom));z-index:40;min-height:46px;padding:0 18px;border:0;border-radius:23px;background:#1d4f91;color:#fff;font-size:15px;font-weight:700;box-shadow:0 2px 10px #0004}#pdb[hidden]{display:none}`);document.head.append(c);const b=E('button','','✎ かくして覚える');b.id='pdb';b.type='button';b.hidden=true;document.body.append(b);let t=0;const look=()=>{b.hidden=![...document.querySelectorAll(HK)].some(e=>e.getClientRects().length)},soon=()=>{clearTimeout(t);t=setTimeout(look,150)};
b.onclick=()=>{if(window.openPad)return openPad();b.disabled=true;const s=E('script');s.src=PADJS;s.onload=()=>{b.disabled=false;openPad()};s.onerror=()=>{b.disabled=false;b.textContent='もう一度押してください'};document.head.append(s)};new MutationObserver(soon).observe(M,{childList:true,subtree:true});document.addEventListener('click',soon);addEventListener('hashchange',soon);look()});
// 読み上げ。声が無い言語（ラテン語・古代ギリシア語など）ではボタンを出さない
const speak=(x,lang)=>{const b=E('button','sp','▶ 聞く');b.type='button';if(!('speechSynthesis'in window)||!lang)return null;b.onclick=()=>{speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(x.replace(/\n/g,' '));u.lang=lang;u.rate=.88;const v=speechSynthesis.getVoices().find(z=>z.lang.replace('_','-')===lang);if(v)u.voice=v;speechSynthesis.speak(u)};return b};
// 深掘り：どこの場面の話か、だれへの答えか、を順番に。q は原文の引用、ja はその訳
function deep(l,box){if(!l||!l.length)return;box.append(E('h4','','深掘り'));l.forEach((x,i)=>{const s=E('section','step'),h=E('h5');h.append(E('i','',i+1),x.h);s.append(h);if(x.t)paras(s,x.t);if(x.q){const b=E('blockquote','dq');for(const y of x.q.split(' / '))b.append(E('p','',y));if(x.ja)b.append(E('p','jq',x.ja));s.append(b)}box.append(s)})}
// 長文を一文ずつ読む解説（lesson/read-日付.json、lesson/read-番号.json）
function reading(l,box){deep(l.deep,box);box.append(E('h4','','一文ずつ読む'));if(l.intro){const g=E('div','goal');g.append(E('b','','場面：'),l.intro);box.append(g)}
const all=E('button','al','訳と読み方をまとめて開く');all.type='button';box.append(all);const ds=[];
l.parts.forEach((x,i)=>{const s=E('section','step rd1'),p=E('p','rt',x.t);s.append(p);const d=E('details');d.append(E('summary','','訳と読み方'),E('p','rj',x.ja));if(x.n)paras(d,x.n);s.append(d);ds.push(d);box.append(s)});
all.onclick=()=>{const o=ds.some(d=>!d.open);ds.forEach(d=>d.open=o);all.textContent=o?'まとめて閉じる':'訳と読み方をまとめて開く'};
if(l.point&&l.point.length){box.append(E('h4','','ここがポイント'));const u=E('ul','pt');for(const x of l.point)u.append(E('li','',x));box.append(u)}
if(l.words&&l.words.length){const d=E('details'),w=E('dl');d.append(E('summary','','語句（'+l.words.length+'）'));for(const x of l.words)w.append(E('dt','',x.w),E('dd','',x.m));d.append(w);box.append(d)}
}
// 日めくりのページ：<div class="les" data-l="日付/番号"> に解説を入れる。あとから解説が足されても、開いたときに出る
addEventListener('DOMContentLoaded',()=>{const D={},R={};document.querySelectorAll('.rd[data-l]').forEach(b=>{const[d,n]=b.dataset.l.split('/');if(!/^\d{4}-\d\d-\d\d$/.test(d))return;(R[d]=R[d]||fetch(b.dataset.b+'lesson/read-'+d+'.json').then(r=>r.ok?r.json():{}).catch(()=>({}))).then(j=>{const l=j[n];if(!l||!Array.isArray(l.parts)||!l.parts.length)return;reading(l,b);const a=b.closest('article'),ds=[...a.children].filter(x=>x.matches('p.d')||x.matches('h4')&&x.nextElementSibling&&x.nextElementSibling.matches('p.d'));if(ds.length){const t=E('details');t.append(E('summary','','もとの説明を読む'),...ds);b.append(t)}if(location.hash==='#'+a.id)a.scrollIntoView()})});document.querySelectorAll('.les[data-l]').forEach(b=>{const[d,n]=b.dataset.l.split('/');if(!/^\d{4}-\d\d-\d\d$/.test(d))return;
(D[d]=D[d]||fetch(b.dataset.b+'lesson/items-'+d+'.json').then(r=>r.ok?r.json():{}).catch(()=>({}))).then(j=>{const l=j[n];if(!l||!Array.isArray(l.steps))return;lesson(l,b);const a0=b.closest('article'),ds=[...a0.children].filter(x=>x.matches('p.d')||x.matches('h4')&&x.nextElementSibling&&x.nextElementSibling.matches('p.d'));if(ds.length){const t=E('details');t.append(E('summary','','もとの説明を読む'),...ds);b.append(t)}if(l.steps.some(x=>x.svg)){const a=b.closest('article');a.querySelectorAll(':scope>figure.fig').forEach(f=>f.remove())}
if(location.hash==='#'+b.closest('article').id)b.closest('article').scrollIntoView()})})});

// 「理解した」のチェック。このブラウザの中（localStorage の done1）に {印: 日付} で残す。印＝日めくり d/日付/番号、理数の必修 s/id、文法 g/言語-日付、英文精読 l/日付-番号、英作 e/日付-番号、単語 w/言語の番号/語、歴史 h/年|出来事、地理 q/問い、人と作品 b/人+作品、写真 p/名前、カード c/番号
// 鍵（key.html で入れる）があれば、リポジトリの done.json にも保存する。ウィジェットと毎朝の作業はそれを読む。まだ送っていない分は dq に {印: 1か0}
const dones=()=>{try{const j=JSON.parse(localStorage.getItem('done1'));return j&&typeof j==='object'?j:{}}catch(e){return {}}};
const setDone=(id,on)=>{const j=dones();if(on)j[id]=new Date(Date.now()+9*36e5).toISOString().slice(0,10);else delete j[id];try{localStorage.setItem('done1',JSON.stringify(j));const q=ls('dq')||{};q[id]=on?1:0;localStorage.setItem('dq',JSON.stringify(q));later();return true}catch(e){return false}};
const ls=k=>{try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},lp=(k,v)=>{try{v==null?localStorage.removeItem(k):localStorage.setItem(k,JSON.stringify(v))}catch(e){}};
const API='https://api.github.com/repos/studyingstupid/himekuri/contents/done.json';let busy=null,tm=0;
// done.json を読み、まだ送っていない分を重ねて書く。ほかの作業と重なったら読み直してやり直す
const sync=(bye)=>busy||(busy=(async()=>{const k=ls('ghk');if(!k)return 'no';const H={Authorization:'Bearer '+k,Accept:'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'};
for(let n=0;n<3;n++){const r=await fetch(API+'?ref=main',{headers:H,cache:'no-store'});if(r.status===401){lp('ghe','bad');return 'bad'}if(!r.ok&&r.status!==404)return 'net';let j={},sha;if(r.ok){const x=await r.json();sha=x.sha;try{j=JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(x.content.replace(/\s/g,'')),c=>c.charCodeAt(0))))||{}}catch(e){return 'net'}}
const q=ls('dq')||{},me=dones(),d=new Date(Date.now()+9*36e5).toISOString().slice(0,10);let ch=false;for(const i in q){if(q[i]&&!j[i]){j[i]=me[i]||d;ch=true}else if(!q[i]&&j[i]){delete j[i];ch=true}}
if(ch){const b=new TextEncoder().encode('{\n'+Object.keys(j).map(i=>JSON.stringify(i)+':'+JSON.stringify(j[i])).join(',\n')+'\n}\n');let s='';for(const c of b)s+=String.fromCharCode(c);const who={name:'studyingstupid',email:'studyingstupid@users.noreply.github.com'};
const w=await fetch(API,{method:'PUT',headers:H,keepalive:b.length<40000,body:JSON.stringify({message:'理解した',content:btoa(s),sha,branch:'main',committer:who,author:who})});if(w.status===409||w.status===422){await new Promise(z=>setTimeout(z,800));continue}if(w.status===401||w.status===403||w.status===404){lp('ghe','write');return 'write'}if(!w.ok)return 'net';lp('ght',Date.now())}
const now=ls('dq')||{};for(const i in q)if(now[i]===q[i])delete now[i];for(const i in now){if(now[i])j[i]=d;else delete j[i]}lp('dq',now);lp('done1',j);lp('ghe',null);lp('ghr',Date.now());dispatchEvent(new Event('synced'));return 'ok'}return 'net'})().catch(()=>'net').finally(()=>{busy=null}));
// ページの作り直しが続きすぎないよう、送るのは6分に1回まで
const later=()=>{clearTimeout(tm);if(ls('ghk'))tm=setTimeout(()=>sync(),Math.max(4000,(ls('ght')||0)+36e4-Date.now()))};
addEventListener('visibilitychange',()=>{if(document.visibilityState==='hidden'&&ls('ghk')&&Object.keys(ls('dq')||{}).length&&Date.now()-(ls('ght')||0)>12e4)sync()});
if(ls('ghk')){if(Object.keys(ls('dq')||{}).length)later();else if(Date.now()-(ls('ghr')||0)>6e5)sync()}
// 歴史・地理・政経・単語・文法・理数の必修は、間違えた問題だけをウィジェットが覚えて復習に出すので、チェックを付けない
const tick=(id,f)=>{if(/^[hqkwgs]\//.test(id))return document.createDocumentFragment();const l=E('label','ck'),i=E('input'),s=E('span','','理解した');i.type='checkbox';i.checked=!!dones()[id];i.onchange=()=>{if(!setDone(id,i.checked)){i.checked=!i.checked;s.textContent='保存できませんでした。Safariのプライベートブラウズを切ってください';return}if(f)f(i.checked)};l.append(i,s);return l};
// 一覧：チェック済みは下にたたむ。rows=[[要素,印]]
const fold=(box,rows)=>{const j=dones(),on=rows.filter(r=>j[r[1]]);box.append(...rows.filter(r=>!j[r[1]]).map(r=>r[0]));if(on.length){const d=E('details','dl');d.append(E('summary','','理解した（'+on.length+'）'),...on.map(r=>r[0]));box.append(d)}};
addEventListener('DOMContentLoaded',()=>{const nav=document.querySelector('header nav'),base=/\/d\/[^/]*$/.test(location.pathname)?'../':'';if(nav&&!/(rest|key)\.html$/.test(location.pathname)){const a=E('a','','まだの項目');a.href=base+'rest.html';nav.append(a)}
const l0=document.querySelector('article[id^=item-] [data-l]'),day=(/\/d\/(\d{4}-\d\d-\d\d)\.html$/.exec(location.pathname)||[])[1]||(l0?l0.dataset.l.split('/')[0]:'');if(!/^\d{4}-/.test(day))return;const A=[...document.querySelectorAll('article[id^=item-]')];
const count=()=>{for(const b of document.querySelectorAll('#tabs button')){const s=document.getElementById(b.dataset.g),n=s?s.querySelectorAll('article[id^=item-]'):[];if(!n.length)continue;let c=b.querySelector('.n');if(!c){c=E('span','n');b.append(c)}const k=[...n].filter(x=>!x.classList.contains('dn')).length;c.textContent=k||'✓'}};
for(const a of A){const id='d/'+day+'/'+a.id.slice(5),h=a.querySelector('h3');a.append(tick(id,on=>{a.classList.toggle('dn',on);a.classList.remove('op');count();a.scrollIntoView()}));if(dones()[id]){a.classList.add('dn');if(location.hash==='#'+a.id)a.classList.add('op')}if(h)h.addEventListener('click',()=>{if(a.classList.contains('dn'))a.classList.toggle('op')})}
addEventListener('hashchange',()=>{const a=document.getElementById(location.hash.slice(1));if(a&&a.classList.contains('dn'))a.classList.add('op')});count()});
