"""Voice timing -> timeline for the human 3D shots -> music, effects, captions, final cut.
usage: WORK=dir python edit.py timeline | mix | video | sheet      (vo/ in WORK, rendered shots in WORK/h3d)"""
import sys,os,json,re,subprocess,numpy as np,cv2,soundfile as sf
H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/../production']
import story,sound as S
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.signal import resample_poly
os.chdir(os.environ['WORK']); os.makedirs('out',exist_ok=True); MODE=sys.argv[1]; W,H,FPS,SR=1080,1920,30,S.SR
t=.1; L=[]                                              # the first word comes at once
for i,(tx,pa,sh,e) in enumerate(story.LINES):
    a,sr=sf.read(f'vo/{i:02d}.wav'); a=resample_poly(a,SR//1000,sr//1000)
    L.append(dict(tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=json.load(open(f'vo/{i:02d}.json')),e=e)); t+=len(a)/SR+pa
CARD=t+.9; DUR=CARD+2.2; N=int(DUR*SR)
cut=[0]+[l['t0']-.05 for l in L[1:]]+[CARD]; SH=[(l['sh'],cut[i],cut[i+1]) for i,l in enumerate(L)]; st={s:a for s,a,b in SH}; en={s:b for s,a,b in SH}; ln={l['sh']:l for l in L}
def wd(s,pat,d=0,n=0):                                   # when a word is said, in film time
    m=[w for w in ln[s]['words'] if re.search(pat,w[0].lower())]; return ln[s]['t0']+(m[n][1] if len(m)>n else d)
if MODE=='timeline':
    T=[dict(id=s,dur=round(b-a,3),words=[[w[0].strip(),round(ln[s]['t0']+w[1]-a,2),round(ln[s]['t0']+w[2]-a,2)] for w in ln[s]['words']],end=round(ln[s]['t1']-a,2)) for s,a,b in SH]
    json.dump(dict(shots=T),open('timeline.json','w')); print(f'{DUR:.1f}s',[(x['id'],x['dur']) for x in T]); sys.exit()
turn=wd('secret','until',0)-.05; again=st['door']; lost=wd('mom','but',0)-.1
# ---------- sound
if MODE=='mix':
    vo,mus,fx=np.zeros(N),np.zeros(N),np.zeros(N)
    def put(b,x,at,g=1.):
        i=int(max(0,at)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9); n_=lambda k:440*2**((k-69)/12)
    for l in L: x=S.filt(l['a'],80); x=x+.35*S.filt(x,2600,9000); put(vo,x*(.13 if l['e']>.6 else .122)/rms(x),l['t0'])
    # ---- the fun half: 124 bpm, four on the floor, off-beat bass, bright stabs
    q=60/124; sw=lambda f,d:sum(np.sin(2*np.pi*f*k*S.T(d))/k for k in range(1,12))
    kick=S.norm(S.fade(np.sin(2*np.pi*(48*S.T(.28)+90*(1-np.exp(-S.T(.28)*34))/34))*np.exp(-S.T(.28)*10),.001,.05)); hat=S.norm(S.fade(S.filt(S.noise(.07),7500)*np.exp(-S.T(.07)*62),.001,.01))
    clap=S.norm(S.filt(S.noise(.2),1100,6500)*(np.exp(-S.T(.2)*26)+.7*np.exp(-np.abs(S.T(.2)-.012)*300)))
    bass={k:S.norm(S.fade(S.filt(sw(n_(k),q*.52),None,520),.004,.04)) for k in range(28,52)}
    stab={k:S.norm(S.fade(S.filt(sw(n_(k),.3)+sw(n_(k)*1.006,.3),260,4200)*np.exp(-S.T(.3)*11),.002,.05)) for k in range(55,90)}
    pluck={k:S.piano(n_(k),.9,.9) for k in range(60,98)}
    CH=[(33,(64,69,72)),(29,(65,69,72)),(36,(64,67,72)),(31,(62,67,71))]; PAT=[0,3,6,8,11,14]; MEL=[76,79,81,79,76,72,74,76]
    def groove(a,b,full=1.,drop=False):
        m=np.zeros(N); nb=int(np.ceil((b-a)/(4*q)))
        for k in range(nb):
            r,c=CH[k%4]; t0=a+k*4*q
            for i in range(4):
                put(m,kick,t0+i*q,.21); put(m,hat,t0+(i+.5)*q,.035); put(m,hat,t0+(i+.25)*q,.012); put(m,hat,t0+(i+.75)*q,.014)
                for z in(.5,.75): put(m,bass[r+(12 if z==.75 and i==3 else 0)],t0+(i+z)*q,.095)
                if i%2: put(m,clap,t0+i*q,.07)
            for p in PAT:
                for x in c: put(m,stab[x],t0+p*q/4,.03*full)
            if k%2 or k>5:
                for i in range(8): put(m,pluck[MEL[(i+k)%8]],t0+i*q/2,.03*full)
        i=int(b*SR); m[i:]=0; n=int(.05*SR); m[max(0,i-n):i]*=np.linspace(1,0,n)[:i-max(0,i-n)]; return m
    mus+=1.25*groove(.0,turn)                                 # the music simply stops at "until"
    # ---- alone: few notes, long gaps; hope returns on the way home, then goes out
    def alone(a,b):
        put(mus,S.fade(S.drone(b-a+.8,36.7,.6),1.,.8),a,.045); seq=[(69,0),(65,1),(64,2),(60,3.4),(62,4.8),(57,6.2)]; x=a+.7; e=0
        while x<b-.6:
            for m,o in seq:
                if x+o*.9<b: put(mus,S.piano(n_(m),3.4,.7),x+o*.9,.12)
            x+=6.9; e+=1
            if x<b: put(mus,S.pad(min(6.2,b-x+1),[n_(k) for k in((45,52,60),(41,48,57))[e%2]],650),x-6.6,.055)
    alone(turn+.35,again-.2)
    m=np.zeros(N); x=again; k=0
    while x<lost:
        for i in range(8):
            if x+i*q/2<lost: put(m,pluck[(72,76,79,84,79,76,74,79)[i]],x+i*q/2,.055)
        for i in range(4):
            if x+i*q<lost: put(m,kick,x+i*q,.10)
        put(m,S.pad(min(4*q+.4,lost-x+.05),[n_(z) for z in((48,60,64),(53,60,65))[k%2]],1500),x,.07); x+=4*q; k+=1
    m[int(lost*SR):]=0; mus+=m; alone(lost+.3,CARD-.4)
    for k,mm in enumerate((69,72,76,81)): put(mus,S.piano(n_(mm),4.,.7),L[-1]['t1']+.3+k*.5,.12)
    # ---- a whoosh into every shot of the fun half, a pop for every card
    wh=S.norm(S.fade(S.filt(S.noise(.34),500,5200)*np.sin(np.pi*S.T(.34)/.34)**3,.02,.05)); pop=S.norm(S.fade(np.sin(2*np.pi*np.cumsum(300+900*np.exp(-S.T(.12)*40))/SR)*np.exp(-S.T(.12)*30),.001,.02))
    for s,a,b in SH:
        if a>0 and (a<turn-.5 or s in('door','family')): put(fx,wh,a-.2,.12)
    for s,p,d in(('snap','invis',1.2),('mirror','nobody',1.3),('dance','one',2),('any','anywhere',.9),('museum','all',1.6),('plane','no',1.1),('stage','stage',2.3),('rain','secret',1.7),('roof','best',.6),('office','hear',.6),('door','surprise',1.4)): put(fx,pop,wd(s,p,d)+.02,.17)
    def bed(f,s,g): a=st[s]; d=en[s]-a+.2; put(fx,S.fade(f(d),.1,.2),a-.05,g)
    def walk(s,a,b,kind,g,every=.38):
        for k,z in enumerate(np.arange(a,b,every)): put(fx,S.step(kind,k),st[s]+z,g)
    g=wd('snap','invis',1.2)-.1; put(fx,S.riser(.8),g-.75,.10); put(fx,S.boom(),g,.24)
    for k,mm in enumerate((84,88,91,96,100)): put(fx,S.piano(n_(mm),1.4,.7),g+.03+k*.05,.10)
    bed(S.city,'snap',.05); bed(S.city,'dance',.07); x=np.sin(2*np.pi*415*S.T(.5))+np.sin(2*np.pi*520*S.T(.5)); put(fx,S.fade(S.norm(x),.01,.05),st['dance']+1.2,.03); put(fx,S.drip(1),st['mirror']+.5,.07); put(fx,S.drip(2),st['mirror']+1.3,.06)
    put(fx,S.beep(660,.35),st['plane']+.15,.045); put(fx,S.beep(528,.5),st['plane']+.45,.045); bed(lambda d:S.filt(S.noise(d),60,420)/3,'plane',.05)
    def cheer(s,g,a=0):
        d=en[s]-st[s]-a+.4; c=S.filt(S.noise(d),500,3800)*S.lfo(d,9,.6,1); put(fx,S.fade(S.norm(c),.2,.6),st[s]+a,g)
        for v in(196,247,330): y=S.filt((np.cumsum(v*(1+.05*S.lfo(d,3,-1,1)))/SR%1)-.5,400,2600)*S.lfo(d,5,.2,1); put(fx,S.fade(S.norm(y),.25,.6),st[s]+a,g*.35)
    cheer('stage',.085); bed(S.rain,'rain',.06); put(fx,S.cloth(.4),st['rain']+.6,.15)
    for k,mm in enumerate((84,88,91)): put(fx,S.piano(n_(mm),1.6,.6),wd('rain','secret',1.7)+k*.12,.08)
    bed(S.wind,'roof',.08)
    def murmur(s,g,lp=1100):                              # people talking, no words
        d=en[s]-st[s]; z=np.zeros(int(d*SR))
        for v in(118,165,205): p=np.cumsum(v*(1+.12*S.lfo(d,3,-1,1)))/SR; y=((p%1)-.5)*np.clip(S.lfo(d,4.5,-.7,1),0,1); z+=S.filt(y,250,lp)[:len(z)]
        put(fx,S.fade(S.verb(S.norm(z),1.,.3)[:len(z)],.1,.2),st[s],g)
    murmur('office',.05); murmur('secret',.02,700); put(fx,S.boom(),turn,.34); put(fx,S.heart(2.2,66),turn+.3,.16)
    p=wd('phone','phone',1.4)-.12
    for k,z in enumerate(np.arange(st['phone'],p,.17)): put(fx,S.click(),z,.06+.03*(k%2))
    put(fx,S.click(),p,.16); bed(S.room,'phone',.04)
    bed(S.city,'crowd',.05); walk('crowd',.1,en['crowd']-st['crowd'],'street',.05,.27)
    z=wd('door','surprise',1.4)-.12-st['door']; walk('door',0,z,'street',.13,.33); murmur('family',.04); bed(S.room,'mom',.03); put(fx,S.boom(),wd('mom','straight|past',1.6)+.3,.2)
    bed(S.wind,'world',.05); bed(S.city,'ask',.03); bed(S.city,'gone',.035); z=wd('gone','ever',1.9)-.2; put(fx,S.fade(S.riser(1.3)[::-1],.02,.5),z,.08); put(fx,S.boom(),CARD,.28)
    env=np.convolve(np.abs(vo)[::480],np.ones(24)/24,'same'); duck=1-.46*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1)
    wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1); mix=np.stack([vo,vo],1)+wide(mus*duck,.009)+wide(fx*(.6+.4*duck),.004)
    mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.6)[:,None]; sf.write('out/mix.wav',np.tanh(mix*.95),SR)
    g=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); print('levels dB: voice',g(vo),'music',g(mus*duck),'effects',g(fx)); sys.exit()
