"""Zamzam well in 3D: the Blender plates (zz3d.py, rendered on branch render-work) under the narration, captions, labels and
closing of zamzam_well (same script, voice and sources; see zamzam_well/make.py).
python3 make3d2.py <out_dir> <plates.mp4> [--stills=t1,...]
proj2.json: screen positions of scene points per frame, from: ZZ_PROJ=proj.json python3 zz3d2.py -- kaaba.blend x 0 2642
"""
import io, json, os, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]; TTS = HERE.parent / "zamzam_well" / "tts"
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
PLATES = Path(sys.argv[2]); STILLS = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--stills=")), None)
FPS, SR = 30, 48000
ORDER = [f"z{i:02d}" for i in range(1, 16) if i != 5]
PAUSE = {"z02": .6, "z04": .6, "z06": .3, "z07": .4, "z08": .4, "z09": .4, "z10": .5, "z11": .2, "z12": .3, "z13": .6, "z14": .4}

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)

lines, clips, t = [], [], 1.0
for k in ORDER:
    j = json.load(open(TTS / f"{k}.json")); x = load(TTS / f"{k}.flac")
    toks = [tk for tk in j["tokens"] if tk["text"].strip() and any(c.isalnum() for c in tk["text"])]
    a0 = max(0, toks[0]["start"] - .05); a1 = min(len(x) / SR, toks[-1]["end"] + .12)
    clip = x[int(a0 * SR):int(a1 * SR)]
    # caption words: glue punctuation tokens to the word before them
    words = []
    for tk in j["tokens"]:
        if not tk["text"].strip(): continue
        if any(c.isalnum() for c in tk["text"]) or not words: words.append({"w": tk["text"], "s": round(t + tk["start"] - a0, 3)})
        else: words[-1]["w"] += tk["text"]
    words = [w if not w["w"][0].isdigit() else {**w, "w": w["w"]} for w in words]
    line = {"id": k, "t0": round(t, 3), "t1": round(t + len(clip) / SR, 3), "words": words}
    if k == "z08": line["half"] = round(next(w["s"] for w in words if w["w"].startswith("seventeen")) - t - .3, 3)
    lines.append(line); clips.append((t, clip)); t += len(clip) / SR + PAUSE.get(k, .35)
LOGO = round(t + .8, 2); END = LOGO + 3.4

N = int(END * SR); mono = np.zeros(N)
for t0, c in clips: i = int(t0 * SR); mono[i:i + len(c)] += c
sp = mono[np.abs(mono) > 1e-3]; mono *= 10 ** (-16 / 20) / np.sqrt((sp ** 2).mean()); mono *= min(1, 10 ** (-1 / 20) / np.abs(mono).max())

logo = [str(p) for p in sorted((REPO / "samples/logo_draw/frames_800").iterdir())]
proj = json.load(open(HERE / "proj2.json"))
pdir = OUT / "plates"
if not pdir.exists() or not any(pdir.iterdir()):
    pdir.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(PLATES), "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5", "-q:v", "2", "-start_number", "0", str(pdir / "p_%05d.jpg")], check=True)
nplates = int(os.environ.get("ZZ_NPLATES", 0)) or len(list(pdir.glob("p_*.jpg")))
data = {"lines": lines, "logo": LOGO, "logo_frames": logo, "proj": proj, "proj_last": max(map(int, proj)), "plate_dir": str(pdir), "plate_frames": nplates}
page = (HERE / "page3d2.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__REPO__", str(REPO))
run = OUT / "page_run.html"; run.write_text(page)
print("end", round(END, 2), [(l["id"], l["t0"], l["t1"]) for l in lines])

from playwright.sync_api import sync_playwright
def shots(ts):
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{run}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        for x in ts:
            pg.evaluate(f"window.render({x})"); pg.wait_for_timeout(0); yield x, pg.screenshot(type="jpeg", quality=92)
        br.close()
if STILLS:
    from PIL import Image
    ims = []
    for x, buf in shots([float(s) for s in STILLS.split(",")]):
        im = Image.open(io.BytesIO(buf)); im.save(OUT / f"s_{x:06.2f}.jpg", quality=88); ims.append(im.resize((360, 640)))
    cols = min(6, len(ims)); c = Image.new("RGB", (360 * cols, 640 * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims): c.paste(im, ((i % cols) * 360, (i // cols) * 640))
    c.save(OUT / "sheet.jpg", quality=85); print("sheet"); sys.exit(0)
wavfile.write(OUT / "voice.wav", SR, (np.stack([mono, mono], 1) * 32767).astype(np.int16))
video = OUT / "zamzam_3d.mp4"; tmp = OUT / "zamzam_3d_tmp.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", str(OUT / "voice.wav"),
                       "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-t", f"{END:.2f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
for _, buf in shots([i / FPS for i in range(int(round(END * FPS)))]): ff.stdin.write(buf)
ff.stdin.close(); assert ff.wait() == 0; tmp.rename(video)
print(json.dumps({"ok": True, "video": str(video), "seconds": round(END, 2)}))
