import json
from tl import TOTAL,OUT,CUT,at,HOME
W=json.load(open('cap.json'));G=[]
for w in W:
    if G and G[-1][-1][4]==w[4] and len(G[-1])<4 and w[1]-G[-1][-1][2]<.35 and G[-1][-1][0][-1] not in '.,!?' and len(' '.join(x[0] for x in G[-1])+w[0])<19:G[-1].append(w)
    else:G.append([w])
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60);L=[]
for i,g in enumerate(G):
    end=min(g[-1][1]+1.1,max(g[-1][1]+.35,g[-1][2]+.3),G[i+1][0][1] if i+1<len(G) else 1e3,OUT[HOME[g[0][4]]]+CUT[HOME[g[0][4]]][1]-CUT[HOME[g[0][4]]][0]+(1 if g[0][4]=='n3' else 0));L.append((g[0][1],end,' '.join(x[0] for x in g)))
open('k.ass','w').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: C,Inter,84,&H00FFFFFF,&H00101010,&H80000000,-1,1,7,2,2,60,60,440
[Events]
Format: Layer, Start, End, Style, Text
'''+''.join(f'Dialogue: 0,{f(a)},{f(b)},C,{{\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{t}\n' for a,b,t in L))
print([(round(a,1),round(b-a,2),t) for a,b,t in L])
