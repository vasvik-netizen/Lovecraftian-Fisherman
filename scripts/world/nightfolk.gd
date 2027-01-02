class_name Nightfolk
extends Node3D
## Det som går på øyene om natta: landmåleren ser lys, gasten kommer til den som går i mørket,
## og hendene ligger grunt der jorda er løs. Den druknede som bare rører seg når du ser bort, bor i Threats.

const SAFE := ["taravaeret", "umaloya"]     # her har det aldri hentet noen, eller så er alt allerede tatt
const BEAM := 21.0
var T: Threats
var out := []            # {id, n, t, ...}
var dark_t := 0.0        # hvor lenge du har gått uten lykt
var run_t := 0.0
var _wait := 14.0
var _held := Vector3.INF
var _cone_mat: ShaderMaterial

func clear() -> void:
	for a in out: a.n.queue_free()
	out.clear()
	dark_t = 0.0
	run_t = 0.0
	_wait = 14.0
	_held = Vector3.INF

func has(id: String) -> bool: return out.any(func(a): return a.id == id)

func island() -> String:
	var p := T.walker.global_position
	for id in Terrain.isl:
		var d: Dictionary = Terrain.isl[id].d
		if Vector2(p.x - d.x, p.z - d.z).length() < d.radius * 1.5: return id
	return ""

func allowed() -> bool:
	return not SAFE.has(island()) and not T.world.get("indoors") and not T.world.get_meta("inside", false)

func _walker() -> Vector3: return T.walker.global_position

## Et sted på land i omtrent denne avstanden.
func _spot(dist: float) -> Vector3:
	var me := _walker()
	for i in 12:
		var a := randf() * TAU
		var p := me + Vector3(cos(a), 0, sin(a)) * dist * randf_range(0.85, 1.15)
		p.y = Terrain.height(p.x, p.z)
		if p.y > 0.9 and not T.in_harbor(p, 85.0): return p
	return Vector3.INF

func tick(dt: float) -> float:
	var foot: bool = T.walker != null and T.walker.active
	if not foot or Game.after("falskt") or Game.after("bli") or not Game.is_night() or T.in_harbor(_walker(), 105.0) or not allowed():
		if not out.is_empty() or dark_t > 0.0: clear()
		return 0.0
	dark_t = 0.0 if T.walker.lamp_on else dark_t + dt
	var sp := Vector2(T.walker.velocity.x, T.walker.velocity.z).length()
	run_t = run_t + dt if sp > 4.2 else maxf(0.0, run_t - dt * 2.0)
	_wait -= dt
	if _wait <= 0.0 and not T.powers.on("stille") and not T.hidden():
		_wait = randf_range(7.0, 13.0)
		_direct()
	var d := 0.0
	for i in range(out.size() - 1, -1, -1):
		var a: Dictionary = out[i]
		a.t += dt
		if a.t > a.life or a.n.position.distance_to(_walker()) > 110.0:
			a.n.queue_free()
			out.remove_at(i)
			continue
		d = maxf(d, call("_do_" + a.id, a, dt))
	return d

func _direct() -> void:
	var lamp: bool = T.walker.lamp_on
	if dark_t > 9.0 and not has("gast") and randf() < 0.7: spawn("gast")
	elif run_t > 3.0 and not has("hender") and randf() < 0.55: spawn("hender")
	elif not has("landmaaler") and randf() < (0.34 if lamp else 0.16) + T.powers.measured() * 0.003: spawn("landmaaler")

func spawn(id: String, at := Vector3.INF) -> bool:
	if has(id): return false
	var p := at
	if p == Vector3.INF: p = _walker() if id == "hender" else _spot(40.0 if id == "landmaaler" else 30.0)
	if p == Vector3.INF: return false
	var n := Node3D.new()
	add_child(n)
	n.position = p
	var a := {"id": id, "n": n, "t": 0.0, "life": 70.0, "hp": 0.0}
	call("_make_" + id, a)
	out.append(a)
	T.met(id)
	return true

func _limbs(a: Dictionary, m: Node3D, names: Array) -> void:
	for k in names: a[k] = m.find_child(k, true, false)

