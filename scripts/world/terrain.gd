class_name Terrain
extends RefCounted
## Høydefeltet for hele verden. Brukes av tegning, båt, gange, ekkolodd og kart.

const WORLD := 3200.0
const MAP_N := 512
const CELL := 4.0

static var isl := {}          # id -> bygget øydata
static var mounds := []       # [x, z, radius, topphøyde]
static var map := PackedFloat32Array()
static var tex: ImageTexture
static var _n := FastNoiseLite.new()

static func prepare() -> void:
	isl.clear()
	mounds.clear()
	_n.seed = 1926
	_n.frequency = 0.0035
	_n.fractal_octaves = 3
	for p in Data.list("pois"):
		if p.has("x"):
			if p.type == "wreck": mounds.append([p.x, p.z, 26.0, -2.4])
			elif p.type == "lighthouse": mounds.append([p.x, p.z, 22.0, 2.0])

static func setup() -> void:
	prepare()
	if not _load_bake():
		bake_all()
	for i in Data.list("islands"):
		if Game.check(i.get("if")) and (i.id != "umaloya" or Game.S.get("flags", {}).has("umaloya_synlig")):
			_use(i)
	_make_tex()

const BAKE := "res://assets/baked/terreng.bin"
static var _baked := {}

## Nøkkelen endrer seg når øyer, havner, folk eller steder endres. Da regnes alt ut på nytt.
static func bake_key() -> int:
	var s := "4"
	for n in ["islands", "harbors", "decor"]: s += JSON.stringify(Data.list(n))
	for n in ["npcs", "pois"]:
		for o in Data.list(n): s += str([o.get("island"), o.get("angle"), o.get("dist"), o.get("x"), o.get("z"), o.get("type"), o.get("model")])
	return s.hash()

static func _load_bake() -> bool:
	for path in [BAKE, "user://terreng.bin"]:
		if not FileAccess.file_exists(path): continue
		var f := FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD)
		if f == null: continue
		var d: Variant = f.get_var()
		if d is Dictionary and d.get("key") == bake_key():
			_baked = d
			map = d.map
			return true
	return false

## Regner ut alle øyer og dybdekartet, og lagrer det til neste gang.
static func bake_all(path := "user://terreng.bin") -> void:
	_baked = {"key": bake_key(), "isl": {}}
	for i in Data.list("islands"):
		if i.id == "umaloya": continue
		build(i)
	bake_map(Rect2i(0, 0, MAP_N, MAP_N))
	_baked.map = map
	build(Data.one("islands", "umaloya"))
	for id in isl: _baked.isl[id] = {"h": isl[id].h, "trail": isl[id].trail}
	isl.clear()
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	var f := FileAccess.open_compressed(path, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD)
	if f: f.store_var(_baked)

static func _use(d: Dictionary) -> void:
	var b := _frame(d)
	b.h = _baked.isl[d.id].h
	b.trail = _baked.isl[d.id].trail
	isl[d.id] = b

## Øya som dukker opp senere i spillet.
static func reveal(d: Dictionary) -> void:
	_use(d)
	var r: float = d.radius * 1.9
	var a := Vector2i(int(((d.x - r) / WORLD + 0.5) * MAP_N), int(((d.z - r) / WORLD + 0.5) * MAP_N))
	var w := int(r * 2.0 / WORLD * MAP_N) + 1
	bake_map(Rect2i(a, Vector2i(w, w)).intersection(Rect2i(0, 0, MAP_N, MAP_N)))
	_make_tex()

static func sea_floor(x: float, z: float) -> float:
	var d := 36.0 + _n.get_noise_2d(x, z) * 26.0
	d += smoothstep(-300.0, -1000.0, z) * 46.0
	d += smoothstep(-1070.0, -1230.0, z) * 130.0
	d += 100.0 * exp(-((x + 1300.0) ** 2 + (z + 150.0) ** 2) / 26000.0)
	d += 100.0 * exp(-((x - 250.0) ** 2 + (z - 1380.0) ** 2) / 22000.0)
	d += smoothstep(1420.0, 1600.0, maxf(absf(x), absf(z))) * 60.0
	var h := -maxf(d, 10.0)
	for m in mounds:
		var q: float = ((x - m[0]) ** 2 + (z - m[1]) ** 2) / (m[2] * m[2])
		if q < 6.0: h = lerpf(h, m[3], exp(-q * 1.4))
	return h

