"""synthesised SFX track (numpy only, free): whoosh on whips, sub-thump on impacts/flashes/grid, tick on cards/scoreboards"""
import numpy as np, wave
SR = 48000

def _env(n, a, r):
    e = np.ones(n); na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na); e[na:] = np.exp(-np.linspace(0, r, n - na)); return e

def thump(dur=0.32):
    """one dry sub punch: low sine with a short pitch drop, soft attack, no click"""
    n = int(dur * SR); t = np.arange(n) / SR
    f = 46 + 34 * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * _env(n, 0.006, 7) * 0.8

def whoosh(dur=0.4, rng=np.random.default_rng(5)):
    """soft air swell: band-limited noise (300-2400 Hz), smooth in/out - nothing piercing"""
    from scipy.signal import butter, sosfilt
    n = int(dur * SR); x = rng.standard_normal(n)
    y = sosfilt(butter(2, [300, 2400], "bandpass", fs=SR, output="sos"), x)
    e = np.sin(np.linspace(0, np.pi, n)) ** 3
    return y * e * 0.22

def tick(dur=0.0):
    return np.zeros(1)

def make_sfx(sl, out):
    fps = sl["fps"]; dur = sl["total_frames"] / fps; buf = np.zeros(int(dur * SR) + SR)
    def put(t, s, g=1.0):
        i = int(max(t, 0) * SR); buf[i:i + len(s)] += s[:len(buf) - i] * g
    f = 0
    for s in sl["shots"]:
        t = f / fps; fx = set(s.get("fx", []))
        if "whip" in fx: put(t - 0.05, whoosh())
        if fx & {"flash", "invert", "punch_big"}: put(t, thump(), 0.9)
        if "stutter" in fx: put(t, tick(), 1.0)
        f += s["frames"]
    for g in sl.get("graphics", []):
        t = g["f0"] / fps
        if g["type"] == "grid": put(t - 0.05, whoosh(0.5)); put(t, thump(0.5), 1.0)
        elif g["type"] in ("card", "scoreboard", "circled"): put(t, tick(), 1.0)
        elif g["type"] == "hook": put(t, thump(), 0.7)
    m = np.max(np.abs(buf)); buf = buf / m * 0.9 if m > 0.9 else buf
    pcm = (np.stack([buf, buf], 1)[: int(dur * SR)] * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
