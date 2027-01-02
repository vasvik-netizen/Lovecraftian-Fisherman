class_name Wildlife
extends Node3D
## Dyrelivet: måker, kråker, skarv, ærfugl, sel, nise, vågehval, sau, høns, katter og hunden i Vardhamna.
## Hver art er én MultiMesh, altså ett tegnekall, og bare de nærmeste dyra regnes ut. Bevegelsen ligger i shaders/dyr.gdshader.

# modell, slag, beinhøyde, kroppsbredde, hode z og y, antall som vises på [Lav, Middels, Høy], rekkevidde i meter
const ART := {
	"maake": ["maake", 2, 0.0, 0.075, 0.0, 0.0, [9, 20, 30], 230.0],
	"kraake": ["kraake", 2, 0.0, 0.06, 0.0, 0.0, [4, 8, 12], 120.0],
	"skarv": ["skarv", 2, 0.0, 0.075, 0.0, 0.0, [4, 9, 14], 190.0],
	"aerfugl": ["aerfugl", 0, 0.0, 0.0, 0.0, 0.0, [6, 12, 18], 130.0],
	"sau": ["sau", 1, 0.36, 0.0, -0.42, 0.68, [5, 10, 16], 130.0],
	"hone": ["hone", 1, 0.11, 0.0, -0.08, 0.22, [3, 5, 6], 45.0],
	"katt": ["katt", 1, 0.17, 0.0, -0.17, 0.26, [1, 2, 2], 45.0],
	"hund": ["hund", 1, 0.30, 0.0, -0.28, 0.52, [1, 1, 1], 80.0],
	"sel": ["sel", 5, 0.0, 0.0, -0.52, 0.30, [4, 7, 10], 170.0],
	"nise": ["nise", 3, 0.0, 0.0, 0.0, 0.0, [3, 4, 5], 200.0],
	"hval": ["hval", 3, 0.0, 0.0, 0.0, 3.0, [1, 1, 1], 420.0],
}
const SAUER := {"vardholmen": 2, "skjelvoya": 1, "klokkaroya": 2, "umaloya": 1}

var world: World
var mms := {}        # art -> MultiMeshInstance3D
var pop := {}        # art -> alle dyr
var act := {}        # art -> de som vises nå
var boat: Boat
var walker: Walker
var hush := 0.0      # så lenge er alt stille
var pod := {}        # nisene som følger båten
var whale := {}
var _pod_wait := 40.0
var _whale_wait := 90.0
var _tick := 0.0
var _held := 0.0
var _odd := false
var _call := 4.0
var _spray := CPUParticles3D.new()
var _rng := RandomNumberGenerator.new()
var _perched := {}   # havner der sitteplassene er funnet
var _seen := {}
var dog := {}
var cam := Vector3.ZERO
var me := Vector3.ZERO

func _ready() -> void:
	_rng.seed = 1926
	for k in ART:
		var a: Array = ART[k]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true      # uten denne blir fargene svarte i GL ES
		mm.use_custom_data = true
		mm.mesh = Models.mesh(a[0])
		mm.instance_count = a[6][2]
		for i in mm.instance_count: mm.set_instance_color(i, Color.WHITE)
		mm.visible_instance_count = 0
		var mt := ShaderMaterial.new()
		mt.shader = load("res://shaders/dyr.gdshader")
		mt.set_shader_parameter("malt", Models.malt)
		for i in 5: mt.set_shader_parameter(["kind", "leg_h", "body_w", "head_z", "head_y"][i], a[i + 1])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mt
		mi.custom_aabb = AABB(Vector3(-1700, -30, -1700), Vector3(3400, 300, 3400))
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visible = false
		add_child(mi)
		mms[k] = mi
		pop[k] = []
		act[k] = []
	_spray.emitting = false
	_spray.one_shot = true
	_spray.amount = 18
	_spray.lifetime = 1.8
	_spray.explosiveness = 0.75
	_spray.direction = Vector3.UP
	_spray.spread = 9.0
	_spray.initial_velocity_min = 4.0
	_spray.initial_velocity_max = 7.5
	_spray.gravity = Vector3(0.6, -3.4, 0)
	_spray.scale_amount_min = 0.5
	_spray.scale_amount_max = 1.6
	var q := QuadMesh.new()
	q.size = Vector2(0.9, 0.9)
	var sm := StandardMaterial3D.new()
	sm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	sm.vertex_color_use_as_albedo = true
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 0.35))
	gr.set_color(1, Color(1, 1, 1, 0))
	g.gradient = gr
	g.width = 32
	g.height = 32
	sm.albedo_texture = g
	q.material = sm
	_spray.mesh = q
	var fade := Gradient.new()
	fade.set_color(0, Color(0.75, 0.82, 0.84, 0.8))
	fade.set_color(1, Color(0.75, 0.82, 0.84, 0.0))
	_spray.color_ramp = fade
	add_child(_spray)
	for id in world.islands: _island(id)
	_rocks()
	_rafts()
	for i in 6: _add("maake", Vector3.ZERO, {"st": "follow", "r": _rng.randf_range(3, 9), "h": _rng.randf_range(5, 12), "w": _rng.randf_range(0.5, 0.9)})

