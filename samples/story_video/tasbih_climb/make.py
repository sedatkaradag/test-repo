"""100 x Subhan Allah wa bihamdihi: a climb from cloud to cloud, one jump for each (trial Reel after Instagram DgiJ_FKvLXW).

Hook (read): "Say it once with each jump. Watch what 100 can do."; the dhikr is said once (SILMA, Arabic from the source);
then 100 jumps, the counter and the bar, a little light on the dhikr with each jump, small celebrations at 25, 50, 75;
at 100 the figure reaches a green island in the light and raises its arms. Then the Prophet's words (Sahih al-Bukhari 6405, the
English and the Arabic of the dhikr from scripts/), read: English by Chatterbox, the dhikr inside it by SILMA. Close: logo,
"And follow The Halal Algorithm for more reminders." (read). Sound: wind, a whoosh and a soft landing for each jump, a soft
bell for each count (brighter every 10, a chord at 25/50/75, a swell at 100). No music.

python3 make.py <out_dir> [--stills=t1,t2,...]
Inputs: tts/<id>.flac and tts/<id>_words.json ([{"w","s","e"}], seconds) for hook, said, h1, h2, follow; tts/dhikr.flac.
"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
TTS = Path(os.environ.get("TTS", str(HERE / "tts")))
SR, FPS = 44100, 30
S = json.load(open(HERE / "script.json"))
FIRST_GAPS, GAP, AIR = 1.2, 1.1, 0.52     # seconds between jumps (first five a little slower), time in the air


def load(path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "/tmp/tc_seg.wav"], check=True)
    return sf.read("/tmp/tc_seg.wav", dtype="float32")[0]


def voiced(a, th=-40):
    fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(a).max() + 1e-9)
    on = [i for i in range(0, len(a) - fr, fr) if 20 * np.log10(np.sqrt(np.mean(a[i:i + fr] ** 2)) + 1e-9) - ref > th]
    return on[0] / SR, (on[-1] + fr) / SR


def take(name):
    a = load(TTS / f"{name}.flac"); a0, a1 = voiced(a)
    w = json.load(open(TTS / f"{name}_words.json")) if (TTS / f"{name}_words.json").exists() else []
    return a, a0, a1, w


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


# ---------- sound effects, made here ----------
rng = np.random.default_rng(7)


def noise(n):
    return rng.standard_normal(n).astype(np.float32)


def bandsweep(dur, f0, f1, q=3.0):
    n = int(dur * SR); x = noise(n); y = np.zeros(n, np.float32)
    f = np.geomspace(f0, f1, n)
    b0 = b1 = 0.0
    for i in range(n):   # a simple resonant filter that moves (state-variable)
        w = 2 * np.sin(np.pi * f[i] / SR)
        b1 += w * (x[i] - b0 - b1 / q); b0 += w * b1
        y[i] = b1
    return y / (np.abs(y).max() + 1e-9)


def env(n, a, d):
    t = np.arange(n) / SR
    return (np.minimum(1, t / max(a, 1e-4)) * np.exp(-np.maximum(0, t - a) / d)).astype(np.float32)


def bell(freq, dur=1.6, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * (2.2 + m * 1.4)) for m, a in ((1, 1), (2.01, .35), (3.03, .16), (4.2, .07)))
    return (amp * y * np.minimum(1, t / 0.004)).astype(np.float32)


WHOOSH = bandsweep(0.34, 350, 1700) * env(int(0.34 * SR), 0.12, 0.12) * 0.5
THUMP = (np.sin(2 * np.pi * 85 * np.arange(int(.2 * SR)) / SR) * env(int(.2 * SR), .004, .05)).astype(np.float32)
PUFF = bandsweep(0.22, 900, 400, 1.2) * env(int(0.22 * SR), 0.01, 0.06) * 0.35
SCALE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21]   # pentatonic steps from A4


def add(buf, t, x, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if i < len(buf) and j > i:
        buf[i:j] += g * x[:j - i]


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    stills = next((x.split("=", 1)[1] for x in sys.argv[2:] if x.startswith("--stills=")), None)
    hook, h0, h1_, hw = take("hook")
    dh, d0, d1, _ = take("dhikr")
    said, s0, s1, sw = take("said")
    p1, p10, p11, p1w = take("h1")
    p2, p20, p21, p2w = take("h2")
    fo, f0, f1, fw = take("follow")
    voice_events = []
    # hook
    HT = 0.25 - h0
    shown = S["lines"][0]["d"].upper().split(" ")
    heard = [w for w in hw if norm(w["w"])]
    assert len(heard) == len(shown), [w["w"] for w in hw]
    hook_words = [{"d": d, "t0": round(HT + h["s"], 3), "g": d in ("100", "JUMP.")} for d, h in zip(shown, heard)]
    voice_events.append((HT, hook))
    t = HT + h1_ + 0.35
    hook_t1 = t + 0.1
    # the dhikr said once
    dh_t0 = t
    DT = t + 0.45 - d0
    voice_events.append((DT, dh))
    say0, say1 = DT + d0, DT + d1
    t = say1 + 0.55
    # the jumps
    jumps = []
    for k in range(100):
        jumps.append({"t0": round(t, 3), "air": AIR})
        t += FIRST_GAPS if k < 5 else GAP
    arrive = jumps[-1]["t0"] + AIR
    # the Prophet's words
    said_t0 = arrive + 1.9
    ST = said_t0 + 0.35 - s0
    voice_events.append((ST, said))
    t = ST + s1 + 0.25
    P1 = t - p10; voice_events.append((P1, p1)); t = P1 + p11 + 0.12
    DT2 = t - d0; voice_events.append((DT2, dh)); dk0, dk1 = DT2 + d0, DT2 + d1; t = dk1 + 0.12
    P2 = t - p20; voice_events.append((P2, p2)); t = P2 + p21
    said_t1 = t + 1.3
    # karaoke words of the saying, as in the source: "Whoever says, 'Subhan Allah wa bihamdihi,' one hundred times …"
    disp = S["saying"].split(" ")
    i_sub = next(i for i, w in enumerate(disp) if w.startswith("'Subhan"))
    i_end = next(i for i, w in enumerate(disp) if w.endswith("bihamdihi,'"))
    words = []
    hp1 = [w for w in p1w if norm(w["w"])]
    for j, d in enumerate(disp[:i_sub]):
        h = hp1[min(j, len(hp1) - 1)]; words.append({"d": d, "t0": round(P1 + h["s"], 3), "t1": round(P1 + h["e"], 3)})
    nd = i_end - i_sub + 1
    for j, d in enumerate(disp[i_sub:i_end + 1]):
        a = dk0 + (dk1 - dk0) * j / nd; words.append({"d": d, "t0": round(a, 3), "t1": round(a + (dk1 - dk0) / nd, 3)})
    hp2 = [w for w in p2w if norm(w["w"])]
    rest = disp[i_end + 1:]
    for j, d in enumerate(rest):
        h = hp2[min(round(j * len(hp2) / len(rest)), len(hp2) - 1)]
        words.append({"d": d, "t0": round(P2 + h["s"], 3), "t1": round(P2 + h["e"], 3)})
    for a, b in zip(words, words[1:]):   # keep the order, even where the times overlap
        b["t0"] = max(b["t0"], a["t0"] + 0.05)
    # close
    logo = said_t1 - 0.2
    FT = logo + 0.6 - f0; voice_events.append((FT, fo))
    fw_ = [w for w in fw if norm(w["w"]) == "follow"][0]
    END = FT + f1 + 1.6
    n = int(END * SR)
    # ---------- sound ----------
    voice = np.zeros(n, np.float32)
    for st, a in voice_events:
        add(voice, st, a)
    fx = np.zeros(n, np.float32)
    wind = noise(n)
    k = np.exp(-2 * np.pi * 500 / SR)   # one-pole low-pass for the wind
    y = np.zeros(n, np.float32); acc = 0.0
    for i in range(0, n):
        acc = (1 - k) * wind[i] + k * acc; y[i] = acc
    tt = np.arange(n) / SR
    rise = np.clip((tt - jumps[0]["t0"]) / (arrive - jumps[0]["t0"]), 0, 1)
    fx += (y / (np.abs(y).max() + 1e-9)) * (0.05 + 0.07 * rise) * (0.8 + 0.2 * np.sin(tt * 0.7)) * (1 - np.clip((tt - said_t0) / 3, 0, 0.7))
    for c, j in enumerate(jumps, 1):
        add(fx, j["t0"] - 0.02, WHOOSH, 0.55)
        land = j["t0"] + j["air"]
        add(fx, land, THUMP, 0.5); add(fx, land, PUFF, 0.6)
        f = 440 * 2 ** (SCALE[(c - 1) % len(SCALE)] / 12)
        add(fx, land, bell(f, 1.2, 0.16 if c % 10 else 0.3))
        if c in (25, 50, 75):
            for q, s in enumerate((0, 4, 7, 12)):
                add(fx, land + 0.08 * q, bell(440 * 2 ** (s / 12), 2.0, 0.18))
    for q, s in enumerate((0, 4, 7, 12, 16, 19, 24)):   # the swell at 100
        add(fx, arrive + 0.1 * q, bell(330 * 2 ** (s / 12), 3.5, 0.2))
    sf.write("/tmp/tc_voice.wav", voice, SR); sf.write("/tmp/tc_fx.wav", fx, SR)
    VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
              "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.85:0.5:38|61:0.18|0.12")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/tc_voice.wav", "-i", "/tmp/tc_fx.wav", "-filter_complex",
                    f"[0]{VCHAIN},loudnorm=I=-15:LRA=5:TP=-1.5,aresample={SR}[v];[1]loudnorm=I=-21:LRA=9:TP=-4,aresample={SR}[f];"
                    "[v][f]amix=inputs=2:normalize=0,alimiter=limit=0.95", "-ar", str(SR), "-ac", "2", str(out / "audio.wav")], check=True)
    data = {"hook": {"t1": hook_t1, "words": hook_words},
            "dh": {"t0": dh_t0, "ar": S["dhikr_ar"], "tr": S["dhikr_tr"], "en": S["dhikr_en"], "say0": say0, "say1": say1},
            "cnt": {"t0": say1 + 0.1}, "jumps": jumps,
            "said": {"t0": said_t0, "t1": said_t1, "words": words, "ref": S["source"].upper(), "ref0": P2 + p21 - 0.5},
            "end": {"arrive": arrive, "logo": logo, "follow": FT + fw_["s"], "follow1": FT + fw[-1]["e"]}}
    (HERE / "page_run.html").write_text((HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    json.dump({"hook": [0, round(hook_t1, 2)], "dhikr": [round(say0, 2), round(say1, 2)], "jump1": jumps[0]["t0"], "arrive": round(arrive, 2),
               "said": [round(said_t0, 2), round(said_t1, 2)], "end": round(END, 2)}, open(out / "timeline.json", "w"))
    print("length", round(END, 1))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{HERE / 'page_run.html'}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        if stills:
            for x in stills.split(","):
                pg.evaluate(f"window.render({float(x)})"); pg.screenshot(path=str(out / f"s_{float(x):06.2f}.jpg"), type="jpeg", quality=88)
            b.close(); return
        video, tmp = out / "tasbih_climb.mp4", out / "tmp_tc.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-i", str(out / "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-t", f"{END:.2f}",
                               "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for i in range(int(round(END * FPS))):
            pg.evaluate(f"window.render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
        b.close()
    ff.stdin.close()
    if ff.wait() == 0:
        tmp.rename(video)
    print("ok", video)


if __name__ == "__main__":
    main()
