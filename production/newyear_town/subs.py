"""Subtitle chips (Montserrat ExtraBold, white, black outline, key words yellow) + end question. Writes PNGs, an ffmpeg concat list and an .srt."""
import json,re,os
from PIL import Image,ImageDraw,ImageFont
V=json.load(open('vo.json'));T=json.load(open('tl.json'));os.makedirs('sub',exist_ok=True)
F=ImageFont.truetype('fonts/Bebas.ttf',104)
def chunks(ws):
    out=[];cur=[]
    for w in ws:
        cur.append(w);n=sum(len(x[0]) for x in cur)
        if re.search(r'[,.?!]$',w[0]) or len(cur)>=3 or n>=11: out.append(cur);cur=[]
    if cur:out.append(cur)
    i=1
    while i<len(out):   # no orphans: glue a lone short word to its neighbour
        if len(out[i])==1 and len(out[i][0][0])<9 and not re.search(r'[,.?!]$',out[i-1][-1][0]) and len(out[i-1])<3:out[i-1]+=out.pop(i)
        else:i+=1
    return out
def draw(words,f,cy,maxw=900,lh=1.24,yel=None):
    im=Image.new('RGBA',(1080,1920));d=ImageDraw.Draw(im);sp=d.textlength(' ',font=f);L=[[]];x=0
    for w in words:
        l=d.textlength(w,font=f)
        if x and x+sp+l>maxw:L.append([]);x=0
        L[-1].append((w,l));x+=l+(sp if x else 0)
    y=cy-len(L)*f.size*lh/2
    for ln in L:
        tot=sum(l for _,l in ln)+sp*(len(ln)-1);x=540-tot/2
        for w,l in ln:
            k=re.sub(r"[^a-z']",'',w.lower());c=(255,255,255,255)
            d.text((x+3,y+6),w,font=f,fill=(0,0,0,150),stroke_width=10,stroke_fill=(0,0,0,150));d.text((x,y),w,font=f,fill=c,stroke_width=9,stroke_fill=(0,0,0,255));x+=l+sp
        y+=f.size*lh
    return im
ev=[]
for l in V['lines']:
    cs=chunks(l['words'])
    for i,c in enumerate(cs):
        e=cs[i+1][0][1] if i+1<len(cs) else l['end']+.06;ev.append((c[0][1],e,[w[0] for w in c]))
Image.new('RGBA',(1080,1920)).save('sub/blank.png');t=0;lst=[];srt=[];ts=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s//60%60,s%60,s%1*1000)
end=T['dur']
for n,(a,b,w) in enumerate(ev):
    a=round(a*30)/30;b=round(b*30)/30
    if n+1<len(ev):b=min(b,round(ev[n+1][0]*30)/30)
    if a>t+.001:lst.append(('blank.png',a-t))
    draw([x.strip('.,') for x in w],F,1500).save(f'sub/{n:03d}.png');lst.append((f'{n:03d}.png',b-a));t=b;srt.append(f"{n+1}\n{ts(a)} --> {ts(b)}\n{' '.join(w)}\n")
lst.append(('blank.png',end+1-t));open('subs.txt','w').write('ffconcat version 1.0\n'+''.join(f"file 'sub/{f}'\nduration {d:.4f}\n" for f,d in lst)+"file 'sub/blank.png'\n")
open('subs.srt','w').write('\n'.join(srt))
print(' | '.join(' '.join(w) for _,_,w in ev))
