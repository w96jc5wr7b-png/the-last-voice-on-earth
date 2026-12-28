import json,subprocess,re,numpy as np
S='/tmp/claude-0/s/622524402587/scratchpad/'
AT=dict(l1=('leo',.25),m1=('mom',4.15),l2=('leo',6.95),z1=('zoe',8.45),l3=('leo',11.35),z2=('zoe',14.72),m2=('mom',17.55),l4=('leo',21.95),z3=('zoe',22.95))
CUT=dict(re.findall(r"(\w+):\[([\d.,]+)\]",re.search(r"const CUT=\{(.*?)\};",open('/home/user/the-last-voice-on-earth/blocky/partkitchen.js').read())[1]))
out=[];cap=[]
for n,(who,t) in AT.items():
    a=json.load(open(f'{S}vo/{n}.json'));c=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds'];txt=''.join(c)
    tag=[False]*len(c)
    for m in re.finditer(r'\[[^\]]*\]',txt):
        for i in range(*m.span()):tag[i]=True
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{S}vo/{n}.mp3','-ac','1','-ar','30000','-f','f32le','-'],capture_output=True).stdout,'f4');k=len(x)//1000;env=np.sqrt((x[:k*1000].reshape(k,1000)**2).mean(1));env=env/np.percentile(env,96)
    env[env<.07]=0
    out.append(dict(who=who,t=t,d=len(x)/30000,ch=[[c[i].lower(),round(s[i],3)] for i in range(len(c)) if not tag[i]],env=[round(float(min(1,v)),2) for v in env]))
    for m in re.finditer(r'\[[^\]]*\]|\S+',txt):
        if m[0][0]!='[':cap.append([m[0],t+s[m.start()],t+e[m.end()-1],who,n])
shots=[dict(id=k,dur=round(float(v.split(',')[1])-float(v.split(',')[0]),3),voice=[0],words=out) for k,v in CUT.items()]
json.dump(dict(shots=shots),open(S+'k.json','w'));json.dump(cap,open(S+'cap.json','w'));print([(s['id'],s['dur']) for s in shots])
