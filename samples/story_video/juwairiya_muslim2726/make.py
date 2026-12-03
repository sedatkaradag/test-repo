"""Juwairiya / Sahih Muslim 2726 dhikr Reel: SILMA narration (am_echo voice clone), the hadith's Arabic read by SILMA,
Al-Hashr 59:7 and Az-Zumar 39:53 recited by Alafasy, flat scenes in an arch, word-by-word captions.

python3 make.py <out_dir> [--stills=t1,t2,...]
Inputs (env, defaults): TTS=/tmp/eb_tts (tts-out: <line id>.wav), WT=/tmp/eb_wt/words.json (whisper word times of the
narration, see wt_prepare/wt_read below), CTC=/tmp/eb_ctc (059007.json, 039053.json, ar.json), AUD=/tmp/eb_aud (audio/*.mp3).
"""
import json, os, re, subprocess, sys, wave
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from content import get  # noqa: E402
import reels as RL  # noqa: E402
import render as R  # noqa: E402

TTS = Path(os.environ.get("TTS", "/tmp/jw_tts"))
WT = Path(os.environ.get("WT", str(HERE / "tts/whisper_words.json")))
CTC = Path(os.environ.get("CTC", str(HERE / "ctc")))
AUD = Path(os.environ.get("AUD", "/tmp/eb_aud"))
SR, FPS = 44100, 30
S = json.load(open(HERE / "script.json"))["lines"]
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
SHRINK = {"j0": 0.18, "guide": 0.3}
# j5 read in one go put a chunk break between "outweigh" and "them"; it is read in two parts that break elsewhere
PARTS = {"j5": ["j5a", os.environ.get("J5B", "j5b2")]}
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
    sf.write(f"{dst}/dhikr.wav", A["dhikr1"][0], SR)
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


# ---------- build ----------
def build():
    A = tts_lines()
    heard = [w for s in json.load(open(WT))["segments"] for w in s["words"]]
    offs = json.load(open(WT.parent / "en_offsets.json"))
    # CTC times were measured on the untouched take: stretch them and drop the trimmed lead-in
    off = A["dhikr1"][1]
    dctc = [[s0 / TEMPO - off, s1 / TEMPO - off] for s0, s1 in json.load(open(CTC / f"{DHIKR_TAKE}.json"))["times"]]
    t = 0.5
    mix = np.zeros(int(300 * SR), np.float32)
    lines = {}
    GAP = {"hook": 0.6, "words": 0.6, "stay": 0.8, "j5": 0.9, "dhikr1": 1.3, "dhikr2": 1.3, "dhikr3": 1.0, "imagine": 0.5, "guide": 0.8}
    for l in S:
        a, _ = A[l["id"]]
        i = int(t * SR); mix[i:i + len(a)] += a
        if l["kind"] == "dhikr":
            ws = l["d"].split(" ")
            assert len(ws) == len(dctc), (len(ws), len(dctc))
            wl = [{"d": w, "t0": t + s, "t1": t + e} for w, (s, e) in zip(ws, dctc)]
        else:
            cu = CUTS.get(l["id"], [])
            wl = [{**w, "t0": t + shifted(w["t0"], cu), "t1": t + shifted(w["t1"], cu)} for w in line_words(l, heard, offs[l["id"]])]
        lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR, "words": wl}
        end_sent = re.search(r'[.?!:]["”\']?$', l["d"]) is not None
        t += len(a) / SR + GAP.get(l["id"], 0.32 if end_sent else 0.16)
    return mix, lines, t


def chunks_of(lines):
    """captions at the top: up to 10 words / 58 letters, a new chunk after a sentence end"""
    CH = []
    for l in S:
        if l["kind"] == "dhikr":
            continue
        ws = lines[l["id"]]["words"]; cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            txt = " ".join(x["d"] for x in cur)
            nxt = ws[i + 1]["d"] if i + 1 < len(ws) else None
            if nxt is None or re.search(r'[.?!:]["”\']?$', w["d"]) and len(cur) >= 3 or len(cur) >= 10 or len(txt) + 1 + len(nxt) > 58:
                CH.append(cur); cur = []
    out = []
    for j, c in enumerate(CH):
        start = c[0]["t0"] - 0.12
        end = min(CH[j + 1][0]["t0"] - 0.12, c[-1]["t1"] + 1.0) if j + 1 < len(CH) else c[-1]["t1"] + 3.0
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
        return next(w["t0"] for w in lines[i]["words"] if w["d"].startswith(word))
    close = E("send") + 0.5
    END = close + 3.4
    mix = mix[:int(END * SR)]
    mix *= 0.89 / np.abs(mix).max()
    with wave.open(str(out / "audio.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    sc = [("hook", 0.0), ("mosque", T("words") - 0.3), ("stay", T("stay") - 0.3), ("room", T("j0") - 0.4),
          ("scale2", T("j4") - 0.3), ("dhikr", T("dhikr1") - 0.7), ("guide", T("imagine") - 0.4), ("close", E("guide") + 1.6)]
    scenes = [{"id": s, "t0": round(a, 3), "t1": round(sc[i + 1][1] if i + 1 < len(sc) else 9999, 3)} for i, (s, a) in enumerate(sc)]
    cue = {"tip": W("hook", "outweigh"), "tip2": W("j5", "outweigh"), "room": T("j0"), "noon0": T("j0") + 1.0, "noon1": T("j1") + 1.5,
           "door": T("j1"), "lamps": T("imagine"), "guide0": T("guide"), "guide1": E("guide") + 1.4, "close": close}
    dhikr = []
    for n, i in enumerate(["dhikr1", "dhikr2", "dhikr3"]):
        dhikr.append({"t0": T(i), "t1": E(i), "words": lines[i]["words"],
                      "show0": T(i) - (0.6 if n == 0 else 0.65), "show1": E(i) + (0.65 if n < 2 else 0.9)})
    labels = [{"t0": T("j0") - 0.4, "t1": E("dhikr3") + 0.9, "text": "SAHIH MUSLIM 2726"},
              {"t0": T("guide") - 0.2, "t1": E("guide") + 1.4, "text": "SAHIH MUSLIM 1893"}]
    data = {"scenes": scenes, "cue": cue, "chunks": chunks_of(lines), "dhikr": dhikr,
            "dhikrEn": next(l["en"] for l in S if l["kind"] == "dhikr"), "labels": labels}
    (HERE / "page_run.html").write_text((HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    json.dump({k: [round(v["t0"], 2), round(v["t1"], 2)] for k, v in lines.items()}, open(out / "timeline.json", "w"), indent=0)
    print("length", round(END, 1), {s["id"]: s["t0"] for s in scenes})
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{HERE / 'page_run.html'}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        if stills:
            for x in stills.split(","):
                pg.evaluate(f"window.render({float(x)})"); pg.screenshot(path=str(out / f"s_{float(x):06.2f}.jpg"), type="jpeg", quality=88)
            b.close(); return
        video, tmp = out / "juwairiya_muslim2726.mp4", out / "tmp_juwairiya.mp4"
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
