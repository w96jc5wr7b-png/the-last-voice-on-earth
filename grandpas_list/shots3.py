"""Shots of The 25th Hour. Streets run along x; the camera stands at -y and looks north, so +x is on the right."""
from shots import *
from PIL import Image,ImageDraw
import random,real
RAINS=[]; HEADS=[]
class Char(lib.Char):
    def __init__(s,*a,**k): super().__init__(*a,**k); HEADS.append(s.head)
BEB=lambda s:ImageFont.truetype(f'{lib.FONTS}/bebas.ttf',s)
def front(w,h,c,seed,lit=.45,shop=None,emit=.9,day=False):
    """painted house front with rows of windows; returns an image"""
    r=random.Random(seed); U=70; W,H=int(w*U),int(h*U); im=Image.new('RGBA',(W,H),c); d=ImageDraw.Draw(im); y0=int(2.9*U) if shop is not None else int(.5*U)
    for yy in range(0,H,9): d.line([(0,yy),(W,yy)],fill=tuple(int(x*.93) for x in ImageColorRGB(c))+(255,))
    nx=max(2,int(w/1.15)); ny=max(1,int((h-(2.9 if shop is not None else .5))/1.35))
    for i in range(nx):
        for j in range(ny):
            x=(i+.5)*W/nx; y=H-y0-(j+.62)*(H-y0)/ny; a,b=.26*U,.40*U; on=r.random()<lit; f=r.choice(['#ffd487','#ffc46a','#ffe3a8','#f7b45c']) if on else r.choice(['#1c2a44','#22304c','#182238'])
            if day: f=r.choice(['#a9c6d8','#bcd4e0','#96b6cb'])
            d.rectangle([x-a-5,y-b-5,x+a+5,y+b+5],fill='#d9cdb8' if day else '#3c3a46'); d.rectangle([x-a,y-b,x+a,y+b],fill=f); d.line([(x,y-b),(x,y+b)],fill='#3c3a46',width=3); d.line([(x-a,y),(x+a,y)],fill='#3c3a46',width=3); d.rectangle([x-a-9,y+b+5,x+a+9,y+b+11],fill='#5a5562' if not day else '#c9bba4')
            if on and r.random()<.4: d.rectangle([x-a,y-b,x-a+9,y+b],fill='#b8604a'); d.rectangle([x+a-9,y-b,x+a,y+b],fill='#b8604a')
    if shop: 
        n,sc=shop; d.rectangle([0,H-2.9*U,W,H-2.25*U],fill=sc); d.text((W/2,H-2.56*U),n,font=BEB(int(.52*U)),fill='#fff3d8',anchor='mm'); d.rectangle([.15*W,H-2.1*U,.62*W,H-.55*U],fill='#ffdf9e' if not day else '#cfe0e6'); d.rectangle([.70*W,H-2.1*U,.90*W,H-.02*U],fill='#4a2f28'); d.rectangle([.735*W,H-1.95*U,.865*W,H-.9*U],fill='#ffd388' if not day else '#cfe0e6')
        for k in range(1,4): d.line([(.15*W+k*.47*W/4,H-2.1*U),(.15*W+k*.47*W/4,H-.55*U)],fill='#3a2a28',width=4)
        for k in range(9): x=.18*W+k*.05*W; d.rounded_rectangle([x,H-(.95+.25*(k%3))*U,x+.035*W,H-.6*U],4,fill=r.choice(['#c9553f','#e0a63f','#4f8f7f','#d98a9a','#7a5a9a']))
    return img(f'fr{seed}{day}',im)
