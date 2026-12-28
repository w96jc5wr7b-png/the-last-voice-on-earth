"""Voice timing -> timeline for the 3D shots -> music, effects, captions, final cut.
usage: WORK=dir python edit.py timeline | mix | video | sheet      (vo/ in WORK, rendered shots in WORK/v3d)"""
import sys,os,json,re,subprocess,numpy as np,cv2,soundfile as sf
H_=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H_,H_+'/../production']
import story,sound as S
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import resample_poly
os.chdir(os.environ['WORK']); os.makedirs('out',exist_ok=True); MODE=sys.argv[1]; W,H,FPS,SR=1080,1920,30,S.SR
t=.3; L=[]
for i,(tx,pa,sh) in enumerate(story.LINES):
    a,sr=sf.read(f'vo/{i:02d}.wav'); a=resample_poly(a,SR//1000,sr//1000)
    L.append(dict(tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=json.load(open(f'vo/{i:02d}.json')),pa=pa)); t+=len(a)/SR+pa
CARD=t; DUR=t+2.2; N=int(DUR*SR)
cut=[0]+[l['t0']-.15 for l in L[1:]]+[CARD]; SH=[(l['sh'],cut[i],cut[i+1]) for i,l in enumerate(L)]; st={s:a for s,a,b in SH}; ln={l['sh']:l for l in L}
def wd(s,pat,d=0,n=0):                                   # when a word is said, in film time
    m=[w for w in ln[s]['words'] if re.search(pat,w[0].lower())]; return ln[s]['t0']+(m[n][1] if len(m)>n else d)
if MODE=='timeline':
    T=[]
    for s,a,b in SH:
        l=ln[s]; T.append(dict(id=s,dur=round(b-a,3),voice=[0]*4,words=[[w[0].strip(),round(l['t0']+w[1]-a,2),round(l['t0']+w[2]-a,2)] for w in l['words']],end=round(l['t1']-a,2)))
    json.dump(dict(shots=T),open('timeline.json','w')); print(f'{DUR:.1f}s',[(x['id'],x['dur']) for x in T]); sys.exit()
# ---------- sound
if MODE=='mix':
    vo,mus,fx=np.zeros(N),np.zeros(N),np.zeros(N)
    def put(b,x,at,g=1.):
        i=int(max(0,at)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
    for l in L: x=S.filt(l['a'],75); put(vo,x*.13/rms(x),l['t0'])
    def bed(f,s,g):
        a=st[s]; b=next(e for q,_,e in SH if q==s); d=b-a+.4; put(fx,S.fade(f(d),.2,.35),a-.05,g)
    def walk(s,a,b,kind,g,every=.38):
        for k,q in enumerate(np.arange(a,b,every)): put(fx,S.step(kind,k),st[s]+q,g)
    n_=lambda k:440*2**((k-69)/12)
    turn=wd('06','until',3.4)-.05; bright0=st['02']+1.5; q=60/92
    # wonder: a rising pulse of bright notes over warm chords, fuller with every new place
    ch=[(48,55,64,71),(45,52,60,67),(41,53,57,64),(43,55,59,62)]; t0=st['03']; bars=int(np.ceil((turn-t0)/(4*q)))
    put(mus,S.fade(S.pad(t0+.8,[n_(k) for k in(48,55,62)],900),.4,.6),0,.10)
    for k,m in enumerate((72,76,79)): put(mus,S.piano(n_(m),3.,.6),.5+k*.62,.10)
    m2=np.zeros(N); 
    def pm(x,at,g): put(m2,x,at,g)
    cache={m:S.piano(n_(m),1.6,.8) for m in range(60,90)}
    k1=S.filt(S.fade(np.sin(2*np.pi*(46*S.T(.3)+30*(1-np.exp(-S.T(.3)*30))/30))*np.exp(-S.T(.3)*12),.002,.05),None,400); hh=S.fade(S.filt(S.noise(.06),7000)*np.exp(-S.T(.06)*70),.001,.01); hh=S.norm(hh); k1=S.norm(k1)
    for b in range(bars):
        c=ch[b%4]; a=t0+b*4*q; full=min(1,.45+b*.12); pm(S.pad(4*q+.9,[n_(x) for x in c],1700),a-.05,.115*full); pm(S.fade(np.sin(2*np.pi*n_(c[0]-12)*S.T(4*q))*.8,.03,.3),a,.075)
        arp=[c[1]+12,c[2]+12,c[3]+12,c[2]+12,c[3]+12,c[1]+24,c[3]+12,c[2]+12]
        for i,x in enumerate(arp): pm(cache[min(89,max(60,x))],a+i*q/2,.075*full)
        for i in range(4):
            pm(k1,a+i*q,.17*full); pm(hh,a+(i+.5)*q,.022*full)
    i=int(turn*SR); m2[i:]=0; n=int(.18*SR); m2[i-n:i]*=np.linspace(1,0,n); mus+=m2                      # the music simply stops when he hears his name
    # loneliness: few notes, long gaps
    put(mus,S.fade(S.drone(CARD+1.6-turn,36.7,.6),1.2,1.4),turn,.05); a=turn+.9
    seq=[(69,0),(65,1),(64,2),(60,3.5),(62,5),(57,6.5)]; e=0
    while a<CARD-1.5:
        for m,o in seq: put(mus,S.piano(n_(m),3.6,.7),a+o*.95,.115)
        a+=7.6
        put(mus,S.pad(6.2,[n_(x) for x in((45,52,60),(41,48,57))[e%2]],650),a-7.2,.062); e+=1
    for k,m in enumerate((69,72,76,81)): put(mus,S.piano(n_(m),4.,.7),L[-1]['t1']+.35+k*.55,.12)
    # places and actions
    bed(S.city,'01',.09); g=wd('01','invisible',1.5)-.25; put(fx,S.riser(.9),g-.55,.10); put(fx,S.boom(),g+.1,.22); walk('01',0,g-st['01'],'street',.05)
    bed(S.room,'02',.03); nb=wd('02','nobody',2.6)-.1
    for k in range(int((nb-st['02'])/.2)): put(fx,S.cloth(.12),st['02']+k*.2,.025)
    put(fx,S.boom(),nb,.20); put(fx,S.drip(1),nb+.45,.07); put(fx,S.drip(2),nb+1.0,.06)
    bed(lambda d:S.filt(S.noise(d),40,260)/3,'03',.05); 
    for k in range(6): put(fx,S.click(),st['03']+.4+k*1.02,.05); put(fx,S.click(),st['03']+.56+k*1.02,.035)
    r=wd('03','when|that',3)-.1; walk('03',0,r-st['03'],'wood',.11); put(fx,S.cloth(.5),r,.07); put(fx,S.riser(.7),wd('03','anywhere',5.4)-.8,.07)
    bed(S.room,'04',.025); c=wd('04','all',2.2)-.15; walk('04',0,c-st['04']-.2,'wood',.12,.44); 
    for k,m in enumerate((88,91,96,100)): put(fx,S.piano(n_(m),1.4,.7),c+.05+k*.07,.09)
    bed(lambda d:S.filt(S.noise(d),60,420)/3,'04b',.05); put(fx,S.beep(660,.35),st['04b']+.25,.035); put(fx,S.beep(528,.5),st['04b']+.55,.035); put(fx,S.piano(n_(98),.9,.5),wd('04b','ticket|no',1.2)+.25,.06)
    c=wd('05','world|and',1.8)+.2; put(fx,S.click(),st['05']+.12,.3); d=next(b for s,a,b in SH if s=='05')-c+.5
    cr=S.filt(S.noise(d),500,3800)*S.lfo(d,9,.6,1); put(fx,S.fade(S.norm(cr),.35,.8),c,.075)
    for k in range(int(d*34)): x=S.rng.uniform(0,d-.2); y=S.filt(S.noise(.03),900,4200)*np.exp(-S.T(.03)*130); put(fx,S.norm(y),c+x,.03*min(1,x*3)*min(1,(d-x)))
    bed(S.rain,'05b',.045); put(fx,S.cloth(.5),st['05b']+.12,.16); c=wd('05b','little|someone',1.2)
    for k,m in enumerate((84,88,91)): put(fx,S.piano(n_(m),1.6,.6),c+.15+k*.16,.07)
    bed(S.wind,'05c',.10); put(fx,S.riser(1.2),st['05c']-1.0,.07)
    bed(S.rain,'06',.022); put(fx,S.click(),st['06']+1.0,.06); put(fx,S.boom(),turn,.34); put(fx,S.heart(2.6,66),turn+.3,.16)
    bed(S.room,'07',.04); k=wd('07','phone',2.0)-.25
    for j,x in enumerate(np.linspace(.35,k-st['07']-.1,9)): put(fx,S.click(),st['07']+x,.08); put(fx,S.paper(.2),st['07']+x,.03)
    put(fx,S.click(),k,.16); bed(S.rain,'07b',.06); bed(S.rain,'08',.05); a,b=st['08'],wd('08','surprise',1.6)-.2; walk('08',0,b-a,'wet',.13,.42)
    r2=np.random.default_rng(5)
    def murmur(s,g,lp):                                  # people talking, no words
        a=st[s]; b=next(e for q,_,e in SH if q==s); d=b-a; x=np.zeros(int(d*SR))
        for v in(118,165,205):
            f=v*(1+.12*(S.lfo(d,3,-1,1))); p=np.cumsum(f)/SR; y=((p%1)-.5)*np.clip(S.lfo(d,4.5,-.7,1),0,1); x+=S.filt(y,250,lp)
        put(fx,S.fade(S.verb(S.norm(x),1.,.3)[:len(x)],.2,.3),a,g)
    murmur('07b',.035,700); murmur('06',.012,900); murmur('09',.045,1300); murmur('11',.03,1100)
    for k in range(5): put(fx,S.beep(2100+300*(k%3),.07),st['09']+.4+k*.83,.018)
    put(fx,S.cloth(.4),st['09']+.2,.07); put(fx,S.cloth(.5),st['10']+.15,.07); bed(S.room,'10',.03); put(fx,S.boom(),wd('10','straight|past',1.6)+.45,.2)
    bed(S.rain,'11',.07); bed(S.wind,'11b',.04); bed(S.wind,'12',.05); e=ln['12']['t1']; put(fx,S.fade(S.riser(1.3)[::-1],.02,.5),e-.6,.07); put(fx,S.buzz(.18),e+1.2,.05); put(fx,S.click(),e+1.2,.06); put(fx,S.boom(),CARD,.3)
    env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.42*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1)
    wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1); mix=np.stack([vo,vo],1)+wide(mus*duck,.011)+wide(fx*(.65+.35*duck),.004)
    mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.6)[:,None]; sf.write('out/mix.wav',np.tanh(mix*.95),SR)
    g=lambda x:round(20*np.log10(np.sqrt((x**2).mean())+1e-9),1); print('levels dB: voice',g(vo),'music',g(mus*duck),'effects',g(fx)); sys.exit()
