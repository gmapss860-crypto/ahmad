#!/usr/bin/env python3
"""STEP 5 - build the edit from work/shotlist.json with FFmpeg only (free, local).
 1. every shot -> frame-exact segment (zoom/punch, whip blur, shake, flash, invert, B/W, slow-mo)
 2. segments concatenated losslessly
 3. one final pass: text drops + grade (warm amber, contrast, glow, vignette, grain) + music mux
Only your own footage/photos/cutouts are used. Text only comes from config/edit.json."""
import graphics, hashlib, json, math, re, subprocess, textwrap
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from common import *

FONT_FALLBACKS = ["/usr/share/fonts/opentype/inter/Inter-Black.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def font_path(P, cfg):
    for c in [P.root / cfg.get("font", ""), *(P.root / "assets/fonts").glob("*.[to]tf")] + [Path(f) for f in FONT_FALLBACKS]:
        if c.is_file(): return str(c)
    raise SystemExit("no font found: drop a bold .ttf/.otf into assets/fonts/")


# ------------------------------------------------------------------ graphics (Pillow) ---------------------------
def cover(im, w, h):
    s = max(w / im.width, h / im.height); im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def shadowed(layer, canvas, cx, cy, blur=34, off=26, alpha=150):
    a = layer.getchannel("A").point(lambda v: v * alpha // 255)
    pad = blur * 3
    sh = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 255), (pad, pad), a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    canvas.alpha_composite(sh, (int(cx - sh.width / 2), int(cy - sh.height / 2 + off)))
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def make_card(P, shot, photos, W, H, S=1.2):
    CW, CH = math.ceil(W * S / 2) * 2, math.ceil(H * S / 2) * 2
    key = hashlib.md5(json.dumps([shot["layers"], shot["tilt"], shot["kind"], CW, CH]).encode()).hexdigest()[:10]
    out = P.work / "cards" / f"{key}.png"
    if out.exists(): return out, None
    out.parent.mkdir(exist_ok=True)
    first = Image.open(photos[shot["layers"][0]]["file"]).convert("RGB")
    bg = cover(first, CW, CH).filter(ImageFilter.GaussianBlur(40 * CW / 1080))
    bg = ImageEnhance.Brightness(bg).enhance(0.38).convert("RGBA")
    if shot["kind"] == "behind":
        full = cover(first, CW, CH).convert("RGBA")
        cut = photos[shot["layers"][0]].get("cutout")
        cimg = None
        if cut:
            c = Image.open(cut).convert("RGBA"); sc = max(CW / c.width, CH / c.height)
            c = c.resize((math.ceil(c.width * sc), math.ceil(c.height * sc)), Image.LANCZOS)
            x, y = (c.width - CW) // 2, (c.height - CH) // 2; cimg = c.crop((x, y, x + CW, y + CH))
        full.save(out); cp = out.with_name(out.stem + "_cut.png"); (cimg or Image.new("RGBA", (CW, CH))).save(cp)
        return out, cp
    pos = [(0, 0, 1.0, 0), (0.17, -0.15, 0.82, 5), (-0.18, 0.17, 0.78, -6)]
    n = len(shot["layers"])
    for k, name in enumerate(shot["layers"]):
        dx, dy, sc, rot = pos[(n - 1 - k) if n > 1 else 0] if n > 1 else pos[0]
        ph = Image.open(photos[name]["file"]).convert("RGB")
        mw, mh = CW * 0.74 * sc, CH * 0.62 * sc
        r = min(mw / ph.width, mh / ph.height); ph = ph.resize((max(2, int(ph.width * r)), max(2, int(ph.height * r))), Image.LANCZOS)
        b = int(CW * 0.014)
        fr = Image.new("RGBA", (ph.width + 2 * b, ph.height + 2 * b), (245, 243, 238, 255)); fr.paste(ph, (b, b))
        fr = fr.rotate(shot["tilt"] + rot, expand=True, resample=Image.BICUBIC)
        shadowed(fr, bg, CW / 2 + dx * CW * 0.5, CH / 2 + dy * CH * 0.5, blur=int(CW * 0.03), off=int(CW * 0.022))
    # soft vignette
    v = Image.radial_gradient("L").resize((CW, CH)); v = v.point(lambda p: int(p * 0.85))
    bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (CW, CH), 0),) * 3 + (v,)))
    bg.convert("RGB").save(out)
    return out, None


