// Read mono float32 samples from Python and return one segmented window.
const fs=require('node:fs')
const Segmenter=require('../../static/segment.js')
const frames=new Float32Array(48000)
const bytes=fs.readFileSync(0)
frames.set(new Float32Array(bytes.buffer,bytes.byteOffset,bytes.length/4),16000)
const windows=[]
new Segmenter(word=>windows.push(word)).push(frames)
if(windows.length!==1)throw Error('Expected one window, got '+windows.length)
process.stdout.write(Buffer.from(windows[0].buffer))
