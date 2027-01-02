class_name Paintshop
extends Control
## Maling, navn og pynt til båten. Båten selv står i bildet mens du velger, og valget vises med en gang.

const TABS := ["Maling", "Navn", "Pynt"]
const PARTS := {"skrog": "Skrog", "hus": "Styrhus", "list": "Rekke"}
const NAME_PRICE := 30
const NAME_MAX := 14
static var tab := "Maling"
static var _back := ""
var ui: UI
var turn := 0.0
var auto := true

static func decor(ui: UI) -> BoatDecor: return ui.main.decor
static func look() -> Dictionary: return Game.S.look
static func boat_name() -> String:
	var n: String = Game.S.look.get("navn", "")
	return n if n != "" else BoatDecor.NAME

static func open(ui: UI) -> void:
	var w := ui._window("Maling, navn og pynt", Vector2(800, 960), "Jørn blander fargene selv. Han vil ikke si hva han har i.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	sh.color = Color(0, 0, 0, 0)
	sh.get_child(0).position = Vector2(1880 - sh.get_child(0).size.x, 60 if sh.get_child(0).size.y < 970 else 15)
	var eye := Paintshop.new()
	eye.ui = ui
	sh.add_child(eye)
	sh.set_meta("tabs", func(k):
		tab = TABS[posmod(TABS.find(tab) + k, 3)]
		ui._reopen(sh, open.bind(ui), false))
	v.add_child(Style.label("Du har %d kr" % Game.S.money, 27, Style.RUST))
	var r := HBoxContainer.new()
	v.add_child(r)
	for t in TABS:
		var b := Style.button(t, func():
			tab = t
			ui._reopen(sh, open.bind(ui), false), 27)
		b.set_meta("tab", true)
		b.add_theme_font_override("font", Style.caps)
		if t == tab: b.add_theme_color_override("font_color", Style.RUST)
		r.add_child(b)
	var again := func(): ui._reopen(sh, open.bind(ui))
	match tab:
		"Maling": _colors(ui, sh, v, again)
		"Navn": _name(ui, sh, v, again)
		"Pynt": _things(ui, v, again)
	var gap := Control.new()
	v.add_child(gap)
	v.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	ui.open(sh)

static func _pay(kr: int) -> bool:
	if Game.S.money < kr:
		Game.message.emit("Du har ikke råd.")
		return false
	Game.S.money -= kr
	if kr > 0: Sfx.play("coin")
	return true

static func _hover(b: Button, f: Callable) -> void:
	b.focus_entered.connect(f)
	b.mouse_entered.connect(f)

# --- Farger ------------------------------------------------------------------------------
static func _colors(ui: UI, sh: Control, v: VBoxContainer, again: Callable) -> void:
	if not decor(ui).paintable():
		v.add_child(Style.para("Jørn er tom for maling.", 26, Style.DIM))
		return
	for part in PARTS:
		v.add_child(Style.label(PARTS[part], 30, Style.BONE, Style.caps))
		var info := Style.label("", 24, Style.DIM)
		var g := HFlowContainer.new()
		g.add_theme_constant_override("h_separation", 12)
		g.add_theme_constant_override("v_separation", 10)
		v.add_child(g)
		v.add_child(info)
		var now: String = look().get(part, "")
		for l in Data.list("looks"):
			if l.part != part: continue
			var own: bool = l.price == 0 or look().get("eid", []).has(part + l.id)
			var line := "%s%s" % [l.name, "    (nå)" if l.id == now else ("" if own else "    %d kr" % l.price)]
			if l.id == now: info.text = line
			var b := Style.button("", func():
				if not own:
					if not _pay(int(l.price)): return
					if not look().has("eid"): look()["eid"] = []
					look().eid.append(part + l.id)
				look()[part] = l.id
				Sfx.play("repair", -6.0)
				decor(ui).dress()
				again.call())
			b.custom_minimum_size = Vector2(76, 60)
			var c := Color(l.color)
			b.add_theme_stylebox_override("normal", Style.box(c, Style.BONE if l.id == now else Color("4a443c"), 4 if l.id == now else 2, 4))
			b.add_theme_stylebox_override("hover", Style.box(c.lightened(0.1), Style.BONE, 3, 4))
			b.add_theme_stylebox_override("pressed", Style.box(c.darkened(0.2), Style.BONE, 3, 4))
			b.add_theme_stylebox_override("focus", Style.box(Color(0, 0, 0, 0), Color.WHITE, 5, 4))
			_hover(b, func():
				info.text = line
				decor(ui).dress({part: l.id}))
			g.add_child(b)
			if part == "skrog" and l.id == now: sh.set_meta("first", b)

# --- Navn --------------------------------------------------------------------------------
static func _name(ui: UI, sh: Control, v: VBoxContainer, again: Callable) -> void:
	v.add_child(Style.para("Hun heter %s. Et nytt navn koster %d kr og litt til. Folk i havna sier Terna uansett." % [boat_name(), NAME_PRICE], 25, Style.DIM, Style.ital))
	var e := LineEdit.new()
	e.text = boat_name()
	e.max_length = NAME_MAX
	e.alignment = HORIZONTAL_ALIGNMENT_CENTER
	e.add_theme_font_override("font", Style.caps)
	e.add_theme_font_size_override("font_size", 46)
	e.add_theme_color_override("font_color", Style.BONE)
	e.add_theme_stylebox_override("normal", Style.box(Color("33241c"), Color("6d5a3a"), 2, 14))
	e.add_theme_stylebox_override("focus", Style.box(Color(0, 0, 0, 0), Style.BONE, 3, 14))
	v.add_child(e)
	var show := func(t: String): decor(ui).dress({"navn": t.strip_edges()})
	e.text_changed.connect(show)
	var g := GridContainer.new()
	g.columns = 8
	g.add_theme_constant_override("h_separation", 8)
	g.add_theme_constant_override("v_separation", 8)
	v.add_child(g)
	var first: Button = null
	for c: String in Array("ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ".split("")) + ["-", "Mellomrom", "Slett"]:
		var b := Style.button(c, func():
			if c == "Slett": e.text = e.text.left(-1)
			elif e.text.length() < NAME_MAX:
				var s: String = " " if c == "Mellomrom" else c
				# Stor bokstav først i hvert ord, små ellers.
				e.text += s if e.text == "" or e.text.ends_with(" ") or e.text.ends_with("-") else s.to_lower()
			e.caret_column = e.text.length()
			show.call(e.text), 28)
		if c == "Mellomrom" or c == "Slett": b.text = {"Mellomrom": "rom", "Slett": "slett"}[c]
		b.alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.custom_minimum_size = Vector2(82, 56)
		b.add_theme_font_size_override("font_size", 28 if c.length() == 1 else 20)
		g.add_child(b)
		if first == null: first = b
	var done := func():
		var n := e.text.strip_edges()
		if n == "" : n = BoatDecor.NAME
		if n == boat_name(): return
		if not _pay(NAME_PRICE): return
		look()["navn"] = "" if n == BoatDecor.NAME else n
		Sfx.play("repair", -6.0)
		Game.sanity(-2.0)
		Game.message.emit("Det er ulykke å bytte navn på en båt. Nå heter hun %s." % n)
		decor(ui).dress()
		again.call()
	e.text_submitted.connect(func(_t): done.call())
	v.add_child(Style.button("Mal navnet, %d kr" % NAME_PRICE, done))
	if Pad.on: sh.set_meta("first", first)

# --- Pynt --------------------------------------------------------------------------------
static func _things(ui: UI, v: VBoxContainer, again: Callable) -> void:
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	var on: Dictionary = look().get("pynt", {})
	for s in BoatDecor.SPOTS:
		var here := Data.list("items").filter(func(i): return i.kind == "pynt" and i.slot == s)
		list.add_child(Style.label(BoatDecor.SPOTS[s], 26, Style.BONE, Style.caps))
		for it in here:
			var own: bool = Game.count(it.id) > 0
			if not own and it.price <= 0:
				list.add_child(Style.label("Noe du ikke har funnet ennå", 22, Color(Style.DIM, 0.7), Style.ital))
				continue
			var up: bool = on.get(s, "") == it.id
			var b := Style.button("%s    %s\n%s" % [it.name, "tar du ned" if up else ("setter du opp" if own else "%d kr" % it.price), it.desc], func():
				if not own:
					if not _pay(int(it.price)): return
					Game.S.items[it.id] = 1
				if not look().has("pynt"): look()["pynt"] = {}
				if up: look().pynt.erase(s)
				else: look().pynt[s] = it.id
				Sfx.play("repair", -6.0)
				decor(ui).dress()
				again.call(), 23)
			b.icon = Style.icon(it.id)
			b.expand_icon = true
			b.add_theme_constant_override("icon_max_width", 68)
			b.custom_minimum_size.y = 80
			b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			if up: b.add_theme_color_override("font_color", Style.RUST)
			_hover(b, func(): decor(ui).dress({"pynt": {s: it.id}}))
			list.add_child(b)

# --- Kameraet -----------------------------------------------------------------------------
static var _ang := 0.9

func _ready() -> void:
	mouse_filter = MOUSE_FILTER_IGNORE
	if ui.main.rig.mode != "free": _back = ui.main.rig.mode
	ui.main.rig.mode = "free"
	ui.main.walker.visible = false
	ui.banner.visible = false
	ui.banner_sub.visible = false
	decor(ui).fill.visible = true
	tree_exiting.connect(func():
		# Et nytt vindu av samme slag har kanskje alt tatt over.
		if ui.stack.any(func(c): return c.get_children().any(func(x): return x is Paintshop)): return
		decor(ui).dress()
		decor(ui).fill.visible = false
		ui.banner.visible = true
		ui.banner_sub.visible = true
		ui.main.walker.visible = ui.main.walker.active
		if ui.main.rig.mode == "free": ui.main.rig.mode = _back)

func _process(d: float) -> void:
	var x := Pad.look().x
	if absf(x) > 0.05:
		_ang += x * d * 1.6
		auto = false
	elif auto: _ang += d * 0.10
	var b: Boat = ui.main.boat
	var rig: CameraRig = ui.main.rig
	var dir := Vector3(sin(_ang), 0, cos(_ang)).rotated(Vector3.UP, b.rotation.y + PI)
	var p := b.global_position + dir * 9.6 + Vector3(0, 3.6, 0)
	p.y = maxf(p.y, Terrain.height(p.x, p.z) + 2.0)
	rig.global_position = p
	rig.look_at(b.global_position + Vector3(0, 1.9, 0))
	rig.global_position += rig.global_basis.x * 2.5
	decor(ui).fill.position = Vector3(sin(_ang) * -6.0, 5.5, -cos(_ang) * 6.0)
	decor(ui).fill.light_energy = 0.9 * clampf(0.75 - ui.main.world.sky.light_level, 0.0, 1.0)
