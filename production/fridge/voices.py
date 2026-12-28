import json,subprocess,base64,sys,re,os
N='nPczCjzI2devNBz1zQrb'; B='FGY2WhTYpPnrIDTdsKH5'
L=[('a',N,"[intrigued, low] What if your refrigerator... contained an entire universe?"),
('b',N,"One night, a man named Daniel opened his refrigerator to grab some milk. But something caught his attention. [hushed] Behind a bottle of water, he noticed... a tiny city. There were buildings, roads, cars, and thousands of tiny people living their lives."),
('c',N,"At first, Daniel thought he was hallucinating. But when he moved the bottle, the tiny people started running. Some were screaming. Others were pointing... directly at him. [hushed] Then one tiny person held up a sign. It said, \"PLEASE DON'T CLOSE THE DOOR.\""),
('d',N,"Daniel decided to leave the refrigerator open and watch. The next morning, the tiny city had grown. There were new buildings, roads, and even a huge tower. But something strange happened. Whenever Daniel moved something inside the refrigerator, the tiny world experienced disasters."),
('e',N,"[tense] A spilled glass of water became a massive flood. A dropped ice cube became a deadly meteor. And when Daniel accidentally closed the refrigerator door, their entire world... went dark."),
('f',N,"[softly] He started feeling guilty. So he decided to help them. He carefully placed a tiny piece of bread inside their city. The people celebrated. [suspenseful] But then, Daniel noticed something terrifying. Thousands of tiny people were gathering around the bread. They were building something. A giant statue. And it looked... exactly like him."),
('g',N,"[urgent] Suddenly, his refrigerator started shaking! Daniel stepped back. [hushed] Then he heard a strange voice, coming from behind him."),
('h',B,"[annoyed little kid, shouting] Hey! Stop playing with that!"),
('i',N,"[slow, hushed] He turned around. A little boy was standing in the kitchen, staring at him. The boy was holding a much smaller refrigerator. And inside it... was Daniel's entire world. The boy smiled, and whispered:"),
('j',B,"[whispers, creepy, playful little kid] Let's see what happens... if I turn off the light.")]
for n,v,t in L:
    if len(sys.argv)>1 and n not in sys.argv[1:] or (len(sys.argv)<2 and os.path.exists(f'vo/{n}.mp3')): continue
    for m in('eleven_v3','eleven_multilingual_v2'):
        tx=t if m=='eleven_v3' else re.sub(r'\[.*?\] ?','',t)
        d=json.loads(subprocess.run(['curl','-sS','-X','POST',f'https://api.elevenlabs.io/v1/text-to-speech/{v}/with-timestamps?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps({'text':tx,'model_id':m,'voice_settings':{'stability':.5,'similarity_boost':.8}})],capture_output=True,text=True).stdout)
        if 'audio_base64' in d:
            open(f'vo/{n}.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d['alignment'],open(f'vo/{n}.json','w'));print(n,m,round(d['alignment']['character_end_times_seconds'][-1],2));break
        print(n,str(d)[:200])
