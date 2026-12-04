"""Story + music trial reel "two stories written apart" (An-Naba 78:8), 4 Dec 2026. Owner: "Videodaki her şey gerçekten iyi ...
bunu da sisteme ayrı olarak kaydet". Notes: README.md here and notes/owner_chat/video_playbook.md.

Our narration (Chatterbox English TTS, am_echo voice clone, emotion 0.7) -> 78:8 recited by Alafasy (Arabic lit word by word)
-> the meaning read by the TTS (text from scripts/ via reels.verse_meanings, lit word by word in the card) -> closing question.
Sound like the reference Reel: processed voice (EQ, compression, short room) at -14.5 LUFS, our own synthesized A minor
ambient bed (music.py) about 9 dB under it, with a riser + low boom at "Why is it taking so long?" and at the door/hearts.

python3 make.py <out_dir> [--stills=t1,t2,...]          (about 2 min)
python3 make.py --wt-prepare <dir>                        (en.wav + en_offsets.json for faster-whisper on asr-work)
Inputs (env, defaults): TTS=./tts (<id>.wav, else ./tts/<id>.flac), WT=./tts/whisper_words.json (+ en_offsets.json beside it),
CTC=./ctc (078008.json), AUD=/tmp/pr_aud (audio-fetch: audio/078008.mp3), SOUND=music|ambient.
"""
import json, os, re, subprocess, sys, wave
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
sys.path.insert(0, str(Path(__file__).parent))
REPO = HERE.parents[2]   # samples/story_video/<this> -> repo root
sys.path.insert(0, str(REPO / "scripts"))
from content import get  # noqa: E402
import reels as RL  # noqa: E402
import render as R  # noqa: E402

TTS = Path(os.environ.get("TTS", str(HERE / "tts")))
WT = Path(os.environ.get("WT", str(HERE / "tts" / "whisper_words.json")))
CTC = Path(os.environ.get("CTC", str(HERE / "ctc")))
AUD = Path(os.environ.get("AUD", "/tmp/pr_aud"))
SR, FPS = 44100, 30
S = json.load(open(HERE / "script.json"))["lines"]
for l in S:
    if l["kind"] == "meaning":   # the meaning after the recitation, read by the TTS: text only from the repo (scripts/find.py data)
        l["d"] = l["s"] = RL.verse_meanings(l["entry"])[1]
L = {l["id"]: l for l in S}
DHIKR_TAKE = os.environ.get("DHIKR", "dhikr_a")
HOOK_TAKE = os.environ.get("HOOK", "hook_ar")   # "dhikr" written in Arabic inside the English line: SILMA then says it as in Arabic (the first take said "dikr")
TEMPO = float(os.environ.get("TEMPO", "0.85"))   # the dhikr, slowed a little more than SILMA speed 0.72 (pitch kept)


def load(path, start=0.0, end=None, tempo=1.0):
    tmp = "/tmp/jw_seg.wav"
    af = ["-af", f"atempo={tempo}"] if tempo != 1.0 else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), *af, "-ac", "1", "-ar", str(SR), tmp], check=True)
    a, _ = sf.read(tmp, dtype="float32")
    return a[int(start * SR): int(end * SR) if end else None]


def trim(a, th_db=-42):
    """cut the silence at both ends of a TTS line (keeps 40 ms)"""
    fr = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(a[i:i + fr] ** 2) + 1e-12) for i in range(0, len(a) - fr, fr)])
    on = np.nonzero(20 * np.log10(e) > th_db + 20 * np.log10(e.max()))[0]
    a0, a1 = max(0, on[0] * fr - 4 * fr), min(len(a), (on[-1] + 1) * fr + 4 * fr)
    return a[a0:a1], a0 / SR


def level(a, target_db=-20.0):
    r = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2) + 1e-12)
    return a * (10 ** (target_db / 20) / r)


