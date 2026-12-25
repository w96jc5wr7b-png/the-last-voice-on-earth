"""After voice.py: lift Theo into a child's range (pitch and formants together, same length) and split "Goodnight" so captions follow the words."""
import sys,os,json,glob,subprocess,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import story
os.chdir(os.environ['WORK']); os.makedirs('vo/raw',exist_ok=True); K=1.42
for e in story.EPISODES:
    for i,l in enumerate(story.EPISODES[e]['lines']):
        f=f'vo/f{e}_{i:02d}'
        if not os.path.exists(f+'.wav'): continue
        if l[0].startswith('theo') and not os.path.exists(f'vo/raw/f{e}_{i:02d}.wav'):
            shutil.copy(f+'.wav','vo/raw/'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'vo/raw/f{e}_{i:02d}.wav','-af',f'asetrate={int(24000*K)},aresample=24000,atempo={1/K:.4f}',f+'.wav'],check=True)
        w=json.load(open(f+'.json')); o=[]
        for a,b,c in w:
            if a.lower().startswith('goodnight'): m=b+(c-b)*.45; o+=[['Good',b,m],['night.',m,c]]
            else: o.append([a,b,c])
        json.dump(o,open(f+'.json','w'))
