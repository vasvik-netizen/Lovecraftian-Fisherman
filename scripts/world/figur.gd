class_name Figur
extends Node3D
## En person med skjelett. Den som eier figuren sier hva den gjør (gait, walk, look, sit), resten rører seg av seg selv:
## pust, tyngde fra fot til fot, blikk og blunk. Langt unna og på Lav regnes stillingen sjeldnere.

const B := {"Hips": 0, "Chest": 1, "Head": 2, "ArmL": 3, "ForeL": 4, "HandL": 5, "ArmR": 6, "ForeR": 7, "HandR": 8, "LegL": 9, "ShinL": 10, "LegR": 11, "ShinR": 12}
static var _info := {}

var sk: Skeleton3D
var mat: ShaderMaterial
var still := false          # rører seg ikke av seg selv (de som er beskrevet, ikke født)
var gait := 0.0             # fase i gangen, 2 PI er to skritt
var walk := 0.0             # 0 står, 1 går
var stride := 0.42          # utslag i hofta
var run := 0.0
var look := Vector3.INF     # punkt i verden å se på, INF er ingen
var sit := false
var arm_l: Variant = null   # fast vinkel framover for armen, eller null
var arm_r: Variant = null
var neck: Variant = null    # hodet låst i en vinkel, også lenger enn en nakke rekker
var ph := randf() * 60.0
var bound := false          # hendene er sammen eller holder noe som står på bakken
var lean := 0.0
var _t := 0.0
var _acc := 0.0
var _n := randi() % 8
var _yaw := 0.0
var _pitch := 0.0
var _glance := 0.0
var _next := 0.0
var _blink := randf() * 4.0
var _hip := Vector3.ZERO
var _swing := {"L": 1.0, "R": 1.0}   # hevede armer svinger mindre
var _sit := 0.0

func setup(id: String, body: Node3D, m: ShaderMaterial) -> void:
	add_child(body)
	mat = m
	sk = body.find_children("*", "Skeleton3D", true, false)[0]
	if _info.is_empty(): _info = JSON.parse_string(FileAccess.get_file_as_string("res://assets/folk/folk.json"))
	bound = _info.get(id, {}).get("bundet", false) or _info.get(id, {}).get("folger", false)
	_hip = sk.get_bone_rest(0).origin
	for k in _swing: _swing[k] = clampf(-sk.get_bone_rest(B["Hand" + k]).origin.normalized().y * 1.2, 0.18, 1.0)

## Høyden på nakken, til kameraet.
func neck_y() -> float:
	return sk.get_bone_global_rest(2).origin.y

func _ready() -> void:
	Settings.changed.connect(_detail)
	_detail()
	pose(1.0)

## Færre trekanter på avstand på Lav og Middels.
func _detail() -> void:
	for mi: MeshInstance3D in Models.meshes(sk): mi.lod_bias = [0.3, 0.7, 1.0][Settings.q()]

func _process(dt: float) -> void:
	_t += dt
	_acc += dt
	_n += 1
	if not is_visible_in_tree(): return
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var d := cam.global_position.distance_to(global_position)
	var every := 1 if d < 10.0 else (3 if d < 24.0 else (6 if d < 45.0 else 30))
	if walk > 0.05 and every > 3: every = 3 if d < 60.0 else 8
	if Settings.q() == 0: every *= 2
	if _n % every: return
	pose(_acc)
	_acc = 0.0

func _bone(n: String, r: Vector3) -> void:
	sk.set_bone_pose_rotation(B[n], Quaternion.from_euler(r))

