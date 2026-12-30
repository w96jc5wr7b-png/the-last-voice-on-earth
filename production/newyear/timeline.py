import json,sys
V=json.load(open('vo.json'));L={l['id']:l for l in V['lines']}
W=lambda i,w,n=0:[x for x in L[i]['words'] if x[0].lower().strip('.,!?')==w][n][1]
s=lambda i:L[i]['start']-.04
mid=s('s2a')
S=[('1a',0),('1b',W('s1b','some')),('1c',W('s1b','some',1)-.04),('1d',W('s1b','others')-.12),('1e',s('s1c')),('2a',mid),
('2b1',s('s2b')),('2b2',W('s2b','woke')),('2b3',W('s2b','buried')-.08),('2c1',s('s2c')),('2c2',W('s2c','hundreds')+.35),
('2d1',s('s2d')),('2d2',W('s2d','and')),('2d3',W('s2d','planet')-.1),('2e1',s('s2e')),('2e2',W('s2e','every')),('2f1',s('s2f')),('2f2',W('s2f','he',1)),
('3a',s('s3a')),('3b1',s('s3b')),('3b2',W('s3b',"doesn't")-.9),('3c1',s('s3c')),('3c2',W('s3c','not')-.7),('3d1',s('s3d')),('3d2',W('s3d','not')),
('3e1',s('s3e')),('3e2',W('s3e',"couldn't")+.2),('3f',s('s3f')),('3g1',s('s3g')),('3g2',W('s3g','and',1)),
('4a',s('s4a')),('4b',s('s4b')),('4c1',s('s4c')),('4c2',W('s4c','thinking')+.5),('5a',s('s5a')),('5b',s('s5b'))]
S=[(i,round(t*30)/30) for i,t in S];end=V['dur']
A={'2c1':W('s2c','now'),'2e2':W('s2e','vanished'),'3e1':W('s3e','used'),'3f':W('s3f','but'),'5b':L['s5b']['end']}
out=[]
for k,(i,t) in enumerate(S):
    n=S[k+1][1] if k+1<len(S) else end
    g={'mid':mid-t} if i[0]=='1' else {'a':A[i]-t} if i in A else {}
    out.append(dict(id=i,start=t,dur=round(n-t,4),voice=[0],words=g))
json.dump(dict(dur=end,shots=out),open('tl.json','w'),indent=0)
print(' '.join(f"{o['id']}:{o['start']:.1f}+{o['dur']:.1f}" for o in out))
