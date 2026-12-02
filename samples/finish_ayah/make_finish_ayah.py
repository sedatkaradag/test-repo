"""Not part of the publishing pipeline: "Finish the Ayah" quiz Reel, 4 rounds, our own look, no music.

    python3 make_finish_ayah.py <repo> <audio_dir> <ctc_dir> <out_dir> <rounds.json>

<audio_dir>: the drafts-audio checkout (audio/SSSAAA.mp3). <ctc_dir>: <SSSAAA>.json with the CTC word
times of each verse (asr-work: {"times": [[start, end], ...]} per displayed word).
Each round: the first part of the verse is recited, its Arabic and the matching part of the meaning light
up word by word; the rest is hidden. 4 options (the rest of this verse + endings of other verses, all
taken from find.py as word ranges), a timer. When it ends, the right option is marked, the rest of the
verse is recited and lights up, with the rest of the meaning. At the end: score screen.
Set file: a list of {level, entry, verse, split (first hidden word), en_split (where the hidden part of
the meaning starts, exactly as in the meaning), options [{entry, from, to}] x4, answer (0-3)}.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO, AUD, CTC, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
sys.path.insert(0, str(REPO / "scripts"))
import reels as RL  # noqa: E402
import render as R  # noqa: E402
from content import get  # noqa: E402

SW, SH, FPS = RL.SW, RL.SH, RL.FPS
OUT.mkdir(parents=True, exist_ok=True)
SR = 44100
GREEN = (118, 196, 146)
LEVEL = {"EASY": (118, 196, 146), "MEDIUM": (214, 178, 104), "HARD": (222, 128, 96)}
THINK, PRE_REST, HOLD, GAP, XFADE, FINAL = 5.0, 0.5, 1.3, 0.35, 0.35, 4.5

ROUNDS = json.loads(Path(sys.argv[5]).read_text())
CHALLENGE = f"Can you finish all {len(ROUNDS)} ayahs?"

# layout (y)
Y_CHAL, Y_DOTS, Y_PILL = 300, 400, 432
V_TOP, V_H = 512, 330            # verse block
Y_REF = 850
E_TOP, E_H = 905, 150            # meaning block
Y_TIMER = 1080
O_TOP, O_H, O_GAP, O_X0, O_X1 = 1125, 92, 14, 90, SW - 90
Y_HANDLE = 1535


def font(path, size):
    return R._font(path, size)


def text_center(d, text, cx, y, f, color):
    d.text((cx - f.getlength(text) / 2, y), text, font=f, fill=color)


def words_of(entry):
    # the verse's displayed words; the verse-end number (after a no-break space) is not part of an option
    return R._arabic_words(get(entry)["arabic_display"])


def bare(w):
    return w.split("\xa0")[0]


def decode(ayah):
    tmp = OUT / "seg.wav"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(AUD / "audio" / f"{ayah}.mp3"),
                    "-ac", "2", "-ar", str(SR), str(tmp)], check=True)
    with wave.open(str(tmp)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(np.float32)


def fade(pcm, a_in, a_out):
    pcm = pcm.copy()
    n1, n2 = int(a_in * SR), int(a_out * SR)
    if n1:
        pcm[:n1] *= np.linspace(0, 1, n1)[:, None]
    if n2:
        pcm[-n2:] *= np.linspace(1, 0, n2)[:, None]
    return pcm


# ---------- layers ----------

class WL:
    """An RGBA layer kept only over its bounding box (many small word layers stay cheap)."""

    def __init__(self, img):
        if isinstance(img, np.ndarray):
            img = Image.fromarray(img, "RGBA")
        box = img.getchannel("A").getbbox()
        if not box:
            self.x0 = self.x1 = self.y0 = self.y1 = 0
            return
        self.x0, self.y0, self.x1, self.y1 = box
        a = np.asarray(img.crop(box), dtype=np.float32)
        self.rgb, self.alpha = a[..., :3], a[..., 3:4] / 255.0

    def over(self, frame, k):
        if k <= 0 or self.y1 <= self.y0:
            return
        a = self.alpha * k
        sl = frame[self.y0:self.y1, self.x0:self.x1]
        sl *= (1 - a)
        sl += self.rgb * a


def option_rect(j):
    y = O_TOP + j * (O_H + O_GAP)
    return O_X0, y, O_X1, y + O_H


def option_text(o):
    return " ".join(bare(w) for w in words_of(o["entry"])[o["from"]:o["to"]])


def card(d, j, ar, state="normal"):
    x0, y0, x1, y1 = option_rect(j)
    if state == "normal":
        d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=(255, 255, 255, 16), outline=RL.GOLD + (110,), width=2)
        num, arc = RL.GOLD, RL.VERSE_ON
    else:
        d.rounded_rectangle([x0, y0, x1, y1], radius=22, fill=GREEN + (52,), outline=GREEN + (255,), width=4)
        num, arc = GREEN, (236, 246, 238)
        cx, cy = x1 - 50, (y0 + y1) / 2
        d.line([(cx - 15, cy), (cx - 4, cy + 12), (cx + 16, cy - 13)], fill=GREEN + (255,), width=6, joint="curve")
    d.text((x0 + 30, y0 + (O_H - 40) / 2), "ABCD"[j], font=font(R.F_LABEL, 34), fill=num + (255,))
    size = 54
    while font(R.F_QURAN, size).getlength(ar, direction="rtl", language="ar") > (x1 - x0) - 200:
        size -= 2
    fa = font(R.F_QURAN, size)
    w = fa.getlength(ar, direction="rtl", language="ar")
    d.text(((x0 + x1 - w) / 2, y0 + O_H / 2 - size * 0.95), ar, font=fa, fill=arc + (255,), direction="rtl", language="ar")


def header(img, d, k, level):
    RL.draw_label(img, "FINISH THE AYAH", RL.TOP_LABEL, RL.GOLD)
    for i in range(len(ROUNDS)):
        cx, cy = SW / 2 + (i - (len(ROUNDS) - 1) / 2) * 48, Y_DOTS
        col = GREEN if i < k else (RL.GOLD if i == k else (90, 96, 84))
        d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=col + (255,))
    if level:
        f = font(R.F_LABEL, 34)
        tw = f.getlength(" ".join(level)) + 70
        d.rounded_rectangle([(SW - tw) / 2, Y_PILL, (SW + tw) / 2, Y_PILL + 58], radius=29,
                            outline=LEVEL[level] + (255,), width=3)
        text_center(d, " ".join(level), SW / 2, Y_PILL + 10, f, LEVEL[level] + (255,))


def static_layer(rk, k):
    img = RL.layer()
    d = ImageDraw.Draw(img)
    header(img, d, k, rk["level"])
    e = get(rk["entry"])
    text_center(d, f"Surah {e['surah_name']}  {e['surah']}:{e['verse']}", SW / 2, Y_REF,
                font(R.F_LABEL, 30), RL.MUTED + (255,))
    for j, o in enumerate(rk["options"]):
        card(d, j, option_text(o))
    text_center(d, R.HANDLE, SW / 2, Y_HANDLE, font(R.F_LABEL, 28), RL.MUTED + (255,))
    return img


def blank_layer(x_right, y_mid, w=120):
    """The gap to fill: three short gold dashes ending at x_right (RTL) or starting at it (LTR)."""
    img = RL.layer()
    d = ImageDraw.Draw(img)
    seg = (w - 2 * 14) / 3
    for i in range(3):
        a = x_right - i * (seg + 14)
        d.rounded_rectangle([a - seg, y_mid - 3, a, y_mid + 3], radius=3, fill=RL.GOLD + (255,))
    return img


def verse_layers(rk):
    """Whole verse laid out once; dim and lit layers per word; the blank after the shown part."""
    words = words_of(rk["entry"])
    size = 80
    while True:
        lines = R._wrap(words, 920, lambda s: font(R.F_QURAN, size).getlength(s, direction="rtl", language="ar"))
        if (len(lines) * RL.ar_lh(size) <= V_H and len(lines) <= 3) or size <= 54:
            break
        size -= 2
    f = font(R.F_QURAN, size)
    lh = RL.ar_lh(size)
    y = V_TOP + (V_H - len(lines) * lh) / 2
    full_dim, full_lit = RL.layer(), RL.layer()
    RL.draw_ar(full_dim, lines, size, y, RL.VERSE_DIM)
    dim_w, lit_w, boxes = [], [], []
    for n, line in enumerate(lines):
        dl, ll = RL.layer(), RL.layer()
        RL.draw_ar(dl, [line], size, y + n * lh, RL.VERSE_DIM)
        RL.draw_ar(ll, [line], size, y + n * lh, RL.VERSE_ON)
        da, la = np.asarray(dl).copy(), np.asarray(ll).copy()
        lw = line.split(" ")
        total = f.getlength(line, direction="rtl", language="ar")
        right = (SW + total) / 2
        y0, y1 = int(y + n * lh - lh * 0.6), int(y + (n + 1) * lh + lh * 0.3)
        sp = f.getlength(" ", direction="rtl", language="ar")
        for i in range(len(lw)):
            r_edge = right - (f.getlength(" ".join(lw[:i]), direction="rtl", language="ar") + sp / 2 if i else -8)
            l_edge = right - f.getlength(" ".join(lw[:i + 1]), direction="rtl", language="ar") - (sp / 2 if i < len(lw) - 1 else 8)
            xa, xb = max(0, int(l_edge)), min(SW, int(r_edge) + 1)
            for src, dst in ((da, dim_w), (la, lit_w)):
                m = np.zeros_like(src)
                m[max(0, y0):min(SH, y1), xa:xb] = src[max(0, y0):min(SH, y1), xa:xb]
                dst.append(WL(m))
            boxes.append((l_edge, r_edge, n, y + n * lh))
    assert len(lit_w) == len(words)
    # blank: just left of the last shown word, or at the right of the next line when there is no room
    l_edge, _, n, ly = boxes[rk["split"] - 1]
    mid = ly + lh * 0.62
    if l_edge - 150 < 80:
        nxt = boxes[rk["split"]]
        blank = blank_layer(nxt[1] - 10, nxt[3] + lh * 0.62)
    else:
        blank = blank_layer(l_edge - 20, mid)
    return dim_w, lit_w, WL(blank)


def meaning_layers(rk):
    """The whole meaning laid out once; dim and lit layers per word; the hidden part starts at en_split."""
    card_txt = RL.verse_meanings(rk["entry"])[1]
    cut = card_txt.find(rk["en_split"])
    assert cut > 0, rk["en_split"]
    n_shown = len(card_txt[:cut].split())
    for size in (40, 38, 36, 34, 32):
        lines = RL.en_lines(card_txt, size, 920)
        if len(lines) * RL.en_lh(size) <= E_H:
            break
    lh = RL.en_lh(size)
    y = E_TOP + (E_H - len(lines) * lh) / 2
    dim_w, lit_w, ends = [], [], []
    for n, line in enumerate(lines):
        words = line.split(" ")
        x0 = (SW - R._width_ltr(line, size)) / 2
        for j, word in enumerate(words):
            x = x0 + (R._width_ltr(" ".join(words[:j]) + " ", size) if j else 0)
            for col, dst in ((RL.MEAL_DIM, dim_w), (RL.MEAL, lit_w)):
                img = RL.layer()
                d = ImageDraw.Draw(img)
                xx = x
                for t_, f in R._runs(word, size):
                    d.text((xx, y + n * lh), t_, font=f, fill=col + (255,))
                    xx += f.getlength(t_)
                dst.append(WL(img))
            ends.append((x + R._width_ltr(word, size), y + n * lh + size * 0.62))
    ex, ey = ends[n_shown - 1]
    if ex + 120 > SW - 70:
        ex, ey = 90, ey + lh
    img = RL.layer()
    d = ImageDraw.Draw(img)
    for i in range(3):
        a = ex + 16 + i * 38
        d.rounded_rectangle([a, ey - 2, a + 26, ey + 3], radius=2, fill=RL.GOLD + (255,))
    return dim_w, lit_w, n_shown, card_txt, WL(img)


def reveal_layers(rk):
    dim, right = RL.layer(), RL.layer()
    d1, d2 = ImageDraw.Draw(dim), ImageDraw.Draw(right)
    for j in range(4):
        x0, y0, x1, y1 = option_rect(j)
        if j != rk["answer"]:
            d1.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=24, fill=tuple(RL.BG) + (175,))
    x0, y0, x1, y1 = option_rect(rk["answer"])
    d2.rounded_rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], radius=24, fill=tuple(RL.BG) + (255,))
    card(d2, rk["answer"], option_text(rk["options"][rk["answer"]]), "right")
    return WL(dim), WL(right)


def timer_base():
    img = RL.layer()
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([200, Y_TIMER - 4, SW - 200, Y_TIMER + 4], radius=4, fill=(255, 255, 255, 34))
    return WL(img)


def number_layers():
    out = {}
    for s in range(1, int(THINK) + 1):
        img = RL.layer()
        d = ImageDraw.Draw(img)
        f = font(R.F_LABEL, 34)
        d.text((SW - 180, Y_TIMER - 21), str(s), font=f, fill=RL.GOLD + (255,))
        d.text((120, Y_TIMER - 17), "TIME", font=font(R.F_LABEL, 26), fill=RL.MUTED + (255,))
        out[s] = WL(img)
    return out


def final_layer():
    img = RL.layer()
    d = ImageDraw.Draw(img)
    f = font(R.F_LABEL, 46)
    t = f"YOUR SCORE:  ? / {len(ROUNDS)}"
    tw = f.getlength(t) + 84
    y = 660
    d.rounded_rectangle([(SW - tw) / 2, y, (SW + tw) / 2, y + 82], radius=41, fill=RL.GOLD + (255,))
    text_center(d, t, SW / 2, y + 14, f, (20, 34, 28, 255))
    text_center(d, "Comment your score below", SW / 2, y + 130, font(R.F_BODY, 50), RL.IVORY + (255,))
    text_center(d, "Send this to a friend and compare scores", SW / 2, y + 205, font(R.F_BODY, 42), RL.MEAL + (255,))
    RL.draw_label(img, "ANSWERS", y + 330, RL.GOLD)
    fe = font(R.F_LABEL, 36)
    for i, rk in enumerate(ROUNDS):
        e = get(rk["entry"])
        x, yy = (310 if i % 2 == 0 else 770), y + 400 + (i // 2) * 130
        d.rounded_rectangle([x - 200, yy, x + 200, yy + 104], radius=22, fill=GREEN + (40,), outline=GREEN + (200,), width=2)
        d.text((x - 182, yy + 12), str(i + 1), font=font(R.F_LABEL, 30), fill=GREEN + (255,))
        text_center(d, f"{'ABCD'[rk['answer']]}  ·  {e['surah']}:{e['verse']}", x, yy + 32, fe, (236, 246, 238, 255))
    return img


# ---------- timeline ----------

def build():
    t, parts = 0.0, []
    for k, rk in enumerate(ROUNDS):
        rk["static"] = WL(static_layer(rk, k))
        rk["adim"], rk["alit"], rk["ablank"] = verse_layers(rk)
        rk["edim"], rk["elit"], rk["en_shown"], _, rk["eblank"] = meaning_layers(rk)
        rk["others"], rk["right"] = reveal_layers(rk)
        times = json.loads((CTC / f"{rk['verse']}.json").read_text())["times"]
        sp = rk["split"]
        assert len(times) == len(rk["alit"])
        pcm = decode(rk["verse"])
        cut = (times[sp - 1][1] + times[sp][0]) / 2          # between the last shown word and the first hidden one
        ci = int(cut * SR)
        p1 = fade(pcm[:ci], 0.0, 0.03)
        rest_from = max(0.0, times[sp][0] - 0.06)
        p2 = fade(pcm[int(rest_from * SR):], 0.02, 0.0)
        rk["t0"] = t
        rk["a_t"] = [t + s for s, _ in times[:sp]]
        rk["rec1_end"] = t + len(p1) / SR
        rk["think0"] = rk["rec1_end"] + GAP
        rk["reveal"] = rk["think0"] + THINK
        r0 = rk["reveal"] + PRE_REST
        rk["a_t"] += [r0 + (s - rest_from) for s, _ in times[sp:]]
        rk["rest0"] = r0
        rk["rec2_end"] = r0 + len(p2) / SR
        # meaning: the shown words over the first recitation, the hidden ones over the rest (by letters)
        rk["e_t"] = spread(rk, 0, rk["en_shown"], t + times[0][0], t + times[sp - 1][1])
        rk["e_t"] += spread(rk, rk["en_shown"], len(rk["elit"]), r0 + (times[sp][0] - rest_from),
                            r0 + (times[-1][1] - rest_from))
        rk["t1"] = rk["rec2_end"] + HOLD
        parts += [(t, p1), (r0, p2)]
        t = rk["t1"]
    end = t + FINAL
    total = np.zeros((int(end * SR) + SR, 2), np.float32)
    for t0, pcm in parts:
        i = int(t0 * SR)
        total[i:i + len(pcm)] += pcm
    peak = np.abs(total).max() or 1
    total *= min(1.0, 0.89 * 32767 / peak)
    with wave.open(str(OUT / "finish_ayah_audio.wav"), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(total[:int(end * SR)].clip(-32768, 32767).astype(np.int16).tobytes())
    return end


def spread(rk, a, b, t0, t1):
    words = RL.verse_meanings(rk["entry"])[1].split()[a:b]
    lens = [len(w) + 1 for w in words]
    tot, acc, out = sum(lens), 0, []
    for n in lens:
        out.append(t0 + (t1 - t0) * acc / tot)
        acc += n
    return out


TIMER = timer_base()
NUMS = number_layers()


def line_layer(text):
    img = RL.layer()
    text_center(ImageDraw.Draw(img), text, SW / 2, Y_CHAL, font(R.F_BODY, 58), RL.IVORY + (255,))
    return WL(img)


CHAL_L, WAIT_L = line_layer(CHALLENGE), line_layer("Wait for the hard one")


def wait_share(t):
    up = min(1.0, max(0.0, (t - ROUNDS[0]["reveal"]) / 0.6))
    down = min(1.0, max(0.0, (t - (ROUNDS[-1]["t0"] - XFADE)) / 0.6))
    return up * (1 - down)


FINAL_L = WL(final_layer())
_fin = RL.layer()
_d = ImageDraw.Draw(_fin)
header(_fin, _d, len(ROUNDS), None)
text_center(_d, R.HANDLE, SW / 2, Y_HANDLE, font(R.F_LABEL, 28), RL.MUTED + (255,))
FINAL_HEAD = WL(_fin)


def ramp(t, s, d=0.12):
    return min(1.0, max(0.0, (t - s) / d))


def draw_round(frame, rk, t, a=1.0):
    sp, ne = rk["split"], rk["en_shown"]
    rk["static"].over(frame, a)
    r = ramp(t, rk["reveal"], 0.3)
    # Arabic: shown part dim -> lit; hidden part appears dim at the reveal, lights as recited
    for i, (dl, ll, s) in enumerate(zip(rk["adim"], rk["alit"], rk["a_t"])):
        vis = 1.0 if i < sp else r
        on = ramp(t, s)
        if vis * (1 - on) > 0:
            dl.over(frame, a * vis * (1 - on))
        if on > 0:
            ll.over(frame, a * on)
    for i, (dl, ll, s) in enumerate(zip(rk["edim"], rk["elit"], rk["e_t"])):
        vis = 1.0 if i < ne else r
        on = ramp(t, s, 0.18)
        if vis * (1 - on) > 0:
            dl.over(frame, a * vis * (1 - on))
        if on > 0:
            ll.over(frame, a * on)
    # blanks: from the start until the reveal, pulsing gently while the timer runs
    pulse = 1.0
    if rk["think0"] <= t < rk["reveal"]:
        pulse = 0.65 + 0.35 * np.cos((t - rk["think0"]) * 2 * np.pi / 1.2)
    rk["ablank"].over(frame, a * (1 - r) * pulse)
    rk["eblank"].over(frame, a * (1 - r) * pulse)
    # timer
    th = ramp(t, rk["think0"], 0.25) * (1 - r)
    if th > 0:
        TIMER.over(frame, a * th)
        share = min(1.0, max(0.0, (t - rk["think0"]) / THINK))
        x0, x1 = 200, SW - 200
        xm = x1 - int((x1 - x0) * share)            # the gold part shrinks as time runs out
        k = a * th
        frame[Y_TIMER - 4:Y_TIMER + 4, x0:xm] = frame[Y_TIMER - 4:Y_TIMER + 4, x0:xm] * (1 - k) + np.array(RL.GOLD, np.float32) * k
        left = max(1, int(np.ceil(rk["reveal"] - t)))
        NUMS[min(left, int(THINK))].over(frame, k)
    if r > 0:
        rk["others"].over(frame, r * a)
        rk["right"].over(frame, r * a)


def frames(end):
    bg = RL.background()
    last = ROUNDS[-1]
    for i in range(int(round(end * FPS))):
        t = i / FPS
        frame = RL._ground(bg, t, end)
        if t >= last["t1"] - XFADE:
            x = min(1.0, (t - (last["t1"] - XFADE)) / XFADE)
            if x < 1:
                draw_round(frame, last, t, 1 - x)
            FINAL_HEAD.over(frame, x)
            FINAL_L.over(frame, x)
        else:
            k = max(j for j, rk in enumerate(ROUNDS) if t >= rk["t0"])
            rk, nxt = ROUNDS[k], (ROUNDS[k + 1] if k + 1 < len(ROUNDS) else None)
            if nxt and t > nxt["t0"] - XFADE:
                x = (t - (nxt["t0"] - XFADE)) / XFADE
                draw_round(frame, rk, t, 1 - x)
                draw_round(frame, nxt, nxt["t0"] - 1, x)
            else:
                draw_round(frame, rk, t)
        w = wait_share(t)
        CHAL_L.over(frame, max(0.0, 1 - 2 * w))      # one line out, then the other in
        WAIT_L.over(frame, max(0.0, 2 * w - 1))
        yield t, frame.clip(0, 255).astype(np.uint8)


def main():
    end = build()
    only = sys.argv[6:]            # optional: times (s) to save as stills only, no video
    if only:
        want = sorted(float(x) for x in only)
        for t, f in frames(end):
            if want and t >= want[0] - 0.5 / FPS:
                Image.fromarray(f).save(OUT / f"s_{want[0]:05.2f}.jpg", quality=90)
                want.pop(0)
            if not want:
                break
        print("stills", [(r["level"], round(r["t0"], 1), round(r["think0"], 1), round(r["reveal"], 1), round(r["t1"], 1)) for r in ROUNDS], round(end, 1))
        return
    video = OUT / "finish_ayah.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{SW}x{SH}",
           "-r", str(FPS), "-i", "-", "-i", str(OUT / "finish_ayah_audio.wav"), "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-profile:v", "high", "-crf", "20",
           "-c:a", "aac", "-b:a", "160k", "-t", f"{end:.2f}", "-movflags", "+faststart", str(OUT / "tmp_fa.mp4")]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    marks = {}
    for rk in ROUNDS:
        marks[round(rk["t0"] + 0.6, 2)] = "start"
        marks[round(rk["rec1_end"] - 0.2, 2)] = "part1"
        marks[round(rk["think0"] + 3.0, 2)] = "think"
        marks[round(rk["rest0"] + 0.5, 2)] = "reveal"
        marks[round(rk["rec2_end"] + 0.5, 2)] = "done"
    marks[round(end - 0.1, 2)] = "end"
    for t, f in frames(end):
        proc.stdin.write(f.tobytes())
        for m, name in list(marks.items()):
            if abs(t - m) < 0.5 / FPS:
                Image.fromarray(f).resize((432, 768)).save(OUT / f"f_{m:05.2f}_{name}.jpg", quality=85)
                marks.pop(m)
    proc.stdin.close()
    if proc.wait() == 0:
        (OUT / "tmp_fa.mp4").rename(video)
    print("ok", video, f"{end:.1f}s", [(r["level"], round(r["t0"], 1), round(r["rec1_end"] - r["t0"], 1),
                                        round(r["rec2_end"] - r["rest0"], 1)) for r in ROUNDS])


if __name__ == "__main__":
    main()
