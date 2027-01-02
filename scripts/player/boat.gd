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
var wake := MeshInstance3D.new()
var trail := []          # [punkt, fart, alder]
var _drop := 0.0
var smoke := CPUParticles3D.new()
var tilt := Vector2.ZERO
var tilt_v := Vector2.ZERO      # hvor fort hun stamper og ruller
var pitch_acc := 0.0
var roll_acc := 0.0
var heave := 0.0                # fart opp og ned
var last := 0.0                 # hvor full lasta er, 0 til 1
var anker := Vector3.INF        # der hun ligger når ingen er om bord
var anker_yaw := 0.0
var _flate := 0.0
var _slamp := 0.0
var _veid := 0.0
var hit_cd := 0.0
var aground := false
var _warned := false
var tow_k := 1.0             # trålen bremser
var tow := Vector3.ZERO     # det som drar i vaieren
var vifte := MeshInstance3D.new()   # lyset i lufta foran lyskasteren
var detail := BoatDetail.new()   # oppgraderinger, styrhus, hender og figuren om bord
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
	_lysvifte()
	omni.position = lp + Vector3(0, 0.3, 0)
	omni.light_color = Color(1.0, 0.7, 0.4)
	omni.omni_range = 11.0
	add_child(omni)
	_particles()
	detail.boat = self
	add_child(detail)
	_skrog()

func _lysvifte() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for w in [Vector3(0.42, 0, 0), Vector3(0.22, 0, 0)]:
		for v in [[-w * 0.3, 0.0, 0.0], [w * 0.3, 1.0, 0.0], [w + Vector3(0, 0, -1), 1.0, 1.0], [-w * 0.3, 0.0, 0.0], [w + Vector3(0, 0, -1), 1.0, 1.0], [-w + Vector3(0, 0, -1), 0.0, 1.0]]:
			st.set_uv(Vector2(v[1], v[2]))
			st.add_vertex(v[0])
	vifte.mesh = st.commit()
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/beam.gdshader")
	m.set_shader_parameter("col", spot.light_color)
	vifte.material_override = m
	vifte.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	spot.add_child(vifte)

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
	var sc := Curve.new()
	sc.max_value = 3.0
	sc.add_point(Vector2(0, 0.5))
	sc.add_point(Vector2(1, 2.8))
	var wm := ShaderMaterial.new()
	wm.shader = load("res://shaders/wake.gdshader")
	wm.set_shader_parameter("noise", Models.noise)
	wm.set_shader_parameter("malt", Models.malt)
	wake.mesh = ImmediateMesh.new()
	wake.material_override = wm
	wake.top_level = true
	wake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wake.custom_aabb = AABB(Vector3(-2000, -20, -2000), Vector3(4000, 40, 4000))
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
	smoke.position = e.position if e else Vector3(0.5, 3.4, 1.8)
	add_child(smoke)

func speed() -> float:
	return vel.dot(-global_basis.z)

func place(p: Vector3, yaw: float) -> void:
	position = p
	tilt = Vector2.ZERO
	tilt_v = Vector2.ZERO
	heave = 0.0
	anker = Vector3.INF
	trail.clear()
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
	if e.is_action_pressed("gear_up") and not e.is_echo(): _gear(gear + 1)
	elif e.is_action_pressed("gear_down") and not e.is_echo(): _gear(gear - 1)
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
	_veid -= d
	if _veid <= 0.0:
		_veid = 1.0
		last = _fylt()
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
	top *= tow_k
	vel += tow * d
	var fwd := Vector3(-sin(rotation.y), 0, -cos(rotation.y))
	var right := Vector3(cos(rotation.y), 0, -sin(rotation.y))
	var vf := vel.dot(fwd)
	var vs := vel.dot(right)
	# Skyvekraft mot fart: bremses mye mer sidelengs enn framover.
	# Full last gjør henne tyngre å få opp i fart, og tyngre å stanse.
	vf += (power * top - vf) * d * (0.42 if absf(power) > 0.05 else 0.28) / (1.0 + last * 0.30)
	vs -= vs * d * 1.5
	vel = fwd * vf + right * vs
	_naturen(d, fwd, right)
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
	_wake(d, fwd, vf)
	smoke.emitting = absf(power) > 0.05 and not dry
	spot.visible = lamp_on
	omni.visible = lamp_on or (Game.playing and world and world.sky.light_level < 0.6)
	omni.light_energy = 3.2 if lamp_on else 1.2
	spot.spot_range = Game.up("light") * 1.25 if Game.playing else 40.0
	if world and world.sky and world.sky.ocean:
		var om: ShaderMaterial = world.sky.ocean.mat
		var mork: float = 1.0 - world.sky.light_level
		var fr := -spot.global_basis.z
		var gp := spot.global_position
		om.set_shader_parameter("kaster", Vector4(gp.x, gp.y, gp.z, (0.25 + 0.75 * mork) if lamp_on else 0.0))
		om.set_shader_parameter("kaster_ret", Vector4(fr.x, fr.y, fr.z, spot.spot_range * 1.1))
		if lamp_on:
			var l := spot.spot_range * 0.75
			vifte.scale = Vector3(l * 0.8, 1.0, l)
			(vifte.material_override as ShaderMaterial).set_shader_parameter("power", mork * clampf(0.16 + world.sky.env.fog_density * 22.0, 0.16, 0.40))
	var eng: float = 0.0 if dry else (0.28 + absf(power) * 0.5)
	Sfx.loop("engine", eng * (1.0 if active else 0.0), 0.75 + absf(power) * 0.75)
	if randf() < d * 0.035 * (1.0 + Ocean.amp) and active: Sfx.one_of("creak", 3)

