class_name Fysikk
extends Node3D
## Fysikken i verden: løse ting som kan dyttes, veltes, løftes og kastes, flyter eller synker, og stein som ruller.
## Hver ting tegnes av et MultiMesh per øy. Den får først en kropp i fysikkmotoren når noen er i nærheten,
## så resten av verden koster ingenting. Kropper som ligger i ro, sover.

const LAND := 2        # lagene i fysikkmotoren: 1 er hus og folk
const LOS := 4
const SKROG := 8
const G := 9.8

## kg, flyt (hvor stor del som ligger under vann i ro, over 1 synker), form og lyden den lager.
const TING := {
	"crate": {"navn": "kassa", "kg": 15.0, "flyt": 0.45, "form": "boks", "lyd": "bank"},
	"barrel": {"navn": "tønna", "kg": 44.0, "flyt": 0.55, "form": "tonne", "lyd": "bank"},
	"chest": {"navn": "kista", "kg": 26.0, "flyt": 0.7, "form": "boks", "lyd": "bank"},
	"crab_pot": {"navn": "teina", "kg": 13.0, "flyt": 1.5, "form": "boks", "lyd": "creak3"},
	"rope_coil": {"navn": "tauet", "kg": 9.0, "flyt": 1.15, "form": "boks", "lyd": "step_grass1"},
	"driftwood": {"navn": "rekveden", "kg": 17.0, "flyt": 0.6, "form": "hull", "lyd": "bank"},
	"it_glasskule": {"navn": "glasskula", "kg": 3.0, "flyt": 0.3, "form": "kule", "lyd": "maaler_klikk"},
	"rock_a": {"navn": "steinen", "kg": 11.0, "flyt": 2.6, "form": "hull", "lyd": "step_stone1"},
	"rock_b": {"navn": "steinen", "kg": 11.0, "flyt": 2.6, "form": "hull", "lyd": "step_stone2"},
}
const LOFT := 30.0     # tyngre enn dette må dyttes
const RUTE := 48.0     # bakken får kollisjon i ruter, bare der det trengs

var world: World
var boat: Boat
var walker: Walker
var ting := {}         # øy -> liste av {k, t, hjem, s, kg, i, mm, body}
var ute: Array[Dictionary] = []      # de som har kropp nå
var frie: Array[RigidBody3D] = []    # drivgods, eies av Gear
var baerer: Dictionary = {}          # det spilleren holder
var tau: Tau
var sprut: Array[CPUParticles3D] = []
var lauv := CPUParticles3D.new()
var _bakke := {}
var _former := {}
var _tick := 0.0
var _slag := 0.0       # pause mellom lydene
var _sp := 0
static var vind := Vector3.ZERO      # m/s, med kast

func _ready() -> void:
	process_physics_priority = 5
	tau = Tau.new()
	tau.fys = self
	add_child(tau)
	for i in 3: sprut.append(_sprut())
	_lauv()

