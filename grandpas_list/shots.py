"""Every shot of Grandpa's List: build(set, cast, light, camera) returns a function of time."""
from lib import *
import lib,random,real
WOOD=lambda:mat('#7a4526',.55,tex=wood('wall','#7b4022',5,.22,.5),scale=.55,bump=.25)
FLOOR=lambda:mat('#5b3420',.32,tex=wood('floor','#6a3a20',4,.25,.5,seed=5),scale=.42,bump=.2)
DARK=lambda:mat('#3a1f12',.5,tex=wood('dark','#4a2817',5,.15,.4,seed=9),scale=1.1)
def glass():                                          # clear drinking glass, cheap to trace
    m=mat('#e8f4f6',.03,metal=.001); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value=.28; b.inputs['Specular IOR Level'].default_value=1.; return m
def chair(x,y,yaw=0,arms=True,seat='#b23327',parent=None):
    if arms: return real.model('ArmChair_01',x,y,0,yaw,s=.92,paint=(seat,),parent=parent)
    return real.model('painted_wooden_chair_01',x,y,0,yaw,s=1.0,paint=('#7a4a2a',.5,.9),parent=parent)
def stool(x,y,parent=None): return real.model('wooden_stool_01',x,y,0,.2,h=.31,parent=parent)
def clock(x,y,z,yaw,h=6,mi=40):
    im=Image.new('RGBA',(512,512),'#f1e7d0'); d=ImageDraw.Draw(im)
    for i in range(1,13): a=i*pi/6; d.text((256+190*sin(a),256-190*cos(a)),str(i),font=HAND(62),fill='#2a1b14',anchor='mm')
    for a,l,w in((((h+mi/60)/12)*2*pi,100,16),(mi/60*2*pi,160,9)): d.line([(256,256),(256+l*sin(a),256-l*cos(a))],fill='#2a1b14',width=w)
    g=empty(None,(x,y,z)); g.rotation_euler=(0,0,yaw); cyl(.17,.04,DARK(),0,.02,0,rot=(pi/2,0,0),parent=g,n=40); lathe_face=cyl(.148,.004,mat('#ffffff',.5),0,-.021,0,rot=(pi/2,0,0),parent=g,n=40); plane(.21,.21,mat('#ffffff',.5,tex=img('clk',im),uv=True),0,-.0265,0,parent=g); return g
def paper(x,y,z,yaw,extra=False,h=.62,parent=None,rot=None):
    o=plane(h/1.4,h,mat('#ffffff',.8,tex=handlist(extra),uv=True),x,y,z,rot or (pi/2,0,yaw),parent); return o
def phone(parent=None,old=True):
    g=empty(parent); c=mat('#23242b',.35); box(.055,.022,.15,c,0,0,-.05,bev=.008,parent=g)
    if old: box(.038,.004,.04,mat('#9fc48f',.3,emit=.6),0,-.013,.045,bev=0,parent=g); [box(.009,.004,.008,mat('#c9c9c9'),-.014+i*.014,-.013,-.035+j*.016,bev=0,parent=g) for i in range(3) for j in range(4)]
    else: box(.046,.004,.12,mat('#6f9fd8',.2,emit=1.5),0,-.012,-.035,bev=0,parent=g)
    return g
def lamp(x,y,z,e=1.):
    g=real.model('vintage_oil_lamp',x,y,z,0,h=.46); plane(.42,.42,glowmat('#ffc070',.55*min(1.4,e)),x,y-.10,z+.24); light('POINT',(x,y-.02,z+.25),(0,0,0),'#ffb868',4*e,.05); return g
def fruit(x,y,z):
    real.model('wooden_bowl_01',x,y,z,s=1.15); [real.model('food_apple_01',x+.075*cos(a),y+.075*sin(a),z+.035,a*2,s=1.05) for a in(.3,2.4,4.4)]; real.model('lemon',x+.01,y+.09,z+.07,s=1.,rot=(1.4,.3,.6)); real.model('food_apple_01',x,y-.01,z+.105,1.,s=1.0)
def table(x,y,w=1.0,d=1.5):
    g=real.model('wooden_table_02',x,y,0,pi/2 if d>w else 0); a,b=max(w,d),min(w,d); s=g['size']; g.scale=(a/s[0],b/s[1],.77/s[2])
def photo(x,y,z,yaw,seed=1):                          # the family on the wall in a gilt frame
    g=empty(None,(x,y,z)); g.rotation_euler=(0,0,yaw); real.model('fancy_picture_frame_01',0,-.012,-.23,0,parent=g); p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'family.jpg')
    if os.path.exists(p): plane(.525,.385,mat('#ffffff',.4,tex=img('ph',Image.open(p).resize((700,513))),uv=True),0,-.0265,0,parent=g)
# ------------------------------------------------------------------ Grandpa's house: door in the y=0 wall, the world outside is -y
def door_leaf(x,yaw,s): 
    g=empty(None,(x,0,0)); g.rotation_euler=(0,0,yaw); r=mat('#8e2f25',.55,tex=wood('door','#96342a',4,.08,.22,seed=31),scale=1.1); k=mat('#6f2219',.6,tex=wood('door','#86291f')); box(.55,.05,2.1,r,s*.275,0,0,parent=g)
    for z,h in((.15,.5),(.8,.5),(1.45,.5)): [box(.38,.03,h,k,s*.275,q*.022,z,parent=g,bev=.014) for q in(-1,1)]
    ball(.03,mat('#d9b45a',.25,metal=.8),s*.48,-.06,1.02,parent=g,n=16); return g
def house(sky='sunset',extra=False,chair_at=True,listing=True,hour=(5,40),field=True,back=True):
    W=WOOD(); T=DARK(); blue=mat('#4d6f7c',.6,tex=wood('blue','#54788a',7,.08,.25,seed=14),scale=.9)
    for s in(-1,1): box(1.75,.1,3.0,W,s*1.43,.0,0,bev=0); box(1.75,.03,.85,blue,s*1.43,.065,0,bev=0); box(1.75,.05,.05,T,s*1.43,.075,.85); box(.1,.2,2.2,T,s*.58,0,0); box(1.75,.03,.85,blue,s*1.43,-.065,0,bev=0); box(1.75,.05,.05,T,s*1.43,-.075,.85)
    box(1.2,.1,.8,W,0,0,2.2,bev=0); box(1.36,.22,.11,T,0,0,2.14)
    for s in(-1,1): box(.1,5,3.0,W,s*2.3,2.5,0,bev=0); box(.03,5,.85,blue,s*2.24,2.5,0,bev=0); box(.05,5,.05,T,s*2.23,2.5,.85)
    if back: box(4.6,.1,3.0,W,0,5,0,bev=0); box(4.6,.03,.85,blue,0,4.93,0,bev=0); box(4.6,.05,.05,T,0,4.92,.85)
    box(4.6,5,.1,FLOOR(),0,2.5,-.1,bev=0); box(4.8,5.2,.1,T,0,2.5,3.0,bev=0)
    box(3.4,1.7,.12,mat('#8d7a63',.8,tex=wood('porch','#8c6b49',5,.12,.35,seed=3),scale=.5),0,-.95,-.14); box(2.2,.4,.12,mat('#75604a',.8),0,-2,-.27)
    door_leaf(.56,-.35,1); door_leaf(-.56,.35,-1)
    if listing: paper(-1.1,.075,1.45,pi,extra)
    clock(-1.1,.075,2.13,pi,*hour); photo(-2.23,2.6,1.75,pi/2)
    ch=chair(0,.62) if chair_at else None
    for s in(-1,1): real.model('potted_plant_02' if s<0 else 'potted_plant_01',s*1.28,-.42,-.02,s*.8,h=.80 if s<0 else 1.05)
    if field:
        w=sky in('fog','snow','pinksnow','snownight'); outside(snow=w)
        if w: drift(3.3,.55,.07,0,-1.52,-.02,3); drift(2.15,.36,.06,0,-2.0,-.15,4); [drift(.75,1.0,.06,q*1.36,-.95,-.02,5+q) for q in(-1,1)]; snowfall()
    return ch
def deco(e=1.):                                       # what you see behind him through the open door
    real.model('vintage_cabinet_01',.75,4.55,0,s=.86); lamp(1.05,4.36,.76,1.3*e); real.model('brass_vase_01',.42,4.38,.76,h=.24); photo(-.95,4.93,1.75,0,3); light('AREA',(.3,2.6,2.85),(.2,4.8,1.0),'#ffc48c',70*e,.8); light('POINT',(1.1,4.0,1.35),(0,0,0),'#ffb060',10*e,.12)
