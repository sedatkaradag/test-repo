"""Branch tts-work only: one hadith line read in Arabic and English by free engines -> out/demo_bi/<engine>.wav
Lines come from tts/demo_bi.json (cut from find.py). Engines: edge-tts (Microsoft Edge neural voices, free, no key),
Chatterbox Multilingual (MIT, Resemble AI; voice cloned from our Kokoro am_echo narration), SILMA TTS v1
(MIT code / Apache-2.0 weights; Arabic MSA + English; same am_echo reference). Run: python tts/demo_bilingual.py <engine>"""
import asyncio, json, os, subprocess, sys
import numpy as np, soundfile as sf
L = json.load(open("tts/demo_bi.json"))["lines"]
os.makedirs("out/demo_bi", exist_ok=True)
REF = "out/demo_bi/ref_am_echo.wav"
REF_TEXT = "What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof."
GAP = 0.45


def join(parts, sr, name):
    gap = np.zeros(int(GAP * sr), np.float32)
    out = []
    for p in parts:
        out += [np.asarray(p, np.float32).reshape(-1), gap]
    sf.write(f"out/demo_bi/{name}.wav", np.concatenate(out), sr)
    print("wrote", name)


eng = sys.argv[1]
if eng == "ref":        # the reference voice: our narration voice (Kokoro am_echo 0.88)
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    a = np.concatenate([np.asarray(r.audio) for r in p(REF_TEXT, voice="am_echo", speed=0.88, split_pattern=None)])
    sf.write(REF, a, 24000)
    join([np.concatenate([np.asarray(r.audio) for r in p(l["text"], voice="am_echo", speed=0.88, split_pattern=None)])
          for l in L if l["lang"] == "en"], 24000, "kokoro_am_echo_english_only")
elif eng == "edge":
    import edge_tts

    async def say(text, voice, path):
        await edge_tts.Communicate(text, voice, rate="-8%").save(path)

    combos = {"edge_andrew_multilingual": ("en-US-AndrewMultilingualNeural", "en-US-AndrewMultilingualNeural"),
              "edge_brian_multilingual": ("en-US-BrianMultilingualNeural", "en-US-BrianMultilingualNeural"),
              "edge_andrew_en__hamed_ar": ("en-US-AndrewMultilingualNeural", "ar-SA-HamedNeural")}
    for name, (ven, var) in combos.items():
        try:
            parts = []
            for i, l in enumerate(L):
                mp3 = f"/tmp/{name}_{i}.mp3"
                asyncio.run(say(l["text"], var if l["lang"] == "ar" else ven, mp3))
                wav = mp3[:-4] + ".wav"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "24000", wav], check=True)
                parts.append(sf.read(wav, dtype="float32")[0])
            join(parts, 24000, name)
        except Exception as e:
            print(name, "FAILED", e)
elif eng == "chatterbox":
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    parts = []
    for l in L:
        # cfg_weight 0: keeps the cloned voice but not its accent across languages (Resemble's tip)
        w = m.generate(l["text"], language_id=l["lang"], audio_prompt_path=REF,
                       cfg_weight=0.0 if l["lang"] == "ar" else 0.3, exaggeration=0.5)
        parts.append(w.squeeze(0).numpy())
    join(parts, m.sr, "chatterbox_multilingual_am_echo_clone")
elif eng == "silma":
    from silma_tts.api import SilmaTTS
    t = SilmaTTS()
    parts, sr = [], 24000
    for i, l in enumerate(L):
        wav, sr, _ = t.infer(ref_file=REF, ref_text=REF_TEXT, gen_text=l["text"], file_wave=f"/tmp/silma_{i}.wav", seed=1, speed=0.9)
        parts.append(wav)
    join(parts, sr, "silma_am_echo_clone")
