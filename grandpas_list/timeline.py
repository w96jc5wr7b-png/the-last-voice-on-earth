"""timeline.py WORK: places every line, gives each shot its length and mouth movement -> WORK/timeline.json"""
import sys,os,json,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import importlib; L=importlib.import_module('script'+os.environ.get('PART','').replace('1','')).L
W=sys.argv[1]; T={}; t=0.
for i,(sp,tx,pa,sh) in enumerate(L):
    s=T.setdefault(sh,dict(start=round(t*24)/24,dur=0,lines=[],mouth=[])); t=s['start']+s['dur']
    if not sp: s['dur']+=pa; t+=pa; continue
    a,sr=sf.read(f'{W}/vo/{i:02d}.wav'); d=len(a)/sr; lead=.06 if not s['lines'] else 0; s['lines'].append(dict(i=i,sp=sp,text=tx,at=s['dur']+lead,d=d))
    if sp not in('ellie','theo'):                                    # narrator lines leave her mouth closed
        n=int(sr/24); e=np.array([np.sqrt((a[k*n:(k+1)*n]**2).mean()) for k in range(len(a)//n)]); e=np.clip(e/(np.percentile(e,92)+1e-6),0,1)**.8; e=np.where(e<.12,0,e); e=np.convolve(np.pad(e,1,'edge'),[.2,.6,.2],'valid')
        m=s['mouth']; k0=round((s['dur']+lead)*24); m+=[0]*(k0-len(m)); m+=[round(float(x),2) for x in e]+[0]
    s['dur']+=lead+d+pa; t+=lead+d+pa
    s['dur']=round(s['dur']*24)/24; t=s['start']+s['dur']
json.dump(T,open(f'{W}/timeline.json','w')); print(f'{t:.1f}s',{k:round(v["dur"],1) for k,v in T.items()})
