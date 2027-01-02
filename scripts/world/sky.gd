class_name SkyRig
extends Node3D
## Sol, måne, himmel, tåke og vær gjennom døgnet.

# time, senit, horisont, sollys, solstyrke, omgivelseslys, omgivelsesstyrke, dypt vann, grunt vann, skyenes lysside, skyenes skyggeside
const KEYS := [
	[0.0, "03060c", "0d1a24", "7f9fc4", 0.44, "3c5468", 0.85, "020a10", "07191f", "2c3f50", "070c13"],
	[4.2, "03060c", "0d1a24", "7f9fc4", 0.44, "3c5468", 0.85, "020a10", "07191f", "2c3f50", "070c13"],
	[5.4, "16203a", "57444d", "d0808a", 0.30, "4c5672", 0.61, "060f18", "12242a", "a66268", "1c1828"],
	[6.6, "32415c", "ac765b", "ffac70", 0.75, "6a7080", 0.68, "08151c", "1a3033", "eaa87f", "3a3040"],
	[9.0, "2c3b48", "5a6566", "ffe2bc", 0.85, "788a98", 0.76, "0b1518", "1d2c2d", "b0aa99", "333c44"],
	[13.0, "2b3c49", "5c686a", "fff0dc", 0.90, "7e909c", 0.78, "0b1518", "1d2c2d", "b4b1a4", "353e46"],
	[16.5, "2e3641", "70614e", "ffd6a0", 0.85, "7c8288", 0.73, "0b1518", "1d2c2d", "c1a37a", "36323a"],
	[18.8, "2c2a44", "aa6945", "ff9a5a", 0.85, "6a5c6c", 0.66, "0a141a", "1c2a2c", "ea9059", "312130"],
	[20.2, "161930", "5d3538", "c86058", 0.34, "444860", 0.58, "060d15", "10202a", "93413f", "15101c"],
	[21.4, "060a14", "182230", "7f9fc4", 0.36, "3e566a", 0.85, "030b12", "08191f", "34445a", "090d16"],
	[24.0, "03060c", "0d1a24", "7f9fc4", 0.44, "3c5468", 0.85, "020a10", "07191f", "2c3f50", "070c13"],
]
# cloud = dekning, gloom = hvor tungt og mørkt, haze = hvor mye himmelen viskes ut, mist = lave skoddebanker
const WEATHER := {
	"klart": {"cloud": 0.27, "gloom": 0.0, "haze": 0.0, "mist": 0.0, "fog": 0.0011, "amp": 0.42, "wind": 0.35, "rain": 0.0, "sun": 1.0},
	"skyet": {"cloud": 0.68, "gloom": 0.25, "haze": 0.05, "mist": 0.12, "fog": 0.0018, "amp": 0.65, "wind": 0.6, "rain": 0.0, "sun": 0.55},
	"skodde": {"cloud": 0.6, "gloom": 0.5, "haze": 0.95, "mist": 1.0, "fog": 0.0135, "amp": 0.2, "wind": 0.12, "rain": 0.0, "sun": 0.3},
	"regn": {"cloud": 0.88, "gloom": 0.72, "haze": 0.25, "mist": 0.45, "fog": 0.0048, "amp": 0.95, "wind": 0.85, "rain": 0.55, "sun": 0.22},
	"storm": {"cloud": 1.0, "gloom": 0.94, "haze": 0.12, "mist": 0.25, "fog": 0.0052, "amp": 1.85, "wind": 1.5, "rain": 1.0, "sun": 0.16},
}
# De malte flatene (malt.gdshaderinc) sluker mye lys. Dette løfter land, båt og sjø uten å lysne himmelen. [dag, natt]
const LIFT_AMB := [2.3, 3.0]
const LIFT_SUN := [2.9, 2.6]
const LIFT_SEA := [1.7, 2.2]
# Lyset i skyggene (fyll) kommer fra himmelen over og gjenskinnet under, se shaders/luft.gdshaderinc. [dag, natt]
const FILL := [6.0, 8.0]
const FLAT := 0.42          # hvor mye av det jevne lyset som er igjen
const NEWS := {
	"klart": "Det klarner opp.", "skyet": "Skyene samler seg.", "skodde": "Skodda siger inn over sjøen.",
	"regn": "Det begynner å regne.", "storm": "Stormen er over deg. Søk havn.",
}
static var straale := Vector4.ZERO    # lysstråler i penselfilteret: sted på skjermen, styrke, terskel
static var straalefarge := Color.WHITE
var env := Environment.new()
var sun := DirectionalLight3D.new()
var dome := MeshInstance3D.new()
var mat := ShaderMaterial.new()
var rain := MeshInstance3D.new()
var splash := MeshInstance3D.new()
var mist := MeshInstance3D.new()
var bolt := MeshInstance3D.new()
var ocean: Ocean
var now: Dictionary = WEATHER.klart.duplicate()
var weather := "klart"
var forced := ""
var forced_left := 0.0
var flash := 0.0
var light_level := 1.0
var mood := [Color.GRAY, 0.0, 1.0]      # farge, styrke og dis på øya du er ved
var mood_to := [Color.GRAY, 0.0, 1.0]
var bolt_dir := Vector3(0, 0.3, 1)
var gust := 0.0
var _sving := 0.4
var _sving_v := 0.0
var ground: ShaderMaterial
var _wet := 0.0
var _t := 0.0
var _drift := Vector2.ZERO
var _fall := Vector3.ZERO
var _mist := Vector2.ZERO
var inside := false       # kameraet står i styrhuset, så det ikke regner der
var _bolt_age := 9.0
var _bolt_wait := 8.0
var _said := ""          # siste vær spilleren har fått høre om
var _warned := -1        # tidsbolken barometeret har varslet
var _hour := -1.0
var _lykter := []        # lyktene sjøen speiler nå
var _lykt_wait := 0.0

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
	sp.radial_segments = 32
	sp.rings = 20
	dome.mesh = sp
	mat.shader = load("res://shaders/sky.gdshader")
	mat.set_shader_parameter("noise", Models.noise)
	mat.set_shader_parameter("clouds", load("res://assets/textures/clouds.png"))
	mat.render_priority = -100
	dome.material_override = mat
	dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(dome)
	_layer(rain, "rain")
	_layer(splash, "splash")
	_layer(mist, "mist")
	(splash.material_override as ShaderMaterial).set_shader_parameter("hmap", Terrain.tex)
	(mist.material_override as ShaderMaterial).set_shader_parameter("clouds", load("res://assets/textures/clouds.png"))
	(mist.material_override as ShaderMaterial).render_priority = -2
	var bm := StandardMaterial3D.new()
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	bm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	bm.disable_fog = true
	bm.vertex_color_use_as_albedo = true
	bolt.mesh = ImmediateMesh.new()
	bolt.material_override = bm
	bolt.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	bolt.visible = false
	add_child(bolt)
	Settings.changed.connect(_quality)
	_quality()