## Skumstripa bak båten. Den brer seg ut og blekner.
func _wake(d: float, fwd: Vector3, vf: float) -> void:
	_drop -= d
	if _drop <= 0.0:
		_drop = 0.22
		trail.push_front([position - fwd * 4.0, clampf(vf / 7.0, 0.0, 1.0), 0.0])
		if trail.size() > 34: trail.pop_back()
	var im: ImmediateMesh = wake.mesh
	im.clear_surfaces()
	wake.global_transform = Transform3D.IDENTITY
	for p in trail: p[2] += d
	if trail.size() < 3: return
	_baug(im, fwd, clampf((vf - 0.8) / 5.5, 0.0, 1.0))
	(wake.material_override as ShaderMaterial).set_shader_parameter("light", 0.11 + 0.69 * world.sky.light_level if world else 0.8)
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in range(-1, trail.size()):
		var p: Vector3 = trail[i][0] if i >= 0 else position - fwd * 3.6
		var next: Vector3 = trail[i + 1][0] if i + 1 < trail.size() else p
		var v := p - next
		v.y = 0.0
		var side := (v.normalized() if v.length() > 0.02 else fwd).cross(Vector3.UP)
		var age: float = trail[i][2] if i >= 0 else 0.0
		var w := 1.25 + age * 0.85
		var a: float = (trail[i][1] if i >= 0 else clampf(vf / 7.0, 0.0, 1.0)) * (1.0 - clampf(age / 7.4, 0.0, 1.0))
		for s in [-1.0, 1.0]:
			var q: Vector3 = p + side * w * s
			q.y = Ocean.height(q.x, q.z) + 0.14 + age * 0.02
			im.surface_set_color(Color(1, 1, 1, a))
			im.surface_set_uv(Vector2(s, age))
			im.surface_set_uv2(Vector2.ZERO)
			im.surface_add_vertex(q)
	im.surface_end()

## Baugbølga: skum som skjæres opp i stevnen og glir bakover langs begge sidene.
func _baug(im: ImmediateMesh, fwd: Vector3, k: float) -> void:
	if k <= 0.02: return
	var right := Vector3(-fwd.z, 0, fwd.x)
	for s in [-1.0, 1.0]:
		im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for i in 9:
			var f := i / 8.0
			var inn := 1.45 * sin(minf(f * 1.9, 1.0) * PI * 0.5)     # følger skroget
			var ut := inn + 0.35 + f * (0.9 + 1.5 * k)
			for u in 2:
				var q: Vector3 = position + fwd * lerpf(4.5, -4.6, f) + right * s * (ut if u else maxf(inn - 0.25, 0.0))
				q.y = Ocean.height(q.x, q.z) + 0.10 + (0.30 * k * (1.0 - f) * (1.0 - f) if u == 0 else 0.0)
				im.surface_set_color(Color(1, 1, 1, k))
				im.surface_set_uv(Vector2(u, f))
				im.surface_set_uv2(Vector2(1, 0))
				im.surface_add_vertex(q)
		im.surface_end()

## Vekta av fangsten, 1 er tungt lastet.
func _fylt() -> float:
	var kg := 0.0
	for c in Game.S.get("cargo", []): kg += float(c.get("kg", 0.0))
	return clampf(kg / 260.0, 0.0, 1.0)

