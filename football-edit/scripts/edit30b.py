#!/usr/bin/env python3
"""Fase 2: 30.0 s edit whose shot rhythm comes from work/ref/blueprint.json (video 4 = main template, scaled to 30 s) filled with the user's own Olise
clips/photos; contrast hits (BW / invert / flash) from video 1. Reuses the renderer in edit30.py.   python3 scripts/edit30b.py --name Olise_30s_v4"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import edit30 as E
from edit30 import *

E.CLIP["r3"] = ("../ref/r3.mp4", 1024, 576, 24); E.CLIP["r4"] = ("../ref/r4.mp4", 720, 576, 30)
WM = E.WM; U4 = BEAT / 4
bp = json.load(open(ROOT / "work/ref/blueprint.json"))["video4_lifestyle_mix"]["shots"][:27]       # outro (shot 27) excluded
DROP = 16 * BEAT; FIN = 44 * BEAT                                                                    # hard beat 9.62 s ; finale lands on beat 44

# blueprint index -> content (clip, src start, src speed, fx0, fx1, fy, z0, z1, tint, flag)
C = {
    0: ("c10", 46.40, .78, .62, .62, .50, 1.00, 1.10, "warm", ""),     # shush close-up (hook)
    1: None,                                                           # collage A (video 4 shot 1) over dimmed c1
    2: ("r4", 1.54, .3, .50, .50, .50, 1.00, 1.00, "warm", ""),      # tiger micro-insert (video 4 shot 2)
    3: ("c6", 0.90, 1.0, .54, .57, WM, 1.14, 1.30, "warm", ""),        # long anchor shot
    4: ("c4", 0.30, 1.0, .40, .38, .50, 1.00, 1.05, "bw", ""),         # BW tik
    5: ("c10", 88.30, 1.0, .55, .55, .55, 1.00, 1.05, "warm", "inv"),  # invert tik
    6: ("c10", 82.85, .67, .50, .50, .50, 1.00, 1.10, "cool", ""),     # calm portrait
    7: ("r3", 15.20, 1.0, .50, .50, .50, 1.00, 1.08, "cool", ""),      # eye (mood)
    8: ("c10", 20.10, .60, .56, .62, .50, 1.05, 1.15, "warm", ""),     # back "OLISE 17" slow-mo on the drop + circled 17
    9: ("r3", 9.50, 1.0, .50, .50, .50, 1.00, 1.10, "cool", ""),      # space
    10: ("c10", 44.30, 1.0, .72, .60, .62, 1.20, 1.30, "warm", ""),    # ball touches
    11: ("c10", 77.10, .8, .46, .46, .50, 1.00, 1.10, "warm", ""),     # head turn
    12: ("r3", 8.00, 1.0, .50, .50, .50, 1.00, 1.10, "cool", ""),     # water
    13: ("FIT_BOOT", 0, 1.0, .5, .5, .5, 1.00, 1.06, "warm", ""),
    14: ("c4", 0.10, .70, .40, .37, .50, 1.00, 1.10, "warm", ""),      # slow pointing
    15: ("TROPHY", 0, 1.0, .5, .5, .40, 1.00, 1.10, "warm", ""),
    16: None,                                                          # collage B over dimmed c3
    17: ("c10", 18.90, 1.0, .54, .54, .55, 1.00, 1.10, "warm", ""),
    18: ("c10", 44.60, 1.0, .50, .45, .62, 1.20, 1.30, "bw", ""),
    19: ("S5", 0, 1.0, .52, .52, .45, 1.00, 1.10, "warm", ""),         # nonchalant card
    20: ("c6", 4.60, .8, .56, .57, WM, 1.14, 1.24, "warm", "inv"),
    21: ("c10", 33.05, .7, .52, .50, .45, 1.45, 1.55, "bw", ""),
    22: ("c7", 22.00, 1.0, .45, .45, WM, 1.12, 1.20, "warm", ""),
    23: ("c1", 1.20, 1.0, .52, .52, .50, 1.00, 1.08, "cool", ""),
    24: ("c4", 0.80, 1.0, .38, .36, .50, 1.05, 1.12, "warm", ""),
    25: ("c10", 56.25, .6, .39, .41, .50, 1.00, 1.10, "warm", ""),
    26: ("c6", 4.60, .8, .56, .57, WM, 1.14, 1.24, "warm", ""),
}
COLLAGE_BG = {1: ("c1", 0.40, 1.0, .52, .52, .50, 1.00, 1.08, "cool", ""), 16: ("c3", 2.30, 1.0, .50, .50, .50, 1.00, 1.08, "cool", "")}


def timeline():
    d = [s["dur"] for s in bp]; cum = np.concatenate([[0], np.cumsum(d)])
    f1 = DROP / cum[8]; f2 = (FIN - DROP) / (cum[27] - cum[8])
    starts = [cum[k] * f1 if k < 8 else DROP + (cum[k] - cum[8]) * f2 for k in range(27)] + [FIN]
    starts = [round(s_ / U4) * U4 for s_ in starts]; starts[0] = 0.0; starts[8] = DROP; starts[27] = FIN
    for k in range(1, 28): starts[k] = max(starts[k], starts[k - 1] + U4)
    return starts


def plan():
    st = timeline(); shots = []
    for k in range(27):
        dur = st[k + 1] - st[k]
        c = C[k] or COLLAGE_BG[k]
        clip, t0, sp, fx0, fx1, fy, z0, z1, tint, flag = c
        if clip in ("FIT_BOOT", "TROPHY", "S5"): pass
        shots.append((clip, t0, dur / BEAT, sp, fx0, fx1, fy, z0, z1, tint, flag))
    shots.append(("c6", 4.00, (TOTAL - FIN) / BEAT, .6, .54, .57, WM, 1.14, 1.30, "warm", ""))      # finale background
    return st, shots


ST, SH = plan()
E.SHOTS = SH


def collage_el(P, F, dur, beat, keys, items):
    imgs = [G.with_shadow(G.framed(P, k, w), rot) for k, (_, cx, cy, w, rot, z, v) in zip(keys, items)]
    def draw(t, c):
        for n, (img, (k, cx, cy, w, rot, z, v)) in enumerate(zip(imgs, items)):
            ti = n * 0.5 * beat * 0.6; p = (t - ti) / 0.09
            if p < 0: continue
            e = G.ease_out(p); dt = t - ti; zo = 1 + 0.10 * (1 - G.ease_out(t / dur))
            G.paste_c(c, img, 540 + (cx - 540 + v[0] * dt * 3) * zo, 960 + (cy - 960 + v[1] * dt * 3) * zo, alpha=G.clamp01(p * 3), scale=(1.12 - 0.12 * e + 0.03 * dt) * z * zo)
    return G.Element("collage", 0, 0, 1080, 1920, dur, draw, lambda t: ("a", int(t * FPS)), fade_out=0.10)


def prep_collage_stills():
    d = ROOT / "work/stills"
    for k, src in (("K1", "TROPHY"),):
        im = Image.open(E.STILL[src]).convert("RGB"); im.crop((60, 40, 1110, 1340)).save(d / "K1.png")
    Image.open(E.STILL["S3"]).convert("RGB").crop((820, 0, 1684, 1080)).save(d / "K2.png")
    Image.open(E.STILL["S1"]).convert("RGB").crop((100, 0, 1100, 1080)).save(d / "K3.png")
    Image.open(E.STILL["S2"]).convert("RGB").save(d / "K4.png")
    for k in ("K1", "K2", "K3", "K4"): G.STILLS[k] = ("v1", 0, (0, 0, 1, 1))


def build_overlays(F, P):
    b = BEAT; ov = []
    def el(e, t0, dur): ov.append(dict(t0=t0, dur=dur, el=e, kind="el"))
    prep_collage_stills()
    el(G.hook_title(F, 0.9), 0.12, 0.9)
    c1 = (ST[1], ST[2] - ST[1]); c2 = (ST[16], ST[17] - ST[16])
    ov.append(dict(t0=c1[0], dur=c1[1], kind="dim", a=0.55)); el(G.collage(P, F, c1[1], b), c1[0], c1[1])                 # video 4 collage 1: A/D/C/B frames
    cit = [("K1", 300, 560, 470, -4, 1.0, (18, -10)), ("K2", 800, 760, 440, 3, 0.9, (-22, 8)), ("K3", 330, 1150, 520, 2, 1.1, (14, 14)), ("K4", 780, 1400, 470, -3, 1.0, (-16, -12))]
    ov.append(dict(t0=c2[0], dur=c2[1], kind="dim", a=0.55)); el(collage_el(P, F, c2[1], b, [i[0] for i in cit], cit), c2[0], c2[1])
    ov.append(dict(t0=DROP - 0.05, dur=1.0, kind="leak"))
    el(G.faster(G.circled(F, 1.5), 1.6), DROP, 1.5)
    t19 = ST[19]; ov.append(dict(t0=t19, dur=1.3, kind="dim", a=0.5)); el(G.card_flash(F, 1.3), t19, 1.3)
    ov.append(dict(t0=ST[14] - 0.05, dur=1.0, kind="leak"))
    ov.append(dict(t0=FIN - 0.05, dur=1.0, kind="leak"))
    ov.append(dict(t0=FIN, dur=TOTAL - FIN, kind="dim", a=0.55)); el(E.finale_el(P, F, TOTAL - FIN, 0.6 * b), FIN, TOTAL - FIN)
    return ov


def make_sfx(path, cuts, ov):
    sys.path.insert(0, str(ROOT / "scripts")); import sfx
    SR = sfx.SR; buf = np.zeros(int(TOTAL * SR) + SR)
    def put(t, s_, g=1.0):
        i = int(max(t, 0) * SR); buf[i:i + len(s_)] += s_[:len(buf) - i] * g
    put(DROP, sfx.thump(), 1.0); put(DROP - 0.06, sfx.whoosh(0.3), 0.8)
    for k in (1, 16): put(ST[k], sfx.tick(), 1.0); put(ST[k] + 0.3, sfx.tick(), 0.8)
    for k in (5, 20): put(ST[k], sfx.thump(0.2), 0.45)                    # invert tiks: dry sub only
    put(ST[3] - 0.05, sfx.whoosh(0.3), 0.7); put(ST[14] - 0.06, sfx.whoosh(0.3), 0.7); put(ST[19], sfx.tick(), 1.0); put(ST[15], sfx.tick(), 0.7)
    put(FIN - 0.05, sfx.whoosh(0.45), 0.9)
    for k in range(6): put(FIN + k * 0.6 * BEAT, sfx.tick(), 1.0)
    put(FIN + 5 * 0.6 * BEAT, sfx.thump(0.4), 0.9); put(0.0, sfx.tick(), 0.8)
    m = np.max(np.abs(buf)); buf = buf / m * 0.9 if m > 0.9 else buf
    pcm = (np.stack([buf, buf], 1)[: int(TOTAL * SR)] * 32767).astype("<i2")
    with wave.open(str(path), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


E.build_overlays = build_overlays; E.make_sfx = make_sfx

if __name__ == "__main__":
    if "--table" in sys.argv:
        for k in range(28): print(k, f"{ST[k]:.2f}", f"{(ST[k+1]-ST[k]) if k < 27 else TOTAL-ST[k]:.2f}", SH[k][0], SH[k][1], SH[k][9], SH[k][10])
        sys.exit()
    E.main()
