class_name Tun
extends RefCounted
## Fyller tunene i havnene: gjerder, garn, boder, stabler, planker i gjørma, lykter og plantekratt.
## `tun` for hver havn i data/places.json sier hva som brukes. Gangveiene mellom kai, dører og folk holdes åpne,
## og alt slås sammen med øya i Island.finish(), så det koster ingen tegnekall utenom plantene.

const HALF := 1.5      # halv bredde på gangveiene

static func build(isl: Island, w: World, h: Dictionary) -> void:
	var t: Dictionary = Landmarks.harbor(h.d.id).get("tun", {})
	if t.is_empty(): return
	var s := {"isl": isl, "w": w, "c": h.center, "rng": RandomNumberGenerator.new(), "taken": [], "lanes": [], "green": []}
	s.rng.seed = int(isl.d.seed) + 4100
	var rr := minf(34.0, isl.d.radius * 0.24)
	var o3: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	_survey(s, h, o3, rr)
	var q := Settings.q()
	var rng: RandomNumberGenerator = s.rng
	if t.get("rett", false):
		_exact(s, h, o3, t)
		return
	_planks(s, h, o3, int(t.get("planker", 0)))
	_lights(s, h, t)
	# Store ting først, så småting inntil dem.
	var hearts := []
	for k in t.store:
		for i in 70:
			var a := rng.randf() * TAU
			var p: Vector3 = h.center + Vector3(cos(a), 0, sin(a)) * rr * sqrt(rng.randf_range(0.12, 1.0))
			var yaw := atan2(p.x - h.center.x, p.z - h.center.z) + rng.randf_range(-0.35, 0.35)
			if _place(s, k, p, yaw, true):
				hearts.append(p)
				break
	for d in h.doors:
		for k in [-1.0, 1.0]: hearts.append(d.p - d.f * 1.5 + d.s * k * 5.0)
	# Langs gangveiene: en haug her og et gjerde der, rett utenfor der folk går, så tunet kjennes trangt.
	for l in s.lanes.slice(0, h.doors.size() * 2 + 1):
		var v: Vector3 = (l[1] - l[0]) * Vector3(1, 0, 1)
		if v.length() < 9.0: continue
		var d := v.normalized()
		var at := 4.5
		while at < v.length() - 2.0:
			for side: float in [-1.0, 1.0]:
				if rng.randf() > [0.22, 0.75, 0.9][q]: continue
				var out := Vector3(-d.z, 0, d.x) * side
				var p: Vector3 = l[0] + d * (at + rng.randf_range(-1.0, 1.0)) + out * (l[2] + rng.randf_range(1.2, 2.6))
				if rng.randf() < 0.3 and _place(s, t.gjerde, p, atan2(-d.z, d.x), true): continue
				hearts.append(p)
			at += 4.5
	var n := 0
	if not t.smaa.is_empty():
		for p in hearts:
			for i in [1, 3, 4][q]:
				for tries in 9:
					var a := rng.randf() * TAU
					if _place(s, t.smaa[n % t.smaa.size()], p + Vector3(cos(a), 0, sin(a)) * rng.randf_range(1.5, 5.0), rng.randf() * TAU, false): break
				n += 1
	_fence(s, h, rr, t.gjerde, [5, 11, 14][q])
	_grow(s)

