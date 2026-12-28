"""Clips -> finished short. 24 fps, captions, mix.  final.py OUT.mp4"""
import json,subprocess,sys,os,concurrent.futures as cf
S=json.load(open('t.json'))['shots']; END=json.load(open('t.json'))['end']; os.makedirs('cut',exist_ok=True)
CAM={'a1':'in','b1':'in','c2':'in','d1':'in','k2':'out','d2':'in','l2':'in','e3':'out','f1':'shake','f2':'shake','f3':'in','h1':'out','h2':'in','h3':'in','i1':'shake','i2':'in','j1':'in','j2':'in'}
def one(s):
    k,d=s['id'],s['dur']; n=round(d*24); src=f'vid/{k}.mp4'; have=os.path.exists(src)
    if have:
        L=float(subprocess.run(['ffprobe','-v','error','-count_frames','-show_entries','stream=nb_read_frames','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip().strip(','))/24
        st=max(1.,d/L); inp=['-i',src]; pre=f'setpts={st:.5f}*PTS,'+('minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if st>1.02 else '')+f''
    else: inp=['-loop','1','-t',str(d+.5),'-i',s.get('img',f'im/{k}_1.png')]; pre=''
    m=CAM.get(k,'in'); u=f'(n/{n})'; z={'in':f'1.02+.05*{u}','out':f'1.07-.05*{u}','shake':'1.055'}[m]
    x,y=('(iw-ow)/2+7*sin(n*1.7)+4*sin(n*2.9)','(ih-oh)/2+7*sin(n*2.1)+4*cos(n*3.3)') if m=='shake' else ('(iw-ow)/2','(ih-oh)/2')
    z=z.replace('n/','n/')
    vf=f"{pre}scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:.5,fps=24,scale=w='2*trunc(1080*({z})/2)':h='2*trunc(1920*({z})/2)':eval=frame:flags=bicubic,crop=1080:1920:'{x}':'{y}',tpad=stop_mode=clone:stop_duration=2,trim=end_frame={n},setpts=PTS-STARTPTS"
    r=subprocess.run(['ffmpeg','-v','error','-y',*inp,'-vf',vf,'-an','-r','24','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',f'cut/{k}.mp4'],capture_output=True,text=True)
    return k,'clip' if have else 'STILL',r.stderr[-300:]
with cf.ThreadPoolExecutor(4) as p:
    for r in p.map(one,S): print(*r)
open('cut/list','w').write(''.join(f"file '{s['id']}.mp4'\n" for s in S))
T={s['id']:s['t'] for s in S}
fl=''.join(f",eq=brightness=.35*max(0\\,1-(t-{T[k]})/.18):eval=frame:enable='between(t,{T[k]},{T[k]+.18})'" for k in('d1','f1','h1'))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-i','cut/list','-i','mix.wav','-vf',f"vignette=PI/5.5{fl},noise=alls=5:allf=t,fade=in:st=0:d=.25,fade=out:st={END-1:.2f}:d=1,ass=c.ass",'-c:v','libx264','-preset','medium','-crf','19','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(END),'-movflags','+faststart',sys.argv[1]],check=True)
