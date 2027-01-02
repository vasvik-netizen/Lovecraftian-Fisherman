class_name FishBook
extends Control
## Signes fangstbok: ett oppslag per havområde, ei side per art med tegning, mål og rekorder, og merker som gir pynt til båten.

const PAPER := Color("cdbd97")
const INK := Color("2b2320")
const RED := Color("8c2f22")
const SIZE := Vector2(1436, 850)
const CHAP := [["Fjæra", "fjaere"], ["Kysten", "kyst"], ["Sokkelen", "sokkel"], ["Djupet", "djup"], ["Feil", "a"], ["Flere feil", "b"], ["Merker", ""]]
const ZONES := {"fjaere": "fjæra, 0 til 8 m", "kyst": "kysten, 8 til 25 m", "sokkel": "sokkelen, 25 til 60 m", "djup": "djupet, 60 til 120 m", "avgrunn": "Marbakken, under 120 m", "myr": "tareskogen ved myra"}
## Merker: [id, tekst, slags, antall, pynt]
const GOALS := [["arter10", "10 arter ført i boka", "art", 10, "pynt_gevir"], ["arter25", "25 arter ført i boka", "art", 25, "pynt_haikjeft"], ["arter40", "40 arter ført i boka", "art", 40, "pynt_verhane"],
	["arteralle", "Alle artene i havet", "art", -1, "pynt_gullsild"], ["feil5", "5 som ikke er arter", "feil", 5, "pynt_glass"], ["stor5", "5 arter med kjempemerke", "stor", 5, "pynt_hvalkjeve"]]
static var chap := 0
static var sel := ""
static var _last := ""

# --- Regler ---------------------------------------------------------------------------
static func wrong(f: Dictionary) -> bool: return f.get("aberration_of") != null

## 0 = vanlig, 1 = stor, 2 = kjempe, ut fra den tyngste du har fått.
static func medal(f: Dictionary) -> int:
	var c: Dictionary = Game.S.caught.get(f.id, {})
	if c.is_empty(): return 0
	var t: float = (float(c.best) - f.kg[0]) / maxf(0.001, f.kg[1] - f.kg[0])
	return 2 if t >= 0.8 else (1 if t >= 0.5 else 0)

static func progress(kind: String) -> int:
	var n := 0
	for f in Data.list("fish"):
		if not Game.S.caught.has(f.id): continue
		match kind:
			"art": n += int(not wrong(f))
			"feil": n += int(wrong(f))
			"stor": n += int(medal(f) == 2)
	return n

static func goal(g: Array) -> int:
	return g[3] if g[3] > 0 else Data.list("fish").filter(func(f): return not wrong(f)).size()

static func reward() -> void:
	if not Game.playing: return
	for g in GOALS:
		if Game.S.book.has(g[0]) or progress(g[2]) < goal(g): continue
		Game.S.book.append(g[0])
		Game.message.emit("Merke i fangstboka: " + g[1])
		Game.give(g[4], 1)

## Lengde i cm ut fra vekta. Kroppsformen bestemmer hvor lang en kilo er.
static func length(f: Dictionary, kg: float) -> float:
	match f.id:   # disse er alltid nøyaktige
		"gradsei": return 100.0
		"favnlange": return 188.3
		"varselkonge": return 1100.0
	var k: float = {"torsk": 0.01, "sild": 0.01, "aal": 0.002, "flyndre": 0.012, "rokke": 0.0065, "hai": 0.006, "krabbe": 0.2, "blekksprut": 0.03, "dyphav": 0.015}.get(f.shape, 0.01)
	return pow(kg * 1000.0 / k, 1.0 / 3.0)

static func members(i: int) -> Array:
	var z: String = CHAP[i][1]
	var odd := Data.list("fish").filter(wrong)
	if z == "a": return odd.slice(0, 16)
	if z == "b": return odd.slice(16)
	return Data.list("fish").filter(func(f): return not wrong(f) and (f.zone[0] == z or (z == "djup" and f.zone[0] == "avgrunn")))

# --- Sidene ----------------------------------------------------------------------------
static func build(ui: UI, sh: Control, v: VBoxContainer) -> void:
	var b := FishBook.new()
	b.custom_minimum_size = SIZE
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(b)
	var again := func(): ui._reopen(sh, ui.journal.bind("Fisk"), false)
	if sel != "":
		b._detail(sh, again)
		sh.set_meta("back", func():
			sel = ""
			again.call())
		sh.set_meta("flip", func(k): b._turn(k, again))
	else:
		b._index(sh, again)
		sh.set_meta("flip", func(k):
			chap = posmod(chap + k, CHAP.size())
			again.call())