func _quality() -> void:
	sun.shadow_enabled = Settings.q() > 0
	mat.set_shader_parameter("fine", Settings.q() > 0)
	rain.mesh = _quads([700, 1900, 3200][Settings.q()], 1)
	splash.mesh = _quads([90, 260, 420][Settings.q()], 2)
	mist.mesh = _quads([7, 14, 20][Settings.q()], 3)
	env.glow_enabled = Settings.q() == 2
	env.glow_intensity = 0.7
	env.glow_bloom = 0.05
	env.glow_hdr_threshold = 0.95

## Mange små flater i ett nett. Shaderen flytter dem, så de koster én tegning og ingen regnetid.
func _quads(n: int, sd: int) -> ArrayMesh:
	var rng := RandomNumberGenerator.new()
	rng.seed = sd
	var vs := PackedVector3Array()
	var uv := PackedVector2Array()
	var cs := PackedColorArray()
	var ix := PackedInt32Array()
	for i in n:
		var p := Vector3(rng.randf(), rng.randf(), rng.randf())
		var c := Color((i + 0.5) / n, rng.randf(), 0)
		for q in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
			vs.append(p)
			uv.append(q)
			cs.append(c)
		for k in [0, 1, 2, 0, 2, 3]: ix.append(i * 4 + k)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = vs
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_COLOR] = cs
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.custom_aabb = AABB(Vector3.ONE * -4000.0, Vector3.ONE * 8000.0)
	return m

func _layer(m: MeshInstance3D, shader: String) -> void:
	var sm := ShaderMaterial.new()
	sm.shader = load("res://shaders/%s.gdshader" % shader)
	m.material_override = sm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	add_child(m)

func _block() -> int:
	return int((Game.S.get("day", 1) * 24 + Game.S.get("hour", 8.0)) / 5.0)

