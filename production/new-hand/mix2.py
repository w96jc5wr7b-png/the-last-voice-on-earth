import numpy as np,subprocess,json
from tl2 import load,film as at,TOTAL,OUT,SH,R,S
exec(open(S+'mix.py').read().split("o=lambda k")[0].split('N=int')[0].split('from tl')[0])
N=int((TOTAL+.6)*R)
src_=open(S+'mix.py').read();a=src_.index('rd=lambda');b=src_.index('o=lambda k');exec(src_[a:b])
o=lambda k:OUT[k];e=lambda k:OUT[k]+SH[k][0]
W,cap,au=load();REACT={'K1':.8,'K2':.8,'K3':.62,'L8':.9}
for n,who,t,x in au:
    a=np.abs(x);r=np.sqrt((x[a>.02]**2).mean());y=np.repeat((x/r*.13)[:,None],2,1)
    if who=='pol':
        F=np.fft.rfft(y,axis=0);f=np.fft.rfftfreq(len(y),1/R);F*=((f>300)&(f<4800))[:,None];y=np.tanh(np.fft.irfft(F,len(y),axis=0)*3)*.33
    pan={'kid1':-.3,'kid2':.3}.get(who,0);put(vo,y,t,REACT.get(n,1)*(1.06 if who=='nar' else 1)*(.85 if n in('m4','m6') else 1),pan)
G=['324','1884','3167']
def grow(k,T0,d,db=-7,i=0):  # swelling, fingers, arm out
    fx('grow2',k,T0-.55,db-3,r=.95+.05*i);fx(G[i%3],k,T0,db-1,r=.9+.08*i);fx('3167',k,T0+.62*d-.05,db,r=.85);fx('2364',k,T0+.62*d,db-2,r=1+.06*i)
def whip(t,db=-9):put(fxb,src('1464'),t-.12,10**(db/20))
# places full of people
bed('2472',0,o('class1'),-15,6);bed('2254',o('class1'),o('tv'),-9,14);bed('432',o('tv'),o('many'),-15,1);bed('2472',o('many'),o('coat'),-17,40);bed('1789',o('coat'),o('tired'),-28);bed('1789',o('tired'),o('okay'),-24,3);bed('1253',o('okay'),o('hug'),-12,2);bed('1789',o('hug'),TOTAL-.02,-28,8,.3,.02)
# hook
put(fxb,src('grow1'),-.35,10**(-7/20));fx('324','grow',201.6,-7,r=.85);fx('1884','grow',202.2,-6,r=.8);fx('grow2','grow',202.8,-4,r=.9)
for i in range(4):put(fxb,src('498')[:int(2*R)],i*1.25,10**((-8+i)/20))
put(fxb,src('2894'),at('grow',203.2),10**(-12/20));fx('2364','grow',203.15,-4);fx('579','grow',203.3,-16)
fx('grow2','teeth',2.6,-9,0,.45);fx('1799','teeth',-1.2,-20);fx('2835','teeth',.2,-18,.3,.5)
fx('2364','wave',3.95,-4);fx('3167','wave',3.95,-6);fx('2894','wave',4.0,-12);fx('1489','wave',4.35,-18)
fx('2385','draw',8.25,-12,0,.8);grow('draw',12.0,1.3);fx('2894','draw',12.8,-13)
for i in range(3):fx('2182','class1',13.45+i*.26,-13)
grow('dog',17.15,1.05,i=1);put(fxb,fade(src('429')[:int(3.2*R)],.2,.8),at('dog',18.0),10**(-15/20))
grow('yes',21.05,1.05,i=2);fx('2167','yes',22.5,-7,0,.4);put(fxb,fade(src('429')[int(3*R):int(5.2*R)],.2,.3),at('yes',22.3),10**(-13/20))
for i in range(4):fx(G[i%3],'tv',23.75+i*.3+.2,-7+i*.6,r=1+.1*i,pan=(-1)**i*.2);fx('2364','tv',23.75+i*.3+.35,-8,r=1+.08*i)
fx('rip','tv',24.7,-7,0,1.4,1.1,0,.3);put(fxb,fade(src('422')[:int(2.2*R)],.1,.5),at('tv',24.8),10**(-13/20))
bed('2369',o('many')+4.1,o('many')+5.2,-9,0,.05,.05);bed('689',o('many'),o('many')+2.4,-24,2,.05,.2)
for T in(26.9,27.4):fx('115','many',T,-10,.2,.6)
for T in(27.0,27.9,28.75,29.75):fx('1464','many',T+.02,-14,r=1.2)
fx('3205','many',28.2,-14);fx('579','many',30.0,-14)
for j in(0,2.15):
    for i,T in enumerate((32.15,32.75,33.35,33.8)):fx('2167','fight',T+j-.01,-3 if i>1 else -6,0,.5,1+.08*(i%3),(.3,-.3)[i%2]);fx('2151','fight',T+j,-9,r=1.1);fx('1464','fight',T+j-.17,-17,r=1.3)
