class_name Landmarks
extends Node3D
## Særpreget på hvert sted: egne funnsteder til sjøs, røyk, stemning, lyder og ting som ikke står helt stille.
## Plasseringene ligger i data/places.json. Modellene lages i tools/blender/pr_harbors.py og pr_sites.py.

var world: World
var smokes := []       # røykmaterialer
var marches := []      # {nodes, path, len, d, stop}
var extra := []        # {id, node}: ting som først dukker opp etter at stedet er besøkt
var orbit := []        # {n, c, r, w, y}: ting som går i ring på vannet
var faults := []       # det innholdstesten skal melde fra om
var watch := []        # bøyer som alltid ser på deg
var _snd := 9.0
var _slow := 0.0

# --- Hjelpere -----------------------------------------------------------------------------
static func harbor(id: String) -> Dictionary:
	return Data.places.get("harbors", {}).get(id, {})

static func island(id: String) -> Dictionary:
	return Data.places.get("islands", {}).get(id, {})

## Punkt i havnas eget system: x langs land, z ut mot sjøen, (0, 0) midt på plassen.
static func at(c: Vector3, o3: Vector3, x: float, z: float) -> Vector3:
	var p := c + Vector3(-o3.z, 0, o3.x) * x + o3 * z
	p.y = Terrain.height(p.x, p.z)
	return p

## Avstand fra midten av plassen til strandlinja, målt langs x.
static func shore(c: Vector3, o3: Vector3, x: float) -> float:
	var z := 8.0
	while z < 90.0 and at(c, o3, x, z).y > 1.0: z += 0.5
	return z

## Alt som hører havna til, utenom husene folk bor i.
func dress(h: Dictionary, isl: Island, c: Vector3, o3: Vector3, yaw: float, houses: Array) -> void:
	var pl := harbor(h.id)
	for b in houses:
		if Terrain.height(b.position.x, b.position.z) < 1.2: faults.append("%s: hus i vann %s" % [h.id, b.name])
	for e in pl.get("extras", []):
		var z: float = e.get("z", 0.0)
		if e.has("shore"): z = shore(c, o3, e.x if e.get("own", false) else 0.0) + e.shore
		var p := at(c, o3, e.x, z)
		if e.has("y"): p.y = e.y
		elif p.y < 0.9 and e.model != "rowboat": faults.append("%s: %s i vann (%s, %s)" % [h.id, e.model, e.x, z])
		var n := isl.put(e.model, p, yaw + deg_to_rad(e.get("yaw", 0.0)), isl.near if e.get("near", false) else isl.mid, not e.get("soft", false))
		isl.tight.append([Vector2(p.x, p.z), 2.0])
		isl.blocked.append([Vector2(p.x, p.z), 4.0])
		if e.has("obs"): world.obstacles.append([Vector2(p.x, p.z), e.obs])
		if e.get("light", false): world.add_lamp(n.to_global(Vector3(0.55, 2.25, 0)), Color(pl.lamp), 10.0, isl.mid)
	var hill: Dictionary = pl.get("hill", {})
	if not hill.is_empty():
		var a: float = hill.from - 2.0
		while a > hill.z + hill.r - 1.0:
			isl.put("stone_step", at(c, o3, 0, a), yaw, isl.near)
			a -= 0.8
		isl.blocked.append([Vector2(at(c, o3, 0, hill.z).x, at(c, o3, 0, hill.z).z), hill.r + 3.0])
		for k in 8: isl.blocked.append([Vector2(at(c, o3, 0, hill.from - k * 4.0).x, at(c, o3, 0, hill.from - k * 4.0).z), 19.0])
	for s in pl.get("smoke", []):
		if s[0] is String:
			var e: Node3D = houses[int(s[1])].find_child(s[0], true, false)
			if e: _smoke(e.global_position, s[2], isl.mid)
		else:
			var p := at(c, o3, s[0], s[2])
			_smoke(Vector3(p.x, at(c, o3, 0, 0).y + s[1], p.z), s[3], isl.mid)
	if pl.has("march"): _march(pl.march, isl, c, o3)

func _smoke(p: Vector3, s: float, parent: Node3D) -> void:
	var q := QuadMesh.new()
	q.size = Vector2(2, 1)
	q.subdivide_depth = 6
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/smoke.gdshader")
	mt.set_shader_parameter("noise", Models.noise)
	var m := MeshInstance3D.new()
	m.mesh = q
	m.material_override = mt
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.custom_aabb = AABB(Vector3(-12, 0, -12), Vector3(24, 12, 24))
	m.scale = Vector3.ONE * s
	parent.add_child(m)
	m.global_position = p
	smokes.append(mt)

