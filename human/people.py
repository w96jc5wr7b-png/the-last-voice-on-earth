"""Who the people are. One man in many lives, plus Maya, a child and Dad.
wear = [(outfit, colour or None, finish)]; finish names a repaint in PAINT."""
import numpy as np,cv2
rgb=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
def tint(luma,c): return luma[...,None]*rgb(c)
def jacket(d,g,jk,sh,jn=None):       # field jacket over a shirt, jeans below
    h,w=d.shape[:2]; y,x=np.mgrid[0:h,0:w]/h; jeans=(y>.555)&(x<.6); shirt=np.zeros((h,w),bool)
    for x0,x1,y0,y1 in((.57,.695,0,.31),(.825,.97,.25,.56),(0,.165,.115,.225),(0,.21,.178,.225),(.6,.81,.553,.635)): shirt|=(x>x0)&(x<x1)&(y>y0)&(y<y1)
    o=tint(np.clip(g*1.15,0,1.2),jk); o[shirt]=rgb(sh); o[jeans]=(tint(g*1.0,jn) if jn else d)[jeans]; return o
def tux(d,g):
    o=d*.97; dark=d.max(-1)<.6; o[dark]=tint(g*.42,'#7f88a8')[dark]; hsv=cv2.cvtColor(d,cv2.COLOR_RGB2HSV); bow=(hsv[...,1]>.14)&(hsv[...,0]>225)&(hsv[...,0]<310); bow=cv2.morphologyEx(bow.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))>0; bow=cv2.morphologyEx(bow.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9)))>0; o[bow]=rgb('#15151c'); return o
def suit(d,g,cl,tie):
    o=tint(g*1.08,cl); h,w=g.shape; y,x=np.mgrid[0:h,0:w]/h; t=(d[...,2]>d[...,0]+.03)&(x>.33)&(x<.47)&(y<.2); t=cv2.dilate(cv2.morphologyEx(t.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25))),np.ones((3,3)))>0; wh=(d.min(-1)>.6)&~t; o[wh]=d[wh]; o[t]=tint(.75+.25*g,tie)[t]; return o
def knit(d,g,c):                      # plain sweater, jeans stay
    h,w=g.shape; y,x=np.mgrid[0:h,0:w]/h; top=(y<.405)|(x>.76); top|=(d[...,0]>.8)&(d[...,2]<.3); o=d.copy(); r=np.random.default_rng(3); o[top]=(rgb(c)*(.93+.1*cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),1.2))[...,None])[top]; return o
def wetsuit(d,g):                      # diving suit: black rubber with orange panels
    h,w=g.shape; y,x=np.mgrid[0:h,0:w]/h; o=tint(.35+.5*g,'#2a323c'); return o
def hue(d,g,c,badge):                 # keep the drawing on the shirt, change its colour
    h,w=g.shape; y,x=np.mgrid[0:h,0:w]/h; top=(y<.41)|(x>.76); blue=top&(d[...,2]>d[...,0]+.12); o=d.copy(); o[blue]=tint(g/max(g[blue].mean(),.01)*.95,c)[blue]; o[top&(d[...,0]>.75)&(d[...,2]<.45)]=rgb(badge); return o
MIX={'asian':.6,'caucasian':.4}
ME=dict(gender=1,age=27,muscle=.62,weight=.45,height=.55,ideal=.85,race=MIX,skin='young_asian_male',tone='#f0cdb0',eyes='brownlight',hair='culturalibre_hair_05',hairColor='#4a3024',brows='eyebrow001',lashes='eyelashes01',
  details={'eyes/*-eye-scale-incr':.35,'chin/chin-width-incr':.25,'mouth/mouth-scale-horiz-incr':.25,'cheek/*-cheek-volume-decr':.2,'eyebrows/eyebrows-angle-up':.0,'eyebrows/eyebrows-trans-up':.25,'nose/nose-scale-horiz-decr':.25})
