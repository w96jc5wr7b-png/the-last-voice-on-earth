"""Cut the short: voice timing, original score and effects, depth counter, captions, end card.
WORK=dir [OUT=dir] python edit.py timeline | mix | slice K/N | join | sheet"""
import sys,os,json,re,subprocess,difflib,numpy as np
H_=os.path.dirname(os.path.abspath(__file__)); R_=os.path.join(H_,'../..'); sys.path[:0]=[H_,os.path.join(R_,'production')]
import story
from sound import *
import sound as S, soundfile as sf
from scipy.signal import resample_poly
MODE=sys.argv[1]; os.chdir(os.environ['WORK']); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True); W,H,FPS=1080,1920,30
NUM={'1':'one','10':'ten','7':'seven'}; nz=lambda s:(lambda x:NUM.get(x,x))(re.sub(r'[^a-z0-9]','',s.lower()))
def align(tx,hyp,d):
    """time for every scripted word, from the transcription where it agrees"""
    w=tx.split(); a=[nz(x) for x in w]; b=[nz(x[0]) for x in hyp]; st=[None]*len(w); en=[None]*len(w)
    for i,j,n in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        for k in range(n): st[i+k],en[i+k]=hyp[j+k][1:3]
    st[0]=st[0] if st[0] is not None else 0.; k=[i for i,x in enumerate(st) if x is not None]; st=np.interp(range(len(w)),k+[len(w)],[st[i] for i in k]+[d]) if len(k)<len(w) else st
    return [(x,float(p),float(q if q is not None else p+.3)) for x,p,q in zip(w,st,en)]
t=.30; L=[]; shots=[]
for i,(sp,tx,pa,ss) in enumerate(story.LINES):
    a,sr=sf.read(f'vo/{i:02d}.wav'); d=len(a)/sr; ws=align(tx,json.load(open(f'vo/{i:02d}.json')),d)
    L.append(dict(tx=tx,a=a,sr=sr,t0=t,t1=t+d,w=[(x,t+p,t+q) for x,p,q in ws]))
    for s,k in ss: shots.append([s,t+ws[k][1]-.12 if k else t-.12,0])
    t+=d+pa
CARD=t; DUR=t+2.4; shots[0][1]=0
for a,b in zip(shots,shots[1:]+[[0,CARD]]): a[2]=b[1]
st={s:a for s,a,b in shots}; en={s:b for s,a,b in shots}; allw=[w for l in L for w in l['w']]
def wd(s,pat,d=0,n=0):
    m=[w[1] for w in allw if st[s]-.02<=w[1]<en[s] and re.search(pat,w[0].lower())]; return m[n] if len(m)>n else st[s]+d
if MODE=='timeline':
    json.dump(dict(shots=[dict(id=s,dur=round(b-a,3),voice=[0],words=[[x,round(p-a,2),round(q-a,2)] for x,p,q in allw if a-.02<=p<b],end=round(min(b,max([q for x,p,q in allw if a-.02<=p<b]))-a,2)) for s,a,b in shots]),open('timeline.json','w'))
    print(f'{DUR:.1f}s',[(s,round(b-a,2)) for s,a,b in shots]); sys.exit()
# ------------------------------------------------------------------ sound
def under(d): return norm(filt(noise(d),35,260)*lfo(d,.4,.4,1)+.25*filt(noise(d),260,900)*lfo(d,.7,0,1))
def blub(seed=0,f=420):                      # one bubble: a rising chirp
    r=np.random.default_rng(seed); d=.07+r.random()*.09; t=T(d); f=f*(1+r.random()*1.6); return np.sin(2*np.pi*np.cumsum(f*(1+1.1*(t/d)**2))/SR)*np.sin(np.pi*t/d)**.6
def bubbles(d,n,seed=0,f=420):
    r=np.random.default_rng(seed); x=np.zeros(int((d+.3)*SR))
    for i in range(n): b=blub(seed*99+i,f); j=int(r.random()*d*SR); x[j:j+len(b)]+=b*(.3+.7*r.random())
    return norm(verb(x,1.2,.25))
