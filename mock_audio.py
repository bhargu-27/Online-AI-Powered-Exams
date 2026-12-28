"""Offline neural prompt audio. Downloads only at explicit setup, never sends learner data."""
import hashlib
import io
import os
import shutil
import tempfile
import threading
import wave
from importlib.util import find_spec
from pathlib import Path
from urllib.request import urlopen

ROOT=Path(os.getenv('COREPREP_DATA',Path.home()/'.coreprep'))/'prompt-voices'
FILES={
    'kokoro-v1.0.int8.onnx':'6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb',
    'voices-v1.0.bin':'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
URL='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
VOICES='af_heart bf_emma am_michael bm_george af_bella bf_isabella am_echo bm_daniel af_kore bf_alice am_puck bm_fable'.split()
_lock=threading.Lock()
_engine=None

def speaker(key):
    voice=VOICES[int(hashlib.sha256(key.encode()).hexdigest()[:8],16)%len(VOICES)]
    return dict(voice_id=voice,name=voice[3:].title(),accent='British' if voice[0]=='b' else 'American')

def available():
    return bool(find_spec('kokoro_onnx')) and all((ROOT/f).is_file() for f in FILES)

def verify(path,digest):
    if not path.exists():return False
    h=hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda:src.read(1024*1024),b''):h.update(block)
    return h.hexdigest()==digest

def install():
    ROOT.mkdir(parents=True,exist_ok=True)
    for name,digest in FILES.items():
        if verify(ROOT/name,digest):continue
        print('Downloading',name,flush=True)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            path=Path(tmp)/name
            with urlopen(URL+name,timeout=120) as source,path.open('wb') as dest:
                shutil.copyfileobj(source,dest)
            if not verify(path,digest):raise ValueError('Incomplete model download. Run setup again.')
            path.replace(ROOT/name)
    engine()

def engine():
    global _engine
    if _engine is None:
        import onnxruntime as ort
        from kokoro_onnx import Kokoro
        model,voices=[str(ROOT/f) for f in FILES]
        opts=ort.SessionOptions()
        opts.intra_op_num_threads=2
        opts.inter_op_num_threads=1
        session=ort.InferenceSession(model,opts,providers=['CPUExecutionProvider'])
        _engine=Kokoro.from_session(session,voices)
    return _engine

def prompt(q):
    voice=speaker(q['id'])['voice_id']
    digest=hashlib.sha256(('1'+voice+q['type']+q['audio']).encode()).hexdigest()
    path=ROOT/'cache'/(digest+'.wav')
    if path.exists():return path.read_bytes()
    with _lock:
        if path.exists():return path.read_bytes()
        import numpy as np
        samples,rate=engine().create(q['audio'],voice=voice,lang='en-gb' if voice[0]=='b' else 'en-us',speed=.97)
        if not len(samples) or not np.isfinite(samples).all():raise ValueError('Empty audio')
        if q['type']=='mw':
            beep=.18*np.sin(2*np.pi*800*np.arange(rate//3)/rate)
            samples=np.concatenate((samples,np.zeros(rate//8),beep))
        buf=io.BytesIO()
        with wave.open(buf,'wb') as out:
            out.setparams((1,2,rate,0,'NONE','not compressed'))
            out.writeframes((np.clip(samples,-1,1)*32000).astype('<i2').tobytes())
        data=buf.getvalue()
        path.parent.mkdir(exist_ok=True,parents=True)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name,path)
        return data

if __name__=='__main__':
    install()
    from questions import BANK
    prompt(BANK['3rs1'])
    print('Mock voices ready.')
