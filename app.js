(()=>{const T=document.getElementById('tabs'),S=[...document.querySelectorAll('main>section')];
const show=(k,top)=>{S.forEach(s=>s.hidden=s.id!==k);for(const b of T.children){const on=b.dataset.g===k;b.setAttribute('aria-pressed',on);if(on)T.scrollLeft=b.offsetLeft-16}if(top)scrollTo(0,0)};
const go=()=>{const m=/^#([\w-]+)$/.exec(location.hash),n=m&&document.getElementById(m[1]),s=n&&n.closest('main>section');
if(!s)return false;show(s.id,n===s);if(n!==s){document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));n.classList.add('hit');n.scrollIntoView()}return true};
T.onclick=e=>{const b=e.target.closest('button');if(b)show(b.dataset.g,true)};
if(!go()&&S[0])show(S[0].id);addEventListener('hashchange',go);
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
if(b.classList.contains('say')){const y=speechSynthesis;if(y.speaking){y.cancel();return}const u=new SpeechSynthesisUtterance([...b.parentNode.querySelectorAll('.t')].map(x=>x.textContent).join('\n'));u.lang='en-GB';u.rate=.95;y.speak(u)}
const q=b.closest('.q');if(q&&!q.dataset.done){q.dataset.done=1;const c=[...q.querySelectorAll('button')],a=+q.dataset.a;c[a]&&c[a].classList.add('ok');if(c.indexOf(b)!==a)b.classList.add('ng');q.querySelector('.ex').hidden=false}})})();
