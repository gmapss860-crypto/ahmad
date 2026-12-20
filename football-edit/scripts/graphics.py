#!/usr/bin/env python3
"""Animated typography + marks in the language of the reference edits (Anton headlines, Playfair/Allura accents,
cream / off-black / red palette, hand-drawn circle, sparkles, dictionary card, warm light leaks).
Everything is drawn with Pillow into small bbox-cropped PNG sequences (identical 'hold' frames are symlinks) and
laid over the picture by FFmpeg. Design space is 1080x1920; output scale S = H/1920."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CREAM = (237, 227, 194); INK = (20, 18, 16); RED = (222, 34, 30); WHITE = (250, 247, 240)


def ease_out(p): p = min(max(p, 0.0), 1.0); return 1 - (1 - p) ** 3
def ease_back(p, k=1.9): p = min(max(p, 0.0), 1.0); return 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2
def clamp01(x): return min(max(x, 0.0), 1.0)


class Fonts:
    def __init__(self, root):
        d = root / "assets/fonts"
        self.paths = {"anton": d / "Anton-Regular.ttf", "playfair": d / "PlayfairDisplay[wght].ttf",
                      "playfair_i": d / "PlayfairDisplay-Italic[wght].ttf", "script": d / "Allura-Regular.ttf"}
        self.cache = {}
    def get(self, name, size):
        k = (name, int(size))
        if k not in self.cache:
            f = ImageFont.truetype(str(self.paths[name]), int(size))
            if name.startswith("playfair"):
                try: f.set_variation_by_axes([600 if name == "playfair_i" else 700])
                except Exception: pass
            self.cache[k] = f
        return self.cache[k]


def text_layer(F, txt, font, size, fill, track=0.0, shadow=True, stroke=0):
    """tight RGBA image of one line of text; track = extra letter spacing in px"""
    f = F.get(font, size)
    if track:
        widths = [f.getlength(c) for c in txt]; w = int(sum(widths) + track * (len(txt) - 1))
    else: w = int(f.getlength(txt))
    asc, desc = f.getmetrics(); pad = int(size * 0.25) + stroke
    im = Image.new("RGBA", (w + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def put(dx, dy, col, st=0, sc=None):
        x = pad + dx
        if track:
            for c, cw in zip(txt, widths): d.text((x, pad + dy), c, font=f, fill=col, stroke_width=st, stroke_fill=sc); x += cw + track
        else: d.text((x, pad + dy), txt, font=f, fill=col, stroke_width=st, stroke_fill=sc)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); d_bak = d; d = ds
        put(size * 0.02, size * 0.04, (0, 0, 0, 150)); d = d_bak
        sh = sh.filter(ImageFilter.GaussianBlur(max(1, size * 0.04))); im.alpha_composite(sh)
    put(0, 0, fill + (255,), stroke, (0, 0, 0, 255) if stroke else None)
    return im


def paste_c(canvas, layer, cx, cy, alpha=1.0, scale=1.0, blur=0.0):
    if alpha <= 0.01 or scale <= 0.01: return
    if scale != 1.0: layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if blur > 0.3: layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 1: layer = layer.copy(); layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def sparkle(d, cx, cy, r, col, a=255):
    """four-point star"""
    pts = []
    for k in range(8):
        ang = k * math.pi / 4 - math.pi / 2; rr = r if k % 2 == 0 else r * 0.18
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col + (a,))


# ------------------------------------------------------------------------------------------ elements --------------
class Element:
    """w,h canvas (design px), x,y top-left in design px, dur seconds; draw(t, c) draws onto RGBA canvas c (design px)"""
    def __init__(self, name, x, y, w, h, dur, draw, key, fade_in=0.0, fade_out=0.25):
        self.name, self.x, self.y, self.w, self.h, self.dur, self.draw, self.key = name, x, y, w, h, dur, draw, key
        self.fade_in, self.fade_out = fade_in, fade_out


def lockup(F, dur, big="OLISE", sub="MICHAEL", script="nonchalant.", number=None):
    w, h = 1080, 760
    def key(t): return ("a", int(t * 60)) if t < 1.7 else "hold"
    def draw(t, c):
        # 'MICHAEL' small tracked cream, rule draws on, huge OLISE rises through blur, script overlaps bottom right
        p1 = ease_out((t - 0.00) / 0.55); p2 = ease_out((t - 0.18) / 0.75); p3 = ease_back((t - 0.75) / 0.55)
        L = text_layer(F, sub, "anton", 78, CREAM, track=34)
        paste_c(c, L, 88 + L.width / 2, 200 + (1 - p1) * 40, alpha=p1, blur=(1 - p1) * 10)
        d = ImageDraw.Draw(c); rw = int(330 * ease_out((t - 0.1) / 0.7))
        d.rectangle((92, 292, 92 + rw, 297), fill=RED + (255,))
        B = text_layer(F, big, "anton", 400, WHITE)
        paste_c(c, B, 70 + B.width / 2, 470 + (1 - p2) * 90, alpha=p2, blur=(1 - p2) * 18)
        if number:
            N = text_layer(F, number, "anton", 150, RED); paste_c(c, N, 930, 220 + (1 - p1) * 30, alpha=p1)
        if script:
            S_ = text_layer(F, script, "script", 190, CREAM, stroke=0)
            S_ = S_.rotate(7, expand=True, resample=Image.BICUBIC)
            paste_c(c, S_, 600 + (1 - p3) * 40, 600, alpha=clamp01(p3 * 1.4), scale=0.85 + 0.15 * p3)
        ds = ImageDraw.Draw(c); tw = clamp01((t - 1.0) / 0.5)
        if tw > 0: sparkle(ds, 985, 330, 34 * ease_back(tw), RED); sparkle(ds, 1018, 392, 14 * ease_back(tw - 0.0), CREAM)
    return Element("lockup", 0, 1920 - 760 - 150, w, h, dur, draw, key, fade_out=0.35)


def kinetic(F, dur, first="MICHAEL", second="OLISE", beat=0.604):
    w, h = 1080, 760
    t2 = beat * 2
    def key(t): return ("a", int(t * 60)) if t < t2 + 1.0 else "hold"
    def draw(t, c):
        p1 = ease_back(t / 0.28); a1 = clamp01(t / 0.12)
        A = text_layer(F, first, "anton", 250, WHITE, stroke=0)
        paste_c(c, A, 540, 210, alpha=a1, scale=0.55 + 0.45 * p1 if t < 0.28 else 1.0, blur=(1 - clamp01(t / 0.2)) * 12)
        tt = t - t2
        if tt > -0.001:
            p2 = ease_back(tt / 0.28); a2 = clamp01(tt / 0.1)
            B = text_layer(F, second, "anton", 360, RED)
            paste_c(c, B, 540, 470, alpha=a2, scale=(0.5 + 0.5 * p2) if tt < 0.28 else 1.0, blur=(1 - clamp01(tt / 0.2)) * 14)
            d = ImageDraw.Draw(c); u = ease_out((tt - 0.2) / 0.4)
            if u > 0:
                x0, x1 = 170, 170 + int(740 * u)
                for k in range(0, x1 - x0, 3): d.line((x0 + k, 668 + 6 * math.sin(k / 55.0), x0 + k + 3, 668 + 6 * math.sin((k + 3) / 55.0)), fill=CREAM + (255,), width=7)
            s = clamp01((tt - 0.3) / 0.35)
            if s > 0:
                sparkle(d, 90, 330, 38 * ease_back(s), CREAM); sparkle(d, 985, 290, 26 * ease_back(s), CREAM); sparkle(d, 960, 640, 18 * ease_back(s), RED)
    return Element("kinetic", 0, 560, w, h, dur, draw, key, fade_out=0.22)


def circled(F, dur, text="17"):
    w, h = 1080, 720
    def key(t): return ("a", int(t * 60)) if t < 1.2 else "hold"
    rnd = random.Random(4)
    wob = [rnd.uniform(-1, 1) for _ in range(40)]
    def draw(t, c):
        S = 2; big = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        p = ease_back(t / 0.3, 2.2); a = clamp01(t / 0.1)
        N = text_layer(F, text, "anton", 480 * S, RED)
        paste_c(big, N, w * S / 2, h * S / 2 + 10 * S, alpha=a, scale=(0.6 + 0.4 * p) if t < 0.3 else 1.0)
        d = ImageDraw.Draw(big); u = clamp01((t - 0.25) / 0.6); u = u * u * (3 - 2 * u)
        if u > 0:
            cx, cy, rx, ry = w * S / 2, h * S / 2, 400 * S, 300 * S
            a0 = -math.pi * 0.62; n = int(150 * u) + 1; pts = []
            for k in range(n):
                th = a0 + (2 * math.pi + 0.5) * k / 149.0
                r = 1 + 0.03 * wob[int(k / 4) % 40] + 0.05 * (k / 149.0)
                pts.append((cx + rx * r * math.cos(th), cy + ry * r * math.sin(th)))
            if len(pts) > 1: d.line(pts, fill=CREAM + (255,), width=12 * S, joint="curve")
        c.alpha_composite(big.resize((w, h), Image.LANCZOS))
        s = clamp01((t - 0.7) / 0.4)
        if s > 0: sparkle(ImageDraw.Draw(c), 960, 130, 32 * ease_back(s), CREAM)
    return Element("circled", 0, 600, w, h, dur, draw, key, fade_out=0.25)


def dictionary(F, dur, word="nonchalant", ph="non · sha · lant", pos="adjective", meaning="calm, unbothered, effortlessly at ease.", sign="Olise, 17"):
    w, h = 1080, 1100
    cps = 34.0
    def key(t): return ("a", int(t * 60)) if t < 2.6 else "hold"
    def draw(t, c):
        p = ease_out(t / 0.5)
        W_ = text_layer(F, word, "playfair_i", 150, INK, shadow=False)
        reveal = int(W_.width * p)
        if reveal > 2: c.alpha_composite(W_.crop((0, 0, reveal, W_.height)), (int(540 - W_.width / 2), 120))
        d = ImageDraw.Draw(c)
        ru = ease_out((t - 0.35) / 0.5)
        if ru > 0: d.rectangle((540 - 300, 420, 540 - 300 + int(600 * ru), 427), fill=RED + (255,))
        pr = clamp01((t - 0.6) / 0.4)
        if pr > 0:
            P_ = text_layer(F, f"{ph}   ·   {pos}", "playfair", 44, (70, 62, 54), shadow=False); paste_c(c, P_, 540, 505, alpha=pr)
        n = int(max(0.0, t - 1.0) * cps); line = meaning[:n]
        if line:
            words = line; wrapped = []; cur = ""
            for token in words.split(" "):
                tst = (cur + " " + token).strip()
                if F.get("playfair", 60).getlength(tst) > 800 and cur: wrapped.append(cur); cur = token
                else: cur = tst
            wrapped.append(cur)
            full = []; cur = ""
            for token in meaning.split(" "):
                tst = (cur + " " + token).strip()
                if F.get("playfair", 60).getlength(tst) > 800 and cur: full.append(cur); cur = token
                else: cur = tst
            full.append(cur)
            shown = 0
            for i, ln in enumerate(full):
                part = ln[:max(0, n - shown)]; shown += len(ln) + 1
                if part:
                    L = text_layer(F, part, "playfair", 60, INK, shadow=False); c.alpha_composite(L, (int(540 - F.get("playfair", 60).getlength(ln) / 2 - L.width * 0 - 15), 600 + i * 92))
        sg = clamp01((t - 2.0) / 0.5)
        if sg > 0:
            S_ = text_layer(F, sign, "script", 120, RED, shadow=False); paste_c(c, S_, 540, 940, alpha=sg)
            sparkle(d, 840, 940, 22 * ease_back(sg), RED)
    return Element("dictionary", 0, 300, w, h, dur, draw, key, fade_in=0.0, fade_out=0.0)


# ------------------------------------------------------------------------------------------ assets --------------
def paper(W, H, S):
    """off-white paper with grain, thin inked frame"""
    rng = np.random.default_rng(3)
    base = np.zeros((H, W, 3), np.float32); base[:] = CREAM
    n = rng.normal(0, 5.0, (H // 2 + 1, W // 2 + 1, 1)).astype(np.float32)
    n = np.kron(n, np.ones((2, 2, 1), np.float32))[:H, :W]
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    base = base * (1 - 0.10 * np.clip(r - 0.5, 0, 1.2)[..., None]) + n
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im); m = int(54 * S)
    d.rectangle((m, m, W - m, H - m), outline=INK + (255,), width=max(2, int(3 * S)))
    d.rectangle((m + 14 * S, m + 14 * S, W - m - 14 * S, H - m - 14 * S), outline=INK + (110,), width=max(1, int(1.5 * S)))
    sparkle(d, W / 2, m + 60 * S, 26 * S, RED); sparkle(d, W / 2, H - m - 60 * S, 26 * S, RED)
    return im


def leak(W, H):
    """warm light-leak: soft orange blob, width 1.6*W"""
    w, h = int(W * 1.8), H
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    g = np.exp(-(((xx - w / 2) / (w * 0.22)) ** 2 + ((yy - h * 0.38) / (h * 0.42)) ** 2))
    a = (g * 0.75 * 255).astype(np.uint8)
    rgb = np.zeros((h, w, 3), np.uint8); rgb[..., 0] = 255; rgb[..., 1] = (120 + 70 * g).astype(np.uint8); rgb[..., 2] = (40 + 40 * g).astype(np.uint8)
    return Image.fromarray(np.dstack([rgb, a]), "RGBA")


# ------------------------------------------------------------------------------------------ build ----------------
def build(P, cfg, sl, W, H, fps, beat):
    """returns (extra ffmpeg inputs, filter chains, final label) overlaying every graphic of sl['graphics'] on [0:v]"""
    F = Fonts(P.root); S = H / 1920.0
    root = P.work / "gfx" / f"H{H}"; root.mkdir(parents=True, exist_ok=True)
    inputs, chains, last, n_in = [], [], "[0:v]", 1
    for gi, g in enumerate(sl.get("graphics", [])):
        t0 = g["f0"] / fps; dur = (g["f1"] - g["f0"]) / fps; typ = g["type"]
        if typ == "leak":
            png = root / "leak.png"
            if not png.exists(): leak(W, H).save(png)
            inputs += ["-loop", "1", "-framerate", fps, "-t", dur + 0.1, "-i", png]
            lw = int(W * 1.8)
            chains.append(f"[{n_in}:v]format=rgba,fade=t=in:st=0:d={dur*0.35:.3f}:alpha=1,fade=t=out:st={dur*0.5:.3f}:d={dur*0.5:.3f}:alpha=1,setpts=PTS-STARTPTS+{t0:.4f}/TB[g{gi}]")
            chains.append(f"{last}[g{gi}]overlay=x='{-0.9*W:.1f}+({1.1*W:.1f})*clip((t-{t0:.4f})/{dur:.4f},0,1)':y=0:enable='between(t,{t0:.4f},{t0+dur:.4f})':eof_action=pass[o{gi}]")
            last = f"[o{gi}]"; n_in += 1; continue
        if typ == "paper":
            png = root / "paper.png"
            if not png.exists(): paper(W, H, S).save(png)
            inputs += ["-loop", "1", "-framerate", fps, "-t", dur + 0.1, "-i", png]
            chains.append(f"[{n_in}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={dur-0.2:.3f}:d=0.2:alpha=1,setpts=PTS-STARTPTS+{t0:.4f}/TB[g{gi}]")
            chains.append(f"{last}[g{gi}]overlay=0:0:enable='between(t,{t0:.4f},{t0+dur:.4f})':eof_action=pass[o{gi}]")
            last = f"[o{gi}]"; n_in += 1; continue
        el = {"lockup": lambda: lockup(F, dur, **g.get("args", {})), "kinetic": lambda: kinetic(F, dur, beat=beat, **g.get("args", {})),
              "circled": lambda: circled(F, dur, **g.get("args", {})), "dictionary": lambda: dictionary(F, dur, **g.get("args", {}))}[typ]()
        d = root / f"{gi:02d}_{typ}_{g['f0']}"; d.mkdir(exist_ok=True)
        nfr = int(math.ceil(dur * fps)) + 1; cache = {}; made = {}
        ow, oh = int(el.w * S), int(el.h * S)
        for fi in range(nfr):
            p = d / f"{fi:05d}.png"
            if p.exists() or p.is_symlink(): p.unlink()
            k = el.key(fi / fps)
            if k in made: os.symlink(made[k], p); continue
            c = Image.new("RGBA", (el.w, el.h), (0, 0, 0, 0)); el.draw(fi / fps, c)
            if S != 1: c = c.resize((ow, oh), Image.LANCZOS)
            c.save(p, compress_level=1); made[k] = str(p)
        inputs += ["-framerate", fps, "-i", d / "%05d.png"]
        fin = f",fade=t=in:st=0:d={el.fade_in:.3f}:alpha=1" if el.fade_in else ""
        fout = f",fade=t=out:st={max(dur-el.fade_out,0):.3f}:d={el.fade_out:.3f}:alpha=1" if el.fade_out else ""
        chains.append(f"[{n_in}:v]format=rgba{fin}{fout},setpts=PTS-STARTPTS+{t0:.4f}/TB[g{gi}]")
        chains.append(f"{last}[g{gi}]overlay=x={int(el.x * S)}:y={int(el.y * S)}:enable='between(t,{t0:.4f},{t0+dur:.4f})':eof_action=pass[o{gi}]")
        last = f"[o{gi}]"; n_in += 1
    return inputs, chains, last, n_in
