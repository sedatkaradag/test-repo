"""Upscale the Blender frames to 1080x1920, add labels, hold the section shot, encode."""
import subprocess, glob, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTS = "/home/claude/test-repo/samples/story_video/kahf_turning/fonts/"
B = lambda s: ImageFont.truetype(FONTS + "Poppins-Bold.ttf", s)
Md = lambda s: ImageFont.truetype(FONTS + "Poppins-Medium.ttf", s)
GOLD, CREAM, BLUE = (243, 192, 79), (246, 239, 220), (120, 190, 255)
W, H, FPS, HOLD = 1080, 1920, 30, 90
frames = sorted(glob.glob("/home/claude/b3d/frames/f_*.jpg"))
N = len(frames)

def ramp(t, a, d): return max(0.0, min(1.0, (t - a) / d))
def ease(x): return x * x * (3 - 2 * x)

def text_c(dr, xy, s, f, fill, a, anchor="mm", shadow=True):
    if a <= 0: return
    if shadow: dr.text((xy[0] + 3, xy[1] + 3), s, font=f, fill=(0, 0, 0, int(150 * a)), anchor=anchor)
    dr.text(xy, s, font=f, fill=fill + (int(255 * a),), anchor=anchor)

def overlay(t, hold_t):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
    # opening title
    a = 1 - ramp(t, 2.2, .5)
    a *= ramp(t, .2, .5)
    text_c(dr, (W / 2, 250), "WHAT'S UNDER", Md(46), CREAM, a)
    text_c(dr, (W / 2, 325), "THE ZAMZAM WELL?", B(78), GOLD, a)
    if hold_t is None: return ov
    # section labels (positions projected from the 3D scene: surface y=414, sand/rock y=880, bottom y=1400)
    def bracket(y0, y1, title, sub, k, x=170):
        if k <= 0: return
        y1k = y0 + (y1 - y0) * ease(min(1, k * 1.6))
        dr.line([(x, y0), (x, y1k)], fill=CREAM + (int(255 * k),), width=5)
        for yy in (y0, y1k): dr.line([(x - 16, yy), (x + 16, yy)], fill=CREAM + (int(255 * k),), width=5)
        a2 = ramp(k, .45, .55)
        ym = (y0 + y1) / 2
        bw = max(dr.textlength(title, font=B(38)), dr.textlength(sub, font=Md(34))) + 44
        dr.rounded_rectangle([x + 22, ym - 62, x + 22 + bw, ym + 62], 22, fill=(10, 18, 16, int(185 * a2)))
        text_c(dr, (x + 42, ym - 20), title, B(38), GOLD, a2, "lm", False)
        text_c(dr, (x + 42, ym + 28), sub, Md(34), CREAM, a2, "lm", False)
    bracket(414, 880, "SAND & GRAVEL", "about 14 m", ramp(hold_t, .1, .9))
    bracket(880, 1400, "DIORITE ROCK", "about 17 m", ramp(hold_t, .6, .9))
    # well depth, right of the shaft
    k = ramp(hold_t, 1.1, .9)
    if k > 0:
        x = 690; y1 = 414 + (1400 - 414) * ease(min(1, k * 1.6))
        dr.line([(x, 414), (x, y1)], fill=BLUE + (int(255 * k),), width=5)
        for yy in (414, y1): dr.line([(x - 16, yy), (x + 16, yy)], fill=BLUE + (int(255 * k),), width=5)
        a2 = ramp(k, .45, .55)
        dr.rounded_rectangle([x + 22, 1100 - 62, x + 22 + 300, 1100 + 62], 22, fill=(10, 18, 16, int(185 * a2)))
        text_c(dr, (x + 42, 1100 - 20), "THE WELL", B(38), BLUE, a2, "lm", False)
        text_c(dr, (x + 42, 1100 + 28), "about 30 m deep", Md(32), CREAM, a2, "lm", False)
    a3 = ramp(hold_t, 1.6, .6)
    text_c(dr, (W / 2, 1790), "Al-Barakah et al., Applied Water Science (2017)", Md(26), CREAM, a3 * .85)
    text_c(dr, (W / 2, 1832), "3D illustration", Md(24), CREAM, a3 * .7)
    return ov

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "/home/claude/b3d/zamzam_3d.tmp.mp4"], stdin=subprocess.PIPE)
last = None
for i in range(N + HOLD):
    t = i / FPS
    if i < N:
        im = Image.open(frames[i]).convert("RGB").resize((W, H), Image.LANCZOS); last = im; hold_t = None
    else:
        hold_t = (i - N) / FPS; z = 1 + 0.025 * ease(hold_t / (HOLD / FPS))
        cw, ch = W / z, H / z; im = last.crop(((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2)).resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(1.2, 40, 2))
    out = Image.alpha_composite(im.convert("RGBA"), overlay(t, hold_t)).convert("RGB")
    if i in (30, N - 1, N + HOLD - 1): out.save(f"/home/claude/b3d/check_{i}.jpg", quality=90)
    out.save(ff.stdin, "JPEG", quality=94)
ff.stdin.close(); assert ff.wait() == 0
import os; os.replace("/home/claude/b3d/zamzam_3d.tmp.mp4", "/home/claude/b3d/zamzam_3d.mp4"); print("ok", N + HOLD)
