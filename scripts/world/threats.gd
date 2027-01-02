class_name Threats
extends Node3D
## Alt som ikke burde være der ute. Regissøren velger hendelser etter mørke og forstand.

var world: World
var boat: Boat
var walker: Walker
var active := []      # {id, n, t, ...}
var wait := 45.0
var stalkers := []
var figures := []
var horn_cd := 0.0
var pull := 0.0       # noe holder i trålen
var danger := 0.0     # 0-1, styrer musikk og hjerteslag
var deep := Deep.new()           # de nye tingene til havs
var land := Nightfolk.new()      # det som går på øyene om natta
var powers := Powers.new()       # det spilleren selv har fått låne
var _last := []                  # så det samme ikke kommer to ganger på rad
signal scare(power: float)

func _ready() -> void:
	deep.T = self
	land.T = self
	powers.T = self
	add_child(land)
	add_child(powers)

## Kraften «Blankt felt»: ingenting vet hvor du er.
func hidden() -> bool: return powers.on("blankt")

## Det som er ute, blir skrevet ned første gang du møter det.
func met(id: String) -> void:
	var nid := "n_b_" + id
	if Data.ids.notes.has(nid) and not Game.S.notes.has(nid): Game.apply([{"note": nid}])

## Flate på vannet med de samme bølgene som havet. Brukes av sluket og av kreftene.
func water_mat() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/sluk.gdshader")
	m.set_shader_parameter("malt", Models.malt)
	m.set_shader_parameter("noise", Models.noise)
	for i in 4: m.set_shader_parameter("w%d" % i, Ocean.waves[i])
	return m

func light_water(m: ShaderMaterial, power: float) -> void:
	m.set_shader_parameter("t", Ocean.time)
	m.set_shader_parameter("amp", Ocean.amp)
	m.set_shader_parameter("light", 0.35 + 0.65 * world.sky.light_level)
	m.set_shader_parameter("power", power)

func fear() -> float:
	var f := 0.0
	if Game.is_night(): f += 0.5
	f += (100.0 - Game.S.sanity) / 100.0 * 0.6
	f += powers.measured() / 100.0 * 0.25      # de kjenner deg bedre jo mer målt du er
	# Valget i slutten merkes resten av spillet.
	if Game.after("falskt"): return 0.0
	if Game.after("bli"): f *= 0.45
	if Game.after("fullfort"): f += 0.2
	return f

func has(id: String) -> bool:
	return active.any(func(a): return a.id == id)

func in_harbor(p: Vector3, r := 95.0) -> bool:
	for h in world.harbors.values():
		if Vector2(h.tip.x - p.x, h.tip.z - p.z).length() < r: return true
	return false

func clear() -> void:
	for a in active: _free(a)
	for s in stalkers: s.n.queue_free()
	land.clear()
	powers.clear()
	active.clear()
	stalkers.clear()
	danger = 0.0

func _free(a: Dictionary) -> void:
	if deep.has_method("end_" + a.id): deep.call("end_" + a.id, a)
	a.n.queue_free()

## Alt som er ute til havs, går ned igjen. Brukes av kreftene.
func sink_all() -> void:
	for a in active: a.t = maxf(a.t, a.life - 4.0)

func event(id: String) -> void:
	if boat == null: return
	match id:
		"fog": world.sky.force("skodde", 150.0)
		"calm": world.sky.force("skodde" if randf() < 0.3 else "klart", 90.0)
		"leviathan", "ghost_ship", "follower", "tentacle", "eye", "loddsnor", "speilbaat", "passer", "tellere", "draug", "agn", "sluk", "klynger", "blindhval": _spawn(id)
		_: push_warning("Ukjent hendelse: " + id)

func _ahead(dist: float, side := 0.0) -> Vector3:
	var f := -boat.global_basis.z
	var p := boat.global_position + f * dist + boat.global_basis.x * side
	return Vector3(p.x, 0, p.z)

