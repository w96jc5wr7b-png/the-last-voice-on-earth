"""edit.py WORK FRAMES OUT FPS: score, effects, subtitles, grade and final cut (1080x1920, 24 fps)"""
import sys,os,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from PIL import Image,ImageDraw,ImageFont,ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,f'{H}/../production']; import sound as S
W,F,OUT,FPS=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]); SR=S.SR; T=json.load(open(f'{W}/timeline.json')); end=max(s['start']+s['dur'] for s in T.values()); N=int((end+.5)*SR)
vo,mu,fx=np.zeros(N),np.zeros(N),np.zeros(N); at=lambda k,o=0:T[k]['start']+o; ln=lambda k,i=0:T[k]['start']+T[k]['lines'][i]['at']
def put(b,x,t,v=1.):
    i=int(t*SR); x=x[:max(0,N-i)]; b[i:i+len(x)]+=x*v
# ---- voices
GAIN=dict(ellie=.20,ellie_talk=.20,ellie_cry=.23,grandpa=.20,grandpa_mad=.23); PHONE={'c2':1}; GAIN['ellie_sad']=.19; GAIN['theo']=.205
for k,s in T.items():
    for l in s['lines']:
        a,sr=sf.read(f"{W}/vo/{l['i']:02d}.wav"); a=resample_poly(a,SR,sr); a=S.filt(a,80); a=a/(np.sqrt(np.mean(a[np.abs(a)>.02]**2))+1e-6)*GAIN.get(l['sp'],.19)
        if PHONE.get(k): a=np.tanh(S.filt(a,350,3300,3)*1.6)*.75
        a=np.tanh(a*1.15)/1.15
        if l['sp'] not in('ellie','theo'): a=S.verb(a,.7,.10,4500)             # people in a room; the narrator stays close
        put(vo,S.fade(a,.005,.03),s['start']+l['at'])
# ---- score: small piano over soft strings, written for this film
hz=lambda m:440*2**((m-69)/12)
def phrase(t0,t1,chords,step,v,mel=None):
    t=t0; i=0
    while t<t1:
        c=chords[i%len(chords)]; d=min(step*4,t1-t)
        put(mu,S.pad(max(1.5,d+1.2),[hz(c[0]-12),hz(c[1]),hz(c[2])],900),t,v*.32)
        for j,n in enumerate((c[0],c[1],c[2],c[1]+12)):
            if t+j*step<t1: put(mu,S.piano(hz(n),3.2,.9 if j==0 else .6),t+j*step,v)
        if mel and t+step*2<t1: put(mu,S.piano(hz(mel[i%len(mel)]),3.5,.8),t+step*2.5,v*.9)
        t+=step*4; i+=1
Am,Fm,C,G,Dm,E,Em=(57,60,64),(53,57,60),(48,55,64),(55,59,62),(50,57,65),(52,56,59),(52,59,67)
# ---- effects
def ring(d=1.1): t=S.T(d); return S.fade((np.sin(2*np.pi*1180*t)+np.sin(2*np.pi*1480*t))*(np.sin(2*np.pi*11*t)>0)*.4,.01,.05)
def crick(d):
    t=S.T(d); return np.sin(2*np.pi*4300*t)*np.clip(np.sin(2*np.pi*17*t),0,1)*(np.sin(2*np.pi*.9*t)>.1)*.5+.2*np.sin(2*np.pi*3700*t)*np.clip(np.sin(2*np.pi*14*t),0,1)
def tick(d):
    x=np.zeros(int(d*SR)); c=S.click()
    for k in np.arange(.2,d-.2,1.): i=int(k*SR); x[i:i+len(c)]+=c[:len(x)-i]*(1 if int(k)%2 else .7)
    return x
def engine(d): t=S.T(d); x=S.filt(S.noise(d),40,420)+.8*np.sin(2*np.pi*46*t+3*np.sin(2*np.pi*7*t)); return S.norm(x*np.exp(-((t-d*.52)/(d*.30))**2))
def party(d):
    t=S.T(d); x=np.zeros(len(t)); 
    for k in np.arange(0,d,.27): i=int(k*SR); b=S.T(.2); y=np.sin(2*np.pi*(55*b+4*(1-np.exp(-b*40))))*np.exp(-b*18); x[i:i+len(y)]+=y[:len(x)-i]
    return S.norm(S.filt(x,None,300)+.10*S.filt(S.noise(d),300,2400)*S.lfo(d,5,.4,1))
