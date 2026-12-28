"""Cut the story: voice timing -> rendered 3D shots, true backwards footage, captions, score and synced effects -> MP4.
WORK=dir python edit.py timeline | mix | SEG k/n | join n | still T FILE      (WORK holds vo/ and r3d/)"""
import sys,os,json,re,subprocess,numpy as np,cv2,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,f'{HERE}/../../production']
import sound as S
from story import BEATS
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import resample_poly,resample
MODE=sys.argv[1]; WK=os.environ['WORK']; SR=S.SR; W,H,FPS=1080,1920,30; PRE=.12
# ---------- timeline
B=[];t=0
for s,tx,pa in BEATS:
    if s=='R': B.append(dict(id='R',src=tx,t0=t,dur=pa)); t+=pa; continue
    if s=='BLACK': B.append(dict(id=s,t0=t,dur=pa)); t+=pa; continue
    a=None; w=[]; d=0
    if tx: a,sr=sf.read(f'{WK}/vo/{s}.wav'); d=len(a)/sr; a=resample_poly(a,2,1); w=[[x,b+PRE,c+PRE] for x,b,c in json.load(open(f'{WK}/vo/{s}.json'))]
    dur=round((PRE if tx else 0)+d+pa,3); B.append(dict(id=s,t0=t,dur=dur,a=a,words=w,end=round((PRE if tx else 0)+d,2),tx=tx)); t+=dur
CARD=t+.45; DUR=CARD+2.2; ST={b['id']:b for b in B if b['id'] not in('R','BLACK')}; RW=[b for b in B if b['id']=='R']; BK=[b for b in B if b['id']=='BLACK'][0]
if MODE=='timeline':
    json.dump(dict(shots=[dict(id=b['id'],dur=b['dur'],voice=[0],words=[[x,round(p,2),round(q,2)] for x,p,q in b['words']],end=b['end']) for b in ST.values()]),open(f'{WK}/tl.json','w')); print(f'{DUR:.1f}s'); sys.exit()
def wd(s,pat,k=0,off=0):       # film time a word is spoken
    m=[x for x in ST[s]['words'] if re.search(pat,x[0].lower())]; return ST[s]['t0']+m[k][1]+off
