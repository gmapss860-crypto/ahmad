#!/usr/bin/env python3
"""30 s beat-synced 9:16 Olise edit from the user's own clips/stills (frame-by-frame Pillow/numpy renderer, piped to x264).
  python3 scripts/edit30.py --preview      -> work/u/preview_shots.jpg  (first/mid/last frame of every shot, to check the crops)
  python3 scripts/edit30.py --name X       -> output/X.mp4 (1080x1920, 60 fps, song2.wav from 0.592 s, SFX mixed)"""
import argparse, json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
import graphics as G

ROOT = Path(__file__).resolve().parent.parent
U = ROOT / "work/u"
FPS = 60; W, H = 1080, 1920; BEAT = 60 / 99.756; TOTAL = 30.0
CLIP = {  # name: (file, w, h, fps)
    "c1": ("c1.mov", 1920, 1080, 60), "c2": ("c2.mov", 1280, 720, 30), "c3": ("c3.mp4", 1280, 720, 60), "c4": ("c4.mov", 1920, 1080, 60),
    "c5": ("c5.mov", 1280, 720, 30), "c6": ("c6.mov", 1280, 720, 30), "c7": ("c7.mov", 1280, 720, 30), "c8": ("c8.mov", 1280, 720, 30), "c9": ("c9.mov", 576, 1024, 30),
    "c10": ("c10.mp4", 1280, 720, 60)}
UP = Path("/root/.claude/uploads/3aa89f04-4842-5de2-9c93-04daa4cbaa2e")
PREP = ROOT / "work/prep"
STILL = {"S4": UP / "a263b257-image.jpg", "S1": UP / "0f3224e1-image.jpg", "S3": UP / "9a85dd89-image.jpg", "S2": UP / "22572b84-image.jpg"}

# (clip, src start s, beats, speed(src s per out s), fx0, fx1, fy, z0, z1, tint)   fx/fy = crop centre as fraction of the source frame
# watermark clips (c6/c7 bottom-centre "WDTeam" mark) are cropped above it: z>=1.12 and fy=0.4536  -> crop ends at 90 % of the height
WM = 0.4536
SHOTS = [
    ("c3", 0.30, 2, 1.0, .50, .50, .50, 1.00, 1.08, "cool"),
    ("c4", 0.15, 1, 1.0, .40, .38, .50, 1.00, 1.08, "warm"),
    ("c1", 1.00, 1, 1.0, .52, .52, .50, 1.00, 1.08, "cool"),
    ("c8", 0.20, 2, 1.0, .50, .50, .50, 1.00, 1.08, "warm"),
    ("c10", 48.20, 2, .75, .50, .50, .50, 1.00, 1.10, "cool"),
    ("c6", 3.70, 2, 1.0, .54, .56, WM, 1.14, 1.22, "warm"),
    ("c10", 46.40, 2, .78, .62, .62, .50, 1.00, 1.10, "warm"),
    ("c10", 33.05, 1, .7, .52, .50, .45, 1.45, 1.55, "bw"),
    ("FIT_WINGER", 0, 1, 1.0, .5, .5, .5, 1.00, 1.06, "warm"),
    ("c10", 44.30, 1, 1.0, .72, .60, .62, 1.20, 1.30, "warm"),
    ("c10", 18.90, 1, 1.0, .54, .54, .55, 1.00, 1.10, "warm"),
    ("c10", 20.10, 3, .95, .56, .62, .50, 1.05, 1.15, "warm"),       # back "OLISE 17" -> circled 17 on the drop
    ("S4", 0, 2, 1.0, .58, .58, .45, 1.00, 1.12, "warm"),
    ("c4", 0.80, 1, 1.0, .38, .36, .50, 1.05, 1.12, "warm"),
    ("PAPER", 0, 1, 1.0, .5, .5, .5, 1.00, 1.00, "warm"),           # rapper card zooms through ...
    ("S5", 0, 1, 1.0, .52, .52, .45, 1.00, 1.10, "warm"),           # ... into the Olise photo
    ("c2", 12.60, 2, 1.0, .50, .52, .50, 1.00, 1.08, "cool"),
    ("TROPHY", 0, 1, 1.0, .5, .5, .40, 1.00, 1.10, "warm"),
    ("FIT_BOOT", 0, 1, 1.0, .5, .5, .5, 1.00, 1.06, "warm"),
    ("c10", 82.85, 2, .67, .50, .50, .50, 1.00, 1.10, "cool"),
    ("c10", 88.30, 1, 1.0, .55, .55, .55, 1.00, 1.10, "warm"),     # hard cuts 30-34
    ("c6", 4.60, 1, .8, .56, .57, WM, 1.14, 1.24, "warm"),
    ("c7", 22.00, 1, 1.0, .45, .45, WM, 1.12, 1.20, "warm"),
    ("c1", 1.20, 1, 1.0, .52, .52, .50, 1.00, 1.08, "cool"),
    ("c10", 44.60, 1, 1.0, .50, .45, .62, 1.20, 1.30, "bw"),
    ("c6", 1.00, 2, 1.0, .55, .55, WM, 1.14, 1.22, "warm"),
    ("c3", 2.30, 2, 1.0, .50, .50, .50, 1.00, 1.08, "cool"),
    ("FIT_POSTER", 0, 1, 1.0, .5, .5, .5, 1.00, 1.06, "warm"),
    ("c7", 14.50, 2, 1.0, .45, .50, WM, 1.14, 1.22, "warm"),
    ("c10", 33.20, 1, .7, .52, .50, .45, 1.45, 1.55, "warm"),
    ("c8", 1.50, 1, 1.0, .50, .50, .50, 1.05, 1.12, "warm"),
    ("c6", 4.00, 6, .6, .54, .57, WM, 1.14, 1.30, "warm"),          # finale background (dimmed)
]
GFX_FADE = 0.0


