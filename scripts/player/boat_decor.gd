class_name BoatDecor
extends Node3D
## Farger, navn og pynt på Terna. Henger under Boat.model og leser Game.S.look. Innholdet står i data/pynt.json.

## Plassene, i båtens egne mål: x styrbord, y opp, -z framover.
const SPOT := {"mast": Vector3(0.03, 4.75, 1.12), "baug": Vector3(0, 1.83, -4.5), "dash_b": Vector3(-0.62, 1.66, 0.5), "dash_m": Vector3(-0.1, 1.66, 0.45),
	"tak": Vector3(0, 3.09, 0.5), "vegg": Vector3(0.97, 2.3, 1.95), "hekk": Vector3(0, 1.45, 4.47)}
const SPOTS := {"mast": "Mastetoppen", "baug": "Baugen", "dash_b": "Dashbordet, babord", "dash_m": "Dashbordet, midten", "tak": "Taket", "vegg": "Styrhusveggen", "hekk": "Hekken"}
## Lysstyrken i den opprinnelige fargen på hver flate. Penselshaderen blander inn ny farge etter den.
const PARTS := {"skrog": ["Paint_Skrog", 0.19], "list": ["Paint_List", 0.076], "hus": ["Paint_Hus", 0.237]}
const NAME := "Terna"

var boat: Boat
var things := {}
var mats := {}
var boards := []
var fill := OmniLight3D.new()
var _t := 0.0

func _ready() -> void:
	fill.omni_range = 16.0
	fill.light_color = Color(1.0, 0.88, 0.7)
	fill.light_energy = 0.0
	fill.visible = false
	add_child(fill)

## Er båtmodellen delt opp i flater som kan males?
func paintable() -> bool:
	return PARTS.keys().any(func(p): return not _faces(PARTS[p][0]).is_empty())

func _faces(mat: String) -> Array:
	var out := []
	for mi: MeshInstance3D in Models.meshes(boat.model):
		if mi.mesh == null or is_ancestor_of(mi): continue
		for i in mi.mesh.get_surface_count():
			var m := mi.mesh.surface_get_material(i)
			if m and m.resource_name == mat: out.append([mi, i])
	return out

## try gir farge på prøve: {"skrog": id}
func dress(try := {}) -> void:
	var look: Dictionary = Game.S.get("look", {})
	for p in PARTS: _paint(p, try.get(p, look.get(p, "")))
	_name(try.get("navn", look.get("navn", "")))
	var on: Dictionary = look.get("pynt", {}).duplicate()
	on.merge(try.get("pynt", {}), true)
	for s in SPOT:
		var id: String = on.get(s, "")
		if things.has(s) and things[s].get_meta("id") == id: continue
		if things.has(s):
			things[s].queue_free()
			things.erase(s)
		if id == "" or not Models.has(id): continue
		var n := Models.make(id, null, id == "pynt_glass")
		n.position = SPOT[s]
		n.set_meta("id", id)
		add_child(n)
		things[s] = n

static func color_of(part: String, id: String) -> Color:
	for l in Data.list("looks"):
		if l.part == part and l.id == id: return Color(l.color)
	return Color.WHITE

func _paint(part: String, id: String) -> void:
	for f in _faces(PARTS[part][0]):
		if id == "":
			f[0].set_surface_override_material(f[1], Models.body)
			continue
		var key := part + id
		if not mats.has(key):
			var m: ShaderMaterial = Models.body.duplicate()
			m.set_shader_parameter("tint", _tone(color_of(part, id), PARTS[part][1]))
			m.set_shader_parameter("tint_amt", 0.92)
			mats[key] = m
		f[0].set_surface_override_material(f[1], mats[key])

func _tone(c: Color, lum: float, amt := 0.22) -> Color:
	var l := c.srgb_to_linear()
	var k := amt / (0.15 + lum * 3.0)
	return Color(l.r * k, l.g * k, l.b * k).linear_to_srgb()

