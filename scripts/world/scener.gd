class_name Scener
extends Node
## Korte scener: åpningen, første gang i ei havn, drømmen og morgenen etterpå. Et trykk hopper over.
## Prøvene (--run) hopper over alt, så gangen i dem er som før. Driveren kan be om en scene med «scene <navn>».

var main: Node
var on := false
var shown := false         # siste scene ble vist, så tittelen er allerede brukt
var force := false         # driveren vil se scenen
var _skip := false
var _bars: Array[ColorRect] = []
var _line := Label.new()
var _bar := 0.0
var _hint := Label.new()
var _t := 0.0
var _tone: Tween

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	process_priority = 20      # etter kameraet
	for i in 2:
		var c := ColorRect.new()
		c.color = Color(0.012, 0.012, 0.016)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.size = Vector2(1920, 0)
		main.ui.root.add_child(c)
		_bars.append(c)
	for l: Label in [_line, _hint]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.z_index = 60         # over det svarte
		l.modulate.a = 0.0
		main.ui.root.add_child(l)
	_line.add_theme_font_override("font", Style.ital)
	_line.add_theme_font_size_override("font_size", Style.px(38))
	_line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_line.position = Vector2(410, 480)
	_line.size = Vector2(1100, 130)
	_hint.add_theme_font_size_override("font_size", Style.px(22))
	_hint.add_theme_color_override("font_color", Style.DIM)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_hint.position = Vector2(1360, 1014)
	_hint.size = Vector2(500, 40)

func _off() -> bool:
	shown = false
	return not force and Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--run="))

func _process(d: float) -> void:
	_bar = move_toward(_bar, 1.0 if on else 0.0, d * 1.6)
	var h := 96.0 * smoothstep(0.0, 1.0, _bar)
	_bars[0].size.y = h
	_bars[1].position.y = 1080.0 - h
	_bars[1].size.y = h
	main.ui.hud.modulate.a = 1.0 - _bar
	if on: _t += d
	_hint.modulate.a = move_toward(_hint.modulate.a, 0.7 if on and _t > 1.2 and _t < 6.0 else 0.0, d * 2.0)

func _input(e: InputEvent) -> void:
	if not on or not e.is_pressed() or e.is_echo(): return
	if e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton:
		get_viewport().set_input_as_handled()
		if _t > 0.4: _skip = true

func _begin() -> void:
	on = true
	_skip = false
	_t = 0.0
	_hint.text = "Trykk for å hoppe over"
	main.walker.set_physics_process(false)
	main.walker.visible = main.walker.active

func _end() -> void:
	on = false
	shown = true
	force = false
	main.walker.set_physics_process(true)

## Kameraet glir fra a til b mens det ser fra la mot lb.
func _shot(a: Vector3, b: Vector3, la: Vector3, lb: Vector3, secs: float) -> void:
	if _skip: return
	var rig: CameraRig = main.rig
	rig.mode = "scene"
	var t := 0.0
	while t < secs and not _skip:
		var k := smoothstep(-0.12, 1.12, t / secs)
		var p := a.lerp(b, k)
		p.y = maxf(p.y, maxf(Terrain.height(p.x, p.z), Ocean.height(p.x, p.z)) + 0.7)
		rig.global_position = p
		rig.look_at(la.lerp(lb, k))
		await get_tree().process_frame
		t += get_process_delta_time()

func _wait(secs: float) -> void:
	var t := 0.0
	while t < secs and not _skip:
		await get_tree().process_frame
		t += get_process_delta_time()

## Toner det svarte. Avbryter en toning som er i gang, så et raskt trykk ikke gir to om hverandre.
func _dark(to: float, secs: float) -> void:
	if _tone: _tone.kill()
	_tone = create_tween()
	_tone.tween_property(main.ui.fade, "color:a", to, secs)
	await _tone.finished

func _axes(h: Dictionary) -> Array:
	var o: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	return [o, Vector3(-o.z, 0, o.x)]