CUT_END = {}
# SILMA joins its text chunks with exact digital silence; these were too long (j5: "outweigh ... them" 0.42 s)
SHRINK = {"p9": 0.3}
# j5 read in one go put a chunk break between "outweigh" and "them"; it is read in two parts that break elsewhere
PARTS = {}
PART_GAP = 0.12


def shrink_silence(a, keep):
    """shorten every run of exact silence longer than `keep` (s); returns the audio and the cuts [(t, removed)]"""
    z = np.abs(a) < 1e-4
    out, cuts, i, n = [], [], 0, len(a)
    while i < n:
        if z[i]:
            j = i
            while j < n and z[j]:
                j += 1
            if (j - i) / SR > max(keep, 0.15):
                out.append(a[i:i + int(keep * SR)]); cuts.append((i / SR + keep, (j - i) / SR - keep))
            else:
                out.append(a[i:j])
            i = j
        else:
            j = i
            while j < n and not z[j]:
                j += 1
            out.append(a[i:j]); i = j
    return np.concatenate(out), cuts


CUTS, WT_PREP = {}, False


def shifted(x, cuts):
    """a time measured before the silences were shortened -> the time after"""
    return x - sum(r for c, r in cuts if x > c)


def tts_lines():
    """trimmed audio of every spoken line (narration and the Arabic of the hadith)"""
    out = {}
    for l in S:
        if "s" in l or l["kind"] == "dhikr":
            name = DHIKR_TAKE if l["kind"] == "dhikr" else (HOOK_TAKE if l["id"] == "hook" else l["id"])
            src = lambda n: TTS / f"{n}.wav" if (TTS / f"{n}.wav").exists() else HERE / "tts" / f"{n}.flac"
            if l["id"] in PARTS:
                ps = [trim(load(src(n)))[0] for n in PARTS[l["id"]]]
                a, off = np.concatenate([ps[0], np.zeros(int(PART_GAP * SR), np.float32), *ps[1:]]), 0.0
            else:
                a, off = trim(load(src(name), tempo=TEMPO if l["kind"] == "dhikr" else 1.0))
            if l["id"] in CUT_END:
                a = a[:int(CUT_END[l["id"]] * SR)].copy(); n = int(0.03 * SR); a[-n:] *= np.linspace(1, 0, n)
            cuts = []
            if l["id"] in SHRINK and not WT_PREP:
                a, cuts = shrink_silence(a, SHRINK[l["id"]])
            CUTS[l["id"]] = cuts
            out[l["id"]] = (level(a), off)
    return out


# ---------- narration word times (faster-whisper on asr-work) ----------
def wt_prepare(dst):
    """one file with every English line (1 s apart) for faster-whisper, and the Arabic line alone for CTC"""
    A = tts_lines()
    parts, offs, t = [], {}, 0.0
    for l in S:
        if "s" in l:
            a = A[l["id"]][0]
            offs[l["id"]] = [t, t + len(a) / SR]
            parts += [a, np.zeros(SR, np.float32)]
            t += len(a) / SR + 1.0
    sf.write(f"{dst}/en.wav", np.concatenate(parts), SR)
    json.dump(offs, open(f"{dst}/en_offsets.json", "w"), indent=1)


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align_words(disp, heard):
    """display words <-> whisper words (DP on letter similarity); unmatched display words get times between neighbours"""
    n, m = len(disp), len(heard)
    sim = lambda a, b: SequenceMatcher(None, norm(a), norm(b["w"])).ratio() if norm(a) and norm(b["w"]) else 0.0
    dp = np.zeros((n + 1, m + 1)); bt = np.zeros((n + 1, m + 1), int)
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] - 0.3
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] - 0.3
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            opts = [dp[i - 1][j - 1] + sim(disp[i - 1], heard[j - 1]) * 2 - 0.6, dp[i - 1][j] - 0.3, dp[i][j - 1] - 0.3]
            bt[i][j] = int(np.argmax(opts)); dp[i][j] = max(opts)
    i, j, pairs = n, m, {}
    while i > 0 and j > 0:
        if bt[i][j] == 0:
            pairs.setdefault(i - 1, []).append(j - 1); i, j = i - 1, j - 1
        elif bt[i][j] == 1:
            i -= 1
        else:
            j -= 1
    times = [None] * n
    for i_, js in pairs.items():
        times[i_] = [min(heard[j]["s"] for j in js), max(heard[j]["e"] for j in js)]
    known = [i for i in range(n) if times[i]]
    for i in range(n):
        if times[i] is None:
            a = max([k for k in known if k < i], default=None); b = min([k for k in known if k > i], default=None)
            t0 = times[a][1] if a is not None else (times[b][0] - 0.3 if b is not None else 0)
            t1 = times[b][0] if b is not None else t0 + 0.3
            times[i] = [t0, max(t0 + 0.1, t1)]
    return times


