// Only allowlisted page names and source categories leave the page. No input values.
(() => {
  'use strict';
  const page = document.currentScript?.dataset.page;
  const origin = location.origin;
  const isDemo = location.pathname.startsWith('/demos/');
  const hosts = ['https://prinny2.github.io','https://resonanza.com.br','https://www.resonanza.com.br'];
  const privacy = () => navigator.globalPrivacyControl || [navigator.doNotTrack,window.doNotTrack,navigator.msDoNotTrack].includes('1');
  const key = 'vf-demo-opt-out';
  if (!hosts.includes(origin) || !page || window.top !== window.self || navigator.webdriver ||
    !window.crypto?.randomUUID || !window.fetch || privacy() || /bot\b|crawler|spider|preview|headless|lighthouse|prerender|slurp|facebookexternalhit|whatsapp|skypeuripreview|discordbot|slackbot|safelinks|proofpoint|barracuda|mimecast|urlscan/i.test(navigator.userAgent) ||
    /(?:^|[?&])(?:test|preview|prerender)(?:[=&]|$)/i.test(location.search)) return;
  let off = false;
  try { off = localStorage.getItem(key) === '1'; } catch {}
  const params = new URLSearchParams(location.search);
  const sources = 'linkedin github email search instagram facebook whatsapp youtube x reddit chatgpt other-ai portfolio resonanza form post qr resume other direct'.split(' ');
  function channel(){
    const tag = (params.get('utm_source') || '').toLowerCase();
    if (sources.includes(tag)) return tag;
    const code = /^#ref=([A-Z2-9]{12})$/.exec(location.hash)?.[1];
    if (code && isDemo) return code;
    if (!document.referrer) return 'direct';
    const u = new URL(document.referrer);
    if (u.origin === origin) {
      try {
        const last = JSON.parse(sessionStorage.getItem('vf-entry'));
        if (last && Date.now()-last.time < 1800000 && sources.includes(last.source)) return last.source;
      } catch {}
      return origin===hosts[0]?'portfolio':'resonanza';
    }
    const host = u.hostname;
    const categories = {linkedin:'linkedin.com lnkd.in',github:'github.com',search:'google.com google.com.br bing.com duckduckgo.com yahoo.com ecosia.org',email:'mail.google.com outlook.live.com outlook.office.com',instagram:'instagram.com',facebook:'facebook.com fb.com',whatsapp:'whatsapp.com wa.me',youtube:'youtube.com youtu.be',x:'x.com t.co twitter.com',reddit:'reddit.com',chatgpt:'chatgpt.com chat.openai.com','other-ai':'claude.ai perplexity.ai gemini.google.com',portfolio:'prinny2.github.io',resonanza:'resonanza.com.br'};
    for (const [name,domains] of Object.entries(categories)) {
      if (domains.split(' ').some(d=>host===d || host.endsWith('.'+d))) return name;
    }
    return 'other';
  }
  let source;
  const id=crypto.randomUUID();
  let viewed=false,used=false,timer;
  function remember(){
    try {
      if(off) sessionStorage.removeItem('vf-entry');
      else {
        source=channel();
        if(sources.includes(source)) sessionStorage.setItem('vf-entry', JSON.stringify({source,time:Date.now()}));
      }
    }catch{}
  }
  const active=()=>!off && !privacy() && !document.prerendering && document.visibilityState==='visible';
  function send(event){
    if(!active() || !source) return;
    fetch('https://vf-radar-br-a7c3.azurewebsites.net/api/traffic',{method:'POST',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer',keepalive:true,headers:{'Content-Type':'text/plain'},body:JSON.stringify({page,source,event,id})}).catch(()=>{});
  }
  function view(){ if(active() && !viewed){viewed=true;send('view');} }
  function schedule(){clearTimeout(timer);if(!viewed && active()) timer=setTimeout(view,5000);}
  if (isDemo) {
    document.addEventListener('vf-count',e=>{
      if(e.detail==='view')view();
      if(e.detail==='interact' && !used && active()){view(); used=true;send('interact');}
    });
    document.addEventListener('vf-preference',e=>{off=e.detail;remember()});
  } else {
    const bar=document.createElement('div'), label=document.createElement('span'), button=document.createElement('button');
    bar.id='vf-usage';
    bar.style.cssText='display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:6px 16px;padding:10px 5%;font:13px/1.5 system-ui;color:#d8e8e2;background:#11362f';
    button.type='button';
    button.style.cssText='border:0;cursor:pointer;font:inherit;min-height:36px;text-decoration:underline;background:transparent;color:#89f3c9';
    bar.append(label,button);
    document.body.append(bar);
    function refresh(){
      const pt=document.documentElement.lang.startsWith('pt');
      label.textContent=off?(pt?'Contagem desativada.':'Counting disabled.'):(pt?'Contamos visualizações e origem por categoria, sem cookies.':'We count page views and referral categories without cookies.');
      button.textContent=off?(pt?'Ativar contagem':'Enable counting'):(pt?'Desativar':'Opt out');
      schedule();
    }
    button.onclick=()=>{
      off=!off;
      try { if(off)localStorage.setItem(key,'1');else localStorage.removeItem(key); }catch{}
      remember();refresh();
    };
    new MutationObserver(refresh).observe(document.documentElement,{attributes:true,attributeFilter:['lang']});
    document.addEventListener('visibilitychange',schedule);
    document.addEventListener('prerenderingchange',schedule);
    window.addEventListener('storage',e=>{if(e.key===key||e.key===null){off=e.newValue==='1';remember();refresh();}});
    refresh();
  }
  remember();
})();