def splash():
    t=T(1.8); return norm(verb(filt(noise(1.8),180,7000)*np.exp(-t*4.5)+.9*filt(noise(1.8),None,240)*np.exp(-t*3),1.6,.3))
def whoosh(d=.7,lo=250,hi=2600): t=T(d)/d; return norm(filt(noise(d),lo,hi)*np.sin(np.pi*t**.8)**2)
def whalesong(d=2.6):
    t=T(d); u=t/d; f=150+130*np.sin(np.pi*u)**2+40*np.sin(2*np.pi*1.3*t)*u; ph=2*np.pi*np.cumsum(f)/SR; return norm(verb((np.sin(ph)+.45*np.sin(2*ph)+.2*np.sin(3*ph))*np.sin(np.pi*u)**.7,3.,.6))
def whistle(seed=0):
    r=np.random.default_rng(seed); d=.32+r.random()*.2; t=T(d); f=3300+1700*np.sin(np.pi*t/d*(1.2+r.random()))+500*np.sin(2*np.pi*13*t); return norm(verb(fade(np.sin(2*np.pi*np.cumsum(f)/SR),.03,.08),1.4,.4))
def clicks(n=14):
    x=np.zeros(int(.6*SR))
    for i in range(n): j=int((.5*(i/n)**1.4)*SR); t=T(.006); x[j:j+len(t)]+=np.sin(2*np.pi*5200*t)*np.exp(-t*900)
    return norm(verb(x,1.0,.3))
def mallet(f,d=1.3):                         # soft marimba, the sound of the happy half
    t=T(d); return verb(fade(np.sin(2*np.pi*f*t)*np.exp(-t*5.5)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*17)+.12*np.sin(2*np.pi*f*2*t)*np.exp(-t*8),.002,.2),2.2,.3)