def luma(a): return float((0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]).mean()) / 255


def load_shot(s):
    clip, t0, nb, sp, *_ = s
    dur = nb * BEAT
    if clip in STILL:
        im = Image.open(STILL[clip]).convert("RGB"); return [np.asarray(im)], 1.0, im.width, im.height
    f, w, h, sfps = CLIP[clip]
    n = int(dur * sp * sfps) + 3
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.4f}", "-i", str(U / f), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.uint8); fr = a.size // (w * h * 3)
    a = a[: fr * w * h * 3].reshape(fr, h, w, 3)
    return a, sfps, w, h


def src_frame(frames, sfps, t_out, sp):
    return frames[min(len(frames) - 1, int(t_out * sp * sfps + 1e-6))]


def smooth(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------- beat hits
def hit_events(cuts):
    d = json.load(open(ROOT / "work/beats.json")); B = d["beats"]; ev = []; nflash = 0
    for k in range(int(TOTAL / BEAT) + 1):
        t = k * BEAT; near = [x for x in B if abs(x["t"] - 0.592 - t) < 0.07]
        s = max([x["strength"] for x in near], default=0)
        cls = "hard" if s >= d["hard_thr"] else ("med" if s >= d["medium_thr"] else "soft")
        if cls == "soft": continue
        cut = any(abs(t - c) < 0.02 for c in cuts)
        ev.append({"t": t, "cls": cls, "cut": cut, "dir": 1 if len(ev) % 2 == 0 else -1})
    for e in ev:
        e["flash"] = e["cls"] == "hard" and e["cut"]
    return ev


def hit_state(t, ev):
    punch = 0.0; flash = 0.0; sx = sy = 0.0
    for e in ev:
        dt = t - e["t"]
        if dt < -1e-6 or dt > 0.3: continue
        if e["cls"] == "hard":
            amp = 0.16 if e["cut"] else 0.09
            punch += amp * max(0.0, 1 - dt / 0.15) ** 3
            if e["cut"] and dt < 0.10:
                sx += e["dir"] * 22 * math.sin(math.pi * dt / 0.10) * (1 - dt / 0.10); sy += -10 * math.sin(math.pi * dt / 0.10)
            if e["flash"]: flash = max(flash, 0.34 * max(0.0, 1 - dt / 0.05))
        else:
            punch += (0.05 if e["cut"] else 0.03) * max(0.0, 1 - dt / 0.12) ** 3
    return punch, flash, sx, sy


# ---------------------------------------------------------------------------- grade
VIG = None
def vignette():
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        VIG = (1 - 0.20 * np.clip(r - 0.55, 0, 1.0) ** 1.4)[..., None].astype(np.float32)
    return VIG


def make_lut(mean_l, tint):
    x = np.linspace(0, 1, 256)
    e = float(np.clip(math.log(0.40) / math.log(max(mean_l, 0.06)), 0.62, 1.2))   # measured per-shot exposure lift (not a flat haze)
    y = x ** e
    y = y * 0.65 + (y * y * (3 - 2 * y)) * 0.35                                     # gentle S-curve
    y = np.clip(0.012 + y * 0.988, 0, 1)
    gains = {"warm": (1.035, 1.0, 0.955), "cool": (0.965, 1.0, 1.045), "bw": (1, 1, 1)}[tint]
    if tint == "bw": y = np.clip((y - 0.5) * 1.25 + 0.5, 0, 1)
    return np.concatenate([np.clip(y * g, 0, 1) * 255 for g in gains]).astype(np.uint8)


def grade(img, lut, flash, bw=False, inv=False):
    img = ImageEnhance.Color(img).enhance(0.0 if bw else 1.14).point(lut)
    if inv: img = Image.eval(img, lambda v: 255 - v)
    a = (np.asarray(img, np.float32) * vignette())
    if flash > 0: a = a + (255 - a) * flash
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------------------------------------------------------------------------- graphics
class P_:  # minimal project handle for graphics.py
    root = ROOT; work = ROOT / "work"


def finale_el(P, F, dur, step):
    """closing collage (v14 look): six cream-bordered slanted frames land one by one, canvas pulls back 125 -> 100 % with per-layer parallax"""
    items = [("F_arena", 300, 440, 470, -4, 0.8), ("F_flag", 800, 380, 400, 3, 0.9), ("F_slide", 270, 1390, 450, -3, 1.0),
             ("F_ball", 830, 1290, 360, 2.5, 1.0), ("H2", 560, 1650, 400, 1.5, 0.9), ("F_back", 540, 900, 520, -1.5, 1.25)]
    imgs = [G.with_shadow(G.framed(P, k, w, border=12), rot, blur=26, off=18) for k, cx, cy, w, rot, dp in items]
    def draw(t, c):
        zc = 1 + 0.25 * (1 - G.ease_out(t / dur))
        for n, (img, (k, cx, cy, w, rot, dp)) in enumerate(zip(imgs, items)):
            ti = n * step; p = (t - ti) / 0.10
            if p < 0: continue
            e = G.ease_out(p); zl = 1 + (zc - 1) * dp
            sc = zl * (1.18 - 0.18 * e) if n == len(items) - 1 else zl * (1.12 - 0.12 * e)
            G.paste_c(c, img, 540 + (cx - 540) * zl, 960 + (cy - 960) * zl, alpha=G.clamp01(p * 3), scale=sc)
    return G.Element("finale", 0, 0, 1080, 1920, dur, draw, lambda t: ("a", int(t * FPS)), fade_out=0.0)


def prep_assets():
    """clean the third-party watermarks of the supplied photos, build the editorial 'fit' canvases + the Now-Playing cover"""
    PREP.mkdir(exist_ok=True); u = lambda n: Image.open(UP / f"{n}-image.jpg").convert("RGB")
    def clone(im, box, dx):
        x0, y0, x1, y1 = box; im.paste(im.crop((x0 - dx, y0, x1 - dx, y1)), (x0, y0)); return im
    beige = clone(u("c80142bb"), (540, 716, 628, 742), 110); beige.save(PREP / "S5.png")
    jersey = clone(u("3568d9d2"), (540, 714, 630, 740), 150)
    base = G.paper(W, H, 1.0)
    def fit(im, name, rot=0.0, w=980):
        r = w / im.width; im = im.resize((w, int(im.height * r)), Image.LANCZOS)
        lay = Image.new("RGBA", (im.width + 28, im.height + 28), (246, 243, 236, 255)); lay.paste(im, (14, 14))
        lay = G.with_shadow(lay, rot, blur=24, off=18); cv = base.copy(); cv.alpha_composite(lay, (W // 2 - lay.width // 2, H // 2 - lay.height // 2)); cv.convert("RGB").save(PREP / f"{name}.png")
    fit(u("c2bf90f5"), "FIT_BOOT", -2.5); fit(u("b22e21d9"), "FIT_POSTER", 1.5); fit(u("9ef7556c"), "FIT_WINGER", -1.5)
    fit(jersey, "FIT_JERSEY", 2.0)
    u("e5544a5d").save(PREP / "TROPHY.png"); base.convert("RGB").save(PREP / "PAPER.png")
    Image.open(UP / "57ae697e-image.jpg").convert("RGB").save(PREP / "cover.png")   # widget cover = the supplied rapper photo
    STILL.update({k: PREP / f"{k}.png" for k in ("S5", "TROPHY", "FIT_BOOT", "FIT_POSTER", "FIT_WINGER", "FIT_JERSEY", "PAPER")})


def prep_stills():
    d = ROOT / "work/stills"; d.mkdir(exist_ok=True)
    def crop(img, cx, w, h, out):
        im = Image.open(img).convert("RGB"); im.crop((int(cx - w / 2), 0, int(cx + w / 2), 1080)).save(out) if h == 1080 else None
    def vframe(clip, t, out, box):
        f, w, h, _ = CLIP[clip]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(U / f), "-frames:v", "1", "-vf", f"crop=iw*{box[2]}:ih*{box[3]}:iw*{box[0]}:ih*{box[1]}", str(out)], check=True)
    crop(STILL["S4"], 1090, 864, 1080, d / "F_back.png"); crop(STILL["S4"], 1090, 864, 1080, d / "A.png")
    crop(STILL["S1"], 900, 1080, 1080, d / "F_ball.png"); crop(STILL["S3"], 1250, 864, 1080, d / "H2.png")
    Image.open(STILL["S2"]).convert("RGB").save(d / "F_arena.png")
    vframe("c10", 88.5, d / "F_flag.png", (0.34, 0.0, 0.40, 1.0)); vframe("c10", 20.9, d / "F_slide.png", (0.18, 0.0, 0.50, 1.0))


def build_overlays(F, P):
    """list of (t0, dur, kind, element/None, alpha)"""
    b = BEAT; ov = []
    def el(e, t0, dur, **kw): ov.append(dict(t0=t0, dur=dur, el=e, kind="el", **kw))
    el(G.hook_title(F, 1.9), 0.15, 1.9)
    ov.append(dict(t0=16 * b - 0.05, dur=1.0, kind="leak"))
    el(G.faster(G.circled(F, 1.5), 1.6), 16 * b, 1.5)
    ov.append(dict(t0=21 * b, dur=1.3, kind="dim", a=0.5)); el(G.faster(G.card_flash(F, 1.3), 1.0), 21 * b, 1.3)
    el(rapper_el(P, 0.75), 22 * b, 0.75)
    ov.append(dict(t0=30 * b - 0.05, dur=1.0, kind="leak"))
    ov.append(dict(t0=37 * b, dur=1.0, kind="dim", a=0.5)); el(G.news(P, F, 1.0, b), 37 * b, 1.0)
    fs = 44 * b; fd = TOTAL - fs
    ov.append(dict(t0=fs - 0.05, dur=1.0, kind="leak"))
    ov.append(dict(t0=fs, dur=fd, kind="dim", a=0.55)); el(finale_el(P, F, fd, 0.6 * b), fs, fd)
    return ov


def apply_overlays(img, t, ov, cache):
    out = None
    for o in ov:
        dt = t - o["t0"]
        if dt < 0 or dt > o["dur"]: continue
        if out is None: out = img.convert("RGBA")
        if o["kind"] == "dim":
            a = o["a"] * min(1, dt / 0.06) * min(1, (o["dur"] - dt) / 0.08 + 0.0)
            out = Image.alpha_composite(out, Image.new("RGBA", out.size, (0, 0, 0, int(255 * a)))); continue
        if o["kind"] == "leak":
            k = ("leak",)
            if k not in cache: cache[k] = G.leak(W, H)
            lk = cache[k].copy(); p = dt / o["dur"]
            al = min(1, p / 0.35) * min(1, (1 - p) / 0.5); lk.putalpha(lk.getchannel("A").point(lambda v: int(v * al)))
            out.alpha_composite(lk, (int(-0.9 * W + 1.1 * W * p), 0)); continue
        e = o["el"]; key = (id(e), e.key(dt))
        if key not in cache:
            c = Image.new("RGBA", (e.w, e.h), (0, 0, 0, 0)); e.draw(dt, c); cache[key] = c
        c = cache[key]
        f = 1.0
        if e.fade_out and o["dur"] - dt < e.fade_out: f = max(0.0, (o["dur"] - dt) / e.fade_out)
        if f < 1: c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * f)))
        out.alpha_composite(c, (e.x, e.y))
    return out.convert("RGB") if out is not None else img