## Hva som står der fra før, og hvor folk går.
static func _survey(s: Dictionary, h: Dictionary, o3: Vector3, rr: float) -> void:
	var c: Vector3 = h.center
	for n in s.isl.statics:
		if Vector2(n.position.x - c.x, n.position.z - c.z).length() > rr * 1.6: continue
		var box := AABB()
		for mi: MeshInstance3D in Models.meshes(n):
			if mi.mesh: box = box.merge(mi.global_transform * mi.mesh.get_aabb()) if box.size != Vector3.ZERO else mi.global_transform * mi.mesh.get_aabb()
		if box.size == Vector3.ZERO: continue
		var m := box.get_center()
		s.taken.append([Vector2(m.x, m.z), Vector2(box.size.x, box.size.z) * 0.5])
	for d in h.doors:
		s.lanes.append([c, d.p + d.f * 1.0, HALF])
		s.lanes.append([d.p - d.s * 5.4 + d.f * 0.6, d.p + d.s * 4.0 + d.f * 0.6, 1.3])
	s.lanes.append([c, h.tip, 2.4])
	s.lanes.append([c - o3 * 0.1, c, 3.6])
	for u in s.w.uses:
		if u.foot and u.pos.distance_to(c) < rr * 1.7: s.lanes.append([u.pos.lerp(c, 0.2), u.pos, 1.7])
	for id in Details.data().get("rutiner", {}):
		if not s.w.npcs.any(func(r): return r.d.id == id and r.d.get("harbor", "") == h.d.id): continue
		for r in Details.data().rutiner[id]:
			if r[1] is Array:
				var p := Landmarks.at(c, o3, r[1][0], r[1][1])
				s.lanes.append([p.lerp(c, 0.25), p, 1.4])
	_routes(s)
	var m: Array = Landmarks.harbor(h.d.id).get("march", {}).get("path", [])
	for i in m.size(): s.lanes.append([Landmarks.at(c, o3, m[i][0], m[i][1]), Landmarks.at(c, o3, m[(i + 1) % m.size()][0], m[(i + 1) % m.size()][1]), 1.2])
	for e in s.w.trunks:
		if Vector2(e[0].x - c.x, e[0].y - c.z).length() < rr * 1.7: s.taken.append([e[0], Vector2.ONE * e[1] * 0.7])
	_index(s)

## Rutene stiene gir fra tunet til alt på øya, med de samme snarvegene folk tar. Regnes ut én gang per øy.
static var _ruter := {}
static func _routes(s: Dictionary) -> void:
	var id: String = s.isl.d.id
	if not _ruter.has(id):
		var out := []
		var b: Dictionary = Terrain.isl[id]
		var g := AStarGrid2D.new()
		g.region = Rect2i(0, 0, b.n, b.n)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.update()
		for i in b.n * b.n:
			if b.h[i] < 0.4: g.set_point_solid(Vector2i(i % b.n, i / b.n))
			elif b.trail[i] < 0.5: g.set_point_weight_scale(Vector2i(i % b.n, i / b.n), 6.0)
		for f in Terrain.footprints(b):
			var m := Vector2i(roundi((f[0] - b.ox) / Terrain.CELL), roundi((f[1] - b.oz) / Terrain.CELL))
			var k := ceili(f[2] / Terrain.CELL) + 1
			for j in range(maxi(m.y - k, 0), mini(m.y + k + 1, b.n)):
				for i in range(maxi(m.x - k, 0), mini(m.x + k + 1, b.n)):
					if Vector2(b.ox + i * Terrain.CELL - f[0], b.oz + j * Terrain.CELL - f[1]).length() < f[2]: g.set_point_weight_scale(Vector2i(i, j), 40.0)
		var seen := {}
		for h in s.w.harbors.values():
			if h.d.island != id: continue
			for u in s.w.uses:
				if not u.foot or Vector2(u.pos.x - b.d.x, u.pos.z - b.d.z).length() > b.d.radius * 1.3: continue
				var c := func(p: Vector3) -> Vector2i: return Vector2i(clampi(roundi((p.x - b.ox) / Terrain.CELL), 0, b.n - 1), clampi(roundi((p.z - b.oz) / Terrain.CELL), 0, b.n - 1))
				var last: Vector3 = h.center
				var ids: Array = g.get_id_path(c.call(h.center), c.call(u.pos))
				for i in range(1, ids.size()):
					if not (i % 2 == 0 or i < 4 or i == ids.size() - 1): continue
					var q := Vector3(b.ox + ids[i].x * Terrain.CELL, 0, b.oz + ids[i].y * Terrain.CELL)
					if not seen.has([last, q]): out.append([last, q, 1.1])
					seen[[last, q]] = true
					last = q
				out.append([last, u.pos, 1.1])
		_ruter[id] = out
	s.lanes.append_array(_ruter[id])

## Ruter på 4 m med det som ligger nær, så hver prøve bare ser på naboene. Nye ting i `taken` legges inn med _take().
const RUTE := 4.0
static func _cells(s: Dictionary, lo: Vector2, hi: Vector2, what: Array, key: String) -> void:
	for j in range(floori((lo.y - 3.0) / RUTE), floori((hi.y + 3.0) / RUTE) + 1):
		for i in range(floori((lo.x - 3.0) / RUTE), floori((hi.x + 3.0) / RUTE) + 1):
			var k := Vector2i(i, j)
			if not s[key].has(k): s[key][k] = []
			s[key][k].append(what)

