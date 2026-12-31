"""Shots of part 2. Same helpers and sets as part 1; from inside the house looking out, +x is on the left of the picture."""
from shots import *
import shots as A,random
def gray(c,**k): return dict(dict(top=('button',c,'#c9c6c2','#1b1b22'),sleeve=c,legs='#24252d',shoe='#17171b',shades=0,skirt=None,blush=0),**k)
SIB=[('mark',gray('#3b3d46')),('carol',gray('#2f2b36',skirt='#2f2b36')),('pete',gray('#474a52')),('diane',gray('#3a3642')),('guest',gray('#55524f',hair=('short','#8a8580'),seed=31,lash=0,browc='#6a645c')),('guest',gray('#33323b',seed=33)),('mark',gray('#2b3038',hair=('short','#15110f'),skin='#e8bb93',seed=37))]
def sib(i): n,k=SIB[i]; return Char(n,**k)
MARK,CAROL,PETE,DIANE,WALT,JUNE,SAM=range(7)
SAD=dict(brow=.8,curve=-.7,eye=.6,py=.4)
def crowd(L):
    C=[(sib(i),x,y,a) for i,x,y,a in L]
    def f(t,**k):
        for n,(c,x,y,a) in enumerate(C): c.pose(**dict(dict(x=x,y=y,yaw=a,t=t+n*1.3,head=(-.20,.08*sin(t*.6+n),0),hl=(.06,-.2,.18),hr=(-.06,-.21,.16),**SAD),**k))
    return f
def wakelight(e=1.):                                  # the wake, seen from outside
    house('snow',hour=(8,0)); sky('snow',.38,'#b9b0a4'); light('AREA',(-1.8,-3,3),(0,.5,.8),'#fff0da',140*e,1.2); deco(.7)
def inside(e=1.):                                     # the wake, seen from inside
    house('snow',hour=(8,0)); sky('snow',.30,'#b9b0a4'); shaft('#ffe6b8',.14,0,.2,1.2,2.8,3); light('AREA',(0,-2.0,1.7),(0,1.2,.6),'#ffe2ae',130*e,1.1); light('AREA',(1.2,4.1,2.4),(-.1,1.0,.9),'#e6dccf',55*e,1.1)
def ephone(c): p=phone(); c.hold('p',p,1); tilt(p,(-.03,-.0,.055),(0,.15,-pi/2)); return p
EEAR=(.30,-.02,.55)
# ================================================================== the morning after
def i1(D,talk):
    house('night',chair_at=False,field=False); sky('fog',.12,'#8a7a80'); box(1.0,.06,2.0,mat('#8e2f25',.55,tex=wood('door','#96342a',4,.08,.22,seed=31),scale=1.1),.95,3.45,0,rot=(0,0,1.25)); T=DARK(); [box(.1,.14,2.15,T,s*.62,3.0,0) for s in(-1,1)]; box(1.34,.14,.1,T,0,3.0,2.1); light('AREA',(-.8,1.0,1.9),(0,3.2,.9),'#ffd9a4',45,.6); light('AREA',(.4,4.8,2.2),(0,3.5,1),'#8fa4e8',18,.8); e=Char('ellie'); b=board(); c=camera(44); cm=cam_move(c,(.25,1.15,1.05),(.18,1.4,1.03),(0,3.3,.92),(0,3.3,.92),D)
    def f(t): cm(t); u=ease(t,0,.6); e.pose(x=.05,y=3.45-.25*u,t=t,hl=(.26,-.16,.34),hr=(-.22,-.03,.02),lean=.08*u,head=(.02,-.1,.05),talk=talk(t),brow=.4,bh=.4,curve=-.1); tilt(b,(-.18,3.2,.42),(pi/2,0,pi/2-.3))
    return f
def i2(D,talk):
    f0=i1(D,talk); c=bpy.context.scene.camera; c.data.lens=58; e=None
    def f(t): f0(1.5+t*.2); u=ease(t,0,D); aim(c,(.1,1.55+.3*u,1.0),(.02,3.3,.98))
    return f
def lonely(): house('snow',hour=(4,20)); sky('snow',.32,'#a8a090'); deco(.5); light('AREA',(-2.0,-3,2.6),(0,.1,.8),'#ffe9c8',150,1); stool(-.66,-.40)
def i3(D,talk):
    lonely(); e=Char('ellie'); c=camera(40); cm=cam_move(c,(.9,-3.0,1.15),(.75,-2.8,1.12),(-.38,0,.84),(-.38,0,.84),D)
    def f(t): cm(t); two(e,t,yaw=.15,head=(-.1,.55*ease(t,.8,1.6),0),brow=.8,curve=-.4,px=.4,eye=.8)
    return f
def i4(D,talk):
    lonely(); e=Char('ellie'); c=camera(36); cm=cam_move(c,(0,-4.0,1.15),(0,-5.2,1.3),(0,0,1.0),(0,0,1.1),D)
    def f(t): cm(t); two(e,t,head=(-.25,0,0),brow=.9,curve=-.6,eye=.6,py=.6)
    return f
