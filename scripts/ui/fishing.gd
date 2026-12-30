class_name Fishing
extends Control
## Fiskekampen: senk snøret, sett kroken, hold spenningen riktig.

var fish := {}
var inst := {}
var state := "off"    # cast, wait, bite, fight
var timer := 0.0
var length := 0.0
var start_len := 0.0
var tension := 0.3
var run := 0.0        # hvor hardt fisken drar nå
var run_t := 0.0
var bad := 0.0
var slack := 0.0
var t := 0.0
var x := 0.0
var spot := {}
var nose := 0.0      # virkninger av mat
var calm := 0.0
var _buzz := 0.0
signal done(result: Dictionary, spot: Dictionary)   # tomt resultat = mistet

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false

func begin(f: Dictionary, s: Dictionary, depth: float) -> void:
	fish = f
	spot = s
	inst = Game.make_fish(f.id)
	state = "cast"
	timer = 1.4
	nose = Game.buff("nese")
	calm = Game.buff("hand")
	start_len = clampf(depth * 0.55, 7.0, 34.0)
	length = 0.0
	tension = 0.25
	bad = 0.0
	slack = 0.0
	run_t = 1.0
	visible = true
	Sfx.play("cast")

func stop(ok: bool) -> void:
	state = "off"
	visible = false
	Sfx.loop("reel_loop", 0.0)
	done.emit(inst if ok else {}, spot)

func held() -> bool:
	return Pad.reel_held()

func _unhandled_input(e: InputEvent) -> void:
	if state == "off": return
	if e.is_action_pressed("pause") or e.is_action_pressed("stop"):
		get_viewport().set_input_as_handled()
		Game.message.emit("Du drar inn snøret.")
		stop(false)
		return
	var press: bool = Pad.reel_pressed(e)
	if not press: return
	if state == "bite":
		state = "fight"
		length = start_len
		tension = 0.45
		Sfx.play("splash", -8.0)
	elif state == "wait":
		Game.message.emit("For tidlig.")
		timer = randf_range(1.5, 3.5)

func _process(d: float) -> void:
	if state == "off": return
	if get_tree().paused: return
	t += d
	timer -= d
	match state:
		"cast":
			length = move_toward(length, start_len, d * start_len / 1.4)
			if timer <= 0.0:
				state = "wait"
				timer = randf_range(1.6, 4.5) * (1.0 - 0.45 * nose)
		"wait":
			if timer <= 0.0:
				state = "bite"
				timer = 1.3
				Sfx.play("creak1", 4.0, 1.7)
				Pad.rumble(0.5, 0.8, 0.35)
		"bite":
			if timer <= 0.0:
				state = "wait"
				timer = randf_range(1.5, 4.0)
		"fight": _fight(d)
	queue_redraw()

func _fight(d: float) -> void:
	var rod := Game.up("rod")
	var pull: float = clampf(fish.strength / (rod + 0.5) * 1.12, 0.25, 1.7)
	run_t -= d
	if run_t <= 0.0:
		# Fisken veksler mellom å hvile og å stikke av.
		run = randf_range(0.6, 1.0) if run < 0.4 else randf_range(0.0, 0.25)
		run_t = randf_range(0.7, 1.7) if run > 0.4 else randf_range(1.0, 2.4)
	var h := held()
	var target := (0.52 + run * pull * 0.62) if h else (0.02 + run * pull * 0.34)
	tension = lerpf(tension, target, 1.0 - exp(-d * 2.6))
	if h: length -= d * lerpf(3.6, 1.0, clampf(run * pull, 0.0, 1.0)) * (0.8 + rod * 0.05)
	else: length += d * run * pull * 2.6
	length = minf(length, start_len * 1.5)
	bad = clampf(bad + (d * (1.3 - 0.55 * calm) if tension > 0.86 else -d * 0.7), 0.0, 1.0)
	slack = clampf(slack + (d * (0.42 - 0.18 * calm) if tension < 0.13 else -d * 0.8), 0.0, 1.0)
	x = lerpf(x, sin(t * (1.0 + run * 2.5)) * (30.0 + run * 90.0), d * 3.0)
	Sfx.loop("reel_loop", 0.5 if h else 0.0, 0.8 + 0.5 * (1.0 - run))
	_buzz -= d
	if _buzz <= 0.0:   # stanga kjennes i hendene
		_buzz = 0.1
		Pad.rumble(clampf(tension * 0.35 + run * 0.15, 0.0, 0.6), bad * 0.9, 0.14)
	if bad >= 1.0:
		Pad.rumble(1.0, 1.0, 0.25)
		Sfx.play("line_snap")
		Game.message.emit("Snøret røk." if fish.strength <= rod else "Snøret røk. Fisken er for sterk for det.")
		stop(false)
	elif slack >= 1.0:
		Game.message.emit("Den slapp taket.")
		stop(false)
	elif length <= 0.0: stop(true)

