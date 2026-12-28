"""Narrator reference for voice.py (Kokoro, Apache-2.0). usage, from WORK: uv run --with kokoro-onnx --with soundfile python voice_ref.py"""
import numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
np.savez('voices.npz',am_michael=np.fromfile('models/kok/voices/am_michael.bin',dtype=np.float32).reshape(-1,1,256))
a,sr=Kokoro('models/kok/onnx/model.onnx','voices.npz').create("I remember that morning very clearly. The street was quiet, and the light was only just coming in. I kept thinking that somebody would turn around and say my name. But nobody did. And after a while, I stopped waiting.",voice='am_michael',speed=.88,lang='en-us')
sf.write('vo/ref.wav',a,sr)
