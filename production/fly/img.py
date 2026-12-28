"""Pictures with FLUX.2 klein 4B (Apache-2.0). img.py enc | img.py gen W H SEED shot,shot | img.py dec"""
import torch,sys,os,time,glob,story
torch.set_num_threads(4); torch.set_grad_enabled(False); M='models/klein'; t0=time.time(); mode=sys.argv[1]
from diffusers import Flux2KleinPipeline as P,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler as S
if mode=='enc':
    from transformers import AutoTokenizer,Qwen3Model
    tok=AutoTokenizer.from_pretrained(M,subfolder='tokenizer'); te=Qwen3Model.from_pretrained('models/zit',subfolder='text_encoder',dtype=torch.bfloat16,num_hidden_layers=28,low_cpu_mem_usage=True).eval(); te.embed_tokens.register_forward_hook(lambda m,a,o:o.float()); te.norm.float(); [(b.register_forward_pre_hook(lambda m,a:(m.float(),None)[1]),b.register_forward_hook(lambda m,a,o:(m.bfloat16(),None)[1])) for b in te.layers]; print('loaded',flush=True)
    d=torch.load('emb.pt') if os.path.exists('emb.pt') else {}
    for k in (sys.argv[2].split(',') if len(sys.argv)>2 else story.SHOTS):
        p=story.full_prompt(k)
        if k in d and d[k][0]==p: continue
        d[k]=(p,P._get_qwen3_prompt_embeds(te,tok,p,max_sequence_length=512,dtype=torch.float32)); torch.save(d,'emb.pt'); print(k,round(time.time()-t0),flush=True)
    torch.save(d,'emb.pt')
if mode=='gen':
    from q8 import q8
    W,H,seed=map(int,sys.argv[2:5]); d=torch.load('emb.pt'); ks=sys.argv[5].split(',') if len(sys.argv)>5 else list(story.SHOTS); os.makedirs('im',exist_ok=True)
    tr=q8(Flux2Transformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True),('modulation','embed','norm_out','proj_out'))
    type(tr).dtype=property(lambda s:torch.float32)
    vae=AutoencoderKLFlux2.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32)
    pipe=P(scheduler=S.from_pretrained(M,subfolder='scheduler'),vae=vae,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True); pipe.set_progress_bar_config(disable=True); print('loaded',round(time.time()-t0),flush=True)
    for k in ks:
        fn=f'im/{k}_{seed}.png'
        if os.path.exists(fn): continue
        t=time.time(); im=pipe(prompt_embeds=d[k][1],width=W,height=H,num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(seed)).images[0]; im.save(fn); print(fn,round(time.time()-t),'s',flush=True)
