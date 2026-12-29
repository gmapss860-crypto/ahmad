#!/usr/bin/env python3
"""STEP 2 - music analysis -> work/beatmap.json

Finds tempo, beat grid, downbeats, kick/snare/hat transients (exact times),
per-bar energy, sections (low/mid/high), build-ups, drops and pauses.
Pure numpy: no librosa / no paid service.
"""
import subprocess, sys
import numpy as np
from common import *

SR, NFFT, HOP = 22050, 2048, 128
FR = SR / HOP  # onset-envelope frame rate (~172 fps -> 5.8 ms)


def decode(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    if r.returncode:
        raise SystemExit(r.stderr.decode()[-500:])
    return np.frombuffer(r.stdout, dtype=np.float32)


def stft_mag(y):
    y = np.pad(y, (NFFT // 2, NFFT // 2))
    n = 1 + (len(y) - NFFT) // HOP
    idx = np.arange(NFFT)[None, :] + HOP * np.arange(n)[:, None]
    return np.abs(np.fft.rfft(y[idx] * np.hanning(NFFT)[None, :], axis=1))


def band_flux(mag, lo, hi):
    f = np.fft.rfftfreq(NFFT, 1 / SR)
    sel = (f >= lo) & (f < hi)
    L = np.log1p(30 * mag[:, sel])
    d = np.maximum(0, np.diff(L, axis=0, prepend=L[:1])).sum(axis=1)
    return d / (np.percentile(d, 98) + 1e-9)


def peaks(env, thr, min_gap_s):
    gap = int(min_gap_s * FR)
    out, last = [], -10**9
    for i in range(1, len(env) - 1):
        if env[i] >= thr and env[i] >= env[i - 1] and env[i] > env[i + 1]:
            if i - last >= gap:
                out.append(i); last = i
            elif out and env[i] > env[out[-1]]:
                out[-1] = i; last = i
    return out


def refine(y, t, before=0.012, after=0.085):
    """The STFT flux peak fires up to ~NFFT/2 BEFORE the real attack (window latency), so look forward and
    snap to the steepest rise of the short-time amplitude envelope = the true transient."""
    a, b = int((t - before) * SR), int((t + after) * SR)
    a, b = max(a, 0), min(b, len(y))
    if b - a < 64: return t
    seg = np.abs(y[a:b])
    k = int(0.002 * SR)
    e = np.convolve(seg, np.ones(k) / k, mode="same")
    d = np.diff(e)
    return (a + int(np.argmax(d))) / SR


def tempo_estimate(env):
    e = env - env.mean()
    ac = np.correlate(e, e, "full")[len(e) - 1:]
    lags = np.arange(len(ac))
    bpm = 60 * FR / np.maximum(lags, 1)
    ok = (bpm >= 70) & (bpm <= 180)
    prior = np.exp(-0.5 * (np.log2(bpm / 120) / 0.7) ** 2)
    sc = np.where(ok, ac * prior, -1)
    i = int(np.argmax(sc))
    if 1 < i < len(ac) - 1:  # parabolic interpolation
        a, b, c = ac[i - 1], ac[i], ac[i + 1]
        i = i + 0.5 * (a - c) / (a - 2 * b + c + 1e-9)
    return 60 * FR / i


def dp_beats(env, bpm, tight=100.0):
    P = FR * 60 / bpm
    n = len(env)
    C = env.copy(); prev = -np.ones(n, int)
    lo, hi = int(round(P / 2)), int(round(2 * P))
    offs = np.arange(lo, hi + 1)
    pen = -tight * np.log(offs / P) ** 2
    for t in range(n):
        p = t - offs
        m = p >= 0
        if m.any():
            cand = C[p[m]] + pen[m]
            j = int(np.argmax(cand))
            C[t] = env[t] + cand[j]; prev[t] = p[m][j]
    start = n - int(P)
    t = start + int(np.argmax(C[start:]))
    beats = [t]
    while prev[t] >= 0:
        t = prev[t]; beats.append(t)
    return np.array(beats[::-1]) / FR


def main():
    ap = base_parser(__doc__); ap.add_argument("--audio"); ap.add_argument("--bpm", type=float, help="force tempo")
    ap.add_argument("--downbeat", type=int, help="force which beat (0-3) is the 1 of the bar"); ap.add_argument("--offset-ms", type=float, default=0, help="manual fine shift of the grid")
    a = ap.parse_args(); P = Project(a.project)
    audio = Path(a.audio) if a.audio else (P.files("music", AUDIO_EXT) or [None])[0]
    if not audio: raise SystemExit("put your track in input/music/")
    y = decode(audio); dur = len(y) / SR
    mag = stft_mag(y)
    low, mid, high = band_flux(mag, 30, 160), band_flux(mag, 160, 2500), band_flux(mag, 2500, 10000)
    env = np.convolve(1.0 * low + 0.8 * mid + 0.4 * high, np.hanning(5) / np.hanning(5).sum(), "same")

    bpm = a.bpm or tempo_estimate(env)
    raw = dp_beats(env, bpm)
    # robust linear fit -> constant-tempo grid; keep DP beats if the song drifts
    i = np.arange(len(raw)); A = np.polyfit(i, raw, 1)
    resid = np.abs(np.polyval(A, i) - raw)
    keep = resid < max(0.03, np.median(resid) * 3)
    A = np.polyfit(i[keep], raw[keep], 1)
    T, t0 = A[0], A[1]
    constant = np.median(np.abs(np.polyval(A, i) - raw)) < 0.02
    if constant:
        k0 = -int(np.ceil(t0 / T)) - 1
        grid = t0 + T * np.arange(k0, int((dur - t0) / T) + 1)
        bpm = 60 / T
    else:
        grid = raw
    grid = grid + a.offset_ms / 1000
    # exact transients
    def pk(band, thr): return [refine(y, i / FR) for i in peaks(band, thr, 0.09)]
    kicks, snares, hats = pk(low, 0.45), pk(mid, 0.5), pk(high, 0.6)
    # grid phase calibration: align grid to the nearest strong transient (median offset)
    allk = np.array(sorted(kicks + snares))
    if len(allk) and constant:
        d = [(allk[np.argmin(np.abs(allk - g))] - g) for g in grid]
        d = np.array(d); d = d[np.abs(d) < T / 4]
        if len(d) > 4:
            shift = float(np.median(d)); grid = grid + shift
        grid = grid[grid > -0.004]
    # downbeats: phase with the most low-band energy
    lowat = np.array([low[min(int(g * FR), len(low) - 1)] for g in grid])
    phase = a.downbeat if a.downbeat is not None else int(np.argmax([lowat[p::4].sum() for p in range(4)]))
    # energy per beat (dB) and per bar
    hop_rms = int(SR * 0.05)
    rms = np.sqrt(np.convolve(y ** 2, np.ones(hop_rms) / hop_rms, "same") + 1e-12)
    def db_at(t0_, t1_):
        s, e = int(t0_ * SR), int(max(t1_ * SR, t0_ * SR + 10))
        return 20 * np.log10(np.sqrt(np.mean(y[s:e] ** 2)) + 1e-9)
    bars = []
    bar_starts = grid[phase::4]
    for b, s in enumerate(bar_starts):
        e = bar_starts[b + 1] if b + 1 < len(bar_starts) else s + 4 * T
        bars.append({"bar": b, "t": round(float(s), 4), "db": round(float(db_at(s, e)), 2),
                     "low": round(float(db_at(s, e) * 0 + low[int(s * FR):int(e * FR)].sum()), 3)})
    db = np.array([x["db"] for x in bars]); lw = np.array([x["low"] for x in bars])
    sm = np.convolve(np.pad(db, 1, mode="edge"), np.ones(3) / 3, "valid")   # 3-bar smoothing: sections, not single bars
    q1, q2 = np.quantile(sm, [0.34, 0.67]); last_drop = -99
    for i_, b in enumerate(bars):
        b["db_smooth"] = round(float(sm[i_]), 2)
        b["level"] = "low" if sm[i_] < q1 else ("mid" if sm[i_] < q2 else "high")
        prev = bars[i_ - 1] if i_ else None
        b["drop"] = bool(prev and b["level"] == "high" and prev["level"] != "high" and sm[i_] - sm[i_ - 1] >= 1.0 and i_ - last_drop >= 8)
        if b["drop"]: last_drop = i_
        b["build"] = False
    for i_, b in enumerate(bars):  # build = rising energy up to a drop (max 4 bars)
        if b["drop"]:
            j = i_ - 1
            while j >= 0 and i_ - j <= 4 and (j == 0 or sm[j] >= sm[j - 1] - 0.5):
                bars[j]["build"] = True; j -= 1
    silent = []
    sil = rms < 10 ** (-48 / 20); s0 = None
    for k, v in enumerate(sil):
        if v and s0 is None: s0 = k
        if not v and s0 is not None:
            if (k - s0) / SR > 0.4: silent.append([round(s0 / SR, 3), round(k / SR, 3)])
            s0 = None
    o = {"audio": str(audio), "duration": round(dur, 3), "bpm": round(float(bpm), 3), "beat_s": round(float(T), 5),
         "constant_tempo": bool(constant), "downbeat_phase": phase,
         "beats": [round(float(g), 4) for g in grid], "downbeats": [round(float(g), 4) for g in bar_starts],
         "kicks": [round(float(x), 4) for x in kicks], "snares": [round(float(x), 4) for x in snares],
         "hats": [round(float(x), 4) for x in hats], "bars": bars, "silences": silent}
    P.save("beatmap.json", o)
    drops = [b["bar"] for b in bars if b["drop"]]
    print(f"{audio.name}: {dur:.1f}s  {bpm:.2f} BPM  constant={constant}  beats={len(grid)}  bars={len(bars)}")
    print(f"kicks={len(kicks)} snares={len(snares)} hats={len(hats)}  drops at bars {drops}  silences={silent[:4]}")


if __name__ == "__main__":
    main()
