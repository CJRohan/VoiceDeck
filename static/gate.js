// Only a second, separate stop within five seconds can release the microphone.
function createGate(threshold){
  if(!Number.isFinite(threshold)||threshold<0||threshold>1)throw Error('Invalid command threshold')
  let until=0
  return ({label,score},now=Date.now())=>{
    if(!Number.isFinite(score)||score<threshold||!['yes','no','left','right','up','down','go','stop','on','off'].includes(label))return ''
    if(label==='stop'){
      if(now<until){until=0;return 'stop'}
      until=now+5000
      return 'confirm'
    }
    until=0
    return label
  }
}
if(typeof module!=='undefined')module.exports=createGate