# ---------------------------------------------------------------------------- Now-Playing widget + audio-reactive waveform
def _dejavu(size, bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)


TITLE = "NEMZZZ"


def build_widget():
    """bottom-left card (drawn at 3x, downscaled -> crisp): vector Spotify mark, supplied cover, NOW PLAYING / NIGHTS, soft shade for legibility"""
    S = 3; w, h = 760, 470
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32)
    g = np.clip(1 - np.sqrt(((xx - 0.22 * w * S) / (0.60 * w * S)) ** 2 + ((yy - 0.74 * h * S) / (0.50 * h * S)) ** 2), 0, 1) ** 1.1
    shade = Image.fromarray((g * 215).astype(np.uint8)); im.paste((0, 0, 0, 255), (0, 0), shade)
    ox, oy = 48 * S, 100 * S
    d.ellipse((ox, oy, ox + 46 * S, oy + 46 * S), fill=(250, 247, 240, 255))        # Spotify mark: disc + three arcs
    for k, (rw, ww_) in enumerate(((19, 4.2), (15, 3.8), (11, 3.4))):
        cx, cy = ox + 23 * S, oy + (13 + k * 7.6) * S + rw * S * 0.55
        d.arc((cx - rw * S, cy - rw * S * 0.55, cx + rw * S, cy + rw * S * 0.55 + 2 * S), 200, 340, fill=(20, 18, 16, 255), width=int(ww_ * S))
    d.text((ox + 58 * S, oy + 23 * S), "Spotify", font=_dejavu(34 * S), fill=(250, 247, 240, 255), anchor="lm")
    cov = Image.open(PREP / "cover.png").resize((150 * S, 150 * S), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2 * S, percent=60, threshold=2))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (ox + 3 * S, oy + 68 * S + 5 * S, ox + 153 * S, oy + 218 * S + 5 * S)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * S)))
    im.paste(cov, (ox, oy + 68 * S))
    d = ImageDraw.Draw(im); tx = ox + 178 * S
    d.text((tx, oy + 112 * S), "NOW PLAYING", font=_dejavu(30 * S), fill=(250, 247, 240, 255), anchor="lm")
    f2 = G.Fonts(ROOT).get("playfair", 34 * S); wd = [f2.getlength(c) for c in TITLE]; x = tx
    for c, cw in zip(TITLE, wd): d.text((x, oy + 168 * S), c, font=f2, fill=(250, 247, 240, 255), anchor="lm"); x += cw + 3 * S
    return im.resize((w, h), Image.LANCZOS)


