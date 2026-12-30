class_name Moments
extends Node3D
## Små øyeblikk på reisen. De vakre gir litt forstand tilbake, de gale tar litt. Ingen av dem kan skade deg.
## Hvert øyeblikk har ok_<id> (kan det skje nå?), make_<id> (lag det) og do_<id> (hvert bilde, valgfritt).

const FINT := ["morild", "gjess", "stjerner", "regnbue", "sild", "sang"]
const GALT := ["stille", "aarer", "lys", "klokke", "ark", "lykt"]
const LIFE := {"morild": 75.0, "gjess": 42.0, "stjerner": 9.0, "regnbue": 60.0, "sild": 9.0, "sang": 16.0,
	"stille": 13.0, "aarer": 46.0, "lys": 17.0, "klokke": 19.0, "ark": 60.0, "lykt": 70.0}
var main: Node
var world: World
var boat: Boat
var on := true
var now := {}            # {id, t, n, ...}: det som skjer
var wait := 55.0
var _last := []
var _rained := 0.0       # sekunder siden det regnet
var _glow := MeshInstance3D.new()      # morild i kjølvannet
var _glow_mat := ShaderMaterial.new()
var _walk := 0.0         # hvor lenge du har gått
var _echo := 60.0
var _tick := 0.0

func _ready() -> void:
	process_mode = PROCESS_MODE_PAUSABLE
	world = main.world
	boat = main.boat
	# Prøvene skal være like hver gang. «--oyeblikk» slår dem på der også.
	var a := OS.get_cmdline_user_args()
	on = a.has("--oyeblikk") or not a.has("--run") and not Array(a).any(func(x): return x.begins_with("--run="))
	_glow_mat.shader = load("res://shaders/morild.gdshader")
	_glow_mat.set_shader_parameter("noise", Models.noise)
	_glow_mat.render_priority = 2
	_glow.mesh = boat.wake.mesh
	_glow.material_override = _glow_mat
	_glow.custom_aabb = AABB(Vector3(-2000, -20, -2000), Vector3(4000, 40, 4000))
	_glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glow.visible = false
	add_child(_glow)

func say(id: String) -> void:
	var s: String = Mood.data().oyeblikk.get(id, "")
	if s != "": Game.message.emit(s)

func quiet() -> bool:
	var t := world.threats
	return Game.playing and not main.inne.on and not main.scener.on and t.active.is_empty() and t.danger < 0.15 and not boat.fishing and world.gear.trawl.is_empty()

func _process(d: float) -> void:
	if not now.is_empty():
		now.t += d
		if not Game.playing or main.inne.on or now.t > LIFE[now.id]: stop()
		elif has_method("do_" + now.id): call("do_" + now.id, now, d)
	if not Game.playing or main.inne.on: return
	_rained = 0.0 if world.sky.now.rain > 0.25 else _rained + d
	_steps(d)
	if not on or not now.is_empty(): return
	wait -= d
	if wait > 0.0: return
	wait = 6.0      # passer det ikke nå, prøves det igjen straks
	if not quiet(): return
	var f := world.threats.fear()
	var seen: Dictionary = Game.S.get("oyeblikk", {})
	var pool := []
	for id in FINT + GALT:
		if _last.has(id) or int(seen.get(id, -9)) == int(Game.S.day) or not call("ok_" + id): continue
		for i in (3 if id in FINT else 1 + int(f * 4.0)): pool.append(id)
	if pool.is_empty(): return
	begin(pool.pick_random())

func begin(id: String) -> void:
	stop()
	now = {"id": id, "t": 0.0, "n": Node3D.new()}
	add_child(now.n)
	if not Game.S.has("oyeblikk"): Game.S["oyeblikk"] = {}
	Game.S.oyeblikk[id] = Game.S.day
	_last.append(id)
	if _last.size() > 4: _last.pop_front()
	wait = randf_range(70.0, 130.0)
	call("make_" + id, now)
	Game.sanity(3.0 if id in FINT else -2.0)

func stop() -> void:
	if now.is_empty(): return
	if now.id == "morild": _glow.visible = false
	now.n.queue_free()
	now = {}