static func dir(angle: float) -> Vector2:
	var a := deg_to_rad(angle)
	return Vector2(sin(a), -cos(a))

static func shore_scale(b: Dictionary, x: float, z: float) -> float:
	var v := Vector2(x, z).normalized() * 1.6
	return 1.0 + b.noise.get_noise_2d(v.x * 100.0, v.y * 100.0) * (0.22 + 0.3 * b.d.rough)

## Punkt på øya: kompassvinkel og andel av avstanden til strandlinja.
static func place(id: String, angle: float, dist: float) -> Vector3:
	var b: Dictionary = isl.get(id, {})
	if b.is_empty():
		var d := Data.one("islands", id)
		return Vector3(d.get("x", 0.0), 0.0, d.get("z", 0.0))
	var v := dir(angle)
	var r: float = b.d.radius * shore_scale(b, v.x, v.y) * dist
	var x: float = b.d.x + v.x * r
	var z: float = b.d.z + v.y * r
	return Vector3(x, height(x, z), z)

static func _frame(d: Dictionary) -> Dictionary:
	var n := FastNoiseLite.new()
	n.seed = int(d.seed)
	n.frequency = 0.011
	n.fractal_octaves = 3
	var size := ceili(d.radius * 1.75 / CELL) * 2 + 1
	return {"d": d, "noise": n, "n": size, "ox": d.x - (size - 1) * CELL * 0.5, "oz": d.z - (size - 1) * CELL * 0.5}

static func build(d: Dictionary) -> void:
	var rid := FastNoiseLite.new()
	rid.seed = int(d.seed) + 5
	rid.frequency = 0.02
	rid.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	rid.fractal_octaves = 3
	var b := _frame(d)
	var size: int = b.n
	# Flate plasser: havner, folk og funnsteder.
	var flats := []
	var ramps := []
	for h in Data.list("harbors"):
		if h.island == d.id:
			var r := minf(34.0, d.radius * 0.24)
			var yard := _flat(b, h.angle, 1.0 - r * 0.95 / d.radius, r, 2.3)
			flats.append(yard)
			# Noen havner har et hus oppe i bakken, med rett vei opp fra plassen.
			var hill: Dictionary = Landmarks.harbor(h.id).get("hill", {})
			if not hill.is_empty():
				var o := dir(h.angle)
				flats.append([yard[0] + o.x * hill.z, yard[1] + o.y * hill.z, hill.r, hill.h])
				ramps.append([Vector2(yard[0], yard[1]), o, hill])
	for src in [Data.list("npcs"), Data.list("pois"), Data.list("decor")]:
		for p in src:
			if p.get("island", "") != d.id or p.get("flat", 5.0) == 0: continue
			flats.append(_flat(b, p.angle, p.dist, p.get("flat", 9.0 if p.get("model") == "lighthouse" else 5.0), -1.0))
	var hs := PackedFloat32Array()
	hs.resize(size * size)
	for f in flats:
		if f[3] < 0.0: f[3] = maxf(0.9, _raw(b, rid, f[0], f[1]))
	for j in size:
		for i in size:
			var x: float = b.ox + i * CELL
			var z: float = b.oz + j * CELL
			var h := _raw(b, rid, x, z)
			if h > -1.5:
				var rr := _rr(b, x, z)
				for f in flats:
					var q := Vector2(x - f[0], z - f[1]).length()
					if q < f[2] * 2.0: h = lerpf(h, f[3], (1.0 - smoothstep(f[2], f[2] * 2.0, q)) * smoothstep(1.02, 0.94, rr))
			hs[j * size + i] = maxf(h, sea_floor(x, z))
	for r in ramps: _ramp(b, hs, r, false)
	_trails(b, hs)
	for r in ramps: _ramp(b, hs, r, true)
	b.h = hs
	isl[d.id] = b

## Rett, jevn bakke fra plassen i havna og opp til huset i høyden.
static func _ramp(b: Dictionary, hs: PackedFloat32Array, r: Array, mark: bool) -> void:
	var o: Vector2 = r[1]
	var z0: float = r[2].from
	var z1: float = r[2].z + r[2].r * 0.9
	for j in b.n:
		for i in b.n:
			var q := Vector2(b.ox + i * CELL, b.oz + j * CELL) - (r[0] as Vector2)
			var z := q.dot(o)
			var x := absf(q.dot(o.orthogonal()))
			if x > 20.0 or z > z0 + 4.0 or z < z1 - 4.0: continue
			var k: int = j * b.n + i
			var h := lerpf(2.3, r[2].h, clampf((z0 - z) / (z0 - z1), 0.0, 1.0))
			hs[k] = lerpf(hs[k], h, 1.0 - smoothstep(5.0, 20.0, x))
			if mark and x < 2.9: b.trail[k] = 1.0

