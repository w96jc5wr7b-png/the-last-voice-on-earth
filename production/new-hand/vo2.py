import json,subprocess,base64,sys,re
LEO,MOM,ZOE,P,N='bIHbv24MWmeRgasZH58o','cgSgspJ2msm6clMCkdW9','FGY2WhTYpPnrIDTdsKH5','pNInz6obpgDQGcFmaJgB','TX3LPaxmHKxFdv7VOQHJ'
L=[('N1',N,'[excited] What if... every time you LIED... you grew a brand new HAND?!'),
('N2',N,'[playful, fast] This is Leo. And Leo tells a LOT of lies!'),
('L1',LEO,'[screaming] AAAH! What is THAT?!'),
('Z1',ZOE,'[giggling, amazed] Whoa! It waved at me!'),
('N3',N,'[laughing, fast] Uh-oh! Another lie, another hand!'),
('K1',ZOE,'[disgusted, loud] Ewwww!'),('K2',ZOE,'[amazed, shouting] Whoa! So cool!'),('K3',ZOE,'[laughing hard] Hahahaha!'),
('N4',N,'[excited, fast] Ooh, here comes another one!'),
('P2',P,'[panicking, shouting] No, no, no! AAAH!'),('Z2',ZOE,'[laughing] He has SO many hands!'),
('N5',N,'[excited, fast] By Friday, Leo had EIGHT hands! Pizza hand! Phone hand! Homework hand! Best week EVER!'),
('N6',N,'[dramatic, fast] Until... the hands started FIGHTING!'),
('L2',LEO,"[yelling] Ow! Hey! Stop it! That's MY pizza!"),('L3',LEO,"[struggling, panicked] Help! I'm stuck!"),
('Z3',ZOE,'[laughing] Just tell the truth, silly! They fall off!'),
('L4',LEO,"[blurting out] I didn't brush my teeth!"),('Z4',ZOE,"[excited] It's working!"),('L5',LEO,'[blurting out] I never did my homework!'),('L6',LEO,'[nervous] And your drawing... scared me.'),
('N7',N,'[mysterious whisper] But wait... why does Mom ALWAYS wear that giant coat?'),
('L7',LEO,"[curious] Mom? What's under your coat?"),('M1',MOM,'[nervous] Uh-oh...'),
('L8',LEO,'[screaming, amazed] WHOOOA!'),('N8',N,'[warm, gentle] Thirty-six hands... and one really, REALLY big hug.'),
('L9',LEO,'[shouting, annoyed] MOM!'),('N9',N,'[playful] So... how many hands would YOU have?')]
if len(sys.argv)>1:L=[x for x in L if x[0] in sys.argv[1:]]
print('chars',sum(len(t) for _,_,t in L))
for n,v,t in L:
    r=subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v3','voice_settings':{'stability':.0 if n[0]!='N' else .5,'similarity_boost':.8}})],capture_output=True,text=True).stdout;d=json.loads(r)
    if 'audio_base64' not in d:print(n,str(d)[:200]);continue
    open(f'vo/{n}.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open(f'vo/{n}.json','w'))
