"""Light that follows the feeling of the hero.  Every shot has a mood; 'a>b' lets the light change with the news.
Each mood: key (how strong, tint, how much), fill (strength, tint), ambient (strength, tint, how much), rim light, pool of light from above, sun, exposure"""
import bpy,math
from mathutils import Vector as V
import lib
from lib import rgb,light,ease,lerp
#        key  tint     mix  fill tint    amb  tint     mix  rim  tint    pool tint    sun  exp
M=dict(
 none  =(1.0,'#ffffff',.0, 1.0,'#ffffff',1.0,'#ffffff',.0,   0,'#ffffff', 0,'#ffffff',1.0,0),
 tender=(1.05,'#ffc98a',.55,.75,'#ff9f6a',.85,'#a06a4a',.45,34,'#ffb45e', 0,'#ffffff',1.1,.05),
 hope  =(1.25,'#ffd58c',.65,.70,'#ff9a5a',.95,'#b08050',.50,62,'#ffd070', 0,'#ffffff',1.5,.12),
 joy   =(1.25,'#ffe0a0',.45,1.1,'#ff9ab0',1.10,'#c08a80',.35,48,'#ffc05a',0,'#ffffff',1.2,.12),
 sunny =(1.25,'#fff0c4',.50,1.0,'#a8d8ff',1.15,'#fff4e0',.30,40,'#fff0b0',0,'#ffffff',1.2,.08),
 party =(1.05,'#ff8ac0',.50,1.6,'#7a5aff',.80,'#6a3a7a',.50,55,'#46d0ff',0,'#ffffff',1.0,.03),
 sad   =(.88,'#a4bdff',.42, .60,'#6a88e0',.74,'#5a6aa0',.42,28,'#a8c4ff', 0,'#ffffff', .6,.0),
 lonely=(.60,'#a0b6f0',.40, .50,'#5a74c0',.60,'#46568a',.45,24,'#8fb0ff',42,'#ffdca8',.6,.0),
 grief =(.80,'#9ab2ff',.45, .45,'#5068c0',.62,'#44548c',.48,38,'#b4ccff',14,'#bcd0ff',.5,-.02),
 cold  =(.90,'#a8d4ff',.70, .60,'#4a90c0',.75,'#4a6a88',.60,30,'#7fd4ff', 0,'#ffffff',.9,0),
 vain  =(.95,'#e8a0ff',.50, 1.1,'#7a6aff',.80,'#6a4a90',.50,46,'#ff7ad0', 0,'#ffffff',1.,0),
 irked =(1.15,'#ffe4d0',.40,.70,'#ffc0a8',.75,'#80685c',.38,34,'#ff8a4a', 0,'#ffffff',.9,.02),
 anger =(1.75,'#ffe0d0',.45,.80,'#ffb4a4',.66,'#7a5a58',.42,58,'#ff4a30', 0,'#ffffff',.8,.02),
 fury  =(1.30,'#ffdccc',.42,.65,'#ffaca8',.60,'#74545c',.45,70,'#ff5a3c', 0,'#ffffff',.7,.02),
 uneasy=(.85,'#c4e4dc',.35, .55,'#5a9aa0',.68,'#4a666c',.42,28,'#86e0d8', 0,'#ffffff',.6,-.01),
 shock =(1.25,'#e8f4ff',.70,.35,'#6a7aff',.55,'#4a5a80',.55,64,'#ffffff', 0,'#ffffff',1.,.06),
 mystery=(.70,'#8fb8ff',.55,.55,'#4a5ac0',.75,'#3a4a88',.50,46,'#8fd0ff', 0,'#ffffff',1.,0),
 wonder=(.95,'#ffb0d8',.55, 1.0,'#6a7aff',.95,'#7a5ac0',.50,66,'#ff9ae0', 0,'#ffffff',1.1,.06),
 romance=(1.0,'#ffb4a0',.55,.90,'#8a78ff',.85,'#8a5aa0',.45,56,'#ff8fc0', 0,'#ffffff',1.1,.05),
 memory=(1.20,'#ffe2a8',.70,.90,'#ffc48c',1.0,'#d8a878',.60,60,'#fff0c0', 0,'#ffffff',1.4,.14))
def _p(s): return {a:b for q in s.split() for a,b in[q.split('=')]}
SHOTS={
 '1':_p("""a1=fury a2=fury a3=fury a4=fury a5=fury>grief b1=tender b2=cold b3=tender b4=hope b5=cold b6=hope>sad b7=lonely b8=tender c1=party c2=lonely c3=sunny c4=vain c5=none c6=lonely c7=lonely
 d1=irked d2=anger d3=tender d4=sad d5=sad d6=anger d7=sad e1=hope e2=tender e3=hope e4=hope>sad e5=tender e6=tender e7=tender e8=tender>sad f1=sad>lonely f2=lonely f3=sad>grief f4=tender f5=tender>sad
 g1=hope g2=hope g3=hope>uneasy g4=uneasy g5=uneasy g6=grief h1=sad h2=sad>tender h3=none"""),
 '2':_p("""i1=hope>uneasy i2=uneasy>grief i3=lonely i4=grief j1=sad j2=sad j3=sad j4=cold j5=sad>grief j6=cold>grief j7=party>grief j8=sunny>sad j9=vain>grief k1=cold k2=cold k3=irked k4=anger k5=irked k6=fury k7=fury k8=anger k9=fury
 l1=fury l2=sad>grief l3=fury l4=fury>grief l5=grief l6=grief l7=grief m1=grief m2=sad m3=sad>tender m4=tender m5=tender>sad n1=tender n2=wonder n3=tender n4=hope o1=none o2=tender o3=hope o4=joy o5=none"""),
 '3':_p("""a1=mystery a2=mystery a3=mystery a4=mystery>wonder a5=wonder a6=wonder b1=wonder b2=joy b3=wonder b4=joy b5=joy b6=sunny c1=lonely c2=lonely d1=uneasy d2=irked d3=shock d4=shock d5=romance d6=irked d7=romance
 e1=romance e2=romance e3=romance e4=joy e5=romance f1=romance f2=romance f3=joy f4=joy f5=romance>sad g1=romance g2=sad g3=sad g4=uneasy g5=sad h1=memory h2=memory h3=uneasy h4=sad h5=uneasy>grief h6=grief i1=uneasy i2=sad i3=grief j1=lonely j2=hope j3=romance k1=romance k2=hope>sad k3=none""")}
