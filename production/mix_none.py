import numpy as np,subprocess,glob,os,sys
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
R=48000;D=12.9;N=int(D*R);o=np.zeros((N,2));C={}
def load(n):
    if n not in C:
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'fx/{n}.mp3','-ac','2','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
        C[n]=x/(abs(x).max()+1e-9)
    return C[n]
def onset(x,k=.12):return int(np.argmax(abs(x).max(1)>k))
def add(t,n,g,d=None,fi=.005,fo=.08,pan=0,on=True,skip=0,lp=0):
    x=load(n).copy();x=x[(onset(x) if on else 0)+int(skip*R):]
    if d:x=x[:int(d*R)]
    e=np.ones(len(x));a,b=int(fi*R),int(fo*R);a=min(a,len(x));b=min(b,len(x));e[:a]*=np.linspace(0,1,a);e[-b:]*=np.linspace(1,0,b);x*=e[:,None]*g
    if lp:x=sosfilt(butter(2,lp,fs=R,output='sos'),x,axis=0)
    x[:,0]*=1-max(0,pan);x[:,1]*=1+min(0,pan);i=int(t*R);x=x[:N-i];o[i:i+len(x)]+=x
def peakat(t,n,g,**k):
    x=load(n);p=int(np.argmax(np.convolve(abs(x).max(1),np.ones(480)/480,'same')))/R;add(max(0,t-p),n,g,on=False,**k) if t>=p else add(0,n,g,on=False,skip=p-t,**k)
if len(sys.argv)<2:
    for f in sorted(glob.glob('fx/*.mp3')):
        n=os.path.basename(f)[:-4];x=load(n);m=abs(x).max(1);print(n,'len %.2f onset %.2f peak %.2f rms %.3f'%(len(x)/R,onset(x)/R,m.argmax()/R,(x**2).mean()**.5));
    sys.exit()
# hallway
add(0,'hall',1.5,6.5,.05,.25);add(.12,'locker',.4,pan=-.5,lp=5000);add(.45,'cloth',.8);peakat(1.15,'flyby',.7,pan=-.4);add(1.0,'beep',.5)
add(4.3,'locker',.12,pan=.5,lp=2500)
b=2.4;add(b+.1,'laugh',.5,1.95,.05,.12);add(b+.22,'ignite',.75);add(b+.4,'fire',.5,1.55,.15,.05);add(b+1.02,'cloth',.35);peakat(b+1.52,'thrust',.95);add(b+1.95,'fizzle',.8);add(b+2.2,'gasp',.6);add(b+3.0,'cloth',.18)
# street
c=6.5;add(c,'city',.6,3.7,.03,.06);add(c,'steps',1.7,2.25,.01,.1);add(c,'fire',.4,2.2,.05,.05);add(c+1.2,'thrust',.4,fi=.2)
p=8.7;H=p+1.5;add(p,'heart',.95,1.45);add(p,'fire',.35,1.48,.02,.02,lp=1400)
x=load('rise');add(H-min(1.5,len(x)/R),'rise',.65,1.5,.1,.02,on=False,skip=max(0,len(x)/R-1.5))
peakat(H+.02,'impact',1.25);add(H+.25,'rubble',.45);add(H+.4,'fizzle',.5);add(H+.1,'wind',.55,2.6,.6,.4)
for i in range(4):add(H+.5+i*.24,'down',.5,.5,fo=.25)
add(H+1.5,'cloth',.4)
o[-int(.25*R):]*=np.linspace(1,0,int(.25*R))[:,None]
o=np.tanh(o*.95);wavfile.write(sys.argv[1],R,(o/abs(o).max()*.89*32767).astype('int16'))