def toot(d=.55): t=S.T(d); f=430+60*np.sin(np.pi*t/d); p=np.cumsum(f)/SR; return S.fade(S.filt(2*(p%1)-1,250,3500),.02,.08)
PART=os.environ.get('PART','1')
if PART=='1':
    put(mu,S.drone(at('b1')+.5,55,.2),0,.10); put(mu,S.boom(.8),0,.35)
    phrase(at('a3'),at('a5',T['a5']['dur']-.6),[Am,Fm],.62,.09)
    phrase(at('b1'),at('c1')-.2,[C,G,Am,Fm],.56,.13,[76,74,72,69]); phrase(at('c1'),at('c5')-.1,[C,Fm,G,G],.34,.10,[79,81,83,79])
    phrase(at('c6'),at('d1')-.3,[Am,Em,Fm,E],.74,.13,[72,71,69,68]); phrase(at('d1'),at('d7')-.1,[Dm,G,C,Am],.36,.10,[74,71,72,69])
    phrase(at('d7'),at('f1')-.4,[Fm,G,Em,Am],.66,.14,[72,74,76,72]); phrase(at('f1'),at('g1')-.6,[Am,Em,Fm,Dm],.95,.13,[72,71,69,65])
    phrase(at('g1'),at('g3'),[C,G],.40,.12,[79,83]); put(mu,S.pad(at('g6')-at('g3')+1,[hz(45),hz(52),hz(57)],600),at('g3'),.16)
    phrase(at('h1'),at('h3')-.1,[Fm,C],.85,.13,[77,76]); phrase(at('h2',.4),end-1.2,[Fm,G,C,C],.72,.17,[81,83,84,79])
    put(fx,S.city(at('b1')),0,.02); put(fx,S.cloth(.4),.02,.10); put(fx,S.step('wood',2),at('a3',.1),.12)
    for k in('b1','b3','b4','b6','b7'): put(fx,crick(T[k]['dur']),at(k),.010)
    put(fx,crick(T['b8']['dur']),at('b8'),.030); put(fx,S.paper(.5),at('b7',.3),.05); put(fx,S.room(T['b2']['dur']+.01),at('b2'),.03)
    put(fx,party(T['c1']['dur']),at('c1'),.16); put(fx,S.click(),at('c2',T['c2']['dur']-.1),.12); put(fx,S.cloth(.5),at('c3',.1),.08); put(fx,S.click(),at('c4',.95),.14)
    for o in(0,.9): put(fx,S.fade(S.buzz(.55),.02,.05),at('c5',o),.22) if o<T['c5']['dur']-.8 else 0
    put(fx,S.beep(420,.18),at('c5',T['c5']['dur']-.72),.08); put(fx,tick(T['c6']['dur']+T['c7']['dur']),at('c6'),.10); put(fx,S.click(),at('c6',1.0),.14); put(fx,S.boom(.6),at('c7',.02),.16)
    for i in range(3): put(fx,S.step('wood',i),at('d1',.15+i*.42),.20)
    put(fx,S.cloth(.5),at('d2',.1),.12); put(fx,S.cloth(.5),at('d4',.15),.07); put(fx,crick(T['d5']['dur']),at('d5'),.03); put(fx,tick(T['d5']['dur']),at('d5'),.09); put(fx,toot(),at('d6',.15),.13); put(fx,S.creak(1.),at('d7',.4),.05)
    put(fx,S.cloth(.7),at('e1',.1),.09); e34=T['e3']['dur']+T['e4']['dur']; put(fx,engine(e34),at('e3'),.42); put(fx,S.creak(.9),at('e4',.1),.09)
    for k in('e2','e5','e6','e7','e8'): put(fx,crick(T[k]['dur']),at(k),.022)
    u=T['e5']['dur']
    for i in range(5): put(fx,S.step('wood',i),at('e5',u*.52*(i+.5)/5),.13)
    put(fx,S.knock(),at('e5',u*.56),.14); put(fx,S.click(),at('f1',.7),.13); put(fx,tick(T['f2']['dur']+T['f3']['dur']),at('f2'),.09)
    for k in('f4','f5'): put(fx,crick(T[k]['dur']),at(k),.016)
    for i in range(4): put(fx,S.click(),at('f4',.15+i*.13),.07)
    put(fx,S.city(at('g3')-at('g1')),at('g1'),.03); put(fx,S.cloth(.6),at('g1',.35),.10)
    for i in range(6): put(fx,S.step('wood',i),at('g1',1.35+i*.24),.18) if 1.35+i*.24<T['g1']['dur'] else 0
    for k,q in(('g3',(.1,.6,1.1)),('g4',(.1,.5))): [put(fx,S.step('wood',i),at(k,o),.12) for i,o in enumerate(q)]
    put(fx,tick(at('g6')-at('g3')),at('g3'),.10); put(fx,S.knocks(3,.24),at('g5',.0),.5); put(fx,S.creak(1.6),at('g6',.1),.17); put(fx,S.paper(.9),at('h1',.1),.09); put(fx,S.wind(T['h3']['dur']),at('h3'),.035); put(fx,crick(T['h3']['dur']),at('h3'),.018)
