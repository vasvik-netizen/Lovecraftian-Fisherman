"""Former av avstandsfelt. y er opp, ansiktet ser mot -z, meter."""
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.interpolate import PchipInterpolator
from skimage.measure import marching_cubes

_rng = np.random.default_rng(1926)
_N = _rng.random((32, 32, 32)).astype(np.float32)
def noise(P, f=10.0, seed=0, oct=2):
    out = 0; a = 1.0; s = 0
    for o in range(oct):
        q = (P * f * 2**o + seed * 7.31 + o * 3.7).reshape(-1, 3).T
        out = out + a * map_coordinates(_N, q, order=1, mode='grid-wrap').reshape(P.shape[:-1]); s += a; a *= .5
    return out / s * 2 - 1

def hexc(c):
    if isinstance(c, str): c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) / 255 for i in (0, 2, 4)])
    return np.array(c, float)
def mix(a, b, t): return hexc(a) * (1 - t) + hexc(b) * t
def sh(c, k): return np.clip(hexc(c) * k, 0, 1)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def rot(x=0, y=0, z=0):
    x, y, z = np.radians([x, y, z]); c, s = np.cos, np.sin
    X = np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]]); Y = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]); Z = np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]])
    return Y @ X @ Z

class Prim:
    def __init__(s, f, lo, hi): s.f, s.lo, s.hi = f, np.array(lo, float), np.array(hi, float)
    def __call__(s, P): return s.f(P)
    def grow(s, r): f = s.f; return Prim(lambda P: f(P) - r, s.lo - r, s.hi + r)
    def shell(s, t): f = s.f; return Prim(lambda P: np.abs(f(P)) - t, s.lo - t, s.hi + t)
    def cut(s, o, k=.0): # behold det som er inni o
        f = s.f; return Prim(lambda P: smax(f(P), o.f(P), k), np.maximum(s.lo, o.lo), np.minimum(s.hi, o.hi))
    def sub(s, o, k=.0): f = s.f; return Prim(lambda P: smax(f(P), -o.f(P), k), s.lo, s.hi)
    def disp(s, g, m=.02): f = s.f; return Prim(lambda P: f(P) - g(P), s.lo - m, s.hi + m)
    def join(s, o, k=.01): f = s.f; return Prim(lambda P: smin(f(P), o.f(P), k), np.minimum(s.lo, o.lo) - k, np.maximum(s.hi, o.hi) + k)

def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)

INF = 9.0
def ell(c, r, R=None):
    c = np.array(c, float); r = np.array([r] * 3 if np.isscalar(r) else r, float); m = r.max()
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-9
        return k0 * (k0 - 1) / k1
    e = r if R is None else np.array([m] * 3)
    return Prim(f, c - e, c + e)
def cap(a, b, ra, rb=None):
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; ba = b - a; L = ba @ ba + 1e-12
    def f(P):
        q = P - a; t = np.clip((q @ ba) / L, 0, 1)
        return np.linalg.norm(q - t[..., None] * ba, axis=-1) - (ra + (rb - ra) * t)
    m = max(ra, rb); return Prim(f, np.minimum(a, b) - m, np.maximum(a, b) + m)
def tube(pts, rs, k=0.0):
    rs = [rs] * len(pts) if np.isscalar(rs) else rs
    ps = [cap(a, b, x, y) for a, b, x, y in zip(pts, pts[1:], rs, rs[1:])]
    def f(P):
        d = ps[0].f(P)
        for q in ps[1:]: d = smin(d, q.f(P), k)
        return d
    return Prim(f, np.min([q.lo for q in ps], 0), np.max([q.hi for q in ps], 0))
def box(c, h, r=.002, R=None):
    c = np.array(c, float); h = np.array(h, float) - r
    def f(P):
        q = P - c
        if R is not None: q = q @ R
        q = np.abs(q) - h
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    e = h + r if R is None else np.array([np.linalg.norm(h) + r] * 3)
    return Prim(f, c - e, c + e)
def cyl(a, b, ra, rb=None, r=.002):
    """flat i endene"""
    a, b = np.array(a, float), np.array(b, float); rb = ra if rb is None else rb; L = np.linalg.norm(b - a); n = (b - a) / L
    def f(P):
        q = P - a; t = q @ n; rad = np.linalg.norm(q - t[..., None] * n, axis=-1)
        u = np.stack([rad - (ra + (rb - ra) * np.clip(t / L, 0, 1)) + r, np.abs(t - L / 2) - L / 2 + r], -1)
        return np.linalg.norm(np.maximum(u, 0), axis=-1) + np.minimum(u.max(-1), 0) - r
    m = max(ra, rb); return Prim(f, np.minimum(a, b) - m, np.maximum(a, b) + m)
def torus(c, n, R, r, sq=(1, 1)):
    c = np.array(c, float); n = np.array(n, float) / np.linalg.norm(n)
    def f(P):
        q = P - c; t = q @ n; rad = np.linalg.norm(q - t[..., None] * n, axis=-1); return np.sqrt((rad - R)**2 + t * t) - r
    return Prim(f, c - R - r, c + R + r)
def half(p, n):
    """alt på baksida av planet gjennom p med normal n"""
    p = np.array(p, float); n = np.array(n, float); n = n / np.linalg.norm(n)
    return Prim(lambda P: (P - p) @ n, [-INF] * 3, [INF] * 3)
