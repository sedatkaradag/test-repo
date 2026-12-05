"""Sayyid al-Istighfar (Sahih al-Bukhari 6306), story + music Reel after Instagram DfaDeZGsYPz (5 Dec 2026).
Every word of the hadith (Arabic, transliteration, the virtue) is cut from scripts/find.py data here, never typed.
Our own lines are marked kind "ours". Writes script.json and the TTS line lists for branch tts-work."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from content import get  # noqa: E402

H = get("hadith:bukhari:6306")
ar, en = H["arabic"], H["english"]

# the du'a: the Arabic between "أَنْ تَقُولَ " and the closing quote
a0 = ar.index("أَنْ تَقُولَ ") + len("أَنْ تَقُولَ ")
a1 = ar.index(" ‏\"‏‏.‏ قَالَ")
dua = ar[a0:a1]
# 8 phrases, each an exact piece of the source: cut after every "، " and before " وَأَبُوءُ"
cuts, i = [], 0
for p in dua.split("، "):
    cuts.append(p)
ph = cuts[:5] + cuts[5].split(" وَأَبُوءُ") + cuts[6:]
ph[6] = "وَأَبُوءُ" + ph[6] + "، " + cuts[6]    # "and I admit my sin" + ", so forgive me" (as in the source)
ph = ph[:7] + cuts[7:]
assert "، ".join(ph[:5]) + "، " + ph[5] + " " + ph[6] + "، " + ph[7] == dua, "the phrases must give back the du'a exactly"
sayyid = ar[ar.index("سَيِّدُ"):ar.index("سَيِّدُ") + len("سَيِّدُ الاِسْتِغْفَارِ")]

# transliteration from the English of the same hadith, cut at the same places
t0 = en.index("is: '") + len("is: '"); t1 = en.index(".\" The Prophet")
tr = en[t0:t1].split(", ")
tl = [tr[0].split(" la ilaha")[0], "la ilaha" + tr[0].split(" la ilaha")[1], tr[1], tr[2], tr[3], tr[4],
      tr[5].split(" fa innahu")[0], "fa innahu" + tr[5].split(" fa innahu")[1]]
assert len(tl) == 8
show = lambda s: s.replace("`", "ʿ")     # the source marks the letter ʿayn with a backtick: shown as the ʿayn sign
most = en[en.index("The most superior"):en.index(" is: '")]           # "The most superior way of asking for forgiveness from Allah"
v0 = en.index("added. \"") + len("added. \"")
virtue = en[v0:].split("; ")                                      # day / night

S = [
 {"id": "n1", "kind": "ours", "d": "There is a du'a: say it with certainty, die that day, and you are from the people of Paradise.",
  "s": "There is a dua: say it with certainty, die that day, and you are from the people of Paradise."},
 {"id": "n2", "kind": "ours", "d": "It takes less than a minute.", "s": "It takes less than a minute."},
 {"id": "n3", "kind": "ours", "d": "Do you know it by heart?", "s": "Do you know it by heart?"},
 {"id": "n4", "kind": "ours", "d": "The Prophet ﷺ called it", "s": "The Prophet, peace be upon him, called it"},
 {"id": "n5a", "kind": "name", "ar": sayyid},          # the name, read in Arabic (owner: the English TTS said it wrong)
 {"id": "n5", "kind": "hadith", "d": most + ".", "s": most + "."},
 {"id": "n6", "kind": "ours", "d": "Here it is.", "s": "Here it is."},
] + [{"id": f"d{k + 1}", "kind": "dua", "ar": ph[k], "tr": show(tl[k])} for k in range(8)] + [
 {"id": "n7", "kind": "ours", "d": "The Prophet ﷺ added:", "s": "The Prophet, peace be upon him, added:"},
 {"id": "v1", "kind": "hadith", "d": virtue[0] + ";", "s": virtue[0] + ";"},
 {"id": "v2", "kind": "hadith", "d": virtue[1], "s": virtue[1] + "."},
 {"id": "n8", "kind": "ours", "d": "So save this, and say it every morning and every night.", "s": "So save this, and say it every morning and every night."},
 {"id": "n9", "kind": "ours", "d": "Because none of us knows which day will be our last.", "s": "Because none of us knows which day will be our last."},
 {"id": "n10", "kind": "ours", "d": "And follow The Halal Algorithm for more reminders.", "s": "And follow The Halal Algorithm for more reminders.", "spoken_only": True},
]
json.dump({"source": H["reference"], "lines": S}, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)

# ---------- TTS input for the Arabic (pronunciation only: the screen always shows the source as it is) ----------
# The source types some marks in an order TTS engines misread: a fatha or shadda written after the alif of "lā"/"illā"
# ("لاَ", "إِلاَّ" -> read "illai"), alif maqsura carrying a shadda ("عَلَىَّ" -> read "ʿalā" for "ʿalayya"), a kasra on the
# connecting alif of "al-" ("الاِسْتِغْفَارِ"), "إِلَهَ" without the small alif of its long ā. For the TTS only these are written
# the standard way; variant "w" also marks the silent connecting alif with ٱ (فَٱغْفِرْ, مَا ٱسْتَطَعْتُ: read "faghfir", not "fa-aghfir").
# Each phrase is read on its own (SILMA splits long text into chunks and stops between them) followed by the first word of the
# next phrase (a phrase-final pause makes the engine drop the last vowel: "ant", "mastaṭaʿt"); make.py cuts that word off at
# the quietest point before it.
import re
DIAC = "ً-ْ"
def tts_ar(x, wasla=False):
    x = re.sub("([ء-ي])ا([َّ]+)", lambda m: m.group(1) + "".join(sorted(m.group(2), key=lambda c: c != "ّ")) + "ا", x)   # lā, illā: the marks before the alif
    x = re.sub("ى(?=[" + DIAC + "])", "ي", x)                                       # عَلَىَّ -> عَلَيَّ
    x = x.replace("الاِ", "الِا").replace("إِلَهَ", "إِلٰهَ")
    if wasla:
        x = re.sub("(^|\\s|فَ|وَ)ا(?=[ء-ي]ْ)", "\\1ٱ", x)
    return x.replace("،", "")
# v4: the word read after each phrase is always كَذَلِكَ: it starts with a "k", whose closure is a moment of silence, so
# the cut is clean (the real next word "wa…" or the filler "sub…" ran on into the phrase: "ʿabduka-w", "anta-sub").
# The long ā of إِلَهَ is written out with an alif for the TTS (إِلَاهَ). Phrase 7 is read in two pieces, cut at its comma.
FILLER = "كَذَلِكَ"
def pieces(p):                      # display words of each piece of a phrase (split after a word that ends with a comma)
    out, cur = [], []
    for w in p.split(" "):
        cur.append(w)
        if w.endswith("،"):
            out.append(cur); cur = []
    return out + ([cur] if cur else [])
say_tts = tts_ar(sayyid)
ar_in = {"filler": FILLER, "sayyid_tts": say_tts, "pieces": {}, "text": {}}
for k, p in enumerate(ph):
    pp = pieces(p) if k == 6 else [p.split(" ")]
    for j, ws in enumerate(pp):
        pid = f"d{k + 1}" + ("abc"[j] if len(pp) > 1 else "")
        ar_in["pieces"].setdefault(f"d{k + 1}", []).append({"id": pid, "words": ws})
        ar_in["text"][pid] = tts_ar(" ".join(ws), True).replace("إِلٰهَ", "إِلَاهَ") + " " + FILLER

silma = [{"id": pid, "text": t, "speed": 0.72, "seed": 1} for pid, t in ar_in["text"].items()] + \
        [{"id": pid + "_s2", "text": t, "speed": 0.72, "seed": 2} for pid, t in ar_in["text"].items()]
json.dump(silma, open(HERE / "tts" / "silma_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(ar_in, open(HERE / "tts" / "ar_tts_input.json", "w"), ensure_ascii=False, indent=1)
for l in S:
    print(l["id"], l.get("ar", ""), "|", l.get("tr", l.get("d", "")))
for pid, t in ar_in["text"].items():
    print(pid, t)