def make_text(P, cfg, t, W, H):
    key = hashlib.md5(json.dumps([t["word"], t["style"], t["rot"], W]).encode()).hexdigest()[:10]
    out = P.work / "text" / f"{key}.png"
    if out.exists(): return out
    out.parent.mkdir(exist_ok=True)
    style, word = t["style"], t["word"]
    word = word if style == "lyric" else word.upper()
    fp = font_path(P, cfg); maxw = W * (0.9 if style != "lyric" else 0.8)
    size = int(H * (0.085 if style == "lyric" else 0.16))
    lines = [word] if style == "lyric" or len(word) < 9 else textwrap.wrap(word, 9) if " " in word else [word]
    while True:
        f = ImageFont.truetype(fp, size)
        w = max(f.getbbox(l)[2] - f.getbbox(l)[0] for l in lines)
        if w <= maxw or size < 24: break
        size = int(size * 0.94)
    pad = int(size * 0.5); lh = int(size * 1.02)
    cw, ch = int(w + 2 * pad), int(lh * len(lines) + 2 * pad)
    img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    def draw_lines(d, ox, oy, fill, stroke=0, sfill=None):
        for i, l in enumerate(lines):
            bb = f.getbbox(l); d.text(((cw - (bb[2] - bb[0])) / 2 - bb[0] + ox, pad + i * lh + oy - bb[1] * 0 ), l, font=f, fill=fill,
                                      stroke_width=stroke, stroke_fill=sfill)
    d = ImageDraw.Draw(img)
    if style == "3d":
        depth = int(size * 0.09)
        for k in range(depth, 0, -1):
            g = 120 + int(100 * (1 - k / depth)); draw_lines(d, k * 0.8, k, (g, g, g, 255))
        draw_lines(d, 0, 0, (255, 255, 255, 255))
    else:
        fill = {"red": (225, 6, 0, 255), "impact": (255, 255, 255, 255), "lyric": (245, 245, 245, 255)}.get(style, (255, 255, 255, 255))
        if style != "lyric": draw_lines(d, 0, 0, fill, stroke=max(3, int(size * 0.055)), sfill=(0, 0, 0, 255))
        else: draw_lines(d, 0, 0, fill, stroke=max(2, int(size * 0.03)), sfill=(0, 0, 0, 200))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 170), (int(size * 0.02), int(size * 0.05)), img.getchannel("A"))
    sh = sh.filter(ImageFilter.GaussianBlur(size * 0.05)); sh.alpha_composite(img)
    sh = sh.rotate(t["rot"] if style != "lyric" else 0, expand=True, resample=Image.BICUBIC)
    sh.save(out)
    return out


# ------------------------------------------------------------------ segments ---------------------------------
def zexpr(fx, d):
    z = ["1"]
    if "whip" in fx: z.append("0.13*pow(max(0,1-t/0.12),2)")
    if "whip_out" in fx: z.append(f"0.13*pow(clip((t-({d:.4f}-0.12))/0.12,0,1),2)")
    if "drift" in fx: z.append(f"0.035*(3*pow(t/{d:.4f},2)-2*pow(t/{d:.4f},3))")   # eased (smoothstep) push-in
    if "punch" in fx: z.append("0.12*pow(max(0,1-t/0.14),3)")
    if "punch_big" in fx: z.append("0.25*pow(max(0,1-t/0.30),3)")
    if "invert" in fx: z.append("0.20*pow(max(0,1-t/0.20),3)")
    return "+".join(z)