# --- Landmåleren ---------------------------------------------------------------------------------
func _make_landmaaler(a: Dictionary) -> void:
	var m := Models.make("landmaaler", null, true)
	a.n.add_child(m)
	_limbs(a, m, ["Head", "ArmL", "ArmR", "Leg0", "Leg1", "Leg2"])
	a.state = "gaar"
	a.seen = 0.0
	a.goal = _spot(18.0)
	a.stop = 0.0
	a.yaw = randf() * TAU
	# Strålen fra linsa: to kryssede flater, som i fyret, og ett ekte lys uten skygge.
	if _cone_mat == null:
		_cone_mat = ShaderMaterial.new()
		_cone_mat.shader = load("res://shaders/beam.gdshader")
		_cone_mat.set_shader_parameter("col", Color("a9d49a"))
		_cone_mat.set_shader_parameter("power", 0.34)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for w in [Vector3(0, 4.4, 0), Vector3(4.4, 0, 0)]:
		var f := Vector3(0, -2.4, -BEAM)
		for v in [[-w * 0.03, 0.0, 0.0], [w * 0.03, 1.0, 0.0], [f + w, 1.0, 1.0], [-w * 0.03, 0.0, 0.0], [f + w, 1.0, 1.0], [f - w, 0.0, 1.0]]:
			st.set_uv(Vector2(v[1], v[2]))
			st.add_vertex(v[0])
	var cone := MeshInstance3D.new()
	cone.mesh = st.commit()
	cone.material_override = _cone_mat
	cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var sp := SpotLight3D.new()
	sp.light_color = Color("b7dca2")
	sp.spot_range = BEAM * 1.25
	sp.spot_angle = 15.0
	sp.light_energy = 5.0
	sp.rotation.x = -0.12
	var eye := Node3D.new()
	eye.position = Vector3(0, 0.32, -0.36)
	(a.Head if a.Head else m).add_child(eye)
	eye.add_child(cone)
	eye.add_child(sp)
	a.eye = eye
	a.spot = sp
	var l := OmniLight3D.new()     # litt av lyset faller tilbake på frakken
	l.light_color = Color("b7dca2")
	l.omni_range = 5.0
	l.light_energy = 2.2
	l.position = Vector3(0.5, 3.0, -1.5)
	a.n.add_child(l)
	Sfx.at("maaler_klikk", a.n, 6.0, 45.0)

func _do_landmaaler(a: Dictionary, dt: float) -> float:
	var n: Node3D = a.n
	var me := _walker()
	var to := (me - n.position) * Vector3(1, 0, 1)
	var q := to.length()
	var sweep := 0.0
	var speed := 0.0
	var aim := n.rotation.y
	var rooted: bool = T.powers.on("hender")
	match a.state:
		"gaar":
			# Går rette strekninger, stanser og sikter til begge sider.
			if a.goal == Vector3.INF or ((a.goal - n.position) * Vector3(1, 0, 1)).length() < 1.5:
				a.goal = _spot(16.0)
				a.stop = 4.2
				Sfx.at("maaler_klikk", n, 2.0, 40.0)
			if a.stop > 0.0:
				a.stop -= dt
				sweep = sin((4.2 - a.stop) * 1.5) * 0.95
			elif a.goal != Vector3.INF:
				var g: Vector3 = (a.goal - n.position) * Vector3(1, 0, 1)
				aim = atan2(-g.x, -g.z)
				speed = 1.5
			var seen := _in_beam(a, q)
			a.seen = clampf(a.seen + (dt * 1.5 if seen else -dt * 0.7), 0.0, 1.0)
			if a.seen >= 1.0:
				a.state = "jager"
				a.lost = 0.0
				a.life = maxf(a.life, a.t + 35.0)
				Sfx.at("maaler_klikk", n, 9.0, 60.0)
				Sfx.play("sting", -6.0)
				T.scare.emit(0.6)
		"jager":
			aim = atan2(-to.x, -to.z)
			speed = 4.1
			var clear_sight: bool = not T.hidden() and (T.walker.lamp_on or q < 13.0)
			a.lost = 0.0 if clear_sight else a.lost + dt
			if a.lost > 3.5 or q > 48.0:
				a.state = "gaar"
				a.seen = 0.0
				a.goal = _spot(20.0)
			if q < 1.9:
				a.state = "maaler"
				a.stop = 1.6
				Sfx.play("maaler_klikk", 3.0)
				Sfx.play("sting")
				T.scare.emit(1.2)
				Game.sanity(-13.0)
				T.powers.measure(12.0)
				Game.pass_time(0.5)
				Game.message.emit("Den leser av deg, noterer og virker fornøyd.")
		"maaler":
			a.stop -= dt
			if a.stop < 0.0:
				a.state = "ferdig"
				a.life = a.t + 9.0
		"ferdig":
			aim = atan2(to.x, to.z)
			speed = 2.4
	if rooted: speed = 0.0
	n.rotation.y = lerp_angle(n.rotation.y, aim, 1.0 - exp(-dt * 3.0))
	if speed > 0.0:
		var f := -n.global_basis.z
		var p := n.position + f * speed * dt
		if Terrain.height(p.x, p.z) > 0.35: n.position = p
		elif a.state == "gaar": a.goal = Vector3.INF
	n.position.y = Terrain.height(n.position.x, n.position.z)
	if a.state == "ferdig": n.position.y -= smoothstep(a.life - 4.0, a.life, a.t) * 4.5
	if a.Head:
		a.Head.rotation.y = lerpf(a.Head.rotation.y, sweep, 1.0 - exp(-dt * 6.0))
		a.Head.rotation.x = lerpf(a.Head.rotation.x, clampf((me.y + 1.0 - n.position.y - 3.5) / maxf(q, 3.0), -0.5, 0.3) if a.state != "gaar" else -0.04, dt * 4.0)
	# Tre bein: ett om gangen, som et stativ noen flytter.
	for i in 3:
		var l: Node3D = a["Leg%d" % i]
		if l: l.rotation.x = sin(a.t * (2.2 + speed * 1.1) + i * TAU / 3.0) * 0.30 * clampf(speed, 0.0, 1.0)
	if a.ArmL: a.ArmL.rotation.x = 0.9 if a.state in ["jager", "maaler"] else 0.0
	a.spot.light_energy = 5.0 + 5.0 * a.seen
	if speed > 0.0 and fmod(a.t, 1.15) < dt: Sfx.at("wire" if randf() < 0.2 else "step_stone%d" % randi_range(1, 3), n, 0.0, 26.0)
	if a.state == "gaar": return clampf(0.75 - q / 45.0, 0.0, 0.45) + 0.4 * a.seen
	return 0.9 if a.state == "jager" else 0.2

