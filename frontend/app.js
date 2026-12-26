
// Frontend :3000, backend :8000. Served by nginx, /api proxies to backend
// (same origin, no CORS pain on AWS). Served as plain files, falls back to
// the same host on port 8000.
const API = window.NIVA_API || (location.port === '3000' && location.protocol.startsWith('http')
  ? '/api' : `http://${location.hostname}:8000`);
let demo = false, selected = null, docs = [], signupMode = false;
let token = localStorage.getItem('niva_token') || sessionStorage.getItem('niva_token') || '';
let user = JSON.parse(localStorage.getItem('niva_user') || sessionStorage.getItem('niva_user') || 'null');
const $ = s => document.querySelector(s);
const TITLES = {'landing':'Niva — Ask your documents, get proof','how':'How it works — Niva',
 'keys-page':'Bring your key — Niva','login':'Login — Niva','app':'App — Niva',
 'keys':'API keys — Niva','reset':'Reset password — Niva'};
function show(name){
  document.body.dataset.view=name;
  document.querySelectorAll('.view').forEach(v=>v.classList.toggle('active', v.id==='view-'+name));
  document.title = TITLES[name] || TITLES.landing;
  document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('active', a.dataset.route===name));
  window.scrollTo(0,0);
}
function route(){
  const hash = location.hash || '#/';
  const [path, query] = hash.slice(2).split('?');
  const params = new URLSearchParams(query || '');
  if(params.get('token')){ setSession(params.get('token'), null); history.replaceState(null,'','#/app'); }
  const map = {'':'landing','features':'landing','demo':'app','how':'how','bring-your-key':'keys-page',
    'login':'login','app':'app','api-keys':'keys','reset':'reset'};
  const view = map[path] ?? 'landing';
  show(view);
  // body starts as data-view="landing" in HTML, so track real landing visits
  // in-session: only those arm a fresh random login panel.
  if(view==='login') loginPanelArrive(lpFromLanding);
  lpFromLanding = view==='landing';
  if(path==='features') document.getElementById('features')?.scrollIntoView({behavior:'smooth'});
  if(path==='demo'){ demo=true; }
  if(view==='app') enterApp(demo && !token);
  if(view==='keys'){ loadKeys(); }
  if(view==='reset') sessionStorage.setItem('niva_reset_token', params.get('token')||'');
}
window.addEventListener('hashchange', route);
document.querySelectorAll('[data-go]').forEach(el=>el.onclick=()=>location.hash=el.dataset.go);
document.querySelectorAll('[data-demo],[data-demo-link]').forEach(el=>el.onclick=e=>{e.preventDefault();demo=true;location.hash='#/app';route();});
$('#try-demo').onclick=()=>{demo=true;location.hash='#/app';route();};
$('#theme').onclick=()=>{document.body.classList.toggle('dark');
  localStorage.setItem('niva_theme',document.body.classList.contains('dark')?'dark':'light');};
if(localStorage.getItem('niva_theme')==='dark') document.body.classList.add('dark');
// localhost landing: subtle cursor glow (landing only), ticker, hero demo loop
const glow=$('#glow');
if(glow&&matchMedia('(pointer:fine)').matches){
  addEventListener('pointermove',e=>{
    if(document.body.dataset.view!=='landing') return;
    if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    glow.style.left=e.clientX+'px'; glow.style.top=e.clientY+'px';
  },{passive:true});
}
const tickerEl=$('#ticker'); if(tickerEl) tickerEl.innerHTML+=tickerEl.innerHTML;
const demoSamples=[
  ['Notice period kitna hai?','Notice period <b>30 din</b> ka hai \u2014 either party ko written notice dena hoga. <span class="cite">[1]</span>'],
  ['Rent kab badhega?','Rent har saal <b>5%</b> badhega, agreement ki anniversary par. <span class="cite">[1]</span>'],
  ['What is the pet policy?','<b>Not found in your documents.</b> Is agreement me pet policy ka koi clause nahi hai.']];
