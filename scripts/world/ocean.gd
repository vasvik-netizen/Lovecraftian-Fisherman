class_name Ocean
extends MeshInstance3D
## Havflata. Samme bølger regnes ut i shaderen og her, så båten ligger riktig.

static var time := 0.0
static var amp := 0.4
static var waves: Array[Vector4] = []
var mat: ShaderMaterial

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	if waves.is_empty():
		for w in [[47.0, 25.0, 0.55], [29.0, 70.0, 0.32], [17.0, -30.0, 0.2], [9.5, 110.0, 0.09]]:
			var k: float = TAU / w[0]
			var a := deg_to_rad(w[1])
			waves.append(Vector4(cos(a) * k, sin(a) * k, sqrt(9.81 * k) * 0.8, w[2]))
	mat = ShaderMaterial.new()
	mat.shader = load("res://shaders/ocean.gdshader")
	for i in 4: mat.set_shader_parameter("w%d" % i, waves[i])
	mat.set_shader_parameter("noise", Models.noise)
	mat.set_shader_parameter("malt", Models.malt)
	mat.set_shader_parameter("ripple", load("res://assets/textures/ripple.png"))
	mat.set_shader_parameter("hmap", Terrain.tex)
	material_override = mat
	mesh = _grid()
	extra_cull_margin = 50.0
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _grid() -> ArrayMesh:
	var ax: Array[float] = [0.0]
	var s: float = [3.0, 2.0, 2.0][Settings.q()]
	while ax[-1] < 1900.0:
		if ax[-1] > 54.0: s *= 1.22
		ax.append(ax[-1] + s)
	var line: Array[float] = []
	for i in range(ax.size() - 1, 0, -1): line.append(-ax[i])
	line.append_array(ax)
	var n := line.size()
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var ix := PackedInt32Array()
	for z in line:
		for x in line:
			vs.append(Vector3(x, 0, z))
			ns.append(Vector3.UP)
	for j in n - 1:
		for i in n - 1:
			var a := j * n + i
			ix.append_array([a, a + 1, a + n, a + 1, a + n + 1, a + n])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return m

func _process(d: float) -> void:
	time += d
	mat.set_shader_parameter("t", time)
	mat.set_shader_parameter("amp", amp)
	var cam := get_viewport().get_camera_3d()
	if cam:
		var st: float = [3.0, 2.0, 2.0][Settings.q()]
		global_position = Vector3(snappedf(cam.global_position.x, st), 0, snappedf(cam.global_position.z, st))

static func height(x: float, z: float) -> float:
	var y := 0.0
	for w in waves: y += w.w * sin(w.x * x + w.y * z + w.z * time)
	return y * clampf(-Terrain.quick(x, z) / 10.0, 0.12, 1.0) * amp
