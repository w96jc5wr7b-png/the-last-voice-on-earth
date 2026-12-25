#!/bin/sh
# Full production, one heavy model in memory at a time. usage: WORK=dir run_all.sh   (needs models/ in WORK)
P=$(cd "$(dirname "$0")" && pwd); cd "$WORK" || exit 1; export WORK TQDM_DISABLE=1
[ -n "$SKIP_ENCODE" ] || python "$P/encode_prompts.py" || exit 1
# character check first, so designs can be reviewed early
python "$P/generate_images.py" gen 576 1024 8 img 1h,1d && python "$P/generate_images.py" dec img && echo "CHARACTER FRAMES DONE"
for e in ${EPISODES:-1 2 3}; do
  ids=$(python -c "import sys;sys.path.insert(0,'$P');import story;print(','.join(k for k in story.SHOTS if k[0]=='$e'))")
  python "$P/generate_images.py" gen 576 1024 8 img "$ids" && python "$P/generate_images.py" dec img && echo "IMAGES $e DONE"
  python "$P/voice.py" $e 2 && echo "VOICES $e DONE"
done
echo ALL FINISHED