func _add(k: String, p: Vector3, more := {}) -> Dictionary:
	var a := {"k": k, "p": p, "home": p, "yaw": _rng.randf() * TAU, "ph": _rng.randf() * 9.0, "act": 0.0, "pose": 0.0, "who": _rng.randf(),
		"st": "idle", "wait": _rng.randf() * 6.0, "goal": null, "t": 0.0, "pitch": 0.0, "roll": 0.0, "s": _rng.randf_range(0.9, 1.1)}
	a.merge(more, true)
	pop[k].append(a)
	return a

# --- Hvem bor hvor -----------------------------------------------------------------------
## Nye øyer kan dukke opp midt i spillet, så dette kalles også fra World.reveal.
func _island(id: String) -> void:
	if _seen.has(id): return
	_seen[id] = true
	var d: Dictionary = Data.one("islands", id)
	for f in SAUER.get(id, 0):
		for t in 200:
			var c := Terrain.place(id, _rng.randf() * 360.0, _rng.randf_range(0.3, 0.72))
			if c.y < 3.0 or Terrain.slope(c.x, c.z).length() > 0.32 or _busy(c, 24.0): continue
			for i in 6:
				var p := c + Vector3(_rng.randf_range(-7, 7), 0, _rng.randf_range(-7, 7))
				p.y = Terrain.height(p.x, p.z)
				_add("sau", p, {"r": 9.0, "hub": c, "still": id == "umaloya"})
			break
	for h in world.harbors.values():
		if h.island != id: continue
		var o3: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
		var still: bool = id == "umaloya"
		if h.d.id != "nullkaia":     # på Nullkaia har de målt måkene bort
			for i in 10:
				_add("maake", h.center + Vector3(0, 14, 0), {"st": "fly", "hb": h.d.id, "c": h.center.lerp(h.tip, _rng.randf_range(0.2, 1.3)), "r": _rng.randf_range(7, 26), "h": _rng.randf_range(7, 19),
					"w": 0.0 if still else _rng.randf_range(0.16, 0.36) * (1 if i % 3 else -1), "a": _rng.randf() * TAU, "hang": still})
			if not still:
				for i in 4:
					var p := Landmarks.at(h.center, o3, _rng.randf_range(-24, 24), _rng.randf_range(-18, 16))
					_add("kraake", p, {"st": "ground", "hb": h.d.id, "shy": 5.5})
		if h.d.id in ["vardhamna", "klokkarhamna"]:
			var c := Landmarks.at(h.center, o3, 14.0 if h.d.id == "vardhamna" else -14.0, -9.0 if h.d.id == "vardhamna" else 4.0)
			for i in 3: _add("hone", c + Vector3(_rng.randf_range(-2, 2), 0, _rng.randf_range(-2, 2)), {"r": 4.0, "shy": 2.2, "hub": c})
		if h.d.id in ["vardhamna", "flatehamna", "klokkarhamna"]:
			var cat := _add("katt", Landmarks.at(h.center, o3, 5.5, 13.0), {"r": 7.0, "shy": 0.0, "hub": Landmarks.at(h.center, o3, 5.5, 13.0)})
			_pet(cat, "Klapp katten", "mjau", "Katten strekker seg. Den lukter fisk og ovnsvarme.")
		if h.d.id == "vardhamna":
			dog = _add("hund", h.deck - o3 * 10.0 + Vector3(-o3.z, 0, o3.x) * 0.9, {"r": 0.0, "shy": 0.0, "deck": h.deck.y, "hb": h.d.id})
			_pet(dog, "Klapp hunden", "bjeff", "Hunden legger hodet mot kneet ditt.")
	if id in ["hvalgrava", "sorskjeret", "klokkaroya"]:
		for i in 5:
			var p := Terrain.place(id, _rng.randf() * 360.0, _rng.randf_range(0.3, 0.8))
			if p.y > 1.5: _add("kraake", p, {"st": "ground", "shy": 9.0})

func _pet(a: Dictionary, label: String, snd: String, line: String) -> void:
	a.use = {"pos": a.p, "r": 1.7, "foot": true, "prio": -1, "label": func(): return label, "ok": func(): return a.st != "flee" and a.st != "vakt" and walker.position.distance_to(boat.position) > 25.0,   # ellers kommer hunden i veien for å gå om bord
		"act": func():
			Sfx.play(snd, -6.0)
			a.wait = 5.0
			a.goal = null
			var day := "%s_%d" % [a.k + str(int(a.home.x)), int(Game.S.day)]
			if Game.S.get("klapp", "") != day:
				Game.S.klapp = day
				Game.sanity(4.0)
			Game.message.emit(line)}
	world.uses.append(a.use)

func _busy(p: Vector3, r: float) -> bool:
	for h in world.harbors.values():
		if h.center.distance_to(p) < r + 24.0: return true
	for q in world.poi_pos.values():
		if Vector2(q.x - p.x, q.z - p.z).length() < r * 0.7: return true
	return false

