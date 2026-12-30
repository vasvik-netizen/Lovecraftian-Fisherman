"""python3 tools/teksturer/planter.py [--ark-bare]
Maler plantearket (assets/textures/planter.webp, 4 x 4 ruter på 512) og lager plantemodellene av kryssende kort.
Kortene har materialnummer 30 i alfa, stammene vanlige flater (se merk.py)."""
import json, struct, sys, os, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
ROT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); R = 512; S = 3
def h(c, f=1.0): c = c.lstrip('#'); return tuple(int(max(0, min(255, int(c[i:i+2], 16)*f))) for i in (0, 2, 4))
def mix(a, b, t): return tuple(int(x+(y-x)*t) for x, y in zip(a, b))
class Rute:
    def __init__(s, seed): s.im = Image.new('RGBA', (R*S, R*S), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.r = np.random.default_rng(seed)
    def poly(s, p, c): s.d.polygon([(x*S, y*S) for x, y in p], fill=c+(255,))
    def strå(s, x, y, L, a, bøy, w, c, lys=1.35, n=9, spiss=.9):
        """et strå fra (x, y), a = helning, bøy = hvor mye det faller over. Lys og mørk side."""
        P = []; W = []; ang = a
        for i in range(n+1): P.append((x, y)); W.append(w*(1-(i/n)**1.6*spiss)); ang += bøy/n*(1+i/n); x += math.sin(ang)*L/n; y -= math.cos(ang)*L/n
        P = np.array(P); d = np.gradient(P, axis=0); nn = np.stack([-d[:, 1], d[:, 0]], 1)/(np.linalg.norm(d, axis=1)[:, None]+1e-6); W = np.array(W)[:, None]/2
        A, B = P-nn*W, P+nn*W; s.poly(np.concatenate([A, B[::-1]]), h('#000000') if c is None else c); s.poly(np.concatenate([A, (P-nn*W*.1)[::-1]]), tuple(min(255, int(q*lys)) for q in c)); return P
    def blad(s, x, y, L, w, a, c, lys=1.3):
        ca, sa = math.sin(a), -math.cos(a); q = lambda u, v: (x+ca*u-sa*v, y+sa*u+ca*v)
        s.poly([q(0, 0), q(L*.35, -w/2), q(L, 0), q(L*.35, w/2)], c); s.poly([q(0, 0), q(L*.35, -w/2), q(L, 0)], tuple(min(255, int(k*lys)) for k in c))
    def ferdig(s):
        a = np.asarray(s.im.resize((R, R), Image.LANCZOS)).copy(); full = np.asarray(s.im.convert('RGBA').resize((R, R), Image.NEAREST)); m = full[..., 3] < 200
        i = nd.distance_transform_edt(m, return_distances=False, return_indices=True); a[..., :3] = full[..., :3][i[0], i[1]]; a[:2] = a[:2]*[1, 1, 1, 0]; a[:, :2, 3] = 0; a[:, -2:, 3] = 0; return a
GR = ('#26241a', '#3a3722', '#544d2c', '#6e6238', '#8a7a48')
def gress(s, n, hoy, spre, bøy, w, farger, tørr=.25):
    r = s.r
    for i in range(n):
        f = i/n; k = farger[min(len(farger)-1, int(f*len(farger)))]; c = h(k, r.uniform(.85, 1.15)); c = mix(c, h('#7f5038'), r.uniform(.3, .8)) if r.random() < tørr else c
        x = 256+r.normal(0, 1)*spre*.45; x = min(420, max(92, x)); a = (x-256)/256*.55+r.normal(0, .12); s.strå(x, 514, hoy*r.uniform(.45, 1)*(1-.15*f), a, r.normal(0, .25)+np.sign(a)*r.uniform(.1, bøy), w*r.uniform(.6, 1.2), c)
def aks(s, n, hoy, c1, c2):
    r = s.r
    for i in range(n):
        a = r.normal(0, .16); P = s.strå(256+r.normal(0, 60), 514, hoy*r.uniform(.8, 1.05), a, r.normal(0, .35), 5, h(c1, r.uniform(.8, 1.1)), spiss=.5)
        for j in range(6, len(P)):
            for k in range(5): s.blad(*(P[j]+r.normal(0, 3, 2)), r.uniform(14, 26), 7, r.normal(0, .5)+a, h(c2, r.uniform(.75, 1.25)))
def lyng(s, n, blom, seed_c=('#231a16', '#3a2a22', '#4e4028')):
    r = s.r
    for i in range(n):
        f = i/n; a = r.uniform(-1.05, 1.05); P = s.strå(256+a*70+r.normal(0, 16), 512, r.uniform(200, 380)*(1-.25*abs(a)), a*.75, r.normal(0, .5), 5, h('#2a1d18', r.uniform(.8, 1.3)), spiss=.6)
        for j in range(2, len(P)):
            for k in range(5):
                p = P[j]+r.normal(0, 7, 2); top = j/len(P); bl = r.random() < blom*top*1.5; c = h(('#4e2f34', '#643f44', '#7c545a')[r.integers(3)], .8+.35*f) if bl else h(seed_c[r.integers(3)], .75+.6*f)
                s.blad(p[0], p[1], r.uniform(14, 26), r.uniform(7, 11), a+r.normal(0, .8), c)
def ark():
    U = [Rute(100+i) for i in range(16)]
    gress(U[0], 95, 430, 170, .9, 13, GR); gress(U[1], 60, 380, 190, 1.2, 12, GR[1:]); aks(U[1], 9, 470, '#6e6238', '#8d7648')
    lyng(U[2], 46, .75); lyng(U[3], 40, .25, ('#26241a', '#3b3a22', '#565130'))
    gress(U[4], 34, 490, 120, .35, 15, ('#26241a', '#3f3b24', '#5d5530', '#7a6c3e'), .15)
    r = U[4].r
    for i in range(7):
        P = U[4].strå(256+r.normal(0, 60), 514, 450*r.uniform(.8, 1), r.normal(0, .08), r.normal(0, .1), 6, h('#5d5530'), spiss=.3); q = P[-1]; v = P[-1]-P[-2]; v = v/np.linalg.norm(v); nn = np.array([-v[1], v[0]]); U[4].poly([q-nn*8-v*50, q-nn*9, q+v*6, q+nn*9, q+nn*8-v*50], h('#3a2217')); U[4].poly([q-nn*8-v*50, q-nn*9, q+v*6, q-nn*1-v*50], h('#64402a'))
    gress(U[5], 50, 330, 160, .8, 10, ('#2c3a1e', '#43542a', '#5d6e34', '#7a8a42'), 0); r = U[5].r
    for i in range(15):
        P = U[5].strå(256+r.normal(0, 85), 514, r.uniform(280, 440), r.normal(0, .2), r.normal(0, .3), 5, h('#4d5c2e'), spiss=.4); x, y = P[-1]; c = ('#8a76a8', '#c9b45a', '#b9b4a4')[i % 3]
        for k in range(9): U[5].blad(x, y, r.uniform(17, 25), 12, k*2*math.pi/9+r.normal(0, .1), h(c, r.uniform(.8, 1.1)))
        U[5].d.ellipse([(x-6)*S, (y-6)*S, (x+6)*S, (y+6)*S], fill=h('#5c4a22')+(255,))
    r = U[6].r   # tare, høye blader
    for i in range(20):
        c = h(('#2b2412', '#40341a', '#594722', '#6f5a2c')[min(3, i//5)], r.uniform(.9, 1.1)); x = 256+r.normal(0, 85); P = U[6].strå(x, 514, r.uniform(280, 440), r.normal(0, .15), r.normal(0, .8), r.uniform(18, 34), c, 1.22, 14, .8)
        for j in range(3, 12, 2): U[6].blad(*P[j], r.uniform(50, 95), 15, r.normal(0, .8), c)
    r = U[7].r   # tang i haug, sett ovenfra
    for i in range(170):
        a = r.uniform(0, 6.28); d = 150*math.sqrt(r.random()); c = h(('#1f1a0e', '#2f2713', '#43371a', '#5a4a24')[min(3, i//43)], r.uniform(.85, 1.15)); U[7].strå(256+math.cos(a)*d*1.1, 256+math.sin(a)*d*.8, r.uniform(60, 130), a+1.57+r.normal(0, .9), r.normal(0, 1.4), r.uniform(9, 20), c, 1.3)
    for u, t in ((U[8], 1.0), (U[9], .62)):   # granbar: grein fra venstre, nåler henger
        r = u.r; G = ('#141c17', '#1c2a20', '#28382a', '#374a35')
        for lag in range(4):
            for g in range(int(10*t)+3):
                f = r.random(); x0 = 8+f*400; sd = r.choice([-1, 1]); y0 = 235+f*50; L = (1-f*.72)*r.uniform(110, 210); a = math.pi/2+sd*r.uniform(.45, .95); P = u.strå(x0, y0, L, a, -sd*.35+.4, 7, h('#241a16'), spiss=.6)
                for j in range(1, len(P)):
                    for k in range(7): u.blad(*(P[j]+r.normal(0, 4, 2)), r.uniform(24, 46), 6, math.pi/2+r.choice([-1, 1])*r.uniform(.35, 1.2)+.35, h(G[lag], r.uniform(.8, 1.25)))
        u.strå(0, 236, 470, math.pi/2, .18, 14, h('#2b201b'), spiss=.8)
    for u, C in ((U[10], ('#3a3a1c', '#5a5226', '#7d6c30', '#a08a42')), (U[11], ('#3a2a18', '#5f3c20', '#85552a', '#a87638'))):
        r = u.r
        for i in range(12): u.strå(256, 470, r.uniform(180, 400), r.uniform(-1.2, 1.2), r.normal(0, .5), 6, h('#2a2220'), spiss=.7)
        for i in range(520): a = r.uniform(0, 6.28); d = 215*r.random()**.6; u.blad(256+math.cos(a)*d, 250+math.sin(a)*d*.95, r.uniform(20, 36), r.uniform(14, 22), r.uniform(1.8, 4.5), h(C[min(3, int(i/130))], r.uniform(.8, 1.2)))
    r = U[12].r   # bregne
    for i in range(11):
        a = -1.15+2.3*(i*7 % 11)/10; c = h(('#33311b', '#574524', '#7a5228')[min(2, i//4)]); P = U[12].strå(256, 512, 400*r.uniform(.8, 1), a*.7, a*1.0, 6, c, n=22)
        for j in range(3, len(P)-1):
            v = P[j+1]-P[j]; b = math.atan2(v[0], -v[1]); L = 62*(1-(j/len(P))**1.5)+6
            for q in (-1, 1): U[12].blad(*P[j], L, 14, b+q*1.15, tuple(int(k*r.uniform(.8, 1.15)) for k in c))
    r = U[13].r   # kjeks, tørre skjermer
    for i in range(6):
        P = U[13].strå(256+(i-2.5)*36, 514, r.uniform(330, 440), (i-2.5)*.07, r.normal(0, .2), 8, h('#4a3a2a'), spiss=.4); q = P[-1]
        for k in range(11): a = -1.1+2.2*k/10; e = U[13].strå(*q, r.uniform(42, 60), a, 0, 3, h('#5a4632'))[-1]; [U[13].blad(*e, 11, 8, r.uniform(-1.5, 1.5), h('#7d6748', r.uniform(.7, 1.2))) for _ in range(5)]
    lyng(U[14], 34, 0, ('#1e2418', '#2c3420', '#3f4528')); r = U[14].r
    for i in range(60): x, y = 256+r.normal(0, 90), 330+r.normal(0, 60); U[14].d.ellipse([(x-6)*S, (y-6)*S, (x+6)*S, (y+6)*S], fill=h(('#1a1522', '#5a1f24')[i % 2])+(255,)); U[14].d.ellipse([(x-4)*S, (y-4)*S, (x-1)*S, (y-1)*S], fill=h('#8a7a80')+(255,))
    gress(U[15], 130, 210, 210, 1.0, 11, GR[:4], .1)
    A = np.zeros((4*R, 4*R, 4), np.uint8)
    for i, u in enumerate(U): A[i//4*R:i//4*R+R, i % 4*R:i % 4*R+R] = u.ferdig()
    im = Image.fromarray(A); im.save(ROT+'/assets/textures/planter.webp', quality=93, method=5, exact=True); return im

class Modell:
    def __init__(s): s.P, s.N, s.C, s.U, s.I = [], [], [], [], []
    def kort(s, rute, pts, nor, col, spei=False):
        """pts: nede v, nede h, oppe h, oppe v"""
        x, y = rute % 4, rute//4; e = .004; u0, u1 = (x+1-e, x+e) if spei else (x+e, x+1-e); uv = [(u0, y+1-e), (u1, y+1-e), (u1, y+e), (u0, y+e)]; o = len(s.P)
        s.P += pts; s.U += [(a/4, b/4) for a, b in uv]; s.C += [tuple(c)+(244,) for c in col]; s.N += nor; s.I += [o, o+1, o+2, o, o+2, o+3]
    def staa(s, rute, w, hoy, yaw, lean=0, off=(0, 0), y=-.06, k=(.42, 1.0), spei=False):
        c, q = math.cos(yaw), math.sin(yaw); p = lambda a, b: (off[0]+c*a-q*b, 0, off[1]+q*a+c*b); g = lambda a, b, yy: (p(a, b)[0], yy, p(a, b)[2]); n = np.array([-q*.35, 1, c*.35]); n = tuple(n/np.linalg.norm(n)); lo, hi = [int(255*v) for v in k]
        s.kort(rute, [g(-w/2, 0, y), g(w/2, 0, y), g(w/2, lean, hoy+y), g(-w/2, lean, hoy+y)], [n]*4, [(lo,)*3]*2+[(hi,)*3]*2, spei)
    def stamme(s, pts, rad, nr, col, n=6, m=1.2):
        o = len(s.P); L = 0; rnd = max(1, round(2*math.pi*max(rad)/m*2))/2 if nr != 24 else 1
        for i, (p, r) in enumerate(zip(pts, rad)):
            if i: L += np.linalg.norm(np.subtract(p, pts[i-1]))
            for j in range(n+1): a = 2*math.pi*j/n; d = (math.cos(a), 0, math.sin(a)); s.P.append((p[0]+d[0]*r, p[1], p[2]+d[2]*r)); s.N.append(d); s.C.append(tuple(col)+(nr*8+4,)); s.U.append((j/n*rnd, -L/m))
        for i in range(len(pts)-1):
            for j in range(n): a = o+i*(n+1)+j; b = a+n+1; s.I += [a, b, a+1, a+1, b, b+1]
    def lagre(s, navn):
        f = ROT+f'/assets/models/{navn}.glb'; P, N, C, U = np.array(s.P, '<f4'), np.array(s.N, '<f4'), np.array(s.C, float), np.array(s.U, '<f4'); c = C/255; c[:, :3] = c[:, :3]**2.2; C = np.round(c*65535).astype('<u2'); I = np.array(s.I, '<u2')
        # Godot regner medurs som forside i glb-ens motsatte retning; kortene er tosidige, stammene er vendt her.
        buf = b''.join(a.tobytes() for a in (P, N, C, U, I)); off = np.cumsum([0]+[a.nbytes for a in (P, N, C, U, I)]); buf += b'\0'*(-len(buf) % 4)
        A = [dict(bufferView=0, componentType=5126, count=len(P), type='VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(P), type='VEC3'), dict(bufferView=2, componentType=5123, normalized=True, count=len(P), type='VEC4'), dict(bufferView=3, componentType=5126, count=len(P), type='VEC2'), dict(bufferView=4, componentType=5123, count=len(I), type='SCALAR')]
        j = dict(asset=dict(version='2.0', generator='planter.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=navn)], materials=[dict(name='Body', doubleSided=True)], meshes=[dict(name=navn, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=2, TEXCOORD_0=3), indices=4, material=0)])], accessors=A, bufferViews=[dict(buffer=0, byteOffset=int(off[i]), byteLength=int(off[i+1]-off[i]), target=34963 if i == 4 else 34962) for i in range(5)], buffers=[dict(byteLength=len(buf))])
        q = json.dumps(j).encode(); q += b' '*(-len(q) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(q)+len(buf))+struct.pack('<I4s', len(q), b'JSON')+q+struct.pack('<I4s', len(buf), b'BIN\0')+buf)
        i = f+'.import'; t = open(i).read() if os.path.exists(i) else '[remap]\n\nimporter="scene"\n\n[params]\n\nmeshes/generate_lods=false\n'; open(i, 'w').write(t.replace('meshes/generate_lods=true', 'meshes/generate_lods=false')); print(navn, len(s.I)//3, 'trekanter')
def modeller():
    T = math.pi
    m = Modell(); [m.staa(r_, w, hh, y, l, o, spei=sp) for r_, w, hh, y, l, o, sp in ((0, .85, .52, .1, .10, (0, .05), 0), (0, .8, .46, 1.25, -.08, (.05, 0), 1), (1, .8, .62, 2.3, .06, (-.03, 0), 0), (15, .95, .32, .7, .16, (.10, .18), 0), (15, .9, .30, 1.9, -.16, (-.14, -.1), 1))]; m.lagre('grass_tuft')
    m = Modell(); [m.staa(r_, w, hh, y, l, o, spei=sp) for r_, w, hh, y, l, o, sp in ((2, .82, .42, .0, .10, (0, .10), 0), (2, .78, .40, 1.05, -.10, (.05, -.05), 1), (3, .80, .38, 2.1, .10, (-.06, 0), 0), (14, .86, .26, .5, .2, (.0, .24), 0), (3, .74, .30, 1.57, -.2, (-.22, 0), 1))]; m.lagre('heather')
    m = Modell(); [m.staa(4, .8, 1.35*q, y, l, spei=sp) for q, y, l, sp in ((1, .1, .08, 0), (.9, 1.15, -.08, 1), (.95, 2.2, .05, 0))]; m.lagre('reed')
    m = Modell(); [m.staa(r_, .55, .38*q, y, l, spei=sp) for r_, q, y, l, sp in ((5, 1, .1, .06, 0), (5, .9, 1.2, -.06, 1), (5, .95, 2.2, .06, 0))]; m.lagre('flower_tuft')
    m = Modell(); [m.staa(6, 1.0, 3.1*q, y, .25, k=(.5, 1), spei=sp) for q, y, sp in ((1, .2, 0), (.85, 1.3, 1), (.95, 2.3, 0))]; m.lagre('kelp_tall')
    m = Modell(); [m.staa(12, .95, .62*q, y, l, spei=sp) for q, y, l, sp in ((1, .1, .16, 0), (.85, 1.2, -.14, 1), (.9, 2.2, .12, 0))]; m.lagre('bregne')
    m = Modell(); [m.staa(13, .8, 1.0*q, y, l, spei=sp) for q, y, l, sp in ((1, .3, .06, 0), (.85, 1.7, -.08, 1))]; m.staa(15, .8, .3, .9, .1); m.lagre('kjeks')
    m = Modell()
    for y, d, hh in ((0, 1.0, .10), (.9, .72, .20)):   # to lag med tang, hvelvet
        c, s = math.cos(y)*d, math.sin(y)*d; e = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; x0, y0 = 3, 1; o = len(m.P)
        for (a, b) in e: m.P.append((c*a-s*b, -.01, (s*a+c*b)*.8)); m.U.append(((x0+.5+a*.49)/4, (y0+.5+b*.49)/4)); m.C.append((160, 160, 160, 244)); m.N.append((0, 1, 0))
        m.P.append((0, hh, 0)); m.U.append(((x0+.5)/4, (y0+.5)/4)); m.C.append((255, 255, 255, 244)); m.N.append((0, 1, 0)); m.I += sum([[o+i, o+(i+1) % 4, o+4] for i in range(4)], [])
    m.staa(6, .5, .30, .6, .25, (.3, .1)); m.lagre('kelp_pile')
    for navn, H, topp, br, n, sd in (('pine_a', 6.2, 1.25, 1.75, 11, 5), ('pine_b', 4.5, 1.0, 1.35, 9, 6)):   # vindskeiv gran
        r = np.random.default_rng(sd); m = Modell(); mid = lambda t: (topp*t**1.8, -.15+t*H, 0); ts = [0, .15, .35, .6, .85, 1]; m.stamme([mid(t) for t in ts], [.19*(1-t)**.8*H/6+.012 for t in ts], 22, (62, 50, 44))
        for i in range(n):
            t = .17+.80*(i/(n-1))**.92; L = br*(1-t)**.75+.22; k = 4 if t < .8 else 3; a0 = r.uniform(0, 6.28)
            for q in range(k):
                a = a0+q*2*T/k+r.normal(0, .25); l = L*r.uniform(.7, 1.15)*(1.25 if math.cos(a) > 0 else .72); fall = l*r.uniform(.22, .45)*(1.2-t); d = np.array([math.cos(a), 0, math.sin(a)]); v = np.array([-d[2], 0, d[0]]); c = np.array(mid(t)); w = l*.42; til = np.array([0, r.uniform(.15, .5)*w, 0]); a_ = c-v*w-til; b_ = c+v*w+til; e_ = c+d*l+np.array([0, -fall, 0]); br_ = int(255*(.62+.38*t))
                x, y = (8+q % 2) % 4, 2; g = lambda u, vv: ((x+.004+u*.992)/4, (y+.004+vv*.992)/4); o = len(m.P); nn = d*.55+np.array([0, .84, 0]); nn = tuple(nn/np.linalg.norm(nn))
                m.P += [tuple(a_), tuple(b_), tuple(e_+v*w+til), tuple(e_-v*w-til)]; m.U += [g(0, 0), g(0, 1), g(1, 1), g(1, 0)]; m.C += [(int(br_*.5),)*3+(244,)]*2+[(br_,)*3+(244,)]*2; m.N += [nn]*4; m.I += [o, o+1, o+2, o, o+2, o+3]
        m.staa(9, .5, .8, .4, 0, (topp, 0), H-.85); m.lagre(navn)
    r = np.random.default_rng(9); m = Modell(); m.stamme([(0, -.3, 0), (.08, 1.4, .03), (.02, 3.2, .0), (.06, 5.0, .08)], [.14, .105, .07, .02], 24, (176, 170, 156))
    for i in range(16):
        t = .32+.68*i/15; a = i*2.4; l = 1.15*math.sin(math.pi*min(1, .22+t*.72))+.1; c = np.array([math.cos(a)*l*.62, t*5.2, math.sin(a)*l*.62]); w = r.uniform(.62, .95); y = a+T/2+r.normal(0, .4)
        m.staa(10+i % 2, 2*w*.95, 1.9*w, y, r.normal(0, .3), (c[0], c[2]), c[1]-w, (.62, 1.0), bool(i % 3 == 0))
        if i % 2: m.stamme([(0, c[1]-.5, 0), tuple(c*[1.1, 1, 1.1])], [.03, .008], 24, (120, 112, 104), 3)
    m.lagre('birch_leaf')
def busker():
    """Kratt og småtrær av de samme rutene: vier, einer, tornekratt, høyt gress og ung bjørk."""
    r = np.random.default_rng(31); m = Modell()   # vier, 2 m, mange stammer
    for i in range(5):
        a = i*1.26; e = (math.cos(a)*.62, 1.15, math.sin(a)*.62); m.stamme([(math.cos(a)*.1, -.2, math.sin(a)*.1), (e[0]*.6, .6, e[2]*.6), e], [.035, .025, .008], 22, (58, 46, 40), 3)
        m.staa(11 if i % 2 else 10, 1.35, 1.25, a+math.pi/2+r.normal(0, .3), r.normal(0, .2), (e[0]*.8, e[2]*.8), .42+r.uniform(0, .35), (.45, 1), bool(i % 2))
    m.staa(11, 1.3, 1.1, .4, 0, (0, 0), 1.0, (.7, 1)); m.lagre('vier')
    m = Modell()                                  # einer, tett og mørk
    for i in range(3): m.staa(14, 1.05-.1*i, 1.5-.25*i, i*1.05, .05*(i-1), k=(.3, .85), spei=bool(i % 2))
    for i in range(3): m.staa(14, 1.1, .75, i*1.05+.5, .22, (math.cos(i*2.1)*.35, math.sin(i*2.1)*.35), k=(.3, .8)); 
    m.lagre('einer')
    m = Modell()                                  # tornekratt, lavt og bredt
    for i in range(5): a = i*1.26; m.staa(3 if i % 2 else 2, 1.5, .95, a, .25, (math.cos(a)*.4, math.sin(a)*.4), k=(.35, .9), spei=bool(i % 2))
    m.staa(12, 1.3, .8, .3, .1, k=(.5, 1)); m.lagre('kratt')
    m = Modell(); [m.staa(q, 1.2, h_, y, l, spei=bool(k_)) for q, h_, y, l, k_ in ((1, 1.15, .2, .1, 0), (1, 1.0, 1.3, -.1, 1), (0, .8, 2.3, .15, 0), (4, 1.05, .8, .05, 1))]; m.lagre('storgress')
    m = Modell(); m.stamme([(0, -.2, 0), (.05, 1.2, .02), (.16, 2.4, .05), (.32, 3.5, .06)], [.075, .055, .035, .01], 24, (150, 142, 130), 5)
    for i in range(7): t = .34+.62*i/6; a = i*2.4; l = .55*(1.15-t); m.staa(10+i % 2, 1.15*(1.25-t*.6), 1.05*(1.2-t*.5), a+1.57, r.normal(0, .2), (math.cos(a)*l+.2*t*t, math.sin(a)*l), t*3.4-.45, (.6, 1), bool(i % 2))
    m.lagre('bjork_ung')
if __name__ == '__main__':
    if '--busker' in sys.argv: busker(); sys.exit()
    ark()
    if '--ark-bare' not in sys.argv: modeller(); busker()
