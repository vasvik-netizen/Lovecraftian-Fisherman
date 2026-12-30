class_name Salvage
extends Control
## Skrape vrak: styr dreggen ned mellom spantene, få tak i noe og få det opp uten å henge fast.
## Lykta når bare et stykke. Etter en stund er det flere som leter.

const R := Rect2(1200, 104, 660, 750)
var on := false
var site := {}
var kind := "trebaat"
var depth := 10.0
var g := Vector2.ZERO       # dreggen, i panelets koordinater
var v := Vector2.ZERO
var held := {}
var things := []            # {id, p, taken}
var ribs := []              # [Vector2 fot, Vector2 topp]
var floor_y := PackedFloat32Array()
var wear := 0.0
var hurt := 0.0
var got := []
var hand := {}              # {root, p, state, t, item}
var wait := 20.0
var t := 0.0
var top := 0.0
var bot := 0.0
signal done(site: Dictionary, got: Array, lost: bool)

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	visible = false

func begin(s: Dictionary, n: int, gear: Gear) -> void:
	site = s
	kind = s.kind
	depth = s.depth
	top = R.position.y + 78
	bot = R.end.y - 74
	g = Vector2(R.position.x + R.size.x * 0.5, top + 20)
	v = Vector2.ZERO
	held = {}
	got = []
	wear = 0.0
	hurt = 0.0
	hand = {}
	t = 0.0
	wait = randf_range(16.0, 26.0) - minf(8.0, depth * 0.08)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(s.id)
	floor_y.clear()
	for i in 34: floor_y.append(bot - 26 - 34.0 * exp(-pow((i - 17) / 9.0, 2.0)) - rng.randf() * 8.0)
	ribs.clear()
	things.clear()
	# Spantene står som ei rekke bøyde ribbein, med tingene mellom.
	var m := 7
	for i in m:
		var x := R.position.x + 90 + i * (R.size.x - 180) / (m - 1.0) + rng.randf_range(-14, 14)
		var hgt := rng.randf_range(70, 175) * (1.0 if absf(i - 3.0) > 0.5 else 1.25)
		var foot := Vector2(x, ground(x) + 6)
		var tip := foot + Vector2((3 - i) * rng.randf_range(4, 13), -hgt)
		# Dreggen med last trenger 44 punkter. Uten dette kunne ting gripes, men ikke heises opp.
		if i > 0:
			foot.x = maxf(foot.x, ribs[i - 1][0].x + 68.0)
			tip.x = maxf(tip.x, ribs[i - 1][1].x + 66.0)
		ribs.append([foot, tip])
	var slots := range(m - 1)
	for i in n:
		var k: int = slots.pop_at(rng.randi() % slots.size())
		var x: float = lerpf(ribs[k][0].x, ribs[k + 1][0].x, 0.5)
		things.append({"id": gear.loot(kind), "p": Vector2(x, ground(x) - 14), "taken": false})
	on = true
	visible = true
	Sfx.play("anchor", -10.0, 1.2)

func stop(lost: bool) -> void:
	on = false
	visible = false
	Sfx.loop("winch", 0.0)
	done.emit(site, got, lost)

func ground(x: float) -> float:
	var u := clampf((x - R.position.x) / R.size.x, 0.0, 1.0) * (floor_y.size() - 1)
	var i := mini(int(u), floor_y.size() - 2)
	return lerpf(floor_y[i], floor_y[i + 1], u - i)

func _unhandled_input(e: InputEvent) -> void:
	if not on: return
	if e.is_action_pressed("pause") or e.is_action_pressed("stop"):
		get_viewport().set_input_as_handled()
		if not held.is_empty(): Game.message.emit("Du drar inn dreggen. Det du holdt i, blir igjen.")
		stop(false)

func _process(d: float) -> void:
	if not on or get_tree().paused: return
	t += d
	hurt = maxf(0.0, hurt - d)
	var up := Input.is_action_pressed("reel") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	var ax := Input.get_axis("left", "right")
	var heavy := 0.72 if not held.is_empty() else 1.0
	var tier := int(Game.S.upgrades.get("dredge", 0))
	v.x = clampf(v.x + ax * 300.0 * d, -125.0, 125.0) * exp(-d * (0.9 if ax != 0.0 else 1.9))
	v.y = lerpf(v.y, (-130.0 - tier * 14.0) * heavy if up else 105.0, 1.0 - exp(-d * 3.5))
	# Dønningen drar i båten, og båten drar i vaieren.
	g.x += (v.x + sin(t * 0.9) * 13.0 * (0.5 + Ocean.amp)) * d
	g.y += v.y * d
	g.x = clampf(g.x, R.position.x + 26, R.end.x - 26)
	Sfx.loop("winch", 0.55 if up else 0.18, 1.1 if up else 1.5)
	var gy := ground(g.x) - 14
	if g.y > gy:
		g.y = gy
		v.y = minf(v.y, 0.0)
	_ribs()
	if not on: return
	_things()
	_hand(d)
	if on and g.y < top + 4:
		g.y = top + 4
		if not held.is_empty(): _landed()
	queue_redraw()