def wave_bars():
    """per-frame bar heights from the real spectrum of the song (32 log bands), fast attack / slow decay"""
    from scipy.io import wavfile
    sr, a = wavfile.read(str(ROOT / "input/music/song2.wav")); a = a.astype(np.float32); a = a.mean(1) if a.ndim > 1 else a
    if np.abs(a).max() > 2: a /= 32768.0
    n = int(TOTAL * FPS); edges = np.logspace(math.log10(70), math.log10(9000), 33); win = np.hanning(4096); out = np.zeros((n, 32), np.float32)
    fr = np.fft.rfftfreq(4096, 1 / sr)
    for f in range(n):
        c = int((0.592 + f / FPS) * sr); seg = a[max(0, c - 2048): c + 2048]
        if len(seg) < 4096: seg = np.pad(seg, (0, 4096 - len(seg)))
        m = np.abs(np.fft.rfft(seg * win)); out[f] = [m[(fr >= edges[k]) & (fr < edges[k + 1])].mean() if ((fr >= edges[k]) & (fr < edges[k + 1])).any() else 0 for k in range(32)]
    out = np.log1p(out * 40); out /= np.percentile(out, 97); out = np.clip(out, 0, 1)
    for f in range(1, n): out[f] = np.maximum(out[f], out[f - 1] * 0.80)
    return out


