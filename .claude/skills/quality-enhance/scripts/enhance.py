"""Sharper photos and clips on a CPU. See ../SKILL.md.
enhance.py in.jpg out.png [--long 3840] ; enhance.py in.mp4 out.mp4 [--long 2560] [--start 2 --end 4]"""
import argparse, json, os, subprocess, sys, time
import cv2, numpy as np, onnxruntime as ort
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import models
cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
ort.set_default_logger_severity(3)
HERE = os.path.dirname(os.path.abspath(__file__))
gray = lambda f: cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
small = lambda f: cv2.resize(gray(f), (160, 90), interpolation=cv2.INTER_AREA).astype('f4')


class Enhancer:
    def __init__(s, model, denoise, strength, face, sharpen, quick=False):
        s.quick = quick
        s.k = models.SCALE[model]; s.N = ort.InferenceSession(models.path(model, denoise), providers=['CPUExecutionProvider'])
        s.strength, s.face, s.sharpen = strength, face, sharpen
        s.det = cv2.FaceDetectorYN.create(HERE + '/../assets/face_detection_yunet_2023mar.onnx', '', (320, 320), .6)

    def net(s, im, tile=0, p=16):
        tile = tile or (1280 if s.quick else 384)
        h, w = im.shape[:2]; k = s.k; out = np.empty((h * k, w * k, 3), 'f4'); x = np.pad(im, ((p, p + 1), (p, p + 1), (0, 0)), 'reflect')
        for y0 in range(0, h, tile):
            for x0 in range(0, w, tile):
                hh, ww = min(tile, h - y0), min(tile, w - x0); eh, ew = hh + hh % 2, ww + ww % 2      # x2plus wants even sizes
                t = x[y0:y0 + eh + 2 * p, x0:x0 + ew + 2 * p, ::-1].transpose(2, 0, 1)[None].astype('f4') / 255
                o = s.N.run(None, {'in': np.ascontiguousarray(t)})[0][0].transpose(1, 2, 0)[..., ::-1]
                out[y0 * k:(y0 + hh) * k, x0 * k:(x0 + ww) * k] = o[p * k:(p + hh) * k, p * k:(p + ww) * k]
        return out.clip(0, 1) * 255

    def weight(s, im, W, H):
        """network share per pixel: full strength, less on faces, least on small ones (the network redraws those)"""
        m = np.full(im.shape[:2], s.strength, 'f4'); h, w = m.shape
        s.det.setInputSize((w, h)); f = s.det.detect(im)[1]
        for b in ([] if f is None else f):
            x, y, bw, bh = b[:4]; q = s.face * float(np.clip((bh - 40) / 160, .25, 1))
            cv2.ellipse(m, (int(x + bw / 2), int(y + bh / 2)), (int(bw * .75), int(bh * .7)), 0, 0, 360, min(q, s.strength), -1)
        if f is not None: r = max(3, h / 90); m = cv2.GaussianBlur(m, (0, 0), r)
        return cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]

    def __call__(s, im, W, H):
        L = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4 if W >= im.shape[1] else cv2.INTER_AREA).astype('f4')
        q = .75 if s.quick and W <= 2.2 * im.shape[1] else 1                       # soft video: smaller input is cleaner and almost twice as fast
        n = s.net(cv2.resize(im, None, fx=q, fy=q, interpolation=cv2.INTER_AREA) if q < 1 else im); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_AREA if n.shape[1] >= W else cv2.INTER_CUBIC)
        c = lambda a: cv2.GaussianBlur(a, (0, 0), W / 100); n += c(L) - c(n)               # colours stay those of the source
        w = s.weight(im, W, H); y = n * w + L * (1 - w)
        if s.sharpen: y += (y - cv2.GaussianBlur(y, (0, 0), max(1, W / 1200))) * s.sharpen
        return y.clip(0, 255).astype('u1')