func _in_beam(a: Dictionary, q: float) -> bool:
	if T.hidden() or q < 0.1: return false
	var still := Vector2(T.walker.velocity.x, T.walker.velocity.z).length() < 0.6
	# Lykta di synes langt. Uten lys og i ro må den nesten snuble i deg.
	var reach := BEAM * 1.25 if T.walker.lamp_on else (6.0 if still else 13.0)
	if q > reach: return false
	if T.walker.lamp_on and q < 9.0: return true
	var dir: Vector3 = (_walker() + Vector3(0, 1.2, 0) - a.eye.global_position).normalized()
	# Lykta di merkes også utenfor strålen, så lenge den ikke har ryggen til.
	return dir.dot(-a.eye.global_basis.z) > (0.35 if T.walker.lamp_on else 0.93)

# --- Gasten -------------------------------------------------------------------------------------
func _make_gast(a: Dictionary) -> void:
	var m := Models.make("gast", null, true)
	a.n.add_child(m)
	a.m = m
	_limbs(a, m, ["Head", "ArmL", "ArmR"])
	var l := OmniLight3D.new()
	l.light_color = Color("a8c8a8")
	l.omni_range = 5.0
	l.light_energy = 0.9
	l.position = Vector3(0, 1.6, -0.9)
	a.n.add_child(l)
	a.side = 1.0 if randf() < 0.5 else -1.0
	Sfx.at("gast_skrik", a.n, 2.0, 60.0)

