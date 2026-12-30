class_name Walker
extends CharacterBody3D
## Spilleren til fots. Terrenget sjekkes mot høydefeltet, bygninger med vanlig kollisjon.

var world: World
var active := false
var model: Node3D
var rig: CameraRig
var phase := 0.0
var step_acc := 0.0
var parts := {}
var lantern := OmniLight3D.new()
var lamp_on := false
var on_ground := true
var _near := []
var _near_at := Vector3.INF
var inside := false        # inne i et rom: golvet er modellen, ikke terrenget
var floor_y := -1000.0
var stone := false
var dry := Vector3.ZERO    # siste trygge sted

func _ready() -> void:
	motion_mode = CharacterBody3D.MOTION_MODE_GROUNDED
	floor_max_angle = deg_to_rad(52)
	floor_snap_length = 0.4
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.3
	cap.height = 1.7
	cs.shape = cap
	cs.position.y = 0.88
	add_child(cs)
	model = Models.make("fisher")
	add_child(model)
	for k in ["Head", "ArmL", "ArmR", "LegL", "LegR"]:
		var p: Node3D = model.find_child(k, true, false)
		if p: parts[k] = p
	lantern.position = Vector3(0.35, 1.2, -0.4)
	lantern.light_color = Color(1.0, 0.74, 0.44)
	lantern.omni_range = 13.0
	lantern.light_energy = 2.2
	add_child(lantern)

func _unhandled_input(e: InputEvent) -> void:
	if active and not get_tree().paused and e.is_action_pressed("lamp"):
		lamp_on = not lamp_on
		Sfx.play("ui_click")

func ground() -> float:
	return floor_y if inside else Terrain.height(position.x, position.z)

func _physics_process(d: float) -> void:
	visible = active
	lantern.visible = active and lamp_on
	if not active: return
	var inp := Vector2(Input.get_axis("left", "right"), Input.get_axis("back", "fwd"))
	if inp.length() > 1.0: inp = inp.normalized()
	var run := Pad.running(inp)
	var f := Vector3(-sin(rig.yaw), 0, -cos(rig.yaw))
	var r := Vector3(cos(rig.yaw), 0, -sin(rig.yaw))
	var want := (f * inp.y + r * inp.x) * (5.2 if run else 2.9) * (1.0 + 0.2 * Game.buff("bein"))
	var h := ground()
	# Bratt berg og dypt vann stopper deg.
	if want.length() > 0.1 and not inside:
		var ahead := position + want.normalized() * 0.7
		var ha := Terrain.height(ahead.x, ahead.z)
		if position.y < h + 0.3 and ha - h > 1.05: want = _slide(want)
		# Ikke gå på sjøen: prøv å følge kanten i stedet.
		if not _footing(want):
			var ok := Vector3.ZERO
			for a in [0.5, -0.5, 1.0, -1.0, 1.45, -1.45]:
				var alt := want.rotated(Vector3.UP, a) * 0.8
				if _footing(alt):
					ok = alt
					break
			want = ok
	var hv := Vector3(velocity.x, 0, velocity.z).lerp(want, 1.0 - exp(-d * 9.0))
	velocity = Vector3(hv.x, velocity.y - 20.0 * d, hv.z)
	if on_ground and velocity.y < 0.0: velocity.y = -1.0
	move_and_slide()
	h = ground()
	on_ground = is_on_floor()
	if position.y <= h + 0.02 or (on_ground and position.y < h + 0.15):
		position.y = lerpf(position.y, h, 0.6) if absf(position.y - h) < 0.4 else h
		velocity.y = 0.0
		on_ground = true
	if inside or h > 0.0 or (on_ground and position.y > 0.6): dry = position
	elif position.y < -0.62:   # dypere enn man kan vade ut av (se _footing)
		Sfx.play("splash")
		position = dry + Vector3(0, 0.3, 0)
		velocity = Vector3.ZERO
	if _near_at.distance_to(position) > 8.0:
		_near_at = position
		var me := Vector2(position.x, position.z)
		_near = [] if inside else world.trunks.filter(func(t): return t[0].distance_squared_to(me) < 196.0)
	for t in _near:
		var dx: float = position.x - t[0].x
		var dz: float = position.z - t[0].y
		var rr: float = t[1] + 0.3
		if absf(dx) < rr and absf(dz) < rr:
			var v := Vector2(dx, dz)
			if v.length() < rr and v.length() > 0.01:
				v = v.normalized() * rr
				position.x = t[0].x + v.x
				position.z = t[0].y + v.y
	_animate(d, Vector2(velocity.x, velocity.z).length())

## Er det land eller kai et skritt fram?
func _footing(want: Vector3) -> bool:
	var p := position + want.normalized() * 0.55
	if Terrain.height(p.x, p.z) > -0.6: return true
	var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 1.2, 0), p + Vector3(0, -1.2, 0))
	q.exclude = [get_rid()]
	return not get_world_3d().direct_space_state.intersect_ray(q).is_empty()

func _slide(want: Vector3) -> Vector3:
	var g := Terrain.slope(position.x, position.z)
	var n := Vector3(-g.x, 0, -g.y).normalized()
	return want - n * minf(0.0, want.dot(n))

func _animate(d: float, sp: float) -> void:
	if sp > 0.3 and rig.mode != "walk1":
		model.rotation.y = lerp_angle(model.rotation.y, atan2(-velocity.x, -velocity.z), 1.0 - exp(-d * 10.0))
	phase += sp * d * 2.3
	var a := clampf(sp / 3.0, 0.0, 1.0) * 0.42
	var s := sin(phase)
	if parts.has("LegL"):
		parts.LegL.rotation.x = s * a
		parts.LegR.rotation.x = -s * a
	if parts.has("ArmL"):
		parts.ArmL.rotation.x = -s * a * 0.9
		parts.ArmR.rotation.x = 0.9 if lamp_on else s * a * 0.9
	model.position.y = absf(cos(phase)) * 0.045 * a * 2.0
	step_acc += sp * d
	if step_acc > 1.45 and on_ground:
		step_acc = 0.0
		var wood := not stone if inside else position.y > ground() + 0.12
		var rock: bool = inside or Terrain.slope(position.x, position.z).length() > 0.5 or position.y < 1.4
		Sfx.one_of("step_wood" if wood else ("step_stone" if rock else "step_grass"), 3, -7.0)

func place(p: Vector3, yaw: float) -> void:
	position = p
	dry = p
	velocity = Vector3.ZERO
	_near_at = Vector3.INF
	model.rotation.y = yaw
	rig.yaw = yaw
