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
		"quality":
			Settings.v.quality = int(a)
			Settings.apply()
		"goto":
			# Går eller seiler til et punkt med vanlige taster.
			var p := Vector2(float(a.get_slice(" ", 0)), float(a.get_slice(" ", 1)))
			await _goto(p, float(a.get_slice(" ", 2)), 90.0)
		"npc":
			for n in main.world.npcs:
				if n.d.id == a: await _trail(n.pos)
			for n in main.world.npcs:
				if n.d.id == a: await _goto(Vector2(n.pos.x, n.pos.z), 2.2, 60.0)
			await _do("press use")
		"poi":
			var q: Vector3 = main.world.poi_pos[a]
			await _goto(Vector2(q.x, q.z), 2.8 if main.walker.active else 12.0, 200.0)
		"talkthrough":
			# Trykker første svar til samtalen er over.
			var g := 0
			while not main.ui.stack.is_empty() and g < 60:
				g += 1
				var b := get_viewport().gui_get_focus_owner()
				if b is Button:
					b.pressed.emit()
					# Første trykk viser hele teksten, andre går videre.
					if is_instance_valid(b) and b.is_inside_tree() and not b.is_queued_for_deletion(): b.pressed.emit()
				for i in 4: await get_tree().process_frame
			if g >= 60: print("FAIL samtale stoppet ikke")
		"perf":
			# Snitt over 120 bilder: regnetid i skript, uten selve tegningen.
			await get_tree().process_frame
			var a1 := Time.get_ticks_usec()
			for i in 120: await get_tree().process_frame
			print("PERF %s %.2f ms per bilde uten tegning" % [a, (Time.get_ticks_usec() - a1) / 120000.0])
		"sweep": await _sweep()
		"sjo":
			var sj: Node = load("res://scripts/dev/sea_test.gd").new()
			sj.dv = self
			sj.main = main
			add_child(sj)
			await sj.call(a)
		"expect":
			var ex := Expression.new()
			ex.parse(a, ["m", "G", "D", "T", "O"])
			print("OK   " if ex.execute([main, Game, Data, Terrain, Ocean], self) else "FAIL ", a)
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

func _goto(p: Vector2, near: float, limit: float) -> void:
	var t := 0.0
	var on_foot: bool = main.walker.active
	if on_foot: Input.action_press("fwd")
	while t < limit:
		await get_tree().process_frame
		t += 1.0 / 60.0
		var me: Vector3 = main.walker.position if on_foot else main.boat.position
		var v := p - Vector2(me.x, me.z)
		if v.length() < near: break
		var want := atan2(-v.x, -v.y)
		if on_foot: main.rig.yaw = want
		else:
			var e := wrapf(want - main.boat.rotation.y, -PI, PI)
			Input.action_release("left")
			Input.action_release("right")
			if e > 0.06: Input.action_press("left")
			elif e < -0.06: Input.action_press("right")
			main.boat._gear(4 if v.length() > 45.0 else 2)
	for k in ["fwd", "left", "right"]: Input.action_release(k)
	if not on_foot:
		main.boat._gear(1)
		for i in 240: await get_tree().process_frame
	if t >= limit or limit > 20.0: print("OK   " if t < limit else "FAIL ", "goto ", p, " %.0f s" % t)

