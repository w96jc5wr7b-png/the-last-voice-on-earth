#!/bin/bash
# build.sh PART...   (WORK set, voices already in WORK/vo) renders and cuts each part in turn into WORK/out
H="$(cd "$(dirname "$0")" && pwd)"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OUT="$WORK/out"
for e in "$@"; do export V3D="$WORK/shots$e"
  python "$H/edit.py" $e timeline && "$H/../blocky/render_all.sh" g$e "$WORK/timeline$e.json" "$V3D"
  for k in 0 1 2 3; do SEG=$k/4 python "$H/edit.py" $e & done; wait; SEG=join/4 python "$H/edit.py" $e; done