elif PART=='2':
    put(mu,S.pad(at('i3')+1,[hz(45),hz(52),hz(57)],500),0,.15)
    phrase(at('i3'),at('j1')-.2,[Am,Fm],.85,.12,[72,69]); phrase(at('j1'),at('j6',.2),[Am,Em,Fm,G],.62,.10,[72,71,69,74])
    phrase(at('j6',1.0),at('k1')-.3,[Fm,C,Dm,E],.95,.13,[72,76,74,68]); phrase(at('k1'),at('k3'),[Am,Fm,G],.62,.13,[76,77,79])
    put(mu,S.drone(at('l7')-at('k3'),55,.2),at('k3'),.06); phrase(at('k9'),at('l6'),[Am,Fm,Dm,E],.50,.11,[69,72,74,71]); phrase(at('l6'),at('m1')-.4,[Fm,Em,Am,Am],.90,.14,[72,71,69,64])
    phrase(at('m1'),at('m3'),[Dm,Am],.80,.12); phrase(at('m3'),at('n1'),[Fm,G,C,Am],.66,.14,[72,74,79,76]); phrase(at('n1'),at('n3')-.4,[Fm,G,C,C],.52,.17,[81,83,84,88])
    phrase(at('n3'),at('o1')-.8,[Am,Fm],.90,.12,[76,72]); phrase(at('o2',.6),end-1.4,[C,G,Fm,C],.60,.17,[79,83,81,84])
    put(fx,S.creak(1.),0,.10); put(fx,tick(at('i3')),0,.11); put(fx,S.click(),at('i2',.9),.05)
    for k in('i3','i4'): put(fx,S.wind(T[k]['dur']),at(k),.04)
    for o in(.25,.6,.95): put(fx,S.beep(900+o*300,.09),at('j1',o),.07)
    for o in(.1,1.2): put(fx,ring(.7)*.35,at('j3',o),.10)
    put(fx,S.room(T['j4']['dur']),at('j4'),.03); put(fx,S.click(),at('j5'),.05); put(fx,S.boom(.6),at('j6',.95),.22); put(fx,party(T['j7']['dur']),at('j7'),.04); put(fx,S.norm(S.filt(S.noise(T['j8']['dur']),150,1500)*S.lfo(T['j8']['dur'],.5,.1,1)),at('j8'),.07); put(fx,S.beep(420,.18),at('j9',T['j9']['dur']-.4),.06)
    put(fx,S.wind(at('k3')-at('k1')),at('k1'),.05)
    for i in range(7): put(fx,S.step('street',i),at('k1',i*.30),.13)
    put(fx,S.room(at('m3')-at('k3')),at('k3'),.03)
    for i in range(3): put(fx,S.step('wood',i),at('k5',.1+i*.35),.16)
    put(fx,S.step('wood',7),at('k6'),.30); put(fx,S.boom(.7),at('k6'),.25); put(fx,S.cloth(.4),at('k6'),.12); put(fx,S.cloth(.5),at('l1',.9),.10); put(fx,S.paper(.7),at('l5'),.10)
    for i in range(4): put(fx,S.filt(S.knock(),None,260),at('l6',.2+i*.35),.18)
    put(fx,S.creak(.8),at('l7',.6),.06)
    d=T['m3']['dur']; a0,a1=.35,d-1.5
    for i in range(7):                                    # pencil ticks
        n=S.noise(.16); put(fx,S.norm(S.fade(S.filt(n,1800,7000)*np.abs(np.sin(np.linspace(0,2*np.pi,len(n)))),.01,.03)),at('m3',a0+(a1-a0)*(i+.42)/7),.09)
    put(fx,S.city(at('n1')-at('m4')),at('m4'),.02)
    def shell(near=1.):
        t=S.T(2.4); x=np.sin(2*np.pi*(38*t+30*(1-np.exp(-t*9))/9))*np.exp(-t*4)+.5*S.filt(S.noise(2.4),None,700)*np.exp(-t*5); cr=np.zeros(len(t)); r=np.random.default_rng(int(near*1000))
        for q in r.uniform(.25,1.7,70): i=int(q*SR); b=S.T(.02); cr[i:i+len(b)]+=r.uniform(.1,.5)*np.sin(2*np.pi*r.uniform(1500,4200)*b)*np.exp(-b*260)*np.exp(-q)
        return S.verb(S.norm(x+.5*cr),2.4,.35)
    import random; r=random.Random(4)
    for k,g0,n,g in(('n1',0,5,.16),('n2',-.35,12,.34),('o5',-.5,17,.22)):
        for i in range(n):
            o=g0+i*(.55 if k=='n1' else .36)+.1
            if 0<=o<T[k]['dur']-.2: put(fx,shell(.5+i*.07),at(k,o),g*r.uniform(.6,1))
    for k in('n3','n4'): put(fx,crick(T[k]['dur']),at(k),.024)
    for o in(0,.9,1.8): put(fx,S.fade(S.buzz(.55),.02,.05),at('o1',o),.22) if o<T['o1']['dur']-.3 else 0
    put(fx,S.fade(S.buzz(.4),.02,.05),at('o2',.02),.14); put(fx,S.click(),at('o2',.75),.12); put(fx,S.room(at('o4')-at('o2')),at('o2'),.02); put(fx,crick(T['o4']['dur']),at('o4'),.016)
