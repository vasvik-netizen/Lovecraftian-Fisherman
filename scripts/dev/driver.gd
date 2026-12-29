extends Node
## Utviklerverktøy: kjører et skript og tar skjermbilder.
## godot --path . -- --windowed --run=res://tools/scenario.txt --out=/tmp/shots
var main: Node
var lines := []
var out := "user://"

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--run="): lines = FileAccess.get_file_as_string(a.trim_prefix("--run=")).split("\n")
		if a.begins_with("--out="): out = a.trim_prefix("--out=")
	if lines.is_empty(): return
	# Tegn bare bildene som lagres. Krever --fixed-fps 60, og må bort hvis spillet får GPU-partikler.
	RenderingServer.render_loop_enabled = false
	for l in lines:
		l = l.strip_edges()
		if l == "" or l.begins_with("#"): continue
		await _do(l)
	get_tree().quit()

func _do(l: String) -> void:
	var c := l.get_slice(" ", 0)
	var a := l.substr(c.length() + 1)
	match c:
		"wait": await get_tree().create_timer(float(a)).timeout
		"frames":
			for i in int(a): await get_tree().process_frame
		"shot":
			RenderingServer.render_loop_enabled = true
			for i in 5: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s.png" % [out, a])
			print("SHOT ", a, " fps=", Engine.get_frames_per_second(), " draws=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris=", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
			RenderingServer.render_loop_enabled = false
		"press", "hold", "release":
			var e := InputEventAction.new()
			e.action = a
			e.pressed = c != "release"
			Input.parse_input_event(e)
			if c == "press":
				await get_tree().process_frame
				await get_tree().process_frame
				var r := InputEventAction.new()
				r.action = a
				Input.parse_input_event(r)
		"do":
			# Kjører ett GDScript-uttrykk der m = main, G = Game.
			var x := Expression.new()
			if x.parse(a, ["m", "G", "D", "T", "O"]) != OK: print("PARSE ", a, x.get_error_text())
			else:
				var r: Variant = x.execute([main, Game, Data, Terrain, Ocean], self)
				if x.has_execute_failed(): print("FAIL ", a, " ", x.get_error_text())
				elif r != null: print("= ", a, " -> ", r)

func seti(o: Object, k: String, v: Variant) -> void: o.set(k, v)
func setd(o: Dictionary, k: String, v: Variant) -> void: o[k] = v
