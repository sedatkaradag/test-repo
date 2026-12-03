"""Juwairiya / Sahih Muslim 2726 dhikr Reel: the narration lines. Hadith text is cut from find.py (never typed); our own
lines are marked "ours". Our data numbers this hadith muslim:6913 (sunnah.com: Sahih Muslim 2726) and the "guides to good"
hadith muslim:4899 (sunnah.com: Sahih Muslim 1893). Writes script.json and the SILMA line list (argv[1])."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from content import get

J = get("hadith:muslim:6913")
EN, AR = J["english"], J["arabic"]
CUTS = ["Juwairiya reported", "He came back", "He (the Holy Prophet) said to her:", "She said: Yes.",
        "Thereupon Allah's Apostle", "and if these are to be weighed"]
pos = [EN.index(c) for c in CUTS]
assert pos == sorted(pos) and pos[0] == 0
end = EN.index('are:"') + len("are:")                    # the narration stops where the dhikr begins
segs = [EN[a:b].strip() for a, b in zip(pos, pos[1:] + [end])]
DHIKR_EN = EN[EN.index('" Hallowed be Allah') + 2:]
a0 = AR.rindex("\u0633\u064f\u0628\u0652\u062d\u064e\u0627\u0646\u064e")   # the last "subhana": the dhikr itself
DHIKR_AR = AR[a0:AR.index(" \u200f\"", a0)]          # up to the closing quote mark of the dataset
G = get("hadith:muslim:4899")["english"]
GUIDE = G[G.rindex("The Messenger of Allah (ﷺ) said:"):]
assert GUIDE.endswith("its doer")
GUIDE += "."    # dataset drops the final full stop (sunnah.com: ...its doer.)

SPOKEN = [("(ﷺ)", ", peace be upon him,"), ("(her apartment)", "her apartment"),
          ("He (the Holy Prophet) said to her:", "He, the Holy Prophet, said to her:"), ("(these words)", "these words"),
          ("Juwairiya", "Juwayriyah")]
def spoken(d):
    s = d
    for a, b in SPOKEN:
        s = s.replace(a, b)
    s = re.sub(r",\s*,", ",", re.sub(r"\s+", " ", s.replace('"', ""))).replace(" ,", ",").replace(",:", ":")
    return re.sub(r":(\S)", r": \1", s).strip()

ours = lambda i, d, s=None: {"id": i, "kind": "ours", "d": d, "s": s or d}
lines = [ours("hook", "Four phrases that outweigh a whole morning of dhikr.", "Four phrases that outweigh a whole morning of dhikr."),
         ours("words", "These are not my words. These are the words of the Prophet ﷺ.",
              "These are not my words. These are the words of the Prophet, peace be upon him."),
         ours("stay", "Stay till the end. You'll see why you should share this.")]
for i, d in enumerate(segs):
    lines.append({"id": f"j{i}", "kind": "hadith", "d": d, "s": spoken(d)})
for k in range(3):
    lines.append({"id": f"dhikr{k + 1}", "kind": "dhikr", "d": DHIKR_AR, "en": DHIKR_EN, "tts": "dhikr"})
lines += [ours("imagine", "Now imagine someone learned these words because of you."),
          {"id": "guide", "kind": "hadith", "d": GUIDE, "s": spoken(GUIDE)},
          ours("send", "Send this to someone you love.")]
json.dump({"source": "hadith:muslim:6913 (Sahih Muslim 2726), hadith:muslim:4899 (Sahih Muslim 1893)", "lines": lines},
          open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)
tts = [{"id": l["id"], "text": l["s"]} for l in lines if "s" in l]
# the dhikr, read slowly (two takes to choose from)
tts += [{"id": "dhikr_a", "text": DHIKR_AR, "speed": 0.72}, {"id": "dhikr_b", "text": DHIKR_AR, "speed": 0.72, "seed": 2},
        {"id": "dhikr_c", "text": DHIKR_AR, "speed": 0.8}]
json.dump(tts, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
for l in lines:
    print(l["id"], "|", l.get("s", l["d"])[:120])
print("EN:", DHIKR_EN)
