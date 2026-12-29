"""Real-ESRGAN weights (.pth, downloaded once from the official releases) -> ONNX, without torch."""
import os, pickle, urllib.request, zipfile
import numpy as np, onnx
from onnx import helper as H, numpy_helper as NH, TensorProto as TP

CACHE = os.path.expanduser('~/.cache/quality-enhance')
BASE = 'https://github.com/xinntao/Real-ESRGAN/releases/download/'
URL = {'x4plus': 'v0.1.0/RealESRGAN_x4plus.pth', 'x2plus': 'v0.2.1/RealESRGAN_x2plus.pth',
       'general': 'v0.2.5.0/realesr-general-x4v3.pth', 'wdn': 'v0.2.5.0/realesr-general-wdn-x4v3.pth'}
SCALE = {'x4plus': 4, 'x2plus': 2, 'general': 4}


class _Storage:
    def __init__(self, dtype): self.dtype = dtype


class _Unpickler(pickle.Unpickler):
    """Reads tensors only: every other global in the file is refused, so a bad file cannot run code."""
    def __init__(self, f, z, root): super().__init__(f); self.z, self.root = z, root

    def find_class(self, mod, name):
        if (mod, name) == ('collections', 'OrderedDict'):
            import collections; return collections.OrderedDict
        if (mod, name) == ('torch._utils', '_rebuild_tensor_v2'):
            def f(st, off, size, stride, *a):
                x = np.lib.stride_tricks.as_strided(st[off:], size, [s * st.itemsize for s in stride]); return x.copy()
            return f
        if mod == 'torch' and name in ('FloatStorage', 'HalfStorage'):
            return _Storage('<f4' if name == 'FloatStorage' else '<f2')
        raise pickle.UnpicklingError(f'refused {mod}.{name}')

    def persistent_load(self, pid):
        return np.frombuffer(self.z.read(f'{self.root}/data/{pid[2]}'), pid[1].dtype)


def _weights(name):
    p = f'{CACHE}/{os.path.basename(URL[name])}'
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True); print('downloading', URL[name], flush=True)
        urllib.request.urlretrieve(BASE + URL[name], p + '.part'); os.replace(p + '.part', p)
    z = zipfile.ZipFile(p); pk = [n for n in z.namelist() if n.endswith('data.pkl')][0]
    d = _Unpickler(z.open(pk), z, pk.split('/')[0]).load()
    d = d.get('params_ema') or d.get('params') or d
    return {k: np.asarray(v, 'f4') for k, v in d.items()}


def path(name, denoise=0.5):
    """ONNX file of a model. denoise (0..1) only acts on 'general'; it mixes in the denoising weights."""
    out = f'{CACHE}/{name}{"-dn%02d" % round(denoise * 100) if name == "general" else ""}.onnx'
    if os.path.exists(out): return out
    w = _weights(name)
    if name == 'general' and denoise < 1:                      # official blend: general cleans, wdn keeps noise
        o = _weights('wdn'); w = {k: w[k] * denoise + o[k] * (1 - denoise) for k in w}
    nodes, init, n = [], [], [0]

    def const(a, dt='f4'):
        n[0] += 1; k = f'c{n[0]}'; init.append(NH.from_array(np.asarray(a, dt), k)); return k

    def op(t, *i, **a):
        n[0] += 1; o = f't{n[0]}'; nodes.append(H.make_node(t, list(i), [o], **a)); return o

    def conv(x, k): return op('Conv', x, const(w[k + '.weight']), const(w[k + '.bias']), pads=[1] * 4, kernel_shape=[3, 3])

    def up(x, s): return op('Resize', x, '', const([1, 1, s, s]), mode='nearest', nearest_mode='floor',
                            coordinate_transformation_mode='asymmetric')
    if name == 'general':
        ks = sorted({int(k.split('.')[1]) for k in w}); x = 'in'
        for i in ks:
            x = conv(x, f'body.{i}') if f'body.{i}.bias' in w else op('PRelu', x, const(w[f'body.{i}.weight'].reshape(-1, 1, 1)))
        y = op('Add', op('DepthToSpace', x, blocksize=4, mode='CRD'), up('in', 4))
    else:
        lr = lambda x: op('LeakyRelu', x, alpha=.2); p2 = const(.2); x = 'in'
        if name == 'x2plus':                                   # pixel_unshuffle(2), channel order as in torch
            x = op('SpaceToDepth', x, blocksize=2)
            x = op('Gather', x, const([b * 3 + c for c in range(3) for b in range(4)], 'i8'), axis=1)
        f = x = conv(x, 'conv_first')
        for b in range(1 + max(int(k.split('.')[1]) for k in w if k.startswith('body.'))):
            r = x
            for q in (1, 2, 3):
                g = [x]
                for c in (1, 2, 3, 4): g.append(lr(conv(op('Concat', *g, axis=1) if c > 1 else x, f'body.{b}.rdb{q}.conv{c}')))
                x = op('Add', op('Mul', conv(op('Concat', *g, axis=1), f'body.{b}.rdb{q}.conv5'), p2), x)
            x = op('Add', op('Mul', x, p2), r)
        x = op('Add', f, conv(x, 'conv_body'))
        for k in ('conv_up1', 'conv_up2'): x = lr(conv(up(x, 2), k))
        y = conv(lr(conv(x, 'conv_hr')), 'conv_last')
    nodes.append(H.make_node('Identity', [y], ['out']))
    v = lambda k: H.make_tensor_value_info(k, TP.FLOAT, [1, 3, None, None])
    m = H.make_model(H.make_graph(nodes, name, [v('in')], [v('out')], init), opset_imports=[H.make_opsetid('', 17)], ir_version=9)
    onnx.checker.check_model(m); onnx.save(m, out); return out
