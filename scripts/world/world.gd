class_name World
extends Node3D
## Setter sammen verden og holder oversikt over alt man kan bruke.

var terrain_mat := ShaderMaterial.new()
var ocean: Ocean
var sky: SkyRig
var spots: FishSpots
var threats: Threats
var gear: Gear
var life: Wildlife
var traffic: Traffic
var routines: Routines
var fysikk := Fysikk.new()
var rocks := {}          # sjøstein: modell -> [Transform3D]
var indoors := false
var marks: Landmarks
var islands := {}
var harbors := {}
var npcs := []          # {d, node, pos, base_yaw}
var uses := []          # {pos, r, foot, label:Callable, act:Callable, ok:Callable}
var obstacles := []     # [Vector2, radius] for båten
var trunks := []        # [Vector2, radius] for gange
var beams := []
var lamps := []
var poi_pos := {}
var floaters := []
var swirl_mats := []
var _tick := 0.0

signal act_poi(p: Dictionary)
signal act_npc(n: Dictionary)
signal act_service(h: Dictionary, s: String)

func build(progress: Callable) -> void:
	terrain_mat.shader = load("res://shaders/terrain.gdshader")
	terrain_mat.set_shader_parameter("malt", Models.malt)
	await progress.call("Lodder dybdene", 0.05)
	Terrain.setup()
	fysikk.world = self
	add_child(fysikk)
	marks = Landmarks.new()
	marks.world = self
	add_child(marks)
	sky = SkyRig.new()
	add_child(sky)
	ocean = Ocean.new()
	add_child(ocean)
	sky.ocean = ocean
	sky.ground = terrain_mat
	var k := 0
	for id in Terrain.isl.keys():
		await progress.call("Tegner " + Data.one("islands", id).name, 0.15 + 0.7 * k / Terrain.isl.size())
		_island(id)
		k += 1
	await progress.call("Setter ut skjær og vrak", 0.9)
	_sea()
	spots = FishSpots.new()
	spots.world = self
	add_child(spots)
	threats = Threats.new()
	threats.world = self
	add_child(threats)
	gear = Gear.new()
	gear.world = self
	add_child(gear)
	traffic = Traffic.new()
	traffic.world = self
	add_child(traffic)
	life = Wildlife.new()
	life.world = self
	add_child(life)
	routines = Routines.new()
	routines.world = self
	add_child(routines)

func _island(id: String) -> void:
	var isl := Island.new()
	add_child(isl)
	isl.build(Data.one("islands", id), self)
	islands[id] = isl
	for p in Data.list("pois"):
		if p.get("island", "") == id: _poi_land(p, isl)
	for n in Data.list("npcs"):
		if n.get("island", "") == id:
			add_npc(n, Terrain.place(id, n.angle, n.dist), deg_to_rad(-n.angle) + PI, isl.near)
	Details.dress(isl, self)
	isl.finish()
	Lysspill.make(isl.mid)

## Øya som ikke er på kartet dukker opp midt i spillet.
func reveal(id: String) -> void:
	if islands.has(id): return
	Terrain.reveal(Data.one("islands", id))
	_island(id)
	life._island(id)

func _poi_land(p: Dictionary, isl: Island) -> void:
	var pos := Terrain.place(p.island, p.angle, p.dist)
	var model: String = p.get("model", {"stone": "standing_stone"}.get(p.type, p.type))
	var to := Vector2(isl.d.x - pos.x, isl.d.z - pos.z)
	var yaw := atan2(to.x, to.y)
	if p.has("model"): yaw = _facing(pos, isl.d.id, yaw)
	var n := isl.put(model, pos, yaw, isl.mid, p.type != "bottle")
	if p.type == "lighthouse": add_beam(n)
	for w in p.get("with", []):
		var q := n.to_global(Vector3(w[1], 0, w[2]))
		q.y = Terrain.height(q.x, q.z)
		isl.put(w[0], q, n.rotation.y + deg_to_rad(w[3]), isl.mid, true)
		isl._block(q, 2.5)
	_register_poi(p, pos, p.get("r", 6.0 if p.type in ["cave", "ruin", "wreck", "lighthouse"] else 3.6), true)

