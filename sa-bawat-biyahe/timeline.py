"""Voices -> timeline.json: how long each shot lasts, when each word falls and how the mouth is shaped (60 fps). Lines with no recording yet get an estimated length."""
import os,re,json,numpy as np,soundfile as sf
from script import S,key
W=os.environ['WORK'];FPS=60;H=os.path.dirname(os.path.abspath(__file__))
SHAPE=dict(a=(1,.05),e=(.7,.25),i=(.42,.4),o=(.78,-.35),u=(.45,-.5),m=(0,0),b=(0,0),p=(0,0),w=(.3,-.45),f=(.15,.1),v=(.15,.1))
def words(tx,f,d):
    """[(word, start, end, [(char, start)])] from the recording's own alignment, else spread by letters"""
    if os.path.exists(f):al=json.load(open(f))
    else:
        w=[(.0 if c==' ' else 6. if c in '.!?' else 3. if c==',' else 1.5 if c in 'aeiou' else .8) for c in tx];k=np.concatenate([[0],np.cumsum(w)])*(d-.12)/sum(w);al=[[c,k[i],k[i+1]] for i,c in enumerate(tx)]
    r=[];cur=[]
    for a in al+[[' ',0,0]]:
        if a[0].isspace():
            if cur:r.append((''.join(x[0] for x in cur),cur[0][1],cur[-1][2],[(x[0].lower(),x[1],x[2]) for x in cur]));cur=[]
        else:cur.append(a)
    return r
def phrases(ws):
    r=[];c=[]
    for w in ws:
        n=sum(len(x[0])+1 for x in c)
        if c and (n+len(w[0])>17 or c[-1][0][-1] in '.!?' or (c[-1][0][-1]==',' and n>9)):r.append(c);c=[]
        c.append(w)
    return r+[c]
out=[];T=0;miss=0
for sid,mn,o,ls in S:
    z=o.get('in',0);t=o.get('start',z+.3);L=[];end=0
    for who,tag,tx in ls:
        k=key(who,tag,tx);f=f'{W}/vo2/{k}'
        if os.path.exists(f+'.wav'):a,sr=sf.read(f+'.wav');d=len(a)/sr
        else:miss+=1;d=len(tx)*.063+.25;sr=1000;a=.3*np.ones(int(d*sr))
        n=int(d*FPS)+2;q=int(.03*sr);e=np.array([np.sqrt((a[max(0,int(i*sr/FPS)-q):int(i*sr/FPS)+q]**2).mean()) if int(i*sr/FPS)<len(a) else 0 for i in range(n)]);e=np.clip(e/(np.percentile(e,90)+1e-6),0,1)**.7;e[e<.16]=0
        ws=words(tx,f+'.json',d);m=np.full((n,2),[.22,0.])
        for _,_,_,cs in ws:
            for c,s0,s1 in cs:
                if c.isalpha():m[max(0,int(s0*FPS)-2):max(int(s1*FPS)-1,int(s0*FPS)+1)]=SHAPE.get(c,(.28,.08))
        m[:,0]*=.25+.75*e;m[e==0]=0;ker=np.hanning(9);ker/=ker.sum();m=np.stack([np.convolve(m[:,i],ker,'same') for i in(0,1)],1)
        L.append(dict(who=who,s=round(t,3),e=round(t+d,3),wav=k+'.wav',ph=[[dict(w=w[0],s=round(t+w[1],3),e=round(t+w[2],3)) for w in p] for p in phrases(ws)],m=[[round(float(x),2),round(float(y),2)] for x,y in m]))
        t+=d+o.get('gap',.16);end=t-o.get('gap',.16)
    d=np.ceil(max(mn,end+o.get('hold',.3)-z if ls else 0)*FPS)/FPS
    out.append(dict(id=sid,tag=o.get('tag'),d=round(d,4),t0=round(T,4),tr=o.get('tr','cut'),lines=L,**{'in':z}));T+=d
json.dump(dict(fps=FPS,total=T,shots=out),open(W+'/timeline.json','w'));print(len(out),'shots',round(T,1),'s',miss,'lines without a recording',sum(len(l[2]) for s in S for l in s[3]),'letters')
f=lambda x:(lambda m:'%02d:%02d:%02d,%03d'%(m//3600000,m//60000%60,m//1000%60,m%1000))(round(x*1000))
open(H+'/sa_bawat_biyahe.srt','w').write('\n'.join(f"{i+1}\n{f(z+l['s'])} --> {f(z+l['e'])}\n{x}\n" for i,(z,l,x) in enumerate([(s['t0']-s['in'],l,x) for s,q in zip(out,S) for l,x in zip(s['lines'],[y[2] for y in q[3]])])))
