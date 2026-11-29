"""Writes the job matrix: python render/plan.py <first> <last> <chunks>"""
import json, sys
a, b, n = map(int, sys.argv[1:4]); size = -(-(b - a + 1) // n)
print(json.dumps([{"k": i, "f0": a + i * size, "f1": min(b, a + (i + 1) * size - 1)} for i in range(n) if a + i * size <= b]))
