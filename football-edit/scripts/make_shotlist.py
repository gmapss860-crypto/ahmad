#!/usr/bin/env python3
"""STEP 4 - editing plan -> work/shotlist.json + output/SHOTLIST.md
Every cut / flash / text-drop is placed on the beat map (snapped to the real kick/snare transient when one is
within 35 ms, else to the grid) and rounded to a 60 fps frame. Cut speed follows the song's energy:
low = 1 cut/bar, mid = every 2 beats, high = every beat, last bar of a build-up = every 1/2 beat."""
import os, random, bisect
import numpy as np
from common import *

REF = {"punch": [3, 4], "whip": [3, 9], "flash": [3, 7, 8], "invert": [7], "shake": [3], "bw": [7, 8], "slowmo": [2, 9],
       "drift": [2, 9], "photo": [1, 5], "behind": [1], "end": [3], "ca": [3], "glow": [2, 9]}
TEXT_REF = {"impact": 4, "red": 4, "lyric": 8, "3d": 1, "drop": 9}


def main():
    ap = base_parser(__doc__); a = ap.parse_args(); P = Project(a.project)
    cfg, bm, inv = P.config(), P.load("beatmap.json"), P.load("inventory.json")
    rnd = random.Random(cfg.get("seed", 7)); fps = int(os.environ.get("EDIT_FPS", cfg.get("fps", FPS)))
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
        tags = {t: set(v) for t, v in cfg.get("tags", {}).items()}
        fixed = set()
        for name, idxs in cfg["pool"].items():
            sj = P.load(f"shots_{name}.json"); sfps = sj["fps"]
            clip = next(c for c in clips if c["name"] == name)
            for k in idxs:
                if f"{name}:{k}" in fixed: continue
                if isinstance(k, str) and k[0] == "t": a_, b_ = [float(v) * sfps for v in k[1:].split("-")]; k_is_f = True   # "t11.35-12.30" = explicit range in seconds
                else: a_, b_ = sj["fine"][int(k[1:])] if isinstance(k, str) else sj["shots"][k]
                pieces = [[a_, b_]]   # "f6" = fine segment 6
                if not isinstance(k, str) and (b_ - a_) / sfps > 1.2:   # long shot that hides a soft cut: split on the colour-histogram cuts (pieces >= 0.6 s only)
                    cand = [[max(x, a_), min(y, b_)] for x, y in sj.get("fine", []) if y > a_ + 1 and x < b_ - 1]; merged = []
                    for p in cand:
                        if merged and (p[1] - p[0]) / sfps < 0.6: merged[-1][1] = p[1]
                        else: merged.append(p)
                    if len(merged) > 1 and (merged[0][1] - merged[0][0]) / sfps < 0.6: merged[1][0] = merged[0][0]; merged.pop(0)
                    if len(merged) > 1 and all((p[1] - p[0]) / sfps >= 0.6 for p in merged): pieces = merged
                for j, (x_, y_) in enumerate(pieces):
                    sources[(name, k, j)] = {"c": clip, "s": x_ / sfps, "e": y_ / sfps, "ptr": x_ / sfps, "name": name, "k": k, "n": 0}
        def fixed_slot(item):   # hand-placed shot: {"clip": "v1", "start": 28.4, "end": 30.05, "beats": 4, "speed": 0.7, "freeze": false}
            clip = next(c for c in clips if c["name"] == item["clip"]); spd = item.get("speed", 1.0)
            fr = bool(item.get("freeze"))
            return clip, item["start"], spd, list(item.get("fx", [])), fr, item.get("end", item["start"] + 0.2)
        ts, te = cfg.get("trim_start", 0.06), cfg.get("trim_end", 0.04)
        Q = 4  # quanta per beat -> 16th notes
        qdur = T / Q
        cuts, curated, cur, last_key, last_src = [0], [], 0, None, None
        nq = nbeats * Q
        info = {0: (True, 0.0)}
        outro_q = sum(int(x["beats"] * Q) for x in cfg.get("outro", []))
        def put_fixed(item):
            nonlocal cur
            c_, st_, spd_, fx_, fr_, lim_ = fixed_slot(item); d_ = int(item["beats"] * Q)
            if cur > 0:
                t, hit = snap(tbeat(cur / Q)); f = frame(t); cuts.append(f); info[f] = (hit, cur / Q)
            curated.append((c_, st_, spd_, fx_, fr_, lim_)); cur += d_
        for item in cfg.get("intro", []): put_fixed(item)
        main_end = nq - outro_q; rewound_at = -1; nmain = 0; reused = 0; prev_q = 0
        impact_q = sorted({int(round(bt * Q)) for bt in cfg.get("impact_beats", [])})
        while cur < main_end:
            bar = bar_of(cur / Q); nxt_bar = bar_of(min(cur / Q + 4, nbeats - 1))
            pc = cfg.get("pace", {"low": 8, "mid": 8, "high": 4, "drop": 4, "build": 4})   # quanta (16ths) per shot: 8 = 2 beats
            if bar["build"] and nxt_bar["drop"]: d = pc["build"]
            elif bar["drop"]: d = pc["drop"]
            elif bar["level"] == "high": d = 8 if int(cur // (4 * Q)) % 4 == 3 else pc["high"]
            elif bar["level"] == "mid": d = pc["mid"]
            else: d = pc["low"]
            if isinstance(d, list): d = d[nmain % len(d)]
            d = min(d, main_end - cur)
            if d < 1: break
            if curated and d <= 4 and prev_q and not curated[-1][3] and any(cur <= q < cur + d for q in impact_q) and not (curated[-1][4]):
                c_, st_, spd_, fx_, fr_, lim_ = curated[-1]    # impact frame: freeze the last frame of the previous shot, black & white + punch (no new footage)
                last_t = st_ + prev_q * qdur * spd_ - 0.04
                t, hit = snap(tbeat(cur / Q)); f = frame(t); cuts.append(f); info[f] = (hit, cur / Q)
                curated.append((c_, min(last_t, lim_ - 0.03), 1.0, ["bw", "punch_big"], True, lim_)); cur += d; prev_q = 0; nmain += 1
                continue
            best, bs = None, -1e9
            for key, src in sources.items():
                nat = src["e"] - src["s"]; ts_, te_ = min(ts, 0.25 * nat), min(te, 0.15 * nat)
                if nat < cfg.get('min_shot', 0.7): continue
                first = src["ptr"] <= src["s"] + 1e-6
                avail = src["e"] - te_ - (src["ptr"] + (ts_ if first else 0.0))
                qmax = int(avail / (qdur * cfg.get('min_speed', 0.5)) + (0.4 if first and src["n"] == 0 else 0))
                if qmax < 1: continue
                fit = min(qmax, d); frz = False
                key_ = f"{src['name']}:{src['k']}"
                if d >= 8 and qmax < d and key_ in tags.get("calm", ()) and src["n"] == 0 and (src["e"] - src["s"]) >= 0.45:   # calm still-like shot: hold it
                    fit, frz = d, True
                d_eff = d      # tiny flash shots are meant to be 1/16-note accents
                sc = -7.0 * (d_eff - min(fit, d_eff)) - (1.0 if frz else 0)
                want = "calm" if bar["level"] == "low" else ("hype" if bar["level"] == "high" else None)
                if want and key_ in tags.get(want, ()): sc += 2.5
                if want == "calm" and key_ in tags.get("hype", ()): sc -= 1.5
                if want == "hype" and key_ in tags.get("calm", ()): sc -= 1.5
                sc += 0 - 0.35 * max(0, qmax - d) + rnd.random() * 0.8
                if src["name"] == last_src: sc -= 2.5
                if d <= 2 and src["name"] == "v3": sc += 3
                if d >= 8 and src["name"] == "v1": sc += 0.0
                sc += 4.0 if not src.get("seen") else -2.2 * src["n"]   # touch every pooled shot before any gets reused
                if nmain - src.get("last_n", -99) < 7: sc -= 9.0        # never the same scene twice within ~7 shots
                if sc > bs: bs, best = sc, (key, src, fit, frz)
            if (best is None or best[2] < max(1, d // 2)) and rewound_at != cur:   # pool (nearly) exhausted -> second pass
                for src in sources.values(): src["ptr"] = src["s"]; src["n"] += 1
                rewound_at = cur; reused += 1; print(f"  WARNING: source pool exhausted at quantum {cur}: footage repeats from here")
                continue
            if best is None: break
            key, src, fit, frz = best
            nat = src["e"] - src["s"]; ts_, te_ = min(ts, 0.25 * nat), min(te, 0.15 * nat)
            first = src["ptr"] <= src["s"] + 1e-6
            st = src["ptr"] + (ts_ if first else 0.0)
            avail = src["e"] - te_ - st
            spd = min(1.0, max(cfg.get('min_speed', 0.5), avail / (fit * qdur)))      # a shot a hair too short is played slightly slower, never padded
            if avail > fit * qdur * 2.2 and src["n"] == 0 and first:
                st += (avail - fit * qdur) * 0.3  # long shot: skip the settle-in, keep the action
            src["ptr"] = st + fit * qdur * spd; src["n"] += 1; src["seen"] = True; last_src = src["name"]; src["last_n"] = nmain
            t, hit = snap(tbeat(cur / Q)); f = frame(t)
            if cur > 0: cuts.append(f); info[f] = (hit, cur / Q)
            if frz: st = src["s"] + 0.3 * (src["e"] - src["s"]); spd = 1.0     # early in the shot: the end often holds the next scene
            curated.append((src["c"], st, spd, [], frz, src["e"] - te_))
            cur += fit; nmain += 1; prev_q = fit
        for item in cfg.get("outro", []): put_fixed(item)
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
        extra = []; s = {"i": i, "f0": f0, "f1": f1, "frames": f1 - f0, "t": round(t0, 4), "dur": round(dur, 4),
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
                c, st, spd, extra, frz, lim = curated[i]; slow = False; s["freeze"] = frz
            else:
                c, st, avail, sc = pick(L, want_high, prev_clip)
                prev_clip = c["name"]; used[c["name"]].append((st, st + min(L, avail)))
                spd = 0.5 if slow else 1.0
            s.update(kind="video", src=c["file"], src_name=c["name"], src_in=round(st, 3), speed=round(spd, 3), src_w=c["w"], src_h=c["h"], **({"src_out": round(lim, 3)} if curated else {}))
            if slow: s["fx"].append("slowmo"); s["ref"] += REF["slowmo"]
        # effects, driven by the music
        fx = s["fx"]; manual = bool(extra)
        if manual: fx.extend(extra); s["ref"] += REF["drift"] + [9]
        elif i == 0: fx.append("punch_big"); s["ref"] += REF["punch"]
        elif bar["drop"] and (f0 == min(cuts[1:], key=lambda f: abs(f - frame(bm["downbeats"][bar["bar"]])))):
            fx += ["flash_soft", "punch_big"]; s["ref"] += REF["flash"]
        elif lvl == "high" and hit:
            fx.append("punch"); s["ref"] += REF["punch"]
            if i % 6 == 0: fx.append("flash_soft"); s["ref"] += REF["flash"]
        elif lvl != "high" and i > 0 and not manual and (f1 - f0) >= 0.6 * fps:
            dn = int(round(cfg.get("dissolve", {"low": 0.22, "mid": 0.12}).get(lvl, 0) * fps))   # calm sections melt into each other (cross-dissolve)
            if dn: s["dissolve"] = dn - dn % 2
        if cfg.get("bw_pre_drop", True) and bar["build"] and bar_of(beatpos + 4)["drop"] and not is_photo and not manual:
            fx.append("bw"); s["ref"] += REF["bw"]
        if not fx and lvl != "high" and not is_photo: fx.append("drift"); s["ref"] += REF["drift"]
        s["ref"] = sorted(set(s["ref"]))
        shots.append(s)
    hd = int(round(cfg.get("dissolve", {}).get("high", 0) * fps)); hd -= hd % 2
    if hd:
        for s_ in shots:
            if s_["level"] == "high" and s_["i"] > 0 and s_["kind"] == "video" and "dissolve" not in s_ and s_["frames"] >= 4 * hd \
               and not set(s_["fx"]) & {"flash_soft", "punch_big", "whip", "invert", "bw", "fadeout", "end"} and s_["i"] < len(shots) - 1:
                s_["dissolve"] = hd
    for kind, key in (("bw", "bw"), ("invert", "invert"), ("whips", "whip")):   # video_6: contrast shots between the main clips
        for bt in (cfg.get("whips", []) if kind == "whips" else cfg.get("contrast", {}).get(kind, [])):
            f_ = frame(snap(tbeat(bt))[0]); cand = [s_ for s_ in shots if s_["f0"] >= f_ - 2 and s_["kind"] == "video"]
            if cand:
                s_ = cand[0]; s_["fx"] = [x for x in s_["fx"] if x not in ("flash_soft",)] + [key]; s_.pop("dissolve", None); s_["ref"] = sorted(set(s_["ref"] + REF[key]))
    # ---- transitions between clips (video_2 / video_6): directional whip, white flash, split-wipe; no cross-dissolves ----
    def shot_at(bt, after=-2):
        f_ = frame(snap(tbeat(bt))[0]); c_ = [s_ for s_ in shots if s_["f0"] >= f_ + after and s_["kind"] == "video" and s_["i"] > 0]; return c_[0] if c_ else None
    for n_, bt in enumerate(cfg.get("transitions", {}).get("whip", [])):
        s_ = shot_at(bt)
        if s_:
            dr = 1 if n_ % 2 == 0 else -1; s_["fx"] = [x for x in s_["fx"] if x not in ("punch",)] + ["whip"]; s_["wd"] = dr; prev_ = shots[s_["i"] - 1]
            if prev_["kind"] == "video": prev_["fx"] = prev_["fx"] + ["whip_out"]; prev_["wd"] = dr
            s_.pop("dissolve", None)
    for bt in cfg.get("transitions", {}).get("flash", []):
        s_ = shot_at(bt)
        if s_: s_["fx"] = [x for x in s_["fx"] if x != "flash_soft"] + ["flash"]
    sp = int(round(cfg.get("split_s", 0.16) * fps)); sp -= sp % 2
    for bt in cfg.get("transitions", {}).get("split", []):
        s_ = shot_at(bt)
        if s_ and s_["frames"] >= 3 * sp and shots[s_["i"] - 1]["frames"] >= 3 * sp: s_["dissolve"] = sp; s_["tr"] = "split"
    for bt in cfg.get("impacts", []):
        s_ = shot_at(bt)
        if s_ and s_["frames"] <= 0.8 * fps and shots[s_["i"] - 1]["kind"] == "video" and not shots[s_["i"] - 1].get("ramp"):
            pv = shots[s_["i"] - 1]; last_t = pv["src_in"] + pv["frames"] / fps * pv["speed"] - 0.04
            lim = pv.get("src_out", last_t + 0.1)
            s_.update(src_name=pv["src_name"], src=pv["src"], src_w=pv["src_w"], src_h=pv["src_h"], src_in=round(min(last_t, lim - 0.03), 3), speed=1.0, freeze=True)
            s_["src_out"] = round(lim, 3); s_["fx"] = [x for x in s_["fx"] if x not in ("whip", "whip_out", "drift")] + ["bw", "punch_big"]; s_.pop("dissolve", None)
    def _swap(old, new):   # "clip@t" or "clip@t#n" (nth occurrence) -> "clip@t": may change source clip
        nth = int(old.split("#")[1]) if "#" in old else 1; oc, ot = old.split("#")[0].split("@"); nc, nt = new.split("@")
        hits = [x for x in shots if x.get("src_name") == oc and abs(x.get("src_in", -9) - float(ot)) < 0.05]
        if len(hits) < nth: return
        tgt = hits[nth - 1]; ref = next((x for x in shots if x.get("src_name") == nc), None)
        if ref is None: return
        for k in ("src_name", "src", "src_w", "src_h"): tgt[k] = ref[k]
        tgt["src_in"] = float(nt); tgt["src_out"] = float(nt) + tgt["frames"] / fps + 0.5
    for old, new in cfg.get("swap_src", {}).items(): _swap(old, new)
    # ---- beat-driven animation: every cut gets the animation that matches the strength of the hit under it ----------
    try:
        bj = json.load(open("work/beats.json"))["beats"]
    except Exception as e_: bj = []; print("no beats.json:", e_)
    if bj:
        ons = np.array([o["t"] for o in bj]); cls = [o["class"] for o in bj]; last_flash = -9.0; n_flash = 0; fcur = 0
        for s_ in shots:
            ts = fcur / fps; fcur += s_["frames"]
            if s_["kind"] != "video" or s_.get("freeze") or ts < 0.2: continue
            k_ = int(np.argmin(np.abs(ons - (ts + t_start)))); near = abs(ons[k_] - (ts + t_start)) < 0.07; c_ = cls[k_] if near else "soft"
            fx_ = [x for x in s_["fx"] if x not in ("punch", "punch_big", "recoil")]
            if c_ == "hard":
                fx_ += ["punch_big", "recoil"]
                if ts - last_flash > 2.6 and n_flash < 8 and "flash" not in fx_: fx_.append("flash"); last_flash = ts; n_flash += 1
            elif c_ == "medium": fx_.append("punch")
            s_["fx"] = fx_; s_["beat_class"] = c_
    try:   # measured exposure (work/luma.json from the previous render): adaptive per-shot lift of dark scenes
        import math as _m
        lum = json.load(open("work/luma_by_src.json"))
        for i_, s_ in enumerate(shots):
            l_ = lum.get(f"{s_.get('src_name')}@{round(s_.get('src_in', 0), 1)}") or lum.get(f"{s_.get('src_name')}@*")
            if l_ and l_ < 0.30 and s_["kind"] == "video": s_["gam"] = round(min(1.5, _m.log(l_) / _m.log(0.30)), 3)
    except Exception as e_: print("no luma map:", e_)
    for bt, new in cfg.get("swap_beat", {}).items():   # replace whatever sits on a beat with a chosen source segment ("clip@t" or "clip@txSPEED")
        s_ = shot_at(float(bt)); new, _, sp_ = new.partition("x"); nc, nt = new.split("@"); ref = next((x for x in shots if x.get("src_name") == nc), None)
        if s_ and ref:
            for k in ("src_name", "src", "src_w", "src_h"): s_[k] = ref[k]
            s_["src_in"] = float(nt); s_["speed"] = float(sp_) if sp_ else s_["speed"]; s_["src_out"] = float(nt) + s_["frames"] / fps * s_["speed"] + 0.4
            s_["gam"] = 1.2
    for kind, bts in cfg.get("scene_grade", {}).items():   # per-scene colour: warm / cool
        for bt in bts:
            s_ = shot_at(bt)
            if s_ and not s_.get("freeze") and "bw" not in s_["fx"]: s_["fx"] = s_["fx"] + [kind]
    for bt in cfg.get("stutter", []):   # impact micro-loop on a drop (first 5 frames repeat twice)
        s_ = shot_at(bt)
        if s_: s_["fx"] = s_["fx"] + ["stutter"]
    for bt in cfg.get("ramps", []):     # speed ramp: normal speed, then eases down to ~0.45x
        s_ = shot_at(bt)
        if s_ and not s_.get("freeze") and s_["speed"] >= 0.9:
            d_ = s_["frames"] / fps; f_ = cfg.get("ramp_to", 2.2); t1 = 0.42 * d_; x = (d_ - t1) * 2 / (f_ + 1); c_ = (f_ - 1) / (2 * x)
            s_["ramp"] = {"t1": round(t1, 4), "c": round(c_, 5)}; s_["speed"] = 1.0
    for s_ in shots:
        if s_["kind"] == "video" and s_.get("ramp") and not s_.get("freeze"): s_["interp"] = "mci"   # tween only where time is stretched hard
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
    graphics = []
    for bt in cfg.get("wipes", []):   # white split-wipe on the first cut at/after this beat
        f_ = frame(snap(tbeat(bt))[0]); cand = [s_["f0"] for s_ in shots if s_["f0"] >= f_ - 3 and s_["i"] > 0]
        if cand: graphics.append({"type": "wipe", "f0": cand[0], "f1": cand[0] + int(0.3 * fps), "args": {}}); [s_.pop("dissolve", None) for s_ in shots if s_["f0"] == cand[0]]
    for item in cfg.get("graphics", []):
        t0_, _ = snap(tbeat(item["at"])); t1_, _ = snap(tbeat(min(item["at"] + item["dur"], nbeats)))
        graphics.append({"type": item["type"], "f0": frame(t0_), "f1": min(frame(t1_), total), "args": item.get("args", {})})
    if curated:
        sec = {}
        for sh_ in shots:
            if sh_["kind"] == "video": sec[sh_["src_name"]] = sec.get(sh_["src_name"], 0) + sh_["dur"]
        for name, idxs in cfg["pool"].items():
            sj = P.load(f"shots_{name}.json"); allc = len(sj["shots"])
            rng = lambda k: [float(v) * sj["fps"] for v in k[1:].split("-")] if isinstance(k, str) and k[0] == "t" else (sj["fine"][int(k[1:])] if isinstance(k, str) else sj["shots"][k])
            touched = {k for k in idxs if any(rng(k)[0] / sj["fps"] - 0.01 <= x["src_in"] <= rng(k)[1] / sj["fps"] for x in shots if x.get("src_name") == name)}
            print(f"  {name}: {len(touched)}/{len(idxs)} pooled shots used ({len(touched)/allc:.0%} of all {allc} shots in the video), {sec.get(name,0):.1f}s on screen")
    out = {"fps": fps, "total_frames": total, "t_start": round(t_start, 4), "t_end": round(t_end, 4), "audio": bm["audio"],
           "bpm": bm["bpm"], "shots": shots, "texts": texts, "graphics": graphics, "beat_s": T, "photos": {p["name"]: p for p in photos}}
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
