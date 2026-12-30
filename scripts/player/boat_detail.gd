class_name BoatDetail
extends Node3D
## Det som gjør Terna din: synlige oppgraderinger, fangst på dekk, bulker, instrumenter i styrhuset,
## hendene på rattet, stanga når du fisker og figuren som står om bord når kameraet er utenfor.
## Delene ligger i baatdeler.glb med navn <plass>_<trinn>. De som er kjøpt, slås sammen til ett nett når noe endrer seg.

const HUB := Vector3(0, 1.83, 0.72)
const LEVER := Vector3(0.62, 1.97, 0.50)
const RAIL := Vector3(0.78, 2.34, -1.55)      # her står du når du fisker
const POLE := 2.5
var boat: Boat
var parts := {}            # navn -> Mesh
var kit := MeshInstance3D.new()
var cabin := MeshInstance3D.new()
var needles := MultiMesh.new()
var needle_n := MultiMeshInstance3D.new()
var lever: MeshInstance3D
var hand_l: MeshInstance3D
var hand_r: MeshInstance3D
var pole: Node3D
var crank: Node3D
var pole_mat := ShaderMaterial.new()
var line := MeshInstance3D.new()
var glass := MeshInstance3D.new()
var glass_mat := ShaderMaterial.new()
var man_helm: Node3D
var man_fish: Node3D
var eye := Vector3.ZERO     # der kameraet står i styrhuset
var mode := 0.0             # 0 ved rattet, 1 ved rekka
var _key := ""
var _tick := 0.0
var _gear := 1
var _reach := 0.0
var _turn := 0.0
var _bend := 0.0
var _sway := 0.0
var _was := false

func _ready() -> void:
	var src := Models.make("baatdeler")
	for m: MeshInstance3D in Models.meshes(src): parts[String(m.name)] = m.mesh
	boat.model.add_child(kit)
	boat.model.add_child(cabin)
	cabin.mesh = _join(["inne"])
	cabin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cabin.visible = false
	needles.transform_format = MultiMesh.TRANSFORM_3D
	needles.mesh = parts.viser
	needles.instance_count = 4
	needle_n.multimesh = needles
	needle_n.material_override = Models.body
	needle_n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cabin.add_child(needle_n)
	lever = _part(parts.spak, cabin)
	lever.position = LEVER
	var h := Models.make("hender")
	for m: MeshInstance3D in Models.meshes(h):
		if m.name == "HandL": hand_l = _part(m.mesh, boat.model)
		else: hand_r = _part(m.mesh, boat.model)
	h.free()
	pole = Models.make("haandstang")
	pole_mat.shader = load("res://shaders/stang.gdshader")
	pole_mat.set_shader_parameter("malt", Models.malt)
	for m: MeshInstance3D in Models.meshes(pole):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if m.name == "Crank": crank = m
		else: m.set_surface_override_material(0, pole_mat)
	boat.model.add_child(pole)
	pole.visible = false
	var bm := BoxMesh.new()
	bm.size = Vector3(0.006, 0.006, 1.0)
	var lm := StandardMaterial3D.new()
	lm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	lm.albedo_color = Color("9a9684")
	bm.material = lm
	line.mesh = bm
	line.top_level = true
	line.visible = false
	line.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(line)
	var q := QuadMesh.new()
	q.size = Vector2(1.84, 0.90)
	glass.mesh = q
	glass_mat.shader = load("res://shaders/rute.gdshader")
	glass.material_override = glass_mat
	glass.position = Vector3(0, 2.32, 0.375)
	glass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	cabin.add_child(glass)
	eye = boat.cam_first
	man_helm = _figure(1.05, 1.05, 0.0)
	man_helm.position = Vector3(0, 0.72, 1.20)
	man_fish = _figure(0.85, 0.95, 0.12)
	src.free()

