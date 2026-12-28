# joins the shots with whip pans and dissolves, gives every sprouting hand a camera kick, adds captions and the count
import cv2,numpy as np,subprocess,sys
from tl2 import SH,OUT,TOTAL,film as at,S
W,H,F=1080,1920,30;K=list(SH);B=[round(OUT[k]*F) for k in K]+[round(TOTAL*F)]
WH=dict(teeth=1,draw=-1,class1=1,tv=1,many=-1,stuck=1,truth=-1,coat=1);DI=dict(tired=10,ate=8,okay=8,hug=9);n=8
KICK=[at('grow',203.15),at('wave',4.0),at('draw',12.8),at('dog',17.8),at('yes',21.7),at('tv',24.1),at('burst',60.4),at('truth',41.85),at('truth',45.2),at('truth',48.85),at('heis',90.5),at('yes',22.5)]
def rd(k,ss,m):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f'{S}ko2/{k}.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE,bufsize=10**7);i=0;last=None
    while i<ss+m:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3:break
        last=np.frombuffer(b,'u1').reshape(H,W,3)
        if i>=ss:yield last
        i+=1
    p.kill()
    while i<ss+m:
        i+=1;yield last
sm=lambda u:u*u*(3-2*u)
def whip(a,b,i,s):
    u0,u1=sm(i/n),sm(min(1,(i+.9)/n));L=np.concatenate([a,b] if s>0 else [b,a],1);q=sorted(((u0 if s>0 else 1-u0)*W,(u1 if s>0 else 1-u1)*W));w=max(1,int(q[1]-q[0]));x=int(q[0]);r=L[:,x:x+W+w]
    if r.shape[1]<W+w:r=np.pad(r,((0,0),(0,W+w-r.shape[1]),(0,0)),mode='edge')
    if w>2:r=cv2.blur(r,(w,1),anchor=(0,0),borderType=cv2.BORDER_REPLICATE)
    return r[:,:W]
o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',S+'mix2.wav','-vf',f'ass={S}k2.ass','-c:v','libx264','-preset','veryfast','-crf','20','-maxrate','8M','-bufsize','16M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',S+'new_hand_v2.mp4'],stdin=subprocess.PIPE)
for j,k in enumerate(K):
    m=B[j+1]-B[j];d=n if k in WH else DI.get(k,0);tail=list(rd(K[j-1],B[j]-B[j-1],d)) if d else []
    for i,x in enumerate(rd(k,0,m)):
        if i<d:
            x=whip(tail[i],x,i,WH[k]) if k in WH else cv2.addWeighted(tail[i],1-sm((i+.5)/d),x,sm((i+.5)/d),0)
        t=(B[j]+i)/F;z=sum(.055*np.exp(-(t-q)*9)*np.cos((t-q)*24) for q in KICK if 0<=t-q<.6)
        if abs(z)>.002:
            s=1+max(0,z);x=cv2.warpAffine(x,np.float32([[s,0,W/2*(1-s)],[0,s,H*.42*(1-s)]]),(W,H),flags=cv2.INTER_LINEAR)
        o.stdin.write(np.ascontiguousarray(x).tobytes())
o.stdin.close();o.wait()
