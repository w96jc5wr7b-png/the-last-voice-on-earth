"""Synthetic voice references (Kokoro, Apache-2.0). usage: WORK=dir uv run --no-project -p 3.12 --with kokoro-onnx,librosa,soundfile python refs.py"""
import os,numpy as np,soundfile as sf,librosa
os.chdir(os.environ['WORK']); os.makedirs('ref',exist_ok=True)
from kokoro_onnx import Kokoro
if not os.path.exists('models/kok/voices.npz'):
    import glob; np.savez('models/kok/voices.npz',**{os.path.basename(f)[:-4]:np.fromfile(f,dtype=np.float32).reshape(-1,1,256) for f in glob.glob('models/kok/voices/*.bin')})
k=Kokoro('models/kok/onnx/model.onnx','models/kok/voices.npz')
def ref(name,voice,text,speed,rs):      # rs>1 lifts pitch and formants together (younger voice)
    f=f'ref/{name}.wav'
    if not os.path.exists(f):
        a,sr=k.create(text,voice=voice,speed=speed,lang='en-us'); a=librosa.resample(a,orig_sr=sr,target_sr=int(sr/rs)) if rs!=1 else a; sf.write(f,a,sr)
    return f
R={'ava':ref('ava','af_bella',"I didn't want to say anything at first. It sounded silly, even to me. But I kept thinking about it, all day long, and the more I thought about it, the less it made sense. Something in our house was wrong.",.86,1.03),
   'theo':ref('theo','af_sky',"I wasn't sleeping. I was just sitting here, and I heard you on the stairs. Please don't be mad at me. I didn't do anything bad. I promise. I only wanted to say good night.",.74,1.2),
   'dad':ref('dad','am_michael',"Hey, come here a second. Everything is fine, I promise you. It's an old house, and old houses make strange noises. Go back to bed, and we will talk about it in the morning.",.92,1)}
