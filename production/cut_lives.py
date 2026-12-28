"""Cut the one-off story in stories/alternate-lives: voices -> timeline for the 3D shots -> score, effects, captions -> MP4.
usage: WORK=dir [V3D=dir OUT=dir] python cut_lives.py timeline | mix | k/n | join/n   (k/n renders one slice of frames)"""
import sys,os,json,subprocess,re,numpy as np
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import importlib.util,soundfile as sf,sound as S
from scipy.signal import resample_poly
sp_=importlib.util.spec_from_file_location('lives_story',ROOT+'/stories/alternate-lives/story.py'); story=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(story)
MODE=sys.argv[1]; E=7; os.chdir(os.environ['WORK']); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True); V3D=os.environ.get('V3D')
W,H,FPS=1080,1920,30; SR=S.SR; LINES=story.EPISODES[E]['lines']; NAR='me'; SPOKEN={'r'}
t=.15; L=[]
def words(i):                         # the transcriber writes numbers as digits; give them back as spoken words
    out=[]
    for w,a,b in json.load(open(f'vo/e{E}_{i:02d}.json')):
        if w.startswith('50'): m=a+(b-a)*.45; out+=[['Fifty',a,m],['thousand',m,b]]
        elif not re.match(r'^[,.]?0+[,.]?$',w): out.append([w,a,b])
    return out
