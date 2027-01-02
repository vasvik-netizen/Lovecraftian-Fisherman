class_name Traffic
extends Node3D
## De andre båtene: lokalruta D/S Magna, to skøyter, ei jekt og to sjarker. De følger leier som er regnet ut rundt øyene,
## viker for deg, svarer på hornet og kan preies. Alle finnes hele tida, men bare de nærmeste tegnes.
## Monstrene kan ta en av dem med take(i). Den er borte til neste dag.

const CELL := 32.0
const N := 100        # ruter hver vei
const KIND := {
	"ruteskip": {"speed": 5.2, "r": 3.4, "len": 12.0, "lamps": [[Vector3(0, 7.6, -5.65), "ffc05c", 2.6], [Vector3(1.5, 5.4, -0.9), "7fd08a", 1.1], [Vector3(-1.5, 5.4, -0.9), "e0503a", 1.1]], "smoke": [Vector3(0, 8.7, 2.7), 1.7]},
	"skoyte": {"speed": 4.0, "r": 2.3, "len": 6.2, "lamps": [[Vector3(0, 5.2, -2.45), "ffc05c", 2.0]], "smoke": [Vector3(-0.55, 3.9, 3.4), 0.5]},
	"jekt": {"speed": 3.4, "r": 2.5, "len": 6.8, "lamps": [[Vector3(0, 2.6, 6.4), "ffc05c", 1.5]]},
	"sjark": {"speed": 3.0, "r": 1.6, "len": 3.6, "lamps": [[Vector3(0, 3.3, -1.45), "ffc05c", 1.3]]},
}
var world: World
var boat: Boat
var walker: Walker
var boats := []           # {id, name, kind, n, pos, yaw, s, v, lit, gone, wait, ...}
var grid := AStarGrid2D.new()
var halo := MultiMesh.new()
var _halo_mat := ShaderMaterial.new()
var stakes := []          # [Vector3, farge] på sjømerkene
var _tick := 0.0
var _day := -1
var _hour := -1.0
var _hail_t := 0.0

func _ready() -> void:
	_grid()
	for d in Details.data().get("boats", []): _boat(d)
	_stakes()
	halo.transform_format = MultiMesh.TRANSFORM_3D
	halo.use_colors = true
	var q := QuadMesh.new()
	q.size = Vector2(1, 1)
	halo.mesh = q
	halo.instance_count = 64
	halo.visible_instance_count = 0
	_halo_mat.shader = load("res://shaders/lykt.gdshader")
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = halo
	mi.material_override = _halo_mat
	mi.custom_aabb = AABB(Vector3(-1700, -10, -1700), Vector3(3400, 60, 3400))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)

# --- Leier ---------------------------------------------------------------------------------
func _cell(p: Vector2) -> Vector2i:
	return Vector2i(clampi(roundi(p.x / CELL) + N / 2, 0, N - 1), clampi(roundi(p.y / CELL) + N / 2, 0, N - 1))

func _at(c: Vector2i) -> Vector2:
	return Vector2(c.x - N / 2, c.y - N / 2) * CELL

func _grid() -> void:
	grid.region = Rect2i(0, 0, N, N)
	grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	grid.update()
	var um := Data.one("islands", "umaloya")
	for j in N:
		for i in N:
			var p := _at(Vector2i(i, j))
			var d := 99.0
			for o in [Vector2.ZERO, Vector2(14, 0), Vector2(-14, 0), Vector2(0, 14), Vector2(0, -14)]: d = minf(d, -Terrain.quick(p.x + o.x, p.y + o.y))
			# Ingen seiler der Umåløya skulle ligget. De sier ikke hvorfor.
			if d < 4.0 or p.length() > 1500.0 or p.distance_to(Vector2(um.x, um.z)) < um.radius + 130.0: grid.set_point_solid(Vector2i(i, j))
			elif d < 10.0: grid.set_point_weight_scale(Vector2i(i, j), 2.5)
	for o in world.obstacles + world.poi_pos.values().filter(func(v): return v.y <= 0.5).map(func(v): return [Vector2(v.x, v.z), 18.0]):
		var c := _cell(o[0])
		for a in range(-2, 3):
			for b in range(-2, 3):
				var k := c + Vector2i(a, b)
				if grid.is_in_boundsv(k) and _at(k).distance_to(o[0]) < o[1] + 17.0: grid.set_point_solid(k)