## Været skifter hver femte time. Det første døgnet er bestemt, så du får se litt av alt.
func _roll(block: int) -> String:
	match block:
		0, 1, 2, 3, 4, 5, 6: return "skyet"
		7, 8: return "klart"
		9: return "skodde"
		10: return "regn"
	var r := (hash(block * 7919 + int(Game.S.get("seed", 1))) % 100) / 100.0
	if r < 0.24: return "klart"
	if r < 0.50: return "skyet"
	if r < 0.66: return "skodde"
	if r < 0.86: return "regn"
	return "storm"

func pick_weather() -> String:
	return forced if forced != "" else _roll(_block())

## Været i neste tidsbolk, til barometeret.
func forecast() -> String:
	return _roll(_block() + 1)

func hours_left() -> float:
	return 5.0 - fposmod(Game.S.get("day", 1) * 24 + Game.S.get("hour", 8.0), 5.0)

func force(w: String, seconds: float) -> void:
	forced = w
	forced_left = seconds

func snap() -> void:
	weather = pick_weather()
	now = WEATHER[weather].duplicate()
	mood = mood_to.duplicate()
	_said = weather
	_hour = -1.0

## Sier fra om vær og tid, slik en fisker ville merket det.
func _news(hour: float) -> void:
	if not Game.playing or get_tree().paused: return
	if weather != _said:
		_said = weather
		Game.message.emit(NEWS[weather])
	var b := _block()
	if forced == "" and _warned != b and hours_left() < 1.2 and weather != "storm" and forecast() == "storm":
		_warned = b
		Game.message.emit("Barometeret faller fort. Det blir storm.")
	if _hour >= 0.0:
		if _hour < 6.0 and hour >= 6.0: Game.message.emit("Det lysner i øst.")
		if _hour < 19.5 and hour >= 19.5: Game.message.emit("Sola går ned. Snart er det mørkt.")
		if _hour < 21.0 and hour >= 21.0: Game.message.emit("Natta er her. Hold lykta tent.")
	_hour = hour

## Et lyn i retning az (radianer), dist meter unna. Tordenen kommer når lyden når fram.
func strike(az := randf() * TAU, dist := randf_range(420.0, 1300.0)) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null: return
	var o := Vector3(cam.global_position.x + cos(az) * dist, 0, cam.global_position.z + sin(az) * dist)
	bolt_dir = Vector3(cos(az), 0.28, sin(az)).normalized()
	var side := Vector3(-sin(az), 0, cos(az))
	var im: ImmediateMesh = bolt.mesh
	im.clear_surfaces()
	var pts := PackedVector3Array()
	var top := dist * 0.62
	var x := randf_range(-0.12, 0.12) * dist
	for i in 19:
		var f := i / 18.0
		pts.append(o + side * x * (1.0 - f) + Vector3(0, top * (1.0 - f), 0) + side * randf_range(-1.0, 1.0) * dist * 0.022 * (1.0 if i < 18 else 0.0))
	_ribbon(im, pts, side, dist * 0.0034, 1.0)
	for k in 3:
		var i := randi_range(3, 12)
		var p := pts[i]
		var br := PackedVector3Array([p])
		var way := (1.0 if randf() < 0.5 else -1.0) * randf_range(0.6, 1.3)
		for j in randi_range(4, 7):
			p += (side * way * randf_range(0.3, 1.6) - Vector3.UP * randf_range(0.6, 1.3)) * dist * 0.026
			br.append(p)
		_ribbon(im, br, side, dist * 0.0017, 0.55)
	_bolt_age = 0.0
	flash = clampf(1.25 - dist / 2200.0, 0.4, 1.0)
	var near := 1.0 - clampf(dist / 1400.0, 0.0, 1.0)
	get_tree().create_timer(dist / 340.0, false).timeout.connect(func(): Sfx.one_of("thunder", 3, lerpf(-9.0, 1.0, near)))

func _ribbon(im: ImmediateMesh, pts: PackedVector3Array, side: Vector3, w: float, a: float) -> void:
	im.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for i in pts.size():
		var f := 1.0 - 0.75 * i / (pts.size() - 1.0)
		for s in [-1.0, 1.0]:
			im.surface_set_color(Color(0.80, 0.88, 1.0, a))
			im.surface_add_vertex(pts[i] + side * s * w * f)
	im.surface_end()