# ---------- captions: at the top, word by word; said words turn thin, the key word gets a frame
FD='/usr/share/fonts/opentype/inter/'; SZ=66; fS=ImageFont.truetype(H_+'/../assets/fonts/BebasNeue-Regular.ttf',SZ); caps=[]
for l in L:
    w=l['tx'].split(); a=l['words']; n=len(w)
    if len(a)==n: ts=[(x[1],x[2]) for x in a]
    else: c=np.cumsum([0]+[len(x)+1 for x in w])/sum(len(x)+1 for x in w); d=l['t1']-l['t0']; ts=[(c[i]*d,c[i+1]*d) for i in range(n)]
    ph,cur=[],[]
    for i,x in enumerate(w):
        cur.append(i)
        if re.search(r'[.?!]$',x) or x.endswith(',') and len(cur)>1: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[]
    for q in ph: k=1 if len(q)<=6 else -(-len(q)//5); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    for j,ix in enumerate(g):
        b=ts[ix[-1]][1]+.4 if j==len(g)-1 else ts[g[j+1][0]][0]; caps.append([l['t0']+ts[ix[0]][0]-.05,l['t0']+b,[w[i] for i in ix]])
for a,b in zip(caps,caps[1:]): a[1]=min(a[1],b[0])
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
open('out/invisible.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
_c={}; CY,CH=1540,150                                     # subtitles: one small white line low in the frame, black shadow behind
def cap(tx):
    if tx not in _c:
        im=Image.new('L',(W,CH)); sh=Image.new('L',(W,CH)); ImageDraw.Draw(im).text((W/2,CH/2),tx,font=fS,fill=255,anchor='mm'); ImageDraw.Draw(sh).text((W/2+2,CH/2+4),tx,font=fS,fill=255,anchor='mm',stroke_width=5,stroke_fill=255)
        a=np.asarray(im).astype(np.float32)[...,None]/255; g=lambda r,k:np.minimum(1,np.asarray(sh.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[...,None]/255*k)
        _c[tx]=(a*255,(1-a)*(1-.85*g(4,1.2))*(1-.5*g(14,1.3)))
    return _c[tx]
# ---------- picture
cache={}
def clip(s,t):
    if s not in cache:
        if len(cache)>2: cache.pop(next(iter(cache)))
        cache[s]=[cv2.VideoCapture(f'h3d/{s}.mp4'),-1,None]
    c=cache[s]; k=max(0,int(round(t*FPS)))
    if k<c[1]: c[0].set(cv2.CAP_PROP_POS_FRAMES,0); c[1]=-1
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.GaussianBlur(np.maximum(cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32)-178,0),(0,0),11)*.62; return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8))
SOFT={'phone','crowd','world','ask','gone'}              # a change of time melts in; the rest are hard cuts with a punch
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.22*np.clip(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.66))**2-.2,0,1))[...,None]
def punch(f,u):                                          # lands from a fast zoom, blurred along the move
    z=1+.20*(1-u)**2; o=None
    for k in range(4): M=cv2.getRotationMatrix2D((W/2,H/2),0,z*(1+.035*k*(1-u))); g=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REFLECT).astype(np.float32); o=g if o is None else o+g
    return o/4
