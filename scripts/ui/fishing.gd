class_name Fishing
extends Control
## Fisket: velg agn og dybde, senk snøret, sett kroken, hold spenningen riktig.

const LAG := ["Nær overflata", "Midt i sjøen", "Ved bunnen"]
## Hvordan fisken drar: [drag fra, til, sekunder fra, til], så det samme for hvilen.
const KAMP := {
	"jevn": {"drag": [0.6, 1.0, 0.7, 1.7], "ro": [0.0, 0.25, 1.0, 2.4], "ord": "Den drar"},
	"stup": {"drag": [0.8, 1.05, 1.5, 2.4], "ro": [0.0, 0.1, 2.2, 3.6], "ord": "Den stuper"},
	"sprint": {"drag": [0.65, 0.95, 0.4, 0.8], "ro": [0.1, 0.25, 0.6, 1.3], "ord": "Den skjener ut"},
	"tung": {"drag": [0.42, 0.6, 1.6, 2.8], "ro": [0.15, 0.25, 1.4, 2.4], "ord": "Den tynger"},
	"rull": {"drag": [0.55, 0.8, 1.0, 1.8], "ro": [0.0, 0.2, 1.0, 2.0], "ord": "Den ruller seg"},
	"slapp": {"drag": [0.4, 0.65, 0.5, 1.0], "ro": [0.0, 0.05, 1.2, 2.4], "ord": "Den slår med halen"},
	"hugg": {"drag": [0.85, 1.05, 0.4, 0.75], "ro": [0.1, 0.25, 1.5, 2.6], "ord": "Den hugger"},
	"dyp": {"drag": [0.3, 0.5, 0.6, 1.2], "ro": [0.0, 0.1, 1.6, 2.8], "ord": "Den våkner"},
	"takt": {"drag": [0.8, 0.8, 0.45, 0.45], "ro": [0.0, 0.0, 0.4, 0.4], "ord": "Fire rykk. Alltid fire"},
}

var fish := {}
var inst := {}
var state := "off"    # rig, cast, wait, bite, fight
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
var style := "jevn"
var pulling := false  # fisken drar nå
var warn := false     # den er i ferd med å dra
var tugs := 0
var woke := false
var bait := "blink"
var lag := 1
var depth := 10.0
var spots: FishSpots
signal done(result: Dictionary, spot: Dictionary)   # tomt resultat = mistet

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false

## Velg agn og dybde før snøret går ut. Det forrige valget står klart, så ett trykk er nok.
func rig(s: Dictionary, d: float, sp: FishSpots) -> void:
	spot = s
	depth = d
	spots = sp
	state = "rig"
	timer = 0.2
	lag = clampi(int(Game.S.rigg.dyp), 0, 2)
	bait = Game.S.rigg.agn
	if Game.baits(bait) <= 0: bait = "blink"
	visible = true
	Sfx.play("ui_open", -6.0)

func have() -> Array:
	return Data.agn.baits.filter(func(b): return Game.baits(b.id) > 0)

func _choose() -> void:
	var dx := int(Input.is_action_just_pressed("right") or Input.is_action_just_pressed("ui_right")) - int(Input.is_action_just_pressed("left") or Input.is_action_just_pressed("ui_left"))
	var dy := int(Input.is_action_just_pressed("back") or Input.is_action_just_pressed("ui_down")) - int(Input.is_action_just_pressed("fwd") or Input.is_action_just_pressed("ui_up"))
	if dx == 0 and dy == 0: return
	var hs := have().map(func(b): return b.id)
	if dx != 0: bait = hs[posmod(hs.find(bait) + dx, hs.size())]
	lag = clampi(lag + dy, 0, 2)
	Sfx.play("ui_click")

func _send() -> void:
	Game.S.rigg = {"agn": bait, "dyp": lag}
	begin(spots.roll(spot.zone, -1.0, bait, lag), spot, depth, [0.3, 0.55, 0.8][lag])

func begin(f: Dictionary, s: Dictionary, depth: float, down := 0.55) -> void:
	fish = f
	style = Data.taste(f).kamp
	pulling = false
	warn = false
	woke = false
	tugs = 0
	run = 0.0
	spot = s
	inst = Game.make_fish(f.id)
	state = "cast"
	timer = 1.4
	nose = Game.buff("nese")
	calm = Game.buff("hand")
	start_len = clampf(depth * down, 7.0, 36.0)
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

var prove: Variant = null     # prøvene holder her i stedet for med en tast

