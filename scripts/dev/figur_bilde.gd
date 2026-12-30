extends Node3D
## Viser figurer i ulike stillinger ved siden av hverandre, uten resten av verden.
## godot --path . res://scripts/dev/figur_bilde.tscn -- --windowed <ut.png> <gang|snu|sitt> <modell> [modell ...]

func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	a = a.slice(a.find("--windowed") + 1)
	var kind: String = a[1]
	var ids := a.slice(2)
	var we := WorldEnvironment.new()
	we.environment = Environment.new()
	we.environment.background_mode = Environment.BG_COLOR
	we.environment.background_color = Color(0.10, 0.12, 0.14)
	we.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	we.environment.ambient_light_color = Color(0.55, 0.65, 0.8)
	we.environment.ambient_light_energy = 0.9
	we.environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	add_child(we)
	var l := DirectionalLight3D.new()
	l.rotation = Vector3(-0.7, 2.6, 0)
	l.light_color = Color(1.0, 0.86, 0.68)
	l.light_energy = 4.0
	add_child(l)
	var n := 6 if kind != "alle" else 10
	var rows := ids.size() if kind != "alle" else ceili(ids.size() / 10.0)
	for j in (rows if kind != "alle" else ids.size()):
		for i in (n if kind != "alle" else 1):
			var f := Models.make(ids[j])
			add_child(f)
			f.set_process(false)
			f.position = Vector3(-(i - (n - 1) * 0.5) * 1.15, -j * 2.25, 0) if kind != "alle" else Vector3(-(j % 10 - 4.5) * 1.15, -(j / 10) * 2.25, 0)
			if not f is Figur: continue
			f.ph = i * 7.0
			if kind == "gang" or kind == "spring":
				f.rotation.y = -PI * 0.5
				f.walk = 1.0
				f.gait = i * TAU / 6.0
				f.run = 1.0 if kind == "spring" else 0.0
				f.stride = 0.82 if kind == "spring" else 0.42
			elif kind == "snu": f.rotation.y = i * TAU / 6.0
			elif kind == "sitt":
				f.sit = true
				f.rotation.y = i * TAU / 6.0
			f.pose(1.0)
	var c := Camera3D.new()
	c.projection = Camera3D.PROJECTION_ORTHOGONAL
	c.keep_aspect = Camera3D.KEEP_WIDTH
	c.size = n * 1.15
	add_child(c)
	c.position = Vector3(0, 0.95 - (rows - 1) * 1.125, -12)
	c.rotation.y = PI
	var ho := int(1920.0 * rows * 2.25 / (n * 1.15))
	get_window().size = Vector2i(1920, ho)
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	for i in 8: await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(a[0])
	get_tree().quit()
