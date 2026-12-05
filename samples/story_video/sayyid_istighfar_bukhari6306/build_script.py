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
 {"id": "n10", "kind": "ours", "d": "Follow The Halal Algorithm for more.", "s": "Follow the Halal Algorithm for more.", "spoken_only": True},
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
FILLER = "سُبْحَانَكَ"
nxt = [p.split(" ")[0] for p in ph[1:]] + [FILLER]          # the word read after each phrase, then cut off
say_tts = tts_ar(sayyid)
ar_in = {"filler": FILLER, "next": nxt, "sayyid_tts": say_tts,
         "A": [tts_ar(ph[k]) + " " + tts_ar(nxt[k]) for k in range(8)],
         "B": [tts_ar(ph[k], True) + " " + tts_ar(nxt[k], True) for k in range(8)]}

# English (Chatterbox echo, seed 2 as before): options for n1 and the closing line
n1rest = S[0]["s"].split(": ", 1)[1]
eng = [{"id": "n1a", "text": "There is a du'aa: " + n1rest}, {"id": "n1d", "text": "There's a du'aa: " + n1rest},
       {"id": "n10a", "text": "Follow The Halal Algorithm."}, {"id": "n10b", "text": "Follow the Halal Algorithm for more."},
       {"id": "n10c", "text": "Follow The Halaal Algorithm."}, {"id": "n10d", "text": "And follow The Halal Algorithm for more reminders."}]
lines_ar = [{"id": f"dA{k + 1}", "text": ar_in["A"][k]} for k in range(8)]
cb = {"lines": eng, "lines_ar": lines_ar,
      "configs": [{"name": "cb_echo_e7_s2", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": 2},
                  {"name": "cb_echo_e5_s2", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.5, "cfg": 0.35, "seed": 2},
                  {"name": "cb_echo_e5_s3", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.5, "cfg": 0.4, "seed": 3},
                  {"name": "edge_hamed", "edge_voice": "ar-SA-HamedNeural", "rate": "-15%", "vc": True, "lines": "lines_ar", "ref_voice": "am_echo", "ref_speed": 0.88}]}
silma = ([{"id": f"dA{k + 1}", "text": ar_in["A"][k], "speed": 0.72, "seed": 1} for k in range(8)]
         + [{"id": f"dA{k + 1}_s2", "text": ar_in["A"][k], "speed": 0.72, "seed": 2} for k in range(8)]
         + [{"id": f"dB{k + 1}", "text": ar_in["B"][k], "speed": 0.72, "seed": 1} for k in range(8)])
json.dump(cb, open(HERE / "tts" / "cb_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(silma, open(HERE / "tts" / "silma_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(ar_in, open(HERE / "tts" / "ar_tts_input.json", "w"), ensure_ascii=False, indent=1)
for l in S:
    print(l["id"], l.get("ar", ""), "|", l.get("tr", l.get("d", "")))
for a, b in zip(ar_in["A"], ar_in["B"]):
    print(a, "||", b)