## Skarv og sel på skjærene. Høyden finnes mot steinens egne trekanter, så ingen svever.
func _rocks() -> void:
	var tri := {}
	for k in world.rocks: tri[k] = Models.mesh(k).generate_triangle_mesh()
	for k in world.rocks:
		for i in world.rocks[k].size():
			var tr: Transform3D = world.rocks[k][i]
			var inv := tr.affine_inverse()
			var seals: bool = k == "skerry" and i % 3 == 0
			if not seals and i % 2: continue
			var n := 0
			for t in 26:
				if n >= (3 if seals else 4): break
				var p := tr.origin + Vector3(_rng.randf_range(-3.4, 3.4), 0, _rng.randf_range(-3.4, 3.4)) * tr.basis.get_scale().x
				var hit: Dictionary = tri[k].intersect_segment(inv * (p + Vector3(0, 40, 0)), inv * (p + Vector3(0, 0.15, 0)))
				if hit.is_empty(): continue
				var q: Vector3 = tr * hit.position
				var nrm: Vector3 = (tr.basis * hit.normal).normalized()
				if nrm.y < (0.86 if seals else 0.7) or (seals and q.y > 1.9): continue
				n += 1
				if seals: _add("sel", q - Vector3(0, 0.03, 0), {"st": "rock", "rock": tr.origin, "up": nrm})
				else: _add("skarv", q + Vector3(0, 0.23, 0), {"st": "sit", "sit": q + Vector3(0, 0.23, 0), "shy": 17.0})

## Ærfugl i flokk på grunt vann.
func _rafts() -> void:
	for t in 900:
		if pop.aerfugl.size() >= 54: break
		var i: Dictionary = Data.list("islands")[_rng.randi() % Data.list("islands").size()]
		var a := _rng.randf() * TAU
		var c := Vector3(i.x + cos(a) * i.radius * _rng.randf_range(1.05, 1.5), 0, i.z + sin(a) * i.radius * _rng.randf_range(1.05, 1.5))
		var d := -Terrain.quick(c.x, c.z)
		if d < 3.0 or d > 14.0 or i.id == "umaloya": continue
		if world.obstacles.any(func(o): return o[0].distance_to(Vector2(c.x, c.z)) < o[1] + 9.0): continue
		if pop.aerfugl.any(func(b): return b.home.distance_to(c) < 90.0): continue
		for k in 6: _add("aerfugl", c + Vector3(_rng.randf_range(-3, 3), 0, _rng.randf_range(-3, 3)), {"st": "swim", "hub": c, "off": Vector3(_rng.randf_range(-3, 3), 0, _rng.randf_range(-3, 3))})

## Tak og stolper måkene kan sitte på, funnet med stråler når du kommer nær havna første gang.
func _find_perches(id: String) -> void:
	_perched[id] = []
	var h: Dictionary = world.harbors[id]
	var sp := get_world_3d().direct_space_state
	for t in 90:
		var p: Vector3 = h.center + Vector3(_rng.randf_range(-30, 30), 0, _rng.randf_range(-30, 30)) if t % 3 else h.center.lerp(h.tip, _rng.randf_range(0.5, 1.05)) + Vector3(_rng.randf_range(-3, 3), 0, _rng.randf_range(-3, 3))
		var g := maxf(Terrain.height(p.x, p.z), 1.2)
		var hit := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(p.x, g + 26.0, p.z), Vector3(p.x, g + 1.7, p.z), 1))
		if hit and hit.normal.y > 0.55: _perched[id].append(hit.position)
		if _perched[id].size() >= 14: break

# --- Skremt ----------------------------------------------------------------------------------
## Alt innen radius letter, løper eller dykker, og det blir stille etterpå. Monstrene kaller denne før de viser seg.
func scare(p: Vector3, r: float) -> void:
	hush = maxf(hush, 14.0)
	for k in act:
		for a in act[k]:
			if Vector2(a.p.x - p.x, a.p.z - p.z).length() < r: _flee(a, p)

func _flee(a: Dictionary, from: Vector3) -> void:
	var v: Vector3 = (a.p - from) * Vector3(1, 0, 1)
	v = v.normalized() if v.length() > 0.1 else Vector3.RIGHT
	match a.k:
		"maake", "kraake", "skarv":
			if a.st in ["sit", "ground"]:
				a.st = "fly"
				a.t = _rng.randf_range(12.0, 26.0)
				a.c = a.p + v * 18.0
				a.r = _rng.randf_range(9, 20)
				a.h = maxf(6.0, a.p.y + _rng.randf_range(4, 9)) - 0.0
				a.w = _rng.randf_range(0.28, 0.42) * (1 if _rng.randf() < 0.5 else -1)
				a.a = atan2(a.p.z - a.c.z, a.p.x - a.c.x)
		"sel":
			if a.st == "rock":
				a.st = "slide"
				a.t = 0.0
				var o: Vector3 = (a.p - a.rock) * Vector3(1, 0, 1)
				a.goal = a.rock + (o.normalized() if o.length() > 0.2 else v) * 8.5
			elif a.st == "swim": a.st = "dive"
		"aerfugl": a.dive = 3.5 + _rng.randf() * 2.0
		_:
			a.goal = a.p + v * _rng.randf_range(4.0, 8.0)
			a.st = "flee"
			a.wait = 3.0