LOGO=Image.open(H_+'/../assets/storyvoid_logo_round.png').convert('RGBA').resize((760,760),Image.LANCZOS)
im=Image.new('RGB',(W,H),(9,6,26)); d=ImageDraw.Draw(im); im.paste(LOGO,((W-760)//2,380),LOGO); d.text((W/2,1270),'WOULD YOU?',font=ImageFont.truetype(FD+'Inter-Black.otf',116),fill=(255,255,255),anchor='mm'); d.text((W/2,1390),'Tell me in the comments',font=ImageFont.truetype(FD+'Inter-Bold.otf',48),fill=(127,227,255),anchor='mm'); CI=np.asarray(im)[...,::-1].astype(np.float32)
def compose(i):
    t=i/FPS
    if t>=CARD: return (CI*min(1,(t-CARD)/.3)).astype(np.uint8)
    n=next(j for j,x in enumerate(SH) if x[1]<=t<x[2]); s,a,b=SH[n]; im=clip(s,t-a); u=(t-a)/.2
    if s not in SOFT and n and u<1: im=punch(im,u)
    im=im.astype(np.float32)
    if n and s in SOFT and t-a<.27: p,pa,_=SH[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+clip(p,t-pa).astype(np.float32)*(1-u)
    m=im.mean(2,keepdims=True); k=1.10 if t<turn or again<=t<lost else .86; im=np.clip(m+(im-m)*k,0,255)*vig   # fuller colour while it is fun
    if CARD-t<.35: im*=(CARD-t)/.35
    for c0,c1,ws in caps:
        if c0<=t<c1: rgb,inv=cap(' '.join(ws)); im[CY:CY+CH]=im[CY:CY+CH]*inv+rgb
    return np.clip(im,0,255).astype(np.uint8)
OUT='out/what_if_you_could_become_invisible.mp4'; F=int(DUR*FPS)
if MODE=='sheet':
    T=[a+(b-a)*u for s,a,b in SH for u in(.25,.8)]+[CARD+1]; I=[cv2.resize(compose(int(t*FPS)),(360,640),interpolation=cv2.INTER_AREA) for t in T]; I+=[np.zeros_like(I[0])]*(-len(I)%7)
    for k in range(0,len(I),14): cv2.imwrite(f'out/sheet{k//14}.jpg',np.vstack([np.hstack(I[r:r+7]) for r in range(k,min(k+14,len(I)),7)]))
elif MODE=='video':                                      # four slices at once, then joined with the sound
    if len(sys.argv)>2:
        k=int(sys.argv[2]); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'out/seg{k}.mp4'],stdin=subprocess.PIPE)
        for i in range(F*k//4,F*(k+1)//4): ff.stdin.write(compose(i).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}; P=[subprocess.Popen([sys.executable,__file__,'video',str(k)],env=env) for k in range(4)]; assert not any([p.wait() for p in P])
    open('out/seg.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(4)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i','out/seg.txt','-i','out/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],check=True); print('wrote',OUT,f'{DUR:.1f}s')
