"""Spillfigurer: ett sammenhengende nett med skjelett, og malt tekstur bakt fra den fine formen.
python3 spill.py [id ...]   ->  assets/models/npc_<id>.glb og assets/folk/<id>.webp, <id>_lav.webp, <id>_n.webp
Krever det samme som lag.py, og xatlas."""
import sys, os, json, struct, time
import numpy as np
import bpy
import cv2, xatlas
from scipy.spatial import cKDTree
from scipy import sparse
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import fast_simplification as fs
import folk
from lag import meshes, area, lin, ROOT
from sdf import *
TEX = 1024; TRI = 9500
# strøk per m2, hvor lange de er, og hvor mye av strøket som vises mot formens egne detaljer
STROK = dict(hud=(95000, 1.5, .62), glatt=(0, 1, 0), haar=(60000, 3.2, .55), stoff=(17000, 2.0, .66), hand=(90000, 1.5, .6), monster=(26000, 1.7, .35))
TETT = dict(hud=2.3, glatt=2.6, haar=1.7, stoff=1.0, hand=1.7, monster=1.15)   # punkter i teksturen, langs ei side
BEIN_ = ['Hips', 'Chest', 'Head', 'ArmL', 'ForeL', 'HandL', 'ArmR', 'ForeR', 'HandR', 'LegL', 'ShinL', 'LegR', 'ShinR']
FAR = [-1, 0, 1, 1, 3, 4, 1, 6, 7, 0, 9, 0, 11]
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)

