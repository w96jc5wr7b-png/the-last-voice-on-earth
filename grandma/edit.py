"""Cut one part of GRANDMA COUNTS FOUR: voice timing, score and synced effects, captions, final MP4.
usage: WORK=dir V3D=shots OUT=dir SEG=k/4|join/4 python edit.py PART [timeline]"""
import sys,os,json,re,subprocess,numpy as np,cv2,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../production')]
import story,sound as S
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import resample_poly
E=int(sys.argv[1]); os.chdir(os.environ['WORK']); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True); V3D=os.environ.get('V3D','shots'); SEG=os.environ.get('SEG','0/1')
W,H,FPS,SR=1080,1920,30,S.SR; ep=story.EPISODES[E]; LAST=E==max(story.EPISODES)
# ---------- voices. The count is always cut to the same slow beat; Part 3 uses the first three words of the Part 1 take
GAP=1.0
def rd(f,calm=False):
    a,sr=sf.read(f+'.wav'); w=json.load(open(f+'.json')); r=len(w)/(len(a)/sr)
    if calm and r>3:                         # Lily never hurries
        k=max(.86,3/r); a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f+'.wav','-af',f'atempo={k:.3f}','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); w=[[x,p/k,q/k] for x,p,q in w]
    return resample_poly(a,SR//1000,sr//1000),w
def count(f,n,names=('One.','Two.','Three.','Four.'),first=0):
    a,w=rd(f); env=np.convolve(np.abs(a),np.ones(960)/960,'same'); cuts=[0]
    for i in range(3):                       # quietest point between two numbers
        lo,hi=int((w[i][1]+w[i][2])/2*SR),int((w[i+1][1]+w[i+1][2])/2*SR); cuts.append(lo+int(np.argmin(env[lo:hi])))
    cuts.append(len(a)); out=np.zeros(int((n*GAP+.5)*SR)); words=[]
    for i,x in enumerate(names[first:first+n]):
        s=a[cuts[first+i]:cuts[first+i+1]]; e=np.convolve(np.abs(s),np.ones(960)/960,'same'); k=np.where(e>e.max()*.06)[0]; s=S.fade(s[max(0,k[0]-900):k[-1]+2400],.008,.04)
        j=int((.08+i*GAP)*SR); s=s[:len(out)-j]; out[j:j+len(s)]+=s; words.append([x,.08+i*GAP,.08+i*GAP+len(s)/SR])
    return out[:int((words[-1][2]+.05)*SR)],words
t=.12; L=[]
for i,(sp,tx,pa,sh) in enumerate(ep['lines']):
    if sp=='silent': a,w=np.zeros(480),[]
    elif sp.endswith('_count'): a,w=count('vo/e1_01' if sp=='gma_count' else f'vo/e{E}_{i:02d}',len(tx.split()))
    elif sp=='feet': n=len(tx.split()); a,w=count('vo/e9_00',n,('Two.','Four.','Six.','Eight.'),0 if n==3 else 3)
    else: a,w=rd(f'vo/e{E}_{i:02d}',sp=='lily')
    L.append(dict(sp=sp,tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=w)); t+=len(a)/SR+pa
CARD=t; DUR=t+1.7; shots=[]
for l in L:
    if not shots or shots[-1][0]!=l['sh']: shots.append([l['sh'],max(0,l['t0']-.12),0])
for a,b in zip(shots,shots[1:]): a[2]=b[1]
shots[0][1]=0; shots[-1][2]=CARD
if len(sys.argv)>2:
    env=np.zeros(int(DUR*30)+90)
    for l in L:
        if l['sp']!='silent' and (l['sp'] not in('lily','feet') or l['sh'] in story.SPOKEN):
            n=SR//30; x=l['a'][:len(l['a'])//n*n].reshape(-1,n); v=np.sqrt((x**2).mean(1)); v=np.clip(v/(np.percentile(v,92)+1e-6),0,1); i=int(l['t0']*30); env[i:i+len(v)]=v
    json.dump(dict(shots=[dict(id=s,dur=round(b-a,3),voice=[round(float(q),2) for q in env[int(a*30):int(b*30)+12]],words=[[w[0],round(l['t0']+w[1]-a,2),round(l['t0']+w[2]-a,2)] for l in L if l['sh']==s for w in l['words']],end=round(max(l['t1'] for l in L if l['sh']==s)-a,2)) for s,a,b in shots]),open(f'timeline{E}.json','w')); print(f'part {E}: {DUR:.1f}s, {len(shots)} shots'); sys.exit()
# ---------- sounds this story needs on top of production/sound.py
T,norm,fade=S.T,S.norm,S.fade
def bell(d=.8): t=T(d); x=sum(g*np.sin(2*np.pi*f*t) for f,g in((1180,1),(1490,.9),(2360,.4),(3010,.3)))*(.5+.5*np.sign(np.sin(2*np.pi*21*t))); return norm(S.verb(fade(S.filt(x,300,6000),.01,.12),1.2,.3))
def box(f,d=2.6): t=T(d); return norm(S.verb(fade(sum(g*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,g,q in((1,1,2.2),(2,.25,4),(5.4,.22,9),(8.9,.08,16))),.002,.3),2.4,.35))     # music box
def shriek(d=1.5): t=T(d); x=sum(np.sign(np.sin(2*np.pi*np.cumsum(f*(1+.02*np.sin(2*np.pi*(7+k)*t)))/SR)) for k,f in enumerate((622,659,932,988,1397)))*np.exp(-t*1.6); return norm(np.tanh(S.verb(S.filt(x,350,6500),1.6,.3)[:len(t)]*.9+S.filt(S.noise(d),900,7000)*np.exp(-t*5)))
def crickets(d):
    t=T(d); return norm(sum(np.sin(2*np.pi*f*t)*(np.sin(2*np.pi*r*t)>0)*(np.sin(2*np.pi*q*t+q)>.1) for f,r,q in((4300,31,.9),(4650,27,1.3))))
def birds(d): return S.city(d)
def breath(d=1.5): t=T(d); return norm(S.filt(S.noise(d),500,3200)*np.sin(np.pi*t/d)**2)
def shimmer(d): t=T(d); return norm(S.verb(fade(sum(np.sin(2*np.pi*f*t+i)*S.lfo(d,3,0,1) for i,f in enumerate((880,1109,1319,1760,2217,2637))),.4,.6),2.6,.5)[:len(t)])
def engine(d): t=T(d); return norm(fade(S.filt(np.tanh(3*np.sin(2*np.pi*46*t)+2*np.sin(2*np.pi*92*t))+.4*S.noise(d),40,420),.1,.3))
# ---------- mix
N=int(DUR*SR); vo,mus,fx=np.zeros(N),np.zeros(N),np.zeros(N)
def put(b,x,at,g=1.):
    i=int(max(0,at)*SR); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
if SEG.startswith('0'):
    for l in L:
        s=l['sp']
        if s=='silent': continue
        x=S.filt(l['a'],70); g=1.
        if s=='gma_count': x=S.verb(x+.35*S.pitch(x,-12),2.2,.28); g=.95
        elif s=='gma': x=S.verb(x+.18*S.pitch(x,-12),1.0,.12)
        elif s=='gma_wrong': x=S.verb(x*.8+.7*S.pitch(x,-5)+.35*S.pitch(x,-12),2.4,.3)
        elif s=='gran_whisper': x=S.verb(S.filt(x,260,5200),1.6,.3); g=.8
        elif s=='gran': x=S.verb(x,2.4,.28); g=1.08
        elif s=='mom_phone': x=S.radio(x,.8)
        elif s=='mom_count': x=S.verb(x+.3*S.pitch(x,-12),2.2,.28); g=.95
        elif s=='mom_far': x=S.verb(S.filt(x,150,1900),1.8,.45); g=.75
        put(vo,x*.13/rms(x)*g,l['t0'])
    st={x:a for x,a,b in shots}; du={x:b-a for x,a,b in shots}; fin={x:max(l['t1'] for l in L if l['sh']==x)-st[x] for x in st}
    wl=lambda s:[(re.sub(r'[^a-z0-9\']','',w[0].lower()),l['t0']+w[1]-st[s]) for l in L if l['sh']==s for w in l['words']]
    def wd(s,p,d,k=0,after=-1):
        m=[q for w,q in wl(s) if re.search(p,w) and q>after]; return m[k] if len(m)>k else d
    def walk(s,t0,t1,kind,g,rate):
        k=0
        while (tt:=(np.pi/2+k*np.pi)/rate)<t1-t0: put(fx,S.step(kind,k),st[s]+t0+tt,g*(1 if k%2 else .85)); k+=1
    def f(x,s,at,g): put(fx,x,st[s]+at,g)
    def bed(fn,ids,g):
        for s,a,b in shots:
            if s in ids: put(fx,fade(fn(b-a+.5),.25,.45),a-.1,g)
    def tune(s,n=4,g=.16):                    # one music-box note for every number she counts; when there is no "four" the tune never ends
        for q,k in zip([q for _,q in wl(s)][:n],(880,784,659.3,523.3)): put(mus,box(k),st[s]+q,g); f(S.boom(),s,q,.07)
    def dr(a,b,root=38.9,g=.08,dark=1.6): put(mus,fade(S.drone(b-a,root,dark),.4,.7),a,g)
    end=CARD
    if E==1:
        dr(0,st['1d'],g=.085); bed(S.room,{'1a','1b','1c','1f','1g','1h','1i','1j','1k'},.035)
        f(S.boom(),'1a',.05,.2); f(S.click(),'1a',.12,.3); f(S.creak(1.5),'1a',.2,.17); tune('1b'); f(S.cloth(.4),'1b',.0,.06)
        o=wd('1c','only|three',1.2); f(S.boom(),'1c',o-.1,.3); f(breath(1.8),'1c',o+.6,.05)
        bed(birds,{'1d'},.10); c=wd('1d','^then',2.6,after=1.6)-.1; walk('1d',0,c,'street',.2,7.5); walk('1d',c,min(c+1.8,wd('1d','waiting',9)),'street',.12,7.5); w=wd('1d','waiting',5); f(S.boom(),'1d',w-.1,.3); put(mus,fade(S.drone(du['1d']-w+.6,38.9,2),.15,.4),st['1d']+w-.1,.12)
        for k,q in enumerate((523.3,659.3,784)): put(mus,box(q),st['1d']+.1+k*.55,.07)
        bed(crickets,{'1e'},.022); bed(S.wind,{'1e'},.12); walk('1e',0,du['1e'],'street',.13,6.2); dr(st['1e'],st['1h'],g=.075); f(S.boom(),'1e',fin['1e']*.62,.2)
        for k,(p,q) in enumerate((('sam',880),('ben',784),('^all',659.3))): put(mus,box(q),st['1f']+wd('1f',p,.6+k*.6),.09)
        s=wd('1g','stopped',.9); walk('1g',0,s,'wood',.32,6.5); f(S.creak(1.0),'1g',s+.05,.12); f(S.boom(),'1g',wd('1g','never',2)-.2,.2)
        dr(st['1h'],end+.5,g=.1,root=34.6); h=wd('1h','cold',1.6)-.3; f(S.cloth(.9),'1h',h-.2,.16); f(S.cloth(.4),'1h',h+.65,.12); f(S.heart(1.8,60),'1h',h+.9,.2); put(mus,box(523.3),st['1h']+wd('1h','ben',4),.09)
        put(fx,S.heart(end-st['1i'],78),st['1i'],.2); f(S.boom(),'1i',fin['1i']+.05,.36); f(breath(1.),'1i',fin['1i']+.12,.07)
        l=wd('1j','lifted',.8)-.1; f(S.cloth(1.2),'1j',l-.1,.22); f(S.click(),'1j',l+.35,.35)
        q=[x for _,x in wl('1k')]+[9]*4
        for k in range(3): f(S.click(),'1k',q[k]-.15,.16); f(S.boom(),'1k',q[k]-.02,.14+.03*k)
        f(S.buzz(max(.3,q[3]-q[2]-.9)),'1k',q[2]+.65,.035); put(fx,S.riser(1.5),st['1k']+q[3]-1.55,.11); f(S.boom(),'1k',q[3]-.05,.5); f(shriek(1.8),'1k',q[3]+.05,.07)
        for k in range(3): f(S.rattle(k+3),'1k',q[3]+.85+k*.45,.02); f(S.creak(.5),'1k',q[3]+.8+k*.45,.07)
    if E==2:
        dr(0,st['2b'],g=.1,root=34.6); put(fx,S.heart(st['2b'],78),0,.2); f(S.boom(),'2a',.02,.2); f(S.boom(),'2a',wd('2a','eight',1.6)-.1,.42); f(S.creak(.6),'2a',wd('2a','eight',1.6)+.35,.07)
        bed(birds,{'2b'},.05); bed(S.room,{'2b','2c','2d','2e','2f','2h','2i','2j','2k'},.035); bed(S.rain,{'2b','2c','2d'},.02); walk('2b',0,1.45,'wood',.22,7); bed(lambda d:S.filt(S.noise(d),200,900)*S.lfo(d,12,0,1),{'2b'},.02)
        for k,q in enumerate((659.3,523.3,440)): put(mus,box(q),st['2b']+.2+k*.6,.07)
        dr(st['2c'],st['2f'],g=.08); f(S.cloth(.5),'2c',.0,.08); p=wd('2c','push',2.6); h=wd('2c','^then',4.2); f(S.creak(.7),'2c',p-.1,.06); f(S.boom(),'2c',h-.15,.34); put(mus,fade(S.riser(1.9),.3,.1),st['2c']+h-.1,.035)
        for k in range(5): f(norm(S.beep(2100+140*(k%3),.12)*np.exp(-T(.12)*38)),'2d',.25+k*.62,.03)
        f(S.boom(),'2d',wd('2d','only',1.6)-.12,.22); walk('2e',0,du['2e'],'wood',.2,5.2); f(S.cloth(1.),'2e',.5,.07); f(S.cloth(1.),'2e',1.9,.07); f(S.creak(1.3),'2e',1.0,.07)
        dr(st['2f'],end+.5,g=.1,root=34.6); s=wd('2f','squeezed',1.9)-.1; f(S.cloth(.35),'2f',s,.2); f(S.boom(),'2f',s,.32); f(breath(1.),'2f',s+.08,.06); put(fx,S.heart(st['2h']-st['2f']-s,84),st['2f']+s,.22); f(breath(1.4),'2g',.0,.05); f(S.boom(),'2g',wd('2g','three',1.5),.18)
        n=0
        while n*1.25<du['2h']+.2: f(bell(.75),'2h',n*1.25-.05 if n else .02,.15); n+=1
        walk('2h',0,wd('2h','^the$',3,after=1.4)-.15,'wood',.12,6); f(S.boom(),'2h',wd('2h','no',4)-.1,.24)
        f(S.click(),'2i',.0,.35)
        for s in('2i','2j'): f(S.static(du[s]),s,0,.012)
        q=wd('2j','died',1.2)-.05; f(S.boom(),'2j',q,.46); put(mus,fade(S.drone(6,30,2.4),.1,1.),st['2j']+q,.16); f(S.click(),'2j',fin['2j']+.1,.25); f(S.creak(1.2),'2j',fin['2j']+.35,.16)
        a=fin['2k']+.12
        for k,o in enumerate((0,.42,.84)): f(S.buzz(.14),'2k',a+o,.12); f(S.click(),'2k',a+o,.4); f(S.boom(),'2k',a+o+.1,.26+.12*k); f(S.step('wood',k),'2k',a+o+.13,.4)
        f(shriek(1.7),'2k',a+.95,.24)
    if E==3:
        dr(0,st['3f']+.2,g=.1,root=34.6); bed(S.room,set(st),.035); walk('3a',0,wd('3a','pulled',1.6)-.5,'wood',.26,15); f(S.cloth(1.),'3a',wd('3a','pulled',1.6)-.1,.24); put(fx,S.heart(st['3e']-.2,92),0,.2)
        o=wd('3b','opened',.9); f(S.rattle(2),'3b',.18,.16); f(S.creak(.5),'3b',.2,.1); f(S.click(),'3b',o-.08,.4); f(S.creak(1.4),'3b',o,.2); f(S.boom(),'3b',o,.28)
        tune('3c',3); f(S.creak(.9),'3c',fin['3c']+.4,.1)
        n=wd('3d','^no$',1.2); f(S.boom(),'3d',n-.2,.34); f(S.cloth(.4),'3d',n-.5,.06)
        n,i=wd('3e','now',1.4),wd('3e','come',2.2); f(S.boom(),'3e',n-.1,.24); f(S.step('wood',1),'3e',i+.18,.6); f(S.boom(),'3e',i+.18,.5); f(S.creak(.8),'3e',i-.2,.14); f(shriek(1.1),'3e',fin['3e']+.12,.17); walk('3e',fin['3e']+.12,du['3e'],'wood',.4,5)
        h=wd('3f','took',1.2)-.3; f(S.cloth(.6),'3f',h-.6,.16); f(shimmer(du['3f']-h+1.2),'3f',h+.2,.07); put(mus,box(659.3),st['3f']+h+.35,.1)
        four=wd('3g','',.12); put(mus,box(523.3,3.2),st['3g']+four,.3); f(S.boom(),'3g',four,.44); f(S.cloth(.8),'3g',.0,.2); f(shimmer(du['3g']+.6),'3g',0,.06)
        A,B=st['3g'],st['3j']; q=(B-A)/4
        for k,c in enumerate(((130.8,196,261.6,329.6),(110,164.8,220,261.6),(174.6,220,261.6,349.2),(98,196,246.9,293.7))): put(mus,S.pad(q+1.2,c),A+k*q,.12)
        for k,x in enumerate((880,784,659.3,523.3,659.3,784)): put(mus,box(x),st['3h']+.2+k*du['3h']/6,.09)
        k=wd('3h','keep',5)-.25; f(shriek(1.6),'3h',k,.05); f(S.wind(du['3h']-k+.2),'3h',k,.12); f(S.boom(),'3h',k,.26)
        r=wd('3i','run',2,k=1)-.12; walk('3i',r,du['3i'],'wood',.3,16); f(S.riser(1.2),'3i',max(0,r-1.1),.06); f(S.boom(),'3i',r,.28)
        s=wd('3j','saw',1.3)-.1; bed(crickets,{'3j'},.018); walk('3j',0,s,'street',.26,14); walk('3j',s,s+1.2,'street',.22,14); f(engine(du['3j']-s+.5),'3j',max(0,s-.5),.07); f(S.boom(),'3j',s,.24); f(S.cloth(.6),'3j',s+1.3,.16); put(mus,S.pad(du['3j']-s+1.6,(130.8,196,261.6,392)),st['3j']+s,.13)
        for k,x in enumerate((523.3,659.3,784)): put(mus,box(x),st['3k']+.1+k*.8,.09)
        put(mus,S.pad(st['3m']-st['3k'],(130.8,164.8,196,261.6)),st['3k'],.07); f(S.creak(.6),'3l',.0,.05); tune('3l',g=.14)
        put(mus,S.pad(du['3m']+.5,(130.8,196,261.6,329.6)),st['3m'],.09); f(S.cloth(.5),'3m',wd('3m','grandma',1.8),.06)
        u=wd('3n','^up',1.1); put(mus,fade(S.drone(end-st['3n']-u+.6,31,2.6),.1,.4),st['3n']+u-.1,.2); f(S.boom(),'3n',u-.1,.4); put(fx,S.heart(end-st['3n']-u,66),st['3n']+u,.26)
        f(S.creak(1.2),'3o',.25,.18); put(fx,S.riser(1.9),st['3o']+.3,.16); f(shriek(1.0),'3o',1.45,.13)
    if not(E==3): put(fx,S.boom(),CARD+.05,.14)
    if E==3: put(mus,box(523.3,1.6),CARD+.25,.2)
    env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.45*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1)
    wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
    mix=np.stack([vo,vo],1)+wide(mus*duck,.011)+wide(fx*(.65+.35*duck),.004)
    if E==3:                                  # the last grin is cut off, sound and all
        i=int((CARD-.12)*SR); mix[i:int((CARD+.2)*SR)]=0
    mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.5)[:,None]; sf.write(f'{OUT}/g{E}_mix.wav',np.tanh(mix*.95),SR)
