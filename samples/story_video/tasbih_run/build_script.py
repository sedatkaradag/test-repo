"""100 x SubhanAllah, one jump each: first-person run from cloud to cloud down to a green valley (trial Reel after
Instagram DgiJ_FKvLXW, owner 8 Dec 2026). The Arabic and the meaning come from scripts/ (content.get), cut by code;
lines marked "ours" are ours. Writes script.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "scripts"))
from content import get  # noqa: E402

B = get("hadith:bukhari:6405")["arabic"]
dhikr = B[B.index("سُبْحَانَ"):B.index("وَبِحَمْدِهِ")].split()                              # سُبْحَانَ اللَّهِ (وَبِحَمْدِهِ cut off)
assert len(dhikr) == 2, dhikr
ar = " ".join(dhikr)
T = get("hadith:tirmidhi:3466")["english"]
meaning = T[T.index("Glory is to Allah"):T.index("Glory is to Allah") + len("Glory is to Allah")]  # Glory is to Allah
Q = get("hadith:tirmidhi:3463")
q = Q["english"]
reward = q[q.index("the Messenger of Allah"):].strip()
S = {"dhikr_ar": ar, "dhikr_ar_source": "Sahih al-Bukhari 6405", "dhikr_tr": "SubhanAllah",
     "dhikr_en": meaning + ".", "meaning_source": "Jami` at-Tirmidhi 3466",
     "hook": {"kind": "ours", "l1": "One SubhanAllah", "l2": "with each jump.", "l3": "Watch what 100 can do."},
     "reward": reward, "reward_source": Q["reference"]}
json.dump(S, open(HERE / "script.json", "w"), ensure_ascii=False, indent=1)
print(json.dumps(S, ensure_ascii=False, indent=1))
