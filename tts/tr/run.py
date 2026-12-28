"""Branch tts-work only: Turkish voice samples, the same lines with every engine.  python tts/tr/run.py ENGINE  -> out/<name>.wav"""
import json, sys, time, os
import numpy as np, soundfile as sf
J = json.load(open("tts/tr/lines.json")); L = J["lines"]; P = J["pauses"]; ALL = " ".join(L); os.makedirs("out", exist_ok=True); E = sys.argv[1]
def trim(x, sr):
    x = np.asarray(x, np.float32).reshape(-1); k = np.where(np.abs(x) > .012 * max(1e-6, np.abs(x).max()) * 1.0)[0]
    return x[max(0, k[0] - int(.03 * sr)):k[-1] + int(.09 * sr)] if len(k) else x
def save(name, f, sr):
    t = time.time(); o = []
    for i, l in enumerate(L):
        o.append(trim(f(l, i), sr)); i < len(P) and o.append(np.zeros(int(P[i] * sr), np.float32))
    x = np.concatenate(o); sf.write(f"out/{name}.wav", x, sr); print(name, round(len(x) / sr, 1), "s audio in", round(time.time() - t), "s", flush=True)
if E == "yazgi":
    from yazgi_tts import YazgiTTS, RATE
    t = YazgiTTS()
    for v in ("male-01", "male-02", "male-03", "female-01"): save("yazgi_" + v, lambda l, i: t.say(l, voice=v), RATE)
elif E == "seslen":
    from seslen_tts import Seslen
    s = Seslen()
    for v in ("ege", "serdar", "ayse"): save("seslen_" + v, lambda l, i: s.tum(l, ses=v), 24000)
elif E == "ema":
    from ema_lightning import EMA
    t = EMA(); save("ema", lambda l, i: t.say(l, seed=7).audio, 48000)
elif E in ("voxcpm", "trendyol"):
    import torch
    from voxcpm import VoxCPM
    m = VoxCPM.from_pretrained("openbmb/VoxCPM2" if E == "voxcpm" else "Trendyol/Trendyol-TTS", load_denoiser=False, optimize=False, device="cpu"); sr = m.tts_model.sample_rate
    D = "(Turkish male narrator in his thirties, warm and lively storytelling voice, clear diction, a little excited)"
    for seed in (1, 2) if E == "voxcpm" else (1,):
        torch.manual_seed(seed); a = m.generate(text=D + ALL, cfg_value=2.0, inference_timesteps=10); sf.write(f"out/{E}_{seed}.wav", np.asarray(a, np.float32), sr); print(E, seed, len(a) / sr, flush=True)
elif E == "chatterbox":
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    for name, ref in (("tr", "/tmp/ref_tr.wav"), ("kanal", "/tmp/ref_en.wav")):
        def f(l, i, ref=ref): torch.manual_seed(1); return m.generate(l, language_id="tr", audio_prompt_path=ref, exaggeration=.6, cfg_weight=.5).squeeze(0).numpy()
        save("chatterbox_" + name, f, m.sr)
elif E == "omnivoice":
    import torch
    from omnivoice import OmniVoice
    m = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cpu", dtype=torch.float32); T = open("/tmp/ref_tr.txt").read()
    def f(l, i): torch.manual_seed(1); return np.asarray(m.generate(text=l, language="Turkish", ref_audio="/tmp/ref_tr.wav", ref_text=T)[0])
    save("omnivoice", f, 24000)
elif E == "edge":
    import asyncio, subprocess, edge_tts
    for v in ("tr-TR-AhmetNeural", "tr-TR-EmelNeural"):
        def f(l, i):
            asyncio.run(edge_tts.Communicate(l, v).save("/tmp/e.mp3")); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/e.mp3", "-ar", "24000", "-ac", "1", "/tmp/e.wav"], check=True); return sf.read("/tmp/e.wav")[0]
        save("edge_" + v[6:11].strip("N"), f, 24000)
elif E == "ref_tr":
    from yazgi_tts import YazgiTTS, RATE
    T = "Yağmur yeni dinmişti. Bütün köy, tepenin üzerinden doğan güneşi izlemek için dışarı çıktı. Peki, sonra ne oldu dersiniz?"
    sf.write("/tmp/ref_tr.wav", np.asarray(YazgiTTS().say(T, voice="male-01")), RATE); open("/tmp/ref_tr.txt", "w").write(T)
elif E == "ref_en":
    from kokoro import KPipeline
    a = np.concatenate([np.asarray(r.audio) for r in KPipeline(lang_code="a")("What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof, and green silk covers the walls.", voice="am_echo", speed=1.0, split_pattern=None)]); sf.write("/tmp/ref_en.wav", a, 24000)
