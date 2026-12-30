"""Maler rendringen om til kantete penselstrøk, grovt til fint."""
import cv2, sys, os, json, time
import numpy as np
def grade(I):
    """kald, mørk skygge og varmt lys, i trinn med oppflisset kant"""
    L = (I * [.114, .587, .299]).sum(-1, keepdims=True)
    cold, warm = np.array([.16, .12, .10]), np.array([.62, .80, .95])   # bgr
    sat = L + (I - L) * 1.12
    a = np.clip((.30 - L) / .30, 0, 1) ** 1.4 * .34; b = np.clip((L - .42) / .5, 0, 1) * .22
    I = sat * (1 - a) + cold * L * 5.2 * a; I = I * (1 - b) + warm * (L * 1.22) * b
    return np.clip(I, 0, 1)
def trinn(I, n=9, amt=.62, rng=None):
    L = np.clip((I * [.114, .587, .299]).sum(-1), 1e-4, 1); g = L ** .6; q = (np.floor(g * n + .5) / n); q = np.maximum(q, .35 / n) ** (1 / .6)
    return np.clip(I * ((1 - amt) + amt * q / L)[..., None], 0, 1)
def mal(name, d, out=None, seed=7):
    t = time.time(); R = cv2.imread(f'{d}/{name}_r.png', -1).astype(np.float32) / 65535; M = cv2.imread(f'{d}/{name}_m.png', -1)
    A = R[..., 3]; I = R[..., :3] / np.maximum(A, 1e-3)[..., None]; I[A < .02] = 0
    I = grade(I).astype(np.float32); H, W = A.shape; ID = M[..., 2].astype(np.int32) * 256 + M[..., 1]; ID[M[..., 3] < 128] = -1; ID = cv2.medianBlur((ID + 1).astype(np.uint16), 5).astype(np.int32) - 1; fine = M[..., 0] > 100; face = M[..., 0] > 200
    rng = np.random.default_rng(seed); mask = (A > .5)
    # fyll bakgrunnen utenfor figuren med nærmeste farge, så strøkene ikke får svart kant
    inv = (~mask).astype(np.uint8); _, lab = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(mask); lut = np.zeros((lab.max() + 1, 3), np.float32); lut[lab[ys, xs]] = I[ys, xs]; F = I.copy(); F[~mask] = lut[lab[~mask]]
    u8 = (np.clip(F, 0, 1) ** .7 * 255).astype(np.uint8); grov = cv2.pyrMeanShiftFiltering(u8, 16, 26, maxLevel=2); fin = cv2.pyrMeanShiftFiltering(u8, 6, 13, maxLevel=1)
    k = np.clip(cv2.GaussianBlur((face | fine).astype(np.float32), (0, 0), 6), 0, 1)[..., None]; F = ((grov * (1 - k) + fin * k) / 255) ** (1 / .7)
    F = F.astype(np.float32); P = trinn(F, 9).astype(np.float32)
    g = cv2.cvtColor(F, cv2.COLOR_BGR2GRAY); C = cv2.GaussianBlur(F, (0, 0), 14); C[~mask] = 0
    cov = np.zeros((H, W), np.float32); facef = cv2.GaussianBlur(face.astype(np.float32), (0, 0), 9)
    for w, step, thr, ks in ((44, 20, 0, 9), (30, 13, .05, 5), (19, 9, .07, 3), (11, 6, .10, 1.8), (6.5, 4, .095, 1.1), (3.6, 2.8, .09, .7)):
        ref = cv2.bilateralFilter(cv2.GaussianBlur(P, (0, 0), ks * .55), 0, .12, ks)
        gs = cv2.GaussianBlur(g, (0, 0), ks); gx = cv2.Sobel(gs, cv2.CV_32F, 1, 0); gy = cv2.Sobel(gs, cv2.CV_32F, 0, 1)
        s = ks * 2.2; Jxx, Jyy, Jxy = [cv2.GaussianBlur(q, (0, 0), s) for q in (gx * gx, gy * gy, gx * gy)]
        th = .5 * np.arctan2(2 * Jxy, Jxx - Jyy) + np.pi / 2; coh = np.sqrt((Jxx - Jyy)**2 + 4 * Jxy**2) / (Jxx + Jyy + 1e-9)
        gyx = np.stack(np.meshgrid(np.arange(0, H, step), np.arange(0, W, step), indexing='ij'), -1).reshape(-1, 2) + rng.uniform(-step * .5, step * .5, (int(np.ceil(H / step)) * int(np.ceil(W / step)), 2))
        yx = np.clip(np.round(gyx), 0, [H - 1, W - 1]).astype(int); yx = yx[mask[yx[:, 0], yx[:, 1]]]
        if w < 5: yx = yx[fine[yx[:, 0], yx[:, 1]]]
        er = cv2.blur(np.abs(C - P).sum(-1), (max(3, int(w * .8)),) * 2)
        rng.shuffle(yx); n = 0
        for y, x in yx:
            if thr and er[y, x] < thr * (1.0 if fine[y, x] else 2.0): continue
            an = th[y, x] + rng.normal(0, .10 + .5 * (1 - coh[y, x])); L = w * rng.uniform(1.2, 2.3 + 1.6 * coh[y, x]); hw = w * .5 * rng.uniform(.75, 1.15)
            c, s_ = np.cos(an), np.sin(an); j = lambda k: rng.uniform(-k, k)
            q = np.array([(-L * .5 + j(w * .2), -hw), (L * .5 + j(w * .25), -hw * rng.uniform(.6, 1)), (L * .5 + j(w * .25), hw * rng.uniform(.6, 1)), (-L * .5 + j(w * .2), hw)]); q = q @ np.array([[c, s_], [-s_, c]]) + (x, y)
            x0, y0 = np.maximum(np.floor(q.min(0)).astype(int) - 1, 0); x1, y1 = np.minimum(np.ceil(q.max(0)).astype(int) + 2, (W, H))
            if x1 - x0 < 1 or y1 - y0 < 1: continue
            m = np.zeros((y1 - y0, x1 - x0), np.uint8); cv2.fillPoly(m, [np.round((q - (x0, y0)) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
            idc = ID[y0:y1, x0:x1]; a = m.astype(np.float32) / 255 * (idc == ID[y, x])
            col = ref[y, x] * (1 + rng.normal(0, (.05 if fine[y, x] else .10) * min(1, .25 + w / 34))) + rng.normal(0, .0002 * w, 3)
            C[y0:y1, x0:x1] += (col - C[y0:y1, x0:x1]) * (a * .94)[..., None]; n += 1
    # litt av den fine rendringen tilbake i øyne og munn
    k = np.clip(facef, 0, 1)[..., None] * .22; C = C * (1 - k) + P * k
    # silhuett med ujevn malt kant
    nz = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 5); nz /= nz.std()
    sd = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform(1 - mask.astype(np.uint8), cv2.DIST_L2, 5)
    a = np.clip(sd + nz * .8 + .3, 0, 1); a *= np.clip((H - np.arange(H)[:, None]) / 1, 0, 1)
    C[~mask] = cv2.blur(np.where(mask[..., None], C, 0), (9, 9))[~mask] / np.maximum(cv2.blur(mask.astype(np.float32), (9, 9)), .02)[~mask][..., None]
    o = np.dstack([np.clip(C, 0, 1), a]); cv2.imwrite(out or f'{d}/{name}.png', (o * 255).round().astype(np.uint8)); print(name, 'malt %.0f s' % (time.time() - t), flush=True)
def flate(ids, d, fn, h=760, bg=(28, 24, 20)):
    T = []
    for i in ids:
        q = cv2.imread(f'{d}/{i}.png', -1).astype(np.float32); a = q[..., 3:] / 255; T.append(cv2.resize((q[..., :3] * a + np.array(bg) * (1 - a)).astype(np.uint8), None, fx=h / q.shape[0], fy=h / q.shape[0], interpolation=cv2.INTER_AREA))
    cv2.imwrite(fn, np.hstack(T))
if __name__ == '__main__':
    d = sys.argv[1]
    for n in sys.argv[2:]: mal(n, d)