# --- Hjelpere ---------------------------------------------------------------------------------------
func _sea() -> bool: return boat.active and main.mood.port(boat.position)[1] > 130.0
func _deep() -> float: return -Terrain.quick(boat.position.x, boat.position.z)
func _calm() -> bool: return Ocean.amp < 0.75
func _ahead(z: float, x := 0.0) -> Vector3:
	var p := boat.position - boat.global_basis.z * z + boat.global_basis.x * x
	return Vector3(p.x, 0, p.z)
func _env(a: Dictionary, up: float, down: float) -> float:
	return smoothstep(0.0, up, a.t) * smoothstep(LIFE[a.id], LIFE[a.id] - down, a.t)
func _sound(id: String, p: Vector3, vol: float, dist: float) -> void:
	Sfx.far(id, p, vol, dist)

func _plate(to: Node3D, size: Vector2, col: Color, kind: float) -> ShaderMaterial:
	var m := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = size
	pm.subdivide_width = 14
	pm.subdivide_depth = 22
	var s := ShaderMaterial.new()
	s.shader = load("res://shaders/flate.gdshader")
	s.set_shader_parameter("noise", Models.noise)
	for i in 4: s.set_shader_parameter("w%d" % i, Ocean.waves[i])
	s.set_shader_parameter("col", col)
	s.set_shader_parameter("kind", kind)
	s.render_priority = 1
	m.mesh = pm
	m.material_override = s
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.extra_cull_margin = 10.0
	to.add_child(m)
	_plate_tick(s, to.global_position, 0.0)
	return s

func _plate_tick(s: ShaderMaterial, p: Vector3, power: float) -> void:
	s.set_shader_parameter("t", Ocean.time)
	s.set_shader_parameter("amp", Ocean.amp)
	s.set_shader_parameter("att", clampf(-Terrain.quick(p.x, p.z) / 10.0, 0.12, 1.0))
	s.set_shader_parameter("power", power)

func _bob(n: Node3D, off := 0.0) -> void:
	n.position.y = Ocean.height(n.position.x, n.position.z) + off
	n.rotation.x = sin(Ocean.time * 1.1 + n.position.x) * 0.05
	n.rotation.z = cos(Ocean.time * 0.9 + n.position.z) * 0.07

# --- Vakkert ------------------------------------------------------------------------------------------
# Morild: kjølvannet lyser. Sterkest når lykta er slukket.
func ok_morild() -> bool: return _sea() and Game.is_night() and _calm() and world.sky.now.rain < 0.1
func make_morild(a: Dictionary) -> void:
	a.p = 0.0
	a.side = _plate(a.n, Vector2(15, 19), Color(0.42, 0.70, 0.68), 2.0)
	Sfx.sting("vakkert", -4.0, -14.0)
	say("morild_lykt" if boat.lamp_on else "morild")
func do_morild(a: Dictionary, d: float) -> void:
	a.p = move_toward(a.p, 0.35 if boat.lamp_on else 1.0, d * 0.5)
	var k: float = a.p * _env(a, 4.0, 10.0)
	_glow.visible = true
	_glow_mat.set_shader_parameter("t", Ocean.time)
	_glow_mat.set_shader_parameter("power", k * 0.75)
	a.n.position = Vector3(boat.position.x, 0, boat.position.z)
	a.n.rotation.y = boat.rotation.y
	_plate_tick(a.side, a.n.position, k * 0.7 * (0.35 + clampf(absf(boat.speed()) / 6.0, 0.0, 0.65)))

