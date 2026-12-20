#!/usr/bin/env python3
"""Finds static watermarks / UI bars in finished edits you use as footage (needs scipy: pip install scipy).
A watermark = pixels that are locally brighter than their surroundings in >=75 % of sampled frames.
Prints boxes in % of the frame -> paste into config/edit.json under "delogo": {"<clip>": [[x%, y%, w%, h%], ...]}"""
import subprocess
import numpy as np
from scipy import ndimage as ndi
from common import *
W, H = 720, 540


def main():
    ap = base_parser(__doc__); a = ap.parse_args(); P = Project(a.project)
    for f in P.files("footage", VIDEO_EXT):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"fps=4,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True)
        fr = np.frombuffer(r.stdout, np.uint8); fr = fr[: len(fr) // (W * H) * W * H].reshape(-1, H, W).astype(np.float32)
        st = np.percentile(fr - ndi.uniform_filter(fr, size=(1, 9, 9)), 25, axis=0)
        lab, n = ndi.label(ndi.binary_dilation(st > 6, iterations=3))
        boxes = [(s, int((lab[s] == i + 1).sum())) for i, s in enumerate(ndi.find_objects(lab))]
        boxes = [b for b in boxes if b[1] > 300]
        print(f.stem, "->", [[round(100 * s[1].start / W, 1), round(100 * s[0].start / H, 1), round(100 * (s[1].stop - s[1].start) / W + 1, 1),
                               round(100 * (s[0].stop - s[0].start) / H + 1, 1)] for s, _ in boxes] or "none found")


if __name__ == "__main__":
    main()