def outside(n=17000,far=1.,snow=False):
    if snow:                                            # the same field in winter: deep snow, a trodden path, dry ears sticking out
        N1,N2=90,120; vs=[]
        for j in range(N2+1):
            for i in range(N1+1):
                y=-2.25-42*(j/N2)**1.8; u=i/N1*2-1; x=u*abs(u)**.6*(8+38*(j/N2)); k=clamp((abs(x)-.55)/.5); vs.append((x,y,-.34+.11*k*k*(3-2*k)+.05*k*sin(x*1.3+y*.7)*cos(y*.9-x*.4)+.014*(1-k)*sin(x*17+y*9)*cos(y*13)))
        obj('snowfield',vs,[(j*(N1+1)+i,j*(N1+1)+i+1,(j+1)*(N1+1)+i+1,(j+1)*(N1+1)+i) for j in range(N2) for i in range(N1)],snowmat()); box(160,40,.1,snowmat(),0,-62,-.42,bev=0); n=n//7
        for i in range(9):
            for s in(-1,1): ball(.062,snowmat(),s*1.15,-3.4-i*2.6,.455,(1,1,.55),n=14); drift(.07,2.5,.045,s*1.15,-4.7-i*2.6,.30,i)
    if not snow: box(160,46,.1,mat('#5a4526',.9,tex=wood('soil','#5a4526')),0,-23,-.42,bev=0); box(1.5,40,.02,mat('#a5814f',.95,tex=wood('track','#a5814f')),0,-21.6,-.315,bev=0)
    r=np.random.default_rng(1); B=[([],[]) for _ in range(4)]
    for i in range(n):                                # wheat: a bent stalk with a heavy bearded ear
        y=-2.6-34*r.random()**1.7; s=r.choice((-1,1)); x=s*(.95+abs(r.normal(0,1))*(1.4-y*.28)); h=r.uniform(.45,.85); w=.0024+.00042*abs(y); lx,ly=r.normal(0,.10,2); vs,fs=B[int(r.integers(4))]; b=len(vs)
        P=lambda u,k:(x+lx*u*u+k,y+ly*u*u,-.32+h*u*(1-.10*u*abs(lx)*8)); vs+=[P(0,-w),P(0,w),P(.45,w*.8),P(.78,w*.7),P(.84,w*2.6),P(.92,w*2.4),P(1.,w*.5),P(1.1,0),P(.95,-w*2.4),P(.87,-w*2.6),P(.78,-w*.7),P(.45,-w*.8)]; fs.append(tuple(range(b,b+12)))
        if i%3==0: b=len(vs); q=r.uniform(-.16,.16); vs+=[P(.3,-w),P(.3,w),(x+q,y,-.32+h*.62)]; fs.append((b,b+1,b+2))
    for (vs,fs),c in zip(B,('#d8c8a8','#b9a27a','#e4dccb','#a08a68') if snow else ('#c9953f','#b07f35','#d9b063','#8f6d35')): obj('wheat',vs,fs,mat(c,.75),smooth=False)
    for i in range(9):
        for s in(-1,1): box(.08,.08,.78,mat('#6b5a48',.9,tex=wood('porch','#6b5a48')),s*1.15,-3.4-i*2.6,-.34,rot=(.03*sin(i*3),.04*cos(i*5+s),0)); box(.03,2.62,.08,mat('#6b5a48',.9,tex=wood('porch','#6b5a48')),s*1.15,-4.7-i*2.6,.22,rot=(.015*sin(i*7+s),0,0))
SKY=dict(snow=('#e8c8d8','#ffe6e6','#e8cfd8'),pinksnow=('#5a4a78','#ff9a3d','#e08a92'),snownight=('#070d22','#1c3260','#101d44'),sunset=('#5a4a78','#ff9a3d','#f0784e'),gold=('#e9b878','#ffd89a','#f6c684'),dusk=('#1d2450','#c86a6a','#5b4a86'),night=('#070d22','#1c3260','#101d44'),noon=('#4f8fcf','#dcecf4','#9cc6e4'),fog=('#cfc6b8','#efe4d0','#e2d6c2'))
def sky(k,amb,c=None): panorama(k,amb,c or SKY[k][2])
def shaft(c,a,x=0,y=1.4,z=1.0,w=2.6,h=3.2,yaw=0): return plane(w,h,glowmat(c,a),x,y,z,(pi/2,0,yaw))
def sundisc(c='#ffe2a8',x=1.2,z=5,r=2.2,y=-70): SUN[:]=[plane(r*6,r*6,glowmat(c,.45),x,y+1,z*.6)]
def room(c1,c2,w=5,d=4,seed=1,tint=None):             # plain set for the children's homes
    m=mat(c1,.8,tex=wood('r'+c1,c1,9,.05,.18,seed=seed),scale=.5); box(w,.1,3,m,0,1.3,0,bev=0); box(.1,d,3,m,-w/2,-.7,0,bev=0); box(.1,d,3,m,w/2,-.7,0,bev=0); box(w,d,.1,mat(c2,.7,tex=wood('f'+c2,c2,4,.12,.3,seed=seed+4),scale=.5),0,-.7,-.1,bev=0)
def truck():
    g=empty(); b=mat('#7c98a0',.35); d=mat('#15151a',.5); box(3.6,1.5,.55,b,0,0,.45,bev=.08,parent=g); box(1.25,1.4,.6,b,-.35,0,1.0,bev=.12,parent=g); box(1.0,1.42,.36,mat('#1c2a3a',.1),-.35,0,1.1,bev=.05,parent=g)
    for x in(-1.15,1.15):
        for y in(-.7,.7): cyl(.36,.2,d,x,y+.1,.36,rot=(pi/2,0,0),parent=g)
    for y in(-.5,.5): ball(.13,mat('#fff2c4',.3,emit=14),-1.82,y,.75,(.4,1,1),g)
    plane(2.6,2.6,glowmat('#ffe0a0',1.6),-2.0,-1.0,.8,parent=g); return g
def horn(parent):
    g=empty(parent); cyl(.012,.2,mat('#f0c33c',.3),0,0,0,r2=.035,parent=g); return g
def board(parent=None):
    g=empty(parent); a=mat('#c43a2c',.4); b=mat('#1e1a1a',.4); box(.44,.44,.025,mat('#8a5a30',.5,tex=wood('tab','#8a5a30')),0,0,0,parent=g)
    for i in range(6):
        for j in range(6):
            x,y=-.165+i*.066,-.165+j*.066; box(.064,.064,.006,a if (i+j)%2 else b,x,y,.023,bev=0,parent=g)
            if (i+j)%2==0 and j in(0,1,4,5): cyl(.024,.014,mat('#f2e7cf' if j<2 else '#d8402f',.4),x,y,.03,parent=g,n=16)
    return g
def tilt(o,p,rot): o.location=p; o.rotation_euler=rot
EAR=(.33,-.02,.70)                                    # phone hand: at the left ear, in body space
GP=dict(browc=None)
def seated(c,t,**k):                                  # Grandpa in his chair, hands on the arm rests
    a=dict(x=0,y=.60,z=0,sit=.50,hl=(.27,-.2,.16),hr=(-.27,-.2,.16),t=t,curve=.15,brow=.25); a.update(k); c.pose(**a)
def cam_move(c,p0,p1,g0,g1,D,sh=.004):
    def f(t): u=ease(t,0,D); aim(c,V(p0).lerp(V(p1),u)+V((sin(t*1.7)*sh,0,cos(t*1.3)*sh)),V(g0).lerp(V(g1),u))
    return f
def focus(c,f,d): c.data.dof.use_dof=True; c.data.dof.aperture_fstop=f; c.data.dof.focus_distance=d
def crying(**k): return dict(dict(brow=.4,bh=.2,curve=-.9,tear=1,squint=.25),**k)
# ================================================================== the wake
def wake(mourn=True):
    house('snow',hour=(8,0)); sky('snow',.42,'#b9b0a4'); light('AREA',(-1.8,-3,3),(0,.5,.8),'#fff0da',130,1.2); deco(1.); light('AREA',(-1.2,3.0,2.8),(-.4,4.6,1.0),'#ffdcae',46,1); light('AREA',(1.5,2.5,2.8),(0,2.5,.8),'#ffe6c4',34,1); G=[]
    if mourn:
        for i,(n,x,y,o) in enumerate((('guest',-.95,2.1,{}),('diane',.75,2.2,dict(top=('button','#3d3a44','#222222','#1b1b22'),sleeve='#3d3a44')),('pete',1.25,2.9,dict(top=('button','#33363d','#dddddd','#1b1b22'),sleeve='#33363d',shades=0,legs='#22242b')),('carol',-.2,3.0,dict(top=('button','#2f2b33','#888888','#1b1b22'),sleeve='#2f2b33',skirt='#2f2b33')))): G.append((Char(n,**o),x,y,i))
    def f(t):
        for c,x,y,i in G: c.pose(x=x,y=y,yaw=(-.25 if x>0 else .2),t=t+i,eye=.55,brow=.7,curve=-.7,head=(-.22,.1*sin(t*.5+i),0),hl=(.06,-.2,.18),hr=(-.06,-.21,.16))
    return f
def a1(D,talk):
    g=wake(); e=Char('ellie'); c=camera(50); cm=cam_move(c,(.5,-2.35,.95),(.42,-2.1,.95),(.02,0,.86),(0,0,.88),D); focus(c,2.8,1.75)
    def f(t): g(t); cm(t); u=ease(t,0,.35); e.pose(x=0,y=-.05,yaw=.1,t=t,lean=.12*u,head=(.05,.12*sin(t*5),0),hl=(.46*u+.1,-.16,.30+.05*sin(t*9)),hr=(-.46*u-.1,-.16,.30+.05*sin(t*9+1)),talk=talk(t),**crying(eye=.95,brow=-.5))
    return f
def a2(D,talk):
    g=wake(); e=Char('ellie'); m=Char('mark',top=('button','#3b3d46','#dddddd','#20222a'),sleeve='#3b3d46'); c=camera(42); cm=cam_move(c,(-.85,-2.75,1.35),(-.75,-2.6,1.32),(.12,0,.95),(.12,0,.95),D)
    def f(t): g(t); cm(t); m.pose(x=.62,y=-1.25,yaw=pi-.25,t=t,head=(-.1,0,0)); e.pose(x=-.1,y=-.1,yaw=-.25,t=t,lean=.06,hl=(.25,.12,.46+.04*sin(t*10)),hr=(-.3,-.1,.1),head=(.12,-.1,0),talk=talk(t),**crying(px=.5,py=-.4,brow=-.5))
    return f
def a3(D,talk):
    g=wake(); e=Char('ellie'); c=camera(36); cm=cam_move(c,(.7,-1.9,.85),(.5,-1.75,.88),(-.02,.1,.84),(-.04,.1,.86),D)
    def f(t): g(t); cm(t); u=ease(t,1.35,1.75); e.pose(x=-.28,y=.05,yaw=.15,t=t,hl=lib.V((.30,.10,.40)).lerp(V((.12,-.16,.30)),u),hr=V((-.3,-.05,.1)).lerp(V((-.10,-.17,.30)),u),head=(.08*sin(t*4),.15*sin(t*3),0),talk=talk(t),**crying(eye=.8,brow=.5))
    return f
