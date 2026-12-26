"""Tagalog voices by ElevenLabs (Eleven v3 acts out the note in brackets). WORK=dir python voice.py list | cast | [speaker ...]
The key is never here: the session's proxy adds it to requests for api.elevenlabs.io, or set ELEVENLABS_API_KEY."""
import os,sys,json,base64,io,time,urllib.request,urllib.error,concurrent.futures as cf,numpy as np,soundfile as sf
from script import S,key
W=os.environ['WORK'];H=os.path.dirname(os.path.abspath(__file__));API='https://api.elevenlabs.io/v1/';CAST=json.load(open(H+'/cast.json')) if os.path.exists(H+'/cast.json') else {}
def call(p,b=None):
    r=urllib.request.Request(API+p,json.dumps(b).encode() if b else None,{'content-type':'application/json','xi-api-key':os.environ.get('ELEVENLABS_API_KEY','set-by-proxy'),'user-agent':'film-voices'})
    for k in range(5):
        try:return json.load(urllib.request.urlopen(r,timeout=90))
        except urllib.error.HTTPError as e:
            m=e.read().decode()[:400]
            if e.code in(429,500,502,503) and k<4:time.sleep(3*2**k);continue
            raise SystemExit(f'{e.code} {m}')
def make(who,tag,tx,out=None,seed=7,stab=.5):
    v=CAST[who.strip('~#')];r=call(f"text-to-speech/{v['id']}/with-timestamps?output_format=mp3_44100_128",dict(text=f'[{tag}] '+tx.replace('Ivan','Iván'),model_id='eleven_v3',seed=seed,voice_settings=dict(stability=stab,similarity_boost=.8,speed=v.get('speed',1.))))
    f=out or f'{W}/vo2/{key(who,tag,tx)}';a,sr=sf.read(io.BytesIO(base64.b64decode(r['audio_base64'])));a=a if a.ndim==1 else a.mean(1)
    if v.get('pitch'):                                  # younger voices: raised, same length
        import subprocess;sf.write(f+'.t.wav',a,sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f+'.t.wav','-af',f"rubberband=pitch={2**(v['pitch']/12)}:pitchq=quality:formant=shifted",f+'.u.wav'],check=True);a,sr=sf.read(f+'.u.wav');os.remove(f+'.t.wav');os.remove(f+'.u.wav')
    al=r.get('alignment') or {};cs=list(zip(al.get('characters',[]),al.get('character_start_times_seconds',[]),al.get('character_end_times_seconds',[])));o=[];dep=0
    for c,s,e in cs:                                   # the acting note is not spoken: keep it out of the captions
        dep+=c=='[';o+=[] if dep else [[{'á':'a'}.get(c,c),s,e]];dep-=c==']'
    while o and o[0][0].isspace():o.pop(0)
    n=np.abs(a);on=np.nonzero(n>n.max()*.03)[0];i,j=max(0,on[0]-int(.04*sr)),min(len(a),on[-1]+int(.12*sr));a=a[i:j]/max(1e-6,n.max())*.5
    k=int(.01*sr);a[:k]*=np.linspace(0,1,k);a[-k*3:]*=np.linspace(1,0,k*3)
    rms=np.sqrt((a[np.abs(a)>.02]**2).mean());a=np.tanh(a*min(3,.115/rms)*1.0);sf.write(f+'.wav',a,sr)
    if ''.join(c for c,_,_ in o).split()==tx.split():json.dump([[c,max(0,s-i/sr),max(0,e-i/sr)] for c,s,e in o],open(f+'.json','w'))
    elif os.path.exists(f+'.json'):os.remove(f+'.json')
    return f,len(a)/sr,os.path.exists(f+'.json')
if __name__=='__main__':
    q=sys.argv[1:]
    if q[:1]==['list']:
        for v in call('voices')['voices']:print(v['voice_id'],v['name'],v.get('category'),v.get('labels'))
        raise SystemExit
    J=[l for s in S for l in s[3] if (not q or l[0].strip('~#') in q) and not os.path.exists(f'{W}/vo2/{key(*l)}.wav')]
    with cf.ThreadPoolExecutor(2) as x:
        for r in x.map(lambda l:make(*l),J):print(*r,flush=True)