## Eget navn males på tre skilt. Står det Terna, brukes bokstavene som er på båten fra før.
func _name(n: String) -> void:
	if n.to_lower() == NAME.to_lower(): n = ""
	for f in _faces("Paint_Navn"): f[0].set_surface_override_material(f[1], Models.body if n == "" else _none())
	for b in boards: b.queue_free()
	boards.clear()
	if n == "": return
	for sd: float in [1.0, -1.0]:
		var a := Vector3(0.522 * sd, 1.0, -3.565)
		var b := Vector3(0.986 * sd, 0.804, -2.219)
		var up := Vector3(0.231 * sd, 0.595, -0.114).normalized()
		var x := (a - b).normalized() * sd
		var z := x.cross(up).normalized()
		_board(n, Transform3D(Basis(x, z.cross(x), z), (a + b) * 0.5 + z * 0.075 + up * 0.05), 1.28)
	_board(n, Transform3D(Basis.IDENTITY, Vector3(0, 1.02, 4.54)), 1.30)

static var _clear: ShaderMaterial
func _none() -> Material:
	if _clear == null:
		_clear = ShaderMaterial.new()
		_clear.shader = Shader.new()
		_clear.shader.code = "shader_type spatial; render_mode unshaded; void fragment() { discard; }"
	return _clear

func _board(n: String, t: Transform3D, w: float) -> void:
	var o := Node3D.new()
	o.transform = t
	var p := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(w, 0.31, 0.03)
	p.mesh = bm
	p.material_override = _flat(Color("33241c"))
	o.add_child(p)
	var tm := TextMesh.new()
	tm.text = n
	tm.font = Style.caps
	tm.font_size = 64
	tm.pixel_size = 0.005
	tm.depth = 0.012
	tm.curve_step = 3.0
	var wide := Style.caps.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 64).x * 0.005
	var l := MeshInstance3D.new()
	l.mesh = tm
	l.material_override = _flat(Color("d8c9a0"))
	l.position = Vector3(0, -0.005, 0.018)
	l.scale.x = minf(1.0, (w - 0.1) / maxf(0.01, wide))
	o.add_child(l)
	add_child(o)
	boards.append(o)

## Malt materiale til flater uten farge i hjørnene (de er hvite, altså lysstyrke 1).
func _flat(c: Color) -> ShaderMaterial:
	var m: ShaderMaterial = Models.body.duplicate()
	m.set_shader_parameter("tint", _tone(c, 1.0, 0.42 if c.v > 0.5 else 0.2))
	m.set_shader_parameter("tint_amt", 1.0)
	m.set_shader_parameter("wear", 0.3)
	mats["flate" + c.to_html()] = m
	return m

func _process(d: float) -> void:
	_t += d
	var wet: Variant = Models.body.get_shader_parameter("wet")
	if wet != null: for m in mats.values(): m.set_shader_parameter("wet", wet)
	# Vind og fart tar tak i det som henger.
	for s in ["mast", "hekk"]:
		if not things.has(s): continue
		var id: String = things[s].get_meta("id")
		if id in ["pynt_vimpel", "pynt_verhane", "pynt_gullsild"]: things[s].rotation.y = sin(_t * 0.7) * 0.30 + sin(_t * 2.3) * 0.10
		elif id == "pynt_flagg": things[s].rotation.y = sin(_t * 1.1) * 0.12
	# Glasset snur seg bare når du ikke ser på det.
	if things.has("dash_m") and things.dash_m.get_meta("id") == "pynt_glass":
		var cam := get_viewport().get_camera_3d()
		if cam == null: return
		var to := cam.global_position - (things.dash_m as Node3D).global_position
		if cam.global_basis.z.dot(to.normalized()) < 0.62:
			var lo := global_basis.inverse() * to
			things.dash_m.rotation.y = atan2(-lo.x, -lo.z)
