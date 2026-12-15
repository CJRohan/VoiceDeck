import numpy as np

def read_audio(request):
    if request.mimetype!='application/octet-stream':
        return None, ({'error':'Expected 16 kHz mono float32 audio'},415)
    raw=request.get_data()
    if len(raw)!=64000:
        return None, ({'error':'Send exactly one second of audio'},400)
    wave=np.frombuffer(raw,dtype='<f4').copy()
    if not np.isfinite(wave).all() or abs(wave).max()>1.01:
        return None, ({'error':'Invalid amplitude'},400)
    return wave, None
