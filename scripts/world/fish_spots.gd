class_name FishSpots
extends Node3D
## Fiskeplasser: ringer i vannet, hoppende fisk og måker over de beste.

const N := 80
## Høyst så mange plasser per sone, ellers tar sokkelen nesten alle.
const QUOTA := {"fjaere": 11, "kyst": 19, "myr": 6, "sokkel": 24, "djup": 12, "avgrunn": 10}
var world: World
var spots := []
var gulls := []
var jumper: Node3D
var jump := {"t": 0.0, "wait": 3.0, "pos": Vector3.ZERO, "dir": 0.0}
var mm := MultiMesh.new()
var mat := ShaderMaterial.new()
var _day := -1

func _ready() -> void:
	mat.shader = load("res://shaders/ring.gdshader")
	mat.set_shader_parameter("noise", Models.noise)
	var pm := PlaneMesh.new()
	pm.size = Vector2(15, 15)
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = pm
	mm.instance_count = N
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.custom_aabb = AABB(Vector3(-1700, -10, -1700), Vector3(3400, 20, 3400))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	jumper = Models.fish(Data.list("fish")[0])
	jumper.scale = Vector3.ONE * 0.9
	jumper.visible = false
	add_child(jumper)
	for i in 9:
		var g := Models.make("gull")
		add_child(g)
		gulls.append({"n": g, "a": randf() * TAU, "r": randf_range(3, 9), "h": randf_range(6, 13), "s": randf_range(0.5, 0.9)})
	respawn()

func respawn() -> void:
	var rng := RandomNumberGenerator.new()
	_day = int(Game.S.get("day", 1))
	rng.seed = _day * 101 + int(Game.S.get("seed", 1))
	spots.clear()
	var home: Array = world.harbors.values()
	var guard := 0
	var used := {}
	var isles: Array = Terrain.isl.values()
	while spots.size() < N and guard < 6000:
		guard += 1
		var p: Vector2
		if spots.size() < 8 and home.size() > 0:
			# Noen plasser alltid i nærheten av den første havna.
			var h: Dictionary = world.harbors.get(Data.game.get("start_harbor", ""), home[0])
			p = Vector2(h.tip.x, h.tip.z) + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(35, 190)
		elif guard % 2 == 0 and used.get("fjaere", 0) + used.get("kyst", 0) + used.get("myr", 0) < 36:
			# Tett på land, for grunna er små og ville nesten aldri blitt truffet.
			var i: Dictionary = isles[rng.randi() % isles.size()].d
			if used.get("myr", 0) < 6 and guard % 8 == 0: i = Data.one("islands", "taravaeret")
			p = Vector2(i.x, i.z) + Vector2.from_angle(rng.randf() * TAU) * i.radius * rng.randf_range(0.85, 1.6)
		else: p = Vector2(rng.randf_range(-1450, 1450), rng.randf_range(-1450, 1450))
		var d := -Terrain.quick(p.x, p.y)
		if d < 3.0: continue
		var ok := true
		for s in spots:
			if s.p.distance_to(p) < 40.0: ok = false
		for o in world.obstacles:
			if o[0].distance_to(p) < o[1] + 12.0: ok = false
		var z := zone(p.x, p.y)
		if not ok or used.get(z, 0) >= QUOTA[z]: continue
		used[z] = used.get(z, 0) + 1
		spots.append({"p": p, "zone": z, "stock": rng.randi_range(3, 6)})

static func zone(x: float, z: float) -> String:
	var d := -Terrain.quick(x, z)
	for id in Terrain.isl:
		var i: Dictionary = Terrain.isl[id].d
		if i.biome == "myr" and d < 14.0 and Vector2(x - i.x, z - i.z).length() < i.radius * 1.6: return "myr"
	if d < 8.0: return "fjaere"
	if d < 25.0: return "kyst"
	if d < 60.0: return "sokkel"
	if d < 120.0: return "djup"
	return "avgrunn"

func near(pos: Vector3, r := 14.0) -> Dictionary:
	for s in spots:
		if s.stock > 0 and s.p.distance_to(Vector2(pos.x, pos.z)) < r: return s
	return {}