static func _take(s: Dictionary, e: Array) -> void:
	if s.has("later"):
		s.later.append(e)
		return
	s.taken.append(e)
	_cells(s, e[0] - e[1], e[0] + e[1], e, "tk")

## Bekker og tjern holdes fri.
static func _vann(s: Dictionary, id: String) -> void:
	for q in Terrain.isl[id].vann.dammer: s.taken.append([Vector2(q[0], q[2]), Vector2.ONE * q[3] * 0.85])
	for b in Terrain.isl[id].vann.bekker:
		for p in b: s.taken.append([Vector2(p.x, p.z), Vector2.ONE * 2.6])

static func _index(s: Dictionary) -> void:
	s.tk = {}
	s.lk = {}
	for e in s.taken: _cells(s, e[0] - e[1], e[0] + e[1], e, "tk")
	for l in s.lanes:
		var a := Vector2(l[0].x, l[0].z)
		var v := Vector2(l[1].x, l[1].z) - a
		var n := ceili(v.length() / RUTE)
		for i in maxi(n, 1):
			var p := a + v * i / maxf(n, 1.0)
			var q := a + v * (i + 1.0) / maxf(n, 1.0)
			var w: Vector2 = Vector2.ONE * l[2]
			_cells(s, p.min(q) - w, p.max(q) + w, [p, q, l[2]], "lk")

static func _in_lane(s: Dictionary, q: Vector2, r: float) -> bool:
	for l in s.lk.get(Vector2i((q / RUTE).floor()), []):
		if Geometry2D.get_closest_point_to_segment(q, l[0], l[1]).distance_to(q) < l[2] + r: return true
	return false

static func _free(s: Dictionary, p: Vector3, r: float) -> bool:
	var q := Vector2(p.x, p.z)
	if p.y < 1.1 or _in_lane(s, q, r) or Terrain.slope(p.x, p.z).length() > s.get("bratt", 0.3): return false
	for k in 9:
		var e := q + (Vector2.from_angle(k * TAU / 8.0) * (r + 0.9) if k < 8 else Vector2.ZERO)
		if Terrain.on_trail(s.isl.d.id, e.x, e.y) or Terrain.height(e.x, e.y) < 0.9: return false
	for b in s.tk.get(Vector2i((q / RUTE).floor()), []):
		var d: Vector2 = (q - b[0]).abs() - b[1]
		if Vector2(maxf(d.x, 0.0), maxf(d.y, 0.0)).length() < r: return false
	return true

## Setter ut én ting hvis det er plass. Sant hvis den ble satt.
static func _place(s: Dictionary, kind: String, p: Vector3, yaw: float, solid: bool) -> bool:
	p.y = Terrain.height(p.x, p.z)
	var box: AABB = Models.box(kind)
	var hx: float = maxf(absf(box.position.x), absf(box.end.x))
	var hz: float = maxf(absf(box.position.z), absf(box.end.z))
	# Lange ting prøves som flere små sirkler etter hverandre, så de kan stå tett på en vei uten å stikke ut i den.
	var ax := Vector3(cos(yaw), 0, -sin(yaw)) if hx >= hz else Vector3(sin(yaw), 0, cos(yaw))
	var r := minf(hx, hz)
	var l := maxf(hx, hz) - r
	var k := ceili(l / maxf(r, 0.4))
	for i in range(-k, k + 1):
		var e := p + ax * (l * i / maxf(k, 1))
		e.y = Terrain.height(e.x, e.z)
		if absf(e.y - p.y) > s.get("hopp", 0.5) or not _free(s, e, r): return false
	var node: Node3D = s.isl.put(kind, p, yaw, s.isl.near, solid)
	if solid == false: _round(node, box, r)
	for i in range(-k, k + 1):
		var e := p + ax * (l * i / maxf(k, 1))
		_take(s, [Vector2(e.x, e.z), Vector2.ONE * r * 0.85])
		if i % 2 == 0: s.green.append([e, r])
	return true

## Småting får en rund form å gli langs, så ingen henger fast i et tønnebånd. Blomster får ingen.
static func _round(node: Node3D, box: AABB, r: float) -> void:
	if box.size.y < 0.5 or node.scene_file_path.get_file().get_basename() in Models.KORT: return
	var b := StaticBody3D.new()
	var c := CollisionShape3D.new()
	var f := CylinderShape3D.new()
	f.radius = r * 0.8
	f.height = maxf(box.end.y, 1.0)
	c.shape = f
	c.position.y = f.height * 0.5
	b.add_child(c)
	node.add_child(b)

