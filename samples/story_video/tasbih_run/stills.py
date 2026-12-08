"""Quick stills: python3 stills.py OUTDIR t1 t2 ..."""
import json, sys, time, threading, http.server, functools
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]
def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    h.log_message = lambda *a: None
    s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h); threading.Thread(target=s.serve_forever, daemon=True).start(); return s
def open_page(p, srv):
    b = p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("console", lambda m: print("console:", m.text) if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: print("pageerror:", e))
    script = json.load(open(HERE / "script.json"))
    pg.add_init_script("window.SCRIPT = " + json.dumps(script, ensure_ascii=False) + ";")
    rel = HERE.relative_to(ROOT)
    pg.goto(f"http://127.0.0.1:{srv.server_address[1]}/{rel}/page.html")
    pg.wait_for_function("window.READY === true", timeout=180000)
    pg.evaluate("document.fonts.ready")
    return b, pg
if __name__ == "__main__":
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    srv = serve()
    with sync_playwright() as p:
        t0 = time.time(); b, pg = open_page(p, srv); print("load", round(time.time() - t0, 1), "s")
        for t in map(float, sys.argv[2:]):
            t1 = time.time(); pg.evaluate(f"renderAt({t})")
            pg.screenshot(path=str(out / f"s_{t:06.2f}.jpg"), type="jpeg", quality=90); print(t, round(time.time() - t1, 2), "s")
        b.close()