func _free(c: Vector2i) -> Vector2i:
	for r in 6:
		var best := c
		var bd := 1e9
		for a in range(-r, r + 1):
			for b in range(-r, r + 1):
				var k := c + Vector2i(a, b)
				if grid.is_in_boundsv(k) and not grid.is_point_solid(k) and Vector2(a, b).length() < bd:
					bd = Vector2(a, b).length()
					best = k
		if bd < 1e9: return best
	return c

## Punkter i data er havner (legger seg på reden utenfor, aldri i innseilinga) eller [x, z].
func _stop(w: Variant) -> Vector2:
	if w is Array: return Vector2(w[0], w[1])
	var h: Dictionary = world.harbors[w]
	var o: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	var p: Vector3 = h.tip + o * 62.0 - Vector3(-o.z, 0, o.x) * 48.0
	return Vector2(p.x, p.z)

func _boat(d: Dictionary) -> void:
	var pts := []
	var stops := []       # [indeks i pts, sekunder, havn]
	var w: Array = d.route.filter(func(x): return x is Array or world.harbors.has(x))
	for i in w.size():
		var a := _free(_cell(_stop(w[i])))
		var b := _free(_cell(_stop(w[(i + 1) % w.size()])))
		stops.append([pts.size(), 45.0 if w[i] is String else 70.0, w[i] if w[i] is String else ""])
		var leg := grid.get_point_path(a, b)
		if leg.is_empty(): continue
		for k in leg.size() - 1: pts.append(_at(Vector2i(leg[k])))
	if pts.size() < 4: return
	# Stramt tau: hopp over punkter så lenge rett linje er fri. Så rundes svingene.
	var keep := [0]
	var need := stops.map(func(s): return s[0])
	var i := 0
	while i < pts.size() - 1:
		var j := i + 1
		while j + 1 < pts.size() and not need.has(j) and j - i < 26 and _clear(pts[i], pts[j + 1]): j += 1
		keep.append(j)
		i = j
	var line := PackedVector2Array()
	var marks := []
	for k in keep.size():
		var p: Vector2 = pts[keep[k]]
		var prev: Vector2 = pts[keep[(k - 1 + keep.size()) % keep.size()]]
		var nxt: Vector2 = pts[keep[(k + 1) % keep.size()]]
		var r := minf(26.0, minf(p.distance_to(prev), p.distance_to(nxt)) * 0.45)
		for s in stops:
			if s[0] == keep[k]: marks.append([line.size() + 2, s[1], s[2]])
		var a := p + (prev - p).normalized() * r
		var b := p + (nxt - p).normalized() * r
		for q in 5:
			var u := q / 4.0
			line.append(a.lerp(p, u).lerp(p.lerp(b, u), u))
	var at := PackedFloat32Array([0.0])
	for k in line.size(): at.append(at[-1] + line[k].distance_to(line[(k + 1) % line.size()]))
	var b := {"id": d.id, "name": d.name, "kind": d.kind, "d": d, "line": line, "at": at, "len": at[-1], "s": fposmod(float(d.get("from", 0.0)), 1.0) * at[-1], "v": 0.0, "wait": 0.0, "pos": Vector3.ZERO,
		"yaw": 0.0, "lit": false, "gone": false, "sink": -1.0, "stops": marks.map(func(m): return [at[mini(m[0], line.size() - 1)], m[1], m[2]]), "tilt": Vector2.ZERO, "obs": [Vector2(9999, 9999), KIND[d.kind].r], "said": -99.0, "horn": 0.0}
	b.use = {"pos": Vector3(99999, 0, 0), "r": 21.0, "foot": false, "label": func(): return "Prei «%s»" % b.name, "act": func(): _hail(b), "ok": func(): return true}
	world.uses.append(b.use)
	world.obstacles.append(b.obs)
	b.n = _make(d.kind, b)
	_place(b, 0.0)
	b.yaw = _dir(b)
	boats.append(b)

func _clear(a: Vector2, b: Vector2) -> bool:
	var n := ceili(a.distance_to(b) / 12.0)
	for i in n + 1:
		if grid.is_point_solid(_cell(a.lerp(b, i / float(n)))): return false
	return true