def post_chain(s, W, H, d, focus):
    fx = set(s["fx"])
    K = 2   # supersample: scale/crop run on a 2x canvas so zoom steps are sub-pixel after the final downscale (no jitter)
    W0, H0 = W, H; W, H = W * K, H * K
    ox = f"(iw-{W})*{focus}"; oy = f"(ih-{H})/2"
    if "shake" in fx: ox += f"+{14*K}*sin(t*95)*pow(max(0,1-t/0.45),2)"; oy += f"+{10*K}*cos(t*83)*pow(max(0,1-t/0.45),2)"
    wd = s.get("wd", 1)
    if "whip" in fx: ox += f"+{wd}*{0.14*W:.1f}*pow(max(0,1-t/0.12),2)"
    if "whip_out" in fx: ox += f"-{wd}*{0.14*W:.1f}*pow(clip((t-({d:.4f}-0.12))/0.12,0,1),2)"
    nm = s.get("src_name"); pre = []
    bc = CFG.get("bottom_crop", {}).get(nm, 0)          # removes creator watermarks / UI strips along the bottom edge
    if bc: pre.append(f"crop=iw:trunc(ih*{1-bc}/2)*2:0:0")
    for bx in CFG.get("delogo", {}).get(nm, []):           # [x%, y%, w%, h%] of the source frame: creator names / UI bars
        sw, sh_ = s["src_w"], s["src_h"]
        x, y, w, h = int(sw * bx[0] / 100), int(sh_ * bx[1] / 100), int(sw * bx[2] / 100), int(sh_ * bx[3] / 100)
        pre.append(f"delogo=x={max(x,2)}:y={max(y,2)}:w={min(w, sw-x-3)}:h={min(h, sh_-y-3)}")
    if s.get("crop_pre"): pre.append("crop={}:{}:{}:{}".format(*s["crop_pre"]))   # after delogo: its coordinates are in full-frame space
    if CFG.get("source_filter", {}).get(nm): pre.append(CFG["source_filter"][nm])
    f = pre + [f"scale=w='trunc(max({W}/iw,{H}/ih)*iw*({zexpr(fx, d)})/2)*2':h='trunc(max({W}/iw,{H}/ih)*ih*({zexpr(fx, d)})/2)*2':eval=frame:flags=lanczos",
         f"crop={W}:{H}:x='{ox}':y='{oy}'", f"scale={W0}:{H0}:flags=lanczos"]
    W, H = W0, H0
    if nm and CFG.get("sharpen", 0): f.append(f"unsharp=5:5:{CFG['sharpen']}:5:5:0")
    if "whip" in fx:
        f += [f"avgblur=sizeX={int(W*0.060)}:sizeY=1:enable='lt(t,0.035)'", f"avgblur=sizeX={int(W*0.030)}:sizeY=1:enable='between(t,0.035,0.075)'",
              f"avgblur=sizeX={int(W*0.012)}:sizeY=1:enable='between(t,0.075,0.115)'"]
    if "whip_out" in fx:
        f += [f"avgblur=sizeX={int(W*0.012)}:sizeY=1:enable='between(t,{d-0.115:.4f},{d-0.075:.4f})'", f"avgblur=sizeX={int(W*0.030)}:sizeY=1:enable='between(t,{d-0.075:.4f},{d-0.035:.4f})'",
              f"avgblur=sizeX={int(W*0.060)}:sizeY=1:enable='gte(t,{d-0.035:.4f})'"]
    if "ca" in fx: f.append("rgbashift=rh=6:bh=-6:enable='lt(t,0.12)'")
    if "invert" in fx: f.append("negate=enable='lt(t,0.05)'")
    if "cool" in fx: f.append("colorbalance=rs=-0.07:gs=0.0:bs=0.10:rm=-0.05:bm=0.06:rh=-0.03:bh=0.04,eq=saturation=0.92")
    if "warm" in fx: f.append("colorbalance=rs=0.05:bs=-0.06:rm=0.07:bm=-0.07:rh=0.06:bh=-0.04,eq=saturation=1.08:contrast=1.04")
    if "bw" in fx: f.append("hue=s=0,eq=contrast=1.15:brightness=-0.02")
    br = []
    if "flash" in fx: br.append("0.85*max(0,1-t/0.09)")
    if "flash_soft" in fx: br.append("0.45*max(0,1-t/0.07)")
    if "end" in fx: br.append(f"0.92*clip((t-({d:.4f}-0.067))/0.067,0,1)")
    if br: f.append(f"eq=brightness='{'+'.join(br)}':eval=frame")
    if "fadein" in fx: f.append("fade=t=in:st=0:d=0.7")
    if "fadeout" in fx: f.append(f"fade=t=out:st={max(d-1.0,0):.3f}:d=1.0")
    f.append("setsar=1")
    return ",".join(f)


