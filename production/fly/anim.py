"""Image-to-video with FastWan 2.2 TI2V-5B (Apache-2.0, 3-step distilled), one heavy model in memory at a time.
animate.py enc JOBS.json            text prompts -> vid/*.txt.pt
animate.py gen JOBS.json W H   first frame + prompt -> vid/*.lat.pt
animate.py dec JOBS.json            latents -> vid/*.mp4 (24 fps)
JOBS: {"name": {"image": path, "prompt": text, "seed": 1, "frames": 81}}"""
import warnings;warnings.filterwarnings('ignore')
from q8 import q8
import torch,sys,json,os,time,numpy as np,gc
torch.set_num_threads(4); torch.set_grad_enabled(False)
M='models/wan'; mode=sys.argv[1]; J=json.load(open(sys.argv[2])); os.makedirs('vid',exist_ok=True); t0=time.time(); J={k:J[k] for k in (sys.argv[5].split(',') if len(sys.argv)>5 else J)}
def log(*a): print(*a,round(time.time()-t0),'s',flush=True)
def vae():
    from diffusers import AutoencoderKLWan
    v=AutoencoderKLWan.from_pretrained(M,subfolder='vae',torch_dtype=torch.float32); m=torch.tensor(v.config.latents_mean).view(1,-1,1,1,1); s=torch.tensor(v.config.latents_std).view(1,-1,1,1,1); return v,m,s
if mode=='enc':
    from transformers import AutoTokenizer,UMT5EncoderModel
    tok=AutoTokenizer.from_pretrained(M,subfolder='tokenizer'); te=UMT5EncoderModel.from_pretrained(M,subfolder='text_encoder',dtype=torch.bfloat16,low_cpu_mem_usage=True).eval(); st=te.encoder; st.embed_tokens.register_forward_hook(lambda m,a,o:o.float()); st.final_layer_norm.float(); [(b.register_forward_pre_hook(lambda m,a:(m.float(),None)[1]),b.register_forward_hook(lambda m,a,o:(m.bfloat16(),None)[1])) for b in st.block]; log('text encoder loaded')
    for n,j in J.items():
        i=tok(j['prompt'],max_length=256,truncation=True,return_tensors='pt'); e=te(i.input_ids,i.attention_mask).last_hidden_state
        torch.save(torch.cat([e,e.new_zeros(1,512-e.shape[1],e.shape[2])],1),f'vid/{n}.txt.pt')
    log('encoded',len(J))
if mode=='gen':
    from diffusers import WanTransformer3DModel
    from PIL import Image,ImageOps
    W,H=map(int,sys.argv[3:5]); v,m,s=vae(); cond={}
    for n,j in J.items():
        im=ImageOps.fit(Image.open(j['image']).convert('RGB'),(W,H),Image.LANCZOS); x=torch.from_numpy(np.asarray(im).copy()).permute(2,0,1)[None,:,None].float()/127.5-1
        cond[n]=((v.encode(x).latent_dist.mode().float()-m)/s)
    del v; gc.collect(); tr=q8(WanTransformer3DModel.from_pretrained(M,subfolder='transformer',torch_dtype=torch.bfloat16,low_cpu_mem_usage=True).eval(),('condition_embedder','patch_embedding','proj_out')); type(tr).dtype=property(lambda s:torch.float32); log('transformer loaded')
    warp=lambda t:5*t/(1+4*t); T=[1000*warp(t) for t in (1.,.757,.522)]; sig=lambda t:t/1000.   # distilled steps, shifted the way the model was trained
    for n,j in J.items():
        if os.path.exists(f'vid/{n}.lat.pt'): continue
        g=torch.Generator().manual_seed(j.get('seed',1)); c=cond[n]; f=(j.get('frames',81)-1)//4+1; shp=(1,c.shape[1],f,c.shape[3],c.shape[4]); x=torch.randn(shp,generator=g)
        mask=torch.ones(1,1,f,*c.shape[3:]); mask[:,:,0]=0; txt=torch.load(f'vid/{n}.txt.pt').float()
        for k,t in enumerate(T):
            x=(1-mask)*c+mask*x; ts=(mask[0,0,:,::2,::2]*t).flatten()[None]
            p=tr(hidden_states=x,timestep=ts,encoder_hidden_states=txt,return_dict=False)[0].float()
            x0=x-sig(t)*p; x=x0 if k==len(T)-1 else (1-sig(T[k+1]))*x0+sig(T[k+1])*torch.randn(shp,generator=g); log(n,'step',k)
        torch.save((1-mask)*c+mask*x,f'vid/{n}.lat.pt')
if mode=='dec':
    # lightweight Wan 2.2 decoder (lightx2v/Autoencoders, Apache-2.0): seconds instead of many minutes on a CPU
    # this decoder takes raw VAE latents, so undo the normalisation the transformer uses
    import subprocess,torch.nn.functional as Fn
    cfg=json.load(open(M+'/vae/config.json')); m,s=(torch.tensor(cfg[k]).view(1,-1,1,1) for k in('latents_mean','latents_std'))
    from safetensors.torch import load_file
    w={k[8:]:v.float() for k,v in load_file('models/tae/lighttaew2_2_v2.safetensors').items() if k.startswith('decoder.')}
    def conv(x,k): return Fn.conv2d(x,w[k+'.weight'],w.get(k+'.bias'),padding=w[k+'.weight'].shape[-1]//2)
    past={}                                          # last frame seen by each block, so clips decode in small pieces
    def mem(x,i):
        h=torch.cat([x,torch.cat([past.get(i,torch.zeros_like(x[:1])),x[:-1]])],1); past[i]=x[-1:].clone()
        return Fn.relu(conv(Fn.relu(conv(Fn.relu(conv(h,f'{i}.conv.0')),f'{i}.conv.2')),f'{i}.conv.4')+x)
    def grow(x,i,n): x=conv(x,f'{i}.conv'); return x.reshape(-1,x.shape[1]//n,*x.shape[2:])
    up=lambda x:Fn.interpolate(x,scale_factor=2)
    def decode(z):                                   # z: frames, channels, h, w
        x=Fn.relu(conv(torch.tanh(z/3)*3,'1'))
        for i in(3,4,5): x=mem(x,i)
        x=conv(grow(up(x),7,1),'8')
        for i in(9,10,11): x=mem(x,i)
        x=conv(grow(up(x),13,2),'14')
        for i in(15,16,17): x=mem(x,i)
        x=conv(grow(up(x),19,2),'20'); x=torch.cat([conv(Fn.relu(c),'22') for c in x.split(8)])
        return (Fn.pixel_shuffle(x,2).clamp(0,1)*255).round().byte()
    for n in J:
        if os.path.exists(f'vid/{n}.mp4') or not os.path.exists(f'vid/{n}.lat.pt'): continue
        past.clear(); z=torch.load(f'vid/{n}.lat.pt')[0].permute(1,0,2,3)*s+m
        a=torch.cat([decode(c) for c in z.split(2)])[3:].permute(0,2,3,1).contiguous().numpy()
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{a.shape[2]}x{a.shape[1]}','-r','24','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p',f'vid/{n}.mp4'],stdin=subprocess.PIPE); p.communicate(a.tobytes()); log('decoded',n,a.shape)
