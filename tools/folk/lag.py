"""Lager spillmodell (glb) og malt portrett av hver person i folk.py.
python3 lag.py modell|portrett [id ...], så python3 lag.py pakk.  Krever: bpy numpy scipy scikit-image fast-simplification opencv-python-headless"""
import sys, os, json, struct, math, time
import numpy as np
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import fast_simplification as fs
from sdf import *
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.clip(c, 0, 1) + .055) / 1.055)**2.4)

def area(V, F): a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2

def meshes(P, h, clip=None):
    out = []
    for l in P.layers:
        m = l.mesh(h, clip)
        if m is None: print('  tomt lag', P.id, l.part, l.c); continue
        out.append((l, m[0], m[1]))
    return out

# --- spillmodell ---------------------------------------------------------------
def modell(P, budget=4300, h=.0062):
    ms = meshes(P, h); parts = {}
    w = [area(V, F).sum() * l.lod**2 for l, V, F in ms]; tot = sum(w)
    simp = []
    for (l, V, F), a in zip(ms, w):
        n = max(int(budget * a / tot), 24 if l.res > .5 else 40)
        if len(F) > n: V2, F2 = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_count=n, agg=3)
        else: V2, F2 = V, F
        simp.append((l, V2.astype(float), F2))
    # fjern flater ingen kan se, og regn ut skygge i kroker
    allV, allF, off = [], [], 0; W = [l.world(V) for l, V, F in simp]
    for (l, V, F), w_ in zip(simp, W): allV.append(w_); allF.append(F + off); off += len(V)
    allV = np.vstack(allV); allF = np.vstack(allF); bvh = BVHTree.FromPolygons(allV.tolist(), allF.tolist())
    rng = np.random.default_rng(4); R = rng.normal(size=(48, 3)); R /= np.linalg.norm(R, axis=1)[:, None]
    ntri = 0
    for (l, V, F), w_ in zip(simp, W):
        C = V[F].mean(1); cw = w_[F].mean(1); N = np.cross(w_[F[:, 1]] - w_[F[:, 0]], w_[F[:, 2]] - w_[F[:, 0]]); ln = np.linalg.norm(N, axis=1); ok = ln > 1e-12; N[ok] /= ln[ok][:, None]
        ao = np.zeros(len(F))
        for i in np.nonzero(ok)[0]:
            d = R * np.sign(R @ N[i])[:, None]; o = Vector(cw[i] + N[i] * .0016); free = 0
            for q in d:
                hit = bvh.ray_cast(o, Vector(q), .5)
                free += 1 if hit[0] is None else min(1, hit[3] / .5) ** 1.5 * .8
            if cw[i][1] < .4: free += 0
            ao[i] = free / len(d)
        see = ok & ((ao > .02) | l.glow); F, N, ao, C = F[see], N[see], ao[see], C[see]
        # hver flate får én malt farge
        col = np.mean([l.color(V[F[:, 0]] * .5 + V[F[:, 1]] * .25 + V[F[:, 2]] * .25), l.color(V[F[:, 1]] * .6 + V[F[:, 2]] * .4), l.color(C)], 0)
        # Folk må løsne fra bakken i det mørke lyset: mørke toner løftes, lyse dempes, fargen beholdes.
        col = .055 + .945 * col
        if not l.glow: li = col ** 2.2; lu = li @ np.array([.3, .59, .11]); li = .78 * li + .22 * lu[:, None]; col = np.clip(li * (.70 * lu ** .60 / np.maximum(lu, 1e-4))[:, None], 0, .8) ** (1 / 2.2)
        k = .48 + .52 * smooth(.05, .62, ao); t = (1 - k)[:, None]
        col = col * k[:, None] * (1 - t * np.array([.22, .10, -.12]))
        if len(F) == 0: continue
        q = parts.setdefault((l.part, l.glow), [[], [], []]); piv = np.array(P.pivots.get(l.part, (0, 0, 0)))
        q[0].append((w_[F] - piv).reshape(-1, 3)); q[1].append(np.repeat(N, 3, 0)); q[2].append(np.repeat(col, 3, 0)); ntri += len(F)
    glb(f'{ROOT}/assets/models/' + ('fisher' if P.id == 'fisher' else 'npc_' + P.id) + '.glb', parts, P.pivots); print(P.id, 'trekanter', ntri, 'deler', len(parts), flush=True)