# ================================================================== her calls
def ehome(): house('snow',hour=(9,30)); sky('snow',.24,'#a89a88'); shaft('#ffe6b8',.10,0,.2,1.2,2.8,3); light('AREA',(-.2,-1.8,1.9),(0,1.6,.6),'#ffdca4',120,1); light('AREA',(1.5,3.9,2.2),(-.2,1.8,.8),'#ffd0a0',48,.8)
def j1(D,talk):
    ehome(); e=Char('ellie'); p=phone(); e.hold('p',p,1); tilt(p,(0,-.05,.03),(-1.0,0,.2)); c=camera(46); cm=cam_move(c,(.30,3.85,1.12),(.22,3.55,1.1),(0,1.7,.82),(0,1.7,.86),D)
    def f(t): cm(t); u=ease(t,.2,.8); e.pose(x=0,y=1.7,yaw=pi,t=t,hl=V((.22,-.04,.02)).lerp(V((.05,-.27,.36)),u),hr=V((-.22,-.04,.02)).lerp(V((-.09,-.26,.33)),u),head=(-.28*u,0,0),py=.8*u,brow=.6,curve=-.3)
    return f
def j2(D,talk):
    house('snow',hour=(9,32),extra=True); sky('snow',.24,'#a89a88'); light('AREA',(.6,2.8,2.4),(-.9,.3,1.3),'#ffd9ac',70,.8); light('AREA',(.2,-1.8,1.6),(-.3,.9,.8),'#ffdca4',80,.8); e=Char('ellie'); ephone(e); c=camera(38); cm=cam_move(c,(-.1,3.0,1.2),(-.3,2.75,1.22),(-.72,.3,1.16),(-.80,.3,1.2),D)
    def f(t): cm(t); e.pose(x=-.55,y=.85,yaw=pi+.55,t=t,hl=EEAR,hr=(-.14,-.28,.45),head=(.22,.1,0),brow=.5,curve=-.2,py=-.4)
    return f
def j3(D,talk):
    ehome(); e=Char('ellie'); ephone(e); c=camera(54); cm=cam_move(c,(-.35,3.4,1.0),(-.28,3.2,1.0),(0,1.7,.94),(0,1.7,.95),D); focus(c,2.8,1.65)
    def f(t): cm(t); e.pose(y=1.7,yaw=pi,t=t,hl=EEAR,hr=(-.2,-.03,.03),head=(.02,.1,.06),brow=.4,curve=-.2,bh=.5*ease(t,D*.4,D*.6))
    return f
def j4(D,talk): return A.b2(D,talk)
def j5(D,talk):
    ehome(); e=Char('ellie'); ephone(e); c=camera(54); cm=cam_move(c,(-.35,3.3,1.0),(-.28,3.1,1.0),(0,1.7,.94),(0,1.7,.95),D); focus(c,2.8,1.6)
    def f(t): cm(t); e.pose(y=1.7,yaw=pi,t=t,hl=EEAR,hr=(-.2,-.03,.03),head=(-.05,.1,.06),talk=talk(t),brow=.8,curve=-.5,py=.3,eye=.9)
    return f
def alone(c,D,t,s=.6,**k): return dict(dict(brow=.4+.5*ease(t,.1,.5),curve=-.2-.5*ease(t,.2,.7),bh=.6*ease(t,.1,.35)*(1-ease(t,.9,1.6)),eye=1.1-.35*ease(t,.8,1.6)),**k)
def j6(D,talk):
    f0=A.b2(D,lambda t:0.); m=[o for o in bpy.data.objects if 0]; cm=bpy.context.scene.camera; P=A.LAST
    def f(t): u=ease(t,.2,D); aim(cm,(-.3+.12*u,-2.0+.45*u,1.28),(0,.3,1.18+.04*u)); d=ease(t,D-1.1,D-.3); P.pose(y=.4,sit=.42,t=t,lean=-.1+.14*ease(t,.9,1.3),hl=EAR,hr=(-.20,-.28,.10),head=(-.02-.18*d,.05,.0),**alone(P,D,t))
    return f
def j7(D,talk):
    f0=A.c1(D,talk); C=bpy.context.scene.camera; a,b,d=A.CAST3; [setattr(o,'hide_render',True) for k in(b,d) for o in k.parts()]
    light('AREA',(-.8,-2.2,2.2),(0,.1,1.2),'#c9b8e0',30,.8)
    def f(t): u=ease(t,0,D); aim(C,(-.12,-2.3+.3*u,1.38),(0,.1,1.30)); h=ease(t,D-1.2,D-.5); a.pose(y=.1,t=t,hl=EAR,hr=V((-.24,-.28,.16)).lerp(V((-.05,-.30,.50)),h),head=(-.04-.12*h,.05,.03),talk=talk(t),tear=.6*ease(t,D-1.0,D-.1),**alone(a,D,t))
    return f