## Vender framsida mot stien, så det første du ser ikke er baksida.
func _facing(pos: Vector3, id: String, yaw: float) -> float:
	var sum := Vector2.ZERO
	for k in 48:
		var a := TAU * k / 48.0
		for r in [9.0, 12.0, 15.0]:
			if Terrain.on_trail(id, pos.x + cos(a) * r, pos.z + sin(a) * r): sum += Vector2(cos(a), sin(a))
	return atan2(-sum.x, -sum.y) if sum.length() > 0.5 else yaw

func _register_poi(p: Dictionary, pos: Vector3, r: float, foot: bool) -> void:
	poi_pos[p.id] = pos
	uses.append({"pos": pos, "r": r, "foot": foot, "label": func(): return "Undersøk: " + p.name,
		"act": func(): act_poi.emit(p), "ok": func(): return true})

func _sea() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	for p in Data.list("pois"):
		if not p.has("x"): continue
		var pos := Vector3(p.x, 0, p.z)
		var r := 16.0
		var own := marks.sea(p)
		if own > 0.0:
			_register_poi(p, pos, own, false)
			continue
		match p.type:
			"wreck":
				var n := Models.make("ghost_ship" if p.id == "fremad" else "wreck")
				add_child(n)
				n.position = pos + Vector3(0, -0.9, 0)
				n.rotation = Vector3(0.05, rng.randf() * TAU, 0.12)
				obstacles.append([Vector2(p.x, p.z), 6.0])
				r = 20.0
			"lighthouse":
				var n := Models.make("lighthouse")
				add_child(n)
				n.position = Vector3(p.x, Terrain.height(p.x, p.z) - 0.4, p.z)
				var sk := Models.make("skerry")
				add_child(sk)
				sk.position = pos
				sk.scale = Vector3(1.5, 1.2, 1.5)
				add_beam(n, Color(0.12, 0.10, 0.2))
				obstacles.append([Vector2(p.x, p.z), 9.0])
				r = 24.0
			"well", "shrine": _swirl(pos, 15.0, Color(0.9, 0.72, 0.3) if p.type == "shrine" else Color(0.5, 0.75, 0.7), 1.0)
			"bottle":
				var n := Models.make("bottle")
				n.scale = Vector3.ONE * 2.5
				_float(n, pos)
				r = 9.0
			_:
				_float(Models.make("buoy"), pos)
				obstacles.append([Vector2(p.x, p.z), 1.0])
		_register_poi(p, pos, r, false)
	for c in get_children():
		if c is Island or c is SkyRig or c is Ocean or c is Fysikk: continue
		for mi: MeshInstance3D in Models.meshes(c): mi.visibility_range_end = 900.0
	# Skjær og drangar rundt øyene, aldri i innseilinga.
	var made := 0
	var sets := {"sea_stack": [], "skerry": []}
	for t in 900:
		if made >= 60: break
		var i: Dictionary = Data.list("islands")[rng.randi() % Data.list("islands").size()]
		var a := rng.randf() * TAU
		var q = Vector2(i.x, i.z) + Vector2(cos(a), sin(a)) * i.radius * rng.randf_range(1.15, 2.1)
		var h := Terrain.quick(q.x, q.y)
		if h > -3.0 or h < -45.0 or i.id == "umaloya": continue
		var ok := true
		for hb in harbors.values():
			var tip := Vector2(hb.tip.x, hb.tip.z)
			var c := Vector2(hb.center.x, hb.center.z)
			var od := (tip - c).normalized()
			var rel = q - c
			if rel.dot(od) > 0.0 and absf(rel.dot(od.orthogonal())) < 45.0 and rel.dot(od) < 260.0: ok = false
		for pp in poi_pos.values():
			if Vector2(pp.x, pp.z).distance_to(q) < 45.0: ok = false
		if not ok: continue
		made += 1
		var stack := rng.randf() < 0.42
		var s := rng.randf_range(0.6, 1.3)
		var yaw := rng.randf() * TAU
		sets["sea_stack" if stack else "skerry"].append(Transform3D(Basis(Vector3.UP, yaw).scaled(Vector3(s, s * rng.randf_range(0.8, 1.4), s)), Vector3(q.x, 0, q.y)))
		obstacles.append([q, (3.4 if stack else 4.4) * s])

	rocks = sets
	for kind in sets:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Models.mesh(kind)
		mm.instance_count = sets[kind].size()
		for i in sets[kind].size(): mm.set_instance_transform(i, sets[kind][i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = Models.body
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)

func _swirl(pos: Vector3, r: float, c: Color, swirl: float) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(r, r) * 2.0
	pm.subdivide_width = 8
	pm.subdivide_depth = 8
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/ring.gdshader")
	mt.set_shader_parameter("noise", Models.noise)
	mt.set_shader_parameter("col", c)
	mt.set_shader_parameter("swirl", swirl)
	swirl_mats.append(mt)
	m.mesh = pm
	m.material_override = mt
	add_child(m)
	m.position = pos
	floaters.append({"n": m, "off": 0.45, "tilt": false})
	return m

func _float(n: Node3D, pos: Vector3) -> void:
	add_child(n)
	n.position = pos
	floaters.append({"n": n, "off": 0.0, "tilt": true})

# --- Folk og tjenester ---------------------------------------------------------
func add_npc(d: Dictionary, pos: Vector3, yaw: float, parent: Node3D) -> void:
	var tint: Variant = Color(d.tint) if d.has("tint") else null
	var n := Models.make(d.model, tint)
	parent.add_child(n)
	n.global_position = pos
	n.rotation.y = yaw
	if d.get("twin", false):
		# En helt lik ved siden av, som aldri rører hodet.
		var to := Models.make(d.get("twin_model", d.model), tint)
		n.add_child(to)
		to.position = Vector3(-0.72, 0, 0.05)
		if to is Figur: to.still = true
	if n is Figur: n.still = d.get("still", false)
	var rec := {"d": d, "node": n, "pos": pos, "yaw": yaw, "ph": randf() * 9.0}
	npcs.append(rec)
	rec.use = {"pos": pos, "r": 3.0, "foot": true, "label": func(): return "Snakk med " + d.name,
		"act": func(): act_npc.emit(d), "ok": func(): return n.visible, "prio": 1}
	uses.append(rec.use)

const SERVICE := {"market": "Fiskemottak", "shipyard": "Slipp og verksted", "store": "Landhandel", "bed": "Leie seng", "board": "Oppslagstavle"}

func add_service(h: Dictionary, s: String, pos: Vector3, parent: Node3D) -> void:
	var l := Label3D.new()
	l.text = SERVICE[s]
	l.font = load("res://assets/fonts/IMFeENsc28P.ttf")
	l.font_size = 64
	l.pixel_size = 0.0045
	l.modulate = Color("e6dcc0")
	l.outline_size = 14
	l.billboard = BaseMaterial3D.BILLBOARD_FIXED_Y
	l.visibility_range_end = 26.0
	parent.add_child(l)
	l.global_position = pos + Vector3(0, 2.5, 0)
	uses.append({"pos": pos, "r": 2.4, "foot": true, "label": func(): return SERVICE[s], "act": func(): act_service.emit(h, s), "ok": func(): return true})

# --- Lys -------------------------------------------------------------------------
func add_lamp(pos: Vector3, c: Color, r: float, parent: Node3D) -> void:
	var o := OmniLight3D.new()
	o.light_color = c
	o.omni_range = r
	o.omni_attenuation = 1.0
	o.light_specular = 0.4
	parent.add_child(o)
	o.global_position = pos
	lamps.append(o)

func add_beam(lh: Node3D, c := Color(1.0, 0.85, 0.55)) -> void:
	var piv := Node3D.new()
	add_child(piv)
	piv.global_position = lh.global_position + Vector3(0, 14.2, 0)
	var e := lh.find_child("Beam*", true, false)
	if e: piv.global_position = e.global_position
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/beam.gdshader")
	mt.set_shader_parameter("col", c)
	for s in 2:
		var m := MeshInstance3D.new()
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var a := Vector3(0, 0, 0)
		var w := Vector3(0, 13, 0) if s == 0 else Vector3(13, 0, 0)
		var f := Vector3(0, -6, -190)
		for v in [[a - w * 0.05, 0.0, 0.0], [a + w * 0.05, 1.0, 0.0], [f + w, 1.0, 1.0], [a - w * 0.05, 0.0, 0.0], [f + w, 1.0, 1.0], [f - w, 0.0, 1.0]]:
			st.set_uv(Vector2(v[1], v[2]))
			st.add_vertex(v[0])
		m.mesh = st.commit()
		m.material_override = mt
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		piv.add_child(m)
	beams.append({"n": piv, "m": mt, "main": beams.is_empty()})

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var cp := cam.global_position
	var t := Ocean.time
	for f in floaters:
		var n: Node3D = f.n
		if n.position.distance_squared_to(cp) > 250000.0: continue
		if f.tilt and n.position.distance_squared_to(cp) < 40000.0:
			if not f.has("vend"):
				f.vend = n.rotation.y
				f.str = n.scale
			fysikk.ri(f, n, dt, f.get("lang", 1.0), f.get("krenk", 1.0))
			continue
		n.position.y = Ocean.height(n.position.x, n.position.z) + f.off
	for m in swirl_mats:
		m.set_shader_parameter("t", t)
		m.set_shader_parameter("light", 0.35 + 0.65 * sky.light_level)
	# Fire blink og pause. Med lav forstand teller du fem.
	var blinks := 5 if Game.S.get("sanity", 100.0) < 30.0 or Game.after("fullfort") and not Game.S.flags.has("e04_ferdig") else 4
	var cyc := fposmod(t, blinks * 0.9 + 3.0)
	var on := cyc < blinks * 0.9 and fmod(cyc, 0.9) < 0.5
	for b in beams:
		b.n.rotation.y = -t * 0.35
		var dark := 1.0 - sky.light_level
		b.p = move_toward(b.get("p", 0.0), 1.0 if on else 0.12, dt * 5.0)
		b.m.set_shader_parameter("power", b.p * (0.02 + 0.34 * dark))
	marks.tick(dt, t, cp)
	for l in lamps: l.light_energy = 0.12 + 9.5 * pow(1.0 - sky.light_level, 1.5)
	for n in npcs:
		if not n.node.is_visible_in_tree(): continue
		_idle(n, t, cp)
	_tick -= dt
	if _tick <= 0.0:
		_tick = 0.4
		for i in islands.values(): i.update(cp)
		if Game.playing:
			for n in npcs: n.node.visible = not n.get("inne", false) and Game.check(n.d.get("if"))

func _idle(n: Dictionary, t: float, cp: Vector3) -> void:
	var node: Node3D = n.node
	var to = cp - n.pos
	var want: float = n.yaw
	if Vector2(to.x, to.z).length() < 6.0 and (not n.get("walk", false) or n.held): want = atan2(-to.x, -to.z)
	if not node is Figur:
		node.rotation.y = lerp_angle(node.rotation.y, want, 0.04)
		return
	# Hodet snur seg først. Kroppen følger når nakken ikke rekker, eller når du har stått der litt.
	var near: bool = Vector2(to.x, to.z).length() < 6.0 and not n.d.get("still", false)
	node.look = cp if near else Vector3.INF
	n.wait = n.get("wait", 0.0) + get_process_delta_time() if near else 0.0
	var off: float = absf(angle_difference(node.rotation.y, want))
	if off > 0.75 or not near or n.wait > 1.2 or n.get("walk", false):
		n.turn = move_toward(n.get("turn", 0.0), 1.0, 0.03)
	else: n.turn = move_toward(n.get("turn", 0.0), 0.0, 0.05)
	node.rotation.y = lerp_angle(node.rotation.y, want, (0.09 if n.get("walk", false) else 0.045) * n.turn)
