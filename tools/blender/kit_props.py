"""Geometry kit for props.py (boat, buildings, props). Adapted from kit_creatures.py.
Everything is authored in GAME space: metres, Y up, forward -Z, starboard/right = +X."""
import bpy, math, random, json, struct, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import bmesh

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models'))
pi, sin, cos = math.pi, math.sin, math.cos
V = Vector
T = Matrix.Translation
def RX(d): return Matrix.Rotation(math.radians(d), 4, 'X')
def RY(d): return Matrix.Rotation(math.radians(d), 4, 'Y')
def RZ(d): return Matrix.Rotation(math.radians(d), 4, 'Z')
def rnd(a, b): return random.uniform(a, b)
def C(h):
    h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def col(c): return C(c) if isinstance(c, str) else tuple(c)
def mix(a, b, t):
    a, b = col(a), col(b); t = max(0, min(1, t)); return tuple(x+(y-x)*t for x, y in zip(a, b))
def sh(c, f): return tuple(max(0, min(1, x*f)) for x in col(c))
def nz(p, s=1.0, o=0.0): return noise.noise(V((p[0]*s+o+.13, p[1]*s+o*1.7+.31, p[2]*s-o+.57)))
def lin(x): return x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4
def lerp(a, b, t): return a+(b-a)*t
def smooth(a, b, x):
    t = max(0, min(1, (x-a)/(b-a))); return t*t*(3-2*t)
def curve(keys, t):
    """smoothstep-free piecewise-linear over [(t, v)] -> float"""
    if t <= keys[0][0]: return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]: return lerp(a[1], b[1], (t-a[0])/(b[0]-a[0]))
    return keys[-1][1]
UP = V((0, 1, 0))

