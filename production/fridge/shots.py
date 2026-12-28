import re,json
s=open('/home/user/the-last-voice-on-earth/blocky/partfridge.js').read()
c=re.search(r'CUT=\{(.*?)\};',s).group(1);W=json.load(open('/tmp/claude-0/s/331482154292/scratchpad/f/words.json'))
L=[(a,float(b),float(d)) for a,b,d in re.findall(r'(\w+):\[([\d.]+),([\d.]+)\]',c)]
for (a,b,c1),(d,e,f) in zip(L,L[1:]): assert c1==e,(a,d)
json.dump({'shots':[{'id':a,'dur':round(e-b,3),'voice':[0],'words':W if a in('smile','off','giant') else []} for a,b,e in L]},open('/tmp/claude-0/s/331482154292/scratchpad/f/t.json','w'));print(len(L),L[-1])