# --- Hvert bilde --------------------------------------------------------------------------------
func _process(dt: float) -> void:
	var c := get_viewport().get_camera_3d()
	if c == null or boat == null: return
	if Settings.q() == 0:
		# På Lav flyttes dyrene annethvert bilde.
		_held += dt
		_odd = not _odd
		if _odd: return
		dt = _held
		_held = 0.0
	cam = c.global_position
	me = boat.position if boat.active else (walker.position if walker.active else cam)
	hush -= dt
	if world.threats.danger > 0.35: hush = maxf(hush, 8.0)
	_tick -= dt
	if _tick <= 0.0:
		_tick = 0.5
		_choose()
		_events()
	var wet: float = world.sky._wet
	for k in act:
		var l: Array = act[k]
		if l.is_empty(): continue
		var mm: MultiMesh = mms[k].multimesh
		(mms[k].material_override as ShaderMaterial).set_shader_parameter("wet", wet * 0.6)
		for i in l.size():
			var a: Dictionary = l[i]
			match k:
				"maake", "kraake", "skarv": _bird(a, dt)
				"aerfugl": _duck(a, dt)
				"sel": _seal(a, dt)
				"nise": _porpoise(a, dt)
				"hval": _whale(a, dt)
				_: _ground(a, dt)
			var b := Basis.from_euler(Vector3(a.pitch, a.yaw, a.roll)).scaled_local(Vector3.ONE * a.s)
			mm.set_instance_transform(i, Transform3D(b, a.p))
			mm.set_instance_custom_data(i, Color(fposmod(a.ph, TAU), a.act, a.pose, a.who))
	_sound(dt)

## De nærmeste av hvert slag. Arter uten noen i nærheten tegnes ikke i det hele tatt.
func _choose() -> void:
	var q := Settings.q()
	var dark: bool = world.sky.light_level < 0.35
	for h in world.harbors.values():
		if not _perched.has(h.d.id) and h.center.distance_to(cam) < 130.0: _find_perches(h.d.id)
	var follow: Variant = _follow_point()
	for k in ART:
		var reach: float = ART[k][7] * [0.75, 1.0, 1.15][q]
		var l := []
		for a in pop[k]:
			if a.st == "follow":
				if follow == null or dark: continue
				if a.get("c", Vector3.INF).distance_to(follow) > 60.0: a.p = follow + Vector3(0, a.h, 0)
				a.c = follow
			elif dark and a.st == "fly" and a.t <= 0.0 and not a.get("hang", false): continue   # om natta sitter de
			elif dark and k == "hone": continue
			var dd := Vector2(a.p.x - cam.x, a.p.z - cam.z).length()
			if dd < reach: l.append([dd, a])
		l.sort_custom(func(x, y): return x[0] < y[0])
		l.resize(mini(l.size(), ART[k][6][q]))
		act[k] = l.map(func(x): return x[1])
		mms[k].multimesh.visible_instance_count = l.size()
		mms[k].visible = not l.is_empty()

## Måkene følger skøyta med fangst om bord, ellers den beste fiskeplassen i nærheten.
func _follow_point() -> Variant:
	var tr: Variant = world.get("traffic")
	if tr != null:
		for b in tr.boats:
			if b.kind == "skoyte" and not b.gone and b.pos.distance_to(cam) < 260.0: return b.pos + Vector3(0, 2, 0)
	var s: Dictionary = world.spots.best
	return null if s.is_empty() else Vector3(s.p.x, 0, s.p.y)

