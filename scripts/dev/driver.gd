extends Node
## Utviklerverktøy: kjører et skript og tar skjermbilder.
## godot --path . -- --windowed --run=res://tools/scenario.txt --out=/tmp/shots
var main: Node
var lines := []
var out := "user://"
const NAMES := ["m", "G", "D", "T", "O", "P", "Bok", "Kok", "Pynt", "H", "Inn", "Tast"]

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
		"tegnetid":
			# Snitt av 25 bilder med tegning på, for å sammenligne før og etter på samme maskin.
			RenderingServer.render_loop_enabled = true
			for i in 4: await RenderingServer.frame_post_draw
			var a2 := Time.get_ticks_usec()
			for i in 25: await RenderingServer.frame_post_draw
			print("PERF %s %.1f ms per bilde med tegning" % [a, (Time.get_ticks_usec() - a2) / 25000.0])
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
		"pad":
			# pad a|b|x|y|lb|rb|l3|r3|start|back|up|down|left|right: ett trykk. pad rt|lt|lx|ly|rx|ry <verdi>: stikke eller avtrekker.
			var ax: int = ["lx", "ly", "rx", "ry", "lt", "rt"].find(a.get_slice(" ", 0))
			if ax >= 0:
				var jm := InputEventJoypadMotion.new()
				jm.axis = ax
				jm.axis_value = float(a.get_slice(" ", 1))
				Input.parse_input_event(jm)
			else:
				for on in [true, false]:
					if not on and a.ends_with(" hold"): break
					if on and a.ends_with(" slipp"): continue
					var jb := InputEventJoypadButton.new()
					jb.button_index = ["a", "b", "x", "y", "back", "", "start", "l3", "r3", "lb", "rb", "up", "down", "left", "right"].find(a.get_slice(" ", 0))
					jb.pressed = on
					Input.parse_input_event(jb)
					for i in 3: await get_tree().process_frame
			for i in 2: await get_tree().process_frame
		"view":
			# view x y z  tx ty tz: fritt kamera. Med havn først er tallene lokale (x langs land, z mot sjøen), med øy eller funnsted er de meter fra midten.
			var w := a.split(" ", false)
			var o := Vector3.ZERO
			var o3 := Vector3(0, 0, 1)
			if not w[0].is_valid_float():
				if main.world.harbors.has(w[0]):
					var h: Dictionary = main.world.harbors[w[0]]
					o = Vector3(h.center.x, 0, h.center.z)
					o3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
				elif main.world.poi_pos.has(w[0]): o = main.world.poi_pos[w[0]]
				else: o = Vector3(Data.one("islands", w[0]).x, 0, Data.one("islands", w[0]).z)
				w.remove_at(0)
			var side := Vector3(-o3.z, 0, o3.x) if main.world.harbors.values().any(func(q): return Vector2(q.center.x, q.center.z) == Vector2(o.x, o.z)) else Vector3(1, 0, 0)
			main.rig.mode = "free"
			main.rig.global_position = o + side * float(w[0]) + Vector3(0, float(w[1]), 0) + o3 * float(w[2])
			main.rig.look_at(o + side * float(w[3]) + Vector3(0, float(w[4]), 0) + o3 * float(w[5]))
			main.world._tick = 0.0
			for i in 3: await get_tree().process_frame
			main.world.marks._slow = 0.0
			await get_tree().process_frame
			main.world.sky.snap()
		"langs":
			# langs øy [mål]: bilder i øyehøyde langs stien fra havna til hvert funnsted og hver person på øya.
			await _along(a.get_slice(" ", 0), a.get_slice(" ", 1) if " " in a else "")
		"fjaere":
			# fjaere øy: to bilder i øyehøyde av slake steder i fjæra.
			var fb: Dictionary = Terrain.isl[a]
			var tatt := 0
			for vi in 72:
				if tatt == 2: break
				var rt := Vector3.RIGHT.rotated(Vector3.UP, vi * TAU / 72.0)
				for ri in range(int(fb.d.radius * 1.3), 20, -2):
					var fp := Vector3(fb.d.x, 0, fb.d.z) + rt * ri
					var fh: float = Terrain.height(fp.x, fp.z)
					if fh < 0.7: continue
					var fi := fp - rt * 7.0
					if fh < 1.3 and Terrain.height(fi.x, fi.z) < 2.2 and Terrain.height(fi.x, fi.z) > 1.0:
						main.rig.mode = "free"
						main.rig.global_position = Vector3(fi.x, Terrain.height(fi.x, fi.z) + 1.8, fi.z)
						main.rig.look_at(fp + rt.cross(Vector3.UP) * 4.0 + Vector3.UP * 0.6)
						main.world._tick = 0.0
						for f in 6: await get_tree().process_frame
						main.world.sky.snap()
						for f in 20: await get_tree().process_frame
						await _do("shot %s_fjaere_%d" % [a, tatt])
						tatt += 1
						vi += 12
					break
			print("OK   fjære " if tatt > 0 else "FAIL fjære ", a)
		"funn":
			# funn øy: bilde av hver ting det går an å se på langs stiene, og av tjernene.
			var b: Dictionary = Terrain.isl[a]
			var maal := []
			for u in main.world.uses:
				if u.has("ute") and Vector2(u.pos.x - b.d.x, u.pos.z - b.d.z).length() < b.d.radius * 1.3: maal.append([u.pos, u.r + 4.0])
			for q in b.vann.dammer: maal.append([Vector3(q[0], q[1], q[2]), q[3] + 6.0])
			for i in maal.size():
				var best := Vector2.INF
				for c2 in Landskap.trail(a):
					if c2.distance_to(Vector2(maal[i][0].x, maal[i][0].z)) < best.distance_to(Vector2(maal[i][0].x, maal[i][0].z)): best = c2
				var v: Vector3 = (Vector3(best.x, 0, best.y) - maal[i][0] * Vector3(1, 0, 1)).normalized().rotated(Vector3.UP, 0.35) * maal[i][1]
				var p: Vector3 = maal[i][0] + v
				main.rig.mode = "free"
				main.rig.global_position = Vector3(p.x, maxf(Terrain.height(p.x, p.z), maal[i][0].y) + 2.0, p.z)
				main.rig.look_at(maal[i][0] + Vector3(0, 1.2, 0))
				main.world._tick = 0.0
				for f in 25: await get_tree().process_frame
				main.world.sky.snap()
				await _do("shot %s_funn_%02d" % [a, i])
		"oyeblikk":
			# oyeblikk <id>: starter ett øyeblikk nå. Uten id prøves alle.
			for id in ([a] if a != "" else Moments.FINT + Moments.GALT):
				main.moments.begin(id)
				var full: float = Moments.LIFE[id] if a == "" else 0.0
				var t0 := 0.0
				while t0 < full + 0.5 and not (a == "" and main.moments.now.is_empty()):
					await get_tree().process_frame
					t0 += get_process_delta_time()
				if a == "": print("OK   " if main.moments.now.is_empty() else "FAIL ", "øyeblikk ", id)
		"opptak":
			# opptak <navn> <sekunder>: tar opp alt som høres til en wav-fil, i virkelig tid. Kjør uten --fixed-fps.
			var ms := AudioServer.get_bus_index("Master")
			var rec := AudioEffectRecord.new()
			AudioServer.add_bus_effect(ms, rec)
			rec.set_recording_active(true)
			var end := Time.get_ticks_msec() + int(float(a.get_slice(" ", 1)) * 1000.0)
			while Time.get_ticks_msec() < end: await get_tree().process_frame
			rec.set_recording_active(false)
			rec.get_recording().save_to_wav("%s/%s.wav" % [out, a.get_slice(" ", 0)])
			AudioServer.remove_bus_effect(ms, AudioServer.get_bus_effect_count(ms) - 1)
			var pl := []
			for id in Sfx.loops:
				if Sfx.loops[id].now > 0.01: pl.append("%s %.2f" % [id, Sfx.loops[id].now])
			print("LYD %s musikk=%s uro=%.2f [%s]" % [a.get_slice(" ", 0), Sfx.music_id, main.mood.unease(), ", ".join(pl)])
		"scene":
			# scene aapning | ankomst <havn> | sov <time>: viser scenen selv om dette er en prøve.
			main.scener.force = true
			match a.get_slice(" ", 0):
				"aapning": main.scener.opening()
				"ankomst": main.scener.arrival(a.get_slice(" ", 1))
				"drom": main.scener.dream()
				"morgen": main.scener.wake(6.0)
			await get_tree().process_frame
		"naer":
			# naer <id> [avstand] [høyde] [grader]: tett på en person, sett skrått forfra.
			var dn := float(a.get_slice(" ", 1)) if a.get_slice_count(" ") > 1 else 2.6
			var hn := float(a.get_slice(" ", 2)) if a.get_slice_count(" ") > 2 else 1.0
			var gn := deg_to_rad(float(a.get_slice(" ", 3))) if a.get_slice_count(" ") > 3 else 0.35
			for n in main.world.npcs:
				if n.d.id != a.get_slice(" ", 0): continue
				var fr: Vector3 = -Basis(Vector3.UP, n.yaw).z
				main.rig.mode = "free"
				main.rig.global_position = n.pos + fr.rotated(Vector3.UP, gn) * dn + Vector3(0, hn + 0.12 * dn, 0)
				main.rig.look_at(n.pos + Vector3(0, hn, 0))
				main.world._tick = 0.0
				for i in 6: await get_tree().process_frame
				main.world.marks._slow = 0.0
				for i in 24: await get_tree().process_frame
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
		"meet":
			# Stiller seg foran noen og snakker, uten å gå dit.
			for n in main.world.npcs:
				if n.d.id != a: continue
				var f: Vector3 = -n.node.global_basis.z if n.get("node") else Vector3.FORWARD
				var st: Vector3 = n.pos + f * 2.0
				main._foot(st + Vector3(0, 0.3, 0), atan2(f.x, f.z))
			await get_tree().create_timer(1.0).timeout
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
				if b is Button and b.text == "Priser andre steder": main.ui.back()     # ellers går det i ring
				elif b is Button:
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
		"tegnetid":
			# Snitt over 25 bilder med tegning. Sier bare noe når to utgaver måles på samme maskin.
			RenderingServer.render_loop_enabled = true
			Engine.max_fps = 0
			for i in 6: await RenderingServer.frame_post_draw
			var b1 := Time.get_ticks_usec()
			for i in 25: await RenderingServer.frame_post_draw
			print("TEGN %s %.1f ms" % [a, (Time.get_ticks_usec() - b1) / 25000.0])
			RenderingServer.render_loop_enabled = false
		"liv": await LivTest.run(main)
		"sweep": await _sweep()
		"rom":
			var rm: Node = load("res://scripts/dev/room_test.gd").new()
			rm.dv = self
			rm.main = main
			add_child(rm)
			await rm.call(a.get_slice(" ", 0), a.get_slice(" ", 1) if " " in a else "")
		"sjo":
			var sj: Node = load("res://scripts/dev/sea_test.gd").new()
			sj.dv = self
			sj.main = main
			add_child(sj)
			await sj.call(a)
		"fysikk":
			var fy: Node = load("res://scripts/dev/fysikk_test.gd").new()
			fy.dv = self
			fy.main = main
			add_child(fy)
			await fy.call(a)
		"skrekk":
			var sk: Node = load("res://scripts/dev/skrekk_test.gd").new()
			sk.dv = self
			sk.main = main
			add_child(sk)
			await sk.call(a)
		"tour": await _tour(a)
		"dock":
			# Seiler inn til kaia fra 90 m ute og sjekker at skroget er helt og at du kan legge til.
			var hb: Dictionary = main.world.harbors[a]
			var ut: Vector3 = ((hb.tip - hb.center) * Vector3(1, 0, 1)).normalized()
			main._sail()
			main.boat.position = hb.berth + ut * 90.0
			main.boat.rotation.y = atan2(ut.x, ut.z)
			Game.S.hull = 100.0
			await _goto(Vector2(hb.berth.x, hb.berth.z), 7.0, 80.0)
			var us: Dictionary = main._find_use()
			var god: bool = Game.S.hull > 97.0 and not us.is_empty() and str(us.label.call()).begins_with("Legg")
			print("OK   " if god else "FAIL ", "kai ", a, " skrog %.0f" % Game.S.hull, " ", "" if us.is_empty() else us.label.call())
		"pois":
			# Bilde av hvert funnsted på ei øy, sett fra stien.
			for q in Data.list("pois"):
				if q.get("island", "") != a: continue
				var at: Vector3 = main.world.poi_pos[q.id]
				var y: float = main.world._facing(at, a, 0.0)
				var e2 := at + Vector3(-sin(y), 0, -cos(y)) * 13.0
				main.rig.mode = "free"
				main.rig.global_position = Vector3(e2.x, maxf(Terrain.height(e2.x, e2.z) + 1.9, at.y + 1.0), e2.z)
				main.rig.look_at(at + Vector3(0, 1.8, 0))
				main.world._tick = 0.0
				for i in 3: await get_tree().process_frame
				main.world.sky.snap()
				await _do("shot " + q.id)
		"playthrough":
			var pt: Node = load("res://scripts/dev/playthrough.gd").new()
			pt.main = main
			add_child(pt)
			await pt.run(a)
			pt.queue_free()
		"etter": await etter(a)
		"expect":
			var ex := Expression.new()
			ex.parse(a, NAMES)
			print("OK   " if ex.execute([main, Game, Data, Terrain, Ocean, Pad, FishBook, Galley, Paintshop, Handel, Settings, KeysView], self) else "FAIL ", a)
		"do":
			# Kjører ett GDScript-uttrykk der m = main, G = Game.
			var x := Expression.new()
			if x.parse(a, NAMES) != OK: print("PARSE ", a, x.get_error_text())
			else:
				var r: Variant = x.execute([main, Game, Data, Terrain, Ocean, Pad, FishBook, Galley, Paintshop, Handel, Settings, KeysView], self)
				if x.has_execute_failed(): print("FAIL ", a, " ", x.get_error_text())
				elif r != null: print("= ", a, " -> ", r)

