import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as P
Q=dict(city=("busy tiny city street ambience, light traffic, distant car horns, people chatter, daytime",6),
panic=("large crowd screaming and running away in panic, many people",4),
cheer=("huge crowd cheering and celebrating joyfully",3),
fopen=("refrigerator door opening, rubber seal suction pop, bottles rattle",1.5),
fclose=("heavy refrigerator door slamming shut, bottles rattle, close up",1.5),
quake=("violent earthquake rumble, buildings shaking, glass rattling, debris",4),
flood=("massive tsunami flood wave crashing through city streets",4),
meteor=("flaming meteor whooshing down then giant explosive impact",3),
build=("busy construction site, hammering, chisels on stone, cranes",4),
power=("electric power outage, lights buzzing flicker then power down hum",3),
glass=("heavy glass jar sliding and scraping on glass shelf",2),
gasp=("crowd of people gasping in shock",1.5))
def g(k):
    t,d=Q[k];o=f'{sys.argv[1]}/fx/{k}.mp3'
    r=subprocess.run(['curl','-s','-o',o,'-w','%{http_code}','-X','POST','https://api.elevenlabs.io/v1/sound-generation','-H','Content-Type: application/json','-d',json.dumps(dict(text=t,duration_seconds=d,prompt_influence=.5))],capture_output=True,text=True)
    return k,r.stdout,open(o,'rb').read(120) if r.stdout!='200' else ''
with P(3) as p:
    for x in p.map(g,Q):print(x)
