"""A to Z Islamic Quiz, second edition (owner, 2 Dec: new questions, same format as az_quiz).
python3 make.py <out_dir> --part=1|2 [--stills=t1,...]     narration: tts/<id>.flac + .json (Kokoro am_echo 0.88, the owner's voice pick of 1 Dec)

25 letters (no X), split into two videos (owner, 19 Nov): part 1 = 13 letters from A, part 2 = the other 12 (field "p").
"Letter X." is read, then the question; a 1.5 s timer; the answer is stamped and read.
Difficulty over both parts 5 easy / 15 medium / 5 hard (field "d"), easy first within each part.
Questions and answers: questions.json (basic facts, source noted per item). Sound: voice, soft ticks, stamp, no music.

Voice v2 (owner, 5 Dec; TTS=tts_v2, the default): Chatterbox narration (am_echo, emotion 0.7), Arabic-name answers by SILMA
(names in Arabic script), see build_v2.py; processed like the story videos (EQ, compression, short room, -14.5 LUFS) over our
own ambient bed (story_video/sayyid_istighfar_bukhari6306/music.py) 9 dB under, with the ticks and the stamp. TTS=tts: the old Kokoro voice.
"""
import os
import io, json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
STILLS = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--stills=")), None)
FPS, SR, THINK = 30, 48000, 1.5
PART = int(next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--part=")), "1"))
LETTER = "L_"
TTSDIR = HERE / os.environ.get("TTS", "tts_v2")   # "Letter X." (bare capitals sounded odd to the owner)
Q = [q for q in json.load(open(HERE / "questions.json")) if q["p"] == PART]


def tts(i):
    j = json.load(open(TTSDIR / f"{i}.json"))
    tk = [x for x in j["tokens"] if x["start"] is not None and x["text"].strip()]
    a, b = max(0, tk[0]["start"] - .05), min(j["duration"], max(x["end"] for x in tk) + .1)
    return j, tk, a, b


segs, items = [], []
t = .4
j, tk, a, b = tts(f"intro_{PART}"); segs.append((f"intro_{PART}", t, a, b)); t += b - a + .9
for q in Q:
    item = {"l": q["l"], "a": q["a"], "start": round(t - .15, 3)}
    j, tk, a, b = tts(f"{LETTER}{q['l']}"); segs.append((f"{LETTER}{q['l']}", t, a, b)); t += b - a + .3
    j, tk, a, b = tts(f"q_{q['l']}"); segs.append((f"q_{q['l']}", t, a, b))
    # words of the question as shown (display text), timed by the voice's words in order
    shown = q["q"].split(" ")
    voice = [x for x in tk if any(ch.isalnum() for ch in x["text"])]
    times = [t + x["start"] - a for x in voice]
    item["words"] = [{"w": w, "s": round(times[min(i * len(times) // len(shown), len(times) - 1)], 3)} for i, w in enumerate(shown)]
    t += b - a
    item["think"] = round(t + .1, 3); t += THINK
    item["ans"] = round(t, 3)
    j, tk, a, b = tts(f"a_{q['l']}"); segs.append((f"a_{q['l']}", t, a, b)); t += b - a + .4
    item["next"] = round(t - .1, 3)
    items.append(item)
outro_t = t
j, tk, a, b = tts(f"outro_{PART}"); segs.append((f"outro_{PART}", t + .3, a, b)); t += .3 + b - a + 1.2
logo_t = t; END = round(t + 3.0, 2)
data = {"items": items, "outro_t": outro_t, "logo_t": logo_t, "end": END,
        "intro_hint": "Let’s see how many you get", "outro_hint": f"Comment your score  ?/{len(Q)}", "pill": f"PART {PART}",
        "logo": [str(p) for p in sorted((REPO / "samples/logo_draw/frames_800").iterdir())]}
mark = sorted((REPO / "samples/logo_draw/frames_478").iterdir())[-1]
page = (HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)).replace("__REPO__", str(REPO)).replace("__MARK__", str(mark))
run = OUT / "page_run.html"; run.write_text(page)
print("end", END, "letters", len(items))

from playwright.sync_api import sync_playwright


def shots(ts):
    with sync_playwright() as p:
        br = p.chromium.launch(); pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{run}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        for x in ts:
            pg.evaluate(f"window.render({x})"); yield x, pg.screenshot(type="jpeg", quality=90)
        br.close()


if STILLS:
    from PIL import Image
    ims = []
    for x, buf in shots([float(v) for v in STILLS.split(",")]):
        im = Image.open(io.BytesIO(buf)); im.save(OUT / f"s_{x:06.2f}.jpg", quality=88); ims.append(im.resize((360, 640)))
    cols = min(6, len(ims)); c = Image.new("RGB", (360 * cols, 640 * ((len(ims) + cols - 1) // cols)))
    for i, im in enumerate(ims): c.paste(im, ((i % cols) * 360, (i // cols) * 640))
    c.save(OUT / "sheet.jpg", quality=85); print("sheet"); sys.exit(0)

# ---------- audio ----------
N = int(END * SR); voice = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(3)
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)
for sid, t0, a, b in segs:
    x = load(TTSDIR / f"{sid}.flac")[int(a * SR):int(b * SR)]
    x = x / (np.sqrt(np.mean(x[np.abs(x) > .01] ** 2)) + 1e-9) * .1   # every line at the same level (two engines); f = int(.015 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    i = int(t0 * SR); voice[i:i + len(x)] += x[:N - i]
voice *= .12 / np.sqrt((voice[np.abs(voice) > 1e-4] ** 2).mean())
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def add(sig, t0, g):
    i = int(t0 * SR); j2 = min(N, i + len(sig))
    if 0 <= i < N: fx[i:j2] += sig[:j2 - i] * g
for it in items:
    for k in range(3):   # soft clock ticks during the 1.5 s timer
        n = int(.03 * SR); add(bp(rng.standard_normal(n), 1800, 6000) * np.exp(-np.arange(n) / (.004 * SR)), it["think"] + .1 + k * .5, .10 if k % 2 == 0 else .07)
    n = int(.25 * SR); tt = np.arange(n) / SR   # stamp
    add((np.sin(2 * np.pi * 95 * tt) * .8 + lp(rng.standard_normal(n), 900) * .5) * np.exp(-tt / .045), it["ans"] - .02, .32)
    n = int(.5 * SR); x = np.linspace(0, 1, n); add(bp(rng.standard_normal(n), 400, 3000) * x ** 1.5 * (1 - x) ** 2 * 3, it["start"] - .2, .05)
# ---------- music: our ambient bed, a chord per question (Am F C G), brighter towards the end ----------
sys.path.insert(0, str(HERE.parent / "sayyid_istighfar_bukhari6306"))   # music.py with F and G chords
import music
CH = ["Am", "F", "C", "G"]
bounds = [0.0] + [it["start"] for it in items[1:]] + [outro_t, END]
secs = [(bounds[k], bounds[k + 1], CH[k % 4]) for k in range(len(bounds) - 2)] + [(outro_t, END, "Am9")]
bright = lambda x: 650 + 450 * x / END
bed = music.bed(END, secs, bright, [it["ans"] + .05 for it in items], [(outro_t, 1.6)])
bed = np.interp(np.arange(N) / SR, np.arange(len(bed)) / music.SR, bed) if music.SR != SR else bed[:N]
VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
          "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,"
          "aecho=0.85:0.5:38|61:0.18|0.12")
fx /= np.abs(fx).max() / .25
for nm, x in (("v", voice), ("m", bed), ("f", fx)):
    wavfile.write(OUT / f"bus_{nm}.wav", SR, (np.clip(x, -1, 1) * 32767).astype(np.int16))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(OUT / "bus_v.wav"), "-i", str(OUT / "bus_m.wav"), "-i", str(OUT / "bus_f.wav"),
                "-filter_complex", f"[0]{VCHAIN},loudnorm=I=-14.5:LRA=4:TP=-1.5,aresample={SR}[v];[1]loudnorm=I=-24:TP=-5,aresample={SR}[m];"
                f"[2]volume=0.9[f];[v][m][f]amix=inputs=3:normalize=0,alimiter=limit=0.95",
                "-ar", str(SR), "-ac", "2", str(OUT / "mix.wav")], check=True)
video = OUT / f"az_quiz_part{PART}.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-i", str(OUT / "mix.wav"),
                       "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-t", f"{END:.2f}", "-movflags", "+faststart", str(video)], stdin=subprocess.PIPE)
for _, buf in shots([i / FPS for i in range(int(round(END * FPS)))]):
    ff.stdin.write(buf)
ff.stdin.close(); assert ff.wait() == 0
print(json.dumps({"ok": True, "video": str(video), "seconds": END}))
