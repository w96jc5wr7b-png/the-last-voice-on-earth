cd /home/user/the-last-voice-on-earth/blocky; S=/tmp/claude-0/s/331482154292/scratchpad/f; mkdir -p $S/ko
for i in ${@:-$(python3 -c "import json;print(' '.join(s['id'] for s in sorted(json.load(open('$S/t.json'))['shots'],key=lambda s:-s['dur'])))")}; do echo $i; done | xargs -P 4 -I{} node render.mjs fridge $S/t.json $S/ko {}
