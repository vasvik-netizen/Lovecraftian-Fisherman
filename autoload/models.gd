extends Node
## Henter glb-modeller og gir dem spillets felles materialer.

var body: ShaderMaterial
var plant: ShaderMaterial
var glow: ShaderMaterial      # vinduer og lykter, dempes om dagen
var glow_fx: ShaderMaterial   # øyne og magi, alltid på
var noise: Texture2D
var malt: Texture2D        # penselstrøk, se design/stil.md
var plant_live: ShaderMaterial   # plantene på Umåløya
var head: ShaderMaterial   # ansikter: finere strøk og ingen rust
## Planter av malte kort. De må ha plantematerialet, også når de står som pynt.
const KORT := ["grass_tuft", "heather", "reed", "flower_tuft", "kelp_tall", "kelp_pile", "pine_a", "pine_b", "birch_leaf", "bregne", "kjeks", "vier", "einer", "kratt", "storgress", "bjork_ung"]
var _tints := {}
var _folk := {}   # modell -> materialet, se shaders/folk.gdshader
var _hi := -1
var _lag := []   # holder de to teksturlagene i minnet

func _ready() -> void:
	noise = load("res://assets/textures/noise.png")
	malt = load("res://assets/textures/malt.png")
	body = _mat("res://shaders/prop.gdshader")
	head = _mat("res://shaders/prop.gdshader")
	head.set_shader_parameter("fine", 5.0)
	head.set_shader_parameter("wear", 0.0)
	plant = _mat("res://shaders/plant.gdshader")
	plant_live = _mat("res://shaders/plant.gdshader")
	plant_live.set_shader_parameter("autumn", 0.0)
	for m in [body, head, plant, plant_live]: m.set_shader_parameter("malt", malt)
	Settings.changed.connect(_flater)
	_flater()
	for m in [plant, plant_live]: m.set_shader_parameter("planter", load("res://assets/textures/planter.webp"))
	glow = _mat("res://shaders/glow.gdshader")
	glow_fx = _mat("res://shaders/glow.gdshader")
	glow_fx.set_shader_parameter("energy", 1.8)

## Store teksturer og relieff på Middels og Høy, de små på Lav. Lagene er globale, så kopier av materialene følger med.
func _flater() -> void:
	var hi := Settings.q() > 0
	if _hi == int(hi): return
	_hi = int(hi)
	for k in _folk: _folk_tex(k)
	_lag = [load("res://assets/textures/flater%s.webp" % ("" if hi else "_lav")), load("res://assets/textures/relieff%s.webp" % ("" if hi else "_lav"))]
	RenderingServer.global_shader_parameter_set("flater", _lag[0])
	RenderingServer.global_shader_parameter_set("relieff", _lag[1])
	RenderingServer.global_shader_parameter_set("detalj", 1.0 if hi else 0.0)

## Været styrer bare «plant» og «body». De to variantene følger etter.
func _process(_d: float) -> void:
	for k in ["t", "wind", "wet"]:
		var v: Variant = plant.get_shader_parameter(k)
		if v != null: plant_live.set_shader_parameter(k, v)
	var w: Variant = body.get_shader_parameter("wet")
	if w != null: head.set_shader_parameter("wet", w)