# --- Hva som er løst ---------------------------------------------------------------------
## Kalles av Island før alt slås sammen. Løse ting tas ut av nettet, så de kan flytte seg.
func overta(isl: Island) -> void:
	var l := []
	for n: Node3D in isl.statics.duplicate():
		var k: String = n.scene_file_path.get_file().get_basename()
		if n.get_parent() != isl.near or not TING.has(k) or n.scale.x < 0.3: continue
		l.append(_ny(k, _legg(n.global_transform.orthonormalized()), n.scale.x))
		isl.statics.erase(n)
		n.free()
	_steiner(isl, l)
	_drivved(isl, l)
	var kinds := {}
	for r in l:
		if not kinds.has(r.k): kinds[r.k] = []
		kinds[r.k].append(r)
	for k in kinds:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Models.mesh(k)
		mm.instance_count = kinds[k].size()
		for i in kinds[k].size():
			kinds[k][i].mm = mm
			kinds[k][i].i = i
			_vis(kinds[k][i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = Models.body
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if Settings.q() > 0 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		isl.near.add_child(mi)
	ting[isl.d.id] = l

func _ny(k: String, t: Transform3D, s: float) -> Dictionary:
	return {"k": k, "t": t, "hjem": t, "s": s, "kg": TING[k].kg * s * s * s if k.begins_with("rock") else TING[k].kg, "body": null, "forrige": Vector3.ZERO, "vaat": false}

## Rett en ting opp etter bakken, så den ligger flatt fra første stund.
func _legg(t: Transform3D) -> Transform3D:
	var p := t.origin
	if absf(p.y - Terrain.height(p.x, p.z)) > 0.25: return t
	var g := Terrain.slope(p.x, p.z)
	var n := Vector3(-g.x, 1.0, -g.y).normalized()
	var q := Quaternion(Vector3.UP, n)
	return Transform3D(Basis(q) * t.basis, p + n * 0.03)

## Løse steiner i bakkene langs stiene. Spark til en, og den ruller til den finner ro.
func _steiner(isl: Island, l: Array) -> void:
	var sti := Landskap.trail(isl.d.id)
	if sti.is_empty(): return
	var rng := RandomNumberGenerator.new()
	rng.seed = int(isl.d.seed) + 9800
	var want := mini(int(sti.size() * 0.10), 90)
	for t in want * 8:
		if want <= 0: return
		var c: Vector2 = sti[rng.randi() % sti.size()] + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(2.6, 6.0)
		var h := Terrain.height(c.x, c.y)
		var g := Terrain.slope(c.x, c.y).length()
		if h < 1.5 or g < 0.07 or g > 0.55 or Terrain.vann(isl.d.id, c.x, c.y) or not _plass(isl, c, 0.8): continue
		var s := rng.randf_range(0.17, 0.30)
		l.append(_ny("rock_a" if rng.randf() < 0.6 else "rock_b", _legg(Transform3D(Basis(Vector3.UP, rng.randf() * TAU), Vector3(c.x, h, c.y))), s))
		want -= 1

## Rekved og glasskuler som dupper i vannkanten ved havnene.
func _drivved(isl: Island, l: Array) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(isl.d.seed) + 9801
	for h in world.harbors.values():
		if h.island != isl.d.id: continue
		var ut: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
		var side := Vector3(-ut.z, 0, ut.x)
		var n := 0
		for t in 60:
			if n >= 7: break
			# Motsatt side av kaia fra der båten legger til.
			var p: Vector3 = h.tip - ut * rng.randf_range(4.0, 34.0) - side * rng.randf_range(4.5, 15.0)
			var dyp := -Terrain.height(p.x, p.z)
			if dyp < 0.5 or dyp > 9.0 or not _plass(isl, Vector2(p.x, p.z), 1.4): continue
			var k: String = ["driftwood", "barrel", "crate", "it_glasskule", "driftwood", "it_glasskule", "crate"][n]
			var r := _ny(k, Transform3D(Basis(Vector3.UP, rng.randf() * TAU), Vector3(p.x, -0.15, p.z)), 0.62 if k == "it_glasskule" else 1.0)
			r.flyter = true
			l.append(r)
			n += 1

func _plass(isl: Island, c: Vector2, r: float) -> bool:
	for t in world.trunks: if t[0].distance_to(c) < t[1] + r: return false
	for o in world.obstacles: if o[0].distance_to(c) < o[1] + r: return false
	return not isl.blocked.any(func(b): return b[1] < 9.0 and b[0].distance_to(c) < b[1] + r)

func _vis(r: Dictionary) -> void:
	r.mm.set_instance_transform(r.i, Transform3D(r.t.basis.scaled_local(Vector3.ONE * r.s), r.t.origin))

## Alt tilbake på plass. Kalles når et spill lastes.
func nullstill() -> void:
	slipp()
	for r in ute.duplicate(): _bort(r)
	for l in ting.values():
		for r in l:
			r.t = r.hjem
			if r.hjem.origin.y < 0.5: r.flyter = true
			_vis(r)
	tau.lag()

# --- Kropper -----------------------------------------------------------------------------
func _form(k: String, s: float) -> Array:
	var key := k + str(snappedf(s, 0.01))
	if _former.has(key): return _former[key]
	var b: AABB = Models.box(k)
	var sh: Shape3D
	match TING[k].form:
		"tonne":
			sh = CylinderShape3D.new()
			sh.radius = maxf(b.size.x, b.size.z) * 0.5 * s
			sh.height = b.size.y * s
		"kule":
			sh = SphereShape3D.new()
			sh.radius = b.size.y * 0.5 * s
		"hull":
			var c: ConvexPolygonShape3D = Models.mesh(k).create_convex_shape(true, true)
			var pts := PackedVector3Array()
			for p in c.points: pts.append((p - b.get_center()) * s)
			sh = ConvexPolygonShape3D.new()
			sh.points = pts
		_:
			sh = BoxShape3D.new()
			sh.size = b.size * s
	_former[key] = [sh, b.get_center() * s, b.size * 0.5 * s]
	return _former[key]

func _kropp(k: String, s: float, kg: float) -> RigidBody3D:
	var f := _form(k, s)
	var b := RigidBody3D.new()
	var c := CollisionShape3D.new()
	c.shape = f[0]
	c.position = f[1]
	b.add_child(c)
	b.mass = kg
	b.center_of_mass_mode = RigidBody3D.CENTER_OF_MASS_MODE_CUSTOM
	b.center_of_mass = f[1]
	b.collision_layer = LOS
	b.collision_mask = 1 | LAND | LOS | SKROG
	b.linear_damp = 0.05
	b.angular_damp = 0.9 if k.begins_with("rock") else 0.4
	b.continuous_cd = true
	var m := PhysicsMaterial.new()
	m.friction = 0.75
	m.bounce = 0.35 if k == "it_glasskule" else 0.12
	b.physics_material_override = m
	b.set_meta("k", k)
	b.set_meta("midt", f[1])
	b.set_meta("halv", f[2])
	return b

func _fram(r: Dictionary) -> void:
	_mark(r.t.origin)
	var b := _kropp(r.k, r.s, r.kg)
	b.set_meta("r", r)
	add_child(b)
	b.global_transform = r.t
	b.sleeping = r.t.origin.y > 1.2     # det som ligger i sjøen, må få duppe med en gang
	r.body = b
	r.forrige = Vector3.ZERO
	r.vaat = r.has("flyter")
	ute.append(r)

func _bort(r: Dictionary) -> void:
	if r.body == null: return
	r.t = r.body.global_transform
	_vis(r)
	r.body.queue_free()
	r.body = null
	ute.erase(r)

## Drivgods og annet som ikke hører til ei øy. Følger med en modell.
func legg_ut(k: String, p: Vector3) -> RigidBody3D:
	var b := _kropp(k, 1.0, TING[k].kg)
	b.add_child(Models.make(k))
	add_child(b)
	b.global_position = p
	b.rotation = Vector3(randf_range(-0.6, 0.6), randf() * TAU, randf_range(-0.9, 0.9))
	frie.append(b)
	b.tree_exiting.connect(func(): frie.erase(b))
	return b

## Bakken rundt p, med de samme trekantene som er tegnet.
func _mark(p: Vector3) -> void:
	for dz in [-0.5, 0.5]:
		for dx in [-0.5, 0.5]:
			var key := Vector2i(floori(p.x / RUTE + dx * 0.7), floori(p.z / RUTE + dz * 0.7))
			if not _bakke.has(key): _bakke[key] = _flis(key)

func _flis(key: Vector2i) -> StaticBody3D:
	var o := Vector2(key) * RUTE
	for id in Terrain.isl:
		var b: Dictionary = Terrain.isl[id]
		var e: float = (b.n - 1) * Terrain.CELL
		if o.x + RUTE < b.ox or o.y + RUTE < b.oz or o.x > b.ox + e or o.y > b.oz + e: continue
		var i0 := maxi(floori((o.x - b.ox) / Terrain.CELL), 0)
		var j0 := maxi(floori((o.y - b.oz) / Terrain.CELL), 0)
		var i1 := mini(ceili((o.x + RUTE - b.ox) / Terrain.CELL), b.n - 1)
		var j1 := mini(ceili((o.y + RUTE - b.oz) / Terrain.CELL), b.n - 1)
		var f := PackedVector3Array()
		var v := func(i: int, j: int) -> Vector3: return Vector3(b.ox + i * Terrain.CELL, b.h[j * b.n + i], b.oz + j * Terrain.CELL)
		for j in range(j0, j1):
			for i in range(i0, i1):
				f.append_array([v.call(i, j), v.call(i + 1, j), v.call(i, j + 1), v.call(i + 1, j), v.call(i + 1, j + 1), v.call(i, j + 1)])
		if f.is_empty(): continue
		var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(f)
		var sb := StaticBody3D.new()
		sb.collision_layer = LAND
		sb.collision_mask = 0
		var c := CollisionShape3D.new()
		c.shape = sh
		sb.add_child(c)
		add_child(sb)
		return sb
	return null

## Henter fram det som er nær, og legger bort det som er langt unna.
func _naer(p: Vector3) -> void:
	var inn: float = [24.0, 34.0, 42.0][Settings.q()]
	var tak: int = [28, 60, 90][Settings.q()]
	for r in ute.duplicate():
		if is_same(r, baerer): continue
		var d: float = r.body.global_position.distance_to(p)
		if d > inn + 14.0 and (r.body.sleeping or r.has("flyter") or d > inn + 60.0): _bort(r)
	for id in ting:
		var isl: Island = world.islands.get(id)
		if isl == null or Vector2(p.x - isl.d.x, p.z - isl.d.z).length() > isl.d.radius + 160.0: continue
		for r in ting[id]:
			if ute.size() >= tak: return
			if r.body == null and r.t.origin.distance_squared_to(p) < inn * inn: _fram(r)

# --- Hvert steg --------------------------------------------------------------------------
func _physics_process(d: float) -> void:
	if boat == null or walker == null: return
	var n: Dictionary = world.sky.now
	vind = Vector3(0.93, 0, 0.37) * n.get("wind", 0.4) * 9.0 * (1.0 + world.sky.gust * 0.5)
	if not Game.playing: return
	var p := walker.position if walker.active else boat.position
	_tick -= d
	_slag -= d
	if _tick <= 0.0:
		_tick = 0.25
		_naer(p)
	_hold(d)
	for r in ute:
		var b: RigidBody3D = r.body
		if b.sleeping: continue
		_kraft(b, r, d)
		r.t = b.global_transform
		_vis(r)
	for b in frie: _kraft(b, {}, d)

## Oppdrift, drag, bølger og vind på én kropp. Tre prøver av havflata gir høyde og helling.
func _kraft(b: RigidBody3D, r: Dictionary, d: float) -> void:
	var m: Vector3 = b.global_transform * (b.get_meta("midt") as Vector3)
	var halv: Vector3 = b.get_meta("halv")
	var v := b.linear_velocity
	var rr := minf(halv.x, minf(halv.y, halv.z))
	var far: Vector3 = b.get_meta("fart", Vector3.ZERO)
	b.set_meta("fart", v)
	var bunn := Terrain.height(m.x, m.z)
	# Sikring: ingenting skal falle gjennom bakken.
	if m.y < bunn - 0.6:
		b.global_position += Vector3(0, bunn - m.y + halv.y, 0)
		b.linear_velocity = Vector3.ZERO
	var slag := (v - far).length()
	if slag > 1.7 and _slag <= 0.0 and not b.get_meta("vaat", false): _smell(b, m, slag)
	if bunn > 1.0 and m.y > 1.5: return
	var h0 := Ocean.height(m.x, m.z) + baatbolge(m.x, m.z)
	if m.y - halv.length() > h0:
		b.set_meta("vaat", false)
		return
	var hx := (Ocean.height(m.x + 0.8, m.z) + baatbolge(m.x + 0.8, m.z) - h0) / 0.8
	var hz := (Ocean.height(m.x, m.z + 0.8) + baatbolge(m.x, m.z + 0.8) - h0) / 0.8
	var opp := Vector3(-hx, 1.0, -hz).normalized()
	var stig: float = (h0 - b.get_meta("vann", h0)) / maxf(d, 0.001)     # hvor fort flata stiger
	b.set_meta("vann", h0)
	var flyt: float = TING[b.get_meta("k")].flyt
	var loft := b.mass * G / flyt / 6.0
	var under := 0.0
	for a in 3:
		for s: float in [-0.62, 0.62]:
			var o := b.global_basis[a].normalized() * halv[a] * s
			var q := m + o
			var k := clampf((h0 + hx * o.x + hz * o.z - q.y) / (2.0 * rr) + 0.5, 0.0, 1.0)
			under += k / 6.0
			if k > 0.0: b.apply_force(opp * loft * k, q - b.global_position)
	if under <= 0.0: return
	if not b.get_meta("vaat", false):
		b.set_meta("vaat", true)
		if v.y < -1.5: plask(Vector3(m.x, h0, m.z), clampf(-v.y * 0.12 * sqrt(b.mass / 15.0), 0.2, 1.4))
	# Vannet drar med seg tingen, og bremser den når den går fortere enn bølga.
	var rel := v - Vector3(vind.x * 0.02, clampf(stig, -3.0, 3.0), vind.z * 0.02)
	b.apply_central_force(-Vector3(rel.x * 1.1, rel.y * 2.6, rel.z * 1.1) * b.mass * under)
	b.apply_torque(-b.angular_velocity * b.mass * 0.35 * under * maxf(halv.length_squared(), 0.05))
	if r.has("flyter"):
		# Bakevja ved kaia: rekveden blir der den hører hjemme.
		var hjem: Vector3 = r.hjem.origin - m
		hjem.y = 0.0
		if hjem.length() > 3.0: b.apply_central_force(hjem.normalized() * b.mass * 0.25)

func _smell(b: RigidBody3D, p: Vector3, k: float) -> void:
	_slag = 0.09
	var t: Dictionary = TING[b.get_meta("k")]
	Sfx.far(t.lyd, p, clampf(-16.0 + k * 2.4, -14.0, 0.0), 22.0, clampf(1.5 - b.mass * 0.012, 0.8, 1.5) * randf_range(0.92, 1.08))
	if k > 3.0 and world.life: world.life.scare(p, 9.0)

func plask(p: Vector3, k: float) -> void:
	Sfx.far("splash", p, -12.0 + 8.0 * k, 30.0, clampf(1.5 - k * 0.5, 0.7, 1.5))
	if world.life and k > 0.3: world.life.scare(p, 14.0)
	var s := sprut[_sp]
	_sp = (_sp + 1) % sprut.size()
	s.global_position = p
	s.scale_amount_min = 0.35 * k + 0.1
	s.scale_amount_max = 0.8 * k + 0.2
	s.initial_velocity_min = 1.0 + k
	s.initial_velocity_max = 2.0 + 2.6 * k
	var l: float = 0.16 + 0.6 * world.sky.light_level
	s.color = Color(l, l * 1.05, l * 1.05, 0.8)
	s.restart()

func _sprut() -> CPUParticles3D:
	var s := CPUParticles3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.10, 0.10)
	q.material = _korn()
	s.mesh = q
	s.amount = [16, 30, 30][Settings.q()]
	var c := Curve.new()
	c.add_point(Vector2(0, 1.0))
	c.add_point(Vector2(1, 0.15))
	s.scale_amount_curve = c
	s.one_shot = true
	s.emitting = false
	s.explosiveness = 0.95
	s.lifetime = 0.9
	s.local_coords = false
	s.direction = Vector3.UP
	s.spread = 42.0
	s.gravity = Vector3(0, -G, 0)
	s.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	s.emission_sphere_radius = 0.25
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(s)
	return s

func _korn() -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	var g := GradientTexture2D.new()
	g.width = 32
	g.height = 32
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	var gr := Gradient.new()
	gr.set_color(0, Color.WHITE)
	gr.set_color(1, Color(1, 1, 1, 0))
	gr.add_point(0.6, Color(1, 1, 1, 0.9))
	g.gradient = gr
	m.albedo_texture = g
	return m

# --- Båten lager bølger ------------------------------------------------------------------
## Kjølvannet løfter det som ligger i nærheten av båten.
var _kjol := Vector4.ZERO     # sted og styrke
func baatbolge(x: float, z: float) -> float:
	if _kjol.w < 0.05: return 0.0
	var l := Vector2(x - _kjol.x, z - _kjol.z).length()
	if l > 34.0: return 0.0
	return 0.20 * _kjol.w * sin(l * 0.9 - Ocean.time * 3.0) * (1.0 - l / 34.0) * smoothstep(1.5, 4.0, l)

func _process(d: float) -> void:
	if boat:
		var k := clampf(absf(boat.speed()) / 6.0, 0.0, 1.0) if boat.active else 0.0
		_kjol = Vector4(boat.position.x, 0, boat.position.z, lerpf(_kjol.w, k, 1.0 - exp(-d * 0.8)))
	_planter()
	_vindlauv()

## Gresset viker for den som går, og for tønna som ruller.
func _planter() -> void:
	var l: Array[Vector4] = [Vector4(0, -999, 0, 0), Vector4(0, -999, 0, 0), Vector4(0, -999, 0, 0), Vector4(0, -999, 0, 0)]
	var n := 0
	if walker and walker.active and not walker.inside:
		l[0] = Vector4(walker.position.x, walker.position.y, walker.position.z, 1.0)
		n = 1
		if Settings.q() > 0:
			for r in ute:
				if n >= 4: break
				if r.body.sleeping or r.t.origin.y < 1.0: continue
				l[n] = Vector4(r.t.origin.x, r.t.origin.y, r.t.origin.z, 0.8)
				n += 1
	for m in [Models.plant, Models.plant_live]:
		m.set_shader_parameter("trykk", l)
		m.set_shader_parameter("trykk_n", n)

## Løv og strå som vinden river med seg på land.
func _lauv() -> void:
	var q := QuadMesh.new()
	q.size = Vector2(0.07, 0.05)
	var m := StandardMaterial3D.new()
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	q.material = m
	lauv.mesh = q
	lauv.amount = [14, 26, 40][Settings.q()]
	lauv.lifetime = 4.0
	lauv.local_coords = false
	lauv.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	lauv.emission_box_extents = Vector3(11, 1.6, 11)
	lauv.gravity = Vector3(0, -0.5, 0)
	lauv.spread = 14.0
	lauv.particle_flag_rotate_y = true
	lauv.angular_velocity_min = -260.0
	lauv.angular_velocity_max = 260.0
	lauv.angle_max = 360.0
	lauv.scale_amount_min = 0.6
	lauv.scale_amount_max = 1.6
	lauv.color = Color("6b4a26")
	lauv.emitting = false
	lauv.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lauv)