## Tråkker stier fra havna (eller stranda) til alle folk og funn på øya, så alt kan nås til fots.
static func _trails(b: Dictionary, hs: PackedFloat32Array) -> void:
	var n: int = b.n
	var mask := PackedFloat32Array()
	mask.resize(n * n)
	b.trail = mask
	var cell := func(p: Array) -> Vector2i: return Vector2i(clampi(roundi((p[0] - b.ox) / CELL), 1, n - 2), clampi(roundi((p[1] - b.oz) / CELL), 1, n - 2))
	var goals := []
	for src in [Data.list("npcs"), Data.list("pois")]:
		for p in src:
			if p.get("island", "") == b.d.id and not p.get("sist", false): goals.append(_flat(b, p.angle, p.dist, 0.0, 0.0))
	# De som er merket «sist», får sti til slutt, så de ikke flytter stiene som finnes fra før.
	for p in Data.list("npcs"):
		if p.get("island", "") == b.d.id and p.get("sist", false): goals.append(_flat(b, p.angle, p.dist, 0.0, 0.0))
	if goals.is_empty(): return
	var start: Vector2i
	var found := false
	for h in Data.list("harbors"):
		if h.island == b.d.id:
			start = cell.call(_flat(b, h.angle, 1.0 - minf(34.0, b.d.radius * 0.24) * 0.95 / b.d.radius, 0.0, 0.0))
			found = true
	if not found:
		var q: Vector2 = Vector2(goals[0][0] - b.d.x, goals[0][1] - b.d.z)
		start = cell.call(_flat(b, rad_to_deg(atan2(q.x, -q.y)), 0.96, 0.0, 0.0))
	var g := AStarGrid2D.new()
	g.region = Rect2i(0, 0, n, n)
	g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	g.update()
	for j in range(1, n - 1):
		for i in range(1, n - 1):
			var k := j * n + i
			if hs[k] < 0.5: g.set_point_solid(Vector2i(i, j))
			else:
				var s := Vector2(hs[k + 1] - hs[k - 1], hs[k + n] - hs[k - n]).length() / (CELL * 2.0)
				g.set_point_weight_scale(Vector2i(i, j), 1.0 + s * s * 14.0)
	# Stien går rundt hus og landemerker, ikke gjennom dem.
	for f in footprints(b):
		var m: Vector2i = cell.call(f)
		var w := ceili(f[2] / CELL)
		for j in range(maxi(1, m.y - w), mini(n - 1, m.y + w + 1)):
			for i in range(maxi(1, m.x - w), mini(n - 1, m.x + w + 1)):
				if Vector2(b.ox + i * CELL - f[0], b.oz + j * CELL - f[1]).length() < f[2]: g.set_point_weight_scale(Vector2i(i, j), 40.0)
	for i in n:
		for e in [Vector2i(i, 0), Vector2i(i, n - 1), Vector2i(0, i), Vector2i(n - 1, i)]: g.set_point_solid(e)
	g.set_point_solid(start, false)
	for goal in goals:
		var to: Vector2i = cell.call(goal)
		g.set_point_solid(to, false)
		var path := g.get_id_path(start, to)
		if path.is_empty(): push_warning("Ingen sti på %s til %s" % [b.d.id, goal])
		var ys := []
		for c in path: ys.append(hs[c.y * n + c.x])
		for it in 12:
			for i in range(1, ys.size() - 1): ys[i] = (ys[i - 1] + ys[i] * 2.0 + ys[i + 1]) / 4.0
		for i in path.size():
			var c: Vector2i = path[i]
			for dj in range(-1, 2):
				for di in range(-1, 2):
					var k := (c.y + dj) * n + c.x + di
					if hs[k] < 0.3: continue
					hs[k] = lerpf(hs[k], ys[i], 0.85 if di == 0 and dj == 0 else 0.45)
			mask[c.y * n + c.x] = 1.0
			if g.get_point_weight_scale(c) < 40.0: g.set_point_weight_scale(c, 0.5)
	b.trail = mask

