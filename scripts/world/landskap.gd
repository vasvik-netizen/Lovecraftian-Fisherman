class_name Landskap
extends RefCounted
## Landskapet mellom havna og funnstedene: bekker og tjern, bruer, porter, knauser, ruiner og vrak langs stien,
## skogholt og kratt i klynger, og noen få ting det går an å se på. Listene ligger i data/langs.json.
## Formen på bakken lages i Terrain. Alt fast slås sammen med øya i Island.finish().

static var _data := {}

static func data() -> Dictionary:
	if _data.is_empty(): _data = JSON.parse_string(FileAccess.get_file_as_string("res://data/langs.json"))
	return _data

## Midten av hver celle på stien.
static func trail(id: String) -> Array:
	var b: Dictionary = Terrain.isl[id]
	var out := []
	for k in b.n * b.n:
		if b.trail[k] > 0.5: out.append(Vector2(b.ox + (k % b.n) * Terrain.CELL, b.oz + (k / b.n) * Terrain.CELL))
	return out

## Retningen på stien i et punkt.
static func dir(id: String, c: Vector2) -> Vector2:
	var out := Vector2.ZERO
	for j in range(-3, 4):
		for i in range(-3, 4):
			var v := Vector2(i, j)
			if v.length() < 3.3 and Terrain.on_trail(id, c.x + i * Terrain.CELL, c.y + j * Terrain.CELL): out += v if v.dot(out) >= 0.0 else -v
	return out.normalized()

static func build(isl: Island, w: World) -> void:
	var id: String = isl.d.id
	_water(isl)
	_bridges(isl)
	var l: Dictionary = data().get(id, {})
	if l.is_empty(): return
	var q := Settings.q()
	var s := {"isl": isl, "w": w, "rng": RandomNumberGenerator.new(), "taken": [], "lanes": [], "green": [], "bratt": 0.5, "hopp": 0.9}
	var rng: RandomNumberGenerator = s.rng
	rng.seed = int(isl.d.seed) + 5300
	var yards := []
	for h in w.harbors.values():
		if h.island == id: yards.append([Vector2(h.center.x, h.center.z), minf(34.0, isl.d.radius * 0.24)])
	for u in w.uses:
		if u.foot and Vector2(u.pos.x - isl.d.x, u.pos.z - isl.d.z).length() < isl.d.radius * 1.2: s.lanes.append([u.pos, u.pos, 4.0])
	Tun._routes(s)
	Tun._vann(s, id)
	for e in isl.blocked: s.taken.append([e[0], Vector2.ONE * e[1] * 0.8])
	for e in w.trunks:
		if Vector2(e[0].x - isl.d.x, e[0].y - isl.d.z).length() < isl.d.radius * 1.3: s.taken.append([e[0], Vector2.ONE * e[1] * 0.7])
	for n in isl.statics:
		if n.get_parent() == isl.near: s.taken.append([Vector2(n.position.x, n.position.z), Vector2.ONE * 1.1])
	Tun._index(s)
	var cells := trail(id).filter(func(c): return yards.all(func(y): return y[0].distance_to(c) > y[1] * 0.95))
	if cells.is_empty(): return
	# Funnene først, godt spredt. De er like på alle kvaliteter.
	var spots := []
	for i in l.funn.size():
		var f: Dictionary = l.funn[i]
		var gap := 34.0
		for tries in 260:
			if tries % 40 == 39: gap *= 0.7
			var c: Vector2 = cells[rng.randi() % cells.size()]
			if spots.any(func(e): return e.distance_to(c) < gap): continue
			var p := _beside(s, f.model, c, rng.randf_range(1.0, 5.0), l.get("rett", false))
			if p == Vector3.INF: continue
			spots.append(c)
			var box := Models.box(f.model)
			w.uses.append({"pos": p, "r": 3.0 + maxf(box.size.x, box.size.z) * 0.5, "foot": true, "ute": true, "label": func(): return "Se på: " + f.navn,
				"act": func(): w.act_poi.emit({"id": "ute_%s_%d" % [id, i], "name": f.navn, "text": f.tekst}), "ok": func(): return true})
			break
	var funn := spots.size()
	if l.has("rad"): _rows(s, l.rad[0], int(l.rad[1]), l.get("rett", false))
	_gates(s, cells, int(l.port))
	# Så knauser, stokker og vrak med jevne mellomrom, så det alltid er noe på vei inn i bildet.
	var want := int(cells.size() * [0.05, 0.10, 0.14][q] * l.get("mengde", 1.0))
	var k := rng.randi()
	var k1 := k
	for tries in want * 14:
		if want <= 0: break
		var c: Vector2 = cells[rng.randi() % cells.size()]
		var kind: String = l.store[k % l.store.size()]
		var stone := kind.begins_with("knaus")
		if spots.any(func(e): return e.distance_to(c) < (9.0 if stone else 17.0)): continue
		_loose(s, kind)
		if _beside(s, kind, c, rng.randf_range(0.6, 16.0), l.get("rett", false)) == Vector3.INF: continue
		spots.append(c)
		k += 1
		want -= 1
	# Også utenfor stien, for mange går rett fram mot det de ser.
	var wild := int(isl.d.radius * isl.d.radius * [0.0004, 0.0011, 0.0017][q])
	for tries in wild * 8:
		if wild <= 0: break
		var p := Terrain.place(id, rng.randf() * 360.0, sqrt(rng.randf()) * 0.93)
		var c := Vector2(p.x, p.z)
		if yards.any(func(y): return y[0].distance_to(c) < y[1]) or spots.any(func(e): return e.distance_to(c) < 12.0): continue
		var kind: String = l.store[k % l.store.size()]
		_loose(s, kind)
		if not Tun._place(s, kind, p, snappedf(rng.randf() * TAU, PI * 0.5) if l.get("rett", false) else rng.randf() * TAU, true): continue
		_lean(s, kind)
		spots.append(c)
		k += 1
		wild -= 1
	_planks(s, cells, l.get("planker", 0.0))
	_groves(s, cells, l)
	if not l.get("rett", false): Tun._grow(s)

