class_name Details
extends RefCounted
## Pynt ute: varder, steingjerder, klessnorer, vedstabler, utedoer og fortøyde båter. Data ligger i data/liv.json.
## Alt som står stille, slås sammen med resten av øya i Island.finish() og koster ingen tegnekall.

static var _d := {}

static func data() -> Dictionary:
	if _d.is_empty(): _d = Data.read_json("res://data/liv.json", {})
	return _d

static func dress(isl: Island, w: World) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(isl.d.seed) + 1926
	for h in w.harbors.values():
		if h.island == isl.d.id:
			_harbor(isl, w, h)
			Tun.build(isl, w, h)
	_cairns(isl, w, rng)
	_walls(isl, w, rng)
	Tun.paths(isl, w)
	Landskap.build(isl, w)

static func _harbor(isl: Island, w: World, h: Dictionary) -> void:
	var o3: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	var side := Vector3(-o3.z, 0, o3.x)
	for e in data().get("havnepynt", {}).get(h.d.id, []):
		var p := Landmarks.at(h.center, o3, e[1], e[2])
		if p.y < 0.9 or Terrain.on_trail(isl.d.id, p.x, p.z): continue
		isl.put(e[0], p, h.yaw + deg_to_rad(e[3]), isl.near, e[0] != "klessnor")
	for e in data().get("fortoyd", {}).get(h.d.id, []):
		# [modell, meter inn fra enden av kaia, meter ut til siden, vending]
		if Settings.q() == 0 and e[0] != "rowboat": continue
		var p: Vector3 = h.tip - o3 * float(e[1]) + side * float(e[2])
		if Terrain.height(p.x, p.z) > (-0.5 if e[0] == "rowboat" else -1.1): continue
		p.y = 0.0
		var n := Models.make(e[0])
		w._float(n, p)
		w.floaters[-1].lang = 1.4 if e[0] == "rowboat" else 2.6    # lange skrog rir roligere
		w.floaters[-1].krenk = 0.8 if e[0] == "rowboat" else 0.5
		n.rotation.y = h.yaw + deg_to_rad(e[3])
		for mi: MeshInstance3D in Models.meshes(n): mi.visibility_range_end = [110.0, 200.0, 300.0][Settings.q()]
		w.obstacles.append([Vector2(p.x, p.z), 1.2 if e[0] == "rowboat" else 1.9])

## Ledig plass for noe med radius r: ikke på sti, hus, tre eller funnsted.
static func _free(isl: Island, w: World, p: Vector3, r: float) -> bool:
	var q := Vector2(p.x, p.z)
	if p.y < 1.6: return false
	for k in 10:
		var a := k * TAU / 10.0
		for f in [0.5, 1.0]:
			if Terrain.on_trail(isl.d.id, p.x + cos(a) * r * f, p.z + sin(a) * r * f): return false
	if isl.blocked.any(func(b): return b[0].distance_to(q) < b[1] + r): return false
	return not w.trunks.any(func(t): return t[0].distance_to(q) < t[1] + r)

## Varder på toppene, der folk har brukt å se etter båter.
static func _cairns(isl: Island, w: World, rng: RandomNumberGenerator) -> void:
	if isl.d.id in ["nullholmen", "umaloya", "passergrunnen"]: return
	var c := []
	for i in 160:
		var p := Terrain.place(isl.d.id, rng.randf() * 360.0, rng.randf_range(0.08, 0.85))
		c.append(p)
	c.sort_custom(func(a, b): return a.y > b.y)
	var set_out := []
	for p in c:
		if set_out.size() >= 4: break
		if set_out.any(func(q): return q.distance_to(p) < isl.d.radius * 0.35) or not _free(isl, w, p, 2.4): continue
		set_out.append(p)
		isl.put("varde", p - Vector3(0, 0.1, 0), rng.randf() * TAU, isl.near, true, rng.randf_range(0.8, 1.15))

## Rester av steingjerder i bakkene der sauene går.
static func _walls(isl: Island, w: World, rng: RandomNumberGenerator) -> void:
	var want: int = data().get("steingjerder", {}).get(isl.d.id, 0)
	for t in 120:
		if want <= 0: return
		var p := Terrain.place(isl.d.id, rng.randf() * 360.0, rng.randf_range(0.35, 0.75))
		var a := rng.randf() * TAU
		var turn := rng.randf_range(-0.18, 0.18)
		var run := []
		for i in rng.randi_range(4, 7):
			p.y = Terrain.height(p.x, p.z)
			if not _free(isl, w, p, 2.5) or Terrain.slope(p.x, p.z).length() > 0.42: break
			run.append([p, a])
			a += turn
			p += Vector3(cos(a), 0, -sin(a)) * 4.05
		if run.size() < 3: continue
		want -= 1
		for r in run:
			var dir := Vector3(cos(r[1]), 0, -sin(r[1]))
			var up := Terrain.height(r[0].x + dir.x * 2.0, r[0].z + dir.z * 2.0) - Terrain.height(r[0].x - dir.x * 2.0, r[0].z - dir.z * 2.0)
			var n := isl.put("steingard", r[0], r[1], isl.near, false, 1.0)
			n.rotation = Vector3(0, r[1], atan2(up, 4.0))
			for k in [-1.4, 0.0, 1.4]: w.trunks.append([Vector2(r[0].x + dir.x * k, r[0].z + dir.z * k), 0.45])
