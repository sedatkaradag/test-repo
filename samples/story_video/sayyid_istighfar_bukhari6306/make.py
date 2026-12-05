"""Sayyid al-Istighfar (Sahih al-Bukhari 6306): story + music Reel after Instagram DfaDeZGsYPz (5 Dec 2026).
Made the way of samples/story_video/two_stories_78_8 (owner: "bu şekilde başka şeyler üretebiliriz"): our English
narration in Chatterbox (am_echo, emotion 0.7), the du'a itself read in Arabic phrase by phrase (lit word by word, with the
source's transliteration under it), the virtue read from the source, processed voice over our own synthesized music bed.
Every hadith word comes from scripts/find.py through build_script.py (script.json); nothing of it is typed here.

python3 make.py <out_dir> [--stills=t1,t2,...]
python3 make.py --wt-prepare <dir>     (en.wav + en_offsets.json for faster-whisper; dua.wav + dua_offsets.json +
                                        dua_words.json for faster-whisper (ar) and CTC on asr-work)
Inputs (env, defaults): TTS=./tts (English lines <id>.wav, else ./tts/<id>.flac), DUA=./tts (d1..d8), WT=./tts/whisper_words.json
(+ en_offsets.json), CTC=./tts/dua_ctc.json (+ dua_offsets.json), ARTEMPO=0.88 (tempo of the Arabic, pitch kept; CTC is measured on the slowed dua.wav), N1 (spelling take of n1).
"""
import json, os, re, subprocess, sys
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
TTS = Path(os.environ.get("TTS", str(HERE / "tts")))
DUA = Path(os.environ.get("DUA", str(HERE / "tts")))
WT = Path(os.environ.get("WT", str(HERE / "tts" / "whisper_words.json")))
CTC = Path(os.environ.get("CTC", str(HERE / "tts" / "dua_ctc.json")))
ARTEMPO = float(os.environ.get("ARTEMPO", "0.92"))   # the Arabic a little slower (pitch kept), to follow along
N1 = os.environ.get("N1", "")                       # which take of n1 (file n1<N1>)
N10 = os.environ.get("N10", "d")                    # which take of the closing line (file n10<N10>)
AR_TTS = json.load(open(HERE / "tts" / "ar_tts_input.json"))
SR, FPS = 44100, 30
J = json.load(open(HERE / "script.json"))
S = J["lines"]
L = {l["id"]: l for l in S}
WT_PREP = False


def load(path, tempo=1.0):
    tmp = "/tmp/si_seg.wav"
    af = ["-af", f"atempo={tempo}"] if tempo != 1.0 else []
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), *af, "-ac", "1", "-ar", str(SR), tmp], check=True)
    return sf.read(tmp, dtype="float32")[0]


def trim(a, th_db=-42):
    fr = int(0.01 * SR)
    e = np.array([np.sqrt(np.mean(a[i:i + fr] ** 2) + 1e-12) for i in range(0, len(a) - fr, fr)])
    on = np.nonzero(20 * np.log10(e) > th_db + 20 * np.log10(e.max()))[0]
    a0, a1 = max(0, on[0] * fr - 4 * fr), min(len(a), (on[-1] + 1) * fr + 4 * fr)
    return a[a0:a1], a0 / SR


def level(a, target_db=-20.0):
    r = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2) + 1e-12)
    return a * (10 ** (target_db / 20) / r)


def src(d, n):
    return d / f"{n}.wav" if (d / f"{n}.wav").exists() else HERE / "tts" / f"{n}.flac"


SHRINK = {}                                  # line -> (t0, t1, keep): shorten quiet runs inside a line
CUTS = {}


def shrink(a, t0, t1, keep, rel_db=-38):
    """shorten every quiet run between t0 and t1 (s) to `keep` seconds; returns the audio and [(where, how much was taken)]"""
    fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(a).max() + 1e-9)
    e = [20 * np.log10(np.sqrt(np.mean(a[i:i + fr] ** 2)) + 1e-9) - ref for i in range(0, len(a) - fr, fr)]
    q = [t0 * 100 <= i < t1 * 100 and v < rel_db for i, v in enumerate(e)]
    cuts, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]:
                j += 1
            if (j - i) * 0.01 > keep:
                cuts.append(((i * 0.01 + keep / 2), (j - i) * 0.01 - keep))
            i = j
        else:
            i += 1
    out, last = [], 0
    for pos, d in cuts:
        p = int(pos * SR); out += [a[last:p]]; last = p + int(d * SR)
    out.append(a[last:])
    return np.concatenate(out), cuts


