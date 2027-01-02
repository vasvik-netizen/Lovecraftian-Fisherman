class_name ControlsView
extends Control
## Styringen vist på en tegnet håndkontroll, eller som liste for tastatur. Bytter etter hva du bruker.

const SETS := [
	["I båten", [["styr", "Styr roret"], ["gear_up", "Mer fart"], ["gear_down", "Mindre fart, så bakk"], ["stop", "Stopp maskinen"], ["use", "Bruk, fisk, legg til"],
		["gear", "Redskapskasse"], ["galley", "Bysse"], ["lamp", "Lykt"], ["horn", "Tåkelur"], ["view", "Synsvinkel"], ["zoom", "Avstand"], ["power", "Krefter"]]],
	["Til fots", [["styr", "Gå"], ["run", "Løp"], ["use", "Bruk, snakk, løft"], ["reel", "Kast det du bærer"], ["lamp", "Lykt"], ["view", "Synsvinkel"], ["zoom", "Avstand"], ["galley", "Spis"], ["power", "Krefter"]]],
	["Fiske og redskap", [["reel", "Dra inn, hev, løft trålen"], ["use", "Sett kroken, kapp"], ["styr", "Styr dreggen"], ["stop", "Avbryt"], ["rotate", "Snu lasta"]]],
	["Bøker og menyer", [["journal", "Dagbok"], ["map", "Kart"], ["hold", "Last"], ["pause", "Pause"], ["tab_prev", "Forrige side"], ["tab_next", "Neste side"]]]]
const NOTES := ["Håndkontroll: Maskintelegrafen tar ett hakk for hvert trykk. Roret følger stikka.",
	"Til fots er det nok å trykke stikka inn én gang. Du løper til du stopper. Kasser, tønner og steiner kan dyttes, løftes og kastes.",
	"Fiske: Trykk når det napper. Hold inne for å dra, og slipp når snøret er for stramt.",
	"Styrekrysset eller stikka velger. I lasterommet løfter du med samme knapp som velger."]
static var side := 0

static func open(ui: UI) -> void:
	var w := ui._window("Styring", Vector2(1560, 980))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var r := HBoxContainer.new()
	r.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(r)
	for i in SETS.size():
		var b := Style.button(SETS[i][0], func():
			side = i
			ui._reopen(sh, open.bind(ui), false), 26)
		b.set_meta("tab", true)
		if i == side: b.add_theme_color_override("font_color", Style.RUST)
		r.add_child(b)
	sh.set_meta("tabs", func(k):
		side = posmod(side + k, SETS.size())
		ui._reopen(sh, open.bind(ui), false))
	var c := ControlsView.new()
	c.size_flags_vertical = SIZE_EXPAND_FILL
	v.add_child(c)
	var f := HBoxContainer.new()
	f.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(f)
	var first := Style.button("Innstillinger for håndkontroll", func(): settings(ui))
	f.add_child(first)
	f.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	sh.set_meta("first", first)
	ui.open(sh)

