"""Narration: Kokoro reference (Apache-2.0) -> Chatterbox read (MIT); best take kept by transcription check.
usage: WORK=dir python voice.py [first-last]"""
import sys,os,re,json,time,difflib,numpy as np,soundfile as sf,torch,librosa
import story
os.chdir(os.environ['WORK']); os.makedirs('vo',exist_ok=True); torch.set_num_threads(int(os.environ.get('TH',4)))
R='vo/ref.wav'          # made first by voice_ref.py
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=4)
nz=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower()).split()
a0,a1=map(int,sys.argv[1].split('-')) if len(sys.argv)>1 else (0,99)
for i,(tx,pa,sh) in enumerate(story.LINES):
    out=f'vo/{i:02d}.wav'
    if os.path.exists(out) or not a0<=i<=a1: continue
    best=None; t0=time.time()
    for s in range(4):
        torch.manual_seed(40+10*i+s)
        a=m.generate(tx,exaggeration=.5,cfg_weight=.4,temperature=.65,audio_prompt_path=R).squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=38); a=np.pad(a,(int(.03*m.sr),int(.1*m.sr)))
        ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,nz(tx),hyp).ratio(); rate=len(nz(tx))/(len(a)/m.sr)
        sc-=max(0,rate-3.2)*.2+max(0,1.7-rate)*.3
        if best is None or sc>best[0]: best=(sc,a,[(x.word.strip(),float(x.start),float(x.end)) for x in ws],' '.join(hyp),rate)
        if s>=1 and best[0]>.93: break
    sf.write(out,best[1],m.sr); json.dump(best[2],open(out[:-3]+'json','w'))
    print(f'{i:02d} {best[0]:.2f} rate={best[4]:.1f} {len(best[1])/m.sr:.1f}s took={time.time()-t0:.0f} | {best[3]}',flush=True)
