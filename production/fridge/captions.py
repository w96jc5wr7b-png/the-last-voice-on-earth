# words.json -> burned-in captions (.ass) and a plain .srt.  usage: python3 captions.py DIR
import json,sys
D=sys.argv[1];W=json.load(open(f'{D}/words.json'));G=[]
for w in W:
    g=G[-1] if G else None
    if g and g[-1][3]==w[3] and len(g)<3 and w[1]-g[-1][2]<.3 and g[-1][0].rstrip('"”')[-1] not in '.,!?:' and len(' '.join(x[0] for x in g)+w[0])<18:g.append(w)
    else:G.append([w])
f=lambda t:'%d:%02d:%05.2f'%(t//3600,t%3600//60,t%60)
q=lambda t:'%02d:%02d:%06.3f'%(t//3600,t%3600//60,t%60)
L=[(g[0][1],min(g[-1][2]+.35,G[i+1][0][1] if i+1<len(G) else 99e9,106.78),' '.join(x[0] for x in g)) for i,g in enumerate(G)]
KEY={'universe?','city.','him.','DOOR."','CLOSE','DISASTERS.','disasters.','flood.','meteor.','dark.','statue.','shaking!','world.','light.','screaming.'}
hl=lambda t:' '.join('{\\c&H3CD2FF&}'+w+'{\\c&HFFFFFF&}' if w in KEY else w for w in t.split())
open(f'{D}/c.ass','w').write('''[Script Info]
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: C,Inter Black,84,&H00FFFFFF,&H00101010,&H80000000,-1,1,7,2,2,50,50,430
[Events]
Format: Layer, Start, End, Style, Text
'''+''.join(f'Dialogue: 0,{f(a)},{f(b)},C,{{\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{hl(t)}\n' for a,b,t in L))
S=[]
for w in W:
    s=S[-1] if S else None
    if s and s[-1][3]==w[3] and len(' '.join(x[0] for x in s))<44 and s[-1][0].rstrip('"')[-1] not in '.!?':s.append(w)
    else:S.append([w])
open(f'{D}/c.srt','w').write('\n'.join(f"{i+1}\n{q(s[0][1]).replace('.',',')} --> {q(min(s[-1][2]+.15,S[i+1][0][1]-.01 if i+1<len(S) else 99e9)).replace('.',',')}\n{' '.join(x[0] for x in s)}\n" for i,s in enumerate(S)))
print([t for _,_,t in L]);print('min dur',min(b-a for a,b,_ in L))