def j8(D,talk):
    panorama('beach',.8,'#dfeef0'); box(16,9.5,.1,mat('#ead7a6',.95,tex=wood('sand','#ead7a6')),0,.8,-.1,bev=0); real.model('plastic_crate_01',-.95,.3,0,.4,s=.8) if 0 else None; light('SUN',(-4,-5,7),(0,0,0),'#fff0cc',3.6,.03); s=mat('#f3ead8',.8,tex=shirt('stripe','#c8443a','#f6eedd'),uv=True); w=mat('#b98a55',.6,tex=wood('dk','#b98a55'))
    g=empty(None,(0,.35,0)); plane(.8,1.2,s,0,.35,.72,(1.0,0,0),g); plane(.8,.9,s,0,-.55,.34,(0,0,0),g); [box(.05,1.7,.06,w,q*.42,-.15,.28,parent=g) for q in(-1,1)]; [box(.05,.05,.3,w,q*.42,y,0,parent=g) for q in(-1,1) for y in(-.8,.5)]
    cyl(.03,2.4,mat('#f4efe4',.5),1.0,.9,0); cyl(1.1,.35,mat('#d8922f',.7,tex=wood('fabric','#d8922f')),1.0,.9,2.25,r2=.03,n=10); cyl(.2,.04,w,.85,-.1,.42); cyl(.02,.42,w,.85,-.1,0); real.model('fishermans_hat',.85,-.1,.46,.5,s=.9)
    a=Char('pete'); p=phone(None,False); a.hold('p',p,1); tilt(p,(-.03,0,.055),(0,.15,-pi/2)); c=camera(42); cm=cam_move(c,(-.7,-2.6,1.35),(-.55,-2.4,1.32),(.05,.2,1.0),(.05,.2,1.02),D)
    def f(t): cm(t); a.pose(y=.15,sit=.36,lean=-.18+.16*ease(t,.0,.4),t=t,hl=EAR,hr=(-.25,-.25,.08),head=(.05-.15*ease(t,D-.8,D-.2),.05,0),talk=talk(t),feet=((.12,-.75,.40),(-.12,-.75,.40)),**alone(a,D,t))
    return f
def j9(D,talk):
    f0=A.c4(D,talk); a=A.LAST; C=bpy.context.scene.camera; ph=phone(None,False); a.hold('p',ph,1); tilt(ph,(-.03,0,.055),(0,.15,-pi/2)); A.TABLEPHONE.hide_render=True; [setattr(o,'hide_render',True) for o in A.TABLEPHONE.children]
    def f(t): u=ease(t,0,D); aim(C,(-.32,-2.15+.25*u,1.4),(.02,.05,1.26)); d=ease(t,D-1.3,D-.5); a.pose(y=.1,sit=.46,t=t,yaw=-.05,hl=EAR,hr=(-.12,-.34,.44-.18*d),head=(.02-.24*d,.1,.03),talk=talk(t),tear=.5*ease(t,D-1.0,D),**alone(a,D,t))
    return f
# ================================================================== they came home
def k1(D,talk):
    outside(15000,snow=True); snowfall(900,y0=-14,y1=-3.6); sky('snow',.5,'#c0b090'); sundisc('#fff0c8',5,9,3); light('SUN',(5,-40,12),(0,-10,0),'#ffe0ae',2.4,.05); light('AREA',(-2,-3.5,3.4),(0,-8,.9),'#fff0dc',420,2.5); C=[(sib(i),x,y) for i,x,y in((0,.02,-7.6),(1,.55,-8.1),(2,-.5,-8.4),(3,.1,-9.1),(4,.6,-9.8),(5,-.45,-10.0),(6,.05,-10.8))]; c=camera(48); cm=cam_move(c,(.5,-2.6,.75),(.35,-2.8,.85),(0,-8,.75),(0,-7.6,.72),D,.01)
    def f(t):
        cm(t)
        for n,(a,x,y) in enumerate(C): ph=t*5.2+n*1.9; a.pose(x=x,y=y+t*.62,z=-.31+.018*abs(sin(ph)),yaw=pi,t=t+n,side=.025*sin(ph),head=(-.10,.06*sin(t+n),0),hl=(.25,-.03-.07*sin(ph),.0),hr=(-.25,-.03+.07*sin(ph),.0),feet=((.1,-.17*sin(ph),.055+.07*max(0,cos(ph))),(-.1,.17*sin(ph),.055+.07*max(0,-cos(ph)))),brow=.7,curve=-.5,eye=.75)
    return f
ROWS=[(MARK,-.36,1.45,.05),(CAROL,.42,1.5,-.1),(PETE,-.95,2.1,.15),(DIANE,.02,2.15,0),(WALT,.95,2.2,-.15),(JUNE,-.45,2.8,.05),(SAM,.5,2.85,-.05)]
def k2(D,talk):
    wakelight(1.1); light('AREA',(.4,-1.4,2.7),(0,1.8,1.2),'#fff0dc',70,.8); g=crowd(ROWS); e=Char('ellie'); c=camera(38); cm=cam_move(c,(0,-3.6,1.2),(0,-4.4,1.22),(0,.6,1.12),(0,.6,1.12),D)
    def f(t): cm(t); g(t); e.pose(x=-.62,y=.35,yaw=.1,t=t,hl=(.07,-.18,.2),hr=(-.07,-.18,.2),head=(-.2,.1,0),brow=.9,curve=-.7,eye=.6)
    return f
def k3(D,talk):
    inside(); d=sib(DIANE); m=sib(MARK); w=sib(WALT); c=camera(46); cm=cam_move(c,(.2,4.4,1.45),(.15,4.2,1.45),(-.02,2.2,1.28),(-.02,2.2,1.3),D)
    def f(t): cm(t); d.pose(x=.36,y=2.2,yaw=pi+.75,t=t,hl=(.08,-.2,.2),hr=(-.10,-.28,.32+.1*talk(t)),head=(.02,.15,0),talk=talk(t),brow=-.4,curve=-.5,eye=.8,px=-.5); m.pose(x=-.42,y=2.3,yaw=pi-.35,t=t,head=(-.1,-.3*ease(t,D*.5,D*.8),0),brow=.2,curve=-.5,eye=.7,px=.4); w.pose(x=.1,y=1.2,yaw=pi,t=t,**SAD)
    return f
