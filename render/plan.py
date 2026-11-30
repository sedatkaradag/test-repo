"""Writes the job matrix.
python render/plan.py <first> <last> <chunks>          -> parts k=0..n-1
python render/plan.py --ranges a-b,c-d <chunks_each>   -> re-render parts k=fix<i> (branches render-out-fix<i>)"""
import json, sys
def split(a, b, n, pref=""):
    size = -(-(b - a + 1) // n); return [{"k": f"{pref}{i}", "f0": a + i * size, "f1": min(b, a + (i + 1) * size - 1)} for i in range(n) if a + i * size <= b]
if sys.argv[1] == "--ranges":
    out = []
    for r in sys.argv[2].split(","):
        a, b = map(int, r.split("-")); out += split(a, b, int(sys.argv[3]))
    for i, p in enumerate(out): p["k"] = f"fix{i}"
    print(json.dumps(out))
else:
    a, b, n = map(int, sys.argv[1:4]); out = split(a, b, n)
    for p in out: p["k"] = int(p["k"])
    only = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else ""
    if only: out = [p for p in out if str(p["k"]) in only.split(",")]
    print(json.dumps(out))
