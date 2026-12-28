"""Narration (ElevenLabs, same narrator as the earlier shorts). usage: voices.py [name ...]"""
import json,subprocess,base64,sys,re,os
N='nPczCjzI2devNBz1zQrb'
L=[('a',"[intrigued, low] What if... you could fly?"),
('b',"One morning, you wake up... and the bed isn't touching your back anymore. You can fly."),
('c',"You skip the traffic. You cross the whole city, over the rooftops, and never pay for a ride again."),
('k',"[delighted] Breakfast by the ocean. Lunch on a mountaintop. Anywhere on Earth... is yours."),
('d',"Then you break through the clouds. [awed] And the world below looks nothing like the one you knew."),
('l',"[warm, joyful] You race the birds. You touch the sunset. You have never felt this free."),
('e',"[excited] Someone records you. And overnight... the whole world is cheering your name."),
('f',"[tense] But then, the cheering turns into chasing. Governments send their helicopters. And they all want the same answer. How do you do it?"),
('g',"So one day, you go where no one can follow. Higher than ever before."),
('h',"[hushed] The sky turns black. Ice forms on your skin. You breathe in... and almost nothing comes."),
('i',"You reach for your phone. No signal. No one knows you're up here. [whispers] And your hands are going numb."),
('j',"[slow, serious] Would you still want to fly... if the sky had no safety net?")]
if __name__=='__main__':
  for i,(n,t) in enumerate(L):
    if (n not in sys.argv[1:]) if len(sys.argv)>1 else os.path.exists(f'vo/{n}.mp3'): continue
    d=json.loads(subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{N}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':t,'model_id':'eleven_v3','voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout)
    if 'audio_base64' in d:
        open(f'vo/{n}.mp3','wb').write(base64.b64decode(d['audio_base64'])); json.dump(d['alignment'],open(f'vo/{n}.json','w')); print(n,round(d['alignment']['character_end_times_seconds'][-1],2))
    else: print(n,str(d)[:300])
