"""Joins the narration -> vo.wav, words.json, t.json (shot lengths cut on the words)"""
import json,re,subprocess,numpy as np
from scipy.io import wavfile
R=48000; GAP={'a':.12,'b':.22,'c':.2,'k':.2,'d':.22,'l':.22,'e':.22,'f':.55,'g':.4,'h':.45,'i':.35,'j':.7}
W=[];out=[];t=0;ST={}
for n,g in GAP.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'vo/{n}.mp3','-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,'f4')
    a=json.load(open(f'vo/{n}.json')); c=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds']
    loud=np.where(abs(x)>.012)[0]; i0=max(0,loud[0]-int(.04*R)); i1=min(len(x),loud[-1]+int(.12*R)); t+=g; ST[n]=t
    txt=''.join(c); hide=[m.span() for m in re.finditer(r'\[.*?\]',txt)]
    for m in re.finditer(r'\S+',re.sub(r'\[.*?\]',lambda q:' '*len(q[0]),txt)): W.append([m[0],round(t+s[m.start()]-i0/R,3),round(t+e[m.end()-1]-i0/R,3),n])
    seg=x[i0:i1].copy(); lv=np.sqrt((seg[abs(seg)>.012]**2).mean()); hi=np.convolve(abs(seg),np.ones(4800)/4800,'same'); seg*=.13/lv; y0=np.clip(.10/(hi*.13/lv+.012),.8,1.9); seg*=np.convolve(np.pad(y0,(4800,4800),'edge'),np.ones(9601)/9601,'valid')[:len(seg)]   # even level inside and between lines
    out+=[np.zeros(int(round(t*R))-sum(map(len,out))),seg]; t+=(i1-i0)/R
END=t+2.2; out.append(np.zeros(int(END*R)-sum(map(len,out)))); v=np.concatenate(out)
wavfile.write('vo.wav',R,(v/abs(v).max()*.9*32767).astype('int16')); json.dump(W,open('words.json','w'))
def at(l,word,k=0): return [w[1] for w in W if w[3]==l and w[0].strip('.,?!').lower()==word][k]
CUT=[('a1',0),('b1',ST['b']-.15),('b2',at('b','above')-.1),('c1',ST['c']-.12),('c2',at('c','you')-.1),('k1',ST['k']-.12),('k2',at('k','lunch')-.12),
('d1',ST['d']-.15),('d2',at('d','and')-.1),('l1',ST['l']-.12),('l2',at('l','you',1)-.1),('e1',ST['e']-.12),('e2',at('e','and')-.1),('e3',at('e','planet')-.1),
('f0',ST['f']-.35),('f1',at('f','chasing')-.15),('f2',at('f','helicopters')-.12),('f3',at('f','governments')-.12),('g1',ST['g']-.25),('g2',at('g','higher',1)-.15),('h1',ST['h']-.3),('h2',at('h','ice')-.1),('h3',at('h','you')-.1),('h4',at('h','and')-.15),
('i1',ST['i']-.2),('i2',at('i','nobody')-.15),('j1',ST['j']-.45),('j2',at('j','if')-.1)]
T=[round(c[1]*24)/24 for c in CUT]+[round(END*24)/24]
S=[{'id':c[0],'t':T[i],'dur':T[i+1]-T[i]} for i,c in enumerate(CUT)]
json.dump({'shots':S,'end':T[-1]},open('t.json','w')); print(round(END,2),[(s['id'],round(s['t'],2),round(s['dur'],2)) for s in S])