def glb(path, parts, piv):
    J = dict(asset=dict(version='2.0', generator='folk'), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], accessors=[], bufferViews=[], materials=[dict(name='Body'), dict(name='Glow')]); B = b''
    def acc(a, ct, ty, norm=False, tgt=34962):
        nonlocal B; B += b'\0' * (-len(B) % 4); d = a.tobytes(); J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(d), target=tgt)); B += d
        o = dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a), type=ty)
        if norm: o['normalized'] = True
        elif ty == 'VEC3': o['min'] = a.min(0).tolist(); o['max'] = a.max(0).tolist()
        J['accessors'].append(o); return len(J['accessors']) - 1
    names = ['Torso'] + [n for n in dict.fromkeys(p for p, _ in parts) if n != 'Torso']
    for n in names:
        pr = []
        for g in (False, True):
            if (n, g) not in parts: continue
            v, no, c = [np.vstack(q).astype(np.float32) for q in parts[(n, g)]]
            c4 = np.hstack([np.round(lin(c) * 65535), np.full((len(c), 1), 65535)]).astype(np.uint16)
            # slå sammen like hjørner
            key = np.hstack([np.round(v * 1e4), np.round(no * 1e3), c4 // 64]).astype(np.int64); _, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            pr.append(dict(attributes=dict(POSITION=acc(v[ix], 5126, 'VEC3'), NORMAL=acc(no[ix], 5126, 'VEC3'), COLOR_0=acc(c4[ix], 5123, 'VEC4', True)), indices=acc(inv.reshape(-1).astype(np.uint32), 5125, 'SCALAR', tgt=34963), material=int(g)))
        J['meshes'].append(dict(name=n, primitives=pr)); nd = dict(name=n, mesh=len(J['meshes']) - 1)
        if n != 'Torso': nd['translation'] = [float(x) for x in piv[n]]
        J['nodes'].append(nd)
    J['nodes'][0]['children'] = list(range(1, len(names)))
    B += b'\0' * (-len(B) % 4); J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)

# --- portrett --------------------------------------------------------------------
W_, H_ = 1000, 1200
TETT = dict(hud=52000, glatt=400000, haar=26000, stoff=5200, hand=42000, monster=90000)   # flater per m2: få nok til at planene synes
def material(l, flat=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial')
    if flat is not None or l.glow:
        e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*(flat if flat is not None else lin(l.c)), 1); e.inputs[1].default_value = 1 if flat is not None else 3.2; nt.links.new(e.outputs[0], o.inputs[0]); return m
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = l.rough; b.inputs['Specular IOR Level'].default_value = l.spec; nt.links.new(b.outputs[0], o.inputs[0]); return m
def light(loc, at, size, power, c):
    d = bpy.data.lights.new('l', 'AREA'); d.size = size; d.energy = power; d.color = lin(hexc(c)); ob = bpy.data.objects.new('l', d); bpy.context.scene.collection.objects.link(ob)
    L = Vector((loc[0], -loc[2], loc[1])); A = Vector((at[0], -at[2], at[1])); ob.location = L; ob.rotation_euler = (A - L).to_track_quat('-Z', 'Y').to_euler(); return ob
def portrett(P, out, h=.0036, samples=48):
    t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; v = P.view
    look = np.array(v.get('at', (0, 1.30, 0)), float); fr = v.get('frame', .98)     # fr: høyde i meter som vises
    clip = look[1] - fr * .5 - .16
    obs = []
    for i, (l, V, F) in enumerate(meshes(P, h, clip)):
        a_ = area(V, F).sum(); n = min(len(F), int(max(160, a_ * TETT.get(l.kind, 5200))))
        V, F = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_count=n, agg=2) if len(F) > n else (V, F)
        V = V.astype(float); C = lin(l.color(V)); w = l.world(V); me = bpy.data.meshes.new('x'); me.from_pydata(np.stack([w[:, 0], -w[:, 2], w[:, 1]], 1).tolist(), [], F.tolist())
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.hstack([C, np.ones((len(C), 1))]).astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', [l.kind in ('glatt', 'monster')] * len(F))
        ob = bpy.data.objects.new('x', me); sc.collection.objects.link(ob); me.materials.append(material(l)); obs.append((ob, l))
    yaw = math.radians(v.get('yaw', 14)); el = math.radians(v.get('el', 2)); D = 3.4
    cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; cam.angle_y = 2 * math.atan(fr / 2 / D); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    e = look + D * np.array([math.sin(yaw) * math.cos(el), math.sin(el), -math.cos(yaw) * math.cos(el)]); co.location = (e[0], -e[2], e[1])
    co.rotation_euler = (Vector((look[0], -look[2], look[1])) - co.location).to_track_quat('-Z', 'Y').to_euler()
    q = lambda x, y, z: look + np.array([x * math.cos(yaw) + z * math.sin(yaw) * -1, y, x * math.sin(yaw) * 1 + z * math.cos(yaw)])   # kameraets rom, -x er til høyre i bildet
    k = v.get('key', 1.0); light(q(-1.5, 1.15, -1.35), look + [0, .15, 0], .55, 84 * k, v.get('keyc', '#ffdcb0')); light(q(1.5, .5, 1.1), look + [0, .1, 0], .8, 95 * v.get('rim', 1), v.get('rimc', '#8fb6ba')); light(q(1.6, .1, -1.9), look, 2.6, 6 * v.get('fill', 1), '#7d95b0'); light(q(-.9, .9, 1.5), look + [0, .2, 0], .5, 30 * v.get('rim', 1), '#ffb070')
    wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.05, .07, .09, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .4
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = W_, H_; r.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.filepath = f'{out}/{P.id}_r.png'; bpy.ops.render.render(write_still=True)
    # maske: én farge per lag
    ids = np.random.default_rng(2).permutation(len(obs))
    for (ob, l), i in zip(obs, ids): c = (i + 1) / (len(obs) + 1); ob.data.materials[0] = material(l, (c, (i * 37 % 100) / 100, 1.0 if l.part == 'Head' else .5 if getattr(l, 'fine', 0) or 'hand' in getattr(l, 'tag', '') else 0))
    sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = .01; sc.view_settings.view_transform = 'Raw'; r.image_settings.color_depth = '8'; r.filepath = f'{out}/{P.id}_m.png'; bpy.ops.render.render(write_still=True)
    from bpy_extras.object_utils import world_to_camera_view as wc
    ex = [];
    for l in P.layers:
        if getattr(l, 'eye', False):
            for o, p, _ in l.ops: w = l.world(((p.lo + p.hi) / 2)[None])[0]; u = wc(sc, co, Vector((w[0], -w[2], w[1]))); ex.append([round(u.x, 4), round(1 - u.y, 4)])
    json.dump(ex, open(f'{out}/{P.id}_e.json', 'w')); print(P.id, 'render %.0f s' % (time.time() - t0), flush=True)