func _process(d: float) -> void:
	_t += d
	if forced_left > 0.0 and not get_tree().paused:
		forced_left -= d
		if forced_left <= 0.0: forced = ""
	weather = pick_weather()
	for k in now: now[k] = lerpf(now[k], WEATHER[weather][k], 1.0 - exp(-d * 0.10))
	var hour: float = Game.S.get("hour", 19.4)
	var i := 0
	while i < KEYS.size() - 2 and hour >= KEYS[i + 1][0]: i += 1
	var a: Array = KEYS[i]
	var b: Array = KEYS[i + 1]
	var f: float = smoothstep(0.0, 1.0, (hour - a[0]) / (b[0] - a[0]))
	var col := func(k: int) -> Color: return Color(a[k]).lerp(Color(b[k]), f)
	var night := 1.0 - smoothstep(4.6, 6.2, hour) if hour < 12.0 else smoothstep(19.6, 21.2, hour)
	light_level = 1.0 - night
	# Tungt vær stjeler lyset, så gatelykter og vinduer tennes også midt på dagen.
	light_level = (1.0 - night) * (1.0 - now.gloom * 0.5)
	var murk: float = now.gloom * (1.0 - night * 0.7)
	var dim: float = 1.0 - murk * 0.62
	var heavy := func(c: Color, keep: float) -> Color:
		var v := c.get_luminance()
		return c.lerp(Color(v * 0.80, v * 0.98, v * 1.06), clampf(now.gloom * 1.05, 0.0, 0.92) * keep)
	var horizon: Color = heavy.call(col.call(2), 1.0) * lerpf(1.0, dim, 0.92)
	var zenith: Color = heavy.call(col.call(1), 1.0) * dim
	var lit: Color = heavy.call(col.call(9), 0.92) * lerpf(1.0, dim, 1.0)
	var shade: Color = heavy.call(col.call(10), 0.9) * lerpf(1.0, dim, 0.92)
	horizon.a = 1.0
	# Øyas egen luft, like lys som himmelen ellers er på denne tida.
	for m in 3: mood[m] = lerp(mood[m], mood_to[m], 1.0 - exp(-d * 0.7))
	horizon = horizon.lerp(Color.from_hsv(mood[0].h, mood[0].s, horizon.v * lerpf(1.0, mood[0].v * 1.5, 0.35)), mood[1])
	_weather_fx(d, hour)
	var fl := flash * (1.0 if Settings.v.get("flash", true) else 0.25)
	horizon = horizon.lerp(Color(0.62, 0.72, 0.86), fl * 0.32)
	# Solbane fra øst til vest over sør. Om natta brukes månen som lyskilde.
	var sa := (hour - 6.0) / 14.0 * PI
	var sun_dir := Vector3(cos(sa), sin(sa) * 0.40, 0.72).normalized()
	var ma := (fposmod(hour - 20.0, 24.0)) / 10.0 * PI
	var moon_dir := Vector3(cos(ma), sin(ma) * 0.5 + 0.12, -0.55).normalized()
	var ld := sun_dir if night < 0.5 else moon_dir
	ld.y = maxf(ld.y, 0.12)
	var full := cos((int(Game.S.get("day", 1)) - 3) / 14.0 * TAU)   # månen: full dag 3, ny dag 10
	if fl > 0.25: ld = Vector3(bolt_dir.x, 0.55, bolt_dir.z).normalized()
	sun.look_at_from_position(ld * 100.0, Vector3.ZERO, Vector3.UP)
	var sc: Color = col.call(3)
	sun.light_color = sc.lerp(Color(0.72, 0.82, 1.0), clampf(fl * 2.0, 0.0, 1.0))
	sun.light_energy = (col.call(3) as Color).v * lerpf(a[4], b[4], f) * now.sun * (0.35 + 0.65 * absf(night * 2.0 - 1.0)) * lerpf(1.0, 0.8 + 0.3 * full, night) * lerpf(LIFT_SUN[0], LIFT_SUN[1], night) + fl * 2.2
	env.ambient_light_color = heavy.call(col.call(5), 0.8)
	var amb := lerpf(a[6], b[6], f) * lerpf(1.0, 0.8, murk)
	env.ambient_light_energy = amb * lerpf(LIFT_AMB[0], LIFT_AMB[1], night) * FLAT + fl * 0.5
	_air(horizon, zenith, sc, ld, amb, night, hour)
	env.fog_light_energy = 1.0
	env.fog_density = now.fog * (1.0 + night * 0.6) * lerpf(mood[2], 1.0, clampf(now.fog / 0.006, 0.0, 1.0))
	env.background_color = horizon
	mat.set_shader_parameter("zenith", zenith)
	mat.set_shader_parameter("horizon", horizon)
	mat.set_shader_parameter("sun_col", sc)
	mat.set_shader_parameter("sun_dir", sun_dir)
	mat.set_shader_parameter("moon_dir", moon_dir)
	mat.set_shader_parameter("night", night)
	mat.set_shader_parameter("light_dir", sun_dir if night < 0.5 else moon_dir)
	mat.set_shader_parameter("moon_phase", full)
	mat.set_shader_parameter("lit", lit)
	mat.set_shader_parameter("shade", shade)
	mat.set_shader_parameter("cloud", now.cloud)
	mat.set_shader_parameter("haze", now.haze)
	mat.set_shader_parameter("rain", now.rain)
	mat.set_shader_parameter("flash", fl)
	mat.set_shader_parameter("bolt_dir", bolt_dir)
	mat.set_shader_parameter("drift", _drift)
	mat.set_shader_parameter("aurora", (0.8 if int(Game.S.get("day", 1)) % 2 == 1 else 0.3) * (1.0 - smoothstep(0.35, 0.7, now.cloud)))
	mat.set_shader_parameter("t", _t)
	if Lysspill.mat: Lysspill.mat.set_shader_parameter("power", 0.15 + 2.5 * (1.0 - light_level))
	Models.glow.set_shader_parameter("energy", lerpf(0.35, 1.5, 1.0 - light_level) * (0.94 + 0.06 * sin(_t * 9.0) * sin(_t * 5.3)))
	Models.plant.set_shader_parameter("t", _t)
	# Trærne er tunge: de henger etter vindkastet og svinger forbi når det slipper.
	var dv := minf(d, 0.05)
	_sving_v += ((now.wind * (1.0 + gust * 0.5) - _sving) * 7.0 - _sving_v * 1.3) * dv
	_sving += _sving_v * dv
	Models.plant.set_shader_parameter("wind", maxf(_sving, 0.0))
	Models.plagg().set_shader_parameter("flagre", clampf(now.wind * (1.0 + gust * 0.6), 0.05, 1.6))
	Models.plagg().set_shader_parameter("vt", _t)
	# Våt bakke tørker sakte.
	_wet = move_toward(_wet, clampf(now.rain * 1.6, 0.0, 1.0), d * (0.08 if now.rain > 0.1 else 0.02))
	for wm: ShaderMaterial in [Models.body, Models.plant, ground] + Models._tints.values():
		if wm: wm.set_shader_parameter("wet", _wet)
	Ocean.amp = lerpf(Ocean.amp, now.amp, 1.0 - exp(-d * 0.5))
	if ocean:
		var sea := lerpf(LIFT_SEA[0], LIFT_SEA[1], night)
		ocean.mat.set_shader_parameter("deep", heavy.call(col.call(7), 0.6) * lerpf(1.0, dim, 0.5) * sea)
		ocean.mat.set_shader_parameter("shallow", heavy.call(col.call(8), 0.6) * lerpf(1.0, dim, 0.5) * sea)
		ocean.mat.set_shader_parameter("sky_h", horizon * sea)
		ocean.mat.set_shader_parameter("sky_z", zenith.lerp(shade, now.cloud * 0.6) * sea)
		# Disse brukes hvis shaderne har dem. Ukjente navn gjør ingenting.
		ocean.mat.set_shader_parameter("rain", now.rain)
		ocean.mat.set_shader_parameter("storm", clampf((now.amp - 0.9) / 0.9, 0.0, 1.0))
	var cam := get_viewport().get_camera_3d()
	if cam and ocean: _speil(cam.global_position, d)
	_straaler(cam, sun_dir if night < 0.5 else moon_dir, sc, night)
	if cam:
		dome.global_position = cam.global_position
		_layers(cam, horizon, lit, fl, night)
	_news(hour)