func _ribs() -> void:
	for r in ribs:
		var c := Geometry2D.get_closest_point_to_segment(g, r[0], r[1])
		var dd := g - c
		var gap := 15.0 + (7.0 if not held.is_empty() else 0.0)
		if dd.length() < gap:
			var n := dd.normalized() if dd.length() > 0.1 else Vector2.UP
			var into := -v.dot(n)
			g = c + n * gap
			if into > 0.0: v += n * into * 1.35
			if into > 34.0 and hurt <= 0.0:
				hurt = 0.7
				_wear(clampf(into / 650.0, 0.06, 0.22))
				Sfx.play("clank", -4.0, randf_range(0.9, 1.15))
				if into > 110.0 and not held.is_empty(): _drop("Den glapp.")

func _wear(k: float) -> void:
	wear += k * (1.0 - 0.18 * int(Game.S.upgrades.get("dredge", 0)))
	if wear >= 1.0 and on:
		Sfx.play("line_snap")
		Game.message.emit("Dreggen satte seg fast, og du måtte kappe. Vraket får være i fred noen dager.")
		stop(true)

func _things() -> void:
	if not held.is_empty():
		held.p = g + Vector2(0, 24)
		return
	for x in things:
		if not x.taken and g.distance_to(x.p) < 25.0:
			held = x
			Sfx.play("clank", -9.0, 1.4)
			return

func _drop(msg: String) -> void:
	if held.is_empty(): return
	held.p = Vector2(clampf(held.p.x, R.position.x + 40, R.end.x - 40), 0)
	held.p.y = ground(held.p.x) - 14
	held = {}
	Game.message.emit(msg)

func _landed() -> void:
	held.taken = true
	got.append(held.id)
	Sfx.play("splash", -7.0, 1.2)
	Sfx.play("coin", -6.0, 0.7)
	Game.message.emit(Data.thing_name(held.id))
	held = {}
	if things.all(func(x): return x.taken): stop(false)

# Hånda leter også. Noen ganger er den ute etter dreggen, noen ganger vil den hjelpe.
func _hand(d: float) -> void:
	if hand.is_empty():
		wait -= d * (0.7 + ui_fear())
		if wait > 0.0: return
		var x := R.position.x + (70.0 if g.x > R.position.x + R.size.x * 0.5 else R.size.x - 70.0)
		var help: bool = randf() < 0.22 and held.is_empty()
		hand = {"root": Vector2(x, ground(x) + 14), "p": Vector2(x, ground(x) + 10), "t": 0.0, "help": help, "back": false}
		if help: hand.item = {"id": ["tinnknapp", "lommeur", "solvskilling", "messing"].pick_random(), "p": hand.p, "taken": false}
		Sfx.one_of("whisper", 4, -3.0)
		return
	hand.t += d
	var goal: Vector2 = g + Vector2(0, 8)
	if hand.help: goal = hand.root + Vector2((g.x - hand.root.x) * 0.35, -120.0 + sin(t) * 6.0)
	if hand.back: goal = hand.root + Vector2(0, 30)
	var reach := 330.0 + depth
	if not hand.help and not hand.back and hand.root.distance_to(goal) > reach: goal = hand.root + (goal - hand.root).normalized() * reach
	var sp: float = (54.0 + ui_fear() * 26.0 + hand.t * 1.2) if not hand.back else 150.0
	hand.p = hand.p.move_toward(goal, sp * d)
	if hand.help and not hand.back:
		if hand.has("item"): hand.item.p = hand.p + Vector2(0, -12)
		if hand.p.distance_to(g) < 34.0 and held.is_empty() and hand.has("item"):
			held = hand.item
			things.append(held)
			hand.erase("item")
			hand.back = true
			Game.sanity(-5.0)
			Game.message.emit("Noen rakte deg den.")
			Sfx.play("clank", -8.0, 0.8)
		elif hand.t > 22.0: hand.back = true
	elif not hand.back and hand.p.distance_to(g) < 20.0:
		hand.back = true
		Game.sanity(-7.0)
		Sfx.play("sting", -4.0)
		v.y += 90.0
		_drop("Noe tok den tilbake.")
		_wear(0.24)
		return
	elif not hand.back and hand.t > 20.0: hand.back = true
	if hand.back and hand.p.distance_to(hand.root + Vector2(0, 30)) < 6.0:
		hand = {}
		wait = randf_range(11.0, 20.0)

