"""Narration: Kokoro reference (Apache-2.0) -> Chatterbox read (MIT). Several takes per line; the clearest and liveliest one is kept.
usage: WORK=dir python voice.py [first-last]"""
import sys,os,re,json,time,difflib,numpy as np,soundfile as sf,torch,librosa
import story
os.chdir(os.environ['WORK']); torch.set_num_threads(int(os.environ.get('TH',4))); V=os.environ.get('VOICE','am_fenrir')
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4)
nz=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower()).split()
def lively(a):                                            # pitch range in semitones
    p,v,_=librosa.pyin(librosa.resample(a,orig_sr=m.sr,target_sr=16000),fmin=65,fmax=500,sr=16000); q=p[v]
    return 12*np.log2(np.percentile(q,95)/np.percentile(q,5)) if len(q)>9 else 0
a0,a1=map(int,sys.argv[1].split('-')) if len(sys.argv)>1 else (0,99)
for i,(tx,pa,sh,e) in enumerate(story.LINES):
    out=f'vo/{i:02d}.wav'
    if os.path.exists(out) or not a0<=i<=a1: continue
    best=None; t0=time.time(); want=2.4+1.0*e; good=0
    for s in range(6):
        torch.manual_seed(70+10*i+s)
        a=m.generate(tx,exaggeration=.42+.43*e,cfg_weight=.45-.12*e,temperature=.7,audio_prompt_path=f"vo/ref_{V}_{'hi' if e>.6 else 'lo'}.wav").squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=38); a=np.pad(a,(int(.03*m.sr),int(.08*m.sr)))
        ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); ok=difflib.SequenceMatcher(None,nz(tx),hyp).ratio(); rate=len(nz(tx))/(len(a)/m.sr); lv=lively(a)
        sc=ok*3-abs(rate-want)*.22+min(lv,18)*.03*e
        if best is None or sc>best[0]: best=(sc,a,[(x.word.strip(),float(x.start),float(x.end)) for x in ws],' '.join(hyp),rate,ok,lv)
        good+=ok>.95
        if good>=3: break
    sf.write(out,best[1],m.sr); json.dump(best[2],open(out[:-3]+'json','w'))
    print(f'{i:02d} match={best[5]:.2f} rate={best[4]:.1f} range={best[6]:.0f}st {len(best[1])/m.sr:.1f}s took={time.time()-t0:.0f} | {best[3]}',flush=True)