# Gjess i plog.
func ok_gjess() -> bool: return Game.S.hour > 6.5 and Game.S.hour < 19.5 and world.sky.now.rain < 0.3 and world.sky.weather != "skodde" and world.sky.weather != "storm"
func make_gjess(a: Dictionary) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1.0, 1.0]:
		var v := [[Vector3(0, 0, -0.35), 0.0], [Vector3(0, 0, 0.30), 0.0], [Vector3(s * 0.62, 0, -0.16), 0.55], [Vector3(s * 0.62, 0, 0.18), 0.55], [Vector3(s * 1.25, 0, 0.16), 1.0]]
		for i in [0, 1, 2, 1, 3, 2, 2, 3, 4]:
			st.set_uv(Vector2(v[i][1], 0))
			st.add_vertex(v[i][0])
	for q in [Vector3(-0.09, 0, 0.45), Vector3(0.09, 0, 0.45), Vector3(0, 0, -1.05)]:      # kropp og hals
		st.set_uv(Vector2.ZERO)
		st.add_vertex(q)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = st.commit()
	mm.instance_count = 13
	for i in 13:
		var side := (i + 1) / 2 * (1 if i % 2 else -1)
		mm.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * 2.1), Vector3(side * 4.0 + randf_range(-0.6, 0.6), randf_range(-0.8, 0.8), absf(side) * 4.4 + randf_range(-0.7, 0.7))))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	a.m = ShaderMaterial.new()
	a.m.shader = load("res://shaders/trekk.gdshader")
	mi.material_override = a.m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(Vector3(-40, -10, -10), Vector3(80, 20, 60))
	a.n.add_child(mi)
	var p: Vector3 = main.mood.at()
	var f: Vector3 = -main.rig.cam.global_basis.z
	f = Vector3(f.x, 0, f.z).normalized()
	# De kommer fra høyre i bildet og krysser et stykke foran deg.
	a.dir = f.rotated(Vector3.UP, 1.95)
	a.n.position = p + f * 185.0 - a.dir * 215.0 + Vector3(0, 40, 0)
	a.n.rotation.y = atan2(-a.dir.x, -a.dir.z)
func do_gjess(a: Dictionary, d: float) -> void:
	a.n.position += (a.dir * 14.0 + boat.vel * 0.8) * d
	a.m.set_shader_parameter("t", Ocean.time)
	a.m.set_shader_parameter("col", Color(0.05, 0.05, 0.06).lerp(world.sky.env.fog_light_color, 0.12))
	for k in [6.0, 17.0]:
		if a.t >= k and a.t - d < k: _sound("gjess", a.n.position, 9.0, 110.0)
	if a.t >= 12.0 and a.t - d < 12.0: say("gjess")

# Stjerneskudd i klarvær.
func ok_stjerner() -> bool: return Game.is_night() and world.sky.now.cloud < 0.45 and world.sky.now.fog < 0.004
func make_stjerner(a: Dictionary) -> void:
	a.s = []
	var f: Vector3 = -main.rig.cam.global_basis.z
	var yaw := atan2(f.x, f.z)
	for i in 3:
		var m := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(170, 5.0)
		q.center_offset = Vector3(-85, 0, 0)
		var sm := StandardMaterial3D.new()
		sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		sm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		sm.cull_mode = BaseMaterial3D.CULL_DISABLED
		sm.disable_fog = true
		var gr := Gradient.new()
		gr.set_color(0, Color(0, 0, 0))
		gr.set_color(1, Color(0.95, 0.97, 1.0))
		var g := GradientTexture1D.new()
		g.gradient = gr
		sm.albedo_texture = g
		q.material = sm
		m.mesh = q
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible = false
		a.n.add_child(m)
		a.s.append({"m": m, "mat": sm, "at": 0.4 + i * randf_range(2.0, 2.7), "az": yaw + randf_range(-0.5, 0.5), "el": randf_range(0.19, 0.27), "slope": randf_range(-0.42, -0.2), "way": -1.0 if randf() < 0.5 else 1.0})
func do_stjerner(a: Dictionary, d: float) -> void:
	for s in a.s:
		var u: float = (a.t - s.at) / 1.0
		s.m.visible = u > 0.0 and u < 1.0
		if not s.m.visible: continue
		if a.t - d <= s.at:
			Sfx.play("stjerne", -8.0, randf_range(0.95, 1.1))
			if s == a.s[0]: say("stjerner")
		var dir := Vector3(sin(s.az) * cos(s.el), sin(s.el), cos(s.az) * cos(s.el))
		var side: Vector3 = Vector3(cos(s.az), 0, -sin(s.az)) * s.way
		var go: Vector3 = (side + Vector3.UP * s.slope).normalized()
		var c: Vector3 = main.rig.cam.global_position + dir * 1050.0 + go * u * 380.0
		s.m.global_transform = Transform3D(Basis(go, go.cross(-dir).normalized(), -dir).orthonormalized(), c)
		s.mat.albedo_color = Color(Color.WHITE * sin(PI * u), 1.0)

