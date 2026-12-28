'use strict'
const $=s=>document.querySelector(s), page=$('#page'), modal=$('#modal'), topbar=$('#top')
const paths={
 grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14',
 file:'M9 5H6q-2 0-2 2v13q0 2 2 2h12q2 0 2-2V7q0-2-2-2h-3M9 3h6v4H9z M8 12h8M8 16h5',
 result:'M4 19v-6m8 6V5m8 14V9',
 gear:'M10 2h4l.6 2.5 2.1 1.2 2.5-.8 2 3.4-1.9 1.8v3.8l1.9 1.8-2 3.4-2.5-.8-2.1 1.2L14 22h-4l-.6-2.5-2.1-1.2-2.5.8-2-3.4 1.9-1.8v-3.8L2.8 8.3l2-3.4 2.5.8 2.1-1.2z M15.4 12a3.4 3.4 0 1 1-6.8 0 3.4 3.4 0 1 1 6.8 0',
 mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0z M5 10v2a7 7 0 0 0 14 0v-2 M12 19v3M9 22h6',
 pen:'m15 5 4 4M4 16 17.5 2.5q1-1 2 0l2 2q1 1 0 2L8 20l-5 1Z M13 21h8',
 phones:'M3 15v-3a9 9 0 1 1 18 0v3M3 14q0-2 2-2h1q2 0 2 2v5q0 2-2 2H5q-2 0-2-2zM16 14q0-2 2-2h1q2 0 2 2v5q0 2-2 2h-1q-2 0-2-2z',
 clock:'M21.5 12a9.5 9.5 0 1 1-19 0 9.5 9.5 0 1 1 19 0 M12 6.5V12l4 2',
 stack:'m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
 arrow:'M4 12h16m-6-6 6 6-6 6',back:'M20 12H4m6-6-6 6 6 6', jump:'M5 19 19 5M6 5h13v13',
 down:'m6 9 6 6 6-6',up:'m6 15 6-6 6 6',next:'m9 6 6 6-6 6',x:'m6 6 12 12M6 18 18 6',
 play:'m6 4 14 8-14 8z',stop:'M5 5h14v14H5z',check:'m4 12 5 5L20 6',
 trash:'M3 6h18M9 6V3h6v3M5 6l1 15h12l1-15M10 10v7m4-7v7',
 spark:'m10 3 2.6 6.5L19 12l-6.4 2.5L10 21l-2.6-6.5L1 12l6.4-2.5zM19 2v6m-3-3h6',
 wave:'M3 10v4m4-8v12m5-16v20m5-16v12m4-8v4',
 volume:'M3 9h4l5-4v14l-5-4H3zM16 8q4 4 0 8M19 5q7 7 0 14',
 list:'M9 6h12M9 12h12M9 18h12M3 6h1M3 12h1M3 18h1',
 photo:'M3 4h18v16H3z M3 17l5-5 4 4 5-5 4 4M10 9a1 1 0 1 1-2 0 1 1 0 1 1 2 0',
 mail:'M2 5h20v14H2zM2 6l10 7L22 6',
 chat:'M4 4h16q2 0 2 2v10q0 2-2 2H9l-6 4V6zM8 9h9M8 13h6',
 save:'M20 6 9 17l-5-5',
}
const icon=(k,extra='')=>`<svg class="icon ${extra}" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[k]}"/></svg>`
const sk=['mic','pen','book','phones','file']
const tile=(s,k)=>`<span data-s="${s}" class="tileicon">${icon(k||sk[s])}</span>`
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const btn=(a,label,cls='btn',extra='')=>`<button class="${cls}" data-act="${a}" ${extra}>${label}</button>`
const round=(a,k,title)=>btn(a,icon(k),'round',`aria-label="${title}" title="${title}"`)
const time=n=>[...(n>=3600?[Math.floor(n/3600)]:[]),Math.floor(n/60)%60,n%60].map(x=>String(x).padStart(2,'0')).join(':')
const count=n=>n+' question'+(n===1?'':'s')
const date=ms=>new Date(ms).toLocaleString('en-CA',{month:'short',day:'numeric',hour:'numeric',minute:'2-digit'})
const body=(title,html)=>`<div class="row heading"><h2>${title}</h2>${round('close','x','Close')}</div><div class="pile">${html}</div>`
const footer=`<p class="footer">Independent PTE Core practice · Original questions · Unofficial feedback</p>`
let home,D,view='practice',filter=-1,expanded=false,active=false,queue=Promise.resolve(),busy=false,interval,autoSave,poll,timerToast,lastTick=0,device=false,selection='',playing,rec,preparing,deviceUrl
const openDialog=html=>{modal.innerHTML=html;modal.scrollTop=0;if(!modal.open)modal.showModal()}
const toast=msg=>{clearTimeout(timerToast);$('#toast').textContent=msg;timerToast=setTimeout(()=>$('#toast').textContent='',4800)}
const warn=e=>{const msg=e.message||String(e);if(modal.open){let box=$('#error');if(!box){box=document.createElement('p');box.id='error';box.className='callout warn';modal.append(box)}box.textContent=msg}else toast(msg)}
// Older servers can serve updated static files until the Python process restarts.
function normalizeHome(data){
 const config=data.config??{}
 const plan=config.plan??{}
 const accounts=Array.isArray(plan.accounts)?plan.accounts.filter(a=>a&&typeof a.id==='string'):[]
 const connected=plan.connected===true&&accounts.some(a=>a.active)
 return {...data,config:{...config,legacy:typeof plan.connected!=='boolean',
   local:config.local===true,plan:{accounts,connected,ready:plan.ready===true}}}
}
async function api(path='',obj){
 const r=await fetch('/api/'+path,obj===undefined?{}:{method:'POST',headers:{'Content-Type':obj instanceof Blob?'audio/wav':'application/json','X-CorePrep':'1'},body:obj instanceof Blob?obj:JSON.stringify(obj)})
 const output=await r.json()
 if(!r.ok)throw Error(output.error)
 return path==='home'?normalizeHome(output):output
}
function nav(){
 const brand=btn(active?'exit':'practice','<img alt="" src="/logo.svg">CorePrep','brand')
 topbar.innerHTML=`<div class="wrap"><div class="nav">${brand}${active?'':`<nav>${[['practice','grid','Practice'],['mocks','file','Mock tests'],['history','result','Results']].map(([a,i,t])=>btn(a,icon(i)+t,view===a?'active':'')).join('')}</nav>`}</div>
 <div class="actions">${active?`<div class="line timer">${icon('clock')}<span id="clock"></span></div><i class="divider"></i>${btn('exit','Save & exit','device')}`:`${btn('device',icon('phones')+'<span>Device check</span>','device','aria-label="Device check"')}<i class="divider"></i>${round('settings','gear','Settings')}`}</div></div>`
}
function settings(){
 const c=home.config
 openDialog(body('Settings',`<div><h3>Practice preferences</h3><p class="muted small">Full mock tests always use a timer and one play per prompt.</p></div>
 <label class="check"><input type="checkbox" id="timedDefault" ${localStorage.timed==='1'?'checked':''}>Use a timer by default in module practice</label>
 ${planOptions()}
 <div><h3>Review model</h3><p class="muted small">${c.model?esc(c.model)+' on '+esc(c.host):'Local checks only. Connect ChatGPT above or use an optional API key in .env.'}</p></div>
 <div class="callout">${c.speech?'Speech transcription via '+esc(c.speechHost)+'. ':'Speaking responses include playback and local sound checks. '}Writing and recordings stay on this computer unless you explicitly run a configured model review.</div>
 <p class="small muted">Remove individual attempts and their recordings from Results. This practice tool has no official Pearson scoring or affiliation.</p>
 <div class="actions">${btn('prefs','Save settings')}</div>`))
}
function info(){return `<div class="meta"><span>${icon('clock')}2 hours</span><i></i><span>${icon('file')}62 questions</span><i></i><span>${icon('stack')}4 skills</span></div>`}
function historyRow(a,del=true){
 return `<div class="historyrow">${btn('open:'+a.id,`${tile(a.skill??4)}<div class="info"><strong>${esc(a.name)}</strong><small>${date(a.finished||a.created)} · ${a.done}/${a.count} answered · ${time(a.elapsed)}</small></div><span class="status">${a.finished?(a.max?a.score+' / '+a.max+' key points':'Submitted'):'In progress'}</span><span class="link">${a.finished?'Review':'Resume'} ${icon('next')}</span>`,'item')}${del?round('delete:'+a.id,'trash','Delete attempt'):''}</div>`
}
function bank(){
 let list=home.types.filter(t=>filter===-1||t.skill===filter)
 let keys={ra:'volume',rs:'wave',di:'photo',rt:'chat',as:'mic',sw:'file',em:'mail',ro:'list',lb:'pen',wd:'pen'}
 $('#bank').innerHTML=`<div class="row heading"><h2>Question types</h2><div class="filters">${['All',...home.skills].map((s,i)=>btn('filter:'+(i-1),s,i===filter+1?'active':'')).join('')}</div></div>
 <div class="list">${list.slice(0,expanded?99:5).map(t=>btn('task:'+t.key,`${tile(t.skill,keys[t.key])}<span class="label">${t.name}</span><span class="tag">${home.skills[t.skill]}</span><span class="num">${count(t.count*sets().length)}</span><span class="link">Practise ${icon('arrow')}</span>`,'item')).join('')}${list.length>5?btn('expand',(expanded?'Show fewer':'View all '+list.length+' types')+icon(expanded?'up':'down'),'more link'):''}</div>`
}
const extraMinutes=[8,28,10,16]
function extraLibrary(){
 return `<section class="section"><h2 class="heading">Extra practice</h2>
 <p class="muted">30 independent sets per skill. Save the mock questions for test day.</p>
 <div class="grid2">${[1,0,2,3].map(skill=>{
  const attempts=home.history.filter(a=>a.extra&&a.skill===skill)
  const done=new Set(attempts.filter(a=>a.finished&&!a.type).map(a=>a.form))
  const open=attempts.find(a=>!a.finished)
  return `<div class="panel pile" data-s="${skill}">
  <div class="row"><div class="line">${tile(skill)}<h3>${home.skills[skill]}</h3></div><small>${done.size}/30 completed</small></div>
  <p class="muted small">${[6,3,5,7][skill]} questions · ${extraMinutes[skill]} min per set</p>
  <div class="actions">${btn('extra:'+skill,'Choose a set','btn light')}${skill===1?btn('writing:sw','Summaries','link')+btn('writing:em','Emails','link'):''}</div>
  ${open?btn('open:'+open.id,'Resume '+esc(open.name)+' '+icon('arrow'),'link'):''}</div>`
 }).join('')}</div></section>`
}
function extraOptions(skill,type='',requested){
 const previous=home.history.filter(a=>a.extra&&a.skill===skill&&a.type===type)
 const options=home.extras[skill].map((title,i)=>{
   const n=i+1,items=previous.filter(a=>a.form===n)
   return {n,title,draft:items.find(a=>!a.finished),completed:items.some(a=>a.finished)}
 })
 const form=requested||options.find(x=>!x.completed&&!x.draft)?.n||1
 setup={mode:'practice',skill,type,form,extra:true}
 const needsAudio=!home.mockVoices&&(skill===0||skill===3)
 const label=type==='sw'?'One summary · 10 minutes':type==='em'?'Two emails · 18 minutes':skill===1?'One summary and two emails · 28 minutes':home.types.filter(t=>t.skill===skill).map(t=>t.name).join(' · ')
 openDialog(body('Extra '+home.skills[skill].toLowerCase()+' practice',`<p>${label}</p>
 <label>Practice set<select id="extraSet">${options.map(({n,title,draft,completed})=>`<option value="${n}" ${n===form?'selected':''}>${setNumber(n)} · ${esc(title)}${draft?' · In progress':completed?' · Completed':''}</option>`).join('')}</select></label>
 <label class="check"><input type="checkbox" id="timed" ${localStorage.timed==='1'?'checked':''}>Timed practice</label>
 ${skill===1?'<p class="small muted">Spelling suggestions are off. Check your spelling and punctuation before submitting.</p>':''}
 ${needsAudio?voiceHelp():''}
 <div id="extraActions" class="actions"></div>`))
 function select(){
   const selected=options[+$('#extraSet').value-1]
   setup.form=selected.n
   $('#extraActions').innerHTML=selected.draft?btn('resumeExtra:'+selected.draft.id,'Resume'):btn('start',selected.completed?'Try again':'Start practice','btn',needsAudio?'disabled':'')
 }
 $('#extraSet').onchange=select
 select()
}
function dashboard(){
 const resume=home.history.filter(a=>!a.finished)
 page.innerHTML=`<section class="hero"><div><div class="eyebrow">${icon('stack')}Full-length test</div><h1>PTE Core mock test</h1>${info()}${btn('mock:'+nextSet(),'Start mock test '+icon('arrow'))}</div></section>
 ${resume.length?`<section class="heading"><div class="row heading"><h2>Continue practice</h2>${btn('history','View all','link')}</div><div class="list">${historyRow(resume[0],false)}</div></section>`:''}
 ${home.extras?extraLibrary():''}
 <section><h2 class="heading">Module practice · mock questions</h2><div class="modules">${home.skills.map((name,i)=>{
 let types=home.types.filter(t=>t.skill===i)
 return btn('module:'+i,`<div class="row">${tile(i)}${icon('jump','jump')}</div><h3>${name}</h3><small>${types.length} task types <span>·</span> ${home.minutes[i]} min</small>`,'module',`data-s="${i}"`)
 }).join('')}</div></section><section id="bank" class="section"></section>${footer}`
 bank()
}
const sets=()=>home.forms||[1,2]
const setNumber=n=>String(n).padStart(2,'0')
const nextSet=()=>sets().find(f=>!home.history.some(a=>a.form===f&&a.mode==='mock'))||1
let mockFilter='All'
function mockStatus(f){
 const attempts=home.history.filter(a=>a.mode==='mock'&&a.form===f)
 const resume=attempts.find(a=>!a.finished),result=attempts.find(a=>a.finished)
 return {f,resume,result,status:resume?'In progress':result?'Completed':'Not started'}
}
function mocks(){
 const rows=sets().map(mockStatus)
 const done=rows.filter(r=>r.result).length
 const visible=rows.filter(r=>mockFilter==='All'||r.status===mockFilter)
 page.innerHTML=`<div class="pagehead"><h1>Mock tests</h1><p class="muted">${done} of ${rows.length} completed · All 19 question types per test</p></div>
 ${!home.forms?'<p class="callout">Restart the updated CorePrep server to load all 30 sets.</p>':!home.mockVoices?voiceHelp():''}
 <div class="filters heading">${['All','Not started','In progress','Completed'].map((s,i)=>btn('mockfilter:'+i,s,s===mockFilter?'active':'')).join('')}</div>
 <div class="grid2">${visible.map(({f,resume,result,status})=>`
 <div class="panel pile"><div class="row"><div class="line">${tile(4)}<h2>Mock test ${setNumber(f)}</h2></div><small class="${result?'yes':'muted'}">${status}</small></div>
 ${resume?`<p>${resume.done}/${resume.count} answered · ${time(resume.elapsed)} elapsed</p>`:info()}
 <div class="row">${resume?btn('open:'+resume.id,'Resume '+icon('arrow')):btn('mock:'+f,(result?'Retake':'Start test')+icon('arrow'))}
 ${result?btn('open:'+result.id,'Review','link'):''}</div></div>`).join('')||'<p class="muted">No tests in this group yet.</p>'}</div>${footer}`
}
function voiceHelp(){
 return '<p class="callout">Tests 03–30 and extra speaking and listening sets use offline voices. Close the server, run <b>Setup-Mock-Voices.bat</b> once, then restart CorePrep. On Mac or Linux, see README.md. Reading and writing work without voice setup.</p>'
}
function checkVoices(){
 const needed=+$('#set').value>2&&!home.mockVoices&&(setup.mode==='mock'||setup.skill===3||(setup.skill===0&&!['ra','di'].includes(setup.type)))
 $('#voiceHelp').innerHTML=needed?voiceHelp():''
 $('#voiceHelp').hidden=!needed
 $('#modal [data-act="start"]').disabled=needed
}
function renderHistory(){
 const items=home.history
 page.innerHTML=`<div class="pagehead"><h1>Results</h1><p class="muted">Resume a test or review your saved answers and recordings.</p></div>${progress()}<h2 class="section heading">Attempts</h2>${items.length?`<div class="list">${items.map(a=>historyRow(a)).join('')}</div>`:`<div class="panel empty">${tile(4,'result')}<h2 style="margin-top:18px">Your attempts will appear here</h2><p class="muted">Start a practice set or a mock test to save your first attempt.</p>${btn('practice','Explore practice')}</div>`}${footer}`
}
async function show(where){
 clearInterval(poll);view=where;active=false;page.className='';nav()
 home=await api('home')
 ;({practice:dashboard,mocks,history:renderHistory})[where]()
 scrollTo(0,0)
}
const total=i=>home.types.filter(t=>t.skill===i).reduce((n,t)=>n+t.count,0)
let setup
function startOptions(skill,type='',form=1){
 const mock=skill===null, task=home.types.find(t=>t.key===type)
 setup={mode:mock?'mock':'practice',skill,type,form}
 const title=mock?'Full mock test':task?.name||home.skills[skill]+' practice'
 const howmany=mock?62:task?.count||total(skill)
 const fields=mock?home.skills.map((s,i)=>[s,total(i)]):home.types.filter(t=>t.skill===skill&&(!type||type===t.key)).map(t=>[t.name,t.count])
 openDialog(body(title,`<p class="muted">${count(howmany)} · ${mock?'120 min · Timed':(task?task.guide:home.minutes[skill]+' min when timed')}</p>
 <label class="small">Question set<select id="set">${sets().map(f=>`<option value="${f}" ${form===f?'selected':''}>${mock?'Mock test':'Practice set'} ${setNumber(f)}</option>`).join('')}</select></label>
 <div id="voiceHelp" hidden></div>
 ${!task?`<div class="list">${fields.map(([n,c],i)=>`<div class="item">${mock?tile(i):''}<div class="info">${n}</div><span>${c}</span></div>`).join('')}</div>`:''}
 ${mock?`<div class="callout">Move forward only. Each prompt plays once and each speaking task allows one take. Use the microphone and start each audio prompt when ready. You can save and exit.</div>`:`<label class="check"><input type="checkbox" id="timed" ${localStorage.timed==='1'?'checked':''}>Timed practice</label>`}
 <div class="actions">${mock||skill===0||skill===3?btn('device','Device check','btn ghost'):''}${btn('start',(mock?'Begin test':'Start practice')+icon('arrow'))}</div>`))
 checkVoices()
}