# ---------- captions
FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; f1=ImageFont.truetype(FB,66)
COL={'lily':(255,255,255),'feet':(255,255,255),'gma':(222,198,245),'gma_count':(222,198,245),'gma_wrong':(255,170,170),'gran':(255,226,160),'gran_whisper':(190,232,240)}
caps=[]
for l in L:
    w=l['tx'].split(); a=l['words']; n=len(w)
    if not n: continue
    if len(a)==n: ts=[(x[1],x[2]) for x in a]
    else: c=np.cumsum([0]+[len(x)+1 for x in w])/sum(len(x)+1 for x in w); d=l['t1']-l['t0']; ts=[(c[i]*d,c[i+1]*d) for i in range(n)]
    ph,cur=[],[]
    for i,x in enumerate(w):
        cur.append(i)
        if re.search(r'[.?!]$',x) or x.endswith(',') and len(cur)>1: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[]
    for q in ph: g+=[list(map(int,c)) for c in np.array_split(q,1 if len(q)<=6 else -(-len(q)//5))]
    for j,ix in enumerate(g):
        b=ts[ix[-1]][1]+.25 if j==len(g)-1 else min(ts[g[j+1][0]][0],ts[ix[-1]][1]+.5); caps.append((l['t0']+ts[ix[0]][0]-.04,l['t0']+b,[w[i] for i in ix],[l['t0']+ts[i][0] for i in ix],l['sp']))
caps=[(c[0],min(c[1],caps[i+1][0]) if i+1<len(caps) else c[1],*c[2:]) for i,c in enumerate(caps)]
CAPY={'1h':1440,'2g':1180,'3f':1440,'1g':1480,'2h':1480}
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
open(f'{OUT}/g{E}.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
_c={}
def cap(words,hot,sp):
    k=(tuple(words),hot,sp)
    if k not in _c:
        im=Image.new('RGBA',(W,260),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f1)>W-190: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f1))/2
            for j in row: d.text((x,20+r*84),words[j],font=f1,fill=(255,196,84) if j==hot else COL.get(sp,(190,232,240)),stroke_width=7,stroke_fill=(0,0,0,235)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
# ---------- picture
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.34*np.clip(((xx-W/2)/(W/2))**2*.5+((yy-H/2)/(H/2))**2*.6,0,1))[...,None]
rng=np.random.default_rng(E); GR=[cv2.resize(rng.standard_normal((H//2,W//2)).astype(np.float32)*1.7,(W,H))[...,None] for _ in range(8)]
cache={}
def frame(s,t):
    if s not in cache:
        if len(cache)>1: cache.pop(next(iter(cache)))
        cache[s]=[cv2.VideoCapture(f'{V3D}/{s}.mp4'),-1,None]
    c=cache[s]; k=int(round(t*FPS))
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-165,0),(0,0),9)*.5
    return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8))
SOFT={'1d','1e','1f','1h','2b','2d','2e','2f','2h','3f','3h','3j','3k'}
LOGO=Image.open(os.path.join(HERE,'../assets/storyvoid_logo_round.png')).convert('RGBA').resize((860,860),Image.LANCZOS)
def card(t):
    if LAST and t<.2: return np.zeros((H,W,3),np.uint8)
    im=Image.new('RGB',(W,H),(4,6,12)); im.paste(LOGO,((W-860)//2,430),LOGO); d=ImageDraw.Draw(im); x='THE END' if LAST else f"PART {E+1}: {story.EPISODES[E+1]['name'].upper()}"; s=50
    while d.textlength(x,ImageFont.truetype(FB,s))>W-120: s-=2
    d.text((W/2,1400),x,font=ImageFont.truetype(FB,s),fill=(240,196,116),anchor='mm'); return np.asarray(im)[...,::-1]*min(1,(t-.2*LAST)/.35)
def compose(i):
    t=i/FPS
    if t>=CARD: im=card(t-CARD).astype(np.float32)
    elif LAST and t>CARD-.12: im=np.zeros((H,W,3),np.float32)
    else:
        n=next(j for j,x in enumerate(shots) if x[1]<=t<x[2]); s,a,b=shots[n]; im=frame(s,t-a).astype(np.float32)
        if n and s in SOFT and t-a<.27: p,pa,_=shots[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+frame(p,t-pa).astype(np.float32)*(1-u)
        im*=vig
        if not LAST and CARD-t<.12: im*=(CARD-t)/.12
        for c0,c1,ws,ts,sp in caps:
            if c0<=t<c1: rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),sp); y=CAPY.get(s,1360); im[y:y+260]=im[y:y+260]*(1-al)+rgb*al
    return np.clip(im+GR[i%8],0,255).astype(np.uint8)
name=f'{OUT}/storyvoid_{story.SLUG}_part{E}.mp4'
if SEG.startswith('join'):
    n=int(SEG[5:]); open(f'{OUT}/g{E}_seg.txt','w').write(''.join(f"file 'g{E}_seg{k}.mp4'\n" for k in range(n)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{OUT}/g{E}_seg.txt','-i',f'{OUT}/g{E}_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name],check=True); print('wrote',name); sys.exit()
k,n=map(int,SEG.split('/')); F=int(DUR*FPS)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'{OUT}/g{E}_seg{k}.mp4'],stdin=subprocess.PIPE)
for i in range(F*k//n,F*(k+1)//n): ff.stdin.write(compose(i).tobytes())
ff.stdin.close(); ff.wait()
