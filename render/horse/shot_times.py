"""landing times of the bones in shot A (kept in a file, so sound needs no Blender)"""
import json; from pathlib import Path; P=Path(__file__).resolve().parent/"audio/land.json"; LAND=json.load(open(P)) if P.exists() else []
