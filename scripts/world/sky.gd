class_name SkyRig
extends Node3D
## Sol, måne, himmel, tåke og vær gjennom døgnet.

# time, senit, horisont, sollys, solstyrke, omgivelseslys, omgivelsesstyrke, dypt vann, grunt vann
const KEYS := [
	[0.0, "060a12", "14252e", "8fb0cc", 0.42, "4a6880", 1.1, "04121a", "0c2a30"],
	[4.0, "080d17", "1c2f39", "8fb0cc", 0.42, "4a6880", 1.1, "04121a", "0c2a30"],
	[5.6, "2b3a4c", "8a6a5c", "e09468", 0.45, "6a7884", 1.0, "0a161c", "1c3433"],
	[7.5, "5a7484", "c2a98a", "ffd0a0", 0.95, "93a4ad", 1.25, "0a1c22", "1e3a39"],
	[12.0, "5f7f90", "b3bfbd", "fff1dc", 1.15, "9fb1b8", 1.35, "0b2027", "244743"],
	[17.0, "587484", "c4b698", "ffe0b0", 1.05, "98a8ac", 1.25, "0a1d23", "213f3c"],
	[19.6, "39435a", "b07a58", "ff9a55", 0.85, "7c7d8a", 1.0, "08151b", "1b2f31"],
	[21.0, "121a2a", "3f3f4a", "9a93a8", 0.4, "44586a", 0.8, "06151c", "10292e"],
	[24.0, "060a12", "14252e", "8fb0cc", 0.42, "4a6880", 1.1, "04121a", "0c2a30"],
]
const WEATHER := {
	"klart": {"cloud": 0.25, "fog": 0.0011, "amp": 0.42, "wind": 0.35, "rain": 0.0, "sun": 1.0},
	"skyet": {"cloud": 0.75, "fog": 0.0018, "amp": 0.62, "wind": 0.55, "rain": 0.0, "sun": 0.6},
	"skodde": {"cloud": 0.85, "fog": 0.013, "amp": 0.22, "wind": 0.12, "rain": 0.0, "sun": 0.4},
	"regn": {"cloud": 0.95, "fog": 0.0042, "amp": 0.85, "wind": 0.8, "rain": 0.6, "sun": 0.35},
	"storm": {"cloud": 1.0, "fog": 0.0055, "amp": 1.55, "wind": 1.3, "rain": 1.0, "sun": 0.22},
}
var env := Environment.new()
var sun := DirectionalLight3D.new()
var dome := MeshInstance3D.new()
var mat := ShaderMaterial.new()
var rain := CPUParticles3D.new()
var ocean: Ocean
var now := {"cloud": 0.4, "fog": 0.0014, "amp": 0.42, "wind": 0.4, "rain": 0.0, "sun": 0.9}
var weather := "klart"
var forced := ""
var forced_left := 0.0
var flash := 0.0
var light_level := 1.0
var mood := [Color.GRAY, 0.0, 1.0]      # farge, styrke og dis på øya du er ved
var mood_to := [Color.GRAY, 0.0, 1.0]
var _t := 0.0

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	var we := WorldEnvironment.new()
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_sky_affect = 0.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.25
	env.tonemap_white = 1.6
	we.environment = env
	add_child(we)
	add_child(sun)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 90.0
	sun.shadow_bias = 0.08
	sun.shadow_normal_bias = 2.0
	var sp := SphereMesh.new()
	sp.radius = 1500.0
	sp.height = 3000.0
	sp.radial_segments = 24
	sp.rings = 16
	dome.mesh = sp
	mat.shader = load("res://shaders/sky.gdshader")
	mat.set_shader_parameter("noise", Models.noise)
	mat.render_priority = -100
	dome.material_override = mat
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)
	var bm := BoxMesh.new()
	bm.size = Vector3(0.012, 0.55, 0.012)
	var rm := StandardMaterial3D.new()
	rm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	rm.albedo_color = Color(0.7, 0.8, 0.85, 0.28)
	bm.material = rm
	rain.mesh = bm
	rain.amount = [220, 500, 800][Settings.q()]
	rain.lifetime = 0.8
	rain.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	rain.emission_box_extents = Vector3(16, 1, 16)
	rain.direction = Vector3(0.2, -1, 0)
	rain.spread = 2.0
	rain.initial_velocity_min = 17.0
	rain.initial_velocity_max = 20.0
	rain.emitting = false
	add_child(rain)
	Settings.changed.connect(_quality)
	_quality()

func _quality() -> void:
	sun.shadow_enabled = Settings.q() > 0
	env.glow_enabled = Settings.q() == 2
	env.glow_intensity = 0.7
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 0.95

func pick_weather() -> String:
	if forced != "": return forced
	var block := int((Game.S.get("day", 1) * 24 + Game.S.get("hour", 8.0)) / 5.0)
	if block <= 7: return "klart" if block % 3 != 2 else "skyet"
	var r := (hash(block * 7919 + int(Game.S.get("seed", 1))) % 100) / 100.0
	if r < 0.34: return "klart"
	if r < 0.62: return "skyet"
	if r < 0.78: return "skodde"
	if r < 0.92: return "regn"
	return "storm"

func force(w: String, seconds: float) -> void:
	forced = w
	forced_left = seconds

