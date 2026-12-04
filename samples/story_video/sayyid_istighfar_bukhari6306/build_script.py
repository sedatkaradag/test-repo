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
 {"id": "n5", "kind": "name", "d": "Sayyid al-Istighfar: " + most[0].lower() + most[1:] + ".", "s": "Sayyid al-Istighfaar: " + most[0].lower() + most[1:] + ".",
  "ar": sayyid},
 {"id": "n6", "kind": "ours", "d": "Here it is.", "s": "Here it is."},
] + [{"id": f"d{k + 1}", "kind": "dua", "ar": ph[k], "tr": show(tl[k])} for k in range(8)] + [
 {"id": "n7", "kind": "ours", "d": "The Prophet ﷺ added:", "s": "The Prophet, peace be upon him, added:"},
 {"id": "v1", "kind": "hadith", "d": virtue[0] + ";", "s": virtue[0] + ";"},
 {"id": "v2", "kind": "hadith", "d": virtue[1], "s": virtue[1] + "."},
 {"id": "n8", "kind": "ours", "d": "So save this, and say it every morning and every night.", "s": "So save this, and say it every morning and every night."},
 {"id": "n9", "kind": "ours", "d": "Because none of us knows which day will be our last.", "s": "Because none of us knows which day will be our last."},
]
json.dump({"source": H["reference"], "lines": S}, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)

# TTS: English narration + the virtue with Chatterbox (echo, as in the two-stories Reel); the du'a in Arabic with SILMA and
# with Chatterbox Multilingual, to compare
eng = [{"id": l["id"], "text": l["s"]} for l in S if "s" in l]
duaL = [{"id": l["id"], "text": l["ar"]} for l in S if l["kind"] == "dua"] + [{"id": "sayyid", "text": sayyid}]
cb = {"lines": eng, "lines_ar": duaL,
      "configs": [{"name": "cb_echo_e7", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": 1},
                  {"name": "cb_echo_e7_s2", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": 2},
                  {"name": "mtl_ar_echo", "lang": "ar", "lines": "lines_ar", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.5, "cfg": 0.5, "seed": 1},
                  {"name": "mtl_ar_echo_s2", "lang": "ar", "lines": "lines_ar", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.5, "cfg": 0.3, "seed": 2}]}
silma = [{**x, "speed": 0.72, "seed": 1} for x in duaL] + [{"id": x["id"] + "_s2", "text": x["text"], "speed": 0.72, "seed": 2} for x in duaL]
json.dump(cb, open(HERE / "tts" / "cb_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(silma, open(HERE / "tts" / "silma_lines.json", "w"), ensure_ascii=False, indent=1)
for l in S:
    print(l["id"], l.get("ar", ""), "|", l.get("tr", l.get("d", "")))