## Skiftet går i takt. Kommer du for nær, stanser alle samtidig og ser på deg.
func _march(m: Dictionary, isl: Island, c: Vector3, o3: Vector3) -> void:
	var path := []
	for q in m.path:
		path.append(at(c, o3, q[0], q[1]))
		if path[-1].y < 1.0: faults.append("skiftet går i vann %s" % [q])
	var total := 0.0
	for i in path.size(): total += path[i].distance_to(path[(i + 1) % path.size()])
	var rec := {"nodes": [], "path": path, "len": total, "d": 0.0, "stop": 0.0}
	for i in int(m.n):
		var n := Models.make(m.model, Color(m.tint) if m.has("tint") else null)
		isl.near.add_child(n)
		var parts := {}
		for k in ["ArmL", "ArmR", "LegL", "LegR"]: parts[k] = n.find_child(k, true, false)
		rec.nodes.append({"n": n, "parts": parts})
	marches.append(rec)

func _along(m: Dictionary, d: float) -> Array:
	d = fposmod(d, m.len)
	for i in m.path.size():
		var a: Vector3 = m.path[i]
		var b: Vector3 = m.path[(i + 1) % m.path.size()]
		var l := a.distance_to(b)
		if d <= l: return [a.lerp(b, d / l), (b - a) / l]
		d -= l
	return [m.path[0], Vector3.FORWARD]

# --- Funnsteder til sjøs --------------------------------------------------------------------
func _put(model: String, pos: Vector3, yaw := 0.0, s := 1.0, tilt := Vector3.ZERO) -> Node3D:
	var n := Models.make(model)
	add_child(n)
	n.position = pos
	n.rotation = Vector3(tilt.x, yaw, tilt.z)
	n.scale = Vector3.ONE * s
	return n

func _bob(model: String, pos: Vector3, yaw := 0.0) -> Node3D:
	var n := Models.make(model)
	world._float(n, pos)
	n.rotation.y = yaw
	return n

func _block(p: Vector3, r: float) -> void:
	world.obstacles.append([Vector2(p.x, p.z), r])