at=lambda s,x=0:ST[s]['t0']+x
fin=lambda s:ST[s]['t0']+ST[s]['dur']
# small rewinds inside a shot: (start, seconds); the scenes undo themselves at the same moment
hb,hc,hu=wd('h','joke',off=-.42),wd('h','little',off=-.18),wd('u','then',off=-.12)
MINI=[(hu,.75),(wd('h','burnt',off=-.12)+.82,.3),(hb+.7,.27),(hc+.8,.3),(wd('p','them',off=-.22),.24)]
# ---------- sound
def mix():
    N=int(DUR*SR); vo,mus,fx=np.zeros(N),np.zeros(N),np.zeros(N); T=S.T; rng=np.random.default_rng(4)
    def put(b,x,t,g=1.):
        i=int(max(0,t)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
    for b in ST.values():
        if b['a'] is not None: x=S.filt(b['a'],70); put(vo,x*.135/rms(x),b['t0']+PRE)
    # instruments
    pn={}
    def pluck(f,t,g):
        if f not in pn: u=T(1.1); pn[f]=S.verb(S.fade(sum(np.sin(2*np.pi*f*k*u)*np.exp(-u*(4.5+2.2*k))/k**1.3 for k in(1,2,3,4)),.002,.1),1.6,.3)
        put(mus,pn[f],t,g)
    pp={}
    def piano(f,t,g):
        if f not in pp: pp[f]=S.piano(f,3.6,.5)
        put(mus,pp[f],t,g)
    u=T(.28); kick=np.sin(2*np.pi*(48*u+70*(1-np.exp(-u*32))/32))*np.exp(-u*14); hat=S.filt(rng.standard_normal(int(.06*SR)),7000)*np.exp(-T(.06)*70); clap=S.verb(S.filt(rng.standard_normal(int(.16*SR)),900,5000)*np.exp(-T(.16)*30),.8,.3)
    tick=S.norm(S.filt(rng.standard_normal(int(.05*SR)),2500,9000)*np.exp(-T(.05)*160)+.5*np.sin(2*np.pi*2300*T(.05))*np.exp(-T(.05)*120))
    def ticks(a,b,g,step=.5):
        for k,x in enumerate(np.arange(a,b,step)): put(fx,tick,x,g*(1 if k%2 else .7))
    n=lambda m:440*2**((m-69)/12); CH=[(48,60,64,67,72),(43,59,62,67,74),(45,60,64,69,72),(41,60,65,69,72)]   # C G Am F
    def groove(a,b,lv,minor=False,end=True):    # lv 1 plucks, 2 adds beat, 3 full
        q=.25; k=0
        while a+k*q<b-.02:
            x=a+k*q; bar=k//8; c=CH[bar%4] if not minor else [(45,57,60,64,69),(41,57,60,65,69),(38,57,62,65,69),(40,56,59,64,68)][bar%4]
            if k%8==0: L=min(2.3,b-x+.3); L>.5 and put(mus,S.pad(L,[n(c[0]),n(c[1]),n(c[2]),n(c[3])],2000 if lv>2 else 1300),x,.055+.018*lv)
            pluck(n(c[1:][[0,2,1,3,2,1,3,2][k%8]]+(12 if lv>2 and k%2 else 0)),x,.085)
            if k%4==0: z=T(.45); put(mus,np.sin(2*np.pi*n(c[0]-12 if c[0]>45 else c[0])*z)*np.exp(-z*5),x,.17)
            if lv>1: k%4==0 and put(mus,kick,x,.26); k%2==1 and put(mus,hat,x,.035); k%8==4 and put(mus,clap,x,.075)
            k+=1
    # --- first half: the gift
    put(mus,S.fade(S.pad(at('b')+.3,[n(48),n(55),n(64),n(67)],1500),.05,.4),0,.09); rw=wd('a','rewind'); ticks(0,rw,.10,.25); put(fx,S.riser(max(.6,rw)),0,.10); put(fx,S.boom(),rw-.05,.34)
    groove(at('b'),wd('b','all',off=-.05),1); ticks(at('c'),at('c',ST['c']['end']),.14)
    g0=at('d')+.85; groove(g0,at('f'),2); groove(at('f'),at('g'),2); groove(at('g'),hu,3); groove(hu+.8,at('w'),3); groove(at('w'),at('h'),3); groove(at('h'),at('i'),2)
    groove(at('i'),at('j'),1,True); ticks(at('i'),fin('i'),.09,.25); groove(at('j'),at('k')+.2,3)
    for k,m in enumerate((72,76,79,84,83,79)): piano(n(m),at('w')+.3+k*.5,.17)
    # --- the turn: everything stops with the brakes
    br=wd('k','brakes',off=-.1); put(mus,S.fade(S.drone(fin('l')-br,36.7,1.8),.02,.05),br,.17); put(fx,S.heart(fin('l')-br,96),br,.24)
    def engine(d,f=46): z=T(d); return S.norm(S.filt(np.tanh(3*np.sin(2*np.pi*np.cumsum(f*(1+.35*z/d))/SR))+.6*rng.standard_normal(len(z)),40,420))
    def screech(d): z=T(d); q=2*np.pi*np.cumsum(1750-420*z/d+30*np.sin(2*np.pi*23*z))/SR; return S.norm(S.fade(S.verb((np.sin(q)+.6*np.sin(1.51*q)+.35*np.sin(2.02*q))*S.lfo(d,30,.5,1)+.5*S.filt(rng.standard_normal(len(z)),1500,5000),1.2,.25)[:len(z)],.03,.12))
    def horn(d): z=T(d); return S.norm(S.fade(S.verb(S.filt(sum(2*((f*z)%1)-1 for f in(233,294,349)),150,2200),1.5,.25)[:len(z)],.02,.06))
    put(fx,screech(1.0),br+.02,.12); d=ST['l']['dur']; ramp=np.linspace(.25,1,int(d*SR))**2; put(fx,engine(d)[:len(ramp)]*ramp,at('l'),.32); r=wd('l','red',off=-.12); put(fx,horn(fin('l')-r-.03),r+.05,.13); put(fx,screech(max(.4,fin('l')-r-.35)),r+.33,.15)
    x0=at('x'); put(fx,S.fade(S.wind(ST['x']['dur']),.4,.2),x0,.10); [piano(n(m),x0+.25+k*.62,.24) for k,m in enumerate((76,72,69))]
    m0,n0=at('m'),at('n'); f=wd('m','faster'); D=fin('n')-m0
    for k,x in enumerate(np.arange(m0,f+.35,.21)): put(mus,kick,x,.26); pluck(n([45,52,57,60][k%4]),x,.09)
    put(mus,S.fade(S.drone(D,36.7,1.4),.1,.03),m0,.11); put(fx,S.cloth(.4),f-.45,.28); eg=engine(1.8,52)*np.hanning(int(1.8*SR)); put(fx,eg,f-.95,.42); put(fx,horn(.7),f-.75,.12); z=f+.5; [piano(n(m),z+k*.2,.17) for k,m in enumerate((72,76,79))]
    dn=ST['n']['dur']; ramp=np.linspace(.15,1,int(dn*SR))**2; put(fx,engine(dn,50)[:len(ramp)]*ramp,n0,.46); g=wd('n','^go'); put(fx,screech(max(.4,fin('n')-g+.1)),g-.1,.17); put(fx,S.riser(dn),n0,.09); put(fx,S.heart(dn,120),n0,.2)
    c=BK['t0']; put(fx,S.boom(),c,.5); [put(fx,S.click(),c+.12+k*.075+rng.uniform(0,.05),.2-.02*k) for k in range(7)]; put(fx,S.fade(S.filt(rng.standard_normal(int(.5*SR)),200,2500)*np.exp(-T(.5)*9),.002,.1),c,.12)
    # --- second half: the price
    o0,p0,q0,s0=at('o'),at('p'),at('q'),at('s')
    def siren(d): z=T(d); f=np.where((z*1.1)%1<.5,622,466).astype(float); f=np.convolve(f,np.ones(900)/900,'same'); return S.fade(S.filt(np.sin(2*np.pi*np.cumsum(f)/SR),200,1200),.5,.8)
    put(fx,siren(q0-o0),o0,.022); put(mus,S.fade(S.pad(p0-o0+.4,[n(45),n(52),n(60),n(64)],800),.3,.4),o0,.11); put(mus,S.fade(S.pad(q0-p0+.3,[n(41),n(53),n(60),n(65)],800),.3,.4),p0,.11); put(mus,S.fade(S.pad(s0-q0+.3,[n(38),n(50),n(57),n(65)],700),.3,.5),q0,.10)
    for k,m in enumerate((72,76,79,76,72,71,69,67,69,64,65,69,72,69,65,64,62,57)): piano(n(m-(0 if k<6 else 0)),o0+.35+k*.72,.17) if o0+.35+k*.72<s0-.3 else 0       # the bright tune, slowed down
    bed=lambda f,a,b,g:put(fx,S.fade(f(b-a),.2,.3),a,g); bed(S.city,at('f'),fin('f'),.07); bed(S.city,at('v'),fin('v'),.07); bed(S.city,at('j'),br,.10); bed(S.rain,q0,s0,.045); bed(S.rain,hc,hc+.95,.10); bed(S.room,at('b'),fin('b'),.02)
    # hits that belong to a move on screen
    tr=wd('b','bad')+.15; hit=max(tr+.95,wd('b','^all')); [put(fx,S.step('wood',k),at('b')+.15+k*.5,.18) for k in range(int((tr-at('b'))/.5))]; put(fx,S.knock(),tr-.02,.3); put(fx,S.cloth(.6),tr+.05,.2); z=T(.55); spl=S.norm(S.filt(rng.standard_normal(len(z)),500,6000)*np.exp(-z*10)+.6*S.filt(rng.standard_normal(len(z)),200,900)*np.exp(-((z-.08)/.05)**2)); put(fx,spl,hit,.36); [put(fx,S.drip(k),hit+.45+k*.21,.08) for k in range(5)]
    pr=at('c',ST['c']['end']+.12); put(fx,S.click(),pr-.02,.45); put(fx,S.beep(1320,.5),pr,.05); put(fx,S.boom(),pr+.03,.26)
    [put(fx,S.beep(1200,.09),at('d')+.05+k*.14,.05) for k in range(5)]; put(fx,S.cloth(.5),at('d')+.8,.2)
    z=T(.35); wh=lambda d=.35:S.norm(S.filt(rng.standard_normal(int(d*SR)),500,3500)*np.sin(np.pi*T(d)/d)**2); hop=wd('e','and')+.1; put(fx,wh(),hop+.05,.2); put(fx,wh(.5),hop+.6,.18); [put(fx,S.beep(f,.22),wd('e','drop')+k*.07,.05) for k,f in enumerate((1047,1319,1568))]
    st,ch=wd('f','stop'),wd('f','car')+.12; put(fx,S.step('street',1),st,.3); e2=engine(1.7,70)*np.exp(-((T(1.7)-.85)/.3)**2); put(fx,e2,ch-.85,.62); put(fx,wh(.7),ch-.3,.3); put(fx,horn(.55),ch-.45,.07)
    def cheer(d): return S.norm(S.fade(S.filt(rng.standard_normal(int(d*SR)),500,2600)*S.lfo(d,11,.5,1)+.35*sum(np.sin(2*np.pi*np.cumsum(f*(1+.12*np.sin(2*np.pi*1.1*T(d)+f)))/SR) for f in(410,530,620,760)),.08,.6))
    j=wd('g','dream'); put(fx,S.boom(),j-.02,.2); put(fx,cheer(fin('g')-j),j,.11); [put(fx,S.beep(f,.3),j+k*.08,.05) for k,f in enumerate((784,988,1175,1568))]
    ca=max(wd('v','cat',off=.02)+.35,wd('v','before')+.28); z=T(.6); f0=620+320*np.sin(np.pi*z/.6)-120*z/.6; meow=S.fade(S.filt(sum(np.sin(2*np.pi*k*np.cumsum(f0)/SR)/k for k in(1,2,3,4)),500,3200),.05,.15); put(fx,meow,at('v')+.35,.06); put(fx,S.riser(max(.5,ca-at('v'))),at('v'),.08); put(fx,S.cloth(.35),ca-.04,.4); put(fx,S.boom(),ca,.18); put(fx,cheer(fin('v')-ca),ca+.05,.12); put(fx,S.fade(meow[::1]*.8,.05,.1),fin('v')-.85,.035)
    un=wd('w','unstoppable',off=-.1); put(fx,S.riser(un-at('w')),at('w'),.12); put(fx,S.boom(),un+.05,.36); put(fx,wh(.8),un-.1,.16)
    a=wd('h','burnt',off=-.12); put(fx,S.click(),a-.06,.4); put(fx,S.beep(2093,.45),a-.04,.08); put(fx,cheer(.5),hb+.85,.07); [put(fx,S.drip(k+3),hb+.35+k*.16,.09) for k in range(2)]
    put(fx,S.knock(),wd('i','forty',off=.02),.22); put(fx,S.paper(.5),at('i')+.2,.12); put(fx,S.cloth(.4),wd('j','free')+.65,.12); put(fx,S.boom(),br+.05,.3)
    [put(fx,S.boom(),x,.26) for x in(wd('p','someone')-.1,wd('p','someone',1)-.08,wd('p','someone',1)+.47)]
    put(mus,S.fade(S.drone(CARD-.45-s0,36.7,1.5),.4,.03),s0,.11); ticks(s0,CARD-.6,.17); put(fx,S.heart(CARD-.45-s0,64),s0,.17); put(fx,S.click(),CARD-.47,.6); put(fx,S.boom(),CARD+.02,.16); piano(n(60),CARD+.05,.22); piano(n(67),CARD+.35,.16); piano(n(76),CARD+.65,.16)
    # rewinds: the sound of that stretch, really played backwards
    base=vo*.5+fx+mus*.6
    for b in RW:
        seg=np.concatenate([base[int(at(i)*SR):int(fin(i)*SR)] for i in reversed(b['src'])]); m=int(b['dur']*SR); y=S.filt(resample(seg,m)[::-1] if len(b['src'])==1 else np.concatenate([resample(base[int(at(i)*SR):int(fin(i)*SR)],max(8,int(m*ST[i]['dur']/sum(ST[q]['dur'] for q in b['src']))))[::-1] for i in b['src']]),200,6000)
        put(fx,S.fade(S.norm(y),.02,.08),b['t0'],.6); z=T(b['dur']); put(fx,S.fade(S.filt(np.sin(2*np.pi*np.cumsum(500+1500*(z/b['dur'])**2)/SR)*(.5+.5*np.sign(np.sin(2*np.pi*22*z))),300,5000),.03,.05),b['t0'],.06); put(fx,S.boom(),b['t0']+b['dur']-.03,.25)
    for a,d in MINI: z=T(d); put(fx,S.fade(S.norm(S.filt(rng.standard_normal(len(z)),800,6000)*(z/d)+np.sin(2*np.pi*np.cumsum(600+1800*(z/d)**2)/SR)*.7),.02,.03),a,.12)
    # silence is a sound too
    q=np.ones(N)
    def hush(a,b,v,r=.03): i,k,e=int(a*SR),int(b*SR),int(r*SR); q[i:k]*=v; q[i-e:i]*=np.linspace(1,v,e)
    hush(at('k')+.28,br,.0,.2) if br-at('k')>.5 else None
    env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.5*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1)
    wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1); y=np.stack([vo,vo],1)+wide(mus*q*duck*1.75,.011)+wide(fx*(.6+.4*duck),.004); y*=np.minimum(1,(DUR-np.arange(N)/SR)/.6)[:,None]; sf.write(f'{WK}/mix.wav',np.tanh(y*.95),SR)
