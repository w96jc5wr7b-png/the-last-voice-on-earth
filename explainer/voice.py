"""voice.py EPISODE_DIR WORK [voice]   script.json -> WORK/voice.wav + WORK/timeline.json (time of every word)
WORK holds model.onnx and <voice>.bin (onnx-community/Kokoro-82M-v1.0-ONNX on Hugging Face).
Word times come from Whisper, run locally: no account, no key."""
import sys,json,re,difflib
import numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
ep,work=sys.argv[1:3]; S=json.load(open(f'{ep}/script.json')); name=sys.argv[3] if len(sys.argv)>3 else S['voice']
np.savez(f'{work}/v.npz',**{name:np.fromfile(f'{work}/{name}.bin',np.float32).reshape(-1,1,256)})
K=Kokoro(f'{work}/model.onnx',f'{work}/v.npz'); SR=24000; parts=[]; t=0; scenes=[]
for s in S['scenes']:
    x,_=K.create(s['text'],voice=name,speed=s.get('speed',S['speed']),lang='en-us')
    i=np.where(np.abs(x)>.01)[0]; x=x[max(0,i[0]-600):i[-1]+1800]
    x=np.concatenate([x,np.zeros(int(s['gap']*SR))]); scenes.append(dict(id=s['id'],text=s['text'],t0=t/SR,t1=(t+len(x))/SR)); parts.append(x); t+=len(x)
x=np.concatenate(parts); x=x/np.abs(x).max()*.9; sf.write(f'{work}/voice.wav',x,SR)
from faster_whisper import WhisperModel
seg=list(WhisperModel(f'{work}/whisper',device='cpu',compute_type='int8').transcribe(resample_poly(x,2,3).astype(np.float32),word_timestamps=True)[0])
r=dict(text=' '.join(q.text.strip() for q in seg),words=[dict(word=w.word,start=w.start) for q in seg for w in q.words])
heard=r['words']; n=lambda w:re.sub(r'\W','',w.lower())
words=[(w,k) for k,s in enumerate(scenes) for w in s['text'].split()]
T=[None]*len(words)
for a,b,c in difflib.SequenceMatcher(None,[n(w) for w,_ in words],[n(h['word']) for h in heard],False).get_matching_blocks():
    for j in range(c): T[a+j]=heard[b+j]['start']
miss=[w for (w,_),q in zip(words,T) if q is None]
for i,(w,k) in enumerate(words):   # a word Whisper spelled differently sits between its neighbours
    if T[i] is None:
        lo=max(scenes[k]['t0'],T[i-1] if i else 0); m=next((j for j in range(i,len(T)) if T[j] is not None),None)
        hi=min(scenes[k]['t1'],T[m]) if m is not None else scenes[k]['t1']; T[i]=lo+(hi-lo)/((m or len(T))-i+1)
for k,s in enumerate(scenes): s['words']=[[w,round(max(s['t0'],T[i]),3)] for i,(w,q) in enumerate(words) if q==k]
json.dump(dict(title=S['title'],dur=len(x)/SR,scenes=scenes),open(f'{work}/timeline.json','w'),indent=1)
print('seconds',round(len(x)/SR,1),'| heard:',r['text']); print('spelled differently:',miss)
