"""Eyebrows / Bukhari 4886 story Reel: the narration lines. Hadith text is cut from find.py (never typed); our own lines
are marked "ours". Writes script.json and the TTS line list for tts-work (tts/silma_lines.json)."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from content import get

H = get("hadith:bukhari:4886")
EN, AR = H["english"], H["arabic"]
# cut points (each a substring that starts a new line); the verse quote is recited (Alafasy 59:7), not narrated
CUTS = ['Narrated Alqama:', '"Allah curses', 'and those ladies who remove', 'and those who make artificial',
        'whereby they change', 'His saying reached', 'who came (to', 'He replied,', 'and who are (cursed)',
        'Um Yaqub said,', 'He said, "Verily, if', "Didn't you read:", "'And whatsoever", 'She replied,',
        'He said, "Verily, Allah', '"She said,', 'He said, "Go', 'She went and', 'On that he said,']
pos = [EN.index(c) for c in CUTS]
assert pos == sorted(pos) and pos[0] == 0
segs = [EN[a:b].strip() for a, b in zip(pos, pos[1:] + [len(EN)])]
assert " ".join(segs) == re.sub(r"\s+", " ", EN)
# the source text of the dataset ends without its closing punctuation; sunnah.com: ...in my company."
assert segs[-1].endswith("in my company")
segs[-1] += '."'

SPOKEN = [  # (display substring, spoken form) per line; only the spoken side changes
    ("Narrated Alqama:`Abdullah (bin Masud) said,", "Narrated Alkama: Abdool-lah ibn Masood said:"),
    ("Um Yaqub", "Umm Yaa-qoob"), ("Bani Asad", "Banee Asad"), ("(to `Abdullah)", "to Abdool-lah"),
    ("(ladies)", "ladies"), ("(ﷺ)", ", peace be upon him,"), ("(cursed)", "cursed"),
    ("(i.e. the Qur'an)", ", that is, the Quran,"), ("Qur'an", "Quran"), ("such-and-such", "such and such"),
]
def spoken(d):
    s = d
    for a, b in SPOKEN:
        s = s.replace(a, b)
    s = s.replace('"', "").replace("`", "")
    return re.sub(r",+", ",", re.sub(r"\s+,", ",", re.sub(r"\s+", " ", s))).strip()

ar0, ar1 = AR.index("لَعَنَ اللَّهُ"), AR.index("خَلْقَ اللَّهِ") + len("خَلْقَ اللَّهِ")
lines = [
    {"id": "hook1", "kind": "ours", "d": "Is plucking your eyebrows haram?"},
    {"id": "hook2", "kind": "ours", "d": "Before you answer, listen to this hadith."},
]
for i, d in enumerate(segs):
    if d.startswith("'And whatsoever"):
        lines.append({"id": "verse_59_7", "kind": "recite", "entry": "quran:59:7", "words": [23, 31], "d": d})
        continue
    lines.append({"id": f"h{i:02d}", "kind": "hadith", "d": d, "s": spoken(d)})
    if i == 0:   # the curse in the hadith's own Arabic, read in Arabic, before its English
        lines.append({"id": "ar", "kind": "hadith_ar", "d": AR[ar0:ar1], "s": AR[ar0:ar1]})
lines += [
    {"id": "out1", "kind": "ours", "d": "Already done it? Allah says:"},
    {"id": "verse_39_53", "kind": "recite", "entry": "quran:39:53", "words": [0, 20]},
    {"id": "out2", "kind": "ours", "d": "Send this to someone you love."},
]
for l in lines:
    if l["kind"] == "ours":
        l["s"] = l["d"]
json.dump({"source": "hadith:bukhari:4886", "lines": lines}, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)
SEED = {"h03": 2, "h16": 2}   # seed 1 repeated a word in these two lines ("beautiful, full", "watch watch")
tts = [{"id": l["id"], "text": l["s"], "seed": SEED.get(l["id"], 1)} for l in lines if "s" in l]
# pronunciation options for the owner (Abdullah)
tts += [{"id": f"opt_abdullah_{k}", "text": f"{w} ibn Mas-ood said."} for k, w in
        enumerate(["Abdullah", "Abdool-lah", "Ab-dulla", "Abdoolah"])]
json.dump(tts, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for l in lines:
    print(l["id"], l["kind"], "|", l.get("s", l.get("d", ""))[:110])