static func settings(ui: UI) -> void:
	var w := ui._window("Håndkontroll", Vector2(860, 620), "Koble til med kabel eller Bluetooth. Den virker med en gang, også midt i spillet.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var again := func():
		Settings.save()
		ui._reopen(sh, settings.bind(ui))
	var js := Input.get_connected_joypads()
	v.add_child(Style.label("Tilkoblet: " + (Input.get_joy_name(js[0]) if js.size() > 0 else "ingen"), 24, Style.SEA if js.size() > 0 else Style.DIM))
	v.add_child(Style.button("Knappene ser ut som: " + Pad.ICONS[int(Settings.v.pad_icons)], func():
		Settings.v.pad_icons = (int(Settings.v.pad_icons) + 1) % 4
		again.call()))
	v.add_child(Style.button("Rystelser: " + ("på" if Settings.v.rumble else "av"), func():
		Settings.v.rumble = not Settings.v.rumble
		Pad.rumble(0.6, 0.8, 0.3)
		again.call()))
	v.add_child(Style.button("Omvendt opp og ned: " + ("på" if Settings.v.invert_y else "av"), func():
		Settings.v.invert_y = not Settings.v.invert_y
		again.call()))
	var h := HBoxContainer.new()
	var l := Style.label("Fart på kameraet", 26)
	l.custom_minimum_size.x = 260
	h.add_child(l)
	var s := HSlider.new()
	s.min_value = 0.3
	s.max_value = 2.5
	s.step = 0.1
	s.value = Settings.v.pad_sens
	s.size_flags_horizontal = SIZE_EXPAND_FILL
	s.custom_minimum_size.y = 40
	s.value_changed.connect(func(x):
		Settings.v.pad_sens = x
		Settings.save())
	h.add_child(s)
	v.add_child(h)
	v.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	ui.open(sh)

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	Pad.changed.connect(queue_redraw)
	resized.connect(queue_redraw)

# Hvor knappene sitter på tegningen, og hvilken side teksten står på: [punkt, side, rad]
const AT := {"gear_down": [Vector2(-215, -196), -1, 0], "tab_prev": [Vector2(-215, -160), -1, 1], "power": [Vector2(-215, -160), -1, 1], "journal": [Vector2(-52, -78), -1, 2],
	"styr": [Vector2(-212, -62), -1, 3], "horn": [Vector2(-212, -62), -1, 4], "run": [Vector2(-212, -62), -1, 4], "map": [Vector2(-112, 14), -1, 5], "galley": [Vector2(-138, 40), -1, 6], "hold": [Vector2(-112, 66), -1, 7], "gear": [Vector2(-86, 40), -1, 8],
	"gear_up": [Vector2(215, -196), 1, 0], "tab_next": [Vector2(215, -160), 1, 1], "reel": [Vector2(215, -160), 1, 1], "pause": [Vector2(52, -78), 1, 2],
	"view": [Vector2(212, -106), 1, 3], "stop": [Vector2(256, -62), 1, 4], "lamp": [Vector2(168, -62), 1, 5], "rotate": [Vector2(168, -62), 1, 5], "use": [Vector2(212, -18), 1, 6], "zoom": [Vector2(112, 40), 1, 7]}

func _draw() -> void:
	var c := Vector2(size.x * 0.5, 330)
	if Pad.on: _pad(c)
	else: _list()
	var y := size.y - 18.0
	draw_string(Style.ital, Vector2(0, y), NOTES[side] if Pad.on else Pad.fill(["Musa ser deg rundt, og hjulet zoomer. Piltastene virker som {fwd}, {left}, {back} og {right}.", "Musa ser deg rundt. Hold {run} for å løpe.", "Venstre museknapp virker som {reel}. Trål: Hold farten i det grønne feltet. Sitter den fast, slår du bakk.", "Piltaster og Enter virker i alle menyer."][side]), HORIZONTAL_ALIGNMENT_CENTER, size.x, 24, Style.DIM)

func _list() -> void:
	var rows: Array = SETS[side][1]
	for i in rows.size():
		var p := Vector2(size.x * 0.5 - 480 + (i % 2) * 520, 60 + (i / 2) * 78)
		if rows[i][0] == "styr":
			var ks: Array = [["fwd", "left", "back", "right"], ["left", "right"]][int(side == 0 or side == 2)]
			for k in ks: p.x += Pad.glyph(self, p, k, 44) + 6
		else: p.x += Pad.glyph(self, p, rows[i][0], 44) + 6
		draw_string(Style.body, p + Vector2(12, 9), rows[i][1], HORIZONTAL_ALIGNMENT_LEFT, -1, 28, Style.BONE)

func _blob(c: Vector2, pts: Array, col: Color) -> void:
	var cv := Curve2D.new()
	var n := pts.size()
	for i in n:
		var t: Vector2 = (pts[(i + 1) % n] - pts[(i + n - 1) % n]) / 6.0
		cv.add_point(c + pts[i], -t, t)
	cv.add_point(c + pts[0], -(pts[1] - pts[n - 1]) / 6.0, Vector2.ZERO)
	var q := cv.tessellate(4, 3)
	q.remove_at(q.size() - 1)
	draw_colored_polygon(q, col)
	q.append(q[0])
	draw_polyline(q, Color("8a7f66"), 2.5, true)

func _pad(c: Vector2) -> void:
	for s in [-1.0, 1.0]:
		_blob(c, [Vector2(150 * s, -196), Vector2(215 * s, -214), Vector2(268 * s, -186), Vector2(262 * s, -166), Vector2(155 * s, -172)], Color("26221f"))
		_blob(c, [Vector2(130 * s, -168), Vector2(215 * s, -178), Vector2(284 * s, -148), Vector2(270 * s, -132), Vector2(135 * s, -146)], Color("37312b"))
	_blob(c, [Vector2(-130, -152), Vector2(0, -138), Vector2(130, -152), Vector2(250, -138), Vector2(312, -60), Vector2(352, 90), Vector2(338, 176), Vector2(284, 182), Vector2(208, 104), Vector2(110, 96),
		Vector2(0, 100), Vector2(-110, 96), Vector2(-208, 104), Vector2(-284, 182), Vector2(-338, 176), Vector2(-352, 90), Vector2(-312, -60), Vector2(-250, -138)], Color("2b2724"))
	for o in [Vector2(-212, -62), Vector2(112, 40)]:
		draw_circle(c + o, 48, Color("191614"))
		draw_circle(c + o, 34, Color("4a433a"))
		draw_arc(c + o, 26, 0, TAU, 28, Color("6d6352"), 2.0)
	for v in [Vector2(20, 56), Vector2(56, 20)]: draw_rect(Rect2(c + Vector2(-112, 40) - v * 0.9, v * 1.8), Color("4a433a"))
	for o in [Vector2(212, -106), Vector2(256, -62), Vector2(168, -62), Vector2(212, -18)]: draw_circle(c + o, 25, Color("191614"))
	for o in [Vector2(-52, -78), Vector2(52, -78)]: draw_circle(c + o, 12, Color("5a5145"))
	draw_string(Style.caps, c + Vector2(-120, -96), "Terna", HORIZONTAL_ALIGNMENT_CENTER, 240, 30, Color(Style.DIM, 0.6))
	var rows := {}
	for e in SETS[side][1]:
		var at: Array = AT[e[0]]
		var y: float = c.y - 214 + at[2] * 58
		var k := Vector2(at[1], at[2])
		while rows.has(k): k.y += 1
		rows[k] = true
		y = c.y - 214 + k.y * 58
		var p := Vector2(c.x + at[1] * 420, y)
		var gw := Pad.glyph_w(e[0], 38) if e[0] != "styr" else 0.0
		var q: Vector2 = c + at[0]
		draw_polyline(PackedVector2Array([q, Vector2(c.x + at[1] * 372, y), p - Vector2(at[1] * 8, 0)]), Color(Style.BONE, 0.55), 2.0, true)
		draw_circle(q, 6, Style.RUST)
		if at[1] > 0:
			if gw > 0: Pad.glyph(self, p, e[0], 38)
			draw_string(Style.body, Vector2(p.x + gw + 12, y + 9), e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 25, Style.BONE)
		else:
			if gw > 0: Pad.glyph(self, p - Vector2(gw, 0), e[0], 38)
			draw_string(Style.body, Vector2(p.x - gw - 12 - 400, y + 9), e[1] + ("" if e[0] != "styr" else " (venstre stikke)"), HORIZONTAL_ALIGNMENT_RIGHT, 400, 25, Style.BONE)
	if side < 2: draw_string(Style.ital, Vector2(c.x + 420, c.y - 214 + 9 * 58), "Høyre stikke: se deg rundt", HORIZONTAL_ALIGNMENT_LEFT, -1, 23, Style.DIM)