def k4(D,talk):
    inside(); m=sib(MARK); d=sib(DIANE); w=sib(JUNE); c=camera(48); cm=cam_move(c,(-.15,4.1,1.42),(-.1,3.8,1.42),(-.12,2.1,1.3),(-.12,2.1,1.32),D)
    def f(t): cm(t); q=sin(t*6); m.pose(x=-.12,y=2.1,yaw=pi-.2,t=t,hl=(.36,-.22,.36+.05*q),hr=(-.36,-.22,.36-.05*q),head=(.05,-.2+.1*sin(t*3),0),talk=talk(t),brow=-.7,curve=-.6); d.pose(x=.75,y=1.5,yaw=pi+.5,t=t,**dict(SAD,brow=-.2)); w.pose(x=-.9,y=1.2,yaw=pi-.3,t=t+1,**SAD)
    return f
def k5(D,talk):
    inside(); m=sib(MARK); c=camera(37); cm=cam_move(c,(-.75,3.6,1.3),(-.65,3.4,1.28),(.32,.9,1.05),(.28,.9,1.05),D)
    def f(t): cm(t); u=ease(t,.6,D*.8); h=ease(t,.3,.8)*(1-ease(t,1.5,1.9)); m.pose(x=.70-.06*u,y=.95,yaw=pi+1.0,t=t,hr=V((-.25,-.03,-.02)).lerp(V((-.08,-.27,.66)),h),hl=V((.25,-.03,-.02)).lerp(V((.34,-.26,.36)),u),head=(-.05-.1*h,-.2,0),talk=talk(t),brow=.2,curve=-.5,eye=.55)
    return f
def k6(D,talk): return A.a1(D,talk)
def k7(D,talk): return A.a2(D,talk)
def k8(D,talk):
    wakelight(); m=sib(MARK); c=camera(48); sky('snow',.4,'#b9b0a4'); cm=cam_move(c,(-.35,-.05,.85),(-.3,-.15,.88),(.05,-1.9,1.30),(.05,-1.9,1.32),D); light('AREA',(-1.4,.0,2.6),(0,-1.8,1.2),'#fff0dc',60,.9)
    def f(t): cm(t); m.pose(x=.05,y=-1.9,yaw=pi-.1,z=-.06,t=t,hl=(.24,-.05,0),hr=(-.18,-.34,.46+.03*sin(t*9)),lean=.10,head=(-.10,.05,0),talk=talk(t),brow=-.9,curve=-.7,py=.4)
    return f
def k9(D,talk): return A.a3(D,talk)
def l1(D,talk):
    wakelight(); e=Char('ellie'); m=sib(MARK); c=camera(36); cm=cam_move(c,(-1.0,-3.6,1.1),(-.9,-3.3,1.1),(-.08,-.7,.95),(-.05,-.7,.98),D)
    def f(t): cm(t); d=1-ease(t,.35,1.0)+0; j=ease(t,1.0,1.35); q=max(0,d); p=ease(t,D-1.9,D-1.4); m.pose(x=.55,y=-.9,yaw=-.95,t=t,head=(-.18,-.15,0),brow=.5,curve=-.5,eye=.8,py=.5); e.pose(x=-.42,y=-.95,z=0,yaw=.45,t=t,lean=.25*q,hl=V((.14,-.24,.18)).lerp(V((.30,-.20,.52+.03*sin(t*9))),j),hr=V((-.14,-.24,.18)).lerp(V((-.32,-.14,.30)),j),head=(.14,.25,0),talk=talk(t),**crying(brow=-.4,py=-.4,px=.4,eye=1))
    return f
def l2(D,talk):
    wakelight(); a=sib(CAROL); g=crowd([(PETE,-.75,1.9,.2),(DIANE,.75,1.85,-.2),(WALT,.35,2.6,0)]); c=camera(50); cm=cam_move(c,(.1,-2.35,1.26),(.06,-2.1,1.27),(0,-.1,1.24),(0,-.1,1.25),D); chairless=0
    def f(t): cm(t); g(t); a.pose(x=0,y=-.12,t=t,hl=(.05,-.22,.22),hr=(-.05,-.23,.2),head=(-.1,.04,0),talk=talk(t),tear=.8,brow=1,curve=-.6,eye=.75,py=.4)
    return f
def l3(D,talk):
    inside(); e=Char('ellie'); m=sib(MARK); a=sib(CAROL); c=camera(38); cm=cam_move(c,(.25,4.3,1.25),(.2,4.0,1.22),(.05,1.8,1.0),(.05,1.8,1.0),D)
    def f(t): cm(t); m.pose(x=-.62,y=2.6,yaw=.45,t=t,**SAD); a.pose(x=.80,y=2.5,yaw=-.5,t=t,**SAD); e.pose(x=.05,y=1.7,yaw=pi,t=t,lean=.08,hl=(.32,-.12,.30+.05*sin(t*10)),hr=(-.32,-.12,.30-.05*sin(t*10)),head=(.16,.15*sin(t*4),0),talk=talk(t),**crying(brow=-.6,py=-.4,eye=1))
    return f