document.addEventListener('change',e=>{if(e.target.id==='set')checkVoices()})

// Every navigation waits for previous writes. A failed save keeps the current response onscreen.
const question=()=>D.quiz[D.pos]
function setStatus(s){
 const el=$('#saved')
 if(el)el.textContent=s
}
function save(finish=false){
 clearTimeout(autoSave)
 const session=D
 const answers=Object.fromEntries(Object.entries(session.answers).filter(([k])=>!session.quiz.find(q=>q.id===k).limit))
 const payload=JSON.parse(JSON.stringify({pos:D.pos,spent:D.spent,answers,played:D.played}))
 setStatus('Saving…')
 const request=queue.then(async()=>{
   const result=await api(session.id+(finish?'/finish':'/save'),{...payload,rev:session.rev})
   session.rev=result.rev
   if(session===D)setStatus('Saved locally')
   return result
 })
 queue=request.catch(()=>setStatus('Save failed · retry'))
 return request
}
function change(a,refresh=false){
 D.answers[question().id]=a
 if(refresh)renderQuestion(false)
 setStatus('Saving…')
 clearTimeout(autoSave);autoSave=setTimeout(()=>save().catch(warn),450)
}
function filled(a){return Array.isArray(a)?a.some(x=>String(x).trim()):typeof a==='string'?!!a.trim():!!a}
const completed=()=>Object.values(D.answers).filter(filled).length
function budget(s){
 if(D.extra&&!D.type)return extraMinutes[s]*60
 const t=home.types.find(x=>x.key===D.type)
 if(!t)return home.minutes[s]*60
 if(s===1||D.type==='ss')return D.quiz[0].seconds*D.quiz.length
 return Math.max(60,Math.round(home.minutes[s]*60*t.count/total(s)))
}
function remaining(){
 const q=question(),elapsed=D.quiz.filter(t=>t.skill===q.skill).reduce((n,t)=>n+(D.spent[t.id]||0),0)
 return Math.max(0,budget(q.skill)-elapsed)
}
function clock(){
 if(!active)return
 let q=question(),spent=D.spent[q.id]||0,left=remaining()
 if(q.seconds)left=Math.min(left,q.seconds-spent)
 let elapsed=Object.values(D.spent).reduce((a,b)=>a+b,0)
 $('#clock').textContent=D.timed?time(Math.max(left,0)):time(elapsed)
 $('#clock').className=D.timed&&left<61?'timewarn':''
}
function tick(){
 if(!active||busy||waitingAudio){lastTick=Date.now();return}
 let n=Math.floor((Date.now()-lastTick)/1000)
 if(n<1)return
 lastTick+=n*1000
 const q=question()
 D.spent[q.id]=(D.spent[q.id]||0)+n;clock()
 if(D.timed&&(remaining()<=0||D.spent[q.id]>=q.seconds)){
   const pos=remaining()<=0?D.quiz.findIndex(x=>x.skill>q.skill):D.pos+1
   modal.close()
   route('move',String(pos<0?D.ids.length:pos)).catch(warn)
 }else if((D.spent[q.id]%10)===0&&!modal.open)save().catch(warn)
}
function launch(data){
 D=data;active=true;queue=Promise.resolve();page.className='quiz';nav()
 renderQuestion();clearInterval(interval);interval=setInterval(tick,300);if(D.job==="running")watchFeedback()
}
function chart(q){
 const c=q.chart
 return `<div class="chart source bg"><h3>${c.name}</h3><small>${c.unit}</small>${c.labels.map((l,i)=>`<div class="bar"><span>${l}</span><div><i style="width:${c.values[i]/Math.max(...c.values)*100}%"></i></div><b>${c.values[i]}</b></div>`).join('')}</div>`
}
function source(q){return (q.chart?chart(q):'')+(q.text?`<div class="source bg">${esc(q.text)}${q.goals?`<ul class="goals">${q.goals.map(x=>'<li>'+esc(x)+'</li>').join('')}</ul>`:''}</div>`:'')}
function sound(q){
 const locked=D.mode==='mock'&&D.played.includes(q.id)
 return `<div class="sound">${btn('play',icon('play')+(locked?'Played':'Play prompt'),'btn sm','id="listen" '+(locked?'disabled':''))}<canvas class="wave" id="sound" width="650" height="54"></canvas><small id="duration">${locked?'1 / 1':D.mode==='mock'?'One play':'Replay allowed'}</small></div>`
}
function audioUrl(k){return '/api/'+D.id+'/audio/'+k}
function recorder(q){
 const a=D.answers[q.id],locked=D.mode==='mock'&&a
 return `<div id="recbox" class="recorder">
 ${a?`<audio controls src="${audioUrl(q.id)}"></audio><span class="small ${a.quiet?'no':'yes'}">${a.quiet?'Very little sound detected':'Recording saved'} · ${a.duration}s</span>`:''}
 ${locked?'':`${btn('record',icon('mic')+(a?'Record again':'Start recording'),'btn','id="record"')}<canvas class="wave" id="meter" width="520" height="54"></canvas><small id="recstatus">${q.limit}s limit</small>`}
 </div>${locked?'':`<div class="row"><small>Microphone unavailable? Use an audio file up to ${q.limit} seconds.</small><input type="file" id="upload" accept="audio/*" hidden>${btn('upload','Import audio','link')}</div>`}`
}
function wordCount(){
 const el=$('#writing')
 if(!el)return
 const n=(el.value.match(/[\p{L}\p{N}]+(?:['’\-][\p{L}\p{N}]+)*/gu)||[]).length,q=question()
 $('#count').textContent=n+' word'+(n===1?'':'s')
 $('#count').className=!q.high?'muted':n>q.high?'no':n>=q.low?'yes':'muted'
}
function questionHtml(q){
 const a=D.answers[q.id],t=q.type
 if(q.limit)return `${source(q)}<div class="row"><h3>Your recording</h3>${q.prep&&!a?btn('prep',icon('clock')+'Prepare for '+q.prep+'s','link','id="prep"'):''}</div>${recorder(q)}${D.mode==="practice"?feedback(q,true):""}`
 if(['sw','em','ss','wd'].includes(t))return `${source(q)}<div><textarea spellcheck="false" autocorrect="off" autocapitalize="off" autocomplete="off" maxlength="6000" id="writing" aria-label="Your response" class="${t==='wd'?'short':''}" placeholder="${t==='em'?'Write your email here…':t==='wd'?'Type the sentence you heard…':'Write your summary here…'}">${esc(a)}</textarea><div class="row counter small"><span id="count"></span><span class="muted">${q.low?'Target '+q.low+'–'+q.high+' words':''}</span></div></div>`
 if(t==='hi')return `<div class="source">${q.text.split(' ').map((word,i)=>btn('hi:'+i,esc(word),'hi '+(a?.includes(i)?'selected':''),`aria-pressed="${!!a?.includes(i)}"`)).join(' ')}</div>`
 if(t==='ro'){
 const order=a||q.options.map((_,i)=>i)
 return `<div class="choices">${order.map((v,i)=>`<div class="order" draggable="true" data-index="${i}"><strong>${i+1}</strong><span class="grow">${esc(q.options[v])}</span><div class="line">${i?round('up:'+i,'up','Move up'):''}${i<order.length-1?round('down:'+i,'down','Move down'):''}</div></div>`).join('')}</div>${!a?btn('keep','Keep current order','link'):''}`
 }
 if(['rw','rb','lb'].includes(t)){
 const passage=q.text.split('___').map((part,j)=>{
   if(!j)return esc(part)
   const i=j-1,value=a?.[i]||'',attrs=`data-gap="${i}" aria-label="Blank ${j}"`
   if(t==='rw')return `<select ${attrs}><option value="">Select…</option>${q.options[i].map(o=>`<option ${value===o?'selected':''}>${esc(o)}</option>`).join('')}</select>`+esc(part)
   if(t==='rb')return btn('gap:'+i,esc(value||j),'gap '+(value?'filled':''),attrs)+esc(part)
   return `<input type="text" spellcheck="false" autocapitalize="off" autocomplete="off" maxlength="80" ${attrs} value="${esc(value)}">`+esc(part)
 }).join('')
 return `<div class="source">${passage}</div>`+(t==='rb'?`<div class="pool">${q.options.map((o,i)=>btn('word:'+i,esc(o),'word '+(selection===o?'selected':''),`draggable="true" data-word="${i}" ${a?.includes(o)?'disabled':''}`)).join('')}</div><small>Select a filled blank to return its word to the list.</small>`:'')
 }
 const multi=t.endsWith('m')
 return `${source(q)}<h3>${esc(q.ask)}</h3><div class="choices">${q.options.map((o,i)=>`<label class="choice"><input name="option" value="${i}" type="${multi?'checkbox':'radio'}" ${a?.includes(i)?'checked':''}>${esc(o)}</label>`).join('')}</div>`
}
function renderQuestion(full=true){
 const q=question(),n=D.ids.length,last=D.pos===n-1
 if(full){selection='';lastTick=Date.now()}
 const content=`<div class="pile">${questionHtml(q)}</div>`
 if(full){
 page.innerHTML=`<section data-s="${q.skill}">
 <div class="row"><div class="line"><span class="bubble">${icon(sk[q.skill])}${home.skills[q.skill]}</span><span class="muted small">${D.mode==='mock'||D.extra?D.name:'Practice set '+setNumber(D.form)} · ${D.timed?(q.seconds?'Item timer':'Module timer'):'Untimed'}</span></div><strong class="small">Question ${D.pos+1} of ${n}</strong></div>
 <div class="meter"><span style="width:${(D.pos+1)/n*100}%"></span></div>
 <div class="panel pile"><div class="pile"><div><h2>${q.title}</h2><p class="muted" style="margin-top:8px">${q.guide}</p></div>${q.clip?sound(q):''}</div><div id="answers">${content}</div></div>
 <div class="row" style="margin-top:22px"><div class="line">${D.mode!=='mock'&&D.pos?btn('move:'+(D.pos-1),icon('back')+'Back','btn ghost'):''}<small id="saved">Saved locally</small></div>
 <div class="actions">${!last?btn('submit','End session','device'):''}${last?btn('submit','Finish '+icon('check')):btn('move:'+(D.pos+1),'Next '+icon('arrow'))}</div></div></section>`
 scrollTo(0,0);clock();draw('sound')
 }else $('#answers').innerHTML=content
 wordCount();draw('meter',0,true)
}
function draw(id,fraction=0,flat=false){
 const can=$('#'+id);if(!can)return
 const g=can.getContext('2d'),w=can.width,h=can.height
 g.clearRect(0,0,w,h);g.lineCap='round';g.lineWidth=4
 for(let i=3;i<w;i+=9){
  const a=flat?1:3+Math.abs(Math.sin(i*4.22)*Math.cos(i*.047))*20
  g.strokeStyle=i/w<fraction?'#315be8':'#acbdec';g.beginPath();g.moveTo(i,h/2-a);g.lineTo(i,h/2+a);g.stroke()
 }
}
let waitingAudio=false
function stopPlaying(){
 waitingAudio=false
 if(playing){playing.pause();playing.ontimeupdate=playing.onended=playing.onerror=null;playing=null}
}
async function playPrompt(){
 if(rec||preparing)throw Error('Stop the microphone first.')
 const q=question(),b=$('#listen')
 if(D.mode==='mock'&&D.played.includes(q.id))return
 stopPlaying();const sound=new Audio(q.clip);playing=sound;b.disabled=true
 waitingAudio=q.clip.startsWith('/prompts/')
 b.innerHTML=waitingAudio?'Preparing audio…':icon('volume')+'Playing'
 sound.onplaying=()=>{if(playing===sound){waitingAudio=false;b.innerHTML=icon('volume')+'Playing'}}
 sound.ontimeupdate=()=>{
  if(isFinite(sound.duration)){draw('sound',sound.currentTime/sound.duration);$('#duration').textContent=time(Math.ceil(sound.duration-sound.currentTime))}
 }
 sound.onended=()=>{
  playing=null;b.disabled=D.mode==='mock';b.innerHTML=icon('play')+(b.disabled?'Played':'Replay');draw('sound',1);$('#duration').textContent='Finished'
 }
 sound.onerror=()=>{waitingAudio=false;playing=null;b.disabled=false;b.textContent='Try again';toast('Could not play the audio. Check the server.')}
 try{await sound.play()}catch(e){waitingAudio=false;b.disabled=false;b.textContent='Play prompt';playing=null;throw e}
 if(!D.played.includes(q.id)){D.played.push(q.id);await save()}
}
function showDevice(){
 device=true
 openDialog(body('Device check',`<p class="muted">Use headphones to keep the prompt out of your recording.</p><h3>1. Check your speakers</h3><div><audio controls src="/device-check.wav"></audio><small>Listen for two tones, first on the left and then on the right.</small></div><h3>2. Test your microphone</h3><div class="recorder" id="recbox">${btn('record',icon('mic')+'Test microphone','btn','id="record"')}<canvas class="wave" id="meter" width="480" height="54"></canvas><small id="recstatus">10s limit</small></div><div id="playback"></div><small>Test recordings are discarded when you close this window.</small><div class="actions">${btn('deviceDone','Done')}</div>`))
 draw('meter',0,true)
}
function cancelPrep(){if(preparing){clearInterval(preparing);preparing=null;if($('#prep'))$('#prep').innerHTML=icon('clock')+'Prepare again'}}
function cleanup(){
 cancelPrep();stopPlaying()
 if(rec)rec.cancel()
 if(deviceUrl){URL.revokeObjectURL(deviceUrl);deviceUrl=null}
 device=false
}
function pcm(buffer){
 const a=buffer.getChannelData(0).slice()
 if(buffer.numberOfChannels>1){
  const second=buffer.getChannelData(1)
  for(let i=0;i<a.length;i++)a[i]=(a[i]+second[i])*.5
 }
 const b=new ArrayBuffer(44+2*a.length),d=new DataView(b)
 function write(at,s){for(let i=0;i<s.length;i++)d.setUint8(at+i,s.charCodeAt(i))}
 write(0,'RIFF');d.setUint32(4,36+a.length*2,true);write(8,'WAVEfmt ');d.setUint32(16,16,true);d.setUint16(20,1,true);d.setUint16(22,1,true);d.setUint32(24,16000,true);d.setUint32(28,32000,true);d.setUint16(32,2,true);d.setUint16(34,16,true);write(36,'data');d.setUint32(40,a.length*2,true)
 a.forEach((v,i)=>d.setInt16(44+2*i,Math.max(-1,Math.min(1,v))*32767,true))
 return new Blob([d],{type:'audio/wav'})
}
async function record(){
 if(playing)throw Error('Wait for the prompt to finish.')
 if(pendingClip&&!rec){await pendingClip();return}
 if(rec)return rec.stop()
 cancelPrep()
 if(!navigator.mediaDevices?.getUserMedia||!window.MediaRecorder)throw Error('Open the app on localhost in a recent Chrome or Edge browser to record.')
 const b=$('#record'),status=$('#recstatus'),testing=device
 document.querySelectorAll('audio').forEach(a=>a.pause())
 let stream
 try{stream=await navigator.mediaDevices.getUserMedia({audio:true})}
 catch(e){throw Error('Microphone unavailable. Allow microphone access for this page and check the input device.')}
 if(!b.isConnected||testing&&!modal.open){stream.getTracks().forEach(t=>t.stop());return}
 let ctx,media
 try{
  ctx=new AudioContext();await ctx.resume()
  media=new MediaRecorder(stream)
  const analyser=ctx.createAnalyser();analyser.fftSize=256
  ctx.createMediaStreamSource(stream).connect(analyser)
  const levels=new Uint8Array(128),chunks=[],limit=testing?10:question().limit
  const can=$('#meter'),g=can.getContext('2d')
  const end=Date.now()+limit*1000
  let handle,cutoff,stopping
  const done=new Promise((resolve,reject)=>{media.onstop=resolve;media.onerror=()=>reject(Error('Recording interrupted. Please try again.'))})
  media.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)}
  function release(){
   clearInterval(handle);clearTimeout(cutoff)
   if(media.state!=='inactive')media.stop()
   stream.getTracks().forEach(t=>t.stop());ctx.close().catch(()=>{})
   b.innerHTML=icon('mic')+'Record again';b.classList.remove('danger');status.textContent=limit+'s limit'
  }
  async function finish(){
   release();b.disabled=true;status.textContent='Processing…'
   try{
    await done
    const decoder=new OfflineAudioContext(1,1,16000)
    const decoded=await decoder.decodeAudioData(await new Blob(chunks).arrayBuffer())
    if(decoded.duration<.25)throw Error('Recording too short. Please try again.')
    const blob=pcm(decoded)
    if(testing){
     if(!device||!$('#playback'))return
     if(deviceUrl)URL.revokeObjectURL(deviceUrl)
     deviceUrl=URL.createObjectURL(blob)
     $('#playback').innerHTML=`<p class="small">Play back your test</p><audio controls src="${deviceUrl}"></audio>`
     status.textContent='Ready'
    }else{
     await storeAudio(blob)
    }
   }finally{rec=null;b.disabled=false;if(status.isConnected&&!testing)status.textContent=pendingClip?'Unsaved · Next retries':'Try again'}
  }
  media.start()
  rec={stop:()=>stopping||(stopping=finish()),cancel:()=>{if(!stopping)release();rec=null}}
  b.innerHTML=icon('stop')+'Stop recording';b.classList.add('danger')
  function monitor(){
   status.textContent='Recording · '+time(Math.max(0,Math.ceil((end-Date.now())/1000)))
   analyser.getByteTimeDomainData(levels)
   g.fillStyle='#d74660';g.clearRect(0,0,can.width,54)
   for(let i=0;i<64;i++){let h=3+Math.min(49,2*Math.abs(levels[2*i]-128));g.fillRect(i*can.width/64,27-h/2,4,h)}
  }
  handle=setInterval(monitor,60);monitor()
  cutoff=setTimeout(()=>rec?.stop().catch(warn),limit*1000)
 }catch(e){stream.getTracks().forEach(t=>t.stop());ctx?.close().catch(()=>{});throw e}
}
let pendingClip=null
async function storeAudio(blob){
 const k=question().id
 const upload=async()=>{D.answers[k]=await api(D.id+'/audio/'+k,blob);delete D.ai[k];D.jobError='';setStatus('Saved locally');renderQuestion(false);pendingClip=null}
 pendingClip=upload;setStatus('Saving recording…');await upload()
}
async function importAudio(file){
 if(!file||busy||!active||rec)return
 cancelPrep();busy=true
 try{
  if(file.size>16000000)throw Error('Choose a file smaller than 16 MB.')
  const decoder=new OfflineAudioContext(1,1,16000)
  const decoded=await decoder.decodeAudioData(await file.arrayBuffer())
  if(decoded.duration<.25||decoded.duration>question().limit+.08)throw Error('Choose an audio clip between 0.25 and '+question().limit+' seconds.')
  await storeAudio(pcm(decoded))
 }finally{busy=false}
}
document.addEventListener('change',e=>{if(e.target.id==='upload')importAudio(e.target.files[0]).catch(warn)})
async function pauseMedia(){
 cancelPrep();stopPlaying()
 if(rec)await rec.stop()
 if(pendingClip)await pendingClip()
}

function explain(q,a){
 if(!filled(a))return 'No response'
 const t=q.type
 if(t==='hi')return a.slice().sort((x,y)=>x-y).map(i=>q.text.split(' ')[i]+' ('+(i+1)+')').join(' · ')
 if(['ro','rc','rm','lc','lm','mw'].includes(t))return a.map(i=>q.options[i]).join('\n')
 if(Array.isArray(a))return a.map((x,i)=>(i+1)+'. '+(x||'—')).join('   ')
 return a
}
function reviewItem(q,i){
 const m=D.marks[q.id],a=D.answers[q.id],ai=D.ai[q.id]
 const group=(title,txt)=>`<div><div class="sub">${title}</div><p class="source">${esc(txt)}</p></div>`
 return `<details><summary class="item">${tile(q.skill)}<div class="info">${i+1}. ${q.title}<small>${home.skills[q.skill]} · ${time(D.spent[q.id]||0)}</small></div>
 <span class="status ${!m.attempted?'muted':m.score===m.max?'yes':'no'}">${!m.attempted?'Skipped':m.max?m.score+' / '+m.max:q.limit?'Recorded':'Written'}</span>${icon('down','chev')}</summary>
 <div class="reviewbody pile"><p class="muted">${q.guide}</p>
 ${source(q)}${q.ask?group('Question',q.ask):''}
 ${q.clip?`<div>${q.speaker?`<p class="muted small" style="margin-bottom:10px">${icon('wave')} ${esc(q.speaker)} · ${esc(q.accent)} English</p>`:''}${group('Prompt transcript',q.audio+(q.type==='mw'?' …':''))}<audio controls preload="none" src="${q.clip}"></audio></div>`:''}
 ${q.limit&&a?`<div><div class="sub">Your recording</div><audio controls preload="none" src="${audioUrl(q.id)}"></audio><a class="small" href="${audioUrl(q.id)}" download="${q.id}.wav">Save WAV</a></div>`:group('Your response',explain(q,a))}
 ${ai?.transcript?group('Automatic transcript · may contain errors',ai.transcript):''}
 ${q.ref?(q.ref!==q.text&&q.ref!==q.audio?group(q.type==='di'?'Key features':'Sample response',q.ref):''):group('Answer key',explain(q,q.answer))}
 ${feedback(q)}${m.tip?`<div class="callout">${esc(m.tip)}</div>`:''}${ai?.feedback?`<div class="callout green"><b>Model feedback</b><p>${esc(ai.feedback)}</p></div>`:''}
 </div></details>`
}
const usage='<a href="https://chatgpt.com/settings/usage" target="_blank" rel="noreferrer">Manage usage</a>'
const account=()=>home.config.plan.accounts.find(a=>a.active)
function setupHint(){
 if(home.config.legacy)return '<p class="callout">Your server is missing the new feedback settings. Close the old CorePrep terminal and this tab. Run Start-CorePrep.bat in the updated folder and use the new tab it opens. Your saved attempts stay on this computer.</p>'
 return '<p class="callout">Close CorePrep, run <b>Setup-Feedback.bat</b> once, then restart. On Mac or Linux, follow the feedback steps in README.md.</p>'
}
function planOptions(){
 const {plan,local}=home.config
 return `<div><h3>Use your ChatGPT plan</h3><p class="muted small">Eligible reviews use your shared allowance or enabled credits. Your recordings stay here. Only text goes to ChatGPT.</p></div>
 ${!local||!plan.ready?setupHint():''}
 ${plan.connected?`<p>Using ChatGPT plan · ${esc(account().label)} · ${usage}</p>${btn('disconnect','Sign out','btn ghost')}`:plan.ready?`
 ${plan.accounts.map((a,i)=>btn('connect:'+i,'Reconnect '+esc(a.label),'btn ghost')).join('')}
 ${btn('connect','Continue with ChatGPT','btn connect')}` : ''}
 <small>${local?'Local Whisper installed · English':'Local transcription unavailable'}</small>`
}
function feedback(q,practice=false){
 const a=D.answers[q.id], ai=D.ai[q.id], m=ai?.metrics, c=home.config
 const form=D.marks?.[q.id]?.form
 const row=(name,score,reason)=>`<div class="trait"><strong>${esc(name)} · ${esc(score)}</strong><p>${esc(reason)}</p></div>`
 let html=''
 if(form!==undefined)html+=row('Form',form+'/2',form===0?'Outside the accepted length or format. Revise before scoring other traits.':'Estimated from word count and formatting.')
 if(m){
  const edits=m.edits?.map(([kind,ref,said])=>kind==='match'?esc(ref):
    `<mark>${kind==='missing'?'Missing '+esc(ref):kind==='added'?'Extra '+esc(said):esc(ref)+' → '+esc(said)}</mark>`).join(' ')
  html+=`<div class="speechReport"><h3>Recording analysis</h3>
  ${edits?`<b>Estimated content · ${m.content}/${m.maximum}</b><p class="small">${m.errors} word differences · Expected → heard</p><p class="diff">${edits}</p>`:''}
  ${q.type!=='as'?`<b>${m.wpm} words/min · ${m.gaps.length} gaps of 0.6s or more</b>
  <p>${m.gaps.map(([at,d])=>'At '+at+'s ('+d+'s)').join(' · ')||'No long gaps detected between words.'}</p>
  ${m.repeated.length?`<p>Possible repeats · ${esc(m.repeated.join(', '))}</p>`:''}
  <p><b>Listen back</b> · Check word endings and stress. Do pauses fall between ideas? ${m.replay.length?'Double-check '+esc(m.replay.join(', '))+'. The transcript is uncertain here.':''}</p>`:''}
  <small>Whisper can miss or change words. Timing is approximate. Pronunciation and fluency need listening review.</small></div>`
 }
 if(practice&&ai?.transcript)html+=row('Transcript','Whisper',ai.transcript)
 if(ai?.traits)for(const [name,[n,cap,reason]] of Object.entries(ai.traits))html+=row(name+' estimate',n+'/'+cap,reason)
 if(ai?.gated)html+='<p>Estimated task result · 0. Check content and form first.</p>'
 if(practice&&ai?.feedback)html+=row('Coaching','ChatGPT',ai.feedback)
 if(a&&!a.quiet&&q.limit&&(!m||(c.plan.connected&&!ai?.feedback))){
   if(D.job==='running')html+='<p role="status">Reviewing… The first transcription can take a minute.</p>'
   else if(!c.local)html+=practice?setupHint():''
   else html+=`<div class="actions">${!m?btn('local:'+q.id,'Check locally','btn light'):''}${c.plan.connected&&!ai?.feedback?btn('single:'+q.id,'Get instant feedback'):''}</div>`
 }
 if(practice&&D.job==='error')html+='<p class="callout warn">'+esc(D.jobError)+'</p>'
 return html
}
function coachBox(){
 const c=home.config
 const clips=D.quiz.filter(q=>q.limit&&D.answers[q.id]&&!D.answers[q.id].quiet)
 const pending=clips.some(q=>!D.ai[q.id]?.metrics)
 const eligible=D.quiz.some(q=>{const m=D.marks[q.id];return !D.ai[q.id]?.feedback&&m.attempted&&(q.limit?c.speech&&!m.quiet:!m.max||m.score<m.max)})
 const checked=Object.values(D.ai).filter(x=>x.feedback).length
 const running=D.job==='running'
 const msg=running?'Review in progress. Keep the local server open.':D.job==='error'?esc(D.jobError||'Review interrupted. Try again.'):checked?checked+' responses have coaching. Expand each question below.':clips.length&&!pending?'Speech checks saved. Expand the recordings below.':c.plan.connected?'Choose a review option.':c.model?'Review with your configured provider.':'Check speech locally or connect ChatGPT for coaching.'
 return `<div class="panel pile"><h3 class="line">${icon('spark')}Review & feedback</h3><p role="status">${msg}</p>
 ${c.plan.connected?`<p class="small">Using ChatGPT plan · ${usage}</p>`:''}
 ${pending&&!c.local&&!c.speech?setupHint():''}
 ${running?'':`<div class="actions">${pending&&c.local?btn('local','Check recordings locally','btn light'):''}
 ${eligible&&c.model?btn('coach',D.job==='error'?'Retry review':'Run review'):''}
 ${btn('settings',c.plan.connected?'Settings':'Set up feedback','btn ghost')}</div>`}</div>`
}
async function startFeedback(id,local){
 if(rec||pendingClip)throw Error('Finish saving your recording first.')
 if(active){cancelPrep();await save()}
 const data=await api(D.id+'/review'+(id?'/'+id:''),{local,account:account()?.id||''})
 modal.close()
 if(!active){results(data,true);return}
 D.job=data.job
 renderQuestion(false)
 watchFeedback()
}
function watchFeedback(){
 clearInterval(poll)
 const attempt=D
 poll=setInterval(async()=>{
  try{
   const next=await api(attempt.id)
   if(!active||D!==attempt||next.job==='running')return
   clearInterval(poll)
   Object.assign(D,{job:next.job,jobError:next.jobError,ai:next.ai})
   if(!rec&&question().limit)renderQuestion(false)
  }catch(e){clearInterval(poll);warn(e)}
 },1500)
}
function progress(){
 const sessions=home.history.filter(a=>a.finished&&a.reading).slice(0,5)
 return `<div class="panel pile"><h3>Practice progress</h3>
 ${sessions.length?sessions.map(a=>`<div class="row"><small>${date(a.finished)} · ${a.reading[2]} Read Aloud</small><strong>${a.reading[0]}/${a.reading[1]} content points</strong></div>`).join(''):'<p class="small muted">Check your recordings to track Read Aloud content across sessions.</p>'}
 <h3>Official score targets</h3>
 <table><thead><tr><th>CLB</th><th>Speak</th><th>Write</th><th>Read</th><th>Listen</th></tr></thead><tbody>
 <tr><td>9</td><td>84</td><td>88</td><td>78</td><td>82</td></tr>
 <tr><td>10</td><td>89</td><td>90</td><td>88</td><td>89</td></tr></tbody></table>
 <small>Minimum official PTE Core scores. Practice points cannot predict your CLB.</small>${targets()}</div>`
}
function breakdown(){
 if(D.mode!=='mock')return ''
 return '<div class="list">'+home.skills.map((name,i)=>{
  const rows=D.quiz.filter(q=>q.skill===i).map(q=>D.marks[q.id])
  const answered=rows.filter(m=>m.attempted).length
  const max=rows.reduce((n,m)=>n+m.max,0),points=rows.reduce((n,m)=>n+m.score,0)
  return `<div class="item">${tile(i)}<div class="info">${name}<small>${answered} / ${rows.length} answered</small></div><span class="muted small">${max?points+' / '+max+' key points':i?'Written responses':'Recordings'}</span></div>`
 }).join('')+'</div>'
}
function recommendation(){
 const issues=new Map()
 for(const q of D.quiz){
  const m=D.marks[q.id]
  if(!m.attempted)continue
  const entry=issues.get(q.type)||{count:0,lost:0,q}
  entry.count++
  if(m.max)entry.lost+=m.max-m.score
  else if(m.quiet)entry.lost+=1
  else if(q.low&&m.tip&&!m.tip.includes('Within the'))entry.lost+=1
  issues.set(q.type,entry)
 }
 const item=[...issues.values()].sort((a,b)=>b.lost-a.lost)[0]
 if(!item?.lost)return ''
 const q=item.q
 const tip=q.limit?'Your audio was very quiet. Check your microphone before trying the task again.':q.low?'Check your response length against the target before submitting.':item.lost+' answer key point'+(item.lost===1?'':'s')+' missed in this task type.'
 return `<div class="callout"><p><strong>Practise next · ${q.title}</strong></p><p>${tip}</p>${btn('drill:'+q.type,'Try the next set '+icon('arrow'),'link','style="margin-top:9px"')}</div>`
}
function results(data,keep=false){
 data.ai??={}
 const opened=keep?[...document.querySelectorAll('details')].map(x=>x.open):[]
 D=data;active=false;clearInterval(interval);clearInterval(poll);view='history';nav();page.className='quiz'
 const summary=Object.values(D.marks),points=summary.reduce((n,r)=>n+r.score,0),max=summary.reduce((n,r)=>n+r.max,0)
 const stat=(n,t)=>`<div class="stats panel"><b>${n}</b><p>${t}</p></div>`
 page.innerHTML=`<div class="pile">${btn('history',icon('back')+'All results','link','style="justify-self:start"')}
 <div class="row"><div><h1>${D.name}</h1><p class="muted small">Submitted ${date(D.finished)} · Set ${setNumber(D.form)}</p></div>${btn('again','Try again','btn ghost')}</div>
 <div class="grid3">${stat(completed()+' / '+D.ids.length,'Answered')}${stat(max?points+' / '+max:summary.filter(m=>m.attempted).length,max?'Answer key points':'Responses to review')}${stat(time(D.elapsed),'Time spent')}</div>
 <p class="small muted">${max?'Points cover answer-key tasks, including unanswered items. ':''}Writing and speech receive separate feedback. Practice results do not predict your PTE or CLB score.</p>
 ${breakdown()}${recommendation()}${coachBox()}${report()}<h2>Question review</h2><div class="list">${D.quiz.map(reviewItem).join('')}</div></div>${footer}`
 if(!keep){scrollTo(0,0);if(D.quiz.length<=3)$('details').open=true}
 else document.querySelectorAll('details').forEach((el,i)=>el.open=opened[i])
 if(D.job==='running')poll=setInterval(async()=>{
  try{const next=await api(data.id);if(next.id===D.id&&view==='history'&&$('.reviewbody')&&next.job!=='running')results(next,true)}
  catch(e){clearInterval(poll);warn(e)}
 },3000)
}
function reorder(from,to){
 const q=question(),a=[...(D.answers[q.id]||q.options.map((_,i)=>i))]
 a.splice(to,0,a.splice(from,1)[0]);change(a,true)
}
function blank(i,value){
 const q=question(),a=[...(D.answers[q.id]||Array(q.text.split('___').length-1).fill(''))]
 if(q.type==='rb'&&value&&a.includes(value))return
 a[i]=value;selection='';change(a,q.type==='rb')
}
async function route(a,id){
 if(busy)return
 busy=true
 try{
 switch(a){
 case 'practice':case 'mocks':case 'history':setup=null;await show(a);break
 case 'clearScores':localStorage.removeItem('coreprepOfficial');renderHistory();break
 case 'targets':{
 const values={}
 for(const field of document.querySelectorAll('[data-official]')){
  if(!field.reportValidity())return
  if(field.value)values[home.skills[+field.dataset.official]]=field.valueAsNumber
 }
 localStorage.setItem('coreprepOfficial',JSON.stringify(values));renderHistory();toast('Scores saved in this browser');break}
 case 'connect':{
 const button=home.config.plan.accounts[id]
 const response=await api('connect',{account:button?.id||''})
 location.assign(response.url);break}
 case 'disconnect':{
 const response=await api('disconnect',{})
 home=await api('home')
 if($('.reviewbody'))results(D,true)
 settings()
 if(!response.revoked)warn(Error('Signed out here. Revocation unconfirmed. Disconnect CorePrep in ChatGPT settings.'))
 break}
 case 'local':await startFeedback(id,true);break
 case 'settings':settings();break
 case 'prefs':localStorage.timed=$('#timedDefault').checked?'1':'0';modal.close();toast('Settings saved');break
 case 'close':modal.close();break
 case 'device':if(setup&&$('#set'))setup.form=+$('#set').value;showDevice();break
 case 'deviceDone':cleanup();if(setup)startOptions(setup.skill,setup.type,setup.form);else modal.close();break
 case 'extra':extraOptions(+id);break
 case 'writing':extraOptions(1,id);break
 case 'resumeExtra':{const d=await api(id);modal.close();launch(d);break}
 case 'mockfilter':mockFilter=['All','Not started','In progress','Completed'][+id];mocks();break
 case 'mock':startOptions(null,'',+id);break
 case 'module':startOptions(+id);break
 case 'drill':if(D.extra)extraOptions(D.skill,D.skill===1?id:'',D.form%home.extras[D.skill].length+1);else startOptions(home.types.find(t=>t.key===id).skill,id,D.form%sets().length+1);break
 case 'task':startOptions(home.types.find(t=>t.key===id).skill,id);break
 case 'filter':filter=+id;expanded=false;bank();break
 case 'expand':expanded=!expanded;bank();break
 case 'start':{
 const data=await api('start',{...setup,form:setup.extra?setup.form:+$('#set').value,timed:!!$('#timed')?.checked})
 setup=null;modal.close();launch(data);break}
 case 'open':{const d=await api(id);d.finished?results(d):launch(d);break}
 case 'delete':openDialog(body('Delete attempt?',`<p>This removes the saved answers, feedback and recordings for this attempt from the app. This cannot be undone.</p><div class="actions">${btn('close','Cancel','btn ghost')}${btn('remove:'+id,'Delete attempt','btn danger')}</div>`));break
 case 'remove':await api(id+'/delete',{});modal.close();await show('history');break
 case 'word':{let w=question().options[+id];selection=selection===w?'':w;renderQuestion(false);break}
 case 'gap':blank(+id,selection);break
 case 'up':case 'down':reorder(+id,+id+(a==='up'?-1:1));break
 case 'keep':reorder(0,0);break
 case 'hi':{const k=question().id,v=D.answers[k]||[];change(v.includes(+id)?v.filter(i=>i!==+id):[...v,+id],true);break}
 case 'play':await playPrompt();break
 case 'upload':if(!rec&&!playing)$('#upload').click();else toast('Stop the audio first.');break
 case 'record':await record();break
 case 'prep':{
 if(rec||playing)throw Error('Finish the current audio first.')
 if(preparing){cancelPrep();break}
 let n=question().prep;const b=$('#prep');b.textContent='Prepare · '+n+'s'
 preparing=setInterval(()=>{b.textContent='Prepare · '+(--n)+'s';if(!n){cancelPrep();route('record').catch(warn)}},1000);break}
 case 'exit':await pauseMedia();await save();clearInterval(interval);await show('practice');break
 case 'move':{
 await pauseMedia()
 if(+id>=D.ids.length){results(await save(true));break}
 const old=D.pos
 D.pos=+id
 try{await save()}catch(e){D.pos=old;throw e}
 renderQuestion();break}
 case 'submit':
 await pauseMedia()
 openDialog(body('Submit your answers?',`<p>You have answered <strong>${completed()} of ${D.ids.length}</strong> questions. You can review the attempt after submitting. Answers will be locked.</p>
 <div class="actions">${btn('close','Keep practising','btn ghost')}${btn('finish','Submit & review')}</div>`));break
 case 'finish':{const data=await save(true);modal.close();results(data);break}
 case 'again':if(D.extra)extraOptions(D.skill,D.type,D.form);else startOptions(D.skill,D.type,D.form);break
 case 'single':
 case 'coach':{
 if(rec||pendingClip)throw Error('Finish recording first.')
 if(home.config.plan.connected){
 openDialog(body('Use your ChatGPT plan?',`<p>Whisper runs locally. Send ${id?'this transcript and prompt':'transcripts, written responses, missed questions and answer keys'} to ChatGPT for coaching?</p><p class="small">Uses your allowance or enabled credits. ${usage}</p><div class="actions">${btn('close','Cancel','btn ghost')}${btn('review'+(id?':'+id:''),'Run review')}</div>`))
 break
 }
 const c=home.config
 openDialog(body('Run model review?',`<p>Prompts, relevant answers and keys will be sent to <strong>${esc(c.host)}</strong>. ${c.speech?'Non-quiet recordings will be sent to '+esc(c.speechHost)+' for transcription. The reviewer receives the transcripts.':'Recordings stay on this computer.'}</p><p class="callout">Your provider may charge for requests. Feedback may contain mistakes.</p><div class="actions">${btn('close','Cancel','btn ghost')}${btn('review','Run review')}</div>`));break}
 case 'review':await startFeedback(id,false);break
 case 'retry':await show('practice');break
 }
 }finally{busy=false}
}
document.addEventListener('click',e=>{
 const el=e.target.closest('[data-act]')
 if(el&&!el.disabled)route(...el.dataset.act.split(':')).catch(warn)
})
modal.addEventListener('close',()=>{if(device)cleanup();setup=null})
document.addEventListener('input',e=>{
 if(!active)return
 const input=e.target
 if(input.id==='writing'){change(input.value);wordCount()}
 if(input.dataset.gap!==undefined)blank(+input.dataset.gap,input.value)
 if(input.name==='option')change([...document.querySelectorAll('[name=option]:checked')].map(x=>+x.value))
})
document.addEventListener('dragstart',e=>{
 const t=e.target.closest('[draggable=true]')
 if(t)e.dataTransfer.setData('text/plain',t.dataset.word!=null?'w'+t.dataset.word:'i'+t.dataset.index)
})
document.addEventListener('dragover',e=>{if(e.target.closest('.gap,.order'))e.preventDefault()})
document.addEventListener('drop',e=>{
 const t=e.target.closest('.gap,.order');if(!t)return
 e.preventDefault()
 const source=e.dataTransfer.getData('text/plain')
 if(/^i[0-3]$/.test(source)&&t.dataset.index!=null)reorder(+source.slice(1),+t.dataset.index)
 if(/^w[0-9]$/.test(source)&&t.dataset.gap!=null)blank(+t.dataset.gap,question().options[+source.slice(1)]||'')
})
window.addEventListener('beforeunload',e=>{if(active&&(rec||pendingClip||$('#saved')?.textContent!=='Saved locally')){e.preventDefault();e.returnValue=''}})
const authState=location.hash.slice(1)
if(authState)window.history.replaceState(null,'','/')
show(authState?'history':'practice').then(()=>{
 if(authState==='welcome')openDialog(body('You’re using your ChatGPT plan',`<p>Eligible CorePrep reviews use your ChatGPT allowance or enabled credits. ${usage}</p>${btn('close','Got it')}`))
 if(authState==='connected')toast('ChatGPT connected')
 if(authState==='failed'){settings();warn(Error('Unable to connect. Check eligibility, permissions and connection, then retry.'))}
}).catch(e=>{page.innerHTML=`<div class="panel pile"><h2>Start the local server to open CorePrep</h2><p>Open the launcher in your extracted app folder, then return here.</p>${btn('retry','Retry')}</div>`;warn(e)})
function report(){
 const entries=Object.entries(D.ai)
 const reviewed=entries.filter(([,a])=>a.feedback).length
 const readings=entries.filter(([k,a])=>a.metrics?.maximum&&k.includes('ra'))
 const total=field=>readings.reduce((n,[,a])=>n+a.metrics[field],0)
 const practice=[]
 for(const [k,a] of entries){
   const q=D.quiz.find(x=>x.id===k)
   if(!q)continue
   if(a.metrics?.errors)practice.push([q,'Replay the highlighted differences and repeat the phrase.'])
   if(a.metrics?.gaps.length)practice.push([q,'Check whether longer gaps match natural phrase boundaries.'])
   for(const [trait,[points,cap,reason]] of Object.entries(a.traits||{})){
     if(points<cap)practice.push([q,trait+' · '+reason])
   }
 }
 if(!reviewed&&!readings.length&&!practice.length)return ''
 return `<div class="panel pile"><h3>Session report</h3>
 ${readings.length?`<p>Read Aloud · ${total('content')}/${total('maximum')} estimated content points across ${readings.length} recordings.</p>`:''}
 ${reviewed?`<p>Coaching available on ${reviewed} responses.</p>`:''}
 ${practice.slice(0,3).map(([q,tip])=>`<div class="trait"><b>${esc(q.title)} · Question ${D.ids.indexOf(q.id)+1}</b><p>${esc(tip)}</p></div>`).join('')}</div>`
}
function targets(){
 const scores=JSON.parse(localStorage.getItem('coreprepOfficial')||'{}')
 return `<div class="pile"><p class="small">Enter official results to check your target gaps. These values stay in this browser.</p>
 <div class="targetScores">${home.skills.map((name,i)=>{
  const value=scores[name],nine=[84,88,78,82][i],ten=[89,90,88,89][i]
  return `<label>${name}<input aria-label="Official ${name}" min="10" max="90" type="number" value="${esc(value)}" data-official="${i}"><small>${!value?'':value>=ten?'CLB 10':value>=nine?'CLB 9 · '+(ten-value)+' to 10':(nine-value)+' to CLB 9'}</small></label>`
 }).join('')}</div><div class="actions">${btn('targets','Save scores','btn light')}${btn('clearScores','Clear','link')}</div></div>`
}