def a4(D,talk):
    g=wake(); e=Char('ellie'); c=camera(42); cm=cam_move(c,(.12,-1.55,.72),(.08,-1.25,.76),(0,0,.9),(0,0,.95),D)
    def f(t): g(t); cm(t); u=ease(t,.1,.35); e.pose(x=0,y=0,t=t,lean=.14*u,hl=(.16,-.10-.34*u,.34+.02*sin(t*16)),hr=(-.24,.02,.02),head=(.1,0,0),talk=talk(t),**crying(brow=-.9,eye=1))
    return f
def a5(D,talk):
    house('snow',hour=(8,0)); sky('snow',.34,'#b9b0a4'); sundisc(x=1.5,z=9,r=3); shaft('#ffe6b8',.20,0,.2,1.2,2.8,3); light('AREA',(0,-2.2,1.6),(0,1,.6),'#ffe2ae',150,1.1); light('SUN',(0,-6,2.1),(0,1,0),'#ffe0b0',3.5,.02); light('AREA',(.8,3.8,1.8),(-.2,.5,.8),'#dcd6e0',26,1.4); e=Char('ellie'); c=camera(35); cm=cam_move(c,(.05,3.15,1.0),(0,2.75,.98),(-.24,.4,.86),(-.24,.4,.86),D)
    def f(t): cm(t); e.pose(x=-.52,y=.75,yaw=pi-.08,t=t,lean=-.04,hl=(.24,-.02,.04),hr=(-.24,-.02,.04),head=(.30-.55*ease(t,1.1,1.9),.05*sin(t*7),0),talk=talk(t),**crying(eye=1-.95*ease(t,.1,.3),brow=.9))
    return f
# ================================================================== the calls
def warm(k='sunset',e=1.):
    house(k); sky(k,.22*e,'#a06a5a'); deco(); light('AREA',(-2.2,-2.6,2.1),(0,.6,.8),'#ffd2a4',150*e,.9); light('AREA',(1.4,2.8,2.4),(0,.8,.9),'#ff9a55',26*e,.8)
def gphone(g): p=phone(); g.hold('p',p,1); tilt(p,(-.03,-.0,.055),(0,.15,-pi/2)); return p
def b1(D,talk):
    warm(); g=Char('grandpa'); gphone(g); c=camera(44); cm=cam_move(c,(-.7,-3.4,1.05),(-.45,-2.7,1.08),(0,.5,.98),(0,.5,1.0),D)
    def f(t): cm(t); seated(g,t,hl=EAR,head=(.02,-.1+.06*sin(t),.10),px=.3*sin(t*.8),curve=.7,brow=.2)
    return f
LAST=TABLEPHONE=None; CAST3=(); SUN=[]
def b2(D,talk,mood=0):
    global LAST
    room('#5d6b62','#4c3a30',seed=3); world('#0a1018','#0a1018',.25,'#6d86a8'); real.model('Sofa_01',0,.52,0,0,s=1.18,paint=('#2f6f78',.45,.4)); photo(.7,1.23,2.0,0,4); real.model('WoodenTable_02',1.32,.75,0,h=.62); lamp(1.32,.75,.62); real.model('potted_plant_02',-1.45,.85,0,h=1.15); real.model('wooden_bookshelf_worn',-2.0,1.0,0,s=.9)
    real.model('CoffeeTable_01',.05,-.80,0,s=.80); real.model('wooden_bowl_01',.28,-.72,.41,s=.95); r=random.Random(2); [ball(.022,mat(r.choice(['#f3d27a','#fbeec2','#e8b84a']),.8),.28+r.uniform(-.09,.09),-.72+r.uniform(-.09,.09),.475+r.uniform(0,.03),(1.2,.9,.9),n=8) for _ in range(46)]; real.model('decorative_book_set_01',-.35,-.75,.41,.3,s=.16)
    light('AREA',(-1.5,-2,1.2),(0,.4,1),'#6fb0ff',70,1); light('AREA',(1.8,-.6,2.4),(0,.4,1),'#ffb36b',45,.6); m=LAST=Char('mark'); p=phone(None,False); m.hold('p',p,1); tilt(p,(-.03,0,.055),(0,.15,-pi/2)); c=camera(46); cm=cam_move(c,(-.55,-2.5,1.35),(-.45,-2.25,1.32),(0,.3,1.12),(0,.3,1.14),D) if not mood else cam_move(c,(.55,-2.0,1.2),(.5,-1.85,1.2),(0,.3,1.12),(0,.3,1.14),D)
    def f(t): cm(t); m.pose(y=.4,sit=.42,t=t,lean=-.1,hl=EAR,hr=(-.28,-.26,.10+.16*talk(t)) if not mood else (-.26,-.3,.24+.1*sin(t*3)),head=(.05,.12,-.08),talk=talk(t),brow=-.25 if not mood else .1,eye=.55 if not mood else .8,px=-.4 if mood else .3,py=.2,curve=-.2 if not mood else .3)
    return f
def b3(D,talk):
    warm(); g=Char('grandpa'); gphone(g); c=camera(58); cm=cam_move(c,(-.35,-1.45,1.28),(-.3,-1.3,1.28),(.02,.5,1.27),(.02,.5,1.28),D); focus(c,2.2,1.8)
    def f(t): cm(t); seated(g,t,hl=EAR,hr=(-.10,-.24,.32+.02*sin(t*3)),head=(.02,-.08,.08),talk=talk(t),curve=.8,brow=.45,bh=.3)
    return f
def b4(D,talk):
    ch=house('sunset',chair_at=False); chair(-.75,1.25,yaw=pi-.55); sky('sunset',.22,'#8a5a50'); sundisc('#ffd08a',-1.4,8,2.6); shaft('#ffb060',.13,0,.25,1.2,2.6,3); light('AREA',(.1,-2.0,1.7),(-.4,1.5,.6),'#ffae5c',170,1); light('SUN',(.6,-6,2.6),(-.2,1.4,0),'#ffb56a',3,.02); light('AREA',(1.6,3.2,2.3),(-.6,1.2,1),'#ff9c5e',22,.7); lamp(-1.9,1.9,.7,.8); box(.4,.4,.7,DARK(),-1.9,1.9,0)
    g=Char('grandpa'); gphone(g); e=Char('ellie'); r=random.Random(3); [plane(.2,.26,mat(cc,.8),.42+r.uniform(-.3,.3),2.0+r.uniform(-.2,.2),.006+.002*i,(0,0,r.uniform(0,3))) for i,cc in enumerate(('#e2a93b','#c9402f','#3b8f7d','#f0e4c8'))]
    c=camera(31); cm=cam_move(c,(.55,4.1,1.35),(.45,3.8,1.32),(-.30,1,1.0),(-.34,1,1.02),D)
    def f(t): cm(t); g.pose(x=-.75,y=1.23,yaw=pi-.55,sit=.5,t=t,hl=EAR,hr=(-.25,-.38,.62+.02*sin(t*2)),head=(.05,.1+.35*sin(t*1.1),.05),talk=talk(t),curve=.9,brow=.4,bh=.4); e.pose(x=.42,y=2.25,yaw=.1,sit=.05,t=t,lean=.2,head=(-.3+.4*ease(t,.5,1.1),-.5*ease(t,.5,1.1),0),hl=(.10,-.33,.05+.02*sin(t*8)),hr=(-.10,-.33,.05),feet=((.2,-.36,.05),(-.2,-.36,.05)))
    return f
def b5(D,talk): return b2(D,talk,1)
def b6(D,talk):
    warm(); g=Char('grandpa'); gphone(g); c=camera(60); cm=cam_move(c,(-.18,-1.5,1.28),(-.12,-1.15,1.28),(.01,.5,1.27),(.01,.5,1.29),D); focus(c,2.2,1.75)
    def f(t):
        cm(t); n=ease(t,.1,.7); d=ease(t,D-1.0,D-.2); seated(g,t,hl=EAR,hr=(-.10,-.24,.32-.1*d),head=(-.03*n-.12*d+.05*sin(t*5)*n*(1-d),-.06,.08),talk=talk(t),curve=.8-.35*n-.6*d,brow=.3+.55*n,eye=1-.3*d,py=.5*d)
    return f
def b7(D,talk):
    house('dusk'); sky('sunset',.2,'#7a5a68'); light('AREA',(.6,2.6,2.2),(-.9,.3,1.4),'#ffb268',60,.7); light('AREA',(.2,-1.8,1.6),(-.3,.8,.9),'#ff8d58',70,.8); g=Char('grandpa'); gphone(g); p=cyl(.009,.17,mat('#d24a32',.4),n=10); g.hold('pc',p,-1); tilt(p,(0,-.04,-.05),(.9,0,0)); c=camera(37); cm=cam_move(c,(-.35,2.65,1.5),(-.5,2.45,1.52),(-.72,.2,1.46),(-.76,.2,1.48),D)
    def f(t): cm(t); g.pose(x=-.36,y=.75,yaw=pi+.75,t=t,hl=(.2,-.12,.12),hr=(-.18,-.30,.52+.015*sin(t*2)),head=(.12,.25,.0),curve=-.1,brow=.7,px=-.4)
    return f