if MODE=='mix': mix(); sys.exit()
# ---------- captions
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s); f1=F('ExtraBold',68); caps=[]
for b in ST.values():
    w=b['words']; ph=[];cur=[]
    for i,x in enumerate(w):
        cur.append(i)
        if re.search(r'[.?!,]$',x[0]) and (len(cur)>1 or not x[0].endswith(',')): ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[list(map(int,c)) for q in ph for c in np.array_split(q,1 if len(q)<=5 else -(-len(q)//4))]
    for j,ix in enumerate(g): e=w[g[j+1][0]][1]-.04 if j+1<len(g) else w[ix[-1]][2]+.35; caps.append((b['t0']+w[ix[0]][1]-.04,b['t0']+min(e,b['dur']),[w[i][0] for i in ix],[b['t0']+w[i][1] for i in ix],b['id']))
CY={'c':1500,'s':1500,'d':lambda u:1330 if u>.85 else 1560,'h':1380,'n':lambda u:1330 if u<1 else 1560,'o':1560,'p':1500,'u':1450,'l':1560,'g':1500,'v':1520,'w':1440,'q':lambda u:1500}
_c={}
def cap(words,hot):
    k=(tuple(words),hot)
    if k not in _c:
        im=Image.new('RGBA',(W,260),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f1)>W-190: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f1))/2
            for j in row: d.text((x,20+r*86),words[j],font=f1,fill=(255,196,84) if j==hot else (255,255,255),stroke_width=7,stroke_fill=(0,0,0,235)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
def srt(x): return f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
# ---------- picture
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.26*np.clip(((xx-W/2)/(W/2))**2*.5+((yy-H/2)/(H/2))**2*.6,0,1))[...,None]
rng=np.random.default_rng(1); GR=[cv2.resize(rng.standard_normal((H//2,W//2)).astype(np.float32)*3,(W,H))[...,None] for _ in range(6)]; cache={}
def bloom(f): g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-185,0),(0,0),9)*.45; return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8))
def clip(s,t):
    if s not in cache:
        if len(cache)>1: cache.pop(next(iter(cache)))
        c=cv2.VideoCapture(f'{WK}/r3d/{s}.mp4'); cache[s]=[c,-1,None]
        assert c.isOpened(),s
    c=cache[s]; k=int(round(t*FPS))
    if k-c[1]>40: c[0].set(cv2.CAP_PROP_POS_FRAMES,k); c[1]=k-1
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    return bloom(c[2])
back={}
def reverse(b,u):          # u 0..1 through the rewind; shots are listed newest first
    key=b['t0']
    if key not in back:
        fr=[]
        for s in b['src']:
            c=cv2.VideoCapture(f'{WK}/r3d/{s}.mp4'); q=[]
            while len(q)<int(ST[s]['dur']*FPS):
                r,f=c.read()
                if not r: break
                q.append(cv2.resize(f,(W//2,H//2),interpolation=cv2.INTER_AREA))
            fr+=q[::-1]
        back[key]=fr
    fr=back[key]; v=u*u*(3-2*u)*.7+u*.3; x=v*(len(fr)-1); i=int(x); a=fr[i].astype(np.float32)
    for k in(2,4): a+=fr[max(0,i-k)]
    return cv2.resize((a/3).astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC)
fh=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf',84); fr2=F('ExtraBold',58)
def tape(im,t,u,big):      # tape look and the 24-hour counter
    r=np.random.default_rng(int(t*FPS)); d=10 if big else 7; o=im.copy(); o[...,2]=np.roll(im[...,2],d,1); o[...,0]=np.roll(im[...,0],-d,1)
    for _ in range(7): y=r.integers(0,H-80); h=r.integers(6,54); o[y:y+h]=np.roll(o[y:y+h],int(r.integers(-70,70)),1)
    y=int((1-(t*1.7)%1)*H); o[y:y+90]=cv2.addWeighted(o[y:y+90],.55,np.full_like(o[y:y+90],255),.28,0); o[::4]=(o[::4]*.72).astype(np.uint8); o=cv2.addWeighted(o,.86,np.full_like(o,(120,70,10)),.14,0)
    p=Image.new('RGBA',(W,330),(0,0,0,0)); g=ImageDraw.Draw(p); c=(255,255,255,255)
    for k in range(2):
        x=(250 if big else 440)+k*62; g.polygon([(x+58,40),(x+58,120),(x,80)],fill=c,outline=(0,0,0,255))
    if big: s=int(u*86400); g.text((400,42),'REWIND',font=F('ExtraBold',72),fill=c,stroke_width=5,stroke_fill=(0,0,0,255)); g.text((W/2,200),f'-{s//3600:02d}:{s//60%60:02d}:{s%60:02d}',font=fh,fill=(120,215,255,255),anchor='mm',stroke_width=5,stroke_fill=(0,0,0,255))
    a=np.asarray(p).astype(np.float32); al=a[...,3:]/255; o[230:560]=(o[230:560]*(1-al)+a[...,2::-1]*al).astype(np.uint8); return o
LOGO=Image.open(f'{HERE}/../../assets/storyvoid_logo_round.png').convert('RGBA').resize((760,760),Image.LANCZOS)
def card(t):
    im=Image.new('RGB',(W,H),(4,6,12)); d=ImageDraw.Draw(im); im.paste(LOGO,((W-760)//2,610),LOGO); d.text((W/2,440),'WOULD YOU',font=F('ExtraBold',112),fill=(255,255,255),anchor='mm'); d.text((W/2,560),'PRESS IT?',font=F('ExtraBold',112),fill=(255,196,84),anchor='mm'); d.text((W/2,1470),'Tell us in the comments',font=F('ExtraBold',50),fill=(200,214,224),anchor='mm'); return np.asarray(im)[...,::-1]*min(1,t/.3)
FLASH=[at('c',ST['c']['end']+.12)+.2]+[b['t0']+b['dur'] for b in RW]
def compose(i):
    t=i/FPS
    if t>=CARD: return np.clip(card(t-CARD),0,255).astype(np.uint8)
    if t>=CARD-.45: return np.zeros((H,W,3),np.uint8)
    b=next(x for x in B if x['t0']<=t+1e-6<x['t0']+x['dur']); u=t-b['t0']
    if b['id']=='BLACK': return np.zeros((H,W,3),np.uint8)
    if b['id']=='R': im=tape(reverse(b,u/b['dur']),t,u/b['dur'],True)
    else:
        im=clip(b['id'],u)
        for a,d in MINI:
            if a<=t<a+d: im=tape(im,t,0,False)
    im=im.astype(np.float32)*vig
    if b['id'] in('o','p','q'): g=im.mean(2,keepdims=True); im=g+(im-g)*.78       # colour drains out of the second half
    for f in FLASH:
        if 0<=t-f<.22: im+=255*(1-(t-f)/.22)*.75
    if b['id']=='o' and u<.8: im*=u/.8
    for c0,c1,ws,ts,s in caps:
        if c0<=t<c1 and b['id']==s:
            rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0])); y=CY.get(s,1330); y=y(u) if callable(y) else y; im[y:y+260]=im[y:y+260]*(1-al)+rgb*al
    return np.clip(im+GR[i%6]*.45,0,255).astype(np.uint8)
if MODE=='still':
    for x in sys.argv[2].split(','): cv2.imwrite(f'{sys.argv[3]}_{float(x):06.2f}.jpg',compose(int(float(x)*FPS)))
elif MODE=='SEG':
    k,n=map(int,sys.argv[2].split('/')); T=int(DUR*FPS); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','20','-maxrate','10M','-bufsize','20M','-pix_fmt','yuv420p',f'{WK}/seg{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(T*k//n,T*(k+1)//n): ff.stdin.write(compose(i).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
elif MODE=='join':
    n=int(sys.argv[2]); out=sys.argv[3]; open(f'{WK}/seg.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(n))); open(out[:-3]+'srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{WK}/seg.txt','-i',f'{WK}/mix.wav','-af','loudnorm=I=-14:TP=-2:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True); print('wrote',out)
