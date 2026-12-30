class_name Hauling
extends Control
## Trekke teine: vri spillet når båten løfter seg. Bom, og tauet glipper litt.

var on := false
var pot := {}
var depth := 10.0
var rope := 1.0       # andel av tauet som er igjen
var step := 0.2
var needle := 0.0
var zone := 0.0
var width := 0.9
var speed := 2.6
var flash := 0.0
var good := false
var odd := false
var t := 0.0
signal done(pot: Dictionary, ok: bool)

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false

func begin(p: Dictionary, d: float) -> void:
	pot = p
	depth = d
	odd = p.get("ph", false)
	var tier := int(Game.S.upgrades.get("pots", 0))
	var n := clampf(3.0 + d / 14.0 - tier, 2.0, 8.0) + (2.0 if odd else 0.0)
	step = 1.0 / n
	rope = 1.0
	width = 0.85 + tier * 0.22
	speed = 2.7 if not odd else 3.4
	needle = 0.0
	_new_zone()
	on = true
	visible = true
	Sfx.play("creak1", 2.0)

func stop(ok: bool) -> void:
	on = false
	visible = false
	Sfx.loop("winch", 0.0)
	done.emit(pot, ok)

func _new_zone() -> void: zone = fposmod(needle + randf_range(2.0, 4.4), TAU)

func _unhandled_input(e: InputEvent) -> void:
	if not on: return
	if e.is_action_pressed("pause") or e.is_action_pressed("stop"):
		get_viewport().set_input_as_handled()
		Game.message.emit("Du slipper tauet. Teina går til bunns igjen.")
		stop(false)
		return
	if e.is_action_pressed("reel") or e.is_action_pressed("use") or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT):
		get_viewport().set_input_as_handled()
		pull()

func pull() -> void:
	good = absf(wrapf(needle - zone, -PI, PI)) < width * 0.5
	flash = 0.35
	if good:
		rope -= step
		speed = minf(speed + 0.22, 5.0)
		Sfx.play("creak%d" % randi_range(1, 3), 0.0, 1.25)
		if rope <= 0.001:
			Sfx.play("splash", -5.0)
			stop(true)
			return
	else:
		rope = minf(1.0, rope + step * 0.55)
		speed = maxf(2.4, speed - 0.3)
		Sfx.play("bump", -14.0, 1.5)
	_new_zone()

func _process(d: float) -> void:
	if not on or get_tree().paused: return
	t += d
	flash = maxf(0.0, flash - d)
	needle = fposmod(needle + speed * d, TAU)
	Sfx.loop("winch", 0.5, speed / 3.0)
	queue_redraw()

func _draw() -> void:
	var r := Rect2(1370, 210, 420, 600)
	draw_rect(r, Color(0.02, 0.05, 0.06, 0.88))
	draw_rect(r, Color("6d6852"), false, 2.0)
	draw_string(Style.caps, Vector2(r.position.x, r.position.y + 46), "Trekk når viseren er i feltet", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 27, Style.BONE)
	var c := Vector2(r.position.x + r.size.x * 0.5, r.position.y + 210)
	draw_circle(c, 128, Color("2a2721"))
	draw_arc(c, 128, 0, TAU, 60, Color("6d5f45"), 5.0)
	for i in 24: draw_line(c + Vector2.from_angle(i * TAU / 24) * 112, c + Vector2.from_angle(i * TAU / 24) * 122, Style.DIM, 2.0)
	var col := Color("5f8f66") if not odd else Color("7a5f86")
	draw_arc(c, 94, zone - width * 0.5 - PI * 0.5, zone + width * 0.5 - PI * 0.5, 24, col, 30.0)
	if flash > 0.0: draw_arc(c, 128, 0, TAU, 60, Color(Color("a9d6a0") if good else Color("e0502c"), flash * 2.5), 8.0)
	for i in 4:
		var a := needle * 2.0 + i * PI * 0.5
		draw_line(c, c + Vector2.from_angle(a) * 46, Color("7a6a4c"), 9.0)
	var dir := Vector2.from_angle(needle - PI * 0.5)
	draw_line(c + dir * 30, c + dir * 116, Style.BONE, 5.0)
	draw_circle(c, 14, Color("97845c"))
	# Tauet ned til teina
	var top := r.position.y + 372
	var bot := r.end.y - 62
	draw_rect(Rect2(r.position.x + 2, top, r.size.x - 4, bot - top), Color(0.02, 0.09, 0.10, 0.95))
	var y := lerpf(top + 18, bot - 26, clampf(rope, 0.0, 1.0))
	var x := c.x + sin(t * 1.3) * 6.0
	draw_line(Vector2(c.x, top - 20), Vector2(x, y), Color("b9a77a"), 2.5)
	var s := 1.0 if not odd else 1.0 + 0.45 * float(_stage())
	draw_rect(Rect2(x - 22 * s, y, 44 * s, 24 * s), Color("4a4030"))
	for i in 4: draw_line(Vector2(x - 22 * s + i * 14.6 * s, y), Vector2(x - 22 * s + i * 14.6 * s, y + 24 * s), Color("8a7b60"), 2.0)
	draw_rect(Rect2(x - 22 * s, y, 44 * s, 24 * s), Color("8a7b60"), false, 2.0)
	draw_string(Style.body, Vector2(r.position.x + 20, r.end.y - 22), "%.0f m igjen" % (depth * maxf(rope, 0.0)), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.BONE)
	draw_string(Style.body, Vector2(r.position.x, r.end.y - 22), "Mellomrom   X slipper", HORIZONTAL_ALIGNMENT_RIGHT, r.size.x - 20, 21, Style.DIM)

func _stage() -> int:
	for i in [1, 2, 3]:
		if not Game.S.flags.has("ekstra_%d" % i): return i
	return 3
