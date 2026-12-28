# narration segments -> one tightened voice track (vo.wav), word times and shot list
import json,re,subprocess,numpy as np
from scipy.io import wavfile
R=48000;TEMPO=1.065;GAP=.36
def load(n):
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'vo/{n}.mp3','-ar',str(R),'-ac','1','-c:a','pcm_f32le','t.wav']);return wavfile.read('t.wav')[1]
def words(n):
    a=json.load(open(f'vo/{n}.json'));c=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds'];W=[];cur=None;tag=0
    for ch,x,y in zip(c,s,e):
        if ch=='[':tag=1
        if tag or ch.isspace():
            cur=None
            if ch==']':tag=0
            continue
        if cur is None:cur=['',x,y];W.append(cur)
        cur[0]+=ch;cur[2]=y
    return [w for w in W if re.search(r'\w',w[0])]
# extra breath (s) after certain words: (segment, word index from text) keyed by the ending words
BEAT={'a':.35,'b':.2,'c':.55,'d':.15,'e':1.0,'f':.55,'g':.12,'h':.3,'i':.15,'j':0}
AFTER={('c','Daniel'):0,}
out=[];T=.12;ALL=[]
for n in 'abcdefghij':
    x=load(n);W=words(n);env=np.convolve(abs(x),np.ones(480)/480,'same');th=.012*env.max()/.3
    # real speech edges from the waveform, then shorten the silences
    act=env>max(th,.006);idx=np.flatnonzero(act);segs=[];s=idx[0];p=s
    for i in idx[1:]:
        if i-p>GAP*R:segs.append((s,p));s=i
        p=i
    segs.append((s,p));m=[];pos=T
    for k,(a,b) in enumerate(segs):
        a=max(0,a-int(.03*R));b=min(len(x),b+int(.09*R));y=x[a:b].copy();f=240;y[:f]*=np.linspace(0,1,f);y[-f*4:]*=np.linspace(1,0,f*4)
        if k:pos+=GAP-.12
        out.append((pos,y));m.append((a/R,b/R,pos));pos+=(b-a)/R
    def mp(t):
        for a,b,p in m:
            if t<=b:return p+max(0,t-a)
        return m[-1][2]+m[-1][1]-m[-1][0]
    for w in W:ALL.append([w[0],mp(w[1]),mp(w[2]),n])
    T=pos+BEAT[n]
N=int((T+2)*R);v=np.zeros(N,np.float32)
for p,y in out:
    i=int(p*R);v[i:i+len(y)]+=y
wavfile.write('v0.wav',R,v);subprocess.run(['ffmpeg','-v','error','-y','-i','v0.wav','-af',f'atempo={TEMPO}','-c:a','pcm_f32le','vo.wav'])
for w in ALL:w[1]=round(w[1]/TEMPO,3);w[2]=round(w[2]/TEMPO,3)
json.dump(ALL,open('words.json','w'));print('voice ends',ALL[-1][2]);print(' '.join(f'{i}:{w[0]}@{w[1]:.1f}' for i,w in enumerate(ALL)))
