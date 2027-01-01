---
name: make-episode
description: Makes one finished faceless STORYVOID mystery explainer (9:16 MP4, about 50 seconds, voice, music, captions) from a topic. Use when the user gives a topic or asks for a new episode, faceless video or mystery explainer in the style of "The Wow! Signal".
---
# Make one episode

Everything runs on this machine with free tools. `explainer/wow-signal/` is the finished example: copy its shape, never its pictures.
`WORK` is a scratch folder outside the repository.

1. **Facts.** Pick one true mystery (or the topic given). Check every date, number and name with a web search. Say "some scientists think" where it is not proven.
2. **Script.** `explainer/<slug>/script.json`: 110-130 words, 8-9 scenes, one idea per sentence. The first line is the hook, said at once. The last line is a question that leads back to the hook. Energetic from the first word.
3. **Voice first.** `bash explainer/setup.sh WORK` once, then `WORK/k/bin/python explainer/voice.py explainer/<slug> WORK`. It prints what Whisper heard: fix any word it says wrong (respell it in the script). `timeline.json` has the time of every word.
4. **Pictures, in code.** `explainer/<slug>/scenes.js` exports `SHOTS`. Each shot starts on a scene or a spoken word (`at:['hook','seventy-two']`) and is 1-5 seconds long. Inside, `c('word')` gives the moment to land an action on. `explainer/stage.js` has the sky, stars, grass, trees, glow and text.
5. **Check before rendering.** `node explainer/render.mjs <slug> WORK sheet` and look at `WORK/sheet.jpg`. Fix blown-out light, cropped subjects, text over text, anything late for its word. Repeat until clean.
6. **Sound.** `explainer/<slug>/sfx.json`: effects on words, and one stretch where the music stops.
7. **Render.** `node explainer/render.mjs <slug> WORK`, then `WORK/k/bin/python explainer/mix.py explainer/<slug> WORK episodes/storyvoid_<slug>.mp4`. Look at frames of the finished file and check its length and loudness. Add title, description and caption to `episodes/POSTING.md`.

## The look, the same every time
- Night blue and gold (#ffcf7a), from the STORYVOID logo; one warm light in a cold scene. Lighting follows the feeling of the line; one scene with a pink or sunset sky.
- Realistic, detailed sets and props with shadows and reflections. No people needed; if there are any, they look human, not blocky.
- Subtitles: bottom, small, white only, Bebas Neue, black shadow. Headline words at the top, gold only for the number or name that matters.
- End on the STORYVOID name.

## Not the same every time
YouTube does not pay for channels that look made from a template. Each episode gets its own set, its own main picture and its own ending. Reuse the kit, not the scenes.