else:
    z=at('a4',.62); bell=lambda:S.verb(S.norm(sum(np.sin(2*np.pi*f*S.T(4))*np.exp(-S.T(4)*q)*g for f,q,g in((110,.8,1),(220,1.1,.6),(262,1.4,.45),(330,1.8,.4),(523,2.6,.2)))),2.5,.3)
    put(mu,S.pad(at('a3')+.5,[hz(45),hz(52),hz(60)],700),0,.12); phrase(at('a1',.2),at('a3'),[Am,Fm],.50,.10,[76,72]); put(fx,bell(),at('a3',.15),.26); put(fx,bell(),at('a4',.02),.30); put(fx,S.boom(.9),z,.30)
    r=S.rain(z); put(fx,S.fade(r,.05,.04),0,.10); put(fx,S.wind(z),0,.03); put(fx,engine(z),0,.06)
    for i in range(3): put(fx,S.step('street',i),at('a2',.2+i*.5),.10)
    phrase(at('a6'),at('b1')-.1,[C,G],.42,.13,[79,83]); put(fx,S.drip(1),at('a6',1.2),.10)
    phrase(at('b1'),at('c1')-.15,[C,G,Am,Fm],.30,.14,[79,81,83,84,81,79]); [put(fx,S.click(),at(k,.05),.10) for k in('b2','b3','b4','b5','b6')]; put(fx,S.city(T['b6']['dur']),at('b6'),.04); put(fx,S.paper(.7),at('b5',.4),.05)
    phrase(at('c1'),at('d1')-.4,[Am,Em,Fm,Fm],.80,.14,[72,71,69,65]); put(fx,S.wind(at('d1')-at('c1')),at('c1'),.04)
    put(fx,S.room(at('e1')-at('d1')),at('d1'),.03); put(fx,S.fade(S.buzz(at('d2')-at('d1')),.2,.1),at('d1'),.012); put(fx,S.boom(.7),at('d2',.0),.14); [put(fx,S.step('wood',i),at('d3',.50+i*.10),.22) for i in range(3)]; put(fx,S.cloth(.3),at('d3',.02),.12)
    phrase(at('d5'),at('e1'),[Dm,G,C,Am],.36,.10,[74,71,72,69]); phrase(at('e1'),at('e3'),[C,Fm,G,C],.42,.11,[79,81,83,79]); phrase(at('e4'),at('f1')-.1,[Dm,G,C,C],.42,.10,[74,77,76,72])
    phrase(at('f1'),at('f5')-.1,[C,G,Am,Fm],.29,.15,[84,83,81,79,81,83]); put(fx,S.cloth(.3),at('f3',1.3),.12); put(fx,S.step('wood',4),at('f3',2.2),.22); phrase(at('f5'),at('g1')-.3,[Fm,G,C,C],.70,.15,[81,83,84,88])
    put(fx,S.wind(at('h1')-at('g1')),at('g1'),.03); phrase(at('g1'),at('g3'),[Am,Fm,Em,Am],.85,.11,[72,69,71,69]); put(mu,S.drone(at('h1')-at('g3'),55,.2),at('g3'),.06); put(mu,S.pad(at('h1')-at('g3')+1,[hz(45),hz(52),hz(57)],600),at('g3'),.10); put(fx,S.boom(.8),at('g5',.05),.20)
    phrase(at('h1'),at('h3'),[Fm,Dm],.80,.12,[77,74]); put(fx,S.click(),at('h1',.03),.10); put(fx,S.norm(S.heart(at('h6')-at('h3'))),at('h3'),.16); put(mu,S.drone(at('h6',.5)-at('h3'),49,.4),at('h3'),.08); put(fx,S.boom(1.),at('h5',.1),.30)
    put(fx,S.boom(.8),at('h6',.55),.25); q=at('i1')-at('h6')-.55; put(fx,S.fade(S.rain(q),.02,.4),at('h6',.55),.10); put(fx,S.wind(q),at('h6',.55),.03); put(fx,S.fade(S.cloth(.9),.02,.3),at('h6',.5),.10)
    phrase(at('i1'),at('i2'),[Am,Fm],.90,.12,[72,69]); put(fx,S.creak(.6),at('i1',.9),.04); put(fx,S.paper(.9),at('i1',2.3),.10); put(fx,S.paper(.7),at('i2',.0),.09); phrase(at('i2'),at('j1')-.2,[Fm,Em,Am,Am],.78,.16,[72,71,69,64])
    q=T['j1']['dur']-.75; put(fx,S.fade(S.rain(q),.3,.04),at('j1'),.08); put(fx,tick(q),at('j1'),.09); put(fx,S.boom(.8),at('j1',q),.25); put(fx,bell(),at('j1',q),.16)
    phrase(at('j2',.2),at('k1')-.1,[C,Em,Fm,G],.70,.13,[79,76,77,74]); phrase(at('k1'),at('k3'),[Am,Fm,C,G],.55,.17,[81,84,79,83]); put(mu,S.pad(3.2,[hz(45),hz(52),hz(60)],700),at('k3')-.3,.16); put(fx,S.boom(1.),at('k3',.05),.40)
