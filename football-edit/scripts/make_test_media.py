#!/usr/bin/env python3
"""Builds a SYNTHETIC test project (click-track with known beat times + generated test footage)
to prove the pipeline. Never touches real input."""
import wave, numpy as np, subprocess, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
root = Path(sys.argv[1]); BPM = 128.0; SR = 44100; T = 60 / BPM
for d in ["music", "footage", "photos", "cutouts"]: (root / "input" / d).mkdir(parents=True, exist_ok=True)
(root / "config").mkdir(exist_ok=True)
bars = 16; n = int(SR * (bars * 4 * T + 1.0)); y = np.zeros(n); rng = np.random.default_rng(1)
def add(t, sig, g=1.0):
    i = int(t * SR); y[i:i + len(sig)] += g * sig[:max(0, n - i)][:len(sig)]
tk = np.arange(int(.18 * SR)) / SR
kick = np.sin(2 * np.pi * (50 * tk + 90 * (1 - np.exp(-tk * 30)) / 30)) * np.exp(-tk * 18)
snare = rng.standard_normal(len(tk)) * np.exp(-tk * 25) * .6 + np.sin(2 * np.pi * 190 * tk) * np.exp(-tk * 30) * .3
hat = rng.standard_normal(int(.04 * SR)) * np.exp(-np.arange(int(.04 * SR)) / SR * 120) * .25
truth = {"kicks": [], "snares": []}
for b in range(bars):
    for k in range(4):
        t = (b * 4 + k) * T
        drop = b >= 8 and b < 14; brk = b >= 14
        if b < 4:  # soft intro: hats + quiet kick
            add(t, kick, .25 if k == 0 else 0)
        elif b < 8:  # build: rising snare roll
            add(t, kick, .5); 
            if k % 2 == 1: add(t, snare, .3 + .1 * (b - 4)); truth["snares"].append(t)
            if k == 0 and b >= 6:
                for j in range(1, 4): add(t + j * T / 4, snare, .25 + .1 * (b - 4))
            if k == 0: truth["kicks"].append(t)
        elif drop:
            add(t, kick, 1.0); truth["kicks"].append(t)
            if k % 2 == 1: add(t, snare, .9); truth["snares"].append(t)
            add(t, np.sin(2 * np.pi * 55 * tk * 1.0) * np.exp(-tk * 6) * .7)
        elif brk:
            if k == 0: add(t, kick, .3)
        for h in range(2): add(t + h * T / 2, hat, .8 if b >= 4 else .4)
y = np.tanh(y * 1.2) * 0.9
with wave.open(str(root / "input/music/test_track.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
json.dump({"bpm": BPM, "truth": truth}, open(root / "truth.json", "w"))
srcs = ["testsrc2=size=1280x720:rate=30", "mandelbrot=size=1280x720:rate=30", "life=size=1280x720:rate=30:mold=10:ratio=0.1:death_color=#C83232:life_color=#00ff00,scale=1280:720",
        "gradients=size=1280x720:rate=30:speed=0.03"]
for i, s in enumerate(srcs):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", s, "-t", "14", "-pix_fmt", "yuv420p", str(root / f"input/footage/clip{i+1}.mp4")], check=True)
for i in range(3):
    im = Image.new("RGB", (1200, 1600), (30 + 60 * i, 40, 90 - 20 * i)); d = ImageDraw.Draw(im)
    for k in range(40): x0,y0=int(rng.integers(0,1000)),int(rng.integers(0,1400)); d.ellipse([x0,y0,x0+int(rng.integers(100,200)),y0+int(rng.integers(100,200))], outline=(255, 200 - 40 * i, 60), width=6)
    d.rectangle([300, 300, 900, 1300], fill=(200, 200, 200)); im.save(root / f"input/photos/photo{i+1}.jpg")
cut = Image.new("RGBA", (1200, 1600), (0, 0, 0, 0)); d = ImageDraw.Draw(cut)
d.ellipse([400, 500, 800, 900], fill=(255, 220, 190, 255)); d.rounded_rectangle([300, 880, 900, 1600], 80, fill=(200, 30, 30, 255))
cut.save(root / "input/cutouts/photo1.png")
