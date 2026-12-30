/* גרסת iPhone Duo פתוח: תפריט מגע, תתי-תפריט, ופריסה לשני חלונות משני צדי הקפל. */
(function(){
  var R=document.documentElement, forced=/[?&]duo=1/.test(location.search)||window.DUO_FORCE===true;
  function $(s,r){return (r||document).querySelector(s);}
  function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s));}
  function el(t,a,h){var e=document.createElement(t);Object.keys(a||{}).forEach(function(k){e.setAttribute(k,a[k]);});if(h!=null)e.innerHTML=h;return e;}
  function E(t){return String(t).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');}
  function col(v){return v>=90?'#2e9b6a':(v>=70?'#b9720c':'#d84a3a');}

  /* המסך הפנימי: 951 נק' לרוחב, 669 לאורך (כולל מרווח לסרגלי ספארי) */
  function match(){
    var w=R.clientWidth,h=R.clientHeight,touch=matchMedia('(pointer:coarse)').matches;
    if(!forced&&!touch) return '';
    if(w>=900&&w<=1000&&h<=700&&w>h) return 'l';
    if(w>=640&&w<=710&&h>=700&&h<=1000) return 'p';
    return '';
  }

  var NAV=[['dwmodules','🛰️','מבט על'],['categories','📝','פערים'],['schedule','📅','הדרכות'],['newemployees','🪪','חדשים'],['safetyviews','🔭','תצוגות'],['rating','🏆','דירוג'],['bt','🩺','רפואה'],['events','⚠️','אירועים']];
  var GROUP={categories:'catSideChildren',schedule:'schedSideChildren',newemployees:'neSideChildren',ppeissue:'neSideChildren',ppegaps:'neSideChildren',bt:'btSideChildren'};
  var VIEWS=['vpsum','roles','sectors','managers','divisions','attendance','orgchart','firstaid'];
  function tab(){var p=$('.tabpanel.active');return p?p.id.slice(4):'';}
  function top_(t){return VIEWS.indexOf(t)>=0?'safetyviews':(/^ppe/.test(t)?'newemployees':t);}
  function on(){return R.classList.contains('duo');}
  function go(t){
    closeMore();
    if(t==='safetyviews') t=(typeof lastSafetyView!=='undefined'&&lastSafetyView)||'roles';
    activateTab(t); scrollTo(0,0); soon();
  }

  var nav=el('nav',{id:'duoNav','aria-label':'תפריט ראשי'}), sub=el('div',{id:'duoSub'}), sheet=el('div',{id:'duoSheet',role:'dialog','aria-label':'עוד'}), shade=el('div',{id:'duoShade'});
  nav.innerHTML=NAV.map(function(n){return '<button type="button" data-t="'+n[0]+'"><i>'+n[1]+'</i><span>'+n[2]+'</span></button>';}).join('')+'<button type="button" class="more" data-t="more" aria-haspopup="dialog"><i>☰</i><span>עוד</span></button>';
  nav.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var t=b.dataset.t;if(t==='more'){if(R.classList.contains('duo-more'))closeMore();else openMore();}else go(t);});
  document.body.appendChild(nav);document.body.appendChild(shade);document.body.appendChild(sheet);
  var main=$('main');main.insertBefore(sub,main.firstChild);
  shade.addEventListener('click',closeMore);
  document.addEventListener('keydown',function(e){if(e.key==='Escape')closeMore();});

  function closeMore(){R.classList.remove('duo-more');}
  function openMore(){
    var pl=$('.portal-link'),ams=$('#toggleAMS'),wx=$('#wxCard'),bd=$('#bdayBox .bday-list'),n=($('.bday-n')||{}).textContent;
    sheet.innerHTML=(pl?'<a href="'+E(pl.href)+'" target="_blank" rel="noopener noreferrer"><i>↗</i>פורטל בטיחות אישי</a>':'')+
      '<button type="button" data-a="ams"><i>🏭</i>חטיבת הרכבות AMS<b>'+(ams&&ams.checked?'מוצגת':'מוסתרת')+'</b></button>'+
      '<button type="button" data-a="settings"><i>⚙️</i>הגדרות</button>'+
      (n&&bd&&$(".bday-card",bd)?'<div class="slot"><h4>🎂 חוגגים היום יום הולדת</h4>'+bd.innerHTML+'</div>':'')+
      (wx&&wx.textContent.trim()?'<div class="slot">'+wx.innerHTML+'</div>':'');
    R.classList.add('duo-more');
  }
  sheet.addEventListener('click',function(e){
    var b=e.target.closest('[data-a]');if(!b)return;
    if(b.dataset.a==='settings') go('settings'); else {$('#toggleAMS').click();closeMore();soon();}
  });

  /* תתי-תפריט: כפתורים שמפעילים את פריטי תפריט הצד המקוריים */
  function drawSub(t){
    var src=VIEWS.indexOf(t)>=0?$$('#svGroup .side-children .side-child'):(GROUP[t]?$$('#'+GROUP[t]+' .side-child'):[]);
    if(GROUP[t]==='neSideChildren'&&typeof neSideCounts==='function') neSideCounts();
    if(t==='bt'&&typeof btSideCounts==='function') btSideCounts();
    var html='<div class="ch">'+src.map(function(b,i){
      var l=$('.tab-label',b).cloneNode(true),c=$('.side-cnt',l),ct=c?c.textContent.trim():'';if(c)c.remove();
      return '<button type="button" data-i="'+i+'"'+(b.classList.contains('active')?' class="on" aria-current="true"':'')+'>'+E(l.textContent.trim().replace(/^תצוגה לפי\s+/,''))+(ct?'<small>'+E(ct)+'</small>':'')+'</button>';}).join('')+'</div>';
    if(R.classList.contains('duo-split')) html+='<div class="ac"><button type="button" data-f="mail" aria-label="מייל לכל הנוכחים">✉ נוכחים</button><button type="button" data-f="xl" aria-label="ייצוא לאקסל">📊 אקסל</button>'+($('#catContent .so-btn')?'<button type="button" data-f="so" aria-label="בקרת הדרכות של ממונה בטיחות" title="בקרת הדרכות של ממונה בטיחות">🛡️</button>':'')+'</div>';
    sub.classList.toggle('has',src.length>0);
    if(sub._h===html) return;
    var x=$('.ch',sub),sl=x?x.scrollLeft:0;sub._h=html;sub._src=src;sub.innerHTML=html;$('.ch',sub).scrollLeft=sl;
    var a=$('.ch .on',sub);if(a){var c0=$('.ch',sub).getBoundingClientRect(),r=a.getBoundingClientRect();if(r.left<c0.left||r.right>c0.right)$('.ch',sub).scrollLeft+=r.left-c0.left-(c0.width-r.width)/2;}
  }
  sub.addEventListener('click',function(e){
    var b=e.target.closest('button');if(!b)return;
    if(b.dataset.f==='mail') emailCategoryPresentAll();
    else if(b.dataset.f==='xl') exportCategoryExcel();
    else if(b.dataset.f==='so') soToggle();
    else sub._src[+b.dataset.i].click();
    scrollTo(0,0);soon();
  });

  /* פערי כשירויות: רשימת נושאים + כרטיס אחד פתוח */
  var pick={},query='';
  function nameOf(c){var n=$('.card-head .name',c).cloneNode(true);$$('span,a',n).forEach(function(x){x.remove();});return n.textContent.trim();}
  function split(t){
    var box=$('#catContent'),cards=t==='categories'?$$('.card.kcg2',box).filter(function(c){return c.parentNode===box;}):[];
    var yes=on()&&cards.length>0;R.classList.toggle('duo-split',yes);
    var list=$('#duoList');
    if(!yes){if(list)list.remove();return;}
    if(!list||!box.contains(list)||list._cat!==catActive||list._n!==cards.length){
      if(list)list.remove();if(!list||list._cat!==catActive)query='';
      list=el('div',{id:'duoList'});list._cat=catActive;list._n=cards.length;
      list.innerHTML='<input type="search" placeholder="חיפוש נושא" aria-label="חיפוש נושא"><div class="rows">'+cards.map(function(c,i){
        var v=$$('.kq-n b',c).map(function(b){return parseInt(b.textContent,10)||0;}),pc=v[3];
        return '<button type="button" data-i="'+i+'" style="--c:'+col(pc)+';--v:'+pc+'%"><b>'+E(nameOf(c))+'</b><span class="pc">'+pc+'%</span><span class="br"><i></i></span><span class="ms">'+(v[1]?v[1]+' חסרים':'✓ הושלם')+'</span></button>';}).join('')+'</div><div class="none" hidden>לא נמצא נושא בשם הזה</div>';
      var inp=$('input',list);inp.value=query;inp.addEventListener('input',function(){query=inp.value;filter(list);});
      $('.rows',list).addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var cs=$$('.card.kcg2',box);pick[catActive]=nameOf(cs[+b.dataset.i]);choose(list,cs);var s=$('.duo-sel',box);if(s)s.scrollTop=0;});
      box.insertBefore(list,box.firstChild);filter(list);
    }
    choose(list,cards);
  }
  function filter(list){var q=query.trim().toLowerCase(),n=0;$$('.rows button',list).forEach(function(b){var ok=!q||$('b',b).textContent.toLowerCase().indexOf(q)>=0;b.style.display=ok?'':'none';if(ok)n++;});$('.none',list).hidden=n>0;}
  function choose(list,cards){
    var i=Math.max(0,cards.map(nameOf).indexOf(pick[catActive]));
    cards.forEach(function(c,j){c.classList.toggle('duo-sel',i===j);});
    $$('.rows button',list).forEach(function(b,j){b.classList.toggle('on',i===j);if(i===j)b.setAttribute('aria-current','true');else b.removeAttribute('aria-current');});
  }

  /* מבט על: אחוז עמידה בכל שורה + ארבעה מדדים */
  function overview(){
    $$('#ovCards .ovCard').forEach(function(c){
      if($('.dp',c))return;var m=/עמידה\s*(\d+)%/.exec(c.textContent);if(!m)return;
      c.style.setProperty('--c',col(+m[1]));c.style.setProperty('--v',m[1]+'%');
      var s=$$('span',c)[1];if(s)s.innerHTML=s.innerHTML.replace(/(\s*·\s*עמידה.*)$/,'<i class="dm" style="font-style:normal">$1</i>');
      c.appendChild(el('span',{'class':'dp'},m[1]+'%'));c.appendChild(el('span',{'class':'db'}));
    });
    var w=$('#ovInfoWrap');if(!w)return;var t=$('#duoTiles')||w.appendChild(el('div',{id:'duoTiles'}));
    var all=(AT['הכל']||[]).length,pr=(AT['נוכח']||[]).length,tot=0,mis=0,ev=0;
    Object.keys(MD).forEach(function(d){MD[d].forEach(function(m){tot+=m.total||0;mis+=m.missing||0;});});
    (Array.isArray(EVENTS)?EVENTS:[].concat.apply([],Object.keys(EVENTS).map(function(k){return EVENTS[k];}))).forEach(function(e){if(String(e.date||'').slice(-4)==='2026')ev++;});
    var h='<div><b>'+all+'</b>עובדים</div><div><b>'+pr+'</b>נוכחים</div><div><b>'+(tot?Math.round(100*(tot-mis)/tot):0)+'%</b>עמידה</div><div><b>'+ev+'</b>אירועי 2026</div>';
    if(t._h!==h){t._h=h;t.innerHTML=h;}
  }

  /* טבלאות רחבות נגללות בתוך עצמן */
  function wide(){
    var p=$('.tabpanel.active');if(!p)return;
    $$('table',p).forEach(function(t){var h=t.parentElement;if(h!==p&&t.scrollWidth>h.clientWidth+2&&!h.closest('#catContent.x'))h.classList.add('duo-x');});
  }

  var busy=false,timer;
  function sync(){
    var m=match();R.classList.toggle('duo',!!m);R.classList.toggle('duo-l',m==='l');R.classList.toggle('duo-p',m==='p');
    var q=$('#qSideInput');if(q){if(!q._ph)q._ph=q.placeholder;q.placeholder=m?(m==='l'?'עובד, מנהל…':'חיפוש'):q._ph;}
    var t=tab();split(t);
    if(!m){closeMore();return;}
    var cs=getComputedStyle($('#sidebarNav'));nav.style.background=cs.backgroundImage!=='none'?cs.backgroundImage:cs.backgroundColor;
    $$('button',nav).forEach(function(b){var y=b.dataset.t===top_(t)||(b.dataset.t==='more'&&t==='settings');b.classList.toggle('on',y);if(y)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current');});
    if(GROUP[t]==='catSideChildren'&&!$('#catSideChildren .side-child')) renderCatSubtabs();
    drawSub(t);
    if(t==='categories'){
      R.style.setProperty('--gt',Math.round($('#catContent').getBoundingClientRect().top+scrollY)+'px');
      var g=$('#gpStage>svg');if(g){g.setAttribute('viewBox','390 120 500 420');g.setAttribute('height','420');}
    }
    if(t==='dwmodules')overview();wide();
  }
  function soon(){clearTimeout(timer);timer=setTimeout(run,30);}
  function run(){if(busy)return;busy=true;try{sync();}finally{obs.takeRecords();busy=false;}}
  var obs=new MutationObserver(soon);
  $$('.tabpanel').forEach(function(p){obs.observe(p,{childList:true,subtree:true,attributes:true,attributeFilter:['class','viewBox']});});
  obs.observe($('#statsCards').parentNode,{childList:true});
  addEventListener('resize',soon);addEventListener('orientationchange',soon);
  run();
  /* בונים מחדש כשנכנסים או יוצאים ממצב פתוח, כי העוגה מחושבת לפי רוחב */
  window.duoSync=run;
})();
