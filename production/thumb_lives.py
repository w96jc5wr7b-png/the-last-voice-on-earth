"""Cover for stories/alternate-lives: rendered 'thumb' scene + title. usage: thumb_lives.py SCENE.jpg OUT.jpg"""
import sys,os
from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert('RGB').resize((1080,1920)); F=os.environ.get('CAPFONT','/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf')
def tag(x,size,fill,ink,rot,cy):
    f=ImageFont.truetype(F,size); w=int(f.getlength(x))+90; h=int(size*1.5); t=Image.new('RGBA',(w+30,h+30),(0,0,0,0)); d=ImageDraw.Draw(t)
    d.rounded_rectangle((18,20,w+18,h+20),26,fill=(0,0,0,140)); d.rounded_rectangle((8,8,w+8,h+8),26,fill=fill,outline=(255,255,255),width=8); d.text((8+w/2,10+h/2),x,font=f,fill=ink,anchor='mm')
    t=t.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(t,((1080-t.width)//2,cy-t.height//2),t)
tag('WHAT IF YOU COULD VISIT',56,(255,255,255),(22,16,34),4,210); tag('EVERY LIFE?',138,(255,206,74),(22,16,34),4,385)
im.save(sys.argv[2],quality=93)