func _make(kind: String, b: Dictionary) -> Node3D:
	var n := Node3D.new()
	add_child(n)
	b.hull = Models.make(kind)
	n.add_child(b.hull)
	var mw := MeshInstance3D.new()
	mw.mesh = _wake_mesh(KIND[kind].len, KIND[kind].r)
	var wm := ShaderMaterial.new()
	wm.shader = load("res://shaders/wake.gdshader")
	wm.set_shader_parameter("noise", Models.noise)
	wm.set_shader_parameter("malt", Models.malt)
	mw.material_override = wm
	mw.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(mw)
	b.wake = mw
	if KIND[kind].has("smoke"):
		var before: int = world.marks.smokes.size()
		world.marks._smoke(Vector3.ZERO, KIND[kind].smoke[1], b.hull)
		b.hull.get_child(-1).position = KIND[kind].smoke[0]
		if world.marks.smokes.size() == before: push_warning("røyk mangler")
	n.visible = false
	return n

## Kjølvann som en stiv stripe. Den ligger flatt, for båten er alltid et stykke unna.
func _wake_mesh(l: float, r: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in 10:
		var age := i * 0.7
		for s in [-1.0, 1.0]:
			st.set_color(Color(1, 1, 1, 1.0 - i / 9.0))
			st.set_uv(Vector2(s, age))
			st.add_vertex(Vector3(s * (r * 0.55 + i * 0.42), 0.22, l * 0.7 + i * 3.0))
	return st.commit()

# --- Fart -----------------------------------------------------------------------------------
func _point(b: Dictionary, s: float) -> Vector2:
	s = fposmod(s, b.len)
	var k: int = clampi(b.at.bsearch(s, false) - 1, 0, b.line.size() - 1)
	var a: Vector2 = b.line[k]
	var c: Vector2 = b.line[(k + 1) % b.line.size()]
	return a.lerp(c, (s - b.at[k]) / maxf(0.01, b.at[k + 1] - b.at[k]))

func _dir(b: Dictionary) -> float:
	var v := _point(b, b.s + 4.0) - _point(b, b.s - 2.0)
	return atan2(-v.x, -v.y)

func _place(b: Dictionary, dt: float) -> void:
	var p := _point(b, b.s)
	b.pos = Vector3(p.x, 0, p.y)
	b.yaw = lerp_angle(b.yaw, _dir(b), 1.0 - exp(-dt * 0.9))

## Hvem er hjemme? Seil og småbåter går ikke ut i mørke og uvær.
func _out(b: Dictionary) -> bool:
	if b.gone: return false
	if b.d.get("day", false) and (world.sky.light_level < 0.4 or world.sky.weather == "storm"): return false
	return true

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or boat == null: return
	var cp := cam.global_position
	var now: float = Game.S.get("day", 1) * 24.0 + Game.S.get("hour", 8.0)
	if _hour >= 0.0 and now - _hour > 0.5:
		# Du har sovet eller lest lenge. Båtene har gått videre i mellomtida.
		for b in boats:
			if b.pos.distance_to(cp) > 300.0: b.s = fposmod(b.s + (now - _hour) * Game.HOUR_SECONDS * KIND[b.kind].speed * 0.7, b.len)
	_hour = now
	if int(Game.S.get("day", 1)) != _day:
		_day = int(Game.S.get("day", 1))
		var taken: Dictionary = Game.S.get("tatt", {})
		for b in boats:
			b.gone = int(taken.get(b.id, -9)) >= _day
			b.sink = -1.0
			b.hull.transform = Transform3D.IDENTITY
	_tick -= dt
	var pick := _tick <= 0.0
	if pick:
		_tick = 0.5
		_show(cp)
	var k := 0
	var dark: float = 1.0 - world.sky.light_level
	_halo_mat.set_shader_parameter("power", clampf(dark * 1.5, 0.0, 1.0) * (0.85 + 0.15 * sin(Ocean.time * 7.0) * sin(Ocean.time * 4.3)))
	halo.visible_instance_count = 0
	for b in boats:
		_sail(b, dt)
		if b.n.visible: _pose(b, dt, cp)
		b.lit = dark > 0.25 and _out(b) and b.sink < 0.0
		if b.lit and b.pos.distance_to(cp) < 1000.0:
			var tr: Transform3D = b.n.transform * b.hull.transform if b.n.visible else Transform3D(Basis(Vector3.UP, b.yaw), b.pos)
			for l in KIND[b.kind].lamps:
				if k < 64:
					_halo(k, tr * l[0], Color(l[1]), l[2])
					k += 1
	if dark > 0.25:
		for s in stakes:
			if k < 64 and s[0].distance_to(cp) < 420.0:
				_halo(k, s[0] + Vector3(0, Ocean.amp * 0.1, 0), s[1], 0.9)
				k += 1
	halo.visible_instance_count = k

func _halo(i: int, p: Vector3, c: Color, s: float) -> void:
	halo.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * s), p))
	halo.set_instance_color(i, c)

