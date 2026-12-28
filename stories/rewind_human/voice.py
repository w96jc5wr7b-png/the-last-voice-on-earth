"""Lively narration (Kokoro, Apache-2.0) with word times from a transcription, which also checks the read. WORK=dir python voice.py"""
import os,re,json,difflib,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from kokoro_onnx import Kokoro
from faster_whisper import WhisperModel
from story import BEATS
W=os.environ['WORK'];O=f'{W}/hv';os.makedirs(O,exist_ok=True)
k=Kokoro(f'{W}/models/kokoro.onnx',f'{W}/models/voices.bin');w=WhisperModel(f'{W}/models/fw',device='cpu',compute_type='int8')
VOICE='am_fenrir';SP={'g':1.04,'h':1.05,'c':1.1};nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
for s,tx,*_ in BEATS:
    a,sr=k.create(tx,voice=VOICE,speed=SP.get(s,1.16),lang='en-us');a=np.asarray(a,float);on=np.where(np.abs(a)>.012)[0];a=a[max(0,on[0]-int(.02*sr)):on[-1]+int(.08*sr)]
    ws=[x for g in w.transcribe(resample_poly(a,2,3).astype(np.float32),word_timestamps=True)[0] for x in g.words];T=tx.split();H=[nz(x.word) for x in ws];st=[None]*len(T)
    for i,j,n in difflib.SequenceMatcher(None,[nz(x) for x in T],H,autojunk=False).get_matching_blocks():
        for q in range(n): st[i+q]=ws[j+q].start
    kx=[i for i,v in enumerate(st) if v is not None];st=[float(np.interp(i,[-1]+kx+[len(T)],[0]+[st[i] for i in kx]+[len(a)/sr])) if v is None else v for i,v in enumerate(st)]
    sf.write(f'{O}/{s}.wav',a,sr);json.dump([[t,round(float(x),3)] for t,x in zip(T,st)],open(f'{O}/{s}.json','w'));print(s,f'{len(a)/sr:.2f}s','|',' '.join(x.word.strip() for x in ws),'|',[round(float(x),2) for x in st],flush=True)