def tts_lines():
    """English lines (TTS dir) and the Arabic (DUA dir): n5a, the name, and d1..d8, each du'a phrase read with the next word after it."""
    out = {}
    for l in S:
        if "s" in l:
            a, o = trim(load(src(TTS, l["id"] + {"n1": N1, "n10": N10}.get(l["id"], ""))))
            if l["id"] in SHRINK and not WT_PREP:
                a, CUTS[l["id"]] = shrink(a, *SHRINK[l["id"]])
            out[l["id"]] = (a, o)
    for n in AR_IDS:
        out[n] = trim(load(src(DUA, n), tempo=ARTEMPO))
    return {k: (level(a), o) for k, (a, o) in out.items()}


DUA_IDS = [l["id"] for l in S if l["kind"] == "dua"]
PIECES = AR_TTS["pieces"]                    # phrase -> the pieces it was read in (phrase 7: two, cut at its comma)
AR_IDS = ["n5a"] + [p["id"] for d in DUA_IDS for p in PIECES[d]]
AR_WORDS = {"n5a": L["n5a"]["ar"].split(" ")}
for d in DUA_IDS:
    for p in PIECES[d]:
        AR_WORDS[p["id"]] = p["words"]
TAIL = {"d7": 1.3}                           # owner: hold the last ī of "faghfir lī" a little
COMMA = {"d7": (2, 0.2)}                     # phrase -> (word after which, seconds): a pause added at the comma (bidhanbī,)
PIECE_GAP = 0.22                             # the comma inside phrase 7


def wt_prepare(dst):
    A = tts_lines()
    parts, offs, t = [], {}, 0.0
    for l in S:
        if "s" in l:
            a = A[l["id"]][0]; offs[l["id"]] = [t, t + len(a) / SR]; parts += [a, np.zeros(SR, np.float32)]; t += len(a) / SR + 1.0
    sf.write(f"{dst}/en.wav", np.concatenate(parts), SR); json.dump(offs, open(f"{dst}/en_offsets.json", "w"), indent=1)
    parts, offs, t, words = [], {}, 0.0, []
    for n in AR_IDS:
        a = A[n][0]; offs[n] = [t, t + len(a) / SR]; parts += [a, np.zeros(SR, np.float32)]; t += len(a) / SR + 1.0; words += AR_WORDS[n]
    sf.write(f"{dst}/dua.wav", np.concatenate(parts), SR); json.dump(offs, open(f"{dst}/dua_offsets.json", "w"), indent=1)
    json.dump(words, open(f"{dst}/dua_words.json", "w"), ensure_ascii=False)


