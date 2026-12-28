import json
from tl2 import film as at,OUT,SH,TOTAL,S
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60);EV=[]
W=[w for w in json.load(open(S+'cap2.json')) if w[4][:2]!='K3' and not(w[4]=='K2dog' and w[0]!='Whoa!') and w[4]!='K2yes'];G=[];cur={}
for w in W:
    g=G[-1] if G else None
    if g and g[-1][4]==w[4] and len(g)<4 and w[1]-g[-1][2]<.4 and g[-1][0][-1] not in '.,!?' and len(' '.join(x[0] for x in g)+w[0])<18:g.append(w)
    else:G.append([w])
G.sort(key=lambda g:g[0][1]);COL=dict(nar='&H00FFFFFF',zoe='&H00C8A0FF',kid1='&H0080C8FF',kid2='&H00FFD890',mom='&H00FFB8D8',teach='&H00B0F0C8',pol='&H00FFC8A0',leo='&H0080E8FF')
for i,g in enumerate(G):
    a=g[0][1];nx=G[i+1][0][1] if i+1<len(G) else TOTAL;b=min(max(g[-1][2]+.35,a+.5),nx);who=g[0][3];big=g[0][4][:2]=='N1'
    for j,w in enumerate(g):
        s=max(a,w[1]) if j else a;t=min(b,g[j+1][1]) if j+1<len(g) else b
        if t-s<.03:continue
        tx=' '.join((r'{\c&H00E1FF&}'+q[0]+r'{\c'+COL[who][:2]+COL[who][4:]+'&}') if k==j else q[0] for k,q in enumerate(g))
        pop=r'\fscx80\fscy80\t(0,80,\fscx106\fscy106)\t(80,140,\fscx100\fscy100)' if j==0 else ''
        EV.append((3,s,t,'C',r'{\c'+COL[who][:2]+COL[who][4:]+'&'+(r'\fs112' if big else '')+pop+'}'+tx))
# running count of hands
def rr(x,y,w,h,r):
    k=r*.45;return f'm {x+r} {y} l {x+w-r} {y} b {x+w-k:.0f} {y} {x+w} {y+k:.0f} {x+w} {y+r} l {x+w} {y+h-r} b {x+w} {y+h-k:.0f} {x+w-k:.0f} {y+h} {x+w-r} {y+h} l {x+r} {y+h} b {x+k:.0f} {y+h} {x} {y+h-k:.0f} {x} {y+h-r} l {x} {y+r} b {x} {y+k:.0f} {x+k:.0f} {y} {x+r} {y}'
HAND=' '.join([rr(18,38,56,50,18),rr(18,12,12,50,6),rr(33,2,12,60,6),rr(48,4,12,60,6),rr(62,14,12,50,6)])+' m 20 66 l 2 48 b -4 40 6 32 12 38 l 30 56'
C=[(at('grow',203.15),3,'LEO'),(at('draw',12.8),4,'LEO'),(at('dog',17.8),5,'LEO'),(at('yes',21.7),6,'LEO')]
C+=[(at('tv',22.1),2,'MAYOR')]+[(at('tv',24.1+(i*.3 if i<4 else .95+(i-4)*.05)),3+i,'MAYOR') for i in range(26)]
C+=[(OUT['many'],8,'LEO')]+[(at('truth',t),n,'LEO') for t,n in((41.85,7),(45.2,6),(45.32,5),(48.85,4),(48.98,3),(49.1,2))]+[(OUT['hey']+.2,0,'')]
C+=[(at('burst',60.4),2,'MOM')]+[(at('burst',60.62+i*.045),3+i,'MOM') for i in range(34)]+[(OUT['tired'],0,''),(OUT['hug'],36,'MOM'),(at('heis',90.5),37,'MOM'),(TOTAL,0,'')]
Y=195
for (a,n,w),(b,_,_) in zip(C,C[1:]):
    if n==0 or b-a<.01:continue
    wd=470 if w=='MAYOR' else 400;x0=540-wd/2;p=r'\fscx118\fscy118\t(0,160,\fscx100\fscy100)'
    EV+=[(0,a,b,'B',r'{\pos(540,%d)%s\p1}'%(Y,r'\fscx106\fscy106\t(0,160,\fscx100\fscy100)')+rr(0,0,wd,124,40)),(1,a,b,'H',r'{\pos(%d,%d)\p1}'%(x0+64,Y)+HAND),(1,a,b,'N',r'{\an4\pos(%d,%d)\fs54}'%(x0+122,Y)+w),(1,a,b,'N',r'{\an5\pos(%d,%d)\fs92\c&H2B36E8&%s}'%(x0+wd-74,Y,p)+str(n))]
open(S+'k2.ass','w').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: C,Inter,92,&H00FFFFFF,&H00101010,&H80000000,-1,1,8,3,2,50,50,420
Style: B,Inter,20,&H00FFFFFF,&H00201818,&H80000000,0,1,7,4,5,0,0,0
Style: H,Inter,20,&H008FC0F0,&H00303030,&H00000000,0,1,0,0,5,0,0,0
Style: N,Inter,54,&H00201818,&H00FFFFFF,&H00000000,-1,1,0,0,5,0,0,0
[Events]
Format: Layer, Start, End, Style, Text
'''+''.join(f'Dialogue: {l},{f(max(0,a))},{f(b)},{s},{t}\n' for l,a,b,s,t in EV))
