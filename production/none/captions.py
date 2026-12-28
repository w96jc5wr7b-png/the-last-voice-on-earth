import json
W=json.load(open('cap.json'));G=[]
for w in W:
    if G and G[-1][-1][4]==w[4] and len(G[-1])<3 and w[1]-G[-1][-1][2]<.3 and G[-1][-1][0][-1] not in '.,!?' and len(' '.join(x[0] for x in G[-1])+w[0])<17:G[-1].append(w)
    else:G.append([w])
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
L=[]
for i,g in enumerate(G):
    end=min(g[-1][2]+.35,G[i+1][0][1] if i+1<len(G) else 99,26.35)
    L.append((g[0][1],end,' '.join(x[0] for x in g)))
open('k.ass','w').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: C,FONTX,76,&H00FFFFFF,&H00101010,&H80000000,-1,1,6,2,2,40,40,612
[Events]
Format: Layer, Start, End, Style, Text
'''.replace('FONTX',__import__('sys').argv[1])+''.join(f'Dialogue: 0,{f(a)},{f(b)},C,{{\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{t}\n' for a,b,t in L))
print([(round(a,1),t) for a,b,t in L])