func _part(m: Mesh, to: Node3D) -> MeshInstance3D:
	var n := MeshInstance3D.new()
	n.mesh = m
	for i in m.get_surface_count(): n.set_surface_override_material(i, Models.body)
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	to.add_child(n)
	return n

func _glow(m: Mesh, i: int) -> bool:
	var mt := m.surface_get_material(i)
	return mt != null and mt.resource_name.begins_with("Glow")

## Slår sammen navngitte deler til ett nett med høyst to flater.
func _join(names: Array) -> ArrayMesh:
	var out: ArrayMesh = null
	for lit in [false, true]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := 0
		for k in names:
			if not parts.has(k): continue
			var m: Mesh = parts[k]
			for i in m.get_surface_count():
				if _glow(m, i) != lit: continue
				st.append_from(m, i, Transform3D.IDENTITY)
				n += 1
		if n == 0: continue
		st.set_material(Models.glow if lit else Models.body)
		out = st.commit(out)
	return out

## Fiskeren om bord. Armene settes i stilling, og alt slås sammen til én figur.
func _figure(arm_l: float, arm_r: float, lean: float) -> Node3D:
	var f := Models.make("fisher")
	for a in [["ArmL", arm_l], ["ArmR", arm_r]]:
		var n: Node3D = f.find_child(a[0], true, false)
		if n: n.rotation.x = a[1]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	add_child(f)
	for m: MeshInstance3D in Models.meshes(f):
		for i in m.mesh.get_surface_count():
			if not _glow(m.mesh, i): st.append_from(m.mesh, i, f.global_transform.affine_inverse() * m.global_transform)
	var r := MeshInstance3D.new()
	r.mesh = st.commit()
	r.material_override = Models.body
	r.rotation.x = -lean
	f.free()
	boat.model.add_child(r)
	r.visible = false
	return r

# --- Oppgraderinger ---------------------------------------------------------------------------
func refresh() -> void:
	var on := []
	for k in ["engine", "hull", "rod", "light", "hold", "sonar"]:
		var t := int(Game.S.get("upgrades", {}).get(k, 0))
		if t > 0: on.append("%s_%d" % [k, mini(t, 4)])
	var top: float = Game.up("hull") if Game.S.has("upgrades") else 100.0
	if Game.S.get("hull", 100.0) < top * 0.5: on.append("skade")
	var n: int = Game.S.get("cargo", []).size()
	if n > 0: on.append("fangst_%d" % (1 if n < 4 else (2 if n < 9 else 3)))
	var key := ",".join(on)
	if key == _key: return
	_key = key
	kit.mesh = _join(on) if not on.is_empty() else null
	# Med pumpa under hele tida ryker de store motorene annerledes. Kompaniets motor ryker ikke.
	var e := int(Game.S.get("upgrades", {}).get("engine", 0))
	boat.smoke.position = Vector3(0.70, 4.25, 2.0) if e == 3 else Vector3(-0.62, 3.95, 1.95)
	boat.smoke.visible = e != 4