func _spawn(id: String) -> void:
	if has(id): return
	var model: String = {"follower": "follower", "tentacle": "", "eye": "eye_thing", "ghost_ship": "ghost_ship", "leviathan": "leviathan",
		"speilbaat": "boat"}.get(id, "")
	var n: Node3D = Models.make(model, null, id != "speilbaat") if model != "" else Node3D.new()
	add_child(n)
	var a := {"id": id, "n": n, "t": 0.0, "hp": 0.0}
	if id in Deep.IDS:
		if not deep.call("make_" + id, a):   # ikke plass til den her
			n.queue_free()
			return
		_hush(n.position)
	match id:
		"follower":
			n.position = _ahead(-70.0, randf_range(-30, 30))
			a.life = 60.0
			Sfx.play("growl", -8.0)
		"tentacle":
			a.arms = []
			for i in 4:
				var arm := Models.make("tentacle", null, true)
				n.add_child(arm)
				var an := i * TAU / 4.0 + randf()
				arm.position = Vector3(cos(an), 0, sin(an)) * randf_range(9, 15)
				arm.scale = Vector3.ONE * randf_range(0.7, 1.15)
				a.arms.append(arm)
			n.position = _ahead(26.0)
			a.life = 26.0
			Sfx.play("splash")
			Sfx.play("growl", -3.0, 0.7)
		"eye":
			n.position = _ahead(38.0, randf_range(-14, 14))
			n.scale = Vector3.ONE * 2.2
			a.life = 24.0
		"ghost_ship":
			n.position = _ahead(150.0, 60.0)
			a.dir = (boat.global_position - n.position).normalized().rotated(Vector3.UP, 0.22)
			a.life = 60.0
			var l := OmniLight3D.new()
			l.light_color = Color(0.4, 1.0, 0.7)
			l.omni_range = 34.0
			l.light_energy = 3.0
			l.position = Vector3(0, 6, 0)
			n.add_child(l)
			world.sky.force("skodde", 55.0)
			Sfx.play("bell", -6.0, 0.6)
		"leviathan":
			a.life = 34.0
			a.side = 34.0 if randf() < 0.5 else -34.0
			n.position = _ahead(-60.0, a.side)
			n.rotation.y = boat.rotation.y
			Sfx.play("leviathan")
			scare.emit(0.6)
		"loddsnor":
			a.life = 24.0
			var m := MeshInstance3D.new()
			var c := CylinderMesh.new()
			c.top_radius = 0.035
			c.bottom_radius = 0.035
			c.height = 40.0
			c.radial_segments = 5
			var mt := StandardMaterial3D.new()
			mt.albedo_color = Color("5a5140")
			c.material = mt
			m.mesh = c
			m.position.y = -20.0
			n.add_child(m)
			var w := MeshInstance3D.new()
			var s := CapsuleMesh.new()
			s.radius = 0.16
			s.height = 0.7
			var mt2 := StandardMaterial3D.new()
			mt2.albedo_color = Color("33383c")
			mt2.metallic = 0.4
			s.material = mt2
			w.mesh = s
			n.add_child(w)
			Sfx.play("creak2")
		"speilbaat":
			a.life = 45.0
			n.position = _ahead(110.0)
		"passer":
			a.life = 55.0
			var mt3 := StandardMaterial3D.new()
			mt3.albedo_color = Color("14181a")
			mt3.roughness = 0.9
			a.legs = []
			for i in 2:
				var piv := Node3D.new()
				piv.position = Vector3(0, 88, 0)
				var leg := MeshInstance3D.new()
				var cm := CylinderMesh.new()
				cm.top_radius = 3.4
				cm.bottom_radius = 0.35
				cm.height = 100.0
				cm.radial_segments = 7
				cm.material = mt3
				leg.mesh = cm
				leg.position.y = -48.0
				piv.add_child(leg)
				n.add_child(piv)
				a.legs.append(piv)
			var top := MeshInstance3D.new()
			var sm := SphereMesh.new()
			sm.radius = 6.0
			sm.height = 9.0
			sm.radial_segments = 9
			sm.rings = 5
			sm.material = mt3
			top.mesh = sm
			top.position.y = 90.0
			n.add_child(top)
			n.position = _ahead(330.0, -260.0)
			a.dir = boat.global_basis.x
			Sfx.play("leviathan", -8.0, 0.6)
		"tellere":
			a.life = 80.0
			for o in world.obstacles:
				if n.get_child_count() >= 5: break
				var q := Vector2(o[0].x - boat.position.x, o[0].y - boat.position.z).length()
				if o[1] > 2.6 and o[1] < 6.0 and q < 190.0 and not in_harbor(Vector3(o[0].x, 0, o[0].y)):
					var f := Models.make("robed", null, true)
					n.add_child(f)
					f.position = Vector3(o[0].x, 1.5, o[0].y)
			if n.get_child_count() == 0:
				n.queue_free()
				return
	active.append(a)
	met(id)

## Fugler og dyr merker det før deg.
func _hush(p: Vector3) -> void:
	var life: Variant = world.get("life")
	if life != null and life.has_method("scare"): life.scare(p, 160.0)

