"""Narrator: synthetic reference (Kokoro, Apache-2.0) -> expressive read (Chatterbox, MIT). Best take is kept by transcription and pace.
WORK=folder holding models/   python voice.py [ref | takes] [line numbers]"""
import sys,os,re,json,glob,difflib,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import story
import torch,librosa,soundfile as sf
os.chdir(os.environ['WORK']); os.makedirs('vo',exist_ok=True); torch.set_num_threads(int(os.environ.get('THREADS',4)))
if not os.path.exists('ref.wav'):
    from kokoro_onnx import Kokoro
    np.savez('models/voices.npz',**{os.path.basename(f)[:-4]:np.fromfile(f,np.float32).reshape(-1,1,256) for f in glob.glob('models/kok/voices/*.bin')})
    a,sr=Kokoro('models/kok/onnx/model.onnx','models/voices.npz').create("Okay, you have got to see this! Imagine you could swim with whales, race dolphins, and dive deeper than anyone in history! No tank! No mask! Just you, and the whole ocean! How amazing would that be?!",voice=os.environ.get('VOICE','am_puck'),speed=1.12,lang='en-us')
    sf.write('ref.wav',np.ravel(a),sr)      # lively, bright reference
if len(sys.argv)>1 and sys.argv[1]=='ref': sys.exit()
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
m=ChatterboxTTS.from_local('models/cb','cpu'); w=WhisperModel('models/fw',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('THREADS',4)))
nz=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower()).split()
takes=int(sys.argv[1]) if len(sys.argv)>1 else 3; only=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
for i,(sp,tx,pa,sh) in enumerate(story.LINES):
    if only and i not in only: continue
    best=None; joy=i<=9                # bright while the power is a gift, lower and closer once the city appears
    for s in range(takes):
        torch.manual_seed(700+10*i+s+int(os.environ.get('SEED',0)))
        a=m.generate(tx,exaggeration=.9 if joy else .65,cfg_weight=.35 if joy else .4,temperature=.75,audio_prompt_path='ref.wav').squeeze().numpy()
        a,_=librosa.effects.trim(a,top_db=36); a=np.pad(a,(int(.03*m.sr),int(.08*m.sr)))
        ws=[x for g in w.transcribe(librosa.resample(a,orig_sr=m.sr,target_sr=16000),word_timestamps=True)[0] for x in g.words]
        hyp=nz(' '.join(x.word for x in ws)); sc=difflib.SequenceMatcher(None,nz(tx),hyp).ratio(); rate=len(nz(tx))/(len(a)/m.sr); sc-=max(0,rate-4.3)*.2+max(0,(2.4 if joy else 1.8)-rate)*.3
        if best is None or sc>best[0]: best=(sc,a,[(x.word.strip(),x.start,x.end) for x in ws],' '.join(hyp),rate)
    sf.write(f'vo/{i:02d}.wav',best[1],m.sr); json.dump(best[2],open(f'vo/{i:02d}.json','w')); print(f'{i:02d} {best[0]:.2f} rate={best[4]:.1f} {len(best[1])/m.sr:.1f}s | {best[3]}',flush=True)
print('VOICE DONE')
