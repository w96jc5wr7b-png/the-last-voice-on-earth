"""Voices for FOUR PEOPLE ARE HOME: Kokoro references (Apache-2.0) -> Chatterbox reads (MIT), best take kept by transcription check.
The house is recorded with Ava's own reference on purpose. usage: WORK=dir python voice.py 1,2,3 [takes]"""
import sys,os,re,json,time,difflib,numpy as np,soundfile as sf,torch,librosa
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import story
os.chdir(os.environ['WORK']); os.makedirs('vo',exist_ok=True); os.makedirs('ref',exist_ok=True); torch.set_num_threads(4)
R={n:f'ref/{n}.wav' for n in('ava','theo','dad')}      # made by refs.py
# speaker: exaggeration, cfg, temperature, reference
P={'ava':(.5,.4,.65,'ava'),'house':(.25,.6,.45,'ava'),'house_low':(.25,.55,.45,'ava'),'ava_house':(.4,.45,.6,'ava'),'dad':(.45,.45,.6,'dad'),'theo':(.5,.4,.6,'theo'),'theo_whisper':(.35,.4,.55,'theo')}
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4)
num={'4':'four','5':'five','3':'three','2':'two','1':'one','6':'six'}
nz=lambda s:[num.get(x,x) for x in re.sub(r'[^a-z0-9 ]','',s.lower()).split()]
takes=int(sys.argv[2]) if len(sys.argv)>2 else 2
for e in [int(x) for x in sys.argv[1].split(',')]:
  for i,(sp,tx,pa,sh) in enumerate(story.EPISODES[e]['lines']):
    out=f'vo/f{e}_{i:02d}.wav'
    if os.path.exists(out): continue
    ex,cf,tp,r=P[sp]; best=None; t0=time.time()
    for s in range(takes+2):
        torch.manual_seed(100*e+10*i+s); a=m.generate(tx,exaggeration=ex,cfg_weight=cf,temperature=tp,audio_prompt_path=R[r]).squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=38); a=np.pad(a,(int(.03*m.sr),int(.10*m.sr)))
        ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),language='en',word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,nz(tx),hyp).ratio(); rate=len(nz(tx))/(len(a)/m.sr); pen=max(0,rate-3.4)*.2+max(0,1.5-rate)*.3*(len(nz(tx))>2)
        if best is None or sc-pen>best[0]: best=(sc-pen,a,[(x.word.strip(),float(x.start),float(x.end)) for x in ws],' '.join(hyp),rate)
        if s>=takes-1 and best[0]>.9: break
    sf.write(out,best[1],m.sr); json.dump(best[2],open(out[:-3]+'json','w'))
    print(f"f{e}_{i:02d} {sp} score={best[0]:.2f} rate={best[4]:.1f} {len(best[1])/m.sr:.1f}s took={time.time()-t0:.0f} | {best[3]}",flush=True)
