#!/usr/bin/env python3
"""STEP 3 - footage analysis -> work/inventory.json
Per clip: resolution/fps/duration, hard scene cuts, motion curve and best 'action' moments.
Photos: size + whether a transparent cutout (input/cutouts/<same name>.png) exists."""
import subprocess
import numpy as np
from common import *
W, H, R = 96, 54, 10  # analysis size / fps


def motion(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={R},scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    fr = np.frombuffer(r.stdout, np.uint8); n = len(fr) // (W * H)
    fr = fr[: n * W * H].reshape(n, W, H * 0 + H, 1) if False else fr[: n * W * H].reshape(n, H, W).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)) if n > 1 else np.zeros(1)
    return d


def main():
    ap = base_parser(__doc__); a = ap.parse_args(); P = Project(a.project)
    inv = {"clips": [], "photos": []}
    for f in P.files("footage", VIDEO_EXT):
        info = ffprobe(f); v = next(s for s in info["streams"] if s["codec_type"] == "video")
        num, den = map(int, v["r_frame_rate"].split("/")); fps = num / max(den, 1)
        rot = 0
        for sd in v.get("side_data_list", []) or []: rot = int(sd.get("rotation", rot))
        w, h = int(v["width"]), int(v["height"])
        if abs(rot) in (90, 270): w, h = h, w
        dur = float(info["format"]["duration"]); d = motion(f)
        thr = max(25.0, d.mean() + 4 * d.std()) if len(d) > 5 else 99
        cuts = [0.0] + [round((i + 1) / R, 2) for i in np.where(d > thr)[0]] + [round(dur, 2)]
        scenes = [[a_, b_] for a_, b_ in zip(cuts[:-1], cuts[1:]) if b_ - a_ >= 0.4]
        sm = np.convolve(d, np.ones(5) / 5, "same") if len(d) >= 5 else d
        best = [round((i + 1) / R, 2) for i in np.argsort(-sm)[:12]]
        inv["clips"].append({"file": str(f), "name": f.stem, "w": w, "h": h, "fps": round(fps, 3), "dur": round(dur, 3),
                             "scenes": scenes, "motion": [round(float(x), 2) for x in d], "motion_rate": R,
                             "best_moments": best, "mean_motion": round(float(d.mean()), 2) if len(d) else 0})
        print(f"{f.name}: {w}x{h} {fps:.0f}fps {dur:.1f}s  scenes={len(scenes)}  motion={d.mean():.1f}")
    for f in P.files("photos", IMAGE_EXT):
        from PIL import Image
        im = Image.open(f); cut = P.input / "cutouts" / (f.stem + ".png")
        inv["photos"].append({"file": str(f), "name": f.stem, "w": im.width, "h": im.height, "cutout": str(cut) if cut.exists() else None})
        print(f"{f.name}: {im.width}x{im.height} cutout={'yes' if cut.exists() else 'no'}")
    P.save("inventory.json", inv)
    low = [c["name"] for c in inv["clips"] if c["h"] < 1080]
    if low: print(f"NOTE: {low} are below 1080p - they will look soft in a 1080x1920 frame. They are scaled to fill the frame (no AI upscaling) - use your highest-quality source files.")


if __name__ == "__main__":
    main()
