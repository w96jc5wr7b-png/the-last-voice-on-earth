import json,subprocess,re,os,numpy as np
S=os.path.dirname(os.path.abspath(__file__))+'/';R=48000
# shot: length, [(film second in shot, action clock)], [(line, speaker, start, speed, pitch)]
nr=lambda n,t,v=1.09:(n,'nar',t,v,1)
SH=dict(
grow=(6.9,[(0,200.95),(4.5,203.1),(5.1,203.75),(5.6,204.4),(6.9,205.7)],[nr('N1',.0,1.12),('L1','leo',5.45,1,1)]),
teeth=(5.0,[(0,-2.2),(4.1,1.95),(4.45,2.6),(5.0,3.2)],[nr('N2',.05),('m1','mom',2.6,1,1),('l1','leo',4.12,1,1)]),
wave=(3.5,[(0,4.0),(.7,4.7),(2.6,6.7),(3.0,7.2),(3.5,7.7)],[('Z1','zoe',.75,1,1)]),
draw=(5.6,[(0,8.25),(1.4,10.0),(3.0,11.55),(4.1,12.9),(4.9,13.8),(5.6,14.5)],[('z1','zoe',.1,1,1),('l2','leo',1.4,1,1),nr('N3',3.15),('K3','zoe',4.1,1,1)]),
class1=(1.8,[(0,13.4),(1.8,15.2)],[('t1','teach',.05,1,1)]),
dog=(3.6,[(0,16.0),(1.0,17.1),(1.9,18.2),(3.6,19.9)],[('l3','leo',.1,1,1),('K1','kid2',1.45,1,1.1),('K2','kid1',1.75,1,.93)]),
class2=(1.0,[(0,18.0),(1.0,19.0)],[('t2','teach',.05,1,1)]),
yes=(3.7,[(0,19.6),(1.1,20.65),(2.0,21.9),(2.6,22.6),(3.7,23.7)],[('l4','leo',.2,1,1),nr('N4',1.1),('K3','kid1',2.3,1,.9),('K2','kid2',2.45,1,1.12)]),
tv=(4.8,[(0,22.1),(1.7,23.75),(4.8,26.9)],[('p1','pol',.1,1,1),('P2','pol',1.75,1,1),('Z2','zoe',2.6,1.05,1)]),
many=(7.0,[(0,24.6),(7,31.6)],[nr('N5',.05)]),
fight=(5.4,[(0,30.9),(5.4,36.3)],[nr('N6',.05),('L2','leo',2.6,1,1)]),
stuck=(4.4,[(0,34.7),(1.3,36.35),(4.4,39.6)],[('L3','leo',.05,1,1),('Z3','zoe',1.5,1,1)]),
truth=(7.4,[(0,40.6),(1.25,41.8),(2.3,43.2),(3.85,45.15),(4.5,46.2),(6.6,48.8),(7.4,49.55)],[('L4','leo',.05,1,1),('Z4','zoe',1.35,1,1),('L5','leo',2.45,1,1),('L6','leo',4.15,1,1)]),
hey=(1.0,[(0,49.45),(1.0,50.5)],[('z3','zoe',.05,1,1)]),
coat=(5.0,[(0,50.9),(5.0,56.0)],[nr('N7',.1),('L7','leo',3.25,1,1)]),
cold=(3.4,[(0,55.9),(1.85,57.95),(3.4,59.6)],[('m2','mom',.05,1,1),('M1','mom',2.05,1,1)]),
burst=(4.1,[(0,59.6),(.8,60.35),(4.1,63.9)],[('L8','leo',1.0,1,1),('K2','zoe',1.85,1,1)]),
howmany=(2.1,[(0,63.1),(2.1,65.2)],[('l8','leo',.05,1,1)]),
needed=(1.9,[(0,65.3),(1.9,67.4)],[('m3','mom',.15,1,1)]),
tired=(2.7,[(0,68.0),(1.3,69.4),(2.7,71.1)],[('m4','mom',.1,1,1)]),
ate=(2.4,[(0,71.1),(2.4,73.8)],[('m5','mom',.1,1,1)]),
okay=(2.4,[(0,74.0),(2.4,76.6)],[('m6','mom',.1,1,1)]),
hug=(4.9,[(0,77.0),(3.4,81.2),(4.9,82.8)],[nr('N8',.35,1.05)]),
farm=(3.3,[(0,83.8),(3.3,87.4)],[('l9','leo',.35,1,1)]),
heis=(7.2,[(0,87.7),(.9,88.7),(1.6,89.4),(2.7,90.75),(3.4,91.6),(7.2,95.4)],[('m7','mom',.75,1,1),('L9','leo',3.0,1,1),nr('N9',3.65)]))
OUT={};_t=0
for _k,_v in SH.items():OUT[_k]=round(_t,3);_t+=_v[0]
TOTAL=round(_t,3)
def film(k,T):   # action clock -> film second
    p=SH[k][1];return OUT[k]+float(np.interp(T,[q[1] for q in p],[q[0] for q in p]))
