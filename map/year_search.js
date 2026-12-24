// 検索欄で年を入力するとその年へ移動（例：1789、前221、紀元前221年、BC221）
(function(){
 var q=document.getElementById('q'),box=document.getElementById('sres');
 if(!q||!box||typeof setY!=='function')return;
 function parse(v){v=(v||'').replace(/[０-９]/g,function(c){return String.fromCharCode(c.charCodeAt(0)-65248)}).replace(/\s/g,'');
  var m=v.match(/^(前|紀元前|BC|bc|B\.C\.)?(\d{1,4})年?(ごろ|頃)?$/);if(!m)return null;
  var y=parseInt(m[2],10);return m[1]?-y:y;}
 function label(y){return y<0?'前'+(-y)+'年':y+'年'}
 function go(y){try{setY(typeof yr==='function'?yr(y):y)}catch(e){setY(y)}
  var p=document.getElementById('spanel');if(p)p.classList.remove('open');q.blur();}
 q.addEventListener('input',function(){var y=parse(q.value);if(y===null)return;
  var d=document.createElement('div');d.className='on';d.innerHTML=label(y)+'へ移動<span class="sk">年代</span>';
  d.onclick=function(){go(y)};var none=box.querySelector('.none');if(none)none.remove();
  box.querySelectorAll('div').forEach(function(x){x.classList.remove('on')});box.insertBefore(d,box.firstChild);});
 q.addEventListener('keydown',function(e){if(e.key!=='Enter')return;var y=parse(q.value);if(y===null)return;
  e.preventDefault();e.stopImmediatePropagation();go(y);},true);
 q.setAttribute('placeholder',(q.getAttribute('placeholder')||'キーワード')+'・年（例：1789、前221）');
})();