## Setter modellen ved siden av stien, med framsida mot den. Gir INF hvis det ikke er plass.
static func _beside(s: Dictionary, kind: String, c: Vector2, extra: float, exact: bool) -> Vector3:
	var rng: RandomNumberGenerator = s.rng
	var d := dir(s.isl.d.id, c)
	if d == Vector2.ZERO: return Vector3.INF
	var out := d.orthogonal() * (1.0 if rng.randf() < 0.5 else -1.0)
	var box := Models.box(kind)
	var off := 3.0 + minf(box.size.x, box.size.z) * 0.5 + (2.0 if exact else extra)
	for side in [1.0, -1.0]:
		var o: Vector2 = out * side
		var p := Vector3(c.x + o.x * off, 0, c.y + o.y * off)
		var yaw := atan2(o.x, o.y) + (0.0 if exact else rng.randf_range(-0.4, 0.4))
		if exact: yaw = snappedf(yaw, PI * 0.5)
		if Tun._place(s, kind, p, yaw, true):
			_lean(s, kind)
			p.y = Terrain.height(p.x, p.z)
			return p
	return Vector3.INF

## Ting som ligger der de har falt, følger bakken. Knauser går djupt ned. De tåler brattere bakke enn det folk har bygd.
const LIGGER := ["stokk", "trerot", "skipsplate", "vrakgods", "mastevrak", "kjelevrak", "virvler", "baatrib", "scrap_pile", "tin_stack", "kjetting", "ribbein", "spant"]
static func _loose(s: Dictionary, kind: String) -> void:
	var stone := kind.begins_with("knaus")
	s.bratt = 1.0 if stone else (0.75 if kind in LIGGER else 0.5)
	s.hopp = 2.6 if stone or kind in LIGGER else 0.9

