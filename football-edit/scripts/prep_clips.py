#!/usr/bin/env python3
"""STEP 3b - normalise footage: constant 60 fps, rotation baked in, no re-scaling (native resolution kept),
near-lossless H.264. Phone clips are often variable-frame-rate, which breaks frame-accurate cutting."""
from concurrent.futures import ThreadPoolExecutor
from common import *


def one(f, out):
    if out.exists() and out.stat().st_mtime > f.stat().st_mtime: return f"skip {f.name}"
    run(["ffmpeg", "-y", "-v", "error", "-i", f, "-vf", "fps=60,format=yuv420p", "-c:v", "libx264", "-crf", "10", "-preset", "fast",
         "-c:a", "aac", "-b:a", "256k", out])
    return f"ok   {f.name}"


def main():
    ap = base_parser(__doc__); a = ap.parse_args(); P = Project(a.project)
    d = P.work / "clips"; d.mkdir(exist_ok=True)
    fs = P.files("footage", VIDEO_EXT)
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(lambda f: one(f, d / (f.stem + ".mp4")), fs): print(r)


if __name__ == "__main__":
    main()