def detect_bars(path, st, length):
    """Some source shots are letterboxed inside the original edit; find the real picture area of this shot."""
    out = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(max(st, 0)), "-t", str(max(min(length, 0.3), 0.05)), "-i", str(path),
                          "-vf", "cropdetect=limit=22:round=2:reset=0", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", out)
    return tuple(map(int, m[-1])) if m else None


def render_segment(P, cfg, sl, s, W, H, fps, photos, hres):
    d = s["frames"] / fps
    if s["kind"] == "video" and not s.get("freeze") and "bars" not in s:
        sp = P.work / "clips" / (s["src_name"] + ".mp4")
        bx = detect_bars(sp if sp.exists() else s["src"], s["src_in"], d * s["speed"])
        if bx and bx[1] < s["src_h"] * 0.93 and bx[0] >= s["src_w"] * 0.8 and bx[1] > 100: s["crop_pre"] = list(bx)   # real bars only (>=7 % of height)
        s["bars"] = True
    key = hashlib.md5(json.dumps([{k: v for k, v in s.items() if k != "dissolve"}, W, H, cfg.get("focus_x")], sort_keys=True).encode()).hexdigest()[:12]
    final = P.work / "seg" / f"{s['i']:03d}_{key}.mp4"
    if final.exists() and final.stat().st_size > 1000: return final
    final.parent.mkdir(exist_ok=True)
    out = final.with_name(final.stem + ".part.mp4")      # written under a temp name: a crashed run can never leave a half segment behind
    enc = ["-frames:v", s["frames"], "-an", "-r", fps, "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", out]
    focus = cfg.get("focus_by_clip", {}).get(s.get("src_name"), cfg.get("focus_x", 0.5))
    if s["kind"] == "video":
        src = P.work / "clips" / (s["src_name"] + ".mp4")
        src = src if src.exists() else Path(s["src"])
        if s.get("freeze"):   # still-like hold: one frame, slow push-in
            vf = f"fps={fps},trim=end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d+1:.2f}," + post_chain(s, W, H, d, focus)
        else:
            if s.get("ramp"):
                rp = s["ramp"]; stretch = f"setpts='(T+if(gt(T,{rp['t1']}),{rp['c']}*pow(T-{rp['t1']},2),0))/TB'"
            else: stretch = f"setpts=PTS/{s['speed']}"
            tw = f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if s.get("interp") == "mci" else f"fps={fps}"
            sm = f"fps=30,{stretch},{tw}"
            if "stutter" in s["fx"]: sm += ",loop=loop=2:size=10:start=0"
            vf = sm + "," + post_chain(s, W, H, d, focus) + ",tpad=stop_mode=clone:stop_duration=2"
        tlen = d * (1.0 if s.get("ramp") else s["speed"]) + 0.5
        if "src_out" in s: tlen = max(0.05, min(tlen, s["src_out"] - s["src_in"]))   # never read into the next scene; last frame is held instead
        run(["ffmpeg", "-y", "-v", "error", "-ss", s["src_in"], "-t", tlen, "-i", src, "-vf", vf] + enc)
    else:
        card, cut = make_card(P, s, photos, W, H)
        ins = ["-loop", "1", "-framerate", fps, "-t", d + 0.2, "-i", card]
        if s["kind"] == "behind":
            t = {"word": s["behind_word"], "style": "3d", "rot": 0}
            tp = make_text(P, cfg, t, W * 1.2, H * 1.2)
            ins += ["-loop", "1", "-framerate", fps, "-t", d + 0.2, "-i", tp, "-loop", "1", "-framerate", fps, "-t", d + 0.2, "-i", cut]
            fc = (f"[1:v]format=rgba,scale=w='trunc(iw*(1+0.18*pow(max(0,1-t/0.3),3))/2)*2':h=-2:eval=frame[tx];"
                  f"[0:v][tx]overlay=x='(W-w)/2':y='H*0.36-h/2':eval=frame[a];[a][2:v]overlay=0:0[b];[b]{post_chain(s, W, H, d, 0.5)}[o]")
            run(["ffmpeg", "-y", "-v", "error"] + ins + ["-filter_complex", fc, "-map", "[o]"] + enc)
        else:
            run(["ffmpeg", "-y", "-v", "error"] + ins + ["-vf", post_chain(s, W, H, d, 0.5)] + enc)
    n = run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", out]).stdout.strip()
    if n != str(s["frames"]): raise SystemExit(f"shot {s['i']+1}: expected {s['frames']} frames, got {n}")
    out.replace(final)
    return final


