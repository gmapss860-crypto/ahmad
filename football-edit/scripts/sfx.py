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

def tick(dur=0.05, rng=np.random.default_rng(9)):
    """soft shutter/snap: very short band-limited burst, 600-2800 Hz, low level"""
    from scipy.signal import butter, sosfilt
    n = int(dur * SR); y = sosfilt(butter(2, [600, 2800], "bandpass", fs=SR, output="sos"), rng.standard_normal(n))
    return y * _env(n, 0.002, 22) * 0.35

def make_sfx(sl, out):
    fps = sl["fps"]; dur = sl["total_frames"] / fps; buf = np.zeros(int(dur * SR) + SR)
    def put(t, s, g=1.0):
        i = int(max(t, 0) * SR); buf[i:i + len(s)] += s[:len(buf) - i] * g
    f = 0
    for s_ in sl["shots"]:   # short air whooshes on the whip cuts (soft, band-limited)
        if "whip" in s_.get("fx", []): put(f / fps - 0.06, whoosh(0.3), 0.8)
        f += s_["frames"]
    drop_done = False
    for g in sl.get("graphics", []):
        t = g["f0"] / fps
        if g["type"] == "circled" and not drop_done: put(t, thump(), 1.0); drop_done = True      # dry sub punch on the drop
        elif g["type"] == "finale":
            put(t - 0.05, whoosh(0.45), 0.9)
            for k in range(6): put(t + k * 0.5 * sl["beat_s"], tick(), 1.0)
            put(t + 5 * 0.5 * sl["beat_s"], thump(0.4), 0.9)
        elif g["type"] == "grid": put(t - 0.04, whoosh(0.45), 0.9); put(t, thump(0.4), 0.8)       # grid zoom-out impact
        elif g["type"] in ("news", "collage"): put(t, tick(), 1.0)
        elif g["type"] == "hook_stack":
            for k in range(3): put(t + k * (0.5 if g.get("args", {}).get("fast") else 1.0) * sl["beat_s"], tick(), 1.0)                # shutter on card/photo landings
    m = np.max(np.abs(buf)); buf = buf / m * 0.9 if m > 0.9 else buf
    pcm = (np.stack([buf, buf], 1)[: int(dur * SR)] * 32767).astype("<i2")
    with wave.open(str(out), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
