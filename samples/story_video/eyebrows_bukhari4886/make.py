"""Eyebrows / Bukhari 4886 story Reel (sample): SILMA narration (am_echo voice clone), the hadith's Arabic read by SILMA,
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

TTS = Path(os.environ.get("TTS", "/tmp/eb_tts"))
WT = Path(os.environ.get("WT", "/tmp/eb_wt/words.json"))
CTC = Path(os.environ.get("CTC", "/tmp/eb_ctc"))
AUD = Path(os.environ.get("AUD", "/tmp/eb_aud"))
SR, FPS = 44100, 30
S = json.load(open(HERE / "script.json"))["lines"]
L = {l["id"]: l for l in S}
RECITE = {"verse_59_7": ("059007", 23, 37, 33.6), "verse_39_53": ("039053", 0, 20, 0.0)}   # verse, words [a, b), start (s)


def load(path, start=0.0, end=None):
    tmp = "/tmp/eb_seg.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), tmp], check=True)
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


CUT_END = {"h03": 4.56}   # SILMA added a stray "-ful" after "beautiful" (heard by faster-whisper at 4.54-4.70 s)


def tts_lines():
    """trimmed audio of every spoken line (narration and the Arabic of the hadith)"""
    out = {}
    for l in S:
        if "s" in l:
            a, off = trim(load(TTS / f"{l['id']}.wav" if (TTS / f"{l['id']}.wav").exists() else HERE / "tts" / f"{l['id']}.flac"))
            if l["id"] in CUT_END:
                a = a[:int(CUT_END[l["id"]] * SR)].copy(); n = int(0.03 * SR); a[-n:] *= np.linspace(1, 0, n)
            out[l["id"]] = (level(a), off)
    return out


# ---------- narration word times (faster-whisper on asr-work) ----------
def wt_prepare(dst):
    """one file with every English line (1 s apart) for faster-whisper, and the Arabic line alone for CTC"""
    A = tts_lines()
    parts, offs, t = [], {}, 0.0
    for l in S:
        if "s" in l and l["kind"] != "hadith_ar":
            a = A[l["id"]][0]
            offs[l["id"]] = [t, t + len(a) / SR]
            parts += [a, np.zeros(SR, np.float32)]
            t += len(a) / SR + 1.0
    sf.write(f"{dst}/en.wav", np.concatenate(parts), SR)
    sf.write(f"{dst}/ar.wav", A["ar"][0], SR)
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
    ar_ctc = json.load(open(CTC / "ar.json"))["times"]
    t = 0.5
    mix = np.zeros(int(400 * SR), np.float32)
    lines, words = {}, {}

    def put(a, t0):
        i = int(t0 * SR); mix[i:i + len(a)] += a

    for idx, l in enumerate(S):
        if l["kind"] == "recite":
            v, wa, wb, st = RECITE[l["id"]]
            ctc = json.load(open(CTC / f"{v}.json"))["times"]
            a = level(load(AUD / "audio" / f"{v}.mp3", st), -21.0)
            n = int(0.03 * SR); a[:n] *= np.linspace(0, 1, n)
            put(a, t)
            vw = R._arabic_words(get(l["entry"])["arabic_display"])
            lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR,
                              "words": [{"d": vw[i], "t0": t + ctc[i][0] - st, "t1": t + ctc[i][1] - st} for i in range(wa, wb)]}
            t += len(a) / SR + 0.45
            continue
        a, _ = A[l["id"]]
        put(a, t)
        if l["kind"] == "hadith_ar":
            ws = l["d"].split(" ")
            assert len(ws) == len(ar_ctc), (len(ws), len(ar_ctc))
            wl = [{"d": w, "t0": t + s, "t1": t + e} for w, (s, e) in zip(ws, ar_ctc)]
        else:
            wl = [{**w, "t0": t + w["t0"], "t1": t + w["t1"]} for w in line_words(l, heard, offs[l["id"]])]
        lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR, "words": wl}
        nxt = S[idx + 1] if idx + 1 < len(S) else None
        end_sent = re.search(r'[.?!:]["”\']?$', l["d"]) is not None
        gap = 0.5 if l["kind"] == "ours" else (0.32 if end_sent else 0.16)
        if (nxt and nxt["kind"] in ("recite", "hadith_ar")) or l["kind"] == "hadith_ar":
            gap = 0.45
        if l["id"] == "hook2":
            gap = 0.6
        t += len(a) / SR + gap
    return mix, lines, t


def chunks_of(lines):
    """hadith captions: up to 6 words / 34 letters, a new chunk after a sentence or clause end"""
    CH = []
    for l in S:
        if l["kind"] != "hadith":
            continue
        ws = lines[l["id"]]["words"]; cur = []
        for i, w in enumerate(ws):
            cur.append(w)
            txt = " ".join(x["d"] for x in cur)
            nxt = ws[i + 1]["d"] if i + 1 < len(ws) else None
            if nxt is None or re.search(r'[.,;:?!]["”\']?$', w["d"]) or len(cur) >= 6 or len(txt) + 1 + len(nxt) > 34:
                CH.append(cur); cur = []
    out = []
    for j, c in enumerate(CH):
        start = c[0]["t0"] - 0.1
        end = min(CH[j + 1][0]["t0"] - 0.1, c[-1]["t1"] + 0.9) if j + 1 < len(CH) else c[-1]["t1"] + 0.6
        out.append({"id": j, "start": round(start, 3), "end": round(end, 3),
                    "words": [{"d": w["d"].replace("(ﷺ)", "(ﷺ)"), "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.15), 3)} for w in c]})
    return out


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    stills = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--stills=")), None)
    mix, lines, t_end = build()
    T = lambda i: lines[i]["t0"]
    E = lambda i: lines[i]["t1"]
    W = lambda i, n: lines[i]["words"][n]["t0"]
    close = E("out2") + 0.6
    END = close + 3.4
    mix = mix[:int(END * SR)]
    mix *= 0.89 / np.abs(mix).max()
    with wave.open(str(out / "audio.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())

    def word_idx(i, word):
        return next(n for n, w in enumerate(lines[i]["words"]) if w["d"].startswith(word))
    sc = [("hook", 0.0), ("teach", T("h00") - 0.3), ("four", T("h01") - 0.3), ("walk", T("h05") - 0.3),
          ("talk", T("h07") - 0.3), ("verse", T("verse_59_7") - 0.5), ("talk", T("h13") - 0.3), ("look", T("h17") - 0.3),
          ("last", T("h18") - 0.3), ("hope", T("out1") - 0.4), ("close", T("out2") - 0.3)]
    scenes = [{"id": s, "t0": round(a, 3), "t1": round(sc[i + 1][1] if i + 1 < len(sc) else 9999, 3)} for i, (s, a) in enumerate(sc)]
    who = {"h07": "ibn", "h08": "ibn", "h09": "umm", "h10": "ibn", "h11": "ibn", "h13": "umm", "h14": "ibn", "h15": "umm", "h16": "ibn"}
    speak = [{"who": w, "t0": T(i), "t1": E(i)} for i, w in who.items()]
    cue = {"teach": T("h00"), "tile0": T("h01"), "tile1": T("h02"), "tile2": T("h03"),
           "tile3": W("h03", word_idx("h03", "order")), "change": T("h04"),
           "walk0": T("h05"), "walk1": T("h06") + 0.8, "book": W("h09", word_idx("h09", "read")), "bookOff": T("verse_59_7"),
           "look0": T("h17"), "look1": W("h17", word_idx("h17", "could")) - 0.3, "ref0": E("h18") - 0.2, "ref1": T("out1") - 0.3,
           "close": close}
    ours = []
    for a, b, ids in [(0.2, T("hook2") - 0.2, ["hook1"]), (T("hook2") - 0.2, T("h00") - 0.35, ["hook2"]), (T("out1") - 0.3, E("verse_39_53") + 0.2, ["out1"]),
                      (T("out2") - 0.3, END + 1, ["out2"])]:
        ours.append({"show0": a, "show1": b, "words": [w for i in ids for w in lines[i]["words"]]})
    def verse(i, entry, en, show0, show1):
        return {"words": lines[i]["words"], "en": en, "ref": get(entry)["reference"],
                "show0": show0, "show1": show1, "en0": lines[i]["t0"] + 1.0}
    e597 = RL.verse_meanings("quran:59:7")[1]
    v1 = verse("verse_59_7", "quran:59:7", e597[e597.index("Whatever the Messenger"):], T("verse_59_7") - 0.4, E("verse_59_7") + 0.3)
    v2 = verse("verse_39_53", "quran:39:53", RL.verse_meanings("quran:39:53")[1], T("verse_39_53") - 0.4, E("verse_39_53") + 0.4)
    v2["small"] = True
    labels = [{"t0": 0, "t1": T("verse_59_7") - 0.4, "text": "SAHIH AL-BUKHARI 4886"},
              {"t0": T("verse_59_7") - 0.4, "t1": E("verse_59_7") + 0.3, "text": "AL-HASHR 59:7"},
              {"t0": E("verse_59_7") + 0.3, "t1": T("out1") - 0.3, "text": "SAHIH AL-BUKHARI 4886"},
              {"t0": T("out1") - 0.3, "t1": close, "text": "AZ-ZUMAR 39:53"}]
    data = {"scenes": scenes, "speak": speak, "cue": cue, "ours": ours, "chunks": chunks_of(lines),
            "ar": {"t0": T("ar"), "t1": E("ar"), "words": lines["ar"]["words"]}, "verses": [v1, v2], "labels": labels}
    (HERE / "page_run.html").write_text((HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    json.dump({k: [round(v["t0"], 2), round(v["t1"], 2)] for k, v in lines.items()}, open(out / "timeline.json", "w"), indent=0)
    print("length", round(END, 1), {s["id"] + str(i): s["t0"] for i, s in enumerate(scenes)})

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{HERE / 'page_run.html'}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        if stills:
            for x in stills.split(","):
                pg.evaluate(f"window.render({float(x)})"); pg.screenshot(path=str(out / f"s_{float(x):06.2f}.jpg"), type="jpeg", quality=88)
            b.close(); return
        video = out / "eyebrows_bukhari4886.mp4"
        tmp = out / "tmp_eyebrows.mp4"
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
        wt_prepare(sys.argv[2])
    else:
        main()
