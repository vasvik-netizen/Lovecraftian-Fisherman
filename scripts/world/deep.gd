class_name Deep
extends RefCounted
## De nye tingene til havs: draugen, den som roper, sluket, klyngerne og blindhvalen.
## Threats eier lista over hva som er ute. Her står bare hvordan hver enkelt oppfører seg.
## make_<id> setter den opp, do_<id> kalles hvert bilde og gir faren fra 0 til 1.

const IDS := ["draug", "agn", "sluk", "klynger", "blindhval"]
const SLUK_R := 38.0
var T: Threats

func _parts(n: Node3D, names: Array) -> Dictionary:
	var d := {}
	for k in names: d[k] = n.find_child(k, true, false)
	return d

func _flat(v: Vector3) -> Vector3: return Vector3(v.x, 0, v.z)

## Svakt, sykt lys rundt det som ikke hører til, så det kan sees om natta.
func _pale(n: Node3D, at: Vector3, r: float, e: float) -> void:
	var l := OmniLight3D.new()
	l.light_color = Color("a9c8a0")
	l.omni_range = r
	l.light_energy = e
	l.position = at
	n.add_child(l)

func _drain(dt: float, k: float) -> void: Game.S.sanity = maxf(0.0, Game.S.sanity - dt * k)

## Er det djupt nok og fritt for skjær rundt punktet?
func open(p: Vector3, r: float, depth: float) -> bool:
	for i in 8:
		var q := Vector2(p.x, p.z) + Vector2.from_angle(i * TAU / 8.0) * r
		if -Terrain.quick(q.x, q.y) < depth: return false
	for o in T.world.obstacles:
		if o[0].distance_to(Vector2(p.x, p.z)) < r + o[1]: return false
	return absf(p.x) < 1500.0 and absf(p.z) < 1500.0

# --- Draugen: halv båt. Lykta holder ham på avstand, ellers tar han av fangsten -------------
func make_draug(a: Dictionary) -> bool:
	var n: Node3D = a.n
	n.add_child(Models.make("draug", null, true))
	a.merge(_parts(n, ["Body", "Head", "ArmL", "ArmR"]))
	n.position = T._ahead(85.0, randf_range(-45, 45))
	n.scale = Vector3.ONE * 1.25
	a.life = 60.0
	a.sp = 0.0
	_pale(n, Vector3(0.9, 2.5, 1.7), 9.0, 7.0)
	_pale(n, Vector3(-0.8, 1.9, -1.7), 6.0, 2.5)
	Sfx.at("creak1", n, 14.0, 90.0)
	return open(n.position, 8.0, 3.0)

