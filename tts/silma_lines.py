"""Branch tts-work only: narration lines with SILMA TTS v1 (MIT code / Apache-2.0 weights), voice cloned from our
Kokoro am_echo reference. tts/silma_lines.json: [{id, text, speed?}] -> out/<id>.wav (24 kHz).
python tts/silma_lines.py ref   (main env, Kokoro: writes out/ref_am_echo.wav)
python tts/silma_lines.py run   (SILMA venv)"""
import json, os, sys
import numpy as np, soundfile as sf
REF = "out/ref_am_echo.wav"
REF_TEXT = "What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof."
os.makedirs("out", exist_ok=True)
if sys.argv[1] == "ref":
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    a = np.concatenate([np.asarray(r.audio) for r in p(REF_TEXT, voice="am_echo", speed=0.88, split_pattern=None)])
    sf.write(REF, a, 24000)
else:
    from silma_tts.api import SilmaTTS
    t = SilmaTTS()
    k, n = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 1)
    for i, l in enumerate(json.load(open("tts/silma_lines.json"))):
        if i % n != k:
            continue
        wav, sr, _ = t.infer(ref_file=REF, ref_text=REF_TEXT, gen_text=l["text"], file_wave=f"out/{l['id']}.wav",
                             seed=l.get("seed", 1), speed=l.get("speed", 0.9))
        sf.write(f"out/{l['id']}.wav", np.asarray(wav, np.float32).reshape(-1), sr)
        print(l["id"], round(len(np.asarray(wav).reshape(-1)) / sr, 2), flush=True)