## Av og til er det noen andre som ikke kommer hjem.
func _take_boat(pos: Vector3) -> bool:
	var tr: Variant = world.get("traffic")
	if tr == null or not tr.has_method("take"): return false
	for i in tr.boats.size():
		var b: Dictionary = tr.boats[i]
		var q: float = b.pos.distance_to(pos)
		if b.gone or not b.lit or q < 90.0 or q > 420.0: continue
		tr.take(i)
		Sfx.play("rop", -12.0, 0.95)
		Sfx.play("growl", -12.0, 0.6)
		return true
	return false

func horn() -> void:
	if horn_cd > 0.0: return
	horn_cd = 6.0
	Sfx.play("foghorn")
	for a in active:
		if a.id == "follower": a.t = maxf(a.t, a.life - 3.0)
		if a.id == "eye": a.t = maxf(a.t, a.life - 1.5)
		if a.id == "klynger": for i in 2: deep.drop_hand(a)
		if a.id == "agn" and not a.real and a.shut < 0.0: a.t = maxf(a.t, a.life - 4.0)
	if randf() < 0.12 * fear() and -Terrain.quick(boat.position.x, boat.position.z) > 40.0: _spawn("leviathan")

func _process(dt: float) -> void:
	if not Game.playing or boat == null: return
	horn_cd -= dt
	var on_boat: bool = boat.active
	var pos := boat.global_position
	var d := 0.0
	if on_boat and not in_harbor(pos) and not powers.on("stille") and not hidden():
		wait -= dt * (0.4 + fear())
		if wait <= 0.0:
			wait = randf_range(35.0, 80.0)
			_direct(pos)
	for i in range(active.size() - 1, -1, -1):
		var a: Dictionary = active[i]
		a.t += dt
		if a.t > a.life or a.n.position.distance_to(pos) > 700.0:
			_free(a)
			active.remove_at(i)
			continue
		d = maxf(d, deep.call("do_" + a.id, a, dt, pos) if a.id in Deep.IDS else call("_do_" + a.id, a, dt, pos))
	d = maxf(maxf(d, pull), maxf(_stalk(dt), land.tick(dt)))
	danger = move_toward(danger, d, dt * 0.5)

func _direct(pos: Vector3) -> void:
	var f := fear()
	if f < 0.3 or active.size() > 1: return
	if randf() > f + 0.25: return
	var depth := -Terrain.quick(pos.x, pos.z)
	var pool := ["eye", "tellere", "follower"]
	if depth > 25.0: pool.append_array(["follower", "tentacle", "ghost_ship"])
	if depth > 60.0: pool.append_array(["leviathan", "loddsnor"])
	if depth < 60.0: pool.append("passer")
	if f > 0.8: pool.append_array(["speilbaat", "tentacle"])
	# De nye venter til du har vært her litt, og dukker bare opp når det er mørkt eller hodet svikter.
	if f > 0.45:
		pool.append_array(["draug", "draug"])
		var busy: bool = boat.fishing or not world.gear.trawl.is_empty()
		if Game.S.day >= 2:
			pool.append("klynger")
			if depth > 16.0: pool.append_array(["agn", "agn"])
		if Game.S.day >= 3 and not busy:
			if depth > 25.0: pool.append_array(["blindhval", "blindhval"])
			if depth > 35.0: pool.append_array(["sluk", "sluk"])
	if randf() < 0.12 and _take_boat(pos): return
	pool = pool.filter(func(x): return not _last.has(x) and not has(x))
	if pool.is_empty(): return
	var id: String = pool.pick_random()
	_last.append(id)
	if _last.size() > 3: _last.pop_front()
	_spawn(id)

func _y(p: Vector3) -> float: return Ocean.height(p.x, p.z)