# ---- mix: music steps back under speech; the knock and the open door are left almost bare
e=np.abs(vo); k=int(.12*SR); e=np.convolve(e,np.ones(k)/k,'same'); duck=1-.45*np.clip(e/.05,0,1); mu*=duck; mix=vo+mu*.95+fx
mix[-int(1.2*SR):]*=np.linspace(1,0,int(1.2*SR))**1.3; mix=np.tanh(mix*1.05); sf.write(f'{W}/mix.wav',np.stack([mix,mix],1)*.93,SR)
# ---- subtitles: small white Bebas Neue at the bottom with a black shadow
f=ImageFont.truetype(f'{H}/fonts/bebas.ttf',62); os.makedirs(f'{W}/sub',exist_ok=True); subs=[]
def ts(t): return f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t*1000%1000):03d}'
for k,s in T.items():
    for l in s['lines']:
        ws=json.load(open(f"{W}/vo/{l['i']:02d}.json")); words=l['text'].split(); t0=s['start']+l['at']; n=max(1,-(-len(l['text'])//34)); per=-(-len(words)//n); parts=[words[i:i+per] for i in range(0,len(words),per)]; c=0
        for j,p in enumerate(parts):
            q=lambda x:t0+(ws[x][1] if len(ws)==len(words) and x<len(ws) else l['d']*sum(map(len,words[:x]))/max(1,sum(map(len,words))))
            subs.append([t0 if j==0 else q(c),q(c+len(p)) if j<len(parts)-1 else t0+l['d']+.12,' '.join(p)]); c+=len(p)
def card(text,font,y,name,size=None):
    im=Image.new('RGBA',(1080,1920),(0,0,0,0)); sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).text((540,y+4),text,font=font,fill=255,anchor='mm',stroke_width=5,align='center',spacing=14); sh=sh.filter(ImageFilter.GaussianBlur(5)).point(lambda v:min(255,int(v*1.7)))
    im.putalpha(sh); im=Image.alpha_composite(im,Image.new('RGBA',im.size,(0,0,0,0))); ImageDraw.Draw(im).text((540,y),text,font=font,fill='white',anchor='mm',align='center',spacing=14); im.save(name)
for i,x in enumerate(subs): card(x[2],f,1610,f'{W}/sub/{i:03d}.png')
big=ImageFont.truetype(f'{H}/fonts/bebas.ttf',96)
card('THE 25TH HOUR\nTo be continued...' if PART=='3' else 'PART 2\nThey all came home.' if PART=='1' else "Grandpa's List",big if PART in'13' else ImageFont.truetype(f'{H}/fonts/hand.ttf',150),900 if PART=='3' else 560 if PART=='1' else 1330,f'{W}/sub/end.png')
open(OUT[:-3]+'srt','w').write('\n'.join(f'{i+1}\n{ts(a)} --> {ts(b)}\n{t}\n' for i,(a,b,t) in enumerate(subs)))
# ---- picture: join shots, grade, burn subtitles
blank=Image.new('RGBA',(1080,1920),(0,0,0,0)); blank.save(f'{W}/sub/blank.png'); ev=[]; t=0.
for i,(a,b,_) in enumerate(subs):
    if a>t+.001: ev.append(('blank',a-t))
    a=max(a,t); b=max(b,a+.05); b=min(b,subs[i+1][0]) if i+1<len(subs) and subs[i+1][0]>a else b; ev.append((f'{i:03d}',b-a)); t=b
last=list(T)[-1]; c0=at(last,.3 if PART=='3' else .9 if PART=='1' else 1.6); ev.append(('blank',c0-t)); ev.append(('end',end-c0+.5)); q="file '{}/sub/{}.png'\nduration {:.4f}\n"
open(f'{W}/subs.txt','w').write(''.join(q.format(W,n,d) for n,d in ev)+f"file '{W}/sub/end.png'\n")
os.makedirs(f'{W}/seg',exist_ok=True); P=[]; R=1/24; TAG='-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv'.split()
for k,s in T.items():
    n=round(s['dur']*24); g="hue=s=0.82," if PART=='1' and k[0]=='a' else 'hue=s=0.88,' if PART=='2' and (k[0] in 'kl' or k in('m1','m2')) else "eq=saturation=1.06,"; fade=''
    if k=='b1': fade=',fade=in:0:14:color=white'
    if k=='g6': fade=f',fade=out:{n-14}:14'
    if k=='h1': fade=',fade=in:0:12'
    if PART=='2' and k=='i2': fade=f',fade=out:{n-12}:12'
    if (k in('i3','n1','n3','o1') and PART=='2') or (PART=='3' and k in('i1','j1')): fade=',fade=in:0:12'
    if k=='n4': fade=f',fade=out:{n-14}:14'
    if k==last: fade=f',fade=in:0:16,fade=out:{n-22}:22'
    it='' if FPS==24 else 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,'
    vf=f"{it}scale=1080:1920:flags=lanczos:in_range=pc,{g}format=gbrp,curves=all='0/0.012 0.12/0.175 0.35/0.445 0.65/0.72 1/1',split[a][b];[b]scale=270:480,curves=all='0/0 0.55/0 1/1',gblur=sigma=14,scale=1080:1920[c];[a][c]blend=all_mode=screen:all_opacity=0.45,unsharp=5:5:0.5,vignette=PI/7,noise=alls=3:allf=t{fade},scale=out_range=tv:out_color_matrix=bt709,format=yuv420p"
    P.append((f'{W}/seg/{k}.mp4',['ffmpeg','-y','-v','error','-framerate',str(FPS),'-i',f'{F}/{k}_%03d.jpg','-filter_complex',vf,'-r','24','-frames:v',str(n),'-threads','2','-c:v','libx264','-preset','veryfast','-crf','14',*TAG,f'{W}/seg/{k}.mp4']))
from concurrent.futures import ThreadPoolExecutor as X
with X(3) as x: list(x.map(lambda p:subprocess.run(p[1],check=True),P))
open(f'{W}/seg.txt','w').write(''.join(f"file '{p[0]}'\n" for p in P))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{W}/seg.txt','-f','concat','-safe','0','-i',f'{W}/subs.txt','-i',f'{W}/mix.wav','-filter_complex',f'[1:v]fps=24,format=rgba[s];[0:v][s]overlay=0:0:eof_action=pass,format=yuv420p[v];[2:a]loudnorm=I=-15:TP=-1.5:LRA=11[a]','-map','[v]','-map','[a]','-t',f'{end:.3f}','-c:v','libx264','-preset','medium','-crf','19','-maxrate','5.6M','-bufsize','11M',*TAG,'-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',OUT],check=True); print('OK',OUT,round(end,1))
