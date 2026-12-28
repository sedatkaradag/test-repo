"""what a Turkish recogniser hears in every sample: word and character errors"""
import glob, json, re, sys
from faster_whisper import WhisperModel
J = json.load(open("tts/tr/lines.json")); N = lambda s: re.sub(r"[^a-zçğıöşüâîû ]", " ", s.replace("I", "ı").replace("İ", "i").lower().replace("70", "yetmiş").replace("6 ", "altı ").replace("4 ", "dört ")).split(); R = N(" ".join(J["lines"]))
def ed(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1): p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (x != y))
    return d[-1]
m = WhisperModel("large-v3", device="cpu", compute_type="int8"); O = {}
for f in sorted(glob.glob("in/**/*.wav", recursive=True)):
    s, i = m.transcribe(f, language="tr", beam_size=5, condition_on_previous_text=False); t = " ".join(x.text.strip() for x in s); h = N(t); O[f.split("/")[-1]] = dict(wer=round(100 * ed(R, h) / len(R), 1), cer=round(100 * ed(" ".join(R), " ".join(h)) / len(" ".join(R)), 1), sec=round(i.duration, 1), heard=t); print(f, O[f.split("/")[-1]], flush=True)
json.dump(O, open("in/asr.json", "w"), ensure_ascii=False, indent=1)