func ui_fear() -> float:
	return (0.45 if Game.is_night() else 0.0) + (100.0 - Game.S.sanity) * 0.006

func _seen(p: Vector2) -> float:
	# Dagslyset når ned et stykke. Lykta tar resten, rundt dreggen.
	var day := clampf(1.15 - depth / 42.0, 0.0, 1.0) * (0.25 if Game.is_night() else 1.0)
	var r := 105.0 + Game.up("light") * 1.15
	return clampf(maxf(day, 1.0 - smoothstep(r * 0.45, r, p.distance_to(g))), 0.0, 1.0)

func _draw() -> void:
	if not on: return
	draw_rect(R, Color(0.02, 0.05, 0.06, 0.94))
	for i in 10:
		var k := i / 9.0
		var c := Color(0.05, 0.17, 0.18).lerp(Color(0.008, 0.022, 0.035), minf(1.0, k * (0.5 + depth / 40.0)))
		draw_rect(Rect2(R.position.x + 2, top + i * (bot - top) / 10.0, R.size.x - 4, (bot - top) / 10.0 + 1), c)
	# Lysskjær rundt dreggen
	var lr := 105.0 + Game.up("light") * 1.15
	for i in 5: _disc(g, lr * (1.0 - i * 0.17), Color(0.55, 0.62, 0.45, 0.028))
	var wave := PackedVector2Array()
	for i in 30: wave.append(Vector2(R.position.x + 2 + i * (R.size.x - 4) / 29.0, top + sin(i * 0.8 + t * 2.0) * 3.5))
	draw_polyline(wave, Color("a9c7bd"), 2.5)
	# Bunn
	var n := floor_y.size()
	for i in n - 1:
		var a := Vector2(R.position.x + 2 + i * (R.size.x - 4) / (n - 1.0), floor_y[i])
		var b := Vector2(R.position.x + 2 + (i + 1) * (R.size.x - 4) / (n - 1.0), floor_y[i + 1])
		draw_colored_polygon(PackedVector2Array([a, b, Vector2(b.x, bot), Vector2(a.x, bot)]), Color("0b1212").lerp(Color("4a5340"), 0.10 + 0.75 * _seen((a + b) * 0.5)))
	# Vraket: kjøl og spant
	var bone := Color("b9b29a") if kind == "hvalfall" else (Color("5a4a38") if kind == "trebaat" else (Color("6d4a36") if kind != "navnlaus" else Color("59636b")))
	for i in ribs.size():
		var r: Array = ribs[i]
		var s := _seen((r[0] + r[1]) * 0.5)
		var col := Color("060b0d").lerp(bone, 0.10 + 0.9 * s)
		var mid: Vector2 = (r[0] + r[1]) * 0.5 + Vector2(-(3 - i) * 3.0, 0)
		if kind == "navnlaus":
			draw_line(r[0], r[1], col, 11.0)
			for q in 6: draw_line(r[0].lerp(r[1], q / 6.0) + Vector2(-9, 0), r[0].lerp(r[1], q / 6.0) + Vector2(3 if q % 2 else 9, 0), Color(col, 0.9).lightened(0.25), 2.0)
		else:
			draw_line(r[0], mid, col, 13.0)
			draw_line(mid, r[1], col, 9.0)
			draw_circle(mid, 5.5, col)
		if i > 0 and kind != "hvalfall":
			draw_line(ribs[i - 1][0] + Vector2(0, -7), r[0] + Vector2(0, -7), Color("060b0d").lerp(bone, 0.08 + 0.6 * s), 8.0)
	# Ting
	for x in things:
		if x.taken: continue
		var s := 1.0 if is_same(x, held) else _seen(x.p)
		_item(x.id, x.p, s)
	if hand.has("item"): _item(hand.item.id, hand.item.p, maxf(0.35, _seen(hand.item.p)))
	if not hand.is_empty(): _arm()
	# Vaier og dregg
	draw_line(Vector2(R.position.x + R.size.x * 0.5 + (g.x - R.position.x - R.size.x * 0.5) * 0.35, R.position.y + 60), g + Vector2(0, -16), Color("e8dfc6").lerp(Color("e0502c"), wear), 2.2)
	var gc := Color("cfc6ad") if hurt <= 0.0 else Color("e0502c")
	var o := 0.55 if held.is_empty() else 0.2
	draw_line(g + Vector2(0, -18), g + Vector2(0, 2), gc, 5.0)
	for s in [-1.0, 1.0]:
		draw_line(g, g + Vector2(s * 20 * o + s * 5, 10), gc, 4.0)
		draw_line(g + Vector2(s * 20 * o + s * 5, 10), g + Vector2(s * 15 * o, 21), gc, 3.0)
	draw_rect(Rect2(R.position, Vector2(R.size.x, 72)), Color(0.02, 0.05, 0.06, 1.0))
	draw_rect(Rect2(R.position.x, bot, R.size.x, R.end.y - bot), Color(0.02, 0.05, 0.06, 1.0))
	draw_rect(R, Color("6d6852"), false, 2.0)
	draw_string(Style.caps, R.position + Vector2(0, 36), Gear.LOOT[kind].name, HORIZONTAL_ALIGNMENT_CENTER, R.size.x, 30, Style.BONE)
	draw_string(Style.body, R.position + Vector2(0, 62), "%.0f m    %d igjen" % [depth, things.filter(func(x): return not x.taken).size()], HORIZONTAL_ALIGNMENT_CENTER, R.size.x, 21, Style.DIM)
	draw_string(Style.body, Vector2(R.position.x + 18, bot + 28), "Vaier", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Style.BONE)
	draw_rect(Rect2(R.position.x + 84, bot + 12, R.size.x - 104, 16), Color(0, 0, 0, 0.7))
	draw_rect(Rect2(R.position.x + 84, bot + 12, (R.size.x - 104) * clampf(1.0 - wear, 0.0, 1.0), 16), Color("5f7f62") if wear < 0.65 else Color("e0502c"))
	draw_string(Style.body, Vector2(R.position.x, R.end.y - 14), "A/D styrer   Mellomrom hever   X avslutter", HORIZONTAL_ALIGNMENT_CENTER, R.size.x, 21, Style.DIM)