class Part:
    def __init__(s, name, pivot=(0, 0, 0), parent=None):
        s.name, s.pivot, s.parent = name, V(pivot), parent
        s.v, s.f, s.c, s.m, s.j, s.ao = [], [], [], [], [], []
        s.M = Matrix.Identity(4); s.dm = 0      # dm: materialet flatene får når ikke annet er sagt (2 og opp er egne navn i build)
    def tris(s): return sum(len(f)-2 for f in s.f)
    def add(s, vs, fs, c, mat=0, jit=.05, fix=True, ao=True, out=None):
        """fix: recalc normals of a closed solid; out: explicit outward vector / function(face centre)"""
        vs = [V(p) for p in vs]
        if callable(c): cs = [col(c(p)) for p in vs]
        elif isinstance(c, list): cs = [col(x) for x in c]
        else: cs = [col(c)]*len(vs)
        fs = [tuple(f) for f in fs]
        if out is not None:
            g = []
            for f in fs:
                n = V((0, 0, 0)); ce = sum((vs[i] for i in f), V((0, 0, 0)))/len(f)
                for a, b in zip(f, f[1:]+f[:1]): n += (vs[a]-ce).cross(vs[b]-ce)
                o = out(ce) if callable(out) else V(out)
                g.append(f if n.dot(o) >= 0 else tuple(reversed(f)))
            fs = g
        elif fix:
            bm = bmesh.new(); bv = [bm.verts.new(p) for p in vs]; bm.verts.index_update()
            for f in fs:
                try: bm.faces.new([bv[i] for i in f])
                except ValueError: pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        vs = [s.M @ p for p in vs]; o = len(s.v); s.v += vs; s.c += cs
        for f in fs:
            s.f.append(tuple(i+o for i in f)); s.m.append(mat or s.dm); s.j.append(1+rnd(-jit, jit)); s.ao.append(ao and mat != 1)
    def warp(s, fn, a=0):
        for i in range(a, len(s.v)): s.v[i] = V(fn(s.v[i]))
    def quad(s, pts, n, c, both=False, tri=False, **k):
        F = [(0, i, i+1) for i in range(1, len(pts)-1)] if both or tri else [tuple(range(len(pts)))]
        s.add(pts, F, c, out=n, **k)
        if both: s.add([V(p)-V(n).normalized()*.012 for p in pts], F, c if not callable(both) else both, out=-V(n), **k)
    # -- primitives
    def loft(s, rings, c, cap0=True, cap1=True, closed=True, **k):
        vs, fs, cs, st = [], [], [], []
        for i, r in enumerate(rings):
            r = r if isinstance(r, list) else [r]; st.append((len(vs), len(r))); vs += r
            if isinstance(c, list):
                e = c[min(i, len(c)-1)]; cs += (e if isinstance(e, list) else [e]*len(r))
        for (a, n), (b, m) in zip(st, st[1:]):
            N = max(n, m)
            for j in range(N if closed else N-1):
                q = (j+1) % N
                if n == 1: fs.append((a, b+q, b+j))
                elif m == 1: fs.append((a+j, a+q, b))
                else: fs.append((a+j, a+q, b+q, b+j))
        for flag, (a, n) in ((cap0, st[0]), (cap1, st[-1])):
            if flag and n > 2: fs.append(tuple(range(a, a+n)))
        s.add(vs, fs, cs if isinstance(c, list) else c, **k)
    def tube(s, path, rad, c, n=6, up=(0, 0, -1), tip=False, **k):
        path = [V(p) for p in path]; rings = []; u = V(up)
        for i, p in enumerate(path):
            t = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized(); u = u-t*u.dot(t)
            if u.length < 1e-3: u = t.orthogonal()
            u.normalize(); w = t.cross(u); r = rad[i] if isinstance(rad, (list, tuple)) else rad
            if tip and i == len(path)-1: rings.append([p]); continue
            rings.append([p+w*sin(2*pi*(j+.5)/n)*r+u*cos(2*pi*(j+.5)/n)*r for j in range(n)])
        s.loft(rings, c, **k)
    def lathe(s, ce, prof, c, n=8, axis='y', ph=0, cap0=True, cap1=True, **k):
        """prof: [(r, h)] along the axis"""
        ce = V(ce); R = []
        for r, h in prof:
            ring = []
            for i in range(1 if r == 0 else n):
                a = 2*pi*(i+ph)/n; p = V((sin(a)*r, h, cos(a)*r))
                if axis == 'z': p = V((p.x, p.z, p.y))
                if axis == 'x': p = V((p.y, p.x, p.z))
                ring.append(ce+p)
            R.append(ring)
        s.loft(R, c, cap0=cap0, cap1=cap1, **k)
    def blob(s, ce, r, c, seg=7, rings=4, wob=0, rot=None, **k):
        ce = V(ce); r = (r,)*3 if not isinstance(r, tuple) else r; out = []
        for i in range(rings+1):
            th = pi*i/rings; ring = []
            for j in range(1 if i in (0, rings) else seg):
                a = 2*pi*(j+.5*(i % 2))/seg; p = V((sin(th)*sin(a)*r[0], cos(th)*r[1], -sin(th)*cos(a)*r[2]))*(1+rnd(-wob, wob))
                ring.append((rot @ p if rot else p)+ce)
            out.append(ring)
        s.loft(out, c, **k)
    def box(s, ce, sz, c, rot=None, taper=1.0, skip='', wob=0, **k):
        """skip: faces to leave out, any of 'dunefw' (down, up, north -z, east +x, far +z, west -x)"""
        ce = V(ce); vs = []
        for y in (-1, 1):
            t = taper if y > 0 else 1
            for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = V((x*sz[0]/2*t, y*sz[1]/2, z*sz[2]/2*t))+V((rnd(-wob, wob), rnd(-wob, wob), rnd(-wob, wob))); vs.append((rot.to_3x3() @ p if rot else p)+ce)
        F = dict(d=(0, 1, 2, 3), u=(4, 5, 6, 7), n=(0, 1, 5, 4), e=(1, 2, 6, 5), f=(2, 3, 7, 6), w=(3, 0, 4, 7))
        s.add(vs, [f for q, f in F.items() if q not in skip], c, out=lambda p: p-ce, **k)
    def bar(s, a, b, w, h, c, up=UP, skip_ends=False, w2=None, **k):
        """rectangular beam from a to b"""
        a, b = V(a), V(b); t = (b-a).normalized(); u = V(up)-t*V(up).dot(t)
        if u.length < 1e-3: u = t.orthogonal()
        u.normalize(); r = t.cross(u); vs = []
        for p, q in ((a, 1), (b, (w2 or w)/w)): vs += [p+r*x*w/2*q+u*y*h/2*q for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]+([] if skip_ends else [(0, 1, 2, 3), (4, 5, 6, 7)])
        ce = (a+b)/2; s.add(vs, F, c, out=lambda p: p-ce, **k)
    def spike(s, a, b, r, c, n=3, **k):
        a, b = V(a), V(b); d = (b-a).normalized(); k.setdefault('out', lambda p: (p-a)-d*(p-a).dot(d)); s.tube([a, b], [r, 0], c, n=n, tip=True, cap0=False, up=(.3, .1, 1), **k)
    def torus(s, ce, R, r, c, axis='x', n=9, m=5, squash=1, **k):
        ce = V(ce); vs = []; fs = []
        for i in range(n):
            a = 2*pi*i/n
            for j in range(m):
                b = 2*pi*j/m; q = R+r*cos(b); x, y, z = q*cos(a), q*sin(a), r*sin(b)*squash
                vs.append(ce+(V((z, x, y)) if axis == 'x' else V((x, z, y)) if axis == 'y' else V((x, y, z))))
        for i in range(n):
            for j in range(m): fs.append((i*m+j, (i+1) % n*m+j, (i+1) % n*m+(j+1) % m, i*m+(j+1) % m))
        s.add(vs, fs, c, **k)
    def rope(s, a, b, r, c, sag=0, seg=4, n=3, **k):
        a, b = V(a), V(b); s.tube([a.lerp(b, i/seg)-UP*sag*4*(i/seg)*(1-i/seg) for i in range(seg+1)], r, c, n=n, cap0=False, cap1=False, **k)
    def grid(s, rows, c, n, both=None, drop=None, **k):
        """open surface of a point grid; n outward; both=colour of the back side; drop(i,j)->skip the cell"""
        m, w = len(rows), len(rows[0]); g = [V(q) for r in rows for q in r]
        if isinstance(n, tuple) and n[0] == 'ref':      # one consistent winding, sign taken from the first cell
            up = (g[1]-g[0]).cross(g[w]-g[0]).dot(V(n[1])) > 0
            F = [t for i in range(m-1) for j in range(w-1) for q in [i*w+j] for t in ((q, q+1, q+w+1), (q, q+w+1, q+w))]; B = [f[::-1] for f in F]
            s.add(g, F if up else B, c, fix=False, **k)
            if both is not None: s.add([q*.985 for q in g], B if up else F, both, fix=False, **k)
            return
        F = [(i*w+j, i*w+j+1, i*w+w+j+1, i*w+w+j) for i in range(m-1) for j in range(w-1) if not (drop and drop(i, j))]
        if both is not None: F = [t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]
        s.add(g, F, c, out=n, **k)
        if both is not None:
            z = [V((0, 0, 0)) for _ in g]
            for f in F:
                a = (g[f[1]]-g[f[0]]).cross(g[f[-1]]-g[f[0]]); ce = g[f[0]]
                if a.dot(n(ce) if callable(n) else V(n)) < 0: a = -a
                for i in f: z[i] += a
            g = [q-(a.normalized() if a.length > 1e-9 else a)*.012 for q, a in zip(g, z)]
            s.add(g, F, both if both is not True else c, out=(lambda p: -n(p)) if callable(n) else -V(n), **k)