def b8(D,talk,snow=False):
    outside(16000,snow=snow); sky('sunset',.35,'#c0705a'); sundisc('#ffdf9a',-9,7,3); w=mat('#5a3220',.7,tex=wood('ext','#6a3a24',6,.2,.4),scale=.5); g=empty(None,(0,-17,-.35)); box(4.2,3.4,2.6,w,0,0,0,bev=0,parent=g); rf=mat('#3d2a35',.8,tex=wood('roof','#4a3340',8,.12,.3,seed=8),scale=.6)
    for s in(-1,1): box(2.9,4.3,.12,rf,s*1.2,0,2.95,rot=(0,s*.62,0),parent=g)
    if snow:
        for s in(-1,1): o=drift(2.85,4.25,.13,s*1.2,0,3.0,8+s,g); o.location=(s*1.27,0,3.06); o.rotation_euler=(0,s*.62,0)
    obj('gab',[(-2.1,1.71,2.6),(2.1,1.71,2.6),(0,1.71,4.1),(-2.1,-1.71,2.6),(2.1,-1.71,2.6),(0,-1.71,4.1)],[(0,1,2),(5,4,3)],w,parent=g,smooth=False)
    box(.95,.1,1.9,mat('#ffb45e',.8,emit=2.6),0,1.70,.05,parent=g,bev=0); box(.7,.1,.7,mat('#ffb45e',.8,emit=2.2),1.35,1.70,1.1,parent=g,bev=0); [box(.42,.08,1.9,mat('#8e2f25',.6),q*.75,1.78,.05,parent=g) for q in(-1,1)]; box(3,1.2,.12,DARK(),0,2.3,-.05,parent=g); [box(.1,.1,2.3,DARK(),q*1.4,2.8,0,parent=g) for q in(-1,1)]; box(3.2,1.5,.08,rf,0,2.4,2.35,rot=(-.18,0,0),parent=g)
    plane(4,4,glowmat('#ffb050',.5),0,-14.6,.8); light('POINT',(0,-14.2,1.2),(0,0,0),'#ffae58',120,.3); light('SUN',(9,-40,9),(0,-14,0),'#ff9a5a',2.5,.05); light('AREA',(2,-4,6),(0,-14,0),'#c07a9a',500,5); c=camera(38); cm=cam_move(c,(1.5,-3.2,1.55),(1.1,-4.6,1.5),(0,-17,1.9),(0,-17,1.9),D,.01)
    def f(t): cm(t)
    c.location.z+=0; bpy.context.view_layer.update()
    # nothing of the wheat between the lens and the house may hide the door: the road stays clear
    return f
def c1(D,talk):
    global CAST3
    room('#8a2f45','#3a2028',seed=5); world('#200810','#200810',.3,'#c06a8a'); 
    r=random.Random(3); wire=[(-2.3+.23*n,1.12,2.45-.22*sin((n%7)/7*pi)) for n in range(21)]; [ball(.032,mat(('#ffd08a','#ff9a7a','#9fe0ff','#ffe9b8')[n%4],.4,emit=7),*p,n=10) for n,p in enumerate(wire)]; [cyl(.004,.235,mat('#1a1412',.6),*p,rot=(0,pi/2-.05,0),n=6) for p in wire]
    for x,y,z,cc in((-1.45,.95,2.05,'#c0392f'),(-1.15,1.0,2.35,'#e0b13a'),(1.35,.95,2.1,'#2f8f86'),(1.05,1.0,2.4,'#c0392f')): ball(.17,mat(cc,.16),x,y,z,(1,1,1.18)); cyl(.003,1.2,mat('#ddd6c8',.7),x,y,z-1.4,n=6)
    real.model('vintage_cabinet_01',-1.1,1.0,0,s=.85); cl=mat('#efe8dc',.9,tex=wood('fabric','#efe8dc')); box(2.6,.74,.85,cl,0,-.55,0,bev=.02); box(2.62,.76,.16,mat('#b5342f',.9,tex=wood('fabric','#b5342f')),0,-.55,.60,bev=.02)
    real.model('strawberry_chocolate_cake',.55,-.60,.90,s=1.7); cyl(.23,.02,mat('#f4f0e8',.25),.55,-.6,.87,n=40); cyl(.05,.03,mat('#f4f0e8',.25),.55,-.6,.85); real.model('carved_wooden_plate',-.98,-.60,.85,s=.7); [real.model('croissant',-.98+x,-.6+y,.885+z,a,s=.72) for x,y,z,a in((-.06,0,0,.3),(.06,.03,0,1.2),(0,-.02,.04,2.2))]; G=glass(); [cyl(.035,.13,G,x,-.62,.85,r2=.045) for x in(-.66,-.44,.05,1.0)]; [cyl(.034,.08,mat('#e8963a',.1),x,-.62,.855,r2=.040) for x in(-.66,-.44,.05,1.0)]
    a=Char('carol'); hat=cyl(.13,.26,mat('#f2c230',.5),0,.0,.33,r2=.012,parent=a.head); ball(.04,mat('#e2493d',.6),0,0,.6,parent=a.head); [cyl(.132-.04*i,.03,mat('#d8453a',.5),0,0,.35+i*.075,r2=.12-.04*i,parent=a.head) for i in range(3)]
    p=phone(None,False); a.hold('p',p,1); tilt(p,(-.03,0,.055),(0,.15,-pi/2)); b=Char('mark',top=('button','#6a4b9a','#f0e8f8','#432c6a'),sleeve='#6a4b9a',seed=3); d=Char('diane',top=('dots','#d98a3a','#ffe2b8'),sleeve='#d98a3a',hair=('bob','#8a4a26'),seed=8)
    CAST3=(a,b,d); l1=light('AREA',(-1.2,-2.2,2.6),(0,.1,1.2),'#ffb0a0',85,.8); l2=light('SPOT',(1.6,-1.5,2.9),(0,.3,1.2),'#6fd0ff',120,.2,60); c=camera(35); cm=cam_move(c,(-.2,-2.75,1.4),(-.1,-2.5,1.4),(0,.1,1.28),(0,.1,1.3),D)
    def f(t):
        cm(t); q=sin(t*11); l2.data.color=(.4+.6*abs(sin(t*2)),.5,.6+.4*abs(cos(t*2))); a.pose(y=.1,z=.02*abs(q),t=t,hl=EAR,hr=(-.24,-.30,.40+.03*q),head=(.05,.05,.06*q),talk=talk(t),curve=.9,brow=.1,bh=.3); b.pose(x=-.68,y=.45,yaw=.7,z=.03*abs(sin(t*5.5)),t=t,hl=(.2,-.3,.5+.05*q),mouth=.6,curve=1,squint=.5,head=(.1,0,.08*q)); d.pose(x=.72,y=.5,yaw=-.7,z=.03*abs(cos(t*5.5)),t=t,hr=(-.2,-.3,.5-.05*q),mouth=.5,curve=1,squint=.6,head=(.1,0,-.08*q))
    return f
def c2(D,talk):
    house('night',chair_at=False,field=False); sky('night',.2,'#40507a'); table(0,2.6,.95,2.6); [chair(s*.75,1.75+i*.85,yaw=-s*pi/2,arms=False) for s in(-1,1) for i in range(3)]; chair(0,1.0,yaw=pi,arms=False); W=mat('#efe9dc',.25)
    for y in(1.6,2.1,2.9,3.5): [cyl(.07,.012,W,s*.3,y,.77,r2=.11) for s in(-1,1)]
    cyl(.07,.012,W,0,1.55,.77,r2=.11); fruit(0,2.45,.77); cyl(.02,.02,DARK(),0,2.4,2.55); real.model('hanging_industrial_lamp',0,2.0,2.2,s=.8) if 0 else cyl(.17,.14,mat('#3a5a50',.3,metal=.4),0,2.0,2.2,r2=.05); ball(.06,mat('#ffd9a0',.5,emit=6),0,2.0,2.24); light('SPOT',(0,2.0,2.2),(0,2.0,0),'#ffc27a',130,.1,95); light('AREA',(-1.8,-1.5,2.2),(0,1,1),'#5a7fd0',40,1); light('AREA',(.8,3.9,2.2),(0,1.1,1.2),'#ffb878',26,.6)
    g=Char('grandpa'); gphone(g); c=camera(40); cm=cam_move(c,(.25,4.75,1.62),(.18,4.5,1.58),(0,1.4,1.08),(0,1.4,1.08),D)
    def f(t): cm(t); g.pose(y=1.02,yaw=pi,sit=.48,t=t,hl=EAR,hr=(-.16,-.36,.28),head=(-.02,-.05,.08),brow=.7,curve=.1,eye=.85)
    return f
def c3(D,talk):
    room('#6d8a5e','#7a5a38',seed=8); world('#cfe6f0','#cfe6f0',.5,'#fff0d0'); real.model('painted_wooden_cabinet',.95,.92,0,s=.95); real.model('potted_plant_04',1.2,.85,1.12,s=1.3); photo(.15,1.23,2.05,0,2); real.model('vintage_suitcase',-.62,.30,0,.12,s=1.15,only='01' if 0 else ''); real.model('ladder_sectioned_01',-1.75,1.0,0) if 0 else None; real.model('fishermans_hat',.75,.80,1.12,s=1.) 
    light('AREA',(-1.8,-2.2,2.4),(0,.1,1.1),'#fff0cf',110,1); light('AREA',(2,-.5,2.2),(0,.1,1.1),'#ffcf8a',45,.8); a=Char('pete'); p=phone(None,False); a.hold('p',p,1); tilt(p,(-.03,0,.055),(0,.15,-pi/2)); R=[]
    vs=[];fs=[];mats=[mat('#f4f0e6',.3),mat('#e2493d',.3)]; g=empty()
    for sec in range(8):
        vs=[];fs=[]
        for i in range(7):
            for j in range(16): A=(sec+i/6)*pi/4; B=j*pi/8; r=.33+.09*cos(B); vs.append((r*cos(A),r*sin(A),.09*sin(B)))
        for i in range(6):
            for j in range(16): fs.append((i*16+j,(i+1)*16+j,(i+1)*16+(j+1)%16,i*16+(j+1)%16))
        obj('ring',vs,fs,mats[sec%2],parent=g)
    c=camera(38); cm=cam_move(c,(.35,-2.7,1.2),(.25,-2.45,1.22),(0,.1,1.14),(0,.1,1.18),D)
    def f(t): cm(t); j=abs(sin(t*7))*ease(t,.05,.3); a.pose(z=.05*j,t=t,yaw=.12,hl=EAR,hr=(-.40,-.12,.68+.08*sin(t*14)),head=(.1,0,.10*sin(t*7)),talk=talk(t),curve=1,bh=.7,brow=.1); g.location=(0,0,.70+.05*j); g.rotation_euler=(.08*sin(t*7),.1,0)
    return f