def draw_widget(img, t, wid, bars):
    a = min(1.0, max(0.0, (t - 0.35) / 0.5)); 
    if a <= 0: return img
    out = img.convert("RGBA"); wv = wid
    if a < 1: wv = wid.copy(); wv.putalpha(wid.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(wv, (0, 1450))
    wb = Image.new("RGBA", (460, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(wb); b = bars[min(len(bars) - 1, int(t * FPS))]
    for k in range(32):
        hh = 7 + 74 * float(b[k]) ** 0.9; x = 8 + k * 14; d.rounded_rectangle((x, 100 - hh, x + 7, 100), radius=3, fill=(250, 247, 240, int(235 * a)))
    out.alpha_composite(wb, (310, 118)); return out.convert("RGB")


def rapper_el(P, dur):
    """the supplied rapper photo as a tilted cream-framed card on paper; at the end it zooms THROUGH the frame into the next (Olise) photo"""
    im = Image.open(UP / "57ae697e-image.jpg").convert("RGB").resize((560, 560), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
    fr = Image.new("RGBA", (592, 592), (246, 243, 236, 255)); fr.paste(im, (16, 16)); card = G.with_shadow(fr, -3, blur=24, off=16)
    def draw(t, c):
        if t < 0.22: e = G.ease_back(t / 0.22, 1.6); sc = 0.8 + 0.2 * e; al = G.clamp01(t / 0.08)
        elif t < 0.42: sc = 1.0 + 0.02 * (t - 0.22) / 0.2; al = 1.0
        else:
            q = G.clamp01((t - 0.42) / 0.30); sc = 1.02 + 4.2 * q * q; al = 1 - G.clamp01((q - 0.35) / 0.65)
        G.paste_c(c, card, 540, 960, alpha=al, scale=sc)
    return G.Element("rapper", 0, 0, 1080, 1920, dur, draw, lambda t: ("r", int(t * FPS)), fade_out=0.0)

# ---------------------------------------------------------------------------- audio
def make_sfx(path, cuts, ov):
    sys.path.insert(0, str(ROOT / "scripts")); import sfx
    SR = sfx.SR; buf = np.zeros(int(TOTAL * SR) + SR)
    def put(t, s, g=1.0):
        i = int(max(t, 0) * SR); buf[i:i + len(s)] += s[:len(buf) - i] * g
    b = BEAT
    put(16 * b, sfx.thump(), 1.0); put(16 * b - 0.06, sfx.whoosh(0.3), 0.8)
    for k in (30, 31, 32, 34): put(k * b, sfx.thump(0.22), 0.45)
    put(30 * b - 0.06, sfx.whoosh(0.3), 0.8)
    put(21 * b, sfx.tick(), 1.0); put(37 * b, sfx.tick(), 1.0)
    fs = 44 * b; put(fs - 0.05, sfx.whoosh(0.45), 0.9)
    for k in range(6): put(fs + k * 0.6 * b, sfx.tick(), 1.0)
    put(fs + 5 * 0.6 * b, sfx.thump(0.4), 0.9)
    for t in (0.0,): put(t, sfx.tick(), 0.8)
    m = np.max(np.abs(buf)); buf = buf / m * 0.9 if m > 0.9 else buf
    pcm = (np.stack([buf, buf], 1)[: int(TOTAL * SR)] * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------------------- main
def shot_frame(s, frames, sfps, sw, sh, t_loc, dur, punch, sx, sy):
    clip, t0, nb, sp, fx0, fx1, fy, z0, z1, tint = s[:10]
    u = smooth(t_loc / dur); z = (z0 + (z1 - z0) * u) * (1 + punch)
    bh = sh / z; bw = bh * 9 / 16
    if bw > sw: bw = sw; bh = bw * 16 / 9
    cx = (fx0 + (fx1 - fx0) * u) * sw + sx * sw / W; cy = fy * sh + sy * sh / H
    x0 = min(max(cx - bw / 2, 0), sw - bw); y0 = min(max(cy - bh / 2, 0), sh - bh)
    fr = src_frame(frames, sfps, t_loc, sp)
    im = Image.fromarray(fr).resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--preview", action="store_true"); ap.add_argument("--name", default="Olise_30s_v1")
    ap.add_argument("--only", default=""); a = ap.parse_args(); prep_assets()
    cuts = []; acc = 0.0
    for s in SHOTS: cuts.append(acc); acc += s[2] * BEAT
    assert abs(acc - TOTAL) < 0.6, acc
    shots = []; acc = 0.0   # stretch last shot so the total is exactly 30.000 s
    for i, s in enumerate(SHOTS):
        d = s[2] * BEAT if i < len(SHOTS) - 1 else TOTAL - acc
        shots.append((acc, d, s)); acc += d
    if a.preview:
        sheet = Image.new("RGB", (len(shots) // 2 * 3 * 150 + 150, 2 * 267), (0, 0, 0))
        ims = []
        for i, (t0, d, s) in enumerate(shots):
            if a.only and str(i) not in a.only.split(","): continue
            frames, sfps, sw, sh = load_shot(s); row = []
            for q in (0.02, 0.5, 0.98):
                im = shot_frame(s, frames, sfps, sw, sh, q * d, d, 0, 0, 0).resize((150, 267)); dr = ImageDraw.Draw(im)
                dr.text((4, 4), f"#{i} {s[0]}@{s[1]}", fill=(255, 255, 0)); row.append(im)
            ims.append(row)
        cols = 8; rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 3 * 150, rows * 267))
        for k, row in enumerate(ims):
            for j, im in enumerate(row): sheet.paste(im, ((k % cols) * 450 + j * 150, (k // cols) * 267))
        sheet.save(U / "preview_shots.jpg", quality=88); print("preview", sheet.size); return
    prep_stills(); wid = build_widget(); bars = wave_bars(); F = G.Fonts(ROOT); P = P_(); ov = build_overlays(F, P); ev = hit_events([t for t, _, _ in shots]); cache = {}
    sfxp = ROOT / "work/sfx30.wav"; make_sfx(sfxp, cuts, ov)
    out = ROOT / "output" / f"{a.name}.mp4"; tmp = ROOT / "work" / f"{a.name}_v.mp4"
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p", "-x264-params", "keyint=60", str(tmp)], stdin=subprocess.PIPE)
    nfr = int(round(TOTAL * FPS)); si = 0; cur = None; lut = None; prev_lut = None
    for f in range(nfr):
        t = f / FPS
        while si < len(shots) - 1 and t >= shots[si + 1][0] - 1e-6: si += 1; cur = None
        t0, d, s = shots[si]
        if cur is None:
            frames, sfps, sw, sh = load_shot(s); cur = (frames, sfps, sw, sh)
            # exposure measured on the (grade-free) crop at the middle of the shot
            m = luma(np.asarray(shot_frame(s, frames, sfps, sw, sh, d / 2, d, 0, 0, 0))); prev_lut = lut if lut is not None else None; lut_t = make_lut(m, s[9]); lut = lut_t; print(f"shot {si} {s[0]}@{s[1]} luma {m:.2f}", flush=True)
        w_ = smooth((t - t0) / 0.32); lut_use = lut if prev_lut is None else (prev_lut * (1 - w_) + lut * w_).astype(np.uint8)
        punch, flash, sx, sy = hit_state(t, ev)
        im = shot_frame(s, cur[0], cur[1], cur[2], cur[3], t - t0, d, punch, sx, sy)
        inv = len(s) > 10 and s[10] == "inv" and (t - t0) < 0.05; im = grade(im, lut_use, flash, s[9] == "bw", inv); im = apply_overlays(im, t, ov, cache); im = draw_widget(im, t, wid, bars)
        enc.stdin.write(np.asarray(im, np.uint8).tobytes())
    enc.stdin.close(); enc.wait()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-ss", "0.592", "-t", str(TOTAL), "-i", str(ROOT / "input/music/song2.wav"), "-i", str(sfxp),
                    "-filter_complex", f"[1:a]afade=t=out:st={TOTAL-1.4}:d=1.4[m];[2:a]volume=0.55[x];[m][x]amix=inputs=2:normalize=0,alimiter=limit=0.82:level=disabled[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", str(TOTAL), "-movflags", "+faststart", str(out)], check=True)
    print("done", out)


if __name__ == "__main__":
    main()