# Følger i kjølvannet. Støt, hvis du ikke er raskere eller bruker tåkeluren.
func _do_follower(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var to := pos - n.position
	to.y = 0.0
	var dist := to.length()
	var leaving: bool = a.t > a.life - 4.0 or in_harbor(pos) or not boat.active or hidden()
	var sp := 7.4 if dist > 12.0 else 9.5
	if a.hp > 0.0:
		a.hp -= dt
		sp = -4.0
	var v := to.normalized() * (sp if not leaving else -6.0)
	n.position += v * dt
	n.position.y = _y(n.position) - (0.35 + sin(a.t * 1.3) * 0.35) - (clampf(a.t - a.life + 4.0, 0.0, 4.0) if leaving else 0.0) - maxf(0.0, 2.5 - a.t)
	n.rotation = Vector3(sin(a.t * 2.0) * 0.05, lerp_angle(n.rotation.y, atan2(-to.x, -to.z), dt * 2.0), sin(a.t * 1.6) * 0.1)
	if dist < 5.0 and a.hp <= 0.0 and not leaving:
		boat.hit(14.0, to.normalized() * 4.0)
		Game.sanity(-8.0)
		scare.emit(1.0)
		a.hp = 5.0
	return 0.0 if leaving else clampf(1.2 - dist / 80.0, 0.0, 1.0)

func _do_tentacle(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var rise: float = smoothstep(0.0, 3.0, a.t) * smoothstep(a.life, a.life - 3.0, a.t)
	n.position.y = -15.0 + 15.0 * rise + _y(n.position)
	n.rotation.y += dt * 0.06
	var near := 1e9
	for k in a.arms.size():
		var arm: Node3D = a.arms[k]
		var to := pos - arm.global_position
		to.y = 0.0
		near = minf(near, to.length())
		arm.rotation.y = atan2(-to.x, -to.z) - n.rotation.y
		var j := arm
		var lean := clampf(1.3 - to.length() / 22.0, 0.0, 1.0)
		for s in range(1, 10):
			j = j.find_child("T%d" % s, true, false) if j else null
			if j: j.rotation = Vector3(sin(a.t * 1.4 + s * 0.5 + k) * 0.11 - lean * 0.09, 0, cos(a.t * 1.1 + s * 0.4 + k * 2) * 0.10)
	a.hp -= dt
	if near < 8.5 and rise > 0.8 and a.hp <= 0.0 and boat.active:
		a.hp = 3.5
		boat.hit(11.0, Vector3(randf_range(-3, 3), 0, randf_range(-3, 3)))
		Game.sanity(-7.0)
		scare.emit(0.8)
	return clampf(1.3 - near / 50.0, 0.0, 1.0) * rise

# Øyet stiger når du ikke ser på det. Ser du lenge på det, ser det tilbake.
func _do_eye(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var rise: float = smoothstep(0.0, 4.0, a.t) * smoothstep(a.life, a.life - 2.0, a.t)
	n.position.y = _y(n.position) - 7.0 + 7.0 * rise
	var cam := get_viewport().get_camera_3d()
	var to := pos - n.position
	n.rotation.y = lerp_angle(n.rotation.y, atan2(-to.x, -to.z), dt * 1.5)
	var look := (n.position + Vector3(0, 4, 0) - cam.global_position).normalized().dot(-cam.global_basis.z)
	if look > 0.93 and rise > 0.5:
		Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 2.6)
		a.hp += dt
		if a.hp > 1.2 and not a.has("said"):
			a.said = true
			Sfx.one_of("whisper", 4)
	return 0.45 * rise

func _do_ghost_ship(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	n.position += a.dir * 5.0 * dt
	n.position.y = _y(n.position) * 0.5 - 6.0 * smoothstep(a.life - 6.0, a.life, a.t)
	n.rotation = Vector3(0.02, atan2(-a.dir.x, -a.dir.z), sin(a.t * 0.6) * 0.07)
	var q := n.position.distance_to(pos)
	if q < 60.0: Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 0.9)
	if q < 11.0 and a.hp <= 0.0 and boat.active:
		a.hp = 1.0
		boat.hit(16.0, a.dir * 5.0)
		scare.emit(0.8)
	return clampf(1.0 - q / 130.0, 0.0, 0.8)

func _do_leviathan(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var f := -n.global_basis.z
	n.position += f * 9.0 * dt
	n.position.y = -9.0 + 8.2 * smoothstep(0.0, 8.0, a.t) * smoothstep(a.life, a.life - 9.0, a.t) + sin(a.t * 0.7) * 1.0
	n.rotation.x = sin(a.t * 0.7 + 1.2) * 0.05
	var j := n
	for s in range(1, 7):
		j = j.find_child("Seg%d" % s, true, false) if j else null
		if j: j.rotation = Vector3(sin(a.t * 1.1 - s * 0.7) * 0.10, sin(a.t * 0.8 - s * 0.6) * 0.08, 0)
	var jaw: Node3D = n.find_child("Jaw", true, false)
	if jaw: jaw.rotation.x = sin(a.t * 0.5) * 0.12
	var q := n.position.distance_to(pos)
	Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 0.7)
	if q < 9.0 and a.hp <= 0.0 and boat.active:
		a.hp = 1.0
		boat.hit(40.0, (pos - n.position).normalized() * 8.0)
	return 0.9

func _do_loddsnor(a: Dictionary, _dt: float, _pos: Vector3) -> float:
	var n: Node3D = a.n
	var side := boat.global_basis.x
	var along: float = sin(a.t * 0.45) * 3.2
	var up: float = -4.0 + smoothstep(1.0, 8.0, a.t) * 5.4 * smoothstep(a.life, a.life - 4.0, a.t)
	var p := boat.global_position + side * (2.0 + 0.25 * sin(a.t * 1.7)) - boat.global_basis.z * along
	n.position = Vector3(p.x, up + boat.position.y, p.z)
	n.rotation = Vector3(sin(a.t * 1.3) * 0.08, 0, sin(a.t * 0.9) * 0.12)
	if fmod(a.t, 5.0) < 0.02: Sfx.one_of("creak", 3)
	return 0.5

func _do_speilbaat(a: Dictionary, dt: float, pos: Vector3) -> float:
	# Holder alltid samme avstand foran, og svinger motsatt vei.
	var n: Node3D = a.n
	var want := _ahead(maxf(34.0, 110.0 - a.t * 2.0))
	n.position = n.position.lerp(want, 1.0 - exp(-dt * 0.6))
	n.position.y = _y(n.position) - 7.0 * smoothstep(a.life - 4.0, a.life, a.t)
	n.rotation = Vector3(0, boat.rotation.y + PI, -boat.rotation.z)
	Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 0.35)
	return 0.55

func _do_passer(a: Dictionary, dt: float, _pos: Vector3) -> float:
	var n: Node3D = a.n
	n.position += a.dir * 7.0 * dt
	n.position.y = -10.0 - 70.0 * (1.0 - smoothstep(0.0, 9.0, a.t))
	n.rotation.y = atan2(-a.dir.x, -a.dir.z) + PI * 0.5
	var s: float = sin(a.t * 0.55) * 0.26
	a.legs[0].rotation = Vector3(0, 0, s + 0.03)
	a.legs[1].rotation = Vector3(0, 0, -s - 0.03)
	if int(a.t / 5.7) != int((a.t - dt) / 5.7): Sfx.play("bump", -10.0, 0.4)
	return 0.35

func _do_tellere(a: Dictionary, dt: float, pos: Vector3) -> float:
	for f in a.n.get_children():
		var to: Vector3 = pos - f.position
		f.rotation.y = lerp_angle(f.rotation.y, atan2(-to.x, -to.z), dt * 0.7)
		if to.length() < 45.0: Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 0.5)
	return 0.2