def l4(D,talk):
    wakelight(); g=crowd([(JUNE,-.85,2.3,.2),(PETE,.9,2.2,-.2),(DIANE,0,2.8,0)]); e=Char('ellie'); c=camera(44); cm=cam_move(c,(-.3,-2.1,.90),(-.2,-1.75,.92),(0,.2,.88),(0,.2,.93),D)
    def f(t): cm(t); g(t); u=ease(t,D*.40,D*.55); e.pose(x=0,y=-.05,t=t,hl=V((.22,-.2,.16)).lerp(V((.07,-.17,.32)),u),hr=V((-.22,-.2,.16)).lerp(V((-.07,-.17,.32)),u),head=(.08-.05*u,.12*sin(t*6)*(1-u),0),talk=talk(t),**crying(brow=-.3+1.2*u,eye=1-.15*u))
    return f
def l5(D,talk):
    inside(); e=Char('ellie'); p=paper(0,0,0,0,True,.60); c=camera(44); cm=cam_move(c,(.1,3.75,.98),(.05,3.3,.94),(0,1.4,.82),(0,1.4,.80),D)
    def f(t): cm(t); s=.01*sin(t*17); e.pose(y=1.4,yaw=pi,t=t,hl=(.19,-.25,.27+s),hr=(-.19,-.25,.27+s),head=(.06,0,0),talk=talk(t),**crying(brow=.7,eye=.95)); tilt(p,(0,1.72,.46+s),(pi/2,0,pi))
    return f
def l6(D,talk):
    wakelight(); e=Char('ellie'); m=sib(MARK); g=crowd([(DIANE,-.75,1.9,.2),(PETE,.0,2.4,0)]); c=camera(44); cm=cam_move(c,(-.7,-2.7,1.05),(-.6,-2.4,1.05),(.05,-.2,.98),(.05,-.2,1.0),D)
    def f(t): cm(t); g(t); k=sin(t*9)*(1-ease(t,1.6,2.2)); u=ease(t,1.6,2.3); m.pose(x=.42,y=-.1,yaw=-1.15,t=t,hl=V((.25,-.03,-.02)).lerp(V((.16,-.32,.10)),u),head=(-.30,-.1,0),brow=1,curve=-.7,eye=.6,py=.7); e.pose(x=-.16,y=-.35,yaw=1.0,t=t,lean=.12+.08*u,hl=(.10,-.26-.04*k,.34),hr=(-.10,-.26+.04*k,.34),head=(.10-.3*u,.05,0),talk=talk(t),**crying(brow=.7,eye=.9-.8*u,py=-.3))
    return f
def l7(D,talk):
    inside(); e=Char('ellie'); c=camera(46); cm=cam_move(c,(-.10,3.1,.98),(-.14,2.75,.92),(-.26,.7,.72),(-.30,.7,.70),D)
    def f(t): cm(t); u=ease(t,D-1.7,D-.7); e.pose(x=-.66,y=.68,z=-.14,yaw=pi/2+.35,t=t,lean=.10+.12*u,hl=(.14,-.33,.36),hr=(-.12,-.35,.36),head=(-.02-.22*u,.30,.05+.16*u),talk=talk(t),feet=((.1,.16,.1),(-.1,.16,.1)),**crying(brow=1,eye=.85-.8*u,px=.2))
    return f
# ================================================================== the list is finished
def m1(D,talk):
    inside(.7); c=camera(44); K=[(sib(i),x,y) for i,x,y in((DIANE,.42,2.2),(MARK,-.26,2.1),(CAROL,-.95,2.5),(WALT,1.0,2.8))]; cm=cam_move(c,(.55,4.6,1.4),(.15,4.6,1.4),(.15,2.2,1.22),(-.15,2.2,1.22),D)
    def f(t):
        cm(t)
        for n,(a,x,y) in enumerate(K): a.pose(x=x,y=y,yaw=pi,t=t+n,hl=(.05,-.2,.18),hr=(-.05,-.21,.16),head=(-.34,.08*sin(t*.5+n),0),brow=.9,curve=-.7,eye=.35,py=.8,tear=.5 if n in(0,2) else 0)
    return f
def m2(D,talk):
    wakelight(); g=crowd(ROWS); e=Char('ellie'); c=camera(38); cm=cam_move(c,(0,-3.3,1.15),(0,-4.6,1.25),(0,.5,1.02),(0,.5,1.1),D)
    def f(t): cm(t); g(t,head=(-.32,0,0),eye=.35); e.pose(x=0,y=-.05,z=-.12,yaw=pi,t=t,lean=.4,hl=(.13,-.36,.33),hr=(-.13,-.36,.33),head=(-.3,0,.03*sin(t*7)),feet=((.1,.16,.1),(-.1,.16,.1)))
    return f
