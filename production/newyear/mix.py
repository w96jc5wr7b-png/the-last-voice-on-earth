"""Score + action-synced effects + narration mix for the New Year short. Everything synthesised."""
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,__import__('os').environ.get('PROD','..'))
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
mid=A['2a']['start'];up=at('2b1');dn=at('3b1');re=at('4a');wm=at('5a')
# 1 mystery: pad, sparse music box, clock ticks, riser
for i,(ch) in enumerate([(45,52,57,60,64),(41,48,57,60,65),(38,50,57,62,65),(40,47,56,59,64)]):
    put(mus,pad(mid/4+1.3,[hz(m) for m in ch],1300),i*mid/4,.30)
for i,m in enumerate([76,72,71,69,76,77,72,69,74,77,81,77,76,80,83,88]):put(mus,c(f'b{m}',lambda:verb(bell(m,1.6),2,.4)),.2+i*mid/16,.11,(-1)**i*.4)
for k in range(1,14):
    t=mid-k
    if t>.05:put(fx,c('tk',click),t,.10 if k>5 else .24);put(mus,c('tb',lambda:norm(kick())),t,.18 if k>5 else .5)
put(fx,riser(3.4),mid-3.4,.22)
# 2 midnight + upbeat, tempo fitted so the section ends on a bar
put(mus,boom(),mid,.85);put(fx,norm(verb(sum(np.pad(bell(m,1.6),(int(i*.05*SR),int((12-i)*.05*SR)))for i,m in enumerate([72,76,79,84,88,91,96,91,96,100,103,108])),2.4,.45)),mid+.05,.32)
put(mus,pad(up-mid+.8,[hz(m) for m in(48,55,60,64,67,72)],2600),mid,.42)
bars=round((dn-up)/(240/124));bt=(dn-up)/bars/4
prog=[(48,(60,64,67)),(43,(59,62,67)),(45,(60,64,69)),(41,(60,65,69))]
for b in range(bars):
    r,ch=prog[b%4];t0=up+b*4*bt;last=b==bars-1
    put(mus,pad(4*bt+.5,[hz(m) for m in ch],2200),t0,.16)
    for s in range(16):
        t=t0+s*bt/4;m=(ch*2)[[0,1,2,4,1,2,5,4][s%8]%6]+(12 if s%8>3 else 0)
        put(mus,c(f'p{m}',lambda:pluck(m+12,.45,.8)),t,.115*(1.25 if s%4==0 else .85),.45*(-1)**s)
        if s%2==0:put(mus,c('hat',hat),t,.05 if s%4 else .03,.2)
        if s in(0,3,6,8,11,14):put(mus,c(f'ba{r}',lambda:bass(r-12,.34)),t,.27)
    for q in range(4):
        if not(last and q==3):put(mus,c('kick',kick),t0+q*bt,.42)
        if q%2:put(mus,c('clap',clap),t0+q*bt,.16)
    if b%2==0:
        for j,m in enumerate([76,79,84,83] if b%4==0 else [81,79,76,74]):put(mus,c(f'm{m}',lambda:marimba(m,.6)),t0+j*bt,.13,.2)