## Alt som står i veien på øya: [x, z, radius].
static func footprints(b: Dictionary) -> Array:
	var res := []
	for h in Data.list("harbors"):
		if h.island != b.d.id: continue
		var c := _flat(b, h.angle, 1.0 - minf(34.0, b.d.radius * 0.24) * 0.95 / b.d.radius, 0.0, 0.0)
		var o := dir(h.angle)
		var pl := Landmarks.harbor(h.id)
		for e in pl.get("buildings", []) + pl.get("extras", []):
			if not e.has("z") or not (e.has("front") or e.has("r")): continue
			var p := Landmarks.at(Vector3(c[0], 0, c[1]), Vector3(o.x, 0, o.y), e.x, e.z)
			res.append([p.x, p.z, e.get("r", 8.0)])
	for src in [Data.list("decor"), Data.list("pois")]:
		for e in src:
			if e.get("island", "") != b.d.id: continue
			if e.has("at"): res.append([b.d.x + e.at[0], b.d.z + e.at[1], e.get("r", 5.0)])
			else: res.append(_flat(b, e.angle, e.dist, e.get("r", 6.0), 0.0))
	return res

static func on_trail(id: String, x: float, z: float) -> bool:
	var b: Dictionary = isl[id]
	var i := roundi((x - b.ox) / CELL)
	var j := roundi((z - b.oz) / CELL)
	return i >= 0 and j >= 0 and i < b.n and j < b.n and b.trail[j * b.n + i] > 0.5

static func _flat(b: Dictionary, angle: float, dist: float, r: float, h: float) -> Array:
	var v := dir(angle)
	var q: float = b.d.radius * shore_scale(b, v.x, v.y) * dist
	return [b.d.x + v.x * q, b.d.z + v.y * q, r, h]

static func _rr(b: Dictionary, x: float, z: float) -> float:
	var v := Vector2(x - b.d.x, z - b.d.z)
	return v.length() / (b.d.radius * shore_scale(b, v.x, v.y))

static func _raw(b: Dictionary, rid: FastNoiseLite, x: float, z: float) -> float:
	var d: Dictionary = b.d
	var rr := _rr(b, x, z)
	if rr > 1.0:
		return -(rr - 1.0) * d.radius * 0.3 - smoothstep(1.0, 1.06, rr) * 0.6
	var t := 1.0 - rr
	var hills: float = b.noise.get_noise_2d(x, z) * 0.5 + 0.5
	var dome := pow(smoothstep(0.0, 0.95, t), 1.15)
	var h := minf(t * 16.0, 1.5)
	h += d.height * dome * (0.3 + 1.0 * hills)
	h += maxf(0.0, rid.get_noise_2d(x, z) + 0.25) * d.rough * minf(d.height * 0.4, 16.0) * smoothstep(0.03, 0.3, t)
	return h

static func height(x: float, z: float) -> float:
	for id in isl:
		var b: Dictionary = isl[id]
		var fx: float = (x - b.ox) / CELL
		var fz: float = (z - b.oz) / CELL
		var n: int = b.n
		if fx < 0.0 or fz < 0.0 or fx >= n - 1 or fz >= n - 1: continue
		var i := int(fx)
		var j := int(fz)
		var u := fx - i
		var w := fz - j
		var h: PackedFloat32Array = b.h
		var a := h[j * n + i]
		var c := h[j * n + i + 1]
		var e := h[(j + 1) * n + i]
		var g := h[(j + 1) * n + i + 1]
		# Samme trekantdeling som i nettet.
		if u + w <= 1.0: return a + (c - a) * u + (e - a) * w
		return g + (e - g) * (1.0 - u) + (c - g) * (1.0 - w)
	return sea_floor(x, z)

## Grov, rask dybde (samme kart som sjøen tegnes fra).
static func quick(x: float, z: float) -> float:
	var i := clampi(int((x / WORLD + 0.5) * MAP_N), 0, MAP_N - 1)
	var j := clampi(int((z / WORLD + 0.5) * MAP_N), 0, MAP_N - 1)
	return map[j * MAP_N + i]

static func slope(x: float, z: float) -> Vector2:
	return Vector2(height(x + 1.0, z) - height(x - 1.0, z), height(x, z + 1.0) - height(x, z - 1.0)) * 0.5

static func bake_map(r: Rect2i) -> void:
	map.resize(MAP_N * MAP_N)
	for j in range(r.position.y, r.end.y):
		for i in range(r.position.x, r.end.x):
			map[j * MAP_N + i] = height(((i + 0.5) / MAP_N - 0.5) * WORLD, ((j + 0.5) / MAP_N - 0.5) * WORLD)