DIS = cv2.DISOpticalFlow_create(1)
def fuse(F, j, s=9.):
    """line up the neighbouring frames of the same shot and merge what agrees: less block noise, more real detail"""
    a = F[j].astype('f4'); g = gray(F[j]); h, w = g.shape; S = a.copy(); W = np.ones((h, w), 'f4'); yy, xx = np.mgrid[0:h, 0:w].astype('f4')
    half = lambda x: cv2.resize(x, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    for step in (-1, 1):
        for i in (j + step, j + 2 * step):
            if not 0 <= i < len(F) or np.abs(small(F[i]) - small(F[i - step])).mean() > 25: break      # a cut: stop on this side
            f = cv2.resize(DIS.calc(half(g), half(gray(F[i])), None), (w, h)) * 2
            b = cv2.remap(F[i], xx + f[..., 0], yy + f[..., 1], cv2.INTER_CUBIC, borderMode=1).astype('f4')
            q = np.exp(-(cv2.GaussianBlur(np.abs(b - a).max(-1), (0, 0), 1.6) / s) ** 2); S += b * q[..., None]; W += q
    return (S / W[..., None]).clip(0, 255).astype('u1')


def size(w, h, long): k = long / max(w, h); return round(w * k / 2) * 2, round(h * k / 2) * 2


def video(a, E):
    j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=avg_frame_rate:format=duration', '-of', 'json', a.src]))
    fps = j['streams'][0]['avg_frame_rate']; cap = cv2.VideoCapture(a.src); r = eval_rate(fps); i0 = round(a.start * r); i1 = round(a.end * r) if a.end else 1 << 40
    pos = 0
    while pos < i0 and cap.grab(): pos += 1
    def read():
        nonlocal pos
        if pos >= i1: return None
        ok, x = cap.read(); pos += 1; return x if ok else None
    buf = [x for x in (read() for _ in range(3)) if x is not None]
    if not buf: sys.exit('no frames read')
    W, H = size(buf[0].shape[1], buf[0].shape[0], a.long or 2560); cut = ['-ss', str(i0 / r)] + (['-t', str((i1 - i0) / r)] if a.end else [])
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', fps, '-i', '-', *(cut if i0 or a.end else []), '-i', a.src,
        '-map', '0:v', '-map', '1:a?', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-c:v', 'libx264', '-preset', 'medium', '-crf', str(a.crf), '-c:a', *(['aac', '-b:a', '256k'] if i0 or a.end else ['copy']), '-map_metadata', '-1', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
    c = 0; n = done = 0; last = None; t = time.time()
    while c < len(buf):
        if last is None or np.abs(buf[c].astype('i2') - prev.astype('i2')).mean() > .4: last = E(fuse(buf, c) if a.fuse else buf[c], W, H); prev = buf[c]; done += 1
        p.stdin.write(last.tobytes()); n += 1; x = read()
        if x is not None: buf.append(x)
        c += 1
        if len(buf) > 5: buf.pop(0); c -= 1
        if n % 20 == 0: print(f'{n} frames, {(time.time() - t) / n:.1f} s each', flush=True)
    p.stdin.close()
    if p.wait(): sys.exit('ffmpeg failed')
    print(f'{a.out}: {W}x{H}, {n} frames ({done} different), {time.time() - t:.0f} s')


def eval_rate(s): a, b = s.split('/'); return int(a) / int(b)


if __name__ == '__main__':
    q = argparse.ArgumentParser(); q.add_argument('src'); q.add_argument('out'); q.add_argument('--long', type=int, default=0, help='longest side of the result')
    q.add_argument('--model', choices=list(models.SCALE), help='default: x4plus for photos, general for video')
    q.add_argument('--strength', type=float, default=.75); q.add_argument('--face', type=float, default=.5, help='network share on a large face')
    q.add_argument('--denoise', type=float, default=.5); q.add_argument('--sharpen', type=float, default=.25); q.add_argument('--crf', type=int, default=16)
    q.add_argument('--start', type=float, default=0); q.add_argument('--end', type=float, default=0); q.add_argument('--no-fuse', dest='fuse', action='store_false')
    a = q.parse_args()
    if os.path.abspath(a.src) == os.path.abspath(a.out): sys.exit('output would overwrite the source')
    im = cv2.imread(a.src) if a.src.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'png', 'webp', 'bmp', 'tif', 'tiff') else None
    E = Enhancer(a.model or ('general' if im is None else 'x4plus'), a.denoise, a.strength, a.face, a.sharpen, im is None)
    if im is None: video(a, E)
    else:
        t = time.time(); W, H = size(im.shape[1], im.shape[0], a.long or min(3840, 4 * max(im.shape[:2]))); cv2.imwrite(a.out, E(im, W, H), [cv2.IMWRITE_JPEG_QUALITY, 97] if a.out.lower().endswith(('jpg', 'jpeg')) else []); print(f'{a.out}: {W}x{H}, {time.time() - t:.0f} s')
