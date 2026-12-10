"""Rajab has begun (trial Reel, 10 Dec 2026). At-Tawbah 9:36 up to "fala tazlimu fihinna anfusakum" (Alafasy), then the
Rajab du'a from Mishkat al-Masabih 1369 (weak chain; owner's exception, see dua_source.json). Verse text, meaning and
du'a are cut by code from scripts/ and dua_source.json; lines marked ours are ours. Writes script.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent; ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from content import get          # noqa: E402
import render as R               # noqa: E402

q = get("quran:9:36")
words = R._arabic_words(q["arabic_display"])
align = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/aud/align.json"))["009036"]
NW = 25                                              # through أَنفُسَكُمۡۚ (waqf sign)
words = words[:NW]
times = [(a[2] / 1000, a[3] / 1000) for a in align[:NW]]
en = q["english"]
cut = lambda a, b: en[en.index(a):en.index(b) + len(b)]
chunks = [
    {"w0": 0, "w1": 14, "text": cut("The number of months", "heavens and earth;")},
    {"w0": 15, "w1": 17, "text": cut("of which four", "are sacred.")},
    {"w0": 18, "w1": 20, "text": cut("This is the straight way,", "This is the straight way,")},
    {"w0": 21, "w1": 24, "text": cut("so do not wrong yourselves", "during these months,"), "gold": True},
]
dua = json.load(open(HERE / "dua_source.json"))
S = {"verse_ref": "At-Tawbah 9:36", "words": words, "times": times, "chunks": chunks, "audio_end": 29.35,
     "hook": {"kind": "ours", "l1": "Rajab has begun.", "l2": "And it comes with a warning from Allah."},
     "months": {"kind": "ours", "names": ["Muharram", "Safar", "Rabi' I", "Rabi' II", "Jumada I", "Jumada II", "Rajab", "Sha'ban",
                                           "Ramadan", "Shawwal", "Dhul-Qa'dah", "Dhul-Hijjah"], "sacred": [0, 6, 10, 11]},
     "dua": {"label": "The Rajab du'a", "ar": dua["dua_ar"], "en": dua["dua_en"], "ref": "Mishkat al-Masabih 1369"},
     "dua_tts": {"file": "tts/dua.flac", "offset": 0.7, "dur": 4.85, "voice": "SILMA, speed 0.66, seed 1; TTS input: بَارِكْ and لَنَا written as one word (no pause after barik), sukun on the last letter of رَمَضَانْ (owner's wish)"},
     "cta": {"kind": "ours", "l1": "Type “Ameen”", "l2": "and send it to someone you want to reach Ramadan with."}}
json.dump(S, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)
print(" ".join(words)); [print(c) for c in chunks]
