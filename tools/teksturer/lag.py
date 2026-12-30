"""python3 tools/teksturer/lag.py [navn ...] [--mappe=DIR] [--n=1024]
Lager flatene. Uten navn lages alle, og spillets to teksturlag (assets/textures/flater*.webp, relieff*.webp) pakkes."""
import os, sys, json, time
import numpy as np
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pensel as P, materialer as M
ROT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
opt = dict(a[2:].split('=') for a in sys.argv[1:] if a.startswith('--')); navn = [a for a in sys.argv[1:] if not a.startswith('--')]
UT = opt.get('mappe', '/tmp/teksturer'); n = int(opt.get('n', 1024))
def b8(a): return (np.clip(a, 0, 1)*255+.5).astype(np.uint8)
def en(i):
    nv, farge, f, meter = M.FLATER[i]; t0 = time.time(); P.size(n)
    # modulene har egne navn på X, Y
    M.X, M.Y, M.N = P.X, P.Y, P.N
    t, h, o, a, g = [np.asarray(q, np.float32) for q in f()]; g = np.broadcast_to(g, (n, n)); h = h*n/1024
    s = P.shade(P.blur(h, .8), .55); c = P.cav(h, 7); c = c/(c.std()+1e-6)
    mul = np.clip(.5+t*.80+.34*np.clip(s, -.55, .5)+.035*np.clip(c, -2.5, 2.5), .04, .96)
    # det dekkende laget får samme malte lys
    l = 1+.95*np.clip(s, -.6, .6)+.09*np.clip(c, -2.5, 2.5); o = np.clip(o*l[..., None], 0, 1); a = np.clip(a, 0, 1)
    ferdig = P.kuwahara(np.concatenate([(mul[..., None]), o, a[..., None]], -1), 2); mul = ferdig[..., 0]; o, a = ferdig[..., 1:4], ferdig[..., 4]
    mul = np.clip(mul-mul[a < .3].mean()+.5, .03, .97) if (a < .3).any() else mul
    rel = P.normal(P.blur(h, .6), .75); ao = np.clip(1+.16*np.clip(P.cav(h, 12)/(h.std()+1e-6), -4, 0), 0, 1)
    pk = np.concatenate([mul[..., None]*(1-a[..., None])+o*a[..., None], a[..., None]], -1)
    base = P.rgb(farge); hel = base*(2*mul[..., None])*(1-a[..., None])+o*a[..., None]
    os.makedirs(f'{UT}/{nv}', exist_ok=True); sv = lambda q, k: Image.fromarray(b8(q)).save(f'{UT}/{nv}/{nv}_{k}.png', optimize=False, compress_level=6)
    sv(hel, 'farge'); sv(rel*.5+.5, 'normal'); ru = 1-g*.8; sv(ru, 'ruhet'); sv((h-h.min())/(np.ptp(h)+1e-6), 'hoyde'); sv(ao, 'ao'); sv(pk, 'spill')
    np.save(f'{UT}/{nv}/r.npy', b8(np.stack([rel[..., 0]*.5+.5, rel[..., 1]*.5+.5, np.clip(g, 0, 1)], -1)))
    return nv, round(time.time()-t0, 1)
if __name__ == '__main__':
    ids = [i for i, f in enumerate(M.FLATER) if not navn or f[0] in navn]
    with Pool(4) as p:
        for r in p.imap_unordered(en, ids): print(*r, flush=True)