static func _planks(s: Dictionary, h: Dictionary, o3: Vector3, n: int) -> void:
	var runs := [[h.center + o3 * 3.0, h.center + o3 * 40.0]]
	for i in mini(n, h.doors.size()): runs.append([h.center, h.doors[i].p])
	for r in runs:
		var v: Vector3 = (r[1] - r[0]) * Vector3(1, 0, 1)
		var d := v.normalized()
		for i in int(v.length() / 4.1):
			var p: Vector3 = r[0] + d * (2.6 + i * 4.1)
			p.y = Terrain.height(p.x, p.z)
			var a := Terrain.height(p.x - d.x * 2.0, p.z - d.z * 2.0)
			var b := Terrain.height(p.x + d.x * 2.0, p.z + d.z * 2.0)
			# Hull i rekka der gjørma har tatt plankene.
			if minf(a, b) < 1.0 or absf((a + b) * 0.5 - p.y) > 0.12 or s.rng.randf() < 0.18: continue
			if s.taken.any(func(e): return absf(p.x - e[0].x) < e[1].x + 0.6 and absf(p.z - e[0].y) < e[1].y + 0.6): continue
			var node: Node3D = s.isl.put("plankegang", p, 0.0, s.isl.near)
			node.rotation = Vector3(atan2(a - b, 4.0), atan2(d.x, d.z), 0)
			node.position += Vector3(-d.z, 0, d.x) * s.rng.randf_range(-0.2, 0.2)
			s.isl.tight.append([Vector2(p.x, p.z), 1.6])

## Lyktesnorer langs gangveiene, og en veiviser der de møtes.
static func _lights(s: Dictionary, h: Dictionary, t: Dictionary) -> void:
	for tries in 40:
		if _place(s, "veiviser", h.center + Vector3.FORWARD.rotated(Vector3.UP, s.rng.randf() * TAU) * s.rng.randf_range(4.8, 7.0), s.rng.randf() * TAU, true): break
	var want := int(t.get("lys", 0))
	for d in h.doors:
		if want <= 0: return
		var v: Vector3 = ((d.p - h.center) * Vector3(1, 0, 1)).normalized()
		for tries in 12:
			var p: Vector3 = h.center + v * s.rng.randf_range(8.0, 15.0) + Vector3(-v.z, 0, v.x) * (2.6 if tries % 2 else -2.6)
			if _place(s, "lyktesnor", p, atan2(-v.z, v.x), true):
				want -= 1
				break

## Gjerder i bruddstykker rundt tunet, med åpning der folk går.
static func _fence(s: Dictionary, h: Dictionary, rr: float, kind: String, want: int) -> void:
	var len: float = Models.box(kind).size.x * (0.8 if kind == "skigard" else 1.0)
	for tries in 60:
		if want <= 0: return
		var a: float = s.rng.randf() * TAU
		var r: float = rr * s.rng.randf_range(0.62, 1.15)
		var row := []
		for i in s.rng.randi_range(2, 4):
			var p: Vector3 = h.center + Vector3(cos(a), 0, sin(a)) * r
			var yaw: float = PI * 0.5 - a + s.rng.randf_range(-0.07, 0.07)
			# Naboen skal få stå inntil, så stykket merkes først etterpå.
			s.later = []
			if not _place(s, kind, p, yaw, true): break
			row.append_array(s.later)
			want -= 1
			a += len / r
		s.erase("later")
		for e in row: _take(s, e)

## Nullkaia: alt i vater, alt med samme mellomrom.
static func _exact(s: Dictionary, h: Dictionary, o3: Vector3, t: Dictionary) -> void:
	var yaw: float = h.yaw
	for z in [15.0, 21.0]:
		for x in [-9.2, 9.2]:
			for i in 3: _place(s, t.gjerde, Landmarks.at(h.center, o3, x + signf(x) * i * 6.0, z), yaw, true)
	for x in [-9.0, 9.0]: _place(s, t.store[0], Landmarks.at(h.center, o3, x, -9.0), yaw, true)

