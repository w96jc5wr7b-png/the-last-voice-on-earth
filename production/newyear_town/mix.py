"""Score + action-synced effects + narration mix for the New Year short. Everything synthesised."""
import sys,json,numpy as np,soundfile as sf
import os;sys.path.insert(0,os.environ.get('PROD','..'))
from sound import *
from scipy.signal import resample_poly
T_=json.load(open('tl.json'));D=T_['dur'];N=int((D+1)*SR);A={s['id']:s for s in T_['shots']};at=lambda i,o=0:A[i]['start']+o
mus=np.zeros((N,2));fx=np.zeros((N,2))
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR)
    if i<0:x=x[-i:];i=0
    n=min(len(x),N-i)
    if n>0:b[i:i+n,0]+=x[:n]*g*min(1,1-pan);b[i:i+n,1]+=x[:n]*g*min(1,1+pan)
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=.5,br=1.):
    t=T(d);f=hz(m);return fade(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(5+4*k))/k*br**(k-1) for k in range(1,6)),.002,.05)
def marimba(m,d=.6):t=T(d);f=hz(m);return fade(np.sin(2*np.pi*f*t)*np.exp(-t*7)+.3*np.sin(2*np.pi*3.93*f*t)*np.exp(-t*22),.002,.05)
def bass(m,d):t=T(d);f=hz(m);return fade(np.tanh(1.5*(np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)))*np.exp(-t*2.2),.005,.04)
def kick():t=T(.3);return np.sin(2*np.pi*(48*t+110*(1-np.exp(-t*32))/32))*np.exp(-t*13)
def clap():t=T(.2);n=filt(noise(.2),900,6500);return norm(n*(np.exp(-t*28)+.6*np.exp(-np.abs(t-.014)*300)))
def hat(d=.06):return norm(filt(noise(d),7500,15000)*np.exp(-T(d)*70))
def bell(m,d=2.2):t=T(d);f=hz(m);return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r,a,q in((1,1,2.2),(2.0,.45,3.2),(3.01,.2,5),(4.2,.08,8)))
K={}
def c(k,f):
    if k not in K:K[k]=f()
    return K[k]
def crowdv(d,cheer=1.):
    x=np.zeros(int(d*SR));t=T(d)
    for i in range(34):
        f=rng.uniform(170,430)*(1+.18*np.sin(2*np.pi*rng.uniform(.4,1.3)*t+rng.uniform(0,6))+.02*np.sin(2*np.pi*5.5*t+i));s=2*((np.cumsum(f)/SR)%1)-1
        x+=s*lfo(d,rng.uniform(1.5,4),0,1)**2
    y=filt(x,550,1300)+.6*filt(x,1700,3200)+.9*np.std(x)*filt(noise(d),700,3800)*lfo(d,3,.5,1)*cheer;return norm(verb(y,1.4,.35)[:len(t)])
def fw(seed):
    r=np.random.default_rng(seed);t=T(2.);x=np.sin(2*np.pi*(45*t+60*(1-np.exp(-t*20))/20))*np.exp(-t*7)+.7*filt(r.standard_normal(len(t)),None,1200)*np.exp(-t*9)
    p=(r.random(len(t))<70/SR)*r.uniform(.3,1,len(t))*np.exp(-((t-.7)/.4)**2);x+=1.6*filt(p*8,1800,9000);return norm(verb(x,1.8,.3))
def coin(s):r=np.random.default_rng(s);t=T(.3);f=r.uniform(2600,4200);return norm((np.sin(2*np.pi*f*t)+.6*np.sin(2*np.pi*f*1.52*t))*np.exp(-t*26))
def shutter():t=T(.12);x=filt(noise(.12),1800,8000);return norm(x*(np.exp(-t*120)+.8*np.exp(-np.abs(t-.055)*160)))
def popp(f=420):t=T(.14);return norm(np.sin(2*np.pi*np.cumsum(f*(1+1.4*np.exp(-t*45)))/SR)*np.exp(-t*30))
def magic(d=1.):
    x=np.zeros(int((d+1.2)*SR))
    for i in range(16):
        b=bell(84+[0,2,4,7,9,12,14,16][i%8]+(12 if i>7 else 0),.7);j=int(i/16*d*.8*SR);x[j:j+len(b)]+=b*(.3+i/16)
    return norm(verb(x,1.8,.4))
def poof():t=T(.8);return norm(filt(noise(.8),200,2600)*np.exp(-t*6)*np.minimum(1,t*40))
def bite():
    x=np.zeros(int(.3*SR));t=T(.05)
    for i in range(6):j=int((i*.035+rng.uniform(0,.01))*SR);x[j:j+len(t)]+=filt(noise(.05),900,6000)*np.exp(-t*80)*rng.uniform(.5,1)
    return norm(x)

