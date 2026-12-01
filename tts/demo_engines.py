"""Branch tts-work only: the same line in free American male voices from several open-source engines -> out/demo/<engine>_<voice>.wav
Engines: Kokoro-82M (Apache-2.0), Piper (MIT; voices from rhasspy/piper-voices), Chatterbox (MIT, Resemble AI). Run with: python tts/demo_engines.py <engine>"""
import os, sys, json, urllib.request, numpy as np, soundfile as sf
TARGET = 135                         # words per minute, as in our current narrations (bm_george 0.95: ~120-137)
KW = {'am_michael': 152, 'am_adam': 185, 'am_echo': 192, 'am_eric': 209, 'am_fenrir': 177, 'am_liam': 203, 'am_onyx': 192, 'am_puck': 182}
PW = {'ryan': 223, 'joe': 204, 'john': 157, 'norman': 200, 'kusal': 208, 'hfc_male': 211, 'bryce': 160}
TEXT = ("What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof, "
        "and in the north-east corner is Bab al-Tawbah, the Door of Repentance, made of pure gold.")
os.makedirs("out/demo", exist_ok=True); eng = sys.argv[1]
if eng == "kokoro":
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    for v in ["am_michael", "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_onyx", "am_puck"]:
        a = np.concatenate([np.asarray(r.audio) for r in p(TEXT, voice=v, speed=round(0.95 * TARGET / KW[v], 3), split_pattern=None)]); sf.write(f"out/demo/kokoro_{v}.wav", a, 24000); print(v)
elif eng == "piper":
    base = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US"
    for name, q in [("ryan", "high"), ("joe", "medium"), ("john", "medium"), ("norman", "medium"), ("kusal", "medium"), ("hfc_male", "medium"), ("bryce", "medium")]:
        try:
            f = f"en_US-{name}-{q}.onnx"
            for ext in ("", ".json"): urllib.request.urlretrieve(f"{base}/{name}/{q}/{f}{ext}", f + ext)
            from piper import PiperVoice
            import wave
            vo = PiperVoice.load(f)
            ls = round(PW[name] / TARGET, 3)
            with wave.open(f"out/demo/piper_{name}.wav", "wb") as w:
                try:
                    from piper import SynthesisConfig
                    vo.synthesize_wav(TEXT, w, syn_config=SynthesisConfig(length_scale=ls))
                except ImportError:
                    vo.synthesize(TEXT, w, length_scale=ls)
            print(name)
        except Exception as e: print(name, "FAILED", e)
elif eng == "chatterbox":
    import torchaudio
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    wav = m.generate(TEXT, cfg_weight=0.3, exaggeration=0.5); torchaudio.save("out/demo/chatterbox_default.wav", wav, m.sr); print("chatterbox")   # lower cfg_weight: slower, calmer pace
