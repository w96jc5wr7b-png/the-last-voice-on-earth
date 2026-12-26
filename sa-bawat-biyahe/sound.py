"""Original score on sampled instruments, real recorded effects (see CREDITS_SOUNDS.md), mixed with the voices. WORK=dir python sound.py"""
import os,sys,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','production'));import sound as Z
from sound import SR,T,filt,norm,noise,lfo,fade,verb
W=os.environ['WORK'];TL=json.load(open(W+'/timeline.json'));N=int(TL['total']*SR)+SR;ids=[s['id'] for s in TL['shots']];SH={s['id']:s for s in TL['shots']}
mus=np.zeros((N,2));fx=np.zeros((N,2));vo=np.zeros(N)
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR);x=x[:max(0,N-i)]*g
    if len(x):b[i:i+len(x),0]+=x*(1-max(0,pan));b[i:i+len(x),1]+=x*(1+min(0,pan))
import mido,subprocess,librosa
from sfx_list import C as CLIPS
rng=np.random.default_rng(8);_ev=[]
# ---- the band: every cue is written as MIDI and played by sampled instruments (FluidR3 GM)
CH={'C':[48,52,55,60,64],'G':[43,50,55,59,62],'Am':[45,52,57,60,64],'F':[41,48,53,57,60],'Dm':[50,57,62,65,69],'Em':[40,47,52,55,59],'E':[40,47,52,56,59],'Fm':[41,48,53,56,60]}
HAP=[76,79,81,79,76,74,72,74, 74,76,79,76,74,71,67,71, 72,76,81,79,76,72,69,72, 77,76,74,72,74,76,74,67]
THM=[(76,2),(79,1),(81,1),(79,3),(74,1),(76,2),(72,1),(74,1),(69,4),(77,2),(76,1),(72,1),(74,3),(71,1),(72,2),(74,1),(76,1),(74,4)]
#      nylon  steel  piano bass  strings cello flute contrabass-tremolo
INS=dict(gtr=(0,24,40),stl=(1,25,86),pno=(2,0,64),bas=(3,32,64),str=(4,48,64),cel=(5,42,50),flt=(6,73,76),trm=(7,44,64),uke=(8,24,92),drm=(9,0,64))
def track(a,b,fn,g=1.,fi=.4,fo=1.2):
    s,e=SH[a]['t0'],SH[b]['t0']+SH[b]['d'];d=e-s;E=[]
    def ev(i,n,t,l,v):
        t=max(0,t+rng.normal(0,.006));E.append((t,1,INS[i][0],int(n),int(np.clip(v+rng.normal(0,4),12,120))));E.append((t+l,0,INS[i][0],int(n),0))
    fn(ev,d);mf=mido.MidiFile(ticks_per_beat=480);tr=mido.MidiTrack();mf.tracks.append(tr)
    for c,p,pan in INS.values():
        if c!=9:tr.append(mido.Message('program_change',channel=c,program=p,time=0))
        tr.append(mido.Message('control_change',channel=c,control=10,value=pan,time=0));tr.append(mido.Message('control_change',channel=c,control=91,value=70,time=0))
    last=0
    for t,on,c,n,v in sorted(E,key=lambda x:(x[0],x[1])):
        k=int(t*960);tr.append(mido.Message('note_on' if on else 'note_off',channel=c,note=n,velocity=v,time=k-last));last=k
    f=f'{W}/cue_{a}';mf.save(f+'.mid');subprocess.run(['fluidsynth','-ni','-q','-g','.7','-r',str(SR),'-F',f+'.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    x,_=sf.read(f+'.wav');os.remove(f+'.wav');n=min(len(x),int((d+.8)*SR));x=x[:n];m=int((d+.75)*SR);env=np.ones(n);q=int(fi*SR);env[:q]=np.linspace(0,1,q);q=int(fo*SR);z=min(m,n);env[z-q:z]=np.linspace(1,.0,q)**1.3;env[z:]=0
    i=int(s*SR);x=(x*env[:,None])[:N-i];mus[i:i+len(x)]+=x*g/max(1e-6,np.percentile(np.abs(x),99.5))*.30
def happy(bpm=112,mel=1,drum=1,prog=('C','G','Am','F')):
    def f(ev,d):
        q=60/bpm
        for k in range(int(d/q)+1):
            c=CH[prog[(k//4)%len(prog)]];t=k*q
            if k%2==0:ev('bas',c[0]-(12 if c[0]>46 else 0),t,q*1.6,84)
            for o,w,up in((0,74 if k%2==0 else 86,0),(.5,60,1),(.75,46,0)) if k%2 else((0,80,0),(.5,58,1)):
                for i,m in enumerate(c[1:][::-1] if up else c[1:]):ev('uke',m+12,t+(o+.02*(o==.5))*q+i*.012,q*.55,w-i*3)
            if k%4 in(0,2):ev('stl',c[2],t,q*1.8,50)
            if drum:
                ev('drm',36,t,.1,88) if k%2==0 else ev('drm',39,t,.1,58)
                for j in range(2):ev('drm',70,t+j*q/2,.05,62 if j else 44)
                if k%8==7:ev('drm',54,t+q/2,.1,58)
            if mel==2 or(mel==1 and (k//32)%2==0):ev('flt',HAP[k%32],t,q*.92,70)
    return f
def slow(bpm,prog,mel=None,inst='pluck',pad=1,oct=0):
    def f(ev,d):
        q=60/bpm;bar=4*q;k=0
        while k*bar<d:
            c=CH[prog[k%len(prog)]];grow=min(1.25,.8+k*.05)
            for j in range(8):
                m=c[[0,2,3,4,3,2,4,3][j]]
                if inst=='pluck':ev('gtr',m+(12 if j else 0),(k*4+j*.5)*q,q*1.7,66 if j else 78)
                else:ev('pno',m,(k*4+j*.5)*q+rng.uniform(0,.02),q*1.9,(44 if j else 56)*min(1.1,grow))
            if pad:
                for m in c[1:4]:ev('str',m+12,k*bar,bar*1.02,40*grow)
                ev('cel',c[0] if c[0]>43 else c[0]+12,k*bar,bar*.98,46*grow)
            k+=1
        if mel:
            t=0;i=0
            while t<d:
                m,l=THM[i%len(THM)];ev('pno',m+oct,t,l*q*1.05,72)
                if i>=len(THM):ev('str',m,t,l*q,58)
                t+=l*q;i+=1
    return f
def drive(ev,d):
    q=60/126;pr=['Am','F','Dm','E']
    for k in range(int(d/q)+1):
        c=CH[pr[(k//8)%4]];r=c[0]+(12 if c[0]<43 else 0);ev('drm',36,k*q,.1,92)
        for j in range(2):ev('bas',r-12,(k+j*.5)*q,q*.4,88-j*18);ev('cel',r,(k+j*.5)*q,q*.35,72-j*14)
        for j in range(4):ev('stl',c[1+(j+k)%4]+12,(k+j/4)*q,q*.35,74 if j==0 else 56);ev('drm',70,(k+j/4)*q,.05,50 if j%2 else 34)
        if k%2:ev('drm',37,k*q,.1,60)
        if k%8==0:
            for m in c[1:4]:ev('str',m+12,k*q,q*8,46)
def tense(root=36.7,hb=78,rise=0):
    b=int(round(69+12*np.log2(root/440)))
    def f(ev,d):
        t=0;i=0
        while t<d:
            for m,v in((b,62),(b+12,52),(b+19,40)):ev('cel',m,t,4.2,v)
            ev('trm',b+24,t,4.1,30+10*(i%3));ev('trm',b+25 if i%2 else b+27,t+2,2.2,26+10*(i%3))
            if i%2:ev('pno',b+36+[0,1,3,1][i//2%4],t+1,2.5,48)
            t+=4;i+=1
        if hb:
            for t in np.arange(0,d,60/hb):ev('drm',41,t,.1,72);ev('drm',41,t+.24,.1,52)
        if rise:
            for j,t in enumerate(np.arange(max(0,d-rise),d,.125)):
                for m in(b+24,b+25,b+30):ev('trm',m+int(j/6),t,.16,min(110,36+j*2))
    return f
print('music',flush=True)
track('h1','h2',tense(36.7,84,2.2),.55,.8,.25);track('title','title',slow(56,['Am','F','C','E'],None,'piano'),.6,.5,.8)
track('1a','2a',happy(112,2),.9,.5,1.2);track('3a','3d',happy(104,1,0),.55,.6,1.4)
track('4a','4c',slow(66,['Am','F','C','G'],None,'piano'),.55,.6,1.2);track('5a','6b',happy(118,0),.42,.5,1.);track('7a','7b',slow(80,['Am','F','C','G'],pad=0),.42,.5,1.)
track('8a','8d',drive,.62,.5,1.2);track('9a','9c',slow(54,['Am','Em','F','Em'],inst='piano'),.62,.8,1.);track('10a','10c',tense(41.2,92),.55,.5,.8)
track('11a','11e',drive,.5,.5,1.4);track('12a','12b',slow(56,['Dm','Am','Fm','E'],inst='piano'),.55,.6,1.);track('13a','13d',tense(36.7,0),.4,1.,1.2)
track('13e','13i',slow(60,['F','G','Em','Am','Dm','G','C','C'],1,'piano'),.85,.8,1.6);track('14a','14d',slow(92,['C','G','Am','F'],None,'pluck'),.6,.8,1.4)
track('15a','15d',slow(88,['C','G','Am','F'],1,'pluck',oct=0),.72,.6,1.2);track('16a','16b',tense(36.7,0),.5,.8,.6);track('17a','17c',tense(34.6,96,5),.9,.4,.3)
track('w1','w1',slow(58,['C','Am','F','G'],None,'piano',pad=0),.4,1.,.8);track('18a','18c',slow(50,['F','C','Dm','Am'],1,'piano'),.8,1.2,2.2);track('19a','19c',tense(41.2,0),.5,1.0,.6)
track('20a','20b',slow(54,['F','G','Em','Am','F','G','C','C'],1,'piano'),1.0,.8,2.2);track('21a','23b',slow(72,['C','G','Am','F'],1,'pluck'),.85,1.0,2.0)
# ---- effects: real recordings
print('fx',flush=True)
def clip(i,a=0,b=5,peak=1.):
    x,sr=sf.read(f'{W}/esc/{i}.wav');x=x[int(a*sr):int(b*sr)];x=librosa.resample(x,orig_sr=sr,target_sr=SR);return fade(x*peak/(np.abs(x).max()+1e-9),.008,.06)
def loop(k,d,lo=0,hi=5,speed=1.):                    # cross-faded loop over the takes of one sound
    q=int(.6*SR);out=np.zeros(int(d*SR)+6*SR);p=0;j=0;w=np.sin(np.linspace(0,np.pi/2,q))
    while p<d*SR:
        x,sr=sf.read(f"{W}/esc/{CLIPS[k][j%len(CLIPS[k])]}.wav");nz=np.nonzero(np.abs(x)>1e-4)[0];x=x[:nz[-1]] if len(nz) else x;x=librosa.resample(x[int(lo*sr):int(hi*sr)],orig_sr=sr*speed,target_sr=SR);x=x/(np.sqrt((x**2).mean())+1e-9)*.2;m=min(q,len(x)//3);x[:m]*=np.sin(np.linspace(0,np.pi/2,m));x[-m:]*=np.cos(np.linspace(0,np.pi/2,m));out[p:p+len(x)]+=x;p+=len(x)-m;j+=1
    return np.tanh(out[:int(d*SR)])
def on(i,x,t=0,g=.2,p=0.):
    q=SH[i];t-=q['in']
    if t<0:x=fade(x[int(-t*SR):],.03,.06) if len(x)>-t*SR+4000 else x[:0];t=0
    if t<q['d']+.1:put(fx,x[:int((q['d']+1.2-t)*SR)],q['t0']+t,g,p)
def bed(a,b,k,g,**o):s,e=SH[a]['t0'],SH[b]['t0']+SH[b]['d'];put(fx,fade(loop(k,e-s,**o),.4,.4),s,g)
bed('h1','h2','wind',.10);bed('h1','title','crickets',.04);bed('1a','2a','birds',.10);bed('3a','3a','birds',.12);bed('5a','5b','birds',.10);bed('14b','14b','birds',.10);bed('21a','21a','birds',.06)
bed('1a','1b','traffic',.10);bed('1f','1f','traffic',.10);bed('8a','8b','traffic',.30);bed('10b','10c','traffic',.28);bed('11a','11e','traffic',.17);bed('16a','16b','traffic',.06);bed('19a','19a','traffic',.12);bed('21b','21c','traffic',.10)
bed('8c','8d','rain',.42);bed('9a','9a','rainroof',.22);bed('9b','9c','rainroof',.09);bed('9a','9c','crickets',.05);bed('13a','13i','crickets',.045);bed('16b','18c','crickets',.07);bed('19a','20b','crickets',.05);bed('21d','21d','crickets',.05);bed('23a','23a','crickets',.05)
bed('17a','17d','wind',.12);bed('18a','18c','wind',.14);bed('20a','20b','wind',.09);bed('w1','w1','crickets',.03);bed('19b','20b','siren',.05)
def ride(i,g,a=0,d=None,sp=1.35):d=d or SH[i]['d']+SH[i]['in']-a+.25;on(i,fade(filt(loop('moto2',d,speed=sp)+.7*loop('moto',d,speed=sp*1.3),70,4200),.35,.35),a,g)
for i,g in dict(title=.09,h1=.24,h2=.3,**{'1a':.26,'1b':.14,'1c':.22,'1d':.22,'1f':.26,'8a':.16,'8c':.26,'10b':.32,'11b':.28,'11d':.24,'17a':.34,'17b':.32,'21a':.16}).items():i in SH and ride(i,g,sp=1.35 if i[0]!='1' or len(i)<3 else 1.5)
ride('1e',.2,0,1.1);ride('16b',.24,0,1.2);on('10c',loop('moto',SH['10c']['d']),0,.10)
g0=loop('moto2',3.4,speed=1.7);on('17d',filt(g0,80,4500)*np.linspace(1,.03,len(g0))**1.5,2.3,.42);on('8a',loop('truck',SH['8a']['d']),0,.10)
H=CLIPS['horn'];hn=lambda k:clip(H[k],*[(0,.75),(1.3,3.1),(0,.3),(.1,1.4),(0,.95)][k])
for t,k in((.25,0),(.95,2),(1.35,3),(2.9,4),(3.7,0)):on('8a',hn(k),t,.20,rng.uniform(-.6,.6))
on('10b',hn(1),2.75,.42);on('10b',hn(4),3.2,.38);on('10b',norm(filt(noise(.75),1500,3400)*np.hanning(int(.75*SR))),3.25,.07);on('10c',hn(0),.05,.2)
CO=[clip('3-146873-A',0,.75),clip('3-149042-A',0,.5),clip('4-154443-A',0,.85),clip('3-125418-A',.05,.7)]
for i,ts in {'9a':(2.6,3.6),'9b':(1.95,4.85),'11c':(1.65,),'13a':(.45,1.05),'13f':(1.6,),'13i':(.6,)}.items():
    for j,t in enumerate(ts):on(i,verb(CO[(j+len(ts))%3],.5,.1),t,.42 if i!='13i' else .22)
L=SH['13d']['lines'][0]['e'];on('13d',verb(CO[0],.5,.1),L+.05,.5);on('13d',verb(CO[1],.5,.1),L+.75,.45)
on('9b',loop('sleep',SH['9b']['d']),0,.10);on('17c',clip('3-166125-A',.9,3.),2.2,.2)
on('7a',clip('1-81001-A',0,1.05),.0,.7);on('3a',clip('1-51805-A',1.1,2.0),0,.22);on('13a',clip('1-51805-A',2.8,4.2),1.1,.26);on('9a',clip('1-51805-A',1.1,2.0),.1,.22);on('7a',clip('1-51805-A',2.8,4.0),1.0,.2)
on('9c',clip('3-148297-A',0,1.95),1.4,.30)
def ding(ns=(79,84)):
    F=lambda n:440*2**((n-57)/12);return norm(sum(np.pad(np.sin(2*np.pi*F(n)*T(.5))*np.exp(-T(.5)*9),(int(i*.11*SR),int((len(ns)-i)*.11*SR)))[:int(.8*SR)] for i,n in enumerate(ns)))   # the app's own chime is a synthetic sound in real life too
for t in(.3,.8,1.3,1.8):on('11a',ding(),t,.13)
for t in(2.6,2.9):on('11a',ding((67,60)),t,.12)
on('11e',ding(),2.7,.15);on('16a',ding(),.3,.14);on('16a',ding((79,84,88)),4.4,.15);on('12a',ding((76,79,76)),.05,.12);on('5d',ding((76,79,76)),.1,.12)
on('8c',clip('3-144891-A',.9,4.9),1.65,.75);on('9a',clip('3-144891-A',1.1,4.9),.6,.3);on('11c',loop('moto',1.2,speed=.7)*lfo(1.2,14,0,1),0,.35)
LA={'3d':('1-30039-A',.0,3.4,.40),'5c':('1-30043-A',.2,3.6,.42),'5d':('1-30039-A',2.4,5,.16),'1d':('2-109759-A',2.9,5,.18),'3a':('4-164243-A',.2,2.4,.14)}
for i,(k,a,b,g) in LA.items():on(i,clip(k,a,b),.15,g)
on('5d',clip('1-30043-A',.2,3.2),2.4,.22);on('5c',clip('1-36164-A',0,1),1.9,.2)
for i,t in(('3b',.5),('4c',.9),('14a',1.6),('15c',3.2),('5a',1.3),('7b',5.0),('12b',.5),('12b',.95),('12b',1.4)):on(i,Z.paper(.35),t,.08)
on('17c',Z.boom(),.05,.3);on('17d',Z.boom(),1.3,.7);on('17d',clip('1-81001-A',.42,.62),1.3,.5);on('17d',norm(filt(noise(.5),40,420)*np.exp(-T(.5)*10)),2.95,.5)
on('17d',fade(np.sin(2*np.pi*3900*T(4.)),.5,3.),2.2,.022);on('19c',Z.boom(),2.3,.35);on('19d',Z.boom(),.65,.4)
for i,k,g,sp in(('5b','steps',.22,1.),('14b','steps',.22,1.),('19a','steps',.24,1.),('13a','steps',.14,.9),('9a','steps',.16,.85),('1g','steps',.14,.8)):on(i,loop(k,min(SH[i]['d'],4.5) if i!='9a' else 2.2,speed=sp),.05,g)
on('title',Z.boom(),.02,.6);on('18b',Z.boom(),.0,.2)
for t in(0,.42):on('h1',ding((76,79,76)),t,.1);on('18a',ding((76,79,76)),t*2.1,.16)
for t in(1.,1.42):on('w1',filt(ding((69,)),300,900),t,.05)
# ---- voices
for s in TL['shots']:
    for l in s['lines']:
        f=f"{W}/vo3/{l['wav']}"
        if not os.path.exists(f):continue
        a,r0=sf.read(f);a=a if a.ndim==1 else a.mean(1);a=librosa.resample(a,orig_sr=r0,target_sr=SR) if r0!=SR else a;who=l['who']
        if '#' in who or who=='titser':a=norm(np.tanh(filt(a,380,3000,3)*5),.42)
        elif '~' in who:a=verb(a,1.4,.22)
        elif s['id'][:2] in('19','20','17') or who=='nar':a=verb(a,1.3,.11)
        else:a=verb(a,.4,.06)
        i=int((s['t0']-s['in']+l['s'])*SR);a=a[:N-i];vo[i:i+len(a)]+=a
e=np.abs(vo);h=int(.05*SR);e=np.convolve(e,np.ones(h)/h,'same')[::480];e=np.array([e[max(0,i-20):i+35].max() for i in range(len(e))]);duck=1-.52*np.clip(np.repeat(e,480)[:N]/.05,0,1);duck=np.pad(duck,(0,N-len(duck)),mode='edge');k=int(.12*SR);cs=np.cumsum(np.insert(duck,0,np.full(k,duck[0])));duck=(cs[k:]-cs[:-k])/k
duck=duck if len(duck)==N else np.resize(duck,N)
m=mus*duck[:,None]*1.0+fx*(.4+.6*duck[:,None])+vo[:,None]*1.55
m=np.tanh(m*1.15)*.93;sf.write(W+'/mix.wav',m[:int(TL['total']*SR)],SR);print('mix',round(len(m)/SR),'peak',round(np.abs(m).max(),2),'rms',round(np.sqrt((m**2).mean()),3))