func _disc(c: Vector2, r: float, col: Color) -> void:
	# Holder skjæret innenfor panelet.
	var pts := PackedVector2Array()
	for i in 28:
		var q := c + Vector2.from_angle(i * TAU / 28.0) * r
		pts.append(Vector2(clampf(q.x, R.position.x + 2, R.end.x - 2), clampf(q.y, top, bot)))
	draw_colored_polygon(pts, col)

func _item(id: String, p: Vector2, s: float) -> void:
	var tex := Style.icon(id)
	if tex == null: return
	var ts := tex.get_size()
	var k := 50.0 / maxf(ts.x, ts.y)
	if s > 0.15: draw_circle(p, 25, Color(0.95, 0.85, 0.55, 0.07 * s * (1.0 + 0.5 * sin(t * 2.6))))
	draw_texture_rect(tex, Rect2(p - ts * k * 0.5, ts * k), false, Color(1, 1, 1, 0.12 + 0.88 * s).darkened(0.75 * (1.0 - s)))

func _arm() -> void:
	var a: Vector2 = hand.root
	var b: Vector2 = hand.p
	var s := maxf(0.25, _seen(b))
	var c := Color("0a1013").lerp(Color("aeb9ad"), s)
	# Altfor mange albuer
	var pts := PackedVector2Array()
	var nrm := (b - a).orthogonal().normalized()
	var m := 7
	for i in m + 1:
		var u := i / float(m)
		pts.append(a.lerp(b, u) + nrm * sin(u * PI * 3.0 + t * 1.2) * 16.0 * sin(u * PI))
	for i in m:
		draw_line(pts[i], pts[i + 1], c, 15.0 - i * 1.1)
		draw_circle(pts[i + 1], 7.6 - i * 0.55, c)
	var d := (b - pts[m - 1]).normalized()
	draw_line(b - d * 4, b + d * 9, c, 15.0)
	# Seks fingre, med ett ledd for mye
	for i in 6:
		var w := (i - 2.5) / 2.5
		var p0 := b + d * 9 + d.orthogonal() * w * 7.0
		var f := d.rotated(-w * 0.42 + sin(t * 2.2 + i) * 0.05)
		var p1 := p0 + f * 14
		var p2 := p1 + f.rotated(w * 0.35) * 12
		var p3 := p2 + f.rotated(w * 0.9) * 9
		draw_polyline(PackedVector2Array([p0, p1, p2, p3]), c, 3.2)
