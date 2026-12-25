# The Last Voice on Earth

A STORYVOID short-form series: 3 vertical episodes (1080x1920, 45-60 s each).
*Where Every Story Hides a Secret.*

## Status
All three parts are finished as blocky, Roblox-style 3D animations (`episodes/`), with posting text in `episodes/POSTING.md`.

## Contents
- `production/story.py` - full script, character designs and shot list for all three episodes (contains the ending)
- `blocky/` - the 3D engine (three.js), the scenes of all three parts and renderer: `npm install`, then `render_all.sh`; `production/cut3d.sh` edits the result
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

## Four People Are Home (second series, in production)
- `four-people-are-home/story.py` - script of all three parts (contains the ending)
- `four-people-are-home/refs.py`, `voice.py`, `fix_voices.py` - voices; `edit.py` - timing, sound, captions, final cut; `thumbnails.py` - covers
- `four-people-are-home/POSTING.md`, `SOUND_CREDITS.md` - posting text and sound sources
- `blocky/home.js`, `blocky/part_home*.js` - the family, the house and the scenes
- Finished: Parts 1 and 2 (`episodes/storyvoid_four_people_part*.mp4`, `thumbnails/four_people_part*.jpg`)