# Regnbue rett etter regn, motsatt av sola.
func ok_regnbue() -> bool: return _rained < 160.0 and _rained > 1.0 and world.sky.now.rain < 0.25 and Game.S.hour > 7.0 and Game.S.hour < 18.0 and world.sky.weather in ["klart", "skyet"]
func make_regnbue(a: Dictionary) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 48:
		for q in [[i, 0], [i + 1, 0], [i, 1], [i + 1, 0], [i + 1, 1], [i, 1]]:
			var an: float = PI * q[0] / 48.0
			var r: float = 560.0 + 62.0 * q[1]
			st.set_uv(Vector2(q[0] / 48.0, q[1]))
			st.add_vertex(Vector3(cos(an) * r, sin(an) * r - 215.0, 0))
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	a.m = ShaderMaterial.new()
	a.m.shader = load("res://shaders/bue.gdshader")
	m.material_override = a.m
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.n.add_child(m)
	Sfx.sting("vakkert", -4.0, -14.0)
	say("regnbue")
func do_regnbue(a: Dictionary, _d: float) -> void:
	var sa: float = (Game.S.hour - 6.0) / 14.0 * PI
	var away := -Vector3(cos(sa), 0, 0.72).normalized()
	a.n.global_position = Vector3(main.rig.cam.global_position.x, 0, main.rig.cam.global_position.z) + away * 1150.0
	a.n.rotation.y = atan2(-away.x, -away.z)
	a.m.set_shader_parameter("power", _env(a, 9.0, 14.0) * 0.42)

# Ei stim som koker i overflata.
func ok_sild() -> bool: return _sea() and _deep() > 9.0 and Ocean.amp < 1.1 and world.sky.light_level > 0.35
func make_sild(a: Dictionary) -> void:
	a.n.position = _ahead(16.0 + maxf(boat.speed(), 0.0) * 3.0, randf_range(9.0, 12.0) * (1.0 if randf() < 0.5 else -1.0))
	a.n.position.y = Ocean.height(a.n.position.x, a.n.position.z)
	var c := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.30, 0.08)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.vertex_color_use_as_albedo = true
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	q.material = sm
	c.mesh = q
	c.amount = [110, 200, 260][Settings.q()]
	c.lifetime = 0.75
	c.randomness = 1.0
	c.direction = Vector3.UP
	c.spread = 26.0
	c.gravity = Vector3(0, -9.8, 0)
	c.initial_velocity_min = 1.2
	c.initial_velocity_max = 3.2
	c.angle_max = 360.0
	c.angular_velocity_max = 500.0
	c.scale_amount_min = 0.6
	c.scale_amount_max = 1.3
	var l: float = 0.35 + 0.5 * world.sky.light_level
	c.color = Color(0.80, 0.86, 0.86) * l
	c.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	c.emission_box_extents = Vector3(6.5, 0.15, 5.0)
	c.position.y = -0.1
	a.n.add_child(c)
	a.c = c
	a.m = _plate(a.n, Vector2(17, 14), Color(0.62, 0.68, 0.68), 2.0)
	_sound("sild", a.n.position, 9.0, 45.0)
	Sfx.play("gull%d" % randi_range(1, 3), -2.0)
	say("sild")
func do_sild(a: Dictionary, _d: float) -> void:
	a.c.emitting = a.t < 6.2
	_plate_tick(a.m, a.n.position, _env(a, 1.0, 3.0) * 0.8 * world.sky.light_level)

# Sang fra Taraværet når kvelden kommer.
func ok_sang() -> bool:
	var i := Data.one("islands", "taravaeret")
	var q := Vector2(i.x, i.z).distance_to(Vector2(boat.position.x, boat.position.z))
	return boat.active and (Game.S.hour > 17.0 or Game.S.hour < 5.0) and q > 230.0 and q < 480.0
func make_sang(_a: Dictionary) -> void:
	var i := Data.one("islands", "taravaeret")
	Sfx.duck(-22.0, 14.0)
	var p := boat.position + (Vector3(i.x, 2, i.z) - boat.position).normalized() * 60.0
	_sound("fjernsang", p, 6.0, 90.0)
	say("sang")