def bell(f,d=3.): t=T(d); return verb(fade(sum(g*np.sin(2*np.pi*f*m*t)*np.exp(-t*q) for m,g,q in((1,1,1.8),(2.76,.4,3.2),(5.4,.18,6))),.002,.4),3.,.5)
def kick(): t=T(.35); return np.sin(2*np.pi*(46*t+70*(1-np.exp(-t*28))/28))*np.exp(-t*11)
def clunk(seed=0): t=T(.9); r=np.random.default_rng(seed); f=r.uniform(.85,1.15); return norm(verb(np.sin(2*np.pi*58*f*t)*np.exp(-t*9)+.5*np.sin(2*np.pi*233*f*t)*np.exp(-t*16)+.35*filt(r.standard_normal(len(t)),600,4000)*np.exp(-t*45),2.5,.45))
def hum(d): t=T(d); return norm(sum(np.sin(2*np.pi*f*t+k)/(k+1) for k,f in enumerate((55,110,164.8,220,331)))*lfo(d,3,.75,1))
def growl(d=2.6): t=T(d); f=38+16*np.sin(2*np.pi*.35*t)+lfo(d,16,-5,5); ph=2*np.pi*np.cumsum(f)/SR; return norm(verb(fade(filt(np.tanh(3*np.sin(ph)+1.5*np.sin(2.02*ph))*(1+.6*np.sin(2*np.pi*21*t)),28,700),.25,.8),3.,.4))
n2f=lambda m:440*2**((m-69)/12)
def mixdown():
    N=int(DUR*SR); vo=np.zeros(N); mus=np.zeros(N); fx=np.zeros(N)
    def put(b,x,at,g=1.):
        i=int(max(0,at)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    for l in L:
        x=resample_poly(l['a'],SR//1000,l['sr']//1000); x=filt(x,70); x=x*.135/np.sqrt((x[np.abs(x)>.01]**2).mean()); put(vo,S.verb(x,1.3,.07),l['t0'])
    turn=st['edge']; B=60/122; bar=4*B
    # --- the gift: D major, marimba over warm pads, growing with every new wonder
    ch=[(50,57,62,66),(47,54,62,66),(43,50,59,66),(45,52,61,64)]; m0=wd('dive','dive'); k=0; tt=m0
    put(mus,fade(pad(m0+.4,[n2f(x) for x in(38,45,50)],700),.01,.4),0,.07)
    while tt<turn-.1:
        c=ch[k%4]; lv=min(1,.55+k*.06); d=min(bar+.8,turn-tt+.05); quiet=st['glow']-.4<=tt<st['floor']-.6
        put(mus,fade(pad(d,[n2f(x) for x in c]+[n2f(c[2]+12)],1500),.05,.15),tt,.085*lv)
        for q in range(8 if quiet else 16):
            at=tt+q*(B/2 if quiet else B/4)
            if at<turn-.05: put(mus,(bell if quiet else mallet)(n2f(c[[0,2,1,3,2,3,1,2][q%8]]+(24 if q%5==3 or quiet else 12))),at,(.030 if quiet else .052)*lv*(1 if q%4==0 else .72))
        for q in range(4):
            at=tt+q*B
            if not quiet and k>=1 and at<turn-.05:
                put(mus,kick(),at,.15*lv); h=filt(noise(.06),6000)*np.exp(-T(.06)*70); put(mus,h,at+B/2,.028*lv)
        tt+=bar; k+=1
    # --- the turn: everything stops
    put(fx,boom(),turn+.55,.34); put(mus,fade(drone(CARD-turn+1.2,36.7,1.5),.8,1.2),turn+.3,.115)
    put(mus,fade(pad(en['city']-st['city']+1.2,[n2f(x) for x in(38,45,50,53,57)],1100),.3,.5),st['city']-.1,.12); put(fx,boom(),st['city'],.38)
    for s,ns in(('street',(74,69)),('doors',(65,64)),('hand',(62,)),('carve',(74,72,65)),('jacket',(64,))):
        for j,m in enumerate(ns): put(mus,bell(n2f(m)),st[s]+.2+j*.95,.045)
    put(fx,riser(1.5),wd('jacket','wearing',1)-1.35,.07); put(fx,boom(),wd('jacket','wearing',1)-.05,.36); put(fx,heart(st['light2']-wd('jacket','wearing',1),66),wd('jacket','wearing',1)+.3,.26)
    # --- lights
    l1=wd('light1','light',1); put(fx,clunk(1),l1,.46); put(fx,buzz(.35),l1,.05); put(fx,fade(hum(st['light2']-l1),.1,.1),l1+.1,.05)
    a1,a2=wd('light2','another',.4),wd('light2','another',1.4,1); put(fx,clunk(2),a1,.4); put(fx,clunk(3),a2-.12,.44)
    r=np.random.default_rng(4); E=en['light2']-.85
    for j in range(34): u=(j/34)**.6; put(fx,clunk(5+j),a2+.25+(E-a2)*u,.10+.12*u)
    put(fx,riser(max(1.,E-a2+.5)),a2,.13); put(fx,boom(),E+.3,.4)
    put(mus,fade(pad(en['light2']-a2+1.,[n2f(x) for x in(38,50,57,62,65,69)],2200),.3,.6),a2,.15); put(fx,fade(hum(CARD-a2),1.5,.8),a2,.05)
    put(mus,fade(pad(en['gift']-st['gift']+.8,[n2f(x) for x in(38,45,53,56,62)],1200),.3,.5),st['gift'],.10); put(fx,boom(),wd('gift','invitation',2)-.05,.36)
    put(mus,fade(pad(CARD-st['deep']+.4,[n2f(x) for x in(34,46,53,58,62,65)],1700),.5,.5),st['deep'],.12); D=en['deep']-st['deep']
    for k in range(7): put(fx,clunk(60+k),st['deep']+.3+k*(D-.7)/7,.30*(1-.06*k))
    q=[w for w in allw if st['deeper']-.02<=w[1]<CARD]; o=max(x[2] for x in q)+.1        # same moment as the eye in partdeep.js
    put(fx,riser(1.6),o-1.6,.12); put(fx,boom(),o,.55); put(fx,growl(CARD-o+1.2),o+.05,.42); put(fx,heart(CARD-st['deep'],78),st['deep'],.17)
    # --- water and life
    put(fx,fade(under(CARD+1),.02,1.),0,.075)
    put(fx,bubbles(1.2,24,1),.0,.12); put(fx,blub(7,240),wd('hook','breathe',1.6)-.1+.2,.12)
    put(fx,splash(),st['dive']+.02,.36); put(fx,bubbles(1.0,60,2),st['dive']+.1,.15)
    put(fx,bubbles(.9,30,3),st['amaze']+.05,.11); put(fx,whoosh(.9),st['amaze'],.12)
    for k in range(3): put(fx,whoosh(.6),st['free']+.1+k*1.15,.10)
    for k in range(4): put(fx,whistle(k),st['dolph']+.12+k*.42,.07)
    put(fx,clicks(),st['dolph']+.5,.09); put(fx,whoosh(1.0),st['dolph'],.11); put(fx,whistle(9),st['free']+2.,.04)
    put(fx,whalesong(),st['whale']+.15,.17); put(fx,whalesong(1.8),st['whale']+1.9,.07)
    put(fx,bubbles(max(1,en['diver']-st['diver']),40,6,300),st['diver'],.075); put(fx,whoosh(1.0),wd('diver','keep',3)-.1,.16)
    for k in range(9): put(fx,bell(n2f([74,81,78,86,83,76,90,85,81][k])),st['glow']+.1+k*.55,.026)
    put(fx,creak(.8),wd('wonder','human',2.5)+.25,.04); put(fx,whoosh(1.4,120,900),st['ruins'],.11); put(fx,step('street',3),st['floor']+.62,.34); put(fx,whoosh(.9,150,1400),st['floor']+.6,.12)
    for k in range(3): put(fx,step('street',k),st['edge']+.05+k*.33,.13)
    for k in range(7): put(fx,step('wood',k),st['edge']+.95+k*.09,.07)
    put(fx,whoosh(1.6,80,500),st['street'],.13); put(fx,creak(1.6),st['doors']+.2,.13); put(fx,cloth(.5),st['hand']+.2,.10); put(fx,cloth(.5),wd('jacket','wearing',1)+.35,.09)
    env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.42*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1); wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
    mix=np.stack([vo,vo],1)+wide(mus*duck,.011)+wide(fx*(.62+.38*duck),.004); mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.6)[:,None]; sf.write(f'{OUT}/mix.wav',np.tanh(mix*.95),SR)
