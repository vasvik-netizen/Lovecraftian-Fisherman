extends Node
## Lager bilder av materialer, funn og redskap (modeller som heter it_*). Som bake_icons, men for data/items og data/sjo.
const EXTRA := {"teine": "crab_pot", "frakt": "crate"}

func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(320, 320)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	vp.add_child(cam)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("9fb0b5")
	env.environment.ambient_light_energy = 0.9
	vp.add_child(env)
	var l := DirectionalLight3D.new()
	l.rotation = Vector3(-0.8, 1.0, 0)
	l.light_energy = 1.9
	vp.add_child(l)
	var n := 0
	for it in Data.list("items"):
		var mn: String = EXTRA.get(it.id, it.id if it.kind == "pynt" else "it_" + it.id)
		if not Models.has(mn): continue
		var m := Models.make(mn)
		vp.add_child(m)
		if it.id == "teine": m.rotation.y = PI * 0.5
		var box := AABB()
		var first := true
		for mi: MeshInstance3D in Models.meshes(m):
			var b: AABB = mi.global_transform * mi.get_aabb()
			box = b if first else box.merge(b)
			first = false
		var c := box.get_center()
		cam.position = c + (Vector3(3, 1.0, 0.9) if not it.get("slot", "").left(3) in ["das", "tak", "bau"] else Vector3(-1.3, 1.0, -3))
		cam.look_at(c)
		cam.size = maxf(box.size.y, maxf(box.size.x, box.size.z)) * 1.35
		for i in 3: await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		img = img.get_region(img.get_used_rect())
		var k := 192.0 / maxf(img.get_width(), img.get_height())
		img.resize(maxi(8, int(img.get_width() * k)), maxi(8, int(img.get_height() * k)), Image.INTERPOLATE_LANCZOS)
		img.save_png("res://assets/icons/%s.png" % it.id)
		m.free()
		n += 1
	print("bilder: ", n)
	get_tree().quit()
