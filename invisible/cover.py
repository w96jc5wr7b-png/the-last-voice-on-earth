"""Cover: left half solid, right half see-through. usage: WORK=dir python cover.py OUT.jpg   (coverA/coverB stills in WORK/cov)"""
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; a,b=(np.asarray(Image.open(f"{os.environ['WORK']}/cov/cover{k}_0.jpg").convert('RGB').resize((W,H),Image.LANCZOS)).astype(float) for k in 'AB')
u=np.clip((np.arange(W)-W/2+14)/28,0,1)[None,:,None]; im=a*(1-u)+b*u; y=np.arange(H)[:,None,None]/H; im*=1-.62*np.clip((.36-y)/.36,0,1)-.5*np.clip((y-.8)/.2,0,1)
im=Image.fromarray(im.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',s)
for t,s,yy,c in(('WHAT IF YOU COULD BECOME',62,150,(255,255,255)),('INVISIBLE?',172,275,(255,225,74))): d.text((W/2,yy),t,font=F(s),fill=c,anchor='mm',stroke_width=10,stroke_fill=(16,8,40))
im.save(sys.argv[1],quality=93)
