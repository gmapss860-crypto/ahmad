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
    cuts0 = cuts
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


    # ---- curated pool mode: only hand-picked clean shots, 16th-note grid, every shot used once ------------------
    curated = None
    if cfg.get("pool"):
        sources = {}
        for name, idxs in cfg["pool"].items():
            sj = P.load(f"shots_{name}.json"); sfps = sj["fps"]
            clip = next(c for c in clips if c["name"] == name)
            for k in idxs:
                a_, b_ = sj["shots"][k]; sources[(name, k)] = {"c": clip, "s": a_ / sfps, "e": b_ / sfps, "ptr": a_ / sfps, "name": name, "k": k, "n": 0}
        ts, te = cfg.get("trim_start", 0.06), cfg.get("trim_end", 0.04)
        Q = 4  # quanta per beat -> 16th notes
        qdur = T / Q
        cuts, curated, cur, last_key, last_src = [0], [], 0, None, None
        nq = nbeats * Q
        info = {0: (True, 0.0)}
        while cur < nq:
            bar = bar_of(cur / Q); nxt_bar = bar_of(min(cur / Q + 4, nbeats - 1))
            if bar["build"] and nxt_bar["drop"]: d = 2
            elif bar["drop"]: d = 2 if (cur // Q) % 4 in (0, 1) else 4
            elif bar["level"] == "high": d = 8 if int(cur // (4 * Q)) % 4 == 3 else 4
            elif bar["level"] == "mid": d = 4
            else: d = 8
            d = min(d, nq - cur)
            if cur == 0: d = max(d, 8)
            best, bs = None, -1e9
            for key, src in sources.items():
                nat = src["e"] - src["s"]; ts_, te_ = min(ts, 0.25 * nat), min(te, 0.15 * nat)   # tiny shots keep more of themselves
                first = src["ptr"] <= src["s"] + 1e-6
                avail = src["e"] - te_ - (src["ptr"] + (ts_ if first else 0.0))
                qmax = int(avail / qdur + (0.4 if first and src["n"] == 0 else 0))
                if qmax < 1: continue
                fit = min(qmax, d)
                sc = -3.0 * (d - fit) - 0.35 * max(0, qmax - d) + rnd.random() * 0.8
                if src["name"] == last_src: sc -= 2.5
                if d <= 2 and src["name"] == "v3": sc += 3
                if d >= 8 and src["name"] == "v1": sc += 1.8
                sc += 2.2 if src["n"] == 0 else -1.5        # touch every pooled shot before any gets reused
                if sc > bs: bs, best = sc, (key, src, fit)
            if best is None:  # pool exhausted -> rewind the shots (second pass, different offsets)
                for src in sources.values(): src["ptr"] = src["s"]; src["n"] += 1
                continue
            key, src, fit = best
            nat = src["e"] - src["s"]; ts_, te_ = min(ts, 0.25 * nat), min(te, 0.15 * nat)
            first = src["ptr"] <= src["s"] + 1e-6
            st = src["ptr"] + (ts_ if first else 0.0)
            avail = src["e"] - te_ - st
            spd = min(1.0, max(0.55, avail / (fit * qdur)))      # a shot a hair too short is played slightly slower, never padded
            if avail > fit * qdur * 2.2 and src["n"] == 0 and first:
                st += (avail - fit * qdur) * 0.3  # long shot: skip the settle-in, keep the action
            src["ptr"] = st + fit * qdur * spd; src["n"] += 1; last_src = src["name"]
            t, hit = snap(tbeat(cur / Q)); f = frame(t)
            if cur > 0: cuts.append(f); info[f] = (hit, cur / Q)
            curated.append((src["c"], st, spd))
            cur += fit
        cuts.append(total)
        cuts = cuts[: len(curated) + 1]; cuts[-1] = total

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
        is_photo = use_photo and not curated and lvl == "low" and not bar["drop"] and not bar["build"]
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
            if curated:
                c, st, spd = curated[i]; slow = False
            else:
                c, st, avail, sc = pick(L, want_high, prev_clip)
                prev_clip = c["name"]; used[c["name"]].append((st, st + min(L, avail)))
                spd = 0.5 if slow else 1.0
            s.update(kind="video", src=c["file"], src_name=c["name"], src_in=round(st, 3), speed=round(spd, 3), src_w=c["w"], src_h=c["h"])
            if slow: s["fx"].append("slowmo"); s["ref"] += REF["slowmo"]
        # effects, driven by the music
        fx = s["fx"]
        if i == 0: fx.append("punch_big"); s["ref"] += REF["punch"]
        elif bar["drop"] and (f0 == min(cuts[1:], key=lambda f: abs(f - frame(bm["downbeats"][bar["bar"]])))):
            fx += ["flash", "invert", "shake", "ca"]; s["ref"] += REF["flash"] + REF["invert"] + REF["shake"]
        elif bar["build"] and i > 0 and not is_photo and (bar_of(beatpos + 4)["drop"] or bar_of(beatpos + 8)["drop"]): fx.append("whip"); s["ref"] += REF["whip"]
        elif hit and lvl in ("mid", "high") and (lvl == "high" or i % 2 == 0):
            fx.append("punch"); s["ref"] += REF["punch"]
            if i % 5 == 0: fx.append("flash_soft"); s["ref"] += REF["flash"]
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
    if curated:
        sec = {}
        for sh_ in shots:
            if sh_["kind"] == "video": sec[sh_["src_name"]] = sec.get(sh_["src_name"], 0) + sh_["dur"]
        for name, idxs in cfg["pool"].items():
            sj = P.load(f"shots_{name}.json"); allc = len(sj["shots"])
            touched = {k for k in idxs if any(sj["shots"][k][0] / sj["fps"] - 0.01 <= x["src_in"] <= sj["shots"][k][1] / sj["fps"] for x in shots if x.get("src_name") == name)}
            print(f"  {name}: {len(touched)}/{len(idxs)} pooled shots used ({len(touched)/allc:.0%} of all {allc} shots in the video), {sec.get(name,0):.1f}s on screen")
    out = {"fps": fps, "total_frames": total, "t_start": round(t_start, 4), "t_end": round(t_end, 4), "audio": bm["audio"],
           "bpm": bm["bpm"], "shots": shots, "texts": texts, "photos": {p["name"]: p for p in photos}}
    P.save("shotlist.json", out)
    # ---- human readable ----------------------------------------------------------------------------------------
    L = [f"# Shotlist - {bm['bpm']:.2f} BPM, {nb} bars, {total} frames @ {fps} fps (track {t_start:.3f}s -> {t_end:.3f}s)\n",
         "Timecodes are relative to the edit start (mm:ss:frame). `bar.beat` is 1-indexed. `kick` = cut is locked to a real kick/snare transient.\n",
         "| # | Timecode | Frames | Bar.Beat | Energy | Source | Effects | Ref |", "|---|---|---|---|---|---|---|---|"]
    for s in shots:
        src = f"{s['src_name']} @{s['src_in']}s x{s['speed']}" if s["kind"] == "video" else f"{s['kind']}: {'+'.join(s['layers']) if s['kind']=='card' else s['photo']}"
        L.append(f"| {s['i']+1} | {tc(s['f0']/fps)} | {s['frames']} | {s['bar']} / {s['beat']:g} | {s['level']}{' / kick' if s['kick_hit'] else ''} | {src} | {', '.join(s['fx']) or 'clean cut'} | {', '.join(map(str, s['ref']))} |")
    if texts:
        L += ["", "## Text", "| Word | In | Out | Style | Ref |", "|---|---|---|---|---|"]
        L += [f"| {x['word']} | {tc(x['f0']/fps)} | {tc(x['f1']/fps)} | {x['style']} | {x['ref'][0]} |" for x in texts]
    (P.output / "SHOTLIST.md").write_text("\n".join(L) + "\n")
    print(f"{len(shots)} shots, {len(texts)} text drops, {total} frames ({total/fps:.2f}s). -> output/SHOTLIST.md")


if __name__ == "__main__":
    main()
