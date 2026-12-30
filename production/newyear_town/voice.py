"""Narration (Kokoro am_michael) + word timings from phoneme shares inside each pause-delimited phrase."""
import json,re,numpy as np,soundfile as sf,sys
from kokoro_onnx import Kokoro
# id, speed, gap after, text
L=[
('a1',1.2,.06,"In this town, whatever you wish for at midnight on New Year's Eve, actually comes true."),
('a2',1.2,.1,"Nobody knows why. You just have to say it out loud."),
('b1',1.22,.08,"My neighbor wished for a million dollars. Now he owns the whole street."),
('c1',1.22,.08,"The lunch lady wished she was taller. Now she has to duck under airplanes."),
('d1',1.22,.12,"And my best friend Kyle wished school didn't exist. It was gone by breakfast."),
('e1',1.18,.08,"Everybody always has a wish ready. Except me."),
('e2',1.18,.08,"Last year, I sneezed at midnight."),
('e3',1.15,.2,"We got tissues for twelve months."),
('f1',1.2,.05,"So this year, I practiced."),
('f2',1.2,.03,"I wish for a dog."),
('f3',1.25,.03,"I wish for a dog."),
('f4',1.3,.12,"I wish for a dog."),
('g1',1.2,.08,"Eleven fifty-nine. The whole town is in the square. Three. Two."),
('h1',1.2,.05,"Then my little sister stepped on my foot."),
('h2',1.2,.35,"And I yelled, I wish everyone would just stop!"),
('h3',1.05,.55,"And everyone did."),
('i1',1.2,.08,"At first, it was amazing."),
('i2',1.22,.06,"I ate everybody's cake."),
('i3',1.22,.06,"I drove the mayor's car."),
('i4',1.22,.25,"I drew a mustache on Kyle."),
('j1',1.08,.15,"But after three days, it got really quiet."),
('j2',1.1,.6,"I told my best joke. Nobody laughed."),
('k1',1.12,.1,"And the clock was frozen too. So there was never going to be another midnight."),
('k2',1.2,.1,"So I climbed the tower, and I pushed it around myself."),
('k3',1.05,.3,"And I wished for everybody back."),
('l1',1.2,.1,"Boom. Fireworks."),
('l2',1.15,.08,"Mom hugged me."),
('l3',1.2,.2,"Kyle asked why he had a mustache."),
('m1',1.18,.15,"And my little sister still had one wish left. She wished for a dog."),
('m2',1.1,.1,"She forgot to say what size."),
]
if __name__=='__main__':
  k=Kokoro('models/kokoro.onnx','models/voices.bin'); print([o.name for o in k.sess.get_outputs()])
  out=[];t=.15;SR=24000;audio=[np.zeros(int(.15*SR))]
  for id,sp,gap,tx in L:
    a,sr=k.create(tx,voice=sys.argv[1] if len(sys.argv)>1 else 'am_puck',speed=sp,lang='en-us')
    e=np.convolve(np.abs(a),np.ones(480)/480,'same');on=np.where(e>.012*max(1,e.max()/.3))[0];a=a[max(0,on[0]-480):on[-1]+1400];e=np.convolve(np.abs(a),np.ones(480)/480,'same')
    d=len(a)/SR
    # silent runs >=110ms inside
    q=e<.05*e.max();runs=[];i=0
    while i<len(q):
      if q[i]:
        j=i
        while j<len(q) and q[j]:j+=1
        if j-i>.11*SR and i>.1*SR and j<len(q)-.1*SR:runs.append((i/SR,j/SR))
        i=j
      else:i+=1
    ph=[p for p in re.split(r'(?<=[,.?!])\s+',tx)]; need=len(ph)-1
    runs=sorted(sorted(runs,key=lambda r:r[0]-r[1])[:need])
    pw=[[(w,len(re.sub(r'[^a-zəɪʊɛɔæʌɑɹðθʃʒŋɡɾɚɜʤʧ]','',k.tokenizer.phonemize(w,'en-us')))+.7) for w in p.split()] for p in ph]
    if len(runs)<need: print('merge',id,len(runs),need); pw=[sum(pw,[])];runs=[]
    segs=[];s=0.02
    for r in runs: segs.append((s,r[0]));s=r[1]
    segs.append((s,d-.05)); ws=[]
    for (s,f),p in zip(segs,pw):
      tot=sum(x[1] for x in p);c=s
      for w,n in p: ws.append([w,round(t+c,3),round(t+c+n/tot*(f-s),3)]);c+=n/tot*(f-s)
    out.append(dict(id=id,start=round(t,3),end=round(t+d,3),text=tx,words=ws)); audio+=[a,np.zeros(int(gap*SR))]; t+=(len(a)+int(gap*SR))/SR
    print(id,round(t,2),round(d,2))
  audio.append(np.zeros(int(2.6*SR)));x=np.concatenate(audio);sf.write('vo.wav',x,SR);json.dump(dict(dur=len(x)/SR,lines=out),open('vo.json','w'),indent=0);print('TOTAL',len(x)/SR)
