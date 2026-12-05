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
 {"id": "n10", "kind": "ours", "d": "Follow The Halal Algorithm.", "s": "Follow The Halal Algorithm.", "spoken_only": True},
]
json.dump({"source": H["reference"], "lines": S}, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)

# ---------- TTS input for the Arabic (pronunciation only: the screen always shows the source as it is) ----------
# The source types some marks in an order TTS engines misread: a fatha or shadda written after the alif of "lā"/"illā"
# ("لاَ", "إِلاَّ" -> read "illai"), alif maqsura carrying a shadda ("عَلَىَّ" -> read "ʿalā" for "ʿalayya"), a kasra on the
# connecting alif of "al-" ("الاِسْتِغْفَارِ"). These are moved to the standard spelling of the same words for the TTS only.
# The du'a is read as one breath with no commas (a pause makes the engine drop the last vowel: "ant", "mastaṭaʿt"), with one
# extra word after it that make.py cuts off (so "anta" at the end keeps its vowel); make.py cuts the phrases apart at word starts.
import re
DIAC = "\u064B-\u0652"
def tts_ar(x):
    x = re.sub("([\u0621-\u064A])ا([\u064E\u0651]+)", lambda m: m.group(1) + "".join(sorted(m.group(2), key=lambda c: c != "\u0651")) + "ا", x)   # lā, illā: the marks before the alif
    x = re.sub("ى(?=[" + DIAC + "])", "ي", x)                                       # عَلَىَّ -> عَلَيَّ
    x = x.replace("الاِ", "الِا")
    return x
FILLER = "سُبْحَانَكَ"
dua_tts = tts_ar(" ".join(ph).replace("، ", " ")) + " " + FILLER
say_tts = tts_ar(sayyid)

# English (Chatterbox, echo seed 2 as before): the new and changed lines only; three spellings of "du'a" for n1
eng = [{"id": "n1" + k, "text": t} for k, t in (("a", "There is a du'aa: "), ("b", "There is a doo-ah: "), ("c", "There is a du-aa: "))
       for t in [t + S[0]["s"].split(": ", 1)[1]]] + [{"id": l["id"], "text": l["s"]} for l in S if l["id"] in ("n5", "n10")]
ar = [{"id": "dua_full", "text": dua_tts}, {"id": "n5a", "text": say_tts}]
cb = {"lines": eng, "lines_ar": ar,
      "configs": [{"name": "cb_echo_e7_s2", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": 2},
                  {"name": "edge_hamed", "edge_voice": "ar-SA-HamedNeural", "rate": "-12%", "vc": True, "lines": "lines_ar", "ref_voice": "am_echo", "ref_speed": 0.88},
                  {"name": "edge_shakir", "edge_voice": "ar-EG-ShakirNeural", "rate": "-12%", "vc": True, "lines": "lines_ar", "ref_voice": "am_echo", "ref_speed": 0.88}]}
silma = [{**x, "speed": 0.72, "seed": 1} for x in ar] + [{"id": x["id"] + "_s2", "text": x["text"], "speed": 0.72, "seed": 2} for x in ar]
json.dump(cb, open(HERE / "tts" / "cb_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(silma, open(HERE / "tts" / "silma_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump({"filler": FILLER, "dua_tts": dua_tts, "sayyid_tts": say_tts}, open(HERE / "tts" / "ar_tts_input.json", "w"), ensure_ascii=False, indent=1)
for l in S:
    print(l["id"], l.get("ar", ""), "|", l.get("tr", l.get("d", "")))
print(dua_tts); print(say_tts)