## Skroget som løse ting i sjøen støter mot.
func _skrog() -> void:
	var b := AnimatableBody3D.new()
	b.sync_to_physics = false
	b.collision_layer = Fysikk.SKROG
	b.collision_mask = 0
	var c := CollisionShape3D.new()
	var f := ConvexPolygonShape3D.new()
	f.points = PackedVector3Array([Vector3(0, 1.4, -4.6), Vector3(0, -0.5, -3.6), Vector3(-1.35, 1.1, -1.6), Vector3(1.35, 1.1, -1.6), Vector3(-1.45, 1.0, 3.0), Vector3(1.45, 1.0, 3.0),
		Vector3(-1.1, 1.0, 4.5), Vector3(1.1, 1.0, 4.5), Vector3(-0.9, -0.7, 3.8), Vector3(0.9, -0.7, 3.8), Vector3(-0.9, -0.7, -1.0), Vector3(0.9, -0.7, -1.0)])
	c.shape = f
	b.add_child(c)
	add_child(b)

## Vind og sjø skyver på skroget. Uten noen om bord holder fortøyning eller anker henne på plass.
func _naturen(d: float, fwd: Vector3, right: Vector3) -> void:
	if active and not fishing:
		anker = Vector3.INF
		if not Game.playing or world.threats.in_harbor(position, 110.0): return
		var v := Fysikk.vind
		# Mest tak i siden, minst rett forfra. I lette vinder merkes det knapt.
		vel += (fwd * v.dot(fwd) * 0.45 + right * v.dot(right)) * v.length() * 0.0011 * d
		# Nedover bølga går det av seg selv, oppover må maskina arbeide.
		vel += fwd * -sin(tilt.x) * Fysikk.G * 0.16 * d
		return
	if anker.distance_to(position) > 8.0:      # også når ankeret ikke er satt
		anker = position
		anker_yaw = rotation.y
	var til := (anker - position) * Vector3(1, 0, 1)
	var v2 := Fysikk.vind * (0.25 if fishing else 1.0)
	vel += (til * 0.9 - vel * 0.7 + v2 * v2.length() * 0.0016) * d
	yaw_rate += angle_difference(rotation.y, anker_yaw) * 0.5 * d

## Hiv, stamp og rulling som en tung kropp i sjøen: oppdrifta er ei fjær, og farten hun har, bærer henne forbi likevekta.
func _float(d: float, fwd: Vector3, right: Vector3, vf: float) -> void:
	var p := position
	var b := Ocean.height(p.x + fwd.x * 3.4, p.z + fwd.z * 3.4)
	var s := Ocean.height(p.x - fwd.x * 3.4, p.z - fwd.z * 3.4)
	var l := Ocean.height(p.x - right.x * 1.3, p.z - right.z * 1.3)
	var r := Ocean.height(p.x + right.x * 1.3, p.z + right.z * 1.3)
	var h := (b + s + l + r) * 0.25
	var stig := clampf((h - _flate) / maxf(d, 0.001), -3.0, 3.0)
	_flate = h
	if absf(position.y - h) > 4.0: position.y = h     # flyttet hit nå
	_slamp -= d
	var tung := 1.0 + last * 0.30
	var v := Fysikk.vind if Game.playing else Vector3.ZERO
	var le := 0.35 if world and world.threats and world.threats.in_harbor(position, 110.0) else 1.0
	var heel := -v.dot(right) * v.length() * 0.00035 * le
	var want := Vector2(atan2(b - s, 6.8) + vf * 0.009 * maxf(power, 0.0), atan2(r - l, 2.6) * 0.7 + yaw_rate * vf * 0.05 + heel)
	var n := maxi(1, ceili(d / 0.017))
	var dt := minf(d, 0.1) / n
	for i in n:
		var dyp := h + 0.05 - last * 0.14 - position.y
		var opp := dyp * 16.0 / tung - (heave - stig) * 3.6
		if dyp < -0.30: opp = maxf(opp, -Fysikk.G)     # kjølen er ute av sjøen, bare tyngden drar
		var falt := heave - stig
		heave += opp * dt
		position.y += heave * dt
		if falt < -1.5 and dyp > -0.12 and dyp < 0.25 and _slamp <= 0.0 and active: _smell(-falt)
		pitch_acc = ((want.x - tilt.x) * 9.5 - tilt_v.x * 2.6) / tung
		roll_acc = ((want.y - tilt.y) * 6.2 - tilt_v.y * 1.5) / tung
		tilt_v += Vector2(pitch_acc, roll_acc) * dt
		tilt += tilt_v * dt
	tilt = tilt.clamp(Vector2(-0.5, -0.55), Vector2(0.5, 0.55))
	rotation.x = tilt.x
	rotation.z = tilt.y

## Baugen slår ned i ei bølge.
func _smell(k: float) -> void:
	_slamp = 1.6
	k = clampf((k - 1.2) * 0.8, 0.2, 1.0)
	var f := -global_basis.z
	for s in [-1.0, 1.0]: world.fysikk.plask(position + f * 3.9 + global_basis.x * s * 0.9 + Vector3(0, 0.3, 0), 0.5 + k)
	vel *= 1.0 - 0.10 * k
	bumped.emit(0.18 * k)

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
