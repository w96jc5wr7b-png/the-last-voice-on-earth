"""Narration with per-character timings (ElevenLabs). usage: voice.py WORKDIR"""
import json,sys,base64,subprocess,pathlib
W=pathlib.Path(sys.argv[1]); V="TX3LPaxmHKxFdv7VOQHJ"
for s in json.load(open(pathlib.Path(__file__).parent/"script.json")):
    if (W/f"{s['id']}.mp3").exists(): continue
    r=subprocess.run(["curl","-sS","-m","90",f"https://api.elevenlabs.io/v1/text-to-speech/{V}/with-timestamps?output_format=mp3_44100_128","-H","xi-api-key: dummy","-H","content-type: application/json","-d",json.dumps({"text":s["text"],"model_id":"eleven_v3" if "--v3" in sys.argv else "eleven_flash_v2_5","voice_settings":{"stability":.5,"similarity_boost":.8,"speed":1.05}})],capture_output=True,text=True)
    d=json.loads(r.stdout)
    if "audio_base64" not in d: sys.exit(str(d)[:500])
    (W/f"{s['id']}.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
    (W/f"{s['id']}.json").write_text(json.dumps(d["alignment"]))
    print(s["id"],d["alignment"]["character_end_times_seconds"][-1])