def m3(D,talk):                                       # her hand ticks every empty box
    house('pinksnow',listing=False,field=False,chair_at=False); sky('pinksnow',.26,'#9a7a80'); light('SPOT',(-.5,1.7,2.4),(-1.1,.08,1.4),'#ffd6a0',34,.08,55); light('AREA',(-2,1.1,1.4),(-1.1,.08,1.4),'#ff9f78',7,.5); PP=[plane(.62/1.4,.62,mat('#ffffff',.8,tex=handlist(True,done=n),uv=True),-1.1,.075,1.45,(pi/2,0,pi)) for n in range(8)]
    k=CAST['ellie']; h=ball(.040,mat(k['skin'],.6)); a=tube(mat(k['skin'],.6),.026,.023); sl=tube(mat(k['sleeve'],.85),.05,.045); p=tube(mat('#d24a32',.4),.0065,.0065); tip=tube(mat('#2a1b14',.5),.005,.0015); c=camera(50); T0,T1=.35,D-1.5
    def f(t):
        q=clamp((t-T0)/(T1-T0))*7; i=min(6,int(q)); u=q-i if q<7 else 1; n=0 if t<T0 else min(7,i+(u>.55 or q>=7))
        for m,o in enumerate(PP): o.hide_render=m!=n
        z=lambda r:1.45+.62*(.5-(390+105*r)/1400); X=-1.1+(.5-.868)*.443; r=i+(ease(u,.75,1.) if i<6 else 0); w=clamp((u-.3)/.4); dx=.0 if w in(0,1) else (-.012+.03*w); dz=0 if w in(0,1) else .018*abs(w-.35)*2-.008; off=.22*ease(t,D-1.1,D-.5)+.12*(1-ease(t,0,T0)); b=V((X-dx-off,.088,z(r)+dz-off*.8)); H=b+V((-.055,.075,-.075)); span(tip,b,b+(H-b)*.12); span(p,b+(H-b)*.12,b+(H-b)*1.55); h.matrix_world=M.Translation(H); E1=H+V((-.13,.10,-.20)); span(a,H,E1); span(sl,E1,E1+V((-.08,.06,-.13)))
        v=ease(t,.1,D-1.2); aim(c,(-1.12,1.34-.14*v,1.50-.09*v),(-1.12,.08,1.50-.13*v))
    return f
def m4(D,talk):
    house('pinksnow',extra=True,hour=(5,50)); sky('pinksnow',.24,'#9a7a70'); sundisc('#ffdf9a',-1.4,8,2.6); shaft('#ffb870',.12,0,.2,1.2,2.8,3); light('AREA',(0,-1.9,1.8),(-.3,1.3,.6),'#ffba80',140,1); light('AREA',(1.2,3.8,2.2),(-.3,.8,.8),'#ffcfa8',45,.8); e=Char('ellie'); c=camera(42); cm=cam_move(c,(.45,3.4,1.05),(.38,3.15,1.03),(-.36,.8,.86),(-.38,.8,.88),D)
    def f(t): cm(t); u=ease(t,D-1.0,D-.4); e.pose(x=-.58,y=.85,yaw=pi-.55,t=t,hl=(.28,-.06,.30),hr=(-.2,-.03,.02),head=(-.02,.55,.08),talk=talk(t),tear=.35,brow=.6,curve=.25+.3*u,px=.4,py=.2,eye=.95)
    return f
def m5(D,talk):
    house('pinksnow',extra=True); sky('pinksnow',.28,'#9a7a70'); deco(.8); light('AREA',(-1.7,-2.4,2.0),(-.2,.4,.8),'#ffc48c',110,.8); e=Char('ellie'); c=camera(42); cm=cam_move(c,(.35,-1.95,1.0),(.30,-1.7,1.0),(-.42,.5,.86),(-.42,.5,.90),D)
    def f(t): cm(t); e.pose(x=-.60,y=.30,yaw=.25,t=t,hl=(.32,.10,.34),hr=(-.2,-.03,.02),head=(-.02,.35,.08),talk=talk(t),tear=.5,brow=.8,curve=.35,px=.5,py=.3,eye=.9)
    return f
# ------------------------------------------------------------------ fireworks: glowing streaks that open, fall and fade
class Burst:
    def __init__(s,p,t0,R,c,n=110,seed=1):
        r=random.Random(seed); vs=[];fs=[]
        for i in range(n):
            d=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*r.uniform(.72,1.0); o=d.cross(V((.3,1,.2))).normalized()*.011; a=d*r.uniform(.45,.62); b=len(vs); vs+=[a,d+o,d-o,d*1.03]; fs+=[(b,b+1,b+3),(b,b+3,b+2)]
        s.m=mat(c,1,emit=1).copy(); s.o=obj('burst',vs,fs,s.m,smooth=False); s.p=V(p); s.t0=t0; s.R=R; s.e=s.m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; s.m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
        s.l=light('POINT',p,(0,0,0),c,0,2.)
    def at(s,t,k=1.):
        u=t-s.t0; on=0<u<2.1; s.o.hide_render=not on; g=max(0,1-u/2.1) if on else 0; q=s.R*(1-math.exp(-max(0,u)*3.2)); s.o.scale=(max(q,.01),)*3; s.o.location=s.p-V((0,0,.55*max(0,u)**2)); s.e.default_value=9*g**1.5*(.85+.15*sin(u*60)); s.l.data.energy=k*g**2
def show(z=15,y=-46,s=1.,w=8,t0=0,n=9):
    r=random.Random(4); C=['#ffd27a','#ff7f6a','#8fd0ff','#ffe9b0','#c79aff','#8ff0b0']; return [Burst((r.uniform(-w,w),y+r.uniform(-4,4),z+r.uniform(-3.5,4)),t0+i*.36+r.uniform(0,.2),r.uniform(3.2,5.2)*s,C[i%6],seed=i) for i in range(n)]
