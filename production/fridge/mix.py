# score + sfx + voice -> mix.wav.  usage: python3 mix.py DIR
import numpy as np,subprocess,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
D=sys.argv[1];R=48000;DUR=110.6;N=int(DUR*R);rg=np.random.default_rng(3)
def avg(x,n):
    c=np.concatenate([np.zeros(n//2+1),np.cumsum(x),np.full(n-n//2,x.sum())]);return np.maximum(c[n:n+len(x)]-c[:len(x)],0)/n
mus=np.zeros((N,2));fx=np.zeros((N,2))
hz=lambda m:440*2**((m-69)/12)
def filt(x,f,k='low',o=2):return sosfilt(butter(o,np.array(f)/(R/2),k,output='sos'),x,axis=0)
def put(b,t,x,g=1,pan=0):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)]
    if not len(x):return
    if x.ndim==1:x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
    b[i:i+len(x)]+=x*g
def tt(d):return np.arange(int(d*R))/R
def env(d,a,r):
    t=tt(d);return np.clip(t/a,0,1)*np.clip((d-t)/r,0,1)
def saw(f,t,n=12):return sum(np.sin(6.2832*f*k*t+k*k)/k for k in range(1,n) if f*k<9000)
def pad(t0,d,notes,g=.05,cut=1400,a=.8,r=1.0,trem=0):
    d+=r;t=tt(d);o=np.zeros((len(t),2))
    for m in notes:
        for j,de in enumerate((-.06,.0,.07)):
            v=saw(hz(m+de),t+rg.random(),9);p=(j-1)*.6;o[:,0]+=v*(1-p)/2;o[:,1]+=v*(1+p)/2
    o=filt(o,cut)*env(d,a,r)[:,None]
    if trem:o*=(.55+.45*np.sin(6.2832*trem*t))[:,None]
    put(mus,t0,o,g/len(notes)**.6)
def bell(t0,m,g=.05,pan=0,d=2.2):   # celesta / music box
    t=tt(d);f=hz(m);put(mus,t0,(np.sin(6.2832*f*t)+.35*np.sin(6.2832*f*3.01*t)*np.exp(-6*t)+.18*np.sin(6.2832*f*5.4*t)*np.exp(-14*t))*np.exp(-2.6*t)*np.clip(t/.003,0,1),g,pan)
def pluck(t0,m,g=.08,pan=0):
    t=tt(.5);put(mus,t0,filt(saw(hz(m),t,10),1800)*np.exp(-13*t)*np.clip(t/.003,0,1),g,pan)
def stab(t0,m,g=.07,pan=0,d=.17): # short low strings
    t=tt(d+.12);put(mus,t0,filt(saw(hz(m),t,14)+saw(hz(m+.08),t,14),1700)*env(d+.12,.012,.12),g,pan)
def boom(t0,g=.6,f=46,b=mus,d=1.8):
    t=tt(d);put(b,t0,np.sin(6.2832*(f*t+ 9*(1-np.exp(-14*t))/2))*np.exp(-2.6*t)*np.clip(t/.002,0,1)+.25*filt(rg.normal(size=len(t)),500)*np.exp(-20*t),g)
def tom(t0,g=.3,f=80,pan=0):
    t=tt(.5);put(mus,t0,np.sin(6.2832*(f*t+2.2*(1-np.exp(-22*t))))*np.exp(-8*t)+.3*filt(rg.normal(size=len(t)),1500)*np.exp(-30*t),g,pan)
def braam(t0,m,g=.35,d=2.4):
    t=tt(d);x=sum(saw(hz(m+q),t,18) for q in(0,.09,-.09,7,12.05));lo=filt(x,500);hi=filt(x,2600);k=np.exp(-3*t);put(mus,t0,np.tanh((lo*(1-k)+hi*k)*.5)*env(d,.02,1.2)*np.exp(-.9*t),g)
def riser(t0,t1,g=.12):
    d=t1-t0;t=tt(d);u=t/d;n=rg.normal(size=(len(t),2));o=np.zeros_like(n)
    for i in range(8):
        w=np.clip(1-abs(u*7-i),0,1)[:,None];f=300*1.5**i;o+=filt(n,[f,f*1.8],'band')*w
    s=np.sin(6.2832*np.cumsum(180*2**(2*u))/R)*.15;put(mus,t0,(o+s[:,None])*(u**2.2)[:,None],g*2)
def heart(t0,g=.35):boom(t0,g,50,mus,.5);boom(t0+.23,g*.7,44,mus,.5)
def tick(t0,g=.05,pan=0):
    t=tt(.05);put(mus,t0,np.sin(6.2832*2600*t)*np.exp(-130*t)+.5*filt(rg.normal(size=len(t)),4000,'high')*np.exp(-200*t),g,pan)
def ost(t0,t1,pat,step=.2,g=.06,rise=0):
    n=int((t1-t0)/step)
    for i in range(n):stab(t0+i*step,pat[i%len(pat)],g*(1.35 if i%4==0 else 1)*(1+rise*i/n),.25*(-1)**i)
# --- hook
braam(0,38,.5,3.2);boom(0,.8);riser(1.0,3.75,.2);pad(0,3.5,[38,45,50,53],.09,1100,.2,.3)
for i in range(12):tick(.5+i*.27,.05,.3*(-1)**i)
boom(3.8,.45)
# --- opens the fridge, notices
pad(3.8,3.6,[38,45],.07,700);pad(7.3,2.1,[38,44,50],.09,900,.5)
for t,m in((4.4,74),(5.0,77),(5.6,81),(6.4,76),(7.45,80),(8.1,74)):bell(t,m,.045,.2)
riser(8.0,9.35,.13)
# --- wonder
boom(9.35,.4)
for t0,d,c in((9.35,3.1,[50,57,62,65]),(12.45,3.2,[46,53,58,62,65]),(15.65,2.7,[53,57,60,65,69])):
    pad(t0,d,c,.13,2000,.5,.8);pad(t0,d,[c[0]-12],.05,500)
    for i in range(int(d/.2)):bell(t0+i*.2,c[(i*2)%len(c)]+[12,24][i%2],.03,.5*np.sin(i))
# --- hallucinating / moves the bottle
pad(18.3,6,[50,56],.05,800,.4,.4)
for i in range(26):pluck(18.4+i*.23,[50,53,56,53,50,53,57,56][i%8],.08,.3*(-1)**i)
riser(22.4,24.25,.17)
# --- screaming, pointing
boom(24.3,.7);ost(24.3,28.4,[38,38,41,38,44,38,43,41],.15,.085,.5);pad(24.3,4.1,[62,63,69],.06,2600,.1,.1,9)
for i in range(14):tom(24.3+i*.3,.26,[82,70][i%2],.4*(-1)**i)
boom(28.45,.7)
# --- sign
pad(28.45,5.6,[38,44],.07,600,.6,.6);pad(30.8,3.1,[74,75],.028,3500,1.5,.4,6)
for i in range(6):heart(28.9+i*.82,.3+.04*i)
braam(33.1,38,.33,1.6)
# --- watch / grown
for t0,d,c in((34.1,3.0,[45,52,57,60]),(37.1,3.0,[50,57,62,65]),(40.1,3.2,[46,53,58,65])):
    pad(t0,d,c,.12,1900,.5,.7)
    for i in range(int(d/.2)):bell(t0+i*.2,c[i%len(c)]+[12,24,12,19][i%4]//12*12,.028,.5*np.sin(i))
for i in range(16):tom(37.2+i*.39,.12,95,.3*(-1)**i)
boom(42.4,.4)
# --- strange, jar
pad(43.3,4.7,[38,44,51],.09,900,.3,.3)
for i in range(16):tick(43.4+i*.28,.05,.4*(-1)**i)
riser(46.2,47.9,.2)
# --- disasters
for t0,t1,b in((47.9,50.15,38),(50.15,53.25,36),(53.25,55.02,34)):
    boom(t0,.8);braam(t0,b,.26,2);ost(t0,t1,[b,b,b+3,b,b+7,b,b+6,b+3],.15,.1,.3);pad(t0,t1-t0,[b+24,b+27,b+31],.09,2400,.1,.2)
    for i in range(int((t1-t0)/.15)):
        if i%4!=2:tom(t0+i*.15,.24,[62,90,75][i%3],.4*(-1)**i)
riser(53.4,55.0,.25);boom(55.02,1.0,40)
# --- the door shuts, dark
pad(56.2,2.1,[50,57,60],.05,900,.4,.1)
for i in range(4):pluck(56.3+i*.45,[62,65,62,60][i],.05)
boom(58.38,.9,38);pad(60.3,5.0,[38,41,45],.06,600,1.2,1.0)
for i in range(3):heart(60.95+i*.8,.22)
for t,m in((62.5,69),(63.1,65),(63.7,62),(64.4,64)):bell(t,m,.05)
# --- helping, celebration
for t0,d,c in((64.1,1.6,[46,53,58,62]),(65.7,1.8,[48,55,60,64]),(67.5,1.65,[53,60,65,69]),(69.15,1.75,[53,60,65,69,72])):
    pad(t0,d,c,.13,2300,.3,.4)
    for i in range(int(d/.2)):bell(t0+i*.2,c[i%len(c)]+12,.03,.5*np.sin(i))
boom(67.5,.45)
for i in range(6):tom(69.15+i*.3,.2,110,.3*(-1)**i);pluck(69.15+i*.3,[65,69,72,77,72,77][i],.09)
# --- terrifying, gather, build, statue
boom(70.97,.75);pad(70.97,3.1,[38,44],.08,600,.1,.3);pad(71.5,2.5,[74,75,80],.03,3500,1.5,.2,7)
for i in range(3):heart(71.4+i*.8,.3)
ost(74.0,80.2,[38,38,45,38,44,38,41,38],.195,.07,.7);pad(74.0,3.1,[50,53,57],.08,1300,.8,.3);pad(77.15,3.0,[50,56,59],.1,1700,.4,.3)
for i in range(16):tom(74.0+i*.39,.18+.01*i,70,.3*(-1)**i)
for i in range(8):tom(77.15+i*.39+.195,.2,120,-.4)
riser(78.4,80.2,.2);braam(80.2,38,.3,2);pad(80.2,2.0,[50,57,62,65],.12,2000,.1,.2);riser(80.9,82.15,.16);braam(82.2,37,.45,1.6);boom(82.2,.8)
# --- shaking, voice
boom(83.4,.7);ost(83.4,86.9,[38,39],.1,.075,.8);pad(83.4,3.6,[62,63,68],.08,2800,.2,.2,11);boom(85.9,.6)
pad(87.4,5.3,[26,38],.09,300,.6,.8);pad(88.3,2.3,[81,82],.02,5000,1.6,.1,5)
for i in range(4):heart(87.7+i*.75,.25)
# --- turn, boy
riser(92.6,93.7,.12);boom(93.75,.7);pad(93.75,2.8,[38,44,51],.09,900,.2,.6)
box=[74,77,81,80,77,74,73,74]
for i in range(9):bell(94.0+i*.3,box[i%8],.05,.3)
for i in range(9):bell(96.5+i*.3,box[(i+1)%8]+(1 if i>5 else 0),.055,-.2)
pad(96.4,2.8,[38,45,50,53],.08,800,.6,.3);riser(98.0,99.2,.2)
boom(99.2,.7);pad(99.2,1.4,[50,51,56,62],.12,2200,.1,.1,8);riser(99.5,100.58,.25)
braam(100.6,38,.6,2.2);boom(100.6,1.0,40)
# --- light off
pad(102.1,4.65,[26,38,44],.08,450,.6,.03)
for i,t in enumerate((102.3,102.75,103.2,103.75,104.3,104.95,105.65,106.3)):bell(t,box[i],.055)
pad(104.4,2.36,[74,75],.03,3500,1.8,.02,6)
boom(107.75,.85,38,mus,2.4);bell(108.5,74,.04,0,2)
# reverb
ir=rg.normal(size=(int(1.9*R),2))*np.exp(-3.6*tt(1.9))[:,None];ir=filt(ir,5000);ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(mus[:,c],ir[:,c])[:N] for c in(0,1)],1);wet[int(106.75*R):int(107.75*R)]*=.12;mus=mus+.3*wet
# ---------------- effects
def load(n):
    x=subprocess.run(['ffmpeg','-v','error','-i',f'{D}/fx/{n}.mp3','-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout
    x=np.frombuffer(x,'f4').reshape(-1,2).astype(float);return x/np.sqrt((x**2).mean())*.1
L={k:load(k) for k in'city panic cheer fopen fclose quake flood meteor build power glass gasp'.split()}
def clip(n,t,d,g,a=.05,r=.3,off=0,rate=1,cut=None):
    x=L[n];x=np.concatenate([x]*(1+int((off+d*rate)*R/len(x))))[int(off*R):]
    k=np.arange(int(d*R))*rate;x=np.stack([np.interp(k,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    if cut:x=filt(x,cut)
    put(fx,t,x*env(d,a,min(r,d*.9))[:,None],g)
def whoosh(t,d=.5,g=.15,f=900):
    n=rg.normal(size=(int(d*R),2));put(fx,t,filt(n,[f*.4,f*2],'band')*(np.sin(np.pi*tt(d)/d)**2)[:,None],g)
def hum(t,d,g=.012):
    x=tt(d);put(fx,t,(np.sin(6.2832*60*x)+.6*np.sin(6.2832*120*x)+.25*np.sin(6.2832*180*x))*env(d,.15,.15),g)
def hit(t,g=.3,f=140,d=.25):
    x=tt(d);put(fx,t,np.sin(6.2832*f*x)*np.exp(-22*x)+.6*filt(rg.normal(size=len(x)),2500)*np.exp(-60*x),g)
def steps(t,n,dt,g=.12):
    for i in range(n):hit(t+i*dt,g,95,.15)
clip('city',0,3.8,.5,.05,.2);clip('panic',.3,3.4,.42,.3,.4,0,1.15);whoosh(3.6,.5,.2)
hum(3.8,5.6,.016);steps(4.0,3,.38);clip('fopen',5.15,1.5,.8);whoosh(5.3,.8,.1,600)
clip('glass',8.1,.9,.3);whoosh(9.1,.6,.2)
clip('city',9.35,3.2,.45);clip('city',12.45,5.9,.95,.1,.2,.5);whoosh(12.3,.4,.12)
hum(18.3,6,.016);hit(21.6,.15,300);clip('glass',21.7,1.2,.8);clip('panic',22.9,1.45,.4,.3,.1)
clip('panic',24.25,2.0,1.1,.03,.2);clip('gasp',26.1,1.4,.8);clip('panic',26.2,2.3,.35,.2,.5,1.5)
clip('city',28.5,5.5,.16);whoosh(29.7,.5,.2,700);clip('gasp',33.2,1.0,.3)
hum(34.0,3.1,.016);clip('city',34,3.1,.22);whoosh(36.95,.4,.12);clip('city',37.1,6.2,.8,.2,.3);clip('build',38.5,4.6,.4,.4,.5)
hum(43.3,4.6,.02);clip('glass',45.4,1.9,1.1);hit(45.7,.12,320);hit(47.5,.3,120)
clip('quake',47.85,2.4,1.5,.02,.2);clip('panic',47.95,2.3,.55,.05,.2,.8)
clip('flood',50.05,3.3,1.25,.05,.25);clip('panic',50.7,2.5,.45,.2,.3)
clip('meteor',53.25,2.75,1.2,.05,.3,0);boom(55.02,.8,42,fx,1.2);clip('quake',55.05,.95,1.0,.01,.3,1);clip('panic',54,2,.4,.3,.3,1)
hum(56,2.3,.016);clip('fclose',58.2,.9,1.6,.01,.3);hit(58.36,.6,75,.4);clip('gasp',59.7,1.2,.5);clip('power',60.0,1.7,.6,.1,.3)
clip('panic',61.0,1.4,.12,.4,.5,0,.9,1200)
hum(62.3,3.3,.016);hit(64.2,.05,500);whoosh(65.7,1.7,.14,400);hit(67.5,.55,70,.4);clip('gasp',66.2,1.2,.45)
clip('cheer',67.9,3.05,.75,.4,.15);clip('cheer',69.15,1.8,1.0,.05,.08,.8)
hum(71,3,.02);clip('build',72.0,2.0,.18,.5,.2,0,1,1500);clip('city',74,3.1,.3);steps(74.1,15,.2,.09)
clip('build',77.1,3.1,1.0,.05,.2);whoosh(80.0,.5,.2);clip('build',80.2,2.0,.3,.05,.3,1);clip('cheer',82.3,1.0,.2)
clip('quake',83.65,3.6,.9,.15,.4);clip('glass',83.8,3.0,.7,.1,.3,0,1.6);steps(86.0,3,.25,.2)
for t in(88.8,89.6,90.3):hit(t,.14,85,.2)
hum(87.3,5.3,.018);whoosh(92.7,.5,.2,700);hum(93,6,.012);whoosh(97.0,.4,.1);clip('fopen',98.25,.9,.6,.02,.3,0,1.3);clip('city',98.7,1.9,.22,.4,.2)
whoosh(99.05,.4,.2);clip('panic',100.6,1.5,.4,.05,.3);clip('city',100.6,1.5,.5,.02,.2);whoosh(100.3,.5,.25)
hum(102.1,4.65,.018)
t=tt(.09);k=(np.sin(6.2832*1900*t)*np.exp(-90*t)+rg.normal(size=len(t))*np.exp(-160*t));put(fx,106.72,k,.42);put(fx,106.77,k,.25)
# ---------------- voice, ducking, limiter
_,v=wavfile.read(f'{D}/vo.wav');v=v.astype(float);v=v if v.ndim==1 else v.mean(1);v=np.pad(v,(0,N))[:N]
v=filt(v,75,'high');v*=.125/np.sqrt((v[abs(v)>.02]**2).mean())
e=avg(abs(v),9600);dk=np.clip(e/.05,0,1)[:,None]
mus[int(106.74*R):int(106.9*R)]*=np.linspace(1,.15,int(106.9*R)-int(106.74*R))[:,None]
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
def comp(x,th,p):   # slow leveller so the loud scenes never bury the voice
    r=np.sqrt(avg((x**2).mean(1),14400))+1e-6;return x*np.minimum(1,(th/r)**p)[:,None]
mus=comp(mus*.62,.09,.65);fx=comp(fx*.95,.075,.5)
bed=mus*(1-.55*dk)+fx*(1-.42*dk)
o=bed+v[:,None];o[-int(.5*R):]*=np.linspace(1,0,int(.5*R))[:,None]
print('voice %.1f bed %.1f mus %.1f fx %.1f peak %.2f'%(rms(v),rms(bed),rms(mus),rms(fx),abs(o).max()))
for a in range(0,110,5):
    s=slice(a*R,(a+5)*R);print(a,'v %.0f m %.0f f %.0f'%(rms(v[s]),rms((mus*(1-.55*dk))[s]),rms((fx*(1-.42*dk))[s])),end=' | ')
wavfile.write(f'{D}/raw.wav',R,(np.tanh(o*.9)/.9*.8*32767).clip(-32767,32767).astype('int16'))
subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',f'{D}/mix.wav'],check=True)