def voice(n,sp,pi):
    a=json.load(open(f'{S}vo/{n}.json'));c=a['characters'];s=np.array(a['character_start_times_seconds']);e=np.array(a['character_end_times_seconds']);txt=''.join(c)
    f=f'asetrate={int(44100*pi)},' if pi!=1 else '';x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}vo/{n}.mp3','-ac','1','-af',f'{f}aresample={R},atempo={sp}','-f','f32le','-'],capture_output=True).stdout,'f4').copy();s=s/sp/pi;e=e/sp/pi
    # take out silences: at most .12 s stays between phrases
    h=480;k=len(x)//h;v=np.sqrt((x[:k*h].reshape(k,h)**2).mean(1));on=v>v.max()*.045;on=np.convolve(on,np.ones(5),'same')>0;i=np.flatnonzero(on);cut=[(0,i[0]*.01)];g=np.flatnonzero(np.diff(i)>10)
    for q in g:cut.append((i[q]*.01+.06,i[q+1]*.01-.05))
    cut.append((i[-1]*.01+.02,len(x)/R))
    cut=[c for c in cut if c[1]>c[0]];fd=int(.008*R);seg=[];p=0
    for a0,b0 in cut+[(len(x)/R,)*2]:
        y=x[int(p*R):int(a0*R)].copy();p=b0
        if len(y)>2*fd:r=np.linspace(0,1,fd);y[:fd]*=r;y[-fd:]*=r[::-1];seg.append(y)
        elif len(y):seg.append(y*0)
    mp=lambda t:t-sum(max(0,min(t,q)-p) for p,q in cut);tag=[False]*len(c)
    for m in re.finditer(r'\[[^\]]*\]',txt):
        for j in range(*m.span()):tag[j]=True
    return np.concatenate(seg),c,[mp(t) for t in s],[mp(t) for t in e],tag,txt
_C={}
def load():
    W={};cap=[];au=[]
    for k,(d,pt,ls) in SH.items():
        W[k]=[]
        for n,who,t,sp,pi in ls:
            if (n,sp,pi) not in _C:_C[n,sp,pi]=voice(n,sp,pi)
            x,c,s,e,tag,txt=_C[n,sp,pi];m=len(x)//1600;env=np.sqrt((x[:m*1600].reshape(m,1600)**2).mean(1));env=env/np.percentile(env,92);env[env<.07]=0
            W[k].append(dict(who=who,t=t,d=len(x)/R,ch=[[c[i].lower(),round(s[i],3)] for i in range(len(c)) if not tag[i]],env=[round(float(min(1,v)),2) for v in env]));au.append((n,who,OUT[k]+t,x))
            for q in re.finditer(r'\[[^\]]*\]|\S+',txt):
                if q[0][0]!='[':cap.append([q[0],OUT[k]+t+s[q.start()],OUT[k]+t+e[q.end()-1],who,n+k])
    return W,cap,au
if __name__=='__main__':
    W,cap,au=load();sh=[]
    for k,(d,p,_) in SH.items():
        n=int((d+.6)*30)+2;t=np.arange(n)/30;x=[q[0] for q in p];y=[q[1] for q in p];T=np.interp(t,x,y);T=np.where(t>x[-1],y[-1]+(t-x[-1]),T)
        r=np.pad(T,4,mode='reflect',reflect_type='odd');T=np.convolve(r,np.ones(9)/9,'valid')   # eased changes of pace
        sh.append(dict(id=k,dur=d,voice=[round(float(v),4) for v in T],words=W[k]))
    json.dump(dict(shots=sh),open(S+'t2.json','w'));json.dump(cap,open(S+'cap2.json','w'));print('TOTAL',TOTAL)
    last=0;au.sort(key=lambda a:a[2])
    for n,w,t,x in au:print(f'{n:3}{w:6}{t:7.2f}-{t+len(x)/R:6.2f} gap {t-last:5.2f}');last=max(last,t+len(x)/R)