# 3 tension: low pizzicato, soft tick, drone
put(mus,verb(fade(norm(pitch(pad(1.6,[hz(m) for m in(60,64,67)],1800),-3)),.02,.6),2,.3),dn,.25)
n8=round((re-dn)/(60/96/1));b2=(re-dn)/n8
for k in range(n8):
    r,ch=[(45,(57,60,64)),(41,(57,60,65)),(38,(57,62,65)),(40,(56,59,64))][k//4%4];t=dn+k*b2
    put(mus,c(f'z{r}',lambda:verb(pluck(r,.5),1.2,.25)),t,.30)
    put(mus,c(f'z{ch[k%3]}',lambda:verb(pluck(ch[k%3],.4),1.2,.3)),t+b2/2,.17,.3*(-1)**k)
    if k%4==0:put(mus,pad(4*b2+.8,[hz(m) for m in(r,)+ch],900),t,.24)
    if k%2:put(mus,c('tk',click),t,.05,.3)
put(mus,fade(drone(re-dn,55),1,1.5),dn,.10)
# 4 piano, 5 warm finish
sec=[(re,wm,[(48,(64,67,72)),(43,(62,67,71)),(45,(60,64,69)),(41,(60,65,69))],1200),(wm,D+.6,[(41,(60,65,69)),(43,(62,67,71)),(48,(64,67,72)),(45,(64,69,72)),(41,(65,69,72)),(48,(64,67,72,76))],2000)]
for a,z,pr,br in sec:
    L=(z-a)/len(pr)
    for i,(r,ch) in enumerate(pr):
        t=a+i*L;put(mus,pad(L+1.2,[hz(m) for m in(r,r+7)+ch],br),t,.30 if br<1500 else .40)
        put(mus,c(f'pi{r}',lambda:piano(hz(r),3.5)),t,.22)
        for j in range(4):
            m=ch[[0,1,2,1][j]]+(12 if j==2 else 0);put(mus,c(f'pi{m}',lambda:piano(hz(m),2.8)),t+j*L/4,.20,.2)
for j,m in enumerate((72,76,79,84,88)):put(mus,c(f'b{m}',lambda:verb(bell(m,1.6),2,.4)),D-2.6+j*.12,.09)
# ---- effects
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
def seg(x,t,g):put(fx,fade(x,.12,.25),t,g)
F=[fw(i) for i in range(6)]
for t in(.02,.55,.98,1.6,2.3,3.0,4.3,5.6,6.6,7.5,8.6,9.6,10.7,mid+.05,mid+.3,mid+.62,mid+1.,mid+1.4,at('2d3',.1),at('2d3',.7)):put(fx,F[int(t*10)%6],t,.38 if t<4 or mid<=t<up else .2,rng.uniform(-.5,.5))
seg(crowdv(at('1b')+.3),0,.14);seg(crowdv(at('1e')-at('1b')),at('1b'),.09);seg(crowdv(mid-at('1e')),at('1e'),.17);seg(crowdv(up-mid+.3),mid,.34)
for e in('2b1','2d1','2e1','2f1'):put(fx,c('mg',lambda:magic(.8)),at(e,A[e]['dur']-.6),.27)
put(fx,c('mg',magic),at('2c1',A['2c1']['words']['a']),.27)
for i in range(34):put(fx,c(f'co{i%7}',lambda:coin(i%7)),at('2b2',.1+i*.068),.055,rng.uniform(-.6,.6))
for i in range(12):put(fx,c(f'pp{i%4}',lambda:popp(330+i%4*70)),at('2c1',A['2c1']['words']['a']+i*.055),.16,rng.uniform(-.6,.6))
seg(crowdv(A['2c2']['dur']+1.2),at('2c1',A['2c1']['words']['a']+.2),.17)
seg(crowdv(A['2d2']['dur']+A['2d3']['dur']),at('2d2'),.22)
for e,k in(('2d2',9),('3e2',7)):
    for i in range(k):put(fx,c('sh',shutter),at(e,.05+i*A[e]['dur']/k),.17,rng.uniform(-.6,.6))
v=at('2e2',A['2e2']['words']['a']);put(fx,poof(),v-.05,.5);put(fx,popp(200),v-.02,.35);seg(crowdv(.9),v+.2,.08)
for i in range(9):put(fx,c(f'pp{i%4}',lambda:popp(330+i%4*70)),at('2f2',.1+i*.15),.17,rng.uniform(-.5,.5))
for o in(.35,.95):put(fx,bite(),at('2f2',o),.25)
seg(crowdv(A['3a']['dur']),at('3a'),.2);put(fx,F[1],at('3a',.2),.14)
seg(wind(A['3b1']['dur']+A['3b2']['dur']),at('3b1'),.12)
seg(crowdv(A['3c1']['dur'],.4),at('3c1'),.13);seg(crowdv(A['3d1']['dur']),at('3d1'),.22)
put(fx,knock(),at('3d2',.05),.3)
for i in range(8):put(fx,c(f'pp{i%4}',lambda:popp(330+i%4*70)),at('3d2',.75+i*.1),.24,rng.uniform(-.6,.6))
seg(city(2.4),at('3e1'),.10);a=A['3e1']['words']['a'];seg(crowdv(A['3e1']['dur']-a+.9+A['3e2']['dur']*.6),at('3e1',a-.3),.2)
for i in range(6):put(fx,c('sh',shutter),at('3e1',a+.1+i*.16),.14,rng.uniform(-.6,.6))
pl=norm(filt(noise(4.2),70,420)*np.sin(np.pi*T(4.2)/4.2)**2);seg(pl,at('3f'),.22);seg(wind(A['3f']['dur']),at('3f'),.08)
put(fx,bite(),at('3g1',1.15),.4)
seg(city(wm-re+.5),re,.07);put(fx,paper(.7),at('4b',.1),.12);put(fx,paper(.6),at('4c1',.3),.12)
for i,t in enumerate((wm+.3,wm+1.4,wm+2.6,at('5b',.4),at('5b',1.6),at('5b',2.9),at('5b',4.0))):put(fx,filt(F[i%6],None,2600),t,.2-.018*i,rng.uniform(-.4,.4))
# ---- narration on top, music ducked under it
x,sr=sf.read('vo.wav');x=resample_poly(x,2,1);x=filt(x,75);x=x+.25*filt(x,2500,7000);e=np.sqrt(np.maximum(0,fftconvolve(x**2,np.ones(2400)/2400,'same')));g=np.minimum(1,(.13/np.maximum(e,.02))**.35);x=np.tanh(1.2*norm(x*g,.95))/np.tanh(1.2)*.86
vo=np.zeros(N);n=min(N,len(x));vo[:n]=x[:n];env=fftconvolve((np.abs(vo)>.02).astype(float),np.hanning(int(.35*SR))/np.hanning(int(.35*SR)).sum(),'same');duck=1-.45*np.clip(env*1.6,0,1)
mus/=np.abs(mus).max();fx=np.tanh(fx*1.1)
m=mus*.40*duck[:,None]+fx*.62*(1-.3*np.clip(env*1.6,0,1))[:,None]
rv=np.sqrt((vo[np.abs(vo)>.02]**2).mean());act=np.abs(vo)>.02;print('voice/bed dB during speech',round(20*np.log10(rv/np.sqrt((m[act]**2).mean())),1))
o=m+vo[:,None];tail=int(1.2*SR);k=int(D*SR);o=o[:k];o[-tail:]*=np.linspace(1,0,tail)[:,None]**1.3
o=np.tanh(o*1.02)*.93;sf.write('mix.wav',o,SR)
for a_,b_,nm in((0,mid,'open'),(up,dn,'wish'),(dn,re,'tension'),(re,wm,'real'),(wm,D,'end')):print(nm,'bed rms',round(20*np.log10(np.sqrt((m[int(a_*SR):int(b_*SR)]**2).mean())),1))
