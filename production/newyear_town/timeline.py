import json
V=json.load(open('vo.json'));L={l['id']:l for l in V['lines']};end=V['dur']
W=lambda i,w,n=0:[x for x in L[i]['words'] if x[0].lower().strip('.,!?')==w][n][1]
s=lambda i:L[i]['start']-.03
S=[('a1',0),('a2',s('a2')),('b1',s('b1')),('b2',W('b1','now')),('c1',s('c1')),('c2',W('c1','now')),('d1',s('d1')),('d2',W('d1','it')),
('e1',s('e1')),('e2',s('e2')),('e3',s('e3')),('f1',s('f1')),('f2',s('f2')),('f3',s('f3')),('f4',s('f4')),('g1',s('g1')),('g2',W('g1','the')),('h1',s('h1')),('h2',s('h2')),('h3',s('h3')),
('i1',s('i1')),('i2',s('i2')),('i3',s('i3')),('i4',s('i4')),('j1',s('j1')),('j2',s('j2')),('k1',s('k1')),('k2',s('k2')),('k3',s('k3')),('l1',s('l1')),('l2',s('l2')),('l3',s('l3')),('m1',s('m1')),('m2',s('m2')),('m3',end-1.75)]
S=[(i,round(t*30)/30) for i,t in S]
A={'h2':dict(b=W('h2','i',1),a=L['h2']['end']),'j2':dict(a=W('j2','nobody')),'k2':dict(a=W('k2','i',1)-.05),'m1':dict(a=W('m1','she')),'m2':dict(a=L['m2']['end']-.42)}
out=[]
for k,(i,t) in enumerate(S):
    n=S[k+1][1] if k+1<len(S) else end
    out.append(dict(id=i,start=t,dur=round(n-t,4),voice=[0],words={a:b-t for a,b in A.get(i,{}).items()}))
json.dump(dict(dur=end,shots=out),open('tl.json','w'),indent=0);print(' '.join(f"{o['id']}:{o['start']:.1f}+{o['dur']:.1f}" for o in out))
