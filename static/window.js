import './segment.js'
class WordBuffer extends AudioWorkletProcessor {
  constructor(){
    super()
    this.split=new globalThis.Segmenter(word=>this.port.postMessage(word))
  }
  process(inputs){
    const channel=inputs[0][0]
    if(channel)this.split.push(channel)
    return true
  }
}
registerProcessor('word-buffer',WordBuffer)