func seti(o: Object, k: String, v: Variant) -> void: o.set(k, v)
## Får de n første artene i fiskelista, så tunge som de blir.
func catch_many(n: int) -> void:
	for f in Data.list("fish").slice(0, n): Game.caught({"id": f.id, "kg": f.kg[1]})
func catch_odd(n: int) -> void:
	for f in Data.list("fish").filter(FishBook.wrong).slice(0, n): Game.caught(Game.make_fish(f.id))
## Andel av én art i n trekk, og liste over hva som biter.
func andel(z: String, bait: String, lag: int, id: String, n: int) -> float:
	var k := 0
	for i in n: k += int(main.world.spots.roll(z, -1.0, bait, lag).id == id)
	return float(k) / n
func trekk(z: String, bait: String, lag: int, n: int) -> String:
	var c := {}
	for i in n:
		var id: String = main.world.spots.roll(z, -1.0, bait, lag).id
		c[id] = c.get(id, 0) + 1
	var ks := c.keys()
	ks.sort_custom(func(a, b): return c[a] > c[b])
	return ", ".join(ks.slice(0, 9).map(func(k): return "%s %d" % [k, c[k]]))
func fyll(ids: Array) -> void:
	Game.S.cargo.clear()
	for id in ids: Game.add_fish(Game.make_fish(id))