if MODE=='mix': mixdown(); print('mixed',DUR); sys.exit()
# ------------------------------------------------------------------ captions
import cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; F=lambda s:ImageFont.truetype(FB,s)
caps=[]
for l in L:
    ph=[];cur=[]
    for i,(x,_,_) in enumerate(l['w']):
        cur.append(i)
        if re.search(r'[.?!]$',x) or x.endswith(',') and len(cur)>1: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[]
    for q in ph: k=1 if len(q)<=5 else -(-len(q)//4); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    for j,ix in enumerate(g): caps.append([l['w'][ix[0]][1]-.04,l['w'][ix[-1]][2]+.35 if j==len(g)-1 else l['w'][g[j+1][0]][1]-.04,[l['w'][i][0] for i in ix],[l['w'][i][1] for i in ix]])
for a,b in zip(caps,caps[1:]): a[1]=min(a[1],b[0])
caps[-1][1]+=.5
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
if MODE=='join': open(f'{OUT}/captions.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
KEY=re.compile(r"^(never|breathe|hour|incredible|tank|mask|limits|dolphins|whale|waves|alive|light|ruins|deepest|beautiful|city|abandoned|tall|fingers|carving|jacket|on|another|gift|invitation|never|deeper)$")
_c={}
def cap(words,hot,size):                     # words appear as they are spoken; the current one is bright, key words get a thin frame
    k=(tuple(words),hot,size)
    if k not in _c:
        f=F(size); im=Image.new('RGBA',(W,360),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f)>W-200: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f))/2; y=24+r*size*1.36
            for j in row:
                n=d.textlength(words[j],f)
                if j<=hot:
                    if KEY.match(nz(words[j])): d.rounded_rectangle((x-15,y-4,x+n+15,y+size*1.2),8,fill=(4,40,58,190 if j==hot else 120),outline=(120,236,255,255 if j==hot else 150),width=4)
                    d.text((x,y),words[j],font=f,fill=(255,255,255,255) if j==hot else (214,230,238,205),stroke_width=5,stroke_fill=(2,18,28,235 if j==hot else 170))
                x+=n+d.textlength(' ',f)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
