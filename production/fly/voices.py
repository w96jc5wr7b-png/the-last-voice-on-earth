"""Narration (ElevenLabs). usage: voices.py [name ...]"""
import json,subprocess,base64,sys,re,os
N='TX3LPaxmHKxFdv7VOQHJ'   # Liam: energetic
L=[('a',"[excited] What if you could FLY?!"),
('b',"[excited] You wake up, and you're floating above your own bed!"),
('c',"[excited] No traffic! No tickets! You just GO, right over the rooftops!"),
('k',"[excited] Breakfast on the beach! Lunch on a mountaintop!"),
('d',"[amazed] You blast through the clouds, and the whole world looks brand new!"),
('l',"[happy] You race the birds! You ride the sunset!"),
('e',"[excited] Someone films you, and overnight, the whole planet is cheering your name!"),
('f',"[urgent] But then, the cheering turns into CHASING! Strangers! Helicopters! Governments! How do you do it?!"),
('g',"So you go higher. Higher than EVER before!"),
('h',"[tense] The sky turns black. Ice forms on your skin. You breathe in... and almost nothing comes."),
('i',"You grab your phone. No signal. Nobody knows you're up here."),
('j',"So... would you STILL want to fly, if the sky had no safety net?")]
if __name__=='__main__':
  for i,(n,t) in enumerate(L):
    if (n not in sys.argv[1:]) if len(sys.argv)>1 else os.path.exists(f'vo/{n}.mp3'): continue
    d=json.loads(subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{N}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout)
    if 'audio_base64' in d:
        open(f'vo/{n}.mp3','wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'],open(f'vo/{n}.json','w')); print(n,round(d['alignment']['character_end_times_seconds'][-1],2))
    else: print(n,str(d)[:300])