W=lambda i,k:A[i]['start']+A[i]['words'][k]
def pizz(m,d=.35):t=T(d);f=hz(m);return fade(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(11+5*k))/k for k in range(1,5)),.002,.04)
def bonk():t=T(.35);return norm(np.sin(2*np.pi*np.cumsum(520*np.exp(-t*7)+160)/SR)*np.exp(-t*12))
def boing():t=T(.6);return norm(np.sin(2*np.pi*np.cumsum(190+90*np.sin(2*np.pi*9*t*np.exp(-t)))/SR)*np.exp(-t*5))
def squeak():t=T(.12);return norm(np.sin(2*np.pi*np.cumsum(1500+900*np.sin(np.pi*t/.12))/SR)*np.sin(np.pi*t/.12))
def whoosh(d=.35):t=T(d);return norm(filt(noise(d),500,5000)*np.sin(np.pi*t/d)**2)
def sneeze():t=T(.55);e=np.where(t<.18,(t/.18)**2*.35,np.exp(-(t-.18)*12));return norm(filt(noise(.55),900,7500)*e)
def woof(p=1.):t=T(.42);f=(150*np.exp(-t*3)+75)*p;ph=np.cumsum(f)/SR;x=2*(ph%1)-1;return norm(verb(np.tanh(3*filt(x,90,1500)+.6*filt(noise(.42),300,1800))*np.exp(-t*8)*np.minimum(1,t*60),1.2,.3))
def scratch():t=T(.5);return norm(filt(noise(.5),500,5000)*(1+np.sin(2*np.pi*np.cumsum(60*np.exp(-t*7))/SR*3))*np.exp(-t*5)*np.minimum(1,t*80))
def seg(x,t,g):put(fx,fade(x,.05,.08),t,g)
fz=W('h2','a');cr=at('h2');fun=at('i1');qt=at('j1');fix=at('k1');back=at('l1');dg=W('m2','a')
BPM=112;b=60/BPM
# the town groove: dry pizzicato, marimba hook, claps. Drops out completely for the punchlines.
def groove(a,z,key=0,fill=1.,drums=1):
    pr=[(45,(57,60,64)),(41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62))];n=int(np.ceil((z-a)/(b/2)))
    hook=[76,None,72,None,74,72,None,69,72,None,69,67,None,69,None,None]
    for k in range(n):
        t=a+k*b/2
        if t>z-.08:break
        r,ch=pr[(k//8)%4]
        if k%4 in(0,3):put(mus,c(f'B{r+key}',lambda:bass(r+key-12,.3)),t,.34)
        if k%2:
            for q,m in enumerate(ch):put(mus,c(f'z{m+key}',lambda:pizz(m+key+12)),t+q*.006,.13,.25*(q-1))
        h=hook[k%16]
        if h and (k//16)%2==0 or h and fill>1:put(mus,c(f'M{h+key}',lambda:marimba(h+key,.5)),t,.17,.2)
        if drums:
            if k%4==0:put(mus,c('kick',kick),t,.42)
            if k%4==2:put(mus,c('clap',clap),t,.2)
            put(mus,c('hat',hat),t,.045 if k%2 else .025,.2)
groove(0,at('e2',.45));groove(at('e3'),at('g1'),0,1.,1)
for i in range(6):put(mus,c('tk',click),at('g1')+i*.5,.3)
put(mus,pad(cr-at('g1')+.2,[hz(m) for m in(45,52,57,60)],1500),at('g1'),.35);put(fx,riser(fz-at('g1')),at('g1'),.3)
put(mus,scratch(),fz-.02,.5);put(fx,boom(),fz,.5)
groove(fun,qt-.1,3,2.)
put(mus,scratch(),qt-.1,.3)
for i,m in enumerate([64,60,57,59,60,57]):put(mus,c(f'pi{m}',lambda:piano(hz(m),3)),qt+.1+i*.72,.3)
seg(wind(fix-qt+.3),qt,.13)
put(mus,pad(back-fix+.2,[hz(m) for m in(45,52,57,60,64)],1300),fix,.32)
for k in range(int((back-fix)/(b/2))):put(mus,c(f'z{[57,60,64,69][k%4]}',lambda:pizz([57,60,64,69][k%4]+12)),fix+k*b/2,.05+.17*k*b/2/(back-fix))
put(fx,riser(1.9),back-1.9,.28)
groove(back,dg-.35,0,2.);put(mus,pad(dg-back,[hz(m) for m in(48,55,60,64)],2200),back,.18)
groove(at('m3',.75),D-.05,0,2.)
# effects
F=[fw(i) for i in range(6)]
for t in(.05,.6,1.3,2.1,3.0,4.4,5.4,at('e1',.3),at('e1',1.3),at('e2',.1),at('g2',.4),at('g2',1.1),at('h1',.3),at('h2',.4),back+.02,back+.18,back+.4,back+.7,at('l2',.3),at('l3',.4),at('m1',.4),at('m1',1.5)):put(fx,F[int(t*10)%6],t,.42 if back<=t<back+.6 else .16,rng.uniform(-.5,.5))
seg(crowdv(at('b1')),0,.12);seg(crowdv(at('e2',.7)-at('e1')),at('e1'),.13);seg(crowdv(fz-at('g1')),at('g1'),.2);seg(crowdv(dg-back+.1),back,.24)
bub=lambda t:put(fx,c('bub',lambda:popp(520)),t,.24)
for t in(at('a2',A['a2']['dur']*.42),at('a2',A['a2']['dur']*.42+.12),at('a2',A['a2']['dur']*.42+.24),at('b1',.05),at('c1',.05),at('d1',.08),at('e1',.05),at('e1',.2),at('e1',.35),at('e1',A['e1']['dur']*.64),W('h2','b'),at('j2',.05),at('j2',W('j2','a')*0+A['j2']['words']['a']*.62),at('k3',.25),at('l3',.12),W('m1','a')+.1):bub(t)
a=at('b1',A['b1']['dur']*.55)
for i in range(16):put(fx,c(f'co{i%7}',lambda:coin(i%7)),a+.1+i*.055,.07,rng.uniform(-.6,.6))
put(fx,c('mg',lambda:magic(.5)),a-.1,.2);put(fx,c('mg',lambda:magic(.5)),at('c1',A['c1']['dur']*.5),.2)
put(fx,riser(.8),at('c1',A['c1']['dur']-.8),.2);put(fx,boom(),at('c2'),.45);seg(norm(filt(noise(1.6),70,500)*np.sin(np.pi*T(1.6)/1.6)**2),at('c2'),.35)
put(fx,poof(),at('d2',A['d2']['dur']*.3),.6);put(fx,boom(),at('d2',A['d2']['dur']*.3),.4)
put(fx,sneeze(),at('e2',A['e2']['dur']*.52-.18),.75)
for i in range(7):put(fx,c('pf',lambda:filt(poof(),None,900)),at('e3',.1+i*.2),.16,rng.uniform(-.5,.5))
for i in range(2):put(fx,c('sq',squeak),at('f1',.3+i*.4),.05)
for e in('f1','f2','f3','f4','i2','i3','i4','l2'):put(fx,c('wh',whoosh),at(e,-.12),.10)
h1=at('h1',A['h1']['dur']*.6);put(fx,bonk(),h1,.5);put(fx,boing(),h1+.03,.3)
for i in range(4):put(fx,bite(),at('i2',.05+i*A['i2']['dur']/3.2),.3)
t=T(A['i3']['dur']);seg(norm(filt(2*((np.cumsum(70+45*t+6*np.sin(2*np.pi*3*t))/SR)%1)-1,60,900)),at('i3'),.2);put(fx,fade(np.sign(np.sin(2*np.pi*392*T(.16))),.01,.03),at('i3',.25),.07);put(fx,fade(np.sign(np.sin(2*np.pi*392*T(.16))),.01,.03),at('i3',.47),.07)
for i in range(4):put(fx,c('sq',squeak),at('i4',.15+i*.16),.09)
# joke dies: crickets
for i in range(3):
    t=T(.32);put(fx,fade(np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*28*t)>0)*np.sin(np.pi*t/.32),.01,.02),W('j2','a')+.25+i*.5,.10,.4)
ka=A['k2']['words']['a']
for i in range(8):put(fx,c(f'j{i}',lambda:popp(300+i*45)),at('k2',i*ka/8),.26)
for i in range(9):put(fx,c('tk',click),at('k2',ka+.05+i*.11),.35)
put(fx,c('mg2',lambda:magic(.9)),at('k3',.7),.25)
put(fx,boom(),dg+.12,.9);put(fx,thunder(1.6),dg+.05,.35);put(fx,woof(),dg+.95,.8);put(fx,woof(.95),dg+1.2,.6)
put(fx,whoosh(.4),at('m3',.3),.4)
t=T(.45);put(fx,norm(filt(noise(.45),250,2400)*(1+.8*np.sin(2*np.pi*22*t))*np.sin(np.pi*t/.45)),at('m3',.5),.45);put(fx,boing(),at('m3',.6),.35);put(fx,woof(1.05),at('m3',1.2),.35)
# ---- narration on top, music ducked under it
x,sr=sf.read('vo.wav');x=resample_poly(x,2,1);x=filt(x,75);x=x+.25*filt(x,2500,7000);e=np.sqrt(np.maximum(0,fftconvolve(x**2,np.ones(2400)/2400,'same')));g=np.minimum(1,(.13/np.maximum(e,.02))**.35);x=np.tanh(1.2*norm(x*g,.95))/np.tanh(1.2)*.86
vo=np.zeros(N);n=min(N,len(x));vo[:n]=x[:n];env=fftconvolve((np.abs(vo)>.02).astype(float),np.hanning(int(.35*SR))/np.hanning(int(.35*SR)).sum(),'same');duck=1-.45*np.clip(env*1.6,0,1)
mus/=np.abs(mus).max();fx=np.tanh(fx*1.1)
m=mus*.36*duck[:,None]+fx*.62*(1-.3*np.clip(env*1.6,0,1))[:,None]
rv=np.sqrt((vo[np.abs(vo)>.02]**2).mean());act=np.abs(vo)>.02;print('voice/bed dB during speech',round(20*np.log10(rv/np.sqrt((m[act]**2).mean())),1))
o=m+vo[:,None];tail=int(.12*SR);k=int(D*SR);o=o[:k];o[-tail:]*=np.linspace(1,0,tail)[:,None]**1.3
o=np.tanh(o*1.02)*.93;sf.write('mix.wav',o,SR)
