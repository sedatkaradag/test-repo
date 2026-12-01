"""What's inside the Kaaba? (owner's pick 30 Nov: remake of @haramain_info's reel DgSmGOMo1n_ with our own script and sources)
3D plates (render.py, rendered on branch render-work) + English narration (Kokoro bm_george 0.95, tts/) + word captions + labels
+ Aal-i-Imraan 3:96 recited by Yasser Al-Dosari (everyayah Yasser_Ad-Dussary_128kbps; ASR-checked, CTC word times in audio/) + our closing.
python3 make.py <out_dir> <plates_dir_or_mp4> [--stills=t1,...]

Facts and sources (small source tags on screen):
- inner size 10.15 m x 8.10 m; three wooden pillars; runner between them with gifts; silk on walls and ceiling with the Shahada and
  names of Allah; Bab al-Tawbah of pure gold in the north-east corner, leading to the roof: Saudipedia.
- marble floor and walls, green inner kiswah: Al Jazeera (May 2026).  pillars ~44 cm across, three collars each: Makkah newspaper.
- a pillar from Ibn al-Zubayr's rebuilding (65 AH) shown at the Exhibition of the Two Holy Mosques' Architecture: Arab News.
- door ~2.25 m above the mataf: SPA (March 2026).  staircase of teak, 6,500 kg, lights and AC vents at the top: SPA via Arab News.
- hadith: Sahih al-Bukhari 505 (text from scripts/find.py, shown verbatim).  verse and meaning: scripts/find.py quran:3:96.
"""
import io, json, re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True); PLATES = Path(sys.argv[2])
STILLS = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--stills=")), None)
FPS, SR = 30, 48000
import os
TTS = os.environ.get("VOICE_DIR", "tts")                      # narration voice folder; its own timeline when not "tts"
PTL = json.load(open(HERE / "timeline.json"))                 # the timeline the plates were rendered with
TL = json.load(open(HERE / ("timeline.json" if TTS == "tts" else f"timeline_{TTS}.json")))
def find(i): return json.loads(subprocess.check_output([sys.executable, str(REPO / "scripts/find.py"), "get", i], cwd=REPO))

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)

# ---- narration: each line at its timeline start (the render used the same times)
lines, voice = [], []
for L in TL["lines"]:
    j = json.load(open(HERE / TTS / f"{L['id']}.json")); x = load(HERE / TTS / f"{L['id']}.flac")
    words = []
    for tk in j["tokens"]:
        if not tk["text"].strip(): continue
        if (any(c.isalnum() for c in tk["text"]) or not words) and tk["start"] is not None: words.append({"w": tk["text"], "s": round(L["t0"] + tk["start"], 3)})
        elif words: words[-1]["w"] += tk["text"]
    lines.append({**L, "words": words}); voice.append((L["t0"], x))

# ---- hadith card: two verbatim excerpts of Sahih al-Bukhari 505
h = find("hadith:bukhari:505")["english"]
a = "`Abdullah bin `Umar said,"; b0 = h.index("I asked Bilal"); b1 = h.index("six pillars.") + len("six pillars.")
assert a in h
hadith = {"who": a, "quote": h[b0:b1], "ref": "Sahih al-Bukhari 505"}
# map the spoken words of k09 to the card's words (in order), so the card lights up as it is read
def norm(w): return re.sub(r"[^a-z]", "", w.lower().replace("ka`ba", "kaaba"))
card_words = hadith["quote"].split()
spoken = [w for w in next(l for l in lines if l["id"] == "k09")["words"]]
sp = []; i = 0
while i < len(spoken):
    w = norm(spoken[i]["w"])
    if w == "peace": sp.append(("ﷺ", spoken[i]["s"])); i += 4; continue
    sp.append((w, spoken[i]["s"])); i += 1
times, j = [], 0
for cw in card_words:
    n = "ﷺ" if "ﷺ" in cw else norm(cw)
    while j < len(sp) and sp[j][0] != n and n: j += 1
    times.append(sp[j][1] if j < len(sp) else (times[-1] if times else 0)); j += 1
hadith["times"] = times

# ---- the verse
q = find("quran:3:96")
ctc = json.load(open(HERE / "audio" / "dosari_003096_ctc.json"))
V0 = TL["verse"]["t0"]
verse = {"t0": V0, "t1": TL["verse"]["t1"], "words": ctc["words"], "times": [[round(V0 + s, 3), round(V0 + e, 3)] for s, e in ctc["times"]], "meaning": q["english"], "ref": "Aal-i-Imraan 3:96",
         "num": q["arabic_display"].split()[-1]}
