#!/usr/bin/env python3
"""Animated typography + marks in the language of the reference edits (Anton headlines, Playfair/Allura accents,
cream / off-black / red palette, hand-drawn circle, sparkles, dictionary card, warm light leaks).
Everything is drawn with Pillow into small bbox-cropped PNG sequences (identical 'hold' frames are symlinks) and
laid over the picture by FFmpeg. Design space is 1080x1920; output scale S = H/1920."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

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


def text_layer(F, txt, font, size, fill, track=0.0, shadow=True, stroke=0, glow=True):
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
    if shadow and fill != INK and glow:   # cinematic bloom behind bright type (reference look)
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0)); gl.paste(fill + (255,), (0, 0), im.getchannel("A").point(lambda v: 255 if v > 200 else 0))
        gl = gl.filter(ImageFilter.GaussianBlur(max(2, size * 0.07))); gl.putalpha(gl.getchannel("A").point(lambda v: int(v * 0.75)))
        out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.alpha_composite(gl); out.alpha_composite(im); im = out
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
    def key(t): return ("a", int(t * 120)) if t < 1.7 else "hold"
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
    def key(t): return ("a", int(t * 120)) if t < t2 + 1.0 else "hold"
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
    def key(t): return ("a", int(t * 120)) if t < 1.2 else "hold"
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
    def key(t): return ("a", int(t * 120)) if t < 2.6 else "hold"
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
                if part and n < len(meaning) + 12 and int(t * 2.5) % 2 == 0 and shown > n: part += '|'
                if part:
                    L = text_layer(F, part, "playfair", 60, INK, shadow=False); c.alpha_composite(L, (int(540 - F.get("playfair", 60).getlength(ln) / 2 - L.width * 0 - 15), 600 + i * 92))
        sg = clamp01((t - 2.0) / 0.5)
        if sg > 0:
            S_ = text_layer(F, sign, "script", 120, RED, shadow=False); paste_c(c, S_, 540, 940, alpha=sg)
            sparkle(d, 840, 940, 22 * ease_back(sg), RED)
    return Element("dictionary", 0, 300, w, h, dur, draw, key, fade_in=0.0, fade_out=0.0)



# ------------------------------------------------------------------------------------------ stills / photo stacks ---
STILLS = {   # key: (clip, time s, crop (x,y,w,h) as fractions: removes scoreboards / creator names)
    "A": ("v1", 29.0, (0.06, 0.10, 0.94, 0.86)), "B": ("v1", 3.0, (0.0, 0.15, 1.0, 0.72)),
    "C": ("v4", 25.8, (0.0, 0.0, 1.0, 0.84)), "D": ("v4", 23.5, (0.12, 0.0, 0.76, 0.76))}


def get_still(P, key):
    import subprocess
    clip, t, (x, y, w, h), *rest = STILLS[key]; out = P.work / "stills" / f"{key}.png"; out.parent.mkdir(exist_ok=True)
    src = P.root / ("work/clips" if rest else "input/footage") / f"{clip}.mp4"
    if not out.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1",
                        "-vf", f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y}", str(out)], check=True)
    return Image.open(out).convert("RGB")


def framed(P, key, width, border=14, tape=False):
    im = get_still(P, key); r = width / im.width; im = im.resize((width, int(im.height * r)), Image.LANCZOS)
    fr = Image.new("RGBA", (im.width + 2 * border, im.height + 2 * border), (246, 243, 236, 255)); fr.paste(im, (border, border))
    if tape:
        tp = Image.new("RGBA", (150, 44), (240, 220, 120, 215)); tp = tp.rotate(-4, expand=True)
        fr2 = Image.new("RGBA", (fr.width, fr.height + 30), (0, 0, 0, 0)); fr2.alpha_composite(fr, (0, 22)); fr2.alpha_composite(tp, (fr.width // 2 - 75, 0)); fr = fr2
    return fr


def with_shadow(layer, rot, blur=22, off=16):
    layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
    pad = blur * 3; im = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (pad + 4, pad + off), layer.getchannel("A"))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); im.alpha_composite(layer, (pad, pad)); return im


def photostack(P, F, dur, beat):
    """video_1 / video_10 pattern: slanted photos with soft shadow land one after another on top of the clip, slight zoom"""
    items = [("A", 215, 330, 360, -5, 0.0), ("B", 880, 560, 340, 6, 1.0 * beat), ("C", 235, 790, 340, -3, 2.0 * beat)]
    imgs = [with_shadow(framed(P, k, w), rot) for k, cx, cy, w, rot, ti in items]
    last = max(i[5] for i in items) + 0.6
    def key(t): return ("a", int(t * 120)) if t < last + 0.3 else "hold"
    def draw(t, c):
        for img, (k, cx, cy, w, rot, ti) in zip(imgs, items):
            p = (t - ti) / 0.38
            if p < 0: continue
            e = ease_back(p, 1.5); a = clamp01(p * 2.2); z = 1 + 0.035 * clamp01((t - ti) / 1.8)
            sc = (1.28 - 0.28 * e) * z if p < 1 else z
            off = (1 - ease_out(p)) * 220 * (1 if rot > 0 else -1)
            paste_c(c, img, cx + off, cy - (1 - ease_out(p)) * 60, alpha=a, scale=sc, blur=(1 - clamp01(p)) * 6)
    return Element("photostack", 0, 0, 1080, 1920, dur, draw, key, fade_out=0.3)


def profile(P, F, dur, beat):
    """video_8 pattern: editorial card, still taped on, yellow marker highlight sweeping over the key words"""
    w, h = 1080, 1500
    img = with_shadow(framed(P, "D", 600, tape=True), -3, blur=16, off=12)
    def key(t): return ("a", int(t * 120)) if t < 2.2 else "hold"
    def draw(t, c):
        p = ease_back(t / 0.45, 1.3)
        paste_c(c, img, 540, 430 + (1 - ease_out(t / 0.45)) * 120, alpha=clamp01(t / 0.2), scale=0.85 + 0.15 * p)
        t1 = clamp01((t - 0.35) / 0.4)
        H1 = text_layer(F, "MICHAEL OLISE", "anton", 120, INK, track=6, shadow=False); c.alpha_composite(H1.crop((0, 0, max(1, int(H1.width * ease_out(t1))), H1.height)), (int(540 - H1.width / 2), 800))
        t2 = clamp01((t - 0.7) / 0.35)
        if t2 > 0:
            line = text_layer(F, "FC Bayern München  ·  #17", "playfair", 52, INK, shadow=False)
            lx = int(540 - line.width / 2); ly = 990
            mk = Image.new("RGBA", c.size, (0, 0, 0, 0)); md = ImageDraw.Draw(mk)
            x0 = lx + int(line.width * 0.74); x1 = lx + line.width - 10
            if t > 1.15: md.rounded_rectangle((x0, ly + 30, x0 + int((x1 - x0) * ease_out((t - 1.15) / 0.3)), ly + 86), 6, fill=(255, 226, 40, 205))
            c.alpha_composite(mk); c.alpha_composite(line.crop((0, 0, max(1, int(line.width * t2)), line.height)), (lx, ly))
        t3 = ease_back((t - 1.4) / 0.4)
        if t3 > 0: paste_c(c, text_layer(F, "nonchalant.", "script", 130, RED, shadow=False).rotate(4, expand=True, resample=Image.BICUBIC), 540, 1190, alpha=clamp01(t3), scale=0.8 + 0.2 * t3)
    return Element("profile", 0, 210, w, h, dur, draw, key, fade_out=0.0)


def frameline(P, F, dur, beat):
    """video_5 pattern: a framed still in the middle of a line of type"""
    w, h = 1080, 460
    ph = with_shadow(framed(P, "C", 210, border=10), 5, blur=14, off=10)
    A = text_layer(F, "OLISE", "anton", 150, WHITE); B = text_layer(F, "17", "anton", 150, RED)
    gap = 18; tot = A.width + ph.width + B.width + 2 * gap; x0 = (w - tot) / 2
    def key(t): return ("a", int(t * 120)) if t < 1.0 else "hold"
    def draw(t, c):
        pa = ease_back(t / 0.3); pb = ease_back((t - 0.18) / 0.3); pc = ease_back((t - 0.36) / 0.3)
        y = h / 2
        paste_c(c, A, x0 + A.width / 2, y + (1 - clamp01(pa)) * 60, alpha=clamp01(t / 0.12), scale=0.7 + 0.3 * pa)
        paste_c(c, ph, x0 + A.width + gap + ph.width / 2, y, alpha=clamp01((t - 0.18) / 0.12), scale=0.5 + 0.5 * pb)
        paste_c(c, B, x0 + A.width + ph.width + 2 * gap + B.width / 2, y + (1 - clamp01(pc)) * 60, alpha=clamp01((t - 0.36) / 0.12), scale=0.7 + 0.3 * pc)
    return Element("frameline", 0, 760, w, h, dur, draw, key, fade_out=0.2)


def sticker(P, F, dur, beat):
    """video_5 pattern: small icon sticker top-left (white die-cut border, football), pops in with a wobble"""
    w = h = 330
    def ball():
        S = 4; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = cy = w * S / 2; R = 112 * S
        d.ellipse((cx - R - 26 * S, cy - R - 26 * S, cx + R + 26 * S, cy + R + 26 * S), fill=(255, 255, 255, 255))
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(245, 245, 245, 255), outline=INK + (255,), width=5 * S)
        pent = [(cx + 46 * S * math.cos(math.radians(a - 90)), cy + 46 * S * math.sin(math.radians(a - 90))) for a in range(0, 360, 72)]
        d.polygon(pent, fill=INK + (255,))
        for a in range(0, 360, 72):
            ex, ey = cx + 92 * S * math.cos(math.radians(a - 90)), cy + 92 * S * math.sin(math.radians(a - 90))
            px, py = cx + 46 * S * math.cos(math.radians(a - 90)), cy + 46 * S * math.sin(math.radians(a - 90))
            d.line((px, py, ex, ey), fill=INK + (255,), width=5 * S)
            d.ellipse((ex - 22 * S, ey - 22 * S, ex + 22 * S, ey + 22 * S), fill=INK + (255,))
        sparkle(d, cx + 128 * S, cy - 118 * S, 30 * S, RED)
        return im.resize((w, h), Image.LANCZOS)
    b = ball()
    def key(t): return ("a", int(t * 120)) if t < 0.8 else "hold"
    def draw(t, c):
        p = ease_back(t / 0.35, 2.4); rot = -14 + 10 * math.sin(clamp01(t / 0.8) * 5) * (1 - clamp01(t / 0.8))
        im = b.rotate(rot, resample=Image.BICUBIC); paste_c(c, with_shadow(im, 0, blur=8, off=6), w / 2, h / 2, alpha=clamp01(t / 0.1), scale=0.3 + 0.7 * p)
    return Element("sticker", 70, 190, w + 60, h + 60, dur, lambda t, c: draw(t, c), key, fade_out=0.2)


def faster(el, sp):
    d0, k0 = el.draw, el.key
    el.draw = lambda t, c: d0(t * sp, c); el.key = lambda t: k0(t * sp); return el



# ------------------------------------------------------------------------------------------ v2 hook / card / grid ---
STILLS.update({"H1": ("v1", 10.4, (0.0, 0.04, 1.0, 0.76)), "H2": ("v1", 50.65, (0.0, 0.04, 1.0, 0.76)), "H3": ("v1", 20.9, (0.0, 0.04, 1.0, 0.76))})
GRID = [("v1", 9.3), ("v1", 14.6), ("v1", 19.4), ("v1", 22.5), ("v1", 26.1), ("v1", 31.3), ("v1", 34.0), ("v1", 45.1), ("v1", 47.5)]


def hook_title(F, dur, sub="MICHAEL", big="OLISE"):
    """short poster lockup for the hook: tracked first name, red rule draws on, giant surname rises through blur"""
    w, h = 1080, 460
    def key(t): return ("a", int(t * 120)) if t < 1.4 else "hold"
    def draw(t, c):
        p1 = ease_out(t / 0.45); p2 = ease_out((t - 0.12) / 0.6)
        L = text_layer(F, sub, "anton", 70, CREAM, track=30)
        paste_c(c, L, 540, 70 + (1 - p1) * 30, alpha=p1, blur=(1 - p1) * 8)
        d = ImageDraw.Draw(c); rw = int(240 * ease_out((t - 0.1) / 0.6)); d.rectangle((540 - rw // 2, 142, 540 + rw // 2, 147), fill=RED + (255,))
        B = text_layer(F, big, "anton", 330, WHITE)
        paste_c(c, B, 540, 300 + (1 - p2) * 70, alpha=p2, blur=(1 - p2) * 14)
    return Element("hook", 0, 830, w, h, dur, draw, key, fade_out=0.2)


def hook_stack(P, F, dur, beat, fast=False):
    """video_6 / video_10 pattern, kept low on the screen so the face stays free: slanted photos drop in on beats 1-2-3, soft shadow, slow zoom"""
    sp = 0.5 if fast else 1.0; pop = 0.08 if fast else 0.3
    items = [("H1", 280, 1390, 420, -3, 0.0), ("H2", 800, 1450, 400, 3, sp * beat), ("H3", 520, 1570, 380, -2, 2 * sp * beat)]
    imgs = [with_shadow(framed(P, k, w), rot) for k, cx, cy, w, rot, ti in items]
    last = max(i[5] for i in items) + 0.5
    def key(t): return ("a", int(t * 120)) if t < last + 0.5 else "hold"
    def draw(t, c):
        for img, (k, cx, cy, w, rot, ti) in zip(imgs, items):
            p = (t - ti) / pop
            if p < 0: continue
            e = ease_back(p, 1.6); z = 1 + 0.04 * clamp01((t - ti) / 1.6)
            paste_c(c, img, cx, cy - (1 - ease_out(p)) * 170, alpha=clamp01(p * 2.5), scale=(1.12 - 0.12 * e) * z if p < 1 else z)
    return Element("hook_stack", 0, 0, 1080, 1920, dur, draw, key, fade_out=0.18)


def card_flash(F, dur, word="nonchalant", sub="adjective  ·  calm, unbothered"):
    """video_4 pattern: a slightly tilted editorial card pops over the dimmed clip, the word types in with a cursor"""
    w, h = 1080, 900
    cw, ch = 880, 540
    base = Image.new("RGBA", (cw, ch), CREAM + (255,)); bd = ImageDraw.Draw(base)
    bd.rectangle((18, 18, cw - 18, ch - 18), outline=INK + (255,), width=3); bd.rectangle((30, 30, cw - 30, ch - 30), outline=INK + (110,), width=1)
    sparkle(bd, cw / 2, 60, 18, RED)
    full_w = F.get("playfair_i", 150).getlength(word)
    def key(t): return ("a", int(t * 120)) if t < 0.75 else "hold"
    def draw(t, c):
        card = base.copy(); d = ImageDraw.Draw(card)
        n = min(len(word), int(max(0.0, t - 0.08) * 55)); typing = n < len(word)
        txt = word[:n] + ("|" if typing or int(t * 5) % 2 == 0 else "")
        if txt:
            T_ = text_layer(F, txt, "playfair_i", 150, INK, shadow=False)
            card.alpha_composite(T_, (int(cw / 2 - full_w / 2 - 38), 150))
        u = ease_out((t - 0.32) / 0.25)
        if u > 0: d.rectangle((cw // 2 - 280, 345, cw // 2 - 280 + int(560 * u), 351), fill=RED + (255,))
        sa = clamp01((t - 0.42) / 0.2)
        if sa > 0: paste_c(card, text_layer(F, sub, "playfair", 38, (70, 62, 54), shadow=False), cw / 2, 420, alpha=sa)
        pop = ease_back(t / 0.16, 1.7)
        paste_c(c, with_shadow(card, -3.5, blur=22, off=16), w / 2, h / 2, alpha=clamp01(t / 0.06), scale=0.86 + 0.14 * pop if t < 0.16 else 1.0)
    return Element("card", 0, 510, w, h, dur, draw, key, fade_out=0.1)


def scoreboard(P, F, dur, beat, t=26.5, tag=0):
    """real scoreboard crop from the source footage slides in top-left (match context), soft shadow, eased"""
    import subprocess
    out = P.work / "stills" / f"sb{tag}.png"; out.parent.mkdir(exist_ok=True)
    if not out.exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(P.root / "work/clips/v1.mp4"), "-frames:v", "1",
                        "-vf", "crop=iw*0.21:ih*0.115:iw*0.005:ih*0.012,scale=iw*3:-1:flags=lanczos", str(out)], check=True)
    im = Image.open(out).convert("RGBA"); r = 460 / im.width; im = im.resize((460, int(im.height * r)), Image.LANCZOS)
    chip = with_shadow(im, 0, blur=14, off=8); w, h = 620, 300
    def key(tt): return ("a", int(tt * 120)) if tt < 0.4 else "hold"
    def draw(tt, c):
        p = ease_out(tt / 0.3); paste_c(c, chip, 60 + chip.width / 2 - (1 - p) * 520, 150, alpha=clamp01(tt / 0.1))
    return Element("scoreboard", 0, 0, w, h, dur, draw, key, fade_out=0.15)


STILLS.update({"F_back": ("v1", 3.5, (0.17, 0.0, 0.66, 1.0), 1), "F_arena": ("v1", 2.12, (0.0, 0.1, 1.0, 0.8), 1), "F_flag": ("v1", 2.37, (0.0, 0.0, 1.0, 1.0), 1),
               "F_ball": ("v1", 2.45, (0.12, 0.0, 0.76, 1.0), 1), "F_slide": ("v1", 2.55, (0.0, 0.1, 1.0, 0.85), 1)})


def finale(P, F, dur, beat):
    """closing collage: free slanted frames with cream border + soft shadow pop in on the beats (staggered), the whole canvas pulls back
    125% -> 100% with per-layer parallax; the big #17 anchor lands last"""
    items = [("F_arena", 300, 440, 470, -4, 0.8), ("F_flag", 800, 380, 400, 3, 0.9), ("F_slide", 270, 1390, 450, -3, 1.0),
             ("F_ball", 830, 1290, 360, 2.5, 1.0), ("H2", 560, 1650, 400, 1.5, 0.9), ("F_back", 540, 900, 520, -1.5, 1.25)]
    imgs = [with_shadow(framed(P, k, w, border=12), rot, blur=26, off=18) for k, cx, cy, w, rot, dp in items]
    step = 0.5 * beat
    def key(t): return ("a", int(t * 120))
    def draw(t, c):
        zc = 1 + 0.25 * (1 - ease_out(t / dur))
        for n, (img, (k, cx, cy, w, rot, dp)) in enumerate(zip(imgs, items)):
            ti = n * step; p = (t - ti) / 0.10
            if p < 0: continue
            e = ease_out(p); zl = 1 + (zc - 1) * dp
            sc = zl * (1.18 - 0.18 * e) if n == len(items) - 1 else zl * (1.12 - 0.12 * e)
            paste_c(c, img, 540 + (cx - 540) * zl, 960 + (cy - 960) * zl, alpha=clamp01(p * 3), scale=sc)
    return Element("finale", 0, 0, 1080, 1920, dur, draw, key, fade_out=0.06)