def pakk(d):
    """legger ferdige portretter i spillet"""
    import cv2, folk
    ut = f'{ROOT}/assets/portretter'; os.makedirs(ut, exist_ok=True); fn = ut + '/oyne.json'; E = json.load(open(fn)) if os.path.exists(fn) else {}
    def lagre(n, im, eyes): cv2.imwrite(f'{ut}/{n}.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 88]); E[n] = eyes
    for i in folk.ALLE:
        if i in folk.UTEN_PORTRETT or i in ('fisher', 'nils_feil') or not os.path.exists(f'{d}/{i}.png'): continue
        lagre({'lyktekona': 'lykt'}.get(i, i), cv2.imread(f'{d}/{i}.png', -1), json.load(open(f'{d}/{i}_e.json')))
    a, b = f'{d}/nils.png', f'{d}/nils_feil.png'
    if os.path.exists(a) and os.path.exists(b):     # to like gutter: den rette til høyre
        a, b = cv2.imread(a, -1).astype(np.float32), cv2.imread(b, -1).astype(np.float32); W = 1420; C = np.zeros((H_, W, 4), np.float32); dx = W - W_
        C[:, :W_] = b; al = a[..., 3:] / 255; q = C[:, dx:]; ny = q[..., 3:] / 255; o = al + ny * (1 - al); q[..., :3] = (a[..., :3] * al + q[..., :3] * ny * (1 - al)) / np.maximum(o, 1e-4); q[..., 3:] = o * 255
        ea, eb = [json.load(open(f'{d}/{n}_e.json')) for n in ('nils', 'nils_feil')]; lagre('to_nilser', C.round().astype(np.uint8), [[round(x * W_ / W, 4), y] for x, y in eb] + [[round((x * W_ + dx) / W, 4), y] for x, y in ea])
    json.dump(E, open(fn, 'w'), indent=0, sort_keys=True); print(len(E), 'portretter')

if __name__ == '__main__':
    import folk
    if sys.argv[1] == 'pakk': pakk(os.environ.get('UT', '/tmp/portrett')); sys.exit()
    ids = sys.argv[2:] or list(folk.ALLE)
    if sys.argv[1] == 'modell':
        for i in ids: modell(folk.lag(i), **folk.lag(i).lod)
    else:
        import mal
        o = os.environ.get('UT', '/tmp/portrett'); os.makedirs(o, exist_ok=True)
        for i in ids: portrett(folk.lag(i), o); mal.mal(i, o)
