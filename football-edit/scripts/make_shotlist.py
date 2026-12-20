#!/usr/bin/env python3
"""STEP 4 - editing plan -> work/shotlist.json + output/SHOTLIST.md
Every cut / flash / text-drop is placed on the beat map (snapped to the real kick/snare transient when one is
within 35 ms, else to the grid) and rounded to a 60 fps frame. Cut speed follows the song's energy:
low = 1 cut/bar, mid = every 2 beats, high = every beat, last bar of a build-up = every 1/2 beat."""
import random, bisect
import numpy as np
from common import *

REF = {"punch": [3, 4], "whip": [3, 9], "flash": [3, 7, 8], "invert": [7], "shake": [3], "bw": [7, 8], "slowmo": [2, 9],
       "drift": [2, 9], "photo": [1, 5], "behind": [1], "end": [3], "ca": [3], "glow": [2, 9]}
TEXT_REF = {"impact": 4, "red": 4, "lyric": 8, "3d": 1, "drop": 9}


def main():
    ap = base_parser(__doc__); a = ap.parse_args(); P = Project(a.project)
    cfg, bm, inv = P.config(), P.load("beatmap.json"), P.load("inventory.json")
    rnd = random.Random(cfg.get("seed", 7)); fps = cfg.get("fps", FPS)
    T = bm["beat_s"]; downs = bm["downbeats"]; bars = bm["bars"]
    b0 = cfg.get("start_bar", 0); nb = min(cfg.get("bars", 16), len(downs) - 1 - b0)
    if nb < 1: raise SystemExit("not enough bars in the track for this start_bar/bars")
    t_start = downs[b0]; t_end = downs[b0 + nb] if b0 + nb < len(downs) else t_start + nb * 4 * T
    total = int(round((t_end - t_start) * fps))
    beats = np.array([b for b in bm["beats"]]); trans = np.array(sorted(bm["kicks"] + bm["snares"]))
    grid_beat0 = int(np.argmin(np.abs(beats - t_start)))  # index of window beat 0

    def tbeat(x):  # window beat (float) -> absolute time
        i = grid_beat0 + int(np.floor(x)); fr = x - np.floor(x)
        i = min(max(i, 0), len(beats) - 2)
        return beats[i] + fr * (beats[i + 1] - beats[i])

    def snap(t, tol=0.035):
        if len(trans):
            j = int(np.argmin(np.abs(trans - t)))
            if abs(trans[j] - t) <= tol: return float(trans[j]), True
        return float(t), False

    def frame(t): return int(round((t - t_start) * fps))

    def bar_of(beat):
        k = min(max(b0 + int(beat // 4), 0), len(bars) - 1); return bars[k]

    # ---- cut points ------------------------------------------------------------------------------------
    cuts, cur = [0], 0.0
    info = {0: (True,)}
    nbeats = nb * 4
    while True:
        bar = bar_of(cur)
        nxt_bar_build = bar_of(min(cur + 4, nbeats - 1))
        if bar["build"] and nxt_bar_build["drop"]: step = 0.5      # snare-roll bar right before the drop
        elif bar["drop"]: step = 1.0
        elif bar["level"] == "high": step = 2.0 if int(cur // 4) % 4 == 3 else 1.0   # every 4th bar breathes (no flat rhythm)
        elif bar["level"] == "mid": step = 2.0
        else: step = 4.0
        nxt = cur + step
        if nxt >= nbeats - 0.01: break
        t, hit = snap(tbeat(nxt)); f = frame(t)
        if f - cuts[-1] >= 4:  # never shorter than 4 frames
            cuts.append(f); info[f] = (hit, nxt)
        cur = nxt
    cuts.append(total)
    # ---- source pool -------------------------------------------------------------------------------------
    clips = inv["clips"]; photos = inv["photos"]; used = {c["name"]: [] for c in clips}

    def motion_mean(c, s, L):
        m = c["motion"]; r = c["motion_rate"]; seg = m[int(s * r):int((s + L) * r)]
        return float(np.mean(seg)) if seg else 0.0

    def pick(L, want_high, avoid=None):
        best, bs = None, -1e9
        for c in clips:
            for (s, e) in c["scenes"]:
                cands = {round(max(s, bm_ - 0.15), 2) for bm_ in c["best_moments"] if s <= bm_ <= e} | {s}
                t_ = s
                while t_ + L <= e: cands.add(round(t_, 2)); t_ += 0.5
                for st in cands:
                    if st + L > e + 1e-6 and st != s: continue
                    ov = sum(max(0, min(st + L, u1) - max(st, u0)) for u0, u1 in used[c["name"]]) / L
                    mm = motion_mean(c, st, L)
                    sc = (mm if want_high else -abs(mm - c["mean_motion"] * 0.5)) - 100 * ov + rnd.random() * 0.3
                    if avoid and c["name"] == avoid: sc -= 3
                    if sc > bs: bs, best = sc, (c, st, min(L, e - st), (s, e))
        return best

    # ---- shots -------------------------------------------------------------------------------------------
    shots, photo_run, prev_clip = [], 0, None
    use_photo = bool(photos) and cfg.get("intro_style", "photo") == "photo"
    behind = next((t for t in cfg.get("texts", []) if t.get("behind")), None)
    for i, (f0, f1) in enumerate(zip(cuts[:-1], cuts[1:])):
        dur = (f1 - f0) / fps; t0 = t_start + f0 / fps
        hitinfo = info.get(f0, (False,)); hit = bool(hitinfo[0]); beatpos = hitinfo[1] if len(hitinfo) > 1 else 0.0
        bar = bar_of(beatpos); lvl = bar["level"]
        s = {"i": i, "f0": f0, "f1": f1, "frames": f1 - f0, "t": round(t0, 4), "dur": round(dur, 4),
             "bar": int(beatpos // 4) + 1, "beat": round(beatpos % 4, 2) + 1, "level": lvl, "fx": [], "ref": [], "kick_hit": hit}
        is_photo = use_photo and lvl == "low" and not bar["drop"] and not bar["build"]
        if is_photo:
            ph = photos[photo_run % len(photos)]; layers = min(photo_run % 3 + 1, len(photos))
            kind = "behind" if (behind and ph["cutout"] and photo_run == 0) else "card"
            s.update(kind=kind, photo=ph["name"], behind_word=(behind["words"][0] if behind else None), layers=[photos[(photo_run - k) % len(photos)]["name"] for k in range(layers)][::-1],
                     tilt=round(rnd.uniform(-3, 3), 2))
            s["fx"] += ["drift"]; s["ref"] += REF["behind" if kind == "behind" else "photo"]
            photo_run += 1
        else:
            photo_run = 0
            want_high = lvl != "low" or i == 0
            slow = cfg.get("slowmo_low_energy", True) and lvl == "low"
            L = dur * (0.5 if slow else 1.0)
            c, st, avail, sc = pick(L, want_high, prev_clip)
            prev_clip = c["name"]; used[c["name"]].append((st, st + min(L, avail)))
            spd = 0.5 if slow else 1.0
            s.update(kind="video", src=c["file"], src_name=c["name"], src_in=round(st, 3), speed=spd)
            if slow: s["fx"].append("slowmo"); s["ref"] += REF["slowmo"]
        # effects, driven by the music
        fx = s["fx"]
        if i == 0: fx.append("punch_big"); s["ref"] += REF["punch"]
        elif bar["drop"] and (f0 == min(cuts[1:], key=lambda f: abs(f - frame(bm["downbeats"][bar["bar"]])))):
            fx += ["flash", "invert", "shake", "ca"]; s["ref"] += REF["flash"] + REF["invert"] + REF["shake"]
        elif bar["build"] and i > 0 and not is_photo and (bar_of(beatpos + 4)["drop"] or bar_of(beatpos + 8)["drop"]): fx.append("whip"); s["ref"] += REF["whip"]
        elif hit and lvl in ("mid", "high") and (lvl == "high" or i % 2 == 0): fx.append("punch"); s["ref"] += REF["punch"]
        if cfg.get("bw_pre_drop", True) and bar["build"] and bar_of(beatpos + 4)["drop"] and not is_photo:
            fx.append("bw"); s["ref"] += REF["bw"]
        if not fx and lvl != "high" and not is_photo: fx.append("drift"); s["ref"] += REF["drift"]
        s["ref"] = sorted(set(s["ref"]))
        shots.append(s)
    if shots and cfg.get("ending", "flash_cut") == "flash_cut": shots[-1]["fx"].append("end"); shots[-1]["ref"] = sorted(set(shots[-1]["ref"] + REF["end"]))
    # ---- text (only what the config contains) ------------------------------------------------------------------
    texts = []
    drop_bar = next((k for k, b in enumerate(bars[b0:b0 + nb]) if b["drop"]), 0)
    for item in cfg.get("texts", []):
        if item.get("behind"): continue
        at = item.get("at", "bar:0"); kind, _, val = at.partition(":")
        beat0 = {"bar": lambda: float(val) * 4, "beat": lambda: float(val), "drop": lambda: drop_bar * 4.0}[kind]()
        ev = item.get("every_beats", 1); style = item.get("style", "impact")
        for k, w in enumerate(item["words"]):
            bt = beat0 + k * ev
            if bt >= nbeats: continue
            t, _ = snap(tbeat(bt)); f0 = frame(t)
            end_bt = beat0 + (k + 1) * ev if k + 1 < len(item["words"]) else beat0 + k * ev + item.get("hold_beats", ev)
            f1 = min(frame(snap(tbeat(min(end_bt, nbeats)))[0]), total)
            texts.append({"word": w, "f0": f0, "f1": f1, "style": "red" if w in item.get("red", []) else style,
                          "rot": round(rnd.uniform(-3, 3), 2), "ref": [TEXT_REF.get(style, 4)]})
    out = {"fps": fps, "total_frames": total, "t_start": round(t_start, 4), "t_end": round(t_end, 4), "audio": bm["audio"],
           "bpm": bm["bpm"], "shots": shots, "texts": texts, "photos": {p["name"]: p for p in photos}}
    P.save("shotlist.json", out)
    # ---- human readable ----------------------------------------------------------------------------------------
    L = [f"# Shotlist - {bm['bpm']:.2f} BPM, {nb} bars, {total} frames @ {fps} fps (track {t_start:.3f}s -> {t_end:.3f}s)\n",
         "Timecodes are relative to the edit start (mm:ss:frame). `bar.beat` is 1-indexed. `kick` = cut is locked to a real kick/snare transient.\n",
         "| # | Timecode | Frames | Bar.Beat | Energy | Source | Effects | Ref |", "|---|---|---|---|---|---|---|---|"]
    for s in shots:
        src = f"{s['src_name']} @{s['src_in']}s x{s['speed']}" if s["kind"] == "video" else f"{s['kind']}: {'+'.join(s['layers']) if s['kind']=='card' else s['photo']}"
        L.append(f"| {s['i']+1} | {tc(s['f0']/fps)} | {s['frames']} | {s['bar']}.{s['beat']:g} | {s['level']}{' / kick' if s['kick_hit'] else ''} | {src} | {', '.join(s['fx']) or 'clean cut'} | {', '.join(map(str, s['ref']))} |")
    if texts:
        L += ["", "## Text", "| Word | In | Out | Style | Ref |", "|---|---|---|---|---|"]
        L += [f"| {x['word']} | {tc(x['f0']/fps)} | {tc(x['f1']/fps)} | {x['style']} | {x['ref'][0]} |" for x in texts]
    (P.output / "SHOTLIST.md").write_text("\n".join(L) + "\n")
    print(f"{len(shots)} shots, {len(texts)} text drops, {total} frames ({total/fps:.2f}s). -> output/SHOTLIST.md")


if __name__ == "__main__":
    main()
