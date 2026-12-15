// Split mono 16 kHz sound into separate words using 20 ms frames.
class Segmenter {
  constructor(emit, gap=6) {
    this.emit=emit
    this.gap=gap
    this.floor=.001
    this.frame=new Float32Array(320)
    this.pos=0
    this.reset()
  }
  reset(){
    this.frames=[]
    this.quiet=0
    this.voiced=0
  }
  push(samples){
    for(const sample of samples){
      this.frame[this.pos++]=Math.max(-1,Math.min(1,sample))
      if(this.pos===320){
        this.step(this.frame)
        this.frame=new Float32Array(320)
        this.pos=0
      }
    }
  }
  step(frame){
    let power=0
    for(const v of frame) power+=v*v
    const rms=Math.sqrt(power/320)
    const loud=rms>Math.max(.004,this.floor*(this.voiced?2:3))
    if(!loud && !this.voiced) this.floor=.95*this.floor+.05*rms
    if(loud){this.voiced++;this.quiet=0}
    else this.quiet++
    // Hold only the first second of continuous speech and reject long phrases.
    if(this.frames.length<50)this.frames.push(frame)
    if(!this.voiced){
      if(this.frames.length>5)this.frames.shift()
      return
    }
    if(this.quiet<this.gap)return
    if(this.voiced>=4 && this.voiced<=50){
      const word=new Float32Array(16000)
      const offset=Math.floor((50-this.frames.length)/2)*320
      this.frames.forEach((part,i)=>word.set(part,offset+i*320))
      this.emit(word)
    }
    this.reset()
  }
}
if(typeof module!=='undefined') module.exports=Segmenter
else globalThis.Segmenter=Segmenter
