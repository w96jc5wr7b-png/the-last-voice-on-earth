"""Stage 1 (gen): denoise and save latents. Stage 2 (dec): decode with the transformer out of memory, so a 16 GB machine copes.
usage: generate_images.py gen W H STEPS OUTDIR shot,shot [seed,seed] | generate_images.py dec OUTDIR"""
import torch,sys,time,os,glob
from diffusers import ZImagePipeline,ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler as S
from diffusers.image_processor import VaeImageProcessor
torch.set_num_threads(4); M='models/zit'
if sys.argv[1]=='dec':
    out=sys.argv[2]; vae=AutoencoderKL.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32); ip=VaeImageProcessor(vae_scale_factor=16)
    for f in sorted(glob.glob(out+'/*.pt')):
        fn=f[:-3]+'.png'
        if os.path.exists(fn): continue
        with torch.inference_mode(): im=vae.decode(torch.load(f).float()/vae.config.scaling_factor+vae.config.shift_factor,return_dict=False)[0]
        ip.postprocess(im,output_type='pil')[0].save(fn); print('decoded',fn,flush=True)
    sys.exit()
W,H,steps,out=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; os.makedirs(out,exist_ok=True)
ids=sys.argv[6].split(','); seeds=[int(x) for x in sys.argv[7].split(',')] if len(sys.argv)>7 else [7]
d=torch.load('embeds.pt'); t=time.time()
tr=ZImageTransformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
vae=AutoencoderKL.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32)
pipe=ZImagePipeline(scheduler=S.from_pretrained(M,subfolder='scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr)
pipe.set_progress_bar_config(disable=True); print('loaded',round(time.time()-t),flush=True)
for s in seeds:
  for k in ids:
    fn=f'{out}/{k}_{s}.pt'
    if os.path.exists(fn): continue
    t=time.time()
    def cb(p,i,ts,kw): print(' step',i,round(time.time()-t),flush=True); return kw
    lat=pipe(prompt=None,prompt_embeds=[x.to(torch.bfloat16) for x in d[k]],negative_prompt_embeds=[],width=W,height=H,num_inference_steps=steps+1,guidance_scale=0.0,generator=torch.Generator().manual_seed(s),output_type='latent',callback_on_step_end=cb).images
    torch.save(lat,fn); print('latent',fn,round(time.time()-t),flush=True)