func pose(dt: float) -> void:
	var t := _t + ph
	var a := walk
	var s := sin(gait)
	var life := 0.0 if still else 1.0
	var calm := (1.0 - a) * life
	_sit = 1.0 if sit else 0.0
	# Tyngden ligger på den ene foten, og flyttes av og til.
	var w := clampf(2.4 * sin(t * 0.19) + 0.7 * sin(t * 0.083 + 1.0), -1.0, 1.0) * (1.0 - a) * (1.0 - _sit) * (1.0 if life > 0.0 else 0.0)
	var dx := w * 0.024
	var breath := sin(t * 1.55) * life
	var hz := -w * 0.030
	sk.set_bone_pose_position(0, _hip + Vector3(dx - s * 0.012 * a, -0.006 * absf(w) - a * stride * (0.075 - 0.085 * absf(cos(gait))), 0.0))
	_bone("Hips", Vector3(-lean * 0.4, s * 0.09 * a, hz + s * 0.02 * a))
	_bone("Chest", Vector3(breath * 0.012 - lean - 0.05 * a - 0.12 * run * a, -s * 0.20 * a + sin(t * 0.23) * 0.035 * calm, -hz * 1.7 + sin(t * 0.31) * 0.010 * calm))
	for k in ["L", "R"]:
		var o: float = 1.0 if k == "L" else -1.0
		var free: float = clampf(-w * o, 0.0, 1.0)      # L er på minussida
		var th := o * s * stride * a + free * 0.10
		var kn: float = pow(maxf(0.0, o * cos(gait)), 1.5) * (0.75 + 0.75 * run) * a + 0.06 * a + free * 0.19
		if sit:
			th = 1.42
			kn = 1.42
		_bone("Leg" + k, Vector3(th, 0, -dx / _hip.y - hz))
		_bone("Shin" + k, Vector3(-kn, 0, 0))
		var fix: Variant = arm_l if k == "L" else arm_r
		if fix != null:
			_bone("Arm" + k, Vector3(fix, 0, 0))
			_bone("Fore" + k, Vector3(0.12, 0, 0))
		elif bound:
			_bone("Arm" + k, Vector3(-breath * 0.008, 0, 0))
			_bone("Fore" + k, Vector3.ZERO)
		else:
			var sw: float = -o * s * (0.40 + 0.35 * run) * a * _swing[k]
			_bone("Arm" + k, Vector3(sw + sin(t * 0.83 + o) * 0.022 * calm, 0, o * -0.012 * (breath + 1.0) - hz * 0.8))
			_bone("Fore" + k, Vector3(maxf(0.0, sw) * 0.55 + 0.7 * run * a * _swing[k] + (0.03 + 0.03 * sin(t * 0.57 + o * 2.0)) * calm, 0, 0))
	# Blikket: hodet først, kroppen etter.
	var wy := 0.0
	var wp := 0.0
	if look.is_finite():
		var l := global_basis.inverse() * (look - global_position - Vector3(0, _hip.y * 1.85 * global_basis.y.length(), 0))
		wy = atan2(-l.x, -l.z)
		wp = clampf(atan2(l.y, Vector2(l.x, l.z).length()), -0.35, 0.35)
		if absf(wy) > 1.9: wy = 0.0
		wy = clampf(wy, -0.95, 0.95)
	elif life > 0.0:
		if t > _next:
			_next = t + randf_range(1.6, 6.0)
			_glance = 0.0 if randf() < 0.45 else randf_range(-0.55, 0.55)
		wy = _glance * (1.0 - 0.7 * a)
		wp = sin(t * 0.37) * 0.05
	if life > 0.0:
		var e := 1.0 - exp(-dt * (5.0 if look.is_finite() else 3.2))
		_yaw = lerpf(_yaw, wy, e)
		_pitch = lerpf(_pitch, wp, e)
	if neck != null: _yaw = neck
	_bone("Head", Vector3(_pitch - breath * 0.006 + lean + 0.05 * a, _yaw + s * 0.10 * a, hz * 0.8 + _yaw * 0.07 + sin(t * 0.27) * 0.02 * calm))
	if life > 0.0 and mat:
		_blink -= dt
		mat.set_shader_parameter("blink", 1.0 if _blink < 0.0 else 0.0)
		if _blink < -0.13: _blink = randf_range(2.0, 6.5)
