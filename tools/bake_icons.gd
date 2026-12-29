extends Node
## Lager ett bilde per fisk av 3D-modellene. Kjør: tools/bake_icons.sh
func _ready() -> void:
	var vp := SubViewport.new()
	vp.size = Vector2i(384, 192)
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
	env.environment.ambient_light_energy = 0.8
	vp.add_child(env)
	var l := DirectionalLight3D.new()
	l.rotation = Vector3(-0.9, 1.1, 0)
	l.light_energy = 1.7
	vp.add_child(l)
	for f in Data.list("fish"):
		var m := Models.fish(f)
		vp.add_child(m)
		var flat: bool = f.shape in ["flyndre", "rokke", "krabbe"]
		var box := AABB()
		var first := true
		for mi: MeshInstance3D in Models.meshes(m):
			var b: AABB = mi.global_transform * mi.get_aabb()
			box = b if first else box.merge(b)
			first = false
		var c := box.get_center()
		if flat:
			cam.position = c + Vector3(3, 3.4, 0)
		else: cam.position = c + Vector3(3, 0.45, 0)
		cam.look_at(c)
		var w := maxf(box.size.z, 0.2)
		var h := box.size.y if not flat else box.size.x * 0.8 + box.size.y * 0.6
		cam.size = maxf(h * 1.12, w * 0.54)
		for i in 3: await RenderingServer.frame_post_draw
		var img := vp.get_texture().get_image()
		var r := img.get_used_rect()
		if r.size.x > 4: img = img.get_region(r)
		img.resize(256, maxi(8, int(256.0 * img.get_height() / img.get_width())), Image.INTERPOLATE_LANCZOS)
		img.save_png("res://assets/icons/%s.png" % f.id)
		m.free()
	print("ikoner: ", Data.list("fish").size())
	get_tree().quit()
