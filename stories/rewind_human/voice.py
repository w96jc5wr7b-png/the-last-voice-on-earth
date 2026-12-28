"""Narration: Qwen3-TTS CustomVoice (Apache-2.0). The whole script is read in one take, so the voice and energy stay the same, then cut into lines.
WORK=dir python voice.py read E      (environment with qwen-tts)   -> hv/take_E.wav
WORK=dir python voice.py cut E           (environment with faster-whisper) -> hv/{line}.wav/json, and prints the transcription to check the read"""
import os,sys,re,json,difflib,numpy as np,soundfile as sf
from story import BEATS
W=os.environ['WORK'];O=f'{W}/hv';os.makedirs(O,exist_ok=True);MODE,K=sys.argv[1:3]
SPEAKER={'D':'Ryan','E':'Aiden'}   # E is the narrator
HOW="Excited, high-energy viral storyteller. Punchy and quick, confident chest voice, natural and human, with strong emphasis on key words."
if MODE=='read':
    import torch;from qwen_tts import Qwen3TTSModel
    torch.manual_seed(int(os.environ.get('SEED',7)));m=Qwen3TTSModel.from_pretrained(f'{W}/models/Qwen3-TTS-12Hz-1.7B-CustomVoice',device_map='cpu',dtype=torch.float32)
    w,sr=m.generate_custom_voice(text=' '.join(b[1] for b in BEATS),language='English',speaker=SPEAKER[K],instruct=HOW);sf.write(f'{O}/take_{K}.wav',w[0],sr);print(K,round(len(w[0])/sr,1),'s')
else:
    from faster_whisper import WhisperModel;from scipy.signal import resample_poly
    os.system(f'ffmpeg -y -loglevel error -i {O}/take_{K}.wav -af atempo={os.environ.get("TEMPO","1.06")} -ar 24000 {O}/tempo.wav')
    a,sr=sf.read(f'{O}/tempo.wav');assert sr==24000;w=WhisperModel(f'{W}/models/fw',device='cpu',compute_type='int8');nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower()).replace('twentyfour','24')
    ws=[x for g in w.transcribe(resample_poly(a,2,3).astype(np.float32),word_timestamps=True)[0] for x in g.words];print(K,' '.join(x.word.strip() for x in ws))
    T=[(b[0],x) for b in BEATS for x in b[1].split()];st=[None]*len(T);en=[None]*len(T)
    for i,j,n in difflib.SequenceMatcher(None,[nz(x) for _,x in T],[nz(x.word) for x in ws],autojunk=False).get_matching_blocks():
        for q in range(n): st[i+q],en[i+q]=ws[j+q].start,ws[j+q].end
    print('unmatched',[T[i][1] for i,v in enumerate(st) if v is None]);kx=[i for i,v in enumerate(st) if v is not None];st=[float(np.interp(i,kx,[st[k] for k in kx])) for i in range(len(T))]
    env=np.convolve(np.abs(a),np.ones(480)/480,'same');edge=[0]                                    # cut each line at the quietest spot before its first word
    for n in range(1,len(BEATS)): i=next(i for i,x in enumerate(T) if x[0]==BEATS[n][0]);lo,hi=int(((st[i-1] if en[i-1] is None else (st[i-1]+en[i-1])/2)+.05)*sr),int((st[i]+.12)*sr);edge.append(lo+int(np.argmin(env[lo:hi])))
    edge.append(len(a))
    for n,b in enumerate(BEATS):
        x=a[edge[n]:edge[n+1]];on=np.where(np.abs(x)>.012)[0];s0=max(0,on[0]-int(.02*sr));x=x[s0:on[-1]+int(.08*sr)].copy();f=int(.008*sr);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f);t0=(edge[n]+s0)/sr
        sf.write(f'{O}/{b[0]}.wav',x,sr);q=[[t[1],round(float(max(0,st[i]-t0)),3)] for i,t in enumerate(T) if t[0]==b[0]];json.dump(q,open(f'{O}/{b[0]}.json','w'));print(b[0],f'{len(x)/sr:.2f}s',q)
