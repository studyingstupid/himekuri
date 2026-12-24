// 年の表示をタップすると、100年ごとの一覧（スマホでは回転式の選択）から年代を選べる
(function(){
 var yEl=document.getElementById('year'),sl=document.getElementById('slider');
 if(!yEl||!sl||typeof setY!=='function')return;
 var mn=+sl.min,mx=+sl.max,sel=document.createElement('select');
 sel.setAttribute('aria-label','100年ごとに年代を選ぶ');
 var start=Math.ceil(mn/100)*100;
 function lab(y){return y<0?'前'+(-y)+'年':y+'年'}
 for(var y=start;y<=mx;y+=100){var o=document.createElement('option');o.value=y;o.textContent=lab(y);sel.appendChild(o);}
 if(mx%100){var o2=document.createElement('option');o2.value=mx;o2.textContent=lab(mx)+'（現在）';sel.appendChild(o2);}
 yEl.style.position='relative';yEl.style.cursor='pointer';
 sel.style.cssText='position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;font-size:16px';
 yEl.appendChild(sel);
 var hint=document.createElement('span');hint.textContent=' ▾';hint.style.cssText='font-size:13px;color:#6b7280';
 function fix(){if(!yEl.contains(sel))yEl.appendChild(sel);if(!yEl.contains(hint))yEl.appendChild(hint);}
 fix();new MutationObserver(function(){fix()}).observe(yEl,{childList:true});
 function near(){var v=+sl.value,b=null,d=1e9;[].forEach.call(sel.options,function(o){var k=Math.abs(+o.value-v);if(k<d){d=k;b=o.value}});sel.value=b;}
 sel.addEventListener('focus',near);sel.addEventListener('mousedown',near);sel.addEventListener('touchstart',near,{passive:true});
 sel.addEventListener('change',function(){var v=+sel.value;try{setY(typeof yr==='function'?yr(v):v)}catch(e){setY(v)}});
})();