func held() -> bool:
	if prove != null: return prove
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
	if state == "rig":
		if timer <= 0.0: _send()
	elif state == "bite":
		var it: String = Data.bait(bait).item      # agnet går med når kroken sitter
		if it != "" and spots != null: Game.take(it, 1)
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
		"rig": _choose()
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
	var k: Dictionary = KAMP[style]
	# Dypvannsfisken følger med opp, og våkner når den ser lys.
	if style == "dyp" and length < start_len * 0.4:
		if not woke:
			woke = true
			run_t = 0.0
			pulling = false
		k = KAMP.stup
	if run_t <= 0.0:
		# Fisken veksler mellom å hvile og å dra. Hver art har sin egen måte.
		pulling = not pulling
		var q: Array = k.drag if pulling else k.ro
		run = randf_range(q[0], q[1])
		run_t = randf_range(q[2], q[3])
		if style == "takt" and not pulling:
			tugs += 1
			if tugs % 4 == 0: run_t = 2.4
	warn = not pulling and run_t < 0.35 and style != "takt"
	var hard := run * (0.55 + 0.6 * absf(sin(t * 8.0))) if style == "rull" and pulling else run
	var h := held()
	var target := (0.52 + hard * pull * 0.62) if h else (0.02 + hard * pull * 0.34)
	tension = lerpf(tension, target, 1.0 - exp(-d * 2.6))
	if h: length -= d * lerpf(3.6, 1.0, clampf(hard * pull, 0.0, 1.0)) * (0.8 + rod * 0.05)
	else: length += d * hard * pull * 2.6
	length = minf(length, start_len * 1.5)
	bad = clampf(bad + (d * (1.3 - 0.55 * calm) * (1.15 if style == "hugg" else 1.0) if tension > 0.86 else -d * 0.7), 0.0, 1.0)
	slack = clampf(slack + (d * (0.42 - 0.18 * calm) * (1.5 if style == "slapp" else 1.0) if tension < 0.13 else -d * 0.8), 0.0, 1.0)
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

const R := Rect2(1370, 210, 420, 600)

func _line(y: float, s: String, size := 22, col := Style.DIM, font: Font = null) -> void:
	draw_string(font if font else Style.body, Vector2(R.position.x + 20, y), s, HORIZONTAL_ALIGNMENT_CENTER, R.size.x - 40, size, col)

## Artene du har fått før, som liker dette agnet på denne dybden akkurat nå.
func suits() -> Array:
	if spots == null: return []
	return spots.possible(spot.zone, Game.up("rod")).filter(func(f): return Data.taste(f).agn.has(bait) and Data.taste(f).dyp == FishSpots.LAG[lag])

func _draw_rig() -> void:
	draw_rect(R, Color(0.02, 0.05, 0.06, 0.9))
	draw_rect(R, Color("6d6852"), false, 2.0)
	var y := R.position.y
	_line(y + 46, "Agn og dybde", 30, Style.BONE, Style.caps)
	_line(y + 78, "%.0f m, %s" % [depth, spots.world.sky.weather], 22)
	var b := Data.bait(bait)
	var n := Game.baits(bait)
	draw_rect(Rect2(R.position.x + 20, y + 98, R.size.x - 40, 62), Color(0, 0, 0, 0.45))
	_line(y + 138, b.name + ("" if b.item == "" else " ×%d" % n), 28, Style.BONE)
	if have().size() > 1:
		Pad.glyph(self, Vector2(R.position.x + 30, y + 129), "left", 30)
		Pad.glyph(self, Vector2(R.end.x - 30 - Pad.glyph_w("right", 30), y + 129), "right", 30)
	draw_multiline_string(Style.ital, Vector2(R.position.x + 24, y + 188), b.hint, HORIZONTAL_ALIGNMENT_CENTER, R.size.x - 48, 21, 2, Style.DIM)
	for i in 3:
		var q := Rect2(R.position.x + 20, y + 236 + i * 56, R.size.x - 40, 50)
		draw_rect(q, Color(0.07, 0.22, 0.23).lerp(Color(0.01, 0.04, 0.07), i / 2.0))
		if i == lag: draw_rect(q, Style.RUST, false, 3.0)
		draw_string(Style.body, q.position + Vector2(16, 33), LAG[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 24, Style.BONE if i == lag else Style.DIM)
		draw_string(Style.body, q.position + Vector2(0, 33), "%.0f m" % (depth * [0.3, 0.55, 0.95][i]), HORIZONTAL_ALIGNMENT_RIGHT, q.size.x - 16, 22, Style.DIM)
	var all := suits()
	var known := all.filter(func(f): return Game.S.caught.has(f.id)).map(func(f): return f.name.to_lower())
	var s := "Ingenting her liker dette." if all.is_empty() else ""
	if not known.is_empty(): s = "Passer for " + ", ".join(known.slice(0, 4)) + "."
	var rest := all.size() - known.size()
	if rest > 0: s += (" Og " if s != "" else "Passer for ") + "%d art%s du ikke kjenner." % [rest, "" if rest == 1 else "er"]
	draw_multiline_string(Style.body, Vector2(R.position.x + 24, y + 436), s, HORIZONTAL_ALIGNMENT_CENTER, R.size.x - 48, 21, 3, Style.SEA if not all.is_empty() else Style.DIM)
	_line(y + 540, Pad.fill("Slipp snøret: {reel}"), 24, Style.BONE)
	_line(y + 574, Pad.fill("{fwd} og {back} velger dybde. {stop} avbryter.") if not Pad.on else Pad.fill("Opp og ned velger dybde. {stop} avbryter."), 20)

func _draw() -> void:
	if state == "rig":
		_draw_rig()
		return
	var r := R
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
		"fight": msg = KAMP["stup" if woke else style].ord if pulling or warn else Pad.fill("Hold {reel} for å dra inn")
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
	draw_string(Style.caps, Vector2(r.position.x, r.position.y + 46), msg, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 28, Style.RUST if state == "bite" or (state == "fight" and (pulling or warn)) else Style.BONE)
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