def c4(D,talk):
    global LAST,TABLEPHONE
    room('#7a6688','#3b3044',seed=11); world('#1a1424','#1a1424',.3,'#a890c0'); q=box(8,.1,5,mat('#6a5680',.8,emit=.35),0,-4.6,-1,bev=0); q.visible_shadow=q.visible_diffuse=False; q=box(1.1,.05,1.5,mat('#ffd9b0',.8,emit=1.6),-1.5,-4.4,1.0); q.visible_shadow=q.visible_diffuse=False   # what the mirror sees
    real.model('ornate_mirror_01',.72,1.21,1.15,0,h=1.35); real.model('GothicCommode_01',-1.15,.95,0,s=.95); real.model('potted_plant_02',-1.15,.9,1.14,h=.75); box(2.4,.7,.05,mat('#a8683a',.4,tex=wood('tab','#a8683a')),0,-.55,.75); box(2.3,.05,.18,DARK(),0,-.84,.58); r=[('#d8475e',-.62,.11),('#8a5ab0',-.80,.15),('#e8c0a0',.62,.08)]; G=glass(); [(cyl(.040,hh,mat(cc,.08),x,-.5,.8),cyl(.020,.05,mat('#c9a050',.25,metal=1),x,-.5,.8+hh)) for cc,x,hh in r]; real.model('tea_set_01',.95,-.45,.80,s=1.) if 0 else None; real.model('brass_vase_01',.90,-.42,.80,h=.22); real.model('brass_candleholders',-1.0,-.45,.80,h=.26)
    p=TABLEPHONE=phone(None,False); tilt(p,(-.12,-.62,.82),(-pi/2,0,.4)); light('AREA',(-1.4,-2,2.2),(0,.1,1.2),'#ffd9ea',75,.7).visible_glossy=False; light('AREA',(1.8,-.4,2.0),(0,.1,1.2),'#b79aff',50,.6).visible_glossy=False; a=LAST=Char('diane'); b=cyl(.008,.11,mat('#d8475e',.4),n=10); a.hold('b',b,-1); tilt(b,(0,-.03,0),(1.2,0,.9)); c=camera(46); cm=cam_move(c,(-.5,-2.5,1.42),(-.4,-2.3,1.42),(.02,.05,1.22),(.02,.05,1.24),D)
    def f(t): cm(t); q=ease(t,.9,1.3); a.pose(y=.1,sit=.46,z=.02,t=t,yaw=-.05,hl=(.12,-.34,.44),hr=(-.02+.05*sin(t*5)*(1-q),-.36,.47),head=(-.12+.12*q,.15-.3*q,.05),talk=talk(t),eye=.62,brow=-.3,bh=.5*q,py=.7*(1-q),px=.2,curve=-.25)
    return f
def c5(D,talk,name='Dad',letter='D'):
    world('#05060c','#05060c',.12,'#40507a'); box(6,6,.1,mat('#1c1512',.3,tex=wood('nt','#2a1d18',5,.1,.4,seed=15),scale=.5),0,0,-.1,bev=0); im=Image.new('RGBA',(500,1000),'#17223f'); d=ImageDraw.Draw(im); d.ellipse([150,190,350,390],fill='#e0a85a'); d.text((250,292),letter,font=HAND(170),fill='#fff',anchor='mm'); d.text((250,470),name,font=HAND(130),fill='#fff',anchor='mm'); d.text((250,110),'incoming call',font=HAND(58),fill='#a9b8d8',anchor='mm'); d.ellipse([70,740,190,860],fill='#e2433a'); d.ellipse([310,740,430,860],fill='#3fbf5a')
    im2=Image.new('RGBA',(500,1000),'#0b1020'); d=ImageDraw.Draw(im2); d.text((250,430),'7 missed calls',font=HAND(84),fill='#e8ecf8',anchor='mm'); d.text((250,530),'Dad',font=HAND(100),fill='#e0a85a',anchor='mm')
    g=empty(); box(.42,.84,.05,mat('#101116',.3),0,0,0,bev=.04,parent=g); a=plane(.38,.78,mat('#ffffff',.3,emit=1.6,tex=img('c',im),uv=True),0,0,.0515,(0,0,0),g); b=plane(.38,.78,mat('#ffffff',.3,emit=1.0,tex=img('c2',im2),uv=True),0,0,.0512,(0,0,0),g); L=light('POINT',(0,-.1,.5),(0,0,0),'#6a8fe0',9,.25); c=camera(44); cm=cam_move(c,(.25,-1.5,1.75),(.15,-1.25,1.5),(0,0,0),(0,0,0),D)
    def f(t):
        on=t<D-.75; cm(t); z=sin(t*70)*.006 if on and t%.9<.55 else 0; g.location=(z,0,0); g.rotation_euler=(0,0,.35+z*2); a.hide_render=not on; b.hide_render=on; L.data.energy=9 if on else 4
    return f
def blue():
    house('night',hour=(11,20)); sky('night',.3,'#4a64a8'); deco(.5); light('AREA',(-1.9,-2.2,2.2),(0,.6,1),'#8fb0ff',95,.8); light('AREA',(1.5,2.4,2.2),(0,.7,1),'#ff9a55',14,.6)
def c6(D,talk):
    blue(); g=Char('grandpa'); gphone(g); c=camera(56); cm=cam_move(c,(-.45,-1.5,1.3),(-.35,-1.25,1.28),(0,.5,1.22),(0,.5,1.2),D); focus(c,2.4,1.8)
    def f(t): cm(t); d=ease(t,.2,1.0); seated(g,t,hl=V(EAR).lerp(V((.12,-.24,.20)),d),hr=(-.12,-.24,.18),head=(-.18*d,.05,.05),talk=talk(t),brow=.8,curve=.05,eye=.9-.2*d,py=.6*d)
    return f
def c7(D,talk):
    house('night',field=False,chair_at=False); sky('night',.2,'#5a5a80'); light('SPOT',(-.6,1.6,2.4),(-1.1,.08,1.4),'#ffca8a',28,.08,55); light('AREA',(-2,1.0,1.4),(-1.1,.08,1.4),'#7a94e0',5,.5); c=camera(50); aim(c,(-1.1,.9,1.5),(-1.1,.08,1.5))
    def f(t): u=ease(t,.9,D-1.6); aim(c,(-1.10,1.42-.16*u,1.47-.10*u),(-1.10,.08,1.47-.13*u))
    return f
# ================================================================== grumpy
def day(k='noon',e=1.):
    ch=house(k,chair_at=False,hour=(10,10)); chair(.0,.55); sky(k,.3*e,'#b0a890'); shaft('#ffe9bd',.12,0,.3,1.2,2.8,3); light('AREA',(.2,-1.8,2.0),(-.2,1.5,.6),'#ffe2ae',150*e,1); light('SUN',(1,-6,3.4),(-.2,1.4,0),'#ffe0a8',3*e,.02); light('AREA',(1.3,4.1,2.4),(0,1.6,1),'#ffc890',42*e,1)
def d1(D,talk):
    day(); g=Char('grandpa'); e=Char('ellie'); h=horn(None); e.hold('h',h,-1); tilt(h,(0,-.05,0),(1.2,0,0)); c=camera(32); cm=cam_move(c,(.25,4.45,1.25),(.2,4.1,1.27),(.0,1.5,1.0),(-.03,1.5,1.03),D)
    def f(t): cm(t); g.pose(x=-.45,y=1.95,yaw=pi+.1,t=t,hl=(.27,-.02,.06),hr=(-.27,-.02,.06),head=(-.03,.3*sin(t*1.6),0),brow=-.8,curve=-.9,eye=.75); e.pose(x=.55,y=.95,yaw=pi-.3,t=t,hr=(-.08,-.26,.3),hl=(.2,-.05,.05),head=(.08,-.3,0),bh=.6,curve=-.1)
    return f
def d2(D,talk):
    day(); g=Char('grandpa'); c=camera(37); cm=cam_move(c,(-.1,3.85,1.0),(-.15,3.5,1.02),(-.15,1.6,1.16),(-.15,1.6,1.2),D)
    def f(t): cm(t); q=sin(t*8); g.pose(x=-.15,y=1.6,yaw=pi,t=t,lean=.06,hl=(.42,-.14,.52+.07*q),hr=(-.42,-.14,.52-.07*q),head=(.04,.25*sin(t*5),0),talk=talk(t),brow=-1,curve=-.8,eye=1.05)
    return f
def d3(D,talk):
    day(); g=Char('grandpa',shoe='#d8574a'); e=Char('ellie'); c=camera(31); cm=cam_move(c,(.35,3.85,.78),(.3,3.6,.76),(0,1.6,.88),(0,1.6,.88),D)
    def f(t): cm(t); d=ease(t,.9,1.3); g.pose(x=-.40,y=1.65,yaw=pi-.05,t=t,hl=(.27,-.02,.06),hr=(-.27,-.02,.06),head=(-.42*d,.15,0),brow=-.5+1.0*d,bh=.8*d,curve=-.6+.5*d,py=.9*d); e.pose(x=.42,y=1.75,yaw=pi+.45,t=t,hl=(.12,-.33,.10),hr=(-.2,0,.05),head=(.15,-.25,0),talk=talk(t),py=-.2,curve=.4,bh=.5)
    return f
def d4(D,talk):
    house('noon',chair_at=False,field=False,hour=(12,30)); sky('noon',.25,'#a8a090'); table(0,2.9,.95,1.3); chair(0,2.0,yaw=pi,arms=False); fruit(.27,3.1,.77); W=mat('#efe9dc',.25); cyl(.08,.014,W,-.06,2.66,.77,r2=.14); [ball(.04,mat(cc,.6),-.06+x,2.66+y,.80,n=12) for cc,x,y in(('#c98a4a',-.03,0),('#c98a4a',.04,.02),('#5f8a3f',0,-.05))]; cyl(.035,.12,mat('#cfe6ea',.1),-.33,2.75,.77,r2=.042)
    light('AREA',(-1.7,3.4,2.4),(0,2.2,1),'#ffe0b0',75,.7); light('AREA',(1.8,1.6,2),(0,2.1,1),'#7fa0c0',25,.6); g=Char('grandpa'); c=camera(46); cm=cam_move(c,(.3,4.55,1.4),(.25,4.3,1.38),(0,2.1,1.08),(0,2.1,1.1),D)
    def f(t): cm(t); u=ease(t,.15,.6); g.pose(y=2.0,yaw=pi,sit=.48,t=t,hl=(-.10,-.21,.26),hr=(.10,-.24,.22),head=(-.02,.65*u,0),brow=-.7,curve=-.9,eye=.6,px=.5*u)
    return f