## Går gjennom alt innhold: hver samtalenode, hvert funn, hver effekt og hendelse.
func _sweep() -> void:
	var base: Dictionary = Game.S.duplicate(true)
	var nodes := 0
	for n in Data.list("npcs"):
		var dlg := Data.dialogue(n.dialogue)
		if dlg.is_empty(): print("FAIL mangler samtale ", n.dialogue)
		for id in dlg.get("nodes", {}):
			nodes += 1
			var nd: Dictionary = dlg.nodes[id]
			Game.check(nd.get("if"))
			for c in nd.get("choices", []):
				Game.check(c.get("if"))
				var g: Variant = c.get("goto")
				if g != null and g != "" and not dlg.nodes.has(g): print("FAIL ukjent node ", n.id, " ", g)
				Game.apply(c.get("do", []))
				main.ui.close_all()
			Game.apply(nd.get("do", []))
			main.ui.close_all()
			await get_tree().process_frame
			if not Game.playing: await _again(base)
	print("OK   samtalenoder ", nodes)
	await _again(base)
	for p in Data.list("pois"):
		if not main.world.poi_pos.has(p.id) and p.get("island", "") != "umaloya": print("FAIL funn uten sted ", p.id)
		Game.apply(p.get("do", []))
		main.ui.close_all()
		await get_tree().process_frame
	print("OK   funn ", main.world.poi_pos.size())
	for id in main.world.poi_pos:
		var q: Vector3 = main.world.poi_pos[id]
		if Data.one("pois", id).has("island") and q.y < 0.3: print("FAIL funn under vann ", id, q)
	for n in main.world.npcs:
		if n.pos.y < 0.3: print("FAIL folk under vann ", n.d.id, n.pos)
	for h in main.world.harbors.values():
		var d := Terrain.height(h.berth.x, h.berth.z)
		if d > -1.6: print("FAIL grunt ved kai ", h.d.id, " ", d)
		# Er det fritt ut fra kaia?
		var o: Vector3 = (h.tip - h.center).normalized()
		for i in range(1, 12):
			var p2: Vector3 = h.tip + o * i * 10.0
			if Terrain.height(p2.x, p2.z) > -1.5: print("FAIL sperret innseiling ", h.d.id, " ", i * 10)
	for ev in ["fog", "calm", "leviathan", "ghost_ship", "follower", "tentacle", "eye", "loddsnor", "speilbaat", "passer", "tellere"]:
		main.world.threats.event(ev)
		for i in 90: await get_tree().process_frame
	print("OK   hendelser")
	# Alt på land må kunne nås til fots langs stiene.
	for id in Terrain.isl:
		var b: Dictionary = Terrain.isl[id]
		var worst := 0.0
		for j in range(1, b.n - 1):
			for i in range(1, b.n - 1):
				if b.trail[j * b.n + i] < 0.5: continue
				for o2 in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(-1, 1)]:
					var k2: int = (j + o2.y) * b.n + i + o2.x
					if b.trail[k2] > 0.5: worst = maxf(worst, absf(b.h[k2] - b.h[j * b.n + i]) / (4.0 * Vector2(o2).length()))
		print("OK   " if worst < 1.4 else "FAIL ", "sti ", id, " bratteste %.2f" % worst)
	for t in ["Oppdrag", "Kart", "Last", "Kiste", "Fisk", "Notater"]:
		main.ui.journal(t)
		await get_tree().process_frame
		main.ui.close_all()
	for s in ["market", "store", "shipyard", "bed"]:
		main.ui.service(s)
		await get_tree().process_frame
		main.ui.close_all()
	print("OK   skjermbilder")
	Game.save()
	var before: Variant = JSON.parse_string(JSON.stringify(Game.S))
	Game.load_slot(Game.slot)
	print("OK   lagring" if JSON.parse_string(JSON.stringify(Game.S)) == before else "FAIL lagring")
	Game.S.hull = 1.0
	main.boat.active = true
	main.boat.hit(50.0, Vector3.ZERO)
	for i in 240: await get_tree().process_frame
	print("OK   havari" if main.walker.active and Game.S.hull > 40.0 else "FAIL havari")

func _again(base: Dictionary) -> void:
	main.ui.close_all()
	Game.playing = true
	Game.S = base.duplicate(true)
	main._restore()
	get_tree().paused = false
	await get_tree().process_frame

## Følger stien i steg, slik en spiller ville gjort.
func _trail(to: Vector3) -> void:
	for id in Terrain.isl:
		var b: Dictionary = Terrain.isl[id]
		if Vector2(to.x - b.d.x, to.z - b.d.z).length() > b.d.radius * 1.1: continue
		var g := AStarGrid2D.new()
		g.region = Rect2i(0, 0, b.n, b.n)
		g.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
		g.update()
		for j in b.n:
			for i in b.n:
				if b.h[j * b.n + i] < 0.4: g.set_point_solid(Vector2i(i, j))
				elif b.trail[j * b.n + i] < 0.5: g.set_point_weight_scale(Vector2i(i, j), 6.0)
		var c := func(p: Vector3) -> Vector2i: return Vector2i(roundi((p.x - b.ox) / 4.0), roundi((p.z - b.oz) / 4.0))
		var path := g.get_id_path(c.call(main.walker.position), c.call(to))
		Input.action_press("run")
		for i in range(1, path.size()):
			if i % 4 == 0: await _goto(Vector2(b.ox + path[i].x * 4.0, b.oz + path[i].y * 4.0), 1.6, 12.0)
		Input.action_release("run")