def stars(n=160,y=-90):
    r=random.Random(2); vs=[];fs=[]
    for i in range(n): x,z,q=r.uniform(-60,60),r.uniform(6,80),r.uniform(.05,.14); b=len(vs); vs+=[(x-q,y,z),(x,y,z-q),(x+q,y,z),(x,y,z+q)]; fs.append((b,b+1,b+2,b+3))
    obj('stars',vs,fs,mat('#dfe8ff',1,emit=1.2),smooth=False)
def n1(D,talk):                                       # the photo everyone waited for
    house('snownight',extra=True); sky('snownight',.32,'#4a5aa0'); deco(1.2); light('AREA',(-1.8,-4.6,2.8),(0,0,1),'#ffd9b0',190,1.2); F=light('AREA',(1.8,-5,4),(0,0,1),'#ff9f80',0,1.5); K=[(MARK,-.72,-.35,.05),(CAROL,.66,-.35,-.05),(DIANE,1.22,-.30,-.1),(PETE,-1.28,-.30,.1)]; g=[(sib(i),x,y,a) for i,x,y,a in K]; h=[(sib(i),x,y,a) for i,x,y,a in((WALT,-.40,1.3,0),(JUNE,.40,1.3,0),(SAM,0,1.75,0))]; e=Char('ellie'); stool(-.05,-.75); c=camera(38); cm=cam_move(c,(0,-5.6,1.2),(0,-5.1,1.2),(0,0,1.08),(0,0,1.08),D)
    def f(t):
        cm(t); k=abs(sin(t*2.6)); F.data.energy=140*k; F.data.color=(1,.55+.3*sin(t*3),.5+.4*cos(t*2.3))
        for n,(a,x,y,w) in enumerate(g): a.pose(x=x,y=y,yaw=w,t=t+n,hl=(.07,-.19,.18),hr=(-.07,-.2,.16),head=(.0,-.12*(1 if x>0 else -1),0),brow=.6,curve=.25,eye=.85)
        for n,(a,x,y,w) in enumerate(h): a.pose(x=x,y=y,z=.18,t=t+n,brow=.6,curve=.2,eye=.85)
        e.pose(x=-.05,y=-.75,sit=.31,t=t,hl=(.10,-.24,.09),hr=(-.10,-.24,.09),head=(.08,0,0),curve=.55,brow=.5,py=-.3)
    return f
def backs(sp=1.):
    ch=chair(0,-1.0,yaw=0); C=[(sib(i),x,y) for i,x,y in((CAROL,.95,-1.15),(MARK,-.98,-1.1),(PETE,-1.6,-1.4),(DIANE,1.55,-1.4))]; e=Char('ellie'); return C,e
def n2(D,talk):
    outside(9000,snow=True); snowfall(700); fullmoon(8.5,-60,27,3.8); sky('snownight',.18,'#4a5aa0'); C,e=backs(); B=show(12.5,-44,.95,7.5,0,13); box(5,3.4,.12,mat('#8d7a63',.8,tex=wood('porch','#8c6b49',5,.12,.35,seed=3),scale=.5),0,-.6,-.14); light('AREA',(0,2.4,2.3),(0,-1.2,.8),'#ffb878',26,1); c=camera(30); cm=cam_move(c,(0,2.6,1.05),(0,2.3,1.0),(0,-4,2.1),(0,-4,2.35),D)
    def f(t):
        cm(t); [b.at(t+.35,9000) for b in B]
        for n,(a,x,y) in enumerate(C): a.pose(x=x,y=y,t=t+n,head=(.28,.1*(1 if x<0 else -1),0))
        e.pose(x=-.50,y=-.95,t=t,hl=(.30,-.06,.26),head=(.32,.1,0))
    return f
def nightporch(): evening(); stool(-.66,-.40)
def n3(D,talk):
    nightporch(); e=Char('ellie'); a=sib(CAROL); c=camera(36); cm=cam_move(c,(.7,-3.2,1.25),(.6,-3.0,1.22),(-.30,.1,1.0),(-.30,.1,1.0),D)
    def f(t): cm(t); a.pose(x=.12,y=1.25-.0*t,yaw=-.35,t=t,hl=(.25,-.03,0),hr=(-.10,-.24,.26),head=(-.12,-.35,0),talk=talk(t),brow=.6,curve=.1,py=.5,px=-.4); two(e,t,yaw=.1,head=(.02,.5*ease(t,D*.6,D),0),curve=.1,brow=.4)
    return f
def n4(D,talk):
    nightporch(); e=Char('ellie'); a=sib(CAROL); c=camera(50); cm=cam_move(c,(-.35,-2.45,.98),(-.38,-2.15,.98),(-.36,0,.92),(-.40,0,.94),D); focus(c,3,2.0)
    def f(t): cm(t); s=ease(t,1.4,2.1); a.pose(x=.12,y=1.25,yaw=-.35,t=t,head=(-.15,-.3,0),brow=.8,curve=-.1,py=.5); two(e,t,yaw=.15,head=(.02+.05*s,.35-.5*s,0),talk=talk(t),curve=.5-.1*s,brow=.5,px=.3*(1-s),eye=.95)
    return f
# ================================================================== your turn
def o1(D,talk): 
    f=A.c5(D+2,talk,name='Grandpa',letter='G'); return f
