"""Voices: synthetic references (Kokoro, Apache-2.0) -> expressive reads (Chatterbox, MIT). Two takes a line; best kept by transcription check."""
import sys,os,re,json,time,numpy as np,soundfile as sf,torch,librosa,difflib
sys.path.insert(0,os.environ.get('STORY',os.path.dirname(os.path.abspath(__file__)))); import story
W=os.environ['WORK']; os.chdir(W); os.makedirs('vo',exist_ok=True); os.makedirs('ref',exist_ok=True)
torch.set_num_threads(int(os.environ.get('THREADS','4')))
def ref(name,voice,text,speed,rs):
    f=f'ref/{name}.wav'
    if not os.path.exists(f):
        from kokoro_onnx import Kokoro
        k=Kokoro('models/kok/onnx/model.onnx','models/kok/voices.npz'); a,sr=k.create(text,voice=voice,speed=speed,lang='en-us')
        a=librosa.resample(a,orig_sr=sr,target_sr=int(sr/rs)) if rs!=1 else a   # resample shifts pitch and formants together
        sf.write(f,a,sr)
    return f
R={} if hasattr(story,'REFS') else {'eve':ref('eve','af_heart',"I remember the rain that night. I remember the sound of it on the roof, and how quiet the house was. I kept telling myself that nothing was wrong. But something was wrong. It had been wrong for a very long time.",.88,1),
   'dan':ref('dan','am_puck',"Hey, it's me. I know it's late, and I know this is going to sound strange. But I need you to trust me. I've been trying to reach you for so long, and I don't know how much time we have.",.92,1)}
# speaker: exaggeration, cfg, temperature, reference
P={'eve':(.5,.4,.65,'eve'),'eve_radio':(.4,.5,.6,'eve'),'dan':(.75,.35,.7,'dan'),'dan_radio':(.6,.4,.65,'dan'),
   'dan_whisper':(.35,.5,.6,'dan'),'dan_wrong':(.35,.6,.6,'dan')}
if hasattr(story,'REFS'):               # a story can bring its own cast
    R={n:ref(n,v,t,sp,rs) for n,(v,t,sp,rs) in story.REFS.items()}; P=story.PARAMS
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4)
NUM=dict(zip('12345678','one two three four five six seven eight'.split()))
nz=lambda s:[NUM.get(x,x) for x in re.sub(r'[^a-z0-9 ]','',re.sub(r'[,.]',' ',s.lower())).split()]
eps=[int(x) for x in sys.argv[1].split(',')]; takes=int(sys.argv[2]) if len(sys.argv)>2 else 2
for e in eps:
  for i,(sp,tx,pa,sh) in enumerate({**story.EPISODES,**getattr(story,'EXTRA',{})}[e]['lines']):
    if sp in('silent','feet'): continue
    out=f'vo/e{e}_{i:02d}.wav'
    if os.path.exists(out): continue
    ex,cf,tp,r=P[sp]; best=None; t0=time.time()
    for s in range(takes+2):
        torch.manual_seed(100*e+10*i+s+int(os.environ.get('SEED0','0')))
        a=m.generate(tx,exaggeration=ex,cfg_weight=cf,temperature=tp,audio_prompt_path=R[r]).squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=38); a=np.pad(a,(int(.03*m.sr),int(.10*m.sr)))
        ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,nz(tx),hyp).ratio()
        rate=len(nz(tx))/(len(a)/m.sr); pen=max(0,rate-3.4)*.2+max(0,1.7-rate)*.3
        if best is None or sc-pen>best[0]: best=(sc-pen,a,[(x.word.strip(),x.start,x.end) for x in ws],' '.join(hyp),rate)
        if s>=takes-1 and best[0]>.9: break
    sf.write(out,best[1],m.sr); json.dump(best[2],open(out[:-3]+'json','w'))
    print(f"e{e}_{i:02d} {sp} score={best[0]:.2f} rate={best[4]:.1f} {len(best[1])/m.sr:.1f}s took={time.time()-t0:.0f} | {best[3]}",flush=True)