static func _g(n: String, v: Variant) -> void:
	RenderingServer.global_shader_parameter_set(n, v)

static func _v(c: Color, k := 1.0) -> Vector3:
	var l := c.srgb_to_linear()
	return Vector3(l.r, l.g, l.b) * k

## Inne er det bare rommets eget lys og egen luft.
static func innelys(c: Color, tetthet: float) -> void:
	_g("skygge_topp", Vector3.ZERO)
	_g("skygge_bunn", Vector3.ZERO)
	_g("skyskygge", Vector4.ZERO)
	_g("dis_farge", _v(c))
	_g("dis_sol", _v(c))
	_g("dis_tetthet", Vector4(tetthet, 0.0, 10.0, 0.0))

## Farget lys i skyggene, skygger av skyene og dis i lag.
func _air(horizon: Color, zenith: Color, sc: Color, ld: Vector3, amb: float, night: float, hour: float) -> void:
	var low := clampf(1.0 - absf(hour - 6.4) / 2.2, 0.0, 1.0) + clampf(1.0 - absf(hour - 19.0) / 2.2, 0.0, 1.0)   # lav sol
	var fill: float = amb * lerpf(FILL[0], FILL[1], night)
	# Kaldt ovenfra, og mer fiolett når sola står lavt.
	var topp: Color = env.ambient_light_color.lerp(Color("697c8a"), 0.45 * (1.0 - night)).lerp(Color("6a6a9e"), low * 0.45)
	var bunn := horizon.lerp(Color("8a6a4c"), 0.55 * (1.0 - night)).lerp(Color("2a4a58"), 0.6 * night)
	_g("skygge_topp", _v(topp, fill))
	_g("skygge_bunn", _v(bunn, fill * 0.62))
	_g("skyskygge", Vector4(_drift.x, _drift.y, clampf(0.25 + now.cloud * 0.55, 0.0, 0.72) * (1.0 - now.gloom * 0.6), lerpf(0.62, 0.34, now.cloud)))
	# Samme lysstyrke som horisonten, ellers lyser sjøen og fjellene mot en mørk himmel i regn og skumring.
	var kald := horizon.lerp(topp * clampf(horizon.get_luminance() / maxf(topp.get_luminance(), 0.01), 0.1, 1.2), 0.30 * (1.0 - now.haze))
	var varm := horizon.lerp(sc, 0.38 * now.sun * (1.0 - night * 0.6))
	_g("dis_farge", _v(kald))
	_g("dis_sol", _v(varm, 1.0 + 0.25 * now.sun))
	_g("dis_retning", Vector3(ld.x, ld.y * 0.5, ld.z).normalized())
	var early := smoothstep(3.0, 5.5, hour) * (1.0 - smoothstep(7.0, 9.5, hour))
	var lag: float = (0.0016 + now.mist * 0.0022 + early * 0.0030 + night * 0.0008) * lerpf(1.0, mood[2], 0.5)
	_g("dis_tetthet", Vector4(env.fog_density, lag, 15.0, clampf(now.gloom * 0.72 + night * 0.55, 0.0, 0.8) * (1.0 - now.haze * 0.8)))
	env.fog_light_color = kald.lerp(varm, 0.3)