def desk():
    room('#33485a','#2c2a33',seed=21); world('#0a1220','#0a1220',.35,'#4a6488'); T=DARK(); box(1.7,.05,1.3,mat('#0c1630',.2),0,1.235,1.35); r=random.Random(5); [cyl(r.uniform(.03,.07),.004,mat(r.choice(['#ffb45a','#ff7f5a','#7fd0c0','#ffe0a0','#8fb0ff']),1,emit=r.uniform(.5,1.5)),r.uniform(-.78,.78),1.205,r.uniform(1.4,2.5),rot=(pi/2,0,0),n=18) for _ in range(46)]; [box(.05,.06,1.36,T,x,1.2,1.32) for x in(-.86,0,.86)]; [box(1.8,.06,.06,T,0,1.2,z) for z in(1.32,2.65)]
    box(2.6,.8,.05,mat('#7a4526',.3,tex=wood('tab','#8a4c26',5,.12,.45,seed=21),scale=.7,bump=.1),0,-.55,.75); real.model('classic_laptop',-.62,-.45,.8,pi+.35,s=.62); real.model('potted_plant_04',.62,-.35,.8,s=1.) ; real.model('steel_frame_shelves_01',-1.75,1.0,0,s=1.); real.model('decorative_book_set_01',-1.75,.98,1.12,s=.36); lamp(.95,-.4,.8,1.2); light('AREA',(-.5,-.55,1.05),(0,.1,1.3),'#9fc8ff',7,.35); light('AREA',(1.4,-1.8,2.2),(0,.1,1.1),'#ffcf9a',62,.7); light('AREA',(-1.7,-.6,2.2),(0,.1,1.2),'#6f9fe0',35,.7)
def o2(D,talk):
    desk(); a=Char('nina'); p=phone(None,False); tilt(p,(.42,-.55,.81),(-pi/2,0,-.3)); c=camera(44); cm=cam_move(c,(.3,-2.6,1.4),(.25,-2.45,1.4),(0,.05,1.18),(0,.05,1.18),D)
    def f(t): cm(t); u=ease(t,.15,.55); v=ease(t,.6,1.1); h=V((.12,-.34,.30)).lerp(V((.36,-.42,.27)),v); a.pose(y=.1,sit=.46,t=t,hl=h,hr=(-.18,-.36,.29+.01*sin(t*15)*(1-u)),head=(-.16,.0-.45*0+.42*u,0),px=.4*u,py=.7,bh=.4*u,curve=.05+.3*v,brow=.1)
    return f
def o3(D,talk):
    desk(); a=Char('nina'); p=phone(None,False); a.hold('p',p,1); tilt(p,(-.03,0,.055),(0,.15,-pi/2)); c=camera(50); cm=cam_move(c,(.1,-2.3,1.4),(.05,-2.05,1.38),(0,.05,1.24),(0,.05,1.26),D)
    def f(t): cm(t); a.pose(y=.1,sit=.46,t=t,hl=EAR,hr=(-.2,-.34,.29),head=(.05-.08*ease(t,1.1,1.5),.05,.08),talk=talk(t),curve=1,bh=.5,brow=.2,blush=.8)
    return f
def o4(D,talk):
    house('dusk',chair_at=False,listing=False,hour=(6,10)); chair(0,.62,seat='#3f7a6a'); sky('dusk',.3,'#8a6a80'); deco(1.2); light('AREA',(-1.9,-2.4,2.0),(0,.6,1),'#ffd2a4',115,.8); g=Char('other'); gphone(g); p=paper(.0,.0,0,0,False,.4); p.data.materials[0]=mat('#ffffff',.8,tex=handlist(False,done=1,kids=['Nina','Ben','Tess','Leo'],title='NEW YEAR'),uv=True); pc=cyl(.009,.17,mat('#d24a32',.4),n=10); g.hold('pc',pc,-1); tilt(pc,(0,-.04,-.05),(.9,0,0)); c=camera(46); cm=cam_move(c,(-.25,-2.0,1.25),(-.2,-1.75,1.22),(0,.5,1.12),(0,.5,1.12),D)
    def f(t): cm(t); seated(g,t,hl=EAR,hr=(-.16,-.33,.24+.012*sin(t*9)*(t<1)),head=(.06+.03*sin(t*5),.05,.08),eye=.35,squint=.5,mouth=.45,curve=1,brow=.4,bh=.5); tilt(p,(.05,.22,.80),(.95,0,.1))
    return f
def o5(D,talk):
    f0=A.b8(D,talk,snow=True); snowfall(900,y0=-16,y1=-5.2,h=7); fullmoon(-7.5,-66,40,4.4); 
    for o in list(bpy.data.objects):
        if o.type=='LIGHT' and o.data.type in('SUN','AREA'): o.data.energy*=.10
    for n in('ball',): pass
    sky('night',.30,'#4a5aa0'); [bpy.data.objects.remove(o) for o in A.SUN]; B=show(13.5,-40,.85,6.5,0,18); C=[(Char('grandpa' if 0 else n,**k),x,y) for n,k,x,y in(('ellie',{},-.55,-13.4),)]
    c=bpy.context.scene.camera; c.data.lens=30
    def f(t):
        u=ease(t,0,D); aim(c,(1.0-.3*u,-4.2-.9*u,1.5),(0,-17,4.1)); [b.at(t+.5,16000) for b in B]
        for a,x,y in C: a.pose(x=x,y=y,z=-.32,t=t,head=(.4,0,0))
    return f
SHOTS={k:v for k,v in list(globals().items()) if len(k)==2 and k[0] in 'ijklmno' and k[1].isdigit()}
