import time
import numpy as np
from flask import Flask, request, render_template
from models.inference import predict_word, threshold

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64000

@app.get('/')
def home():
    return render_template('index.html', threshold=threshold)

@app.errorhandler(413)
def oversized(error):
    return {'error':'Audio window too long'},413

@app.post('/predict')
def predict():
    start=time.perf_counter()
    if request.mimetype!='application/octet-stream':
        return {'error':'Expected 16 kHz mono float32 audio'},415
    raw=request.get_data()
    if len(raw)!=64000:
        return {'error':'Send exactly one second of audio'},400
    wave=np.frombuffer(raw,dtype='<f4').copy()
    if not np.isfinite(wave).all() or abs(wave).max()>1.01:
        return {'error':'Invalid amplitude'},400
    label, scores = predict_word(wave)
    return dict(label=label, score=max(scores), p=scores,
                rms=float(np.sqrt(np.mean(wave**2))), ms=(time.perf_counter()-start)*1000)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5555, threaded=False)