func _vindlauv() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or walker == null: return
	var p := cam.global_position
	var sp := vind.length()
	var g := Terrain.quick(p.x, p.z)
	lauv.emitting = sp > 4.0 and walker.active and not walker.inside and g > 1.5
	if not lauv.emitting: return
	lauv.global_position = Vector3(p.x, Terrain.height(p.x, p.z) + 1.8, p.z) - vind * 0.9
	lauv.direction = (vind.normalized() + Vector3(0, 0.12, 0)).normalized()
	lauv.initial_velocity_min = sp * 0.45
	lauv.initial_velocity_max = sp * 0.85

# --- Spilleren ---------------------------------------------------------------------------
## Dytter det spilleren går mot. En kar orker rundt 300 newton.
func dytt(w: Walker, vil: Vector3, d: float) -> void:
	for i in w.get_slide_collision_count():
		var c := w.get_slide_collision(i)
		var b := c.get_collider() as RigidBody3D
		if b == null: continue
		var n := -c.get_normal()
		n.y = 0.0
		if n.length() < 0.25: continue     # står oppå den
		n = n.normalized()
		var mangler := vil.dot(n) - b.linear_velocity.dot(n)
		if mangler <= 0.0: continue
		b.apply_impulse(n * minf(b.mass * mangler, 300.0 * d), c.get_position() - b.global_position)
		# Han går videre i den farten tingen tar imot, i stedet for å stanse i hvert støt.
		w.velocity += n * minf(mangler, 300.0 * d / b.mass)