def d5(D,talk):
    house('night',hour=(2,45)); sky('night',.25,'#4a64b0'); fullmoon(-1.6,-60,11.2,3.3); shaft('#7fa8ff',.05,0,.25,1.2,2.8,3); light('AREA',(-.2,-1.9,2.1),(-.2,1.5,.5),'#7fa4ff',150,.8); light('SUN',(.8,-6,3.2),(-.2,1.4,0),'#8fb0ff',2.4,.02); light('AREA',(1.2,3.8,2.2),(-.3,.8,1),'#6f8fe0',34,1)
    g=Char('grandpa'); c=camera(38); cm=cam_move(c,(.55,3.95,1.45),(.45,3.65,1.42),(-.2,.6,1.05),(-.2,.6,1.05),D)
    def f(t): cm(t); g.pose(x=0,y=.62,yaw=.0,sit=.5,t=t,hl=(.27,-.2,.16),hr=(-.27,-.2,.16),head=(-.08,-.9,0),eye=.6,brow=.6,curve=-.3)
    return f
def d6(D,talk):
    day('gold',.9); g=Char('grandpa'); e=Char('ellie'); h=horn(None); e.hold('h',h,-1); roll=cyl(.022,.01,mat('#e2493d',.5),0,0,0,parent=h); tilt(h,(0,-.05,.0),(1.45,0,0)); c=camera(33); cm=cam_move(c,(-.55,4.5,1.25),(-.5,4.35,1.25),(-.02,1.4,1.0),(.0,1.4,1.02),D)
    def f(t): cm(t); b=ease(t,.15,.3)*(1-ease(t,.95,1.15)); roll.scale=(1,1,1+22*b); roll.location=(0,0,-.0-.22*b); n=ease(t,.45,.6); g.pose(x=.35,y=1.25,yaw=pi-.45+.35*n,t=t,hl=(.27,-.02,.06),hr=(-.27,-.02,.06),lean=.10*n,head=(-.05-.1*n,-.5+.35*n,0),brow=-1*n,curve=-.9*n,eye=.7+.35*n); e.pose(x=-.62,y=2.2,yaw=1.45,t=t,hr=(-.03,-.26-.02*b,.45),hl=(.2,-.05,.05),head=(.02,0,0),mouth=.15,bh=.5)
    return f
def d7(D,talk):
    house('dusk',hour=(5,50)); sky('sunset',.12,'#7a4a60'); sundisc('#ffd9a0',-.6,7,2.6); shaft('#ff9a5a',.12,0,.2,1.2,2.8,3); light('SUN',(.15,-6,2.0),(0,1.4,0),'#ff9a5a',4,.02); light('AREA',(.9,4.2,2.5),(0,.8,1),'#c08aa0',45,1); light('AREA',(0,-1.9,1.8),(0,1.5,.5),'#ff8a58',90,.9); g=Char('grandpa'); e=Char('ellie'); c=camera(36); cm=cam_move(c,(0,4.6,1.25),(0,4.1,1.22),(0,.6,1.12),(0,.6,1.1),D)
    def f(t): cm(t); seated(g,t,head=(-.05,0,0)); e.pose(x=-.62,y=1.15,yaw=.35,t=t,head=(.1,.35*ease(t,.8,1.6),0),hl=(.08,-.17,.2),hr=(-.08,-.17,.2))
    return f
# ================================================================== the door
def e1(D,talk):
    house('gold',chair_at=False,hour=(4,10)); sky('gold',.25,'#b08a5a'); light('AREA',(.4,-1.6,2.0),(-.3,1.2,1),'#ffcf88',110,.9); light('AREA',(1.0,3.6,2.3),(-.4,1.2,1.2),'#ffb878',45,.8); g=Char('grandpa'); c=camera(40); cm=cam_move(c,(.1,3.45,1.15),(0,3.1,1.18),(-.52,1.1,1.14),(-.52,1.1,1.17),D)
    def f(t): cm(t); u=ease(t,.9,1.3); w=.012*sin(t*13)*(1-u); g.pose(x=-.42,y=1.1,yaw=pi+.05,t=t,hl=V((.07+w,-.21,.46)).lerp(V((.27,-.02,.06)),u),hr=V((-.07+w,-.21,.46)).lerp(V((-.27,-.02,.06)),u),head=(-.12+.2*u,.1*sin(t*2),0),brow=.2,bh=.5*u,curve=.4+.6*u,py=.6*(1-u))
    return f
def e2(D,talk):
    warm('sunset'); light('AREA',(0,-3.2,2.8),(0,0,.8),'#ffc07a',60,1.4); g=Char('grandpa'); c=camera(40); cm=cam_move(c,(0,-5.2,1.15),(0,-4.5,1.12),(0,.3,1.12),(0,.3,1.12),D)
    def f(t): cm(t); seated(g,t,curve=.6,brow=.2,head=(0,.15*sin(t*1.1),0))
    return f
def e3(D,talk):
    house('dusk',hour=(6,15)); sky('dusk',.25,'#6a5a90'); shaft('#c08aa8',.07,0,.2,1.2,2.8,3); light('AREA',(0,-1.9,1.9),(0,1.5,.4),'#b08ad8',70,.9); light('AREA',(1.2,3.8,2.3),(0,.8,1),'#ff9a55',26,.8); g=Char('grandpa'); tr=truck(); L=light('SPOT',(0,-6,.8),(0,0,1),'#ffe0a0',0,.2,70); c=camera(40); cm=cam_move(c,(.0,3.7,1.3),(0,3.4,1.3),(0,.4,1.18),(0,.4,1.2),D)
    def f(t): cm(t); x=lerp(5.4,-3.2,t/D); tr.location=(x,-3.9,-.32+.015*sin(t*22)); L.location=(x-2.2,-3.6,.7); aim(L,L.location,(0,.6,1)); L.data.energy=900*ease(abs(x-2.2),4,0) if x>-1 else 200; u=ease(t,D*.62,D*.98); seated(g,t,lean=.18*u,z=.0,head=(.1*u,-.35+.35*(t/D),0))
    return f
def e4(D,talk):
    house('dusk',hour=(6,15)); sky('dusk',.3,'#6a62a0'); light('AREA',(-1.7,-2.6,2.2),(0,.4,1.2),'#a99aff',75,.8); deco(.6); K=light('AREA',(1.6,-3,1.3),(0,.3,1.3),'#ffdf9c',10,.7); light('AREA',(1.4,2.6,2.3),(0,.6,1.2),'#ff9a55',18,.7); g=Char('grandpa'); c=camera(50); cm=cam_move(c,(.2,-2.1,1.35),(.12,-1.9,1.42),(0,.2,1.22),(0,.2,1.36),D*.5)
    def f(t):
        cm(t); u=ease(t,.05,.75); s=ease(t,D-1.15,D-.35); K.data.energy=95*ease(t,0,.4)*(1-ease(t,.9,1.6)); g.pose(y=.52-.30*u,sit=lerp(.50,.56,u) if u<.98 else 0,z=0 if u<.98 else 0,t=t,lean=.25*sin(pi*u),hl=V((.27,-.2,.16)).lerp(V((.24,-.03,-.0)),u),hr=V((-.27,-.2,.16)).lerp(V((-.10,-.2,.34)),u*(1-s)),head=(.08-.25*s,-.25*u*(1-s)+.1,0),bh=.7*u*(1-s),brow=.35+.5*s,curve=.9*u*(1-1.6*s),eye=1.05-.4*s,px=.3,py=.5*s) if False else stand(g,t,u,s)
    def stand(g,t,u,s):
        hip=lerp(.59,.63,u); g.pose(y=.52-.28*u,z=lerp(0,0,u),sit=(.50+.04*u) if u<.5 else 0,t=t,lean=.30*sin(pi*u),hl=V((.27,-.2,.16)).lerp(V((.24,-.04,0)),u),hr=V((-.27,-.2,.16)).lerp(V((-.08,-.2,.34)),u*(1-s)),feet=((.1,-.36+.36*u,.055),(-.1,-.36+.36*u,.055)),head=(.10-.28*s,-.2*(1-s),0),bh=.8*u*(1-s),brow=.35+.5*s,curve=.9*u-1.4*s,eye=1.05-.4*s,px=.35*(1-s),py=.5*s)
    return f
def evening():
    house('dusk',hour=(6,40)); sky('dusk',.32,'#5f66a8'); deco(.8); light('AREA',(-2.0,-3,2.4),(0,.2,.8),'#a9b4ff',140,1); light('POINT',(1.0,-.5,2.2),(0,0,0),'#ffb060',16,.12); ball(.06,mat('#ffcf80',.5,emit=8),1.0,-.2,2.15); cyl(.09,.06,DARK(),1.0,-.2,2.2,r2=.03); light('AREA',(1.4,2.4,2.3),(0,.6,1),'#ff9a55',22,.7)
def two(e,t,**k): a=dict(x=-.66,y=-.42,sit=.31,yaw=.05,t=t,hl=(.10,-.24,.09),hr=(-.10,-.24,.09),curve=.3); a.update(k); e.pose(**a)
def e5(D,talk):
    evening(); st=stool(-.66,-.40); g=Char('grandpa'); e=Char('ellie'); c=camera(33); cm=cam_move(c,(.9,-3.3,1.2),(.7,-3.1,1.15),(-.30,0,.92),(-.30,0,.90),D)
    def f(t):
        cm(t); u=ease(t,0,D*.55); x=lerp(-1.75,-.66,u); s=ease(t,D*.55,D*.8); st.location=(-.66,-.40,0) if s>0 else (x+.12,-.62,.22)
        if s<=0: ph=t*11; e.pose(x=x,y=-.42,yaw=.9,t=t,hl=(.12,-.24,.12),hr=(-.12,-.24,.12),feet=((.08,-.12*sin(ph),.055+.05*max(0,cos(ph))),(-.08,.12*sin(ph),.055+.05*max(0,-cos(ph)))),head=(.05,-.3,0),curve=.2)
        else: two(e,t,z=.10*(1-s),y=-.42-.10*(1-s),head=(.1,.5*s,0),curve=.7*s)
        seated(g,t,head=(-.08*s,-.45*s,0),px=-.4*s,curve=.1+.5*s)
    return f
