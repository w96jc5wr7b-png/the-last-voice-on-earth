"""Build timeline.json + mixed audio from the narration. usage: timing.py WORKDIR"""
import json,sys,subprocess,pathlib,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
W=pathlib.Path(sys.argv[1]); SR=44100; t=.3; segs=[]; words=[]; clips=[]
for s in json.load(open(pathlib.Path(__file__).parent/"script.json")):
    i=s["id"]; a=json.load(open(W/f"{i}.json"))
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",W/f"{i}.mp3","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout,np.float32)
    lead=.45 if i[0]=="n" and i[1].isdigit() else 0
    segs.append(dict(id=i,start=t)); clips.append((t+lead,x))
    w="";st=0
    for c,b,e in zip(a["characters"]+[" "],a["character_start_times_seconds"]+[0],a["character_end_times_seconds"]+[0]):
        if c.isspace():
            if w: words.append(dict(w=w,s=t+lead+st,e=t+lead+en,seg=i))
            w=""
        else:
            if not w: st=b
            w+=c; en=e
    t+=lead+len(x)/SR+.4
    segs[-1]["end"]=t
T=t+.8; segs[-1]["end"]=T; n=int(T*SR); tt=np.arange(n)/SR; rng=np.random.default_rng(1)
vo=np.zeros(n)
for s,x in clips: vo[int(s*SR):int(s*SR)+len(x)]+=x[:n-int(s*SR)]
vo/=abs(vo).max(); S={s["id"]:s for s in segs}; mus=np.zeros(n)
def add(at,x,g):
    a=int(at*SR); x=x[:max(0,n-a)]; mus[a:a+len(x)]+=x*g
def tone(f,d,dec): q=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f*q)+.4*np.sin(4*np.pi*f*q)+.2*np.sin(6.02*np.pi*f*q))*np.exp(-q*dec)*np.minimum(1,q*200)
def boom(): q=np.arange(int(1.6*SR))/SR; return np.sin(2*np.pi*(38*q+9*(1-np.exp(-q*12))))*np.exp(-q*3)
def noise(d,lo,hi): return sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),rng.normal(size=int(d*SR)))
beat=.5; roots=[55,43.65,65.41,49]; q=S["n2"]
k=0
while k*beat<T-1.5:
    b=k*beat; quiet=q["start"]+4.2<b<q["end"]
    if not quiet:
        r=roots[(k//8)%4]; add(b,tone(r*2,.5,7),.16); add(b+.25,tone(r*2,.3,10),.09)
        add(b,tone(r*[4,6,8,6][k%4],.9,4),.05)
        if k%2==0: add(b,boom()[:SR//2],.22)
        add(b+.25,noise(.06,6000,12000)*np.linspace(1,0,int(.06*SR))**2,.05)
    k+=1
for s in segs:
    if s["id"]=="intro": continue
    if s["id"]!="outro": add(s["start"],boom(),.75)
    x=noise(.6,400,5000); add(s["start"]-.6,x*np.linspace(0,1,len(x))**3,.35)
e=S["n1"]; d=e["end"]-e["start"]-4; x=noise(d,500,2600); add(e["start"]+4,x*np.sin(np.linspace(0,np.pi,len(x)))**1.2,.28)
env=sosfilt(butter(1,4,fs=SR,output="sos"),abs(vo)); duck=1/(1+5*env)
mix=vo*.85+mus*.8*duck*np.minimum(1,(T-tt)/1.5); mix=np.tanh(mix*1.1)*.9
wavfile.write(W/"mix.wav",SR,(mix*32767/max(1,abs(mix).max())).astype(np.int16))
json.dump(dict(T=T,segs=segs,words=words),open(W/"timeline.json","w")); print(T,len(words))
