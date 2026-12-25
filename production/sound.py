"""Original score and sound effects, synthesised from scratch (no samples, nothing to license)."""
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample
SR=48000; rng=np.random.default_rng(3)
def T(d): return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None,o=2):
    if lo: x=sosfilt(butter(o,lo,'high',fs=SR,output='sos'),x)
    if hi: x=sosfilt(butter(o,hi,'low',fs=SR,output='sos'),x)
    return x
def norm(x,p=1.): return x*p/(np.abs(x).max()+1e-9)
def noise(d): return rng.standard_normal(int(d*SR))
def lfo(d,rate,lo=0,hi=1):
    n=max(4,int(d*rate)+3); return np.interp(T(d)*rate,np.arange(n),rng.uniform(lo,hi,n))
def fade(x,a=.02,b=.05):
    x=x.copy(); n,m=min(len(x),int(a*SR)),min(len(x),int(b*SR))
    x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m); return x
_ir={}
def verb(x,sec=2.5,wet=.35,hi=5000):
    if sec not in _ir:
        h=noise(sec)*np.exp(-T(sec)*6.9/sec); _ir[sec]=filt(h,150,hi)/np.sqrt((h**2).sum())
    y=fftconvolve(x,_ir[sec]); y[:len(x)]=y[:len(x)]*wet+x*(1-wet*.5); y[len(x):]*=wet; return y
# ---- beds
def wind(d): return norm(filt(noise(d),120,700)*lfo(d,.6,.2,1)+.3*filt(noise(d),900,1600)*lfo(d,.4,0,1))
def rain(d):
    x=filt(noise(d),900,9000)*.5
    for _ in range(int(d*28)):
        i=rng.integers(0,len(x)-900); f=rng.uniform(1500,5000); x[i:i+900]+=rng.uniform(.3,1.6)*np.sin(2*np.pi*f*T(900/SR))*np.exp(-np.arange(900)/120)
    return norm(x)
def static(d):
    x=filt(noise(d),500,4500)*lfo(d,7,.35,1)
    p=(rng.random(len(x))<12/SR)*rng.uniform(-1,1,len(x))*14; return norm(x+filt(p,800,5000))
def room(d): return norm(filt(noise(d),None,220)+.02*np.sin(2*np.pi*60*T(d)))
def city(d):
    x=norm(filt(noise(d),60,500))*.6+norm(filt(noise(d),500,2500))*.12*lfo(d,.8,.3,1)
    for _ in range(int(d*3)):  # birds
        n=int(.12*SR); i=rng.integers(0,max(1,len(x)-n)); t=np.arange(n)/SR; f=rng.uniform(3200,5200)
        x[i:i+n]+=.10*np.sin(2*np.pi*(f*t+900*np.sin(2*np.pi*18*t)/18/6))*np.hanning(n)
    return norm(x)
def drone(d,root=41.2,dark=1.):
    t=T(d); x=0
    for m,g in((1,1),(1.004,.8),(1.5,.35),(2.01,.4),(2.12,.18*dark),(3.0,.12)):
        ph=2*np.pi*root*m*t; x=x+g*(np.sin(ph)+.35*np.sin(2*ph)+.2*np.sin(3*ph))*lfo(d,.25,.45,1)
    return norm(verb(filt(x,30,420),3.,.4)[:len(t)])
def pad(d,notes,bright=1400):
    t=T(d); x=0
    for f in notes:
        for det in(-.004,0,.005):
            ph=f*(1+det)*t+.0015*f*np.sin(2*np.pi*4.8*t)/(2*np.pi*4.8); x=x+2*(ph%1)-1
    a=np.minimum(1,t/(d*.45))*np.minimum(1,(d-t)/min(1.2,d*.3)); return norm(verb(filt(x,120,bright)*a,3.,.45)[:len(t)])
def piano(f,d=3.5,v=1.):
    t=T(d); x=0
    for n in range(1,9):
        fn=f*n*np.sqrt(1+.0004*n*n); x=x+np.sin(2*np.pi*fn*t)*np.exp(-t*(1.0+.75*n))*(.9**n)/n**1.1
    x=x+.04*filt(noise(d),300,1800)*np.exp(-t*60); return verb(fade(norm(x,v),.003,.3),2.8,.4)
# ---- one-shots
def boom(v=1.):
    t=T(2.6); x=np.sin(2*np.pi*(30*t+55*(1-np.exp(-t*7))/7))*np.exp(-t*2.2)+.35*filt(noise(2.6),None,900)*np.exp(-t*12); return norm(verb(np.tanh(x*1.8),3.,.35),v)
def riser(d): t=T(d)/d; return norm((filt(noise(d),700,6000)*.6+np.sin(2*np.pi*np.cumsum(180+520*t**2)/SR)*.25+np.sin(2*np.pi*np.cumsum(191+560*t**2)/SR)*.25)*t**2.6)
def heart(d,bpm=74):
    x=np.zeros(int(d*SR)); t=T(.25); b=np.sin(2*np.pi*(48*t+18*(1-np.exp(-t*30))/30))*np.exp(-t*17)
    for k in np.arange(0,d,60/bpm):
        for o,g in((0,1),(.27,.7)):
            i=int((k+o)*SR)
            if i+len(b)<len(x): x[i:i+len(b)]+=g*b
    return x