## Bygger stedet og gir tilbake hvor nær båten må være. 0 betyr at stedet ikke har egen utforming.
func sea(p: Dictionary) -> float:
	var o := Vector3(p.x, 0, p.z)
	match p.id:
		"lodd_a", "lodd_b", "lodd_c":
			_bob("survey_buoy", o)
			_block(o, 1.0)
			return 16.0
		"med_hus":
			_put("sunken_house", o, 0.7)
			_block(o, 4.6)
			return 20.0
		"med_gull":
			world._swirl(o, 15.0, Color(0.95, 0.74, 0.28), 0.4)
			_ring("kelp_sea", o, 26, 17.0, 1.5)
			_ring("kelp_sea", o, 30, 22.0, 1.9)
			return 18.0
		"rekka":
			for i in 7:
				var q := o + Vector3(0.35, 0, 0.94) * (i - 3) * (9.0 + i * 0.9)
				var s := 0.34 + 0.13 * i
				_put("wreck", q + Vector3(0, -0.5, 0), 1.9, s, Vector3(0.04, 0, 0.1))
				_block(q, 6.0 * s)
			var last := _put("boat", o + Vector3(0.35, 0, 0.94) * 66.0 + Vector3(0, -0.7, 0), 1.9, 1.0, Vector3(0.1, 0, 0.5))
			extra.append({"id": p.id, "node": last})
			return 26.0
		"svelget":
			world._swirl(o, 30.0, Color(0.5, 0.72, 0.7), 1.0)
			orbit.append({"n": _put("steel_cabinet", o), "c": o, "r": 9.0, "w": -0.35, "y": -0.2, "spin": -0.5})
			return 24.0
		"kompassrosa":
			# Åtte skjær rundt hver himmelretning, og fire åpninger på skrå så båten slipper inn.
			for i in 32:
				var a := (floorf(i / 8.0) + (i % 8 - 3.5) * 0.09) * TAU / 4.0
				var big: float = 1.9 if i % 8 in [3, 4] else (1.25 if i % 8 in [2, 5] else 0.95)
				var q := o + Vector3(sin(a), 0, -cos(a)) * 52.0
				_put("small_skerry", q, a, big)
				_block(q, 1.25 * big)
			return 22.0
		"kanten":
			_lines(o)
			return 20.0
		"ternebaaen":
			_put("rowboat", o + Vector3(0, -0.15, 0), 0.8, 1.0, Vector3(0.1, 0, 0.16))
			_put("stone_faering", o + Vector3(0, 0.0, 0), 0.8, 1.0, Vector3(0.1, 0, 0.16))
			_ring("small_skerry", o, 5, 4.5, 0.8)
			_block(o, 4.5)
			return 16.0
		"havhest":
			_put("ice_wreck", o, 0.9, 1.0, Vector3(0.03, 0, 0.12))
			_block(o, 7.0)
			return 20.0
		"bruk":
			_put("timber_barge", o, 2.1)
			_block(o, 6.0)
			return 20.0
		"speilvrak":
			_put("boat", o + Vector3(0, -0.75, 0), 2.4, 1.0, Vector3(-0.16, 0, 0.42))
			_ring("small_skerry", o, 4, 5.0, 0.8)
			_block(o, 5.0)
			return 18.0
		"kompassvrak":
			var b := _bob("rowboat", o, 0.6)
			b.add_child(Models.make("instruments"))
			_block(o, 1.8)
			return 14.0
		"midtbaaen":
			_put("small_skerry", o, 0.0, 1.5)
			_put("small_skerry", o + Vector3(3.4, 0, 1.2), 1.4, 0.9)
			_put("bottle", o + Vector3(-1.5, 0.75, 0.6), 0.6, 2.6, Vector3(-1.2, 0, 0))
			_block(o, 3.0)
			return 14.0
		"tomfaering":
			# Færingen ror i ring, uten noen ved årene.
			var f := _put("rowboat", o)
			for s in [-1, 1]:
				var oar := Models.make("lone_oar")
				oar.name = "OarL" if s < 0 else "OarR"
				oar.position = Vector3(0.62 * s, 0.6, 0.1)
				f.add_child(oar)
			orbit.append({"n": f, "c": o, "r": 9.0, "w": 0.09, "y": 0.0, "spin": 0.0, "row": true})
			return 22.0
		"skjelv_boyer":
			for i in 11:
				var q := o + Vector3(0.2, 0, 0.98) * (i * 7.0 - 70.0)
				_bob("buoy", q)
				_block(q, 1.0)
			watch.append(_bob("face_buoy", o + Vector3(0.2, 0, 0.98) * 7.0))
			_block(o + Vector3(0.2, 0, 0.98) * 7.0, 1.0)
			var n := _bob("face_buoy", o + Vector3(0.2, 0, 0.98) * 14.0)
			watch.append(n)
			extra.append({"id": p.id, "node": n})
			return 18.0
		"blindfyr":
			var n := _put("blind_light", Vector3(o.x, Terrain.height(o.x, o.z) - 0.2, o.z))
			var sk := _put("skerry", o, 0.0, 1.5)
			sk.scale.y = 1.2
			_ring("small_skerry", o, 9, 10.5, 1.4)
			world.add_beam(n, Color(0.03, 0.025, 0.06))
			_block(o, 11.0)
			return 26.0
		"fremad":
			_put("ghost_ship", o + Vector3(0, -0.9, 0), 0.5, 1.0, Vector3(0.02, 0, 0.03))
			_ring("kelp_sea", o, 9, 9.0, 1.2)
			_block(o, 7.5)
			return 24.0
	return 0.0

func _ring(model: String, o: Vector3, n: int, r: float, s: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(model) + n
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = Models.mesh(model)
	mm.instance_count = n
	for i in n:
		var a := TAU * (i + rng.randf_range(-0.25, 0.25)) / n
		var k := s * rng.randf_range(0.75, 1.25)
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * k), o + Vector3(sin(a), 0, -cos(a)) * r * rng.randf_range(0.9, 1.12)))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = Models.plant if model == "kelp_sea" else Models.body
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

## Målesnorer fra himmelen ved Kanten: ett tegnekall for alle.
func _lines(o: Vector3) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1911
	var bm := BoxMesh.new()
	bm.size = Vector3(0.07, 190.0, 0.07)
	var mt := StandardMaterial3D.new()
	mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mt.albedo_color = Color("8f8a74")
	bm.material = mt
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = bm
	mm.instance_count = 420
	for i in mm.instance_count:
		var x := (rng.randf() - 0.5) * 520.0
		var z := -14.0 - pow(rng.randf(), 1.5) * 150.0
		mm.set_instance_transform(i, Transform3D(Basis(), o + Vector3(x, 94.0, z)))
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.visibility_range_end = 520.0
	add_child(mi)

