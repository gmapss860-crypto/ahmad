"""extend the 24.3 s CapCut export to exactly 30.000 s: uniform 9:16 scale (no stretch), 5 action blocks at 0.7x (frame-exact, no warping),
finale freeze with slow push-in + reverb-tail audio so the music stays in sync with the picture"""
import subprocess, json, sys
SRC = "work/user/in.mp4"; OUT = sys.argv[1] if len(sys.argv) > 1 else "output/Olise_30s_1080p_60fps.mp4"
vdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", SRC]))
S = 0.70
segs = [(0, 2.30, 1), (2.30, 3.80, S), (3.80, 8.20, 1), (8.20, 9.90, S), (9.90, 11.80, 1), (11.80, 16.60, S), (16.60, 20.50, 1), "HOLD", (20.50, 22.00, 1), (22.00, vdur, S)]
slow_add = sum((b - a) * (1 / s - 1) for x in segs if x != "HOLD" for a, b, s in [x] if s != 1)
H = round(30.0 - vdur - slow_add, 4); print("slow adds", round(slow_add, 3), "hold", H)
fv, fa, vl, al = [], [], [], []; n = 0
for x in segs:
    if x == "HOLD":
        N = int(round(H * 60))
        fv.append(f"[0:v]trim=start=20.44:end=20.60,setpts=PTS-STARTPTS,select='eq(n,0)',scale=2160:3840:flags=lanczos,loop=loop={N}:size=1:start=0,trim=end_frame={N},setpts=N/60/TB,"
                  f"zoompan=z='1+0.05*(3*pow(on/{N},2)-2*pow(on/{N},3))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=60,format=yuv420p[v{n}]")
        fa.append(f"[0:a]atrim=start=20.15:end=20.50,asetpts=PTS-STARTPTS,aecho=0.85:0.9:180|330|520:0.55|0.4|0.3,apad=whole_dur={H},atrim=end={H},afade=t=out:st=0.1:d={H-0.1:.3f}[a{n}]")
    else:
        a, b, s = x
        sv = f",setpts=(PTS-STARTPTS)/{s}" if s != 1 else ",setpts=PTS-STARTPTS"
        fv.append(f"[0:v]trim=start={a}:end={b}{sv},fps=60,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4:5:5:0,format=yuv420p[v{n}]")
        fa.append(f"[0:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS" + (f",atempo={s}" if s != 1 else "") + f"[a{n}]")
    vl.append(f"[v{n}]"); al.append(f"[a{n}]"); n += 1
fc = ";".join(fv + fa) + f";{''.join(vl)}concat=n={n}:v=1:a=0[v];{''.join(al)}concat=n={n}:v=0:a=1,aresample=48000,alimiter=limit=0.82:level=disabled[a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", SRC, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-r", "60", "-c:v", "libx264", "-profile:v", "high", "-level", "4.2",
                "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "320k", "-t", "30.000", "-movflags", "+faststart", OUT], check=True)