# tilted sign cards: shot -> (moment, text, card colour, tilt, height on screen)
SIGN={'hour':(wd('hour','hour',1.6)-.1,'1 HOUR. NO AIR.',(255,206,74),5,1230),'free':(wd('free','limits',1.7)-.1,'NO LIMITS',(255,112,86),-5,1230),'floor':(st['floor']+.35,'DEEPEST PLACE ON EARTH',(126,224,255),4,1290),'city':(wd('city','city',1.)-.05,'NOT ON ANY MAP',(236,244,246),-4,1290),'doors':(st['doors']+.35,'NOT BUILT FOR HUMANS',(236,244,246),4,1330)}; _s={}
def sign(s,t):
    a,tx,c,r,y=SIGN[s]; u=t-a; z=en[s]-t
    if u<0 or z<0: return None
    q=round(min(1.,u/.16)*(1+.16*max(0,1-abs(u-.17)/.1)),2)
    if q<.05: return None
    if (s,q) not in _s:
        f=F(66); w=int(f.getlength(tx))+90; h=134; im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((28,30,w+28,h+30),22,fill=(0,10,18,110)); d.rounded_rectangle((12,12,w+12,h+12),22,fill=c); d.text((12+w/2,12+h/2),tx,font=f,fill=(10,18,28),anchor='mm')
        im=im.resize((max(2,int(im.width*q)),max(2,int(im.height*q))),Image.LANCZOS).rotate(r,expand=True,resample=Image.BICUBIC); im=im.crop(((im.width-W)//2,0,(im.width-W)//2+W,im.height)) if im.width>W else im; f=np.asarray(im).astype(np.float32); _s[s,q]=(f[...,2::-1],f[...,3:]/255)
    return _s[s,q]+(y,)
# depth counter: passes the deepest point known on Earth and keeps counting
DEP={'dive':(0,6),'hour':(6,9),'amaze':(9,12),'free':(14,18),'dolph':(12,16),'whale':(25,48),'diver':(48,190),'glow':(900,2600),'wonder':(2600,4100),'ruins':(6400,7900),'floor':(10840,10935),'stars':(10935,10935),'edge':(10935,10935),'city':(10935,11420),'street':(11420,11780),'doors':(11780,11790),'hand':(11790,11790),'carve':(11810,11812),'jacket':(11812,11812),'light1':(11812,11812)}
def hud(s,u,t):
    if s=='hook': return None
    f1,f2=F(28),F(62); a='DEPTH'; hot=False
    if s=='hour':
        a='TIME UNDERWATER'; w=[wd('hour','minute',.2),wd('hour','minutes',1.2,1),wd('hour','hour',2.2)]; v=0
        for x,p,q in zip(w,(0,60,600),(60,600,3600)):
            if t>=x-.15: v=int(p+(q-p)*min(1,(t-x+.15)/.55))
        v=f'{v//3600}:{v//60%60:02d}:{v%60:02d}'
    elif s in DEP: p,q=DEP[s]; e=min(1,u*1.25); e=e*e*(3-2*e); v=f'{int(p+(q-p)*e):,} m'; hot=p+(q-p)*e>10936 or s in('city','street')
    else: v='? ? ? ?  m'; hot=True
    k=('hud',a,v,hot)
    if k not in _c:
        if len(_c)>500: _c.clear()
        im=Image.new('RGBA',(W,150),(0,0,0,0)); d=ImageDraw.Draw(im); c=(255,176,64) if hot else (255,255,255); d.text((W/2,24),a,font=f1,fill=c+(225,),anchor='mm',stroke_width=3,stroke_fill=(2,18,28,190)); d.text((W/2,86),v,font=f2,fill=c,anchor='mm',stroke_width=5,stroke_fill=(2,18,28,210)); x=np.asarray(im).astype(np.float32); _c[k]=(x[...,2::-1],x[...,3:]/255)
    return _c[k]
# ------------------------------------------------------------------ picture
V={}
def raw(s,t):
    if s not in V:
        if len(V)>2: V.pop(next(iter(V)))
        V[s]=[cv2.VideoCapture(f'v3d/{s}.mp4'),-1,None]
    c=V[s]; k=max(0,int(round(t*FPS)))
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); lum=g.max(2,keepdims=True); dark=s in DARKS; g=cv2.GaussianBlur(np.maximum(g-(150 if dark else 205),0)*(1 if dark else .5),(0,0),10)
    return f.astype(np.float32)+cv2.resize(g,(W,H))*.6
DARKS={'glow','wonder','floor','stars','light1','light2','gift','deep','deeper'}; SOFT={'hour','glow','ruins','stars','street','carve','deep'}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.30*np.clip(((xx/W*2-1)**2*.5+(yy/H*2-1)**2*.6),0,1))[...,None]
LOGO=Image.open(os.path.join(R_,'assets/storyvoid_logo_round.png')).convert('RGBA').resize((760,760),Image.LANCZOS)
def card(t):
    im=Image.new('RGB',(W,H),(4,6,12)); im.paste(LOGO,((W-760)//2,400),LOGO); d=ImageDraw.Draw(im); d.text((W/2,1290),'WOULD YOU GO DEEPER?',font=F(68),fill=(255,205,64),anchor='mm'); d.text((W/2,1385),'Comment YES or NO',font=F(46),fill=(226,240,244),anchor='mm'); return np.asarray(im)[...,::-1]*min(1,t/.3)
def over(im,ov,y,g=1):
    c,a=ov; h=a.shape[0]; im[y:y+h]=im[y:y+h]*(1-a*g)+c*a*g
def compose(i):
    t=i/FPS
    if t>=CARD: return np.clip(card(t-CARD),0,255).astype(np.uint8)
    n=next(j for j,x in enumerate(shots) if x[1]<=t<x[2]); s,a,b=shots[n]; im=raw(s,t-a)
    if n and s in SOFT and t-a<.24: p,pa,_=shots[n-1]; u=(t-a)/.24; im=im*u+raw(p,t-pa)*(1-u)
    im*=vig; h=hud(s,(t-a)/(b-a),t)
    if CARD-t<.18: im*=(CARD-t)/.18
    if h: over(im,h,1490)
    if s in SIGN and (g:=sign(s,t)): rgb,al,y=g; hh,ww=al.shape[:2]; y-=hh//2; x=(W-ww)//2; im[y:y+hh,x:x+ww]=im[y:y+hh,x:x+ww]*(1-al)+rgb*al
    for c0,c1,ws,ts in caps:
        if c0<=t<c1: over(im,cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),92 if s in('hook','deeper') else 78),200,min(1,(t-c0)/.05))
    return np.clip(im,0,255).astype(np.uint8)
name=f'{OUT}/storyvoid_never_breathe.mp4'; TOT=int(DUR*FPS)
if MODE=='slice':
    k,n=map(int,sys.argv[2].split('/')); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'{OUT}/seg{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(TOT*k//n,TOT*(k+1)//n): ff.stdin.write(compose(i).tobytes())
    ff.stdin.close(); ff.wait(); print('slice',k)
elif MODE=='join':
    n=4; open(f'{OUT}/seg.txt','w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(n)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{OUT}/seg.txt','-i',f'{OUT}/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name],check=True); print('wrote',name,f'{DUR:.1f}s')
elif MODE=='frame':
    for x in sys.argv[2:]: cv2.imwrite(f'{OUT}/f_{x}.jpg',compose(int(float(x)*FPS)))
