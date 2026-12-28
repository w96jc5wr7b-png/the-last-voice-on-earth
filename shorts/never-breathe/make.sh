#!/bin/bash
# make.sh   whole short from recorded voice: timing, 3D shots, sound, cut. Needs WORK (with vo/), OUT, and python with production deps
set -e; D="$(cd "$(dirname "$0")" && pwd)"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$D/edit.py" timeline; bash "$D/../../blocky/render_all.sh" deep "$WORK/timeline.json" "$WORK/v3d"
python "$D/edit.py" mix; for k in 0 1 2 3; do python "$D/edit.py" slice $k/4 & done; wait; python "$D/edit.py" join