def line_words(l, heard_all, off):
    a, b = off
    heard = [w for w in heard_all if a - 0.6 <= (w["s"] + w["e"]) / 2 <= b + 0.6]
    disp = l["d"].split(" ")
    tm = align_words(disp, heard)
    return [{"d": d, "t0": max(0.0, t0 - a), "t1": max(0.12, t1 - a)} for d, (t0, t1) in zip(disp, tm)]


# ---------- ambient (no music): night wind, crickets, rain on the "trials" side ----------
def ambient(n, rain0, rain1, seed=7):
    rng = np.random.default_rng(seed)
    from scipy.signal import butter, lfilter
    def filt(x, lo=None, hi=None):
        if lo and hi: b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], "band")
        elif hi: b, a = butter(2, hi / (SR / 2), "low")
        else: b, a = butter(2, lo / (SR / 2), "high")
        return lfilter(b, a, x).astype(np.float32)
    t = np.arange(n) / SR
    wind = filt(np.cumsum(rng.standard_normal(n)).astype(np.float32), lo=60, hi=500)
    wind = wind / (np.abs(wind).max() + 1e-9) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 9.0) ** 2)
    out = 10 ** (-33 / 20) * wind
    cr = np.zeros(n, np.float32)
    for k in range(int(n / SR * 1.4)):
        t0 = rng.uniform(0, n / SR - 0.5); i = int(t0 * SR); L = int(0.16 * SR)
        tt = np.arange(L) / SR
        burst = np.sin(2 * np.pi * 4600 * tt) * (np.sin(2 * np.pi * 28 * tt) > 0.2) * np.hanning(L)
        cr[i:i + L] += burst.astype(np.float32) * rng.uniform(0.4, 1.0)
    out += 10 ** (-44 / 20) * cr
    rain = filt(rng.standard_normal(n).astype(np.float32), lo=800, hi=6000)
    env = np.clip((t - rain0) / 0.8, 0, 1) * np.clip((rain1 - t) / 1.0, 0, 1)
    out += 10 ** (-34 / 20) * rain / (np.abs(rain).max() + 1e-9) * env
    return out