def e6(D,talk):
    evening(); stool(-.66,-.40); g=Char('grandpa'); e=Char('ellie'); c=camera(36); cm=cam_move(c,(-.2,-3.6,1.1),(-.25,-4.6,1.25),(-.28,0,.92),(-.2,0,1.0),D)
    def f(t): cm(t); sw=.12*sin(t*3.2); two(e,t,feet=((.08,-.34-sw*.5,.10+.03*sin(t*3.2)),(-.08,-.34+sw*.5,.10-.03*sin(t*3.2))),head=(.02,.12*sin(t*.9),0)); seated(g,t,head=(0,.12*sin(t*.9+.3),0),curve=.35)
    return f
def e7(D,talk):
    evening(); stool(-.66,-.40); g=Char('grandpa'); e=Char('ellie'); c=camera(39); cm=cam_move(c,(.55,-2.6,1.05),(.45,-2.4,1.05),(-.33,0,.95),(-.34,0,.96),D)
    def f(t): cm(t); two(e,t,yaw=.35,head=(.18,.35,0),talk=talk(t),px=.5,py=-.5,bh=.5,brow=.3); seated(g,t,head=(0,-.1-.45*ease(t,D*.6,D),0),curve=.1,brow=.5)
    return f
def e8(D,talk):
    evening(); stool(-.66,-.40); g=Char('grandpa'); e=Char('ellie'); c=camera(58); cm=cam_move(c,(-.5,-1.55,1.18),(-.42,-1.35,1.2),(0,.5,1.24),(0,.5,1.26),D); focus(c,2.4,1.95)
    def f(t): cm(t); s=ease(t,D-1.2,D-.4); u=ease(t,.9,1.4); seated(g,t,head=(-.06+.08*u-.04*s,-.35+.42*u,0),talk=talk(t),curve=.55+.3*u-.9*s,brow=.45+.3*s,px=-.4+.6*u,py=.3*(1-u)); two(e,t,head=(.1,.6,0))
    return f
# ================================================================== quiet
def still(k='dusk',e=1):
    house('dusk',hour=(5,15)); sky('sunset',.25*e,'#80607a'); deco(.7); light('AREA',(-1.9,-2.4,1.9),(0,.5,1),'#ffcfb0',105*e,.7); light('AREA',(1.5,2.5,2.2),(0,.7,1),'#8a78c0',18,.7)
def f1(D,talk):
    still(); g=Char('grandpa'); p=phone(); g.hold('p',p,1); tilt(p,(0,-.05,.03),(-1.1,0,.3)); c=camera(50); cm=cam_move(c,(.5,-1.85,1.3),(.42,-1.65,1.25),(0,.45,1.05),(0,.4,1.0),D)
    def f(t): cm(t); d=ease(t,.6,1.6); seated(g,t,hl=V((.08,-.27,.40)).lerp(V((.13,-.30,.11)),d),head=(-.28,.0,.03),eye=.75-.2*d,py=.8,brow=.8,curve=-.15)
    return f
def f2(D,talk):
    still(); g=Char('grandpa'); e=Char('ellie'); c=camera(42); cm=cam_move(c,(.15,-2.0,1.2),(.10,-1.75,1.22),(-.12,.6,1.1),(-.10,.6,1.12),D); h=horn(None); e.hold('h',h,1); tilt(h,(0,-.05,0),(1.2,0,0))
    def f(t): cm(t); seated(g,t,head=(0,0,0),eye=.72,brow=.55,curve=-.1,px=.15*sin(t*.5)); e.pose(x=-.62,y=1.75,t=t,yaw=.35,hl=(.08,-.2,.22),hr=(-.2,-.03,.04),head=(.02,.1,-.05),brow=.6,curve=-.3)
    return f
def f3(D,talk):
    still(e=.8); g=Char('grandpa'); c=camera(60); cm=cam_move(c,(0,-1.5,1.26),(0,-1.05,1.28),(0,.5,1.26),(0,.5,1.28),D); focus(c,2.4,1.7)
    def f(t): cm(t); seated(g,t,head=(-.03,.02,.02),eye=.7-.25*ease(t,D*.5,D*.9),brow=.75,curve=-.05,py=.2)
    return f
def porch2(): still(); light('AREA',(.8,-3,2.3),(-.4,-.2,.8),'#ffc59a',45,1); stool(-.66,-.40)
def f4(D,talk):
    porch2(); g=Char('grandpa'); e=Char('ellie'); b=board(); c=camera(37); cm=cam_move(c,(.6,-2.75,1.12),(.5,-2.55,1.1),(-.33,0,.95),(-.34,0,.95),D)
    def f(t): cm(t); two(e,t,yaw=.45,head=(.18,.35,0),talk=talk(t),px=.5,py=-.4,bh=.6,curve=.9,hl=(.22,-.30,.16),hr=(-.22,-.30,.16)); tilt(b,(-.53,-.74,.51+.01*sin(t*4)),(-.35,0,.45)); seated(g,t,head=(-.05,-.05-.4*ease(t,D*.5,D),0),eye=.7,brow=.6,curve=.05)
    return f
def f5(D,talk):
    porch2(); g=Char('grandpa'); e=Char('ellie'); b=board(); c=camera(36); cm=cam_move(c,(.35,-2.55,1.18),(.25,-2.25,1.18),(-.36,.1,.98),(-.36,.1,1.0),D)
    def f(t): cm(t); s=ease(t,D-1.6,D-.8); pat=ease(t,.3,.8)*(1-ease(t,D-1.5,D-.9)); seated(g,t,side=-.10*pat,hr=V((-.27,-.2,.16)).lerp(V((-.50,-.42,.50+.012*sin(t*9))),pat),head=(-.12,-.55+.45*s,0),talk=talk(t),curve=.75-.6*s,brow=.6+.2*s,eye=.8-.2*s,px=-.4*(1-s),py=.4*(1-s)); two(e,t,yaw=.3,head=(.12-.3*s,.45*(1-s),0),curve=.5-.8*s,brow=.3+.5*s,hl=(.22,-.30,.16),hr=(-.22,-.30,.16),py=.6*s,px=.4*(1-s)); tilt(b,(-.58,-.76,.50),(-.35,0,.3))
    return f
# ================================================================== the morning
def morning():
    house('fog',hour=(7,5)); sky('fog',.3,'#c0b090'); light('AREA',(-1.6,3.6,2.5),(.2,4.2,.4),'#ffdf9e',80,.5)
def g1(D,talk):
    house('fog',chair_at=False,field=False); sky('fog',.22,'#a89a80'); photo(.5,4.93,1.75,0,5); m=mat('#d8b75a',.85,tex=shirt('stripe','#c9a456','#9a3a32'),uv=True); box(1.25,1.8,.015,mat('#8a5a4a',.95,tex=wood('rug','#8a5a4a')),0,3.7,0,bev=.004,rot=(0,0,.1)); bl=mat('#6fa3b5',.9,tex=wood('fabric','#6fa3b5')); pl=ball(.2,mat('#f2ece0',.9,tex=wood('fabric','#f2ece0')),-.1,4.25,.07,(1.3,.8,.35)); q=ball(.32,bl,.42,3.55,.05,(1.1,1.4,.3)); real.model('ClassicNightstand_01',1.05,4.65,0,h=.62); lamp(1.05,4.65,.62,.25); light('SPOT',(-2.0,1.6,2.8),(0,3.8,.3),'#ffd58c',330,.12,42); shaft('#ffe2a4',.10,-.8,3.2,1.5,2,3.4,.5); light('AREA',(1.6,2,2.2),(0,3.8,.6),'#8aa0c8',18,1)
    e=Char('ellie'); b=board(); tilt(b,(-.62,3.2,.02),(0,0,.4)); c=camera(40); cm=cam_move(c,(.45,1.35,1.15),(.35,1.6,1.1),(0,3.9,.72),(0,3.9,.80),D)
    def f(t):
        cm(t); u=ease(t,.9,1.35)
        if u<.6: e.pose(x=0,y=3.8,sit=.06,t=t,hl=(.12+.2*ease(t,.4,.7),-.18,.42*(1-ease(t,.4,.7))+.08),hr=(-.3,-.05,.06),head=(-.05,0,.1),eye=.1+.95*ease(t,.45,.75),curve=.2+.6*ease(t,.6,.9),feet=((.1,-.42,.06),(-.1,-.42,.06)))
        else:
            r=ease(t,1.3,D+.35); ph=t*13; tilt(b,(1.5*r-.02,3.45-1.0*r,.56),(-.9,0,.5*r)); e.pose(x=1.5*r,y=3.68-1.0*r,yaw=.9*ease(t,1.3,1.6),t=t,z=.03*abs(sin(ph))*(r>0),lean=.1*(r>0),hl=(.2,-.22,.20),hr=(-.2,-.22,.20),head=(.05,0,0),curve=1,bh=.5,feet=((.08,-.15*sin(ph)*(r>0),.055+.06*max(0,cos(ph))*(r>0)),(-.08,.15*sin(ph)*(r>0),.055+.06*max(0,-cos(ph))*(r>0))))
    return f
