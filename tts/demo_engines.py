"""Branch tts-work only: the same line in free American male voices from several open-source engines -> out/demo/<engine>_<voice>.wav
Engines: Kokoro-82M (Apache-2.0), Piper (MIT; voices from rhasspy/piper-voices), Chatterbox (MIT, Resemble AI). Run with: python tts/demo_engines.py <engine>"""
import os, sys, json, urllib.request, numpy as np, soundfile as sf
TEXT = ("What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof, "
        "and in the north-east corner is Bab al-Tawbah, the Door of Repentance, made of pure gold.")
os.makedirs("out/demo", exist_ok=True); eng = sys.argv[1]
if eng == "kokoro":
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    for v in ["am_michael", "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_onyx", "am_puck"]:
        a = np.concatenate([np.asarray(r.audio) for r in p(TEXT, voice=v, speed=0.95, split_pattern=None)]); sf.write(f"out/demo/kokoro_{v}.wav", a, 24000); print(v)
elif eng == "piper":
    base = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/en/en_US"
    for name, q in [("ryan", "high"), ("joe", "medium"), ("john", "medium"), ("norman", "medium"), ("kusal", "medium"), ("hfc_male", "medium"), ("bryce", "medium")]:
        try:
            f = f"en_US-{name}-{q}.onnx"
            for ext in ("", ".json"): urllib.request.urlretrieve(f"{base}/{name}/{q}/{f}{ext}", f + ext)
            from piper import PiperVoice
            import wave
            vo = PiperVoice.load(f)
            with wave.open(f"out/demo/piper_{name}.wav", "wb") as w:
                vo.synthesize_wav(TEXT, w) if hasattr(vo, "synthesize_wav") else vo.synthesize(TEXT, w)
            print(name)
        except Exception as e: print(name, "FAILED", e)
elif eng == "chatterbox":
    import torchaudio
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained(device="cpu")
    wav = m.generate(TEXT); torchaudio.save("out/demo/chatterbox_default.wav", wav, m.sr); print("chatterbox")