def vnorm(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    return unit(N)
def naboer(F, n):
    e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.vstack([e, e[:, ::-1]])
    A = sparse.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A.data[:] = 1; return sparse.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def krumning(V, F, N, A, it):
    """over 0 på kanter, under 0 i sprekker"""
    d = (V - A @ V); k = (d * N).sum(1); 
    for _ in range(it): k = A @ k
    return k

def punktfelt(l, P):
    D = np.full(len(P), .5); 
    for o, p, k in l.ops:
        i = np.ones(len(P), bool) if o == '&' else ((P > p.lo - k - .03) & (P < p.hi + k + .03)).all(1)
        if not i.any(): continue
        d = p.f(P[i]); D[i] = smin(D[i], d, k) if o == '+' else smax(D[i], -d, k) if o == '-' else smax(D[i], d, k)
    return D

def skjelett(P):
    nk = P.nk; x, stov = getattr(P, 'kne', (.09, .36 * nk / 1.39)); hip = .60 * nk
    J = {'Hips': (0, hip, 0), 'Chest': (0, .75 * nk, 0), 'Head': tuple(np.array(P.pivots['Head']) + [0, .01, .01])}
    for k in 'LR':
        s = -1 if k == 'L' else 1; J['Arm' + k] = P.pivots['Arm' + k]; J['Fore' + k], J['Hand' + k] = P.albue[k]; J['Leg' + k] = (s * x * .85, hip, 0); J['Shin' + k] = (s * x * .92, hip * .55, -.02)
    return np.array([J[b] for b in BEIN_], float)

def vekter(P, l, V, J):
    """hvor mye hvert punkt følger hvert bein"""
    W = np.zeros((len(V), 13)); nk = P.nk; y = V[:, 1]; b = lambda n: BEIN_.index(n)
    if l.part == 'Head':
        h = smooth(nk - .015, nk + .06, y) if l.M is None else np.ones(len(V)); W[:, 2] = h; W[:, 1] = 1 - h; return W
    if l.part.startswith('Arm'):
        k = l.part[-1]; i = b('Arm' + k)
        if getattr(l, 'ledd', '') != 'arm': W[:, i + 2] = 1; return W
        S, E, H = J[i], J[i + 1], J[i + 2]; n1 = unit(E - S); n2 = unit(H - E); m = unit(n1 + n2)
        fo = smooth(-.045, .045, (V - E) @ m); br = 1 - smooth(-.03, .075, (V - S) @ n1); ha = smooth(-.03, .015, (V - H) @ n2) * fo
        W[:, i] = (1 - fo) * (1 - br); W[:, 1] = (1 - fo) * br; W[:, i + 1] = fo * (1 - ha); W[:, i + 2] = fo * ha; return W
    if getattr(l, 'ledd', '') == 'fast': W[:, 0] = 1; return W
    hip = J[0][1]
    if getattr(l, 'ledd', '') == 'bein' or l.part.startswith('Leg'):
        r = smooth(-.004, .004, V[:, 0]); lg = 1 - smooth(hip - .10, hip + .02, y); sh = 1 - smooth(hip * .55 - .05, hip * .55 + .05, y)
    else:   # skjørt og frakker følger beina mykt
        r = smooth(-.13, .13, V[:, 0]); lg = (1 - smooth(hip * .45, hip * 1.02, y)) * .72; sh = (1 - smooth(hip * .2, hip * .62, y)) * .45
    c = smooth(hip + .02, hip + .24, y)
    W[:, 1] = c * (1 - lg); W[:, 0] = (1 - c) * (1 - lg)
    for q, n in ((1 - r, 'LegL'), (r, 'LegR')): W[:, b(n)] = q * lg * (1 - sh); W[:, b(n) + 1] = q * lg * sh
    return W

def lagfigur(P, budget=TRI, h=.0040):
    budget *= min(1, 22 / max(len(P.layers), 1)) ** .5
    t0 = time.time(); ms = [(l, V.astype(np.float64), F) for l, V, F in meshes(P, h)]; J = skjelett(P); rng = np.random.default_rng(7)
    lodv = {'hud': 1.0}
    w = [area(V, F).sum() * l.lod ** 2 * (1.5 if l.kind == 'hand' else 1.7 if l.part == 'Torso' and any(o == '-' for o, _, _ in l.ops) else 1) for l, V, F in ms]; tot = sum(w); lav = []
    for (l, V, F), a in zip(ms, w):
        n = max(int(budget * a / tot), 60 if l.res > .5 else 100); V2, F2 = V, F
        for ag in (3, 5, 7, 9):
            if len(F2) > n * (1.25 if P.id != 'knut' else 4): V2, F2 = fs.simplify(V2.astype(np.float32), F2.astype(np.int32), target_count=n, agg=ag)
        lav.append((V2.astype(float), F2.astype(np.int64)))
    # Det enkle nettet kutter hjørner. Lag som så vidt er dekket, trekkes inn, og reimer og belter løftes, så ingenting stikker gjennom.
    for q, ((l, V, F), (V2, F2)) in enumerate(zip(ms, lav)):
        if l.glow or l.part.startswith('Arm') and l.kind == 'hand': continue
        N2 = vnorm(V2, F2); W2 = l.world(V2); inn = np.zeros(len(V2)); ar = area(V, F).sum(); s1 = np.linalg.norm(l.M[0][:, 0]) if l.M is not None else 1
        for (m, _, _) in ms:
            if m is l or m.part != l.part or m.glow or getattr(m, 'eye', False): continue
            Q = W2 if m.M is None else (W2 - m.M[1]) @ np.linalg.inv(m.M[0]).T; d = punktfelt(m, Q) * (np.linalg.norm(m.M[0][:, 0]) if m.M is not None else 1)
            inn = np.maximum(inn, np.where((d < 0) & (d > -.022), 1, 0))
        dyp = .006 if l.part == 'Torso' else .003
        if l.part == 'Torso' and ar < .16 and l.kind == 'stoff': V2 += N2 * (.0035 / s1)
        else: V2 -= N2 * (inn * dyp / s1)[:, None]
    # det ingen ser, bort
    Wl = [l.world(V) for (l, _, _), (V, F) in zip(ms, lav)]; off = np.cumsum([0] + [len(v) for v in Wl]); bvh = BVHTree.FromPolygons(np.vstack(Wl).tolist(), np.vstack([F + o for (_, F), o in zip(lav, off)]).tolist())
    R = unit(rng.normal(size=(40, 3)))
    def aapen(p, n, L=.45, k=40):
        out = np.zeros(len(p))
        for i in range(len(p)):
            d = R[:k] * np.sign(R[:k] @ n[i])[:, None]; o = Vector(p[i] + n[i] * .0025); q = 0.0
            for v in d.tolist():
                t = bvh.ray_cast(o, v, L)[3]; q += 1 if t is None else min(1, t / L) ** 1.4 * .75
            out[i] = q / k
        return out
    deler = []
    for (l, V, F), (V2, F2), w_ in zip(ms, lav, Wl):
        c = w_[F2].mean(1); n = np.cross(w_[F2[:, 1]] - w_[F2[:, 0]], w_[F2[:, 2]] - w_[F2[:, 0]]); L = np.linalg.norm(n, axis=1); n = unit(n)
        o = aapen(c, n, .3, 24); F2 = F2[(L > 1e-10) & ((o > .015) | l.glow)]
        if len(F2) == 0: continue
        u, inv = np.unique(F2, return_inverse=True); deler.append((l, V, F, V2[u], inv.reshape(-1, 3)))
    body = [d for d in deler if not d[0].glow]; glo = [d for d in deler if d[0].glow]
    # utbretting
    at = xatlas.Atlas()
    for l, V, F, v, f in body: at.add_mesh((l.world(v) * TETT.get(l.kind, 1) * (1.25 if l.part == 'Head' and l.kind == 'stoff' else 1)).astype(np.float32), f.astype(np.uint32))
    co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.2; co.max_cost = 4.0
    po = xatlas.PackOptions(); po.padding = 3; po.resolution = TEX; po.bilinear = True
    at.generate(co, po)
    if at.atlas_count > 1:
        s = at.texels_per_unit
        while at.atlas_count > 1: s *= .97; po.texels_per_unit = s; at.generate(co, po)
    K = np.zeros((TEX, TEX, 3), np.float32); NO = np.zeros((TEX, TEX, 3), np.float32); NO[..., :2] = .5; dekk = np.zeros((TEX, TEX), bool); ut = []; aw, ah = at.width, at.height; S_ = max(aw, ah)
    for q, (l, V, F, v, f) in enumerate(body):
        vm, idx, uv = at[q]; uv = uv * [aw, ah] / S_; v = v[vm]; wv = l.world(v); idx = idx.astype(np.int64); NL = vnorm(l.world(body[q][3]), f)[vm]
        # finform
        VW = l.world(V); NH = vnorm(VW, F); A = naboer(F, len(V)); C = l.color(V); kr = krumning(VW, F, NH, A, 1); kr2 = krumning(VW, F, A @ (A @ NH), A, 6); hh = h * l.res * (np.linalg.norm(l.M[0][:, 0]) if l.M is not None else 1)
        T = cKDTree(VW); mal, lengde, styrke = STROK.get(l.kind, STROK['stoff'])
        # punktene i teksturen
        px, py, tri, ba = raster(uv * TEX, idx); p = (wv[idx[tri]] * ba[..., None]).sum(1); n = unit((NL[idx[tri]] * ba[..., None]).sum(1))
        d, i4 = T.query(p, 4, workers=4); g = (NH[i4] * n[:, None]).sum(-1) > 0; ww = np.where(g, 1 / (d + hh * .25) ** 2, 1e-6); ww /= ww.sum(1)[:, None]
        cs = (C[i4] * ww[..., None]).sum(1); ns = unit((NH[i4] * ww[..., None]).sum(1)); k1 = (kr[i4] * ww).sum(1) / hh; k2 = (kr2[i4] * ww).sum(1) / hh
        if mal:
            ar = area(VW, F).sum(); m = min(int(ar * mal), len(V) // 2); se = rng.permutation(len(V))[:m]; sp = VW[se]; sn = unit((A @ (A @ NH))[se]); sc = (A @ C)[se]; sc = sc * (1 + .17 * rng.normal(size=(m, 1)).clip(-2, 2))
            nd = np.array([0, -1.0, 0]) + (.55 if l.kind != 'haar' else .15) * np.stack([noise(sp, 9, 31), noise(sp, 9, 32), noise(sp, 9, 33)], 1) * 2; tn = unit(nd - sn * (nd * sn).sum(1)[:, None]); bn = np.cross(sn, tn)
            ao = aapen(sp, sn) if m < 26000 else aapen(sp[:26000], sn[:26000]); Ta = cKDTree(sp[:len(ao)]); da, ia = Ta.query(p, 5, workers=4); wa = 1 / (da + .002); a_ = (ao[ia] * wa).sum(1) / wa.sum(1)
            Ts = cKDTree(sp); ds, is_ = Ts.query(p, 9, workers=4); r = p[:, None] - sp[is_]; jag = 1 + .30 * noise(p, 260, 3)[:, None]
            e = ((r * tn[is_]).sum(-1) / lengde) ** 2 + (r * bn[is_]).sum(-1) ** 2 * jag + (r * sn[is_]).sum(-1) ** 2 * 2 + np.where((sn[is_] * n[:, None]).sum(-1) < .25, 1, 0); b = is_[np.arange(len(p)), e.argmin(1)]
            lum = np.array([.3, .59, .11]); skarp = np.clip(np.abs((cs - sc[b]) @ lum) * 5 - .25, 0, 1)[:, None]      # tegnede ting (lepper, rynker, sting) beholdes
            ca = cs * (1 - styrke) + sc[b] * styrke; ca = ca * (1 - skarp) + cs * skarp; nn = unit(ns * (1 - styrke) + sn[b] * styrke)
        else: ca = cs; nn = ns; a_ = np.full(len(p), .8)
        # malt lys og skygge
        ca = .03 + .97 * ca; li = np.clip(ca, 0, 1) ** 2.2; lu = li @ np.array([.3, .59, .11]); li = .93 * li + .07 * lu[:, None]; li = np.clip(li * (.66 * lu ** .86 / np.maximum(lu, 1e-4))[:, None], 0, .8)
        if mal:
            k = .34 + .66 * smooth(.06, .66, a_); t = (1 - k)[:, None]; li = li * k[:, None] * (1 - t * np.array([.20, .16, -.10]))
            rille = np.clip(-k1 * 8.0, 0, 1) * .55 + np.clip(-k2 * 12.0, 0, 1) * .40; kant = np.clip(k1 * 6.0, 0, 1) * .5 + np.clip(k2 * 10.0, 0, 1) * .45
            li = li * (1 - .62 * np.clip(rille, 0, 1)[:, None] * [.92, 1.0, 1.0]) * (1 + .55 * np.clip(kant, 0, 1)[:, None] * [1.06, 1, .9])
            li = li * (.76 + .38 * nn[:, 1:2])
            if l.kind not in ('hud', 'hand', 'haar') and l.part != 'Head':   # gjørme og salt nederst
                gj = smooth(.42, .02, p[:, 1]) * smooth(-.25, .45, noise(p, 11, 21)); gj = (gj * .7)[:, None]; li = li * (1 - gj) + np.array([.052, .040, .028]) * gj
        c8 = np.clip(li, 0, 1) ** (1 / 2.2); K[py, px] = c8; dekk[py, px] = True
        # helling mot det enkle nettet, i teksturens retninger (samme regnestykke som vipp() i malt.gdshaderinc)
        a, b_, c_ = [wv[idx[tri][:, j]] for j in range(3)]; ua, ub, uc = [uv[idx[tri][:, j]] for j in range(3)]; e1, e2 = b_ - a, c_ - a; d1, d2 = ub - ua, uc - ua; de = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; de = np.where(np.abs(de) < 1e-14, 1e-14, de)
        tu = unit((e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / de[:, None]); tv = unit((e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / de[:, None])
        z = np.maximum((nn * n).sum(1), .3); sx = (nn * tu).sum(1) / z; sy = -(nn * tv).sum(1) / z
        blank = np.clip((l.spec - .30) * 1.5, 0, 1) * (1 - .5 * l.rough) * np.ones(len(p)); NO[py, px] = np.stack([np.clip(sx * .5 + .5, 0, 1), np.clip(sy * .5 + .5, 0, 1), blank], 1)
        W = vekter(P, l, wv, J); oye = np.ones((len(v), 4)); oye[:, 3] = .7 if l.part == 'Head' or l.kind in ('hud', 'hand') else 1
        if getattr(l, 'eye', False): sk = [x for x in P.layers if x.kind == 'hud'][0].c; oye[:, :3] = lin(np.clip((sk * .78), 0, 1)); oye[:, 3] = 0
        ut.append((wv, unit(NL), uv, oye, W, idx))
    # fyll ut mellom bitene
    from scipy.ndimage import distance_transform_edt as edt
    ix = edt(~dekk, return_distances=False, return_indices=True); K = K[ix[0], ix[1]]; NO = NO[ix[0], ix[1]]
    gl = [(l.world(v), vnorm(l.world(v), f), None, np.tile(np.append(lin(l.c), 1), (len(v), 1)), vekter(P, l, l.world(v), J), f) for l, V, F, v, f in glo]
    fil = 'fisher' if P.id == 'fisher' else P.id; ut_ = f'{ROOT}/assets/folk'; os.makedirs(ut_, exist_ok=True); im = (K[..., ::-1] * 255).round().astype(np.uint8)
    cv2.imwrite(f'{ut_}/{fil}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 90]); cv2.imwrite(f'{ut_}/{fil}_lav.webp', cv2.resize(im, (512, 512), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_WEBP_QUALITY, 86]); cv2.imwrite(f'{ut_}/{fil}_n.webp', (NO[..., ::-1] * 255).round().astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 88])
    nt = skriv(f'{ROOT}/assets/models/' + (P.id if P.id == 'fisher' or P.id.startswith('folk_') else 'npc_' + P.id) + '.glb', ut, gl, J); hd = np.linalg.norm(J[5] - J[8])
    print(P.id, 'trekanter', nt, 'dekning %.2f' % dekk.mean(), 'hender %.2f' % hd, '%.0f s' % (time.time() - t0), flush=True)
    return dict(sitter=bool(getattr(P, 'sitter', False)), nk=round(float(P.nk), 3), bundet=bool(hd < .36), folger=bool(any(l.part.startswith('Arm') and getattr(l, 'ledd', '') != 'arm' and l.kind != 'hand' and l.world(np.array([l.bounds()[0]]))[0][1] < .12 for l in P.layers)))

def raster(uv, idx):
    """hvilke punkter i teksturen hver trekant dekker, med vekter"""
    t = uv[idx]; lo = np.floor(t.min(1) - .5).astype(int).clip(0, TEX - 1); hi = np.ceil(t.max(1) + .5).astype(int).clip(0, TEX - 1); X, Y, I, B = [], [], [], []
    for i in range(len(idx)):
        x, y = np.meshgrid(np.arange(lo[i, 0], hi[i, 0] + 1), np.arange(lo[i, 1], hi[i, 1] + 1)); x = x.ravel(); y = y.ravel(); q = np.stack([x + .5, y + .5], 1); a, b, c = t[i]; de = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(de) < 1e-9: continue
        u = ((q[:, 0] - a[0]) * (c[1] - a[1]) - (q[:, 1] - a[1]) * (c[0] - a[0])) / de; v = ((b[0] - a[0]) * (q[:, 1] - a[1]) - (b[1] - a[1]) * (q[:, 0] - a[0])) / de; w = 1 - u - v
        e = -.75 / np.sqrt(abs(de)); ok = (u > e) & (v > e) & (w > e); 
        if ok.any(): X.append(x[ok]); Y.append(y[ok]); I.append(np.full(ok.sum(), i)); B.append(np.stack([w, u, v], 1)[ok])
    return np.concatenate(X), np.concatenate(Y), np.concatenate(I), np.concatenate(B)

def skriv(path, body, glo, J):
    G = dict(asset=dict(version='2.0', generator='folk'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='Figur', children=[1, 2]), dict(name='Kropp', mesh=0, skin=0)], meshes=[], accessors=[], bufferViews=[], materials=[dict(name='Folk'), dict(name='Glow')]); B = b''
    def acc(a, ct, ty, norm=False, tgt=34962):
        nonlocal B; B += b'\0' * (-len(B) % 4); d = a.tobytes(); bv = dict(buffer=0, byteOffset=len(B), byteLength=len(d)); B += d
        if tgt: bv['target'] = tgt
        G['bufferViews'].append(bv); o = dict(bufferView=len(G['bufferViews']) - 1, componentType=ct, count=len(a), type=ty)
        if norm: o['normalized'] = True
        elif ty == 'VEC3': o['min'] = a.min(0).tolist(); o['max'] = a.max(0).tolist()
        G['accessors'].append(o); return len(G['accessors']) - 1
    pr = []; nt = 0
    for m, D in enumerate((body, glo)):
        if not D: continue
        off = np.cumsum([0] + [len(d[0]) for d in D]); cat = lambda i: np.vstack([d[i] for d in D]); W = cat(4); o4 = np.argsort(-W, 1)[:, :4]; w4 = np.take_along_axis(W, o4, 1); w4 /= w4.sum(1)[:, None]; o4 = np.where(w4 > 0, o4, 0)
        at = dict(POSITION=acc(cat(0).astype(np.float32), 5126, 'VEC3'), NORMAL=acc(cat(1).astype(np.float32), 5126, 'VEC3'), COLOR_0=acc((cat(3) * 65535).round().astype(np.uint16), 5123, 'VEC4', True), JOINTS_0=acc(o4.astype(np.uint8), 5121, 'VEC4'), WEIGHTS_0=acc(w4.astype(np.float32), 5126, 'VEC4'))
        if D[0][2] is not None: at['TEXCOORD_0'] = acc(cat(2).astype(np.float32), 5126, 'VEC2')
        ix = np.vstack([d[5] + o for d, o in zip(D, off)]); nt += len(ix); pr.append(dict(attributes=at, indices=acc(ix.reshape(-1).astype(np.uint32), 5125, 'SCALAR', tgt=34963), material=m))
    G['meshes'] = [dict(name='Kropp', primitives=pr)]
    for i, n in enumerate(BEIN_):
        nd = dict(name=n, translation=[float(q) for q in (J[i] - (J[FAR[i]] if FAR[i] >= 0 else 0))]); k = [j + 2 for j in range(13) if FAR[j] == i]
        if k: nd['children'] = k
        G['nodes'].append(nd)
    M = np.tile(np.eye(4, dtype=np.float32), (13, 1, 1)); M[:, 3, :3] = -J; G['skins'] = [dict(joints=list(range(2, 15)), skeleton=2, inverseBindMatrices=acc(M.reshape(13, 16), 5126, 'MAT4', tgt=0))]
    B += b'\0' * (-len(B) % 4); G['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(G, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B); return nt

if __name__ == '__main__':
    for i in sys.argv[1:] or list(folk.ALLE):
        d = lagfigur(folk.lag(i)); fn = f'{ROOT}/assets/folk/folk.json'
        import fcntl
        with open(fn, 'a+') as f: fcntl.flock(f, fcntl.LOCK_EX); f.seek(0); j = json.loads(f.read() or '{}'); j[i] = d; f.truncate(0); f.write(json.dumps(j, indent=0, sort_keys=True))
