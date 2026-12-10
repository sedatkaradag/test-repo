"""python3 make.py OUTDIR [--stills=t1,t2] [AUDIO_MP3]  -> OUTDIR/rajab_begun.mp4
Frames of page.html (Playwright, 30 fps) + Alafasy 9:36 (cut after anfusakum at the waqf) + soft night ambience."""
import json, math, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
FPS = 30
args = [a for a in sys.argv[1:] if not a.startswith("--")]
OUT = Path(args[0]); OUT.mkdir(parents=True, exist_ok=True)
MP3 = args[1] if len(args) > 1 else "/tmp/aud/audio/009036.mp3"
stills = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--stills=")), None)
S = json.load(open(HERE / "script.json"))

with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("pageerror", lambda e: print("pageerror:", e))
    pg.add_init_script("window.SCRIPT = " + json.dumps(S, ensure_ascii=False) + ";")
    pg.goto((HERE / "page.html").as_uri()); pg.wait_for_function("window.READY === true"); pg.evaluate("document.fonts.ready")
    TL = pg.evaluate("window.TL")
    if stills:
        for t in map(float, stills.split(",")):
            pg.evaluate(f"render({t})"); pg.screenshot(path=str(OUT / f"s_{t:06.2f}.jpg"), type="jpeg", quality=90)
        b.close(); sys.exit()
    nf = math.ceil(TL["END"] * FPS)
    tmp = OUT / "tmp_video.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(tmp)], stdin=subprocess.PIPE)
    for i in range(nf):
        pg.evaluate(f"render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
    ff.stdin.close(); assert ff.wait() == 0
    b.close()

# audio
SR = 48000
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", MP3, "-t", str(S["audio_end"]), "-af",
                f"afade=t=out:st={S['audio_end'] - 0.3}:d=0.3,loudnorm=I=-15:TP=-1.5:LRA=11,aresample={SR}", "-ac", "2", str(OUT / "rec.wav")], check=True)
rec, _ = sf.read(OUT / "rec.wav")
n = int(TL["END"] * SR); mix = np.zeros((n, 2))
i0 = int(TL["RS"] * SR); mix[i0:i0 + len(rec)] += rec[: n - i0]
rng = np.random.default_rng(4)
from scipy.signal import butter, sosfilt
wind = sosfilt(butter(2, 300, fs=SR, output="sos"), rng.standard_normal((n, 2)), axis=0)
t = np.arange(n) / SR
wind *= (0.6 + 0.4 * np.sin(t * 0.5))[:, None] * 0.05
crick = np.zeros(n)
for c0 in np.arange(0.5, TL["END"], 0.9):
    if rng.random() < 0.55:
        for r in range(3):
            s = int((c0 + r * 0.06) * SR); L = int(0.035 * SR)
            if s + L < n: crick[s:s + L] += np.sin(2 * np.pi * 4300 * np.arange(L) / SR) * np.hanning(L) * 0.006
VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
          "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.85:0.5:38|61:0.18|0.12")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(HERE / S["dua_tts"]["file"]), "-af", f"{VCHAIN},loudnorm=I=-15.5:TP=-1.5:LRA=7,aresample={SR}",
                "-ac", "2", str(OUT / "dua.wav")], check=True)
dua, _ = sf.read(OUT / "dua.wav"); j0 = int(TL["DS"] * SR); mix[j0:j0 + len(dua)] += dua[: n - j0]
# soft bed under the du'a and the end: a warm low drone (A2, E3, A3, slow swells) and a breath of air, no melody
bed = np.zeros((n, 2)); b0 = TL["REND"] - 0.4
tb = t - b0
env_b = np.clip(tb / 2.0, 0, 1) ** 2 * (tb > 0)
dr = sum(a * np.sin(2 * np.pi * f * t + ph) * (0.75 + 0.25 * np.sin(2 * np.pi * lf * t + ph))
         for f, a, lf, ph in ((110.0, 1.0, 0.07, 0.0), (164.81, 0.55, 0.11, 1.3), (220.0, 0.35, 0.09, 2.1), (329.63, 0.12, 0.13, 0.7)))
air = sosfilt(butter(2, [350, 1400], btype="band", fs=SR, output="sos"), rng.standard_normal(n)) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.08 * t))
bed[:, 0] = (dr * 0.022 + air * 0.035) * env_b; bed[:, 1] = (np.roll(dr, 240) * 0.022 + np.roll(air, 700) * 0.035) * env_b
mix += bed
mix += wind; mix[:, 0] += crick; mix[:, 1] += np.roll(crick, 300)
fo = int(0.8 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
mix[: int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))[:, None]
sf.write(OUT / "mix.wav", np.clip(mix, -1, 1), SR)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-i", str(OUT / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT / "tmp_final.mp4")], check=True)
(OUT / "tmp_final.mp4").rename(OUT / "rajab_begun.mp4"); print("ok", OUT / "rajab_begun.mp4", TL)