# ------------------------------------------------------------------ main ---------------------------------------
CFG = {}


def assemble(P, sl, segs, W, H, fps, base):
    """hard cuts are joined losslessly; every shot with s['dissolve']=n melts out of the previous one: the frames around
    the cut (n/2 either side, the outgoing shot frozen on its last frame, the incoming on its first) are cross-faded."""
    shots = sl["shots"]; n = len(shots); parts = []
    enc = ["-an", "-r", fps, "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p"]
    tmp = P.work / "dis"; tmp.mkdir(exist_ok=True)
    hs = [shots[i].get("dissolve", 0) // 2 for i in range(n)]       # half length at the start of shot i
    for i in range(n):
        L = shots[i]["frames"]; h0 = hs[i]; h1 = hs[i + 1] if i + 1 < n else 0
        if h0 + h1 >= L: h0 = h1 = 0
        if i > 0 and hs[i]:
            hh = hs[i]; x = tmp / f"x{i:03d}_{hh}_{segs[i].stem}_{segs[i-1].stem}.mp4"
            if not x.exists():
                lp = shots[i - 1]["frames"]
                fc = (f"[0:v]trim=start_frame={lp-hh},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop={hh},fps={fps},settb=1/{fps}[a];"
                      f"[1:v]trim=end_frame={hh},setpts=PTS-STARTPTS,tpad=start_mode=clone:start={hh},fps={fps},settb=1/{fps}[b];"
                      f"[a][b]xfade=transition={'vertopen' if shots[i].get('tr') == 'split' else 'fade'}:duration={2*hh/fps:.5f}:offset=0,format=yuv420p,tpad=stop_mode=clone:stop=3[o]")
                t = x.with_suffix(".part.mp4")
                run(["ffmpeg", "-y", "-v", "error", "-i", segs[i - 1], "-i", segs[i], "-filter_complex", fc, "-map", "[o]", "-frames:v", 2 * hh] + enc + [t])
                t.replace(x)
            parts.append(x)
        if h0 or h1:
            b = tmp / f"b{i:03d}_{h0}_{h1}_{segs[i].stem}.mp4"
            if not b.exists():
                t = b.with_suffix(".part.mp4")
                run(["ffmpeg", "-y", "-v", "error", "-i", segs[i], "-vf", f"trim=start_frame={h0}:end_frame={L-h1},setpts=PTS-STARTPTS", "-frames:v", L - h0 - h1] + enc + [t])
                t.replace(b)
            parts.append(b)
        else: parts.append(segs[i])
    total = 0
    for p_ in parts:
        total += int(run(["ffprobe", "-v", "error", "-select_streams", "v", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", p_]).stdout.strip())
    if total != sl["total_frames"]: raise SystemExit(f"assembly has {total} frames, shotlist says {sl['total_frames']}")
    lst = P.work / "concat.txt"; lst.write_text("".join(f"file '{p_}'\n" for p_ in parts))
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])


def main():
    ap = base_parser(__doc__)
    ap.add_argument("--height", type=int, help="1920 (default) or 3840 for 4K; 960 for a quick preview")
    ap.add_argument("--hevc", action="store_true"); ap.add_argument("--preview", action="store_true")
    ap.add_argument("--name", default="football_edit")
    a = ap.parse_args(); P = Project(a.project); cfg = P.config(); sl = P.load("shotlist.json"); CFG.update(cfg)
    H = 960 if a.preview else (a.height or cfg.get("height", 1920)); W = int(round(H * 9 / 16 / 2) * 2); fps = sl["fps"]
    photos = sl["photos"]
    with ThreadPoolExecutor(4) as ex:
        segs = list(ex.map(lambda s: render_segment(P, cfg, sl, s, W, H, fps, photos, H), sl["shots"]))
    base = P.work / "base.mp4"; assemble(P, sl, segs, W, H, fps, base)
    # ---- final pass: text + grade + audio ----
    g = cfg.get("grade", {}); wm = g.get("warm", 0.3)
    gin, chains, last, nin = graphics.build(P, cfg, sl, W, H, fps, sl.get("beat_s", 0.6))
    inputs = ["-i", base] + gin
    # grade: deeper blacks (no grey haze), pitch-green pulled back a little, warm highlights, amber halation on the brights only
    gr = [f"eq=contrast={g.get('contrast',1.06)}:saturation={g.get('saturation',1.04)}",
          "curves=all='0/0 0.05/0.012 0.22/0.165 0.5/0.5 0.82/0.86 1/1'",
          f"colorbalance=gs={g.get('green_shadows',-0.03)}:gm={g.get('green_mids',-0.05)}:rs=0.01:bs=0.012:rm={0.05*wm:.3f}:bm={-0.05*wm:.3f}:rh={0.10*wm:.3f}:bh={-0.10*wm:.3f}"]
    tail = ",".join(gr)
    halo = g.get("halation", 0.0)
    if halo:
        sg = max(2, W // 90)
        tail += (f",split=2[g0][g1];[g1]curves=all='0/0 0.70/0 0.90/0.55 1/1',scale=iw/4:ih/4,gblur=sigma={sg},"
                 f"colorchannelmixer=rr=0.34:rg=0.33:rb=0.33:gr=0.19:gg=0.18:gb=0.18:br=0.04:bg=0.04:bb=0.04,scale={W}:{H}[hb];[g0][hb]blend=all_mode=screen:all_opacity={halo}")
    glow = g.get("glow", 0.0)
    if glow: tail += f",split=2[h0][h1];[h1]scale=iw/4:ih/4,gblur=sigma=5,scale={W}:{H},eq=brightness=-0.06[hz];[h0][hz]blend=all_mode=screen:all_opacity={glow}"
    tail += (",vignette=PI/6" if g.get("vignette", True) else "") + (f",noise=alls={g['grain']}:allf=t" if g.get("grain") else "") + ",format=yuv420p"
    chains.append(f"{last}{tail}[vout]")
    dur = sl["total_frames"] / fps
    inputs += ["-ss", sl["t_start"], "-t", dur, "-i", sl["audio"]]
    from sfx import make_sfx
    sfx_wav = P.work / "sfx.wav"; make_sfx(sl, sfx_wav); inputs += ["-i", sfx_wav]; si = nin + 1
    ai = nin; fo = 1.4 if cfg.get("ending") == "fade" else 0.08
    chains.append(f"[{ai}:a]aresample=48000[mus];[{si}:a]volume={cfg.get('sfx_gain',0.55)}[fx];[mus][fx]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={dur-fo:.3f}:d={fo}[aout]")
    codec = ["-c:v", "libx265", "-crf", "19", "-preset", "medium", "-tag:v", "hvc1", "-x265-params", f"vbv-maxrate={60 if H <= 1920 else 120}000:vbv-bufsize={120 if H <= 1920 else 240}000"] if a.hevc else \
            ["-c:v", "libx264", "-crf", "16" if not a.preview else "20", "-preset", ("medium" if H <= 1920 else "fast") if not a.preview else "veryfast", "-profile:v", "high",
             "-maxrate", f"{60 if H <= 1920 else 120}M", "-bufsize", f"{120 if H <= 1920 else 240}M"]
    out = P.output / f"{a.name}_{W}x{H}_{fps}fps.mp4"
    run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(chains), "-map", "[vout]", "-map", "[aout]",
         "-r", fps, *codec, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
         "-c:a", "aac", "-b:a", "320k", "-t", dur, "-movflags", "+faststart", out])
    print("done ->", out)


if __name__ == "__main__":
    main()
