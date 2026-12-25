#!/bin/bash
# cut3d.sh EP   (WORK, V3D, OUT set) edits an episode from rendered 3D shots, four slices at once
cd "$(dirname "$0")"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for k in 0 1 2 3; do SEG=$k/4 python edit.py $1 & done; wait; SEG=join/4 python edit.py $1
