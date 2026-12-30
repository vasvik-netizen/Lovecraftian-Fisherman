class_name Boat
extends Node3D
## Terna. Maskintelegraf, ror, treghet, bølger, drivstoff og skrog.

const STEPS := [-0.45, 0.0, 0.3, 0.62, 1.0]
const NAMES := ["Bakk", "Stopp", "Sakte", "Halv", "Full"]
var world: World
var active := false
var gear := 1
var power := 0.0
var rudder := 0.0
var vel := Vector3.ZERO
var yaw_rate := 0.0
var lamp_on := false
var fishing := false
var model: Node3D
var spot := SpotLight3D.new()
var omni := OmniLight3D.new()
var wheel: Node3D
var prop: Node3D
var rod: Node3D
var cam_first := Vector3(0, 2.35, 1.2)
var wake := CPUParticles3D.new()
var smoke := CPUParticles3D.new()
var tilt := Vector2.ZERO
var hit_cd := 0.0
var aground := false
var _warned := false
signal bumped(power: float)

func _ready() -> void:
	model = Models.make("boat")
	add_child(model)
	wheel = model.find_child("Wheel", true, false)
	prop = model.find_child("Propeller", true, false)
	rod = model.find_child("Rod", true, false)
	var c: Node3D = model.find_child("CamFirst", true, false)
	if c: cam_first = c.position
	var l: Node3D = model.find_child("Lamp", true, false)
	var lp := l.position if l else Vector3(0, 4, -0.5)
	spot.position = Vector3(0, 3.4, -1.6)
	spot.rotation.x = -0.16
	spot.spot_angle = 34.0
	spot.spot_attenuation = 0.9
	spot.light_color = Color(1.0, 0.86, 0.62)
	spot.light_energy = 12.0
	add_child(spot)
	omni.position = lp + Vector3(0, 0.3, 0)
	omni.light_color = Color(1.0, 0.7, 0.4)
	omni.omni_range = 11.0
	add_child(omni)
	_particles()

func _particles() -> void:
	var q := QuadMesh.new()
	q.size = Vector2(1.0, 1.0)
	q.orientation = PlaneMesh.FACE_Y
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	var g := GradientTexture2D.new()
	g.fill = GradientTexture2D.FILL_RADIAL
	g.fill_from = Vector2(0.5, 0.5)
	g.fill_to = Vector2(0.5, 0.0)
	var gr := Gradient.new()
	gr.set_color(0, Color(1, 1, 1, 0.3))
	gr.set_color(1, Color(1, 1, 1, 0))
	g.gradient = gr
	g.width = 64
	g.height = 64
	m.albedo_texture = g
	q.material = m
	wake.mesh = q
	wake.amount = [70, 150, 220][Settings.q()]
	wake.lifetime = 5.0
	wake.local_coords = false
	wake.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	wake.emission_box_extents = Vector3(1.1, 0.02, 0.8)
	wake.gravity = Vector3.ZERO
	wake.spread = 90.0
	wake.flatness = 1.0
	wake.initial_velocity_min = 0.1
	wake.initial_velocity_max = 0.7
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.5))
	sc.add_point(Vector2(1, 2.8))
	sc.max_value = 3.0
	wake.scale_amount_curve = sc
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.85, 0.92, 0.9, 0.75))
	ramp.set_color(1, Color(0.7, 0.8, 0.8, 0.0))
	wake.color_ramp = ramp
	wake.position = Vector3(0, 0.22, 4.4)
	add_child(wake)
	var e: Node3D = model.find_child("Exhaust", true, false)
	var sq := QuadMesh.new()
	sq.size = Vector2(0.5, 0.5)
	var sm: StandardMaterial3D = m.duplicate()
	sm.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	sq.material = sm
	smoke.mesh = sq
	smoke.amount = 14
	smoke.lifetime = 2.2
	smoke.local_coords = false
	smoke.direction = Vector3.UP
	smoke.spread = 14.0
	smoke.gravity = Vector3(0.5, 0.4, 0)
	smoke.initial_velocity_min = 0.6
	smoke.initial_velocity_max = 1.0
	smoke.scale_amount_curve = sc
	var ramp2 := Gradient.new()
	ramp2.set_color(0, Color(0.16, 0.16, 0.17, 0.5))
	ramp2.set_color(1, Color(0.3, 0.3, 0.32, 0.0))
	smoke.color_ramp = ramp2
	smoke.emitting = false
	wake.emitting = false
	smoke.position = e.position if e else Vector3(0.5, 3.4, 1.8)
	add_child(smoke)