func _show(cp: Vector3) -> void:
	var q := Settings.q()
	var l := []
	for b in boats:
		var d: float = b.pos.distance_to(cp)
		if _out(b) and d < [420.0, 800.0, 1100.0][q]: l.append([d, b])
		else: b.n.visible = false
	l.sort_custom(func(x, y): return x[0] < y[0])
	for i in l.size():
		l[i][1].n.visible = i < [2, 4, 6][q]
		l[i][1].wake.visible = l[i][0] < 260.0

func _sail(b: Dictionary, dt: float) -> void:
	if not _out(b):
		b.obs[0] = Vector2(9999, 9999)
		b.use.pos.x = 99999.0
		return
	if b.sink >= 0.0: return
	var top: float = KIND[b.kind].speed * (0.6 if world.sky.weather == "storm" else 1.0)
	b.wait -= dt
	b.horn -= dt
	# Viker for båten din: slakker av når du ligger rett foran.
	var rel: Vector3 = boat.position - b.pos
	var f := Vector3(-sin(b.yaw), 0, -cos(b.yaw))
	var fore := rel.dot(f)
	var side := absf(rel.dot(Vector3(-f.z, 0, f.x)))
	var room: float = KIND[b.kind].len + 8.0
	if fore > -4.0 and fore < room + 26.0 and side < KIND[b.kind].r + 5.0:
		top *= clampf((fore - room) / 26.0, 0.0, 1.0)
		if fore < room + 8.0 and b.horn < 0.0 and b.v > 0.3:
			b.horn = 14.0
			_whistle(b)
	if b.wait > 0.0: top = 0.0
	b.v = move_toward(b.v, top, dt * 0.7)
	var old: float = b.s
	b.s = fposmod(b.s + b.v * dt, b.len)
	for s in b.stops:
		# Bremser inn mot stoppestedet og ligger der ei stund.
		if (old <= s[0] and b.s > s[0]) or (b.s < old and s[0] > old):
			b.wait = s[1]
			if b.kind == "ruteskip": _whistle(b)
	_place(b, dt)
	b.obs[0] = Vector2(b.pos.x, b.pos.z)
	b.use.pos = b.pos if b.v < 4.5 else Vector3(99999, 0, 0)

func _whistle(b: Dictionary) -> void:
	var d: float = b.pos.distance_to(boat.position if boat.active else walker.position)
	if d < 480.0 and Game.playing: Sfx.play("damp" if b.kind == "ruteskip" else "foghorn", (-3.0 if b.kind == "ruteskip" else -9.0) - d * 0.05, 1.0 if b.kind == "ruteskip" else 1.35)

func _pose(b: Dictionary, dt: float, cp: Vector3) -> void:
	var p: Vector3 = b.pos
	var l: float = KIND[b.kind].len * 0.8
	var f := Vector3(-sin(b.yaw), 0, -cos(b.yaw))
	var y := Ocean.height(p.x, p.z)
	var want := Vector2.ZERO
	if p.distance_to(cp) < 220.0:
		var r: Vector3 = Vector3(-f.z, 0, f.x) * KIND[b.kind].r
		want.x = atan2(Ocean.height(p.x + f.x * l, p.z + f.z * l) - Ocean.height(p.x - f.x * l, p.z - f.z * l), l * 2.0) * 0.8
		want.y = atan2(Ocean.height(p.x + r.x, p.z + r.z) - Ocean.height(p.x - r.x, p.z - r.z), r.length() * 2.0) * 0.45
	b.tilt = b.tilt.lerp(want, 1.0 - exp(-dt * 2.0))
	b.n.transform = Transform3D(Basis(Vector3.UP, b.yaw), Vector3(p.x, y * 0.8, p.z))
	if b.sink >= 0.0:
		b.sink += dt
		var k := smoothstep(0.0, 9.0, b.sink)
		b.hull.rotation = Vector3(0.7 * k, 0, 0.5 * k)
		b.hull.position.y = -16.0 * k * k
		if b.sink > 9.0:
			b.gone = true
			b.sink = -1.0
			b.n.visible = false
	else: b.hull.rotation = Vector3(b.tilt.x, 0, b.tilt.y)
	var wm: ShaderMaterial = b.wake.material_override
	wm.set_shader_parameter("light", (0.18 + 0.62 * world.sky.light_level) * clampf(b.v / 3.0, 0.0, 1.0))
	if b.v < 0.5: b.wake.visible = false