func _do_gast(a: Dictionary, dt: float) -> float:
	var n: Node3D = a.n
	var me := _walker()
	var to := (me - n.position) * Vector3(1, 0, 1)
	var q := to.length()
	var dir := to.normalized()
	var lit: bool = T.walker.lamp_on
	var v := Vector3.ZERO
	if T.hidden() or a.t > a.life - 5.0: v = -dir * 3.0
	elif lit:
		# Lyset holder den ute. Den går rundt deg og venter.
		v = dir * clampf((q - 12.5) * 0.8, -4.5, 2.0) + dir.cross(Vector3.UP) * a.side * 1.3
		a.dim = a.get("dim", 0.0) + dt
		if a.dim > 16.0: a.t = maxf(a.t, a.life - 5.0)
	else:
		a.dim = 0.0
		v = dir * (2.1 + clampf(a.t * 0.045, 0.0, 1.5))
	if T.powers.on("hender"): v *= 0.1
	n.position += v * dt
	var gy := maxf(Terrain.height(n.position.x, n.position.z), 0.0)
	n.position.y = lerpf(n.position.y, gy + 0.18 + sin(a.t * 1.3) * 0.12, 1.0 - exp(-dt * 4.0))
	n.rotation.y = lerp_angle(n.rotation.y, atan2(-to.x, -to.z), 1.0 - exp(-dt * 4.0))
	a.m.rotation.x = -0.16 - 0.05 * sin(a.t * 0.9)
	a.m.scale = Vector3.ONE * smoothstep(0.0, 1.5, a.t) * (1.0 - smoothstep(a.life - 2.0, a.life, a.t)) + Vector3.ONE * 0.001
	if a.Head: a.Head.rotation = Vector3(0.1, 0, sin(a.t * 0.7) * 0.28)
	for s in ["ArmL", "ArmR"]:
		if a[s]: a[s].rotation.x = 0.15 + sin(a.t * 1.7 + (0.0 if s == "ArmL" else 1.4)) * 0.20 + (0.5 * clampf(1.0 - q / 7.0, 0.0, 1.0))
	if fmod(a.t, 9.0) < dt and a.t > 2.0: Sfx.at("gast_skrik" if randf() < 0.5 else "whisper%d" % randi_range(1, 4), n, 0.0, 45.0)
	if q < 1.5 and a.hp <= 0.0 and not lit and not T.hidden():
		a.hp = 1.0
		a.t = maxf(a.t, a.life - 2.0)
		Game.sanity(-17.0)
		Sfx.play("gast_skrik", 3.0)
		T.scare.emit(1.4)
		dark_t = 0.0
		_wait = 20.0
	return clampf(1.15 - q / 26.0, 0.0, 0.95) * (0.4 if lit else 1.0)

# --- Hendene i jorda --------------------------------------------------------------------------------
func _make_hender(a: Dictionary) -> void:
	a.hands = []
	a.life = 9.0
	for i in 6:
		var h := Models.make("haand", null, true)
		a.n.add_child(h)
		var an := i * TAU / 6.0 + randf_range(-0.3, 0.3)
		var r := randf_range(0.75, 1.5)
		var x: float = a.n.position.x + cos(an) * r
		var z: float = a.n.position.z + sin(an) * r
		h.position = Vector3(cos(an) * r, Terrain.height(x, z) - a.n.position.y, sin(an) * r)
		h.rotation.y = -an - PI * 0.5
		h.scale = Vector3.ONE * randf_range(0.5, 0.68)
		a.hands.append({"n": h, "y": h.position.y, "f": h.find_child("Fingre", true, false), "p": randf() * 6.0})
	_held = _walker()
	Sfx.play("step_grass1", 6.0, 0.5)
	Sfx.play("growl", -9.0, 1.3)
	T.scare.emit(0.7)

func _do_hender(a: Dictionary, dt: float) -> float:
	var up: float = smoothstep(0.0, 0.45, a.t) * smoothstep(a.life, a.life - 1.2, a.t)
	var me := _walker()
	var q: float = ((me - a.n.position) * Vector3(1, 0, 1)).length()
	for h in a.hands:
		h.n.position.y = h.y - 1.15 + 0.80 * up
		h.n.rotation.x = -0.35 * up + sin(a.t * 3.0 + h.p) * 0.12
		if h.f: h.f.rotation.x = -0.5 - 0.4 * sin(a.t * 4.0 + h.p)
	if q > 2.4: a.t = maxf(a.t, a.life - 1.2)
	elif up > 0.6:
		_drain_foot(dt)
	return 0.75 * up if q < 2.4 else 0.1

func _drain_foot(dt: float) -> void: Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 2.4)

## De holder igjen: du kommer løs ved å gå, men det går seigt.
func _physics_process(_d: float) -> void:
	if T.walker == null or not T.walker.active: return
	var p := T.walker.position
	if _held != Vector3.INF and _held.distance_to(p) < 1.0:
		for a in out:
			if a.id == "hender" and a.t < a.life - 1.2 and ((p - a.n.position) * Vector3(1, 0, 1)).length() < 2.2:
				var v := _held.lerp(p, 0.30)
				T.walker.position = Vector3(v.x, p.y, v.z)
	_held = T.walker.position
