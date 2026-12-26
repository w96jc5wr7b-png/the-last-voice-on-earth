"""Voices -> timeline.json: how long each shot lasts, when each line and caption falls, and how open each mouth is (24 fps)."""
import os,re,json,numpy as np,soundfile as sf
from script import S
W=os.environ['WORK'];FPS=24;out=[];T=0
START={'7a':1.0,'15c':4.4,'17c':.7,'18a':1,'13g':1.2,'13h':1.0,'5d':.9,'16a':.8,'19b':.8,'19d':.7,'20a':1.0,'12b':1.6,'21a':1.0,'23a':1.0,'8a':.5,'14c':1.0,'16b':1.2,'13b':.9,'1e':.8,'12a':.8}
def chunks(tx):
    r=[];c=''
    for w in tx.split():
        if c and (len(c)+len(w)>12 or c[-1] in ',.!?'): r.append(c);c=w
        else: c=(c+' '+w).strip()
    return r+[c]
for sid,tag,mn,ls in S:
    t=START.get(sid,.45);L=[];end=0
    for i,l in enumerate(ls):
        a,sr=sf.read(f'{W}/vo/{sid}_{i}.wav');d=len(a)/sr;n=int(d*FPS)+1
        env=[float(np.sqrt((a[int(k*sr/FPS):int((k+1)*sr/FPS)]**2).mean()+1e-9)) for k in range(n) if int(k*sr/FPS)<len(a)];p=np.percentile(env,92)
        cs=chunks(l[1]);wt=np.array([len(re.sub(r'\W','',c))+ (3 if c[-1] in '.!?' else 1.5 if c[-1]==',' else .6) for c in cs]);cu=np.concatenate([[0],np.cumsum(wt)/wt.sum()])*(d-.1)
        L.append(dict(who=re.sub(r'(?<=ivan)[gsfp]$|(?<=gela)s$|(?<=jaja)s$|(?<=angel)[sx]$','',l[0]) if l[0]!='ivanp' else 'phone',s=round(t,3),e=round(t+d,3),wav=f'{sid}_{i}.wav',words=[dict(w=c,s=round(t+cu[j],3)) for j,c in enumerate(cs)],env=[round(min(1,(x/p)**.8*.85) if x>p*.12 else 0,2) for x in env]))
        t+=d+.28;end=t
    hold={'20a':1.6,'13e':1.2,'13d':1.5,'19d':2.2,'13g':1.2,'13h':2.2,'17c':.5,'15c':1.6,'10c':.4}.get(sid,.45)
    d=np.ceil(max(mn,end+hold-.28)*FPS)/FPS;out.append(dict(id=sid,tag=tag,d=d,t0=round(T,4),lines=L));T+=d
json.dump(dict(fps=FPS,total=T,shots=out),open(W+'/timeline.json','w'));print(len(out),round(T,1),'s')

# subtitles next to the film
import json as _j,os as _o
_T=_j.load(open(_o.environ['WORK']+'/timeline.json'));_f=lambda x:(lambda m:'%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000))(round(x*1000))
_L=[(s['t0'],l) for s in _T['shots'] for l in s['lines']]
open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'sa_bawat_biyahe.srt'),'w').write('\n'.join(f"{i+1}\n{_f(t+l['s'])} --> {_f(t+l['e'])}\n{' '.join(w['w'] for w in l['words'])}\n" for i,(t,l) in enumerate(_L)))