# ---------- captions
FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; f1=ImageFont.truetype(FB,70); caps=[]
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
    for q in ph: k=1 if len(q)<=5 else -(-len(q)//4); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    for j,ix in enumerate(g): b=ts[ix[-1]][1]+.35 if j==len(g)-1 else ts[g[j+1][0]][0]; caps.append([l['t0']+ts[ix[0]][0]-.04,l['t0']+b,[w[i] for i in ix],[l['t0']+ts[i][0] for i in ix]])
for a,b in zip(caps,caps[1:]): a[1]=min(a[1],b[0])
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
open('out/invisible.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
turn=wd('06','until',3.4); _c={}
def cap(words,hot,cold):
    k=(tuple(words),hot,cold)
    if k not in _c:
        im=Image.new('RGBA',(W,280)); d=ImageDraw.Draw(im); rows=[[]]
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f1)>W-200: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f1))/2
            for j in row: d.text((x,24+r*88),words[j],font=f1,fill=((150,208,255) if cold else (255,200,84)) if j==hot else (255,255,255),stroke_width=7,stroke_fill=(8,8,12,235)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
# ---------- picture
cache={}
def clip(s,t):
    if s not in cache:
        if len(cache)>2: cache.pop(next(iter(cache)))
        cache[s]=[cv2.VideoCapture(f'v3d/{s}.mp4'),-1,None]
    c=cache[s]; k=max(0,int(round(t*FPS)))
    if k<c[1]: c[0].set(cv2.CAP_PROP_POS_FRAMES,0); c[1]=-1
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.GaussianBlur(np.maximum(cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32)-175,0),(0,0),10)*.5; return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8)).astype(np.float32)
SOFT={'02','07','07b','08','11','11b','12'}            # a change of time melts in; the rest are straight cuts
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.26*np.clip(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.66))**2-.18,0,1))[...,None]; rng=np.random.default_rng(1); GR=[rng.normal(0,1.6,(H//2,W//2)).astype(np.float32) for _ in range(6)]
LOGO=Image.open(H_+'/../assets/storyvoid_logo_round.png').convert('RGBA').resize((760,760),Image.LANCZOS)
im=Image.new('RGB',(W,H),(5,8,18)); d=ImageDraw.Draw(im); im.paste(LOGO,((W-760)//2,380),LOGO); d.text((W/2,1270),'WOULD YOU?',font=ImageFont.truetype(FB,104),fill=(255,255,255),anchor='mm'); d.text((W/2,1380),'Tell me in the comments',font=ImageFont.truetype(FB,46),fill=(150,208,255),anchor='mm'); CI=np.asarray(im)[...,::-1].astype(np.float32)
def compose(i):
    t=i/FPS
    if t>=CARD: return (CI*min(1,(t-CARD)/.4)).astype(np.uint8)
    n=next(j for j,x in enumerate(SH) if x[1]<=t<x[2]); s,a,b=SH[n]; im=clip(s,t-a)
    if n and s in SOFT and t-a<.27: p,pa,_=SH[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+clip(p,t-pa)*(1-u)
    if t>turn:                                       # colour drains a little once the wonder ends
        k=.16*min(1,(t-turn)/.8); im=im*(1-k)+im.mean(2,keepdims=True)*k*np.array([1.06,1.,.95],np.float32)
    im=im*vig
    if CARD-t<.5: im*=(CARD-t)/.5
    for c0,c1,ws,ts in caps:
        if c0<=t<c1:
            rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),t>turn); y=1400; p=min(1,(t-c0)/.09); al=al*p; im[y:y+280]=im[y:y+280]*(1-al)+rgb*al
    im=im+cv2.resize(GR[i%6],(W,H))[...,None]; return np.clip(im,0,255).astype(np.uint8)
OUT='out/what_if_you_could_become_invisible.mp4'; F=int(DUR*FPS)
if MODE=='sheet':
    T=[a+(b-a)*u for s,a,b in SH for u in(.3,.85)]+[CARD+1]; I=[cv2.resize(compose(int(t*FPS)),(270,480)) for t in T]; I+=[np.zeros_like(I[0])]*(-len(I)%9)
    for k in range(0,len(I),18): cv2.imwrite(f'out/sheet{k//18}.jpg',np.vstack([np.hstack(I[r:r+9]) for r in range(k,min(k+18,len(I)),9)]))
elif MODE=='video':                                      # four slices at once, then joined with the sound
    if len(sys.argv)>2:
        k=int(sys.argv[2]); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'out/seg{k}.mp4'],stdin=subprocess.PIPE)
        for i in range(F*k//4,F*(k+1)//4): ff.stdin.write(compose(i).tobytes())
        ff.stdin.close(); sys.exit(ff.wait())
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'}; P=[subprocess.Popen([sys.executable,__file__,'video',str(k)],env=env) for k in range(4)]; assert not any([p.wait() for p in P])
    open('out/seg.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(4)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i','out/seg.txt','-i','out/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],check=True); print('wrote',OUT,f'{DUR:.1f}s')
