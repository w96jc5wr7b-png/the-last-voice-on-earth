"""Voices: Kokoro (Apache-2.0) speaks a reference, pitched to age; Chatterbox (MIT) performs the line in that voice. Best take is kept by transcription.
usage: voice.py WORKDIR [k/n]   (WORKDIR holds models/)"""
import sys,os,re,json,time,difflib,numpy as np,soundfile as sf,torch,librosa
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import importlib; script=importlib.import_module('script'+os.environ.get('PART','').replace('1',''))
os.chdir(sys.argv[1]); VO='vo'+os.environ.get('PART','').replace('1',''); os.makedirs(VO,exist_ok=True); os.makedirs('ref',exist_ok=True); K,N=map(int,(sys.argv[2] if len(sys.argv)>2 else '0/1').split('/')); torch.set_num_threads(4//N)
# Kokoro voice, pitch, pace; each woman and the child stay near or above 200 Hz
VOX=dict(ellie=('af_bella',1.17,1.02),nina=('af_nova',1.05,1.02),grandpa=('am_michael',.90,.90),mark=('am_puck',1.,1.04),carol=('af_sarah',1.06,1.08),pete=('am_fenrir',1.02,1.06),diane=('af_heart',1.0,1.0),theo=('am_puck',1.10,1.06),ivy=('af_heart',1.06,1.02))
MOOD=dict(ellie_cry=(1.05,1.08),ellie_talk=(1.02,1.0),ellie_sad=(.99,.90),ivy_sad=(.98,.92),theo_t=(1.03,1.04),grandpa_mad=(1.10,1.10))      # pitch, pace on top
SAY="Hey! I'm so happy you are here. Listen, something wonderful happened today, and I really want to tell you all about it, from the very beginning. Are you ready?"
HOT=('ellie_cry','grandpa_mad')
from kokoro_onnx import Kokoro
import glob
if not os.path.exists('models/kok/voices2.npz'): np.savez('models/kok/voices2.npz',**{os.path.basename(f)[:-4]:np.fromfile(f,np.float32).reshape(-1,1,256) for f in glob.glob('models/kok/voices/*.bin')})
k=Kokoro('models/kok/model.onnx','models/kok/voices2.npz'); SR=24000
def plain(sp,t):
    v,p,r=VOX[sp.split('_')[0]]; ep,er=MOOD.get(sp,(1,1)); p*=ep; a,sr=k.create(t,voice=v,speed=min(1.6,r*er/p),lang='en-us'); return librosa.effects.trim(librosa.resample(a,orig_sr=sr,target_sr=int(SR/p)),top_db=38)[0]
def ref(n):
    f=f'ref2/{n}.wav'; os.makedirs('ref2',exist_ok=True)
    if not os.path.exists(f): sf.write(f,plain(n,SAY),SR)
    return f
f0=lambda a:float(np.median(librosa.yin(librosa.resample(a,orig_sr=SR,target_sr=16000),fmin=65,fmax=600,sr=16000)))
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4//N); NUM={'2016':'twenty sixteen','2026':'twenty twentysix','24':'twentyfour','25':'twentyfive','17':'seventeen','16':'sixteen','12':'twelve','40':'forty','60':'sixty','10':'ten'}
nz=lambda s:re.sub(r'\d+',lambda x:NUM.get(x[0],x[0]),re.sub(r'[^a-z0-9 ]','',s.lower())).split()
def judge(sp,tx,a,tgt):
    ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=SR,target_sr=16000),word_timestamps=True)[0] for x in g.words]; hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,''.join(nz(tx)),''.join(hyp)).ratio()
    q=len(nz(tx))/(len(a)/SR); sc-=max(0,q-(4.8 if sp in HOT else 4.1))*.2+max(0,1.5-q)*.3; o=np.log2(f0(a)/tgt); sc-=max(0,(-o if o<0 else o-(.35 if sp in HOT else .12))-.08)*1.2
    return sc,a,' '.join(hyp),q,[(x.word.strip(),x.start,x.end) for x in ws]
for i,(sp,tx,pa,sh) in enumerate(script.L):
    out=f'{VO}/{i:02d}.wav'
    if not sp or i%N!=K or os.path.exists(out): continue
    b=sp.split('_')[0]; tgt=f0(sf.read(ref(b),dtype='float32')[0]); best=None; t0=time.time(); hot=sp in HOT; how='acted'
    for s in range(4):
        torch.manual_seed(100*i+s+(5000 if VO!='vo' else 0)); a=m.generate(tx,exaggeration=.75 if hot else .55,cfg_weight=.4 if hot else .5,temperature=.65,audio_prompt_path=ref(b)).squeeze().numpy()
        r=judge(sp,tx,librosa.effects.trim(a,top_db=36)[0],tgt); best=r if best is None or r[0]>best[0] else best
        if best[0]>.95: break
    if best[0]<.90:                                      # not clear enough: the same voice, read plainly
        r=judge(sp,tx,plain(sp,tx),tgt)
        if r[0]>best[0]: best=r; how='plain'
    a=np.pad(best[1],(int(.02*SR),int(.08*SR))); sf.write(out,a,SR); json.dump(best[4],open(out[:-3]+'json','w')); print(f'{i:02d} {sp} {how} {best[0]:.2f} {f0(best[1]):.0f}/{tgt:.0f}Hz {best[3]:.1f}w/s {len(a)/SR:.1f}s took {time.time()-t0:.0f} | {best[2]}',flush=True)