## Det nærmeste spilleren kan ta i, foran seg.
func foran(w: Walker) -> Dictionary:
	var f := -Basis(Vector3.UP, w.rig.yaw if w.rig.mode == "walk1" else w.model.rotation.y).z
	var best := {}
	var bd := 1.55
	for r in ute:
		var m: Vector3 = r.body.global_transform * (r.body.get_meta("midt") as Vector3)
		var v := m - w.position
		if v.y < -0.6 or v.y > 1.9: continue
		v.y = 0.0
		var l: float = v.length() - (r.body.get_meta("halv") as Vector3).x * 0.6
		if l < bd and (v.length() < 0.35 or v.normalized().dot(f) > 0.35):
			bd = l
			best = r
	return best

func bruk(w: Walker) -> Dictionary:
	if not baerer.is_empty():
		return {"label": func(): return Pad.fill("Sett ned %s ({reel}: kast)" % TING[baerer.k].navn), "act": slipp}
	var r := foran(w)
	if r.is_empty(): return {}
	var navn: String = TING[r.k].navn
	if r.kg <= LOFT: return {"label": func(): return "Løft " + navn, "act": loft.bind(r)}
	var staar: bool = r.body.global_basis.y.y > 0.8
	return {"label": func(): return ("Velt " if staar else "Spark til ") + navn, "act": velt.bind(r, w)}

