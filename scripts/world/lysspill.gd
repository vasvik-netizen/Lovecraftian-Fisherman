class_name Lysspill
extends RefCounted
## Finner alle vinduer og lykter på ei øy og lager lyset de kaster på bakken, pluss gløden rundt dem.
## Bruker de lysende flatene i modellene, så nye hus får det av seg selv.

static var mat: ShaderMaterial

static func make(parent: Node3D) -> void:
	if mat == null:
		mat = ShaderMaterial.new()
		mat.shader = load("res://shaders/lysspill.gdshader")
		mat.set_shader_parameter("malt", Models.malt)
	var flekker := {}   # rute -> [sum av midtpunkt, sum av normal, areal, sum av farge]
	for mi in parent.get_children():
		if not mi is MeshInstance3D or mi.material_override != Models.glow: continue
		_samle(mi, flekker)
	if flekker.is_empty(): return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for f in flekker.values(): _lag(st, f)
	st.index()
	var out := MeshInstance3D.new()
	out.name = "Lysspill"
	out.mesh = st.commit()
	if out.mesh.get_surface_count() == 0:
		out.free()
		return
	out.material_override = mat
	out.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	out.extra_cull_margin = 4.0
	parent.add_child(out)
	out.global_transform = Transform3D.IDENTITY

static func _samle(mi: MeshInstance3D, flekker: Dictionary) -> void:
	var x := mi.global_transform
	for s in mi.mesh.get_surface_count():
		var a := mi.mesh.surface_get_arrays(s)
		var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var nn: PackedVector3Array = a[Mesh.ARRAY_NORMAL]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		var cs := PackedColorArray()
		if a[Mesh.ARRAY_COLOR] != null: cs = a[Mesh.ARRAY_COLOR]
		var n := ix.size() if ix.size() > 0 else v.size()
		for t in range(0, n - 2, 3):
			var i := ix[t] if ix.size() > 0 else t
			var j := ix[t + 1] if ix.size() > 0 else t + 1
			var k := ix[t + 2] if ix.size() > 0 else t + 2
			var p := x * ((v[i] + v[j] + v[k]) / 3.0)
			var ar := (x.basis * (v[j] - v[i])).cross(x.basis * (v[k] - v[i])).length() * 0.5
			if ar < 0.0002: continue
			var no := (x.basis * nn[i]).normalized()
			var c := cs[i] if cs.size() > 0 else Color(1.0, 0.62, 0.28)
			var key := Vector3i((p / 1.3).floor())
			if not flekker.has(key): flekker[key] = [Vector3.ZERO, Vector3.ZERO, 0.0, Color(0, 0, 0)]
			var f: Array = flekker[key]
			f[0] += p * ar
			f[1] += no * ar
			f[2] += ar
			f[3] += c * ar

static func _lag(st: SurfaceTool, f: Array) -> void:
	var ar: float = f[2]
	if ar < 0.012: return
	var p: Vector3 = f[0] / ar
	var n: Vector3 = f[1] / ar
	var c: Color = f[3] / ar
	c = c / maxf(maxf(c.r, c.g), maxf(c.b, 0.01))
	c = c.lerp(Color(1.0, 0.52, 0.20), 0.45)
	var styrke := clampf(sqrt(ar) * 1.1, 0.25, 1.0)
	c = Color(c.r * styrke, c.g * styrke, c.b * styrke)
	var flat := Vector3(n.x, 0, n.z)
	var vindu := flat.length() > 0.55
	_glod(st, p + (flat.normalized() * 0.25 if vindu else Vector3.ZERO), c, (1.5 if vindu else 1.9) * (0.6 + 0.6 * styrke))
	var g := Terrain.height(p.x, p.z)
	var h := p.y - g
	if g < 1.0 or h < 0.2 or h > 7.0: return
	if vindu:
		var ut := flat.normalized()
		var side := Vector3(-ut.z, 0, ut.x)
		var o := p + ut * 0.15
		var l := 4.0 + h * 1.5
		_rute(st, Color(c.r, c.g, c.b, 0.0), func(u: float, v: float) -> Vector3: return o + ut * v * l + side * (u - 0.5) * (1.4 + v * 3.6), 3, 6)
	else:
		var r := 2.2 + h * 0.8
		_rute(st, Color(c.r, c.g, c.b, 0.5), func(u: float, v: float) -> Vector3: return p + Vector3(u * 2.0 - 1.0, 0, v * 2.0 - 1.0) * r, 5, 5)

static func _glod(st: SurfaceTool, p: Vector3, c: Color, r: float) -> void:
	c.a = 1.0
	for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
		st.set_color(c)
		st.set_uv(q)
		st.set_uv2(Vector2(r, 0))
		st.add_vertex(p)

## Et lite rutenett som følger bakken.
static func _rute(st: SurfaceTool, c: Color, at: Callable, nu: int, nv: int) -> void:
	for j in nv:
		for i in nu:
			for q in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var uv := Vector2((i + q.x) / nu, (j + q.y) / nv)
				var p: Vector3 = at.call(uv.x, uv.y)
				p.y = Terrain.height(p.x, p.z) + 0.07
				st.set_color(c)
				st.set_uv(uv)
				st.set_uv2(Vector2.ZERO)
				st.add_vertex(p)