rec = load(HERE / "audio" / "dosari_003096.mp3")

END = TL["end"]; N = int(END * SR); mono = np.zeros(N)
for t0, c in voice: i0 = int(t0 * SR); mono[i0:i0 + len(c)] += c[:max(0, N - i0)]
s = mono[np.abs(mono) > 1e-3]; mono *= 10 ** (-17 / 20) / np.sqrt((s ** 2).mean())
r = rec * (10 ** (-17 / 20) / np.sqrt((rec[np.abs(rec) > 1e-3] ** 2).mean()))
i0 = int(V0 * SR); mono[i0:i0 + len(r)] += r[:N - i0]
mono *= min(1, 10 ** (-1 / 20) / np.abs(mono).max())

# ---- plates
pdir = PLATES if PLATES.is_dir() else OUT / "plates"
if not PLATES.is_dir() and not (pdir.exists() and any(pdir.iterdir())):
    pdir.mkdir(exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-i", str(PLATES), "-vf", "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45", "-q:v", "2", "-start_number", "0", str(pdir / "p_%05d.jpg")], check=True)
proj = json.load(open(HERE / "proj.json"))
# plate frame for each output frame: piecewise-linear map from this timeline onto the plates' timeline (identity for "tts")
A = [(0.0, 0.0)] + [(a["t0"], b["t0"]) for a, b in zip(TL["lines"], PTL["lines"])] + [(TL["verse"]["t0"], PTL["verse"]["t0"]), (TL["end"], PTL["end"])]
def warp(t):
    for (n0, o0), (n1, o1) in zip(A, A[1:]):
        if n0 <= t <= n1: return o0 + (o1 - o0) * (t - n0) / max(n1 - n0, 1e-6)
    return PTL["end"]
def slots(tl):
    ls = tl["lines"]; return {l["id"]: (ls[i + 1]["t0"] if i + 1 < len(ls) else tl["verse"]["t0"]) - l["t0"] for i, l in enumerate(ls)}
sn, so = slots(TL), slots(PTL); ratio = {k: round(sn[k] / so[k], 4) for k in sn}
pmap = [min(int(round(warp(i / FPS) * FPS)), int(PTL["end"] * FPS)) for i in range(int(round(TL["end"] * FPS)) + 2)]
logo = [str(p) for p in sorted((REPO / "samples/logo_draw/frames_800").iterdir())]
data = {"lines": lines, "verse": verse, "hadith": hadith, "logo": TL["logo"], "end": END, "logo_frames": logo, "proj": proj,
        "plate_dir": str(pdir), "pmap": pmap, "ratio": ratio, "nplates": int(__import__("os").environ.get("ZZ_NPLATES", 0)) or len(list(pdir.glob("p_*.jpg")))}
page = (HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__REPO__", str(REPO))
run = OUT / "page_run.html"; run.write_text(page)

from playwright.sync_api import sync_playwright
def shots(ts):
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{run}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        for x in ts:
            pg.evaluate(f"window.render({x})"); yield x, pg.screenshot(type="jpeg", quality=92)
        br.close()
if STILLS:
    from PIL import Image
    ims = []
    for x, buf in shots([float(s) for s in STILLS.split(",")]):
        im = Image.open(io.BytesIO(buf)); im.save(OUT / f"s_{x:06.2f}.jpg", quality=88); ims.append(im.resize((360, 640)))
    cols = min(6, len(ims)); c = Image.new("RGB", (360 * cols, 640 * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims): c.paste(im, ((i % cols) * 360, (i // cols) * 640))
    c.save(OUT / "sheet.jpg", quality=85); print("sheet"); sys.exit(0)
wavfile.write(OUT / "audio.wav", SR, (np.stack([mono, mono], 1) * 32767).astype(np.int16))
video = OUT / "kaaba_inside.mp4"; tmp = OUT / "kaaba_inside_tmp.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", str(OUT / "audio.wav"),
                       "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-t", f"{END:.2f}", "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
for _, buf in shots([i / FPS for i in range(int(round(END * FPS)))]): ff.stdin.write(buf)
ff.stdin.close(); assert ff.wait() == 0; tmp.rename(video)
print(json.dumps({"ok": True, "video": str(video), "seconds": round(END, 2)}))
