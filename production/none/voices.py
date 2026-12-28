import json,subprocess,base64,sys
from concurrent.futures import ThreadPoolExecutor as P
L=[('l1','bIHbv24MWmeRgasZH58o','[deadpan] This morning, everyone on Earth woke up with a superpower.'),
('m1','cgSgspJ2msm6clMCkdW9','[cheerful] Morning, sweetie! Want some toast?'),
('l2','bIHbv24MWmeRgasZH58o','[deadpan] I\'m good.'),
('z1','FGY2WhTYpPnrIDTdsKH5','[excited, childlike] Leo! Leo! What power did you get?'),
('l3','bIHbv24MWmeRgasZH58o','[flat, tired sigh] It says... none.'),
('z2','FGY2WhTYpPnrIDTdsKH5','[laughing, mocking child] None?! [laughs] You got nothing!'),
('m2','cgSgspJ2msm6clMCkdW9','[worried, calling out] Zoe?! No flying in the kitchen!'),
('l4','bIHbv24MWmeRgasZH58o','[quiet, puzzled] Huh.'),
('z3','FGY2WhTYpPnrIDTdsKH5','[dazed, groaning child] Ow... that never happened before.')]
def go(x):
    n,v,t=x
    for m in('eleven_v3','eleven_multilingual_v2'):
        tx=t if m=='eleven_v3' else __import__('re').sub(r'\[.*?\] ?','',t)
        r=subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':tx,'model_id':m,'voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout
        d=json.loads(r)
        if 'audio_base64' in d:
            open(n+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d.get('alignment'),open(n+'.json','w'));a=d['alignment'];return n,m,a and round(a['character_end_times_seconds'][-1],2)
        err=str(d)[:200]
    return n,err
if len(sys.argv)>1:L=[x for x in L if x[0] in sys.argv[1:]]
for r in P(1).map(go,L):print(r)
