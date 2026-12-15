function buildDeck(count,text){
 const pages=Array.from({length:count},(_,i)=>[{type:'page',page:i+1}])
 let total=0
 text.split(/\r?\n/).forEach((line,i)=>{
  if(!line.trim())return
  const match=line.trim().match(/^(\d+)\s*\|\s*(.+)$/)
  if(!match)throw Error('Line '+(i+1)+' needs a page number | question.')
  const page=Number(match[1]),question=match[2].trim()
  if(page<1||page>count)throw Error('Line '+(i+1)+' refers to a page outside 1–'+count+'.')
  if(!question||question.length>180)throw Error('Line '+(i+1)+' needs a question of 1–180 characters.')
  if(++total>100)throw Error('Use up to 100 questions.')
  pages[page-1].push({type:'poll',page,question,answer:''})
 })
 const items=pages.flat()
 const polls=items.filter(t=>t.type==='poll')
 polls.forEach((p,i)=>p.number=i+1)
 if(total)items.push({type:'summary',page:count})
 return {items,polls}
}
function direction(cmd){
 return {right:[1,0],go:[1,0],left:[-1,0],up:[0,-1],down:[0,1]}[cmd]
}
if(typeof module!=='undefined')module.exports={buildDeck,direction}
