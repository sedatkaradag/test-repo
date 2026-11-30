"""render-work wrapper: same arguments as zz3d2.py (-- <blend> <out> <f0> <f1> <pct> <spp>) -> render/kaaba_inside/render.py"""
import os, sys, runpy
a = sys.argv[sys.argv.index("--") + 1:]
os.environ["HARAM_BLEND"] = os.path.abspath(a[0]); os.environ["LAMPS_GLB"] = os.path.abspath("lamps.glb")
sys.argv = ["render.py", "--"] + a[1:]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kaaba_inside", "render.py"), run_name="__main__")
