import numpy as np,subprocess,os,sys
from tl import load,at,HOME,TOTAL,CUT,OUT,R
S=os.path.dirname(os.path.abspath(__file__))+'/';N=int((TOTAL+.6)*R)
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).copy()
C={}
def src(n):
    if n not in C:
        p=S+n if '/' in n else S+f'fx/{n}.mp3';x=rd(p);a=np.abs(x).max(1);i=np.argmax(a>a.max()*.02);x=x[max(0,i-100):] if n not in LOOP else x;C[n]=x/np.abs(x).max()
    return C[n]
LOOP={'2472','2254','1253','1789','3199'}
fxb=np.zeros((N,2),'f4');amb=fxb.copy();mus=fxb.copy();vo=fxb.copy()
def fade(x,a,b):
    x=x.copy();a=min(len(x),int(a*R));b=min(len(x),int(b*R));
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if b:x[-b:]*=np.linspace(1,0,b)[:,None]
    return x
def put(bus,x,t,g,pan=0):
    i=int(t*R);j=0
    if i<0:j=-i;i=0
    n=min(len(x)-j,N-i)
    if n>0:bus[i:i+n]+=x[j:j+n]*g*np.array([min(1,1-pan),min(1,1+pan)],'f4')
def pit(x,r):
    k=np.arange(0,len(x)-1,r);i=k.astype(int);f=(k-i)[:,None];return x[i]*(1-f)+x[i+1]*f
def fx(n,k,T,db,s=0,d=None,r=1,pan=0,fo=.06):
    x=src(n)[int(s*R):]
    if r!=1:x=pit(x,r)
    if d:x=x[:int(d*R)]
    put(fxb,fade(x,.004,fo),at(k,T),10**(db/20),pan)
def bed(n,t0,t1,db,s=0,a=.25,b=.25):
    x=src(n);m=int((t1-t0)*R);x=x[int(s*R):]
    while len(x)<m:x=np.r_[x,x]
    x=x[:m];rms=np.sqrt((x**2).mean());put(amb,fade(x/rms*.1,a,b),t0,10**(db/20))
def music(n,t0,t1,db,s=0,a=.05,b=.4):
    x=src(f'mu/{n}.mp3')[int(s*R):][:int((t1-t0)*R)];rms=np.sqrt((x**2).mean());put(mus,fade(x/rms*.1,a,b),t0,10**(db/20))
o=lambda k:OUT[k];e=lambda k:OUT[k]+CUT[k][1]-CUT[k][0]
_,cap,au=load()
for n,(t,x) in au.items():
    a=np.abs(x);r=np.sqrt((x[a>.02]**2).mean());y=fade(np.repeat((x/r*.13)[:,None],2,1),.005,.02)
    if n=='p1':   # through a television speaker
        F=np.fft.rfft(y,axis=0);f=np.fft.rfftfreq(len(y),1/R);F*=((f>350)&(f<4200))[:,None];y=np.tanh(np.fft.irfft(F,len(y),axis=0)*3.2)*.3
    g={'m4':.85,'m6':.85,'l8':.92}.get(n,1);put(vo,y,at(HOME[n],t),g)