func _mat(p: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(p)
	return m

func has(n: String) -> bool:
	return ResourceLoader.exists("res://assets/models/%s.glb" % n)

func make(n: String, tint: Variant = null, fx := false) -> Node3D:
	if not has(n):
		push_warning("Mangler modell: " + n)
		var b := MeshInstance3D.new()
		b.mesh = BoxMesh.new()
		return b
	var s: Node3D = load("res://assets/models/%s.glb" % n).instantiate()
	paint(s, tint, fx)
	var id := n.trim_prefix("npc_")
	if ResourceLoader.exists("res://assets/folk/%s.webp" % id):
		var f := Figur.new()
		var mt := _folk_mat(id, tint)
		for mi: MeshInstance3D in meshes(s):
			for i in mi.mesh.get_surface_count():
				if mi.get_surface_override_material(i) != glow: mi.set_surface_override_material(i, mt)
		f.setup(id, s, mt)
		return f
	if n in KORT:
		for mi: MeshInstance3D in meshes(s): mi.set_surface_override_material(0, plant)
	return s

func paint(n: Node, tint: Variant, fx: bool) -> void:
	for mi: MeshInstance3D in meshes(n):
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m and m.resource_name.begins_with("Glow"):
				mi.set_surface_override_material(i, glow_fx if fx else glow)
			elif String(mi.name).begins_with("Head"):
				mi.set_surface_override_material(i, head)
			elif tint != null:
				mi.set_surface_override_material(i, tinted(tint))
			else:
				mi.set_surface_override_material(i, body)

var _plagg: ShaderMaterial
## Klær på snor. De blafrer i vinden, så de kan ikke slås sammen med resten av øya.
func plagg() -> ShaderMaterial:
	if _plagg == null:
		_plagg = body.duplicate()
		_tints["plagg"] = _plagg    # så regnet gjør dem våte
	return _plagg

func _folk_mat(id: String, tint: Variant) -> ShaderMaterial:
	var k := id if tint == null else "%s %s" % [id, tint]
	if not _folk.has(k):
		var m := _mat("res://shaders/folk.gdshader")
		m.set_shader_parameter("malt", malt)
		if tint != null:
			m.set_shader_parameter("tint", tint)
			m.set_shader_parameter("tint_amt", 0.6)
		_folk[k] = m
		_tints["folk " + k] = m   # så været gjør dem våte
		_folk_tex(k)
	return _folk[k]

func _folk_tex(k: String) -> void:
	var id := k.get_slice(" ", 0)
	var hi := Settings.q() > 0
	_folk[k].set_shader_parameter("farge", load("res://assets/folk/%s%s.webp" % [id, "" if hi else "_lav"]))
	_folk[k].set_shader_parameter("form", load("res://assets/folk/%s_n.webp" % id) if hi else null)

func tinted(c: Color) -> ShaderMaterial:
	if not _tints.has(c):
		var m: ShaderMaterial = body.duplicate()
		m.set_shader_parameter("tint", c)
		m.set_shader_parameter("tint_amt", 0.6)
		_tints[c] = m
	return _tints[c]

func meshes(n: Node) -> Array:
	var out := []
	if n is MeshInstance3D: out.append(n)
	for c in n.get_children(): out.append_array(meshes(c))
	return out

var _bokser := {}
## Størrelsen på modellen.
func box(n: String) -> AABB:
	if not _bokser.has(n): _bokser[n] = mesh(n).get_aabb()
	return _bokser[n]

func mesh(n: String) -> Mesh:
	if not has(n): return BoxMesh.new()
	var s: Node = load("res://assets/models/%s.glb" % n).instantiate()
	var m: Mesh = meshes(s)[0].mesh
	s.free()
	return m

## Statisk kollisjon fra modellens egne trekanter.
var _former := {}   # samme modell deler form, ellers bygges den på nytt for hver tønne
func collider(node: Node3D) -> void:
	for mi: MeshInstance3D in meshes(node):
		var sb := StaticBody3D.new()
		var cs := CollisionShape3D.new()
		if not _former.has(mi.mesh): _former[mi.mesh] = mi.mesh.create_trimesh_shape()
		cs.shape = _former[mi.mesh]
		sb.add_child(cs)
		mi.add_child(sb)

func fish(f: Dictionary) -> Node3D:
	var ab: bool = f.get("aberration_of") != null
	var model: String = "fish_" + f.shape
	if ab and f.shape == "torsk" and hash(f.id) % 2 == 0: model = "fish_aberrant"
	var s := make(model)
	var m := _mat("res://shaders/fish.gdshader")
	m.set_shader_parameter("back", Color(f.color))
	m.set_shader_parameter("belly", Color(f.color2))
	m.set_shader_parameter("noise", noise)
	m.set_shader_parameter("wrong", 1.0 if ab else 0.0)
	for mi: MeshInstance3D in meshes(s):
		for i in mi.mesh.get_surface_count():
			var o := mi.mesh.surface_get_material(i)
			mi.set_surface_override_material(i, glow_fx if o and o.resource_name.begins_with("Glow") else m)
	return s
