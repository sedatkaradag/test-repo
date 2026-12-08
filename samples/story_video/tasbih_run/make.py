"""Render the tasbih run: python3 make.py OUTDIR  (frames of page.html via Playwright, 30 fps, chunks of 300 frames,
restartable; then audio.py, mux to OUTDIR/tasbih_run.mp4)."""
import json, math, os, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from stills import serve, open_page

HERE = Path(__file__).resolve().parent
FPS, CH = 30, 300

def main():
    out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    srv = serve()
    with sync_playwright() as p:
        b, pg = open_page(p, srv)
        end = pg.evaluate("window.TL.END"); nf = math.ceil(end * FPS)
        json.dump({"END": end, "frames": nf}, open(out / "timeline.json", "w"))
        for c in range(math.ceil(nf / CH)):
            dst = out / f"part_{c:03d}.mp4"
            if dst.exists(): continue
            tmp = out / f"tmp_{c:03d}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(tmp)],
                                  stdin=subprocess.PIPE)
            for i in range(c * CH, min(nf, (c + 1) * CH)):
                pg.evaluate(f"renderAt({i / FPS})")
                ff.stdin.write(pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() == 0: tmp.rename(dst); print("part", c, flush=True)
            else: raise SystemExit("ffmpeg failed")
        b.close()
    parts = sorted(out.glob("part_*.mp4"))
    (out / "list.txt").write_text("".join(f"file '{q.name}'\n" for q in parts))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(out / "list.txt"), "-c", "copy", str(out / "video.mp4")], check=True)
    subprocess.run([sys.executable, str(HERE / "audio.py"), str(out / "audio.wav")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out / "video.mp4"), "-i", str(out / "audio.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "48000",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out / "tmp_final.mp4")], check=True)
    (out / "tmp_final.mp4").rename(out / "tasbih_run.mp4")
    print("ok", out / "tasbih_run.mp4")

if __name__ == "__main__":
    main()
