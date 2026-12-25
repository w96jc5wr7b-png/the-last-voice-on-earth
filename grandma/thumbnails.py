"""Series covers for GRANDMA COUNTS FOUR. usage: thumbnails.py ART.jpg OUTDIR"""
import sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1920; art=ImageEnhance.Contrast(Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS)).enhance(1.1)
sh=Image.new('L',(1,H)); sh.putdata([min(255,int(235*max(0,1-y/680)+240*max(0,(y-1330)/590))) for y in range(H)]); art=Image.composite(Image.new('RGB',(W,H),(5,6,10)),art,sh.resize((W,H)))
SERIF=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',s)
logo=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/storyvoid_logo_round.png')).convert('RGBA').resize((215,215),Image.LANCZOS)
def text(im,y,t,fn,top,bot):
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((W/2,y),t,font=fn,fill=255,anchor='mm'); _,y0,_,y1=m.getbbox()
    g=Image.new('RGB',(1,H)); g.putdata([tuple(int(a+(b-a)*min(1,max(0,(i-y0)/(y1-y0)))) for a,b in zip(top,bot)) for i in range(H)])
    im.paste((0,0,0),(0,6),m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))); im.paste(g.resize((W,H)),(0,0),m)
GOLD=((255,232,176),(205,138,58)); RED=((255,120,96),(176,22,26)); os.makedirs(sys.argv[2],exist_ok=True)
for e in(1,2,3):
    im=art.copy(); im.paste(logo,(W//2-107,18),logo); text(im,292,'GRANDMA COUNTS',SERIF(104),*GOLD); text(im,420,'FOUR',SERIF(170),*RED); text(im,1628,f'PART {e}',SERIF(190),*GOLD); im.save(f'{sys.argv[2]}/grandma_counts_four_part{e}.jpg',quality=94)