func snap() -> void:
	weather = pick_weather()
	now = WEATHER[weather].duplicate()
	mood = mood_to.duplicate()

func _process(d: float) -> void:
	_t += d
	if forced_left > 0.0 and not get_tree().paused:
		forced_left -= d
		if forced_left <= 0.0: forced = ""
	weather = pick_weather()
	for k in now: now[k] = lerpf(now[k], WEATHER[weather][k], 1.0 - exp(-d * 0.12))
	var hour: float = Game.S.get("hour", 19.4)
	var i := 0
	while i < KEYS.size() - 2 and hour >= KEYS[i + 1][0]: i += 1
	var a: Array = KEYS[i]
	var b: Array = KEYS[i + 1]
	var f: float = smoothstep(0.0, 1.0, (hour - a[0]) / (b[0] - a[0]))
	var col := func(k: int) -> Color: return Color(a[k]).lerp(Color(b[k]), f)
	var night := 1.0 - smoothstep(4.6, 6.2, hour) if hour < 12.0 else smoothstep(19.6, 21.2, hour)
	light_level = 1.0 - night
	var gray = now.cloud * 0.55
	var horizon: Color = col.call(2)
	var zenith: Color = col.call(1)
	var g := Color.from_hsv(0.55, 0.12, horizon.v * 0.86)
	horizon = horizon.lerp(g, gray)
	zenith = zenith.lerp(horizon.darkened(0.25), gray)
	# Øyas egen luft, like lys som himmelen ellers er på denne tida.
	for m in 3: mood[m] = lerp(mood[m], mood_to[m], 1.0 - exp(-d * 0.7))
	horizon = horizon.lerp(Color.from_hsv(mood[0].h, mood[0].s, horizon.v * lerpf(1.0, mood[0].v * 1.5, 0.35)), mood[1])
	flash = move_toward(flash, 0.0, d * 3.0)
	if weather == "storm" and randf() < d * 0.05: flash = 1.0
	horizon = horizon.lerp(Color(0.7, 0.8, 0.9), flash * 0.5)
	# Solbane fra øst til vest over sør. Om natta brukes månen som lyskilde.
	var sa := (hour - 6.0) / 14.0 * PI
	var sun_dir := Vector3(cos(sa), sin(sa) * 0.62, 0.62).normalized()
	var ma := (fposmod(hour - 20.0, 24.0)) / 10.0 * PI
	var moon_dir := Vector3(cos(ma), sin(ma) * 0.5 + 0.12, -0.55).normalized()
	var ld := sun_dir if night < 0.5 else moon_dir
	ld.y = maxf(ld.y, 0.12)
	sun.look_at_from_position(ld * 100.0, Vector3.ZERO, Vector3.UP)
	var sc: Color = col.call(3)
	sun.light_color = sc
	sun.light_energy = (col.call(3) as Color).v * lerpf(a[4], b[4], f) * now.sun * (0.35 + 0.65 * absf(night * 2.0 - 1.0)) + flash * 1.5
	env.ambient_light_color = col.call(5)
	env.ambient_light_energy = lerpf(a[6], b[6], f) * (1.0 + now.cloud * 0.15) + flash * 0.6
	env.fog_light_color = horizon
	env.fog_light_energy = 1.0
	env.fog_density = now.fog * (1.0 + night * 0.7) * lerpf(mood[2], 1.0, clampf(now.fog / 0.006, 0.0, 1.0))
	env.background_color = horizon
	mat.set_shader_parameter("zenith", zenith)
	mat.set_shader_parameter("horizon", horizon)
	mat.set_shader_parameter("sun_col", sc)
	mat.set_shader_parameter("sun_dir", sun_dir)
	mat.set_shader_parameter("moon_dir", moon_dir)
	mat.set_shader_parameter("night", night)
	mat.set_shader_parameter("cloud", now.cloud)
	mat.set_shader_parameter("aurora", 0.9 if int(Game.S.get("day", 1)) % 2 == 1 else 0.35)
	mat.set_shader_parameter("t", _t)
	Models.glow.set_shader_parameter("energy", lerpf(0.35, 1.5, night) * (0.94 + 0.06 * sin(_t * 9.0) * sin(_t * 5.3)))
	Models.plant.set_shader_parameter("t", _t)
	Models.plant.set_shader_parameter("wind", now.wind)
	Ocean.amp = lerpf(Ocean.amp, now.amp, 1.0 - exp(-d * 0.5))
	if ocean:
		ocean.mat.set_shader_parameter("deep", col.call(7))
		ocean.mat.set_shader_parameter("shallow", col.call(8))
		ocean.mat.set_shader_parameter("sky_h", horizon)
		ocean.mat.set_shader_parameter("sky_z", zenith)
	var cam := get_viewport().get_camera_3d()
	if cam:
		dome.global_position = cam.global_position
		rain.global_position = cam.global_position + Vector3(0, 9, 0)
	rain.emitting = now.rain > 0.15
	Sfx.loop("rain", now.rain * 0.7)
	Sfx.loop("sea_calm", clampf(1.1 - now.amp, 0.15, 0.8) * 0.7)
	Sfx.loop("sea_rough", clampf(now.amp - 0.45, 0.0, 1.0) * 0.8)
	Sfx.loop("wind", clampf(now.wind * 0.6, 0.05, 0.8))
	Sfx.loop("night", night * 0.55)
