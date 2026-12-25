import torch,sys,time,os
sys.path.insert(0,os.environ.get('STORY',os.path.dirname(os.path.abspath(__file__))))
import story
from diffusers import ZImagePipeline
from transformers import AutoTokenizer,AutoModel
M='models/zit'
t=time.time()
tok=AutoTokenizer.from_pretrained(M,subfolder='tokenizer')
te=AutoModel.from_pretrained(M,subfolder='text_encoder',dtype=torch.bfloat16).eval()
print('loaded',time.time()-t,flush=True)
pipe=ZImagePipeline(scheduler=None,vae=None,text_encoder=te,tokenizer=tok,transformer=None)
only=sys.argv[1].split(',') if len(sys.argv)>1 else list(story.SHOTS)
import os
f='embeds.pt'; d=torch.load(f) if os.path.exists(f) else {}
with torch.inference_mode():
    for k in only:
        p=story.STYLE+story.SHOTS[k][0]
        e=pipe._encode_prompt(p,device='cpu',max_sequence_length=512)
        d[k]=[x.clone() for x in e]
torch.save(d,f); print('encoded',len(only),time.time()-t)