# ---------------------------------------------------------------- lettering
FONT = dict(T='0424 1410', E='0004 0424 0222 0020', R='0004 0424 2422 2202 1220', N='0004 0420 2420', A='0014 1420 0121', K='0004 0224 0220', O='0004 0424 2420 2000',
            M='0004 0412 1224 2420', B='0004 0424 2422 0222 2220 2000', U='0400 0020 2024', H='0004 2024 0222', V='0410 1024', S='2404 0402 0222 2220 2000', I='1014', G='2404 0400 0020 2022 2212', D='0004 0414 1423 2321 2110 1000', L='0400 0020')
def text(P, s, ce, u, h, c, n, w=.16, v=UP, **k):
    ce, u, v, n = V(ce), V(u), V(v), V(n); g = h/4; W = len(s)*3*g-g; x0 = -W/2
    for i, ch in enumerate(s):
        for st in FONT.get(ch, '').split():
            a, b = [ce+u*(x0+i*3*g+int(st[q])*g)+v*(int(st[q+1])-2)*g for q in (0, 2)]
            d = (b-a).normalized()*g*w*2; r = n.cross(d); P.quad([a-d-r, b+d-r, b+d+r, a-d+r], n, c, ao=False, jit=.12, **k)

# ---------------------------------------------------------------- architecture
WOODG = '#7d7a72'
def weather(c, amt, grey=WOODG):
    return mix(sh(c, rnd(.82, 1.12)), sh(grey, rnd(.7, 1.1)), amt*rnd(0, 1)**1.6)
def wallv(P, a, b, y0, top, n, nrm, c, amt=.4, seg=2, batten=.03):
    """board-on-board vertical cladding from a to b. top(s 0..1)->y"""
    a, b, nrm = V(a), V(b), V(nrm)
    top = top if callable(top) else (lambda s, t=top: t)
    for i in range(n):
        s0, s1 = i/n, (i+1)/n; d = batten*(1+rnd(-.2, .4)) if i % 2 == 0 else 0; o = nrm*d; k = weather(c, amt)
        e = 0 if d else .035/(b-a).length; p0, p1 = a.lerp(b, max(0, s0-e))+o, a.lerp(b, min(1, s1+e))+o; t0, t1 = top(s0), top(s1); rows = []; bot = y0-rnd(.06, .11)
        for j in range(seg+1):
            q = (j/seg)**1.5; rows.append([V((p0.x, lerp(bot, t0, q), p0.z)), V((p1.x, lerp(bot, t1, q), p1.z))])
        P.grid(rows, [x for j in range(seg+1) for x in [sh(k, .72+.3*min(1, 1.6*j/seg))]*2], nrm)
        if d:
            for p, t, q in ((p0, t0, a-b), (p1, t1, b-a)): P.quad([V((p.x, t, p.z))-o*1.4, V((p.x, bot, p.z))-o*1.4]+[(p.x, lerp(bot, t, (j/seg)**1.5), p.z) for j in range(seg+1)], q, sh(k, .6))
def wallh(P, a, b, y0, y1, n, nrm, c, amt=.4, clip=None, lap=.035, split=True):
    """horizontal lapped cladding. clip(y)->(s0,s1)"""
    a, b, nrm = V(a), V(b), V(nrm); clip = clip or (lambda y: (0, 1)); h = (y1-y0)/n
    def pt(s, y, o): q = a.lerp(b, s)+nrm*o; return V((q.x, y, q.z))
    for i in range(n):
        ya, yb = y0+i*h-(.08 if i == 0 else 0), y0+(i+1)*h; l0, r0 = clip(ya); l1, r1 = clip(yb-1e-4)
        cuts = [0, rnd(.25, .75), 1] if split else [0, 1]
        for q0, q1 in zip(cuts, cuts[1:]):
            k = weather(c, amt); A, B, D, E = lerp(l0, r0, q0), lerp(l0, r0, q1), lerp(l1, r1, q1), lerp(l1, r1, q0)
            P.quad([pt(A, ya, lap), pt(B, ya, lap), pt(D, yb+.05, -.02), pt(E, yb+.05, -.02)], nrm, [k, k, sh(k, .9), sh(k, .9)])
            P.quad([pt(A, ya, lap), pt(B, ya, lap), pt(B, ya, 0), pt(A, ya, 0)], -UP, sh(k, .45), ao=False)
