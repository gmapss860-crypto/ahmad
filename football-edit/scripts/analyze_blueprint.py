#!/usr/bin/env python3
"""Fase 1: reverse-engineer the EDIT STRUCTURE of a reference video (cuts, shot lengths, luma/contrast/saturation per shot, flash/invert/BW
hits, audio onsets with soft/medium/hard intensity, cut-to-beat distance). No pixels are reused - only numbers go to work/ref/blueprint_<n>.json.
usage: analyze_blueprint.py work/ref/r1.mp4 ..."""
import json, subprocess, sys
from pathlib import Path
import numpy as np

SW, SH = 64, 48


def frames(path):
    fps = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path]).decode().split("/")[0].strip() or 30)
    den = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path]).decode().strip().split("/")
    fps = float(den[0]) / float(den[1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={SW}:{SH}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8); n = a.size // (SW * SH * 3)
    return a[: n * SW * SH * 3].reshape(n, SH, SW, 3).astype(np.float32) / 255, fps


def audio_onsets(path):
    sr = 22050
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    if x.size < sr: return [], 0.0
    hop = 441; n = 2048; win = np.hanning(n); prev = None; flux = []
    for i in range(0, len(x) - n, hop):
        m = np.log1p(np.abs(np.fft.rfft(x[i:i + n] * win)) * 20)
        flux.append(0.0 if prev is None else float(np.maximum(m - prev, 0).sum())); prev = m
    f = np.array(flux); f = f - np.convolve(f, np.ones(21) / 21, "same")
    pk = [i for i in range(2, len(f) - 2) if f[i] > f[i - 1] and f[i] >= f[i + 1] and f[i] > np.percentile(f, 80)]
    out = []
    for i in pk:
        if out and (i - out[-1][0]) * hop / sr < 0.09:
            if f[i] > out[-1][1]: out[-1] = (i, f[i])
            continue
        out.append((i, f[i]))
    if not out: return [], 0.0
    s = np.array([o[1] for o in out]); lo, hi = np.percentile(s, 50), np.percentile(s, 85)
    ev = [{"t": round(i * hop / sr, 3), "strength": round(float(v), 2), "class": "hard" if v >= hi else ("medium" if v >= lo else "soft")} for i, v in out]
    ac = np.correlate(f - f.mean(), f - f.mean(), "full")[len(f) - 1:]; lag = np.arange(len(ac))
    ok = (lag > 0.3 * sr / hop) & (lag < 1.0 * sr / hop); bpm = 60.0 / (lag[ok][np.argmax(ac[ok])] * hop / sr) if ok.any() else 0.0
    return ev, round(bpm, 1)


def analyse(path):
    fr, fps = frames(path); n = len(fr)
    luma = (0.299 * fr[..., 0] + 0.587 * fr[..., 1] + 0.114 * fr[..., 2]); L = luma.mean((1, 2)); C = luma.std((1, 2))
    mx, mn = fr.max(-1), fr.min(-1); S = ((mx - mn) / np.maximum(mx, 1e-3)).mean((1, 2))
    d = np.abs(np.diff(luma, axis=0)).mean((1, 2)); hist = np.array([np.histogram(luma[i], 16, (0, 1))[0] / (SW * SH) for i in range(n)])
    hd = 0.5 * np.abs(np.diff(hist, axis=0)).sum(1)
    score = d * 3 + hd
    thr = max(0.22, np.percentile(score, 90) * 1.15)
    cuts = [0] + [i + 1 for i in range(len(score)) if score[i] > thr and (i + 1 - 0) > 0 and score[i] >= score[max(0, i - 1)] and score[i] >= score[min(len(score) - 1, i + 1)]]
    cuts = sorted(set(cuts)); merged = [cuts[0]]
    for c in cuts[1:]:
        if c - merged[-1] >= 3: merged.append(c)
    cuts = merged + [n]
    # flash / invert: very short luma excursions
    flashes = []
    for i in range(2, n - 2):
        if L[i] > 0.82 and L[i] - min(L[i - 2], L[i + 2]) > 0.3: flashes.append(i)
    invert = []
    for i in range(1, n - 1):
        a, b = luma[i - 1].ravel(), luma[i].ravel()
        if np.corrcoef(a, b)[0, 1] < -0.55: invert.append(i)
    ev, bpm = audio_onsets(path); hard = np.array([e["t"] for e in ev if e["class"] == "hard"])
    shots = []
    for k in range(len(cuts) - 1):
        a, b = cuts[k], cuts[k + 1]; mid = slice(a, b)
        t0, t1 = a / fps, b / fps
        near = float(np.min(np.abs(hard - t0)) * 1000) if len(hard) else None
        cls = [e["class"] for e in ev if abs(e["t"] - t0) < 0.08]
        typ = "contrast_hit" if (S[mid].mean() < 0.07 or any(a <= f < b for f in invert)) else ("flash" if (b - a) <= 3 else None)
        shots.append({"i": k, "t0": round(t0, 3), "t1": round(t1, 3), "f0": a, "f1": b, "dur": round(t1 - t0, 3), "luma": round(float(L[mid].mean()), 3), "contrast": round(float(C[mid].mean()), 3),
                      "sat": round(float(S[mid].mean()), 3), "bw": bool(S[mid].mean() < 0.07), "beat_at_cut": cls[0] if cls else "none", "ms_to_hard_beat": None if near is None else round(near),
                      "type": typ, "transition": "flash" if any(abs(f - a) <= 2 for f in flashes) else ("invert" if any(abs(f - a) <= 2 for f in invert) else "hard_cut")})
    cutd = [s["ms_to_hard_beat"] for s in shots if s["ms_to_hard_beat"] is not None]
    return {"file": Path(path).name, "fps": fps, "frames": n, "duration": round(n / fps, 3), "bpm_guess": bpm, "n_shots": len(shots), "mean_shot_s": round(float(np.mean([s["dur"] for s in shots])), 3),
            "median_ms_cut_to_hard_beat": float(np.median(cutd)) if cutd else None, "flash_frames": flashes, "invert_frames": invert, "shots": shots, "audio_onsets": ev}


if __name__ == "__main__":
    for p in sys.argv[1:]:
        r = analyse(p); out = Path(p).with_name("blueprint_" + Path(p).stem + ".json"); out.write_text(json.dumps(r, indent=1))
        print(p, "dur", r["duration"], "shots", r["n_shots"], "mean", r["mean_shot_s"], "bpm~", r["bpm_guess"], "flash", len(r["flash_frames"]), "invert", len(r["invert_frames"]), "med_ms_to_hard", r["median_ms_cut_to_hard_beat"])