# --- Til fots om natta: rører seg bare når du ser bort ----------------------------
func _stalk(dt: float) -> float:
	var foot: bool = walker != null and walker.active
	if not foot or not Game.is_night() or Game.after("falskt") or in_harbor(walker.global_position, 120.0) or not land.allowed():
		for s in stalkers: s.n.queue_free()
		stalkers.clear()
		return 0.0
	var pos := walker.global_position
	if stalkers.size() < (1 if Game.S.sanity > 50.0 else 2) and randf() < dt * 0.05:
		var an := randf() * TAU
		var p := pos + Vector3(cos(an), 0, sin(an)) * 38.0
		p.y = Terrain.height(p.x, p.z)
		if p.y > 0.2:
			var n := Models.make("drowned", null, true)
			add_child(n)
			n.position = p
			stalkers.append({"n": n, "t": 0.0})
			Sfx.one_of("whisper", 4, -4.0)
	var cam := get_viewport().get_camera_3d()
	var dmax := 0.0
	for i in range(stalkers.size() - 1, -1, -1):
		var s: Dictionary = stalkers[i]
		var n: Node3D = s.n
		var to := pos - n.position
		to.y = 0.0
		var q := to.length()
		var seen := (n.position + Vector3(0, 1, 0) - cam.global_position).normalized().dot(-cam.global_basis.z) > 0.72
		n.rotation.y = atan2(-to.x, -to.z)
		if not seen and not hidden() and not powers.on("hender"):
			s.t += dt
			n.position += to.normalized() * dt * 3.1
			n.position.y = Terrain.height(n.position.x, n.position.z)
			for k in ["LegL", "LegR", "ArmL", "ArmR"]:
				var part: Node3D = n.find_child(k, true, false)
				if part: part.rotation.x = sin(s.t * 5.0 + (0.0 if k in ["LegL", "ArmR"] else PI)) * (0.45 if k.begins_with("Leg") else 0.3) + (0.6 if k.begins_with("Arm") else 0.0)
		dmax = maxf(dmax, clampf(1.2 - q / 34.0, 0.0, 1.0))
		if q < 1.7:
			Game.sanity(-24.0)
			Sfx.play("sting")
			scare.emit(1.4)
			n.queue_free()
			stalkers.remove_at(i)
		elif q > 80.0:
			n.queue_free()
			stalkers.remove_at(i)
	return dmax