## Gress, kjeks og bregner i tykke tuster inntil alt som står på tunet.
static func _grow(s: Dictionary) -> void:
	var rng: RandomNumberGenerator = s.rng
	var isl: Island = s.isl
	var q := Settings.q()
	var kinds: Array = {"myr": ["reed", "grass_tuft", "kjeks"], "aske": ["grass_tuft", "heather"], "stein": ["heather", "grass_tuft", "bregne"], "furu": ["bregne", "grass_tuft", "heather"], "gress": ["grass_tuft", "kjeks", "heather"]}[isl.d.biome]
	if isl.d.id == "umaloya": kinds = ["flower_tuft", "grass_tuft", "flower_tuft"]
	var spots: Array = s.green.duplicate()
	for b in s.taken: if b[1].x > 2.2 and b[1].x < 9.0:
		for k in 7: 
			var v := Vector2.from_angle(k * TAU / 7.0)
			var e: Vector2 = b[0] + v * b[1]
			spots.append([Vector3(e.x, 0, e.y), 0.3])
	var lists := {}
	for e in spots:
		var kind: String = kinds[rng.randi() % kinds.size()]
		for i in rng.randi_range([0, 3, 5][q], [1, 7, 10][q]):
			var a := rng.randf() * TAU
			var p: Vector3 = e[0] + Vector3(cos(a), 0, sin(a)) * (e[1] + rng.randf() * rng.randf() * 1.6)
			p.y = Terrain.height(p.x, p.z)
			if p.y < 1.3 or _in_lane(s, Vector2(p.x, p.z), -0.5) or Terrain.on_trail(isl.d.id, p.x, p.z): continue
			var k: String = kind if rng.randf() < 0.75 else kinds[0]
			if not lists.has(k): lists[k] = [] as Array[Transform3D]
			var z := rng.randf_range(0.7, 1.7)
			lists[k].append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(z, z * rng.randf_range(0.8, 1.15), z)), p - Vector3(0, 0.1, 0)))
	for k in lists: isl._multi(k, lists[k], isl.near, Models.plant_live if isl.d.id == "umaloya" else Models.plant)

## Langs stiene innover øya: røyser med lyng, gjerder og en og annen veiviser.
static func paths(isl: Island, w: World) -> void:
	if isl.d.id == "nullholmen": return
	var b: Dictionary = Terrain.isl[isl.d.id]
	var s := {"isl": isl, "w": w, "rng": RandomNumberGenerator.new(), "taken": [], "lanes": [], "green": []}
	s.rng.seed = int(isl.d.seed) + 4200
	for u in w.uses:
		if u.foot and Vector2(u.pos.x - isl.d.x, u.pos.z - isl.d.z).length() < isl.d.radius * 1.2: s.lanes.append([u.pos, u.pos, 4.5])
	_routes(s)
	_vann(s, isl.d.id)
	for e in isl.blocked: s.taken.append([e[0], Vector2.ONE * e[1] * 0.8])
	for e in s.w.trunks:
		if Vector2(e[0].x - isl.d.x, e[0].y - isl.d.z).length() < isl.d.radius * 1.3: s.taken.append([e[0], Vector2.ONE * e[1] * 0.7])
	_index(s)
	var cells := []
	for j in b.n:
		for i in b.n:
			if b.trail[j * b.n + i] > 0.5: cells.append(Vector2(b.ox + i * Terrain.CELL, b.oz + j * Terrain.CELL))
	var want := int(cells.size() * [0.025, 0.1, 0.13][Settings.q()])
	var fence: String = {"umaloya": "stakitt", "villskjera": "platevegg"}.get(isl.d.id, "skigard")
	for tries in want * 9:
		if want <= 0 or cells.is_empty(): break
		var c: Vector2 = cells[s.rng.randi() % cells.size()]
		# Retningen på stien her.
		var dir := Vector2.ZERO
		for j in range(-3, 4):
			for i in range(-3, 4):
				var v := Vector2(i, j)
				if v.length() < 3.3 and Terrain.on_trail(isl.d.id, c.x + i * Terrain.CELL, c.y + j * Terrain.CELL): dir += v if v.dot(dir) >= 0.0 else -v
		if dir.length() < 1.0: continue
		dir = dir.normalized()
		var side := dir.orthogonal() * (4.6 if s.rng.randf() < 0.5 else -4.6)
		var kind: String = "tangrygg" if s.rng.randf() < 0.55 else (fence if s.rng.randf() < 0.85 else "veiviser")
		if _place(s, kind, Vector3(c.x + side.x, 0, c.y + side.y), atan2(-dir.y, dir.x) + s.rng.randf_range(-0.15, 0.15), true): want -= 1
	_grow(s)