func do_draug(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var to := _flat(pos - n.position)
	var q := to.length()
	var lit: bool = T.boat.lamp_on
	var leaving: bool = a.t > a.life - 9.0 or not T.boat.active or T.hidden()
	var stop := 17.0 if lit else 4.0
	# Årene drar i rykk, og båten går i rykk.
	var beat := fmod(a.t, 1.9) / 1.9
	var pull := sin(clampf(beat / 0.45, 0.0, 1.0) * PI)
	var want := (3.0 + 7.5 * pull) if q > stop else (-3.0 if q < stop - 3.0 else 0.0)
	if leaving: want = -(3.0 + 6.0 * pull)
	a.sp = lerpf(a.sp, want, 1.0 - exp(-dt * 2.2))
	var dir := to.normalized()
	n.position += dir * a.sp * dt
	var sink := 0.0
	if leaving: sink = smoothstep(a.life - 4.0, a.life, a.t) * 3.5
	n.position.y = T._y(n.position) - sink - 2.5 * (1.0 - smoothstep(0.0, 3.0, a.t))
	n.rotation = Vector3(sin(a.t * 1.1) * 0.05, lerp_angle(n.rotation.y, atan2(-to.x, -to.z), dt * 1.2), sin(a.t * 0.8) * 0.08)
	var row := sin(beat * TAU)
	if q < stop + 1.0 and not leaving: row *= 0.25
	for s in ["ArmL", "ArmR"]:
		if a[s]: a[s].rotation = Vector3(-0.10 + 0.14 * cos(beat * TAU), (row * 0.55) * (1.0 if s == "ArmL" else -1.0), 0)
	if a.Body: a.Body.rotation.x = row * 0.22
	# Han sitter med ryggen til, som roere gjør. Er han nær nok, snur han bare hodet. Helt rundt.
	if a.Head: a.Head.rotation.y = lerpf(a.Head.rotation.y, PI if q < 30.0 else 0.0, 1.0 - exp(-dt * 0.9))
	if q < 26.0 and not a.has("said"):
		a.said = true
		Sfx.at("draug_skrik", n, 3.0, 80.0)
		Game.sanity(-4.0)
		T.scare.emit(0.5)
	if q < 7.5 and not lit and not leaving and a.hp <= 0.0:
		a.hp = 1.0
		a.t = maxf(a.t, a.life - 9.0)
		_take_fish()
		Sfx.play("draug_skrik")
		Game.sanity(-9.0)
		T.boat.hit(6.0, dir * 2.0)
		T.scare.emit(1.1)
	return 0.0 if sink > 1.0 else clampf(1.1 - q / 75.0, 0.0, 0.9)

func _take_fish() -> void:
	var best := {}
	for c in Game.S.cargo:
		if Game.is_fish(c.id) and (best.is_empty() or Game.fish_price(c) > Game.fish_price(best)): best = c
	if best.is_empty():
		Game.message.emit("Han ser ned i det tomme lasterommet ditt. Så ser han på deg.")
		return
	Game.S.cargo.erase(best)
	Game.message.emit("Han tok med seg: " + Data.thing_name(best.id))
	Game.changed.emit()

# --- Den som roper. Et menneske roper aldri likt to ganger -----------------------------------
func make_agn(a: Dictionary) -> bool:
	var n: Node3D = a.n
	n.position = T._ahead(randf_range(60, 85), randf_range(-30, 30))
	a.real = randf() < 0.3
	var m := Models.make("agn", null, true)
	n.add_child(m)
	a.m = m
	a.merge(_parts(m, ["ArmL", "ArmR", "Head"]))
	m.scale = Vector3.ONE * 1.3
	var l := OmniLight3D.new()     # ei lita lykt, så han kan sees
	l.light_color = Color(1.0, 0.80, 0.5)
	l.omni_range = 9.0
	l.light_energy = 1.6
	l.position = Vector3(0, 1.2, -0.7)
	n.add_child(l)
	if not a.real:
		a.trap = Models.make("lokker", null, true)
		n.add_child(a.trap)
		a.trap.position.y = -13.0
		a.pet = []
		for i in 6: a.pet.append(a.trap.find_child("P%d" % i, true, false))
	a.life = 55.0
	a.shut = -1.0
	a.cry = 1.0
	return open(n.position, 20.0, 14.0)

func do_agn(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var to := _flat(pos - n.position)
	var q := to.length()
	n.position.y = T._y(n.position)
	var going: bool = a.t > a.life - 4.0
	# Lokkeren vinker i nøyaktig takt. Mennesket blir sliten og mister rytmen.
	var w: float = sin(a.t * TAU / 1.7)
	if a.real: w = sin(a.t * 3.1 + sin(a.t * 0.9) * 2.0) * (0.45 + 0.55 * absf(sin(a.t * 0.37)))
	if a.ArmL:
		a.ArmL.rotation.z = -0.35 - w * 0.55
		a.ArmR.rotation.z = 0.35 + (w * 0.55 if not a.real else sin(a.t * 2.3) * 0.3)
	a.m.position.y = -0.15 + (sin(a.t * 1.7) * 0.18 if a.real else 0.0) - (3.5 * smoothstep(a.life - 4.0, a.life, a.t))
	a.m.rotation.y = lerp_angle(a.m.rotation.y, atan2(-to.x, -to.z), dt * (1.5 if a.real else 9.0))
	a.cry -= dt
	if a.cry <= 0.0 and a.shut < 0.0 and not going:
		a.cry = randf_range(4.0, 11.0) if a.real else 6.8
		var p := AudioStreamPlayer3D.new()
		p.stream = Sfx.stream("rop")
		p.bus = "Sfx"
		p.unit_size = 26.0
		p.max_distance = 260.0
		p.pitch_scale = randf_range(0.84, 1.16) if a.real else 1.0
		p.finished.connect(p.queue_free)
		n.add_child(p)
		p.play()
	if a.real:
		if q < 9.0 and T.boat.active and not going:
			a.t = a.life
			Game.message.emit("Du drar en mann om bord. Han gir deg det han har, og spør ikke hvor djupt det var.")
			Game.apply([{"money": randi_range(45, 90)}, {"sanity": 12}])
			Sfx.play("quest_done", -6.0)
		return 0.0
	# Kjeften under
	if a.shut < 0.0:
		a.trap.position.y = lerpf(a.trap.position.y, -5.5 if q < 26.0 else -13.0, 1.0 - exp(-dt * 0.7))
		if q < 9.5 and T.boat.active and not going and not T.hidden():
			a.shut = 0.0
			a.t = 10.0
			Sfx.play("splash", 3.0, 0.6)
			Sfx.play("growl", 2.0, 0.6)
			T.scare.emit(1.2)
			Game.sanity(-13.0)
		_petals(a, 0.0)
		return 0.15 if q < 30.0 else 0.0
	a.shut += dt
	var k: float = smoothstep(0.0, 0.9, a.shut) * smoothstep(5.2, 3.6, a.shut)
	a.trap.position.y = lerpf(-5.5, -0.8, smoothstep(0.0, 0.7, a.shut)) - 16.0 * smoothstep(3.8, 6.5, a.shut)
	a.m.position.y = -4.0 * smoothstep(0.2, 0.6, a.shut)
	_petals(a, k)
	if a.shut < 3.8 and T.boat.active:
		# Holder båten fast i midten og biter to ganger.
		T.boat.vel = T.boat.vel.lerp((n.position - pos) * Vector3(1, 0, 1) * 0.7, 1.0 - exp(-dt * 4.0))
		if a.shut > 0.85 and a.hp < 1.0:
			a.hp = 1.0
			T.boat.hit(15.0, Vector3.ZERO)
			T.scare.emit(1.4)
		if a.shut > 2.4 and a.hp < 2.0:
			a.hp = 2.0
			T.boat.hit(9.0, Vector3.ZERO)
	elif a.shut > 3.8 and a.hp < 3.0:
		a.hp = 3.0
		var out := -T.boat.global_basis.z
		T.boat.vel += out * 7.0
		Game.message.emit("Den slapp. Du smakte visst ikke som du så ut.")
	if a.shut > 6.8: a.t = a.life
	return 1.0 if a.shut < 5.0 else 0.2

func _petals(a: Dictionary, k: float) -> void:
	for i in 6:
		if a.pet[i] == null: continue
		var an := i * TAU / 6.0
		var side := Vector3(cos(an), 0, sin(an))
		a.pet[i].basis = Basis(side, deg_to_rad(-12.0 + 128.0 * k + sin(a.t * 2.0 + i) * 3.0))

# --- Sluket: en malstrøm med tenner i midten ---------------------------------------------------
func make_sluk(a: Dictionary) -> bool:
	var n: Node3D = a.n
	n.position = T._ahead(62.0, randf_range(-16, 16))
	if not open(n.position, 46.0, 30.0): return false
	a.mat = T.water_mat()
	var pm := PlaneMesh.new()
	pm.size = Vector2.ONE * SLUK_R * 2.3
	pm.subdivide_width = 26
	pm.subdivide_depth = 26
	pm.material = a.mat
	var m := MeshInstance3D.new()
	m.mesh = pm
	m.position.y = 0.34
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.add_child(m)
	a.gap = Models.make("sluk", null, true)
	n.add_child(a.gap)
	a.gap.position.y = -8.0
	_pale(n, Vector3(0, 3.5, 0), 17.0, 2.4)
	a.merge(_parts(a.gap, ["R0", "R1", "R2"]))
	a.life = 42.0
	a.bites = 0
	Sfx.play("splash", -4.0, 0.5)
	return true

func do_sluk(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var k: float = smoothstep(0.0, 7.0, a.t) * smoothstep(a.life, a.life - 5.0, a.t)
	T.light_water(a.mat, k)
	var to := _flat(n.position - pos)
	var q := to.length()
	a.gap.position.y = lerpf(-8.0, 0.15 + T._y(n.position), smoothstep(5.0, 11.0, a.t) * smoothstep(a.life, a.life - 4.0, a.t))
	for i in 3:
		var r: Node3D = a["R%d" % i]
		if r: r.rotation.y += dt * [0.9, -1.3, 1.9][i]
	Sfx.loop("sluk_loop", k * clampf(1.4 - q / 80.0, 0.0, 0.9), 0.9 + 0.2 * k)
	if T.boat.active and q < SLUK_R * 1.15 and k > 0.05:
		var u := 1.0 - q / (SLUK_R * 1.15)
		var dir := to.normalized()
		# Vannet tar mer og mer over innover. Startmotoren kommer seg ut fra ca. 15 meter, sterkere motorer lenger inne fra.
		var flow := dir * 7.0 * u + dir.cross(Vector3.UP) * 4.0 * u
		T.boat.vel += (flow - T.boat.vel) * clampf(0.9 * u * k * dt, 0.0, 1.0)
		T.boat.rotation.y += 0.30 * u * k * dt
		_drain(dt, 0.8 * u)
		a.hp -= dt
		if q < 6.5 and a.hp <= 0.0 and a.t > 9.0:
			a.hp = 1.6
			a.bites += 1
			T.boat.hit(9.0, Vector3.ZERO)
			Game.sanity(-4.0)
			T.scare.emit(0.9)
			if a.bites >= 3:
				a.t = maxf(a.t, a.life - 5.0)
				T.boat.vel += -T.boat.global_basis.z * 9.0
				Game.message.emit("Sluket spytter deg ut igjen, som en kjerne.")
	return k * clampf(1.25 - q / 60.0, 0.0, 1.0)

func end_sluk(_a: Dictionary) -> void: Sfx.loop("sluk_loop", 0.0)

# --- Klyngerne: hender som kryper opp på rekka og plukker båten fra hverandre ------------------
func make_klynger(a: Dictionary) -> bool:
	a.hands = []
	for i in 5:
		var h := Models.make("klynger", null, true)
		a.n.add_child(h)
		var s := -1.0 if i % 2 else 1.0
		var z := -2.6 + i * 1.25
		var w := 1.28 - absf(z) * 0.07
		h.scale = Vector3.ONE * randf_range(1.0, 1.3)
		a.hands.append({"n": h, "s": s, "spot": Vector3(s * w, 1.12, z), "d": 1.0 + i * 0.8, "on": 0.0, "off": -1.0, "L": h.find_child("L", true, false), "R": h.find_child("R", true, false)})
	a.n.position = T.boat.global_position
	_pale(a.n, Vector3(0, 2.3, 3.6), 6.0, 1.1)
	a.life = 50.0
	a.turn = 0.0
	Sfx.play("creak2", 4.0)
	return true

func do_klynger(a: Dictionary, dt: float, _pos: Vector3) -> float:
	var b := T.boat
	a.n.position = b.global_position
	a.n.rotation = b.global_rotation
	a.turn = a.turn + dt * 1.6 if absf(b.yaw_rate) > 0.33 else maxf(0.0, a.turn - dt * 0.4)
	if a.turn > 1.0:
		a.turn = 0.0
		drop_hand(a)
	var gone: bool = a.t > a.life - 6.0 or not b.active or T.hidden()
	if gone and fmod(a.t, 0.8) < dt: drop_hand(a)
	var left := 0
	var gnaw := 0
	for h in a.hands:
		var n: Node3D = h.n
		if h.off >= 0.0:
			h.off += dt
			n.position += Vector3(h.s * 3.2, 2.0 - h.off * 9.0, 0) * dt
			n.rotation.z -= h.s * dt * 6.0
			if h.off > 1.3: n.visible = false
			continue
		left += 1
		var u: float = clampf((a.t - h.d) / 2.4, 0.0, 1.0)
		if u >= 1.0 and h.on == 0.0:
			h.on = 1.0
			Sfx.one_of("step_wood", 3, 2.0)
			Game.sanity(-1.5)
		var p: Vector3 = h.spot
		n.position = Vector3(p.x + h.s * 0.45 * (1.0 - u), lerpf(-1.6, p.y, u), p.z + sin(a.t * 0.7 + h.d) * 0.35 * h.on)
		n.rotation = Vector3(0, -h.s * PI * 0.5 + sin(a.t * 0.9 + h.d) * 0.4 * h.on, h.s * (1.0 - u) * 1.2)
		for s in ["L", "R"]:
			if h[s]: h[s].rotation = Vector3(sin(a.t * 11.0 + h.d + (PI if s == "L" else 0.0)) * 0.20, 0, sin(a.t * 9.0 + h.d) * 0.12)
		if h.on > 0.0: gnaw += 1
	if gnaw > 0 and Game.S.hull > 6.0:
		Game.S.hull -= dt * 0.16 * gnaw
		if fmod(a.t, 2.3) < dt: Sfx.one_of("step_wood", 3, -2.0)
	if left == 0 and not a.has("free"):
		a.free = true
		a.life = a.t + 1.5
	return 0.12 + 0.09 * gnaw

func drop_hand(a: Dictionary) -> void:
	for h in a.hands:
		if h.off < 0.0 and (h.on > 0.0 or a.t > a.life - 6.0):
			h.off = 0.0
			Sfx.play("splash", -9.0, 1.5)
			return

# --- Blindhvalen: den hører deg, men ser deg ikke. Stans maskinen ------------------------------
func make_blindhval(a: Dictionary) -> bool:
	var n: Node3D = a.n
	n.add_child(Models.make("blindhval", null, true))
	a.merge(_parts(n, ["Seg1", "Seg2", "Seg3"]))
	var side := 1.0 if randf() < 0.5 else -1.0
	n.position = T._ahead(105.0, side * 75.0)
	if not open(n.position, 26.0, 18.0): return false
	# Kursen går forbi båten på ca. 15 meters avstand.
	var pass_by := T.boat.global_position + T.boat.global_basis.x * side * -15.0
	a.dir = _flat(pass_by - n.position).normalized()
	a.life = 60.0
	a.noise = 0.0
	a.heard = 0.0
	Sfx.play("hvalsang")
	T.scare.emit(0.3)
	return true

## Hvor mye lyd båten lager, 0-1. Mat som gjør deg stille, hjelper.
func noise() -> float:
	var v := clampf(absf(T.boat.power) * 1.6, 0.0, 1.0) if Game.S.fuel > 0.0 else 0.15
	if T.horn_cd > 3.0: v = 1.0
	if not T.world.gear.trawl.is_empty(): v = maxf(v, 0.6)
	if Game.has_method("buff"): v *= 1.0 - 0.6 * clampf(Game.call("buff", "stille"), 0.0, 1.0)
	return 0.0 if T.hidden() else v

func do_blindhval(a: Dictionary, dt: float, pos: Vector3) -> float:
	var n: Node3D = a.n
	var to := _flat(pos - n.position)
	var q := to.length()
	a.noise = lerpf(a.noise, noise(), 1.0 - exp(-dt * 0.8))
	var up: float = smoothstep(0.0, 8.0, a.t) * smoothstep(a.life, a.life - 8.0, a.t)
	var hunting: bool = a.noise > 0.28 and a.hp <= 0.0 and T.boat.active and a.t > 5.0 and a.t < a.life - 10.0
	if hunting:
		a.heard += dt
		a.dir = _flat(a.dir.slerp(to.normalized(), 1.0 - exp(-dt * 0.55))).normalized()
	var sp := 9.0 if hunting else 5.5
	a.sp = lerpf(a.get("sp", 4.0), sp, 1.0 - exp(-dt * 0.7))
	n.position += a.dir * a.sp * dt
	n.position.y = -9.5 + 8.6 * up + sin(a.t * 0.55) * 0.5
	n.rotation = Vector3(cos(a.t * 0.55) * 0.03, lerp_angle(n.rotation.y, atan2(-a.dir.x, -a.dir.z), 1.0 if a.t < 0.1 else dt * 1.5), sin(a.t * 0.4) * 0.05)
	for i in 3:
		var s: Node3D = a["Seg%d" % (i + 1)]
		if s: s.rotation.x = sin(a.t * 1.2 - i * 0.8) * (0.05 + 0.04 * i)
	if fmod(a.t, 13.0) < dt and a.t > 6.0: Sfx.at("hvalsang", n, 2.0, 120.0)
	# Treff: avstand til hele kroppen, ikke bare midten.
	var along := clampf(-to.dot(n.global_basis.z), -15.0, 16.0)
	var off := _flat(pos - (n.position - _flat(n.global_basis.z) * along))
	if off.length() < 5.2 and a.hp <= 0.0 and up > 0.6 and T.boat.active:
		a.hp = 1.0
		T.boat.hit(26.0 if hunting else 12.0, off.normalized() * 8.0)
		Game.sanity(-10.0)
		T.scare.emit(1.4)
		a.t = maxf(a.t, a.life - 11.0)
	if a.t > a.life - 0.5 and a.hp <= 0.0 and not a.has("said"):
		a.said = true
		if a.heard < 2.5:
			Game.message.emit("Den gikk forbi. Du puster igjen.")
			Game.sanity(6.0)
	return clampf(1.15 - q / 95.0, 0.0, 0.95) * up
