import time
import numpy as np
from flask import Flask, request, render_template
from src.inference import predict_word
from src.artifacts import threshold
from src.webio import read_audio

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
    wave, error = read_audio(request)
    if error:
        return error
    label, scores = predict_word(wave)
    return dict(label=label, score=max(scores), p=scores,
                rms=float(np.sqrt(np.mean(wave**2))), ms=(time.perf_counter()-start)*1000)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5555, threaded=False)
