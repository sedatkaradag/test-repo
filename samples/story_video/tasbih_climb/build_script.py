"""100 x Subhan Allah wa bihamdihi: a climb from cloud to cloud, one jump for each (trial Reel after Instagram DgiJ_FKvLXW,
owner 7 Dec 2026). Every hadith word comes from scripts/ (content.get), cut by code; our own lines are marked "ours".
Writes script.json and the TTS line lists for branch tts-work."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from content import get  # noqa: E402

H = get("hadith:bukhari:6405")
ar, en = H["arabic"], H["english"]
dhikr = ar[ar.index("سُبْحَانَ"):ar.index("وَبِحَمْدِهِ") + len("وَبِحَمْدِهِ")]          # سُبْحَانَ اللَّهِ وَبِحَمْدِهِ
saying = en[en.index("Whoever says"):]                                                  # the Prophet's words, as in the source
t1 = saying[:saying.index("'Subhan")].rstrip()                                           # Whoever says,
t2 = saying[saying.index("bihamdihi,'") + len("bihamdihi,'"):].strip()                  # one hundred times a day, … foam of the sea
T = get("hadith:tirmidhi:3466")["english"]
meaning = T[T.index("Glory is to Allah"):T.index("(Subḥān")].strip().rstrip("’'").strip()  # Glory is to Allah, and with His Praise
S = {"source": H["reference"], "dhikr_ar": dhikr, "dhikr_tr": "Subhan Allah wa bihamdihi", "dhikr_en": meaning, "meaning_source": "Jami` at-Tirmidhi 3466",
     "saying": saying,
     "lines": [
       {"id": "hook", "kind": "ours", "d": "Say it once with each jump. Watch what 100 can do.", "s": "Say it once with each jump. Watch what one hundred can do."},
       {"id": "dhikr", "kind": "hadith_ar", "ar": dhikr},
       {"id": "said", "kind": "ours", "d": "The Prophet ﷺ said:", "s": "The Prophet, peace be upon him, said:"},
       {"id": "h1", "kind": "hadith", "s": t1},
       {"id": "h_dhikr", "kind": "hadith_ar", "ar": dhikr},
       {"id": "h2", "kind": "hadith", "s": t2[0].upper() + t2[1:] + "." if False else t2 + "."},
       {"id": "follow", "kind": "ours", "s": "And follow The Halal Algorithm for more reminders."}]}
json.dump(S, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)
eng = [{"id": l["id"], "text": l["s"]} for l in S["lines"] if "s" in l]
cb = {"lines": eng, "configs": [{"name": f"cb_echo_e6_c5_s{s}_r100", "ref_voice": "am_echo", "ref_speed": 1.0, "exaggeration": 0.6, "cfg": 0.5, "seed": s} for s in (1, 2, 3)]
      + [{"name": "cb_echo_e7_s2", "ref_voice": "am_echo", "ref_speed": 0.88, "exaggeration": 0.7, "cfg": 0.35, "seed": 2}]}
silma = [{"id": f"dhikr_s{s}", "text": dhikr, "speed": sp, "seed": s} for s, sp in ((1, 0.72), (2, 0.72), (3, 0.8))]
json.dump(cb, open(HERE / "tts" / "cb_lines.json", "w"), ensure_ascii=False, indent=1)
json.dump(silma, open(HERE / "tts" / "silma_lines.json", "w"), ensure_ascii=False, indent=1)
print(dhikr, "|", meaning, "|", t1, "|", t2)