func roll(z: String, rod := -1.0) -> Dictionary:
	if rod < 0.0:
		rod = Game.up("rod")
		var hunted := _hunted(z, rod)
		if not hunted.is_empty(): return hunted
	var pool := []
	var sum := 0.0
	for f in Data.list("fish"):
		if f.get("aberration_of") != null or not f.zone.has(z) or not Game.check(f.get("if")): continue
		if f.time != "alle" and (f.time == "natt") != Game.is_night(): continue
		if f.strength > rod + 2.0: continue
		# Grovt snøre skremmer småfisken, så bedre utstyr gir bedre fangst.
		var w: float = f.rarity * (0.25 if f.strength > rod else 1.0) * clampf(1.0 - (rod - f.strength - 2.0) * 0.16, 0.2, 1.0)
		pool.append([f, w])
		sum += w
	if pool.is_empty(): return Data.one("fish", "torsk")
	var r := randf() * sum
	var pick: Dictionary = pool[0][0]
	for p in pool:
		r -= p[1]
		if r <= 0.0:
			pick = p[0]
			break
	var bad = world.threats.powers.lure + 0.03 + (0.12 if Game.is_night() else 0.0) + (100.0 - Game.S.sanity) * 0.002
	if randf() < bad:
		var alt := Data.list("fish").filter(func(f): return f.get("aberration_of") == pick.id and Game.check(f.get("if")))
		if alt.size() > 0: pick = alt.pick_random()
	return pick

## Fisk et oppdrag ber om, biter før eller siden når plass, tid og snøre stemmer.
## Sjansen øker for hvert kast uten hell. Storfisk lar vente lenger på seg.
func _hunted(z: String, rod: float) -> Dictionary:
	var pool := []
	for id in Game.quest_fish():
		var f := Data.one("fish", id)
		var b: Dictionary = f if f.get("aberration_of") == null else Data.one("fish", f.aberration_of)
		if not b.zone.has(z) or (b.time != "alle" and (b.time == "natt") != Game.is_night()): continue
		if maxf(f.strength, b.strength) <= rod + 2.0: pool.append(f)
	if pool.is_empty(): return {}
	var f: Dictionary = pool.pick_random()
	var step := 0.04 if f.rarity < 0.15 else 0.08
	Game.S.pity = int(Game.S.get("pity", 0)) + 1
	if randf() > step * (1.0 + Game.S.pity): return {}
	Game.S.pity = 0
	return f

func _process(dt: float) -> void:
	if Game.playing and int(Game.S.day) != _day: respawn()
	var t := Ocean.time
	mat.set_shader_parameter("t", t)
	mat.set_shader_parameter("light", 0.25 + 0.75 * world.sky.light_level)
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var cp := Vector2(cam.global_position.x, cam.global_position.z)
	var best: Dictionary = {}
	var bd := 1e9
	for i in N:
		var tr := Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO), Vector3(0, -50, 0))
		if i < spots.size() and spots[i].stock > 0:
			var s: Dictionary = spots[i]
			var q := cp.distance_to(s.p)
			if q < 420.0:
				tr = Transform3D(Basis.IDENTITY, Vector3(s.p.x, Ocean.height(s.p.x, s.p.y) + 0.35, s.p.y))
				if q < bd:
					bd = q
					best = s
		mm.set_instance_transform(i, tr)
	var show_gulls: bool = not best.is_empty() and world.sky.light_level > 0.4
	for g in gulls:
		g.n.visible = show_gulls
		if not show_gulls: continue
		g.a += dt * g.s
		var c := Vector3(best.p.x, 0, best.p.y) + Vector3(cos(g.a) * g.r, g.h + sin(t + g.a) * 1.5, sin(g.a) * g.r)
		g.n.position = g.n.position.lerp(c, 1.0 if g.n.position.distance_to(c) > 200.0 else 0.03)
		g.n.rotation = Vector3(0, -g.a + PI, 0.35)
		var fl := sin(t * 7.0 + g.r * 5.0) * 0.5
		var wl: Node3D = g.n.find_child("WingL", true, false)
		var wr: Node3D = g.n.find_child("WingR", true, false)
		if wl: wl.rotation.z = fl
		if wr: wr.rotation.z = -fl
	if show_gulls and randf() < dt * 0.12 and bd < 150.0: Sfx.at("gull%d" % randi_range(1, 3), gulls[0].n, 0.0, 60.0)
	jump.wait -= dt
	if jump.wait <= 0.0 and bd < 90.0 and jump.t <= 0.0:
		jump.t = 1.0
		jump.wait = randf_range(2.0, 6.0)
		jump.pos = Vector3(best.p.x + randf_range(-4, 4), 0, best.p.y + randf_range(-4, 4))
		jump.dir = randf() * TAU
	if jump.t > 0.0:
		jump.t -= dt * 1.1
		var u: float = 1.0 - jump.t
		jumper.visible = true
		jumper.position = jump.pos + Vector3(sin(jump.dir), 0, cos(jump.dir)) * (u * 2.4) + Vector3(0, sin(u * PI) * 1.3 - 0.2, 0)
		jumper.rotation = Vector3(lerpf(1.0, -1.0, u), jump.dir + PI, 0)
	else: jumper.visible = false
