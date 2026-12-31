"""draws family.jpg, the group portrait that hangs on Grandpa's wall"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from shots import *; import lib
lib.reset(); outside(9000); sky('gold',.8,'#fff0dc'); light('AREA',(-2,-7,3.2),(0,-3.6,1),'#fff0d8',330,1.4)
C=[('grandpa',{},-.17,-3.45,0),('ellie',{},.27,-3.95,-.05),('mark',{},-.80,-3.35,.1),('carol',{},.78,-3.3,-.1),('pete',{'shades':0},-1.36,-3.1,.15),('diane',{},1.34,-3.1,-.15),('guest',dict(top=('button','#5a7a4a','#f0e8d8','#3a5230'),sleeve='#5a7a4a',seed=61),-.50,-2.75,0),('mark',dict(top=('stripe','#c98a3a','#f6ead0'),sleeve='#c98a3a',hair=('swept','#2a1a14'),seed=62),.26,-2.75,0),('nina',{},.98,-2.6,-.1)]
for n,k,x,y,a in C: c=Char(n,**k); c.pose(x=x,y=y,yaw=pi*0+a,z=-.30+(.42 if y>-3 else 0),t=.9,curve=1,bh=.25,head=(.02,0,.05*(1 if x>0 else -1)))
c=camera(32); aim(c,(0,-6.9,1.05),(0,-3.4,.83)); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.render.resolution_x=840; s.render.resolution_y=616; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.75; s.render.image_settings.file_format='JPEG'; s.render.filepath=os.path.dirname(os.path.abspath(__file__))+'/family.jpg'; c.data.sensor_fit='HORIZONTAL'; bpy.ops.render.render(write_still=True)