func _bird(a: Dictionary, dt: float) -> void:
	if a.st in ["fly", "follow"]:
		a.t -= dt
		var c: Vector3 = a.c
		a.a = a.get("a", 0.0) + a.w * dt * (1.6 if a.t > 0.0 else 1.0)
		var to := Vector3(c.x + cos(a.a) * a.r, c.y * (1.0 if a.st == "follow" else 0.0) + a.h + sin(Ocean.time * 0.7 + a.who * 9.0) * 1.2, c.z + sin(a.a) * a.r)
		var land: float = maxf(Terrain.height(a.p.x, a.p.z), 0.0)
		to.y = maxf(to.y, land + 3.0)
		var old: Vector3 = a.p
		a.p = a.p.lerp(to, 1.0 - exp(-dt * (1.4 if a.t > 0.0 else 2.2)))
		var v: Vector3 = (a.p - old) / maxf(dt, 0.001)
		if v.length() > 0.4:
			var yaw := atan2(-v.x, -v.z)
			a.roll = lerpf(a.roll, clampf(wrapf(yaw - a.yaw, -PI, PI) * 9.0, -0.8, 0.8), dt * 3.0)
			a.yaw = lerp_angle(a.yaw, yaw, 1.0 - exp(-dt * 5.0))
		# Slår med vingene i støt og seiler imellom. På Umåløya henger de bare der.
		var want := 1.0 if a.t > 0.0 or v.y > 0.6 else smoothstep(0.1, 0.5, sin(Ocean.time * 0.55 + a.who * 20.0))
		if a.get("hang", false): want = 0.0
		a.act = lerpf(a.act, want, dt * 3.0)
		a.ph += dt * (7.5 if a.k == "maake" else 10.0)
		a.pose = move_toward(a.pose, 0.0, dt * 4.0)
		a.pitch = lerpf(a.pitch, clampf(v.y * 0.05, -0.4, 0.4), dt * 3.0)
		if a.st == "fly" and a.t <= 0.0 and a.t + dt > 0.0:
			# Slår seg ned igjen, og ikke rett ved deg.
			var spot: Variant = _seat(a)
			if spot != null:
				a.st = "land"
				a.goal = spot
			else: a.t = 5.0
		elif a.k == "maake" and a.st == "fly" and not a.get("hang", false) and a.t < -9.0 and _rng.randf() < dt * 0.05:
			var seat: Variant = _seat(a)
			if seat != null:
				a.st = "land"
				a.goal = seat
	elif a.st == "land":
		var v: Vector3 = a.goal - a.p
		var step := dt * clampf(v.length() * 0.9, 1.6, 8.0)
		if v.length() < 0.12 or step >= v.length():
			a.p = a.goal
			a.st = "sit" if a.k != "kraake" or a.goal.y > Terrain.height(a.goal.x, a.goal.z) + 1.0 else "ground"
			a.sit = a.p
			a.t = 0.0
			a.wait = _rng.randf_range(12, 40)
			return
		a.p += v.normalized() * step
		if Vector2(v.x, v.z).length() > 0.3: a.yaw = lerp_angle(a.yaw, atan2(-v.x, -v.z), dt * 4.0)
		a.act = 1.0
		a.ph += dt * 11.0
		a.pose = 0.0
		a.pitch = lerpf(a.pitch, 0.35, dt * 2.0)
		a.roll = lerpf(a.roll, 0.0, dt * 4.0)
	else:
		a.pose = move_toward(a.pose, 1.0, dt * 3.0)
		a.act = 0.0
		a.pitch = lerpf(a.pitch, -0.05 if a.k != "skarv" else 0.55, dt * 4.0)
		a.roll = 0.0
		a.wait -= dt
		var dist: float = a.p.distance_to(me)
		if dist < a.get("shy", 6.0) and (not boat.active or boat.vel.length() > 0.6 or dist < 9.0):
			_flee(a, me)
			if a.k == "kraake" and hush <= 0.0: Sfx.play("kraa2", -12.0, _rng.randf_range(0.9, 1.1))
			return
		if a.k == "skarv" and a.wait < 0.0:
			# Tørker vingene, slik skarven gjør.
			a.pose = 0.35 + 0.1 * sin(Ocean.time + a.who * 7.0)
			if a.wait < -9.0: a.wait = _rng.randf_range(8, 30)
		elif a.k == "maake" and a.wait < 0.0 and world.sky.light_level > 0.4:
			a.st = "fly"
			a.t = 0.0
			a.a = atan2(a.p.z - a.c.z, a.p.x - a.c.x) if a.has("c") else 0.0
		elif a.k == "kraake" and a.st == "ground":
			if a.goal == null and a.wait < 0.0:
				a.goal = a.home + Vector3(_rng.randf_range(-4, 4), 0, _rng.randf_range(-4, 4))
				a.wait = _rng.randf_range(1.0, 5.0)
			if a.goal != null:
				var v2: Vector3 = (a.goal - a.p) * Vector3(1, 0, 1)
				if v2.length() < 0.15: a.goal = null
				else:
					a.yaw = lerp_angle(a.yaw, atan2(-v2.x, -v2.z), dt * 8.0)
					a.p += v2.normalized() * dt * 0.9
					a.p.y = Terrain.height(a.p.x, a.p.z) + 0.135 + absf(sin(Ocean.time * 9.0)) * 0.05
			a.pitch = 0.5 if a.goal == null and sin(Ocean.time * 2.2 + a.who * 30.0) > 0.55 else 0.0
		elif world.sky.light_level < 0.35: a.yaw = lerp_angle(a.yaw, 0.6, dt * 0.5)      # om natta ser alle samme vei, ut mot det djupeste

func _seat(a: Dictionary) -> Variant:
	if a.k == "skarv": return a.home if a.home.distance_to(me) > a.shy + 4.0 else null
	if a.k == "kraake":
		var g: Vector3 = a.home
		g.y = Terrain.height(g.x, g.z) + 0.135
		return g if g.distance_to(me) > a.shy + 4.0 else null
	var l: Array = _perched.get(a.get("hb", ""), [])
	if l.is_empty(): return null
	var p: Vector3 = l[_rng.randi() % l.size()]
	if p.distance_to(me) < 8.0 or pop.maake.any(func(b): return b.st in ["sit", "land"] and (b.goal if b.goal != null else b.p).distance_to(p) < 0.6): return null
	return p + Vector3(0, 0.155, 0)

func _duck(a: Dictionary, dt: float) -> void:
	a.dive = a.get("dive", 0.0) - dt
	var hub: Vector3 = a.hub + Vector3(sin(Ocean.time * 0.021 + a.hub.x), 0, cos(Ocean.time * 0.017 + a.hub.z)) * 9.0
	var to: Vector3 = hub + a.off
	var sp := 0.35
	var away: Vector3 = (a.p - me) * Vector3(1, 0, 1)
	if away.length() < 26.0:
		to = a.p + away.normalized() * 5.0
		sp = 1.7
		if away.length() < 11.0 and boat.active and boat.vel.length() > 2.0 and a.dive < -6.0:
			a.dive = 3.0 + a.who * 2.5
			Sfx.play("splash", -20.0, 1.7)
	var v : Vector3 = (to - a.p) * Vector3(1, 0, 1)
	if v.length() > 0.6 and Terrain.quick(a.p.x + v.normalized().x * 2.0, a.p.z + v.normalized().z * 2.0) < -1.2:
		a.p += v.normalized() * sp * dt
		a.yaw = lerp_angle(a.yaw, atan2(-v.x, -v.z), dt * 1.6)
	a.p.y = Ocean.height(a.p.x, a.p.z) + (0.0 if a.dive <= 0.0 else -1.2)
	a.roll = sin(Ocean.time * 1.7 + a.ph) * 0.07
	a.pitch = -0.6 if a.dive > 0.0 else sin(Ocean.time * 1.3 + a.ph) * 0.05