def ImageColorRGB(c): c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in(0,2,4))
def building(x,y,w,h,c,seed,lit=.45,shop=None,day=False,d=4,em=.85):
    g=empty(None,(x,y,0)); m=mat(c,.85); box(w,d,h,m,0,d/2+.02,0,bev=0,parent=g); plane(w,h,mat('#ffffff',.8,tex=front(w,h,c,seed,lit,shop,day=day),uv=True,emit=0 if day else em),0,0,h/2,parent=g); box(w+.2,d+.2,.14,mat('#3a3440' if not day else '#8a6a5a',.8),0,d/2,h,parent=g)
    if seed%3==0: obj('rf',[(-w/2-.1,-.1,h+.14),(w/2+.1,-.1,h+.14),(w/2+.1,d,h+.14),(-w/2-.1,d,h+.14),(-w/2-.1,d/2,h+1.5),(w/2+.1,d/2,h+1.5)],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4)],mat('#4a2f38' if not day else '#a2573f',.8),smooth=False,parent=g)
    if shop is not None:                               # striped awning
        aw=img(f'aw{seed}',Image.fromarray(np.uint8([[ImageColorRGB(shop[1])+(255,) if (i//32)%2 else (245,236,216,255) for i in range(512)]]*8))); plane(w*.94,.95,mat('#ffffff',.8,tex=aw,uv=True),0,-.40,2.28,(1.0,0,0),g)
    return g
def lamppost(x,y,e=60,h=3.1):
    real.model('street_lamp_01',x,y,0,.4,h=h+.42); z=h-.08
    if not e: return None
    ball(.06,mat('#ffd890',.4,emit=16),x,y,z,n=14); plane(1.3,1.3,glowmat('#ffc870',.55),x,y-.16,z); return light('POINT',(x,y-.05,z),(0,0,0),'#ffc478',e,.12)
def loft(st,m,parent,n=36):
    """smooth body from cross-sections: (x, low, high, half width, squareness)"""
    vs=[];fs=[]
    for x,a,b,w,q in st:
        for k in range(n): t=2*pi*k/n; c,z=cos(t),sin(t); vs.append((x,math.copysign(abs(c)**q,c)*w,(a+b)/2+math.copysign(abs(z)**q,z)*(b-a)/2))
    for i in range(len(st)-1):
        for k in range(n): fs.append((i*n+k,(i+1)*n+k,(i+1)*n+(k+1)%n,i*n+(k+1)%n))
    fs+=[tuple(reversed(range(n))),tuple((len(st)-1)*n+k for k in range(n))]; o=obj('car',vs,fs,m,parent=parent); k=o.modifiers.new('s','SUBSURF'); k.levels=k.render_levels=1; return o
def car(x,y,c,yaw=0,on=True):                          # a rounded little town car: lacquer, chrome, glass
    g=empty(None,(x,y,0)); g.rotation_euler=(0,0,yaw); b=mat(c,.18); p=b.node_tree.nodes['Principled BSDF']; p.inputs['Coat Weight'].default_value=1; p.inputs['Coat Roughness'].default_value=.04; k=mat('#101114',.75); ch=mat('#d5d8de',.12,metal=1); gl=mat('#0c1420',.03)
    loft([(-1.42,.42,.62,.40,.7),(-1.36,.32,.76,.58,.55),(-1.1,.25,.86,.66,.5),(-.5,.23,.88,.68,.45),(.4,.23,.88,.68,.45),(.95,.25,.84,.66,.5),(1.28,.30,.76,.58,.55),(1.40,.38,.64,.42,.7)],b,g)
    loft([(-1.02,.80,.86,.46,.6),(-.72,.78,1.22,.54,.5),(-.30,.78,1.38,.555,.45),(.20,.78,1.36,.55,.45),(.52,.78,1.14,.54,.5),(.74,.80,.86,.48,.6)],gl,g); loft([(-.74,1.18,1.25,.46,.6),(-.45,1.30,1.40,.50,.5),(-.05,1.32,1.425,.50,.5),(.30,1.27,1.37,.48,.6)],b,g)
    for q in(-1,1):
        for a,ln in((-.78,-.20),(-.10,.0),(.47,.30)): o=box(.05,.03,.60,b,a,q*.535,.80,rot=(q*.07,ln,0),parent=g,bev=.01)
        box(2.2,.012,.018,ch,-.05,q*.692,.62,parent=g,bev=.004); box(.14,.02,.022,ch,-.32,q*.695,.72,parent=g,bev=.006); box(.05,.10,.07,b,.52,q*.66,.90,parent=g,bev=.02)
        for a in(-.86,.86): cyl(.315,.17,k,a,q*.60+.085,.31,rot=(pi/2,0,0),parent=g,n=36); cyl(.20,.18,ch,a,q*.60+.09,.31,rot=(pi/2,0,0),parent=g,n=30); cyl(.165,.186,mat('#3a3c42',.4,metal=.8),a,q*.60+.093,.31,rot=(pi/2,0,0),parent=g,n=30); cyl(.06,.196,ch,a,q*.60+.098,.31,rot=(pi/2,0,0),parent=g,n=20)
        cyl(.115,.05,ch,1.30,q*.40,.60,rot=(0,pi/2,0),parent=g,n=28); ball(.095,mat('#fff2c4',.1,emit=9 if on else .5),1.345,q*.40,.60,(.35,1,1),g,18); ball(.05,mat('#e02a1c',.15,emit=3 if on else .3),-1.36,q*.44,.60,(.4,1,1.3),g,14)
    for a in(1.40,-1.42): box(.07,1.16,.09,ch,a,0,.34,parent=g,bev=.03)
    [box(.02,.46-.06*i,.018,ch,1.40,0,.47+.045*i,parent=g,bev=.004) for i in range(4)]; box(.012,.30,.09,mat('#f0ede2',.4),1.435,0,.36,parent=g,bev=.004)
    if on: plane(.7,.7,glowmat('#ffe6b0',.22),1.42,-.7,.60,parent=g)
    return g
def tower(x,y,h=9,time=(12,0),day=False):
    w=mat('#a08a7c' if not day else '#b89a80',.8,tex=wood('stone'+str(day),'#a89080' if not day else '#b59a80',3,.1,.15,gap=.7,seed=61),scale=.5); box(2.2,2.2,h,w,x,y,0,bev=.03); box(2.6,2.6,.25,w,x,y,h); box(2.5,2.5,.2,w,x,y,h-3.0); obj('sp',[(x-1.3,y-1.3,h+.25),(x+1.3,y-1.3,h+.25),(x+1.3,y+1.3,h+.25),(x-1.3,y+1.3,h+.25),(x,y,h+3.6)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('#38505a' if not day else '#4f7a7a',.6),smooth=False)
    cyl(.95,.08,mat('#2c2226',.5),x,y-1.08,h-1.4,rot=(pi/2,0,0),n=48); im=Image.open(real.fetch('tex','painted_plaster_wall')['diff']).convert('RGB').resize((700,700)); im=Image.fromarray((np.asarray(im,np.float32)/178*np.float32([255,234,188])).clip(0,255).astype('uint8')).convert('RGBA'); d=ImageDraw.Draw(im)
    for i in range(12): a=i*pi/6; d.text((350+280*sin(a),350-280*cos(a)),['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI'][i],font=BEB(74),fill='#2a1b14',anchor='mm')
    cyl(.86,.02,mat('#ffffff',.6,emit=1.5 if not day else 0,tex=img('tw',im),uv=False,scale=1) if 0 else mat('#ffedc0',.6,emit=1.3 if not day else .1),x,y-1.165,h-1.4,rot=(pi/2,0,0),n=48); plane(1.22,1.22,mat('#ffffff',.6,emit=1.5 if not day else 0,tex=img('tw2',im),uv=True),x,y-1.19,h-1.4)
    H=[]
    for ln,wd in((.42,.07),(.62,.045)): g=empty(None,(x,y-1.21,h-1.4)); box(wd,.02,ln,mat('#1c1210',.5),0,0,-.04,parent=g,bev=.004); H.append(g)
    def hands(hh,mm): H[0].rotation_euler=(0,(hh%12+mm/60)*pi/6,0); H[1].rotation_euler=(0,mm*pi/30,0)
    hands(*time); return hands
def ground(day=False,wet=.62,lines=0,deep=9.5):
    t=real.TEX['roadday' if day else 'road']; o=box(26,deep,.1,pbr(t[0],t[1],wet=0 if day else wet),0,deep/2-4,-.1,bev=0); return o
def streak():                                           # falling water; a drop right in front of the lens fades out
    m=bpy.data.materials.new('streak'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*rgb('#bcd6ff'),1); e.inputs[1].default_value=.75; t=n.new('ShaderNodeBsdfTransparent'); lp=n.new('ShaderNodeLightPath'); k=n.new('ShaderNodeMath'); k.operation='GREATER_THAN'; k.inputs[1].default_value=1.6; x=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); l.new(lp.outputs['Ray Length'],k.inputs[0]); l.new(k.outputs[0],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0]); return m
class Rain:
    """streaks that fall; the same drops hang in the air as beads when the world has stopped"""
    def __init__(s,n=420,x=6,y0=-3.5,y1=6,h=6,seed=3,big=1.):
        r=random.Random(seed); s.P=[(r.uniform(-x,x),r.uniform(y0,y1),r.uniform(0,h)) for _ in range(n)]; s.h=h; s.big=big; vs=[];fs=[]; s.b=None; RAINS.append(s)
        for X,Y,Z in s.P:
            for dz in(0,h): b=len(vs); q=.0045*(1+.12*abs(Y+3)); vs+=[(X-q,Y,Z+dz),(X+q,Y,Z+dz),(X,Y,Z+dz+.30)]; fs.append((b,b+1,b+2))
        s.a=obj('rain',vs,fs,streak(),smooth=False); s.m=mat('#cfe2ff',.05,emit=.65)
    def beads(s,views):
        """keep only drops that are not against the lens or in front of a face; views = [(camera, [heads])]"""
        vb=[];fb=[]; ring=((-1,0),(-.75,.62),(-.15,1),(.55,.66),(1.15,.26),(1.8,0)); N=8
        for p in s.P:
            v=V(p); ok=True
            for c,hs in views:
                if (v-c).length<1.7: ok=False
                for h in hs:
                    d=h-c; u=(v-c).dot(d)/d.length_squared
                    if 0<u<1 and ((v-c)-d*u).length<.40*u+.03: ok=False
            if not ok: continue
            q=s.big*.018*(1+.06*abs(p[1]+3)); b=len(vb)
            for z,w in ring: vb+=[(p[0]+q*w*cos(2*pi*k/N),p[1]+q*w*sin(2*pi*k/N),p[2]+q*z) for k in range(N)]
            fb+=[(b+a*N+k,b+a*N+(k+1)%N,b+(a+1)*N+(k+1)%N,b+(a+1)*N+k) for a in range(len(ring)-1) for k in range(N)]
        s.b=obj('beads',vb,fb,s.m,smooth=True)
    def at(s,t,stop=None):
        on=stop is None or t<stop; s.a.hide_render=not on; s.a.location=(0,0,-((t*7.5)%s.h))
        if s.b: s.b.hide_render=on
def moon(): fullmoon(-10.5,58,27.5,4.4)
def nsky(a=.30): sky('night',a,'#5068b0')
SHOPS=[('BAKERY','#b5483a'),('BOOKS','#3f7a6a'),('FLOWERS','#8a4f8a'),('CAFE','#c9812f')]
def town(day=False,time=(11,58),wet=.16,lit=.45,tw=True,lamps=True,turn=None):
    """a real photographed square stands around our own cobbles, lamps, benches and clock tower"""
    ground(day); hd=tower(-.35,9,9.2,time,day) if tw else None
    if day: panorama('noonsq',.75,'#e8eef4',turn=20); light('SUN',(-5,-7,9),(0,0,0),'#fff0d2',3.4,.03); return hd
    mg=time[0]==12; panorama('town',.30,'#7a5fb8' if mg else '#5068b0',turn=-62 if turn is None else turn,magic=1. if mg else 0)
    if mg: fullmoon(9.2,58,31,4.4)
    if lamps: [lamppost(x,4.3,70) for x in(-3.3,2.7)]
    B=lambda n:n; real.model('painted_wooden_bench',-2.5,4.7,0,0,s=1.); real.model('fire_hydrant',2.05,3.6,0,0,s=.75,only='fire_hydrant_a' if 0 else ''); real.model('metal_trash_can',3.7,4.6,0,.2,s=.85); real.model('standing_chalkboard_01',-4.1,4.2,0,.35,s=.8); real.model('potted_plant_01',-1.75,4.8,0,h=1.2); real.model('water_manhole_cover',-.95,.15,-.058,.4)
    return hd
def stars3(n=130):
    r=random.Random(2); vs=[];fs=[]
    for i in range(n): x,z,q=r.uniform(-45,45),r.uniform(10,60),r.uniform(.05,.12); b=len(vs); vs+=[(x-q,62,z),(x,62,z-q),(x+q,62,z),(x,62,z+q)]; fs.append((b,b+1,b+2,b+3))
    obj('stars',vs,fs,mat('#dfe8ff',1,emit=1.1),smooth=False)
def watch(c): g=empty(); box(.075,.02,.055,mat('#15161c',.4),0,0,-.027,bev=.008,parent=g); box(.06,.004,.04,mat('#7ff0e0',.3,emit=2.5),0,-.012,-.020,bev=0,parent=g); c.L[1]['lo'].children or 0; g.parent=c.L[1]['hand']; g.location=(0,-.03,.06); return g
def umbrella(c,col,side=-1):
    g=empty(); cyl(.009,.95,mat('#2a2a30',.4),0,0,-.10,parent=g); n=16; vs=[(0,0,.95)]; fs=[]
    for j in(1,2,3):
        for i in range(n): a=2*pi*i/n; q=j/3; vs.append((.62*sin(q*1.35)*cos(a),.62*sin(q*1.35)*sin(a),.95-.30*(1-cos(q*1.35))*1.1-(.02 if i%2 and j==3 else 0)))
    for i in range(n):
        fs.append((0,1+i,1+(i+1)%n)); [fs.append((1+(j-1)*n+i,1+j*n+i,1+j*n+(i+1)%n,1+(j-1)*n+(i+1)%n)) for j in(1,2)]
    obj('umb',vs,fs,mat(col,.6),smooth=False,parent=g); return g
FOLK=[('guest',dict(top=('button','#8a4a3a','#f0e2c8','#5a2f26'),sleeve='#8a4a3a',seed=51)),('mark',dict(top=('coat','#4a5a72','#f0e8da','#2f3b4c'),sleeve='#4a5a72',seed=52)),('carol',dict(top=('coat','#8a6a9a','#f0e2f0','#5f466c'),sleeve='#8a6a9a',skirt='#5f466c',seed=53)),('diane',dict(top=('button','#b58a3f','#fff0d0','#7a5a24'),sleeve='#b58a3f',seed=54)),('pete',dict(top=('jacket','#7a3a3a','#f0e2c8','#4f2424'),sleeve='#7a3a3a',shades=0,seed=55))]
def folk(L):
    C=[]
    for n,(i,x,y,yaw,v,u) in enumerate(L):
        k,o=FOLK[i]; c=Char(k,**o); U=umbrella(c,u) if u else None; C.append((c,x,y,yaw,v,U,n))
    def f(t):
        for c,x,y,yaw,v,U,n in C:
            ph=t*6.2*(v>0)+n*1.7; X,Y=x+sin(yaw)*v*t,y-cos(yaw)*v*t; s=.17*(v>0); c.pose(x=X,y=Y,yaw=yaw,t=t+n,z=.015*abs(sin(ph))*(v>0),hl=(.25,-.03-.08*sin(ph)*(v>0),0),hr=(-.10,-.24,.34) if U else (-.25,-.03+.08*sin(ph)*(v>0),0),feet=((.1,-s*sin(ph),.055+.07*max(0,cos(ph))*(v>0)),(-.1,s*sin(ph),.055+.07*max(0,-cos(ph))*(v>0))),head=(.02,.1*sin(n*2.),0),curve=.4)
            if U: h=c.L[-1]['hand'].matrix_world.translation; U.location=h; U.rotation_euler=(.05,.06,0)
    return f
def keyfill(x=0,y=0,k=130,c='#ffd9ac',f='#8fb0ff'): light('AREA',(x-2.0,y-2.8,2.7),(x,y,1.1),c,k,1.0); light('AREA',(x+2.4,y-1.2,2.3),(x,y,1.1),f,k*.45,.9)
def walk(c,t,x,y,yaw,v,**k):
    ph=t*6.2*(v/ .75 if v else 0); c.pose(**dict(dict(x=x+sin(yaw)*v*t,y=y-cos(yaw)*v*t,yaw=yaw,t=t,z=.015*abs(sin(ph)),hl=(.25,-.03-.10*sin(ph),0),hr=(-.25,-.03+.10*sin(ph),0),feet=((.1,-.18*sin(ph),.055+.07*max(0,cos(ph))),(-.1,.18*sin(ph),.055+.07*max(0,-cos(ph))))),**k))
CROWD=[(0,-1.75,2.2,.9,.5,'#c9553f'),(1,1.55,2.9,-1.2,.55,'#3f6f8f'),(2,2.5,1.8,-1.4,.45,None),(3,-.75,3.6,.2,.4,'#e0a63f'),(4,-3.0,3.2,1.3,.5,None)]
# ================================================================== the hour
def a1(D,talk):
    town(time=(11,58)); keyfill(0,2,110); g=folk(CROWD); K=car(-4.5,.2,'#b5483a'); R=Rain(520); c=camera(30); cm=cam_move(c,(.6,-6.2,1.5),(.3,-5.0,1.6),(0,4,3.4),(0,4,2.7),D,.01)
    def f(t): cm(t); g(t); K.location.x=-6.5+3.2*t; R.at(t)
    return f
def a2(D,talk):
    town(); keyfill(0,1,120); g=folk(CROWD); T=Char('theo'); watch(T); R=Rain(420); c=camera(42); cm=cam_move(c,(-.5,-2.6,1.25),(-.35,-2.9,1.25),(0,1,1.15),(0,.7,1.18),D)
    def f(t): cm(t); g(t); R.at(t); u=ease(t,.5,1.0); walk(T,t,0,1.2,0,.45,head=(.04,.1,.04),curve=.4+.6*u,bh=.5*u,px=.3)
    return f
def a3(D,talk):
    hd=town(time=(11,59)); R=Rain(300,y0=0,y1=7,h=11); c=camera(46); cm=cam_move(c,(.6,-1.5,2.2),(.4,.2,3.4),(-.35,8,7.3),(-.35,8,7.75),D); light('AREA',(-3,2,9),(-.35,8,8),'#ffd9a0',260,1.5)
    def f(t): cm(t); hd(11 if t<D-.45 else 12,59+.9*ease(t,0,D-.5) if t<D-.45 else 0); R.at(t)
    return f
def a4(D,talk):
    town(time=(12,0)); keyfill(0,1.6,120); g=folk(CROWD); K=car(-4.5,.0,'#b5483a'); R=Rain(520,big=1.2); T=Char('theo'); watch(T); c=camera(36); cm=cam_move(c,(1.3,-4.2,1.3),(.7,-3.9,1.3),(0,1.5,1.5),(0,1.5,1.45),D); ST=.62
    def f(t): cm(t); s=min(t,ST); g(s); K.location.x=-3.6+3.0*s; R.at(t,ST); T.pose(x=.35,y=.75,yaw=.15,t=t,head=(.10*ease(t,.8,1.3),.5*sin(ease(t,1.0,D)*pi*1.6),0),curve=.7,bh=.4)
    return f
def a5(D,talk):
    town(time=(12,0)); keyfill(0,1.4,120); g=folk([(2,-.55,1.5,.5,0,'#e0a63f'),(0,1.0,2.6,-.5,.5,'#c9553f'),(1,-1.6,3.0,.6,.5,None)]); R=Rain(420,big=1.35); K=car(3.2,.9,'#3f7a6a',pi); r=random.Random(4); w=mat('#dfe3ea',.7)
    for i in range(5):                                # pigeons caught in mid air
        q=empty(None,((-.9,.55,1.0,.1,1.6)[i],1.9+.3*i,(2.25,2.05,2.5,2.65,2.2)[i])); ball(.07,mat('#8f98a8',.7),0,0,0,(1.7,.8,.8),q,14); ball(.042,mat('#6a7a96',.6),.12,0,.06,parent=q,n=12); [plane(.10,.22,w,0,s*.13,.04,(s*.6,0,0),q) for s in(-1,1)]; q.rotation_euler=(0,-.3,r.uniform(-.8,.8))
    c=camera(42); cm=cam_move(c,(-1.2,-2.2,1.05),(.9,-2.0,1.25),(-.35,1.5,1.2),(.45,1.4,1.4),D)
    def f(t): cm(t); g(.35); R.at(1,0)
    return f
def a6(D,talk):
    town(time=(12,0)); keyfill(0,.6,130); g=folk(CROWD); R=Rain(420,big=1.3); T=Char('theo'); watch(T); d=ball(.035,mat('#d8e8ff',.02,emit=.9),0,0,0,(1,1,1.3),n=16); c=camera(48); cm=cam_move(c,(.35,-2.3,1.3),(.25,-1.9,1.3),(0,.6,1.24),(0,.6,1.27),D); focus(c,2.8,2.6)
    def f(t): cm(t); g(.5); R.at(1,0); u=ease(t,.3,.9); k=ease(t,1.1,1.25); T.pose(y=.6,t=t,hl=V((.25,-.03,0)).lerp(V((.16,-.36,.50)),u),head=(.03,-.05,.05),px=.25,py=.15,curve=.5+.5*k,bh=.5); d.location=(.17+.05*k,.6-.45-.02*k,1.18+.03*sin(t*9)*max(0,k-(t-1.2)*.8))
    return f
# ================================================================== eight years old
KID=dict(h=.60,R=.285,seed=41,scarf=None,top=('button','#8fbfe6','#fff4dc','#5f8fc0'),sleeve='#8fbfe6',legs='#8fbfe6',shoe='#d8473c')
def b1(D,talk):
    town(time=(12,0)); keyfill(0,.8,130); g=folk(CROWD); R=Rain(420,big=1.3); T=Char('theo',**KID); c=camera(42); cm=cam_move(c,(-.3,-2.3,.8),(-.2,-2.0,.85),(0,.8,.95),(0,.8,.95),D)
    def f(t): cm(t); g(.5); R.at(1,0); T.pose(y=.8,t=t,head=(.12,.8*sin(t*2.4),0),bh=.9,mouth=.35*ease(t,.4,.8),curve=.6,eye=1.15,hl=(.2,-.18,.16),hr=(-.2,-.18,.16))
    return f
def b2(D,talk):
    town(time=(12,3)); keyfill(0,1,130); g=folk(CROWD); R=Rain(420,big=1.3); T=Char('theo',**KID); K=car(2.8,2.4,'#b5483a',pi); c=camera(38); cm=cam_move(c,(0,-3.0,.9),(0,-3.2,.95),(0,1,1.0),(0,1,.95),D)
    def f(t): cm(t); g(.5); R.at(1,0); j=abs(sin(t*6)); ph=t*12; T.pose(x=.35*sin(t*3),y=1.4-.55*t,z=.10*j,yaw=.4*sin(t*3),t=t,hl=(.40,-.02,.42),hr=(-.40,-.02,.42),side=.10*sin(t*6),head=(.12,0,.08*sin(t*6)),mouth=.7,curve=1,bh=.8,squint=.3,feet=((.08,-.14*sin(ph),.055+.05*max(0,cos(ph))),(-.08,.14*sin(ph),.055+.05*max(0,-cos(ph)))))
    return f
def roof(day=False,turn=-90):                            # a flat roof above the square
    box(10,5,.3,pbr('cobblestone_pavement',2.6,wet=.35),0,1.6,-.3,bev=0); m=mat('#7a5a4a',.9,tex=wood('brick2','#7a5a4a')); box(10,.24,.36,m,0,4.0,0,bev=0); box(10.1,.34,.07,pbr('concrete_floor_worn_001',1.2),0,4.0,.36,bev=.015)
    real.model('exterior_aircon_unit',-2.6,3.4,0,.15,s=1.); box(.7,.6,1.5,m,2.7,3.3,0,bev=0); cyl(.12,.35,mat('#a4532f',.8),2.55,3.3,1.5); cyl(.12,.35,mat('#a4532f',.8),2.88,3.3,1.5); real.model('planter_box_01',-1.05,3.6,0,0,s=.9); real.model('potted_plant_02',-1.25,3.6,.2,h=.62); real.model('potted_plant_04',-.8,3.6,.3,s=1.4)
    panorama('town',.30,'#7a5fb8',turn=turn,magic=1.); moon()
def b3(D,talk):
    roof(); keyfill(0,1,110); R=Rain(300,big=1.2); T=Char('theo',**KID); c=camera(34); cm=cam_move(c,(1.0,-2.7,.9),(.6,-3.2,1.0),(0,1,1.15),(0,1,1.25),D)
    def f(t): cm(t); R.at(1,0); u=ease(t,.2,.7); T.pose(y=1.0,yaw=pi-.5+.5*u,t=t,hl=(.22,-.02,.05+.02),hr=(-.22,-.02,.07),head=(.15,-.3*sin(t*1.5),0),curve=.6)
    return f
def bakery(day=False):
    room('#d8b48a','#6a4430',seed=31); world('#2a1a18','#2a1a18',.4,'#ffd2a8'); box(5,.02,3,mat('#c98a6a',.8,tex=wood('brick3','#c98a6a')),0,1.235,0,bev=0); D3=DARK(); [box(2.8,.36,.05,D3,0,1.05,z) for z in(1.42,1.95)]; [box(.05,.34,1.2,D3,x,1.05,1.0) for x in(-1.35,1.35)]
    r=random.Random(6)
    for z in(1.47,2.0):
        for i in range(8):
            x=-1.15+i*.33; k=(i+int(z*3))%4
            if k<2: [real.model('croissant',x+a,1.0+b,z+c,r.uniform(-.6,.6),s=1.05) for a,b,c in((-.03,0,0),(.04,-.06,0),(0,-.03,.05))]
            elif k==2: real.model('carrot_cake',x,1.0,z,s=1.)
            else: real.model('strawberry_chocolate_cake',x,1.0,z,s=.95)
    real.model('wicker_basket_01',-.62,-.12,.93,.2,s=.8); [real.model('croissant',-.62+a,-.12+b,.97+c,q,s=.9) for a,b,c,q in((-.08,0,0,.4),(.06,.03,0,1.4),(0,-.05,.05,2.4),(.03,.05,.05,.1))]
def cake(x,y,z,s=1.): cyl(.25*s,.02,mat('#f4f0e8',.2),x,y,z,n=40); real.model('strawberry_chocolate_cake',x,y,z+.02,s=2.05*s)
def b4(D,talk):
    bakery(); T=Char('theo',**KID); cake(.05,-.15,.93,.82); box(1.5,.5,.06,mat('#f3e6cf',.35),0,-.15,.87); box(1.4,.45,.87,mat('#a8623a',.5,tex=wood('ctr','#a8623a',6,.1,.25,seed=33),scale=.8),0,-.15,0); light('AREA',(-1.6,-2,2.4),(0,.1,1.1),'#ffd9a8',90,.8); light('AREA',(1.6,-1,2.3),(0,.1,1.1),'#ff9fa8',30,.7); fk=empty(); cyl(.008,.16,mat('#d8d8e0',.2,metal=.9),0,0,0,parent=fk); T.hold('f',fk,-1); tilt(fk,(0,-.03,0),(.6,0,0)); c=camera(44); cm=cam_move(c,(.25,-2.3,1.5),(.18,-2.05,1.48),(0,.1,1.28),(0,.1,1.28),D)
    def f(t): cm(t); m=.5+.5*sin(t*8); T.pose(y=.22,z=.28,t=t,hl=(.16,-.18,.20),hr=(-.26,-.26,.30+.20*m),head=(.02,0,.05*sin(t*4)),mouth=.45*(1-m),curve=1,squint=.6,bh=.4,blush=.9)
    return f
MAYOR=dict(top=('suit','#2b3350','#f4ecdc','#171d30'),sleeve='#2b3350',legs='#2b3350',shoe='#1b1b1f',bow='#8a2f3a',seed=61,hair=('ring','#8a6a50'),skin='#e8b492',R=.32)
def mustache(c,R=.32):
    m=mat('#1a1414',.7); 
    for q in(-1,1): strands([([sph(q*(.03+.42*u),-.27-.16*sin(pi*.75*u)+.24*u*u,R*1.02) for u in[j/9 for j in range(10)]],1)],m,c.head,w=.022,flat=.5)
def hat(c,R=.32): b=mat('#1c1f2c',.5); cyl(.30,.025,b,0,.02,R*.78,parent=c.head,n=36); cyl(.20,.30,b,0,.02,R*.80,parent=c.head,n=36); cyl(.205,.06,mat('#8a2f3a',.6),0,.02,R*.84,parent=c.head,n=36)
def b5(D,talk):
    town(time=(12,30)); keyfill(0,1,130); R=Rain(340,big=1.2); M1=Char('mark',**MAYOR); hat(M1); mustache(M1); T=Char('theo',**KID); st=stool(-.50,.72); st.scale=(1.5,1.5,1.9); p=cyl(.012,.16,mat('#1a1414',.4),n=10); T.hold('p',p,1); tilt(p,(0,-.04,-.05),(.9,0,0)); c=camera(42); cm=cam_move(c,(-.1,-2.2,1.35),(-.05,-1.9,1.38),(-.05,1,1.30),(-.03,1,1.32),D)
    def f(t): cm(t); R.at(1,0); M1.pose(x=.18,y=1.05,t=.5,hl=(.25,-.04,0),hr=(-.10,-.24,.24),curve=.1,brow=-.2,eye=1); T.pose(x=-.50,y=.74,z=.56,yaw=1.0,t=t,hl=(-.02+.03*sin(t*9),-.34,.33+.02*cos(t*9)),hr=(-.16,-.10,.10),head=(.02,.05,.05*sin(t*5)),curve=1,squint=.4,mouth=.12,bh=.3)
    return f
def b6(D,talk):
    town(True,(10,15)); M1=Char('mark',**MAYOR); hat(M1); mustache(M1); g=folk([(2,-.95,2.1,.5,0,None),(0,1.05,2.2,-.5,0,None)]); light('AREA',(-1.8,-2.6,2.6),(0,1,1.2),'#fff2dc',70,1); c=camera(44); cm=cam_move(c,(.1,-2.3,1.3),(.05,-2.0,1.32),(0,1,1.32),(0,1,1.34),D)
    def f(t): cm(t); g(t); M1.pose(y=.9,t=t,hl=(.40,-.12,.42+.05*sin(t*7)),hr=(-.30,-.20,.30),head=(.05,.25*sin(t*3),0),mouth=.3+.3*abs(sin(t*9)),curve=.4,brow=-.2,bh=.3)
    return f
# ================================================================== alone on the bridge
def bridge():
    box(14,3.4,.2,pbr('cobblestone_floor_08',2.6,wet=.5),0,.35,-.2,bev=0); m=mat('#20242c',.45,metal=.6); [box(.035,.035,.95,m,-6+i*.15,1.75,0,bev=.004) for i in range(80)]; [cyl(.05,1.12,m,-6+i*1.8,1.75,0) for i in range(8)]; [ball(.075,m,-6+i*1.8,1.75,1.15,n=16) for i in range(8)]; box(14,.08,.06,m,0,1.75,.95); box(14,.05,.04,m,0,1.75,.12)
    panorama('quay',.25,'#5068b0',turn=-65,magic=1.); moon(); lamppost(-2.0,1.45,80)
def c1(D,talk):
    bridge(); light('AREA',(-1.5,-2.5,2.6),(0,1.3,1.1),'#8fb0ff',70,1); R=Rain(300,big=1.2); T=Char('theo'); c=camera(36); cm=cam_move(c,(.7,-3.0,1.35),(.55,-2.6,1.4),(0,1.6,1.4),(0,1.6,1.4),D)
    def f(t): cm(t); R.at(1,0); T.pose(x=.1,y=1.32,yaw=pi,t=t,hl=(.22,-.33,.42),hr=(-.22,-.33,.42),lean=.06,head=(-.05,.15*sin(t*.8),0))
    return f
def c2(D,talk):
    bridge(); light('AREA',(-2,.0,2.2),(0,1.3,1.2),'#ffca8a',55,.7); light('AREA',(2,.6,2.2),(0,1.3,1.2),'#8fb0ff',45,.8); R=Rain(300,big=1.2); T=Char('theo'); c=camera(50); cm=cam_move(c,(-1.75,.35,1.35),(-1.55,.45,1.33),(.05,1.35,1.24),(.05,1.35,1.24),D); focus(c,2.6,1.9)
    def f(t): cm(t); R.at(1,0); s=ease(t,1.2,2.2); T.pose(x=.1,y=1.25,yaw=-1.15,t=t,hl=(.20,-.12,.10),hr=(-.28,.06,.40),head=(-.02-.2*s,-.15,0),brow=.6+.3*s,curve=-.1-.3*s,eye=.9-.25*s,py=.5*s)
    return f
# ================================================================== the corner store
def carton(x,y,z,k):                                   # printed grocery boxes with invented labels
    L=[('CRISPY O','#d8452e','#ffe08a'),('MORNING OATS','#2f6fa8','#f6e8c8'),('LEMON TEA','#e8b92e','#3a6a3a'),('RICE PUFFS','#3f8f5a','#fff3d0'),('COCOA POPS' if 0 else 'COCOA STARS','#6a3a22','#ffc45a'),('BUTTER BITES','#c8742a','#fff0cc')]; t,a,b=L[k%6]; im=Image.new('RGBA',(300,440),a); d=ImageDraw.Draw(im); d.ellipse((30,190,270,430),fill=b); r=random.Random(k); [d.ellipse((p,q,p+34,q+34),outline=a,width=9) for p,q in((r.randint(70,190),r.randint(230,350)) for _ in range(14))]; w=t.split(' '); [d.text((150,62+i*78),v,font=BEB(84),fill=b,anchor='mm') for i,v in enumerate(w)]; d.rectangle((0,0,299,12),fill=b)
    c=mat(a,.45); box(.19,.07,.27,c,x,y,z,bev=.004); plane(.186,.266,mat('#ffffff',.4,tex=img('ct%d'%(k%6),im),uv=True),x,y-.0365,z+.135)
def store(lit=1.):
    """front of the night store, glass wide open; inside are stocked shelves and a counter"""
    ground(False); W=mat('#2f5a5a',.7,tex=wood('sw','#2f6a68')); w2=pbr('long_white_tiles',1.8); box(6.2,.12,3.1,w2,0,5.6,0,bev=0); [box(.12,2.6,3.1,w2,s*3.05,4.3,0,bev=0) for s in(-1,1)]; box(6.2,2.7,.1,mat('#d8dcd6',.8),0,4.3,3.0,bev=0); box(6.4,.35,.75,W,0,2.95,2.55,bev=.02); im=Image.new('RGBA',(1400,190),'#b8392f'); d=ImageDraw.Draw(im); d.text((700,100),'NIGHT OWL  24H',font=BEB(170),fill='#fff3d8',anchor='mm'); plane(4.4,.6,mat('#ffffff',.5,emit=.85,tex=img('sg',im),uv=True),0,2.765,2.93); [box(4.5,.04,.04,mat('#d5b060',.25,metal=1),0,2.76,z) for z in(2.60,3.24)]
    box(6.2,2.7,.04,pbr('floor_tiles_06',1.8,wet=.4),0,4.3,.0,bev=0); [box(.09,.09,2.6,W,x,3.0,0) for x in(-3,-1.05,1.05,3)]; r=random.Random(7); st=mat('#4a4f58',.4,metal=.7)
    for z0 in(.30,.85,1.40,1.95): box(5.8,.36,.03,st,0,5.33,z0)
    [box(.04,.04,2.4,st,x,5.16,0) for x in(-2.9,-1.45,0,1.45,2.9)]
    P=[('#',.20,1.),('#',.20,1.),('#',.20,1.),('russian_food_cans_01',.16,1.9),('long_life_food',.52,1.),('bleach_bottle',.10,1.2),('all_purpose_cleaner',.17,1.05),('long_life_food',.52,1.),('multi_cleaner_bottle',.10,1.25),('russian_food_cans_01',.16,1.9),('CheeseBox_01',.26,1.),('wine_bottles_01',.66,.95)]
    for z0 in(.33,.88,1.43,1.98):
        x=-2.82
        while x<2.7:
            n,wd,sc=P[r.randrange(len(P))]; k=1 if wd>.4 else r.choice((2,3))
            for _ in range(k):
                if n=='#': x+wd<2.85 and carton(x+wd/2,5.25,z0,int((x+3)*2.3+z0*7))
                elif x+wd*sc<2.85: real.model(n,x+wd*sc/2,5.25,z0,r.uniform(-.08,.08),s=sc)
                x+=wd*sc+.015
            x+=.03
    box(1.7,.7,.95,W,2.0,4.1,0); box(1.75,.75,.05,pbr('wood_table_worn',1.),2.0,4.1,.95); real.model('CashRegister_01',2.45,4.15,1.0,-.2,s=.62); real.model('bananas',1.45,3.95,1.0,.3,s=.6); real.model('plastic_crate_01',-2.5,3.2,.04,.2,s=1.); [real.model('food_apple_01',-2.5+r.uniform(-.1,.1),3.2+r.uniform(-.14,.14),.20+r.uniform(0,.06),i,s=1.1) for i in range(14)]; real.model('wooden_crate_01',-1.9,3.2,.04,0,s=.7) if 0 else None
    [box(1.6,.12,.05,mat('#f4fff8',.5,emit=9),x,4.2,2.92) for x in(-1.6,1.6)]
    light('AREA',(0,4.1,2.85),(0,4.1,0),'#e8fff0',120*lit,2.4); light('AREA',(0,3.2,2.4),(0,1,.4),'#ffe9c0',60*lit,1.6); panorama('town',.24,'#7a5fb8',turn=100,magic=1.)
    for s in(-1,1): box(3.4,3,5.2,mat('#7a5a4a',.9,tex=wood('brick2','#7a5a4a')),s*4.86,4.45,0,bev=0)
    box(6.4,3,2.0,mat('#7a5a4a',.9,tex=wood('brick2','#7a5a4a')),0,4.5,3.3,bev=0)
SHELF=[('guest',dict(top=('button','#c9463a','#fff0d8','#8a2f26'),sleeve='#c9463a',seed=71))]
def clerk(): n,k=SHELF[0]; c=Char(n,**k); c.pose(x=2.0,y=4.75,t=.4,eye=.95,curve=.3,hl=(.16,-.24,.36),hr=(-.16,-.24,.36)); return c
def snack(c,side): o=box(.16,.06,.21,mat('#e8b23a',.35),0,0,-.1,bev=.02); c.hold('s'+str(side),o,side); tilt(o,(0,-.05,-.08),(0,0,.1)); return o
def d1(D,talk):
    store(); clerk(); T=Char('theo'); [snack(T,q) for q in(1,-1)]; R=Rain(240,y0=-2,y1=2.6,big=1.2); light('AREA',(-1.8,1.4,2.3),(-.3,3.8,1.2),'#fff0d2',55,.8); c=camera(40); cm=cam_move(c,(.5,.0,1.35),(.3,.5,1.33),(-.3,3.9,1.2),(-.3,3.9,1.22),D)
    def f(t): cm(t); R.at(1,0); s=ease(t,D-.55,D-.25); T.pose(x=-.35,y=4.25,yaw=-2.4+.0*s,t=t,hl=(.12,-.30,.44+.05*sin(t*4)*(1-s)),hr=(-.10,-.28,.36),head=(.04,.5*sin(t*1.5)*(1-s),0),eye=1+.15*s,bh=.8*s,curve=.4*(1-s))
    return f
def pair(tx=-.52,ix=.52,y=2.2): return Char('theo'),Char('ivy')
def d2(D,talk):
    store(); clerk(); I=Char('ivy'); light('AREA',(-1.6,-.4,2.4),(0,2,1.2),'#fff0d2',75,.8); light('AREA',(1.9,.4,2.2),(0,2,1.2),'#8fb0ff',30,.8); R=Rain(200,y0=-.2,y1=2.6,big=1.1); c=camera(44); cm=cam_move(c,(-.3,-.7,1.3),(-.2,-.4,1.3),(0,2,1.18),(0,2,1.2),D)
    def f(t): cm(t); R.at(1,0); I.pose(y=2.0,t=t,hl=(.08,-.20,.24),hr=(-.10,-.21,.26),head=(.02,.05,.12),talk=talk(t),brow=-.45,bh=.4,curve=.2,eye=.8)
    return f
def d3(D,talk):
    store(); T=Char('theo'); S=[box(.16,.06,.21,mat(cc,.35),0,0,0,bev=.02) for cc in('#e8b23a','#d8473c','#4f7fc0')]; light('AREA',(-1.4,1.2,2.4),(0,3.8,1.2),'#fff0d2',55,.8); c=camera(40); cm=cam_move(c,(.1,1.3,1.35),(.05,1.6,1.35),(0,3.9,1.2),(0,3.9,1.25),.5)
    def f(t):
        cm(t); j=sin(pi*min(1,t/.38)); T.pose(y=3.9,z=.24*j,yaw=.05,t=t,hl=(.38,-.12,.58),hr=(-.38,-.12,.58),head=(.10,0,.06*sin(t*14)),talk=talk(t),eye=1.25,bh=1.1,brow=.2,curve=-.2,px=.0)
        for i,o in enumerate(S): u=min(t,.62); o.location=((-.35,.05,.4)[i]+(i-1)*.5*u,3.5-.25*u,max(.02,1.2+2.0*u-6.2*u*u)); o.rotation_euler=(u*5,u*3+i,i)
    return f
def d4(D,talk):
    store(); clerk(); I=Char('ivy'); light('AREA',(-1.6,-.4,2.4),(0,2,1.2),'#fff0d2',75,.8); light('AREA',(1.9,.4,2.2),(0,2,1.2),'#8fb0ff',30,.8); c=camera(50); cm=cam_move(c,(-.1,-.3,1.3),(-.05,-.05,1.3),(0,2,1.2),(0,2,1.22),D)
    def f(t): cm(t); u=ease(t,0,.2); I.pose(y=2.0,t=t,z=.05*sin(pi*min(1,t/.3)),hl=(.22,-.24,.42),hr=(-.22,-.24,.42),head=(.08,0,.04*sin(t*12)),talk=talk(t),eye=1.25,bh=1,curve=.1)
    return f
def two3(D,lens=36,p0=(.1,-2.1,1.3),p1=(.05,-1.8,1.3),y=1.7,sep=.50,mood=0):
    store(); clerk(); T,I=pair(); light('AREA',(-1.9,-1,2.5),(0,y,1.2),'#fff0d2',85,.9); light('AREA',(2.1,-.4,2.3),(0,y,1.2),'#8fb0ff',36,.9); R=Rain(220,y0=-1.2,y1=2.6,big=1.1); c=camera(lens); cm=cam_move(c,p0,p1,(0,y,1.16),(0,y,1.17),D); return T,I,R,cm,c
def d5(D,talk):
    T,I,R,cm,c=two3(D)
    def f(t): cm(t); R.at(1,0); T.pose(x=-.5,y=1.7,yaw=.5,t=t,hl=(.30,-.22,.34+.04*sin(t*6)),hr=(-.04,.10,.66),head=(-.02,.2,.05),talk=talk(t),brow=.5,curve=.5,blush=.8,bh=.3,px=.3); I.pose(x=.52,y=1.7,yaw=-.45,t=t,hl=(.07,-.2,.22),hr=(-.07,-.2,.24),head=(.02,-.2,.05),bh=.5,curve=.3,px=-.4)
    return f
def d6(D,talk):
    store(); clerk(); I=Char('ivy'); light('AREA',(-1.6,-.4,2.4),(0,2,1.2),'#fff0d2',75,.8); light('AREA',(1.9,.4,2.2),(0,2,1.2),'#8fb0ff',30,.8); c=camera(54); cm=cam_move(c,(-.3,-.3,1.3),(-.22,-.1,1.3),(0,2,1.2),(0,2,1.22),D)
    def f(t): cm(t); I.pose(y=2.0,yaw=-.25,t=t,hl=(.08,-.20,.24),hr=(-.10,-.21,.26),head=(-.04,.1,.12),talk=talk(t),brow=-.55,bh=.3,curve=.4,eye=.72,px=-.3)
    return f
def d7(D,talk):
    store(); clerk(); T=Char('theo'); light('AREA',(-1.6,-.4,2.4),(0,2,1.2),'#fff0d2',75,.8); light('AREA',(1.9,.4,2.2),(0,2,1.2),'#8fb0ff',30,.8); c=camera(46); cm=cam_move(c,(.3,-.7,1.3),(.22,-.45,1.3),(0,2,1.18),(0,2,1.2),D)
    def f(t): cm(t); T.pose(y=2.0,t=t,yaw=.2,hl=(.38,-.02,.46+.05*sin(t*11)),hr=(-.32,-.18,.36),head=(.05,-.1,.06*sin(t*9)),talk=talk(t),brow=.3,bh=.8,curve=.4,eye=1.1,blush=.6)
    return f
# ================================================================== the bench
def mug(c,side):
    g=empty(); cyl(.05,.11,mat('#d8473c' if side>0 else '#3f7fa0',.4),0,0,-.05,r2=.058,parent=g); cyl(.05,.012,mat('#5a3020',.3),0,0,.055,parent=g); [ball(.018,mat('#fff6ea',.6),.02*cos(a),.02*sin(a),.072,n=10,parent=g) for a in(0,2.1,4.2)]; c.hold('m',g,side); tilt(g,(0,-.055,.02),(0,0,0)); return g
def bench(y=1.9):
    w=mat('#8a5a34',.5,tex=wood('ctr','#8f5f38')); [box(2.0,.12,.05,w,0,y-.18+i*.15,.45) for i in range(3)]; [box(2.0,.05,.13,w,0,y+.26,.62+i*.2) for i in range(2)]; m=mat('#1c2026',.4,metal=.7)
    for x in(-.85,.85): box(.05,.5,.05,m,x,y,.40); box(.05,.05,.42,m,x,y-.2,0); box(.05,.05,.98,m,x,y+.29,0,rot=(-.04,0,0)); box(.05,.42,.04,m,x,y-.02,.66); box(.05,.04,.22,m,x,y-.2,.45)
def benchset(D,lens,p0,p1,g0,g1,L=1.):
    store(.8); bench(); clerk(); T,I=pair(); watch(T); mug(T,-1); mug(I,1); light('AREA',(-1.9,-.8,2.4),(0,1.8,1),'#ffd9a8',80*L,.9); light('AREA',(2.1,-.4,2.3),(0,1.8,1),'#8fb0ff',36*L,.9); R=Rain(220,y0=-1,y1=1.2,big=1.1); c=camera(lens); cm=cam_move(c,p0,p1,g0,g1,D); return T,I,R,cm,c
def sitT(T,t,**k): T.pose(**dict(dict(x=-.42,y=1.85,sit=.50,yaw=.15,t=t,hl=(.20,-.28,.10),hr=(-.14,-.30,.26+.01*sin(t*2)),curve=.5),**k))
def sitI(I,t,**k): I.pose(**dict(dict(x=.42,y=1.85,sit=.50,yaw=-.15,t=t,hl=(.12,-.30,.28+.01*sin(t*2)),hr=(-.10,-.30,.24),curve=.4),**k))
def e1(D,talk):
    T,I,R,cm,c=benchset(D,36,(.8,-1.9,1.2),(.4,-1.7,1.2),(0,1.8,1.05),(.05,1.8,1.06))
    def f(t): cm(t); R.at(1,0); sitT(T,t,head=(0,.35,0),px=.4); sitI(I,t,head=(.03,-.25+.1*sin(t*1.5),.05),curve=.8,blush=.9)
    return f
def e2(D,talk):
    T,I,R,cm,c=benchset(D,38,(-.2,-1.7,1.2),(-.15,-1.5,1.2),(-.05,1.8,1.06),(-.05,1.8,1.06))
    def f(t): cm(t); R.at(1,0); sitT(T,t,head=(.03,.4,.04),talk=talk(t),px=.4,bh=.4,hl=(.28,-.28,.26+.04*sin(t*5))); sitI(I,t,head=(0,-.15,0),py=.2)
    return f
def e3(D,talk):
    T,I,R,cm,c=benchset(D,56,(.5,-.6,1.2),(.48,-.5,1.2),(.42,1.8,1.18),(.42,1.8,1.18)); focus(c,2.8,2.35)
    def f(t): cm(t); R.at(1,0); sitT(T,t); sitI(I,t,yaw=.0,head=(0,0,0),talk=talk(t),eye=.6,brow=-.1,curve=-.05)
    return f
def e4(D,talk):
    T,I,R,cm,c=benchset(D,48,(-.55,-.9,1.2),(-.5,-.65,1.2),(-.40,1.8,1.12),(-.40,1.8,1.14))
    def f(t): cm(t); R.at(1,0); q=ease(t,D*.62,D*.72); sitT(T,t,yaw=.25,head=(.05,.2,.05*sin(t*6)),talk=talk(t),px=.4,bh=.6+.4*q,eye=1.1,hl=(.42,-.12,.50+.05*sin(t*7)),brow=.1-.3*q,curve=0); sitI(I,t,head=(0,-.3,0))
    return f
def e5(D,talk):
    T,I,R,cm,c=benchset(D,44,(.35,-1.1,1.2),(.30,-1.3,1.2),(.25,1.8,1.12),(.15,1.8,1.10))
    def f(t): cm(t); R.at(1,0); l=ease(t,D-.8,D-.4); sitT(T,t,head=(.0,.35,0),px=.4,mouth=.4*l,curve=.2+.8*l,squint=.5*l); sitI(I,t,yaw=-.35,head=(-.02+.05*l,-.2,.08),talk=talk(t),eye=.75,brow=-.35*(1-l),curve=.1+.8*l,px=-.35,mouth=.3*l)
    return f
# ================================================================== every single night
def f1(D,talk):
    town(time=(12,0)); keyfill(0,1.2,125); g=folk(CROWD); T,I=pair(); watch(T); R=Rain(360,big=1.2); c=camera(38); cm=cam_move(c,(0,-2.9,1.2),(0,-3.3,1.25),(0,1,1.12),(0,1,1.12),D)
    def f(t): cm(t); g(.5); R.at(1,0); r=ease(t,0,.9); ph=t*11; q=(1-r); w=.18*(t<.9); T.pose(x=-1.5+1.0*r,y=1.0,yaw=1.2-.8*r,t=t,hl=(.25,-.06,.05),hr=(-.34,-.10,.62+.06*sin(t*12)) if t>.9 else (-.25,-.06,.05),feet=((.1,-w*sin(ph),.055+.06*max(0,cos(ph))*(w>0)),(-.1,w*sin(ph),.055+.06*max(0,-cos(ph))*(w>0))),head=(.05,.1,.05),curve=1,bh=.5,mouth=.2); I.pose(x=1.5-1.0*r,y=1.0,yaw=-1.2+.8*r,t=t,hl=(.34,-.10,.62+.06*sin(t*12+1)) if t>.9 else (.25,-.06,.05),hr=(-.25,-.06,.05),feet=((.1,-w*sin(ph+1),.055+.06*max(0,cos(ph+1))*(w>0)),(-.1,w*sin(ph+1),.055+.06*max(0,-cos(ph+1))*(w>0))),head=(.05,-.1,-.05),curve=1,bh=.5,mouth=.2)
    return f
def f2(D,talk):
    town(time=(12,20)); keyfill(0,1.0,130,'#ffc9a0','#b08fff'); T,I=pair(); [car(x,y,cc,a) for x,y,cc,a in((-3.4,2.6,'#b5483a',0),(3.3,2.7,'#3f7a6a',pi),(-3.8,-.2,'#c9a03a',.05))]; R=Rain(360,big=1.2); c=camera(36); cm=cam_move(c,(-.9,-3.0,1.2),(.9,-3.0,1.25),(0,1,1.15),(0,1,1.15),D)
    def f(t):
        cm(t); R.at(1,0); a=t*2.2; b=.5+.5*sin(t*7)
        for k,o,s in((T,0,1),(I,pi,-1)): A=a+o; k.pose(x=.42*cos(A),y=1.0+.42*sin(A),z=.05*abs(sin(t*7)),yaw=A-pi/2,t=t,side=.07*sin(t*7+o),hl=(.20,-.36,.36),hr=(-.20,-.36,.36+.10*b),head=(.06,0,.08*sin(t*7)),curve=1,mouth=.4,squint=.4,feet=((.1,-.10*sin(t*7),.055+.05*b),(-.1,.10*sin(t*7),.055+.05*(1-b))),blush=.8)
    return f
def kite(x,y,z):
    g=empty(None,(x,y,z)); obj('k',[(0,0,.42),(.28,0,0),(0,0,-.42),(-.28,0,0),(0,-.05,0)],[(0,4,1),(1,4,2),(2,4,3),(3,4,0)],mat('#e2493d',.6,emit=.12),smooth=False,parent=g); [box(.12,.01,.05,mat(('#e8b23a','#3f8f9f')[i%2],.6),.05*sin(i*1.5),0,-.55-.13*i,rot=(0,.4*(-1)**i,0),parent=g) for i in range(4)]; g.rotation_euler=(0,.35,0); return g
def f3(D,talk):
    town(time=(12,35)); keyfill(0,.8,130); lamppost(.15,1.6,90,3.0); kite(.02,1.45,2.75); T,I=pair(); R=Rain(300,big=1.2); s=box(.16,.30,.12,mat('#e8e0d2',.5),0,0,0,bev=.05); c=camera(30); cm=cam_move(c,(.5,-3.6,1.1),(.3,-3.5,1.1),(0,1,1.65),(0,1,1.7),D); TH=1.35
    def f(t): cm(t); R.at(1,0); u=max(0,t-TH)/.85; w=ease(t,TH-.6,TH-.2); T.pose(x=-.62,y=.9,yaw=.6,t=t,z=.06*abs(sin(t*9))*(t<.8),hl=(.22,-.2,.80) if t<.8 else (.25,-.10,.2),hr=(-.25,-.05,.05) if t<.8 else V((-.20,.18,.75)).lerp(V((-.05,-.36,.62)),ease(t,TH-.1,TH+.1)),head=(.35,.1,0),curve=.2,brow=-.4,py=-.6); I.pose(x=.80,y=.95,yaw=-.5,t=t,hl=(.06,-.2,.30),hr=(-.24,-.2,.70+.03*sin(t*7)),head=(.35,-.1,0),curve=.8,mouth=.25,py=-.6,bh=.4); v=min(1,u); s.location=(lerp(-.55,.32,v),lerp(.6,1.5,v),lerp(1.35,2.95,v)+.5*sin(pi*v)) if t>TH else (-.72,.75,1.38); s.rotation_euler=(0,8*v,.4)
    return f
def f4(D,talk):
    town(time=(12,55)); lamppost(.0,1.6,90,3.0); kite(-.22,1.45,2.75); box(.16,.30,.12,mat('#e8e0d2',.5),.20,1.45,2.98,bev=.05,rot=(.2,.5,.6)); keyfill(0,1.4,60); light('AREA',(-1,-.6,2.2),(0,1.5,2.9),'#ffe0b0',35,.6); R=Rain(300,big=1.2); HEADS.append(empty(None,(-.15,1.45,2.6))); c=camera(46); cm=cam_move(c,(.4,-1.6,1.7),(.3,-1.3,1.8),(0,1.5,2.75),(0,1.5,2.85),D)
    def f(t): cm(t); R.at(1,0)
    return f
def f5(D,talk):
    T,I,R,cm,c=benchset(D,50,(-.6,-.9,1.2),(-.5,-.6,1.2),(-.36,1.8,1.12),(-.38,1.8,1.16))
    def f(t): cm(t); R.at(1,0); s=ease(t,.4,1.0); r=ease(t,1.9,2.5); sitT(T,t,hl=V((.20,-.28,.10)).lerp(V((.10,-.30,.38)),s*(1-r)),head=(-.18*s*(1-r),.1+.35*r,.05*r),py=.7*s*(1-r),px=.4*r,curve=.0+.8*r,brow=.5,blush=.9*r,eye=.9); sitI(I,t,head=(.05,.1,0),curve=.9)
    return f
# ================================================================== the rooftop
def rooftop(D,lens,p0,p1,g0,g1,foc=None):
    roof(); box(3.2,.40,.40,mat('#7a5a4a',.9,tex=wood('brick2','#7a5a4a')),0,1.55,0,bev=0); box(3.3,.50,.06,pbr('concrete_floor_worn_001',1.2),0,1.55,.40,bev=.012); T,I=pair(); watch(T); light('AREA',(-1.9,-1.4,2.5),(0,1.4,1),'#ffcf9a',88,.9); light('AREA',(2.2,-.6,2.4),(0,1.4,1),'#8fb0ff',48,.9); light('AREA',(0,3.4,2.6),(0,1.4,1.2),'#7f9fff',40,1); c=camera(lens); cm=cam_move(c,p0,p1,g0,g1,D); R=Rain(200,y0=2.2,y1=7,big=1.4)
    if foc: focus(c,2.8,foc)
    return T,I,R,cm,c
def rT(T,t,**k): T.pose(**dict(dict(x=-.42,y=1.45,sit=.45,yaw=.2,t=t,hl=(.16,-.28,.09),hr=(-.16,-.28,.09),curve=.3),**k))
def rI(I,t,**k): I.pose(**dict(dict(x=.42,y=1.45,sit=.45,yaw=-.2,t=t,hl=(.10,-.28,.12),hr=(-.10,-.28,.12),curve=.2),**k))
def g1(D,talk):
    T,I,R,cm,c=rooftop(D,36,(.5,-2.3,1.3),(.2,-2.0,1.25),(0,1.4,1.10),(-.05,1.4,1.10))
    def f(t): cm(t); R.at(1,0); q=ease(t,D*.45,D*.55); rT(T,t,head=(-.08+.1*q,.2+.25*q,.04),talk=talk(t),brow=.5,px=.4*q,py=.5*(1-q),blush=.9,hl=(.28*q+.16*(1-q),-.28,.09+.20*q),hr=(-.05,.08,.66) if t>D-.9 else (-.16,-.28,.09)); s=ease(t,D*.55,D*.8); rI(I,t,head=(.05-.18*s,-.1+.1*s,0),curve=.6-.9*s,brow=.7*s,py=.5*s)
    return f
def g2(D,talk):
    T,I,R,cm,c=rooftop(D,50,(.25,-1.0,1.2),(.30,-.7,1.2),(.36,1.4,1.12),(.38,1.4,1.14),2.3)
    def f(t): cm(t); R.at(1,0); rT(T,t,head=(0,.4,0),px=.4); q=ease(t,D*.55,D*.7); rI(I,t,yaw=-.3+.2*q,head=(-.05-.10*q,-.15+.2*q,.05),talk=talk(t),brow=.8,curve=-.3,px=-.4*(1-q),py=.5*q,eye=.9)
    return f
def g3(D,talk):
    T,I,R,cm,c=rooftop(D,40,(-.1,-1.9,1.2),(0,-1.7,1.2),(.05,1.4,1.08),(.05,1.4,1.08))
    def f(t): cm(t); R.at(1,0); rT(T,t,head=(0,.35,0),px=.4,curve=-.05,bh=.3); rI(I,t,yaw=-.45,head=(.04,-.2,.05),talk=talk(t),brow=.6,curve=-.1,px=-.4,hl=(.02,-.32,.26),hr=(-.12,-.28,.12))
    return f
def g4(D,talk):
    T,I,R,cm,c=rooftop(D,52,(-.35,-.9,1.2),(-.38,-.7,1.2),(-.38,1.4,1.12),(-.38,1.4,1.14),2.3)
    def f(t): cm(t); R.at(1,0); rT(T,t,yaw=.25,head=(.03,.15,.04),talk=talk(t),brow=.2,bh=.6,curve=.1,px=.35); rI(I,t,head=(0,-.3,0))
    return f
def g5(D,talk):
    T,I,R,cm,c=rooftop(D,58,(.35,-.9,1.2),(.38,-.45,1.2),(.40,1.4,1.16),(.40,1.4,1.18),2.2)
    def f(t): cm(t); R.at(1,0); rT(T,t); rI(I,t,yaw=-.15,head=(-.04,-.05,.03),talk=talk(t),brow=.95,curve=-.45,px=-.3,eye=1-.2*ease(t,1,D))
    return f
# ================================================================== the photo
def classroom():
    room('#d8d2be','#a07a52',w=7,d=9,seed=41); W=[o for o in bpy.data.objects if o.type=='MESH' and abs(o.location.y-1.3)<.01]; bpy.data.objects.remove(W[0]); m=mat('#d8d2be',.8,tex=wood('r#d8d2be','#d8d2be')); fr=mat('#8a6a4a',.6,tex=wood('dk','#8a6a4a'))
    box(7,.1,1.1,m,0,1.3,0,bev=0); box(7,.1,1.6,m,0,1.3,2.55,bev=0); [box(w,.1,1.5,m,x,1.3,1.08,bev=0) for x,w in((-3.05,.95),(-1.1,.30),(.5,.30),(2.75,1.5))]; box(7,.03,.85,mat('#6f8a78',.7,tex=wood('r#6f8a78','#6f8a78')),0,1.235,0,bev=0)
    for x in(-1.9,-.3,1.3): [box(.05,.08,1.5,fr,x+q,1.24,1.08) for q in(-.66,0,.66)]; [box(1.4,.08,.05,fr,x,1.24,z) for z in(1.08,1.80,2.53)]; box(1.5,.2,.05,fr,x,1.18,1.05)
    panorama('park',.75,'#fff4e0'); real.model('potted_plant_02',-1.9,1.12,1.10,h=.42); real.model('potted_plant_04',1.55,1.12,1.10,s=1.2); light('AREA',(-2.5,-3,2.8),(0,-.5,.9),'#fff0d0',150,1.4); light('AREA',(2.2,-1,2.6),(0,-.6,.9),'#dfeaff',50,1.2); light('SUN',(-2,6,5),(0,0,0),'#fff0cc',2.2,.03)
def desk3(x,y): real.model('SchoolDesk_01',x,y,0,pi,s=1.05); real.model('decorative_book_set_01',x+.12,y,.92,.4,s=.07) if 0 else box(.22,.16,.025,mat(random.Random(int(x*9+y*31)).choice(['#a9453a','#3f6a7f','#c08a36']),.7,tex=wood('fabric',random.Random(int(x*9+y*31)).choice(['#a9453a','#3f6a7f','#c08a36']))),x+.12,y,.925)
DESKS=[(-.95,-1.5),(.0,-1.5),(.95,-1.5),(-1.0,-.35),(.0,-.35),(1.0,-.35)]
def h1(D,talk):
    classroom(); [desk3(x,y) for x,y in DESKS]; [real.model('SchoolChair_01',x,y+.48,0,0,s=.95) for x,y in DESKS]; c=camera(36); cm=cam_move(c,(1.1,-4.6,1.7),(.2,-4.4,1.6),(.2,-.6,.95),(-.1,-.6,1.05),D)
    def f(t): cm(t)
    return f
UNI=dict(top=('vest','#3a5a48','#f4ecdc','#20362a'),sleeve='#f4ecdc',legs='#3b4257')
def h2(D,talk):
    classroom(); K=[('carol',{},-.80,-.62),('ivy',dict(beret=None),.0,-1.05),('mark',{},.80,-.62),('diane',{},-1.35,.55),('pete',dict(shades=0),-.42,.62),('guest',{},.45,.62)]; C=[(Char(n,**dict(UNI,skirt=None,scarf=None,**k)),x,y) for n,k,x,y in K]; [desk3(x,y) for x,y in((0,-1.5),(-1.0,-1.07),(1.0,-1.07),(-1.0,-.35),(1.0,-.35))]; c=camera(38); cm=cam_move(c,(-.1,-5.2,1.5),(.0,-4.5,1.4),(0,-.8,1.02),(0,-.8,1.04),D)
    def f(t):
        cm(t)
        for n,(a,x,y) in enumerate(C): a.pose(x=x,y=y,sit=.44,t=.9+n*.13,hl=(.12,-.32,.36),hr=(-.12,-.32,.36),head=(.02,0,.05*(-1)**n),curve=.9,bh=.2)
    return f
def h3(D,talk):
    T,I,R,cm,c=rooftop(D,54,(-.3,-.9,1.2),(-.34,-.65,1.2),(-.38,1.4,1.13),(-.38,1.4,1.15),2.2)
    def f(t): cm(t); R.at(1,0); rT(T,t,yaw=.25,head=(.0,.15,.03),talk=talk(t),brow=.8,bh=.4,curve=-.4,px=.35,eye=1.1); rI(I,t,head=(0,-.3,0))
    return f
def h4(D,talk):
    T,I,R,cm,c=rooftop(D,54,(.3,-.9,1.2),(.34,-.7,1.2),(.40,1.4,1.13),(.40,1.4,1.15),2.2)
    def f(t): cm(t); R.at(1,0); rT(T,t); rI(I,t,yaw=-.25,head=(.03,-.12,.12),talk=talk(t),brow=.4,bh=.6,curve=.0,px=-.35)
    return f
def h5(D,talk):
    T,I,R,cm,c=rooftop(D,62,(-.36,-.8,1.22),(-.38,-.2,1.22),(-.40,1.4,1.18),(-.40,1.4,1.20),2.0)
    def f(t): cm(t); R.at(1,0); rT(T,t,yaw=.1,head=(-.03,.05,0),talk=talk(t),brow=.9,bh=.5,curve=-.5,px=.2,eye=1.12)
    return f
def h6(D,talk):
    T,I,R,cm,c=rooftop(D,36,(.1,-2.2,1.25),(.1,-2.7,1.35),(0,1.4,1.08),(0,1.4,1.12),None); P=I.parts(); r=random.Random(3); m=mat('#ffe7a8',.5,emit=7); S=[ball(r.uniform(.008,.018),m,n=8) for _ in range(60)]; Q=[(r.uniform(-.28,.28),r.uniform(-.2,.2),r.uniform(.3,1.6),r.uniform(.2,.7),r.uniform(0,6)) for _ in S]; X=.55
    def f(t):
        cm(t); g=t>X; R.at(t,None if t>X else 9); [setattr(o,'hide_render',g) for o in P]; rI(I,t,head=(.02,-.25,0),brow=.5,mouth=.2); u=ease(t,X+.2,X+.6); rT(T,t,head=(-.02,.45,0),px=.4,brow=.8,curve=-.5,bh=.5*u,hl=V((.16,-.28,.09)).lerp(V((.46,-.20,.30)),u))
        for o,(x,y,z,v,p) in zip(S,Q): o.hide_render=not(X-.1<t<X+1.6); w=max(0,t-X); o.location=(.42+x*(1+w*.8)+.03*sin(t*5+p),1.4+y,z+v*w); o.scale=(max(.01,1-w/1.6),)*3
    return f
# ================================================================== the yearbook
def library():
    room('#b89a78','#7a5434',w=6,d=6,seed=51); world('#efe4d0','#efe4d0',.45,'#ffeccc'); w=mat('#7a4a2a',.5,tex=wood('dark','#7f4e2c')); box(4.6,.06,2.75,w,0,1.2,0); [box(.06,.46,2.75,w,x,.98,0) for x in(-2.3,-.02,2.3)]; [box(4.6,.46,.05,w,0,.98,z) for z in(.12,.66,1.20,1.74,2.28,2.72)]; box(4.75,.52,.09,w,0,.98,2.75)
    for i,z in enumerate((.17,.71,1.25,1.79,2.33)): [real.model('decorative_book_set_01',x,.92,z,0,s=1.0 if z<2.3 else .95).__setattr__('scale',(.86,1.3,1.42 if z<2.3 else 1.1)) for j,x in enumerate((-1.16,1.14))]
    real.model('wooden_ladder',1.35,.35,0,.1,s=1.1); light('AREA',(-2.2,-2.6,2.6),(0,.2,1.1),'#ffe6bc',120,1); light('AREA',(2,-1,2.4),(0,.2,1.1),'#dfe8ff',40,1)
def i1(D,talk):
    library(); T=Char('theo'); b=box(.34,.07,.44,mat('#8a2f3a',.5),0,0,0,bev=.012); c=camera(38); cm=cam_move(c,(-.9,-2.8,1.3),(-.5,-2.5,1.3),(0,.1,1.2),(0,.1,1.2),D)
    def f(t): cm(t); u=ease(t,.7,1.2); v=ease(t,1.5,2.2); T.pose(x=.05,y=.12,yaw=lerp(pi-.7,.15,v),t=t,hl=V((.25,-.04,0)).lerp(V((.13,-.30,.32)),v),hr=V((-.20,-.30,.75)).lerp(V((-.13,-.30,.32)),v),head=(.15-.35*v,.2*sin(t*2)*(1-v),0),py=.7*v,brow=.4,curve=-.05); h=T.L[-1]['hand'].matrix_world.translation; k=T.L[1]['hand'].matrix_world.translation; q=(h+k)/2 if v>.5 else h; b.location=(q.x,q.y-.05,q.z-.16); b.hide_render=t<.8; b.rotation_euler=(-.35*v,0,0)
    return f
def bookpage():
    here=os.path.dirname(os.path.abspath(__file__)); im=Image.new('RGBA',(1200,1500),'#efe6d2'); d=ImageDraw.Draw(im); d.rectangle([60,60,1140,1440],outline='#8a7a5a',width=5); d.text((600,170),'ROSEWOOD HIGH  2016',font=BEB(92),fill='#5a4630',anchor='mm'); p=f'{here}/ivy.jpg'
    if os.path.exists(p): q=Image.open(p).convert('RGB').resize((620,740)); d.rectangle([280,270,920,1030],fill='#ffffff'); im.paste(q,(290,280))
    d.text((600,1120),'IN LOVING MEMORY',font=BEB(84),fill='#6a5a44',anchor='mm'); d.text((600,1222),'Ivy',font=HAND(140),fill='#2f2a26',anchor='mm'); d.text((600,1372),'1999 - 2016',font=BEB(92),fill='#6a5a44',anchor='mm'); return img('page',im)
def openbook():
    world('#d8c8a8','#d8c8a8',.45,'#ffeccc'); box(4,4,.1,mat('#7a4a2a',.4,tex=wood('lb','#7f4e2c',5,.1,.3,seed=52),scale=.7),0,0,-.1,bev=0); box(1.72,1.08,.03,mat('#8a2f3a',.5),-.42,0,0,bev=.01); [box(.82,1.02,.035,mat('#efe6d2',.8),x,0,.03,bev=.01) for x in(-.84,.0)]; plane(.80,1.0,mat('#ffffff',.8,tex=bookpage(),uv=True),0,0,.067,(0,0,0)); im=Image.new('RGBA',(1000,1250),'#efe6d2'); d=ImageDraw.Draw(im); r=random.Random(8)
    for i in range(3):
        for j in range(3): x,y=90+i*290,110+j*380; d.rectangle([x,y,x+240,y+270],fill=r.choice(['#b8c4cc','#c9b8a8','#b4c0a8'])); d.ellipse([x+60,y+60,x+180,y+180],fill=r.choice(['#e6c19c','#c99872','#f0d0b0'])); d.pieslice([x+55,y+48,x+185,y+178],180,360,fill=r.choice(['#3b2a22','#6e4a30','#1a1818'])); d.rounded_rectangle([x+45,y+190,x+195,y+270],20,fill='#3a5a48'); d.line([(x+40,y+300),(x+200,y+300)],fill='#8a7a5a',width=6)
    plane(.80,1.0,mat('#ffffff',.8,tex=img('pg2',im),uv=True),-.84,0,.067,(0,0,0)); light('AREA',(-1.2,.9,1.9),(0,0,0),'#ffe6bc',32,.7); light('AREA',(1.6,-.6,1.6),(0,0,0),'#dfe8ff',9,.7)
def i2(D,talk):
    openbook(); c=camera(44); cm=cam_move(c,(-.5,-1.0,2.0),(-.05,-.35,1.55),(-.38,0,0),(0,.14,.05),D)
    def f(t): cm(t)
    return f
def i3(D,talk):
    openbook(); c=camera(50)
    def f(t): u=ease(t,.3,D-.8); aim(c,(0,.10-.36*u,1.36-.10*u),(0,.13-.36*u,.06))
    return f
# ================================================================== that night
def j1(D,talk):
    store(.8); bench(); T=Char('theo'); watch(T); mug(T,-1); m2=mug(T,1); light('AREA',(-1.9,-.8,2.4),(0,1.8,1),'#ffd9a8',80,.9); light('AREA',(2.1,-.4,2.3),(0,1.8,1),'#8fb0ff',36,.9); R=Rain(300,y0=-1,y1=1.4,big=1.1); c=camera(38); cm=cam_move(c,(.6,-2.0,1.2),(.35,-1.5,1.2),(-.05,1.8,1.02),(-.12,1.8,1.05),D)
    def f(t): cm(t); R.at(t,D-.75); sitT(T,t,x=-.30,hl=(.15,-.30,.28),hr=(-.15,-.30,.28),head=(-.12+.22*ease(t,D-.6,D-.3),.35*ease(t,1.5,2.2)*(1-ease(t,2.8,3.3)),0),py=.4,brow=.8,curve=-.4)
    return f
def j2(D,talk):
    T,I,R,cm,c=benchset(D,46,(.55,-1.2,1.25),(.54,-1.0,1.22),(.52,1.8,1.12),(.52,1.8,1.12)); I.props['m'].hide_render=True; [setattr(o,'hide_render',True) for o in I.props['m'].children]
    def f(t): cm(t); R.at(1,0); q=ease(t,D*.40,D*.55); I.pose(x=.45,y=1.45,yaw=-.35,t=t,hl=V((.50,-.12,.58+.06*sin(t*13))).lerp(V((.10,-.22,.26)),q),hr=(-.10,-.22,.22),lean=.06,head=(-.02-.06*q,-.1,.10),talk=talk(t),curve=1-1.1*q,brow=.1+.6*q,bh=.4,px=-.35,py=.3); sitT(T,t)
    return f
def j3(D,talk):
    T,I,R,cm,c=benchset(D,40,(-.35,-1.6,1.2),(-.3,-1.2,1.18),(-.06,1.8,1.08),(-.08,1.8,1.10))
    def f(t): cm(t); R.at(1,0); q=ease(t,.5,1.0); sitT(T,t,yaw=.3,head=(-.05+.06*q,.25,.04),talk=talk(t),curve=-.1+.8*q,brow=.9,px=.4,tear=.35*ease(t,1.4,D),eye=.9,blush=.5); sitI(I,t,yaw=-.35,head=(.02,-.2,.08),curve=.3+.4*q,brow=.4,px=-.35)
    return f
def k1(D,talk):
    T,I,R,cm,c=benchset(D,32,(.3,-2.4,1.3),(.4,-3.6,1.6),(0,1.8,1.2),(0,2.2,1.5))
    def f(t): cm(t); R.at(1,0); sitT(T,t,head=(0,.3,0),px=.3,curve=.4,brow=.5); sitI(I,t,head=(.03,-.2+.1*sin(t*2),.05),curve=.9,mouth=.2*abs(sin(t*6)))
    return f
def k2(D,talk):
    T,I,R,cm,c=benchset(D,54,(.55,-.8,1.2),(.48,-.35,1.2),(.42,1.8,1.16),(.42,1.8,1.18)); focus(c,2.6,2.4)
    def f(t): cm(t); R.at(1,0); sitT(T,t); u=ease(t,D-1.6,D-1.0); sitI(I,t,yaw=-.1,head=(.03,-.15+.15*u,.08),curve=.6+.4*u,blush=.9,px=-.3*(1-u),squint=.3*u)
    return f
def k3(D,talk):
    world('#000000','#000000',0); box(.01,.01,.01,mat('#000000',1),0,5,0); c=camera(40); aim(c,(0,0,0),(0,1,0))
    def f(t): pass
    return f
def zz(D,talk):                                       # her school picture, used on the yearbook page
    world('#9fb4c0','#9fb4c0',.7,'#ffffff'); box(5,.1,4,mat('#8fa6b4',.9),0,1.2,0); I=Char('ivy',beret=None,scarf=None,**dict(UNI,skirt=None)); light('AREA',(-1.4,-2,2.4),(0,0,1.2),'#fff4e4',70,.8); light('AREA',(1.6,-1.6,2),(0,0,1.2),'#e4ecff',30,.8); c=camera(64); aim(c,(0,-2.6,1.32),(0,0,1.24))
    def f(t): I.pose(t=.9,curve=1,bh=.2,head=(.02,0,.05))
    return f
def clean(fn):
    def g(D,talk):
        RAINS.clear(); HEADS.clear(); f=fn(D,talk); vw=[]
        if RAINS:
            for u in(.0,.5,.98): f(D*u); lib.bpy.context.view_layer.update(); vw.append((lib.bpy.context.scene.camera.matrix_world.translation.copy(),[h.matrix_world.translation+V((0,0,.27)) for h in HEADS]))
            for q in RAINS: q.beads(vw)
        return f
    return g
SHOTS={k:v for k,v in list(globals().items()) if (len(k)==2 and k[0] in 'abcdefghijk' and k[1].isdigit() and v.__module__==__name__)}; SHOTS={k:clean(v) for k,v in SHOTS.items()}; SHOTS['zz']=zz
