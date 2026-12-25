import numpy as np,soundfile as sf,glob,os,sys
from kokoro_onnx import Kokoro
v={os.path.basename(f)[:-4]:np.fromfile(f,dtype=np.float32).reshape(-1,1,256) for f in glob.glob('models/kok/voices/*.bin')}
np.savez('models/kok/voices.npz',**v)
k=Kokoro('models/kok/onnx/model.onnx','models/kok/voices.npz')
os.makedirs('vt',exist_ok=True)
for n in ['af_heart','af_nicole','af_bella','af_aoede']:
    a,sr=k.create("There's a child's bedroom in my house. I don't have a child. I know that handwriting. It's mine.",voice=n,speed=.88,lang='en-us'); sf.write(f'vt/{n}.wav',a,sr); print(n,len(a)/sr)
