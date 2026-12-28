"""Style sample: lively voice, fast cuts, word-by-word captions on top. WORK=dir python edit.py timeline | mix | SEG k/n | join n OUT | still t,t PREFIX   (WORK holds hv/ and h3d/)"""
import sys,os,json,re,subprocess,numpy as np,cv2,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,f'{HERE}/../../production']
import sound as S
from story import BEATS,KEY
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import resample_poly
MODE=sys.argv[1]; WK=os.environ['WORK']; SR=S.SR; W,H,FPS=1080,1920,30
L={};P=[];t=0
for s,tx,pa,sh in BEATS:
    a,sr=sf.read(f'{WK}/hv/{s}.wav'); a=resample_poly(a,2,1); d=len(a)/SR+pa; pre=.04 if s!='g' else .12; L[s]=dict(t0=t,a=a,pre=pre,w=[[x,t+pre+b] for x,b in json.load(open(f'{WK}/hv/{s}.json'))],end=t+pre+len(a)/SR); d+=pre; u=t
    for i,f in sh: q=round(d*f*FPS)/FPS; P.append(dict(id=i,t0=u,dur=q,line=s)); u+=q
    t=u
DUR=t; at={p['id']:p['t0'] for p in P}; ln={p['id']:p['dur'] for p in P}
if MODE=='timeline':
    vo=np.zeros(int(DUR*SR)+SR)
    for b in L.values(): i=int((b['t0']+b['pre'])*SR); vo[i:i+len(b['a'])]+=b['a']
    e=np.array([np.sqrt((vo[int(k*SR/30):int((k+1)*SR/30)+400]**2).mean()) for k in range(int(DUR*30)+9)]); e=np.convolve(np.clip(e/np.percentile(e,95),0,1),[.25,.5,.25],'same')
    json.dump(dict(shots=[dict(id=p['id'],dur=p['dur'],voice=[round(float(x),2) for x in e[int(p['t0']*30):int((p['t0']+p['dur'])*30)+6]]) for p in P if p['id']!='R']),open(f'{WK}/htl.json','w')); print(f'{DUR:.1f}s',[(p['id'],round(p['dur'],2)) for p in P]); sys.exit()