func _seal(a: Dictionary, dt: float) -> void:
	var d := Vector2(a.p.x - me.x, a.p.z - me.z).length()
	var to_me := atan2(a.p.x - me.x, a.p.z - me.z)
	match a.st:
		"rock":
			a.pose = lerpf(a.pose, -0.5 if d < 60.0 else 0.35 * sin(a.who * 9.0), dt * 1.2)
			a.pitch = sin(Ocean.time * 0.8 + a.ph) * 0.01
			if d < 27.0:
				_flee(a, me)
				if hush <= 0.0 and d < 60.0: Sfx.play("sel", -12.0, _rng.randf_range(0.9, 1.1))
		"slide":
			var v: Vector3 = (a.goal - a.p) * Vector3(1, 0, 1)
			a.t += dt
			a.yaw = lerp_angle(a.yaw, atan2(-v.x, -v.z), dt * 5.0)
			a.p += v.normalized() * dt * minf(4.5, 1.0 + a.t * 3.0)
			a.pose = sin(a.t * 14.0) * 0.3
			a.p.y = maxf(a.p.y - dt * (0.4 + a.t * 1.6), Ocean.height(a.p.x, a.p.z) - 0.6)
			if v.length() < 0.8:
				Sfx.play("splash", -11.0, 1.25)
				a.st = "dive"
				a.t = 0.0
		"dive":
			a.t += dt
			a.p.y -= dt * 1.2
			if a.t > 4.0 + a.who * 4.0:
				a.st = "swim"
				a.t = 0.0
				# Hodet kommer opp et stykke unna, og ser på deg.
				var an: float = to_me + PI + (a.who - 0.5) * 2.4
				var q := me + Vector3(sin(an), 0, cos(an)) * -_rng.randf_range(19.0, 30.0)
				if Terrain.quick(q.x, q.z) < -2.5 and d < 90.0: a.p = q
				a.p.y = -2.0
		"swim":
			a.t += dt
			a.pitch = lerpf(a.pitch, 1.15, dt * 3.0)
			a.pose = 0.9
			a.yaw = lerp_angle(a.yaw, to_me, dt * 1.5)
			a.p.y = lerpf(a.p.y, Ocean.height(a.p.x, a.p.z) - 0.62 + sin(Ocean.time * 1.1 + a.ph) * 0.05, dt * 1.8)
			# Når det er mørkt og forstanden svikter, holder de følge.
			var odd: bool = Game.is_night() and Game.S.get("sanity", 100.0) < 45.0
			if odd and d > 24.0 and d < 90.0:
				var w : Vector3 = (me - a.p) * Vector3(1, 0, 1)
				a.p += w.normalized() * dt * 3.2
				a.t = minf(a.t, 6.0)
			if d < 13.0 or a.t > 14.0:
				a.st = "dive"
				a.t = -4.0
				if d > 50.0 and not odd:
					a.st = "rock"
					a.p = a.home
					a.pitch = 0.0
	if a.st == "rock" and d > 170.0: a.p = a.home

func _ground(a: Dictionary, dt: float) -> void:
	var v: Vector3 = (a.p - me) * Vector3(1, 0, 1)
	var d := v.length()
	if a.get("still", false):
		# Sauene på Umåløya beiter ikke. De ser på deg.
		a.yaw = atan2(a.p.x - cam.x, a.p.z - cam.z)
		a.pose = 0.0
		return
	if a.k == "hund":
		_dog(a, dt, d)
		return
	a.wait -= dt
	var shy: float = a.get("shy", 4.5)
	if shy > 0.0 and d < shy and not boat.active and a.st != "flee":
		_flee(a, me)
		if hush <= 0.0 and _rng.randf() < 0.35: Sfx.play("hone" if a.k == "hone" else "sau%d" % _rng.randi_range(1, 2), -10.0, _rng.randf_range(0.9, 1.12))
	if a.goal == null and a.wait < 0.0:
		var hub: Vector3 = a.get("hub", a.home)
		a.goal = hub + Vector3(_rng.randf_range(-1, 1), 0, _rng.randf_range(-1, 1)) * a.r
		a.wait = _rng.randf_range(4, 14)
	var sp := 0.0
	if a.goal != null:
		var g: Vector3 = (a.goal - a.p) * Vector3(1, 0, 1)
		var run: bool = a.st == "flee"
		sp = {"sau": [0.55, 4.0], "hone": [0.5, 2.6], "katt": [0.8, 3.5]}[a.k][1 if run else 0]
		var n : Vector3 = a.p + g.normalized() * 0.6
		var h := Terrain.height(n.x, n.z)
		if g.length() < 0.3 or h < 1.3 or absf(h - a.p.y) > 0.6:
			a.goal = null
			a.st = "idle"
			sp = 0.0
		else:
			a.yaw = lerp_angle(a.yaw, atan2(-g.x, -g.z), 1.0 - exp(-dt * (7.0 if run else 2.5)))
			var f := Vector3(-sin(a.yaw), 0, -cos(a.yaw))
			a.p += f * sp * dt
			a.ph += sp * dt * (4.4 if a.k == "sau" else 13.0)
	a.p.y = lerpf(a.p.y, Terrain.height(a.p.x, a.p.z), 1.0 - exp(-dt * 14.0))
	var s := Terrain.slope(a.p.x, a.p.z)
	a.pitch = lerpf(a.pitch, clampf(s.dot(Vector2(-sin(a.yaw), -cos(a.yaw))), -0.6, 0.6), dt * 6.0)
	a.act = lerpf(a.act, clampf(sp / 1.0, 0.0, 1.0) * (0.6 + 0.4 * float(a.st == "flee")), dt * 8.0)
	# Beiter og hakker mellom slagene. Er det noe i nærheten, løfter alle hodet.
	var graze := 0.0
	if a.goal == null and a.k != "katt" and hush < 0.0 and d > shy * 2.2: graze = 1.15 if a.k == "sau" else 1.0 * float(sin(Ocean.time * 5.0 + a.who * 40.0) > 0.0)
	a.pose = lerpf(a.pose, graze, dt * (1.6 if a.k == "sau" else 14.0))

