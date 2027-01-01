"""mix.py EPISODE_DIR WORK OUT.mp4   score + effects (all synthesised by production/sound.py) under the voice, then the final file.
The episode's sfx.json lists effects on spoken words: [scene, word or null, offset seconds, sound, volume]."""
import sys,json,os,subprocess; ep,W,OUT=sys.argv[1:4]
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../production'))
import numpy as np,soundfile as sf; from scipy.signal import resample_poly; import sound as s
SR=s.SR; T=json.load(open(f'{W}/timeline.json')); F=json.load(open(f'{ep}/sfx.json')); N=int(T['dur']*SR)
v,r=sf.read(f'{W}/voice.wav'); v=resample_poly(v,SR//r,1); vo=np.zeros(N); vo[:min(N,len(v))]=v[:N]; vo=vo+.18*s.filt(vo,3500)   # a little air on the voice
def at(sc,w=None):
    q=next(x for x in T['scenes'] if x['id']==sc)
    return q['t0'] if not w else next(t for x,t in q['words'] if x.lower().startswith(w.lower()))
def put(b,x,t,g):
    i=int(t*SR); x=x[max(0,-i):]; i=max(0,i); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
def call(base=880):     # six notes, one for each character of 6EQUJ5
    x=np.zeros(int(1.5*SR))
    for i,m in enumerate([1,1.5,1.782,2,1.335,1]): put(x,s.beep(base*m,.11),i*.13,.9)
    return s.norm(s.verb(x,2.5,.5))
scratch=lambda d:s.norm(s.fade(s.filt(s.noise(d),1800,7000)*np.clip(np.sin(2*np.pi*7*s.T(d))+.35,0,1),.01,.04))
S={'call':call,'boom':s.boom,'click':s.click,'paper':lambda:s.paper(.7),'scratch':lambda:scratch(.55),'riser':lambda:s.riser(1.1),'static':lambda:s.fade(s.static(1.1),.05,.5),'thunder':s.thunder,'creak':s.creak,'ball':lambda:s.norm(s.click()+0),'city':lambda:s.fade(s.city(3.2),.3,.6),'wind':lambda:s.fade(s.wind(4),.5,1),'heart':lambda:s.heart(3)}
fx=np.zeros(N)
for sc,w,o,n,g in F['effects']: put(fx,S[n](),at(sc,w)+o,g)
# music: one chord every four beats, a pulse that stops dead where the story does
mu=np.zeros(N); beat=60/F['bpm']; stop,back=at(*F['silence'][0]),at(*F['silence'][1]); CH=[(55,110,164.8,220,261.6),(43.65,87.3,174.6,220,261.6),(65.4,98,164.8,196,261.6),(49,98,146.8,196,246.9)]
k=0;t=0
while t<T['dur']-1:
    c=CH[k%4]; put(mu,s.pad(beat*4+1.2,c[1:],1100),t,.20)
    for b in range(8):
        q=t+b*beat/2
        if not stop-.05<=q<back: put(mu,s.fade(np.tanh(2*np.sin(2*np.pi*c[0]*s.T(.2)))*np.exp(-s.T(.2)*13),.004,.03),q,.26 if b%2==0 else .15); put(mu,s.piano(c[2+(b*3)%3]*(2 if b%4 else 1),1.4,.8),q,.075)
    t+=beat*4;k+=1
g=np.ones(N); a,b=int(stop*SR),int(back*SR); g[a:b]=.1; g=np.convolve(g,np.ones(4800)/4800,'same'); mu*=g; put(mu,s.drone(T['dur']),0,.10)
env=np.sqrt(np.convolve(vo**2,np.ones(4800)/4800,'same')); duck=1-.5*np.clip(env/.09,0,1)
m=vo*.95+mu*duck*.9+fx*(.6+.4*duck)*.8; f=np.minimum(1,(T['dur']-np.arange(N)/SR)/.35); m*=f
wd=int(.011*SR); st=np.stack([m,m],1); side=mu*duck*.25*f; st[:,0]+=side; st[wd:,1]+=side[:-wd]; st/=max(1,np.abs(st).max()/.97); sf.write(f'{W}/mix.wav',st,SR)
cap=[]
import re
for q in T['scenes']:       # same line breaks as captions() in stage.js
    c=[]
    for i,w in enumerate(q['words']):
        c.append(w)
        if re.search(r'[.?!]$',w[0]) or w[0].endswith(',') and len(c)>1 or i==len(q['words'])-1:
            n=-(-len(c)//5); e=[int(len(c)*j/n+.5) for j in range(n+1)]; cap+=[[c[e[j]][1],' '.join(x[0] for x in c[e[j]:e[j+1]]),q['t1']] for j in range(n)]; c=[]
z=lambda t:f"{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t)%60:02d},{int(t%1*1000):03d}"
open(OUT[:-4]+'.srt','w').write('\n'.join(f"{i+1}\n{z(c[0])} --> {z(min(c[2],cap[i+1][0] if i+1<len(cap) else 1e9))}\n{c[1]}\n" for i,c in enumerate(cap)))
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{W}/picture.mp4','-i',f'{W}/mix.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000','-c:v','libx264','-preset','medium','-crf','20','-maxrate','12M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',OUT],check=True); print(OUT,os.path.getsize(OUT)>>20,'MB')
