"""render.py WORK OUT shots|all [--at u,u | --fps 12] [--res 720] [--spp 10]   draws shots with Cycles"""
import sys,os,json,time,argparse; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,numpy as np,lib,importlib,mood; shots=importlib.import_module('shots'+os.environ.get('PART','').replace('1',''))
a=argparse.ArgumentParser(); a.add_argument('work'); a.add_argument('out'); a.add_argument('ids'); a.add_argument('--at'); a.add_argument('--fps',type=int,default=12); a.add_argument('--res',type=int,default=720); a.add_argument('--spp',type=int,default=10); A=a.parse_args()
T=json.load(open(f'{A.work}/timeline.json')) if os.path.exists(f'{A.work}/timeline.json') else {}; os.makedirs(A.out,exist_ok=True)
for i in (list(shots.SHOTS) if A.ids=='all' else A.ids.split(',')):
    s=T.get(i,dict(dur=2.4,mouth=[])); lib.reset(); t0=time.time(); m=s['mouth']; talk=lambda t:float(np.interp(t*24,range(len(m)),m)) if m else 0.
    f=shots.SHOTS[i](s['dur'],talk); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.samples=A.spp; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_quality=os.environ.get('DENQ','BALANCED'); c.denoising_prefilter=os.environ.get('DENP','ACCURATE'); c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=1; c.transparent_max_bounces=6; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; c.use_light_tree=sum(o.type=='LIGHT' for o in bpy.data.objects)>4
    S.render.use_persistent_data=True; S.render.resolution_x=A.res; S.render.resolution_y=A.res*16//9; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.75
    mood.setup(os.environ.get('PART') or '1',i,s['dur'],f)
    ts=[float(u)*s['dur'] for u in A.at.split(',')] if A.at else [k/A.fps for k in range(int(np.ceil(s['dur']*A.fps))+1)]
    for k,t in enumerate(ts):
        p=f'{A.out}/{i}_{k:03d}.jpg'
        if os.path.exists(p) and not A.at: continue
        c.seed=7; f(t); lib.tick(t); bpy.context.view_layer.update(); S.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p)
    print('DONE',i,len(ts),f'{time.time()-t0:.0f}s',flush=True)