def g2(D,talk):
    house('fog',chair_at=False,field=False); sky('fog',.22,'#b0a080'); photo(-.7,4.93,1.75,0,5); table(0,3.0,1.6,.9); [chair(s*.95,3.1,yaw=-s*pi/2,arms=False) for s in(-1,1)]; fruit(-.42,2.85,.77); light('SPOT',(-2.0,1.4,2.7),(.05,3.6,.8),'#ffdc98',330,.12,45); light('AREA',(1.7,1.6,2.2),(0,3.7,1),'#ffd0a0',30,1); e=Char('ellie'); b=board(); c=camera(46); cm=cam_move(c,(.15,1.15,1.28),(.10,1.35,1.24),(0,3.7,.98),(0,3.7,1.0),D)
    def f(t): cm(t); u=ease(t,D*.52,D*.66); e.pose(x=.05,y=3.72,z=.20+.02*abs(sin(t*7))*u,t=t,hl=(.24,-.2,.06+.22*u),hr=(-.24,-.2,.06+.22*u),head=(.05,.4*sin(t*2.6)*(1-u),.06*sin(t*3)),talk=talk(t),curve=1,bh=.5,px=.5*sin(t*2.6)*(1-u)); tilt(b,(.05,3.46,.66+.24*u),(-1.15,0,0)); b.scale=(1,)*3
    return f
def g3(D,talk):
    house('fog',chair_at=False,field=False); sky('fog',.25,'#b0a080'); table(0,3.4,1.5,.9); [chair(x,y,yaw=a,arms=False) for x,y,a in((-1,3.4,pi/2),(1,3.4,-pi/2),(0,4.15,0))]; light('SPOT',(2.0,1.8,2.8),(0,3.7,.7),'#ffdc98',300,.1,50); shaft('#ffe2a4',.10,.6,3.0,1.6,2,3.2,-.5); light('AREA',(-1.5,.8,2.2),(0,2,1),'#c8c4c0',60,1); e=Char('ellie'); b=board(); c=camera(42); cm=cam_move(c,(.35,.15,1.28),(.3,.4,1.25),(0,3,.88),(0,3,.88),D)
    def f(t): cm(t); e.pose(x=-.1,y=2.2,yaw=pi,t=t,hl=(.24,-.05,.0),hr=(-.24,-.02,.02),head=(.02,.5*sin(t*2),0)); tilt(b,(.18,2.2,.42),(pi/2,0,pi/2))
    return f
def g4(D,talk):
    house('fog',hour=(7,10)); sky('fog',.22,'#b8ac98'); shaft('#fff0d0',.20,0,.2,1.2,3,3.2); light('AREA',(0,-1.8,1.9),(0,1.4,.4),'#fff0d4',150,1); light('SUN',(.3,-6,2.4),(0,1.4,0),'#fff0d0',2.6,.03); light('AREA',(1.2,3.8,2.3),(-.3,.8,.8),'#c8c0c8',14,1); e=Char('ellie'); b=board(); c=camera(33); cm=cam_move(c,(.35,3.9,1.15),(.25,3.4,1.1),(-.25,.6,.95),(-.25,.6,.92),D)
    def f(t): cm(t); u=ease(t,.3,1.0); e.pose(x=-.62,y=1.0,yaw=pi-.4+1.2*0,t=t,hl=V((.24,0,.02)).lerp(V((.34,.12,.24)),u),hr=(-.24,-.02,.02),head=(-.12*u,.7*u,0),brow=.6*u,curve=.3-.8*u,px=.4); tilt(b,(-.90,1.02,.40),(pi/2,0,pi/2-.4))
    return f
def g5(D,talk):
    house('night',chair_at=False,field=False); sky('fog',.14,'#8a7a80'); T=DARK(); box(1.0,.06,2.0,mat('#8e2f25',.55,tex=wood('door','#96342a',4,.08,.22,seed=31),scale=1.1),0,4.92,0); [box(.72,.03,.5,mat('#6f2219',.6),0,4.885,z) for z in(.15,.78,1.4)]; [box(.1,.12,2.1,T,s*.56,4.9,0) for s in(-1,1)]; box(1.24,.13,.1,T,0,4.9,2.05); ball(.035,mat('#d9b45a',.25,metal=.8),.40,4.86,1.0,n=16)
    light('SPOT',(-1.7,2.3,2.4),(0,4.6,.9),'#ffcf96',190,.15,45); light('AREA',(1.7,2.6,1.8),(0,4.5,.9),'#9fabe0',45,.7); e=Char('ellie'); b=board(); c=camera(37); cm=cam_move(c,(1.35,2.75,1.0),(1.15,2.95,.98),(.02,4.5,.94),(.02,4.5,.94),D)
    def f(t): cm(t); k=max(0,sin((t-.05)*13))*(t<.72) ; e.pose(x=-.05,y=4.38,yaw=pi-.35,t=t,hl=(.10,-.24-.05*k,.44),hr=(-.22,-.02,.02),head=(.1,-.35 if 0 else .25,0),talk=talk(t),brow=.5,curve=-.1,bh=.3); tilt(b,(.22,4.40,.40),(pi/2,0,pi/2-.35))
    return f
def bedroom():
    W=mat('#4a5568',.7,tex=wood('bw','#4d5a70',6,.12,.35,seed=41),scale=.5); box(4,.1,3,W,0,2.2,0,bev=0); box(.1,4,3,W,-1.9,.4,0,bev=0); box(4,4.4,.1,FLOOR(),0,.3,-.1,bev=0); T=DARK()
    box(1.05,2.05,.3,T,-.35,1.0,.12); box(1.0,2.0,.2,mat('#e4ded2',.9,tex=wood('fabric','#e4ded2')),-.35,1.0,.40,bev=.07); box(1.1,.08,1.05,T,-.35,2.08,0); [cyl(.04,1.2,T,-.35+q*.53,2.08,0) for q in(-1,1)]; ball(.3,mat('#f4efe4',.9,tex=wood('fabric','#f4efe4')),-.35,1.78,.66,(1.25,.62,.35)); real.model('ClassicNightstand_01',.55,1.88,0,h=.55); photo(-.35,2.13,1.75,0,6); real.model('vintage_grandfather_clock_01',1.25,1.95,0,s=.85)
    vs=[];n=44;m=52                                    # quilt with real folds
    for a in range(m+1):
        for b in range(n+1):
            u=b/n*2-1; v=a/m; x=u*.72; w=max(0,abs(u)-.72)/.28; z=.905-.05*u*u-.42*w**1.3+.016*sin(u*21+v*5)*w+.010*sin(v*17+u*4)+.012*sin(u*9-v*13); q=max(0,.10-v)/.10; vs.append((-.35+(x if w==0 else math.copysign(.52+.05*w+.012*sin(v*30),u)),-.22+.84*v,z-.35*q*q))
    return obj('quilt',vs,[(a*(n+1)+b,a*(n+1)+b+1,(a+1)*(n+1)+b+1,(a+1)*(n+1)+b) for a in range(m) for b in range(n)],mat('#8a3f36',.95,tex=wood('fabric','#8a3f36')))
def g6(D,talk):
    bedroom(); lamp(.55,1.85,.55,.0+.05); sky('night',.18,'#56659a'); light('AREA',(-1.6,-.6,2.6),(-.3,1.2,.6),'#8fa4e8',30,.9); K=light('SPOT',(2.4,-2.6,1.7),(-.2,1.2,.6),'#ffd9a0',0,.08,18); g=Char('grandpa'); p=paper(0,0,0,0,True,.34); c=camera(44); cm=cam_move(c,(1.15,-1.2,1.75),(.95,-.75,1.75),(-.32,1.25,.72),(-.34,1.4,.76),D)
    def f(t): cm(t); u=ease(t,.2,1.5); K.data.energy=420*u; K.data.spot_size=math.radians(6+26*u); lying(g); tilt(p,(-.35,1.27,.95),(.16,0,0))
    return f
def lying(g):                                         # asleep for good: dressed up, hands folded over the list
    g.pose(x=-.35,y=.40,z=.76,lie=1,t=0,hl=(.13,-.21,.10),hr=(-.13,-.21,.06),head=(-.05,0,.03),eye=0,brow=.1,curve=.45,feet=((.1,-.0,.0),(-.1,.0,.0)))
    for q in(-1,1):
        for k in('th','kn','sn','foot'): g.L[q][k].hide_render=True
def h1(D,talk):
    bedroom(); sky('night',.3,'#6a6a90'); light('AREA',(1.2,-.6,2.2),(-.3,.9,.9),'#ffd9a0',34,.35); light('AREA',(-1.6,.2,2),(-.3,.9,.9),'#8fa4e8',10,.7); g=Char('grandpa'); p=paper(0,0,0,0,True,.50); tilt(p,(-.33,.92,1.02),(.55,0,0)); c=camera(50); n=V((0,-sin(.55),cos(.55))); up=V((0,cos(.55),sin(.55))); o=V((-.33,.92,1.02))
    def at(v,d,x): q=o+up*v+V((x,0,0)); aim(c,q+n*d+V((0,0,0)),q)
    def f(t): lying(g); u=ease(t,.5,D-.35); at(lerp(.10,-.045,u),.62,-.05)
    return f
def h2(D,talk):
    h1(D,talk); c=bpy.context.scene.camera; n=V((0,-sin(.55),cos(.55))); up=V((0,cos(.55),sin(.55))); o=V((-.33,.92,1.02))
    def f(t): u=ease(t,.1,D*.7); q=o+up*lerp(-.045,-.12,u)+V((lerp(-.05,0,u),0,0)); aim(c,q+n*lerp(.62,.92,u),q)
    return f
def h3(D,talk):
    house('pinksnow',extra=True,hour=(5,40)); sky('pinksnow',.25,'#9a6a5a'); sundisc('#ffd9a0',-1.0,9,3); shaft('#ffb870',.14,0,.2,1.2,2.8,3); light('SUN',(.4,-6,2.2),(0,1.4,0),'#ffb070',4,.02); light('AREA',(0,-1.9,1.8),(0,1.5,.5),'#ffa868',120,.9); light('AREA',(1.3,3.7,2.3),(-.3,.6,.8),'#ff9c6a',14,1); stool(-.60,.60); b=board(); tilt(b,(-.60,.60,.315),(0,0,.2)); c=camera(38); cm=cam_move(c,(0,3.5,1.15),(0,4.6,1.3),(-.12,.5,.95),(-.12,.5,1.1),D)
    def f(t): cm(t)
    return f
SHOTS={k:v for k,v in list(globals().items()) if len(k)==2 and k[0] in 'abcdefgh' and k[1].isdigit()}