# --- Galt ----------------------------------------------------------------------------------------------
# Alt blir stille, også maskinen. Så banker det på kjølen.
func ok_stille() -> bool: return _sea() and _deep() > 25.0 and world.sky.now.rain < 0.2 and (Game.is_night() or Game.S.sanity < 65.0 or world.sky.weather == "skodde")
func make_stille(_a: Dictionary) -> void: Sfx.hush(11.5)
func do_stille(a: Dictionary, d: float) -> void:
	if a.t >= 5.5 and a.t - d < 5.5:
		Sfx.play("bank_kjol", -4.0)
		main.rig.shake = maxf(main.rig.shake, 0.12)
		Pad.rumble(0.3, 0.1, 0.3)
	if a.t >= 10.5 and a.t - d < 10.5: say("stille")

# Ei robåt kommer ut av skodda. Du hører åretakene, men ingen ror.
func ok_aarer() -> bool: return _sea() and world.sky.weather == "skodde" and world.sky.now.fog > 0.008
func make_aarer(a: Dictionary) -> void:
	var m := Models.make("rowboat")
	a.n.add_child(m)
	var s := 1.0 if randf() < 0.5 else -1.0
	a.dir = (boat.global_basis.x * -s - boat.global_basis.z * 0.12).normalized()
	a.dir.y = 0.0
	# Den krysser baugen om et kvart minutt hvis du holder kursen.
	a.n.position = _ahead(12.0, 10.0 * s) + boat.vel * 15.0 - a.dir * 2.1 * 15.0
	a.n.rotation.y = atan2(-a.dir.x, -a.dir.z)
	a.near = 1e9
	a.said = false
func do_aarer(a: Dictionary, d: float) -> void:
	a.n.position += a.dir * 2.1 * d
	_bob(a.n)
	for k in [3.0, 19.0]:
		if a.t >= k and a.t - d < k: _sound("aarer", a.n.position, 9.0, 60.0)
	var q: float = a.n.position.distance_to(boat.position)
	a.near = minf(a.near, q)
	if not a.said and (q < 24.0 or a.t > 22.0):
		a.said = true
		if q < 45.0: say("aarer")

# Noe stort og blekt går under båten, fra hekk til baug.
func ok_lys() -> bool: return _sea() and _deep() > 35.0 and _calm() and (Game.is_night() or world.sky.weather == "skodde")
func make_lys(a: Dictionary) -> void:
	a.m = _plate(a.n, Vector2(13, 44), Color("9fce9a"), 0.0)
	a.z = -75.0
	a.x = randf_range(-3.0, 3.0)
	a.n.rotation.y = boat.rotation.y
	Sfx.sting("galt", -3.0, -20.0)
func do_lys(a: Dictionary, d: float) -> void:
	a.z += d * 9.5
	a.n.position = _ahead(a.z, a.x)
	a.n.rotation.y = lerp_angle(a.n.rotation.y, boat.rotation.y, d)
	_plate_tick(a.m, a.n.position, _env(a, 3.5, 4.0) * 0.62)
	if a.t >= 11.0 and a.t - d < 11.0: say("lys")

# Klokka som ikke henger i tårnet på Klokkarøya.
func ok_klokke() -> bool:
	var i := Data.one("islands", "klokkaroya")
	var q := Vector2(i.x, i.z).distance_to(Vector2(boat.position.x, boat.position.z))
	return boat.active and q > 210.0 and q < 460.0 and _calm() and (Game.is_night() or Game.S.hour > 19.0)
func make_klokke(a: Dictionary) -> void:
	a.n.position = _ahead(9.0, 5.0)
	a.m = _plate(a.n, Vector2(34, 34), Color(0.50, 0.60, 0.58), 1.0)
	Sfx.duck(-24.0, 15.0)
	Sfx.play("klokke_dyp", 1.0)
func do_klokke(a: Dictionary, d: float) -> void:
	a.n.position = _ahead(11.0, 7.0)
	_plate_tick(a.m, a.n.position, _env(a, 1.0, 6.0) * 0.45)
	if a.t >= 5.0 and a.t - d < 5.0: say("klokke")

# Ark på vannet. Brevutkast som ikke ble brukt.
func ok_ark() -> bool: return _sea() and _calm() and world.sky.now.rain < 0.2 and Game.S.day >= 2
func make_ark(a: Dictionary) -> void:
	a.p = []
	var pm := PlaneMesh.new()
	pm.size = Vector2(0.62, 0.86)
	var sm := StandardMaterial3D.new()
	sm.albedo_color = Color("776c55")
	sm.roughness = 1.0
	sm.cull_mode = BaseMaterial3D.CULL_DISABLED
	pm.material = sm
	var c := _ahead(30.0)
	for i in 11:
		var m := MeshInstance3D.new()
		m.mesh = pm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		a.n.add_child(m)
		m.position = c + Vector3(randf_range(-8, 8), 0, randf_range(-8, 8))
		m.rotation.y = randf() * TAU
		a.p.append(m)
