"""Branch tts-work only: narration lines with Chatterbox (English, MIT) and its emotion control, voice cloned from a
Kokoro reference. tts/cb_lines.json: {"lines": [{id, text}], "configs": [{name, ref_voice, ref_speed, exaggeration, cfg}]}
A config with "lang" (e.g. "ar") uses Chatterbox Multilingual; "lines" names another list in the file (e.g. "lines_ar").
python tts/cb_lines.py ref     (main env, Kokoro: out/ref_<voice>.wav for every config)
python tts/cb_lines.py run <k> (Chatterbox venv: config k -> out/<config>/<id>.wav)"""
import json, os, sys
import numpy as np, soundfile as sf
J = json.load(open("tts/cb_lines.json"))
REF_TEXT = "What is inside the Kaaba? Let's take a look. Three wooden pillars hold up its roof, and green silk covers the walls."
os.makedirs("out", exist_ok=True)
if sys.argv[1] == "ref":
    from kokoro import KPipeline
    p = KPipeline(lang_code="a")
    for c in J["configs"]:
        if c.get("ref_voice"):
            a = np.concatenate([np.asarray(r.audio) for r in p(REF_TEXT, voice=c["ref_voice"], speed=c.get("ref_speed", 0.9), split_pattern=None)])
            sf.write(f"out/ref_{c['ref_voice']}.wav", a, 24000)
else:
    import torch
    c = J["configs"][int(sys.argv[2])]
    if c.get("lang", "en") != "en":
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    else:
        from chatterbox.tts import ChatterboxTTS
        m = ChatterboxTTS.from_pretrained(device="cpu")
    os.makedirs(f"out/{c['name']}", exist_ok=True)
    for l in J[c.get("lines", "lines")]:
        torch.manual_seed(c.get("seed", 1))
        kw = {"exaggeration": c["exaggeration"], "cfg_weight": c["cfg"]}
        if c.get("lang", "en") != "en":
            kw["language_id"] = c["lang"]
        if c.get("ref_voice"):
            kw["audio_prompt_path"] = f"out/ref_{c['ref_voice']}.wav"
        w = m.generate(l["text"], **kw)
        sf.write(f"out/{c['name']}/{l['id']}.wav", w.squeeze(0).numpy(), m.sr)
        print(c["name"], l["id"], flush=True)
