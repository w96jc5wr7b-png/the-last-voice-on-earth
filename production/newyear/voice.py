"""Narration (Kokoro am_michael) + word timings from phoneme shares inside each pause-delimited phrase."""
import json,re,numpy as np,soundfile as sf,sys
from kokoro_onnx import Kokoro
# id, speed, gap after, text
L=[
('s1a',1.0,.12,"Every New Year's Eve, millions of people make wishes."),
('s1b',1.02,.1,"Some want money, some want love, and others just want their lives to change."),
('s1c',1.0,.55,"But imagine if, this year, every single wish actually came true."),
('s2a',1.08,.15,"At midnight, everything changed!"),
('s2b',1.12,.12,"A broke man who wished to be a billionaire woke up in a mansion, buried in gold!"),
('s2c',1.12,.12,"A lonely woman wished to never feel alone again. Now, hundreds of people follow her everywhere!"),
('s2d',1.12,.12,"A teenager wished to be famous, and by morning, the whole planet knew his name!"),
('s2e',1.12,.12,"A lazy student wished he'd never have to study again. Every school on Earth vanished overnight!"),
('s2f',1.12,.3,"And a man who wished he could eat anything without gaining weight? He got a mountain of food!"),
('s3a',1.03,.1,"At first, everyone thought it was the best day ever."),
('s3b',1.0,.2,"But soon, they realized that getting exactly what you wish for doesn't always mean getting what you need."),
('s3c',1.03,.15,"The billionaire looked around, and saw that everyone was smiling at his money, not at him."),
('s3d',1.03,.15,"The woman couldn't find one quiet minute, not even behind a locked door."),
('s3e',1.03,.15,"The teenager just wanted to buy ice cream, like he used to. He couldn't even cross the street."),
('s3f',1.03,.15,"The student dreamed of becoming a pilot, but there was nowhere left to learn."),
('s3g',1.0,.35,"And the man with endless food took one more bite, and tasted nothing."),
('s4a',.96,.15,"By the end of the day, people started understanding something."),
('s4b',.96,.15,"Some wishes were made out of frustration."),
('s4c',.96,.3,"Others were made without thinking about what would happen next."),
('s5a',.94,.2,"Maybe the problem was never that people didn't get what they wished for."),
('s5b',.92,.1,"Maybe it was that they never stopped to think about what they were wishing for."),
]
if __name__=='__main__':
  k=Kokoro('models/kokoro.onnx','models/voices.bin'); print([o.name for o in k.sess.get_outputs()])
  out=[];t=.15;SR=24000;audio=[np.zeros(int(.15*SR))]
  for id,sp,gap,tx in L:
    a,sr=k.create(tx,voice=sys.argv[1] if len(sys.argv)>1 else 'am_michael',speed=sp,lang='en-us')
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
  audio.append(np.zeros(int(3.6*SR)));x=np.concatenate(audio);sf.write('vo.wav',x,SR);json.dump(dict(dur=len(x)/SR,lines=out),open('vo.json','w'),indent=0);print('TOTAL',len(x)/SR)