func loft(r: Dictionary) -> void:
	if r.body == null: return
	slipp()
	baerer = r
	r.erase("flyter")
	r.body.sleeping = false
	r.body.add_collision_exception_with(walker)
	walker.add_collision_exception_with(r.body)
	r.body.gravity_scale = 0.0
	Sfx.play("step_wood1", -8.0, 0.8)

func slipp() -> void:
	if baerer.is_empty(): return
	var b: RigidBody3D = baerer.body
	baerer = {}
	if b == null: return
	b.gravity_scale = 1.0
	b.linear_velocity = b.linear_velocity.limit_length(3.0)
	_fri(b)

## Spilleren og tingen kolliderer ikke igjen før de er klar av hverandre, ellers sprettes man unna.
func _fri(b: RigidBody3D) -> void:
	for i in 40:
		await get_tree().physics_frame
		if not is_instance_valid(b) or not b.is_inside_tree(): return
		if not baerer.is_empty() and baerer.body == b: return
		var v: Vector3 = b.global_transform * (b.get_meta("midt") as Vector3) - walker.position
		if Vector2(v.x, v.z).length() > 0.35 + (b.get_meta("halv") as Vector3).length() * 0.8: break
	b.remove_collision_exception_with(walker)
	walker.remove_collision_exception_with(b)