# --- Hvert bilde ---------------------------------------------------------------------------------
func _process(dt: float) -> void:
	var w := boat.world
	if w == null or w.gear.ui == null: return
	_tick -= dt
	if _tick <= 0.0:
		_tick = 0.5
		refresh()
	var f: Fishing = w.gear.ui.fishing
	var fish: bool = f.state != "off"
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var rig: CameraRig = cam.get_parent()
	var first: bool = rig.mode == "boat1"
	# Når du fisker i førsteperson, går du ut til rekka og ser ned langs stanga.
	if fish and not _was and first:
		rig.yaw = -1.05
		rig.pitch = -0.20
	if not fish and _was and first:
		rig.yaw = 0.0
		rig.pitch = -0.06
	_was = fish
	mode = move_toward(mode, 1.0 if fish else 0.0, dt * 2.2)
	boat.cam_first = eye.lerp(RAIL, smoothstep(0.0, 1.0, mode))
	var inn: bool = first and mode < 0.5
	cabin.visible = first
	glass.visible = inn and w.sky.now.rain > 0.05
	if boat.rod: boat.rod.visible = not fish
	pole.visible = fish
	line.visible = fish and f.state != "off"
	man_helm.visible = boat.active and not first and not fish and not _busy(w)
	man_fish.visible = boat.active and not first and (fish or _busy(w))
	hand_l.visible = first and not _busy(w)
	hand_r.visible = hand_l.visible
	if glass.visible:
		glass_mat.set_shader_parameter("t", Ocean.time)
		glass_mat.set_shader_parameter("amount", w.sky.now.rain)
		glass_mat.set_shader_parameter("col", Color(0.7, 0.8, 0.85) * (0.12 + 0.88 * w.sky.light_level))
	if first and not fish: _helm(dt)
	if fish: _fish(dt, f, first, cam)
	elif man_fish.visible:
		# Teine, trål og skraping går over babord side, ved krana.
		man_fish.position = Vector3(-0.72, 0.72, -0.35)
		man_fish.rotation.y = PI * 0.5

func _busy(w: World) -> bool:
	return w.gear.ui.hauling.on or w.gear.ui.salvage.on

## Hendene på rattet, spaken på maskintelegrafen og viserne.
func _helm(dt: float) -> void:
	_turn = lerpf(_turn, boat.rudder, 1.0 - exp(-dt * 6.0))
	if boat.gear != _gear:
		_gear = boat.gear
		_reach = 1.0
	_reach = maxf(0.0, _reach - dt * 1.3)
	lever.rotation.z = lerp_angle(lever.rotation.z, deg_to_rad([70.0, 35.0, 0.0, -35.0, -70.0][boat.gear]), 1.0 - exp(-dt * 7.0))
	var a := _turn * 0.75
	var l := _rim(deg_to_rad(142.0) + a, -1.0)
	var r := _rim(deg_to_rad(38.0) + a, 1.0)
	var k := smoothstep(0.0, 0.35, _reach) * (1.0 - smoothstep(0.75, 1.0, _reach))
	var g := Transform3D(Basis.from_euler(Vector3(0.5, 0.25, 0.0)), LEVER + Vector3(-sin(lever.rotation.z) * 0.15, cos(lever.rotation.z) * 0.15, 0.03))
	hand_l.transform = l
	hand_r.transform = r.interpolate_with(g, k)
	var kn := clampf(boat.vel.length() / 16.0, 0.0, 1.0)
	var hour: float = Game.S.get("hour", 8.0)
	_needle(0, Vector3(-0.29, 2.64, 0.480), 90.0 - kn * 180.0, 0.70)
	_needle(1, Vector3(0.29, 2.64, 0.480), 90.0 - Game.S.get("fuel", 100.0) * 1.8, 0.70)
	_needle(2, Vector3(0, 2.64, 0.480), -hour * 30.0, 0.55)
	_needle(3, Vector3(0, 2.64, 0.483), -fposmod(hour, 1.0) * 360.0, 0.85)

func _needle(i: int, p: Vector3, deg: float, s: float) -> void:
	needles.set_instance_transform(i, Transform3D(Basis(Vector3(0, 0, 1), deg_to_rad(deg)).scaled_local(Vector3(s, s, 1)), p))

## Hånd på rattkransen ved vinkelen a. Underarmen går bakover og ned mot kroppen.
func _rim(a: float, s: float) -> Transform3D:
	var out := Vector3(cos(a), sin(a), 0)
	var x := Vector3(-sin(a), cos(a), 0) * s
	var b := Basis(x, out, x.cross(out))
	if b.z.z < 0.0: b = Basis(-x, out, (-x).cross(out))
	# Armen kommer fra skulderen, altså bakfra og litt ovenfra i forhold til kransen.
	b = Basis(b.x, -0.95) * b
	return Transform3D(b, HUB + out * 0.300)