func lever_fisk() -> void:
	var o: Dictionary = Game.S.handel.mine[0]
	for i in int(o.n):
		var c := Game.make_fish(o.fisk)
		c.kg = maxf(c.kg, float(o.kg))
		Game.add_fish(c)
	print("OK   levert " if Handel.deliver(o, o.til) else "FAIL levert ", Handel.text(o))
func mange_tavler() -> void:
	var d0: int = Game.S.day
	var kinds := {}
	var kr := 0
	var n := 0
	for id in Data.handel.harbors: Game.S.visited[id] = true
	for d in 50:
		Game.S.day = d + 100
		for h in Data.handel.harbors:
			var l := Handel.notes(h)
			if l.size() != 3: print("FAIL tavle ", h, d)
			for o in l:
				kinds[o.slag] = kinds.get(o.slag, 0) + 1
				kr += int(o.kr)
				n += 1
	Game.S.day = d0
	print("OK   tavler ", kinds, " snitt %d kr" % (kr / n))
func vis_tavle(h: String) -> void:
	for u in main.world.uses:
		if u.foot and u.label.call() == "Oppslagstavle" and u.pos.distance_to(main.world.harbors[h].center) < 90.0:
			var c: Vector3 = main.world.harbors[h].center
			var v: Vector3 = ((c - u.pos) * Vector3(1, 0, 1)).normalized()
			Game.S.hour = 11.0
			main.rig.mode = "free"
			main.rig.global_position = u.pos + v.rotated(Vector3.UP, 0.5) * 6.0 + Vector3(0, 2.2, 0)
			main.rig.look_at(u.pos - v * 1.5 + Vector3(0, 1.2, 0))
			main.world._tick = 0.0
			return
	print("FAIL ingen tavle i ", h)
