import sys
from huggingface_hub import snapshot_download as s
s(sys.argv[1],local_dir=sys.argv[2],allow_patterns=sys.argv[3].split(',') if len(sys.argv)>3 else None,ignore_patterns=['assets/*','*.png'])
print('done',sys.argv[1])