def tint(c,t,m): k=rgb(t); q=max(k); return [lerp(a,b/q*max(c),m) for a,b in zip(c,k)]
def setup(part,sid,D,f):
    """call once after the set is built; the light is then steered on every frame, on top of whatever the shot itself animates"""
    name=SHOTS[part].get(sid,'none')
    if name=='none': return
    a,b=(name.split('>')*2)[:2]; A,B=M[a],M[b]; S=bpy.context.scene; f(D*.5); lib.tick(D*.5); bpy.context.view_layer.update()
    L=[o for o in bpy.data.objects if o.type=='LIGHT']; ar=[o for o in L if o.data.type=='AREA']; key=max(ar,key=lambda o:o.data.energy) if ar else None; st={o.name:[None,None,None,tuple(o.data.color)] for o in L}
    cam=S.camera; c=cam.matrix_world.translation.copy(); fw=-(cam.matrix_world.to_3x3()@V((0,0,1))); hd=None; best=9
    for ch in lib.CHARS:                                # the hero is whoever stands closest to the middle of the picture and to us
        p=ch.head.matrix_world.translation; d=p-c; u=d.dot(fw)
        if u<=.2: continue
        off=(d-fw*u).length/u+.05*u
        if off<best: best=off; hd=ch
    R=P=None; dof=None
    if hd and not cam.data.dof.use_dof and not(part in(1,'1','') and sid in('h1','h2')):                 # lens focused on the hero, the room behind melts away
        dof=cam.data.dof; dof.use_dof=True; dof.aperture_fstop=1.6; dof.aperture_blades=0
    if hd:
        rt=fw.cross(V((0,0,1))).normalized(); h=hd.head.matrix_world.translation.copy(); sd=1 if key and (key.matrix_world.translation-h).dot(rt)<0 else -1; bk=V((fw.x,fw.y,0)).normalized()
        R=light('AREA',h+bk*.85+rt*sd*.75+V((0,0,.75)),h,'#ffffff',1,.7); P=light('SPOT',h+V((0,0,1.75))-bk*.25,h-V((0,0,.8)),'#ffffff',1,.10,46,.9); ro=R.matrix_world.translation.copy()
        for o in(R,P): o.visible_camera=False
        P.visible_glossy=False; R.data.spread=math.radians(80)
    w=S.world.node_tree.nodes; bg=[n for n in w if n.type=='BACKGROUND'][0]; a0,c0=bg.inputs[1].default_value,tuple(bg.inputs[0].default_value)[:3]; e0=.75; bb=[n for n in w if n.type=='BACKGROUND'][1:]; b0=[n.inputs[1].default_value for n in bb]; off=h-R.location if R else None; t0,t1=D*.28,D*.80
    def go(t):
        u=ease(t,t0,t1) if a!=b else 0; q=lambda i:lerp(A[i],B[i],u); col=lambda i:None
        for o in L:
            s=st[o.name]; d=o.data
            if s[1] is None or abs(d.energy-s[1])>1e-6: s[0]=d.energy      # the shot moved it itself
            k=0 if o is key else 3 if d.type=='AREA' else 12 if d.type=='SUN' else None
            if k is None: continue
            s[1]=s[0]*q(k); d.energy=s[1]; s[1]=d.energy
            if k==12: continue
            m=lambda X:tint(s[3],X[1],X[2]) if k==0 else tint(s[3],X[4],.42)
            ca,cb=m(A),m(B); d.color=[lerp(x,y,u) for x,y in zip(ca,cb)]
        bg.inputs[1].default_value=a0*q(5); ca,cb=tint(c0,A[6],A[7]),tint(c0,B[6],B[7]); bg.inputs[0].default_value=(*[lerp(x,y,u) for x,y in zip(ca,cb)],1)
        for n,x in zip(bb,b0): n.inputs[1].default_value=x*q(12)**.8
        if R:
            z=hd.head.matrix_world.translation; R.location=z-off; P.location=z+V((0,0,1.75))-bk*.25; R.data.energy=q(8)*.95; R.data.color=[lerp(x,y,u) for x,y in zip(rgb(A[9]),rgb(B[9]))]; P.data.energy=q(10)*2.2; P.data.color=[lerp(x,y,u) for x,y in zip(rgb(A[11]),rgb(B[11]))]; P.hide_render=q(10)<.5
        S.view_settings.exposure=e0+q(13)
        if dof: cw=cam.matrix_world; dof.focus_distance=max(.4,(hd.head.matrix_world.translation-cw.translation).dot(-(cw.to_3x3()@V((0,0,1))))-hd.R*.8)
    lib.TICK.append(go)