# ---------- build ----------
def build():
    A = tts_lines()
    heard = [w for s in json.load(open(WT))["segments"] for w in s["words"]]
    offs = json.load(open(WT.parent / "en_offsets.json"))
    t = 0.8
    mix = np.zeros(int(120 * SR), np.float32)
    global REC
    REC = np.zeros(int(120 * SR), np.float32)   # the recitation, kept apart from the narration (not processed)
    lines = {}
    GAP = {"p1": 0.7, "p2": 0.3, "p3": 0.7, "p4": 0.4, "p5": 0.9, "p6": 0.4, "p7": 1.4, "p8": 0.5, "p9": 0.8, "p10": 0.4, "verse_78_8": 0.6, "m78_8": 1.0}
    for l in S:
        if l["kind"] == "recite":
            ctc = json.load(open(CTC / "078008.json"))["times"]
            a = level(load(AUD / "audio" / "078008.mp3"), -21.0)
            i = int(t * SR); REC[i:i + len(a)] += a
            vw = R._arabic_words(get(l["entry"])["arabic_display"])
            lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR, "words": [{"d": vw[j], "t0": t + ctc[j][0], "t1": t + ctc[j][1]} for j in range(len(vw))]}
            t += len(a) / SR + GAP[l["id"]]
            continue
        a, _ = A[l["id"]]
        i = int(t * SR); mix[i:i + len(a)] += a
        wl = [{**w, "t0": t + w["t0"], "t1": t + w["t1"]} for w in line_words(l, heard, offs[l["id"]])]
        lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR, "words": wl}
        t += len(a) / SR + GAP.get(l["id"], 0.4)
    return mix, lines, t