def loft(S, pw=2.3, r=.01):
    """S: rader (y, rx, foran, bak[, cz[, cx]])"""
    S = np.array([list(s) + [0] * (6 - len(s)) for s in S], float); S = S[np.argsort(S[:, 0])]
    I = PchipInterpolator(S[:, 0], S[:, 1:], axis=0); y0, y1 = S[0, 0], S[-1, 0]
    def f(P):
        y = P[..., 1]; v = I(np.clip(y, y0, y1)).astype(np.float32)
        x = P[..., 0] - v[..., 4]; z = P[..., 2] - v[..., 3]; rz = np.where(z < 0, v[..., 1], v[..., 2])
        q = (np.abs(x / v[..., 0])**pw + np.abs(z / rz)**pw)**(1 / pw)
        d = (q - 1) * np.minimum(v[..., 0], rz)
        return smax(d, np.maximum(y0 - y, y - y1), r)
    m = S[:, 1:4].max(); return Prim(f, [(S[:, 5] - S[:, 1]).min(), y0, (S[:, 4] - S[:, 2]).min()], [(S[:, 5] + S[:, 1]).max(), y1, (S[:, 4] + S[:, 3]).max()])
def ang(P, cx=0, cz=0): return np.arctan2(P[..., 0] - cx, -(P[..., 2] - cz))   # 0 = rett fram

class Layer:
    """Ett stoff: huden, håret, frakken. Får sin egen skarpe kant mot de andre."""
    def __init__(s, part, color, k=.012, rough=.85, res=1.0, var=.10, vf=14, M=None, lod=1.0, glow=False, spec=.25, kind='stoff'):
        s.kind = kind
        s.part, s.c, s.k, s.rough, s.res, s.var, s.vf, s.M, s.lod, s.glow, s.spec = part, hexc(color), k, rough, res, var, vf, M, lod, glow, spec
        s.ops, s.paints, s.g = [], [], None
    def add(s, *ps, k=None):
        for p in ps: s.ops.append(('+', p, s.k if k is None else k))
        return s
    def sub(s, *ps, k=None):
        for p in ps: s.ops.append(('-', p, s.k if k is None else k))
        return s
    def keep(s, p, k=0.0): s.ops.append(('&', p, k)); return s
    def disp(s, g): s.g = g if s.g is None else (lambda P, a=s.g, b=g: a(P) + b(P)); return s
    def paint(s, p, c, a=1.0, f=.006): s.paints.append((p, None if c is None else hexc(c), a, f)); return s   # farge inni formen p
    def tone(s, fn): s.paints.append((fn, 'fn', 0, 0)); return s                          # fn(P, farge) -> farge
    def bounds(s):
        lo = np.min([p.lo for o, p, k in s.ops if o == '+'], 0); hi = np.max([p.hi for o, p, k in s.ops if o == '+'], 0)
        for o, p, k in s.ops:
            if o == '&': lo = np.maximum(lo, p.lo); hi = np.minimum(hi, p.hi)
        return lo, hi
    def field(s, P0, ax):
        shp = tuple(len(a) for a in ax); D = np.full(shp, .5, np.float32)
        for o, p, k in s.ops:
            m = k + .03
            ix = [slice(np.searchsorted(a, l - m), np.searchsorted(a, h + m)) for a, l, h in zip(ax, p.lo, p.hi)] if o != '&' else [slice(None)] * 3
            if any(i.start is not None and i.stop <= i.start for i in ix): continue
            ix = tuple(ix); G = np.stack(np.meshgrid(*[a[i] for a, i in zip(ax, ix)], indexing='ij'), -1); d = p.f(G).astype(np.float32)
            if o == '+': D[ix] = smin(D[ix], d, k)
            elif o == '-': D[ix] = smax(D[ix], -d, k)
            else: D[ix] = smax(D[ix], d, k)
        if s.g is not None:
            near = np.abs(D) < .05; I = np.nonzero(near)
            if len(I[0]): P = np.stack([a[i] for a, i in zip(ax, I)], -1); D[near] -= s.g(P).astype(np.float32)
        return D
    def mesh(s, h, clip=None):
        """h er rutestørrelsen i meter. Gir punkter, trekanter og farger."""
        h = h * s.res; lo, hi = s.bounds(); lo = lo - .02 - s.k * .3; hi = hi + .02 + s.k * .3
        if clip is not None and s.M is None: lo[1] = max(lo[1], clip)
        if np.any(hi <= lo): return None
        ax = [np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)]
        D = s.field(None, ax)
        if D.min() >= 0 or D.max() <= 0: return None
        V, F, _, _ = marching_cubes(D, 0.0, spacing=(h, h, h)); V = V + [a[0] for a in ax]
        return V, F, s
    def color(s, V):
        C = np.repeat(s.c[None], len(V), 0)
        n = noise(V, s.vf, 3)
        C = C * (1 + s.var * n[:, None])
        for p, c, a, f in s.paints:
            if isinstance(c, str): C = p(V, C); continue
            w = (a * (1 - smooth(-f, f, p.f(V))))[:, None]; C = C * (1 - w) + c * w
        return np.clip(C, 0, 1)
    def world(s, V): return V if s.M is None else V @ s.M[0].T + s.M[1]