## Jevn: treg maskin går ned, rask går opp igjen, og den pendler ikke.
func jevn_test() -> void:
	var j: Jevn = main.jevn
	j.reset()
	for i in 4: j.feed(18.0, 2.5, 30.0)
	var ned := j.step
	for i in 40: j.feed(30.0, 2.5, 30.0)
	print("OK   " if ned >= 2 and j.step == 0 else "FAIL ", "jevn ned til %d og opp til %d" % [ned, j.step])
	j.reset()
	var bytter := 0
	for i in 400:      # 1000 sekunder der trinn 2 er det fineste maskinen klarer
		var f := j.step
		j.feed(30.0 if j.step >= 2 else 24.0, 2.5, 30.0)
		bytter += int(f != j.step)
	print("OK   " if bytter < 24 else "FAIL ", "jevn bytter %d ganger på 1000 s" % bytter)
	j.reset()
	for i in 20: j.feed(10.0, 2.5, 30.0)
	print("OK   " if get_tree().root.scaling_3d_scale * Settings.RES[int(Settings.v.res)][1] >= 359.0 else "FAIL ", "jevn nederste trinn %.2f" % get_tree().root.scaling_3d_scale)
	j.reset()
## Velger en slutt, spiller videre og går gjennom oppdragene som hører til, slik en spiller ville svart.
func etter(id: String) -> void:
	Game.S.ending = id
	main._after(id)
	await get_tree().process_frame
	var b: Array = main.ui.stack[-1].find_children("*", "Button", true, false).filter(func(x): return x.text in ["Spill videre", "Snu og bli i Nattværet"])
	print("OK   " if b.size() == 1 else "FAIL ", "kan spille videre etter ", id)
	b[0].pressed.emit()
	await get_tree().create_timer(4.0).timeout
	main.ui.close_all()
	print("OK   " if Game.S.ending == ("" if id == "hjem" else id) and main.walker.active else "FAIL ", "på kaia etter ", id, " følger ", Game.S.tracked)