const demoQ=$('#demo-q'),demoA=$('#demo-a');
if(demoQ&&demoA&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
  let demoI=0;
  setInterval(()=>{ if(document.body.dataset.view!=='landing') return;
    demoI=(demoI+1)%demoSamples.length;
    demoQ.textContent=demoSamples[demoI][0]; demoA.innerHTML=demoSamples[demoI][1]; },4200);
}
// Login right side: six panels, but NO auto-rotation and no sequence. The
// panel shown stays put for the whole login visit; a fresh arrival from the
// landing page picks a random one of the six (never the one just shown, so
// the change is visible). Remembered in localStorage.
const lpSlides=[...document.querySelectorAll('.lp-slide')];
const lpDots=document.querySelector('.lp-dots');
let lpStored=null;
try{
  const raw=localStorage.getItem('niva_login_panel');
  const n=raw===null?NaN:parseInt(raw,10);
  if(Number.isInteger(n)&&n>=0&&n<lpSlides.length) lpStored=n;
}catch(e){}
let lpI=lpStored??0;
function lpRender(){
  lpSlides.forEach((s,i)=>{ s.classList.toggle('is-active',i===lpI);
    s.setAttribute('aria-hidden',i===lpI?'false':'true'); });
  if(lpDots) [...lpDots.children].forEach((d,i)=>
    d.setAttribute('aria-current',i===lpI?'true':'false'));
}
function lpPersist(){
  lpStored=lpI;
  try{ localStorage.setItem('niva_login_panel',String(lpI)); }catch(e){}
}
let lpFromLanding=false;
function loginPanelArrive(fromLanding){
  if(!lpSlides.length) return;
  if(fromLanding){
    // fresh arrival from landing: random panel, different from the last one
    if(lpStored===null||lpSlides.length<2){
      lpI=Math.floor(Math.random()*lpSlides.length);
    }else{
      let next=lpStored;
      while(next===lpStored) next=Math.floor(Math.random()*lpSlides.length);
      lpI=next;
    }
    lpPersist();
  }else if(lpStored===null){
    lpPersist(); // direct login visit: remember what was shown
  }
  lpRender();
}
if(lpSlides.length&&lpDots){
  lpSlides.forEach(()=>lpDots.appendChild(document.createElement('span')));
  lpRender();
}
const io=new IntersectionObserver(es=>es.forEach(e=>e.isIntersecting&&e.target.classList.add('in')),{threshold:.12});
document.querySelectorAll('.reveal').forEach(el=>io.observe(el));