func kast() -> void:
	if baerer.is_empty(): return
	var b: RigidBody3D = baerer.body
	var sikt := -walker.rig.cam.global_basis.z
	var opp := clampf(sikt.y + 0.45, 0.05, 0.95)
	sikt.y = 0.0
	sikt = sikt.normalized()
	slipp()
	var fart := clampf(130.0 / (b.mass + 5.0), 3.2, 11.0)
	b.linear_velocity = (sikt + Vector3(0, opp, 0)).normalized() * fart + walker.velocity * Vector3(1, 0, 1)
	b.angular_velocity = walker.rig.cam.global_basis.x * -randf_range(1.5, 4.0)
	Sfx.play("cast", -8.0, 0.8)

func velt(r: Dictionary, w: Walker) -> void:
	if r.body == null: return
	var m: Vector3 = r.body.global_transform * (r.body.get_meta("midt") as Vector3)
	var v := (m - w.position) * Vector3(1, 0, 1)
	v = v.normalized() if v.length() > 0.05 else -w.model.global_basis.z
	var hoyt: bool = r.body.global_basis.y.y > 0.8
	r.body.sleeping = false
	r.body.apply_impulse(v * r.kg * (2.3 if hoyt else 2.6), m + Vector3(0, (r.body.get_meta("halv") as Vector3).y * (0.95 if hoyt else 0.2), 0) - r.body.global_position)
	Sfx.play("step_wood2", -3.0, 0.7)

