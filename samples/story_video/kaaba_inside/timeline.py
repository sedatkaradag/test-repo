"""Timeline of the reel (seconds): narration lines, the recitation, the closing. Written to timeline.json; read by the
render script (camera shots) and by the composer (captions, overlays, audio)."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
import sys
TTS = sys.argv[1] if len(sys.argv) > 1 else "tts"; OUTF = sys.argv[2] if len(sys.argv) > 2 else "timeline.json"
IDS = [f"k{i:02d}" for i in range(1, 16)]
GAP = {"k01": .3, "k04": .5, "k07": .6, "k08": .25, "k09": .6, "k11": 2.4, "k14": .6, "k15": .35}
SLOT = {"k08": 4.6}          # fixed slot: another reading of k08 can be swapped in without moving anything else
t = .5; lines = []
for k in IDS:
    d = json.load(open(HERE / TTS / f"{k}.json"))["duration"]
    lines.append({"id": k, "t0": round(t, 3), "t1": round(t + d, 3)}); t += max(d, SLOT.get(k, 0)) + GAP.get(k, .35)
t = lines[-1]["t1"] + GAP["k15"]
verse = {"t0": round(t, 3), "t1": round(t + 15.237, 3)}
logo = round(verse["t1"] + 1.2, 3)
json.dump({"lines": lines, "verse": verse, "logo": logo, "end": round(logo + 3.8, 3)}, open(HERE / OUTF, "w"), indent=1)
print(json.dumps({"verse": verse, "logo": logo, "end": round(logo + 3.8, 3)}), [(l["id"], l["t0"]) for l in lines])