func etter_oppdrag(id: String) -> void:
	for q in {"brent": ["e01", "e02"], "fullfort": ["e03", "e04"], "bli": ["e05", "e06"], "falskt": ["e07", "e08"]}[id]:
		for i in 30:
			if Game.S.quests.get(q, "") == "done": break
			var st := Game.stage(q)
			for f in st.get("fish", {}):
				while Game.count(f) < int(st.fish[f]): Game.S.cargo.append(Game.make_fish(f))
			if st.get("done_if", {}).has("explored"):
				for k in 300: Game.S.explored["%d,%d" % [k % 32, k / 32]] = 1
				Game.update_quests()
			if q == "e04":
				for it in ["talglys", "kobbertraad"]: Game.S.items[it] = 2
			for n in Data.etter.samtaler: _svar(n)
		print("OK   " if Game.S.quests.get(q, "") == "done" else "FAIL ", "oppdrag ", q, " ", Data.one("quests", q).title, " ", Game.S.quests.get(q, "ikke startet"))

func _svar(n: String) -> void:
	var d := Data.dialogue(n)
	var mine: Dictionary = Data.etter.samtaler[n].nodes
	var node := ""
	for s in d.start:
		if Game.check(s.get("if")):
			node = s.node
			break
	for i in 6:
		if not mine.has(node): return
		Game.apply(d.nodes[node].get("do", []))
		var c: Array = d.nodes[node].choices.filter(func(x): return Game.check(x.get("if")))
		if c.is_empty(): print("FAIL uten svar ", n, " ", node)
		Game.apply(c[0].get("do", []))
		node = str(c[0].get("goto")) if c[0].get("goto") != null else ""

func til_fisk() -> void:
	var s: Dictionary = main.world.spots.spots[0]
	main.boat.place(Vector3(s.p.x, 0, s.p.y), 0.0)
func vinkel(a: float) -> void: Paintshop._ang = a
func bok(id: String) -> void:
	FishBook.sel = id
	main.ui.close_all()
	main.ui.journal("Fisk")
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
	var hit := ""
	if t >= limit and on_foot and main.walker.get_slide_collision_count() > 0:
		var o: Node = main.walker.get_last_slide_collision().get_collider()
		hit = " mot %s i %s ved %s" % [o.get_parent().scene_file_path.get_file() if o.get_parent().scene_file_path else str(o.get_parent().name), main.walker.position, o.get_parent().global_position]
	if t >= limit or limit > 20.0: print("OK   " if t < limit else ("FAIL " if limit > 20.0 else "INFO "), "goto ", p, " %.0f s" % t, hit)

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
	for f in main.world.marks.faults: print("FAIL ", f)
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
	for ev in ["fog", "calm", "leviathan", "ghost_ship", "follower", "tentacle", "eye", "loddsnor", "speilbaat", "passer", "tellere", "draug", "agn", "sluk", "klynger", "blindhval"]:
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