up=lambda **k:dict(ME,**{**k,'details':{**ME['details'],**k.get('details',{})}})
J5,S2='male_casualsuit05','male_casualsuit02'
PEOPLE={
 'me':up(wear=[(J5,lambda d,g:jacket(d,g,'#e0982c','#f4ecdc'))],shoes=['shoes02']),
 'rich':up(age=30,hairColor='#2e1e16',eyes='brown',wear=[('male_elegantsuit01',lambda d,g:suit(d,g,'#e2d3b2','#b8791c'))],shoes=['shoes01']),
 'sad':up(age=36,weight=.4,hair='culturalibre_hair_05',hairColor='#33231c',wear=[('toigo_suit_with_jacket_and_bowtie',tux)],shoes=['shoes01'],details={'eyes/*-eye-bag-incr':.9,'cheek/*-cheek-volume-decr':.6,'cheek/*-cheek-inner-decr':.4,'eyes/*-eye-scale-incr':.1}),
 'star':up(hairColor='#7a3bd0',muscle=.7,wear=[(J5,lambda d,g:jacket(d,g,'#26222e','#e9e6f2','#2c2a36'))],shoes=['shoes02']),
 'hub':up(age=31,weight=.55,hairColor='#6a4630',wear=[(S2,lambda d,g:knit(d,g,'#5d8f66'))],shoes=['shoes02']),
 'pilot':up(wear=[(J5,lambda d,g:jacket(d,g,'#76805a','#5a6344','#6d7752'))],shoes=['shoes02'],gloves='#2b2a26'),
 'astro':up(wear=[(J5,lambda d,g:jacket(d,g,'#f2f3f6','#dfe3ea','#eef0f4'))],shoes=['shoes02'],gloves='#e8ebf0',lift={J5:.5}),
 'maya':dict(gender=0,age=26,muscle=.45,weight=.42,height=.5,ideal=.9,race=MIX,skin='young_asian_female',tone='#f0c8a8',eyes='brown',hair='long01',hairColor='#8a4a2c',browColor='#4a2718',brows='eyebrow006',lashes='eyelashes01',wear=[('toigo_dress_with_tiered_skirt',None)],shoes=['shoes04'],tall=5.2,
   details={'eyes/*-eye-scale-incr':.6,'mouth/mouth-scale-horiz-incr':.2,'mouth/mouth-upperlip-volume-incr':.3,'mouth/mouth-lowerlip-volume-incr':.3,'eyebrows/eyebrows-trans-up':.4,'nose/nose-scale-horiz-decr':.3,'head/head-oval':.4,'torso/torso-scale-horiz-decr':.45,'armslegs/*-upperarm-fat-decr':.5,'armslegs/*-upperarm-scale-horiz-decr':.4}),
 'kid':dict(gender=1,age=11,muscle=.4,weight=.5,height=.4,race=MIX,skin='young_asian_male',tone='#f6d3b8',eyes='brown',hair='short02',hairColor='#4a2e20',brows='eyebrow001',lashes='eyelashes01',wear=[('male_casualsuit04',lambda d,g:hue(d,g,'#e2503f','#ffd24a'))],shoes=['shoes02'],details={'eyes/*-eye-scale-incr':.4}),
 'dad':dict(gender=1,age=66,muscle=.45,weight=.62,height=.45,race=MIX,skin='middleage_asian_male',tone='#fff0e2',eyes='brown',hair='short04',hairColor='#c9c5be',browColor='#8f8a84',brows='eyebrow001',lashes='eyelashes01',wear=[('male_casualsuit01',None)],shoes=['shoes01'],details={'eyebrows/eyebrows-trans-up':.3}),
 # the swimmer of "What If You Never Needed to Breathe?" and the diver who waves
 'swimmer':up(hairColor='#5a3420',eyes='brown',wear=[(J5,lambda d,g:jacket(d,g,'#ffb400','#17324a','#3f6fa8'))],shoes=['shoes02'],details={'eyes/*-eye-scale-incr':.5}),
 'diver':up(age=38,weight=.5,hairColor='#1c1512',hair='short04',wear=[('male_worksuit01',wetsuit)],shoes=['shoes02'],gloves='#171c22',sleeves=1),
}
