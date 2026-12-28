"""story + timeline -> jobs.json for anim.py; pick.json chooses the seed per shot"""
import json,os,story
P=json.load(open('pick.json')) if os.path.exists('pick.json') else {}
LOOK="Photorealistic cinematic live-action film scene, sharp detail, steady camera, natural fluid movement, stable face, consistent anatomy. "
J={}
for s in json.load(open('t.json'))['shots']:
    k=s['id']; f=min(65,max(33,round(s['dur']*12.5/4)*4+1)); J[k]={'image':f'im/{k}_{P.get(k,1)}.png','prompt':LOOK+story.SHOTS[k][1],'seed':1,'frames':f}
json.dump(J,open('jobs.json','w'),indent=1); print({k:v['frames'] for k,v in J.items()},sum(v['frames'] for v in J.values()))
