"""Covers: rendered key art + the series look (logo, gold title). usage: thumbnails.py PART ART.jpg OUT.jpg"""
import sys,os; from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
HERE=os.path.dirname(os.path.abspath(__file__)); W,H=1080,1920
HOOK={1:'BUT THERE ARE 5 OF US',2:'ONE IS NOT HUMAN',3:'LOOK AT THE PHOTO'}
e=int(sys.argv[1]); im=Image.open(sys.argv[2]).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.5,60,2)); im=ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.08)
sh=Image.new('L',(1,H)); sh.putdata([int(min(255,215*max(0,1-y/640)+235*max(0,(y-1400)/520))) for y in range(H)]); im=Image.composite(Image.new('RGB',(W,H),(5,8,11)),im,sh.resize((W,H)))
def gold(y,t,s):
    fn=ImageFont.truetype('/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',s); m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((W/2,y),t,font=fn,fill=255,anchor='mm'); a,y0,b,y1=m.getbbox()
    g=Image.new('RGB',(1,H)); g.putdata([tuple(int(p+(q-p)*min(1,max(0,(i-y0)/(y1-y0)))) for p,q in zip((255,232,176),(205,138,58))) for i in range(H)]); im.paste((0,0,0),(0,6),m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))); im.paste(g.resize((W,H)),(0,0),m)
logo=Image.open(f'{HERE}/../assets/storyvoid_logo_round.png').convert('RGBA').resize((215,215),Image.LANCZOS); im.paste(logo,(W//2-107,18),logo)
gold(292,'FOUR PEOPLE',124); gold(410,'ARE HOME',124); gold(1662,f'PART {e}',170)
# hook: a tilted warning strip inside the central 4:5 area that profile grids keep
fn=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Black.otf',72); w=int(ImageDraw.Draw(im).textlength(HOOK[e],font=fn))+70; st=Image.new('RGBA',(w,122),(0,0,0,0)); d=ImageDraw.Draw(st); d.rounded_rectangle((0,0,w-1,121),18,fill=(196,28,24,255)); d.text((w/2,62),HOOK[e],font=fn,fill='white',anchor='mm'); st=st.rotate(2.5,expand=True,resample=Image.BICUBIC); k=min(1,1010/st.width); st=st.resize((int(st.width*k),int(st.height*k)),Image.LANCZOS)
s2=Image.new('L',(W,H)); s2.paste(st.split()[3],((W-st.width)//2,1470-st.height//2+10)); im.paste((0,0,0),(0,0),s2.filter(ImageFilter.GaussianBlur(12))); im.paste(st,((W-st.width)//2,1470-st.height//2),st); im.save(sys.argv[3],quality=94)