def fade(a, ms_in=8, ms_out=30):
    a = a.copy()
    n = min(len(a) // 2, int(ms_in / 1000 * SR)); a[:n] *= np.linspace(0, 1, n, dtype=np.float32)
    n = min(len(a) // 2, int(ms_out / 1000 * SR)); a[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    return a


def quietest(a, t0, t1, fr=0.01):
    """the start of the quietest 10 ms frame between t0 and t1 (s): where one word ends and the next begins"""
    i0, i1 = max(0, int(t0 * SR)), min(len(a), int(t1 * SR))
    n = int(fr * SR)
    e = [np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(i0, max(i0 + 1, i1 - n), n // 2)]
    return (i0 + int(np.argmin(e)) * (n // 2)) / SR


def stretch_tail(a, factor, dur=0.13):
    """slow the last `dur` seconds of voice (before any silence at the end) by `factor`, pitch kept: a held final vowel"""
    fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(a).max() + 1e-9)
    e = [20 * np.log10(np.sqrt(np.mean(a[i:i + fr] ** 2)) + 1e-9) - ref for i in range(0, len(a) - fr, fr)]
    end = (max(i for i, v in enumerate(e) if v > -35) + 1) * fr
    n = int(dur * SR)
    sf.write("/tmp/si_tail.wav", a[end - n:end], SR)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "/tmp/si_tail.wav", "-af", f"atempo={1 / factor:.4f}", "/tmp/si_tail2.wav"], check=True)
    tl = sf.read("/tmp/si_tail2.wav", dtype="float32")[0]
    x = int(0.012 * SR); r = np.linspace(0, 1, x, dtype=np.float32)
    head = a[:end - n].copy()
    head[-x:] = head[-x:] * (1 - r) + tl[:x] * r
    return np.concatenate([head, tl[x:], a[end:]])


def ar_parts(A):
    """Every piece is read on its own (its last vowel written long in the TTS input, so it is not dropped at the pause) and
    used whole: nothing added, nothing cut. Word times from CTC on wt_prepare's dua.wav (same tempo)."""
    ctc = json.load(open(CTC)); offs = json.load(open(CTC.parent / "dua_offsets.json"))
    cw = list(zip(ctc["words"], ctc["times"]))
    k, cut, name = 0, {}, None
    for n in AR_IDS:
        m = len(AR_WORDS[n]); o = offs[n][0]
        ws = [{"d": w, "t0": tt[0] - o, "t1": tt[1] - o} for w, tt in cw[k:k + m]]; k += m
        if n == "n5a":
            name = ws
            continue
        a = A[n][0]
        if n in COMMA:   # add silence at the quietest point between the two words; nothing is cut
            j, dur = COMMA[n]
            c = quietest(a, ws[j]["t1"] - 0.06, ws[j + 1]["t0"] + 0.02)
            i = int(c * SR)
            a = np.concatenate([fade(a[:i], 1, 15), np.zeros(int(dur * SR), np.float32), fade(a[i:], 15, 1)])
            for w in ws[j + 1:]:
                w["t0"] += dur; w["t1"] += dur
        if n in TAIL:
            a = stretch_tail(a, TAIL[n])
        ws[-1]["t1"] = len(a) / SR
        cut[n] = (fade(a, 5, 40), ws)
    out = {}
    for d in DUA_IDS:
        segs, words, t = [], [], 0.0
        for j, p in enumerate(PIECES[d]):
            a, ws = cut[p["id"]]
            if j:
                segs.append(np.zeros(int(PIECE_GAP * SR), np.float32)); t += PIECE_GAP
            segs.append(a); words += [{**w, "t0": w["t0"] + t, "t1": w["t1"] + t} for w in ws]; t += len(a) / SR
        out[d] = (np.concatenate(segs), words)
    return name, out


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def align_words(disp, heard):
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
    sh = lambda t: t - sum(d for p, d in CUTS.get(l["id"], []) if p < t)
    return [{"d": d, "t0": sh(max(0.0, t0 - a)), "t1": sh(max(0.12, t1 - a))} for d, (t0, t1) in zip(disp, align_words(disp, heard))]


GAP = {"n1": 0.3, "n1b": 0.7, "n2": 0.5, "n3": 0.8, "n4": 0.35, "n5a": 0.35, "n5": 0.9, "n6": 1.0, "d8": 1.3, "n7": 0.35, "v1": 0.7, "v2": 1.1, "n8": 0.6, "n9": 2.0}


def build():
    A = tts_lines()
    heard = [w for s in json.load(open(WT))["segments"] for w in s["words"]]
    offs = json.load(open(WT.parent / "en_offsets.json"))
    name, parts = ar_parts(A)
    t = 0.8
    mix = np.zeros(int(150 * SR), np.float32)
    lines = {}
    for l in S:
        if l["kind"] == "dua":
            a, ws = parts[l["id"]]
        else:
            a = A[l["id"]][0]
        i = int(t * SR); mix[i:i + len(a)] += a
        if l["kind"] == "dua":
            wl = [{"d": w["d"], "t0": t + w["t0"], "t1": t + w["t1"]} for w in ws]
            gap = GAP.get(l["id"], 0.75)
        elif l["kind"] == "name":
            wl = [{"d": w["d"], "t0": t + w["t0"], "t1": t + w["t1"]} for w in name]
            gap = GAP.get(l["id"], 0.5)
        else:
            wl = [{**w, "t0": t + w["t0"], "t1": t + w["t1"]} for w in line_words(l, heard, offs[l["id"]])]
            gap = GAP.get(l["id"], 0.5)
        lines[l["id"]] = {"t0": t, "t1": t + len(a) / SR, "words": wl}
        t += len(a) / SR + gap
    return mix, lines


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    stills = next((a.split("=", 1)[1] for a in sys.argv[2:] if a.startswith("--stills=")), None)
    mix, lines = build()
    T = lambda i: lines[i]["t0"]
    E = lambda i: lines[i]["t1"]
    def W(i, word, nth=0):
        ws = [w for w in lines[i]["words"] if norm(w["d"]).startswith(norm(word))]
        return ws[nth]["t0"]
    close = E("n9") + 1.4
    END = E("n10") + 2.2
    n = int(END * SR)
    voice = mix[:n]
    # ---------- music: our own A minor bed; it opens up through the du'a, a boom at the name and at "people of Paradise" ----------
    import music
    dua = [f"d{k}" for k in range(1, 9)]
    secs = [(0, T("n4") - 0.3, "Am"), (T("n4") - 0.3, T("n6") - 0.3, "C"), (T("n6") - 0.3, T("d3") - 0.4, "Am"), (T("d3") - 0.4, T("d5") - 0.4, "F"),
            (T("d5") - 0.4, T("d7") - 0.4, "C"), (T("d7") - 0.4, T("n7") - 0.3, "G"), (T("n7") - 0.3, W("v1", "he", 0) - 0.2, "Am"),
            (W("v1", "he", 0) - 0.2, T("v2") - 0.3, "C"), (T("v2") - 0.3, W("v2", "he", 0) - 0.2, "Am"), (W("v2", "he", 0) - 0.2, T("n8") - 0.3, "C"),
            (T("n8") - 0.3, T("n9") - 0.3, "F"), (T("n9") - 0.3, close, "Esus"), (close, END, "Am9")]
    lit = lambda x: min(1, max(0, (x - T("d1")) / (E("d8") - T("d1"))))
    bright = lambda x: 600 + 900 * lit(x) * (1 if x < T("n7") else 0.6) + 500 * min(1, max(0, (x - T("n5a")) / 1.5)) * (1 if x < T("n6") else 0)
    glint = [x for x in np.arange(1.5, END - 2, 2.3)]
    hits = [(T("n5a"), 1.6), (T("d1") - 0.3, 0), (W("v2", "people"), 2.0)]
    bg = music.bed(END, secs, bright, glint, hits)
    sf.write("/tmp/si_bg.wav", bg, SR); sf.write("/tmp/si_voice.wav", voice, SR)
    VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
              "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,"
              "aecho=0.85:0.5:38|61:0.18|0.12")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/si_voice.wav", "-i", "/tmp/si_bg.wav", "-filter_complex",
                    f"[0]{VCHAIN},loudnorm=I=-14.5:LRA=4:TP=-1.5,aresample=44100[v];"
                    f"[1]loudnorm=I=-23.5:TP=-5,aresample=44100[b];[v][b]amix=inputs=2:normalize=0,alimiter=limit=0.95",
                    "-ar", str(SR), "-ac", "2", str(out / "audio.wav")], check=True)
    # ---------- page data ----------
    sc = [("hook", 0.0, 1), ("clock", T("n2") - 0.3, 1), ("crowd", T("n3") - 0.3, 1), ("title", T("n4") - 0.3, 1), ("here", T("n6") - 0.3, 1),
          ("dua", T("d1") - 0.7, 1), ("virtue", T("n7") - 0.4, 1), ("save", T("n8") - 0.3, 1), ("last", T("n9") - 0.3, 1), ("close", close - 0.3, 0)]
    scenes = [{"id": s, "t0": round(a, 3), "t1": round(sc[i + 1][1] if i + 1 < len(sc) else 9999, 3), "fade": f} for i, (s, a, f) in enumerate(sc)]
    send = {s["id"]: s["t1"] for s in scenes}
    def head(i, gold, t1, top=250):
        ws = lines[i]["words"]
        return {"id": i, "t0": ws[0]["t0"] - 0.2, "t1": t1, "top": top,
                "words": [{"d": w["d"], "t0": round(w["t0"], 3), "g": any(norm(w["d"]) in [norm(x) for x in g.split(" ")] and gi <= j < gi + len(g.split(" "))
                                                                         for g, gi in gold)} for j, w in enumerate(ws)]}
    def at(i, phrase):   # the index where a phrase starts in a line's words
        ws = [norm(w["d"]) for w in lines[i]["words"]]; p = [norm(x) for x in phrase.split(" ")]
        return next(j for j in range(len(ws)) if ws[j:j + len(p)] == p)
    G = lambda i, *ps: [(p, at(i, p)) for p in ps]
    lines["hook"] = {"t0": T("n1"), "t1": E("n1b"), "words": lines["n1"]["words"] + lines["n1b"]["words"]}   # one headline, two takes
    heads = [head("hook", G("hook", "die that day,", "people of Paradise."), send["hook"]),
             head("n2", G("n2", "less than a minute."), send["clock"]),
             head("n3", G("n3", "by heart?"), send["crowd"]),
             head("n6", G("n6", "Here it is."), send["here"]),
             head("n8", G("n8", "save this,"), send["save"]),
             head("n9", G("n9", "our last."), send["last"])]
    labels = [{"t0": T("n4") - 0.2, "t1": send["title"], "text": "THE PROPHET ﷺ CALLED IT"},
              {"t0": T("d1") - 0.6, "t1": send["dua"], "text": "SAYYID AL-ISTIGHFAR", "ref": J["source"].upper()},
              {"t0": T("n7") - 0.2, "t1": send["virtue"], "text": "THE PROPHET ﷺ ADDED", "ref": J["source"].upper()}]
    aw = lines["n5a"]["words"]
    title = {"t0": T("n5a") - 0.5, "t1": send["title"], "ar": [{"d": w["d"], "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.2), 3)} for w in aw],
             "en0": aw[0]["t0"] + 0.2, "sub": L["n5"]["d"].rstrip("."), "sub0": T("n5")}
    duaD = [{"id": d, "t0": round(T(d), 3), "tr": L[d]["tr"], "ar": [{"d": w["d"], "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.15), 3)} for w in lines[d]["words"]]} for d in dua]
    kw = lambda i: [{"d": w["d"], "t0": round(w["t0"], 3), "t1": round(max(w["t1"], w["t0"] + 0.15), 3)} for w in lines[i]["words"]]
    w2 = kw("v2"); w2[0]["d"] = "…" + w2[0]["d"]
    w1 = kw("v1"); w1[0]["d"] = "“" + w1[0]["d"]; w2[-1]["d"] += "”"
    virtue = {"t0": T("v1") - 0.4, "t1": E("v2") + 0.9, "split": T("v2") - 0.25, "w1": w1, "w2": w2,
              "s1a": T("v1") - 0.2, "s1b": E("v1") + 0.25, "s2a": T("v2") - 0.2, "s2b": E("v2") + 0.9}
    cue = {"gate": 0.3, "ring": W("n1b", "die") - 0.3, "day0": W("n1b", "die"), "day1": W("n1b", "day") + 0.7, "para": W("n1b", "people"),
           "clock": T("n2"), "crowd": T("n3"), "title": T("n4"), "crown": T("n5a"), "kneel": T("n6") + 0.5, "ring2": T("d8"), "duaEnd": E("d8") + 0.9,
           "v10": T("v1"), "v11": E("v1"), "night": T("v2") - 0.4, "para1": W("v1", "paradise"), "para2": W("v2", "paradise"),
           "save": T("n8"), "chips": W("n8", "say") - 0.2, "morning": W("n8", "morning"), "nightW": W("n8", "night"), "chipsEnd": send["save"],
           "cal": T("n9"), "close": close, "follow": T("n10"), "follow1": E("n10")}
    data = {"scenes": scenes, "cue": cue, "heads": heads, "labels": labels, "title": title, "dua": duaD, "virtue": virtue}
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
        video, tmp = out / "sayyid_istighfar.mp4", out / "tmp_si.mp4"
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