func _along(id: String, only: String) -> void:
	var b: Dictionary = Terrain.isl[id]
	var goals := []
	for src in ["pois", "npcs"]:
		for p in Data.list(src):
			if p.get("island", "") == id and (only == "" or p.id == only): goals.append([p.id, Terrain.place(id, p.angle, p.dist)])
	var g := AStarGrid2D.new()
	g.region = Rect2i(0, 0, b.n, b.n)
	g.update()
	for i in b.n * b.n:
		if b.trail[i] < 0.5: g.set_point_weight_scale(Vector2i(i % b.n, i / b.n), 12.0)
	var c := func(p: Vector3) -> Vector2i: return Vector2i(roundi((p.x - b.ox) / 4.0), roundi((p.z - b.oz) / 4.0))
	var from: Vector3 = Terrain.place(id, rad_to_deg(atan2(goals[0][1].x - b.d.x, b.d.z - goals[0][1].z)), 0.95)
	for h in main.world.harbors.values():
		if h.d.island == id: from = h.center
	main.rig.mode = "free"
	for goal in goals:
		var path := g.get_id_path(c.call(from), c.call(goal[1]))
		for k in [0.4, 0.75]:
			var i := int(path.size() * k)
			var j := mini(i + 6, path.size() - 1)
			var p := Vector3(b.ox + path[i].x * 4.0, 0, b.oz + path[i].y * 4.0)
			var q := Vector3(b.ox + path[j].x * 4.0, 0, b.oz + path[j].y * 4.0)
			if p.distance_to(q) < 4.0: continue
			p.y = Terrain.height(p.x, p.z) + 1.8
			q.y = lerpf(p.y, Terrain.height(q.x, q.z) + 1.8, 0.7)
			main.rig.global_position = p
			main.rig.look_at(q)
			main.world._tick = 0.0
			for f in 6: await get_tree().process_frame
			main.world.sky.snap()
			for f in 20: await get_tree().process_frame
			await _do("shot %s_%s_%d" % [id, goal[0], int(k * 100)])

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
		for f in Terrain.footprints(b):
			for j in b.n:
				for i in b.n:
					if Vector2(b.ox + i * 4.0 - f[0], b.oz + j * 4.0 - f[1]).length() < f[2]: g.set_point_weight_scale(Vector2i(i, j), 40.0)
		var path := g.get_id_path(c.call(main.walker.position), c.call(to))
		Input.action_press("run")
		for i in range(1, path.size()):
			if i % 2 == 0 or i < 4 or i == path.size() - 1: await _goto(Vector2(b.ox + path[i].x * 4.0, b.oz + path[i].y * 4.0), 1.6, 12.0)
		Input.action_release("run")

## Går til fots fra kaia i ei havn til alle folk, tjenester og funnsteder på øya. Småtingene langs stien prøves av gangveger.txt.
func _tour(id: String) -> void:
	var h: Dictionary = main.world.harbors[id]
	var isl: Dictionary = Data.one("islands", h.island)
	for u in main.world.uses:
		if not u.foot or u.has("ute") or Vector2(u.pos.x - isl.x, u.pos.z - isl.z).length() > isl.radius * 1.3: continue
		if u.pos.y > Terrain.height(u.pos.x, u.pos.z) + 5.0: continue    # oppe i fyret, prøves av «rom»
		main.ui.close_all()
		Game.S.hour = 10.0      # turen tar flere døgn, og om natta sovner man
		Game.S.sanity = 100.0
		main._foot(h.deck, h.yaw + PI)
		await get_tree().physics_frame
		await _goto(Vector2(h.center.x, h.center.z), 3.0, 60.0)
		await _trail(u.pos)
		var t := 0.0
		var best := 1e9
		while t < 20.0:
			var v: Vector3 = u.pos - main.walker.position
			best = Vector2(v.x, v.z).length()
			if best < u.r - 0.3 and absf(v.y) < 4.0: break
			main.rig.yaw = atan2(-v.x, -v.z)
			Input.action_press("fwd")
			await get_tree().process_frame
			t += 1.0 / 60.0
		Input.action_release("fwd")
		print("OK   " if t < 20.0 else "FAIL ", id, " til fots: ", u.label.call(), "" if t < 20.0 else " stoppet %.1f m unna ved %s" % [best, main.walker.position])
