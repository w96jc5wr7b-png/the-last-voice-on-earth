"""vo2 -> vo3: long pauses inside a line are shortened (more air is left in the painful ones) and light talk runs a touch quicker. Word timings follow."""
import os,json,subprocess,numpy as np,soundfile as sf
from script import S,key
W=os.environ['WORK'];os.makedirs(W+'/vo3',exist_ok=True);T0=T1=0
for s in S:
    for l in s[3]:
        k=key(*l);a,sr=sf.read(f'{W}/vo2/{k}.wav');al=json.load(open(f'{W}/vo2/{k}.json'));slow=any(q in l[1] for q in('cry','sob','whisper','break','dying','somber','sincere','heartf','tear','exhaust','quiet'));mx=.5 if slow else .24;sp=1.03 if slow else 1.09
        h=int(.01*sr);e=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);q=e<max(.004,e.max()*.035);cut=[];i=0
        while i<len(q):
            if q[i]:
                j=i
                while j<len(q) and q[j]:j+=1
                if (j-i)*.01>mx and i>0 and j<len(q):m=(i+j)/2*.01;x=((j-i)*.01-mx)/2;cut.append((m-x,m+x))
                i=j
            else:i+=1
        o=[];p=0;f=int(.012*sr)
        for x,y in cut+[(len(a)/sr,0)]:
            c=a[int(p*sr):int(x*sr)].copy()
            if len(c)>2*f:
                if o:c[:f]*=np.linspace(0,1,f)
                c[-f:]*=np.linspace(1,0,f) if y else 1
            o.append(c);p=y
        o=np.concatenate(o);sf.write(W+'/t.wav',o,sr);subprocess.run(['ffmpeg','-y','-loglevel','error','-i',W+'/t.wav','-af',f'rubberband=tempo={sp}:pitchq=quality:transients=mixed',f'{W}/vo3/{k}.wav'],check=True)
        g=lambda t:(t-sum(max(0,min(t,y)-x) for x,y in cut))/sp
        json.dump([[c,g(x),g(y)] for c,x,y in al],open(f'{W}/vo3/{k}.json','w'));T0+=len(a)/sr;T1+=len(o)/sr/sp
print('speech',round(T0),'->',round(T1),'s')
