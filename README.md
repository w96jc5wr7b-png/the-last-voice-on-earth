# The Last Voice on Earth

A STORYVOID short-form series: 3 vertical episodes (1080x1920, 45-60 s each).
*Where Every Story Hides a Secret.*

## Status
In development: script written, scene rendering being tested. No finished images, voiceover, music or video yet.

## Contents
- `production/story.py` - full script, character designs and shot list for all three episodes (contains the ending)
- `production/` - local, CPU-only pipeline scripts
  - `download_models.py` - fetch a model from Hugging Face
  - `encode_prompts.py`, `generate_images.py` - scene frames (Z-Image-Turbo, Apache-2.0). The first run ran out of memory on a 16 GB machine; decoding is now a separate stage, being tested
  - `voice.py` - narration and character voices (Kokoro references, Chatterbox reads, transcription check). Written, not yet run
  - `tests/` - small voice model checks (both ran)
- `drafts/the-room-i-dont-remember/story.py` - an earlier, set-aside story (script and shot list)

Scripts run from a working folder that holds `models/`. `voice.py` takes that folder in `WORK`;
`encode_prompts.py` and `voice.py` read `story.py` from the folder named in `STORY`.
Models, environments and build output are not committed.
