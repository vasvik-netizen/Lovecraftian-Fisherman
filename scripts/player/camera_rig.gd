class_name CameraRig
extends Node3D
## Ett kamera for båt og gange, i første og tredje person.

var cam := Camera3D.new()
var boat: Boat
var walker: Walker
var mode := "menu"     # boat3, boat1, walk3, walk1, menu, free
var yaw := 0.0
var pitch := -0.25
var zoom := 12.0
var shake := 0.0
var idle := 0.0
var fov_kick := 0.0
var first_boat := false
var first_walk := false
var t := 0.0
var speaker := {}

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	process_priority = 10
	add_child(cam)
	cam.far = 1900.0
	cam.near = 0.12
	cam.fov = 62.0
	cam.make_current()

func set_mode(m: String) -> void:
	mode = m
	if m == "boat1":
		yaw = 0.0
		pitch = -0.06
	elif m == "boat3":
		yaw = boat.rotation.y
		pitch = -0.24

var _back := ""

## Rammer inn den du snakker med.
func talk(n: Dictionary) -> void:
	if _back == "": _back = mode
	mode = "talk"
	speaker = n
	var head: Vector3 = n.pos + Vector3(0, _head_y(n.node), 0)
	var v = walker.global_position - n.pos
	v.y = 0.0
	v = v.normalized() if v.length() > 0.1 else Vector3.FORWARD
	n.node.rotation.y = atan2(-v.x, -v.z)
	var want = head + v.rotated(Vector3.UP, 0.42) * 1.75 + Vector3(0, 0.12, 0)
	var q := PhysicsRayQueryParameters3D.create(head + v * 0.5, want)
	q.exclude = [walker.get_rid()]
	q.collision_mask = 1
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit: want = head + (hit.position - head) * 0.85
	want.y = maxf(want.y, _under(want) + 0.5)
	global_position = want
	look_at(head + Vector3(0, -0.24, 0), Vector3.UP)
	# Portrettet viser den som snakker. Da skal ikke figuren stå bak som en dobbeltgjenger.
	if Portrait.has(n.d): n.node.visible = false

func _head_y(n: Node3D) -> float:
	if n is Figur: return n.neck_y() + 0.05
	var h: Node3D = n.find_child("Head", true, false)
	return h.position.y + 0.05 if h else 1.42

func end_talk() -> void:
	if _back != "":
		mode = _back
		if speaker.has("d"): speaker.node.visible = Game.check(speaker.d.get("if"))
	_back = ""

func toggle() -> void:
	if mode.begins_with("boat"):
		first_boat = not first_boat
		set_mode("boat1" if first_boat else "boat3")
	elif mode.begins_with("walk"):
		first_walk = not first_walk
		mode = "walk1" if first_walk else "walk3"

func _unhandled_input(e: InputEvent) -> void:
	if get_tree().paused: return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_look(-e.relative * 0.0026)
	elif e.is_action_pressed("zoom"): zoom = 12.0 if zoom < 10.0 else (18.0 if zoom < 15.0 else 8.0)
	elif e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: zoom = maxf(6.0, zoom - 1.0)
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: zoom = minf(24.0, zoom + 1.0)

func _look(v: Vector2) -> void:
	v *= Settings.v.sens
	yaw += v.x
	pitch += v.y * (-1.0 if Settings.v.invert_y else 1.0)
	pitch = clampf(pitch, -1.3, 1.2 if mode.ends_with("1") else 0.35)
	if mode == "boat1": yaw = clampf(yaw, -2.6, 2.6)
	idle = 0.0

func _process(d: float) -> void:
	t += d
	shake = move_toward(shake, 0.0, d * 1.6)
	if not get_tree().paused and mode != "menu":
		var j := Pad.look()
		if j != Vector2.ZERO: _look(-j * d * 2.6 * Settings.v.pad_sens / Settings.v.sens)
	idle += d
	match mode:
		"boat3":
			# Kameraet legger seg rolig bak båten når musa er i ro.
			if idle > 2.5 and absf(boat.speed()) > 1.5: yaw = lerp_angle(yaw, boat.rotation.y, 1.0 - exp(-d * 0.9))
			var c := boat.global_position + Vector3(0, 2.6, 0)
			_orbit(c, zoom, d, 0.8)
		"boat1":
			var b := boat.global_transform
			global_position = b * boat.cam_first
			# Demp gyngingen litt, så ingen blir sjøsyke.
			var q := Quaternion.from_euler(Vector3(boat.rotation.x * 0.7, boat.rotation.y, boat.rotation.z * 0.6))
			global_basis = Basis(q) * Basis.from_euler(Vector3(pitch, yaw, 0))
		"walk3":
			var r := Basis(Vector3.UP, yaw).x
			_orbit(walker.global_position + Vector3(0, 1.65, 0) + r * 0.45, clampf(zoom * 0.33, 2.2, 6.5) if not walker.inside else clampf(zoom * 0.17, 1.3, 2.6), d, 0.35)
		"walk1":
			global_position = walker.global_position + Vector3(0, 1.62 + walker.model.position.y * 0.7, 0)
			global_basis = Basis.from_euler(Vector3(pitch, yaw, 0))
	if boat and boat.world and boat.world.sky: boat.world.sky.inside = mode == "boat1"
	if walker: walker.model.visible = mode != "walk1" and mode != "talk"
	if mode == "talk": walker.world._idle(speaker, t, global_position)
	cam.fov = lerpf(cam.fov, 62.0 + fov_kick, 1.0 - exp(-d * 4.0))
	var s := shake if Settings.v.shake else 0.0
	cam.position = Vector3(sin(t * 43.0), cos(t * 37.0), 0) * s * 0.12
	cam.rotation = Vector3(sin(t * 31.0), cos(t * 29.0), sin(t * 23.0)) * s * 0.02

## Bakken eller sjøen under kameraet. Inne i et rom tar veggene seg av det.
func _under(p: Vector3) -> float:
	return -1000.0 if walker.inside else maxf(Terrain.height(p.x, p.z), Ocean.height(p.x, p.z))

func _orbit(c: Vector3, dist: float, d: float, clear: float) -> void:
	var b := Basis.from_euler(Vector3(pitch, yaw, 0))
	var dir := b.z
	# Trekk kameraet inn hvis berg eller hus er i veien.
	var k := dist
	for i in range(1, 9):
		var p := c + dir * dist * i / 8.0
		if _under(p) + clear * 0.6 > p.y:
			k = dist * maxf(i - 1.0, 0.5) / 8.0
			break
	if mode == "walk3":
		var qy := PhysicsRayQueryParameters3D.create(c, c + dir * k)
		qy.exclude = [walker.get_rid()]
		qy.collision_mask = 1
		var hit := get_world_3d().direct_space_state.intersect_ray(qy)
		if hit: k = minf(k, maxf(0.5, c.distance_to(hit.position) - 0.25))
	var want := c + dir * k
	want.y = maxf(want.y, _under(want) + clear)
	global_position = want
	look_at(c, Vector3.UP)
