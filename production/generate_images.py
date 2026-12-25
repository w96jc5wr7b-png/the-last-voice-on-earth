import torch,sys,time,os,gc
from diffusers import ZImagePipeline,ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler as S
torch.set_num_threads(4)
M='models/zit'; W,H,steps,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; os.makedirs(out,exist_ok=True)
ids=sys.argv[5].split(','); seeds=[int(x) for x in sys.argv[6].split(',')] if len(sys.argv)>6 else [7]
d=torch.load('embeds.pt'); t=time.time()
tr=ZImageTransformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True)
vae=AutoencoderKL.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32)
pipe=ZImagePipeline(scheduler=S.from_pretrained(M,subfolder='scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr)
pipe.set_progress_bar_config(disable=True)
print('loaded',time.time()-t,flush=True)
for k in ids:
  for s in seeds:
    fn=f'{out}/{k}_{s}.png'
    if os.path.exists(fn): continue
    t=time.time()
    lat=pipe(prompt=None,prompt_embeds=[x.to(torch.bfloat16) for x in d[k]],negative_prompt_embeds=[],width=W,height=H,num_inference_steps=steps+1,guidance_scale=0.0,generator=torch.Generator().manual_seed(s),output_type='latent').images
    with torch.inference_mode():
        z=lat.float()/vae.config.scaling_factor+vae.config.shift_factor
        im=vae.decode(z,return_dict=False)[0]
    pipe.image_processor.postprocess(im,output_type='pil')[0].save(fn)
    print(fn,round(time.time()-t),flush=True)
