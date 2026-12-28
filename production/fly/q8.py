"""int8 linear layers for big transformers on a CPU with VNNI.
Weights per output channel, inputs per token; the NF input channels with the largest values stay in float32 (chosen on the first call)."""
import torch,gc
torch.backends.quantized.engine='onednn'
import torch.ao.nn.quantized.dynamic as D
NF=32; TWO=(); RR=False
class Q(torch.nn.Module):
    def __init__(s,c,two=False): super().__init__(); s.two=two; s.w=c.weight.data; s.b=None if c.bias is None else c.bias.data.float(); s.l=None; s.weight=torch.zeros(1)
    def prep(s,a):
        v=a.reshape(-1,a.shape[-1]).abs(); v=v/v.amax(-1,keepdim=True).clamp_min(1e-9); s.i=v.amax(0).topk(NF).indices.sort().values
        w=s.w.float().clone(); s.f=w[:,s.i].contiguous(); w[:,s.i]=0; k=(w.abs().amax(1)/127).clamp_min(1e-9)
        q=torch.quantize_per_channel(w,k.double(),torch.zeros(len(k),dtype=torch.int64),0,torch.qint8)
        s.l=D.Linear(w.shape[1],w.shape[0],bias_=False); s.l.set_weight_bias(q,None); s.w=None
    def forward(s,x):
        a=x.float()
        if s.l is None: s.prep(a)
        h=a[...,s.i]; a=a.index_fill(-1,s.i,0.); k=a.abs().amax(-1,keepdim=True).clamp_min(1e-9); a.div_(k); f=lambda v:torch.ops.quantized.linear_dynamic(v,s.l._packed_params._packed_params,RR)
        if s.two: hi=(a*63).round_().div_(63); y=f(hi).add_(f(a.sub_(hi).mul_(126)),alpha=1/126)      # second pass carries the rounding error of the first
        else: y=f(a)
        y=y.mul_(k).add_(torch.nn.functional.linear(h,s.f))
        return y if s.b is None else y.add_(s.b)
def q8(m,keep=()):
    n=0
    for name,mod in list(m.named_modules()):
        for cn,c in list(mod.named_children()):
            full=f'{name}.{cn}'.strip('.')
            if type(c) is torch.nn.Linear and not any(k in full for k in keep) and min(c.weight.shape)>=512: setattr(mod,cn,Q(c,any(k in full for k in TWO))); n+=1
    for p in m.parameters(): p.data=p.data.float()
    for b in m.buffers():
        if b.dtype==torch.bfloat16: b.data=b.data.float()
    gc.collect(); print('int8 layers',n,flush=True); return m