func do_ark(a: Dictionary, d: float) -> void:
	var near := 1e9
	for m: MeshInstance3D in a.p:
		m.position += Vector3(0.12, 0, 0.05) * d
		_bob(m, 0.07 - 1.2 * smoothstep(LIFE.ark - 8.0, LIFE.ark, a.t))
		var v := m.position - boat.position
		v.y = 0.0
		if v.length() < 3.2: m.position += v.normalized() * d * 2.0      # skroget skyver dem unna
		near = minf(near, v.length())
	if near < 9.0 and not a.has("said"):
		a.said = true
		Sfx.play("page", -6.0, 0.8)
		say("ark")

# Ei lykt på ei øde strand. Den slokner når du ser på den.
func ok_lykt() -> bool: return _sea() and Game.is_night() and world.sky.now.fog < 0.006 and not _beach().is_empty()
func _beach() -> Array:
	for i in 40:
		var an := randf() * TAU
		var r := randf_range(80.0, 230.0)
		var p := boat.position + Vector3(cos(an), 0, sin(an)) * r
		var h := Terrain.height(p.x, p.z)
		if h > 0.8 and h < 5.0 and main.mood.port(p)[1] > 120.0: return [Vector3(p.x, h, p.z)]
	return []
func make_lykt(a: Dictionary) -> void:
	var b := _beach()
	if b.is_empty():
		a.t = LIFE.lykt
		return
	a.n.position = b[0] + Vector3(0, 1.5, 0)
	var l := OmniLight3D.new()
	l.light_color = Color(1.0, 0.72, 0.4)
	l.omni_range = 16.0
	a.n.add_child(l)
	var m := MeshInstance3D.new()
	var s := SphereMesh.new()
	s.radius = 0.32
	s.height = 0.64
	s.radial_segments = 8
	s.rings = 4
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.albedo_color = Color(1.0, 0.80, 0.48)
	s.material = sm
	m.mesh = s
	a.n.add_child(m)
	a.l = l
	a.look = 0.0
	a.out = false
func do_lykt(a: Dictionary, d: float) -> void:
	if not a.has("l"): return
	var f: float = smoothstep(0.0, 2.0, a.t) * (0.85 + 0.15 * sin(a.t * 9.0) * sin(a.t * 5.0))
	a.l.light_energy = 3.2 * f
	a.n.visible = not a.out
	var cam: Camera3D = main.rig.cam
	var v: Vector3 = a.n.position - cam.global_position
	if not a.out and v.normalized().dot(-cam.global_basis.z) > 0.965: a.look += d
	if not a.out and (a.look > 2.2 or v.length() < 45.0):
		a.out = true
		Sfx.sting("galt", -5.0, -16.0)
		say("lykt")
		a.t = maxf(a.t, LIFE.lykt - 6.0)

# --- Til fots ---------------------------------------------------------------------------------------------
## Går du lenge alene i mørket og så stanser, kan det gå ett skritt til bak deg.
func _steps(d: float) -> void:
	_echo -= d
	var w: Walker = main.walker
	if not w.active: return
	var sp := Vector2(w.velocity.x, w.velocity.z).length()
	if sp > 1.5:
		_walk += d
		return
	if sp > 0.5: return
	if on and _walk > 7.0 and _echo <= 0.0 and Game.is_night() and quiet() and main.mood.port(w.position)[1] > 45.0 and randf() < 0.35 + 0.5 * world.threats.fear():
		_echo = randf_range(100.0, 200.0)
		var back: Vector3 = w.position + main.rig.global_basis.z * 7.0
		for i in 2: get_tree().create_timer(0.35 + 0.62 * i, false).timeout.connect(func(): Sfx.far("step_grass%d" % randi_range(1, 3), back - main.rig.global_basis.z * 1.2 * i, 7.0, 30.0, 0.86))
	_walk = 0.0
