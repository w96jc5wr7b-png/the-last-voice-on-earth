"""Subtitles in the user's house style: small, white, Bebas Neue, black shadow, at the bottom -> c.ass, c.srt"""
import json
W=json.load(open('words.json'));END=json.load(open('t.json'))['end'];G=[]
for w in W:
    g=G[-1] if G else None
    if g and g[-1][3]==w[3] and g[-1][0][-1] not in '.!?' and len(' '.join(x[0] for x in g)+w[0])<34: g.append(w)
    else: G.append([w])
# no one-word leftovers unless the word is a sentence of its own
i=1
while i<len(G):
    a,b=G[i-1],G[i]
    if len(b)==1 and a[-1][0][-1] not in '.!?' and a[0][3]==b[0][3] and len(a)>2: b.insert(0,a.pop())
    i+=1
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
q=lambda t:('%02d:%02d:%06.3f'%(t//3600,t%3600//60,t%60)).replace('.',',')
L=[(g[0][1],min(g[-1][2]+.35,G[i+1][0][1]-.01 if i+1<len(G) else END-.8),' '.join(x[0] for x in g)) for i,g in enumerate(G)]
open('c.ass','w').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Spacing, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: S,Bebas Neue,64,&H00000000,&H00000000,&H00000000,0,1.5,1,3,0,2,90,90,330
Style: C,Bebas Neue,64,&H00FFFFFF,&H00000000,&H50000000,0,1.5,1,0,3,2,90,90,330
[Events]
Format: Layer, Start, End, Style, Text
'''+''.join(f'Dialogue: 0,{f(a)},{f(b)},S,{{\\blur7}}{t}\nDialogue: 1,{f(a)},{f(b)},C,{t}\n' for a,b,t in L))
open('c.srt','w').write('\n'.join(f'{i+1}\n{q(a)} --> {q(b)}\n{t}\n' for i,(a,b,t) in enumerate(L)))
print([t for *_,t in L])
