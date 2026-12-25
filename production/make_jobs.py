import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from motion import *
e=int(sys.argv[1]); w=os.environ['WORK']; f=shot_frames(e,w); J={k:dict(image=f'img/final/{k}.png',prompt=LOOK+MOTION[k],seed=1,frames=n) for k,n in f.items()}
json.dump(J,open(f'{w}/jobs{e}.json','w'),indent=1); print({k:j['frames'] for k,j in J.items()},sum(f.values()))
