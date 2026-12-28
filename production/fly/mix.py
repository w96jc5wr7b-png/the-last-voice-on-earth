"""Score, effects and narration -> mix.wav. Everything but the voice is synthesised (production/sound.py)."""
import sys,json,subprocess,numpy as np
sys.path.insert(0,'/home/user/the-last-voice-on-earth/production')
from sound import *
from scipy.io import wavfile
_boom=boom
def boom(): return _boom()*.42
J=json.load(open('t.json')); S={s['id']:s for s in J['shots']}; END=J['end']; N=int(END*SR); mus=np.zeros((N,2)); fx=np.zeros((N,2))
at=lambda k:S[k]['t']
def put(b,t,x,g=1.,pan=0.):
    i=int(max(0,t)*SR); x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*min(1,1-pan); b[i:i+len(x),1]+=x*g*min(1,1+pan)
hz=lambda m:440*2**((m-69)/12)
def wide(b,t,f,g):                      # two different takes, one per ear
    put(b,t,f(),g,-.75); put(b,t,f(),g,.75)
def ch(t,d,notes,g=.12,bright=1300,over=1.1): wide(mus,t,lambda:pad(d+over,[hz(n) for n in notes],bright),g)
def whoosh(d=.9,lo=250,hi=2200): return norm(fade(filt(noise(d),lo,hi)*np.sin(np.pi*T(d)/d)**2,.05,.1))
def breath(d=1.1,out=False): t=T(d)/d; return norm(filt(noise(d),700 if out else 1100,3200 if out else 5200)*(np.sin(np.pi*t**(.6 if out else 1.4))**1.5))
def chopper(d): t=T(d); p=(t*11.5)%1; return norm(filt(noise(d),40,900)*np.exp(-p*7)+.7*np.sin(2*np.pi*58*t)*np.exp(-p*5)+.12*filt(noise(d),1500,5000)*(.4+.6*np.exp(-p*4)))
def crowd(d,n=60):                       # far-off voices: vowels swelling at random
    x=np.zeros(int(d*SR))
    for _ in range(int(n*d)):
        l=rng.uniform(.15,.5); t=T(l); f=rng.choice([110,130,150,190,220,250])*rng.uniform(.9,1.2)*(1+.12*np.sin(np.pi*t/l)); v=sum(np.sin(2*np.pi*f*k*t)*np.exp(-((f*k-rng.choice([500,700,1000]))/350)**2) for k in range(1,9))*np.hanning(len(t)); i=rng.integers(0,max(1,len(x)-len(t))); x[i:i+len(t)]+=v[:len(x)-i]
    return norm(verb(filt(x,200,2600),1.6,.5)[:len(x)])
def horn(f=380,d=.5): t=T(d); return norm(fade(sum(np.sin(2*np.pi*f*r*k*t)/k for r in(1,1.26) for k in(1,2,3,4)),.02,.08))
def bed(k0,t1,f,g,a=.35,b=.35,lead=.15):
    t0=max(0,at(k0)-lead); d=t1-t0+.2; wide(fx,t0,lambda:fade(f(d),a,b),g)
# --- score: D major lift, then D minor chase, then almost nothing
ch(0,at('b1'),[50,57,62,66],.15,2200); put(mus,0,boom(),.45); put(mus,.05,piano(hz(74)),.12,.2); put(mus,1.9,piano(hz(69)),.1,-.2)
t=at('b1'); ch(t,at('c1')-t,[47,54,59,62],.12,1900,.3)
t=at('c1'); put(mus,t,boom(),.35); seq=[([50,57,62,66],0),([47,54,59,62],2),([43,50,55,59],4),([45,52,57,61],6)]; seq=[(c,0) for c in([50,57,62,66],[47,54,59,62],[43,50,55,59],[45,52,57,61],[50,57,62,66],[43,50,59,62])]; L=(at('d1')-t)
for i in range(6): ch(t+i*L/6,L/6,seq[i][0],.12,1700)
st=.24; k=0
u=.0
while u<at('d1')-.1: c=seq[max(0,min(5,int((u-t)/(L/6))))][0]; put(mus,u,piano(hz(c[[0,2,1,3,2,1][k%6]]+12),1.6),.06,.4*(-1)**k); (k%4==0) and put(mus,u,boom()[:int(.9*SR)]*np.linspace(1,0,int(.9*SR)),.14); u+=st; k+=1
put(mus,at('d1')-1.6,riser(1.6),.09); t=at('d1'); put(mus,t,boom(),.5); ch(t,at('d2')-t,[43,50,59,62,66],.17,2300); ch(at('d2'),at('l1')-at('d2'),[50,57,62,66,69],.17,2100); [put(mus,t+.1+i*.42,piano(hz(n)),.09,.3*(-1)**i) for i,n in enumerate([78,81,86,85,81,78,74,81])]
t=at('l1'); ch(t,at('l2')-t,[47,54,59,62,66],.15,2200); ch(at('l2'),at('e1')-at('l2'),[43,50,55,59,66],.16,1900); [put(mus,t+.1+i*.48,piano(hz(n)),.09,.3*(-1)**i) for i,n in enumerate([78,74,81,78,86,83])]
t=at('e1'); L=(at('f0')-t)/2; put(mus,t-1,riser(1.),.07); put(mus,t,boom(),.45); ch(t,L,[45,52,57,61,64],.16,2300); ch(t+L,L,[50,57,62,66,69],.18,2600,.25); u=t; k=0
while u<at('f0')-.15:                    # celebration: bright arpeggio and drum
    put(mus,u,piano(hz([69,73,76,81,74,78,81,86][(k%4)+(4 if u>t+L else 0)]),1.4),.075,.4*(-1)**k); (k%2==0) and put(mus,u,boom()[:int(.45*SR)]*np.linspace(1,0,int(.45*SR))**2,.3); u+=.24; k+=1