# --- Hvert bilde ------------------------------------------------------------------------------
func tick(dt: float, t: float, cp: Vector3) -> void:
	for m in smokes:
		m.set_shader_parameter("t", t)
		m.set_shader_parameter("wind", clampf(world.sky.now.wind, 0.1, 1.2))
		m.set_shader_parameter("light", world.sky.light_level)
	for m in marches: _walk(m, dt, cp)
	for o in orbit:
		var n: Node3D = o.n
		if n.position.distance_squared_to(cp) > 160000.0: continue
		var a: float = t * o.w
		n.position = o.c + Vector3(cos(a), 0, -sin(a)) * o.r
		n.position.y = Ocean.height(n.position.x, n.position.z) + o.y
		n.rotation.y = a + (0.0 if o.w > 0.0 else PI) + t * o.spin
		if o.get("row", false):
			for k in ["OarL", "OarR"]:
				var oar: Node3D = n.get_node(k)
				var s: float = -1.0 if k == "OarL" else 1.0
				oar.rotation = Vector3(0, (0.0 if s > 0 else PI) + s * sin(t * 1.5) * 0.45, maxf(0.0, cos(t * 1.5)) * 0.22)
	for n in watch:
		var to: Vector3 = cp - n.position
		n.rotation.y = lerp_angle(n.rotation.y, atan2(-to.x, -to.z), 1.0 - exp(-dt * 0.8))
	_slow -= dt
	if _slow > 0.0: return
	_slow = 0.5
	for e in extra: e.node.visible = Game.S.get("visited", {}).has(e.id)
	_mood(cp)
	_sounds(cp)

func _walk(m: Dictionary, dt: float, cp: Vector3) -> void:
	if not m.nodes[0].n.is_visible_in_tree(): return
	var close := false
	for r in m.nodes:
		if Vector2(r.n.global_position.x - cp.x, r.n.global_position.z - cp.z).length() < 6.5: close = true
	m.stop = move_toward(m.stop, 1.0 if close else 0.0, dt * 4.0)
	m.d += dt * 1.15 * (1.0 - m.stop)
	var s: float = sin(m.d * 2.3) * 0.42 * (1.0 - m.stop)
	for i in m.nodes.size():
		var r: Dictionary = m.nodes[i]
		# Færre mann i skiftet på laveste kvalitet.
		r.n.visible = Settings.q() > 0 or i % 2 == 0
		var w := _along(m, m.d - i * 1.9)
		var p: Vector3 = w[0]
		p.y = Terrain.height(p.x, p.z)
		r.n.global_position = p
		var want := atan2(-w[1].x, -w[1].z)
		if m.stop > 0.5: want = atan2(p.x - cp.x, p.z - cp.z)
		r.n.rotation.y = lerp_angle(r.n.rotation.y, want, 1.0 - exp(-dt * 7.0))
		for k in r.parts:
			if r.parts[k]: r.parts[k].rotation.x = s if k in ["LegL", "ArmR"] else -s

## Hver øy har sin egen luft: farge på disen og hvor tett den er.
func _mood(cp: Vector3) -> void:
	var a := 0.0
	var c := Color.GRAY
	var f := 1.0
	for id in world.islands:
		var md: Array = island(id).get("mood", [])
		if md.is_empty(): continue
		var i: Dictionary = world.islands[id].d
		var w := 1.0 - smoothstep(i.radius * 0.9, i.radius + 230.0, Vector2(cp.x - i.x, cp.z - i.z).length())
		if w * md[1] > a:
			a = w * md[1]
			c = Color(md[0])
			f = lerpf(1.0, md[2], w)
	world.sky.mood_to = [c, a, f]

func _sounds(cp: Vector3) -> void:
	if not Game.playing: return
	_snd -= 0.5
	if _snd > 0.0: return
	_snd = randf_range(9.0, 24.0)
	for h in world.harbors.values():
		if h.center.distance_to(cp) > 90.0: continue
		var l: Array = harbor(h.d.id).get("sounds", [])
		if not l.is_empty(): Sfx.play(l[randi() % l.size()], -9.0, harbor(h.d.id).get("pitch", 1.0) * randf_range(0.94, 1.06))
