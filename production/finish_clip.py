"""Finish a generated clip: drop the look-change at the start, pull colour back to the source still, upscale to 1080x1920.
usage: finish_clip.py IN.mp4 STILL.png OUT.mp4 [strength]"""
import sys,cv2,subprocess,numpy as np
src,still,out=sys.argv[1:4]; k=float(sys.argv[4]) if len(sys.argv)>4 else .6; W,H=1080,1920
c=cv2.VideoCapture(src); F=[]
while True:
    r,f=c.read()
    if not r: break
    F.append(f)
F=F[5:]; lab=lambda x:cv2.cvtColor(x.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
ref=lab(cv2.resize(cv2.imread(still),(480,854))).reshape(-1,3); a=np.concatenate([lab(f).reshape(-1,3)[::7] for f in F[::8]])
m0,s0,m1,s1=a.mean(0),a.std(0),ref.mean(0),ref.std(0); gain=1+k*(np.clip(s1/s0,.6,1.4)-1)     # one correction for the whole clip, so nothing flickers
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for f in F:
    x=(lab(f)-m0)*gain+m0+k*(m1-m0); f=np.clip(cv2.cvtColor(x.astype(np.float32),cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
    s=max(W/f.shape[1],H/f.shape[0]); f=cv2.resize(f,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4); y,xx=(f.shape[0]-H)//2,(f.shape[1]-W)//2; f=f[y:y+H,xx:xx+W]
    p.stdin.write(cv2.addWeighted(f,1.5,cv2.GaussianBlur(f,(0,0),2.4),-.5,0).tobytes())
p.stdin.close(); p.wait(); print(out,len(F),'frames')