## Hunden i Vardhamna. Om dagen følger den deg rundt i havna. Om natta sitter den på kaia og passer på sjøen.
func _dog(a: Dictionary, dt: float, d: float) -> void:
	var h: Dictionary = world.harbors[a.hb]
	var guard: bool = Game.is_night() or hush > 0.0
	var to: Vector3 = a.home
	var near := 0.4
	if guard and a.st != "vakt" and a.p.distance_to(a.home) < 1.0:
		a.st = "vakt"
	if not guard and a.st == "vakt": a.st = "idle"
	a.wait -= dt
	if not guard and walker.active and d < 16.0 and me.distance_to(h.center) < 46.0:
		to = me
		near = 2.3
		if a.get("met", 0.0) < Ocean.time:
			Sfx.play("bjeff", -9.0)
		a.met = Ocean.time + 60.0
	var g: Vector3 = (to - a.p) * Vector3(1, 0, 1)
	var sp := 0.0
	if g.length() > near and a.wait < 0.0:
		sp = clampf((g.length() - near) * 1.6, 0.8, 5.0)
		a.yaw = lerp_angle(a.yaw, atan2(-g.x, -g.z), 1.0 - exp(-dt * 7.0))
		a.p += g.normalized() * sp * dt
		a.ph += sp * dt * 6.0
	elif a.st == "vakt":
		var o: Vector3 = h.tip - h.center
		a.yaw = lerp_angle(a.yaw, atan2(-o.x, -o.z), dt * 2.0)
		if walker.active and d < 9.0 and a.get("met", 0.0) < Ocean.time:
			a.met = Ocean.time + 45.0
			Sfx.play("knurr", -6.0)
			Game.message.emit("Hunden knurrer. Den ser ikke på deg, men ut på sjøen.")
	else: a.yaw = lerp_angle(a.yaw, atan2(a.p.x - me.x, a.p.z - me.z), dt * 3.0)
	# På kaia går den på dekket, ellers på bakken.
	var y := Terrain.height(a.p.x, a.p.z)
	var o3: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	var rel: Vector3 = a.p - h.tip
	if absf(rel.dot(Vector3(-o3.z, 0, o3.x))) < 1.7 and y < a.deck: y = a.deck
	a.p.y = lerpf(a.p.y, y, 1.0 - exp(-dt * 12.0))
	a.act = lerpf(a.act, clampf(sp / 2.0, 0.0, 1.0), dt * 8.0)
	a.pose = lerpf(a.pose, 0.0 if sp > 0.1 or a.st == "vakt" else 0.25 * sin(Ocean.time * 0.7), dt * 4.0)
	a.pitch = lerpf(a.pitch, 0.34 if a.st == "vakt" else 0.0, dt * 3.0)
	if a.st == "vakt": a.p.y -= 0.05

# --- Nise og hval ----------------------------------------------------------------------------------
func _events() -> void:
	if not Game.playing or not boat.active: return
	var deep := -Terrain.quick(me.x, me.z)
	var calm: bool = world.threats.danger < 0.2 and hush <= 0.0 and world.sky.weather != "storm"
	_pod_wait -= 0.5
	_whale_wait -= 0.5
	if pop.nise.is_empty() and _pod_wait < 0.0 and calm and deep > 16.0 and boat.vel.length() > 1.5: spawn_pod()
	if pop.hval.is_empty() and _whale_wait < 0.0 and calm and deep > 45.0 and not Game.is_night(): spawn_whale()

func spawn_pod() -> void:
	var side := 1.0 if _rng.randf() < 0.5 else -1.0
	# Fyret blinker fire ganger. Av og til er det fem i flokken også.
	var n := 5 if Game.S.get("sanity", 100.0) < 50.0 else 4
	pod = {"t": 0.0, "side": side, "life": 42.0}
	for i in n:
		_add("nise", boat.position - boat.global_basis.z * 30.0 + boat.global_basis.x * side * 60.0 + Vector3(0, -3, 0), {"i": i, "off": Vector3(_rng.randf_range(-3, 3), 0, i * 2.6 - 4.0), "u": _rng.randf(), "s": _rng.randf_range(1.15, 1.4)})
	_tick = 0.0