## Stråler fra sola eller månen når den er på skjermen eller like utenfor. Sterkest med lav sol og brutt skydekke.
func _straaler(cam: Camera3D, retning: Vector3, farge: Color, night: float) -> void:
	straale = Vector4.ZERO
	if cam == null: return
	var fram := -cam.global_basis.z.dot(retning)
	if fram < 0.15: return
	var p := cam.unproject_position(cam.global_position + retning * 500.0) / Vector2(cam.get_viewport().get_visible_rect().size)
	var lav := 1.0 - smoothstep(0.10, 0.42, retning.y)
	var k: float = lerpf(0.16, 0.42, lav) * (1.0 - now.gloom * 0.75) * smoothstep(0.15, 0.5, fram) * lerpf(1.0, 0.55, night)
	straale = Vector4(p.x, p.y, k, lerpf(0.42, 0.16, night))
	straalefarge = farge

## Lykter og vinduer nær kameraet speiles i sjøen som lange, varme striper.
func _speil(cam: Vector3, d: float) -> void:
	_lykt_wait -= d
	if _lykt_wait <= 0.0:
		_lykt_wait = 0.35
		_lykter = []
		var alle: Array = get_parent().lamps
		for l: Node3D in alle:
			if not is_instance_valid(l) or not l.is_visible_in_tree(): continue
			var q := l.global_position.distance_squared_to(cam)
			if q < 62500.0: _lykter.append([q, l])
		_lykter.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
		_lykter.resize(mini(_lykter.size(), [3, 6, 8][Settings.q()]))
	var p := PackedVector4Array()
	var c := PackedVector3Array()
	for l in _lykter:
		var o: OmniLight3D = l[1]
		if not is_instance_valid(o): continue
		var g := o.global_position
		p.append(Vector4(g.x, g.y, g.z, o.light_energy * (1.0 - smoothstep(180.0, 250.0, sqrt(l[0])))))
		c.append(_v(o.light_color))
	ocean.mat.set_shader_parameter("lykter", p.size())
	while p.size() < 8:
		p.append(Vector4.ZERO)
		c.append(Vector3.ZERO)
	ocean.mat.set_shader_parameter("lykt", p)
	ocean.mat.set_shader_parameter("lyktfarge", c)

