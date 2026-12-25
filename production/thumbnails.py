"""Series covers: one key image, a part label per episode. usage: thumbnails.py ART.png OUTDIR"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import story
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1080,1920; F='/usr/share/fonts/opentype/inter/Inter-%s.otf'; f=lambda n,s:ImageFont.truetype(F%n,s)
art=Image.open(sys.argv[1]).convert('RGB').resize((W,H),Image.LANCZOS)
DY=120; up=Image.new('RGB',(W,H)); up.paste(art.crop((0,0,W,DY)).transpose(Image.FLIP_TOP_BOTTOM),(0,0)); up.paste(art,(0,DY)); art=up.filter(ImageFilter.UnsharpMask(2.5,70,2))
art=ImageEnhance.Contrast(art).enhance(1.08); os.makedirs(sys.argv[2],exist_ok=True)
sh=Image.new('L',(1,H)); sh.putdata([int(225*max(0,1-y/620)+235*max(0,(y-1330)/590)) if True else 0 for y in range(H)])
art=Image.composite(Image.new('RGB',(W,H),(5,8,11)),art,sh.point(lambda v:min(255,v)).resize((W,H)))
def mid(d,y,t,fn,c,sw=0): d.text((W/2,y),t,font=fn,fill=c,anchor='mm',stroke_width=sw,stroke_fill=(0,0,0))
# text stays inside the central 4:5 area (y 285-1635) that profile grids keep
logo=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../assets/storyvoid_logo_round.png')).convert('RGBA').resize((215,215),Image.LANCZOS)
def gold(im,y,t,fn):
    """title in the logo's gold: vertical gradient fill over a soft dark shadow"""
    m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((W/2,y),t,font=fn,fill=255,anchor='mm'); x0,y0,x1,y1=m.getbbox()
    g=Image.new('RGB',(1,H)); g.putdata([tuple(int(a+(b-a)*min(1,max(0,(i-y0)/(y1-y0)))) for a,b in zip((255,232,176),(205,138,58))) for i in range(H)])
    im.paste((0,0,0),(0,6),m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))); im.paste(g.resize((W,H)),(0,0),m)
SERIF=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',s)
for e in story.EPISODES:
    im=art.copy(); im.paste(logo,(W//2-107,18),logo)
    gold(im,290,'THE LAST VOICE',SERIF(112)); gold(im,398,'ON EARTH',SERIF(112))
    gold(im,1628,f'PART {e}',SERIF(190))
    im.save(f'{sys.argv[2]}/thumbnail_part{e}.jpg',quality=94)
