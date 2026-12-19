// Frontend (3000) talks to backend (8000) on the same host — works on
// localhost and on AWS public IP without rebuilding.
const API = window.NIVA_API || `http://${location.hostname}:8000`;
let demo = true, selected = null, docs = [];

const $ = s => document.querySelector(s);
function show(name){
  document.querySelectorAll('.view').forEach(v=>v.classList.toggle('active', v.id==='view-'+name));
  window.scrollTo(0,0);
}
document.querySelectorAll('[data-view]').forEach(el=>el.addEventListener('click',e=>{e.preventDefault();show(el.dataset.view)}));
$('#theme').onclick=()=>document.body.classList.toggle('dark');
document.querySelector('[data-proof]').onclick=()=>$('#proof-line').classList.toggle('show');

async function api(path, opts={}){
  const r = await fetch(API+path, opts);
  const data = await r.json().catch(()=>({}));
  if(!r.ok) throw new Error(data.detail || ('Backend error '+r.status));
  return data;
}
function renderDocs(){
  $('#docs').innerHTML = docs.length ? '' : '<p class="note">No documents yet. Upload a PDF.</p>';
  docs.forEach(d=>{
    const b=document.createElement('button');
    b.className='doc'+(selected===String(d.id)?' selected':'');
    b.innerHTML=`<strong></strong><small>${d.pages||'?'} pages · ${d.status||'ready'}</small>`;
    b.querySelector('strong').textContent=d.title||d.spoken_name||('Document '+d.id);
    b.onclick=()=>{selected=String(d.id);renderDocs()};
    $('#docs').appendChild(b);
  });
}
async function loadDocs(q=''){
  try{
    const data = demo ? await api('/demo/documents')
                      : await api('/documents'+(q?('?q='+encodeURIComponent(q)):''));
    docs = data.documents||[];
    if(demo && q) docs = docs.filter(d=>JSON.stringify(d).toLowerCase().includes(q.toLowerCase()));
    if(!selected && docs[0]) selected=String(docs[0].id);
    renderDocs();
  }catch(e){ $('#docs').innerHTML='<p class="note">Backend not reachable on port 8000. '+e.message+'</p>'; }
}
async function enterApp(isDemo, label){
  demo=isDemo; selected=null;
  $('#mode-badge').textContent=label;
  show('app'); await loadDocs(); checkOllama();
}
$('#try-demo').onclick=()=>enterApp(true,'Demo');
$('#try-demo-2').onclick=()=>enterApp(true,'Demo');
$('#guest').onclick=()=>enterApp(false,'Guest');
$('#login-email').onclick=()=>{
  if(!$('#email').value) { $('#login-note').textContent='Enter your email first.'; return; }
  enterApp(false,'Logged in');
};
document.querySelectorAll('[data-auth]').forEach(b=>b.onclick=()=>enterApp(false,b.dataset.auth));
$('#search').addEventListener('input',e=>loadDocs(e.target.value.trim()));

$('#upload').addEventListener('change',async e=>{
  const file=e.target.files[0]; if(!file) return;
  demo=false; $('#mode-badge').textContent='My documents';
  const fd=new FormData(); fd.append('file',file);
  try{ const doc=await api('/documents',{method:'POST',body:fd});
       selected=String(doc.id); await loadDocs(); addMsg('Uploaded '+file.name,'bot');
  }catch(err){ addMsg(err.message,'bot'); }
});
function addMsg(text, who, citations=[]){
  const div=document.createElement('div'); div.className='msg '+(who==='me'?'me':'bot');
  div.textContent=text;
  citations.forEach((c,i)=>{
    const chip=document.createElement('button'); chip.className='chip'; chip.textContent=c.marker||(i+1);
    chip.title='Open proof';
    chip.onclick=()=>{ $('#proof').innerHTML='';
      const p=document.createElement('p');
      p.textContent=`Page ${c.page||c.page_no||'?'} — ${c.quote||c.text||c.line||''}`;
      $('#proof').appendChild(p); };
    div.append(' ',chip);
  });
  $('#messages').appendChild(div); $('#messages').scrollTop=1e9;
}
async function ask(){
  const q=$('#question').value.trim(); if(!q) return;
  addMsg(q,'me'); $('#question').value='';
  const useDoc=$('#use-doc').checked && selected;
  try{
    const data=await api('/ask',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({question:q, document_id:useDoc?selected:null,
        demo, provider:$('#provider').value||undefined})});
    addMsg(data.answer||data.text||JSON.stringify(data),'bot',data.citations||[]);
  }catch(e){ addMsg(e.message,'bot'); }
}
$('#ask').onclick=ask;
$('#question').addEventListener('keydown',e=>{if(e.key==='Enter')ask()});

$('#open-facts').onclick=async()=>{
  if(!selected){ $('#facts').textContent='Select a document first.'; return; }
  try{ const data=await api(`/documents/${selected}/facts?demo=${demo}`);
    const rows=(data.chart&&data.chart.rows)||data.facts||[];
    $('#facts').innerHTML='<h4>Dates & amounts</h4>'+(rows.length?
      rows.map(r=>`<p>${r.label||''} — ${r.date||r.amount||r.value||''} <small>(page ${r.page||r.page_no||'?'})</small></p>`).join('')
      :'<p class="note">Nothing extracted yet.</p>');
  }catch(e){ $('#facts').textContent=e.message; }
};

// API keys: clear label + masked input per provider.
const PROVIDERS=[['gemini','Gemini API key','Free tier from Google AI Studio'],
 ['openai','OpenAI API key','From platform.openai.com'],
 ['claude','Claude API key','From console.anthropic.com'],
 ['openrouter','OpenRouter API key','From openrouter.ai']];
$('#key-fields').innerHTML=PROVIDERS.map(([id,label,hint])=>`
 <div class="key-row"><label for="key-${id}">${label}</label>
 <p class="hint">${hint}</p>
 <input id="key-${id}" type="password" autocomplete="off" placeholder="Paste ${label}"></div>`).join('');
$('#open-keys').onclick=()=>{show('keys');checkOllama()};
$('#save-keys').onclick=async()=>{
  let saved=0;
  for(const [id] of PROVIDERS){
    const v=$('#key-'+id).value.trim(); if(!v) continue;
    try{ await api('/settings/api-keys',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({provider:id,api_key:v})}); saved++; $('#key-'+id).value='';
    }catch(e){ $('#keys-note').textContent=e.message; return; }
  }
  $('#keys-note').textContent=saved?saved+' key(s) saved encrypted.':'Paste at least one key, or use Ollama.';
};
async function checkOllama(){
  try{ const s=await api('/settings/providers/ollama');
    $('#ollama-status').textContent=s.ready||s.status==='ready'?'Ready.':'Model not pulled yet — docker compose exec ollama ollama pull llama3.1';
  }catch(e){ $('#ollama-status').textContent='Status unavailable (backend on 8000?).'; }
}
$('#avatar').onclick=()=>alert('Design approved. Baaki main sambhal lunga. — Torque');
