import json,subprocess,base64,sys,re
LEO,MOM,ZOE='bIHbv24MWmeRgasZH58o','cgSgspJ2msm6clMCkdW9','FGY2WhTYpPnrIDTdsKH5';T,P='pqHfZKP75CvOlQylNhV4','pNInz6obpgDQGcFmaJgB'
L=[('m1',MOM,'[cheerful, calling] Leo! Did you brush your teeth?'),('l1',LEO,'[deadpan] Yes.'),
('n1',LEO,'[deadpan narration] On Monday, every lie started growing you... a new hand.'),
('z1',ZOE,'[excited child] Do you like my drawing?'),('l2',LEO,"[awkward, lying] It's... beautiful."),
('t1',T,'[stern old teacher] Leo. Where is your homework?'),('l3',LEO,'[deadpan] My dog ate it.'),('t2',T,'[suspicious] You have a dog?'),('l4',LEO,'[hesitant] Yes.'),
('p1',P,'[grand political speech, booming] I have never lied to the people!'),
('n2',LEO,'[deadpan narration] By Friday, I had eight hands. Honestly? Kind of useful.'),('n3',LEO,'[deadpan narration] Until they stopped getting along.'),
('l5',LEO,"[flat, defeated] Mom? I'm stuck."),
('z2',ZOE,'[know-it-all child] Just tell the truth, dummy. They fall off!'),
('l6',LEO,"[sighs] I didn't brush my teeth. [pause] I never did my homework. [pause] And your drawing... scared me."),('z3',ZOE,'[offended child] Hey!'),
('l7',LEO,'[quiet, curious] Mom? Why do you always wear that coat?'),('m2',MOM,"[nervous, fake cheerful] I'm just cold, sweetie."),
('l8',LEO,'[soft, stunned] How many lies did you tell?'),('m3',MOM,'[gentle, tender] Just the ones you needed.'),
('m4',MOM,"[exhausted, whispering, gentle] I'm not tired."),('m5',MOM,'[soft, warm] I already ate.'),('m6',MOM,"[whispering, close to tears] Everything's going to be okay."),
('l9',LEO,"[small voice] So... Biscuit isn't really at the farm?"),('m7',MOM,'[long pause, guilty, unconvincing] ...He is.')]
if len(sys.argv)>1:L=[x for x in L if x[0] in sys.argv[1:]]
for n,v,t in L:
    r=subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout;d=json.loads(r)
    if 'audio_base64' not in d:print(n,str(d)[:200]);continue
    open(f'vo/{n}.mp3','wb').write(base64.b64decode(d['audio_base64']));a=d['alignment'];json.dump(a,open(f'vo/{n}.json','w'))
    c=a['characters'];s=a['character_start_times_seconds'];e=a['character_end_times_seconds'];x=''.join(c)
    print(n,round(e[-1],2),[(m[0],round(s[m.start()],2),round(e[m.end()-1],2)) for m in re.finditer(r'\[[^\]]*\]|\S+',x) if m[0][0]!='['])