for T in(34.75,35.5):fx('337','stuck',T,-9,r=.85)
for i in range(3):fx('2182','stuck',36.45+i*.2,-20,r=1.4)
for T in(41.85,45.2,45.32,48.85,48.98,49.1):fx('2364','truth',T,-6,r=.8);fx('2889','truth',T+.55,-9,r=.85)
for i in range(11):fx('2376','truth',42.8+i*.14,-17,r=1.3+.2*(i%2))
for T in(41.95,45.4):fx('2352','truth',T,-15,0,1.3)
fx('2385','hey',49.45,-10,0,.7)
for T in(51.3,52.0,53.9,54.5):fx('rumble','coat',T-.05,-8,.1,.8)
fx('rumble','cold',57.95,-5);fx('grow2','cold',58.0,-10);fx('rumble','cold',58.75,-3,.6)
for T in(58.05,58.8):fx('2364','cold',T,-5);fx('1809','cold',T+.75,-15)
fx('rumble','burst',59.6,-3,0,1);fx('498','burst',59.6,-6,0,1);fx('rip','burst',60.3,0,0,None,1,0,.8);fx('grow2','burst',60.5,-6);fx('grow2','burst',61.0,-9,r=.9);fx('1489','burst',60.35,-9)
for i in range(16):fx('2364','burst',60.65+.075*i,-15+.2*i,r=.8+.05*i,pan=(-1)**i*.4)
grow('tired',69.75,.9,-13);grow('ate',72.15,.9,-13);fx('rumble','okay',76.0,-14,0,.6)
for i in range(5):fx('2182','hug',77.05+i*.32,-23,r=.8)
fx('hugs','hug',78.7,-5);fx('hugs','hug',80.6,-10,.5)
grow('heis',89.9,1.0,-6);fx('2894','heis',91.4,-12);fx('579','heis',91.3,-14)
WH=['teeth','draw','class1','tv','many','stuck','truth','coat','tired','ate','okay','hug']
for k in WH:whip(o(k),-20 if k in('tired','ate','okay','hug') else -8)
put(fxb,src('1046')[:int(2.0*R)],at('heis',87.7)-.25,10**(-1/20));put(fxb,fade(src('1883'),.0,.1),at('heis',88.3),10**(-9/20));bed('1789',at('farm',87.0),at('heis',89.4),-10,12,.2,.2);fx('2894','heis',90.6,-9);fx('2354','heis',90.95,-12)
# music never drops out until the coat
music(647,0,e('grow')-1.35,-7,0,.02,.05);music(595,o('teeth')-.02,o('class1')+.1,-3,0,.02,.12);music(9,o('class1'),o('many'),-4,0,.05,.12);music(526,o('many')-.05,o('stuck')+.05,-3,0,.02,.12);music(595,o('stuck'),e('hey'),-3,22,.05,.2);music(602,o('coat')-.05,at('burst',60.3),-5,0,.2,.05);music(614,o('burst')+2.6,at('farm',87.0),-4,0,1.0,.3);music(9,at('heis',91.35),TOTAL+.3,-3,0,.02,.02)
v=np.abs(vo).max(1);k=int(.03*R);v=np.convolve(v,np.ones(k)/k,'same');d=np.zeros(N,'f4');b=0;st=480
for i in range(0,N,st):
    x=min(1,v[i:i+st].max()/.03);b=x if x>b else b*.96;d[i:i+st]=b
d=np.convolve(d,np.ones(4800)/4800,'same')[:,None];mus*=1-.48*d;amb*=1-.3*d;fxb*=1-.25*d
A,B,C_,D=vo*1.6,fxb*1.7,amb*1.7,mus*1.45
m=np.tanh((A+B+C_+D)*1.1)/1.05;end=int(TOTAL*R);m=m[:end];m[-960:]*=np.linspace(1,0,960)[:,None];m.astype('f4').tofile(S+'m2.raw')
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(R),'-ac','2','-i',S+'m2.raw','-af','loudnorm=I=-14:TP=-2:LRA=9','-ar','48000',S+'mix2.wav'])
lv=lambda b,a,z:round(20*np.log10(np.sqrt((b[int(a*R):int(z*R)]**2).mean())+1e-6))
for k in SH:print(k,*[f'{n}{lv(b,o(k),e(k))}' for n,b in zip(('vo','fx','am','mu'),(A,B,C_,D))],end='; ')
w=int(.25*R);q=[20*np.log10(np.sqrt((m[i:i+w]**2).mean())+1e-6) for i in range(0,len(m)-w,w)];print('\nquiet spots',[(i*.25,round(x)) for i,x in enumerate(q) if x<-30])