## Nytt spill, når brevet er lagt bort: innseilinga, og så ned til deg på kaia.
func opening() -> void:
	var tx: Dictionary = Mood.data().aapning
	if _off():
		main.ui.title("Vardhamna", tx.under)
		return
	var w: World = main.world
	var h: Dictionary = w.harbors[Data.game.start_harbor]
	var ax := _axes(h)
	var o: Vector3 = ax[0]
	var s: Vector3 = ax[1]
	var back: String = main.rig.mode
	_begin()
	main.ui.fade.color.a = 1.0
	_dark(0.0, 2.6)
	Sfx.sting("aapning", 0.0, -60.0)
	main.ui.title(tx.tittel, tx.under, 6.0)
	await _shot(h.tip + o * 190.0 + s * 62.0 + Vector3(0, 2.2, 0), h.tip + o * 92.0 + s * 30.0 + Vector3(0, 5.5, 0), h.tip + s * -46.0 + Vector3(0, 11, 0), h.center + Vector3(0, 7, 0), 10.5)
	if not _skip:
		await _dark(1.0, 0.7)
		_dark(0.0, 0.9)
		var me: Vector3 = main.walker.position
		var eye: Vector3 = me + o * 4.4 + s * 0.9 + Vector3(0, 2.0, 0)
		await _shot(me + o * 17.0 + s * 9.0 + Vector3(0, 10.0, 0), eye, me + Vector3(0, 4.0, 0), me + Vector3(0, 1.7, 0) - o * 3.0, 7.5)
	else: _dark(0.0, 0.4)
	main.rig.mode = back
	_end()
	main.ui.title(h.d.name, h.d.desc, 5.0)

## Første gang du legger til. Kalles mens skjermen er svart.
func arrival(id: String) -> void:
	if _off(): return
	var h: Dictionary = main.world.harbors[id]
	var ax := _axes(h)
	var o: Vector3 = ax[0]
	var s: Vector3 = ax[1]
	var back: String = main.rig.mode
	_begin()
	_dark(0.0, 1.0)
	main.ui.title(h.d.name, h.d.desc, 6.0)
	var top: Vector3 = h.center + Vector3(0, 5.0, 0)
	await _shot(h.tip + o * 34.0 + s * 26.0 + Vector3(0, 9.0, 0), h.tip + o * 16.0 - s * 14.0 + Vector3(0, 6.0, 0), top + s * 6.0, top - s * 6.0, 7.0)
	await _dark(1.0, 0.35)
	main.rig.mode = back
	_end()

## Én setning mens det er svart. Hvor ille den er, kommer an på forstanden du la deg med.
func dream() -> void:
	if _off(): return
	var k: Dictionary = Mood.data().drommer
	var mad: float = main.get_meta("sov_med", 100.0)
	var l: Array = k.rolig if mad > 60.0 else (k.urolig if mad > 25.0 else k.skrekk)
	var bad := mad <= 60.0
	on = true
	_skip = false
	_t = 0.0
	_hint.text = "Trykk for å våkne"
	Sfx.sting("mareritt" if bad else "sovn", -2.0, -60.0)
	_line.text = l[int(Game.S.day) % l.size()]
	var tw := create_tween()
	tw.tween_interval(0.7)
	tw.tween_property(_line, "modulate:a", 1.0, 1.2)
	await _wait(6.5)
	tw.kill()
	tw = create_tween()
	tw.tween_property(_line, "modulate:a", 0.0, 0.3 if _skip else 1.0)
	await tw.finished
	if _skip: Sfx.motif.stop()
	on = false

## Morgen eller kveld over sjøen før du står opp.
func wake(to: float) -> void:
	if _off() or main.inne.on: return
	var me: Vector3 = main.mood.at()
	var h: Dictionary = main.world.harbors[main.mood.port(me)[0]]
	var ax := _axes(h)
	var o: Vector3 = ax[0]
	var s: Vector3 = ax[1]
	var back: String = main.rig.mode
	_begin()
	Sfx.sting("soloppgang" if to < 12.0 else "kveld", -3.0, -60.0)
	if to < 12.0 and main.world.sky.light_level > 0.3: Sfx.play("hone", -14.0, 1.1)
	_dark(0.0, 2.2)
	var c: Vector3 = h.center + Vector3(0, 13.0, 0)
	# Se mot sola der den står opp, så langt havna tillater det.
	if to < 12.0:
		o = (o * 0.55 + Vector3(0.81, 0, 0.58)).normalized() if o.dot(Vector3(0.81, 0, 0.58)) > -0.5 else o
		s = Vector3(-o.z, 0, o.x)
	await _shot(c - o * 10.0 - s * 16.0, c - o * 6.0 + s * 4.0 + Vector3(0, 3.0, 0), c + o * 90.0 - s * 30.0 - Vector3(0, 7, 0), c + o * 120.0 + s * 12.0 + Vector3(0, 8, 0), 6.5)
	await _dark(1.0, 0.35)
	main.rig.mode = back
	_end()