# places
K=(0,o('class1')-.0);bed('2472',0,o('class1'),-19,6);bed('2254',o('class1'),o('tv'),-21,14);bed('3199',o('tv'),o('many'),-32);bed('2472',o('many'),o('coat'),-22,40);bed('1789',o('coat'),o('tired'),-31);bed('1789',o('tired'),o('okay'),-25,3);bed('1253',o('okay'),o('hug'),-13,2);bed('1789',o('hug'),TOTAL-.05,-31,8,.3,.02)
# breakfast
for T in(.5,1.35):fx('2835','teeth',T,-24,.3,.5)
fx('grow2','teeth',2.85,-17,0,.4);
# the first hand
fx('grow1','grow',200.5,-7,0,None,1,.1,.5);fx('324','grow',201.75,-9,r=.85);fx('1884','grow',202.35,-8,r=.8);fx('grow2','grow',202.95,-6,r=.9);fx('3167','grow',203.15,-9,r=.8);fx('498','grow',200.1,-9,0,2.4,1);fx('498','grow',201.5,-7,0,2.4,1.12);fx('498','grow',202.7,-6,0,3,1.2);fx('1898','grow',204.6,-20);bed('3081',o('grow'),e('grow'),-15,4,.3,.6)
fx('1898','wave',4.8,-23);fx('2354','wave',7.3,-22)
# drawing
fx('2385','draw',8.3,-16,0,.8);fx('2380','draw',9.4,-20);fx('grow2','draw',11.15,-9);fx('324','draw',12.0,-10,r=.95);fx('3167','draw',12.75,-9);fx('1898','draw',13.75,-22)
# school
for i in range(3):fx('2182','class1',13.45+i*.26,-17)
fx('grow2','dog',16.3,-9,r=1.05);fx('1884','dog',17.15,-8);fx('3167','dog',17.75,-9);fx('429','dog',18.1,-24,1,.9)
fx('grow2','yes',20.25,-9,r=.95);fx('324','yes',21.05,-9);fx('3167','yes',21.65,-9);fx('2167','yes',22.5,-13,0,.4)
# tv
fx('3089','tv',21.9,-19,0,1.6,1,0,.6)
for i in range(4):fx(['324','1884','3167','324'][i],'tv',23.75+i*.3+.2,-11+i*.6,r=1+.1*i,pan=(-1)**i*.2);fx('grow2','tv',23.6+i*.3,-16,.2,.5,1.15)
fx('432','tv',23.9,-20,1,2.1,1,0,.3);fx('rip','tv',24.7,-13,0,1.2,1.1,0,.3)
# eight hands at work
bed('2369',o('many'),e('many'),-17,0,.1,.1);bed('2536',o('many'),e('many'),-23,1,.1,.1)
for T in(26.5,28.3,30.2):fx('115','many',T,-18,.2,.7)
fx('3205','many',27.6,-27);fx('2354','many',29.75,-22)
for i,T in enumerate((32.15,32.75,33.35,33.8,34.15)):fx('2167','fight',T-.01,-6 if i in(2,3) else -10,0,.5,1+.08*(i%3),(.3,-.3)[i%2]);fx('1464','fight',T-.17,-20,r=1.3)
# stuck
for T in(34.75,36.05):fx('337','stuck',T,-13,r=.85)
fx('1898','stuck',35.0,-20);
for i in range(3):fx('2182','stuck',36.55+i*.2,-25,r=1.4)
# hands fall off
for T in(41.85,45.2,45.32,48.85,48.98,49.1):fx('2925','truth',T,-13,r=.8);fx('2889','truth',T+.55,-13,r=.85)
for i in range(13):fx('2376','truth',42.8+i*.14,-22,r=1.3+.2*(i%2)) if os.path.exists(S+'fx/2376.mp3') else fx('2182','truth',42.8+i*.14,-31,r=1.8)
fx('2385','hey',49.5,-15,0,.7)
# the coat
bed('2835',o('coat'),o('coat')+4,-27,0,.2,.5)
for T in(51.3,52.0,53.9):fx('rumble','coat',T-.05,-13,.1,.8)
fx('rumble','cold',57.95,-9);fx('grow2','cold',58.0,-15);fx('rumble','cold',58.75,-7,.6)
for T in(58.05,58.8):fx('2364','cold',T,-10);fx('1809','cold',T+.75,-20)
fx('rumble','burst',59.5,-5,0,1.0);fx('498','burst',59.5,-8,0,1.2);fx('rip','burst',60.3,-3,0,None,1,0,.8);fx('grow2','burst',60.5,-9);fx('grow2','burst',61.0,-12,r=.9);fx('1489','burst',60.35,-13)
# what she gave up
fx('1898','tired',67.9,-24);fx('grow2','tired',69.0,-13);fx('324','tired',69.8,-14);fx('3167','tired',70.2,-15)
for T in(70.75,72.3,73.7):fx('2835','ate',T,-23,.4,.5)
fx('grow2','ate',71.4,-13,r=.95);fx('1884','ate',72.2,-13);fx('3167','ate',72.6,-15);fx('rumble','okay',76.0,-17,0,.8)
# hug
for i in range(5):fx('2182','hug',77.05+i*.32,-27,r=.8)
fx('hugs','hug',78.7,-9);fx('hugs','hug',80.6,-15,.5)
fx('grow2','heis',89.1,-7);fx('324','heis',89.95,-9);fx('3167','heis',90.45,-9);fx('2354','heis',91.45,-20)
# music
music(595,.0,o('grow')-.15,-7,0,.02,.12);music(595,o('wave')+.1,o('dog'),-6,8,.3,.3);music(595,o('dog'),o('tv')-.1,-7,22,.2,.25);music(526,o('many')-.1,o('stuck')-.05,-5,0,.02,.12);music(9,o('stuck')+.3,o('hey')+1.35,-9,0,.1,.3);music(602,o('coat')+.1,o('burst')+.4,-9,0,.5,.5);music(614,o('howmany')-.6,at('farm',87.35),-6,0,1.2,.35)
# music steps back under speech
v=np.abs(vo).max(1);k=int(.03*R);v=np.convolve(v,np.ones(k)/k,'same');d=np.zeros(N,'f4');b=0;st=480
for i in range(0,N,st):
    x=min(1,v[i:i+st].max()/.03);b=x if x>b else b*.97;d[i:i+st]=b
d=np.convolve(d,np.ones(4800)/4800,'same')[:,None];mus*=1-.5*d;amb*=1-.35*d
m=vo*1.55+fxb*2.0+amb*1.8+mus*1.35;m=np.tanh(m*1.15)/1.05;end=int(TOTAL*R);m[end:]=0;m=m[:end]
m.astype('f4').tofile(S+'m.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i',S+'m.raw','-af','loudnorm=I=-14:TP=-1.2:LRA=11','-ar','48000',S+'mix.wav'])
def lv(b,a,z):x=b[int(a*R):int(z*R)];return round(20*np.log10(np.sqrt((x**2).mean())+1e-6))
for k in CUT:print(k,'vo',lv(vo*1.55,o(k),e(k)),'fx',lv(fxb*.85,o(k),e(k)),'mus',lv(mus,o(k),e(k)),'amb',lv(amb,o(k),e(k)))
