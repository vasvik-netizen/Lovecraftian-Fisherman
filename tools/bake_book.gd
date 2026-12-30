extends Node
## Store bilder av alle fiskene, og av rettene i byssa. tools/bok.py gjør fiskene om til tegninger. Kjør tools/bilder_bok.sh.
var vp := SubViewport.new()
var cam := Camera3D.new()

func _ready() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	vp.size = Vector2i(1100, 720)
	vp.transparent_bg = true
	vp.own_world_3d = true
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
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
	if DirAccess.dir_exists_absolute(out + "/retter"):
		for f in DirAccess.get_files_at(out + "/retter"):
			if not f.ends_with(".glb"): continue
			var doc := GLTFDocument.new()
			var st := GLTFState.new()
			doc.append_from_file(out + "/retter/" + f, st)
			var m: Node3D = doc.generate_scene(st)
			vp.add_child(m)
			Models.paint(m, null, false)
			await _snap(m, Vector3(0.25, 2.1, 2.4), out + "/" + f.get_basename() + ".png", 1.0)
	for f in Data.list("fish"):
		var m := Models.fish(f)
		vp.add_child(m)
		await _snap(m, Vector3(3, 3.4, 0) if f.shape in ["flyndre", "rokke", "krabbe"] else Vector3(3, 0.45, 0), out + "/" + f.id + ".png", 1.0)
	get_tree().quit()

func _snap(m: Node3D, from: Vector3, path: String, k: float) -> void:
	var box := AABB()
	var first := true
	for mi: MeshInstance3D in Models.meshes(m):
		var b: AABB = mi.global_transform * mi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	cam.position = box.get_center() + from
	cam.look_at(box.get_center())
	# Mål hvor stor den er på bildet.
	var r := Vector2.ZERO
	for i in 8:
		var q: Vector3 = cam.global_transform.affine_inverse() * box.get_endpoint(i)
		r = r.max(Vector2(absf(q.x), absf(q.y)))
	cam.size = maxf(r.y * 2.0, r.x * 2.0 * 720.0 / 1100.0) * 1.03 * k
	for i in 3: await RenderingServer.frame_post_draw
	vp.get_texture().get_image().save_png(path)
	m.free()