func _put(c: Control, p: Vector2, s := Vector2.ZERO) -> Control:
	c.position = p
	if s != Vector2.ZERO:
		c.custom_minimum_size = s
		c.size = s
	add_child(c)
	return c

func _text(t: String, p: Vector2, w: float, size := 26, font: Font = null, col := INK, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Style.para(t, size, col, font)
	l.add_theme_font_size_override("font_size", size)     # boka har fast oppsett
	l.horizontal_alignment = align
	_put(l, p, Vector2(w, 0))
	return l

static func art(id: String) -> Texture2D:
	var p := "res://assets/bok/%s.webp" % id
	return load(p) if ResourceLoader.exists(p) else Style.icon(id)

func _pic(id: String, r: Rect2, got: bool) -> void:
	var t := TextureRect.new()
	t.texture = art(id)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = MOUSE_FILTER_IGNORE
	if not got: t.modulate = Color(0.12, 0.09, 0.08, 0.28)
	_put(t, r.position, r.size)

func _paper_button(t: String, act: Callable, size := 24) -> Button:
	var b := Style.button(t, act, size)
	b.add_theme_font_size_override("font_size", size)
	var none := StyleBoxEmpty.new()
	none.set_content_margin_all(6)
	b.add_theme_stylebox_override("normal", none)
	b.add_theme_stylebox_override("pressed", none)
	b.add_theme_stylebox_override("hover", Style.box(Color(0.35, 0.12, 0.1, 0.12), Color(INK, 0.35), 1, 6))
	b.add_theme_stylebox_override("focus", Style.box(Color(0.35, 0.12, 0.1, 0.12), RED, 3, 6))
	for k in ["font_color", "font_hover_color", "font_focus_color", "font_pressed_color"]: b.add_theme_color_override(k, INK)
	return b

func _index(sh: Control, again: Callable) -> void:
	var x := 40.0
	for i in CHAP.size():
		var b := _paper_button(CHAP[i][0], func():
			chap = i
			again.call(), 25)
		b.set_meta("tab", true)
		b.add_theme_font_override("font", Style.caps)
		if i == chap: for k in ["font_color", "font_hover_color", "font_focus_color"]: b.add_theme_color_override(k, RED)
		_put(b, Vector2(x if CHAP[i][1] != "" else 752.0, 12))
		x += Style.caps.get_string_size(CHAP[i][0], HORIZONTAL_ALIGNMENT_LEFT, -1, 25).x + 22
	_text("%d av %d arter" % [progress("art"), goal(GOALS[3])], Vector2(1080, 16), 310, 34, Style.hand, INK, HORIZONTAL_ALIGNMENT_RIGHT)
	if CHAP[chap][1] == "": return _goals(sh)
	var ms := members(chap)
	var cw := 165.0
	var ch := 186.0
	for i in ms.size():
		var f: Dictionary = ms[i]
		var got: bool = Game.S.caught.has(f.id)
		var side := 0 if i % 8 < 4 else 1
		var p := Vector2(34 + side * 712 + (i % 4) * cw, 74 + (i / 8) * ch)
		var b := _paper_button("", func():
			sel = f.id
			_last = sel
			again.call())
		if f.id == _last: sh.set_meta("first", b)
		_put(b, p, Vector2(cw - 6, ch - 6))
		_pic(f.id, Rect2(p + Vector2(8, 10), Vector2(cw - 22, 96)), got)
		_text(f.name if got else "?", p + Vector2(2, 108), cw - 10, 20 if f.name.length() < 16 else 17, null, INK, HORIZONTAL_ALIGNMENT_CENTER)
		if got: _text("%s, %d stk" % [weight(Game.S.caught[f.id].best), int(Game.S.caught[f.id].n)], p + Vector2(2, 134), cw - 10, 26, Style.hand, Color(INK, 0.8), HORIZONTAL_ALIGNMENT_CENTER)
		var m := medal(f)
		if m > 0: _stamps.append([p + Vector2(cw - 28, 22), m])
	if wrong(ms[0]): _text("Signe har strøket over kapittelnavnet. Under står det: «Disse hører ikke til her.»", Vector2(40, 806), 640, 28, Style.hand, RED)

func _goals(sh: Control) -> void:
	_text("Merker", Vector2(60, 90), 600, 46, Style.head)
	_text("Bestefar ga Signe en ting til båten for hvert merke. Noen må ha fortsatt med det.", Vector2(60, 156), 600, 32, Style.hand)
	for i in GOALS.size():
		var g: Array = GOALS[i]
		var done: bool = Game.S.book.has(g[0])
		var p := Vector2(60 if i < 3 else 770, 250 + (i % 3) * 180)
		_pic(g[4], Rect2(p, Vector2(140, 140)), done)
		_text(g[1], p + Vector2(160, 8), 440, 28)
		_text("%d av %d" % [mini(progress(g[2]), goal(g)), goal(g)], p + Vector2(160, 46), 440, 32, Style.hand, RED if done else INK)
		_text(Data.thing_name(g[4]) if done else "Gir noe til båten", p + Vector2(160, 86), 440, 23, Style.ital, Color(INK, 0.8))
	var big := []
	for f in Data.list("fish"):
		if Game.S.caught.has(f.id): big.append([float(Game.S.caught[f.id].best), f.name])
	big.sort_custom(func(a, b): return a[0] > b[0])
	if big.size() > 0: _text("Tyngste noen gang: %s, %s" % [big[0][1].to_lower(), weight(big[0][0])], Vector2(770, 90), 600, 36, Style.hand)
	var tot := 0
	for id in Game.S.caught: tot += int(Game.S.caught[id].n)
	_text("Fisk ført i alt: %d" % tot, Vector2(770, 140), 600, 36, Style.hand)

static func weight(kg: float) -> String:
	return "%d g" % roundi(kg * 1000.0) if kg < 1.0 else ("%.1f kg" % kg).replace(".", ",")

func _turn(k: int, again: Callable) -> void:
	var all := []
	for i in CHAP.size() - 1: all.append_array(members(i))
	var i := 0
	while all[i].id != sel: i += 1
	sel = all[posmod(i + k, all.size())].id
	_last = sel
	for j in CHAP.size() - 1:
		if members(j).any(func(f): return f.id == sel): chap = j
	again.call()

func _detail(sh: Control, again: Callable) -> void:
	var f := Data.one("fish", sel)
	var got: bool = Game.S.caught.has(sel)
	var c: Dictionary = Game.S.caught.get(sel, {})
	var ab := wrong(f)
	_pic(sel, Rect2(60, 120, 600, 330), got)
	_text(f.name if got else "Ikke ført ennå", Vector2(60, 470), 600, 54, Style.head, INK, HORIZONTAL_ALIGNMENT_CENTER)
	if got: _text(f.latin, Vector2(60, 536), 600, 26, Style.ital, Color(INK, 0.8), HORIZONTAL_ALIGNMENT_CENTER)
	if got: _text(f.desc, Vector2(90, 588), 540, 27, null, INK, HORIZONTAL_ALIGNMENT_CENTER)
	elif ab: _text("Noe med denne formen er sett ved " + ZONES[_base(f).zone[0]].get_slice(",", 0) + "." if Game.S.caught.has(f.aberration_of) else "Sida er tom. Du får følelsen av at den ikke alltid har vært det.", Vector2(90, 560), 540, 34, Style.hand, RED, HORIZONTAL_ALIGNMENT_CENTER)
	else: _text("Se etter den " + ("om natta" if f.time == "natt" else ("om dagen" if f.time == "dag" else "når som helst")) + ".", Vector2(90, 560), 540, 34, Style.hand, INK, HORIZONTAL_ALIGNMENT_CENTER)
	var y := 96.0
	var rx := 776.0
	if got or not ab:
		_text("Hvor", Vector2(rx, y), 120, 24, Style.ital, Color(INK, 0.75))
		_text(_cap("; ".join(_base(f).zone.map(func(z): return ZONES[z]))), Vector2(rx + 130, y), 470, 24)
		y += 34 + 30 * ((_base(f).zone.size() + 1) / 2)
		_text("Når", Vector2(rx, y), 120, 24, Style.ital, Color(INK, 0.75))
		_text({"alle": "Hele døgnet", "natt": "Bare om natta", "dag": "Bare om dagen"}[f.time], Vector2(rx + 130, y), 470, 24)
		y += 42
		_text("Styrke", Vector2(rx, y), 120, 24, Style.ital, Color(INK, 0.75))
		_ticks = [Vector2(rx + 134, y + 18), int(f.strength), float(f.strength) > Game.up("rod") + 2.0]
		if _ticks[2]: _text("for sterk for snøret ditt", Vector2(rx + 420, y - 4), 240, 28, Style.hand, RED)
		y += 56
	if got:
		var ta := Data.taste(f)
		_text("Tar", Vector2(rx, y - 14), 120, 24, Style.ital, Color(INK, 0.75))
		_text("%s, %s. Helst i %s." % [_cap(", ".join(ta.agn.map(func(b): return Data.bait(b).name.to_lower()))), {"topp": "nær overflata", "midt": "midt i sjøen", "bunn": "ved bunnen"}[ta.dyp], " og ".join(ta.vaer.map(func(w): return {"klart": "klarvær", "skyet": "skyet vær"}.get(w, w)))], Vector2(rx + 130, y - 14), 480, 24)
		y += 70
		_rule.append(y)
		y += 14
		_text("Rekorden", Vector2(rx, y), 400, 32, Style.caps, RED)
		y += 40
		_text("%s, %d cm" % [weight(c.best), roundi(length(f, c.best))], Vector2(rx, y), 600, 52, Style.hand)
		y += 54
		var when := ""
		if c.has("best_day"): when = "Dag %d %s" % [int(c.best_day), c.get("best_at", "")]
		if when != "": _text(when, Vector2(rx, y), 600, 30, Style.hand, Color(INK, 0.8))
		y += 40
		var m := medal(f)
		if m > 0:
			_stamps.append([Vector2(rx + 520, y - 74), m, 2.1])
			_text(["", "Stor", "Kjempe"][m], Vector2(rx + 440, y - 26), 160, 26, Style.caps, RED, HORIZONTAL_ALIGNMENT_CENTER)
		_bar = [Rect2(rx, y + 8, 590, 12), clampf((float(c.best) - f.kg[0]) / maxf(0.001, f.kg[1] - f.kg[0]), 0, 1), clampf((float(c.get("min", c.best)) - f.kg[0]) / maxf(0.001, f.kg[1] - f.kg[0]), 0, 1)]
		_text(weight(f.kg[0]), Vector2(rx, y + 22), 200, 19, null, Color(INK, 0.75))
		_text(weight(f.kg[1]), Vector2(rx + 390, y + 22), 200, 19, null, Color(INK, 0.75), HORIZONTAL_ALIGNMENT_RIGHT)
		y += 62
		var info := ["Fått %d stk" % int(c.n)]
		if c.has("min") and c.n > 1: info.append("minste %s" % weight(c.min))
		if c.has("day"): info.append("første gang dag %d %s" % [int(c.day), c.get("at", "")])
		_text(_cap(", ".join(info)) + ".", Vector2(rx, y), 600, 24)
		y += 66
		_text("Pris omtrent %d til %d kr fersk." % [roundi(f.price * 0.8), roundi(f.price * 1.6)], Vector2(rx, y), 600, 24)
		y += 36
		var dishes := Data.list("dishes").filter(func(d): return d.needs.any(func(n): return n.has("fish") and not (n.fish is String and n.fish == "feil") and Galley.group(n.fish).has(sel)))
		if not dishes.is_empty(): _text("I gryta: " + ", ".join(dishes.map(func(d): return d.name.to_lower())) + ".", Vector2(rx, y), 600, 24)
		y += 62
		if ab: _text("Ligner på %s. Det er alt." % _base(f).name.to_lower(), Vector2(rx, y - 26), 600, 34, Style.hand, RED)
	var back := _paper_button("Til oversikten", func():
		sel = ""
		again.call(), 26)
	_put(back, Vector2(60, 786))
	_put(_paper_button("Forrige", _turn.bind(-1, again), 26), Vector2(1100, 786))
	_put(_paper_button("Neste", _turn.bind(1, again), 26), Vector2(1270, 786))
	sh.set_meta("first", back)

static func _cap(s: String) -> String: return s.left(1).to_upper() + s.substr(1)
static func _base(f: Dictionary) -> Dictionary: return Data.one("fish", f.aberration_of) if wrong(f) else f

# --- Papiret -----------------------------------------------------------------------------
var _stamps := []      # [punkt, merke, størrelse]
var _rule := []
var _ticks := []
var _bar := []

func _ready() -> void:
	var over := Control.new()
	over.set_anchors_preset(PRESET_FULL_RECT)
	over.mouse_filter = MOUSE_FILTER_IGNORE
	over.draw.connect(_ink.bind(over))
	add_child(over)

func _draw() -> void:
	draw_rect(Rect2(-6, 4, SIZE.x + 12, SIZE.y + 2), Color("2a1a16"))
	for i in 4: draw_rect(Rect2(6 - i, 0, SIZE.x - 12 + i * 2, SIZE.y - i * 2), PAPER.darkened(0.30 - i * 0.07))
	draw_rect(Rect2(8, 0, SIZE.x - 16, SIZE.y - 8), PAPER)
	var tex := Models.malt
	draw_texture_rect_region(tex, Rect2(8, 0, SIZE.x - 16, SIZE.y - 8), Rect2(0, 0, 330, 200), Color(0.36, 0.24, 0.13, 0.05))
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(sel) + chap * 77
	for i in 26:
		var p := Vector2(rng.randf_range(20, SIZE.x - 20), rng.randf_range(10, SIZE.y - 20))
		draw_circle(p, rng.randf_range(1, 5), Color(0.35, 0.22, 0.1, rng.randf_range(0.05, 0.16)))
	draw_arc(Vector2(rng.randf_range(120, 600), rng.randf_range(500, 760)), 58, 0.4, 5.6, 40, Color(0.33, 0.2, 0.09, 0.13), 6.0, true)
	# Ryggen i midten
	var m := SIZE.x * 0.5
	for i in 30:
		var a := 0.40 * pow(1.0 - i / 30.0, 2.2)
		draw_rect(Rect2(m - i * 2 - 2, 0, 2, SIZE.y - 8), Color(0.12, 0.07, 0.04, a))
		draw_rect(Rect2(m + i * 2, 0, 2, SIZE.y - 8), Color(0.12, 0.07, 0.04, a * 0.8))
	draw_rect(Rect2(22, 60, m - 60, 1.5), Color(INK, 0.35))
	draw_rect(Rect2(m + 38, 60, m - 60, 1.5), Color(INK, 0.35))

func _ink(o: Control) -> void:
	for y in _rule: o.draw_line(Vector2(776, y), Vector2(1370, y), Color(INK, 0.4), 1.5)
	for s in _stamps: _stamp(o, s[0], s[1], s[2] if s.size() > 2 else 1.0)
	if not _ticks.is_empty():
		for i in 10:
			var p: Vector2 = _ticks[0] + Vector2(i * 27, 0)
			if i < _ticks[1]: _hook(o, p, RED if _ticks[2] else INK)
			else: o.draw_circle(p + Vector2(6, 0), 2.0, Color(INK, 0.35))
	if not _bar.is_empty():
		var r: Rect2 = _bar[0]
		o.draw_line(r.position + Vector2(0, 6), r.position + Vector2(r.size.x, 6), INK, 2.0)
		for i in 11: o.draw_line(r.position + Vector2(r.size.x * i / 10.0, 0 if i % 5 else -4), r.position + Vector2(r.size.x * i / 10.0, 12), INK, 1.5)
		o.draw_line(r.position + Vector2(r.size.x * _bar[2], 6), r.position + Vector2(r.size.x * _bar[1], 6), RED, 5.0)
		var q := r.position + Vector2(r.size.x * _bar[1], 2)
		o.draw_colored_polygon(PackedVector2Array([q, q + Vector2(-9, -15), q + Vector2(9, -15)]), RED)

func _hook(o: Control, p: Vector2, c: Color) -> void:
	o.draw_line(p + Vector2(12, -13), p + Vector2(12, 4), c, 2.2, true)
	o.draw_arc(p + Vector2(6, 4), 6.0, 0, PI, 10, c, 2.4, true)
	o.draw_line(p + Vector2(0, 4), p + Vector2(0, -3), c, 2.2, true)
	o.draw_line(p + Vector2(0, -3), p + Vector2(4, 1), c, 1.8, true)
	o.draw_circle(p + Vector2(12, -14), 2.2, c)

## Lakksegl: ett for stor, to ringer og stjerne for kjempe.
func _stamp(o: Control, p: Vector2, m: int, k := 1.0) -> void:
	var pts := PackedVector2Array()
	for i in 18: pts.append(p + Vector2.from_angle(i * TAU / 18.0) * k * (15.0 + 2.2 * sin(i * 2.7 + p.x)))
	o.draw_colored_polygon(pts, RED if m == 2 else Color("8a5a2a"))
	o.draw_arc(p, 11.0 * k, 0, TAU, 24, Color(1, 0.85, 0.7, 0.35), 1.6 * k, true)
	if m == 2:
		var st := PackedVector2Array()
		for i in 10: st.append(p + Vector2.from_angle(-PI / 2 + i * TAU / 10.0) * k * (8.0 if i % 2 == 0 else 3.6))
		o.draw_colored_polygon(st, Color("e8c9a0"))
