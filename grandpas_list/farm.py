"""farm.py K N BRANCH   renders share K of N (0-based) of all shots in true 1080p and pushes every finished shot to BRANCH.
Safe to start again after any stop: finished shots are read from the branch, finished frames from disk."""
import sys,os,json,subprocess as sp,glob
K,N,BR=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; H=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(H); W=os.path.expanduser('~/farm'); os.makedirs(W,exist_ok=True); OUT=f'{W}/push'
def git(*a,ok=False,cwd=OUT): r=sp.run(['git',*a],cwd=cwd,capture_output=True,text=True); assert ok or r.returncode==0,(a,r.stderr[-500:]); return r
ONLY=os.environ.get('PARTS','123'); J=[]
for p in ONLY:
    f=f'{H}/timelines/part{p}.json'
    if os.path.exists(f): J.append((p,json.load(open(f))))
mine=[]
for p,T in J:                                            # longest shots first onto the least busy machine, part by part
    load=[0.]*N; own=[[] for _ in range(N)]
    for s in sorted(T,key=lambda s:-T[s]['dur']): i=load.index(min(load)); load[i]+=T[s]['dur']; own[i].append(s)
    mine+=[(p,s,T[s]['dur']) for s in T if s in own[K]]
if not os.path.exists(OUT):                              # a separate small checkout that holds only the frames
    url=git('remote','get-url','origin',cwd=REPO).stdout.strip(); os.makedirs(OUT); git('init','-q'); git('remote','add','origin',url)
    if git('fetch','-q','origin',BR,ok=True).returncode==0: git('checkout','-q','-B',BR,'FETCH_HEAD')
    else: git('checkout','-q','--orphan',BR)
for k in('user.name','user.email'): git('config',k,git('config',k,cwd=REPO,ok=True).stdout.strip() or 'Claude')
print('share',len(mine),'shots',round(sum(d for *_,d in mine)*24),'frames',flush=True)
for p,s,d in mine:
    out=f'{OUT}/p{p}_{s}.mkv'
    if os.path.exists(out): continue
    F=f'{W}/f{p}'; os.makedirs(f'{W}/w{p}',exist_ok=True); sp.run(['cp',f'{H}/timelines/part{p}.json',f'{W}/w{p}/timeline.json'],check=True)
    env=dict(os.environ,PART=p,FONTS=f'{H}/fonts',PHDIR=os.environ.get('PHDIR',f'{W}/ph'))
    with open(f'{W}/render.log','a') as L: r=sp.run([sys.executable,f'{H}/render.py',f'{W}/w{p}',F,s,'--fps','24','--res',os.environ.get('RES','1080'),'--spp','3'],env=env,cwd=H,stdout=L,stderr=L)
    n=len(glob.glob(f'{F}/{s}_[0-9][0-9][0-9].jpg')); need=round(d*24)
    if r.returncode or n<need: print('FAILED',p,s,r.returncode,n,'of',need,flush=True); continue
    sp.run(['ffmpeg','-y','-v','error','-framerate','24','-i',f'{F}/{s}_%03d.jpg','-c:v','libx264','-preset','medium','-crf','9','-pix_fmt','yuvj444p',f'{out}.part.mkv'],check=True); os.replace(f'{out}.part.mkv',out)
    git('add','.'); git('commit','-qm',f'Frames: part {p} shot {s}')
    for t in range(4):
        if git('push','-q','-u','origin',BR,ok=True).returncode==0: break
        sp.run(['sleep',str(4*2**t)])
    print('DONE',p,s,n,f'{os.path.getsize(out)/1e6:.0f}MB',flush=True)
print('SHARE_FINISHED',flush=True)