func speed() -> float:
	return vel.dot(-global_basis.z)

func place(p: Vector3, yaw: float) -> void:
	position = p
	rotation = Vector3(0, yaw, 0)
	vel = Vector3.ZERO
	yaw_rate = 0.0
	gear = 1
	power = 0.0

func hit(dmg: float, push: Vector3) -> void:
	vel += push
	if hit_cd > 0.0: return
	hit_cd = 1.0
	Game.S.hull = maxf(0.0, Game.S.hull - dmg)
	Sfx.play("bump", clampf(dmg - 14.0, -10.0, 2.0))
	bumped.emit(clampf(dmg / 15.0, 0.2, 1.5))
	if Game.S.hull <= 0.0: Game.faint("hull")

func _unhandled_input(e: InputEvent) -> void:
	if not active or fishing or get_tree().paused: return
	if e.is_action_pressed("fwd") and not e.is_echo(): _gear(gear + 1)
	elif e.is_action_pressed("back") and not e.is_echo(): _gear(gear - 1)
	elif e.is_action_pressed("stop"): _gear(1)
	elif e.is_action_pressed("horn"): world.threats.horn()
	if e.is_action_pressed("lamp"):
		lamp_on = not lamp_on
		Sfx.play("ui_click")

func _gear(g: int) -> void:
	g = clampi(g, 0, 4)
	if g != gear:
		gear = g
		Sfx.play("ui_click", 2.0, 0.6)

func _process(d: float) -> void:
	hit_cd -= d
	if fishing: gear = 1
	var steer := Input.get_axis("right", "left") if active and not fishing and not get_tree().paused else 0.0
	rudder = move_toward(rudder, steer, d * 1.6)
	power = move_toward(power, STEPS[gear], d * 0.5)
	var dry: bool = Game.S.get("fuel", 100.0) <= 0.0
	var top := Game.up("engine") if Game.playing else 6.0
	if dry:
		top = 1.6   # ror for årene
		if not _warned and gear != 1 and active:
			_warned = true
			Game.message.emit("Tom tank. Du ror videre for årene.")
	else: _warned = false
	var fwd := Vector3(-sin(rotation.y), 0, -cos(rotation.y))
	var right := Vector3(cos(rotation.y), 0, -sin(rotation.y))
	var vf := vel.dot(fwd)
	var vs := vel.dot(right)
	# Skyvekraft mot fart: bremses mye mer sidelengs enn framover.
	vf += (power * top - vf) * d * (0.42 if absf(power) > 0.05 else 0.28)
	vs -= vs * d * 1.5
	vel = fwd * vf + right * vs
	var bite := clampf(vf / 4.0, -1.0, 1.0) * 0.75 + (0.16 * absf(power))
	yaw_rate = lerpf(yaw_rate, rudder * bite, 1.0 - exp(-d * 1.7))
	rotation.y += yaw_rate * d
	position.x = clampf(position.x + vel.x * d, -1540.0, 1540.0)
	position.z = clampf(position.z + vel.z * d, -1540.0, 1540.0)
	if active: _collide(fwd, right)
	_float(d, fwd, right, vf)
	if active and not dry and Game.playing: Game.S.fuel = maxf(0.0, Game.S.fuel - absf(power) * d * 0.055 * (top / 6.5) ** 0.5)
	if wheel: wheel.rotation.z = rudder * 2.2
	if prop: prop.rotation.z += power * d * 22.0
	wake.emitting = absf(vf) > 0.9
	wake.color = Color(1, 1, 1, clampf(absf(vf) / 6.0, 0.2, 1.0)) * (0.3 + 0.7 * world.sky.light_level if world else 1.0)
	smoke.emitting = absf(power) > 0.05 and not dry
	spot.visible = lamp_on
	omni.visible = lamp_on or (Game.playing and world and world.sky.light_level < 0.6)
	omni.light_energy = 1.6 if lamp_on else 0.7
	spot.spot_range = Game.up("light") * 1.25 if Game.playing else 40.0
	var eng: float = 0.0 if dry else (0.28 + absf(power) * 0.5)
	Sfx.loop("engine", eng * (1.0 if active else 0.0), 0.75 + absf(power) * 0.75)
	if randf() < d * 0.035 * (1.0 + Ocean.amp) and active: Sfx.one_of("creak", 3)

