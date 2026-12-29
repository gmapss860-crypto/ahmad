#!/usr/bin/env python3
"""Reference/transition analysis -> work/shots_<name>.json
Per video, at native fps: hard cuts, shot list (with a safety trim around transitions), and per cut the
transition type (hard / flash / dip / blur-whip / crossfade) so the render vocabulary can be matched to it."""
import subprocess, sys
import numpy as np
from common import *
W, H = 96, 72


def frames(path, fps):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (W * H)
    return a[: n * W * H].reshape(n, H, W).astype(np.float32)


def sharp(f): return float(np.abs(np.diff(f, axis=1)).mean() + np.abs(np.diff(f, axis=0)).mean())


def analyse(path, fps):
    fr = frames(path, fps); n = len(fr)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); lum = fr.mean(axis=(1, 2)); sh = np.array([sharp(f) for f in fr])
    med = np.median(d); thr = max(14.0, med * 6)
    cuts = []
    for i in np.where(d > thr)[0]:
        if not cuts or i - cuts[-1] > 2: cuts.append(int(i) + 1)
        elif d[i] > d[cuts[-1] - 1]: cuts[-1] = int(i) + 1
    shots, trans = [], []
    b = [0] + cuts + [n]
    for k, (a_, e_) in enumerate(zip(b[:-1], b[1:])):
        shots.append([a_, e_])
    for c in cuts:
        w = slice(max(c - 4, 0), min(c + 4, n))
        l = lum[w]; s = sh[w]; base = np.median(lum)
        if l.max() > 215 and l.max() - np.median(lum[max(c-8,0):c+8]) > 40: t = "flash"
        elif l.min() < 25 and np.median(lum[max(c-8,0):c+8]) - l.min() > 25: t = "dip_black"
        elif s.min() < 0.55 * np.median(sh): t = "blur_whip"
        elif np.sum(d[max(c - 5, 0):c + 5] > med * 3) >= 4 and d[c - 1] < thr * 1.6: t = "crossfade/anim"
        else: t = "hard"
        trans.append({"frame": c, "t": round(c / fps, 3), "type": t})
    return fr, d, lum, shots, trans


def fine_shots(path, fps=30):
    """Colour-histogram cut detection: also catches soft cuts / crossfades that the pixel-diff detector misses."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={fps},scale=64:48,format=rgb24", "-f", "rawvideo", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8); n = len(a) // (64 * 48 * 3); fr = a[: n * 64 * 48 * 3].reshape(n, 48 * 64, 3)
    hist = np.stack([np.concatenate([np.histogram(f[:, c], bins=12, range=(0, 256))[0] for c in range(3)]) for f in fr]).astype(np.float32)
    hist /= hist.sum(axis=1, keepdims=True)
    dist = np.abs(np.diff(hist, axis=0)).sum(axis=1)
    thr = max(0.28, float(np.median(dist)) * 6)
    cuts = []
    for i in np.where(dist > thr)[0]:
        if not cuts or i + 1 - cuts[-1] > 3: cuts.append(int(i) + 1)
        elif dist[i] > dist[cuts[-1] - 1]: cuts[-1] = int(i) + 1
    b = [0] + cuts + [n]
    return [[x, y] for x, y in zip(b[:-1], b[1:]) if y - x >= 2]


def main():
    ap = base_parser(__doc__); ap.add_argument("--fps", type=int, default=30); a = ap.parse_args(); P = Project(a.project)
    for f in P.files("footage", VIDEO_EXT):
        fr, d, lum, shots, trans = analyse(f, a.fps)
        types = {}
        for t in trans: types[t["type"]] = types.get(t["type"], 0) + 1
        L = np.array([(e - s) / a.fps for s, e in shots])
        print(f"{f.name}: {len(fr)/a.fps:.1f}s  shots={len(shots)}  mean={L.mean():.2f}s median={np.median(L):.2f}s min={L.min():.2f} max={L.max():.2f}  transitions={types}")
        fine = fine_shots(f, a.fps); print(f"   fine detector: {len(fine)} shots (vs {len(shots)})")
        P.save(f"shots_{f.stem}.json", {"fps": a.fps, "shots": shots, "fine": fine, "transitions": trans, "lum": [round(float(x), 1) for x in lum]})


if __name__ == "__main__":
    main()
