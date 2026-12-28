# The Last Voice on Earth

A STORYVOID short-form series: 3 vertical episodes (1080x1920, 45-60 s each).
*Where Every Story Hides a Secret.*

## Status
All three parts are finished as blocky, Roblox-style 3D animations (`episodes/`), with posting text in `episodes/POSTING.md`.

Standalone story: *What If You Could Rewind Your Life by 24 Hours?* (`episodes/storyvoid_rewind_24_hours.mp4`, about 99 s).

## Contents
- `stories/rewind/` - the rewind story: script (`story.py`), narration (`voice.py`), edit, score and effects (`edit.py`), cover (`thumbnail.py`); its scenes are in `blocky/partRewind24.js`.
  Order: `voice.py`, `edit.py timeline`, `blocky/render_all.sh Rewind24 $WORK/tl.json $WORK/r3d`, `edit.py mix`, `edit.py SEG k/4` for k = 0..3, `edit.py join 4 OUT.mp4`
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

## Human style (`human/`)

Realistic people instead of blocks: `human/engine.js` (rigged people, motion capture, faces, IK, props, light), `human/rewind.js` (shots),
`stories/rewind_human/` (story, voice, edit) - for now a short style sample of the rewind story.

    bash human/fetch.sh && (cd human && npm ci)              # people, motions, props (not committed)
    cd stories/rewind_human; export WORK=dir                 # dir also holds models/ (Qwen3-TTS CustomVoice, faster-whisper)
    python voice.py read E; python voice.py cut E; python edit.py timeline; python edit.py mix
    node ../../human/render.mjs rewind $WORK/htl.json $WORK/h3d all
    python edit.py SEG 0/1; python edit.py join 1 out.mp4

People and motions: Microsoft Rocketbox Avatar Library, Copyright (c) 2020 Microsoft, MIT License. Cars, buildings, lamps: Quaternius, CC0.
Narrator: Qwen3-TTS (Apache-2.0). Subtitles in every animation: bottom, white, small, Bebas Neue (`assets/fonts`, OFL), black shadow.
