"""Narration (Kokoro, Apache-2.0) with word times from a transcription, which also checks the read. WORK=dir python voice.py"""
import os,re,json,difflib,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
from story import BEATS
W=os.environ['WORK']; os.makedirs(f'{W}/vo',exist_ok=True)
k=Kokoro(f'{W}/models/kokoro.onnx',f'{W}/models/voices.bin'); w=WhisperModel(f'{W}/models/fw',device='cpu',compute_type='int8')
VOICE=os.environ.get('VOICE','am_michael'); SPEED={'i':.98,'n':.9,'o':.88,'q':.88,'s':.86,'l':.84,'k':.92,'x':1}
nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
for s,tx,_ in BEATS:
    if s in('R','BLACK') or not tx: continue
    a,sr=k.create(tx,voice=VOICE,speed=SPEED.get(s,.98),lang='en-us'); a=np.asarray(a,float)
    on=np.where(np.abs(a)>.012)[0]; a=a[max(0,on[0]-int(.03*sr)):on[-1]+int(.12*sr)]
    ws=[x for g in w.transcribe(resample_poly(a,2,3).astype(np.float32),word_timestamps=True)[0] for x in g.words]
    # give every written word a time: matched words take theirs, the rest are spread between neighbours
    T=tx.split(); H=[nz(x.word) for x in ws]; st=[None]*len(T); en=[None]*len(T)
    for i,j,n in difflib.SequenceMatcher(None,[nz(x) for x in T],H,autojunk=False).get_matching_blocks():
        for q in range(n): st[i+q],en[i+q]=ws[j+q].start,ws[j+q].end
    kx=[i for i,v in enumerate(st) if v is not None]; miss=[T[i] for i,v in enumerate(st) if v is None]
    xs=[-1]+kx+[len(T)]; ys=[0]+[st[i] for i in kx]+[len(a)/sr]
    st=[v if v is not None else float(np.interp(i,xs,ys)) for i,v in enumerate(st)]
    en=[v if v is not None else (st[i+1] if i+1<len(T) else len(a)/sr) for i,v in enumerate(en)]
    sf.write(f'{W}/vo/{s}.wav',a,sr); json.dump([[t,round(float(x),3),round(float(y),3)] for t,x,y in zip(T,st,en)],open(f'{W}/vo/{s}.json','w'))
    print(s,f'{len(a)/sr:.2f}s','|',' '.join(x.word.strip() for x in ws),'| unmatched',miss,flush=True)
