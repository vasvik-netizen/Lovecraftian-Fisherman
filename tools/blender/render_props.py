"""python render_creatures.py sheet name[:yaw[:pitch]] ...  [--cols N] [--res WxH] [--zoom part-y0,y1]"""
import bpy, sys, os, math, argparse
from mathutils import Vector, Matrix
ap = argparse.ArgumentParser(); ap.add_argument('sheet'); ap.add_argument('names', nargs='+')
ap.add_argument('--cols', type=int, default=4); ap.add_argument('--res', default='960x720'); ap.add_argument('--crop', default='')
ap.add_argument('--cam', default='', help='x,y,z,yaw,pitch,vfov game-space first-person view of a single model')
ap.add_argument('--spp', type=int, default=12)
a = ap.parse_args()
MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
W, H = map(int, a.res.split('x')); rows = math.ceil(len(a.names)/a.cols)
def mat(glow):
    m = bpy.data.materials.new('r'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); c = nt.nodes.new('ShaderNodeVertexColor')
    s = nt.nodes.new('ShaderNodeEmission' if glow else 'ShaderNodeBsdfDiffuse')
    nt.links.new(c.outputs[0], s.inputs[0]); 
    g = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMixShader'); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 0, 1, 1)
    nt.links.new(g.outputs['Backfacing'], mx.inputs[0]); nt.links.new(s.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return m  # magenta = backface seen

mb, mg = mat(0), mat(1)
cw = W/a.cols/(H/rows)  # cell aspect
for i, nm in enumerate(a.names):
    q = nm.split(':'); yaw = float(q[1]) if len(q) > 1 else 25; pit = float(q[2]) if len(q) > 2 else 12
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{MD}/{q[0]}.glb'); new = set(bpy.data.objects)-before
    bpy.context.view_layer.update(); vs = []; obs = [(o, o.matrix_world.copy()) for o in new if o.type == 'MESH']
    R = Matrix.Rotation(math.radians(pit), 4, 'X') @ Matrix.Rotation(math.radians(yaw+180), 4, 'Z')
    for o, mw in obs: vs += [R @ mw @ v.co for v in o.data.vertices]
    if a.crop:
        lo, hi = map(float, a.crop.split(',')); zs = [v.z for v in vs]; z0, z1 = min(zs), max(zs)
        vs = [v for v in vs if lo <= (v.z-z0)/(z1-z0) <= hi]
    mn = Vector([min(v[k] for v in vs) for k in range(3)]); mx = Vector([max(v[k] for v in vs) for k in range(3)])
    s = .93/max((mx.x-mn.x)/cw, mx.z-mn.z); c = (mn+mx)/2
    cell = Vector(((i % a.cols-(a.cols-1)/2)*cw, 0, -(i//a.cols-(rows-1)/2)))
    T = Matrix.Translation(cell) @ Matrix.Scale(s, 4) @ Matrix.Translation(-c) @ R
    for o in new: o.parent = None
    for o, mw in obs:
        o.matrix_world = T @ mw
        for k, m in enumerate(o.data.materials): o.data.materials[k] = mg if m.name.startswith('Glow') else mb
        if a.crop:
            for v in o.data.vertices:
                z = (o.matrix_world @ v.co).z-cell.z
                if abs(z) > .55: v.co = o.matrix_world.inverted() @ Vector((cell.x, 5, cell.z))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(cw*a.cols, rows) if W >= H else rows; cam.location = (0, -20, 0); cam.rotation_euler = (math.pi/2, 0, 0); cam.data.clip_end = 100
def sun(e, r, c):
    l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .1; o = bpy.data.objects.new('s', l); o.rotation_euler = r; sc.collection.objects.link(o)
sun(3.2, (math.radians(50), 0, math.radians(-40)), (1, .95, .87)); sun(.8, (math.radians(60), 0, math.radians(140)), (.6, .75, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.30, .35, .40, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8
if a.cam:
    x, y, z, yw, pt, fv = map(float, a.cam.split(','))
    for o, mw in obs: o.matrix_world = mw
    cam.data.type = 'PERSP'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(fv); cam.data.clip_start = .05; cam.location = (x, -z, y); cam.rotation_euler = (math.radians(90+pt), 0, math.radians(yw))
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0)); g = bpy.context.object; mm = bpy.data.materials.new('sea'); mm.use_nodes = True; mm.node_tree.nodes.clear()
    o_ = mm.node_tree.nodes.new('ShaderNodeOutputMaterial'); d_ = mm.node_tree.nodes.new('ShaderNodeBsdfDiffuse'); d_.inputs[0].default_value = (.03, .06, .07, 1); mm.node_tree.links.new(d_.outputs[0], o_.inputs[0]); g.data.materials.append(mm)
sc.render.engine = 'CYCLES'; sc.cycles.samples = a.spp; sc.cycles.max_bounces = 0
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.filepath = f'/home/user/tools/renders_props/{a.sheet}.png'
bpy.ops.render.render(write_still=True)
