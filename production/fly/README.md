# What If You Could Fly?

Vertical short (1080x1920, 24 fps, about 0:59). Wonder first (to 0:26), then the price, then the question. Stylised-realistic 3D humans, energetic narrator, a cut about every 2 seconds, small white Bebas Neue subtitles at the bottom.

Work folder holds `models/` and copies of these scripts:
1. `voices.py` narration, `tl.py` timeline cut on the words (`t.json`, `words.json`)
2. `img.py enc`, `img.py gen W H SEED` first frames (FLUX.2 klein 4B, Apache-2.0; `q8.py` runs it in int8 on a CPU)
3. `jobs.py`, then `anim.py enc|gen|dec jobs.json W H` image-to-video (FastWan 2.2 5B)
4. `mix.py` score and effects, `captions.py`, `final.py OUT.mp4`

`jobs2-4.json` are calmer re-takes. `trim.json` says which take each shot uses and how many frames to keep (clip ends often break up). The phone shot stays a still so "NO SIGNAL" is readable. Shots of 53+ frames ran out of memory at 15 GB; 41 works.
Result: `episodes/what_if_you_could_fly.mp4` and `.srt`.
