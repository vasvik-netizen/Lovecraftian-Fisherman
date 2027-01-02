class_name Fartstest
extends Node
## Måler hvor fort maskinen tegner de tyngste stedene, og foreslår oppløsning. Startes fra innstillingene, eller med --fartstest.

const SCENES := [["Vardhamna", "vardhamna", 11.0, "skyet"], ["Skjelvika", "skjelvika", 11.0, "klart"], ["Flåtehamna, kveld", "flatehamna", 20.0, "klart"], ["Åpent hav", "", 12.0, "klart"], ["Storm om natta", "", 23.0, "storm"]]
var main: Node
var secs := 4.0
var rows := []           # [navn, snitt, tregeste, hovedtråd i ms]
var best := -1           # foreslått oppløsning
var stopped := false
var ok := false          # en av oppløsningene var rask nok
var _say := Label.new()

func run() -> void:
	Settings.testing = true
	var old := [Settings.v.res, Settings.v.auto]
	main.ui.close_all()
	main.walker.active = false
	main.boat.active = false
	main.rig.mode = "free"
	var lay := CanvasLayer.new()
	lay.layer = 8
	add_child(lay)
	_say.theme = Style.setup()
	_say.position = Vector2(60, 980)
	_say.add_theme_font_size_override("font_size", 34)
	lay.add_child(_say)
	main.ui.fade.color.a = 0.0
	Settings.scale_k = 1.0
	Settings.far_k = 1.0
	Settings.apply()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var worst := 0
	for i in SCENES.size():
		if stopped: break
		_say.text = "Fartstest %d av %d: %s. {stop} avbryter." % [i + 1, SCENES.size() + 1, SCENES[i][0]]
		_say.text = Pad.fill(_say.text)
		rows.append(await _scene(SCENES[i], secs))
		if rows[i][1] < rows[worst][1]: worst = i
	# Det tyngste stedet én gang til for hver oppløsning, fra den fineste og ned.
	var want := 30.0 if Settings.q() == 0 else 60.0
	if not stopped:
		best = 0
		for r in [3, 2, 1, 0]:
			if stopped: break
			_say.text = "Prøver %d × %d" % Settings.RES[r]
			Settings.v.res = r
			Settings.apply()
			Engine.max_fps = 0
			var m: Array = await _scene(SCENES[worst], secs * 0.5)
			if m[1] >= want * 1.05:
				best = r
				ok = true
				break
	Settings.v.res = old[0]
	Settings.testing = false
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED)
	Settings.apply()
	lay.queue_free()
	_write(want)
	main.to_menu()

func _unhandled_input(e: InputEvent) -> void:
	if Settings.testing and (e.is_action_pressed("pause") or e.is_action_pressed("stop")):
		stopped = true
		get_viewport().set_input_as_handled()

func _scene(s: Array, t: float) -> Array:
	var h: Dictionary = main.world.harbors.get(s[1], {})
	var c: Vector3 = h.center if not h.is_empty() else Vector3(150, 0, 1150)
	var out: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized() if not h.is_empty() else Vector3.BACK
	Game.S.hour = s[2]
	main.world.sky.force(s[3], 60.0)
	main.world.sky.snap()
	main.world._tick = 0.0
	var t0 := Time.get_ticks_usec()
	var last := t0
	var all: Array[float] = []
	var cpu := 0.0
	while not stopped:
		var now := Time.get_ticks_usec()
		var k := (now - t0) / 1e6
		if k > t + 1.0: break
		# Kameraet snur seg langsomt, så hele stedet blir tegnet.
		var p := c + out * (14.0 if not h.is_empty() else 0.0)
		p.y = maxf(Terrain.height(p.x, p.z), 0.0) + 3.2
		main.rig.global_position = p
		main.rig.rotation = Vector3(-0.04, atan2(out.x, out.z) + (k - 2.0) * 0.5, 0)
		if k > 1.0:
			all.append((now - last) / 1e6)
			cpu += Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0
		last = now
		await get_tree().process_frame
	if all.is_empty(): return [s[0], 0.0, 0.0, 0.0]
	var sum := 0.0
	for x in all: sum += x
	all.sort()
	return [s[0], all.size() / sum, 1.0 / maxf(all[int((all.size() - 1) * 0.98)], 0.0001), cpu / all.size()]

func text(want: float) -> Array:
	var out := ["%s, %d × %d. %s" % [Settings.QUALITY[Settings.q()], Settings.RES[int(Settings.v.res)][0], Settings.RES[int(Settings.v.res)][1], RenderingServer.get_video_adapter_name()]]
	for r in rows: out.append("%s: %.0f bilder i sekundet. Tregeste øyeblikk %.0f." % [r[0], r[1], r[2]])
	if best < 0: out.append("Prøven ble avbrutt.")
	elif not ok: out.append("Det går ikke helt jevnt selv på %d × %d.%s" % [Settings.RES[0][0], Settings.RES[0][1], " Velg lavere grafikk, og prøv igjen." if Settings.q() > 0 else ""])
	else: out.append("Foreslått oppløsning for %.0f bilder i sekundet: %d × %d." % [want, Settings.RES[best][0], Settings.RES[best][1]])
	return out

func _write(want: float) -> void:
	var f := FileAccess.open("user://fartstest.txt", FileAccess.WRITE)
	if f:
		f.store_string("\n".join(text(want)) + "\n")
		for r in rows: f.store_string("%s hovedtråd %.1f ms\n" % [r[0], r[3]])

static func start(main: Node) -> void:
	var t := Fartstest.new()
	t.main = main
	main.add_child(t)
	await t.run()
	var lines := t.text(30.0 if Settings.q() == 0 else 60.0)
	var w: Array = main.ui._window("Fartstest", Vector2(960, 700))
	for i in lines.size(): w[1].add_child(Style.para(lines[i], 26, Style.BONE if i < lines.size() - 1 else Style.RUST))
	w[1].add_child(Style.para("Resultatet ligger også i " + ProjectSettings.globalize_path("user://fartstest.txt"), 21, Style.DIM))
	var gap := Control.new()
	gap.size_flags_vertical = Control.SIZE_EXPAND_FILL
	w[1].add_child(gap)
	if t.best >= 0 and t.best != int(Settings.v.res): w[1].add_child(Style.button("Bruk %d × %d" % Settings.RES[t.best], func():
		Settings.v.res = t.best
		Settings.save()
		main.ui.close(w[0])))
	w[1].add_child(Style.button("Ferdig", func(): main.ui.close(w[0])))
	main.ui.open(w[0])
	t.queue_free()