# --- Stang --------------------------------------------------------------------------------------------
func tip() -> Vector3:
	var k := POLE - 0.35
	return Vector3(_sway * k * k, -_bend * k * k, -POLE + _bend * _bend * k * k * k * 0.35)

func _fish(dt: float, f: Fishing, first: bool, cam: Camera3D) -> void:
	var pull := 0.0
	match f.state:
		"cast": pull = 0.02
		"wait": pull = 0.025 + 0.008 * sin(Ocean.time * 1.7)
		"bite": pull = 0.10 + 0.07 * absf(sin(Ocean.time * 17.0))
		"fight": pull = 0.05 + f.tension * 0.19 + 0.012 * sin(Ocean.time * 23.0) * f.run
	_bend = lerpf(_bend, pull, 1.0 - exp(-dt * 9.0))
	_sway = lerpf(_sway, clampf(f.x / 900.0, -0.08, 0.08) if f.state == "fight" else 0.0, 1.0 - exp(-dt * 5.0))
	pole_mat.set_shader_parameter("bend", _bend)
	pole_mat.set_shader_parameter("sway", _sway)
	var reel: bool = f.state == "fight" and f.held()
	if crank and (reel or f.state == "cast"): crank.rotation.x += dt * (9.0 if reel else -14.0)
	var throw := 0.0
	if f.state == "cast": throw = sin(clampf((1.4 - f.timer) / 0.55, 0.0, 1.0) * PI) * 0.7
	var lift := 0.20 + _bend * 1.2 + throw
	if first:
		# Følger blikket, men henger litt etter, så det kjennes som ei tung stang.
		var c := cam.global_transform
		var off := Transform3D(Basis.from_euler(Vector3(lift + 0.10, 0.22, 0.0)), Vector3(-0.09, -0.29, -0.62))
		pole.global_transform = c * off
		var p := pole.global_transform
		hand_r.global_transform = p * Transform3D(Basis.from_euler(Vector3(-0.25, PI * 0.5, 0.0)) if not reel and f.state != "fight" else Basis.IDENTITY, Vector3(0.0, 0.0, 0.16) if f.state != "fight" else Vector3(0.055, -0.065, -0.10) + Vector3(0, cos(crank.rotation.x), sin(crank.rotation.x)) * 0.043)
		hand_l.global_transform = p * Transform3D(Basis(Vector3(0, 0, -1), Vector3(0, 1, 0), Vector3(1, 0, 0)) * Basis(Vector3(1, 0, 0), 0.35), Vector3(0, 0, -0.26))
	else:
		man_fish.position = Vector3(0.62, 0.72, -1.50)
		man_fish.rotation.y = -PI * 0.5
		pole.transform = Transform3D(Basis.from_euler(Vector3(lift + 0.15, -PI * 0.5, 0.0)), Vector3(0.98, 1.72, -1.50))
	# Snøret går fra stangtuppen og ned i sjøen ut for styrbord side.
	var t: Vector3 = pole.global_transform * tip()
	var out := boat.global_basis.x * Vector3(1, 0, 1)
	var fwd := -boat.global_basis.z * Vector3(1, 0, 1)
	var e := boat.global_position + out * 6.2 + fwd * (1.6 + clampf(f.x / 60.0, -2.4, 2.4) * float(f.state == "fight"))
	if first:
		var d := -pole.global_basis.z * Vector3(1, 0, 1)
		e = t + d.normalized() * 3.2 + cam.global_basis.x * (0.4 + clampf(f.x / 80.0, -1.5, 1.5) * float(f.state == "fight"))
	e.y = Ocean.height(e.x, e.z) - 0.3
	var v := e - t
	if v.length() < 0.1: return
	line.global_transform = Transform3D(Basis.looking_at(v, Vector3.UP if absf(v.normalized().y) < 0.98 else Vector3.RIGHT).scaled_local(Vector3(1.0 if first else 1.8, 1.0 if first else 1.8, v.length())), t + v * 0.5)