func _hold(d: float) -> void:
	if baerer.is_empty(): return
	var b: RigidBody3D = baerer.body
	if b == null or not walker.active or walker.inside or walker.rig.mode == "talk":
		slipp()
		return
	var yaw: float = walker.rig.yaw if walker.rig.mode == "walk1" else walker.model.rotation.y
	var halv: Vector3 = b.get_meta("halv")
	var f := -Basis(Vector3.UP, yaw).z
	var maal: Vector3 = walker.position + f * (0.42 + maxf(halv.x, halv.z)) + Vector3(0, 1.02, 0)
	var m: Vector3 = b.global_transform * (b.get_meta("midt") as Vector3)
	if m.distance_to(maal) > 2.4:
		slipp()
		return
	b.linear_velocity = ((maal - m) * 14.0).limit_length(9.0)
	# Rett tingen opp og vend den med spilleren.
	var q := Quaternion(b.global_basis.orthonormalized()).inverse()
	q = Quaternion(Vector3.UP, yaw) * q
	if q.w < 0.0: q = -q
	b.angular_velocity = Vector3(q.x, q.y, q.z) * 2.0 * 9.0

## Hvor mye det spilleren bærer, sinker ham.
func sink() -> float:
	return 1.0 if baerer.is_empty() else clampf(1.0 - baerer.kg * 0.013, 0.6, 1.0)

