"""Cut a part of FOUR PEOPLE ARE HOME: voice timing -> rendered 3D shots + captions + score + effects -> MP4.
usage: WORK=dir python edit.py PART timeline|mix|sheet|video      (V3D=folder of shots, OUT=folder for results)
Effects: real CC0 recordings from FSD50K (sfx.json lists each one) plus the synthesised ones in production/sound.py."""
import sys,os,json,re,subprocess,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../production')]
import story,sound as S
from scipy.signal import resample_poly
E,MODE=int(sys.argv[1]),sys.argv[2]; os.chdir(os.environ['WORK']); OUT=os.environ.get('OUT','out'); os.makedirs(OUT,exist_ok=True); V3D=os.environ.get('V3D',f'v{E}')
W,H,FPS,SR=1080,1920,30,S.SR; ep=story.EPISODES[E]; LAST=E==max(story.EPISODES)
t=.55 if E==1 else .12; L=[]
for i,(sp,tx,pa,sh) in enumerate(ep['lines']):
    a,sr=sf.read(f'vo/f{E}_{i:02d}.wav'); a=resample_poly(a,SR//1000,sr//1000); ws=json.load(open(f'vo/f{E}_{i:02d}.json'))
    L.append(dict(i=i,sp=sp,tx=tx,sh=sh,a=a,t0=t,t1=t+len(a)/SR,words=ws,pa=pa)); t+=len(a)/SR+pa
CARD=t; DUR=t+1.7; shots=[]
for l in L:
    if not shots or shots[-1][0]!=l['sh']: shots.append([l['sh'],max(0,l['t0']-.14),0])
for a,b in zip(shots,shots[1:]): a[2]=b[1]
shots[0][1]=0; shots[-1][2]=CARD; st={s:a for s,a,b in shots}; dur={s:b-a for s,a,b in shots}
base=lambda sp:sp.split('_')[0] if sp!='ava_house' else 'house'
if MODE=='timeline':
    env=np.zeros(int(DUR*30)+60)
    for l in L:
        if l['sp']!=story.NARRATOR or l['sh'] in story.SPOKEN:
            n=SR//30; x=l['a'][:len(l['a'])//n*n].reshape(-1,n); v=np.sqrt((x**2).mean(1)); v=np.clip(v/(np.percentile(v,92)+1e-6),0,1); i=int(l['t0']*30); env[i:i+len(v)]=v
    json.dump(dict(shots=[dict(id=s,dur=round(b-a,3),voice=[round(float(q),2) for q in env[int(a*30):int(b*30)+12]],words=[[w[0],round(l['t0']+w[1]-a,2),round(l['t0']+w[2]-a,2),base(l['sp']),l['i']] for l in L if l['sh']==s for w in l['words']],end=round(max(l['t1'] for l in L if l['sh']==s)-a,2)) for s,a,b in shots]),open(f'home{E}.json','w'))
    print(f'part {E}: {DUR:.1f}s',{s:round(b-a,1) for s,a,b in shots}); sys.exit()
def wd(s,pat,d,sp=None):                   # when a word is spoken, counted from the start of its shot (same rule as home.js)
    for l in L:
        if l['sh']==s and (not sp or base(l['sp'])==sp):
            for w in l['words']:
                if re.search(pat,w[0].strip().lower()): return l['t0']+w[1]-st[s]
    return d
def span(s,sp):
    l=next(l for l in L if l['sh']==s and base(l['sp'])==sp); return l['t0']+l['words'][0][1]-st[s],l['t0']+l['words'][-1][2]-st[s]
end=lambda s:max(l['t1'] for l in L if l['sh']==s)-st[s]
# ------------------------------------------------------------------ sound
def mix():
    N=int(DUR*SR); vo,mus,fx=np.zeros(N),np.zeros(N),np.zeros(N); LIB=json.load(open(f'{HERE}/sfx.json')); C={}
    def put(b,x,at,g=1.):
        i=int(max(0,at)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    def R(name,k=0):                       # a real recording, cut to the listed moment, peak at 1
        q=LIB[name]; c=q['cuts'][k%len(q['cuts'])]; key=(name,k%len(q['cuts']))
        if key not in C:
            a,sr=sf.read(f"sfxraw/{q['id']}.wav"); a=a.mean(1) if a.ndim>1 else a; a=resample_poly(a[int(c[0]*sr):int(c[1]*sr)],160,147) if sr==44100 else a; a=S.filt(a,q.get('lo',60),q.get('hi')); C[key]=S.fade(S.norm(a),.004,min(.12,len(a)/SR*.3))
        return C[key]
    def loop(name,d):
        x=R(name); n=int(d*SR); f=int(.6*SR); y=x.copy(); 
        while len(y)<n: y=np.concatenate([y[:-f],y[-f:]*np.linspace(1,0,f)+x[:f]*np.linspace(0,1,f),x[f:]])
        return S.fade(y[:n],.3,.4)
    def bed(name,ids,g):
        for s,a,b in shots:
            if s in ids: put(fx,loop(name,b-a+.35),a-.1,g)
    def walk(s,t0,t1,g,rate=5.2,name='step'):
        k=0
        while (tt:=(np.pi/2+k*np.pi)/rate)<t1-t0: put(fx,R(name,k),st[s]+t0+tt,g*(1 if k%2 else .8)); k+=1
    def chime(at,g=.10,low=0):             # the three notes the house plays before it speaks
        for k,f in enumerate((659.3,784,1046.5)): put(fx,S.verb(S.fade(sum(np.sin(2*np.pi*f*(.5 if low else 1)*m*S.T(1.1))*np.exp(-S.T(1.1)*(4+2*m))/m**1.6 for m in(1,2,3)),.003,.2),1.6,.35),at+k*.13,g)
    rms=lambda x:np.sqrt((x[np.abs(x)>.01]**2).mean()+1e-9)
    for l in L:
        x=S.filt(l['a'],75); b=base(l['sp']); g=1
        if b=='house':                     # Ava's own voice, through a ceiling speaker in an empty hall
            n=len(x); d=int(.011*SR); y=x.copy(); y[d:]+=.55*x[:-d]; x=S.verb(S.filt(y,240,5200),1.7,.30); g=1.05
        elif l['sp']=='theo_whisper': x=S.verb(S.filt(x,170),1.1,.16); g=.8
        elif b in('dad','theo'): x=S.verb(x,.9,.10)
        put(vo,x*.13/rms(x)*g,l['t0'])
    piano=lambda f,at,g=.1,v=.5: put(mus,S.piano(f,3.2,v),at,g)
    A2,C3,E3,F3,G3,A3,B3,C4,D4,E4,F4,G4,A4,B4,C5,E5=110,130.8,164.8,174.6,196,220,246.9,261.6,293.7,329.6,349.2,392,440,493.9,523.3,659.3
    if E==1:
        # score: a small lullaby that keeps losing a note, then a drone under the night
        for k,f in enumerate((A4,C5,E5,C5)): piano(f,.15+k*.52,.10)
        for k,f in enumerate((A3,E4,A4,G4)): piano(f,st['1b']+.1+k*.62,.09)
        for k,w in enumerate(('^dad','^mom','^grandma|^gran','^my|^little|^brother','^and')): piano((A3,C4,E4,G4,B3)[k],st['1c']+wd('1c',w,k*.9),.15)
        n0=st['1g']-.4; put(mus,S.fade(S.drone(st['1d']-.3,55,.5),.3,1.),.0,.035); put(mus,S.fade(S.drone(n0-st['1d'],49,.9),.8,.6),st['1d'],.05); put(mus,S.fade(S.drone(CARD-n0+.3,38.9,1.7),1.2,.25),n0,.085)
        for k,f in enumerate((E4,C4,A3)): piano(f,st['1e']+k*.55,.08)
        bed('night',{'1b'},.05); bed('fridge',{'1e','1f'},.035); bed('fridge',{'1c','1d'},.012); bed('fridge',{'1g','1h','1i','1j','1k'},.02); bed('clock',{'1f'},.06); bed('clock',{'1g'},.028)
        # 1a portrait: timer beeps, flash
        for k in(.12,.42,.66): put(fx,S.beep(1650,.07),k,.045)
        put(fx,R('click'),.93,.35); put(fx,R('swish'),.95,.10); put(fx,S.boom(),st['1a']+1.55,.10)
        # 1b lights go out one by one, then the chime
        h0,h1=span('1b','house'); cut=h0-.55
        for i in range(4): put(fx,R('click'),st['1b']+.75+i*(cut-1.15)/4,.30)
        chime(st['1b']+h0-.52); fo=wd('1b','four|4',h0+1,'house'); put(fx,S.boom(),st['1b']+fo,.24)
        for k in range(1,4): put(fx,S.beep(1250+k*110,.05),st['1b']+h0-.2+k*(fo-h0+.2)/4,.045)
        # 1c doors
        cs=[max(0,wd('1c',w,k*.9)-.1) for k,w in enumerate(('^dad','^mom','^grandma|^gran','^my|^little|^brother','^and'))]; cs[0]=0
        for c in cs[1:]: put(fx,R('swish'),st['1c']+c-.05,.05)
        put(fx,R('shut'),st['1c']+cs[4]-.05,.28); put(fx,S.buzz(.7),st['1c']+end('1c')+.1,.07)
        # 1d
        d0,d1=span('1d','dad'); walk('1d',0,.9,.26); c1,c2=d0-.22,d1+.45
        for k in range(int(c1/.35)): put(fx,R('tool',k),st['1d']+.2+k*.35,.07)
        put(fx,S.cloth(.45),st['1d']+c1,.09); put(fx,S.cloth(.5),st['1d']+c2+.35,.07)
        for k in range(3): put(fx,R('tool',k),st['1d']+c2+.1+k*.42,.06)
        # 1e forks land when a hand comes back down to its plate (same clock as eat() in part_home1.js)
        for i,p in enumerate((1.5,1.75,1.95,1.35)):
            k=0
            while (tt:=k*p-i*.43)<dur['1e']-.05:
                if tt>.05: put(fx,R('fork',k+i),st['1e']+tt,.13+.03*(i%2))
                k+=1
        put(fx,R('plate'),st['1e']+.7,.12)
        # 1f silence: one last fork, the clock, then the lamp
        put(fx,R('putfork'),st['1f']+.06,.30); c3=end('1f'); put(fx,S.buzz(dur['1f']-c3),st['1f']+c3+.12,.10); put(fx,S.boom(),st['1f']+c3+.1,.16)
        # 1g
        h0,h1=span('1g','house'); put(fx,R('click'),st['1g']+h0-.43,.22); chime(st['1g']+h0-.40,.075); put(fx,S.cloth(.8),st['1g']+h0+.4,.12); put(fx,S.boom(),st['1g']+wd('1g','four|4',h0+1,'house'),.20)
        # 1h the door
        o=st['1h']+1.25; walk('1h',0,.85,.2,name='barefoot'); put(fx,R('knob'),o-.06,.26); put(fx,R('creak'),o+.02,.34); put(fx,S.riser(1.2),o-1.2,.05); put(fx,S.boom(),o+.02,.22); put(fx,R('floor'),st['1h']+max(2.05,end('1h')-.25)+.05,.16)
        # 1i-1k
        put(fx,S.heart(CARD-st['1i']-1.2,70),st['1i'],.20); put(fx,S.static(dur['1i']),st['1i'],.008); put(fx,R('floor'),st['1i']+1.2,.10)
        put(fx,S.cloth(.4),st['1j']+.1,.05); put(fx,S.riser(2.2),st['1k']+end('1k')-1.9,.09); c=st['1k']+end('1k')+.3; put(fx,S.cloth(.3),c+.24,.16); put(fx,S.boom(),c+.32,.42); put(fx,S.norm(S.riser(.5)),c-.18,.05)
        put(fx,S.buzz(.28),c+1.1,.09); put(fx,R('click'),c+1.35,.55); put(fx,R('sub'),c+1.33,.40)
    put(fx,S.boom(),CARD+.05,.10)
    env=np.convolve(np.abs(vo)[::480],np.ones(30)/30,'same'); duck=1-.45*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.05,0,1); wide=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
    m=np.stack([vo,vo],1)+wide(mus*duck,.011)+wide(fx*(.65+.35*duck),.004); m*=np.minimum(1,(DUR-np.arange(N)/SR)/.5)[:,None]; sf.write(f'{OUT}/f{E}_mix.wav',np.tanh(m*.95),SR)
    if os.environ.get('STEMS'): [sf.write(f'{OUT}/f{E}_{n}.wav',x/ (np.abs(x).max()+1e-9)*.9,SR) for n,x in(('fx',fx),('mus',mus),('vo',vo))]
if MODE=='mix': mix(); print('mix',f'{DUR:.1f}s'); sys.exit()
# ------------------------------------------------------------------ captions and picture
import cv2; from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1); FB='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'; f1=ImageFont.truetype(FB,66)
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
    for q in ph: k=1 if len(q)<=6 else -(-len(q)//5); g+=[list(map(int,c)) for c in np.array_split(q,k)]
    return w,ts,g
caps=[]
for l in L:
    w,ts,g=groups(l)
    for j,ix in enumerate(g): caps.append((l['t0']+ts[ix[0]][0]-.04,l['t0']+(ts[ix[-1]][1]+.25 if j==len(g)-1 else ts[g[j+1][0]][0]),[w[i] for i in ix],[l['t0']+ts[i][0] for i in ix],l['sp']))
caps=[(c[0],min(c[1],caps[i+1][0]) if i+1<len(caps) else c[1],*c[2:]) for i,c in enumerate(caps)]
CAPY=json.load(open(f'{HERE}/caption_heights.json'))
srt=lambda x:f"{int(x//3600):02d}:{int(x//60)%60:02d}:{int(x)%60:02d},{int(x%1*1000):03d}"
COL={'house':(120,222,244),'dad':(255,236,212),'theo':(180,208,255),'ava':(255,255,255)}
TALLY=[(st['1c']+max(0,wd('1c',w,k*.9)-.02),str(k+1)) for k,w in enumerate(('^dad','^mom','^grandma|^gran','^my|^little|^brother','^and'))] if E==1 else []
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
            for j in row: d.text((x,20+r*84),words[j],font=f1,fill=(255,196,84) if j==hot and base(sp)!='house' else COL[base(sp)],stroke_width=6,stroke_fill=(0,0,0,230)); x+=d.textlength(words[j]+' ',f1)
        a=np.asarray(im).astype(np.float32); _c[k]=(a[...,2::-1],a[...,3:]/255)
    return _c[k]
def tally(im,n,u):
    k=('t',n)
    if k not in _c:
        q=Image.new('RGBA',(320,320),(0,0,0,0)); d=ImageDraw.Draw(q); d.ellipse((30,30,290,290),fill=(8,14,20,170),outline=(255,196,84,255),width=9); d.text((160,164),n,font=ImageFont.truetype(FB,170),fill=(255,255,255),anchor='mm'); _c[k]=np.asarray(q).astype(np.float32)
    s=int(230*(1+.35*np.exp(-u*14)*np.cos(u*30))); a=cv2.resize(_c[k],(s,s)); y,x=330-s//2,W//2-s//2; al=a[...,3:]/255*min(1,u/.06+.2); im[y:y+s,x:x+s]=im[y:y+s,x:x+s]*(1-al)+a[...,2::-1]*al
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); vig=(1-.32*np.clip(((xx-W/2)/(W/2))**2*.5+((yy-H/2)/(H/2))**2*.6,0,1))[...,None]; rng=np.random.default_rng(E); GR=[cv2.resize(rng.standard_normal((H//2,W//2)).astype(np.float32)*1.7,(W,H))[...,None] for _ in range(6)]
SOFT=set(json.load(open(f'{HERE}/caption_heights.json')).get('soft',[])); cache={}
def f3(s,t):
    if s not in cache:
        if len(cache)>1: cache.pop(next(iter(cache)))
        cache[s]=[cv2.VideoCapture(f'{V3D}/{s}.mp4'),-1,None]
    c=cache[s]; k=max(0,int(round(t*FPS)))
    if k>c[1]+40: c[0].set(cv2.CAP_PROP_POS_FRAMES,k); c[1]=k-1
    while c[1]<k:
        r,f=c[0].read()
        if not r: break
        c[1]+=1; c[2]=f
    f=c[2]; g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-165,0),(0,0),9)*.5; return cv2.add(f,cv2.resize(g,(W,H)).astype(np.uint8))
LOGO=Image.open(f'{HERE}/../assets/storyvoid_logo_round.png').convert('RGBA').resize((860,860),Image.LANCZOS)
def card(t):
    im=Image.new('RGB',(W,H),(4,6,12)); im.paste(LOGO,((W-860)//2,430),LOGO); d=ImageDraw.Draw(im); d.text((W/2,1400),'THE END' if LAST else f"PART {E+1}: {story.EPISODES[E+1]['name'].upper()}",font=ImageFont.truetype(FB,50),fill=(240,196,116),anchor='mm'); return np.asarray(im)[...,::-1]*min(1,t/.35)
def compose(i):
    t=i/FPS
    if t>=CARD: im=card(t-CARD).astype(np.float32)
    else:
        n=next(j for j,x in enumerate(shots) if x[1]<=t<x[2]); s,a,b=shots[n]; im=f3(s,t-a).astype(np.float32)
        if n and s in SOFT and t-a<.27: p,pa,_=shots[n-1]; u=(t-a)/.27; u=u*u*(3-2*u); im=im*u+f3(p,t-pa).astype(np.float32)*(1-u)
        im*=vig
        if CARD-t<.2: im*=(CARD-t)/.2
        T=[x for x in TALLY if x[0]<=t]
        if T and s=='1c' and t<st['1c']+end('1c')+.25: tally(im,T[-1][1],t-T[-1][0])
        for c0,c1,ws,ts,sp in caps:
            if c0<=t<c1:
                rgb,al=cap(ws,max([j for j,x in enumerate(ts) if x<=t+.03] or [0]),sp); y=CAPY.get(s,1330); y=next(v for lim,v in y if t-a<lim) if isinstance(y,list) else y; im[y:y+260]=im[y:y+260]*(1-al)+rgb*al
    return np.clip(im+GR[i%6]*.7,0,255).astype(np.uint8)
name=f'{OUT}/storyvoid_{story.SLUG}_part{E}'
if MODE=='sheet':
    ts=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [a+(b-a)*q for _,a,b in shots for q in(.3,.8)]+[CARD+.9]; n=8; F=[cv2.resize(compose(int(x*FPS)),(270,480)) for x in ts]; F+=[F[-1]*0]*(-len(F)%n); cv2.imwrite(f'{OUT}/f{E}_sheet.jpg',np.vstack([np.hstack(F[r:r+n]) for r in range(0,len(F),n)])); sys.exit()
if MODE.startswith('seg'):
    k,n=map(int,MODE[3:].split('/')); Fn=int(DUR*FPS); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','fast','-crf','19','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p',f'{OUT}/f{E}_{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(Fn*k//n,Fn*(k+1)//n): ff.stdin.write(compose(i).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
if MODE=='video':
    mix(); me=[sys.executable,os.path.abspath(__file__),str(E)]; P=[subprocess.Popen(me+[f'seg{k}/4']) for k in range(4)]; assert all(p.wait()==0 for p in P),'a slice failed'
    open(f'{OUT}/f{E}.txt','w').write(''.join(f"file 'f{E}_{k}.mp4'\n" for k in range(4))); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{OUT}/f{E}.txt','-i',f'{OUT}/f{E}_mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',name+'.mp4'],check=True)
    open(name+'.srt','w').write('\n'.join(f"{i+1}\n{srt(max(0,c[0]))} --> {srt(c[1])}\n{' '.join(c[2])}\n" for i,c in enumerate(caps))); print('wrote',name+'.mp4')
