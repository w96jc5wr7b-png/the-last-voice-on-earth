# Sa Bawat Biyahe

Vertical (1080x1920, 24 fps) animated previsualisation of the short film script: stick-figure style people over painted Philippine backgrounds, Tagalog voices, word-by-word captions, original score.

- `script.py` - the cut: shots, acting notes and dialogue. The group's script was the guide; the talk is rewritten as everyday Tagalog
- `rig.js` people, faces and the springs that move them, `props.js` things and weather, `shots.js` every shot, `index.html` camera, coverage and transitions, `render.mjs` renderer (60 fps)
- `voice.py` ElevenLabs v3 voices (`cast.json` says who speaks for whom), `tight.py` pauses and pace, `timeline.py` timing, mouth shapes and subtitles
- `sound.py` music on sampled instruments and recorded effects (`CREDITS_SOUNDS.md`), `backgrounds.py` painted sets (DreamShaper XL Lightning)
- `render_all.sh` runs everything after the voices. `WORK` is a folder holding `vo2/` and `bg/`

The rider interviews of scene 22 are not in this cut; they can be added after the epilogue once filmed.
