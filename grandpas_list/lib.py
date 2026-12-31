"""Blender toolkit for Grandpa's List: materials, drawn faces, hair, characters and sets. All built from code."""
import bpy,math,random,os,numpy as np
from mathutils import Vector as V,Matrix as M
import real
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageColor
FONTS=os.environ.get('FONTS','fonts'); HAND=lambda s:ImageFont.truetype(f'{FONTS}/hand.ttf',s)
SSS=False  # skin scattering doubles the cost of close-ups
pi=math.pi; sin,cos=math.sin,math.cos
clamp=lambda x,a=0,b=1:min(b,max(a,x)); lerp=lambda a,b,u:a+(b-a)*u
def ease(t,a=0,b=1): u=clamp((t-a)/(b-a)); return u*u*(3-2*u)
def rgb(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _m.clear(); _i.clear(); TICK.clear(); CHARS.clear(); real._col.clear()
_m={}; _i={}; TICK=[]; CHARS=[]
def tick(t):                                            # things that move by themselves: falling snow
    for f in TICK: f(t)
def img(name,a,filt=True):
    """numpy/PIL picture -> packed Blender image"""
    if isinstance(a,Image.Image): a=np.asarray(a.convert('RGBA'),np.float32)/255
    h,w=a.shape[:2]; im=bpy.data.images.new(name,w,h,alpha=True); im.alpha_mode='STRAIGHT'; im.pixels.foreach_set(np.ascontiguousarray(a[::-1],np.float32).ravel()); im.update(); return im
def mat(c,rough=.6,emit=0,tex=None,scale=1,sss=0,bump=0,uv=False,metal=0):
    key=(c,rough,emit,tex and tex.name,scale,sss,bump,uv,metal)
    if key in _m: return _m[key]
    if isinstance(tex,Tag): _m[key]=pbr(*tex.spec,base=tex.base,rough=rough); return _m[key]
    m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']
    b.inputs['Base Color'].default_value=(*rgb(c),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if rough<=.3 and not metal and not emit: b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.05
    if sss and SSS: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.05
    if emit: b.inputs['Emission Color'].default_value=(*rgb(c),1); b.inputs['Emission Strength'].default_value=emit
    if tex:
        t=n.new('ShaderNodeTexImage'); t.image=tex; co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3
        if uv: l.new(co.outputs['UV'],mp.inputs[0])
        else: t.projection='BOX'; t.projection_blend=.02; l.new(co.outputs['Object'],mp.inputs[0])
        l.new(mp.outputs[0],t.inputs[0]); l.new(t.outputs[0],b.inputs['Base Color'])
        if emit: l.new(t.outputs[0],b.inputs['Emission Color'])
        if bump: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.01; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    _m[key]=m; return m
def cloth(c,scan='cotton_jersey',size=.16,tex=None,z=1.,fold=.20):
    """woven cloth: a scanned weave and soft creases in relief, a little sheen at the edges; z undoes the stretch of the limbs"""
    key=('cloth',c,scan,size,tex and tex.name,z)
    if key in _m: return _m[key]
    f=real.fetch('tex',scan); m=bpy.data.materials.new('cloth'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.78; b.inputs['Sheen Weight'].default_value=.35; b.inputs['Sheen Roughness'].default_value=.4
    co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,1/size,z/size); l.new(co.outputs['Object'],mp.inputs[0])
    def im(k,cs): t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(soft(f[k]),check_existing=True); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.2; l.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    a=np.asarray(Image.open(f['diff']).convert('L').resize((64,64)),np.float32)/255; k=float((a**2.2).mean()); bw=n.new('ShaderNodeRGBToBW'); l.new(im('diff','sRGB'),bw.inputs[0]); g=n.new('ShaderNodeMath'); g.operation='MULTIPLY_ADD'; g.inputs[1].default_value=.6/k; g.inputs[2].default_value=.4; l.new(bw.outputs[0],g.inputs[0])
    mx=n.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=rgb(c); l.new(g.outputs[0],mx.inputs['Scale'])
    if tex: t=n.new('ShaderNodeTexImage'); t.image=tex; l.new(co.outputs['UV'],t.inputs[0]); l.new(t.outputs[0],mx.inputs[0])
    l.new(mx.outputs[0],b.inputs['Base Color']); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value=1.; nz.inputs['Distortion'].default_value=1.2; m2=n.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=(5,5,8*z); l.new(co.outputs['Object'],m2.inputs[0]); l.new(m2.outputs[0],nz.inputs[0])
    p=n.new('ShaderNodeBump'); p.inputs['Strength'].default_value=fold; p.inputs['Distance'].default_value=.05; l.new(nz.outputs[0],p.inputs['Height']); q=n.new('ShaderNodeBump'); q.inputs['Strength'].default_value=.4; q.inputs['Distance'].default_value=.006; l.new(im('disp' if 'disp' in f else 'diff','Non-Color'),q.inputs['Height']); l.new(p.outputs[0],q.inputs['Normal']); l.new(q.outputs[0],b.inputs['Normal'])
    _m[key]=m; return m
def lens(k=.05,edge=.5):
    """clear shell that only adds reflections: corneas, spectacles"""
    key=('lens',k,edge)
    if key in _m: return _m[key]
    m=bpy.data.materials.new('lens'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new('ShaderNodeBsdfTransparent'); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.06; w=n.new('ShaderNodeLayerWeight'); w.inputs[0].default_value=.12; a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=edge; a.inputs[2].default_value=k; l.new(w.outputs[0],a.inputs[0]); x=n.new('ShaderNodeMixShader'); l.new(a.outputs[0],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(g.outputs[0],x.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(x.outputs[0],o.inputs[0]); _m[key]=m; return m
GLOSS=dict(wood_floor=.45,herringbone_parquet=.5,floor_tiles_06=.8,long_white_tiles=.7,wood_table_worn=.5,dark_wood=.3,oak_veneer_01=.3,cobblestone_pavement=.3)
class Tag:
    def __init__(s,name,base,spec): s.name=f'{name}{base}'; s.base=base; s.spec=spec
def soft(p):
    """the same photo without its finest specks: at video size they read as grain"""
    if not p.lower().endswith(('.jpg','.png')): return p
    q=os.path.splitext(p)[0]+'_soft3.png'
    if not os.path.exists(q): a=Image.open(p).convert('RGB'); a.filter(ImageFilter.GaussianBlur(a.width/640)).save(q+f'.{os.getpid()}.png'); os.replace(q+f'.{os.getpid()}.png',q)
    return q
def pbr(asset,size=1.,turn=0,keep=0,base='#ffffff',rough=.6,bump=1.,wet=0):
    """photo-scanned surface laid on by box projection; keep=1 repaints it in the set's own colour"""
    f=real.fetch('tex',asset); m=bpy.data.materials.new(asset); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/size,)*3; l.new(co.outputs['Object'],mp.inputs[0])
    def im(k,cs):
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(soft(f[k]),check_existing=True); t.image.colorspace_settings.name=cs; t.projection='BOX'; t.projection_blend=.02; l.new(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    c=im('diff','sRGB')
    if keep:
        a=np.asarray(Image.open(f['diff']).convert('RGB').resize((64,64)),np.float32)/255; k=float(((a**2.2)@np.float32([.2126,.7152,.0722])).mean()); bw=n.new('ShaderNodeRGBToBW'); mx=n.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mx.inputs[0].default_value=[u/k for u in rgb(base)]; l.new(c,bw.inputs[0]); l.new(bw.outputs[0],mx.inputs['Scale']); c=mx.outputs[0]
    l.new(c,b.inputs['Base Color'])
    if 'rough' in f:
        r=im('rough','Non-Color'); mr=n.new('ShaderNodeMath'); mr.operation='MULTIPLY'; mr.inputs[1].default_value=1-wet; l.new(r,mr.inputs[0]); l.new(mr.outputs[0],b.inputs['Roughness'])
    if asset in GLOSS: b.inputs['Coat Weight'].default_value=GLOSS[asset]; b.inputs['Coat Roughness'].default_value=.10      # polish that mirrors the room
    if wet:                                             # rain puddles: dark, flat and mirror-like
        nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.75; nz.inputs['Detail'].default_value=2.; l.new(co.outputs['Object'],nz.inputs[0]); mr2=n.new('ShaderNodeMapRange'); mr2.inputs[1].default_value=.50; mr2.inputs[2].default_value=.60; l.new(nz.outputs[0],mr2.inputs[0]); pd=mr2.outputs[0]; b.inputs['Coat Roughness'].default_value=.03; l.new(pd,b.inputs['Coat Weight'])
        dk=n.new('ShaderNodeMath'); dk.operation='MULTIPLY_ADD'; dk.inputs[1].default_value=-.45; dk.inputs[2].default_value=1.; l.new(pd,dk.inputs[0]); sc=n.new('ShaderNodeVectorMath'); sc.operation='SCALE'; l.new(c,sc.inputs[0]); l.new(dk.outputs[0],sc.inputs['Scale']); l.new(sc.outputs[0],b.inputs['Base Color'])
    if 'disp' in f: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55*bump*(1-wet*.7); bp.inputs['Distance'].default_value=.02*size; l.new(im('disp','Non-Color'),bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def obj(name,verts,faces,m,uvs=None,smooth=True,parent=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); me.materials.append(m)
    if uvs is not None:
        ul=me.uv_layers.new()
        for p in me.polygons:
            for li,vi in zip(p.loop_indices,p.vertices): ul.data[li].uv=uvs[vi]
    me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def box(w,d,h,m,x=0,y=0,z=0,bev=.012,rot=(0,0,0),parent=None):
    """box centred on x,y with its base at z"""
    a,b,c=w/2,d/2,h; vs=[(sx*a,sy*b,sz*c) for sz in(0,1) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]
    o=obj('box',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,smooth=False,parent=parent); o.location=(x,y,z); o.rotation_euler=rot
    if bev: k=o.modifiers.new('b','BEVEL'); k.width=min(bev,w/3,d/3,h/3); k.segments=2
    return o
def plane(w,h,m,x,y,z,rot=(pi/2,0,0),parent=None):
    o=obj('pl',[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,[(0,0),(1,0),(1,1),(0,1)],False,parent); o.location=(x,y,z); o.rotation_euler=rot; return o
def lathe(prof,m,n=32,parent=None,sq=1.):
    """prof: [(z,rx,ry)] closed at both ends; u runs around from the back so the seam is hidden"""
    vs,uv,fs=[],[],[]; k=len(prof); z0,z1=prof[0][0],prof[-1][0]
    for z,rx,ry in prof:
        for i in range(n+1): a=2*pi*i/n+pi/2; c,s=cos(a),sin(a); vs.append((-rx*math.copysign(abs(c)**sq,c),ry*math.copysign(abs(s)**sq,s),z)); uv.append((i/n,(z-z0)/(z1-z0+1e-9)))
    for j in range(k-1):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+n+1,a+n+2,a+1))
    fs.append(tuple(range(n))); fs.append(tuple(reversed([(k-1)*(n+1)+i for i in range(n)])))
    return obj('lathe',vs,fs,m,uv,parent=parent)
def cyl(r,h,m,x=0,y=0,z=0,r2=None,rot=(0,0,0),parent=None,n=24):
    r2=r if r2 is None else r2; e=min(r,r2,h)*.08+1e-4
    o=lathe([(0,r-e,r-e),(e,r,r),(h-e,r2,r2),(h,max(r2-e,1e-4),max(r2-e,1e-4))],m,n,parent); o.location=(x,y,z); o.rotation_euler=rot; return o
def ball(r,m,x=0,y=0,z=0,s=(1,1,1),parent=None,n=32):
    vs,fs,uv=[],[],[]; k=n//2
    for j in range(k+1):
        for i in range(n+1): t,a=pi*j/k,2*pi*i/n; vs.append((r*sin(t)*cos(a)*s[0],r*sin(t)*sin(a)*s[1],-r*cos(t)*s[2]))
    for j in range(k):
        for i in range(n): a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1))
    o=obj('ball',vs,fs,m,parent=parent); o.location=(x,y,z); return o
def empty(parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new('e',None); bpy.context.scene.collection.objects.link(o); o.location=loc
    if parent: o.parent=parent
    return o
# ------------------------------------------------------------------ painted textures
def wood(name,base,n=6,var=.16,streak=.35,size=512,gap=.25,seed=1):
    q=real.texof(name)
    if q: return Tag(name,base,q)
    if name in _i: return _i[name]
    r=np.random.default_rng(seed); w=size//n; a=np.zeros((size,size,4),np.float32); a[...,3]=1; b=np.array([int(base[i:i+2],16) for i in(1,3,5)])/255
    for i in range(n):
        s=np.repeat(r.random((8,w)),size//8,0); k=np.fft.rfft(r.standard_normal((size,w)),axis=0); k*=np.exp(-np.arange(len(k))/5)[:,None]; g=np.fft.irfft(k,size,axis=0); g/=np.abs(g).max()+1e-9
        fine=np.repeat(r.random((1,w)),size,0); v=(1+r.uniform(-var,var))*(1+streak*(.55*g+.55*(fine-.5)+.08*(s-.5)))
        v[:,:2]*=gap; v[:,-1]*=gap*1.5; a[:,i*w:(i+1)*w,:3]=np.clip(v[...,None]*b*(1+r.uniform(-.04,.04,3)),0,1)
    a[:,n*w:]=a[:,:size-n*w]; _i[name]=img(name,a); return _i[name]
def handlist(extra=False,big=1400,done=0,kids=None,title="NEW YEAR'S"):
    """the list on the wall"""
    from script import KIDS
    KIDS=kids or KIDS; me=['Me'] if not kids else []
    im=Image.new('RGBA',(1000,big),'#e9dcbc'); d=ImageDraw.Draw(im); r=random.Random(4)
    for _ in range(9000): x,y=r.randrange(1000),r.randrange(big); q=r.randrange(-9,9); d.point((x,y),tuple(int(c+q) for c in(233,220,188)))
    for y in(big//3,2*big//3): d.line([(0,y),(1000,y+4)],fill='#cdbd97',width=4)
    d.text((500,95),title,font=HAND(190),fill='#a3231c',anchor='mm'); d.line([(70,205),(480,212),(930,203)],fill='#a3231c',width=9)
    d.text((70,275),"Who's coming home?",font=HAND(100),fill='#24304f',anchor='lm')
    rows=[f'{i+1}.  {k}' for i,k in enumerate(KIDS)]+me+(['Ellie'] if extra else [])
    for i,s in enumerate(rows):
        y=390+i*105; x=70 if i<len(KIDS) else 150; d.text((x,y),s,font=HAND(112),fill='#24304f',anchor='lm')
        xx=x+d.textlength(s,font=HAND(112))+30
        while xx<800: d.ellipse([xx,y+24,xx+6,y+30],fill='#5a6078'); xx+=26
        q=[r.randint(-4,4) for _ in range(8)]; p=[(836+q[0],y-32+q[1]),(900+q[2],y-32+q[3]),(900+q[4],y+32+q[5]),(836+q[6],y+32+q[7])]; d.line(p+[p[0]],fill='#24304f',width=7,joint='curve')
        if i>=len(KIDS) or i<done: d.line([(842,y-4),(864,y+24),(925,y-60)],fill='#b3261d',width=14,joint='curve')
    return img(f'list{extra}{done}{bool(kids)}',im)
def shirt(kind,c1,c2='#ffffff',c3='#222222'):
    W,H=1024,512; im=Image.new('RGBA',(W,H),c1); d=ImageDraw.Draw(im); cx=W//2
    if kind=='stripe':
        for i in range(0,5,2): d.rectangle([0,60+i*85,W,60+i*85+70],fill=c2)
    if kind in('vest','suit'):                      # white shirt front inside a buttoned vest
        d.polygon([(cx-88,0),(cx+88,0),(cx,300)],fill=c2); d.line([(cx-88,0),(cx,300),(cx+88,0)],fill=c3,width=7); d.line([(cx,300),(cx,H)],fill=c3,width=5)
        for y in(330,390,450): d.ellipse([cx+12,y,cx+32,y+20],fill='#d9b45a')
        for x in(cx-150,cx+90): d.line([(x,330),(x+64,322)],fill=c3,width=7)
        if kind=='vest':
            for x in range(0,W,26):
                if abs(x-cx)>95: d.line([(x,0),(x,H)],fill=c3+'55',width=2)
    if kind=='button':
        d.line([(cx,0),(cx,H)],fill=c3,width=4)
        for y in range(40,H,80): d.ellipse([cx-11,y-9,cx+9,y+11],fill=c2)
        d.rectangle([cx+80,110,cx+170,200],outline=c3,width=4)
    if kind in('jacket','coat'):
        d.polygon([(cx-40,0),(cx+40,0),(cx,150)],fill=c2); d.line([(cx,140),(cx,H)],fill='#d8c9a0' if kind=='jacket' else c3,width=8); [d.line([(cx+q*40,0),(cx+q*8,150)],fill=c3,width=9) for q in(-1,1)]
        if kind=='jacket': [d.line([(cx+q*70,300),(cx+q*130,360)],fill=c3,width=10) for q in(-1,1)]; d.rectangle([0,H-46,W,H],fill=c3); d.ellipse([cx+80,120,cx+130,170],fill='#e8b23a')
        else: [d.ellipse([cx+q*34-13,y-13,cx+q*34+13,y+13],fill='#e8d3a0') for q in(-1,1) for y in(210,300,390)]
    if kind=='dots':
        for j,y in enumerate(range(20,H,64)):
            for x in range((j%2)*32,W,64): d.ellipse([x,y,x+20,y+20],fill=c2)
    if kind=='hawaii':
        r=random.Random(3)
        for _ in range(60):
            x,y=r.randrange(W),r.randrange(H)
            for k in range(5): a=k*1.257; d.ellipse([x+24*cos(a)-15,y+24*sin(a)-15,x+24*cos(a)+15,y+24*sin(a)+15],fill=c2 if _%2 else c3)
            d.ellipse([x-9,y-9,x+9,y+9],fill='#f6c945')
    if kind=='overall':
        for i in range(0,H,60): d.rectangle([0,i,W,i+30],fill=c2)
        d.rectangle([0,235,W,H],fill=c3); d.rectangle([cx-125,60,cx+125,H],fill=c3)
        for s in(-1,1): d.rectangle([cx+s*105-20,0,cx+s*105+20,90],fill=c3); d.ellipse([cx+s*105-14,74,cx+s*105+14,102],fill='#e8c04c')
        d.rounded_rectangle([cx-62,150,cx+62,250],16,outline='#ffffffaa',width=5); d.line([(cx-125,60),(cx+125,60)],fill='#ffffffaa',width=5)
    return img('shirt',im)
# ------------------------------------------------------------------ hair
def strands(paths,m,parent,w=.03,flat=.5,n=6):
    """tapered locks lying on the head; paths = lists of points"""
    vs,fs=[],[]
    for pts,k in paths:
        pts=[V(p) for p in pts]; b=len(vs); L=len(pts)
        for j,p in enumerate(pts):
            t=(pts[min(j+1,L-1)]-pts[max(j-1,0)]).normalized(); o=p.normalized(); s=t.cross(o).normalized(); u=j/(L-1); r=w*k*(1-.92*u**3)*(.6+.4*min(1,u*5))
            for i in range(n): a=2*pi*i/n; vs.append(p+s*r*cos(a)+o*r*flat*sin(a))
        for j in range(L-1):
            for i in range(n): a=b+j*n+i; c=b+j*n+(i+1)%n; fs.append((a,c,c+n,a+n))
        fs.append(tuple(b+i for i in reversed(range(n))))
    return obj('hair',vs,fs,m,parent=parent)
def sph(az,el,r): return V((r*cos(el)*sin(az),-r*cos(el)*cos(az),r*sin(el)))     # az 0 = face
def slerp(a,b,u): a1,b1=a.normalized(),b.normalized(); w=max(1e-4,a1.angle(b1)); return (a1*sin((1-u)*w)+b1*sin(u*w))/sin(w)*lerp(a.length,b.length,u)
def cap(R,line,m,parent,off=1.02):
    vs,fs=[],[]; n,k=64,28
    for j in range(k+1):
        for i in range(n): az=2*pi*i/n; el=lerp(pi/2,line(az),j/k); vs.append(sph(az,el,R*off*(1-.03*(j/k)**6)))
    for j in range(k):
        for i in range(n): a=j*n+i; c=j*n+(i+1)%n; fs.append((a,a+n,c+n,c))
    return obj('cap',vs,fs,m,parent=parent)
def wrap(a): return (a+pi)%(2*pi)-pi
def hair(style,R,c,parent,seed=1):
    r=random.Random(seed); m=mat(c,.36); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.45; m.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value=.16; P=[]
    side=lambda az,f,s,b:(lambda q:lerp(f,s,ease(q,.55,1.15)) if q<1.5 else lerp(s,b,ease(q,1.5,2.4)))(abs(wrap(az)))
    if style in('bowl','pig','short','bob','long'):
        F={'bowl':(.52,.05,-.55),'pig':(.56,.12,-.5),'short':(.78,.2,-.45),'bob':(.62,-.35,-.75),'long':(.66,-.3,-.7)}[style]; line=lambda az:side(az,*F)
        cap(R,lambda az:line(az)+.09,m,parent); top=sph(.6 if style in('short','bob','long') else .1,1.2 if style!='pig' else 1.45,R)
        for ring,(cnt,o) in enumerate(((95,1.035),(80,1.06),(50,1.085))):
            for i in range(cnt):
                az=2*pi*i/cnt+r.uniform(-.05,.05); el=line(az)+ring*.12+r.uniform(-.07,.05); a=top+V((r.uniform(-.1,.1),r.uniform(-.1,.1),0))*R; b=sph(az,el,R)
                if (a.normalized()-b.normalized()).length<.15: continue
                pts=[slerp(a,b,u/9).normalized()*R*(o+.045*sin(pi*u/9)) for u in range(10)]
                if style=='long' and abs(wrap(az))>.85:
                    e=pts[-1]; ln=R*r.uniform(.75,1.05); pts+=[e+V((e.x*.05*q,.02*q*R,-ln*q/4)) for q in(1,2,3,4)]
                if style=='bob' and abs(wrap(az))>.95:
                    e=pts[-1]; pts+=[e+V((e.x*.05*q,0,-R*.13*q)) for q in(1,2,3)]
                P.append((pts,R/.31*r.uniform(.8,1.25)*(1.5 if style in('long','bob') else 1.15)))
        strands(P,m,parent)
        if style=='pig':
            tie=mat('#d8362f',.4)
            for s in(-1,1):
                a=sph(s*1.75,.25,R*1.12); ball(.045,tie,*a,parent=parent,s=(1,1,.8)); Q=[]
                for i in range(46):
                    g=r.uniform(0,2*pi); q=r.uniform(.3,1)*.085; pts=[a+V((s*(.10*u+.02*sin(3*u))+cos(g)*q*sin(pi*min(1,u*.85+.12)),sin(g)*q*sin(pi*min(1,u*.85+.12)),.06*sin(pi*u*.6)-.30*u)) for u in[k/7 for k in range(8)]]; Q.append((pts,1.0))
                strands(Q,m,parent,w=.022,flat=.8)
    if style=='swept':                                # combed back from a high forehead
        line=lambda az:side(az,.98,.42,-.4); cap(R,lambda az:line(az)+.05,m,parent)
        for ring in range(3):
            for i in range(64):
                x=-1+2*i/63; az0=x*1.5; a=sph(az0,line(az0)+.02+ring*.22+r.uniform(-.03,.03),R); b=sph(pi-x*1.15+r.uniform(-.06,.06),-.38+r.uniform(-.1,.1)+ring*.1,R)
                pts=[slerp(a,b,u/11).normalized()*R*(1.03+.025*ring+.06*sin(pi*min(1,u/6))*(1-abs(x)*.6)) for u in range(12)]; P.append((pts,r.uniform(.9,1.35)*R/.31))
        for s in(-1,1):
            for i in range(22): az=s*r.uniform(1.25,1.75); P.append(([sph(az+s*.05*u,lerp(.55,r.uniform(-.12,.05),u/6),R*1.045) for u in range(7)],.9*R/.31))
        strands(P,m,parent)
    if style=='messy':
        hair('short',R,c,parent,seed); Q=[]
        for i in range(120):
            az=r.uniform(-pi,pi); el=r.uniform(.35,1.5) if abs(az)<1.2 else r.uniform(-.1,1.5); a=sph(az,el,R*1.05); q=V((r.gauss(0,.5),r.uniform(-.9,.5),r.uniform(-.2,.7))); ln=R*r.uniform(.25,.42); out=a.normalized()
            Q.append(([a+out*(ln*.38*sin(pi*.8*u))+(q-out*q.dot(out))*ln*u for u in[j/6 for j in range(7)]],1.5*R/.31))
        strands(Q,m,parent,flat=.6)
    if style=='bun':
        hair('short',R,c,parent,seed); ball(.13*R/.3,m,0,R*.35,R*1.12,(1,1,.85),parent); Q=[]
        for i in range(30): a=2*pi*i/30; Q.append(([V((.135*R/.3*cos(a+u*2.2)*sin(.3+2.4*u),R*.35+.135*R/.3*sin(a+u*2.2)*sin(.3+2.4*u),R*1.12+.115*R/.3*cos(.3+2.4*u))) for u in[j/7 for j in range(8)]],1))
        for i in range(0): pass
        strands(Q,m,parent,w=.018)
    if style=='ring':                                 # bald on top, a soft ring of hair behind the ears
        for i in range(120):
            az=r.uniform(1.35,2*pi-1.35); e0=r.uniform(-.1,.42)-.15*(abs(wrap(az))<1.7); P.append(([sph(az+.04*u,lerp(e0,e0-.38,u/6),R*(1.03+.02*sin(u))) for u in range(7)],R/.31*1.1))
        strands(P,m,parent)
    if style=='curly':
        line=lambda az:side(az,.62,-.25,-.7); cap(R,lambda az:line(az)+.1,m,parent); vs=[];fs=[]
        for i in range(430):
            az=r.uniform(-pi,pi); el=math.asin(r.uniform(-.7,1))
            if el<line(az): continue
            c0=sph(az,el,R*r.uniform(1.06,1.2)); q=r.uniform(.035,.055)*R/.31; b=len(vs); k=7; ax=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).to_track_quat('Z','Y').to_matrix()
            N,K=12,6
            for x in range(N):
                for y in range(K): A,B=2*pi*x/N,2*pi*y/K; vs.append(c0+ax@V(((q+.4*q*cos(B))*cos(A),(q+.4*q*cos(B))*sin(A),.45*q*sin(B))))
            for x in range(N):
                for y in range(K): fs.append((b+x*K+y,b+((x+1)%N)*K+y,b+((x+1)%N)*K+(y+1)%K,b+x*K+(y+1)%K))
        obj('curl',vs,fs,m,parent=parent)
# ------------------------------------------------------------------ faces, painted anew on every frame
S=1.5; N=1024
class Face:
    def __init__(s,k):
        s.k=k; s.im=bpy.data.images.new('face',N,N,alpha=True); s.im.alpha_mode='STRAIGHT'; s.last=None; s.dome=[]
    def draw(s,**e):
        k=s.k; g=dict(eye=1,px=0,py=0,brow=0,bh=0,mouth=0,curve=.3,tear=0,squint=0,blush=k.get('blush',0)); g.update(e); key=tuple(round(v,2) for v in g.values())
        if key==s.last: return
        for o in s.dome: v=33*g['eye']*(1-.45*g['squint']); o.hide_render=v<9; o.scale[2]=max(.05,v/33)
        s.last=key; im=Image.new('RGBA',(int(N*S),int(N*S)),(0,0,0,0)); d=ImageDraw.Draw(im); q=N*S/512; X=lambda x:x*q
        ink='#1c1210'; el=lambda x,y,a,b,f:d.ellipse([X(x-a),X(y-b),X(x+a),X(y+b)],fill=f)
        def path(p,w,c): p=[(X(a),X(b)) for a,b in p]; d.line(p,fill=c,width=int(X(w)),joint='curve'); [d.ellipse([a-X(w)/2,b-X(w)/2,a+X(w)/2,b+X(w)/2],fill=c) for a,b in(p[0],p[-1])]
        def quad(a,b,c,n=14): return [((1-t)**2*a[0]+2*t*(1-t)*b[0]+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*b[1]+t*t*c[1]) for t in[i/n for i in range(n+1)]]
        if g['blush']>0:
            bl=Image.new('RGBA',im.size,(0,0,0,0)); bd=ImageDraw.Draw(bl)
            for x in(118,394): bd.ellipse([X(x-46),X(286),X(x+46),X(346)],fill=(214,88,70,int(120*g['blush'])))
            bl=bl.filter(ImageFilter.GaussianBlur(X(17))); arr=np.array(bl); arr[...,:3]=(214,88,70); im=Image.fromarray(arr); d=ImageDraw.Draw(im)
        ey=246; ex=78; o=g['eye']
        for sd in(-1,1):
            x=256+sd*ex; w,h=31,33*o*(1-.45*g['squint'])
            if h<5: path(quad((x-w,ey+2),(x,ey+13),(x+w,ey+2)),7,ink)
            else:
                m=Image.new('L',im.size,0); ImageDraw.Draw(m).ellipse([X(x-w),X(ey-h),X(x+w),X(ey+h)],fill=255); e2=Image.new('RGBA',im.size,'#fbf7ef'); ed=ImageDraw.Draw(e2)
                cx,cy=x+g['px']*12,ey+g['py']*11; ed.ellipse([X(cx-20),X(cy-23),X(cx+20),X(cy+23)],fill=k.get('iris','#4a2d1c')); ed.ellipse([X(cx-13),X(cy-15),X(cx+13),X(cy+15)],fill='#0c0706'); ed.ellipse([X(cx+1),X(cy-15),X(cx+13),X(cy-3)],fill='#ffffff')
                sk=tuple(int(c*.86) for c in ImageColor.getrgb(k['skin'])); br=g['brow']; lid=.30*max(0,-br)+.24*max(0,br)+.30*max(0,-g['eye']+.95)
                if lid>.03:                         # angry lids slope down to the nose, sad lids slope down to the temples
                    sl=(.62*max(0,-br)-.55*max(0,br))*h; top=ey-h+2*h*lid*.62; yi,yo=top+sl*.5,top-sl*.5; xi,xo=x-sd*(w+3),x+sd*(w+3); ed.polygon([(X(xi),X(ey-h-9)),(X(xo),X(ey-h-9)),(X(xo),X(yo)),(X(xi),X(yi))],fill=sk); ed.line([(X(xi),X(yi)),(X(xo),X(yo))],fill=ink,width=int(X(6)))
                jo=max(0,g['curve']-.55)*.5
                if jo>.03: ed.ellipse([X(x-w*1.3),X(ey+h-2*h*jo),X(x+w*1.3),X(ey+h+2.2*h)],fill=sk)
                im.paste(e2,(0,0),m); d=ImageDraw.Draw(im)
                path([(x+w*cos(a),ey-h*sin(a)) for a in np.linspace(.12,pi-.12,18)],8 if k.get('lash') else 6,ink)
                if k.get('lash'):
                    for j in(0,1): path([(x+sd*(w-3-8*j),ey-h*.45-9*j),(x+sd*(w+11-7*j),ey-h*.45-12-11*j)],5,ink)
            by=ey-60-g['bh']*24; t=g['brow']*26                  # brow>0 sad, <0 angry
            pin=max(0,-g['brow'])*9; path(quad((x-sd*(36+pin),by-t),(x+sd*2,by-15+abs(g['brow'])*7),(x+sd*38,by+t*.75+4)),k.get('bw',11),k.get('browc',ink))
            if k.get('old'):
                c='#a8745a'; path(quad((x-sd*24,ey+44),(x,ey+56),(x+sd*26,ey+42)),4,c); path([(x+sd*42,ey+8),(x+sd*62,ey+2)],4,c); path([(x+sd*42,ey+18),(x+sd*60,ey+24)],4,c)
                path(quad((256+sd*66,318),(256+sd*88,342),(256+sd*80,372)),5,c)
            if g['tear']>0:
                y1=ey+36+150*g['tear']; path([(x+sd*4,ey+32),(x+sd*12,ey+70),(x+sd*10,y1)],11,(150,200,235,170)); el(x+sd*10,y1,10,14,(205,232,250,235)); el(x+sd*7,y1-4,3,4,'#ffffff')
        if k.get('old'):
            for i in(0,1): path(quad((190+i*14,140-i*22),(256,128-i*22),(322-i*14,140-i*22)),4,'#a8745a')
        mo,my=g['mouth'],(384 if k.get('old') else 362); cu=g['curve']
        if mo>.07:
            rnd=.5+.5*sin(getattr(s,'tt',0)*13.7+k['seed']); a,b=(36+12*max(cu,0)+6*mo)*(1-.34*rnd*min(1,mo*1.4)),7+40*mo; pts=[(256+a*cos(t),my+4+b*sin(t)*(1 if sin(t)>0 else .5)-cu*13*abs(cos(t))**2) for t in np.linspace(0,2*pi,60)]
            m=Image.new('L',im.size,0); ImageDraw.Draw(m).polygon([(X(x),X(y)) for x,y in pts],fill=255); e2=Image.new('RGBA',im.size,'#3c0c10'); ed=ImageDraw.Draw(e2)
            ed.ellipse([X(256-a*.72),X(my+b*.48),X(256+a*.72),X(my+b*1.9)],fill='#d0605c'); ed.line([(X(256),X(my+b*.62)),(X(256),X(my+b*1.2))],fill='#b04a48',width=int(X(3)))
            if mo>.22: ed.rounded_rectangle([X(256-a*.80),X(my-b),X(256+a*.80),X(my-b*.42+10-cu*5)],X(5),fill='#fbf6ec')
            im.paste(e2,(0,0),m); d=ImageDraw.Draw(im); path(pts,7,k.get('lip','#7d3a34'))
        else: path(quad((256-38,my-cu*12),(256,my+cu*25),(256+38,my-cu*12)),8,k.get('lip',ink))
        a=np.array(im.resize((N,N),Image.LANCZOS),np.float32)/255
        old=s.im; s.n=getattr(s,'n',0)+1; s.im=bpy.data.images.new(f'face{id(s)}_{s.n}',N,N,alpha=True); s.im.alpha_mode='STRAIGHT'; s.im.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel()); s.im.update(); s.im.pack()
        if getattr(s,'node',None): s.node.image=s.im
        bpy.data.images.remove(old)
def skinface(c,face,R):
    m=bpy.data.materials.new('skin'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.46; b.inputs['Specular IOR Level'].default_value=.32; b.inputs['Subsurface Weight'].default_value=0; b.inputs['Subsurface Scale'].default_value=.04
    co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); cb=n.new('ShaderNodeCombineXYZ'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.5/R,.5/R,1); mp.inputs['Location'].default_value=(.5,.5,0)
    t=n.new('ShaderNodeTexImage'); t.image=face.im; face.node=t; t.extension='CLIP'; lt=n.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=0; mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; A=[i for i in mx.inputs if i.type=='RGBA']; A[0].default_value=(*rgb(c),1)
    l.new(co.outputs['Object'],sp.inputs[0]); l.new(sp.outputs[0],cb.inputs[0]); l.new(sp.outputs[2],cb.inputs[1]); l.new(sp.outputs[1],lt.inputs[0]); l.new(cb.outputs[0],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0])
    l.new(t.outputs[1],mu.inputs[0]); l.new(lt.outputs[0],mu.inputs[1]); l.new(mu.outputs[0],mx.inputs[0]); l.new(t.outputs[0],A[1]); l.new([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color']); nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=95; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.004; l.new(co.outputs['Object'],nz.inputs[0]); l.new(nz.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
# ------------------------------------------------------------------ characters (they look towards -y)
CAST=dict(
 grandpa=dict(h=1,R=.31,skin='#e9b893',hair=('swept','#e6e3dd'),top=('vest','#5b3b34','#f3ead8','#2c1a17'),sleeve='#f3ead8',legs='#3d3f4c',shoe='#7a4a32',old=1,browc='#d5d0c8',bw=15,specs=1,tash=1,bow='#b3261d',seed=2,iris='#5a4632',lip='#6b3029'),
 ellie=dict(h=.66,R=.285,skin='#f3c6a2',hair=('pig','#8a4a22'),top=('overall','#fbf3e2','#e8685a','#3f6fa8'),sleeve='#e8685a',legs='#3f6fa8',shoe='#e0b13a',blush=.8,lash=1,browc='#6a3719',seed=5,iris='#3d6b4f',lip='#7d3230',short=1),
 mark=dict(h=1,R=.30,skin='#dba67f',hair=('short','#3a2a22'),top=('button','#6f8fae','#f4efe4','#4d6781'),sleeve='#6f8fae',legs='#2d3140',shoe='#2a1d18',seed=7,browc='#2c1e18',bw=13),
 carol=dict(h=.97,R=.30,skin='#cf9570',hair=('curly','#4a2618'),top=('dots','#d2457a','#ffd9e4'),sleeve='#d2457a',legs='#3a2440',shoe='#d2457a',lash=1,blush=.5,lip='#b02a35',seed=9,skirt='#d2457a'),
 pete=dict(h=1,R=.30,skin='#dfae86',hair=('short','#a5763a'),top=('hawaii','#1f8a8a','#fbe9c8','#f0744f'),sleeve='#1f8a8a',legs='#d9c39a',shoe='#7a4a32',seed=11,browc='#7a5526',bw=12,shades=1),
 diane=dict(h=.97,R=.30,skin='#f0c5a5',hair=('long','#1f1a22'),top=('dots','#7a68ab','#b9abdb'),sleeve='#7a68ab',legs='#33304a',shoe='#33304a',lash=1,lip='#a5324a',seed=13),
 nina=dict(h=.97,R=.30,skin='#e3b48d',hair=('bun','#33211a'),top=('button','#5f86b8','#f4efe4','#46658c'),sleeve='#5f86b8',legs='#3a3f55',shoe='#3a3f55',lash=1,blush=.5,lip='#a8433f',seed=19),
 other=dict(h=1,R=.31,skin='#c98f68',hair=('ring','#d8d3ca'),top=('stripe','#b53a2e','#f3e6cf'),sleeve='#b53a2e',legs='#4a5a78',shoe='#5a3a28',old=1,browc='#c9c2b6',bw=14,seed=23,iris='#4a3426',lip='#6b3029'),
 theo=dict(h=1,R=.30,skin='#e2b08a',hair=('messy','#3a241a'),top=('jacket','#2f5d50','#f0e2c4','#1f3f37'),sleeve='#2f5d50',legs='#3b4257',shoe='#e8e0d2',seed=41,browc='#2c1a12',bw=12,scarf='#e8892f',iris='#4a2d1c'),
 ivy=dict(h=.95,R=.295,skin='#f2c8a8',hair=('bob','#a34a22'),top=('coat','#3f6f8f','#f4ecdc','#2b4f68'),sleeve='#3f6f8f',skirt='#d9a441',legs='#2b2f3f',shoe='#7a3626',lash=1,blush=.7,lip='#a83a3a',browc='#7a3416',seed=43,iris='#3f7a5a',beret='#cf3a34'),
 guest=dict(h=1,R=.30,skin='#d9a27a',hair=('bob','#57341f'),top=('button','#4b4a55','#e6e0d6','#33323b'),sleeve='#4b4a55',legs='#2b2a33',shoe='#1d1a1a',seed=17,lash=1))
def tube(m,r0,r1,parent=None):                       # unit limb along +z, placed every frame
    return lathe([(0,r0*.9,r0*.9),(.03,r0,r0),(.5,(r0+r1)/2,(r0+r1)/2),(.97,r1,r1),(1,r1*.9,r1*.9)],m,18,parent)
def span(o,a,b):
    d=b-a; o.matrix_world=M.Translation(a)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((1,1,max(d.length,1e-3),1))
def ik(a,t,l1,l2,pole):
    d=t-a; L=clamp(d.length,.02,(l1+l2)*.999); u=d.normalized(); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(0,l1*l1-x*x)); p=pole-u*pole.dot(u); p=p.normalized() if p.length>1e-4 else V((0,0,-1)); return a+u*x+p*h,a+u*L
class Char:
    def __init__(s,name,**over):
        k=dict(CAST[name.split(':')[0]]); k.update(over); s.k=k; CHARS.append(s); h=k['h']; R=k['R']; s.R=R; s.gray=k.get('gray')
        sk=mat(k['skin'],.44,sss=.1); s.leg=.60*h if h>.8 else .40; s.tor=.50 if h>.8 else .38; w=1 if h>.8 else .78; s.w=w
        s.head=empty(); s.body=empty(); s.face=Face(k); ball(R,skinface(k['skin'],s.face,R),parent=s.head,n=56,s=(1.03,1,.98))
        for q in(-1,1) if not k.get('specs') else ():    # wet, rounded corneas catch the lights
            e=V((q*78/256*1.03,0,10/256*.98)); e.y=-math.sqrt(1-e.x**2-e.z**2); o=ball(R*.119,lens(.008,.16),*(e*R*.985),parent=s.head,n=24); o.data.transform(M.Diagonal((1,.42,1.07,1))); o.rotation_euler=(0,0,q*.30); s.face.dome.append(o)
        for q in(-1,1): ball(.062*R/.3,sk,q*R*1.03,.02,-.03,(.55,1,1.25),s.head,16)
        ball(.034*R/.3,sk,0,-R*1.0,-.045,(1.15,.9,.95),s.head,18); hair(k['hair'][0],R,k['hair'][1],s.head,k['seed'])
        if k.get('specs'):
            f=mat('#3a2a1c',.3,metal=.6)
            for q in(-1,1):
                vs=[];fs=[];N1,K=36,8; cx=q*R*.305; cz=R*.04
                for i in range(N1):
                    for j in range(K): a,b=2*pi*i/N1,2*pi*j/K; r=.066+.0055*cos(b); x,z=cx+r*cos(a),cz+r*sin(a); vs.append((x,-math.sqrt(max(0,(R*1.075)**2-x*x*.8-z*z*.6))+.0055*sin(b),z))
                for i in range(N1):
                    for j in range(K): fs.append((i*K+j,((i+1)%N1)*K+j,((i+1)%N1)*K+(j+1)%K,i*K+(j+1)%K))
                obj('rim',vs,fs,f,parent=s.head); N2=28; gv=[(cx,-math.sqrt((R*1.075)**2-cx*cx*.8-cz*cz*.6)-.004,cz)]+[(cx+.064*cos(2*pi*i/N2),-math.sqrt(max(0,(R*1.075)**2-(cx+.064*cos(2*pi*i/N2))**2*.8-(cz+.064*sin(2*pi*i/N2))**2*.6)),cz+.064*sin(2*pi*i/N2)) for i in range(N2)]; obj('glass',gv,[(0,1+i,1+(i+1)%N2) for i in range(N2)],lens(.012,.20),parent=s.head); a=V((q*(R*.305+.064),-R*.93,cz)); b=V((q*R*1.04,0,.0)); t=tube(f,.0055,.0055,s.head); t.matrix_local=M.Translation(a)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((1,1,(b-a).length,1))
            t=tube(f,.0055,.0055,s.head); t.matrix_local=M.Translation(V((-.03,-R*1.075,cz)))@M.Rotation(pi/2,4,'Y')@M.Diagonal((1,1,.06,1))
        if k.get('beret'):
            b=cloth(k['beret'],'wool_boucle',.22,fold=.1); o=ball(R*1.05,b,R*.10,R*.10,R*.76,(1.10,1.10,.50),s.head,40); o.rotation_euler=(.12,.16,0); cyl(.012,.05,b,R*.18,R*.12,R*1.22,parent=s.head)
        if k.get('scarf'):
            b=cloth(k['scarf'],'knitted_fleece',.14,fold=.2); g=lathe([(-.02,.085,.085),(.0,.135,.125),(.045,.145,.135),(.085,.12,.115),(.10,.08,.08)],b,30,s.body); g.location=(0,-.005,s.tor*.86); x=box(.075,.03,.22,b,.05,-.150,s.tor*.52,bev=.012,rot=(-.06,0,-.05),parent=s.body)
        if k.get('tash'):
            r=random.Random(8); P=[]
            for q in(-1,1):
                for i in range(26): z=-R*.26+r.uniform(-.014,.012); P.append(([sph(q*(.02+.40*u),lerp(z/R,-.40-r.uniform(0,.06),u*u),R*(1.035+.05*sin(pi*min(1,u+.25)))) for u in[j/6 for j in range(7)]],1))
            strands(P,mat('#e6e3dd',.5),s.head,w=.02,flat=.8)
        if k.get('shades'):
            f=mat('#17130f',.12)
            for q in(-1,1): e=ball(.075,f,q*.085,-R*.62,R*.86,(1,.75,.35),s.head,20); e.rotation_euler=(.75,0,0)
        # clothes
        tx=shirt(*k['top']); tm=cloth('#ffffff',tex=tx)
        H=s.tor; s.torso=lathe([(-.02,.165*w,.125*w),(0,.185*w,.14*w),(H*.3,.19*w,.148*w),(H*.62,.178*w,.138*w),(H*.86,.155*w,.115*w),(H*.96,.11*w,.088*w),(H,.075*w,.07*w)],tm,40,s.body)
        if k.get('skirt'): lathe([(-.30,.30,.26),(-.29,.305,.265),(-.1,.23,.18),(.05,.188,.143)],cloth(k['skirt'],'poly_wool_herringbone' if k.get('beret') else 'cotton_jersey',.16,fold=.6),40,s.body)
        cyl(.05,.09,sk,0,0,H-.03,parent=s.body)
        if k.get('bow'):
            b=mat(k['bow'],.3); ball(.024,b,0,-.105,H*.93,parent=s.body)
            for q in(-1,1): cyl(.012,.075,b,0,-.105,H*.93,r2=.045,rot=(0,q*pi/2,0),parent=s.body)
        else:
            for q in(-1,1): c=ball(.05*w,cloth(k['sleeve']),q*.045*w,-.075*w,H*.95,(1.25,.5,.55),s.body,16); c.rotation_euler=(0,q*.5,0)
        sl=cloth(k['sleeve'],z=.3); lg=cloth(k['legs'],'denim_fabric',.20,z=.35); tl=cloth(k['skirt'],'poly_wool_herringbone',.16,z=.35) if k.get('beret') and k.get('skirt') else lg; sh=mat(k['shoe'],.2); s.L={}
        for q in(-1,1):
            s.L[q]=dict(up=tube(sl,.066*w,.06*w),lo=tube(sl if not k.get('short') else sk,.058*w if not k.get('short') else .034,.05*w if not k.get('short') else .03),el=ball(.06*w,sl if not k.get('short') else sk,n=16,s=(.97,.97,.97) if not k.get('short') else (.75,.75,.75)),sh=ball(.068*w,sl,n=16),hand=ball(.058*(w*.5+.5),sk,n=20),
              th=tube(tl,.105*w if k.get('beret') else .092*w,.095*w if k.get('beret') else .078*w),kn=ball((.095 if k.get('beret') else .078)*w,tl,n=16),sn=tube(lg,.078*w,.07*w),foot=ball(.075*w,sh,n=20,s=(.85,1.55,.72)))
        s.props={}
    def parts(s):
        out=[]; st=[s.head,s.body]+[o for L in s.L.values() for o in L.values()]
        while st: o=st.pop(); out.append(o); st+=list(o.children)
        return out
    def hold(s,name,o,side=1): o.parent=s.L[side]['hand']; s.props[name]=o; return o
    def pose(s,x=0,y=0,z=0,yaw=0,sit=0,lean=0,side=0,head=(0,0,0),hl=None,hr=None,feet=None,t=0,talk=0,flip=0,lie=0,**f):
        """hl/hr: hand targets in body space (x to the character's left, y back, z up from the hips). sit = seat height."""
        k=s.k; w=s.w; hip=sit+.09 if sit else s.leg+.03; br=.004*sin(t*2.2+k['seed'])
        root=M.Translation((x,y,z))@M.Rotation(yaw,4,'Z'); 
        if lie: root=M.Translation((x,y,z))@M.Rotation(yaw,4,'Z')@M.Rotation(-pi/2,4,'X')
        B=root@M.Translation((0,0,hip+br))@M.Rotation(lean+.01*sin(t*1.1+k['seed']),4,'X')@M.Rotation(side,4,'Y'); s.body.matrix_world=B@M.Diagonal((1,1,1+br,1))
        hp,hy,hr_=head; hp+=.02*sin(t*1.3+k['seed']); hr_+=.018*sin(t*.9+k['seed']*2)+talk*.03*sin(t*9); hp-=talk*.05
        s.head.matrix_world=B@M.Translation((0,0,s.tor+.02))@M.Rotation(hy,4,'Z')@M.Rotation(-hp,4,'X')@M.Rotation(hr_,4,'Y')@M.Translation((0,-.015,s.R*.93))
        for q,tg in((1,hl),(-1,hr)):
            L=s.L[q]; S0=V((q*.165*w,0,s.tor*.80)); tg=V(tg) if tg else V((q*.25*w,-.03,-.02)) if not sit else V((q*.15*w,-.27*w-.03,.07))
            l=.235*w+.02 if k['h']>.8 else .175; e,h=ik(S0,tg,l,l,V((q*.7,.6,-.55))); S0,e,h=B@S0,B@e,B@h
            span(L['up'],S0,e); span(L['lo'],e,h); L['sh'].matrix_world=M.Translation(S0); L['el'].matrix_world=M.Translation(e); L['hand'].matrix_world=M.Translation(h)@(h-e).to_track_quat('-Y','Z').to_matrix().to_4x4()
            hipP=root@V((q*.09*w,0,hip+br)); l=s.leg*.5+.01
            fp=feet[0 if q==1 else 1] if feet else ((q*.1*w,-.36*w-.08,.055) if sit else (q*.1*w,0,.055)); fw=root@V(fp); pole=root.to_3x3()@V((q*.12,-1,.15)); kn,an=ik(hipP,fw,l,l,pole)
            if sit and (fw-hipP).length>2*l: fw=an
            if sit>=.25 and not(feet and fp[2]>.25):     # really seated: flat thigh, knee past the edge of the seat, shin straight down to the floor
                big=k['h']>.8; kl=V((q*(.115 if big else .085),-(.42 if big else .27),hip+br-.005)); tl=.055 if not feet else max(.055,fp[2]); dy=-.03 if not feet else clamp(fp[1]-kl.y,-.16,.10)
                if z+tl<.05: tl=.055-z
                kn=root@kl; an=root@V((kl.x+(0 if not feet else clamp(fp[0]-kl.x,-.05,.05)),kl.y+dy,tl))
            span(L['th'],hipP,kn); span(L['sn'],kn,an+V((0,0,.02))); L['kn'].matrix_world=M.Translation(kn); L['foot'].matrix_world=M.Translation(an)@root.to_3x3().to_4x4()@M.Translation((0,-.045,0))
        bl=(t*.29+k['seed']*.17)%1; f.setdefault('eye',1); f['eye']*=abs(bl/.018-1) if bl<.036 else 1; f['mouth']=max(f.get('mouth',0),talk); s.face.tt=round(t*8)/8; s.face.draw(**f)
# ------------------------------------------------------------------ light and camera
def aim(o,p,tg): o.location=p; o.rotation_euler=(V(tg)-V(p)).to_track_quat('-Z','Y').to_euler()
def light(kind,p,tg,c,e,size=.5,ang=60,blend=.6):
    size*=.55 if kind=='AREA' else 1
    d=bpy.data.lights.new('l',kind); d.color=rgb(c); d.energy=e; o=bpy.data.objects.new('l',d); bpy.context.scene.collection.objects.link(o); aim(o,p,tg)
    if kind=='AREA': d.size=size
    if kind=='SPOT': d.spot_size=math.radians(ang); d.spot_blend=blend; d.shadow_soft_size=size
    if kind=='SUN': d.angle=size
    if kind=='POINT': d.shadow_soft_size=size
    return o
def world(top,hor,amb=.3,ambc=None,mid=None,stars=0):
    """painted sky seen by the camera; a flat ambient colour lights the scene"""
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear()
    o=n.new('ShaderNodeOutputWorld'); a=n.new('ShaderNodeBackground'); b=n.new('ShaderNodeBackground'); mx=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); co=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB')
    a.inputs[0].default_value=(*rgb(ambc or top),1); a.inputs[1].default_value=amb*.82; e=r.color_ramp.elements; e[0].position=0; e[0].color=(*rgb(hor),1); e[1].position=.55; e[1].color=(*rgb(top),1)
    if mid: m=e.new(.18); m.color=(*rgb(mid),1)
    l.new(co.outputs['Generated'],sp.inputs[0]); l.new(sp.outputs[2],r.inputs[0]); src=r.outputs[0]
    l.new(src,b.inputs[0]); b.inputs[1].default_value=1; ad=n.new('ShaderNodeMath'); ad.use_clamp=True; l.new(lp.outputs['Is Camera Ray'],ad.inputs[0]); l.new(lp.outputs['Is Glossy Ray'],ad.inputs[1]); l.new(ad.outputs[0],mx.inputs[0]); l.new(a.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return w
def panorama(name,amb,ambc,level=None,tint=None,turn=None,magic=0):
    """a real photographed sky and horizon behind the set; a flat ambient colour still lights it, so there is no extra noise"""
    a0,lv,tn,tr=real.SKYHDR[name]; im,L,u=real.hdri(a0); lv=(level or lv)*.55/L; tn=tint or tn; tr=tr if turn is None else turn
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputWorld'); a=n.new('ShaderNodeBackground'); b=n.new('ShaderNodeBackground'); mx=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); t=n.new('ShaderNodeTexEnvironment'); t.image=im; v=n.new('ShaderNodeVectorMath'); v.operation='MULTIPLY'; v.inputs[1].default_value=tn
    mp.inputs['Rotation'].default_value=(0,0,(.5-u)*2*pi+pi/2+math.radians(tr)); a.inputs[0].default_value=(*rgb(ambc),1); a.inputs[1].default_value=amb*.82; b.inputs[1].default_value=lv
    l.new(co.outputs['Generated'],mp.inputs[0]); l.new(mp.outputs[0],t.inputs[0]); l.new(t.outputs[0],v.inputs[0]); src=v.outputs[0]
    if magic:                                           # the hidden hour: a milky way over a pink and violet sky, only where the photograph shows sky
        def N(op,*q):
            z=n.new('ShaderNodeMath'); z.operation=op; z.use_clamp=op=='MULTIPLY_ADD'
            for i,e in enumerate(q):
                if isinstance(e,(int,float)): z.inputs[i].default_value=e
                else: l.new(e,z.inputs[i])
            return z.outputs[0]
        si,sl,su=real.hdri('rogland_clear_night'); m3=n.new('ShaderNodeMapping'); m3.inputs['Rotation'].default_value=(-.5,.15,math.radians(200)); l.new(co.outputs['Generated'],m3.inputs[0]); st=n.new('ShaderNodeTexEnvironment'); st.image=si; l.new(m3.outputs[0],st.inputs[0]); sv=n.new('ShaderNodeVectorMath'); s0=n.new('ShaderNodeVectorMath'); s0.operation='SUBTRACT'; s0.inputs[1].default_value=(.38,.38,.38); l.new(st.outputs[0],s0.inputs[0]); s1=n.new('ShaderNodeVectorMath'); s1.operation='MAXIMUM'; s1.inputs[1].default_value=(0,0,0); l.new(s0.outputs[0],s1.inputs[0]); sv.operation='MULTIPLY'; sv.inputs[1].default_value=(0,0,0); l.new(s1.outputs[0],sv.inputs[0])
        sp=n.new('ShaderNodeSeparateXYZ'); l.new(co.outputs['Generated'],sp.inputs[0]); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=0; e[0].color=(.62,.17,.34,1); e[1].position=.62; e[1].color=(.035,.03,.15,1); q=e.new(.22); q.color=(.30,.085,.33,1); l.new(sp.outputs[2],r.inputs[0]); gv=n.new('ShaderNodeVectorMath'); gv.operation='SCALE'; gv.inputs['Scale'].default_value=.62/lv*magic; l.new(r.outputs[0],gv.inputs[0]); big=None
        for sc,sz,pw in((38,.085,2.6),(95,.13,1.5)):      # bright near stars, then fine star dust
            vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=sc; l.new(co.outputs['Generated'],vo.inputs[0]); rn=n.new('ShaderNodeSeparateColor'); l.new(vo.outputs['Color'],rn.inputs[0]); k=N('MULTIPLY',N('POWER',rn.outputs[0],1.8),sz); d=N('MULTIPLY_ADD',N('DIVIDE',vo.outputs['Distance'],N('MAXIMUM',k,.001)),-1.,1.); d=N('MULTIPLY',d,pw/lv*magic); big=N('ADD',big,d) if big else d
        cs=n.new('ShaderNodeVectorMath'); cs.operation='SCALE'; cs.inputs[0].default_value=(1.,.94,1.); l.new(big,cs.inputs['Scale']); a3=n.new('ShaderNodeVectorMath'); a3.operation='ADD'; l.new(cs.outputs[0],a3.inputs[0]); l.new(sv.outputs[0],a3.inputs[1])
        ad2=n.new('ShaderNodeVectorMath'); ad2.operation='ADD'; l.new(a3.outputs[0],ad2.inputs[0]); l.new(gv.outputs[0],ad2.inputs[1])
        bw=n.new('ShaderNodeRGBToBW'); l.new(t.outputs[0],bw.inputs[0]); mk=N('MULTIPLY_ADD',bw.outputs[0],-90.,1.45) if name=='town' else N('MULTIPLY_ADD',bw.outputs[0],5.,-1.6); mk=N('MULTIPLY',mk,N('MULTIPLY_ADD',sp.outputs[2],14.,-.7)); mm=n.new('ShaderNodeMix'); mm.data_type='RGBA'; A=[q for q in mm.inputs if q.type=='RGBA']; l.new(mk,mm.inputs[0]); l.new(v.outputs[0],A[0]); l.new(ad2.outputs[0],A[1]); src=[q for q in mm.outputs if q.type=='RGBA'][0]
    l.new(src,b.inputs[0]); ad=n.new('ShaderNodeMath'); ad.use_clamp=True; l.new(lp.outputs['Is Camera Ray'],ad.inputs[0]); l.new(lp.outputs['Is Glossy Ray'],ad.inputs[1]); l.new(ad.outputs[0],mx.inputs[0]); l.new(a.outputs[0],mx.inputs[1]); l.new(b.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return w
def fullmoon(x,y,z,r,c='#fff4dc',glow='#b8c4ff',e=1.7):
    """a big full moon with seas and craters, and a halo"""
    im=_i.get('moon')
    if not im:
        n=512; Y,X=np.mgrid[-1:1:n*1j,-1:1:n*1j]; R2=X*X+Y*Y; rs=np.random.default_rng(4); h=np.zeros((n,n),np.float32)
        for o,k in((4,1.),(8,.6),(16,.35),(40,.18),(90,.10)): a=Image.fromarray(rs.random((o,o)).astype('float32')).resize((n,n),Image.BICUBIC); h+=k*(np.asarray(a)-.5)
        sea=np.clip((h-.05)*3.2,0,1); v=1-.34*sea-.10*np.clip(-h,0,1)
        for _ in range(110):
            a,b,q=rs.uniform(-.95,.95),rs.uniform(-.95,.95),rs.uniform(.01,.03)+.05*rs.random()**6; d=np.sqrt((X-a)**2+(Y-b)**2)/q; v+=.13*np.exp(-((d-1)/.22)**2)*(1 if b<2 else 0)-.09*(d<.85); v+=.05*np.exp(-d/3)
        v*=.80+.20*np.sqrt(np.clip(1-R2,0,1)); g=np.zeros((n,n,4),np.float32); g[...,:3]=np.clip(v,0,1)[...,None]*np.float32([1,.985,.95]); g[...,3]=np.clip((1-np.sqrt(R2))*n*.35,0,1); im=_i['moon']=img('moon',g)
    m=bpy.data.materials.new('moon'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=im; mu=n.new('ShaderNodeVectorMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=rgb(c); em=n.new('ShaderNodeEmission'); em.inputs[1].default_value=e; tr=n.new('ShaderNodeBsdfTransparent'); mx=n.new('ShaderNodeMixShader'); o=n.new('ShaderNodeOutputMaterial'); l.new(t.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],em.inputs[0]); l.new(t.outputs[1],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    s=1 if y>0 else -1; q=(V((0,0,1.2))-V((x,y,z))).to_track_quat('Z','Y').to_euler(); a=plane(2*r,2*r,m,x,y,z,q); b=plane(7*r,7*r,glowmat(glow,.42),x,y+.5*s,z,q)
    for k in(a,b): k.visible_diffuse=k.visible_shadow=False
    return a
def snowfall(n=700,x=5.5,y0=-13,y1=-.95,h=5.,z0=-.4,seed=5,keep=None):
    """soft flakes that drift down and loop; those right at the lens fade out"""
    r=random.Random(seed); vs=[];fs=[]
    for i in range(n):
        X,Y,Z=r.uniform(-x,x),r.uniform(y0,y1),r.uniform(0,h); q=r.uniform(.005,.010)*(1+.11*abs(Y))
        for dz in(0,h): b=len(vs); vs+=[(X,Y,Z+dz-q)]+[(X+q*.87*cos(k*pi/3.5),Y+q*.87*sin(k*pi/3.5),Z+dz+s*q*.5) for s in(-1,1) for k in range(7)]+[(X,Y,Z+dz+q)]; fs+=[(b,b+1+(k+1)%7,b+1+k) for k in range(7)]+[(b+1+k,b+1+(k+1)%7,b+8+(k+1)%7,b+8+k) for k in range(7)]+[(b+8+k,b+8+(k+1)%7,b+15) for k in range(7)]
    m=bpy.data.materials.new('flake'); m.use_nodes=True; nn=m.node_tree.nodes; l=m.node_tree.links; p=nn['Principled BSDF']; p.inputs['Base Color'].default_value=(.95,.96,1,1); p.inputs['Emission Color'].default_value=(.9,.93,1,1); p.inputs['Emission Strength'].default_value=.45; t=nn.new('ShaderNodeBsdfTransparent'); lp=nn.new('ShaderNodeLightPath'); k=nn.new('ShaderNodeMath'); k.operation='GREATER_THAN'; k.inputs[1].default_value=2.0; mx=nn.new('ShaderNodeMixShader'); l.new(lp.outputs['Ray Length'],k.inputs[0]); l.new(k.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(p.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],nn['Material Output'].inputs[0])
    o=obj('snowfall',vs,fs,m); o.visible_shadow=False
    def f(t): o.location=(.14*sin(t*.7),.08*cos(t*.5),z0-((t*.55+1.3)%h))
    TICK.append(f); f(0); return o
def drift(w,d,h,x,y,z,seed=1,parent=None):
    """a soft bank of snow lying on a flat surface"""
    N1,N2=36,14; rs=np.random.default_rng(seed); p=rs.uniform(0,6,6); vs=[]
    for i in range(N1+1):
        for j in range(N2+1):
            u,v=i/N1*2-1,j/N2*2-1; k=(1-abs(u)**7)*(1-abs(v)**5); q=.75+.25*sin(u*5+p[0])*cos(v*3+p[1])+.10*sin(u*13+p[2]); s=1+.03*sin(v*7+u*9+p[3]); vs.append((u*w/2*s,v*d/2*(1+.05*sin(u*8+p[4])),h*q*max(0,k)**.5-.004))
    o=obj('drift',vs,[(i*(N2+1)+j,(i+1)*(N2+1)+j,(i+1)*(N2+1)+j+1,i*(N2+1)+j+1) for i in range(N1) for j in range(N2)],snowmat(),parent=parent); o.location=(x,y,z); return o
def snowmat():                                         # clean powder: soft lumps, fine grain, a few glints
    if 'snow' not in _m:
        m=_m['snow']=bpy.data.materials.new('snow'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(.56,.63,.77,1); b.inputs['Roughness'].default_value=.62; b.inputs['Sheen Weight'].default_value=.3; g=n.new('ShaderNodeNewGeometry'); q=None
        for sc,st,d in((2.2,.5,.12),(14,.35,.03),(120,.45,.006)): z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=sc; l.new(g.outputs['Position'],z.inputs[0]); p=n.new('ShaderNodeBump'); p.inputs['Strength'].default_value=st; p.inputs['Distance'].default_value=d; l.new(z.outputs[0],p.inputs['Height']); q and l.new(q.outputs[0],p.inputs['Normal']); q=p
        l.new(q.outputs[0],b.inputs['Normal'])
    return _m['snow']
def camera(lens=45):
    c=bpy.data.cameras.new('c'); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=lens; c.clip_start=.02; c.clip_end=300; o=bpy.data.objects.new('c',c); s=bpy.context.scene; s.collection.objects.link(o); s.camera=o; return o
def glowmat(c,a,add=1.):                                  # soft additive card for light shafts and halos
    g=np.zeros((64,64,4),np.float32); y,x=np.mgrid[-1:1:64j,-1:1:64j]; g[...,:3]=1; g[...,3]=np.clip(1-np.sqrt(x*x+y*y),0,1)**1.7; im=_i.setdefault('glow',None) or img('glow',g); _i['glow']=im
    m=bpy.data.materials.new('g'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); t=n.new('ShaderNodeTexImage'); t.image=im; e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*rgb(c),1); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=a; l.new(t.outputs[1],mu.inputs[0]); l.new(mu.outputs[0],e.inputs[1])
    tr=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); o=n.new('ShaderNodeOutputMaterial'); l.new(tr.outputs[0],ad.inputs[0]); l.new(e.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],o.inputs[0]); return m
