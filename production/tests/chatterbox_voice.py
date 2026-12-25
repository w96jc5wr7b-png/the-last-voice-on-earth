import torch,soundfile as sf,time,perth
from chatterbox.tts import ChatterboxTTS
torch.set_num_threads(4); t=time.time()
m=ChatterboxTTS.from_local('models/cb','cpu'); print('load',time.time()-t,flush=True)
t=time.time()
w=m.generate("I know that handwriting. It's mine.",exaggeration=.55,cfg_weight=.35,temperature=.7,audio_prompt_path='vt/af_heart.wav')
sf.write('vt/cb.wav',w.squeeze().numpy(),m.sr); print(w.shape[1]/m.sr,'s audio in',time.time()-t)
