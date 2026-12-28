# The Last Voice on Earth

A STORYVOID short-form series: 3 vertical episodes (1080x1920, 45-60 s each).
*Where Every Story Hides a Secret.*

## Status
All three parts are finished as blocky, Roblox-style 3D animations (`episodes/`), with posting text in `episodes/POSTING.md`.

`What If You Could Become Invisible?` is a separate standalone episode in the same Roblox style (posting text in `invisible/POSTING.md`).

## Contents
- `production/story.py` - full script, character designs and shot list for all three episodes (contains the ending)
- `blocky/` - the 3D engine (three.js), the scenes of all three parts and renderer: `npm install`, then `render_all.sh`; `production/cut3d.sh` edits the result
- `blocky/rblx.js` - Roblox-proportioned (R15) characters whose parts can't pass through each other; `render.mjs ... clash` lists any body part inside another or inside a prop
- `blocky/partinvisible.js`, `invisible/` - scenes, script, voice, sound, edit and cover of the Invisible episode
- `production/` - local, CPU-only pipeline scripts
  - `download_models.py` - fetch a model from Hugging Face
  - `encode_prompts.py`, `generate_images.py` - scene frames (Z-Image-Turbo, Apache-2.0).
  - `voice.py` - narration and character voices (Kokoro references, Chatterbox reads, transcription check). Used for every part
  - `sound.py`, `edit.py` - original synthesised score and effects, camera moves, captions, final cut
  - `thumbnails.py`, `depth.py`, `run_all.sh` - covers, depth maps, batch runner
  - `tests/` - small voice model checks (both ran)
- `drafts/the-room-i-dont-remember/story.py` - an earlier, set-aside story (script and shot list)

Scripts run from a working folder that holds `models/`. `voice.py` takes that folder in `WORK`;
`encode_prompts.py` and `voice.py` read `story.py` from the folder named in `STORY`.
Models, environments and build output are not committed.
