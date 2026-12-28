"""First frames for the photoreal version (Z-Image-Turbo, Apache-2.0). WORK=dir; one heavy model in memory at a time.
images.py enc | images.py gen W H STEPS shot,shot seed,seed | images.py dec"""
import os,sys,time,glob,torch
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import real
from diffusers import ZImagePipeline,ZImageTransformer2DModel,AutoencoderKL,FlowMatchEulerDiscreteScheduler as Sch
os.chdir(os.environ['WORK']); os.makedirs('img',exist_ok=True); torch.set_num_threads(4); torch.set_grad_enabled(False); M='models/zit'; t0=time.time(); mode=sys.argv[1]
if mode=='enc':
    from transformers import AutoTokenizer,AutoModel
    te=AutoModel.from_pretrained(M,subfolder='text_encoder',dtype=torch.bfloat16).eval(); p=ZImagePipeline(scheduler=None,vae=None,text_encoder=te,tokenizer=AutoTokenizer.from_pretrained(M,subfolder='tokenizer'),transformer=None)
    torch.save({k:[x.clone() for x in p._encode_prompt(real.prompt(k),device='cpu',max_sequence_length=512)] for k in real.SHOTS},'embeds.pt'); print('encoded',round(time.time()-t0))
if mode=='gen':
    W,H,n=map(int,sys.argv[2:5]); ids=list(real.SHOTS) if sys.argv[5]=='all' else sys.argv[5].split(','); d=torch.load('embeds.pt')
    tr=ZImageTransformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True); vae=AutoencoderKL.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32)
    p=ZImagePipeline(scheduler=Sch.from_pretrained(M,subfolder='scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr); p.set_progress_bar_config(disable=True); print('loaded',round(time.time()-t0),flush=True)
    for s in map(int,sys.argv[6].split(',')):
        for k in ids:
            f=f'img/{k}_{s}'
            if os.path.exists(f+'.pt'): continue
            t=time.time(); torch.save(p(prompt=None,prompt_embeds=[x.to(torch.bfloat16) for x in d[k]],negative_prompt_embeds=[],width=W,height=H,num_inference_steps=n+1,guidance_scale=0.,generator=torch.Generator().manual_seed(s),output_type='latent').images,f+'.pt'); print(k,s,round(time.time()-t),'s',flush=True)
if mode in('gen','dec'):
    from diffusers.image_processor import VaeImageProcessor
    if mode=='gen': del p,tr
    else: vae=AutoencoderKL.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32)
    for f in sorted(glob.glob('img/*.pt')):
        if not os.path.exists(f[:-3]+'.png'): VaeImageProcessor(vae_scale_factor=16).postprocess(vae.decode(torch.load(f).float()/vae.config.scaling_factor+vae.config.shift_factor,return_dict=False)[0],output_type='pil')[0].save(f[:-3]+'.png'); print('decoded',f,flush=True)
