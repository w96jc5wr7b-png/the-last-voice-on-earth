"""Voices: Kokoro (Apache-2.0) speaks a reference, pitched to age; Chatterbox (MIT) performs the line in that voice. Best take is kept by transcription.
usage: voice.py WORKDIR [k/n]   (WORKDIR holds models/)"""
import sys,os,re,json,time,difflib,numpy as np,soundfile as sf,torch,librosa
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import importlib; script=importlib.import_module('script'+os.environ.get('PART','').replace('1',''))
os.chdir(sys.argv[1]); VO='vo'+os.environ.get('PART','').replace('1',''); os.makedirs(VO,exist_ok=True); os.makedirs('ref',exist_ok=True); K,N=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/')); torch.set_num_threads(4//N)
VOX=dict(ellie=('af_bella',1.0,1.27),grandpa=('am_michael',.84,.86),mark=('am_puck',1.05,1),carol=('af_sky',1.08,1.02),pete=('am_fenrir',1.1,1.03),diane=('af_heart',1.0,.98),nina=('af_bella',1.02,1.05),theo=('am_puck',1.06,1.07),ivy=('af_sky',1.0,1.07))
SAY={'theo':"Okay, so you are not going to believe this, but I swear it really happened! I was standing right there, in the middle of the street, and everything was completely quiet.",
     'ivy':"Oh my gosh, you always say that! Fine, one more story, but then I really have to go home. Did you see how bright the moon is tonight?",
     'ellie':"My grandpa is the best! He can whistle really loud, and he always saves the last cookie for me. One time we found a tiny frog by the door, and we named him Pickle!",
     'grandpa':"Well now, come sit down here beside me. I made some coffee, and the sun is just going down over the field. Your grandmother always loved this time of the day, you know."}
from kokoro_onnx import Kokoro
import glob
if not os.path.exists('models/kok/voices.npz'): np.savez('models/kok/voices.npz',**{os.path.basename(f)[:-4]:np.fromfile(f,np.float32).reshape(-1,1,256) for f in glob.glob('models/kok/voices/*.bin')})
k=Kokoro('models/kok/model.onnx','models/kok/voices.npz')
def ref(n):
    f=f'ref/{n}.wav'
    if not os.path.exists(f):
        v,sp,p=VOX[n]; a,sr=k.create(SAY.get(n,"Hey! Yeah, I can hear you just fine. Listen, it's been a really busy week over here, so I can't talk for very long, but tell me, how have you been?"),voice=v,speed=sp/p if p>1 else sp,lang='en-us')
        a=librosa.resample(a,orig_sr=sr,target_sr=int(sr/p)); sf.write(f'{f}.{K}.wav',a,sr); os.replace(f'{f}.{K}.wav',f)
    return f
P=dict(theo=(.7,.4,.7,'theo'),theo_t=(.8,.35,.75,'theo'),ivy=(.75,.38,.7,'ivy'),ivy_sad=(.55,.42,.65,'ivy'),nina=(.8,.35,.7,'nina'),ellie_sad=(.8,.3,.75,'ellie'),ellie=(.65,.4,.7,'ellie'),ellie_talk=(.7,.4,.7,'ellie'),ellie_cry=(1.0,.3,.8,'ellie'),grandpa=(.5,.45,.65,'grandpa'),grandpa_mad=(.95,.3,.75,'grandpa'),mark=(.6,.45,.7,'mark'),carol=(.8,.35,.75,'carol'),pete=(.8,.35,.75,'pete'),diane=(.65,.4,.7,'diane'))
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4//N); nz=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower()).split()
for i,(sp,tx,pa,sh) in enumerate(script.L):
    out=f'{VO}/{i:02d}.wav'
    if not sp or i%N!=K or os.path.exists(out): continue
    ex,cf,tp,r=P[sp]; best=None; t0=time.time(); lim=4.6 if sp=='ellie_cry' else 3.9
    for s in range(4):
        torch.manual_seed(31*i+s+(500 if VO!='vo' else 0)); a=m.generate(tx,exaggeration=ex,cfg_weight=cf,temperature=tp,audio_prompt_path=ref(r)).squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=36); ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,nz(tx),hyp).ratio(); q=len(nz(tx))/(len(a)/m.sr); sc-=max(0,q-lim)*.2+max(0,1.5-q)*.3
        if best is None or sc>best[0]: best=(sc,np.pad(a,(int(.02*m.sr),int(.08*m.sr))),' '.join(hyp),q,[(x.word.strip(),x.start,x.end) for x in ws])
        if s>=1 and best[0]>.92: break
    sf.write(out,best[1],m.sr); json.dump(best[4],open(out[:-3]+'json','w')); print(f'{i:02d} {sp} {best[0]:.2f} {best[3]:.1f}w/s {len(best[1])/m.sr:.1f}s took {time.time()-t0:.0f} | {best[2]}',flush=True)
