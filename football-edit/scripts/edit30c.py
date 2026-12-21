#!/usr/bin/env python3
"""v6: match-first 30.0 s edit in the rhythm of reference 2 (long Olise highlight): only sharp sources (Palace-Man United clips c5/c6/c7, 1080p c1/c4,
1080p photos, c10 only for the Bayern action that exists nowhere else). Opener = 2-3 polaroids, then straight to action; contrast hits (BW / invert),
one real scoreboard chip, drop at the hard beat 9.62 s, short 'nonchalant' + Now-Playing accents (no permanent overlay), animated 6-frame finale.
python3 scripts/edit30c.py --name Olise_30s_v6"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import edit30 as E
from edit30 import *

WM = E.WM; U4 = BEAT / 4; DROP = 16 * BEAT; FIN = 44 * BEAT
# (units of 1/16 note, clip, src start, src speed, fx0, fx1, fy, z0, z1, tint, flag)
L = [
    (8, "c1", 0.90, 1.0, .52, .52, .50, 1.00, 1.08, "cool", ""),
    (4, "c5", 14.00, 1.0, .50, .50, WM, 1.14, 1.24, "warm", ""),
    (4, "c10", 46.40, .78, .62, .62, .50, 1.00, 1.10, "warm", ""),
    (4, "c4", 0.30, 1.0, .40, .38, .50, 1.00, 1.06, "warm", ""),
    (2, "c10", 33.05, .7, .52, .50, .45, 1.45, 1.55, "bw", ""),
    (2, "c6", 4.60, .8, .56, .57, WM, 1.14, 1.24, "warm", ""),
    (8, "c5", 15.00, 1.0, .58, .60, WM, 1.14, 1.24, "warm", ""),
    (1, "c10", 88.30, 1.0, .55, .55, .55, 1.00, 1.05, "warm", "inv"),
    (6, "c1", 0.20, 1.0, .48, .48, .50, 1.00, 1.06, "cool", ""),                  # scoreboard chip
    (4, "c7", 17.20, 1.0, .52, .52, WM, 1.14, 1.24, "warm", ""),
    (8, "c6", 2.60, 1.0, .55, .55, WM, 1.14, 1.22, "warm", ""),
    (4, "c10", 44.30, 1.0, .72, .60, .62, 1.20, 1.30, "warm", ""),
    (4, "c10", 18.90, 1.0, .54, .54, .55, 1.00, 1.10, "warm", ""),
    (5, "c5", 11.20, 1.0, .50, .50, WM, 1.14, 1.24, "warm", ""),
    (12, "c10", 20.10, .95, .56, .62, .50, 1.05, 1.15, "warm", ""),               # drop: back "OLISE 17" + circled 17
    (4, "c7", 18.80, 1.0, .55, .55, WM, 1.14, 1.24, "warm", ""),
    (4, "c10", 77.10, .8, .46, .46, .50, 1.00, 1.10, "warm", ""),
    (2, "c4", 0.80, 1.0, .38, .36, .50, 1.05, 1.12, "warm", ""),
    (2, "c10", 56.25, .6, .39, .41, .50, 1.00, 1.10, "warm", ""),
    (8, "c7", 21.20, 1.0, .42, .40, WM, 1.14, 1.24, "warm", ""),
    (4, "c3", 2.30, 1.0, .50, .50, .50, 1.00, 1.08, "cool", ""),                   # calm look -> Now-Playing accent
    (4, "c5", 24.80, 1.0, .55, .55, WM, 1.14, 1.22, "warm", ""),
    (8, "c10", 88.30, .66, .55, .55, .55, 1.00, 1.10, "warm", ""),
    (4, "c6", 3.70, 1.0, .54, .56, WM, 1.14, 1.24, "warm", ""),
    (4, "c8", 1.50, 1.0, .50, .50, .50, 1.05, 1.12, "warm", ""),
    (2, "c10", 33.05, .7, .52, .50, .45, 1.45, 1.55, "bw", ""),
    (2, "c6", 4.60, .8, .56, .57, WM, 1.14, 1.24, "warm", "inv"),
    (4, "c10", 44.60, 1.0, .50, .45, .62, 1.20, 1.30, "bw", ""),
    (4, "c1", 1.20, 1.0, .52, .52, .50, 1.00, 1.08, "cool", ""),
    (4, "c5", 31.30, 1.0, .55, .55, WM, 1.14, 1.22, "warm", ""),
    (8, "S4", 0, 1.0, .58, .58, .45, 1.00, 1.12, "warm", ""),
    (4, "TROPHY", 0, 1.0, .5, .5, .40, 1.00, 1.10, "warm", ""),
    (4, "S5", 0, 1.0, .52, .52, .45, 1.00, 1.10, "warm", ""),                       # nonchalant card
    (4, "c10", 82.85, .67, .50, .50, .50, 1.00, 1.10, "cool", ""),
    (4, "c8", 0.30, 1.0, .50, .50, .50, 1.00, 1.08, "warm", ""),
    (8, "S3", 0, 1.0, .64, .64, .50, 1.00, 1.10, "warm", ""),
    (4, "c10", 33.20, .7, .52, .50, .45, 1.45, 1.55, "warm", ""),
    (4, "c1", 1.30, .9, .52, .52, .50, 1.00, 1.08, "cool", ""),
]
assert sum(x[0] for x in L) == 176, sum(x[0] for x in L)
ST = []; SH = []; acc = 0
for u, clip, t0, sp, fx0, fx1, fy, z0, z1, tint, flag in L:
    ST.append(acc * U4); SH.append((clip, t0, u / 4, sp, fx0, fx1, fy, z0, z1, tint, flag)); acc += u
ST.append(FIN); SH.append(("c6", 4.00, (TOTAL - FIN) / BEAT, .6, .54, .57, WM, 1.14, 1.30, "warm", ""))
E.SHOTS = SH
IDX = {"scoreboard": 8, "drop": 14, "calm": 20, "nonchalant": 32}
assert abs(ST[IDX["drop"]] - DROP) < 0.01, ST[IDX["drop"]]


def scoreboard_el(dur):
    """a real broadcast score bug cropped from the supplied 1080p clip (no invented numbers)"""
    f = E.CLIP["c1"][0]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "0.3", "-i", str(E.U / f), "-frames:v", "1", "-vf", "crop=iw*0.185:ih*0.125:iw*0.795:ih*0.02", str(ROOT / "work/stills/bug.png")], check=True)
    bug = Image.open(ROOT / "work/stills/bug.png").convert("RGB"); w = 600; bug = bug.resize((w, int(bug.height * w / bug.width)), Image.LANCZOS)
    card = Image.new("RGBA", (bug.width + 30, bug.height + 30), (14, 14, 16, 255)); card.paste(bug, (15, 15)); card = G.with_shadow(card, -2, blur=18, off=12)
    def draw(t, c):
        p = G.ease_back(t / 0.18, 1.6); G.paste_c(c, card, 540, 300 + (1 - G.ease_out(t / 0.2)) * -80, alpha=G.clamp01(t / 0.06), scale=(0.8 + 0.2 * p) if t < 0.18 else 1.0)
    return G.Element("bug", 0, 0, 1080, 1920, dur, draw, lambda t: ("b", int(t * FPS)), fade_out=0.10)


def prep():
    d = ROOT / "work/stills"
    Image.open(d / "F_back.png").save(d / "H1.png"); Image.open(d / "F_ball.png").save(d / "H3.png")      # polaroid photos of the opener (H2 = turn look)


def build_overlays(F, P):
    b = BEAT; ov = []
    def el(e, t0, dur): ov.append(dict(t0=t0, dur=dur, el=e, kind="el"))
    prep()
    el(G.hook_stack(P, F, 1.2, b, fast=True), 0.0, 1.2); el(G.hook_title(F, 0.9), 0.12, 0.9)
    sb = ST[IDX["scoreboard"]]; el(scoreboard_el(0.9), sb, 0.9)
    ov.append(dict(t0=DROP - 0.05, dur=1.0, kind="leak")); el(G.faster(G.circled(F, 1.5), 1.6), DROP, 1.5)
    nc = ST[IDX["nonchalant"]]; ov.append(dict(t0=nc, dur=1.0, kind="dim", a=0.45)); el(G.card_flash(F, 1.0), nc, 1.0)
    ov.append(dict(t0=FIN - 0.05, dur=1.0, kind="leak"))
    ov.append(dict(t0=FIN, dur=TOTAL - FIN, kind="dim", a=0.55)); el(E.finale_el(P, F, TOTAL - FIN, 0.6 * b), FIN, TOTAL - FIN)
    return ov


WIN = (ST[IDX["calm"]], ST[IDX["calm"]] + 0.9)
def draw_widget(img, t, wid, bars):
    """Now-Playing card only as a short accent on the calm moment (no permanent overlay)"""
    a = min((t - WIN[0]) / 0.12, (WIN[1] - t) / 0.15, 1.0)
    if a <= 0: return img
    out = img.convert("RGBA"); wv = wid.copy(); wv.putalpha(wid.getchannel("A").point(lambda v: int(v * a)))
    out.alpha_composite(wv, (0, 1450))
    wb = Image.new("RGBA", (460, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(wb); bb = bars[min(len(bars) - 1, int(t * FPS))]
    for k in range(32):
        hh = 7 + 74 * float(bb[k]) ** 0.9; x = 8 + k * 14; d.rounded_rectangle((x, 100 - hh, x + 7, 100), radius=3, fill=(250, 247, 240, int(235 * a)))
    out.alpha_composite(wb, (310, 118)); return out.convert("RGB")


def make_sfx(path, cuts, ov):
    sys.path.insert(0, str(ROOT / "scripts")); import sfx
    SR = sfx.SR; buf = np.zeros(int(TOTAL * SR) + SR)
    def put(t, s_, g=1.0):
        i = int(max(t, 0) * SR); buf[i:i + len(s_)] += s_[:len(buf) - i] * g
    for k in range(3): put(k * 0.5 * BEAT, sfx.tick(), 1.0)                      # polaroid shutters
    put(DROP, sfx.thump(), 1.0); put(DROP - 0.06, sfx.whoosh(0.3), 0.8)
    put(ST[IDX["scoreboard"]], sfx.tick(), 1.0); put(ST[IDX["nonchalant"]], sfx.tick(), 1.0)
    for i, s_ in enumerate(SH):
        if s_[10] == "inv": put(ST[i], sfx.thump(0.2), 0.45)
    put(ST[IDX["calm"]], sfx.tick(), 0.8)
    put(FIN - 0.05, sfx.whoosh(0.45), 0.9)
    for k in range(6): put(FIN + k * 0.6 * BEAT, sfx.tick(), 1.0)
    put(FIN + 5 * 0.6 * BEAT, sfx.thump(0.4), 0.9)
    m = np.max(np.abs(buf)); buf = buf / m * 0.9 if m > 0.9 else buf
    pcm = (np.stack([buf, buf], 1)[: int(TOTAL * SR)] * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


E.build_overlays = build_overlays; E.make_sfx = make_sfx; E.draw_widget = draw_widget
if __name__ == "__main__":
    if "--table" in sys.argv:
        for k, s_ in enumerate(SH): print(k, f"{ST[k]:.2f}", s_[0], s_[1], s_[9], s_[10])
        sys.exit()
    E.main()
