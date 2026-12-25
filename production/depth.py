"""Depth maps for the parallax camera (Depth Anything V2 Small, Apache-2.0). usage: depth.py IMGDIR OUTDIR"""
import sys,glob,os,numpy as np
from transformers import pipeline
from PIL import Image
os.makedirs(sys.argv[2],exist_ok=True); p=pipeline('depth-estimation',model='models/depth',device='cpu')
for f in sorted(glob.glob(sys.argv[1]+'/*.png')):
    p(Image.open(f))['depth'].save(f'{sys.argv[2]}/{os.path.basename(f)}')
print('depth done')
