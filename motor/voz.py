"""Voces: Kokoro-82M (Apache 2.0) en tu propia máquina, sin API ni costo. Cachea cada línea."""
import os, hashlib, subprocess, urllib.request, tarfile, numpy as np, soundfile as sf
AQUI=os.path.dirname(os.path.abspath(__file__)); BASE=os.path.join(AQUI,'..','modelos'); DIR=os.path.join(BASE,'kokoro-multi-lang-v1_0')
URL='https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/kokoro-multi-lang-v1_0.tar.bz2'
SR=48000
#            voz Kokoro, tono (semitonos), velocidad, volumen
VOCES=dict(narrador=(29,0,.93,1.), tilo=(29,6.5,.98,1.), pampa=(28,.6,.90,1.05), chispa=(28,5.5,.95,.95))
_s=None
def _cargar():
    global _s,_tok,_v,_ph
    if _s: return
    if not os.path.exists(DIR+'/model.onnx'):
        os.makedirs(BASE,exist_ok=True); f=BASE+'/k.tar.bz2'; print('Descargando la voz (una sola vez, ~330 MB)...'); subprocess.run(['curl','-sfL','-o',f,URL],check=True)
        with tarfile.open(f) as t: t.extractall(BASE,filter='data')
        os.remove(f)
    import onnxruntime as o, espeakng_loader, phonemizer
    from phonemizer.backend.espeak.wrapper import EspeakWrapper as W
    W.set_library(espeakng_loader.get_library_path()); W.set_data_path(espeakng_loader.get_data_path())
    _tok={}
    for l in open(DIR+'/tokens.txt',encoding='utf8'):
        l=l.rstrip('\n'); i=l.rfind(' '); _tok[l[:i]]=int(l[i+1:])
    _v=np.fromfile(DIR+'/voices.bin',dtype=np.float32).reshape(-1,510,1,256); _ph=phonemizer.phonemize; _s=o.InferenceSession(DIR+'/model.onnx')
def decir(quien,texto,cache,vel=1.):
    """Devuelve la línea como audio mono 48 kHz."""
    sid,st,ve,vol=VOCES[quien]; ve*=vel; k=hashlib.sha1(f'{sid}|{st}|{ve}|{texto}'.encode()).hexdigest()[:16]; f=f'{cache}/{k}.wav'
    if not os.path.exists(f):
        _cargar(); os.makedirs(cache,exist_ok=True)
        p=_ph(texto,'es-419',preserve_punctuation=True,with_stress=True,tie='^')
        for a,b in(('t^ʃ','ʧ'),('d^ʒ','ʤ'),('t^s','ʦ'),('^','')): p=p.replace(a,b)
        ids=[_tok[c] for c in p.strip() if c in _tok]
        a=_s.run(None,{'tokens':np.array([[0]+ids+[0]],dtype=np.int64),'style':_v[sid,len(ids)],'speed':np.array([ve],dtype=np.float32)})[0].ravel()
        sf.write(f+'.0.wav',a,24000); subprocess.run(['ffmpeg','-v','error','-y','-i',f+'.0.wav','-af',f'aresample={SR},rubberband=pitch={2**(st/12):.5f}:pitchq=quality',f],check=True); os.remove(f+'.0.wav')
    x,_=sf.read(f,dtype='float32'); i=np.where(np.abs(x)>.012)[0]; x=x[max(0,i[0]-1200):i[-1]+3600]
    r=np.sqrt(np.mean(x[np.abs(x)>.02]**2)); return x*(.13*vol/r)
