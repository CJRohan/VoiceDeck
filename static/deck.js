import * as pdfjs from './vendor/pdf.min.mjs'
const vendor='/static/vendor/'
pdfjs.GlobalWorkerOptions.workerSrc=vendor+'pdf.worker.min.mjs'
const el=q=>document.querySelector(q),mic=el('#mic'),statusLine=el('#status')
const stage=el('#stage'),setup=el('#setup')
let session,doc,deck,index=0,busy=false,queue=[],loading=false
const current=()=>deck.items[index]
const make=(tag,text)=>{const e=document.createElement(tag);e.textContent=text;return e}
function hint(){
 const t=current()
 el('#hint').textContent=t.type==='summary'?'Go to restart and clear answers':t.type==='poll'?
  (t.answer?'Say “go” to continue, or change your answer':'Say “yes” or “no”, then “go”'):
  deck.items[index+1]?.type==='poll'?'Say “go” to open the poll':index===deck.items.length-1?'Go to restart':'Say “right” or “down” to advance'
 el('#position').textContent=t.type==='summary'?'Poll summary':t.type==='poll'?'Poll '+t.number+' / '+deck.polls.length+' · after page '+t.page:'Page '+t.page+' / '+doc.numPages
 el('#progress').style.width=(100*(index+1)/deck.items.length)+'%'
 el('#prev').disabled=index===0
 el('#next').textContent=index===deck.items.length-1?'Go ↻':'Right →'
}
async function render(pdf,item,set){
 const sheet=make('div','')
 sheet.className='sheet'
 if(item.type==='page'){
  const page=await pdf.getPage(item.page)
  const natural=page.getViewport({scale:1})
  const scale=Math.min(2200/natural.width,1500/natural.height)
  const viewport=page.getViewport({scale})
  const canvas=document.createElement('canvas')
  canvas.width=Math.ceil(viewport.width);canvas.height=Math.ceil(viewport.height)
  canvas.setAttribute('aria-label','PDF page '+item.page)
  await page.render({canvasContext:canvas.getContext('2d'),viewport}).promise
  sheet.append(canvas)
  page.cleanup()
 }else if(item.type==='poll'){
  const body=make('section','')
  body.className='poll'
  const title=make('h1',item.question)
  if(item.question.length>100)title.style.fontSize='3.3cqw'
  body.append(make('small','POLL  /  '+item.number+' OF '+set.polls.length),title)
  for(const word of ['yes','no']){
   const button=make('button',word==='yes'?'Yes':'No')
   button.setAttribute('aria-pressed',String(word===item.answer))
   button.onclick=()=>command(word)
   body.append(button)
  }
  body.append(make('p','Choose one response. Say “go” when you are ready.'))
  sheet.append(body)
 }else{
  const body=make('section','')
  body.className='summary'
  body.tabIndex=0
  body.append(make('small','SESSION SUMMARY'),make('h1',set.polls.filter(p=>p.answer).length+' of '+set.polls.length+' answered'))
  for(const p of set.polls){
   const row=make('p','')
   row.append(make('span',p.number+'. '+p.question),make('b',p.answer||'Skipped'))
   body.append(row)
  }
  sheet.append(body)
 }
 return sheet
}
async function present(pdfBytes,text,name){
 let nextDoc,task
 try{
  task=pdfjs.getDocument({data:pdfBytes,cMapUrl:vendor+'cmaps/',cMapPacked:true,standardFontDataUrl:vendor+'standard_fonts/',wasmUrl:vendor+'wasm/',iccUrl:vendor+'iccs/',isEvalSupported:false})
  task.onPassword=()=>task.destroy()
  nextDoc=await task.promise
  const nextDeck=buildDeck(nextDoc.numPages,text)
  const first=await render(nextDoc,nextDeck.items[0],nextDeck)
  const old=doc
  doc=nextDoc;deck=nextDeck;index=0
  stage.replaceChildren(first)
  el('#name').textContent=name
  hint()
  old?.destroy()
 }catch(err){
  task?.destroy()
  throw Error(/^(Line |Use up to)/.test(err.message)?err.message:'Cannot open this PDF. Choose a readable, unlocked PDF.')
 }
}
async function navigate(cmd){
 const [dx,dy]=direction(cmd)
 let next=index+dx+dy
 const restart=next===deck.items.length&&cmd==='go'
 if(restart)next=0
 if(next<0||next>=deck.items.length)return
 const incoming=await render(doc,deck.items[next],deck)
 if(restart)deck.polls.forEach(p=>p.answer='')
 const outgoing=stage.firstChild
 stage.append(incoming)
 index=next;hint()
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches){
  const transform=n=>'translate('+dx*100*n+'%,'+dy*100*n+'%)'
  const opt={duration:310,easing:'cubic-bezier(.22,.65,.25,1)',fill:'forwards'}
  await Promise.all([outgoing.animate([{transform:transform(0)},{transform:transform(-1)}],opt).finished,
   incoming.animate([{transform:transform(1)},{transform:transform(0)}],opt).finished])
  incoming.getAnimations().forEach(a=>a.cancel())
 }
 outgoing.remove()
}
async function command(cmd){
 if(!deck||setup.open||loading)return
 if(queue.length>=6)return
 queue.push(cmd)
 if(busy)return
 busy=true
 try{
  while(queue.length){
   const word=queue.shift()
   if(direction(word))await navigate(word)
   else if((word==='yes'||word==='no')&&current().type==='poll'){
    current().answer=word
    stage.replaceChildren(await render(doc,current(),deck));hint()
   }else if(word==='on'||word==='off')el('#note').hidden=word==='off'
  }
 }catch{queue=[];el('#hint').textContent='Could not render that page. Try a different PDF.'}
 finally{busy=false}
}
el('#prev').onclick=()=>command('left')
el('#next').onclick=()=>command('go')
document.onkeydown=e=>{
 if(setup.open)return
 if(e.key==='Escape'){stop();return}
 const key={ArrowLeft:'left',ArrowUp:'up',ArrowDown:'down',ArrowRight:'right',g:'go',y:'yes',n:'no'}[e.key]
 if(key&&!e.metaKey&&!e.ctrlKey&&!e.altKey){e.preventDefault();if(!e.repeat)command(key)}
}
el('#full').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{el('#hint').textContent='Use the browser’s full-screen control.'}}
document.onfullscreenchange=()=>el('#full').textContent=document.fullscreenElement?'Exit full screen':'Full screen'
el('#load').onclick=()=>{
 if(busy||loading)return
 if(session)stop()
 el('#files').reset();el('#error').textContent=''
 setup.showModal()
}
el('#cancel').onclick=()=>setup.close()
setup.oncancel=e=>{if(loading)e.preventDefault()}
async function load(demo){
 if(loading)return
 loading=true
 mic.disabled=true
 el('#files').querySelectorAll('button').forEach(b=>b.disabled=true)
 el('#error').textContent=''
 try{
  if(demo){
   const [pdf,txt]=await Promise.all([fetch('/static/Voice_Deck_Guide.pdf'),fetch('/static/questions.txt')])
   if(!pdf.ok||!txt.ok)throw Error('Could not load the sample files.')
   await present(await pdf.arrayBuffer(),await txt.text(),'Voice Deck · Model guide')
  }else{
   const pdf=el('#pdf').files[0],txt=el('#txt').files[0]
   if(!pdf||!pdf.name.toLowerCase().endsWith('.pdf')||!pdf.size||pdf.size>100*1024*1024)throw Error('Choose a non-empty PDF up to 100 MB.')
   if(txt&&(!txt.name.toLowerCase().endsWith('.txt')||txt.size>65536))throw Error('Choose a .txt file up to 64 KB.')
   await present(await pdf.arrayBuffer(),txt?await txt.text():'',pdf.name)
  }
  if(setup.open)setup.close()
 }catch(e){el(setup.open?'#error':'#hint').textContent=e.message}
 finally{
  loading=false;mic.disabled=!deck
  el('#files').querySelectorAll('button').forEach(b=>b.disabled=false)
 }
}
el('#files').onsubmit=e=>{e.preventDefault();load(false)}
el('#demo').onclick=()=>load(true)
function stop(message='Microphone off'){
 const old=session
 session=null
 clearTimeout(old?.timer)
 old?.stream?.getTracks().forEach(track=>track.stop())
 old?.context?.close()
 mic.textContent='Start listening'
 statusLine.textContent=message
 el('#prompt').hidden=true
}
window.onpagehide=()=>stop()
function act(s,data){
 const action=s.gate(data)
 const score=(data.score*100).toFixed(1)+'%'
 statusLine.textContent=(action?'Accepted ':'Ignored ')+data.label+' · '+score+' — Voice control for PDF slides and yes/no polls'
 if(!action)return
 clearTimeout(s.timer)
 el('#prompt').hidden=action!=='confirm'
 switch(action){
  case 'confirm':
   s.timer=setTimeout(()=>{el('#prompt').hidden=true;statusLine.textContent='Listening…'},5000)
   break
  case 'stop':stop('Microphone off · confirmed');break
  default:command(action)
 }
}
async function predict(s,word){
 if(session!==s)return
 try{
  const res=await fetch('/predict',{method:'POST',headers:{'Content-Type':'application/octet-stream'},body:word,signal:AbortSignal.timeout(1500)})
  if(!res.ok)throw Error()
  const data=await res.json()
  if(session===s)act(s,data)
 }catch{if(session===s)stop('Prediction failed. Check local server.')}
}
mic.onclick=async()=>{
 if(session)return stop()
 const s=session={gate:createGate(Number(document.body.dataset.threshold)),queue:Promise.resolve(),pending:0}
 mic.textContent='Stop listening'
 statusLine.textContent='Starting…'
 try{
  const ctx=s.context=new AudioContext({sampleRate:16000})
  await ctx.resume()
  await ctx.audioWorklet.addModule('/static/window.js')
  if(session!==s)return
  const stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1}})
  if(session!==s)return stream.getTracks().forEach(t=>t.stop())
  s.stream=stream
  stream.getTracks()[0].onended=()=>{if(session===s)stop('Microphone disconnected')}
  const node=new AudioWorkletNode(ctx,'word-buffer')
  ctx.createMediaStreamSource(stream).connect(node).connect(ctx.destination)
  statusLine.textContent='Listening…'
  node.port.onmessage=e=>{
   if(session!==s)return
   if(s.pending>=3)return stop('Audio fell behind. Restart listening.')
   s.pending++
   s.queue=s.queue.then(()=>predict(s,e.data)).finally(()=>s.pending--)
  }
 }catch(err){if(session===s)stop('Microphone unavailable · '+err.name)}
}

load(true)
