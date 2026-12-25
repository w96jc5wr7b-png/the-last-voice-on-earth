#!/bin/sh
# usage: WORK=dir run_motion.sh EPISODE   (animates every shot of an episode)
P=$(cd "$(dirname "$0")" && pwd); cd "$WORK" || exit 1; export WORK TQDM_DISABLE=1
python "$P/make_jobs.py" $1 && python "$P/animate.py" enc jobs$1.json && python "$P/animate.py" gen jobs$1.json 480 832 && python "$P/animate.py" dec jobs$1.json && echo "MOTION $1 DONE"
