"""Narrator references for voice.py (Kokoro, Apache-2.0): hi = excited host, lo = same man, quieter.
usage, from WORK: uv run --no-project -p 3.12 --with "kokoro-onnx>=0.4.9" --with soundfile python voice_ref.py [voice ...]"""
import sys,os,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
V=sys.argv[1:] or ['am_puck']; D='models/kok/voices/'; os.makedirs('vo',exist_ok=True)
np.savez('voices.npz',**{f[:-4]:np.fromfile(D+f,dtype=np.float32).reshape(-1,1,256) for f in os.listdir(D) if f.endswith('.bin')})
K=Kokoro('models/kok/onnx/model.onnx','voices.npz')
for v in V:
    for n,s,t in(('hi',1.12,"Okay, you are NOT going to believe this! Yesterday I walked straight into the biggest party in the city, and nobody stopped me! I was dancing, I was jumping, I was on the stage! Can you imagine that?! It was AMAZING!"),
                 ('lo',.98,"And then something changed. I came home, and I called out to everyone. But nobody turned around. I was standing right there, and they looked straight past me.")):
        a,sr=K.create(t,voice=v,speed=s,lang='en-us'); sf.write(f'vo/ref_{v}_{n}.wav',a,sr); print(v,n,len(a)/sr)
