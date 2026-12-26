"""Tagalog voices: Kokoro (Apache-2.0) fed Tagalog phonemes. WORK = folder with m/kok. python voice.py [speaker|shot_line ...]"""
import os,re,sys,json,numpy as np,soundfile as sf,librosa
from script import S
W=os.environ['WORK'];os.makedirs(W+'/vo',exist_ok=True)
# words whose stress is not on the second-to-last vowel
FINAL='''ako ikaw kayo kami sila akin iyan hindi magandang nagpaparaya bibili manok mukhang nagkakasiyahan diyan natira ngayon kapag tagal naghihintay lagnat magpahinga nagpapakamatay gusto huwag mandamay ilang linggo nasaan ulan sakit pagod bunso darating dalawang limang daan isa uuwi sasakay gagalaw lahat kapatid nabili kasi binili aanhin wala tabi naman maging nasusuklian likod responsibilidad inihahatid hinihintay ligtas uwi noh ito iyan'''.split()
RESP=dict(birthday='bˈɜɾtdA',dress='dɾˈɛs',fried='fɾˈId',chicken='tʃˈɪkɛn',delivery='dɛlˈivɛɾi',school='ɪskˈul',teacher='tˈitʃɛɾ',surprise='sʊɾpɾˈIs',sorry='sˈɔɾi',order='ˈɔɾdɛɾ',sir='sˈɛɾ',angel='ˈAndʒɛl',ivan='ˈIvan',gela='dʒˈɛla',jaja='dʒˈadʒa',traffic='tɾˈafik',aling='ˈalɪŋ',miss='mˈis',**{"ma'am":'mˈæm'},kuya='kˈujA'[:-1]+'a',mga='maŋa',ng='naŋ',iho='ˈiho',maria='maɾˈia',tuition='tʊjˈiʃɔn',rider='ɹˈIdɛɾ')
SOFT=set('ang sa na at si ni ay ko mo ka po ba ha lang kung may pa rin din e o ah kay daw'.split())   # little words carry no beat of their own
def g2p(tx):
    out=[]
    for tok in re.findall(r"[a-zA-Z']+|[.,!?]",tx.replace('-',' ')):
        if tok in '.,!?': out.append(tok);continue
        w=tok.lower()
        if w in RESP: out.append(' '+RESP[w]);continue
        v=[i for i,c in enumerate(w) if c in 'aeiou'];st=-1 if w in SOFT else (v[-1] if len(v)==1 or w in FINAL else v[-2]) if v else -1
        p='';i=0
        while i<len(w):
            c=w[i];n=w[i:i+2]
            if i==st:p+='ˈ'
            if n=='ng':p+='ŋ';i+=2;continue
            if n=='ts':p+='tʃ';i+=2;continue
            if n=='iy' and w[i+2:i+3] in('a',''): p+='ij';i+=2;continue
            if c in 'aeiou' and i and w[i-1] in 'aeiou':p=p[:-1]+'ʔˈ' if p.endswith('ˈ') else p+'ʔ'
            p+={'y':'j','r':'ɾ','e':'ɛ','o':'ɔ','g':'ɡ','c':'k','j':'dʒ','f':'f','v':'v'}.get(c,c);i+=1
        out.append(' '+p)
    return ''.join(out).strip()
# speaker: engine/voice, speed, pitch (semitones), gain
P={'ivan':('am_michael',1.0,0),'ivang':('am_michael',1.1,1.8),'ivans':('am_michael',.8,-.2),'ivanf':('am_michael',1.08,1.6),'ivanp':('am_michael',1.0,0),'nar':('bm_george',.88,-2.0),
 'gela':('af_heart',.95,0),'gelas':('af_heart',.78,0),'jaja':('af_bella',1.02,1.4),'jajas':('af_bella',.86,1.4),
 'angel':('jf_alpha',1.0,2.6),'angels':('jf_alpha',.82,2.4),'angelx':('jf_alpha',.62,3.4),'bata':('jf_nezumi',1.02,3),
 'nena':('ef_dora',1.0,0),'suki':('em_alex',1.0,0),'pare':('im_nicola',1.02,-.8),'rider':('pm_alex',1.1,0),'bf':('am_puck',.95,0),'lola':('af_nicole',.9,-2.5),
 'maam':('bf_emma',1.08,0),'sir':('am_fenrir',1.06,0),'titser':('bf_isabella',.98,0),'seller':('af_sarah',1.0,.5),'hold':('am_onyx',.92,-2),'crowd':('em_santa',1.12,1)}
SR=48000
if __name__=='__main__':
    from kokoro_onnx import Kokoro
    k=Kokoro(W+'/m/kok/onnx/model.onnx',W+'/m/kok/v.npz');only=sys.argv[1:]
    for sid,_,_,ls in S:
        for i,l in enumerate(ls):
            if only and f'{sid}_{i}' not in only and l[0] not in only: continue
            v,sp,ps=P[l[0]]
            a,sr=k.create(g2p(l[1]),voice=v,speed=sp,is_phonemes=True)
            a=librosa.resample(np.asarray(a,dtype=np.float32),orig_sr=sr,target_sr=SR)
            if ps:a=librosa.effects.pitch_shift(a,sr=SR,n_steps=ps)
            a,_=librosa.effects.trim(a,top_db=36);r=np.sqrt((a[np.abs(a)>.02*np.abs(a).max()]**2).mean());a=a*.11/r;a=np.tanh(a*1.1)/1.1
            sf.write(f'{W}/vo/{sid}_{i}.wav',np.pad(a,(1200,2400)),SR)