def stones(P, a, b, y0, y1, nu, nv, nrm, c='#6c6d6a', bulge=.07, y2=None):
    a, b, nrm = V(a), V(b), V(nrm); rows = []; y2 = y1 if y2 is None else y2
    for j in range(nv+1):
        r = []
        for i in range(nu+1):
            e = 0 < i < nu; m = 0 < j < nv; q = a.lerp(b, (i+(rnd(-.25, .25) if e and m else 0))/nu)+nrm*(rnd(-.3, 1)*bulge if e else 0)
            r.append(V((q.x, lerp(y0, lerp(y1, y2, i/nu), j/nv)+(rnd(-.06, .06) if m and e else 0), q.z)))
        rows.append(r)
    for j in range(nv):
        for i in range(nu):
            k = mix(sh(c, rnd(.65, 1.2)), '#5c6250', rnd(0, .35)); P.quad([rows[j][i], rows[j][i+1], rows[j+1][i+1], rows[j+1][i]], nrm, [sh(k, .72)]*2+[k]*2)
AMBER, DIMW, SICK = '#ffb04a', '#c8742c', '#9fce9a'
def pane(P, ce, u, n, w, h, lit):
    ce, u, n = V(ce), V(u), V(n)
    g = [ce+u*x*w/2+UP*y*h/2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if lit:
        k = sh(lit, rnd(.82, 1.0)); P.quad(g, n, [k, sh(k, .92), sh(k, .62), sh(k, .55)], mat=1, jit=0)
    else:
        k = sh('#2b363d', rnd(.8, 1.2)); P.quad(g, n, [sh(k, .7), sh(k, .9), sh(k, 1.7), k], ao=False)
def window(P, ce, u, n, w, h, lit=None, trim='#b9b6aa', nx=2, ny=2, sill=True, t=.09, head=False, boarded=None):
    """frame, recessed panes, muntins. ce = centre on the wall surface"""
    ce, u, n = V(ce), V(u), V(n); d = .11
    for i in range(nx):
        for j in range(ny): pane(P, ce+u*((i+.5)/nx-.5)*w+UP*((j+.5)/ny-.5)*h+n*.07, u, n, w/nx, h/ny, lit)
    tr = lambda: sh(trim, rnd(.8, 1.08))
    def piece(c0, su, sv, sn, c, sides='lrtb'):
        c0 = V(c0); p = lambda x, y, z: c0+u*x*su/2+UP*y*sv/2+n*z*sn
        F = dict(l=[(-1, -1, 0), (-1, 1, 0), (-1, 1, 1), (-1, -1, 1)], r=[(1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1)], t=[(-1, 1, 0), (1, 1, 0), (1, 1, 1), (-1, 1, 1)], b=[(-1, -1, 0), (1, -1, 0), (1, -1, 1), (-1, -1, 1)])
        P.quad([p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)], n, c)
        for q in sides: P.quad([p(*z) for z in F[q]], {'l': -u, 'r': u, 't': UP, 'b': -UP}[q], sh(c, .8))
    piece(ce-u*(w+t)/2, t, h+2*t, d, tr(), 'lr'); piece(ce+u*(w+t)/2, t, h+2*t, d, tr(), 'lr')
    piece(ce+UP*(h+t)/2, w, t, d, tr(), 'b')
    if head: piece(ce+UP*(h/2+t*1.5), w+4*t, t*.8, d*2.0, tr())
    if sill: piece(ce-UP*(h/2+t*.6), w+3.2*t, t*.9, d*2.0, tr())
    else: piece(ce-UP*(h+t)/2, w, t, d, tr(), 't')
    for i in range(1, nx): piece(ce+u*(i/nx-.5)*w+n*.07, .045, h, .014, tr(), '')
    for j in range(1, ny): piece(ce+UP*(j/ny-.5)*h+n*.07, w, .045, .012, tr(), '')
    if boarded:
        for q in range(boarded):
            y = (q+.5)/boarded-.5; r = V(u)*cos(rnd(-.2, .2))+UP*rnd(-.16, .16); a = ce+UP*y*h*.95+n*(d+.03)
            P.bar(a-r*(w/2+t*1.4), a+r*(w/2+t*1.4), .035, .16, sh('#6b6258', rnd(.7, 1.2)))