func _float(d: float, fwd: Vector3, right: Vector3, vf: float) -> void:
	var p := position
	var b := Ocean.height(p.x + fwd.x * 3.4, p.z + fwd.z * 3.4)
	var s := Ocean.height(p.x - fwd.x * 3.4, p.z - fwd.z * 3.4)
	var l := Ocean.height(p.x - right.x * 1.3, p.z - right.z * 1.3)
	var r := Ocean.height(p.x + right.x * 1.3, p.z + right.z * 1.3)
	position.y = lerpf(position.y, (b + s + l + r) * 0.25 + 0.05, 1.0 - exp(-d * 5.0))
	var want := Vector2(atan2(b - s, 6.8) + vf * 0.009 * maxf(power, 0.0), atan2(r - l, 2.6) * 0.7 + yaw_rate * vf * 0.05)
	tilt = tilt.lerp(want, 1.0 - exp(-d * 3.2))
	rotation.x = tilt.x
	rotation.z = tilt.y

func _collide(fwd: Vector3, right: Vector3) -> void:
	aground = false
	for o in [fwd * 4.2, fwd * 2.5 + right * 1.2, fwd * 2.5 - right * 1.2, right * 1.4, -right * 1.4, -fwd * 4.0]:
		var q: Vector3 = position + o
		var h := Terrain.height(q.x, q.z)
		if h > -0.75:
			var g := Terrain.slope(q.x, q.z)
			var out := Vector3(-g.x, 0, -g.y).normalized()
			var into := -vel.dot(out)
			position += out * 0.10
			if into > 0.0:
				vel += out * into * 1.25
				if into > 1.6: hit(into * 3.2, Vector3.ZERO)
			aground = true
	for o in world.obstacles:
		var c: Vector2 = o[0]
		if absf(c.x - position.x) > 16.0 or absf(c.y - position.z) > 16.0: continue
		for k in [-3.0, 0.0, 3.0]:
			var q2: Vector3 = position + fwd * k
			var v := Vector2(q2.x, q2.z) - c
			var gap: float = v.length() - o[1] - 1.35
			if gap < 0.0:
				var n2 := v.normalized()
				var n := Vector3(n2.x, 0, n2.y)
				position += n * minf(-gap, 0.25)
				var into := -vel.dot(n)
				if into > 0.0:
					vel += n * into * 1.2
					if into > 1.6: hit(into * 3.0, Vector3.ZERO)

## Nærmeste punkt i land man kan hoppe ut på, eller null.
func landing() -> Variant:
	for r in [5.0, 8.0, 12.0, 16.0, 20.0]:
		for i in 16:
			var a := i * TAU / 16.0
			var x: float = position.x + cos(a) * r
			var z: float = position.z + sin(a) * r
			var h := Terrain.height(x, z)
			if h > 0.45 and h < 3.5 and Terrain.slope(x, z).length() < 1.0: return Vector3(x, h, z)
	return null