static func _lean(s: Dictionary, kind: String) -> void:
	if kind not in LIGGER: return
	var n: Node3D = s.isl.statics[-1]
	var g := Terrain.slope(n.position.x, n.position.z)
	var up := Vector3(-g.x, 1.0, -g.y).normalized()
	n.basis = Basis(Quaternion(Vector3.UP, up)) * n.basis

## Par på hver side av stien: hvalbein på Hvalgrava, skipsspant på Villskjera, staver på Nullholmen.
static func _rows(s: Dictionary, kind: String, every: int, exact: bool) -> void:
	var id: String = s.isl.d.id
	var used := []
	var runs: Array = Tun._ruter.get(id, []).duplicate()
	if runs.is_empty():      # øyer uten havn har ingen ferdige ruter
		for c in trail(id):
			var d := dir(id, c)
			runs.append([Vector3(c.x - d.x * 2.0, 0, c.y - d.y * 2.0), Vector3(c.x + d.x * 2.0, 0, c.y + d.y * 2.0)])
	for l in runs:
		var a := Vector2(l[0].x, l[0].z)
		var v := Vector2(l[1].x, l[1].z) - a
		var n := roundi(v.length() / 4.0)
		for i in n:
			var c := a + v * (i + 0.5) / n
			if not Terrain.on_trail(id, c.x, c.y) or used.any(func(e): return e.distance_to(c) < every * 4.0): continue
			var o := v.normalized().orthogonal()
			var satt := false
			for side in [-1.0, 1.0]:
				var e: Vector2 = c + o * side * 3.1
				var y := Terrain.height(e.x, e.y)
				if y < 1.3 or Tun._in_lane(s, e, 0.45) or Terrain.vann(id, e.x, e.y) or absf(y - Terrain.height(c.x, c.y)) > 1.6: continue
				if s.tk.get(Vector2i((e / Tun.RUTE).floor()), []).any(func(t): return absf(e.x - t[0].x) < t[1].x + 0.3 and absf(e.y - t[0].y) < t[1].y + 0.3): continue
				var z: float = 1.0 if exact else s.rng.randf_range(0.8, 1.15)
				var node: Node3D = s.isl.put(kind, Vector3(e.x, y, e.y), atan2(o.x * side, o.y * side) + (0.0 if exact else s.rng.randf_range(-0.2, 0.2)), s.isl.near, false, z)
				Tun._round(node, AABB(Vector3.ZERO, Vector3(0.4, 2, 0.4)), 0.35)
				Tun._take(s, [e, Vector2.ONE * 0.5])
				satt = true
			if satt: used.append(c)

## Porter over stien.
static func _gates(s: Dictionary, cells: Array, want: int) -> void:
	var id: String = s.isl.d.id
	for tries in 160:
		if want <= 0: return
		var c: Vector2 = cells[s.rng.randi() % cells.size()]
		var d := dir(id, c)
		var o := d.orthogonal()
		var y := Terrain.height(c.x, c.y)
		var ok := d != Vector2.ZERO and Terrain.slope(c.x, c.y).length() < 0.3
		for x in [-5.0, -4.0, -3.0, -2.1, 2.1, 3.0, 4.0, 5.0]:
			var e: Vector2 = c + o * x
			if Tun._in_lane(s, e, 0.6) or absf(x) > 2.5 and Terrain.on_trail(id, e.x, e.y) or absf(Terrain.height(e.x, e.y) - y) > 0.55 or Terrain.vann(id, e.x, e.y): ok = false
			for t in s.tk.get(Vector2i((e / Tun.RUTE).floor()), []):
				if absf(e.x - t[0].x) < t[1].x + 0.4 and absf(e.y - t[0].y) < t[1].y + 0.4: ok = false
		if not ok: continue
		s.isl.put("grind", Vector3(c.x, y, c.y), atan2(d.x, d.y), s.isl.near)
		# Bare stolpene stopper noen. Grinda står åpen, og gjerdet går det an å klyve over.
		for x in [-2.1, 2.1]: s.w.trunks.append([c + o * x, 0.15])
		for x in [-5.0, -3.5, -2.1, 2.1, 3.5, 5.0]:
			Tun._take(s, [c + o * x, Vector2.ONE * 0.8])
			s.green.append([Vector3(c.x + o.x * x, 0, c.y + o.y * x), 0.3])
		want -= 1