def chunks_of(lines):
    CH = []
    for l in S:
        if l["kind"] != "ours" or l["id"] in ("p7", "p11"):
            continue
        ws = lines[l["id"]]["words"]; cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            txt = " ".join(x["d"] for x in cur)
            nxt = ws[i + 1]["d"] if i + 1 < len(ws) else None
            if nxt is None or (re.search(r'[.?!:,]$', w["d"]) and len(cur) >= 3) or len(cur) >= 7 or len(txt) + 1 + len(nxt) > 36:
                CH.append(cur); cur = []
    out = []
    for j, c in enumerate(CH):
        start = c[0]["t0"] - 0.15
        end = min(CH[j + 1][0]["t0"] - 0.15, c[-1]["t1"] + 1.2) if j + 1 < len(CH) else c[-1]["t1"] + 1.2
        out.append({"start": round(start, 3), "end": round(end, 3),
                    "words": [{"d": w["d"], "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.15), 3)} for w in c]})
    return out


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    stills = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--stills=")), None)
    mix, lines, t_end = build()
    T = lambda i: lines[i]["t0"]
    E = lambda i: lines[i]["t1"]
    def W(i, word):
        return next(w["t0"] for w in lines[i]["words"] if w["d"].lower().startswith(word))
    close = E("p11") + 2.6
    END = close + 3.4
    n = int(END * SR)
    voice, rec = mix[:n], REC[:n]
    if os.environ.get("SOUND", "music") == "music":
        import music
        dw, hw = W("p9", "preparing"), W("p9", "two")
        secs = [(0, T("p2") - 0.4, "Am"), (T("p2") - 0.4, T("p4") - 0.3, "C"), (T("p4") - 0.3, T("p6") - 0.4, "Dsus"),
                (T("p6") - 0.4, dw, "Am"), (dw, END, "Am9")]
        bright = lambda x: 650 + 1300 * min(1, max(0, (x - (dw - 2.5)) / 3.0)) + 250 * min(1, max(0, (x - T("p6")) / 4.0))
        glint = [x for x in np.arange(1.5, END - 2, 2.3)]
        bg = music.bed(END, secs, bright, glint, [(T("p7"), 1.4), (dw, 2.4), (hw, 0)])
        sf.write("/tmp/pr_bg.wav", bg, SR)
    else:
        sf.write("/tmp/pr_bg.wav", ambient(n, T("p5") - 0.3, E("p5") + 0.8), SR)
    sf.write("/tmp/pr_voice.wav", voice, SR); sf.write("/tmp/pr_rec.wav", rec, SR)
    # the narration like the reference: warmth, presence, compression, a short room; music about 9 dB under it
    VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
              "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,"
              "aecho=0.85:0.5:38|61:0.18|0.12")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/pr_voice.wav", "-i", "/tmp/pr_rec.wav", "-i", "/tmp/pr_bg.wav", "-filter_complex",
                    f"[0]{VCHAIN}[v0];[v0][1]amix=inputs=2:normalize=0[vr];[vr]loudnorm=I=-14.5:LRA=4:TP=-1.5,aresample=44100[v];"
                    f"[2]loudnorm=I=-23.5:TP=-5,aresample=44100[b];[v][b]amix=inputs=2:normalize=0,alimiter=limit=0.95",
                    "-ar", str(SR), "-ac", "2", str(out / "audio.wav")], check=True)
    sc = [("together", 0.0, 0), ("split1", T("p2") - 0.5, 1), ("split2", T("p4") - 0.3, 1), ("together2", T("p6") - 0.4, 1), ("close", close - 0.3, 0)]
    scenes = [{"id": s, "t0": round(a, 3), "t1": round(sc[i + 1][1] if i + 1 < len(sc) else 9999, 3), "fade": f} for i, (s, a, f) in enumerate(sc)]
    cue = {"star": T("p1") + 2.0, "split0": T("p2") - 0.4, "pat": W("p2", "patience"), "taw": W("p3", "trust"),
           "pain": T("p4"), "trial": T("p5"), "grow": W("p5", "stronger"), "moon": T("p6"), "thread": T("p8"),
           "door": W("p9", "preparing"), "hearts": W("p9", "two"), "rays": W("p9", "hearts"), "chips": T("p11") + 1.4, "close": close}
    labels = [{"side": "L", "t0": cue["pat"], "t1": T("p4") - 0.5, "text": "PATIENCE"}, {"side": "R", "t0": cue["taw"], "t1": T("p4") - 0.5, "text": "TAWAKKUL"},
              {"side": "L", "t0": T("p4") + 0.1, "t1": T("p6") - 0.5, "text": "SILENT PAIN"}, {"side": "R", "t0": T("p5"), "t1": T("p6") - 0.5, "text": "TRIALS"}]
    big = [{"t0": T("p7") - 0.2, "t1": E("p7") + 1.6, "html": '<span class="q">“Why is it taking<br>so long?”</span>'},
           {"t0": T("p11") - 0.2, "t1": close, "html": 'Which one is being<br>written in your story<br>right now?'}]
    verse = {"words": lines["verse_78_8"]["words"], "en": RL.verse_meanings("quran:78:8")[1], "ref": "AN-NABA 78:8",
             "show0": T("verse_78_8") - 0.5, "show1": T("p11") - 0.5,
             "en0": T("verse_78_8") + 1.2,   # the meaning shows during the recitation as before; the TTS reading lights each word
             "enw": [{"d": w["d"], "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.15), 3)} for w in lines["m78_8"]["words"]] if "m78_8" in lines else None}
    data = {"scenes": scenes, "cue": cue, "chunks": chunks_of(lines), "labels": labels, "big": big, "verse": verse}
    (HERE / "page_run.html").write_text((HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    json.dump({k: [round(v["t0"], 2), round(v["t1"], 2)] for k, v in lines.items()}, open(out / "timeline.json", "w"), indent=0)
    print("length", round(END, 1))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{HERE / 'page_run.html'}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        if stills:
            for x in stills.split(","):
                pg.evaluate(f"window.render({float(x)})"); pg.screenshot(path=str(out / f"s_{float(x):06.2f}.jpg"), type="jpeg", quality=88)
            b.close(); return
        video, tmp = out / "two_stories_78_8.mp4", out / "tmp_two.mp4"
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-i", str(out / "audio.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                               "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-t", f"{END:.2f}",
                               "-movflags", "+faststart", str(tmp)], stdin=subprocess.PIPE)
        for i in range(int(round(END * FPS))):
            pg.evaluate(f"window.render({i / FPS})"); ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
        b.close()
    ff.stdin.close()
    if ff.wait() == 0:
        tmp.rename(video)
    print("ok", video)


if __name__ == "__main__":
    if sys.argv[1] == "--wt-prepare":
        WT_PREP = True
        wt_prepare(sys.argv[2])
    else:
        main()