def mix():
    N=int(DUR*SR); T=S.T; rng=np.random.default_rng(3); vo,mu,fx=np.zeros(N),np.zeros(N),np.zeros(N)
    def put(b,x,t,g=1.):
        i=int(max(0,t)*SR); n=min(len(x),N-i)
        if n>0: b[i:i+n]+=x[:n]*g
    for b in L.values():
        x=S.filt(b['a'],80); x=x+.35*S.filt(x,2500,9000); x=np.tanh(x/np.sqrt((x[np.abs(x)>.01]**2).mean())*.42); put(vo,x*.42,b['t0']+b['pre'])
    n=lambda m:440*2**((m-69)/12); z=T(.3); kick=np.sin(2*np.pi*(50*z+120*(1-np.exp(-z*40))/40))*np.exp(-z*11); hat=S.filt(rng.standard_normal(int(.05*SR)),8000)*np.exp(-T(.05)*80); clap=S.verb(S.filt(rng.standard_normal(int(.18*SR)),900,6000)*np.exp(-T(.18)*26),.6,.25)
    def saw(f,d): z=T(d); return S.filt(sum(2*((f*k*z)%1)-1 for k in(.995,1,1.006)),90,3200)*np.exp(-z*5)
    q=60/132/2; turn=at['pay']; CH=[(45,57,60,64),(41,53,57,60),(48,55,60,64),(43,55,59,62)]; duck=np.ones(N); k=0
    while k*q<turn-.05:                                      # bright, driving bed until the turn
        x=k*q; c=CH[(k//8)%4]
        if k%2==0: put(mu,kick,x,.5); i=int(x*SR); m=int(.16*SR); duck[i:i+m]*=np.linspace(.35,1,m)[:max(0,N-i)]
        else: put(mu,hat,x,.09)
        if k%4==2: put(mu,clap,x,.16)
        b=saw(n(c[0]-12 if c[0]>43 else c[0]),q*.95); put(mu,b/np.abs(b).max(),x,.17)
        if k%8 in(0,3,6): v=sum(saw(n(m+12),.42) for m in c[1:]); put(mu,S.verb(v/np.abs(v).max(),.8,.25),x,.12)
        y=T(.2); put(mu,np.sin(2*np.pi*n(c[1+k%3]+24)*y)*np.exp(-y*16),x,.045); k+=1
    mu*=duck; D=DUR-turn; put(mu,S.fade(S.drone(D,36.7,1.6),.02,.4),turn,.26); put(fx,S.heart(D,92),turn,.32)
    for j,m in enumerate((76,72,71,69)): put(mu,S.piano(n(m),2.5,.5),turn+.3+j*.62,.2)
    wh=lambda d=.3:S.norm(S.filt(rng.standard_normal(int(d*SR)),500,5000)*np.sin(np.pi*T(d)/d)**2)
    for p in P[1:]: put(fx,wh(),p['t0']-.15,.2)
    boom=S.boom(); put(fx,boom,0,.45); put(fx,S.riser(at['clock']+.1),0,.12); ps=lambda i,a:(put(fx,S.click(),at[i]+a,.3),put(fx,S.beep(1320,.12),at[i]+a+.03,.05))
    ps('clock',.14); put(fx,boom,at['clock'],.35); z=T(.6); sp=S.norm(S.filt(rng.standard_normal(len(z)),400,6500)*np.exp(-z*9)); put(fx,sp,at['spill']+.62,.5); put(fx,boom,at['spill']+.62,.3); put(fx,S.norm(S.filt(np.tanh(3*np.sin(2*np.pi*np.cumsum(330*np.exp(-T(.5)*1.2))/SR)),200,2500))*np.exp(-T(.5)*4),at['spill']+1.15,.12)
    c=at['press']+.26; put(fx,S.click(),c-.02,.7); put(fx,boom,c,.45); put(fx,S.beep(1760,.5),c,.07)
    a,b=int(at['spill']*SR),int((at['spill']+ln['spill'])*SR); d=ln['R']; m=int(d*SR); y=np.interp(np.linspace(0,b-a-1,m),np.arange(b-a),(fx+mu*.7)[a:b])[::-1]; put(fx,S.fade(S.norm(y),.02,.05),at['R'],.45); z=T(d); put(fx,S.fade(np.sin(2*np.pi*np.cumsum(400+2200*(z/d)**2)/SR)*(.5+.5*np.sign(np.sin(2*np.pi*24*z))),.02,.04),at['R'],.08)
    e=at['car']; z=T(1.4); eng=S.norm(S.filt(np.tanh(3*np.sin(2*np.pi*np.cumsum(np.where(z<.5,120,82))/SR))+.7*rng.standard_normal(len(z)),50,900)*np.exp(-((z-.47)/.17)**2)); put(fx,eng,e,.75); z=T(.6); put(fx,S.fade(S.filt(sum(2*((f*z)%1)-1 for f in(311,392)),200,2500),.02,.2)/3,e+.12,.16)
    def crowd(d): z=T(d); return S.norm(S.fade(S.filt(rng.standard_normal(len(z)),500,2800)*S.lfo(d,12,.5,1)+.35*sum(np.sin(2*np.pi*np.cumsum(f*(1+.12*np.sin(7*z+f)))/SR) for f in(420,540,640,780)),.05,.4))
    put(fx,crowd(ln['hired']),at['hired'],.19); put(fx,crowd(ln['party']),at['party'],.15); ps('hired',.24); ps('party',.1); ps('sam',.12); [put(fx,S.beep(f,.25),at['hired']+.1+j*.07,.06) for j,f in enumerate((784,988,1175,1568))]
    put(fx,boom,turn,.7); put(fx,S.fade(S.rain(D),.1,.3),turn,.05); put(fx,S.thunder(2.5),turn+.05,.3); put(fx,boom,at['ask'],.4); ps('ask',.62); put(fx,S.click(),DUR-.12,.6)
    env=np.convolve(np.abs(vo)[::480],np.ones(24)/24,'same'); dk=1-.55*np.clip(np.interp(np.arange(N),np.arange(len(env))*480,env)/.12,0,1); w=lambda x,d:np.stack([x,np.roll(x,int(d*SR))],1)
    y=np.stack([vo,vo],1)+w(mu*dk*.62,.009)+w(fx*(.55+.45*dk),.004); sf.write(f'{WK}/hmix.wav',np.tanh(y*1.05),SR)
if MODE=='mix': mix(); sys.exit()
# ---- captions: the words of the sentence appear as they are spoken; the newest is white, older ones dim, key words get an outlined box
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{n}.otf',s); f1=F('ExtraBold',74); nz=lambda s:re.sub(r'[^a-z0-9]','',s.lower()); CY=235; _c={}
def cap(key,k):
    if (key,k) in _c: return _c[key,k]
    ws=[x[0] for x in L[key]['w']]; im=Image.new('RGBA',(W,360),(0,0,0,0)); d=ImageDraw.Draw(im); rows=[[]]; sp=20
    for i,x in enumerate(ws):
        if rows[-1] and sum(d.textlength(ws[j],f1)+sp for j in rows[-1])+d.textlength(x,f1)>W-150: rows.append([])
        rows[-1].append(i)
    for r,row in enumerate(rows):
        x=(W-sum(d.textlength(ws[j],f1) for j in row)-sp*(len(row)-1))/2
        for j in row:
            q=d.textlength(ws[j],f1); y=24+r*102
            if j<=k:
                if j==k and nz(ws[j]) in KEY: d.rounded_rectangle((x-13,y-3,x+q+13,y+91),16,outline=(255,255,255,255),width=5,fill=(0,0,0,70))
                d.text((x,y),ws[j],font=f1,fill=(255,255,255,255) if j==k else (205,212,224,205),stroke_width=6,stroke_fill=(8,8,18,235 if j==k else 150))
            x+=q+sp
    a=np.asarray(im).astype(np.float32); _c[key,k]=(a[...,2::-1],a[...,3:]/255); return _c[key,k]
cache={}
def frames(s):
    if s not in cache:
        while len(cache)>2: cache.pop(next(iter(cache)))
        c=cv2.VideoCapture(f'{WK}/h3d/{s}.mp4'); q=[]
        while True:
            r,f=c.read()
            if not r: break
            q.append(f)
        assert q,s; cache[s]=q
    return cache[s]
def grade(f): g=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA).astype(np.float32); g=cv2.GaussianBlur(np.maximum(g-178,0),(0,0),11)*.6; x=f.astype(np.float32)+cv2.resize(g,(W,H)); m=x.mean(2,keepdims=True); x=m+(x-m)*1.12; return np.clip((x-128)*1.05+128,0,255)
def tape(im,t): 
    r=np.random.default_rng(int(t*FPS)); o=im.copy(); o[...,2]=np.roll(im[...,2],14,1); o[...,0]=np.roll(im[...,0],-14,1)
    for _ in range(8): y=r.integers(0,H-90); h=r.integers(8,70); o[y:y+h]=np.roll(o[y:y+h],int(r.integers(-90,90)),1)
    o[::4]*=.74; p=Image.new('RGBA',(W,200),(0,0,0,0)); g=ImageDraw.Draw(p)
    for k in range(2): x=300+k*62; g.polygon([(x+58,50),(x+58,140),(x,95)],fill=(255,255,255,255),outline=(0,0,0,255))
    g.text((450,95),'REWIND',font=F('ExtraBold',84),fill=(255,255,255,255),anchor='lm',stroke_width=6,stroke_fill=(0,0,0,255)); a=np.asarray(p).astype(np.float32); al=a[...,3:]/255; o[1380:1580]=o[1380:1580]*(1-al)+a[...,2::-1]*al; return o
def zoomblur(im,k):
    a=im.copy(); 
    for j in range(1,5): z=1+k*j*.035; w,h=int(W/z),int(H/z); a+=cv2.resize(im[(H-h)//2:(H+h)//2,(W-w)//2:(W+w)//2],(W,H))
    return a/5
def compose(i):
    t=i/FPS; p=[p for p in P if p['t0']<=t+1e-4][-1]; u=t-p['t0']; n=i-round(p['t0']*FPS); m=round((p['t0']+p['dur'])*FPS)-i
    if p['id']=='R': q=frames('spill'); v=(u/p['dur'])**1.4; im=tape(grade(q[int((1-v)*(int(ln['spill']*FPS)-1))]),t)
    else: q=frames(p['id']); im=grade(q[min(n,len(q)-1)])
    if n<4 and i>4: im=zoomblur(im,(4-n)*.9)
    if m<=2 and t<DUR-.2: im=zoomblur(im,(3-m)*1.1)
    if p['id']=='R' and m<=3 or p['id']=='car' and n<3: im+=80*(1 if n>3 else (3-n)/3)
    b=L[p['line']]; k=max([j for j,x in enumerate(b['w']) if x[1]<=t+.04],default=-1)
    if k>=0:
        rgb,al=cap(p['line'],k); im[CY:CY+360]=im[CY:CY+360]*(1-al)+rgb*al
    return np.clip(im,0,255).astype(np.uint8)
if MODE=='still':
    for x in sys.argv[2].split(','): cv2.imwrite(f'{sys.argv[3]}_{float(x):05.2f}.jpg',compose(int(float(x)*FPS)))
elif MODE=='SEG':
    k,n=map(int,sys.argv[2].split('/')); T=round(DUR*FPS); ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-threads','1','-preset','medium','-crf','18','-maxrate','14M','-bufsize','28M','-pix_fmt','yuv420p',f'{WK}/hseg{k}.mp4'],stdin=subprocess.PIPE)
    for i in range(T*k//n,T*(k+1)//n): ff.stdin.write(compose(i).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
elif MODE=='join':
    n=int(sys.argv[2]); out=sys.argv[3]; open(f'{WK}/hseg.txt','w').write(''.join(f"file 'hseg{k}.mp4'\n" for k in range(n))); subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-i',f'{WK}/hseg.txt','-i',f'{WK}/hmix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True); print('wrote',out)
