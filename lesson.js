// 手順を追った解説。card.html（数学カード）と、日めくりの理系の項目（lesson/items-日付.json）で使う
const E=(t,c,x)=>{const n=document.createElement(t);if(c)n.className=c;if(x!=null)n.textContent=x;return n};
// 式の {上/下} を分数にする
function fm(x){const n=E('div','fm');for(const t of x.split(/(\{[^{}\/]+\/[^{}\/]+\})/)){const g=/^\{(.+)\/(.+)\}$/.exec(t);if(g){const f=E('span','fr');f.append(E('span','',g[1]),E('span','',g[2]));n.append(f)}else n.append(t)}return n}
const pic=(v,alt)=>{const f=E('figure','fig'),i=E('img');i.src='data:image/svg+xml,'+encodeURIComponent(v);i.alt=alt||'';f.append(i);return f};
const paras=(b,x)=>{for(const p of String(x).split('\n'))b.append(E('p','',p))};
// 手順を追った解説（lesson/番号.json）。1手ずつ開く
function lesson(l,box){box.append(E('h4','',l.c?'手順を追って解く':'順を追って分かる'));const g=E('div','goal');g.append(E('b','','ねらい：'),l.goal);box.append(g);
if(l.words&&l.words.length){const d=E('details'),w=E('dl');d.append(E('summary','','ことばと記号の意味'));for(const x of l.words)w.append(E('dt','',x.w),E('dd','',x.m));d.append(w);box.append(d)}
const st=l.steps.map((x,i)=>{const s=E('section','step'),h=E('h5');h.append(E('i','',i+1),x.h);s.append(h);if(x.svg)s.append(pic(x.svg,x.alt));paras(s,x.p);if(x.m)s.append(fm(x.m));s.hidden=i>0;box.append(s);return s});
const nx=E('button','nx'),al=E('button','al','全部いっぺんに見る'),end=E('div');let n=1;end.hidden=true;nx.type=al.type='button';
if(l.try){end.append(E('h4','','もう1問'),E('p','qq',l.try.q));const d=E('details');d.append(E('summary','','答えと考え方'),E('p','',l.try.a),E('p','',l.try.how));end.append(d)}
const lab=()=>{nx.textContent='次の手順へ（'+n+'／'+st.length+'）';if(n>=st.length){nx.hidden=al.hidden=true;end.hidden=false}};
nx.onclick=()=>{const s=st[n++];s.hidden=false;lab();s.scrollIntoView({behavior:'smooth',block:'start'})};al.onclick=()=>{st.forEach(s=>s.hidden=false);n=st.length;lab()};lab();box.append(nx,al,end)}

// 日めくりのページ：<div class="les" data-l="日付/番号"> に解説を入れる。あとから解説が足されても、開いたときに出る
addEventListener('DOMContentLoaded',()=>{const D={};document.querySelectorAll('.les[data-l]').forEach(b=>{const[d,n]=b.dataset.l.split('/');if(!/^\d{4}-\d\d-\d\d$/.test(d))return;
(D[d]=D[d]||fetch(b.dataset.b+'lesson/items-'+d+'.json').then(r=>r.ok?r.json():{}).catch(()=>({}))).then(j=>{const l=j[n];if(!l||!Array.isArray(l.steps))return;lesson(l,b);const a0=b.closest('article'),ds=[...a0.children].filter(x=>x.matches('p.d')||x.matches('h4')&&x.nextElementSibling&&x.nextElementSibling.matches('p.d'));if(ds.length){const t=E('details');t.append(E('summary','','もとの説明を読む'),...ds);b.append(t)}if(l.steps.some(x=>x.svg)){const a=b.closest('article');a.querySelectorAll(':scope>figure.fig').forEach(f=>f.remove())}
if(location.hash==='#'+b.closest('article').id)b.closest('article').scrollIntoView()})})});
