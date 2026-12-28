import json,subprocess,re,numpy as np
S='/tmp/claude-0/s/622524402587/scratchpad/hands/';R=48000
# line: speaker, start of file on the clock, silences cut out of the recording (from,to)
AT=dict(m1=('mom',-.45,[]),l1=('leo',.45,[]),n1=('nar',3.75,[(3.02,3.55)]),z1=('zoe',8.25,[]),l2=('leo',9.85,[(1.15,1.7)]),t1=('teach',13.25,[]),l3=('leo',15.5,[]),t2=('teach',17.95,[]),l4=('leo',19.35,[]),p1=('pol',22.05,[]),
n2=('nar',26.0,[(2.35,3.0)]),n3=('nar',31.1,[]),l5=('leo',34.85,[(.85,1.75)]),z2=('zoe',36.95,[]),l6=('leo',39.55,[(2.5,3.0),(6.2,6.7)]),z3=('zoe',49.25,[]),l7=('leo',52.55,[(.75,1.35)]),m2=('mom',55.85,[]),l8=('leo',62.9,[]),m3=('mom',65.35,[]),m4=('mom',68.2,[]),m5=('mom',71.0,[]),m6=('mom',73.85,[]),l9=('leo',83.8,[]),m7=('mom',88.35,[]))
CUT=dict(teeth=(0,3.2),grow=(200,206),wave=(3.6,8.2),draw=(8.2,14.5),class1=(13.4,15.5),dog=(15.5,18.9),class2=(17.95,19.55),yes=(19.55,23.1),tv=(21.9,26.0),many=(25.9,31.2),fight=(31.2,34.6),stuck=(34.6,40.1),truth=(40.1,49.45),hey=(49.45,50.9),coat=(50.9,55.8),cold=(55.8,59.5),burst=(59.5,64.0),howmany=(62.95,65.3),needed=(65.3,67.6),tired=(67.6,71.6),ate=(70.6,74.5),okay=(73.4,76.8),hug=(76.8,83.6),farm=(83.6,87.7),heis=(87.7,92.7))
HOME=dict(m1='teeth',l1='teeth',n1='wave',z1='draw',l2='draw',t1='class1',l3='dog',t2='class2',l4='yes',p1='tv',n2='many',n3='fight',l5='stuck',z2='stuck',l6='truth',z3='hey',l7='coat',m2='cold',l8='howmany',m3='needed',m4='tired',m5='ate',m6='okay',l9='farm',m7='heis')
OUT={};_t=0
for _k,(_a,_b) in CUT.items():OUT[_k]=_t;_t=round(_t+_b-_a,3)
TOTAL=_t
at=lambda k,T:OUT[k]+T-CUT[k][0]   # shot clock -> film time
def load():
    out=[];cap=[];au={}
    for n,(who,t,cuts) in AT.items():
        a=json.load(open(f'{S}vo/{n}.json'));c=a['characters'];s=list(a['character_start_times_seconds']);e=list(a['character_end_times_seconds']);txt=''.join(c);tag=[False]*len(c)
        for m in re.finditer(r'\[[^\]]*\]',txt):
            for i in range(*m.span()):tag[i]=True
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}vo/{n}.mp3','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4').copy();f=int(.012*R)
        for p,q in sorted(cuts,reverse=True):
            i,j=int(p*R),int(q*R);r=np.linspace(1,0,f);x[i-f:i]*=r;x[j:j+f]*=r[::-1];x=np.r_[x[:i],x[j:]]
        mp=lambda v:v-sum(max(0,min(v,q)-p) for p,q in cuts);s=[mp(v) for v in s];e=[mp(v) for v in e]
        k=len(x)//1600;env=np.sqrt((x[:k*1600].reshape(k,1600)**2).mean(1));env=env/np.percentile(env,96);env[env<.07]=0;au[n]=(t,x)
        out.append(dict(who=who,t=t,d=len(x)/R,ch=[[c[i].lower(),round(s[i],3)] for i in range(len(c)) if not tag[i]],env=[round(float(min(1,v)),2) for v in env]))
        for m in re.finditer(r'\[[^\]]*\]|\S+',txt):
            if m[0][0]!='[':cap.append([m[0],max(0,t+s[m.start()]),t+e[m.end()-1],who,n])
    return out,cap,au
if __name__=='__main__':
    o,cap,_=load();json.dump(dict(shots=[dict(id=k,dur=round(b-a,3),voice=[a],words=o) for k,(a,b) in CUT.items()]),open(S+'t.json','w'));cap=[[w,at(HOME[n],a),at(HOME[n],b),h,n] for w,a,b,h,n in cap];print(TOTAL,OUT);json.dump(cap,open(S+'cap.json','w'))
    for n in AT:
        w=[q for q in cap if q[4]==n];print(n,[(q[0],round(q[1],2)) for q in w],round(w[-1][2],2))