static func _make_tex() -> void:
	var img := Image.create_from_data(MAP_N, MAP_N, false, Image.FORMAT_RF, map.to_byte_array())
	img.convert(Image.FORMAT_RH)
	if tex: tex.update(img)
	else: tex = ImageTexture.create_from_image(img)

# Lyng, gress, berg, strand. Mørke jordfarger etter design/stil.md; shaderen gjør dem enda mørkere.
const PAL := {
	"gress": [Color("7d4f38"), Color("75663a"), Color("5c5552"), Color("7a6650")],
	"furu": [Color("6b4a33"), Color("5a5a34"), Color("55504e"), Color("6e5f4c")],
	"stein": [Color("6d5148"), Color("6f6247"), Color("524d50"), Color("6a6058")],
	"myr": [Color("6a5a30"), Color("7a4c30"), Color("514c42"), Color("5e523c")],
	"aske": [Color("5f5654"), Color("74594c"), Color("48464b"), Color("6e6660")],
}

static func mesh(id: String, step: int) -> ArrayMesh:
	var b: Dictionary = isl[id]
	var n: int = b.n
	var h: PackedFloat32Array = b.h
	var pal: Array = Landmarks.island(id).get("pal", PAL[b.d.biome]).map(func(c): return Color(c).srgb_to_linear())
	var dirt := Color("6e6048").srgb_to_linear()
	var yards := []
	for hb in Data.list("harbors"):
		if hb.island == id:
			var r := minf(34.0, b.d.radius * 0.24)
			yards.append(_flat(b, hb.angle, 1.0 - r * 0.95 / b.d.radius, r, Landmarks.harbor(hb.id).get("yard_k", 1.0)))
			if Landmarks.harbor(hb.id).has("yard"): dirt = Color(Landmarks.harbor(hb.id).yard).srgb_to_linear()
	var m := (n - 1) / step + 1
	var idx := PackedInt32Array()
	idx.resize(m * m)
	idx.fill(-1)
	var vs := PackedVector3Array()
	var ns := PackedVector3Array()
	var cs := PackedColorArray()
	var ix := PackedInt32Array()
	for j in m:
		for i in m:
			var gi := i * step
			var gj := j * step
			var y := h[gj * n + gi]
			if y < -9.0: continue
			var x0 := h[gj * n + maxi(gi - 1, 0)]
			var x1 := h[gj * n + mini(gi + 1, n - 1)]
			var z0 := h[maxi(gj - 1, 0) * n + gi]
			var z1 := h[mini(gj + 1, n - 1) * n + gi]
			var nn := Vector3(x0 - x1, CELL * 2.0, z0 - z1).normalized()
			var wx: float = b.ox + gi * CELL
			var wz: float = b.oz + gj * CELL
			var k: float = b.noise.get_noise_2d(wx * 2.3 + 900.0, wz * 2.3) * 0.5 + 0.5
			var c: Color = pal[0].lerp(pal[1], smoothstep(0.35, 0.65, k))
			c = c.lerp(pal[2], smoothstep(0.88, 0.76, nn.y))
			c = c.lerp(pal[3], smoothstep(2.4, 1.2, y))
			# Tråkket jord midt på plassen i havna.
			for y2 in yards:
				var q = Vector2(wx - y2[0], wz - y2[1]).length() / y2[2]
				c = c.lerp(dirt, smoothstep(0.75, 0.3, q / y2[3] + (k - 0.5) * 0.5) * 0.85)
			if b.trail[gj * n + gi] > 0.5: c = c.lerp(dirt, 0.75)
			c.a = 0.0 if b.trail[gj * n + gi] > 0.5 else 1.0
			idx[j * m + i] = vs.size()
			vs.append(Vector3(wx, y, wz))
			ns.append(nn)
			cs.append(c)
	for j in m - 1:
		for i in m - 1:
			var a := idx[j * m + i]
			var c := idx[j * m + i + 1]
			var e := idx[(j + 1) * m + i]
			var g := idx[(j + 1) * m + i + 1]
			if a >= 0 and c >= 0 and e >= 0: ix.append_array([a, c, e])
			if g >= 0 and c >= 0 and e >= 0: ix.append_array([c, g, e])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_NORMAL] = ns
	arr[Mesh.ARRAY_COLOR] = cs
	arr[Mesh.ARRAY_INDEX] = ix
	var out := ArrayMesh.new()
	if ix.size() > 0: out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return out