def collage(P, F, dur, beat):
    """video_3 pattern: 4 slanted free frames with soft shadow, each drifting at its own speed (parallax) - not a tile wall"""
    items = [("A", 300, 560, 470, -4, 1.0, (18, -10)), ("D", 800, 760, 440, 3, 0.9, (-22, 8)), ("C", 330, 1150, 520, 2, 1.1, (14, 14)), ("B", 780, 1400, 470, -3, 1.0, (-16, -12))]
    imgs = [with_shadow(framed(P, k, w), rot) for k, cx, cy, w, rot, z, v in items]
    def key(t): return ("a", int(t * 120))
    def draw(t, c):
        for n, (img, (k, cx, cy, w, rot, z, v)) in enumerate(zip(imgs, items)):
            ti = n * 0.5 * beat; p = (t - ti) / 0.09
            if p < 0: continue
            e = ease_out(p); dt = t - ti
            paste_c(c, img, cx + v[0] * dt * 3, cy + v[1] * dt * 3, alpha=clamp01(p * 3), scale=(1.12 - 0.12 * e + 0.03 * dt) * z)
    return Element("collage", 0, 0, 1080, 1920, dur, draw, key, fade_out=0.12)


def news(P, F, dur, beat):
    """editorial newspaper flash: newsprint card, halftone B/W still of the player, factual caption only"""
    cw, ch = 860, 1100; paper_c = (232, 224, 205)
    base = Image.new("RGBA", (cw, ch), paper_c + (255,)); d_ = ImageDraw.Draw(base)
    d_.rectangle((24, 24, cw - 24, ch - 24), outline=INK + (255,), width=3); d_.line((24, 120, cw - 24, 120), fill=INK + (255,), width=2)
    cap = text_layer(F, "FC BAYERN MÜNCHEN  ·  NR. 17", "playfair", 34, INK, track=3, shadow=False); base.alpha_composite(cap, (cw // 2 - cap.width // 2, 52))
    im = get_still(P, "A").convert("L"); im = ImageEnhance.Contrast(im).enhance(1.35)
    r = (cw - 90) / im.width; im = im.resize((cw - 90, int(im.height * r)), Image.LANCZOS)
    base.paste(Image.merge("RGB", (im, im, im)), (45, 150))
    hl = text_layer(F, "OLISE", "playfair", 190, INK, shadow=False); base.alpha_composite(hl, (cw // 2 - hl.width // 2, 150 + im.height + 20))
    card = with_shadow(base, -2.0, blur=20, off=14); w, h = 1080, 1500
    def key(t): return ("a", int(t * 120)) if t < 0.3 else "hold"
    def draw(t, c):
        p = ease_out(t / 0.22); paste_c(c, card, 540, 750 + (1 - p) * 90, alpha=clamp01(t / 0.08), scale=0.92 + 0.08 * p)
    return Element("news", 0, 210, w, h, dur, draw, key, fade_out=0.12)


def grid(P, F, dur, beat):
    """video_4 pattern: freeze frame zooms out into a 3x3 wall of moments, then holds for a beat"""
    import subprocess
    cw, chh, gap = 352, 626, 12; K = 3
    cells = []
    for n, (clip, t) in enumerate(GRID):
        out = P.work / "stills" / f"grid{n}.png"; out.parent.mkdir(exist_ok=True)
        if not out.exists():
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(P.root / "input/footage" / f"{clip}.mp4"), "-frames:v", "1",
                            "-vf", f"crop=iw*1.0:ih*0.80:0:ih*0.03,crop=ih*9/16*1.0:ih,scale={cw*K}:{chh*K}", str(out)], check=True)
        cells.append(Image.open(out).convert("RGB"))
    def key(t): return ("a", int(t * 120))   # always animated: staggered pop-in, then a slow push while it holds
    def draw(t, c):
        z = 1 + 2.0 * (1 - ease_out(t / 0.5)); c.paste((12, 10, 9, 255), (0, 0, c.width, c.height))
        push = 1 + 0.05 * clamp01((t - 0.5) / max(dur - 0.5, 0.1))
        order = [4, 1, 7, 3, 5, 0, 2, 6, 8]
        for rank, n in enumerate(order):
            im = cells[n]; p_ = ease_back((t - 0.04 * rank) / 0.22, 1.5)
            if p_ <= 0: continue
            r, q = divmod(n, 3); cx = 540 + (q - 1) * (cw + gap) * z * push; cy = 960 + (r - 1) * (chh + gap) * z * push
            sw, sh = int(cw * z * push * (0.8 + 0.2 * p_)), int(chh * z * push * (0.8 + 0.2 * p_))
            if cx + sw / 2 < 0 or cx - sw / 2 > 1080 or cy + sh / 2 < 0 or cy - sh / 2 > 1920: continue
            sh_img = Image.new("RGBA", (sw + 40, sh + 40), (0, 0, 0, 0)); sh_img.paste((0, 0, 0, 150), (20, 26, sw + 20, sh + 26)); sh_img = sh_img.filter(ImageFilter.GaussianBlur(10))
            c.alpha_composite(sh_img, (int(cx - sw / 2 - 20), int(cy - sh / 2 - 20)))
            c.paste(im.resize((max(2, sw), max(2, sh)), Image.LANCZOS), (int(cx - sw / 2), int(cy - sh / 2)))
    return Element("grid", 0, 0, 1080, 1920, dur, draw, key, fade_out=0.05)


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
        if typ == "wipe":   # video_7: white split-wipe, two panels slide apart on the cut
            a_ = t0; pre = 0.04; opn = 0.22
            for side, nm in ((0, "L"), (1, "R")):
                inputs += ["-f", "lavfi", "-i", f"color=c=white:s={W//2}x{H}:r={fps}:d={opn+pre+0.2}"]
                sgn = -1 if side == 0 else 1; base = 0 if side == 0 else W // 2
                chains.append(f"[{n_in}:v]format=rgba,setpts=PTS-STARTPTS+{a_-pre:.4f}/TB[g{gi}{nm}]")
                chains.append(f"{last}[g{gi}{nm}]overlay=x='{base}+{sgn}*{W//2}*pow(clip((t-{a_:.4f})/{opn},0,1),2)':y=0:enable='between(t,{a_-pre:.4f},{a_+opn:.4f})':eof_action=pass[o{gi}{nm}]")
                last = f"[o{gi}{nm}]"; n_in += 1
            continue
        if typ == "dim":   # darken the clip under a card
            inputs += ["-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={fps}:d={dur+0.1}"]
            al = g.get("args", {}).get("alpha", 0.5)
            chains.append(f"[{n_in}:v]format=rgba,colorchannelmixer=aa={al},fade=t=in:st=0:d=0.06:alpha=1,fade=t=out:st={max(dur-0.08,0):.3f}:d=0.08:alpha=1,setpts=PTS-STARTPTS+{t0:.4f}/TB[g{gi}]")
            chains.append(f"{last}[g{gi}]overlay=0:0:enable='between(t,{t0:.4f},{t0+dur:.4f})':eof_action=pass[o{gi}]")
            last = f"[o{gi}]"; n_in += 1; continue
        if typ == "paper":
            png = root / "paper.png"
            if not png.exists(): paper(W, H, S).save(png)
            inputs += ["-loop", "1", "-framerate", fps, "-t", dur + 0.1, "-i", png]
            chains.append(f"[{n_in}:v]format=rgba,fade=t=in:st=0:d=0.18:alpha=1,fade=t=out:st={dur-0.2:.3f}:d=0.2:alpha=1,setpts=PTS-STARTPTS+{t0:.4f}/TB[g{gi}]")
            chains.append(f"{last}[g{gi}]overlay=0:0:enable='between(t,{t0:.4f},{t0+dur:.4f})':eof_action=pass[o{gi}]")
            last = f"[o{gi}]"; n_in += 1; continue
        el = {"hook": lambda: hook_title(F, dur, **g.get("args", {})), "hook_stack": lambda: hook_stack(P, F, dur, beat, **g.get("args", {})), "collage": lambda: collage(P, F, dur, beat), "finale": lambda: finale(P, F, dur, beat), "card": lambda: card_flash(F, dur, **g.get("args", {})),
              "grid": lambda: grid(P, F, dur, beat), "news": lambda: news(P, F, dur, beat), "scoreboard": lambda: scoreboard(P, F, dur, beat, **g.get("args", {})), "lockup": lambda: lockup(F, dur, **g.get("args", {})), "kinetic": lambda: kinetic(F, dur, beat=beat, **g.get("args", {})),
              "circled": lambda: faster(circled(F, dur, **g.get("args", {})), 1.6), "photostack": lambda: photostack(P, F, dur, beat), "profile": lambda: faster(profile(P, F, dur, beat), 1.6),
              "frameline": lambda: frameline(P, F, dur, beat), "sticker": lambda: sticker(P, F, dur, beat), "dictionary": lambda: faster(dictionary(F, dur, **g.get("args", {})), 1.6)}[typ]()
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
