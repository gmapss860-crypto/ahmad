"""beats.json: onset strength at every beat / kick / snare, classified soft / medium / hard (numpy+scipy only)"""
import json, numpy as np, wave, sys
from scipy.signal import stft
bm = json.load(open("work/beatmap.json"))
w = wave.open(bm["audio"]); sr = w.getframerate(); ch = w.getnchannels()
x = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(float).reshape(-1, ch).mean(1) / 32768
f, t, Z = stft(x, sr, nperseg=2048, noverlap=2048 - 512)
S = np.log1p(np.abs(Z) * 30); flux = np.maximum(0, np.diff(S, axis=1))
low = flux[(f > 30) & (f < 180)].sum(0); mid = flux[(f > 180) & (f < 4000)].sum(0)
on = low * 1.0 + mid * 0.5; tt = t[1:]
def strength(ts): return float(on[(tt > ts - 0.05) & (tt < ts + 0.05)].max()) if ((tt > ts - 0.05) & (tt < ts + 0.05)).any() else 0.0
times = sorted(set([round(b, 3) for b in bm["beats"]] + [round(b, 3) for b in bm["kicks"]] + [round(b, 3) for b in bm["snares"]]))
vals = np.array([strength(q) for q in times]); hi, me = np.percentile(vals, [86, 52])
out = [{"t": q, "strength": round(float(v), 2), "class": "hard" if v >= hi else "medium" if v >= me else "soft"} for q, v in zip(times, vals)]
json.dump({"hard_thr": round(float(hi), 2), "medium_thr": round(float(me), 2), "beats": out}, open("work/beats.json", "w"), indent=0)
print(len(out), sum(o["class"] == "hard" for o in out), "hard")