## Planker over de våte delene av stien.
static func _planks(s: Dictionary, cells: Array, part: float) -> void:
	if part <= 0.0: return
	var b: Dictionary = Terrain.isl[s.isl.d.id]
	for c in cells:
		if b.noise.get_noise_2d(c.x * 2.2, c.y * 2.2) < 0.25 - part: continue
		var d := dir(s.isl.d.id, c)
		if d == Vector2.ZERO: continue
		var y := Terrain.height(c.x, c.y)
		var a := Terrain.height(c.x - d.x * 2.0, c.y - d.y * 2.0)
		var e := Terrain.height(c.x + d.x * 2.0, c.y + d.y * 2.0)
		if absf((a + e) * 0.5 - y) > 0.15: continue
		var n: Node3D = s.isl.put("plankegang", Vector3(c.x, y, c.y), 0.0, s.isl.near)
		n.rotation = Vector3(atan2(a - e, 4.0), atan2(d.x, d.y), 0)

## Skogholt og kratt i klynger, tettest rett utenfor stien. Høyt gress i kanten.
static func _groves(s: Dictionary, cells: Array, l: Dictionary) -> void:
	var isl: Island = s.isl
	var id: String = isl.d.id
	var rng: RandomNumberGenerator = s.rng
	var q := Settings.q()
	var lists := {}
	var dens: float = float(l.tetthet) * [0.16, 0.42, 0.6][q]
	for i in int(cells.size() * dens + isl.d.radius * isl.d.radius * 0.0012 * dens):
		var c: Vector2 = cells[rng.randi() % cells.size()] + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(5.0, 20.0)
		if i % 3 == 0:
			var w := Terrain.place(id, rng.randf() * 360.0, sqrt(rng.randf()) * 0.9)
			c = Vector2(w.x, w.z)
		var wood: bool = not l.tre.is_empty() and rng.randf() < 0.45
		var pool: Array = l.tre if wood else l.kratt
		if pool.is_empty(): continue
		var kind: String = pool[rng.randi() % (pool.size() if q > 0 else mini(pool.size(), 2 if wood else 1))]
		var stem := wood
		for j in rng.randi_range(3, 7) if wood else rng.randi_range(4, 10):
			var e := c + Vector2.from_angle(rng.randf() * TAU) * sqrt(rng.randf()) * (6.0 if wood else 3.6)
			_plant(s, lists, kind, e, rng.randf_range(0.7, 1.35), 1.4 if stem else 0.9, stem)
	if l.gress != "":
		for c in cells:
			for i in [1, 3, 5][q]:
				if rng.randf() > float(l.tetthet) * 0.7: continue
				var e: Vector2 = c + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(2.4, 5.5)
				_plant(s, lists, l.gress, e, rng.randf_range(0.6, 1.2), 0.2, false)
	for k in lists: isl._multi(k, lists[k], isl.mid if k.begins_with("pine") or k == "birch_leaf" else isl.near, Models.plant_live if id == "umaloya" else Models.plant)

