class_name Routines
extends Node3D
## Folk i havnene har dagsrutiner: de går mellom arbeid, kai og hus etter klokka, men er alltid ute og kan alltid nås.
## I tillegg går noen uten navn ærend på tunet. De er tre MultiMesh-er for hele verden.
## Vegen finner de i et rutenett som måles opp mot husene første gang du kommer nær havna.

const CELL := 0.8
const FOLK := ["folk_a", "folk_b", "folk_c"]
var world: World
var boat: Boat
var walker: Walker
var nav := {}            # havn -> {g: AStarGrid2D, y, o: Vector2, n: Vector2i, at: int, ok: bool}
var crowd := []          # de uten navn
var _mms := []
var _tick := 0.0
var _said := 20.0
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	_rng.seed = 77
	for k in FOLK:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true      # uten denne blir fargene svarte i GL ES
		mm.use_custom_data = true
		mm.mesh = Models.mesh(k)
		mm.instance_count = 4
		for i in mm.instance_count: mm.set_instance_color(i, Color.WHITE)
		mm.visible_instance_count = 0
		var mt := ShaderMaterial.new()
		mt.shader = load("res://shaders/dyr.gdshader")
		mt.set_shader_parameter("malt", Models.malt)
		mt.set_shader_parameter("kind", 4)
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mt
		mi.custom_aabb = AABB(Vector3(-1700, -5, -1700), Vector3(3400, 120, 3400))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		_mms.append(mi)
	for h in Details.data().get("folk", {}):
		for i in int(Details.data().folk[h]):
			crowd.append({"h": h, "k": i % 3, "p": Vector3.ZERO, "yaw": 0.0, "ph": 0.0, "act": 0.0, "path": [], "wait": 0.0, "in": true, "who": _rng.randf(), "s": _rng.randf_range(0.94, 1.05)})

func _process(dt: float) -> void:
	if walker == null: return
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var cp := cam.global_position
	_tick -= dt
	var plan := _tick <= 0.0
	if plan: _tick = 0.4
	for r in world.npcs:
		if r.d.has("harbor"): _npc(r, dt, cp, plan)
	_folk(dt, cp)

# --- Rutenett ------------------------------------------------------------------------------------
func _physics_process(_dt: float) -> void:
	if walker == null: return
	var me: Vector3 = walker.position if walker.active else boat.position
	for id in world.harbors:
		var h: Dictionary = world.harbors[id]
		if h.center.distance_to(me) > 170.0: continue
		if not nav.has(id): _start(id, h)
		var v: Dictionary = nav[id]
		if not v.ok: _scan(v, 160)
		return

func _start(id: String, h: Dictionary) -> void:
	var a := Vector2(minf(h.center.x - 34.0, h.tip.x - 5.0), minf(h.center.z - 34.0, h.tip.z - 5.0))
	var b := Vector2(maxf(h.center.x + 34.0, h.tip.x + 5.0), maxf(h.center.z + 34.0, h.tip.z + 5.0))
	var n := Vector2i(((b - a) / CELL).ceil())
	var g := AStarGrid2D.new()
	g.region = Rect2i(Vector2i.ZERO, n)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	g.update()
	var y := PackedFloat32Array()
	y.resize(n.x * n.y)
	nav[id] = {"g": g, "y": y, "o": a, "n": n, "at": 0, "ok": false}

func _scan(v: Dictionary, count: int) -> void:
	var sp := get_world_3d().direct_space_state
	var cap := CapsuleShape3D.new()
	cap.radius = 0.34
	cap.height = 1.45
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cap
	q.exclude = [walker.get_rid()]
	for k in count:
		if v.at >= v.n.x * v.n.y:
			v.ok = true
			return
		var c := Vector2i(v.at % v.n.x, v.at / v.n.x)
		var x: float = v.o.x + c.x * CELL
		var z: float = v.o.y + c.y * CELL
		var h := Terrain.height(x, z)
		var top := maxf(h, 0.0)
		var r := PhysicsRayQueryParameters3D.create(Vector3(x, top + 2.2, z), Vector3(x, top - 0.1, z), 0xffffffff, [walker.get_rid()])
		var hit := sp.intersect_ray(r)
		if hit.is_empty() and h < 0.95:
			# Strålen kan falle ned mellom to planker på kaia.
			r.from += Vector3(0.17, 0, 0.17)
			r.to += Vector3(0.17, 0, 0.17)
			hit = sp.intersect_ray(r)
		var y := h
		if hit and hit.position.y > h: y = hit.position.y
		v.y[v.at] = y
		var solid := y < 0.95 or y > h + 0.75 and h > 0.6 or Terrain.slope(x, z).length() > 0.75 and h > 0.4
		if not solid:
			q.transform = Transform3D(Basis.IDENTITY, Vector3(x, y + 1.12, z))
			solid = not sp.intersect_shape(q, 1).is_empty()
		v.g.set_point_solid(c, solid)
		v.at += 1

