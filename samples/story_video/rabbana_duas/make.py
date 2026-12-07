"""Top 9 Rabbana du'as from the Qur'an: a trial Reel after Instagram DgLGis3yO_7 (owner, 7 Dec 2026).

Cover (first 3 s): "EVERY MUSLIM MUST KNOW THESE DU'AS FROM QUR'AN", read by our voice (Chatterbox, am_echo), with
"TOP 9 RABBANA DU'AS" small under it (not read). Then the nine du'as, each from "Rabbana" / "Rabbi" to the end of its verse:
the recitation (Alafasy, not a fast reciter) cut from the verse at that word, the Arabic lit word by word with it, the
meaning cut from the same word ("Our Lord" / "My Lord") to the end. Every Arabic and English word comes from scripts/
(content.get); our own text is the cover, the small labels (duas.json) and the end card. No music.

python3 make.py <out_dir> [--stills=t1,t2,...]
Inputs (env): AUD=/tmp/rb_Alafasy_128kbps (audio-fetch: audio/<sss><aaa>.mp3 + align.json), COVER=./tts/cover.flac,
COVER_WT=./tts/cover_words.json ([{"w", "s", "e"}] in seconds from the start of the file).
"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf

HERE = Path(__file__).parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "scripts"))
from content import get  # noqa: E402
import render as R  # noqa: E402  (the Mushaf text split into words, as on every card)

AUD = Path(os.environ.get("AUD", "/tmp/rb_Alafasy_128kbps"))
COVER = Path(os.environ.get("COVER", str(HERE / "tts" / "cover.flac")))
COVER_WT = Path(os.environ.get("COVER_WT", str(HERE / "tts" / "cover_words.json")))
COVER2 = Path(os.environ.get("COVER2", str(HERE / "tts" / "cover2.flac")))   # "Learn them in two minutes."
ASK = Path(os.environ.get("ASK", str(HERE / "tts" / "ask.flac")))            # "Which one do you recite the most? Comment its number."
END_TTS = Path(os.environ.get("END_TTS", str(HERE / "tts" / "end.flac")))     # "Save this, … follow The Halal Algorithm …"
SR, FPS = 44100, 30
ALIGN = json.load(open(AUD / "align.json"))
# word times: CTC on the same recordings (quran-align put 2:250's "Rabbana" 2.3 s early, so "qālū" came in with it)
_C = json.load(open(HERE / "tts" / "ctc_alafasy.json"))
CTC = _C["verses"]
READS = _C.get("reads", {})   # verses the reciter does not read straight through: the word order as read, with CTC times
JOIN = "⁣"   # stands for a space inside a word in the source (a mark after a space, e.g. وَ ٰ⁠لِدَیَّ)


def bare(w):
    return re.sub("[\u064B-\u065F\u0670\u06D6-\u06ED\u0640\u2060\u00a0\u0660-\u0669" + JOIN + "\\s]", "", w)


def load(path):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "/tmp/rb_seg.wav"], check=True)
    return sf.read("/tmp/rb_seg.wav", dtype="float32")[0]


def quietest(a, t0, t1):
    n = int(0.01 * SR); i0, i1 = max(0, int(t0 * SR)), min(len(a), int(t1 * SR))
    e = [np.sqrt(np.mean(a[i:i + n] ** 2)) for i in range(i0, max(i0 + 1, i1 - n), n // 2)]
    return (i0 + int(np.argmin(e)) * (n // 2)) / SR


def dua(entry):
    """The du'a part of a verse: its Arabic words (as in the source), their times in the recitation, the meaning."""
    v = entry["verse"]; s, a = map(int, v.split(":"))
    e = get(f"quran:{v}")
    words = R._arabic_words(e["arabic_display"])          # KFGQPC Hafs text for the Hafs font; the verse number stays on the last word
    assert len(words) == max(x[1] for x in ALIGN[f"{s:03d}{a:03d}"]), v
    k0 = next(i for i, w in enumerate(words) if bare(w) in ("ربنا", "رب"))
    key = f"{s:03d}{a:03d}"
    st = [x[0] for x in CTC[v]]; en = [x[1] for x in CTC[v]]
    passes, reset = None, None
    if v in READS:   # e.g. 18:10: Alafasy reads up to rahmatan, then goes back to faqalu and reads on to the end
        order, tm = READS[v]["order"], READS[v]["times"]
        firsts = [j for j, k in enumerate(order) if k == order[order.index(k0)]]
        st[k0], en[k0] = tm[firsts[0]]
        passes = {}
        for k, tt in zip(order, tm):
            passes.setdefault(k, []).append(tt)
        reset = tm[firsts[1]][0] if len(firsts) > 1 else None
    m = re.search(r"(Our|My) Lord", e["english"])
    meaning = e["english"][m.start():].strip().strip("“”\"'’ ")
    audio = load(AUD / "audio" / f"{key}.mp3")
    # the reciter often runs the word before into "Rabbana" with no pause ("qālū-rabbanā"): cut at the quietest 10 ms in the
    # 0.18 s before CTC hears "Rabbana" (CTC hears a word a little after it starts), then fade in
    c0 = quietest(audio, st[k0] - 0.18, st[k0] + 0.02)
    # the end: the voice of the last word, then 0.45 s of what follows (its echo), faded
    fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(audio).max() + 1e-9)
    lv = [20 * np.log10(np.sqrt(np.mean(audio[i:i + fr] ** 2)) + 1e-9) - ref for i in range(0, len(audio) - fr, fr)]
    last = (max(i for i, x in enumerate(lv) if x > -38) + 1) * 0.01
    c1 = min(len(audio) / SR, last + 0.45)
    seg = audio[int(c0 * SR):int(c1 * SR)].copy()
    n = int(0.05 * SR); seg[:n] *= np.linspace(0, 1, n, dtype=np.float32)
    n = int(0.35 * SR); seg[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    ar = []
    for k in range(k0, len(words)):
        w = {"d": words[k].replace(JOIN, " "), "t0": st[k] - c0, "t1": en[k] - c0}
        if passes:
            w["p"] = [[a - c0, b - c0] for a, b in passes[k]]; w["t0"], w["t1"] = w["p"][0]
        ar.append(w)
    return {"ar": ar, "en": meaning, "audio": seg, "voice_end": last - c0, "ref": f"QUR'AN {v}", "ref2": entry.get("extra_ref", "").upper(),
            "label": entry["label"], "reset": None if reset is None else reset - c0}


def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    stills = next((x.split("=", 1)[1] for x in sys.argv[2:] if x.startswith("--stills=")), None)
    D = [dua(x) for x in json.load(open(HERE / "duas.json"))]
    cv = load(COVER); cw = json.load(open(COVER_WT))
    norm = lambda w: re.sub(r"[^a-z]", "", w.lower())
    shown = "EVERY MUSLIM MUST KNOW THESE DU'AS FROM QUR'AN".split(" ")
    heard = [w for w in cw if norm(w["w"]) not in ("the",)]
    T0 = 0.15
    cover_words = [{"d": d, "t0": round(T0 + h["s"], 3), "g": d in ("DU'AS", "QUR'AN")} for d, h in zip(shown, heard)]
    assert len(heard) == len(shown), [h["w"] for h in cw]
    fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(cv).max() + 1e-9)
    cv_end = (max(i for i in range(0, len(cv) - fr, fr) if 20 * np.log10(np.sqrt(np.mean(cv[i:i + fr] ** 2)) + 1e-9) - ref > -40) + fr) / SR
    t = max(3.2, T0 + cv_end + 0.7)
    cover = {"t0": 0, "t1": t, "words": cover_words, "sub0": T0 + cv_end - 0.4}
    def voiced(a):
        fr = int(0.01 * SR); ref = 20 * np.log10(np.abs(a).max() + 1e-9)
        on = [i for i in range(0, len(a) - fr, fr) if 20 * np.log10(np.sqrt(np.mean(a[i:i + fr] ** 2)) + 1e-9) - ref > -40]
        return on[0] / SR, (on[-1] + fr) / SR
    def wt(p):
        return json.load(open(p.with_name(p.stem + "_words.json")))
    c2 = load(COVER2); c2a, c2b = voiced(c2); c2w = wt(COVER2)
    C2T = t + 0.1 - c2a
    shown2 = "LEARN THEM IN 2 MINUTES".split(" ")
    assert len(c2w) == len(shown2), [w["w"] for w in c2w]
    cover2 = {"t0": t, "t1": C2T + c2b + 0.55, "words": [{"d": d, "t0": round(C2T + h["s"], 3), "g": d in ("2", "MINUTES")} for d, h in zip(shown2, c2w)]}
    t = cover2["t1"]
    rec = []
    duas = []
    t += 0.35
    for d in D:
        r0 = t + 0.55
        rec.append((r0, d["audio"]))
        duas.append({"t0": round(t, 3), "label": d["label"], "en": d["en"], "ref": d["ref"], "ref2": d["ref2"],
                     "reset": None if d["reset"] is None else round(r0 + d["reset"], 3),
                     "ar": [{"d": w["d"], "t0": round(r0 + w["t0"], 3), "t1": round(r0 + max(w["t1"], w["t0"] + .2), 3),
                             **({"p": [[round(r0 + a, 3), round(r0 + max(b, a + .2), 3)] for a, b in w["p"]]} if "p" in w else {})} for w in d["ar"]]})
        t = r0 + d["voice_end"] + 1.15
    ak = load(ASK); aa, ab = voiced(ak); aw = wt(ASK)
    AT = t + 0.35 - aa
    q_shown = "WHICH ONE DO YOU RECITE THE MOST?".split(" ")
    qn = len(q_shown)
    assert [re.sub(r"[^a-z]", "", w["w"].lower()) for w in aw[:qn]] == [re.sub(r"[^a-z]", "", w.lower()) for w in q_shown], [w["w"] for w in aw]
    cm = [w for w in aw if re.sub(r"[^a-z]", "", w["w"].lower()) == "comment"][0]
    ask = {"t0": t, "t1": AT + ab + 0.7, "comment": round(AT + cm["s"], 3),
           "words": [{"d": d, "t0": round(AT + h["s"], 3), "g": d in ("RECITE", "MOST?")} for d, h in zip(q_shown, aw)]}
    t = ask["t1"]
    ed = load(END_TTS); ea, eb = voiced(ed); ew = wt(END_TTS)
    ET = t + 0.45 - ea
    fw = [w for w in ew if re.sub(r"[^a-z]", "", w["w"].lower()) == "follow"][0]
    rw = [w for w in ew if re.sub(r"[^a-z]", "", w["w"].lower()) == "recite"][0]
    end = {"t0": t, "follow": round(ET + fw["s"], 3), "follow1": round(ET + ew[-1]["e"], 3), "recite": round(ET + rw["s"] - 0.1, 3)}
    END = ET + eb + 1.6
    n = int(END * SR)
    voice = np.zeros(n, np.float32); recit = np.zeros(n, np.float32)
    i = int(T0 * SR); voice[i:i + len(cv)] += cv[:n - i]
    for st0, a in ((C2T, c2), (AT, ak), (ET, ed)):
        i = int(st0 * SR); voice[i:i + len(a)] += a[:n - i]
    for r0, a in rec:
        i = int(r0 * SR); recit[i:i + len(a)] += a[:n - i]
    sf.write("/tmp/rb_voice.wav", voice, SR); sf.write("/tmp/rb_rec.wav", recit, SR)
    VCHAIN = ("highpass=f=70,equalizer=f=140:t=q:w=1:g=2.5,equalizer=f=350:t=q:w=1.2:g=-2,equalizer=f=2400:t=q:w=1.2:g=3.5,"
              "equalizer=f=9000:t=h:w=2000:g=2,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=120:makeup=4,aecho=0.85:0.5:38|61:0.18|0.12")
    # the voice and the recitation at the same loudness; the recitation is not processed
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/rb_voice.wav", "-i", "/tmp/rb_rec.wav", "-filter_complex",
                    f"[0]{VCHAIN},loudnorm=I=-15:LRA=4:TP=-1.5,aresample={SR}[v];[1]loudnorm=I=-15:LRA=9:TP=-1.5,aresample={SR}[r];"
                    "[v][r]amix=inputs=2:normalize=0,alimiter=limit=0.95", "-ar", str(SR), "-ac", "2", str(out / "audio.wav")], check=True)
    data = {"cover": cover, "cover2": cover2, "duas": duas, "ask": ask, "end": end}
    (HERE / "page_run.html").write_text((HERE / "page.html").read_text().replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    json.dump({"cover": [0, round(cover["t1"], 2)], "cover2": [round(cover2["t0"], 2), round(cover2["t1"], 2)], **{f"dua{k + 1}": [d["t0"], round(d["ar"][-1]["t1"], 2)] for k, d in enumerate(duas)}, "ask": [round(ask["t0"], 2), round(ask["t1"], 2)], "end": [round(end["t0"], 2), round(END, 2)]},
              open(out / "timeline.json", "w"), indent=0)
    print("length", round(END, 1))
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(f"file://{HERE / 'page_run.html'}"); pg.evaluate("window.ready"); pg.wait_for_timeout(400)
        if stills:
            for x in stills.split(","):
                pg.evaluate(f"window.render({float(x)})"); pg.screenshot(path=str(out / f"s_{float(x):06.2f}.jpg"), type="jpeg", quality=88)
            b.close(); return
        video, tmp = out / "rabbana_duas.mp4", out / "tmp_rb.mp4"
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
    main()