static func _plant(s: Dictionary, lists: Dictionary, kind: String, e: Vector2, z: float, r: float, stem: bool) -> void:
	var id: String = s.isl.d.id
	var y := Terrain.height(e.x, e.y)
	if y < 1.5 or Tun._in_lane(s, e, r * 0.6) or Terrain.vann(id, e.x, e.y) or Terrain.slope(e.x, e.y).length() > 0.85: return
	if r > 0.5:
		for k in 6:
			var o := e + Vector2.from_angle(k * TAU / 6.0) * r * 1.3
			if Terrain.on_trail(id, o.x, o.y): return
	elif Terrain.on_trail(id, e.x, e.y): return
	for t in s.tk.get(Vector2i((e / Tun.RUTE).floor()), []):
		if absf(e.x - t[0].x) < t[1].x + r * 0.4 and absf(e.y - t[0].y) < t[1].y + r * 0.4: return
	if not lists.has(kind): lists[kind] = [] as Array[Transform3D]
	if stem:
		s.w.trunks.append([e, 0.3 * z])
		Tun._take(s, [e, Vector2.ONE * 0.5])
	lists[kind].append(Transform3D(Basis(Vector3.UP, s.rng.randf() * TAU).scaled(Vector3(z, z * s.rng.randf_range(0.85, 1.2), z)), Vector3(e.x, y - 0.12, e.y)))

static func _bridges(isl: Island) -> void:
	for k in Terrain.isl[isl.d.id].vann.klopper:
		var n := isl.put("klopp", Vector3(k[0], k[1], k[2]), k[3], isl.near)
		if k[4] > 4.5: n.scale.z = 1.35
		# Dekket er en glatt bue. Stolpene stopper ingen.
		var pts := PackedVector3Array()
		for i in 9:
			var z := -3.8 + 0.95 * i
			for x in [-0.95, 0.95]:
				pts.append(Vector3(x, 0.35 - 0.6 * pow(absf(z) / 3.75, 2.0), z))
				pts.append(Vector3(x, -0.7, z))
		var body := StaticBody3D.new()
		var shape := CollisionShape3D.new()
		var hull := ConvexPolygonShape3D.new()
		hull.points = pts
		shape.shape = hull
		body.add_child(shape)
		n.add_child(body)

## Bekkene og tjernene er ett nett per øy.
static func _water(isl: Island) -> void:
	var v: Dictionary = Terrain.isl[isl.d.id].vann
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_normal(Vector3.UP)
	var n := 0
	for q in v.dammer:
		st.set_color(Color(0, 0, 0))
		for i in 16:
			for k in [-1, i, i + 1]:
				var o: Vector3 = Vector3.ZERO if k < 0 else Vector3(cos(k * TAU / 16.0), 0, sin(k * TAU / 16.0)) * (q[3] - 0.8)
				st.set_uv(Vector2(o.x, o.z))
				st.add_vertex(Vector3(q[0], q[1], q[2]) + o)
		n += 1
	for b in v.bekker:
		var p: Array = b.duplicate()
		for it in 2:
			var r := p.duplicate()
			for i in range(1, p.size() - 1): r[i] = Vector3((p[i - 1].x + p[i].x * 2.0 + p[i + 1].x) / 4.0, p[i].y, (p[i - 1].z + p[i].z * 2.0 + p[i + 1].z) / 4.0)
			p = r
		var len := 0.0
		var last := []
		for i in p.size():
			var d: Vector3 = (p[mini(i + 1, p.size() - 1)] - p[maxi(i - 1, 0)]) * Vector3(1, 0, 1)
			var side := d.normalized().cross(Vector3.UP) * lerpf(1.5, 2.5, float(i) / p.size())
			if i: len += p[i].distance_to(p[i - 1])
			var fall: float = clampf((p[maxi(i - 1, 0)].y - p[mini(i + 1, p.size() - 1)].y) / 3.0, 0.0, 1.0)
			var now := [p[i] - side, p[i] + side, len, fall]
			if not last.is_empty():
				for e in [[last, 0], [now, 0], [last, 1], [last, 1], [now, 0], [now, 1]]:
					st.set_color(Color(1, e[0][3], 0))
					st.set_uv(Vector2(-1.0 if e[1] == 0 else 1.0, e[0][2]))
					st.add_vertex(e[0][e[1]])
			last = now
		n += 1
	if n == 0: return
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/vann.gdshader")
	m.set_shader_parameter("malt", Models.malt)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	isl.near.add_child(mi)