func _cell(v: Dictionary, p: Vector3) -> Vector2i:
	return Vector2i(clampi(roundi((p.x - v.o.x) / CELL), 0, v.n.x - 1), clampi(roundi((p.z - v.o.y) / CELL), 0, v.n.y - 1))

func _near_free(v: Dictionary, c: Vector2i) -> Vector2i:
	if not v.g.is_point_solid(c): return c
	for r in range(1, 5):
		for a in range(-r, r + 1):
			for b in range(-r, r + 1):
				var k := c + Vector2i(a, b)
				if v.g.is_in_boundsv(k) and not v.g.is_point_solid(k): return k
	return c

## Vegen fra a til b som punkter på bakken eller kaia. Tom hvis det ikke går an.
func path(id: String, a: Vector3, b: Vector3) -> Array:
	if not nav.has(id) or not nav[id].ok: return []
	var v: Dictionary = nav[id]
	var ids: Array = v.g.get_id_path(_near_free(v, _cell(v, a)), _near_free(v, _cell(v, b)))
	var out := []
	for i in ids.size():
		if i % 2 and i < ids.size() - 1: continue
		out.append(Vector3(v.o.x + ids[i].x * CELL, v.y[ids[i].y * v.n.x + ids[i].x], v.o.y + ids[i].y * CELL))
	return out

# --- De med navn -------------------------------------------------------------------------------------
func _spots(r: Dictionary) -> Array:
	if r.has("spots"): return r.spots
	r.spots = []
	r.home = r.pos
	r.home_yaw = r.yaw
	var h: Dictionary = world.harbors.get(r.d.harbor, {})
	if h.is_empty(): return r.spots
	var o3: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	for e in Details.data().get("rutiner", {}).get(r.d.id, []):
		var p: Vector3 = r.home
		var y: float = r.home_yaw
		if e[1] is Array:
			var f := o3.rotated(Vector3.UP, deg_to_rad(float(e[1][2])))
			y = atan2(-f.x, -f.z)
			if e[1][0] is String:
				p = h.tip - o3 * float(e[1][1]) - Vector3(-o3.z, 0, o3.x) * 1.15
				p.y = r.home.y if r.d.has("at") and r.d.at[0] is String else 1.2
			else: p = Landmarks.at(h.center, o3, e[1][0], e[1][1])
		r.spots.append([float(e[0]), p, y])
	return r.spots

func _npc(r: Dictionary, dt: float, cp: Vector3, plan: bool) -> void:
	if not r.node.is_visible_in_tree() and not plan: return
	var sp := _spots(r)
	if sp.is_empty(): return
	if plan and Game.playing:
		var hour: float = Game.S.hour
		var want: Array = sp[-1]
		for s in sp:
			if hour >= s[0]: want = s
		if r.get("aim", null) != want:
			var far: bool = r.pos.distance_to(cp) > 75.0 or not r.has("aim") or r.get("inne", false)
			var v: Dictionary = nav.get(r.d.harbor, {})
			if far or (not v.is_empty() and v.ok):
				r.aim = want
				r.path = [] if far else path(r.d.harbor, r.pos, want[1])
				if r.path.is_empty(): _stand(r, want[1], want[2])
				else:
					r.path.append(want[1])
					r.walk = true
	if not r.get("walk", false): return
	# Stanser når du kommer bort, så det alltid går an å snakke med folk.
	var me: Vector3 = walker.position
	var stop: bool = walker.active and Vector2(me.x - r.pos.x, me.z - r.pos.z).length() < 3.4
	r.go = move_toward(r.get("go", 0.0), 0.0 if stop else 1.0, dt * 3.0)
	r.held = stop
	var to: Vector3 = r.path[0] - r.pos
	to.y = 0.0
	var step: float = 1.25 * r.go * dt
	if to.length() <= maxf(step, 0.08):
		r.path.remove_at(0)
		if r.path.is_empty():
			_stand(r, r.aim[1], r.aim[2])
			return
	else:
		var y: float = lerpf(r.pos.y, r.path[0].y, clampf(step / to.length(), 0.0, 1.0))
		r.pos = r.pos + to.normalized() * step
		r.pos.y = y
		r.yaw = atan2(-to.x, -to.z)
	r.use.pos = r.pos
	r.ph = r.get("ph", 0.0)
	r.gait = r.get("gait", 0.0) + step * 4.6
	r.node.global_position = r.pos + Vector3(0, absf(cos(r.gait)) * 0.03 * r.go, 0)
	_legs(r, r.gait, r.go * 0.42)
	for s in ["ArmL", "ArmR"]:
		var a: Node3D = r.node.find_child(s, true, false)
		if a and not r.d.get("still", false): a.rotation.x = sin(r.gait + (0.0 if s == "ArmL" else PI)) * 0.30 * r.go