t=at('f0'); e=at('g1'); u=t; k=0
while u<e-.25:                           # chase pulse
    x=boom()[:int(.5*SR)]*np.linspace(1,0,int(.5*SR))**2; put(mus,u,x,.26 if k%4==0 else .12); d=.2; q=T(d); f=hz([38,38,41,38,45,38,44,41][k%8]); put(mus,u,filt(2*((f*q)%1)-1+2*((f*1.006*q)%1)-1,None,900)*np.exp(-q*16),.09,.3*(-1)**k); u+=.21; k+=1
for a,n in((t,[50,53,57]),(at('f2'),[46,53,58]),(at('f3'),[45,52,56])): put(mus,a,boom(),.38); ch(a,{t:at('f2')-t,at('f2'):at('f3')-at('f2'),at('f3'):e-at('f3')}[a],n,.09,1500,.6)
t=at('g1'); put(mus,t,boom(),.35); ch(t,at('g2')-t,[46,53,58,62],.14,1300); ch(at('g2'),at('h1')-at('g2'),[48,55,60,64,67],.17,2200,.2); put(mus,at('h1')-1.8,riser(1.8),.16)
t=at('h1'); put(mus,t+.02,boom(),.6); wide(mus,t,lambda:drone(at('j1')-t,32.7,.5),.10); put(mus,at('h2'),piano(hz(86)),.05,.4); put(mus,at('i1'),piano(hz(77)),.05,-.4); put(mus,at('i2'),piano(hz(74)),.05,.3); ch(at('i1'),at('j1')-at('i1'),[50,56],.045,700)
h=heart(at('j1')+.6-at('h2'),84); h*=np.linspace(.5,1,len(h)); put(mus,at('h2'),h,.34)
t=at('j1')+.3; ch(t,END-t-1.1,[50,57,62,65],.12,1000,.9); [put(mus,t+.2+i*.78,piano(hz(n)),.09,.25*(-1)**i) for i,n in enumerate([74,69,77,74,81])]; put(mus,at('j2'),boom(),.5)
# --- groove: 125 bpm kick, clap, hats and bouncing bass from the first second until the turn
b=60/125; u=0.; k=0; roots=[38,38,35,43,45,43,38,45]
def kick(): t=T(.28); return np.sin(2*np.pi*(48*t+95*(1-np.exp(-t*38))/38))*np.exp(-t*13)
def clap(): t=T(.2); return norm(filt(noise(.2),900,5500)*np.exp(-t*24))
def hat(): t=T(.05); return norm(filt(noise(.05),6500)*np.exp(-t*90))
while u<at('f0')-.05:
    put(mus,u,kick(),.36)
    if k%2: put(mus,u,clap(),.085,.1)
    put(mus,u+b/2,hat(),.04,-.3); put(mus,u+b/4,hat(),.018,.4); put(mus,u+3*b/4,hat(),.022,.4)
    f=hz(roots[(k//4)%8]); q=T(b*.45)
    for o in(b/2,3*b/4): put(mus,u+o,fade(filt(2*((f*q)%1)-1,None,700),.005,.05),.1)
    u+=b; k+=1
u=at('f0'); k=0
while u<at('g1')-.1:
    put(mus,u,kick(),.36); put(mus,u+b/2,clap(),.07); put(mus,u+b*.75,kick(),.2); u+=b; k+=1
# --- what you see is what you hear
bed('a1',at('b1'),wind,.16,.1); bed('a1',at('b1'),city,.05,.1)
bed('b1',at('c1'),city,.03); put(fx,at('b1')+.3,breath(.7),.09); put(fx,at('b1')+1.6,cloth(1.),.08); put(fx,at('b2')+.4,creak(1.),.025)
bed('c1',at('c2')+.6,city,.16); put(fx,at('c1')+.1,horn(392,.35),.045,-.5); put(fx,at('c1')+.65,horn(330,.6),.04,.6); put(fx,at('c1')+.9,whoosh(1.3),.2)
bed('c2',at('d1'),wind,.2); put(fx,at('c2')+1.7,whoosh(1.1),.13,-.6); put(fx,at('c2')+3.6,whoosh(1.1),.13,.6)
put(fx,at('d1')-.5,whoosh(1.4,150,3500),.3); bed('d1',at('l1'),wind,.1); put(fx,at('d1')+.7,breath(.9,True),.06)
cheer=lambda d:norm(crowd(d,170)+.35*filt(noise(d),900,5000)*lfo(d,9,.3,1))
bed('k1',at('k2'),lambda d:filt(rain(d),400,6000)*lfo(d,1.2,.4,1),.09,.15,.3); bed('k1',at('k2'),city,.05); bed('k2',at('d1'),wind,.17); put(fx,at('k2')+.6,step('street',4),.1)
bed('l1',at('l2')+.3,wind,.13); [put(fx,at('l1')+.1+i*.27,cloth(.3),.09,.7*(-1)**i) for i in range(6)]; bed('l2',at('e1'),wind,.05)
bed('e1',at('e2'),lambda d:crowd(d),.08); bed('e2',at('f0')+.2,lambda d:cheer(d),.15); put(fx,at('e1')+.25,beep(1250,.07),.05); put(fx,at('e2'),tvon(),.1); put(fx,at('e2')+.1,buzz(1.2),.02)
bed('f0',at('f2')+.3,lambda d:crowd(d,110),.17); [put(fx,at('f1')+.1+i*.3,step(seed=i),.17,.2*(-1)**i) for i in range(9)]; [put(fx,at('f1')+q,click(),.11,p) for q,p in((.4,.6),(1.1,-.5),(1.5,.3),(2.2,-.7))]
bed('f2',at('f3'),chopper,.26,.1,.25,.3); bed('f2',at('f3'),rain,.035); bed('f3',at('g1'),room,.05); bed('f3',at('g1'),static,.012); put(fx,at('f3')+.1,beep(900,.09),.03,.5); put(fx,at('f3')+2.1,beep(900,.09),.03,.5)
bed('g1',at('g2'),wind,.13); put(fx,at('g1')+.5,breath(1.2),.07); put(fx,at('g2')-.25,whoosh(1.2,120,4000),.35); bed('g2',at('h1')-.1,wind,.27,.2,.05)
bed('h1',at('j1'),lambda d:filt(wind(d),None,260),.05,.6,.6); put(fx,at('h2')+.2,breath(.8,True),.05)
for q,o in((.75,0),(1.7,1),(2.9,0),(3.9,1)): put(fx,at('h3')+q,breath(.75,o),.13 if o==0 else .09)
put(fx,at('i1')+.9,beep(420,.12),.05); put(fx,at('i1')+1.15,beep(420,.16),.05); put(fx,at('i1')+.1,paper(.7),.025); [put(fx,at('i2')+.6+i*1.3,breath(.6,i%2),.08) for i in range(3)]
put(fx,at('j1')+.1,breath(1.,False),.08); bed('j2',END-.9,wind,.16,1.2,1.2); put(fx,at('j2')-.3,whoosh(1.5,100,1500),.2)
# --- voice on top, bed ducked under it
_,v=wavfile.read('vo.wav'); v=filt(v.astype(float)/32768,75); v=np.pad(v,(0,N))[:N]; v*=.125/np.sqrt((v[abs(v)>.02]**2).mean())
n=int(.22*SR); e=np.convolve(abs(v),np.ones(64)/64,'same'); c=np.cumsum(np.pad(e,(n,0))); e=(c[n:]-c[:-n])/n; e=np.roll(e,-n//2); dk=np.clip(e/.045,0,1)[:,None]
o=mus*(1-.5*dk)*1.1+fx*(1-.35*dk)*1.5+v[:,None]; o[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))[:,None]
db=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9))
for s in J['shots']: a,b=int(s['t']*SR),int((s['t']+s['dur'])*SR); print(s['id'],'vo',db(v[a:b]),'mu',db(mus[a:b]),'fx',db(fx[a:b]),end=' | ')
wavfile.write('raw.wav',SR,(np.tanh(o*1.1)/1.1*.85*32767).clip(-32767,32767).astype('int16'))
subprocess.run('ffmpeg -v error -y -i raw.wav -af loudnorm=I=-14:TP=-1.3:LRA=11 -ar 48000 mix.wav',shell=True,check=True)
