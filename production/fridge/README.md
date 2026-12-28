# What If Your Refrigerator Contained Another Universe?

Vertical short (1080x1920, 30 fps, 1:50). Result: `episodes/what_if_fridge_universe.mp4` and `.srt`.

Scenes: `blocky/partfridge.js` (shot table `CUT` and all 35 shots), `blocky/fridgeworld.js` (characters, tiny city, crowd, refrigerator, cameras).

Order of work, all in one scratch folder (paths inside `run.sh` and `pk.sh` point to the original one):
1. `voices.py` narrator and boy (ElevenLabs), `tl.py` joins them into `vo.wav` and `words.json`
2. `shots.py` makes the timeline `t.json` from `CUT`
3. `pk.sh` stills for checking, `run.sh` full render of every shot
4. `sfx.py` generated effects, `mix.py` synthesised score, effects and voice mix
5. `captions.py` burned-in captions and `.srt`, `final.sh` the finished file