def knock():
    t=T(.35); x=sum(g*np.sin(2*np.pi*f*t)*np.exp(-t*q) for f,g,q in((96,1,20),(168,.8,26),(310,.45,38),(545,.25,55)))+.5*filt(noise(.35),200,2500)*np.exp(-t*110); return x
def knocks(n=3,gap=.52):
    x=np.zeros(int((n*gap+.6)*SR)); k=knock()
    for i in range(n): j=int(i*gap*SR); x[j:j+len(k)]+=k*(1+.08*i)
    return norm(verb(x,1.4,.3,3000))
def creak(d=1.3):
    t=T(d); f=70+45*np.sin(2*np.pi*.9*t)+lfo(d,9,-14,14); p=np.cumsum(f)/SR; x=np.exp(-((p%1)*14))*lfo(d,14,.3,1)
    return norm(verb(fade(filt(x,350,3200),.1,.3),1.8,.4))
def click(): t=T(.09); return norm(filt(noise(.09),900,7000)*np.exp(-t*90)+np.sin(2*np.pi*190*t)*np.exp(-t*60),.8)
def radio(x,crush=1.):
    y=np.tanh(filt(x,380,3100,3)*5*crush)/1.4; n=static(len(y)/SR)[:len(y)]; return norm(y*lfo(len(y)/SR,9,.8,1)[:len(y)]+.10*n)
def pitch(x,semi):
    """pitch shift by resampling + overlap-add stretch"""
    r=2**(semi/12); y=resample(x,int(len(x)/r)); n=2048; h=n//4; w=np.hanning(n); hop=h*len(y)/len(x)
    out=np.zeros(len(x)+n); y=np.pad(y,(0,2*n)); prev=None
    for i in range(len(x)//h):
        a=int(i*hop)
        if prev is not None:
            seg=y[max(0,a-300):a+300+n//2]; c=np.correlate(seg,prev[:n//2],'valid'); a=max(0,a-300)+int(np.argmax(c))
        out[i*h:i*h+n]+=y[a:a+n]*w; prev=y[a+h:a+h+n]
        if len(prev)<n: break
    return out[:len(x)]/2
# ---- sounds tied to a visible action in the 3D scenes
def step(kind='street',seed=0):
    r=np.random.default_rng(seed); t=T(.22); n=r.standard_normal(len(t)); f=r.uniform(.9,1.12)
    x=np.sin(2*np.pi*(95 if kind=='wood' else 70)*f*t)*np.exp(-t*42)*(1.1 if kind=='wood' else .7)+filt(n,500,3200)*np.exp(-t*55)*.8
    if kind=='wet': x=x*.6+filt(n,1800,8000)*np.exp(-((t-.05)/.045)**2)*.7
    return norm(fade(x,.002,.04))
def cloth(d=.6): return norm(fade(filt(noise(d),900,6500)*(np.sin(np.pi*T(d)/d)**2)*lfo(d,14,.3,1),.03,.1))
def beep(f=880,d=.12): t=T(d); return fade(np.sin(2*np.pi*f*t)+.2*np.sin(4*np.pi*f*t),.004,.03)
def tvon(seed=0): t=T(.5); r=np.random.default_rng(seed); return norm(np.sin(2*np.pi*(120*t))*np.exp(-t*9)+filt(r.standard_normal(len(t)),2000,9000)*np.exp(-t*30)*.9+np.sin(2*np.pi*np.cumsum(5200+2600*np.exp(-t*14))/SR)*np.exp(-t*10)*.12)
def thunder(d=3.2): t=T(d); return norm(fade(filt(noise(d),None,170)*np.exp(-t*1.3)*(1+.8*np.sin(t*9+2*np.sin(t*4)))+filt(noise(d),200,2600)*np.exp(-t*7)*.45,.004,.6))
def buzz(d): t=T(d); return norm(fade(sum(np.sin(2*np.pi*120*k*t)/k for k in(1,2,3,5,7))*lfo(d,9,.4,1),.05,.1))
def paper(d=1.2): return norm(fade(filt(noise(d),2200,9000)*np.clip(lfo(d,11,-1,1),0,1),.05,.2))
def drip(seed=0): t=T(.35); f=1500+seed%3*260; return norm(np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t*60)))/SR)*np.exp(-t*28))
def rattle(seed=0):                    # door chain and loose lock
    r=np.random.default_rng(seed); t=T(.45); x=np.zeros(len(t))
    for _ in range(9): i=int(r.uniform(0,.26)*SR); u=t[:len(t)-i]; x[i:]+=r.uniform(.3,1)*np.sin(2*np.pi*r.uniform(2600,6200)*u)*np.exp(-u*70)
    return norm(x+.25*filt(noise(.45),1800,6000)*np.exp(-t*14))
