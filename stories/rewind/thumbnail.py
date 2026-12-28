"""python thumbnail.py FRAME.jpg OUT.jpg"""
import sys,os
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
H_=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920; f=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',s)
im=ImageEnhance.Color(ImageEnhance.Contrast(Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS)).enhance(1.08)).enhance(1.15)
sh=Image.new('L',(1,H)); sh.putdata([int(190*max(0,1-y/800)+215*max(0,(y-1230)/690)) for y in range(H)]); im=Image.composite(Image.new('RGB',(W,H),(6,10,30)),im,sh.resize((W,H)))
d=ImageDraw.Draw(im); T=lambda y,t,s,c:d.text((W/2,y),t,font=f(s),fill=c,anchor='mm',stroke_width=max(6,s//14),stroke_fill=(5,8,20))
T(200,'WHAT IF YOU',112,(255,255,255)); T(318,'COULD REWIND',112,(255,255,255)); T(1450,'24 HOURS?',160,(255,200,60))
for k in range(2): x=402+k*140; d.polygon([(x+130,1545),(x+130,1665),(x,1605)],fill=(95,212,255),outline=(5,8,20),width=6)
im.save(sys.argv[2],quality=94)
