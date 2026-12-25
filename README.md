# The Last Voice on Earth

A STORYVOID short-form series: 3 vertical episodes (1080x1920, 45-60 s each).
*Where Every Story Hides a Secret.*

## Status
All three parts are finished as blocky, Roblox-style 3D animations (`episodes/`), with posting text in `episodes/POSTING.md`.

A second story, **Grandma Counts Four** (`grandma/`), is made the same way: three separate vertical videos, `episodes/storyvoid_grandma_counts_four_part*.mp4`, with posting text in `grandma/POSTING.md`.

## Contents
- `grandma/` - Grandma Counts Four: script (`story.py`, contains the ending), final cut with score and effects (`edit.py`), covers (`thumbnails.py`) and `build.sh`, which renders and cuts each part. Its scenes are `blocky/gset.js` and `blocky/partg1-3.js`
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
