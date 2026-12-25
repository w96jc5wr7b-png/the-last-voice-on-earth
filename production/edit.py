"""Cut an episode: voice timing -> depth-parallax camera moves + atmosphere + captions + mix -> MP4.
usage: WORK=dir python edit.py EPISODE [preview]"""
import sys,os,json,subprocess,re,numpy as np,cv2,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import story,sound as S
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import resample_poly
E=int(sys.argv[1]); PREV=len(sys.argv)>2; W_=os.environ['WORK']; os.chdir(W_); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,30; SR=S.SR; rng=np.random.default_rng(E); ep=story.EPISODES[E]; LAST=E==max(story.EPISODES)
# ---------- timeline
t=1.55 if E==3 else .12; L=[]          # part 3 opens on the knocks
for i,(sp,tx,pa,sh) in enumerate(ep['lines']):
    a,sr=sf.read(f'vo/e{E}_{i:02d}.wav'); a=resample_poly(a,SR//1000,sr//1000)
    L.append(dict(sp=sp,tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=json.load(open(f'vo/e{E}_{i:02d}.json')),pa=pa)); t+=len(a)/SR+pa
CARD=t; DUR=t+1.7
shots=[]
for l in L:
    if not shots or shots[-1][0]!=l['sh']: shots.append([l['sh'],max(0,l['t0']-.12),0])
for a,b in zip(shots,shots[1:]): a[2]=b[1]
shots[0][1]=0; shots[-1][2]=CARD
print(f'episode {E}: {DUR:.1f}s, {len(shots)} shots')
V3D=os.environ.get('V3D')              # folder of rendered 3D shots; without it, stills with camera moves
if len(sys.argv)>2 and sys.argv[2]=='timeline':
    env=np.zeros(int(DUR*30)+60)      # loudness of whoever speaks inside the scene, for lips and radio light
    for l in L:
        if l['sp']!='eve' or l['sh'] in story.SPOKEN:
            n=SR//30; x=l['a'][:len(l['a'])//n*n].reshape(-1,n); v=np.sqrt((x**2).mean(1)); v=np.clip(v/(np.percentile(v,92)+1e-6),0,1); i=int(l['t0']*30); env[i:i+len(v)]=v
    json.dump(dict(shots=[dict(id=s,dur=round(b-a,3),voice=[round(float(q),2) for q in env[int(a*30):int(b*30)+12]],words=[[w[0],round(l['t0']+w[1]-a,2),round(l['t0']+w[2]-a,2)] for l in L if l['sh']==s and a<=l['t0']<b for w in l['words']],end=round(max(l['t1'] for l in L if l['sh']==s and a<=l['t0']<b)-a,2)) for s,a,b in shots]),open(f'timeline{E}.json','w')); sys.exit()
# ---------- mix
N=int(DUR*SR); vo=np.zeros(N); mus=np.zeros(N); fx=np.zeros(N)
def put(b,x,at,g=1.):
    i=int(max(0,at)*SR); n=min(len(x),N-i)
    if n>0: b[i:i+n]+=x[:n]*g
rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
for l in L:
    x=l['a']; x=S.filt(x,75); s=l['sp']
    if s.endswith('_radio') or s=='dan_whisper': x=S.radio(x)
    elif s=='dan_wrong': x=S.radio(x*.8+S.pitch(x,-5)*.8+.3*S.pitch(x,-12),1.2); x=S.verb(x,2.5,.3)
    elif s=='dan': x=S.verb(x,1.4,.15)
    x=x*.13/rms(x)*(.85 if s=='dan_whisper' else 1); put(vo,x,l['t0'])
    if s!='eve' and s!='dan': put(fx,S.click(),l['t0']-.14,.12); put(fx,S.static(l['t1']-l['t0']+.5),l['t0']-.25,.022)
span={}
for s,a,b in shots: span.setdefault(s,(a,b))
def bed(f,ids,g):
    for s,a,b in shots:
        if s in ids: d=b-a+.5; put(fx,S.fade(f(d),.25,.45),a-.1,g)
at=lambda i:L[i]['t0']; end=lambda i:L[i]['t1']
A2,C3,E3,G3,A3,C4,D4,E4,F4,G4,A4=110,130.8,164.8,196,220,261.6,293.7,329.6,349.2,392,440
if E==1:
    put(mus,S.fade(S.drone(CARD+1.2),.05,1.),0,.075)
    bed(S.wind,{'1a','1d','1e'},.11); bed(S.room,{'1b','1c','1f','1g','1h','1i','1j'},.03); bed(S.rain,{'1k','1l'},.05); bed(S.static,{'1g'},.035)
    put(fx,S.boom(),end(0)-.75,.30); put(fx,S.boom(),at(4)-.1,.24); put(fx,S.creak(),at(5)-.3,.07)
    for k,f in enumerate((A3,E4,C4,A3)): put(mus,S.piano(f,3.5,.5),at(1)+k*2.1,.09)
    for k,f in enumerate((E4,C4,A3)): put(mus,S.piano(f,3.5,.5),at(8)+k*.9,.13)
    put(fx,S.riser(2.2),at(11)-2.4,.10); put(fx,S.heart(CARD-at(9)),at(9),.22); put(fx,S.boom(),end(11)-.1,.42)
elif E==2:
    put(mus,S.fade(S.drone(CARD+1.2,38.9,1.6),.05,1.),0,.085)
    bed(S.rain,{'2a','2b'},.07); bed(S.room,{'2c','2d','2e','2f','2g','2h','2i','2j'},.035)
    put(fx,S.boom(),.05,.28); V3D or (put(fx,S.click(),end(2)-.1,.2),put(fx,S.creak(1.6),at(4)+.8,.08)); put(fx,S.boom(),end(5)-.2,.32); put(fx,S.boom(),end(6)-.15,.26)
    put(fx,S.heart(CARD-at(5),82),at(5),.20); put(fx,S.riser(1.6),at(8)-1.5,.07)
    put(fx,S.knocks(),end(8)+.35,.55); put(fx,S.boom(),end(9)+.05,.42)
else:
    k3=at(0); mid=at(7)
    put(mus,S.fade(S.drone(mid+.6,38.9,1.6),.05,.6),0,.08); put(fx,S.knocks(),.0,.5)
    bed(S.room,{'3a','3c','3e','3f'},.03); bed(S.static,{'3d','3l'},.03); bed(S.static,{'3c','3k'},.014)
    for k,f in enumerate((A3,C4,E4)): put(mus,S.piano(f,3.,.5),at(1)+k*.7,.12)
    put(fx,S.boom(),at(3)-.1,.30); put(fx,S.boom(),end(4)-.4,.26); put(fx,S.riser(2.6),mid-2.2,.12); V3D or put(fx,S.creak(1.4),mid+.1,.12)
    q=(at(11)-mid)/4+.05
    for k,c in enumerate(((A2,E3,A3,C4),(F4/4,C3,F4/2,A3),(C3,G3,C4,E4),(G3/2,D4/2,G3,D4))): put(mus,S.pad(q+1.0,c),mid+.35+k*q,.11)
    for k,f in enumerate((A4,G4,E4,C4,E4,G4)): put(mus,S.piano(f,3.,.5),at(8)+k*1.35,.11)
    V3D or put(fx,S.boom(),at(9)+.9,.28); V3D or bed(S.city,{'3j'},.10)
    put(mus,S.fade(S.drone(DUR-at(11),38.9,1.8),.4,1.),at(11)-.1,.10); put(fx,S.boom(),end(12)+(.55 if V3D else .05),.42)
put(fx,S.boom(),CARD+.05,.12)
if V3D:                                # every sound below has a matching move in blocky/partN.js
    st={x:a for x,a,b in reversed(shots)}
    def walk(s,t0,t1,kind,g,ph0=0.,rate=5.2):       # a foot lands each time the legs are fully apart
        k=0
        while (tt:=(np.pi/2+k*np.pi-ph0)/rate)<t1-t0: put(fx,S.step(kind,k),st[s]+t0+tt,g*(1 if k%2 else .85)); k+=1
    import re as _re
    dur={x:b-a for x,a,b in shots}; fin={x:max(l['t1'] for l in L if l['sh']==x)-a for x,a,b in shots}
    def wd(s_,pat,d):              # when a word is spoken, counted from the start of its shot (same rule as part2.js)
        for l in L:
            if l['sh']==s_:
                for w in l['words']:
                    if _re.search(pat,w[0].strip().lower()): return l['t0']+w[1]-st[s_]
        return d
    if E==1:
        walk('1a',0,1.75,'street',.26); put(fx,S.paper(1.6),st['1a']+.6,.035)
        put(fx,S.cloth(.7),st['1b']+.42,.13); put(fx,S.beep(1200,.09),st['1b']+2.6,.05); put(fx,S.beep(1200,.09),st['1b']+2.8,.05)
        put(fx,S.creak(1.2),st['1c']+.15,.035); walk('1c',1.75,2.85,'wood',.24)
        put(fx,S.beep(420,.13),st['1d']+.22,.09); put(fx,S.beep(420,.13),st['1d']+.42,.09); put(fx,S.cloth(.5),st['1d']+1.25,.07); put(fx,S.tvon(),st['1d']+2.4,.28); put(fx,S.buzz(.5),st['1d']+2.4,.05)
        bed(S.rain,{'1e','1g','1h','1j'},.03); walk('1e',0,1.9,'wet',.22)
        for i,o in enumerate([4,0,8,2,6,1,7,3,5]): put(fx,S.tvon(i),st['1e']+.12+o*.12,.15)
        put(fx,S.click(),st['1f']+.03,.22); walk('1f',0,2.0,'wood',.24); put(fx,S.paper(.5),st['1f']+1.1,.05); put(fx,S.cloth(.5),st['1f']+3.8,.08)
        for k in range(9): put(fx,S.click(),st['1g']+.25+k*.33,.05)
        put(fx,S.cloth(.5),st['1h']+1.4,.07); put(fx,S.cloth(.6),st['1j']+1.95,.12); walk('1j',2.0,3.15,'wood',.2); put(fx,S.cloth(.9),st['1k']+.6,.10); walk('1k',.6,1.5,'wood',.13)
        put(fx,S.thunder(),st['1l']+1.78,.34); put(fx,S.buzz(1.7),st['1l'],.03); walk('1l',2.35,2.95,'wet',.24)
    if E==2:
        e=fin['2b']; c1=min(e*.42,wd('2b','^and',e*.55)-.05); c2=wd('2b','for|you',e*.85)+.25
        for k in range(4): walk('2b',c1,c1+.9,'wet',.13,k*1.7)
        put(fx,S.click(),st['2b']+c1+.95,.2); put(fx,S.click(),st['2b']+c1+1.06,.16); put(fx,S.boom(),st['2b']+c1+.9,.2); put(fx,S.cloth(.5),st['2b']+c2+.1,.08)
        e=fin['2c']; c=wd('2c','curtains',e*.55); put(fx,S.cloth(.85),st['2c']+c-.35,.26); put(fx,S.cloth(.4),st['2c']+.2,.07); c=wd('2c','lights|light',e*.8); put(fx,S.click(),st['2c']+c+.22,.42); put(fx,S.buzz(.35),st['2c']+c+.2,.04)
        c=max(.75,wd('2e','there',1.0)-.12); U=dur['2e']-c; put(fx,S.buzz(U),st['2e']+c,.035); put(fx,S.creak(max(1.2,U*.6)),st['2e']+c+U*.2,.2); put(fx,S.fade(S.drone(U,34,2.),.6,.3),st['2e']+c,.12)
        for k in range(5): put(fx,S.drip(k),st['2e']+c+.35+k*.77,.07)
        walk('2f',0,1.7,'wood',.24); e=fin['2f']; c=wd('2f','building',e*.55)-.2; put(fx,S.cloth(.5),st['2f']+1.55,.08); put(fx,S.cloth(.4),st['2f']+c+min((dur['2f']-c)*.62,wd('2f','basement',e)+.1-c),.09)
        e=fin['2g']; c=wd('2g','there|were',e*.5); put(fx,S.cloth(.7),st['2g']+.25,.1); put(fx,S.creak(.7),st['2g']+.35,.05); put(fx,S.click(),st['2g']+max(1.0,c-.15),.3); put(fx,S.boom(),st['2g']+c+.25,.25); bed(S.static,{'2g','2h','2d'},.016)
        walk('2h',.2,1.5,'wood',.2)
        for k in range(3): put(fx,S.rattle(k),end(8)+.36+k*.52,.16)
        put(fx,S.creak(.5),end(9)+.93,.13); put(fx,S.rattle(5),end(9)+1.0,.14); put(fx,S.rattle(6),end(9)+1.35,.10)
    if E==3:
        for k in range(3): put(fx,S.rattle(k),k*.52+.01,.16)
        put(fx,S.cloth(.5),1.45,.09); put(fx,S.knocks(3,.42),st['3b']+.35,.26); put(fx,S.cloth(.4),st['3b']+1.6,.05); put(fx,S.cloth(.6),st['3c'],.09)
        c=fin['3d']+.12; put(fx,S.buzz(c-wd('3d',"don",c*.45)),st['3d']+wd('3d',"don",c*.45),.05); put(fx,S.boom(),st['3d']+c+.27,.42); put(fx,S.click(),st['3d']+c+.28,.35); put(fx,S.rattle(3),st['3d']+c+.29,.14); walk('3d',c+.15,c+.6,'wood',.18)
        y=st['3e']+wd('3e','you',fin['3e']*.55); put(fx,S.tvon(),y,.26); put(fx,S.buzz(.5),y,.04)
        ev=wd('3f','every',.6)
        for k,o in enumerate((.12,ev-.1,ev+.12,ev+.34)): put(fx,S.tvon(k),st['3f']+o,.2)
        me=st['3f']+wd('3f','for',fin['3f']*.85)-.12; put(fx,S.tvon(),me,.3); put(fx,S.boom(),me,.24)
        put(fx,S.fade(S.drone(dur['3l'],31,2.4),.3,.2),st['3l'],.2); put(fx,S.creak(1.4),st['3l']+.4,.05); walk('3l',.2,1.1,'wood',.18)
        o=wd('3g','opened|open',.5); put(fx,S.rattle(4),st['3g']+.03,.2); put(fx,S.click(),st['3g']+max(.05,o-.12),.35); put(fx,S.creak(1.3),st['3g']+o,.16); put(fx,S.boom(),st['3g']+o+.15,.3); put(fx,S.fade(S.wind(2.2),.15,1.4),st['3g']+o,.10); walk('3g',o,o+.8,'wood',.2)
        bed(S.rain,{'3h'},.012); c3=max(wd('3h',"we've|weve",fin['3h']*.4)+1.15,fin['3h']-.75); put(fx,S.cloth(.5),st['3h']+c3,.10)
        n=wd('3i','nobody',fin['3i']*.45); I=[w[1]+l['t0']-st['3i'] for l in L if l['sh']=='3i' for w in l['words'] if _re.match(r'i\b',w[0].strip().lower())]; me=I[-1] if I else fin['3i']*.8
        for k in range(7): put(fx,S.paper(.35),st['3i']+n+.05+k*.085,.09)
        put(fx,S.paper(.4),st['3i']+me-.28,.16); put(fx,S.boom(),st['3i']+me,.36)
        c=wd('3j','whole',fin['3j']*.4)-.02; put(fx,S.cloth(.4),st['3j']+.2,.12); put(fx,S.riser(min(1.2,c)),st['3j']+max(0,c-1.2),.08); put(fx,S.boom(),st['3j']+c,.3); put(fx,S.fade(S.city(dur['3j']-c+.3),.12,.4),st['3j']+c,.13); put(fx,S.cloth(.6),st['3j']+c+.05,.10)
        z=st['3k']; put(fx,S.tvon(2),z+wd('3k','still',1.4),.16); put(fx,S.creak(.95),z+fin['3k']-.35,.18); put(fx,S.rattle(5),z+fin['3k']+.56,.2); put(fx,S.click(),z+fin['3k']+.56,.3)
env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.45*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1)
wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
mix=np.stack([vo,vo],1)+wide(mus*duck,.011)+wide(fx*(.65+.35*duck),.004)
mix*=np.minimum(1,(DUR-np.arange(N)/SR)/.5)[:,None]; mixf=f'{OUT}/e{E}_mix.wav'
if os.environ.get('SEG','0')[0]=='0': sf.write(mixf,np.tanh(mix*.95),SR)
# ---------- captions
FB=os.environ.get('CAPFONT','/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'); f1=ImageFont.truetype(FB,66)
def groups(l):
    w=l['tx'].split(); a=l['words']; n=len(w)
    if len(a)==n: ts=[(x[1],x[2]) for x in a]
    else:
        c=np.cumsum([0]+[len(x)+1 for x in w])/sum(len(x)+1 for x in w); d=l['t1']-l['t0']; ts=[(c[i]*d,c[i+1]*d) for i in range(n)]
    ph=[];cur=[]                       # phrases at punctuation, then even chunks of at most 6 short / 5 words
    for i,x in enumerate(w):
        cur.append(i)
        if re.search(r'[.?!]$',x) or x.endswith(',') and len(cur)>1: ph.append(cur);cur=[]
    if cur: ph.append(cur)
    g=[]
    for q in ph:
        k=1 if len(q)<=6 else -(-len(q)//5); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    return w,ts,g
caps=[]
for l in L:
    w,ts,g=groups(l)
    for j,ix in enumerate(g):
        b=ts[ix[-1]][1]+.25 if j==len(g)-1 else ts[g[j+1][0]][0]; caps.append((l['t0']+ts[ix[0]][0]-.04,l['t0']+b,[w[i] for i in ix],[l['t0']+ts[i][0] for i in ix],l['sp']))
caps=[(c[0],min(c[1],caps[i+1][0]) if i+1<len(caps) else c[1],*c[2:]) for i,c in enumerate(caps)]
CAPY={'1a':900}      # captions sit clear of the subject in these shots
CAPY3={'1a':lambda u:900 if u<1.75 else 1330,'1b':lambda u:1330 if u<2.55 else 1560,'2d':lambda u:1540,'2f':lambda u:1560,'2g':lambda u:1500,'2h':lambda u:1540,'3c':lambda u:1560 if u<2.1 else 1330,'3d':lambda u:1560,'3f':lambda u:1440,'3i':lambda u:1470,'3k':lambda u:1130 if u<2.9 else 1560 if u<6.5 else 1080}   # same for 3D shots, by time inside the shot
def srt(x): return f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
open(f'{OUT}/e{E}.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps)))
_c={}
def cap(words,hot,sp):
    k=(tuple(words),hot,sp)
    if k not in _c:
        im=Image.new('RGBA',(W,260),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]; 
        for i,x in enumerate(words):
            if rows[-1] and d.textlength(' '.join(words[j] for j in rows[-1])+' '+x,f1)>W-190: rows.append([])
            rows[-1].append(i)
        for r,row in enumerate(rows):
            x=(W-d.textlength(' '.join(words[j] for j in row),f1))/2
            for j in row:
                col=(255,196,84) if j==hot else ((190,232,240) if sp!='eve' else (255,255,255))
                d.text((x,20+r*84),words[j],font=f1,fill=col,stroke_width=6,stroke_fill=(0,0,0,230)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
# ---------- picture
def load(s):
    f=f'img/final/{s}.png'; im=cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(im,(0,0),2.2); im=cv2.addWeighted(im,1.45,b,-.45,0)
    d=cv2.resize(cv2.imread(f'img/depth/{s}.png',0),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    return im,cv2.GaussianBlur(cv2.dilate(d,np.ones((9,9))),(0,0),9)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=W/2,H/2; vig=(1-.34*np.clip(((xx-cx)/cx)**2*.5+((yy-cy)/cy)**2*.6,0,1))[...,None]
class Parts:
    def __init__(s,n): s.p=rng.random((n,5)).astype(np.float32)
PR=Parts(260).p; fogn=cv2.resize(rng.random((14,16)).astype(np.float32),(W*2,H),interpolation=cv2.INTER_CUBIC); fogn=cv2.GaussianBlur(fogn,(0,0),60); fogn=(fogn-fogn.min())/np.ptp(fogn)
GR=[(rng.standard_normal((H//2,W//2)).astype(np.float32)*3.8) for _ in range(8)]
def atmos(im,kind,t,q):
    if kind=='rain':
        o=np.zeros((H,W),np.uint8)
        for a,b,c,d,e in PR[:200]:
            y=((b+t*(1.5+c*1.3))%1.15-.08)*H; x=a*W+(y*.05); n=40+c*90; cv2.line(o,(int(x),int(y)),(int(x+n*.05),int(y+n)),int(35+70*c),1+int(d>.8),cv2.LINE_AA)
        return cv2.add(im,cv2.cvtColor(cv2.GaussianBlur(o,(3,3),0),cv2.COLOR_GRAY2BGR))
    if kind in('dust','gold'):
        o=np.zeros((H//2,W//2,3),np.uint8); col=(70,150,230) if kind=='gold' else (120,125,125)
        for a,b,c,d,e in PR[:90 if kind=='gold' else 55]:
            x=((a+.02*np.sin(t*.7+e*9)+t*.01*(d-.5))%1)*W/2; y=((b-t*(.012+.02*c))%1)*H/2; g=.45+.55*np.sin(t*1.3+e*20)
            cv2.circle(o,(int(x),int(y)),1+int(c*2.6),tuple(int(v*max(0,g)) for v in col),-1,cv2.LINE_AA)
        return cv2.add(im,cv2.resize(cv2.GaussianBlur(o,(0,0),1.3),(W,H)))
    if kind=='fog':
        o=int(t*26)%W; f=(fogn[:,o:o+W]*(.25+.45*yy/H))[...,None]*.42; return (im*(1-f)+np.array([172,166,156],np.float32)*f).astype(np.uint8)
    if kind=='glitch':
        z=im.copy(); fl=1-.10*(np.sin(t*37)*np.sin(t*11)>.45); 
        if (t*1.35)%1<.10:
            for _ in range(5): y=rng.integers(0,H-90); n=rng.integers(12,80); z[y:y+n]=np.roll(z[y:y+n],int(rng.integers(-45,45)),1)
        return (z*fl).astype(np.uint8)
    return im
cache={}
def frame3d(s,t):
    if s not in cache:
        if len(cache)>1: cache.pop(next(iter(cache)))
        c=cv2.VideoCapture(f'{V3D}/{s}.mp4'); cache[s]=[c,-1,None]
    c=cache[s]; k=int(round(t*FPS))
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-165,0),(0,0),9)*.55      # soft bloom on bright lights
    return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8))
def frame(s,a,b,t):
    if V3D: return frame3d(s,t-a)
    if s not in cache:
        if len(cache)>3: cache.pop(next(iter(cache)))
        cache[s]=load(s)
    im,d=cache[s]; mv,kind=story.SHOTS[s][1:]; q=(t-a)/max(.1,b-a); e=q*q*(3-2*q)*.35+q*.65
    z=1.055+.075*(1-e if mv=='out' else e); px=(e-.5)*34*(1 if mv=='right' else .45); hx,hy=np.sin(t*.9+E)*3.2,np.sin(t*1.25+1)*3.
    k=(z-1.055)*.9*(d-.35)     # nearer pixels grow faster than far ones
    s_=1/(z+k); mx=(xx-cx)*s_+cx-px*(.3+d)-hx; my=(yy-cy)*s_+cy-hy
    return atmos(cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),kind,t,q)
SOFT={'1b','1c','1f','1g','1i','1j','2d','2e','2f','2g','3b','3c','3i','3k'}      # a change of time or place melts in; everything else is a straight cut
LOGO=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/storyvoid_logo_round.png')).convert('RGBA').resize((860,860),Image.LANCZOS)
def card(t):
    im=Image.new('RGB',(W,H),(4,6,12)); im.paste(LOGO,((W-860)//2,430),LOGO); d=ImageDraw.Draw(im)
    x='THE END' if LAST else f"PART {E+1}: {story.EPISODES[E+1]['name'].upper()}"; f=ImageFont.truetype(FB,50)
    d.text((W/2,1400),x,font=f,fill=(240,196,116),anchor='mm'); return np.asarray(im)[...,::-1]*min(1,t/.35)
name=f'{OUT}/storyvoid_last_voice_e{E}{"_preview" if PREV else ""}.mp4'
SEG=os.environ.get('SEG')              # 'k/n' renders one slice without sound, 'join/n' puts the slices and the mix together
if SEG and SEG.startswith('join'):
    n=int(SEG[5:]); open(f'{OUT}/e{E}_seg.txt','w').write(''.join(f"file 'e{E}_seg{k}.mp4'\n" for k in range(n)))
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{OUT}/e{E}_seg.txt','-i',f'{OUT}/e{E}_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name],check=True); print('wrote',name); sys.exit()
if SEG and not PREV:
    k,n=map(int,SEG.split('/')); F=int(DUR*FPS); R=range(F*k//n,F*(k+1)//n)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'{OUT}/e{E}_seg{k}.mp4'],stdin=subprocess.PIPE)
elif not PREV:
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',f'{OUT}/e{E}_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','libx264','-preset','fast','-crf','22','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name],stdin=subprocess.PIPE)
def compose(i):
    t=i/FPS
    if t>=CARD: im=card(t-CARD).astype(np.float32)
    else:
        n=next(j for j,x in enumerate(shots) if x[1]<=t<x[2]); s,a,b=shots[n]; im=frame(s,a,b+.2,t).astype(np.float32)
        if not V3D and n+1<len(shots) and b-t<.2: s2,a2,b2=shots[n+1]; u=1-(b-t)/.2; im=im*(1-u)+frame(s2,a2,b2+.2,t)*u
        if V3D and n and s in SOFT and t-a<.27: p,pa,_=shots[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+frame3d(p,t-pa).astype(np.float32)*(1-u)
        im*=vig
        if CARD-t<.25: im*=(CARD-t)/.25
        for c0,c1,ws,ts,sp in caps:
            if c0<=t<c1: rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),sp); y=(CAPY3.get(s,lambda u:1330)(t-a) if V3D else CAPY.get(s,1330)); im[y-60:y+200]=im[y-60:y+200]*(1-(.72 if s=='3i' else 0)*al.max()*np.clip(np.minimum(np.arange(260),259-np.arange(260))/70,0,1)[:,None,None]); im[y:y+260]=im[y:y+260]*(1-al)+rgb*al
    im+=cv2.resize(GR[i%8],(W,H))[...,None]*(.45 if V3D else 1); return np.clip(im,0,255).astype(np.uint8)
if __name__=='__main__':
    if PREV:
        idx=[int(((a+b)/2)*FPS) for _,a,b in shots]+[int((CARD+.9)*FPS)]; cv2.imwrite(f'{OUT}/e{E}_sheet.jpg',np.vstack([np.hstack([cv2.resize(compose(i),(270,480)) for i in (idx+[idx[-1]]*5)[r:r+5]]) for r in range(0,len(idx),5)]))
    else:
        for i in (R if SEG else range(int(DUR*FPS))): ff.stdin.write(compose(i).tobytes())
        ff.stdin.close(); ff.wait(); print('slice' if SEG else 'wrote',SEG or name)