func _draw() -> void:
	var r := Rect2(1370, 210, 420, 600)
	draw_rect(r, Color(0.02, 0.05, 0.06, 0.88))
	draw_rect(r, Color("6d6852"), false, 2.0)
	var top := r.position.y + 70
	var bot := r.end.y - 90
	for i in 8:
		draw_rect(Rect2(r.position.x + 2, top + i * (bot - top) / 8.0, r.size.x - 4, (bot - top) / 8.0), Color(0.05, 0.17, 0.18).lerp(Color(0.01, 0.03, 0.05), i / 7.0))
	var pts := PackedVector2Array()
	for i in 22: pts.append(Vector2(r.position.x + 2 + i * (r.size.x - 4) / 21.0, top + sin(i * 0.8 + t * 2.0) * 4.0))
	draw_polyline(pts, Color("a9c7bd"), 2.5)
	var cx := r.position.x + 170
	var y := lerpf(top, bot - 30, clampf(length / (start_len * 1.15), 0.0, 1.0))
	var fx := cx + (x if state == "fight" else sin(t * 1.4) * 8.0)
	var lc := Color("e8dfc6").lerp(Color("e0502c"), smoothstep(0.7, 1.0, tension) if state == "fight" else 0.0)
	draw_line(Vector2(cx, r.position.y + 14), Vector2(fx, y), lc, 2.0)
	var msg := ""
	match state:
		"cast": msg = "Snøret synker …"
		"wait": msg = "Vent på napp"
		"bite": msg = Pad.fill("NAPP! Trykk {reel}")
		"fight": msg = Pad.fill("Hold {reel} for å dra inn")
	if state == "fight" or state == "bite":
		# Bare en skygge. Du får se hva det er når den er oppe.
		var sz: float = 26.0 + 12.0 * sqrt(float(fish.size[0] * fish.size[1]))
		var tail := sin(t * (6.0 + run * 14.0)) * 8.0
		var s := 1.0 if cos(t * (1.0 + run * 2.5)) > 0.0 else -1.0
		var col := Color(0, 0.01, 0.02, 0.95)
		var body := PackedVector2Array()
		for i in 14:
			var a := i * TAU / 14.0
			body.append(Vector2(fx + cos(a) * sz, y + 14 + sin(a) * sz * 0.36))
		draw_colored_polygon(body, col)
		draw_colored_polygon(PackedVector2Array([Vector2(fx - s * sz * 0.8, y + 14), Vector2(fx - s * sz * 1.5, y - 4 + tail), Vector2(fx - s * sz * 1.5, y + 32 + tail)]), col)
		draw_circle(Vector2(fx + s * sz * 0.6, y + 10), 3.0, Color("cfe0b0") if state == "fight" else Color("ffcf7a"))
	else: draw_circle(Vector2(fx, y), 5, Style.RUST)
	draw_string(Style.caps, Vector2(r.position.x, r.position.y + 46), msg, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 28, Style.RUST if state == "bite" else Style.BONE)
	if state != "fight":
		draw_string(Style.body, Vector2(r.position.x, r.end.y - 34), Pad.fill("{stop} avbryter"), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 22, Style.DIM)
		return
	# Spenningsmåler
	var g := Rect2(r.end.x - 70, top + 10, 34, bot - top - 20)
	draw_rect(g, Color(0, 0, 0, 0.7))
	draw_rect(Rect2(g.position.x, g.position.y, 34, g.size.y * 0.14), Color("8a2f1d"))
	draw_rect(Rect2(g.position.x, g.position.y + g.size.y * 0.14, 34, g.size.y * 0.73), Color("3f5f47"))
	draw_rect(Rect2(g.position.x, g.position.y + g.size.y * 0.87, 34, g.size.y * 0.13), Color("6b5a2c"))
	var ty := g.end.y - clampf(tension, 0.0, 1.0) * g.size.y
	draw_colored_polygon(PackedVector2Array([Vector2(g.position.x - 16, ty - 10), Vector2(g.position.x + 2, ty), Vector2(g.position.x - 16, ty + 10)]), Style.BONE)
	draw_line(Vector2(g.position.x, ty), Vector2(g.end.x, ty), Style.BONE, 3)
	draw_rect(g, Style.DIM, false, 2)
	draw_string(Style.body, Vector2(r.position.x + 20, r.end.y - 48), "%.0f m igjen" % maxf(0, length), HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.BONE)
	if bad > 0.05: draw_string(Style.caps, Vector2(r.position.x + 20, r.end.y - 18), "Slipp! Snøret ryker", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color("e0502c"))
	elif slack > 0.1: draw_string(Style.caps, Vector2(r.position.x + 20, r.end.y - 18), "For slakt! Dra inn", HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Color("d0b050"))