async function api(path, opts={}, timeoutMs=20000){
  const ctrl=new AbortController(); const t=setTimeout(()=>ctrl.abort(),timeoutMs);
  try{
    const r=await fetch(API+path,{...opts,signal:ctrl.signal,
      headers:{...(opts.headers||{}),...(token?{Authorization:'Bearer '+token}:{})}});
    const data=await r.json().catch(()=>({}));
    if(r.status===401 && token){ setSession('',''); }
    if(!r.ok) throw new Error(data.detail||'Something went wrong. Try again.');
    return data;
  }catch(e){
    if(e.name==='AbortError') throw new Error('The server took too long. Check it is running, then retry.');
    if(e instanceof TypeError) throw new Error('Cannot reach the Niva server. Check it is running, then retry.');
    throw e;
  }finally{ clearTimeout(t); }
}
function setSession(t,u,keep=true){
  token=t||''; if(u!==null) user=u;
  const store=keep?localStorage:sessionStorage, other=keep?sessionStorage:localStorage;
  other.removeItem('niva_token'); other.removeItem('niva_user');
  if(token){ store.setItem('niva_token',token); demo=false; }
  else{ localStorage.removeItem('niva_token'); localStorage.removeItem('niva_user');
    sessionStorage.removeItem('niva_token'); sessionStorage.removeItem('niva_user'); user=null; }
  if(user) store.setItem('niva_user',JSON.stringify(user));
renderAuth();
}
function renderAuth(){
  const chip=$('#user-chip');
  chip.hidden=!user; chip.textContent=user?(user.name||user.email||'Guest'):'';
  $('#nav-login').hidden=!!user; $('#nav-logout').hidden=!user;
}
$('#nav-logout').onclick=async()=>{
  try{ await api('/auth/logout',{method:'POST'}); }catch(e){}
  setSession('',''); demo=false; location.hash='#/'; route();
};
// ---- auth ----
$('#show-password').onclick=()=>{
  const p=$('#password'); const showIt=p.type==='password';
  p.type=showIt?'text':'password'; $('#show-password').textContent=showIt?'Hide':'Show';
  $('#show-password').setAttribute('aria-label',showIt?'Hide password':'Show password');
};
$('#toggle-auth').onclick=()=>{
  signupMode=!signupMode;
  $('#auth-title').textContent=signupMode?'Create your account':'Welcome back';
  $('#auth-mode-note').textContent=signupMode?'Your private documents, answered with proof.':'Pick up your documents and cited answers where you left them.';
  $('#login-email').textContent=signupMode?'Create account':'Sign in';
  $('#switch-note').textContent=signupMode?'Already have an account?':'New to Niva?';
  $('#toggle-auth').textContent=signupMode?'Sign in':'Create a free account';
  $('#name-wrap').hidden=!signupMode;
  $('#forgot').hidden=signupMode;
  $('#password').autocomplete=signupMode?'new-password':'current-password';
  $('#password').placeholder=signupMode?'At least 8 characters':'Your password';
  $('#login-error').textContent='';
};
$('#login-email').onclick=async()=>{
  const email=$('#email').value.trim(), password=$('#password').value;
  const err=$('#login-error'); err.textContent='';
  if(!email||!password){ err.textContent='Enter your email and password.'; return; }
  if(signupMode&&password.length<8){ err.textContent='Password must be at least 8 characters.'; return; }
  const btn=$('#login-email'); btn.disabled=true; btn.textContent='Please wait…';
  try{
    const data=await api(signupMode?'/auth/signup':'/auth/login',{method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({email,password,name:$('#name').value.trim()||undefined})});
    setSession(data.token,data.user,$('#keep-signed').checked); demo=false; location.hash='#/app'; route();
  }catch(e){ err.textContent=e.message; }
  finally{ btn.disabled=false; btn.textContent=signupMode?'Create account':'Sign in'; }
};
$('#forgot').onclick=async()=>{
  const email=$('#email').value.trim(); const err=$('#login-error');
  if(!email){ err.textContent='Enter your email first, then tap Forgot password.'; return; }
  try{ const d=await api('/auth/password-reset',{method:'POST',
    headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});
    err.textContent=d.message;
  }catch(e){ err.textContent=e.message; }
};
$('#reset-submit').onclick=async()=>{
  const err=$('#reset-error');
  try{ await api('/auth/password-reset/confirm',{method:'POST',
    headers:{'Content-Type':'application/json'},
    body:JSON.stringify({token:sessionStorage.getItem('niva_reset_token')||'',
      password:$('#reset-password').value})});
    location.hash='#/login'; route();
  }catch(e){ err.textContent=e.message; }
};
$('#guest').onclick=async()=>{
  try{ const d=await api('/auth/guest',{method:'POST'});
    setSession(d.token,d.user); demo=false; location.hash='#/app'; route();
  }catch(e){ $('#login-error').textContent=e.message; }
};
document.querySelectorAll('[data-oauth]').forEach(b=>b.onclick=async()=>{
  // Real OAuth redirect when configured; honest message when not. No fake entry.
  try{
    const r=await fetch(API+'/auth/oauth/'+b.dataset.oauth+'/start',{redirect:'manual'});
    if(r.status===503){ const d=await r.json().catch(()=>({}));
      $('#login-error').textContent=d.detail||'This login is not configured yet.'; return; }
    location.href=API+'/auth/oauth/'+b.dataset.oauth+'/start';
  }catch(e){ $('#login-error').textContent='Cannot reach the Niva server. Try again.'; }
});
// ---- documents ----
function renderDocs(){
  const box=$('#docs'); box.innerHTML='';
  if(!docs.length){ box.innerHTML='<p class="note">No documents yet. Upload a PDF to begin.</p>'; }
  docs.forEach(d=>{
    const wrap=document.createElement('div'); wrap.className='doc-wrap';
    const b=document.createElement('button');
    b.className='doc'+(selected===String(d.id)?' selected':'');
    b.innerHTML='<strong></strong><small></small>';
    b.querySelector('strong').textContent=d.spoken_name||d.title||('Document '+d.id);
    b.querySelector('small').textContent=`${d.title||''} · ${d.pages||'?'} pages · ${d.status||'ready'}`;
    b.onclick=()=>{selected=String(d.id);$('#use-doc').checked=true;renderDocs();};
    wrap.appendChild(b);
    if(!demo){
      const del=document.createElement('button'); del.className='ghost small'; del.textContent='Delete';
      del.setAttribute('aria-label','Delete '+(d.title||'document'));
      del.onclick=async()=>{ if(!confirm('Delete this document permanently?')) return;
        try{ await api('/documents/'+d.id,{method:'DELETE'});
          if(selected===String(d.id)) selected=null; loadDocs();
        }catch(e){ $('#upload-note').textContent=e.message; } };
      const dl=document.createElement('button'); dl.className='ghost small'; dl.textContent='Download';
      dl.onclick=async()=>{ try{
          const r=await fetch(API+'/documents/'+d.id+'/download',
            {headers:{Authorization:'Bearer '+token}});
          if(!r.ok) throw new Error('Download failed.');
          const url=URL.createObjectURL(await r.blob());
          const a=document.createElement('a'); a.href=url; a.download=d.title||'document.pdf'; a.click();
          URL.revokeObjectURL(url);
        }catch(e){ $('#upload-note').textContent=e.message; } };
      wrap.append(del,dl);
    }
    box.appendChild(wrap);
  });
  $('#use-doc').disabled=!selected;
  if(!selected) $('#use-doc').checked=false;
}
async function loadDocs(q=''){
  $('#docs').innerHTML='<p class="note">Loading documents…</p>';
  try{
    const data=demo?await api('/demo/documents'+(q?'?q='+encodeURIComponent(q):''))
                   :await api('/documents'+(q?'?q='+encodeURIComponent(q):''));
    docs=data.documents||[];
    if(q&&!docs.length){ $('#docs').innerHTML='<p class="note">No documents match that search.</p>'; return; }
    if(!selected&&docs[0]) selected=String(docs[0].id);
    renderDocs();
  }catch(e){
    $('#docs').innerHTML=''; const p=document.createElement('p'); p.className='error';
    p.textContent=e.message+' ';
    const retry=document.createElement('button'); retry.textContent='Retry'; retry.className='ghost small';
    retry.onclick=()=>loadDocs(q); p.appendChild(retry); $('#docs').appendChild(p);
  }
}
let searchTimer;
$('#search').addEventListener('input',e=>{
  clearTimeout(searchTimer);
  searchTimer=setTimeout(()=>loadDocs(e.target.value.trim()),300);
});
async function loadHistory(){
  const box=$('#history');
  if(demo||!token){ box.innerHTML='<p class="note">Demo chat is not saved.</p>'; return; }
  try{ const d=await api('/history');
    const mine=(d.messages||[]).filter(m=>m.role==='user').slice(-8).reverse();
    box.innerHTML=mine.length?'':'<p class="note">No questions yet.</p>';
    mine.forEach(m=>{ const p=document.createElement('p'); p.className='history-item';
      p.textContent=m.content; box.appendChild(p); });
  }catch(e){ box.innerHTML='<p class="note">History unavailable.</p>'; }
}
async function enterApp(isDemo){
  demo=!!isDemo;
  $('#mode-badge').textContent=demo?'Demo — saves nothing':(user?(user.name||user.email||'Guest'):'My documents');
  $('#upload').disabled=demo;
  $('#upload-label').classList.toggle('disabled',demo);
  $('#upload-note').textContent=demo?'Demo saves nothing. Login or continue as guest to upload your own PDF.':'';
  await loadDocs(); loadHistory();
}
$('#upload').addEventListener('change',async e=>{
  const file=e.target.files[0]; if(!file) return;
  const note=$('#upload-note');
  if(demo){ note.textContent='Demo saves nothing. Login or continue as guest to upload.'; return; }
  if(!token){ note.textContent='Login or continue as guest first.'; location.hash='#/login'; return; }
  if(file.size>25*1024*1024){ note.textContent='File is too large. Limit is 25 MB.'; return; }
  const fd=new FormData(); fd.append('file',file);
  fd.append('spoken_name',$('#spoken-name').value.trim());
  note.textContent='Uploading and reading pages…';
  try{ const doc=await api('/documents',{method:'POST',body:fd},60000);
    selected=String(doc.id); note.textContent='Ready: '+(doc.spoken_name||doc.title);
    await loadDocs(); addMsg('Uploaded '+(doc.title||file.name)+'. Ask about it.','bot');
  }catch(err){ note.textContent=err.message; }
  e.target.value='';
});
// ---- chat + proof ----
function addMsg(text,who,citations=[]){
  const div=document.createElement('div'); div.className='msg '+(who==='me'?'me':'bot');
  div.textContent=text;
  citations.forEach((c,i)=>{
    const chip=document.createElement('button'); chip.className='chip';
    chip.textContent=c.marker||(i+1);
    chip.setAttribute('aria-label','Open proof, page '+(c.page||'?'));
    chip.onclick=()=>openProof(c);
    div.append(' ',chip);
  });
  $('#messages').appendChild(div); $('#messages').scrollTop=1e9;
  return div;
}
async function openProof(c){
  $('#view-app').classList.add('proof-open');
  const box=$('#proof'); box.innerHTML='';
  const head=document.createElement('p');
  head.innerHTML='<strong>Page '+(c.page||'?')+'</strong>'+(c.line_start?` · lines ${c.line_start}–${c.line_end}`:'');
  const quote=document.createElement('blockquote'); quote.textContent='“'+(c.quote||'')+'”';
  box.append(head,quote);
  if(demo){ const n=document.createElement('p'); n.className='note';
    n.textContent='Demo document — upload your own PDF to see the rendered page with highlight.';
    box.appendChild(n); return; }
  const img=document.createElement('img'); img.className='proof-img';
  img.alt='Document page '+(c.page||'')+' with the proving line highlighted';
  box.appendChild(img);
  try{
    const r=await fetch(API+`/documents/${c.document_id}/page/${c.page}?quote=`+encodeURIComponent(c.quote||''),
      {headers:{Authorization:'Bearer '+token}});
    if(!r.ok) throw new Error('proof');
    img.src=URL.createObjectURL(await r.blob());
  }catch(e){ img.remove();
    const n=document.createElement('p'); n.className='note';
    n.textContent='Page image unavailable; the quoted line above is the proof.'; box.appendChild(n); }
}
async function ask(){
  const q=$('#question').value.trim(); const err=$('#ask-error'); err.textContent='';
  if(!q){ err.textContent='Type a question first.'; return; }
  const useDoc=$('#use-doc').checked&&selected;
  if($('#use-doc').checked&&!selected){ err.textContent='Select a document first, or turn off “Use selected document”.'; return; }
  if(demo&&!useDoc){ err.textContent='Demo answers from sample documents. Login for normal chat.'; return; }
  addMsg(q,'me'); $('#question').value=''; $('#question').style.height='auto'; document.querySelector('.greeting')?.remove();
  const btn=$('#ask'); btn.disabled=true; btn.textContent='…';
  const pending=addMsg('Reading the document…','bot');
  try{
    const data=await api('/ask',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({question:q,document_id:useDoc?selected:null,demo,
        provider:$('#provider').value||undefined})},90000);
    pending.remove();
    addMsg(data.answer||'No answer returned.','bot',data.citations||[]);
    loadHistory();
  }catch(e){ pending.remove(); err.textContent=e.message;
    const retry=addMsg(e.message,'bot');
    const b=document.createElement('button'); b.className='ghost small'; b.textContent='Retry';
    b.onclick=()=>{retry.remove();$('#question').value=q;ask();}; retry.append(' ',b);
  }finally{ btn.disabled=false; btn.textContent='↑'; }
}
$('#ask').onclick=ask;
const qBox=$('#question');
qBox.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();ask();}});
qBox.addEventListener('input',()=>{qBox.style.height='auto';qBox.style.height=Math.min(qBox.scrollHeight,160)+'px';});
// ---- facts + reminders ----
$('#open-facts').onclick=async()=>{
  $('#view-app').classList.add('proof-open');
  const box=$('#facts');
  if(!selected){ box.innerHTML='<p class="error">Select a document first.</p>'; return; }
  box.innerHTML='<p class="note">Extracting dates and amounts…</p>';
  try{
    const data=demo?await api(`/demo/documents/${selected}/facts`)
                   :await api(`/documents/${selected}/facts`);
    const rows=(data.chart&&data.chart.rows)||[];
    const bars=(data.chart&&data.chart.bars)||[];
    const max=Math.max(1,...bars.map(b=>b.value));
    box.innerHTML='<h4>Dates &amp; amounts</h4>'+(rows.length?
      '<table class="facts-table"><thead><tr><th>Item</th><th>Value</th><th>Page</th></tr></thead><tbody>'+
      rows.map(r=>`<tr><td>${escapeHtml(r.label)} (${escapeHtml(r.kind)})${r.needs_check?' — please check date':''}</td><td>${escapeHtml(r.value)}</td><td>${r.page||'?'}</td></tr>`).join('')+
      '</tbody></table>'+
      bars.map(b=>`<div class="bar-row"><span>${escapeHtml(b.label)}</span><div class="bar"><i style="width:${Math.round(b.value/max*100)}%"></i></div><b>${b.value}</b></div>`).join('')
      :'<p class="note">No dates or amounts found in this document.</p>');
    renderReminders(data.reminder_proposals||[]);
  }catch(e){ box.innerHTML='<p class="error">'+escapeHtml(e.message)+'</p>'; }
};
function escapeHtml(s){ const d=document.createElement('div'); d.textContent=String(s??''); return d.innerHTML; }
function renderReminders(items){
  const box=$('#reminders');
  if(!items.length){ box.innerHTML=''; return; }
  box.innerHTML='<h4>Reminders — your approval needed</h4>';
  items.forEach(r=>{
    const row=document.createElement('div'); row.className='reminder-row';
    const label=document.createElement('span');
    label.textContent=`${r.label} — ${r.remind_on} (page ${r.page||'?'}) · ${r.status}`;
    row.appendChild(label);
    if(!demo&&r.status==='proposed'&&r.id){
      const ok=document.createElement('button'); ok.className='primary small'; ok.textContent='Approve';
      ok.onclick=async()=>{ try{ await api(`/reminders/${r.id}/approve`,{method:'POST'});
        r.status='approved'; renderReminders(items); }catch(e){ label.textContent=e.message; } };
      const no=document.createElement('button'); no.className='ghost small'; no.textContent='Reject';
      no.onclick=async()=>{ try{ await api(`/reminders/${r.id}/reject`,{method:'POST'});
        r.status='rejected'; renderReminders(items); }catch(e){ label.textContent=e.message; } };
      row.append(ok,no);
    }
    box.appendChild(row);
  });
}
$('#open-reminders').onclick=async()=>{
  $('#view-app').classList.add('proof-open');
  if(demo){ $('#reminders').innerHTML='<p class="note">Open Dates &amp; amounts to see demo reminder proposals. Nothing is saved in demo.</p>'; return; }
  try{ const d=await api('/reminders'); renderReminders(d.reminders||[]);
    if(!(d.reminders||[]).length) $('#reminders').innerHTML='<p class="note">No reminders yet. Open Dates &amp; amounts on a document.</p>';
  }catch(e){ $('#reminders').innerHTML='<p class="error">'+escapeHtml(e.message)+'</p>'; }
};
// ---- API keys ----
const PROVIDERS=[['gemini','Gemini API key','Free tier from Google AI Studio','https://aistudio.google.com/apikey'],
 ['openai','OpenAI API key','From OpenAI','https://platform.openai.com/api-keys'],
 ['claude','Claude API key','From Anthropic','https://console.anthropic.com/settings/keys'],
 ['openrouter','OpenRouter API key','From OpenRouter','https://openrouter.ai/keys']];