# --- Det som ligger for anker -------------------------------------------------------------
## Bøyer, blåser og fortøyde båter: tung fjær mot havflata og hellinga, så de henger etter, duver og krenger i vinden.
## f er tilstanden. loft er tyngden i vannet, og slakk hvor mye de kan dra seg.
func ri(f: Dictionary, n: Node3D, d: float, lang := 1.0, krenk := 1.0) -> void:
	d = minf(d, 0.05)
	var p := n.position
	var h := Ocean.height(p.x, p.z) + baatbolge(p.x, p.z)
	if not f.has("y"):
		f.y = h
		f.vy = 0.0
		f.h = h
		f.rull = Vector2.ZERO
		f.vr = Vector2.ZERO
	var l := 0.9 * lang
	var g := Vector2(Ocean.height(p.x + l, p.z) + baatbolge(p.x + l, p.z) - h, Ocean.height(p.x, p.z + l) + baatbolge(p.x, p.z + l) - h) / l
	f.vy += ((h - f.y) * 22.0 - (f.vy - clampf((h - f.h) / maxf(d, 0.001), -4.0, 4.0)) * 4.0) * d
	f.h = h
	f.y += f.vy * d
	# Rullinga har egen treghet og svinger forbi før den retter seg opp.
	var vil := Vector2(g.y - vind.z * 0.004, -g.x - vind.x * 0.004) * 1.5 * krenk
	f.vr += ((vil - f.rull) * 11.0 - f.vr * 1.5) * d
	f.rull = (f.rull + f.vr * d).limit_length(0.6)
	n.position.y = f.y + f.get("off", 0.0)
	n.basis = Basis.from_euler(Vector3(f.rull.x, 0, f.rull.y)) * Basis(Vector3.UP, f.get("vend", 0.0)).scaled(f.get("str", Vector3.ONE))