def door(P, ce, u, n, w, h, c, trim='#b9b6aa', nb=4, light=None):
    """ce = bottom centre on the wall"""
    ce, u, n = V(ce), V(u), V(n)
    for i in range(nb):
        k = weather(c, .25); x0, x1 = (i/nb-.5)*w, ((i+1)/nb-.5)*w; o = n*(.065+.01*(i % 2))
        P.grid([[ce+u*x0+o, ce+u*x1+o], [ce+u*x0+o+UP*h*.3, ce+u*x1+o+UP*h*.3], [ce+u*x0+o+UP*h, ce+u*x1+o+UP*h]], [sh(k, .6)]*2+[k]*4, n)
    for y in (.2, .75): P.quad([ce+n*.085+u*x*w*.46+UP*(h*y+e*.05) for x, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, '#23211f')
    for x in (-1, 1): P.bar(ce+u*x*(w/2+.06)+n*.06, ce+u*x*(w/2+.06)+n*.06+UP*(h+.06), .12, .10, sh(trim, rnd(.8, 1.05)), up=n)
    P.bar(ce-u*(w/2+.2)+n*.07+UP*(h+.09), ce+u*(w/2+.2)+n*.07+UP*(h+.09), .14, .14, sh(trim, rnd(.8, 1.05)))
    P.box(ce+u*w*.36+n*.11+UP*h*.48, (.06, .06, .06), '#8d7840')
    if light: pane(P, ce+n*.092+UP*h*.76, u, n, w*.42, h*.2, light)

def roof(P, W, D, ye, yr, kind='slate', rows=5, segs=6, over=.45, ox=.4, c='#4c5358', th=.12, barge='#b9b6aa', under='#3d3630', fringe=1.0, amt=.35):
    """gable roof, ridge along X. ye = wall top at z=+-D/2, yr = ridge height."""
    sl = (yr-ye)/(D/2); hw = W/2+ox; ez = D/2+over; ey = ye-sl*over; nl = math.hypot(1, sl)
    for sg in (-1, 1):
        n = V((0, 1/nl, sg*sl/nl)); f = lambda x, q, o=0: V((x, yr+(th+o)*nl, 0)) if q == 1 else V((x, lerp(ey, yr, q), sg*lerp(ez, 0, q)))+n*(th+o)
        X = lambda i: -hw+2*hw*i/segs
        if kind == 'turf':
            pts = [[f(X(i), j/rows, (.08*nz((X(i), j*1.3, sg*3), .9)+rnd(-.03, .03)+(.05 if 0 < j < rows else -.03)) if j < rows else .02) for i in range(segs+1)] for j in range(rows+1)]
            tc = lambda p: mix(mix('#5d6237', '#7a7142', nz(p, .9, 3)+.45), '#39452c', .5-nz(p, 1.7)*1.4)
            P.grid(pts, tc, n, jit=.12)
            P.grid([[f(X(i), 0, -th-.12) for i in range(segs+1)], pts[0]], lambda p: mix('#3a3026', '#4a4a2c', rnd(0, 1)), (0, -.2, sg))
            for i in range(int(segs*4*fringe)):
                q = rnd(0, 1) if i % 3 else 0; b = f(rnd(-hw+.1, hw-.1), q, .04); P.spike(b, b+n*rnd(.14, .32)+V((rnd(-.15, .15), 0, sg*rnd(0, .12))), .06, [sh('#6a7040', .9), mix('#b5aa68', '#8d9150', rnd(0, 1))], ao=False)
        elif kind == 'plank':
            m = segs
            for i in range(m):
                k = weather(c, amt); o = .035*(i % 2)+rnd(0, .012); e = rnd(-.03, 0); w = 0 if i % 2 else .04; xa, xb = X(i)-w*(i > 0), X(i+1)+w*(i < m-1); g = [[f(xa, e, o), f(xb, e, o)], [f(xa, .5, o), f(xb, .5, o)], [f(xa, 1, o), f(xb, 1, o)]]
                P.grid(g, [sh(k, .75)]*2+[k]*2+[sh(k, .9)]*2, n); P.quad([g[0][0], g[0][1], f(X(i+1), e, -th-.12), f(X(i), e, -th-.12)], (0, 0, sg), sh(k, .55))
                if i % 2:
                    for x, s in ((i, -1), (i+1, 1)): P.quad([f(X(x), .99, -.06), f(X(x), e, -.06), f(X(x), e, o), f(X(x), .5, o), f(X(x), 1, o)], (s, 0, 0), sh(k, .5))
        else:
            for j in range(rows):
                for i in range(segs):
                    k = weather(c, amt, '#6d7468'); q0, q1 = j/rows, (j+1)/rows; d = .5/segs*(j % 2)*2*hw*.5 if 0 < i else 0; d2 = .5/segs*(j % 2)*2*hw*.5 if i+1 < segs else 0
                    e = rnd(-.012, .012) if j else 0; P.quad([f(X(i)+d, q0+e, .045), f(X(i+1)+d2, q0+e, .045), f(X(i+1)+d2, q1+(.05 if q1 < 1 else 0), -.02), f(X(i)+d, q1+(.05 if q1 < 1 else 0), -.02)], n, [sh(k, .85), sh(k, .95), k, k], jit=.09)
                    P.quad([f(X(i)+d, q0+e, .045), f(X(i+1)+d2, q0+e, .045), f(X(i+1)+d2, q0+e, -.06 if j else -th-.12), f(X(i)+d, q0+e, -.06 if j else -th-.12)], (0, -.5, sg), sh(k, .42), ao=False)
        # underside + verge boards
        hs = max(2, segs//2); XX = lambda i: -hw+2*hw*i/hs
        P.grid([[f(XX(i), .012, -th-.02) for i in range(hs+1)], [f(XX(i), .03, -th-.05) for i in range(hs+1)], [f(XX(i), .98, -th-.06) for i in range(hs+1)]], under, -n)
        P.grid([[f(XX(i), .004, -th-.12) for i in range(hs+1)], [f(XX(i), .014, -th+.02) for i in range(hs+1)]], sh(under, .8), (0, 0, -sg))
        for s in (-1, 1):
            x = s*(hw+.02); hh = .24 if kind != 'turf' else .34; k = sh(barge, rnd(.8, 1.05)); e = V((0, 0, 0))
            P.bar(f(x, -.04, -.10), f(x, 1.05, -.10), .06, hh+.12, k, up=n)
    if kind != 'turf':
        for i in range(max(2, segs//2)): 
            m = max(2, segs//2); P.bar((-hw+2*hw*i/m, yr+th*nl-.02, 0), (-hw+2*hw*(i+1)/m, yr+th*nl-.02, 0), .28, .2, sh(c, rnd(.6, .85)), skip_ends=0 < i < m-1)
def chimney(P, x, z, y0, y1, w=.62, c='#6e5648', lean=0):
    n = max(2, int((y1-y0)/.45)); 
    for i in range(n):
        a, b = lerp(y0, y1, i/n), lerp(y0, y1, (i+1)/n); P.box((x+lean*i/n+rnd(-.015, .015), (a+b)/2, z+rnd(-.015, .015)), (w*rnd(.95, 1.04), b-a, w*rnd(.95, 1.04)), sh(mix(c, '#77756e', rnd(0, .5)), rnd(.75, 1.1)), skip='d' if i else '')
    P.box((x+lean, y1+.05, z), (w*1.3, .12, w*1.3), '#55544f'); P.lathe((x+lean, y1+.1, z), [(w*.28, 0), (w*.22, .32)], '#4a3a32', n=6)
    P.box((x+lean, y1+.30, z), (w*.24, .25, w*.24), '#141212', skip='d', ao=False)
def crook(P, lean=(0, 0), sag=0, hw=4, noise_=.05, h=5, tw=0, a=0, ax='x'):
    """bend a straight-built house: lean per metre of height, ridge sag, slow noise"""
    def fn(p):
        y = max(0, p.y); k = y/h; q = p.copy()
        q.x += lean[0]*y+noise_*2*k*nz(p, .35, 7); q.z += lean[1]*y+noise_*2*k*nz(p, .35, 11)
        q.y += -sag*max(0, 1-(getattr(p, ax)/hw)**2)*smooth(h*.35, h, y)+noise_*nz((p.x, 0, p.z), .45, 3)*min(1, k*2)
        if tw: c_, s_ = cos(tw*k), sin(tw*k); q.x, q.z = q.x*c_-q.z*s_, q.x*s_+q.z*c_
        return q
    P.warp(fn, a)
def lantern(P, ce, s=1.0, glow='#ffc05c', frame='#2a2927', hook=True):
    """small ship's lantern, ce = flame centre"""
    ce = V(ce); P.lathe(ce, [(.055*s, -.09*s), (.075*s, 0), (.055*s, .09*s)], [sh(glow, .8), glow, sh(glow, .75)], n=6, mat=1, jit=0)
    P.lathe(ce, [(.095*s, -.14*s), (.085*s, -.085*s)], frame, n=6, ao=False); P.lathe(ce, [(.10*s, .085*s), (.045*s, .16*s), (0, .2*s)], frame, n=6, ao=False)
    for i in range(3): a = 2*pi*i/3+.4; P.tube([ce+V((sin(a)*.085*s, -.1*s, cos(a)*.085*s)), ce+V((sin(a)*.085*s, .1*s, cos(a)*.085*s))], .009*s, frame, n=3, ao=False, cap0=False, cap1=False)

# ---------------------------------------------------------------- hulls
class Hull:
    """t 0 bow (-Z) .. 1 stern, v 0 keel .. 1 sheer"""
    def __init__(s, L, B, S, K, full, rake, wr=None): s.L, s.B, s.S, s.K, s.full, s.rake, s.wr = L, B, S, K, full, rake, wr
    def pt(s, t, v, sd=1, off=0):
        fl = curve(s.full, t); b = curve(s.B, t); v_ = max(0, v)
        x = b*((1-fl)*v_**1.05+fl*(1-(1-min(1, v_))**2.6)**.62)
        y = lerp(curve(s.K, t), curve(s.S, t), v); p = V((sd*x, y, -s.L/2+s.L*t+max(0, 1-v)**1.25*curve(s.rake, t)))
        if off: p += s.nrm(t, v, sd)*off
        return p
    def nrm(s, t, v, sd=1):
        e = .015; a = s.pt(min(1, t+e), v, sd)-s.pt(max(0, t-e), v, sd); b = s.pt(t, min(1, v+e), sd)-s.pt(t, max(0, v-e), sd)
        n = b.cross(a)*sd
        return n.normalized() if n.length > 1e-9 else V((sd, 0, 0))
    def v_at(s, t, y): return (y-curve(s.K, t))/(curve(s.S, t)-curve(s.K, t))
    def edge(s, t, y, sd=1, inset=.05):
        p = s.pt(t, s.v_at(t, y), sd); p.x = sd*max(0, abs(p.x)-inset); return p
    def strakes(s, P, ts, vs, c, lap=.02, skip=None, inner=None, th=.05, lip0=1):
        """c(row, t, sd)->colour, clinker planks. inner: colour of the inside skin"""
        nt, nv = len(ts)-1, len(vs)-1; kept = {(i, j, sd) for sd in (-1, 1) for j in range(nv) for i in range(nt) if not (skip and skip(i, j, sd))}
        for sd in (-1, 1):
            for j, (v0, v1) in enumerate(zip(vs, vs[1:])):
                for i, (t0, t1) in enumerate(zip(ts, ts[1:])):
                    if (i, j, sd) not in kept: continue
                    n = s.nrm((t0+t1)/2, (v0+v1)/2, sd); k0, k1 = col(c(j, t0, sd)), col(c(j, t1, sd))
                    a, b = s.pt(t0, v0, sd, lap), s.pt(t1, v0, sd, lap); d, e = s.pt(t1, v1, sd), s.pt(t0, v1, sd)
                    P.quad([a, b, d, e], n, [sh(k0, .92), sh(k1, .92), k1, k0], tri=inner is not None, jit=.04)
                    if lap and j >= lip0: P.quad([a, b, s.pt(t1, v0, sd), s.pt(t0, v0, sd)], -UP-n*.2+V((sd*.01, 0, 0)), sh(k0, .4), ao=False)
                    if inner is not None:
                        q = [s.pt(t, v, sd, -th) for t, v in ((t0, v0), (t1, v0), (t1, v1), (t0, v1))]
                        for z in q: z.x = sd*max(0, z.x*sd)
                        P.quad(q, -n, inner(j, t0, sd) if callable(inner) else inner, tri=True, jit=.10)
                        o = [a, b, d, e]; ce = (a+b+d+e)/4       # rim where the neighbour plank is missing
                        for (x, y), nb in zip(((0, 1), (1, 2), (2, 3), (3, 0)), ((i, j-1), (i+1, j), (i, j+1), (i-1, j))):
                            if nb+(sd,) not in kept and nb[1] >= 0: P.quad([o[x], o[y], q[y], q[x]], (o[x]+o[y])/2-ce, sh(k0, .75), ao=False)
    def strip(s, P, ts, v, w_out, w_in, h, c, sd, lift=0):
        """box strip following a strake line (gunwale, rubbing band)"""
        R = []
        for t in ts:
            p = s.pt(t, v, sd); x = abs(p.x); y = p.y+lift
            R.append([V((sd*(x+w_out), y-h/2, p.z)), V((sd*(x+w_out), y+h/2, p.z)), V((sd*max(0, x-w_in), y+h/2, p.z)), V((sd*max(0, x-w_in), y-h/2, p.z))])
        P.loft(R, c)
    def keel(s, P, ts, w, h, c):
        R = []
        for t in ts: p = s.pt(t, 0); R.append([V((-w/2, p.y+.06, p.z)), V((-w/2, p.y-h, p.z)), V((w/2, p.y-h, p.z)), V((w/2, p.y+.06, p.z))])
        P.loft(R, c)
    def stem(s, P, t, vs, w, d, c, fwd=-1):
        """bar down the stem (t=0) or sternpost (t=1)"""
        R = []
        for v in vs:
            p = s.pt(t, v); R.append([V((-w/2, p.y, p.z-fwd*.06)), V((-w/2*.6, p.y, p.z+fwd*d)), V((w/2*.6, p.y, p.z+fwd*d)), V((w/2, p.y, p.z-fwd*.06))])
        P.loft(R, c)

# ---------------------------------------------------------------- bake + export
def _bake(parts, dist, lo, rays, ground):
    """per-face-corner AO against the real geometry"""
    vs, fs = [], []
    for p in parts:
        o = len(vs); vs += p.v; fs += [tuple(i+o for i in f) for f, m in zip(p.f, p.m) if m != 1]
    if ground is not None:
        o = len(vs); R = 200; vs += [V((-R, ground, -R)), V((R, ground, -R)), V((R, ground, R)), V((-R, ground, R))]; fs.append((o+3, o+2, o+1, o))
    t = BVHTree.FromPolygons(vs, fs); dirs = []
    for i in range(rays):
        y = 1-2*(i+.5)/rays; r = math.sqrt(1-y*y); a = i*2.399963; dirs.append(V((cos(a)*r, y, sin(a)*r)))
    for p in parts:
        p.aov = []; p.fn = []; cache = {}
        for f, fl in zip(p.f, p.ao):
            ce = sum((p.v[i] for i in f), V((0, 0, 0)))/len(f); n = V((0, 0, 0))
            for a, b in zip(f, f[1:]+f[:1]): n += (p.v[a]-ce).cross(p.v[b]-ce)
            n.normalize(); p.fn.append(n)
            if not fl: p.aov.append([1]*len(f)); continue
            r = []
            for i in f:
                d0 = ce-p.v[i]; q = p.v[i]+d0*min(.25, .10/max(1e-6, d0.length))+n*dist*.012; ky = (round(q.x, 2), round(q.y, 2), round(q.z, 2), round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if ky not in cache:
                    hit = tot = 0
                    for d in dirs:
                        w = d.dot(n)
                        if w < .08: continue
                        tot += w; h = t.ray_cast(q, d, dist)
                        if h[0] is not None: hit += w*(1-.6*h[3]/dist)
                    cache[ky] = lerp(1, lo, min(1, 1.15*hit/max(tot, 1e-6)))
                r.append(cache[ky])
            p.aov.append(r)

_m = {}
def _material(name):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    m.use_backface_culling = True
    bs = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Base Color'].default_value = (1, 1, 1, 1); bs.inputs['Roughness'].default_value = .85
    if name == 'Glow': bs.inputs['Emission Color'].default_value = (1, 1, 1, 1); bs.inputs['Emission Strength'].default_value = 1
    return m

REPORT = []
def build(name, parts, empties=(), ao=.6, lo=.36, rays=30, ground=None, var=.10, vs=2.0, sat=.92, grade=None, budget=None, own=()):
    """bake AO + noise + grade(p, n, c)->c, create objects, export the GLB. empties: (name, pos, parent)"""
    parts = parts if isinstance(parts, list) else [parts]
    bpy.ops.wm.read_factory_settings(use_empty=True); _bake(parts, ao, lo, rays, ground)
    mats = [_material(n) for n in ('Body', 'Glow')+tuple(own)]; obs = {}; tris = 0
    for p in parts:
        me = bpy.data.meshes.new(p.name); used = sorted(set(p.m)); loc = [q-p.pivot for q in p.v]
        me.from_pydata([(q.x, -q.z, q.y) for q in loc], [], p.f)
        assert len(me.polygons) == len(p.f)
        for u in used: me.materials.append(mats[u])
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        for pol, m, j, aov, n in zip(me.polygons, p.m, p.j, p.aov, p.fn):
            pol.material_index = used.index(m); pol.use_smooth = False
            for li, a in zip(pol.loop_indices, aov):
                q = p.v[me.loops[li].vertex_index]; c = p.c[me.loops[li].vertex_index]
                if m != 1:
                    if grade: c = grade(q, n, c)
                    k = a*j*(1+var*nz(q, vs, 5)+var*.8*nz((q.x*4, q.y*.5, q.z*4), 1, 9)); t = (1-a)*.16
                    g = .3*c[0]+.55*c[1]+.15*c[2]; c = tuple(g+(x-g)*sat for x in c); c = (c[0]*k*(1-t), c[1]*k*(1-t*.4), c[2]*k*(1+t*.5))
                at.data[li].color = tuple(lin(max(0, min(1, x))) for x in c)+(1,)
        me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
        tris += p.tris(); ob = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(ob); obs[p.name] = (ob, p.pivot)
    for p in parts:
        ob, w = obs[p.name]
        if p.parent: ob.parent = obs[p.parent][0]; w = w-obs[p.parent][1]
        ob.location = (w.x, -w.z, w.y)
    for nm, pos, par in empties:
        e = bpy.data.objects.new(nm, None); bpy.context.scene.collection.objects.link(e); par = par or parts[0].name; e.parent = obs[par][0]; w = V(pos)-obs[par][1]; e.location = (w.x, -w.z, w.y)
    os.makedirs(OUT, exist_ok=True); fp = f'{OUT}/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', export_yup=True, export_texcoords=False, export_normals=True,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_skins=False, export_morph=False)
    allv = [q for p in parts for q in p.v]; mn = [min(q[i] for q in allv) for i in range(3)]; mx = [max(q[i] for q in allv) for i in range(3)]
    n = check(fp, own); assert n == tris, (n, tris)
    fl = '  <-- OVER' if budget and tris > budget else ''
    print(f"##{name}: {tris}/{budget}{fl} size {mx[0]-mn[0]:.2f}x{mx[1]-mn[1]:.2f}x{mx[2]-mn[2]:.2f} x {mn[0]:.2f}..{mx[0]:.2f} y {mn[1]:.2f}..{mx[1]:.2f} z {mn[2]:.2f}..{mx[2]:.2f} | " +
          ' '.join(f"{p.name}@{tuple(round(x, 2) for x in p.pivot)}" for p in parts[1:])+' '+' '.join(f"{a}@{tuple(round(x, 2) for x in b)}<{c or parts[0].name}" for a, b, c in empties), flush=True)

def check(fp, own=()):
    d = open(fp, 'rb').read(); j = json.loads(d[20:20+struct.unpack('<I', d[12:16])[0]]); n = 0
    assert {m['name'] for m in j['materials']} <= {'Body', 'Glow', *own}, fp
    assert not j.get('images') and not j.get('skins')
    for m in j['meshes']:
        assert len(m['primitives']) <= 2+len(own)
        for p in m['primitives']:
            a = p['attributes']; assert 'COLOR_0' in a and 'COLOR_1' not in a and 'TEXCOORD_0' not in a, (fp, a); n += j['accessors'][p['indices']]['count']//3
    for x in j['nodes']: assert 'rotation' not in x and 'scale' not in x, x
    return n