func _porpoise(a: Dictionary, dt: float) -> void:
	if a.i == 0: pod.t += dt
	var gone: bool = pod.t > pod.life or hush > 0.0
	var f := -boat.global_basis.z * Vector3(1, 0, 1)
	var r := boat.global_basis.x * Vector3(1, 0, 1)
	var lane: float = lerpf(26.0, 8.0, smoothstep(0.0, 10.0, pod.t)) + (pod.t - pod.life) * 6.0 * float(pod.t > pod.life)
	var to: Vector3 = boat.position + f * (7.0 + a.off.z) + r * pod.side * (lane + a.off.x)
	var v : Vector3 = (to - a.p) * Vector3(1, 0, 1)
	var sp := clampf(boat.vel.length() + v.length() * 0.22, 2.0, 11.0)
	if v.length() > 1.0:
		a.yaw = lerp_angle(a.yaw, atan2(-v.x, -v.z), dt * 1.5)
		a.p += Vector3(-sin(a.yaw), 0, -cos(a.yaw)) * sp * dt
	else: a.p += boat.vel * dt
	a.u += dt * 0.36
	var u := fposmod(a.u, 1.0)
	var sea := Ocean.height(a.p.x, a.p.z)
	if u < 0.34:
		var k := u / 0.34
		a.p.y = sea - 0.45 + sin(k * PI) * 0.95
		a.pitch = lerpf(0.55, -0.65, k)
		if not a.get("up", false) and k > 0.3:
			a.up = true
			if not gone: Sfx.play("blaast_liten", -13.0 - a.p.distance_to(me) * 0.3, _rng.randf_range(0.9, 1.15))
	else:
		a.p.y = sea - 2.4
		a.up = false
	if gone and u > 0.5 or Terrain.quick(a.p.x, a.p.z) > -4.0: a.dead = true
	a.act = 0.7
	a.ph += dt * 7.0
	if pop.nise.all(func(b): return b.get("dead", false)) or pod.t > pod.life + 8.0:
		pop.nise.clear()
		_pod_wait = _rng.randf_range(110.0, 260.0)
		_tick = 0.0
	elif a.get("dead", false): a.p.y = -30.0

func spawn_whale() -> void:
	var an := boat.rotation.y + _rng.randf_range(-0.7, 0.7)
	var p := boat.position + Vector3(-sin(an), 0, -cos(an)) * _rng.randf_range(65.0, 110.0)
	if Terrain.quick(p.x, p.z) > -30.0: return
	_add("hval", p + Vector3(0, -6, 0), {"yaw": an + PI * 0.5 * (1 if _rng.randf() < 0.5 else -1), "u": 0.0, "n": 0, "s": 1.0})
	_tick = 0.0

## Tre åndedrag, så dykker den med halen i været.
func _whale(a: Dictionary, dt: float) -> void:
	a.t += dt
	var sea := Ocean.height(a.p.x, a.p.z) * 0.6
	a.p += Vector3(-sin(a.yaw), 0, -cos(a.yaw)) * 2.2 * dt
	a.act = 0.5
	a.ph += dt * 1.6
	if a.n < 3:
		var k: float = a.t / 7.5
		a.p.y = sea - 2.6 + sin(clampf(k * 1.5, 0.0, 1.0) * PI) * 2.25
		a.pitch = cos(clampf(k * 1.5, 0.0, 1.0) * PI) * 0.14
		if a.t > 1.7 and not a.get("up", false):
			a.up = true
			_spray.global_position = a.p + Vector3(-sin(a.yaw), 0, -cos(a.yaw)) * 3.2 + Vector3(0, 0.8, 0)
			_spray.restart()
			_spray.emitting = true
			Sfx.play("blaast", clampf(-2.0 - a.p.distance_to(me) * 0.07, -24.0, 0.0), _rng.randf_range(0.92, 1.04))
			if a.n == 0 and a.p.distance_to(me) < 130.0 and not Game.S.flags.has("sett_hval"):
				Game.S.flags.sett_hval = true
				Game.message.emit("En vågehval. Den puster tungt og rolig.")
		if a.t > 7.5:
			a.t = 0.0
			a.n += 1
			a.up = false
	else:
		var k: float = clampf(a.t / 6.0, 0.0, 1.0)
		a.pitch = lerpf(0.1, -1.05, smoothstep(0.0, 0.6, k))
		a.p.y = sea - 2.2 + sin(clampf(k * 1.4, 0.0, 1.0) * PI) * 1.5 - 9.0 * smoothstep(0.62, 1.0, k)
		if k >= 1.0:
			pop.hval.clear()
			_whale_wait = _rng.randf_range(200.0, 420.0)
			_tick = 0.0
	if hush > 0.0 and a.n < 3:
		a.n = 3
		a.t = 0.0

# --- Lyder ----------------------------------------------------------------------------------------
func _sound(dt: float) -> void:
	_call -= dt
	if _call > 0.0: return
	_call = _rng.randf_range(3.5, 9.0)
	if hush > 0.0 or not Game.playing or world.sky.light_level < 0.3: return
	var k: String = ["maake", "kraake", "sau", "aerfugl", "hone", "maake"][_rng.randi() % 6]
	if act[k].is_empty(): return
	var a: Dictionary = act[k][_rng.randi() % act[k].size()]
	if a.get("hang", false) or a.get("still", false): return
	var far: float = a.p.distance_to(cam)
	var s: String = {"maake": "gull%d" % _rng.randi_range(1, 3), "kraake": "kraa%d" % _rng.randi_range(1, 2), "sau": "sau%d" % _rng.randi_range(1, 2)}.get(k, k)
	Sfx.play(s, -8.0 - far * 0.13, _rng.randf_range(0.92, 1.08))