$('#key-fields').innerHTML=PROVIDERS.map(([id,label,hint,url])=>`
 <div class="key-row"><label for="key-${id}">${label}</label>
 <p class="hint">${hint} · <a href="${url}" target="_blank" rel="noopener">Get a key</a>
 <span class="badge" id="saved-${id}" hidden></span></p>
 <div class="row"><input id="key-${id}" type="password" autocomplete="off" placeholder="Paste ${label}">
 <button class="ghost" data-show="key-${id}" aria-label="Show ${label}">Show</button>
 <button class="ghost" data-test="${id}">Test</button>
 <button class="ghost" data-delete="${id}">Delete</button></div></div>`).join('');
document.querySelectorAll('[data-show]').forEach(b=>b.onclick=()=>{
  const input=document.getElementById(b.dataset.show);
  const showIt=input.type==='password'; input.type=showIt?'text':'password';
  b.textContent=showIt?'Hide':'Show';
});
document.querySelectorAll('[data-test]').forEach(b=>b.onclick=async()=>{
  const note=$('#keys-note'); note.textContent='Testing '+b.dataset.test+'…';
  try{ const d=await api('/settings/api-keys/'+b.dataset.test+'/test',{method:'POST'},40000);
    note.textContent=d.ok?b.dataset.test+' key works.':b.dataset.test+' did not confirm.';
  }catch(e){ $('#keys-error').textContent=e.message; note.textContent=''; }
});
document.querySelectorAll('[data-delete]').forEach(b=>b.onclick=async()=>{
  try{ await api('/settings/api-keys/'+b.dataset.delete,{method:'DELETE'});
    $('#keys-note').textContent=b.dataset.delete+' key deleted.'; loadKeys();
  }catch(e){ $('#keys-error').textContent=e.message; }
});
async function loadKeys(){
  if(!token){ $('#keys-note').textContent='Login or continue as guest to save keys.'; return; }
  try{ const d=await api('/settings/api-keys');
    PROVIDERS.forEach(([id])=>{ const badge=$('#saved-'+id); const saved=d.keys[id];
      badge.hidden=!saved; badge.textContent=saved?'Saved '+saved.hint:''; });
  }catch(e){ $('#keys-error').textContent=e.message; }
}
$('#save-keys').onclick=async()=>{
  const err=$('#keys-error'); err.textContent='';
  if(!token){ err.textContent='Login or continue as guest first.'; return; }
  let saved=0; const btn=$('#save-keys'); btn.disabled=true; btn.textContent='Saving…';
  try{
    for(const [id] of PROVIDERS){
      const v=$('#key-'+id).value.trim(); if(!v) continue;
      await api('/settings/api-keys',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({provider:id,api_key:v})});
      saved++; $('#key-'+id).value='';
    }
    $('#keys-note').textContent=saved?saved+' key(s) saved encrypted.':'Paste at least one key. Bina key sirf cited extract chalega, normal chat nahi.';
    loadKeys();
  }catch(e){ err.textContent=e.message; }
  finally{ btn.disabled=false; btn.textContent='Save API keys'; }
};
$('#clear-keys').onclick=async()=>{
  try{ for(const [id] of PROVIDERS) await api('/settings/api-keys/'+id,{method:'DELETE'});
    $('#keys-note').textContent='All keys cleared.'; loadKeys();
  }catch(e){ $('#keys-error').textContent=e.message; }
};
// ---- app shell: proof band, new chat, model note ----
$('#close-proof').onclick=()=>$('#view-app').classList.remove('proof-open');
$('#new-chat').onclick=()=>{
  $('#messages').innerHTML='<div class="msg bot greeting">Nayi chat. Document chuno aur sawal poochho — jawab proof ke saath milega.</div>';
  $('#view-app').classList.remove('proof-open'); $('#question').focus();
};
const MODEL_NOTES={
 '':'Bina key: sirf document se cited extract milega. Normal AI chat ke liye apni API key lagao (API keys mein).',
 gemini:'Gemini aapki apni API key se chalega. Key nahi hai toh API keys mein lagao — bina key ye nahi chalega.',
 openai:'OpenAI aapki apni API key se chalega. Key nahi hai toh API keys mein lagao — bina key ye nahi chalega.',
 claude:'Claude aapki apni API key se chalega. Key nahi hai toh API keys mein lagao — bina key ye nahi chalega.',
 openrouter:'OpenRouter aapki apni API key se chalega. Key nahi hai toh API keys mein lagao — bina key ye nahi chalega.'};
function modelNote(){
  $('#model-note').textContent=(MODEL_NOTES[$('#provider').value]||'')+
   ' Ollama yahan nahi chalta — woh sirf GitHub repo (self-host) mein hai.';
}
$('#provider').addEventListener('change',modelNote); modelNote();
renderAuth();
if(token&&!user){ api('/auth/me').then(d=>setSession(token,d.user)).catch(()=>setSession('','')); }
route();

// Hide OAuth buttons the owner has not configured yet (no dead ends).
api('/auth/providers').then(d=>{
  document.querySelectorAll('[data-oauth]').forEach(b=>{
    const configured=d[b.dataset.oauth+'_configured'];
    if(!configured){ b.hidden=true; }
  });
  if(!d.google_configured&&!d.facebook_configured){
    const row=$('#social-row'),orEl=$('#or-divider');
    if(row) row.hidden=true; if(orEl) orEl.hidden=true;
  }
}).catch(()=>{});
