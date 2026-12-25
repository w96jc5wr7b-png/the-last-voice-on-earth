#!/bin/sh
# usage: WORK=dir run_motion.sh EPISODE   (animates every shot of an episode at 720p, the size the model was trained for)
P=$(cd "$(dirname "$0")" && pwd); cd "$WORK" || exit 1; export WORK TQDM_DISABLE=1
python "$P/make_jobs.py" $1 && python "$P/animate.py" enc jobs$1.json && python "$P/animate.py" gen jobs$1.json 704 1280 && python "$P/animate.py" dec jobs$1.json && echo "MOTION $1 DONE"
