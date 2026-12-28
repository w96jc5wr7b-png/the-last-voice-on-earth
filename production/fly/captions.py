"""Word-by-word captions near the top: spoken word bright, earlier words dimmed, key word in a thin outlined box -> cap.mov (alpha)"""
import json,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=json.load(open('words.json'));END=json.load(open('t.json'))['end'];FPS=24;CW,CH=1080,420
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',78)
KEY={'FLY','FLOATING','TRAFFIC','ROOFTOPS','BEACH','MOUNTAINTOP','CLOUDS','BIRDS','SUNSET','PLANET','CHASING','HELICOPTERS','GOVERNMENTS','HIGHER','BLACK','ICE','NOTHING','SIGNAL','NOBODY','STILL','SAFETY'}
G=[]
for w in W:
    g=G[-1] if G else None
    if g and g[-1][3]==w[3] and len(g)<5 and g[-1][0][-1] not in '.!?' and len(' '.join(x[0] for x in g)+w[0])<30: g.append(w)
    else: G.append([w])
def draw(g,k):
    im=Image.new('RGBA',(CW,CH),(0,0,0,0)); d=ImageDraw.Draw(im); T=[w[0].upper() for w in g]; L=[[]]; sp=24
    for i,t in enumerate(T):
        if L[-1] and sum(F.getlength(T[j])+sp for j in L[-1])+F.getlength(t)>900: L.append([])
        L[-1].append(i)
    sh=Image.new('RGBA',(CW,CH),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for r,l in enumerate(L):
        x=(CW-sum(F.getlength(T[j]) for j in l)-sp*(len(l)-1))/2; y=60+r*122
        for j in l:
            w=F.getlength(T[j])
            if j<=k:
                ds.text((x,y+4),T[j],font=F,fill=(0,0,0,230),stroke_width=7,stroke_fill=(0,0,0,230))
                d.text((x,y),T[j],font=F,fill=(255,255,255,255) if j==k else (205,210,220,190),stroke_width=2,stroke_fill=(10,10,10,255))
                if T[j].strip('.,!?') in KEY: d.rounded_rectangle((x-13,y-3,x+w+13,y+101),14,outline=(255,255,255,255 if j==k else 170),width=4)
            x+=w+sp
    return Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)),im).tobytes()
blank=bytes(CW*CH*4); C={}; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{CW}x{CH}','-r',str(FPS),'-i','-','-c:v','qtrle','cap.mov'],stdin=subprocess.PIPE)
for n in range(round(END*FPS)):
    t=n/FPS+.02; o=blank
    for i,g in enumerate(G):
        end=min(g[-1][2]+.35,G[i+1][0][1] if i+1<len(G) else END-.9)
        if g[0][1]<=t<end: k=max(j for j,w in enumerate(g) if w[1]<=t); o=C.setdefault((i,k),None) or draw(g,k); C[(i,k)]=o; break
    p.stdin.write(o)
p.stdin.close(); p.wait(); print([' '.join(w[0] for w in g) for g in G])
