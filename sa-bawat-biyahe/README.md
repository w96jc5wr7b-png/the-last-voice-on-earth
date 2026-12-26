# Sa Bawat Biyahe

Vertical (1080x1920, 24 fps) animated previsualisation of the short film script: stick-figure style people over painted Philippine backgrounds, Tagalog voices, word-by-word captions, original score.

- `script.py` - shot list and dialogue. Lines marked `G` come from the group's script, the rest are bridging lines written because the script file gives only the action there
- `rig.js` people and faces, `props.js` things and weather, `shots.js` every shot, `index.html` + `render.mjs` renderer
- `voice.py` Tagalog voices (Kokoro, Apache-2.0), `backgrounds.py` painted sets (DreamShaper XL Lightning), `sound.py` music on sampled instruments and recorded effects (`CREDITS_SOUNDS.md`), `timeline.py` timing
- `render_all.sh` runs timeline, sound, render and mux. `WORK` is a folder holding `m/` (models), `vo/` and `bg/`

Scene 22 is a marked placeholder: the two real rider interviews still have to be filmed and cut in.