## Noe tar båten. Lyktene slokner først.
func take(i: int) -> void:
	if i < 0 or i >= boats.size() or boats[i].gone or boats[i].sink >= 0.0: return
	var b: Dictionary = boats[i]
	b.sink = 0.0
	b.obs[0] = Vector2(9999, 9999)
	b.use.pos.x = 99999.0
	var t: Dictionary = Game.S.get("tatt", {})
	t[b.id] = int(Game.S.get("day", 1))
	Game.S.tatt = t
	if not b.n.visible: b.gone = true

# --- Å snakke med dem --------------------------------------------------------------------------
func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("horn") and boat and boat.active and Game.playing and not get_tree().paused:
		for b in boats:
			if _out(b) and b.sink < 0.0 and b.pos.distance_to(boat.position) < 130.0 and b.horn < 0.0:
				b.horn = 12.0
				b.wait = maxf(b.wait, 22.0)
				var c: Dictionary = b
				get_tree().create_timer(1.7, false).timeout.connect(func(): _whistle(c))

func _hail(b: Dictionary) -> void:
	b.wait = maxf(b.wait, 16.0)
	Sfx.play("prat", -5.0, randf_range(0.9, 1.1))
	# Den siste replikken de sa, kommer ikke igjen med en gang.
	var l: Array = (b.d.lines + Details.data().get("sea_lines", [])).filter(func(x): return Game.check(x.get("if")) and x.text != b.get("last", ""))
	if randf() < 0.34 and not world.spots.best.is_empty():
		var s: Variant = _tip()
		if s != null: l = [{"text": s}]
	if l.is_empty(): return
	b.last = l[0].text if l.size() == 1 else l[randi() % l.size()].text
	Game.message.emit("%s: «%s»" % [b.d.get("who", b.name), b.last])

const VEI := ["nord", "nordøst", "øst", "sørøst", "sør", "sørvest", "vest", "nordvest"]

## Et ekte råd: en plass med mye fisk, og hvor den ligger.
func _tip() -> Variant:
	var best := {}
	var bv := 0.0
	for s in world.spots.spots:
		var d: float = s.p.distance_to(Vector2(boat.position.x, boat.position.z))
		if d < 90.0 or d > 520.0 or s.stock < 4: continue
		var v: float = s.stock - d * 0.004
		if v > bv:
			bv = v
			best = s
	if best.is_empty(): return null
	var o: Vector2 = best.p - Vector2(boat.position.x, boat.position.z)
	var k := posmod(roundi(rad_to_deg(atan2(o.x, -o.y)) / 45.0), 8)
	return "Det koker av fisk %s mot %s. Vi har fullt, så ta den du." % ["like ved," if o.length() < 200.0 else ("et stykke" if o.length() < 360.0 else "et godt stykke"), VEI[k]]

# --- Sjømerker -----------------------------------------------------------------------------------
## Staker på hver side av leia inn til havnene. De står godt utenfor der båten går.
func _stakes() -> void:
	var tr := []
	for h in world.harbors.values():
		if h.d.id == "umalhamna": continue
		var o: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
		var r := Vector3(-o.z, 0, o.x)
		for i in 3:
			for s in [-1.0, 1.0]:
				var p: Vector3 = h.tip + o * (34.0 + i * 38.0) + r * s * (24.0 + i * 3.0)
				var d := -Terrain.quick(p.x, p.z)
				if d < 1.5 or world.obstacles.any(func(q): return q[0].distance_to(Vector2(p.x, p.z)) < q[1] + 5.0): continue
				p.y = 0.0
				tr.append(Transform3D(Basis(Vector3.UP, i * 2.1 + s), p))
				world.obstacles.append([Vector2(p.x, p.z), 0.35])
				if i == 0: stakes.append([p + Vector3(0.05, 2.5, 0), Color("ffb45c")])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = Models.mesh("sjomerke")
	mm.instance_count = tr.size()
	for i in tr.size(): mm.set_instance_transform(i, tr[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = Models.body
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
