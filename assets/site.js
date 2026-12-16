/* ResonAnza: language (EN in the HTML, PT in data-pt), theme, mobile menu, conversion events.
   No cookies. localStorage only holds the visitor's own language and theme choice. */
(function(){
 var d=document,root=d.documentElement;

 /* ---- Language ---- */
 var enTitle=d.title,descEl=d.querySelector('meta[name=description]');
 var enDesc=descEl?descEl.content:'';
 var ptTitle=root.getAttribute('data-pt-title')||enTitle,ptDesc=root.getAttribute('data-pt-desc')||enDesc;
 function setLang(l){
  root.lang=l==='pt'?'pt-BR':'en';root.dataset.lang=l;
  d.querySelectorAll('[data-pt]').forEach(function(e){if(e.dataset.en===undefined)e.dataset.en=e.innerHTML;e.innerHTML=l==='pt'?e.dataset.pt:e.dataset.en;});
  d.querySelectorAll('[data-pt-alt]').forEach(function(e){if(e.dataset.enAlt===undefined)e.dataset.enAlt=e.alt;e.alt=l==='pt'?e.dataset.ptAlt:e.dataset.enAlt;});
  d.querySelectorAll('[data-pt-src]').forEach(function(e){if(e.dataset.enSrc===undefined)e.dataset.enSrc=e.getAttribute('src');e.setAttribute('src',l==='pt'?e.dataset.ptSrc:e.dataset.enSrc);});
  d.querySelectorAll('[data-pt-aria]').forEach(function(e){if(e.dataset.enAria===undefined)e.dataset.enAria=e.getAttribute('aria-label');e.setAttribute('aria-label',l==='pt'?e.dataset.ptAria:e.dataset.enAria);});
  d.title=l==='pt'?ptTitle:enTitle;if(descEl)descEl.content=l==='pt'?ptDesc:enDesc;
  var b=d.getElementById('lang');
  if(b){b.querySelector('.l-en').className='l-en '+(l==='en'?'on':'off');b.querySelector('.l-pt').className='l-pt '+(l==='pt'?'on':'off');}
  setMail(l);
 }

 /* ---- Contact: mailto links with a neutral template (no personal data is pre-filled) ---- */
 var TO='contato@resonanza.com.br';
 var MAIL={
  demo:{en:['Request a demonstration','Organisation:\nField, basin or area of interest:\nWhat would you like to see:\n'],
        pt:['Solicitação de demonstração','Organização:\nCampo, bacia ou área de interesse:\nO que gostaria de ver:\n']},
  tech:{en:['Request a technical assessment','Organisation:\nField, basin or area of interest:\nQuestion to be assessed:\n'],
        pt:['Solicitação de avaliação técnica','Organização:\nCampo, bacia ou área de interesse:\nPergunta a ser avaliada:\n']},
  prop:{en:['Request a commercial proposal','Organisation:\nField, basin or area of interest:\nDeliverable of interest (screening report, map, well sheet, technical note, historical hydrochemistry report, Açu top model):\nDesired timeframe:\n'],
        pt:['Solicitação de proposta comercial','Organização:\nCampo, bacia ou área de interesse:\nEntrega de interesse (relatório de triagem, mapa, ficha por poço, nota técnica, laudo hidroquímico histórico, modelo do topo do Açu):\nPrazo desejado:\n']},
  sci:{en:['Scientific partnership','Institution or group:\nResearch line:\nProposed collaboration (independent validation, joint dataset, joint submission):\n'],
        pt:['Parceria científica','Instituição ou grupo:\nLinha de pesquisa:\nColaboração proposta (validação independente, base conjunta, submissão conjunta):\n']},
  gen:{en:['Contact via website',''],pt:['Contato pelo site','']}
 };
 function setMail(l){
  d.querySelectorAll('[data-mail]').forEach(function(a){
   var m=MAIL[a.getAttribute('data-mail')];if(!m)return;var v=m[l]||m.en;
   a.href='mailto:'+TO+'?subject='+encodeURIComponent(v[0])+(v[1]?'&body='+encodeURIComponent(v[1]):'');
  });
 }

 /* ---- Conversion events ----
    rzTrack() only emits a browser event ("rz:event") and, if a tag manager or analytics script is later
    added to the page, pushes to window.dataLayer. Nothing is sent anywhere by default. */
 window.rzTrack=function(name,params){
  params=params||{};params.page=location.pathname;params.lang=root.dataset.lang||'en';
  try{(window.dataLayer=window.dataLayer||[]).push({event:name,rz:params});}catch(e){}
  try{d.dispatchEvent(new CustomEvent('rz:event',{detail:{name:name,params:params}}));}catch(e){}
 };
 d.addEventListener('click',function(ev){
  var a=ev.target.closest?ev.target.closest('[data-evt]'):null;
  if(a)window.rzTrack(a.getAttribute('data-evt'),{target:a.getAttribute('data-mail')||a.getAttribute('href')||''});
 });

 /* ---- Theme ---- */
 var tb=d.getElementById('theme');
 if(tb)tb.addEventListener('click',function(){
  var dark=root.dataset.theme!=='light';
  root.dataset.theme=dark?'light':'dark';try{localStorage.setItem('rz-theme',root.dataset.theme)}catch(e){}});

 /* ---- Language switch ---- */
 var lb=d.getElementById('lang');
 if(lb)lb.addEventListener('click',function(){var l=root.dataset.lang==='pt'?'en':'pt';setLang(l);try{localStorage.setItem('rz-lang',l)}catch(e){};window.rzTrack('lang_switch',{to:l});});

 /* ---- Mobile menu: close after choosing a link or pressing Escape ---- */
 var mm=d.getElementById('menu');
 if(mm){
  mm.addEventListener('click',function(e){if(e.target.closest('a'))mm.open=false;});
  d.addEventListener('keydown',function(e){if(e.key==='Escape'&&mm.open){mm.open=false;mm.querySelector('summary').focus();}});
 }

 setLang(root.dataset.lang==='pt'?'pt':'en');
})();