func _weather_fx(d: float, _hr: float) -> void:
	if get_tree().paused: d *= 0.25
	gust = clampf(sin(_t * 0.43) * 0.6 + sin(_t * 1.07 + 1.3) * 0.4 + sin(_t * 0.17) * 0.4, -1.0, 1.0)
	_drift += Vector2(0.9, 0.35) * d * (0.0006 + now.wind * 0.0016)
	_bolt_age += d
	# Lynet flakker to ganger før det dør.
	flash = move_toward(flash, 0.0, d * 2.6)
	if Settings.v.get("flash", true) and _bolt_age > 0.13 and _bolt_age - d <= 0.13: flash = minf(1.0, flash + 0.35)
	bolt.visible = _bolt_age < 0.42
	if bolt.visible:
		var k := (1.0 - _bolt_age / 0.42) * (1.0 if Settings.v.get("flash", true) else 0.4)
		(bolt.material_override as StandardMaterial3D).albedo_color = Color(1, 1, 1, k)
	if now.gloom > 0.88 and not get_tree().paused:
		_bolt_wait -= d
		if _bolt_wait <= 0.0:
			_bolt_wait = randf_range(5.0, 19.0)
			strike()

func _layers(cam: Camera3D, horizon: Color, lit: Color, fl: float, night: float) -> void:
	var d := get_process_delta_time()
	var wet := horizon.lerp(Color(0.80, 0.87, 0.92) * (0.35 + 0.65 * light_level), 0.45).lerp(Color(0.8, 0.88, 1.0), fl * 0.6)
	rain.visible = now.rain > 0.03
	splash.visible = rain.visible
	if rain.visible:
		var v: Vector3 = Vector3(4.5, 0, 1.8) * now.wind * (1.0 + gust * 0.45) + Vector3(0, -17.0 - now.rain * 4.0, 0)
		_fall += v * d
		_fall = Vector3(fposmod(_fall.x, 30.0), fposmod(_fall.y, 16.0), fposmod(_fall.z, 30.0))
		var rm: ShaderMaterial = rain.material_override
		rm.set_shader_parameter("off", _fall)
		rm.set_shader_parameter("vel", v)
		rm.set_shader_parameter("col", wet)
		rm.set_shader_parameter("amount", now.rain)
		rm.set_shader_parameter("clear", 2.6 if inside else 0.7)
		var sm: ShaderMaterial = splash.material_override
		for i in 4: sm.set_shader_parameter("w%d" % i, Ocean.waves[i])
		sm.set_shader_parameter("t", _t)
		sm.set_shader_parameter("wt", Ocean.time)
		sm.set_shader_parameter("amp", Ocean.amp)
		sm.set_shader_parameter("amount", now.rain)
		sm.set_shader_parameter("col", wet)
	# Skodda ligger også lavt i grålysninga og ut på natta.
	var hour: float = Game.S.get("hour", 12.0)
	var early := smoothstep(3.0, 5.5, hour) * (1.0 - smoothstep(7.0, 9.5, hour)) * 0.55
	var m := clampf(maxf(now.mist, early) + night * 0.12, 0.0, 1.0)
	mist.visible = m > 0.03
	if mist.visible:
		var mm: ShaderMaterial = mist.material_override
		_mist += Vector2(5.0, 2.0) * d * (0.25 + now.wind)
		_mist = Vector2(fposmod(_mist.x, 760.0), fposmod(_mist.y, 760.0))
		mm.set_shader_parameter("drift", _mist)
		mm.set_shader_parameter("t", _t)
		mm.set_shader_parameter("amount", m * 0.8)
		mm.set_shader_parameter("col", horizon.lerp(lit, 0.16))