for i,(sp,tx,pa,sh) in enumerate(LINES):
    a,sr=sf.read(f'vo/e{E}_{i:02d}.wav'); a=resample_poly(a,SR//1000,sr//1000)
    L.append(dict(i=i,sp=sp,tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=words(i))); t+=len(a)/SR+pa
CARD=t; DUR=t+2.2; shots=[]
for l in L:
    if not shots or shots[-1][0]!=l['sh']: shots.append([l['sh'],max(0,l['t0']-.15),0])
for a,b in zip(shots,shots[1:]): a[2]=b[1]
shots[0][1]=0; shots[-1][2]=CARD
st={s:a for s,a,b in shots}; dur={s:b-a for s,a,b in shots}; fin={s:max(l['t1'] for l in L if l['sh']==s)-a for s,a,b in shots}
if MODE=='timeline':
    env=np.zeros(int(DUR*30)+60)      # loudness of whoever speaks inside the scene, for lips
    for l in L:
        if l['sp']!=NAR or l['tx']=='Hey, Dad.':
            n=SR//30; x=l['a'][:len(l['a'])//n*n].reshape(-1,n); v=np.sqrt((x**2).mean(1)); v=np.clip(v/(np.percentile(v,92)+1e-6),0,1); i=int(l['t0']*30); env[i:i+len(v)]=v
    json.dump(dict(shots=[dict(id=s,dur=round(b-a,3),voice=[round(float(q),2) for q in env[int(a*30):int(b*30)+12]],words=[[w[0],round(l['t0']+w[1]-a,2),round(l['t0']+w[2]-a,2)] for l in L if l['sh']==s for w in l['words']],end=round(fin[s],2)) for s,a,b in shots]),open(f'timeline{E}.json','w'))
    print(f'{DUR:.1f}s',' '.join(f'{s}:{b-a:.1f}' for s,a,b in shots)); sys.exit()
def wd(s_,pat,d):                     # when a word is spoken, counted from the start of its shot (same rule as at() in partlives.js)
    for l in L:
        if l['sh']==s_:
            for w in l['words']:
                if re.search(pat,w[0].strip().lower()): return l['t0']+w[1]-st[s_]
    return d
if MODE=='mix':
    N=int(DUR*SR); vo=np.zeros(N); mus=np.zeros(N); fx=np.zeros(N)
    def put(b,x,at,g=1.):
        i=int(max(0,at)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
    for l in L:
        x=S.filt(l['a'],75); s=l['sp']
        if s=='sad': x=S.verb(x,2.2,.22)
        elif s=='star': x=S.verb(x,1.2,.16)
        elif s in('rich','hub'): x=S.verb(x,1.,.1)
        put(vo,x*.13/rms(x),l['t0'])
    # ---- score: one four-note "Dad" motif; a bright beat for the wish half, silence and piano for the price
    nt=lambda m:440*2**((m-69)/12); T=S.T
    def pluck(m,d=.5): u=T(d); f=nt(m); return S.fade((np.sin(2*np.pi*f*u)+.5*np.sin(4*np.pi*f*u)+.22*np.sin(6*np.pi*f*u))*np.exp(-u*7),.003,.05)
    def kick(): u=T(.32); return np.sin(2*np.pi*(46*u+95*(1-np.exp(-u*28))/28))*np.exp(-u*11)
    def clap(): u=T(.22); return S.norm(S.filt(S.noise(.22),900,6500)*np.exp(-u*24))
    def hat(): u=T(.06); return S.norm(S.filt(S.noise(.06),7000,None)*np.exp(-u*70))
    def chime(ms,gap=.07,d=2.2):
        x=np.zeros(int((d+gap*len(ms))*SR))
        for k,m in enumerate(ms): u=T(d); f=nt(m); y=(np.sin(2*np.pi*f*u)+.35*np.sin(2*np.pi*f*2.76*u)*np.exp(-u*4))*np.exp(-u*2.4); i=int(k*gap*SR); x[i:i+len(y)]+=y
        return S.norm(S.verb(x,2.6,.45))
    def whoosh(d=.7): u=T(d); return S.norm(S.filt(S.noise(d),300,5200)*np.sin(np.pi*u/d)**2)
    def cheer(d): return S.norm(S.filt(S.noise(d),380,2600)*S.lfo(d,5,.6,1)+.25*S.filt(S.noise(d),2200,5200)*S.lfo(d,9,.1,1)+.22*sum(np.sin(2*np.pi*(f*T(d)+14*np.sin(2*np.pi*r*T(d))))*S.lfo(d,2.2,0,1) for f,r in((820,.7),(990,.5),(1240,.9))))
    def engine(d): u=T(d); f=62+44*np.minimum(1,u/1.1)+5*np.sin(u*7); p=np.cumsum(f)/SR; return S.norm(S.fade(S.filt(sum(((p*k)%1-.5)/k for k in(1,2,3)),40,900)+.25*S.filt(S.noise(d),300,2500),.12,.35))
    def jet(d): return S.norm(S.fade(S.filt(S.noise(d),70,1100)*S.lfo(d,3,.7,1)+.25*S.filt(S.noise(d),1500,5000),.1,.4))
    def ring(d=.62): u=T(d); return S.fade(np.sin(2*np.pi*158*u)*np.sign(np.sin(2*np.pi*27*u))*.6+.4*np.sin(2*np.pi*316*u),.01,.03)
    dad=(76,72,74,67)
    put(mus,S.pad(st['b']+.8,[nt(m) for m in(48,55,60,64,71)],2200),0,.12); put(mus,chime((72,79,84,88,91),.11),wd('a','visit',1.),.10)
    put(fx,S.riser(max(1.2,st['b']-.4)),.3,.05)
    for k,m in enumerate(dad): put(mus,S.piano(nt(m),3.,.5),st['b']+.15+k*.62,.13)
    a0=st['b2']; put(mus,S.pad(dur['b2']+.5,[nt(m) for m in(45,52,57,60,67)],1800),a0,.11)
    # wish half: 104 bpm from the first door to the moon
    c0,c1=st['c'],st['h']; b=60/104; CH=[(48,(60,64,67,72)),(43,(59,62,67,74)),(45,(60,64,69,72)),(41,(60,65,69,72))]; nb=int((c1-c0)/b); f0=int((st['f']-c0)/b); g0=int((st['g1']-c0)/b); g2=int((st['g2']-c0)/b)
    for k in range(nb):
        r,ch=CH[(k//4)%4]; tt=c0+k*b; soft=f0<=k<g0; moon=k>=g2
        if k%4==0: put(mus,S.pad(min(4*b+.7,c1-tt+.1),[nt(r+12),*map(nt,ch)],2600 if not soft else 1500),tt-.05,.085 if not soft else .11)
        for e in range(2): put(mus,pluck(ch[(k*2+e)%4]+12*(e==1)),tt+e*b/2,.045 if not soft else .03)
        if soft:
            if k%2==0: put(mus,S.piano(nt(ch[(k//2)%4]+12),2.,.5),tt,.07)
        else:
            u=T(b*.95); put(mus,S.fade(np.tanh(2*np.sin(2*np.pi*nt(r-12)*u))*np.exp(-u*2.5),.004,.06),tt,.075)
            if not moon:
                put(mus,kick(),tt,.17); put(mus,hat(),tt+b/2,.028)
                if k%2: put(mus,clap(),tt,.06)
    put(mus,chime((60,67,72,76,79,84),.09,2.6),c0,.12)
    # the price
    put(mus,S.fade(S.drone(st['m']-c1+.4,36.7,.7),.6,.8),c1+.2,.045)
    for k,m in enumerate((69,64,65,60)): put(mus,S.piano(nt(m),3.5,.5),c1+.3+k*1.25,.11)
    q=(st['j']-st['i']); put(mus,S.pad(q+.4,[nt(m) for m in(41,53,57,60,64)],1700),st['i'],.10); put(fx,S.riser(min(2.6,q)),st['j']-min(2.6,q)-.05,.06); put(fx,S.boom(),st['j']-.02,.32)
    kq=st['k']+fin['k']+.2
    for k,m in enumerate(dad): put(mus,S.piano(nt(m-12),4.,.5),kq+k*.95,.15)
    for k,m in enumerate((64,60,62,55,57)): put(mus,S.piano(nt(m),4.,.5),st['l']+2.9+k*1.05,.11)
    m0,q0,r0,s0=st['m'],st['q'],st['r'],st['s']; bb=2.4
    for k in range(int((q0-m0)/bb)+1):
        r,ch=((45,(57,60,64)),(41,(57,60,65)),(43,(55,59,62)),(40,(55,59,64)))[k%4]; tt=m0+k*bb
        if tt<q0-.4: put(mus,S.pad(min(bb+.9,q0-tt+.5),[nt(r),*map(nt,ch)],1100),tt,.075); put(mus,S.piano(nt(ch[k%3]+12),3.,.5),tt+.05,.09); put(mus,S.piano(nt(ch[(k+1)%3]+12),3.,.5),tt+1.2,.06)
    for k in range(int((CARD+1.2-q0)/bb)+1):      # warm again; the motif comes home when he picks up
        r,ch=((41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62)),(45,(57,60,64)))[k%4]; tt=q0+k*bb; put(mus,S.pad(min(bb+1.,DUR-tt),[nt(r),*map(nt,ch),nt(ch[2]+12)],1900),tt,.10)
    hey=next(l['t0'] for l in L if l['tx']=='Hey, Dad.')
    for k,m in enumerate(dad[:3]+(72,)): put(mus,S.piano(nt(m),3.5,.5),hey-.9+k*.55,.16)
    for k in range(int((CARD-s0)/.6)): put(mus,pluck((60,64,67,72,76,72,67,64)[k%8]+12,.9),s0+k*.6,.022)
    # ---- effects, each with a matching move on screen
    def bed(f,s,g,**k): put(fx,S.fade(f(dur[s]+.3),.2,.35),st[s]-.05,g)
    def walk(s,t0,t1,kind,g,rate,ph=0.):
        k=0
        while (tt:=(np.pi/2+k*np.pi-ph)/rate)<t1-t0: put(fx,S.step(kind,k),st[s]+t0+tt,g*(1 if k%2 else .85)); k+=1
    def buzzing(s,until):
        for k in range(12):
            if k*1.05<until: put(fx,ring(min(.62,until-k*1.05)),st[s]+k*1.05,.07)
    walk('a',0,dur['a'],'street',.16,5.0)
    for k in range(9): put(fx,whoosh(.5),st['a']+.1+k*.17,.035)
    bed(S.room,'b',.03); buzzing('b',wd('b','again',fin['b']*.85)-.1); g=wd('b','again',fin['b']*.85); put(fx,S.cloth(.5),st['b']+g-.55,.10); put(fx,S.click(),st['b']+g+.1,.32)
    bed(S.room,'b2',.03); put(fx,chime((84,88,91,96),.06),st['b2']+wd('b2','key',.9)-.1,.13); g=wd('b2','^door',fin['b2']*.92); put(fx,S.click(),st['b2']+g-.6,.3); put(fx,S.creak(1.2),st['b2']+g-.5,.10); put(fx,whoosh(1.2),st['b2']+g-.35,.16); put(fx,S.boom(),st['b2']+g+.1,.16)
    bed(S.city,'c',.05); bed(S.city,'c2',.05); walk('c',0,1.1,'street',.2,5.2); put(fx,whoosh(.8),st['c']-.1,.14)
    g=wd('c2','^red',.5); put(fx,S.rattle(3),st['c2']+g+.05,.10); put(fx,S.rattle(6),st['c2']+g+.75,.14); put(fx,S.cloth(.4),st['c2']+g-.2,.06)
    put(fx,engine(dur['d']+.2),st['d']-.05,.13); put(fx,S.fade(S.wind(dur['d']+.2),.1,.3),st['d'],.07)
    x=cheer(dur['e']+.5)*np.interp(T(dur['e']+.5),[0,wd('e','fifty',2.)-.2,wd('e','fifty',2.)+.4,dur['e']+.5],[.35,.45,1,1]); put(fx,S.fade(x,.15,.6),st['e']-.05,.15); put(fx,S.boom(),st['e']+wd('e','fifty',2.)-.15,.2); put(fx,whoosh(.8),st['e']-.3,.15)
    put(fx,whoosh(.8),st['f']-.3,.12); bed(S.room,'f',.03); put(fx,S.fade(S.city(dur['f']),.2,.4),st['f'],.035); put(fx,chime((79,83,86),.12),st['f']+wd('f','maya',1.6)-.2,.08)
    put(fx,jet(dur['g1']+.3),st['g1']-.1,.17); g=wd('g1','pilot',fin['g1']*.85); put(fx,whoosh(1.0),st['g1']+g+.05,.22)
    put(fx,S.fade(S.room(dur['g2']+.2),.1,.4),st['g2'],.05); put(fx,S.beep(1300,.12),st['g2']+.25,.03); put(fx,S.beep(1300,.12),st['g2']+dur['g2']-.6,.03)
    for k in range(3): put(fx,S.filt(S.step('wood',k),None,260),st['g2']+(k+1)/.62,.35)
    bed(S.room,'h',.045); put(fx,S.creak(.8),st['h']+.2,.07); put(fx,S.knock()*.6,st['h']+.95,.32); walk('h',0,1.0,'wood',.2,5.2)
    walk('i',0,dur['i'],'wood',.16,5.0)
    for p,d in(('money',.55),('fame',.75),('maya',.92)): put(fx,S.click(),st['i']+wd('i',p,fin['i']*d)-.1,.35); put(fx,S.boom(),st['i']+wd('i',p,fin['i']*d)-.08,.12)
    walk('j',0,1.3,'wood',.22,5.0); bed(S.room,'j',.05); bed(S.wind,'j',.03); bed(S.room,'k',.04); put(fx,S.heart(dur['k']-fin['k'],62),st['k']+fin['k'],.2); bed(S.room,'l',.04); put(fx,S.click(),st['l']+wd('l','^now',fin['l']*.4)-.15,.2)
    walk('m',0,dur['m'],'street',.2,8.5); put(fx,whoosh(1.),st['m']-.3,.12)
    for k in range(5): put(fx,whoosh(.45),st['m']+.3+k*.6,.05)
    bed(S.wind,'n',.045); bed(S.room,'o',.03); put(fx,S.fade(S.filt(cheer(dur['o']),None,420),.2,.5),st['o'],.10); put(fx,S.buzz(dur['o']),st['o'],.010); bed(S.room,'p',.04)
    g=wd('p','still',fin['p']*.6)
    for k,m in enumerate((52,59,64)): put(fx,S.verb(pluck(m,1.6),2.,.4),st['p']+.1+k*.16,.07); put(fx,S.verb(pluck(m+12,1.6),2.,.4),st['p']+g+.1+k*.12,.06)
    g=wd('q','^my|some',fin['q']*.6)-.35; put(fx,S.creak(1.),st['q']+g,.07); put(fx,whoosh(1.1),st['q']+g,.12); put(fx,chime((72,76,79),.1),st['q']+g+.1,.10)
    g=wd('r','picked',1.8)-.55; bed(S.city,'r',.035); buzzing('r',g); put(fx,S.click(),st['r']+g,.3); put(fx,S.cloth(.5),st['r']+g+.05,.10)
    put(fx,whoosh(1.4),st['s'],.07); put(fx,chime((84,88,91,96,100),.08,3.),st['s']+fin['s']-.05,.2); put(fx,S.boom(),st['s']+fin['s']+.35,.14)
    e_=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.5*np.clip(np.interp(np.arange(N),np.arange(len(e_))*480,e_)/.05,0,1)
    wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
    mix=np.stack([vo,vo],1)+wide(mus*duck*1.4,.011)+wide(fx*(.6+.4*duck),.004); mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.8)[:,None]; sf.write(f'{OUT}/e{E}_mix.wav',np.tanh(mix*.95),SR)
    full=lambda b:float(20*np.log10(np.sqrt((b**2).mean())+1e-9)); print('levels dB  voice %.1f  music %.1f  effects %.1f'%(full(vo),full(mus*duck),full(fx))); sys.exit()
name=f'{OUT}/storyvoid_alternate_lives.mp4'
if MODE.startswith('join'):
    n=int(MODE[5:]); open(f'{OUT}/e{E}_seg.txt','w').write(''.join(f"file 'e{E}_seg{k}.mp4'\n" for k in range(n)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{OUT}/e{E}_seg.txt','-i',f'{OUT}/e{E}_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name],check=True); print('wrote',name); sys.exit()
# ---------- captions
import cv2
from PIL import Image,ImageDraw,ImageFont
FB=os.environ.get('CAPFONT','/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'); f1=ImageFont.truetype(FB,80); f2=ImageFont.truetype(FB,64)
def groups(l):
    w=l['tx'].split(); a=l['words']; n=len(w)
    if len(a)==n: ts=[(x[1],x[2]) for x in a]
    else: c=np.cumsum([0]+[len(x)+1 for x in w])/sum(len(x)+1 for x in w); d=l['t1']-l['t0']; ts=[(c[i]*d,c[i+1]*d) for i in range(n)]
    ph=[];cur=[]
    for i,x in enumerate(w):
        cur.append(i)
        if re.search(r'[.?!]$',x) or x.endswith(',') and len(cur)>1: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[]
    for q in ph: k=-(-len(q)//4); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    return w,ts,g
caps=[]
for l in L:
    w,ts,g=groups(l)
    for j,ix in enumerate(g):
        b=ts[ix[-1]][1]+.25 if j==len(g)-1 else ts[g[j+1][0]][0]; caps.append((l['t0']+ts[ix[0]][0]-.04,l['t0']+b,[w[i] for i in ix],[l['t0']+ts[i][0] for i in ix],l['sp']))
caps=[(c[0],min(c[1],caps[i+1][0]) if i+1<len(caps) else c[1],*c[2:]) for i,c in enumerate(caps)]
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
if MODE.startswith('0/'): open(f'{OUT}/storyvoid_alternate_lives.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
CAPY={}; COL={'rich':(255,226,150),'star':(222,186,255),'hub':(186,240,196),'sad':(176,206,255)}; _c={}
def cap(words,hot,sp):
    k=(tuple(words),hot,sp)
    if k not in _c:
        im=Image.new('RGBA',(W,280),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f1)>W-170: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f1))/2
            for j in row: d.text((x,20+r*98),words[j],font=f1,fill=(255,196,64) if j==hot and sp==NAR else (255,255,255) if j==hot else COL.get(sp,(255,255,255)),stroke_width=7,stroke_fill=(0,0,0,235)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
# tilted sign cards: shot -> (from, text, card colour, tilt)
SIGN={'c':(wd('c','rich',2.4)-.3,'LIFE #1: RICH',(255,206,74),5),'e':(wd('e','famous',1.6)-.2,'LIFE #2: FAMOUS',(255,96,176),-5),'f':(wd('f','maya',1.6)-.15,'LIFE #3: MARRIED HER',(255,150,120),5),
 'g1':(wd('g1','pilot',2.)-.2,'LIFE #12: PILOT',(120,214,255),-5),'g2':(wd('g2','moon',1.8)-.3,'LIFE #31: ASTRONAUT',(186,196,255),5),
 'n':(.15,'RICH ME',(255,206,74),5),'o':(.15,'FAMOUS ME',(255,96,176),-5),'p':(.15,'MARRIED ME',(150,226,170),5)}; _s={}
def sign(s,t):
    a,tx,c,r=SIGN[s]; u=t-a; z=dur[s]-t
    if u<0 or u>2.2 or z<0: return None
    q=round(min(1.,u/.2)*(1+.14*max(0,1-abs(u-.2)/.12))*min(1,(2.2-u)/.12+.01),2)
    if (s,q) not in _s:
        w=int(f2.getlength(tx))+84; h=128; im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((26,28,w+26,h+28),22,fill=(0,0,0,110)); d.rounded_rectangle((12,12,w+12,h+12),22,fill=c,outline=(255,255,255),width=7); d.text((12+w/2,14+h/2),tx,font=f2,fill=(22,16,34),anchor='mm')
        im=im.resize((max(2,int(im.width*q)),max(2,int(im.height*q))),Image.LANCZOS).rotate(r,expand=True,resample=Image.BICUBIC); f=np.asarray(im).astype(np.float32); _s[s,q]=(f[...,2::-1],f[...,3:]/255)
    return _s[s,q]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.26*np.clip(((xx-W/2)/(W/2))**2*.5+((yy-H/2)/(H/2))**2*.6,0,1))[...,None]; cache={}
def frame(s,t):
    if s not in cache:
        if len(cache)>1: cache.pop(next(iter(cache)))
        cache[s]=[cv2.VideoCapture(f'{V3D}/{s}.mp4'),-1,None]
    c=cache[s]; k=int(round(t*FPS))
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-175,0),(0,0),9)*.5
    return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8)).astype(np.float32)
FLASH={'c','e','f','g1','g2'}         # stepping through a door: a quick burst of light
MELT={'b','b2','i','n','o','p','q','r','s'}
LOGO=Image.open(ROOT+'/assets/storyvoid_logo_round.png').convert('RGBA').resize((860,860),Image.LANCZOS)
def card(t):
    im=Image.new('RGB',(W,H),(4,6,12)); im.paste(LOGO,((W-860)//2,400),LOGO); d=ImageDraw.Draw(im); f=ImageFont.truetype(FB,58)
    for k,x in enumerate(('WHICH DOOR','WOULD YOU OPEN?')): d.text((W/2,1390+k*76),x,font=f,fill=(240,196,116),anchor='mm')
    return np.asarray(im)[...,::-1]*min(1,t/.35)
def compose(i):
    t=i/FPS
    if t>=CARD: return np.clip(card(t-CARD),0,255).astype(np.uint8)
    n=next(j for j,x in enumerate(shots) if x[1]<=t<x[2]); s,a,b=shots[n]; im=frame(s,t-a)
    if n and s in MELT and t-a<.27: p,pa,_=shots[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+frame(p,t-pa)*(1-u)
    im*=vig
    if s in FLASH and t-a<.4: u=(1-(t-a)/.4)**2; im=im*(1-u)+np.array([200,236,255],np.float32)*u
    if CARD-t<.3: im*=(CARD-t)/.3
    if s in SIGN and (g:=sign(s,t-a)): rgb,al=g; h,w=rgb.shape[:2]; y,x=1400-h//2,(W-w)//2; im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-al)+rgb*al
    for c0,c1,ws,ts,sp in caps:
        if c0<=t<c1: rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),sp); y=CAPY.get(s,235); im[y:y+280]=im[y:y+280]*(1-al)+rgb*al
    return np.clip(im,0,255).astype(np.uint8)
k,n=map(int,MODE.split('/')); F=int(DUR*FPS)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','20','-maxrate','10M','-bufsize','20M','-pix_fmt','yuv420p',f'{OUT}/e{E}_seg{k}.mp4'],stdin=subprocess.PIPE)
for i in range(F*k//n,F*(k+1)//n): ff.stdin.write(compose(i).tobytes())
ff.stdin.close(); ff.wait(); print('slice',MODE)