func _stand(r: Dictionary, p: Vector3, yaw: float) -> void:
	r.pos = p
	r.yaw = yaw
	r.use.pos = p
	r.node.global_position = p
	r.walk = false
	r.held = false
	r.path = []
	if r.has("mat"): _legs(r, 0.0, 0.0)

## Figurene har ikke egne bein. Shaderen svinger det som er under hofta, så kjoler og frakker følger med.
func _legs(r: Dictionary, phase: float, stride: float) -> void:
	if not r.has("mat"):
		var m: ShaderMaterial = Models.body.duplicate()
		r.mat = m
		Models._tints["gange_" + r.d.id] = m      # så været gjør dem våte
		var t: MeshInstance3D = r.node if r.node is MeshInstance3D else r.node.find_child("Torso", true, false)
		if t:
			for i in t.mesh.get_surface_count():
				if t.get_surface_override_material(i) == Models.body: t.set_surface_override_material(i, m)
	r.mat.set_shader_parameter("gait", phase)
	r.mat.set_shader_parameter("stride", stride)

# --- De uten navn ----------------------------------------------------------------------------------------
func _folk(dt: float, cp: Vector3) -> void:
	var q := Settings.q()
	var n := [0, 0, 0]
	var day: bool = Game.S.get("hour", 12.0) > 6.0 and Game.S.get("hour", 12.0) < 20.5 and world.sky.weather != "storm"
	var seen := {}
	_said -= dt
	for a in crowd:
		if not nav.has(a.h) or not nav[a.h].ok: continue
		var h: Dictionary = world.harbors.get(a.h, {})
		if h.is_empty() or h.center.distance_to(cp) > 150.0 or world.islands[h.island].near.visible == false: continue
		seen[a.h] = seen.get(a.h, 0) + 1
		if seen[a.h] > [1, 2, 4][q]: continue
		_stroll(a, h, dt, day)
		if a["in"] or n[a.k] >= 4: continue
		var mm: MultiMesh = _mms[a.k].multimesh
		mm.set_instance_transform(n[a.k], Transform3D(Basis(Vector3.UP, a.yaw).scaled(Vector3.ONE * a.s), a.p))
		mm.set_instance_custom_data(n[a.k], Color(fposmod(a.ph, TAU), a.act, 0.0 if a.k == 2 else 1.0, a.who))
		n[a.k] += 1
	for i in 3:
		_mms[i].multimesh.visible_instance_count = n[i]
		_mms[i].visible = n[i] > 0

func _door(h: Dictionary) -> Vector3:
	var l: Array = h.get("doors", [])
	return l[_rng.randi() % l.size()].p if not l.is_empty() else h.center

func _stroll(a: Dictionary, h: Dictionary, dt: float, day: bool) -> void:
	a.wait -= dt
	if a.path.is_empty():
		a.act = move_toward(a.act, 0.0, dt * 3.0)
		if a.wait > 0.0: return
		if a["in"]:
			if not day: return
			a.p = _door(h)
			a["in"] = false
		elif not day or _rng.randf() < 0.22:
			if a.get("at_door", false):
				a["in"] = true
				a.wait = _rng.randf_range(8, 30)
				return
		var out: bool = day and _rng.randf() < 0.45
		var goal: Vector3 = h.center.lerp(h.tip, _rng.randf_range(0.55, 0.97)) if out else _door(h)
		a.path = path(a.h, a.p, goal)
		a.at_door = not out
		a.wait = _rng.randf_range(5, 18)
		if a.path.is_empty(): a["in"] = true
		return
	var me: Vector3 = walker.position
	var d := Vector2(me.x - a.p.x, me.z - a.p.z).length()
	var to: Vector3 = a.path[0] - a.p
	to.y = 0.0
	var sp := 1.15
	if walker.active and d < 1.5: sp = 0.0
	if walker.active and d < 2.6 and _said < 0.0:
		var l: Array = Details.data().get("replikker", []).filter(func(x): return Game.check(x.get("if")) and (not x.has("h") or x.h == a.h))
		if not l.is_empty():
			_said = 70.0
			Sfx.play("prat", -8.0, [0.92, 1.45, 1.0][a.k])
			Game.message.emit("«%s»" % l[_rng.randi() % l.size()].text)
	if to.length() < maxf(0.1, sp * dt): a.path.remove_at(0)
	else:
		a.yaw = lerp_angle(a.yaw, atan2(-to.x, -to.z), 1.0 - exp(-dt * 6.0))
		a.p.y = lerpf(a.p.y, a.path[0].y, clampf(sp * dt / to.length(), 0.0, 1.0))
		a.p += to.normalized() * sp * dt
	a.ph += sp * dt * 4.4
	a.act = move_toward(a.act, 1.0 if sp > 0.0 else 0.0, dt * 3.0)
