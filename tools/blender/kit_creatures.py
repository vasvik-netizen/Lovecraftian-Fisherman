"""Geometry kit for creatures.py. Everything is authored in GAME space:
metres, Y up, forward -Z, character's left = -X. Converted to Blender on build."""
import bpy, math, random, json, struct, os
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import bmesh

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models'))
pi, sin, cos = math.pi, math.sin, math.cos
V = Vector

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
    """piecewise-linear over [(t, v...)]"""
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = (t-a[0])/(b[0]-a[0]); return tuple(lerp(x, y, k) for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
def _p(x, k): return math.copysign(abs(x)**k, x)

def ringy(y, rx, f, b=None, cx=0, cz=0, n=12, pw=1.0, dy=None, fold=0, folds=5, ph=0):
    """horizontal ring; index 0 = front (-Z). f/b = front/back depth."""
    b = f if b is None else b; r = []
    for i in range(n):
        a = 2*pi*i/n+ph; k = 1+fold*sin(folds*a+1.1)
        c = cos(a); r.append(V((cx+_p(sin(a), pw)*rx*k, y+(dy(a) if dy else 0), cz-_p(c, pw)*(f if c > 0 else b)*k)))
    return r
def ringz(z, rx, t, b=None, cx=0, cy=0, n=10, pw=1.0, ph=0):
    """ring in the XY plane; index 0 = top."""
    b = t if b is None else b; r = []
    for i in range(n):
        a = 2*pi*i/n+ph; c = cos(a)
        r.append(V((cx+_p(sin(a), pw)*rx, cy+_p(c, pw)*(t if c > 0 else b), z)))
    return r

class Part:
    def __init__(s, name, pivot=(0, 0, 0), parent=None):
        s.name, s.pivot, s.parent = name, V(pivot), parent
        s.v, s.f, s.c, s.m, s.sm, s.j, s.ao, s.fc = [], [], [], [], [], [], [], []
        s.M = Matrix.Identity(4)
    # -- core
    def add(s, vs, fs, c, mat=0, smooth=False, jit=.05, fix=True, ao=True, flatc=False):
        vs = [V(p) for p in vs]
        if callable(c): cs = [col(c(p)) for p in vs]
        elif isinstance(c, list): cs = [col(x) for x in c]
        else: cs = [col(c)]*len(vs)
        vs = [s.M @ p for p in vs]
        fs = [tuple(f) for f in fs]
        if fix:
            bm = bmesh.new(); bv = [bm.verts.new(p) for p in vs]
            bm.verts.index_update(); keep = []
            for f in fs:
                try: bm.faces.new([bv[i] for i in f])
                except ValueError: pass
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            fs = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
        o = len(s.v); s.v += vs; s.c += cs
        s.ao += [ao and mat == 0]*len(vs)
        for f in fs:
            g = sorted(f)[:2]; s.fc.append(cs[g[0] if g[1]-g[0] == 1 else g[1]] if flatc else None); s.f.append(tuple(i+o for i in f)); s.m.append(mat); s.sm.append(smooth); s.j.append(1+random.uniform(-jit, jit))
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
            t = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
            u = u-t*u.dot(t)
            if u.length < 1e-4: u = t.orthogonal()
            u.normalize(); w = t.cross(u)
            r = rad[i] if isinstance(rad, (list, tuple)) else rad
            ra, rb = r if isinstance(r, tuple) else (r, r)
            if tip and i == len(path)-1: rings.append([p]); continue
            rings.append([p+w*sin(2*pi*j/n)*ra+u*cos(2*pi*j/n)*rb for j in range(n)])
        s.loft(rings, c, **k)
    def blob(s, ce, r, c, seg=8, rings=5, fn=None, rot=None, **k):
        ce = V(ce); r = (r,)*3 if not isinstance(r, tuple) else r; out = []
        for i in range(rings+1):
            th = pi*i/rings; m = 1 if i in (0, rings) else seg
            ring = []
            for j in range(m):
                a = 2*pi*j/seg; p = V((sin(th)*sin(a)*r[0], cos(th)*r[1], -sin(th)*cos(a)*r[2]))
                if rot: p = rot @ p
                p = p+ce
                ring.append(V(fn(p)) if fn else p)
            out.append(ring)
        s.loft(out, c, **k)
    def box(s, ce, sz, c, rot=None, taper=1.0, **k):
        ce = V(ce); vs = []
        for y in (-1, 1):
            t = taper if y > 0 else 1
            for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = V((x*sz[0]/2*t, y*sz[1]/2, z*sz[2]/2*t)); vs.append((rot @ p if rot else p)+ce)
        s.add(vs, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c, **k)
    def spike(s, a, b, r, c, n=3, bend=None, c2=None, **k):
        """cone from a to b; optional mid-point offset for a hooked shape"""
        a, b = V(a), V(b); cs = [col(c), col(c2 or c)]
        if bend: s.tube([a, (a+b)/2+V(bend), b], [r, r*.62, 0], [cs[0], mix(cs[0], cs[1], .5), cs[1]], n=n, tip=True, cap0=False, up=(.3, .1, 1), **k)
        else: s.tube([a, b], [r, 0], cs, n=n, tip=True, cap0=False, up=(.3, .1, 1), **k)
    def fin(s, pts, th, c, **k):
        """thin closed plate from an outline (first edge thick = root)"""
        pts = [V(p) for p in pts]; n = len(pts)
        nr = V((0, 0, 0))
        for i in range(1, n-1): nr += (pts[i]-pts[0]).cross(pts[i+1]-pts[0])
        nr.normalize(); vs = pts+[p+nr*th for p in pts[:2]]
        # front fan, back fan sharing outer edge, root edge doubled
        fr = [tuple(range(n))]; bk = [(n, n+1)+tuple(range(2, n))]
        s.add(vs, fr+bk+[(0, 1, n+1, n)], c if not isinstance(c, list) else c+c[:2], **k)
    def sheet(s, rows, off, c, **k):
        """thick curved sheet from a grid of points; off(p) -> inner offset vector"""
        m, w = len(rows), len(rows[0]); g = [V(q) for r in rows for q in r]; inn = [q+V(off(q)) for q in g]; n = len(g)
        F = [(o+i*w+j, o+i*w+j+1, o+i*w+j+w+1, o+i*w+j+w) for o in (0, n) for i in range(m-1) for j in range(w-1)]
        ed = list(range(w))+[i*w+w-1 for i in range(1, m)]+[(m-1)*w+j for j in range(w-2, -1, -1)]+[i*w for i in range(m-2, 0, -1)]
        F += [(a, b, b+n, a+n) for a, b in zip(ed, ed[1:]+ed[:1])]
        s.add(g+inn, F, c, **k)
    def barnacle(s, p, nrm, r, c='#a9a89a'):
        p, u = V(p), V(nrm).normalized(); a = u.orthogonal().normalized(); b = u.cross(a); h = r*random.uniform(.7, 1.1); ph = random.random()*6
        ring = lambda R, H: [p+u*H+a*cos(ph+2*pi*i/5)*R+b*sin(ph+2*pi*i/5)*R for i in range(5)]
        c = sh(c, random.uniform(.75, 1.1)); s.loft([ring(r, -r*.2), ring(r*.55, h), [p+u*h*.45]], [sh(c, .7), c, '#15181a'], cap0=False)
    def card(s, pts, c, both=False, **k):
        n = len(pts); k.setdefault('ao', False)
        s.add(pts, [tuple(range(n))], c, fix=False, **k)
        if both: s.add(pts, [tuple(reversed(range(n)))], c, fix=False, **k)

def _ao(parts, dist, lo, rays, ground):
    vs, fs = [], []
    for p in parts:
        o = len(vs); vs += p.v
        fs += [tuple(i+o for i in f) for f, m in zip(p.f, p.m) if m == 0]
    if ground is not None:
        o = len(vs); R = 200; vs += [V((-R, ground, -R)), V((R, ground, -R)), V((R, ground, R)), V((-R, ground, R))]; fs.append((o+3, o+2, o+1, o))
    t = BVHTree.FromPolygons(vs, fs)
    dirs = []
    for i in range(rays):
        y = 1-2*(i+.5)/rays; r = math.sqrt(1-y*y); a = i*2.399963; dirs.append(V((cos(a)*r, y, sin(a)*r)))
    for p in parts:
        nrm = [V((0, 0, 0)) for _ in p.v]
        for f in p.f:
            a, b, c = p.v[f[0]], p.v[f[1]], p.v[f[2]]; n = (b-a).cross(c-a)
            if len(f) == 4: n = (p.v[f[2]]-a).cross(p.v[f[3]]-b)
            n.normalize()
            for i in f: nrm[i] += n
        p.aov = []
        for i, v in enumerate(p.v):
            if not p.ao[i] or nrm[i].length < 1e-6: p.aov.append(1); continue
            n = nrm[i].normalized(); hit = tot = 0
            for d in dirs:
                w = d.dot(n)
                if w < 0.08: continue
                tot += w; h = t.ray_cast(v+n*dist*.012, d, dist)
                if h[0] is not None: hit += w*(1-.6*h[3]/dist)
            p.aov.append(lerp(1, lo, min(1, 1.15*hit/tot)))

_mats = {}
def _material(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    m.use_backface_culling = False
    nt = m.node_tree; bs = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    bs.inputs['Base Color'].default_value = (1, 1, 1, 1); bs.inputs['Roughness'].default_value = .85
    if name == 'Glow':
        bs.inputs['Emission Color'].default_value = (1, 1, 1, 1); bs.inputs['Emission Strength'].default_value = 1
    return m

REPORT = []
def build(name, parts, ao=.4, lo=.38, rays=26, ground=None, var=.07, vs=3.0, sat=1.0):
    """bake AO + noise, create objects, export the GLB."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _ao(parts, ao, lo, rays, ground)
    mats = [_material('Body'), _material('Glow')]; obs = {}; tris = 0
    for p in parts:
        me = bpy.data.meshes.new(p.name); used = sorted(set(p.m))
        loc = [q-p.pivot for q in p.v]
        me.from_pydata([(q.x, -q.z, q.y) for q in loc], [], p.f)
        for u in used: me.materials.append(mats[u])
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER')
        for pol, m, sm, j, fc in zip(me.polygons, p.m, p.sm, p.j, p.fc):
            pol.material_index = used.index(m); pol.use_smooth = sm
            for li in pol.loop_indices:
                i = me.loops[li].vertex_index; k = 1
                if m == 0: k = p.aov[i]*j*(1+var*nz(p.v[i], vs, 5))
                # shadows drift slightly to cold blue
                a = p.aov[i] if m == 0 else 1; t = (1-a)*.16
                c = fc or p.c[i]; g = .3*c[0]+.55*c[1]+.15*c[2]; c = tuple(g+(x-g)*sat for x in c); c = (c[0]*k*(1-t), c[1]*k*(1-t*.4), c[2]*k*(1+t*.5))
                at.data[li].color = tuple(lin(max(0, min(1, x))) for x in c)+(1,)
        me.color_attributes.active_color = at; me.color_attributes.render_color_index = 0
        tris += sum(len(f)-2 for f in p.f)
        ob = bpy.data.objects.new(p.name, me); bpy.context.scene.collection.objects.link(ob); obs[p.name] = (ob, p)
    for ob, p in obs.values():
        w = p.pivot
        if p.parent: ob.parent = obs[p.parent][0]; w = w-obs[p.parent][1].pivot
        ob.location = (w.x, -w.z, w.y)
    os.makedirs(OUT, exist_ok=True); fp = f'{OUT}/{name}.glb'
    bpy.ops.export_scene.gltf(filepath=fp, export_format='GLB', export_yup=True, export_texcoords=False, export_normals=True,
        export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_skins=False, export_morph=False)
    allv = [q for p in parts for q in p.v]
    mn = [min(q[i] for q in allv) for i in range(3)]; mx = [max(q[i] for q in allv) for i in range(3)]
    REPORT.append((name, tris, mn, mx, [(p.name, p.parent, tuple(round(x, 2) for x in p.pivot)) for p in parts[1:]]))
    check(fp)

def check(fp):
    d = open(fp, 'rb').read(); j = json.loads(d[20:20+struct.unpack('<I', d[12:16])[0]])
    assert {m['name'] for m in j['materials']} <= {'Body', 'Glow'}, fp
    assert not j.get('images') and not j.get('skins')
    for m in j['meshes']:
        for p in m['primitives']:
            a = p['attributes']; assert 'COLOR_0' in a and 'COLOR_1' not in a and 'TEXCOORD_0' not in a, (fp, a)
    for n in j['nodes']: assert 'rotation' not in n and 'scale' not in n, n

def report():
    for n, t, a, b, ch in REPORT:
        print(f"{n}: {t} tris, size {b[0]-a[0]:.2f}x{b[1]-a[1]:.2f}x{b[2]-a[2]:.2f}, y {a[1]:.2f}..{b[1]:.2f}, z {a[2]:.2f}..{b[2]:.2f} | " +
              ' '.join(f"{c}<{p}@{l}" for c, p, l in ch))
