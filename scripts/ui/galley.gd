class_name Galley
extends RefCounted
## Matlaging i byssa eller på en komfyr. Rettene står i data/mat.json, og spises fra kista.

const HVIT := ["torsk", "sei", "hyse", "lyr", "brosme", "lange", "hvitting", "lysing", "kolmule", "uer", "steinbit"]
const HOURS := 0.5
static var _sel := ""

static func open(ui: UI, place: String) -> void:
	if place == "byssa":
		var m: Node = ui.main
		if not m.world.gear.trawl.is_empty(): return ui.toast("Ikke mens trålen er ute.")
		if absf(m.boat.speed()) > 3.2: return ui.toast("Gryta står ikke støtt i denne farten.")
		if m.world.threats.danger > 0.35: return ui.toast("Ikke nå.")
	var sub: String = {"byssa": "Ett bluss, ei gryte og ei skje. Sjøen rører for deg.", "komfyren": "Noen har fyrt opp allerede."}.get(place, "Her er det ingen komfyr. Du kan lage mat om bord eller på en komfyr i hus.")
	var w := ui._window("Bysse" if place == "byssa" else ("Komfyr" if place != "" else "Niste"), Vector2(1480, 940), sub)
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	h.add_theme_constant_override("separation", 30)
	v.add_child(h)
	var list := VBoxContainer.new()
	var sc := Style.scroll(list)
	sc.custom_minimum_size.x = 640
	sc.size_flags_horizontal = Control.SIZE_FILL
	h.add_child(sc)
	var card := VBoxContainer.new()
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(card)
	var again := func(): ui._reopen(sh, open.bind(ui, place))
	var ready := Data.list("dishes").filter(func(d): return Game.count(d.id) > 0)
	if not ready.is_empty(): list.add_child(Style.label("Ferdig mat", 26, Style.RUST, Style.caps))
	for d in ready:
		var b := _row("%s ×%d" % [d.name, Game.count(d.id)], "Spis nå", d.id, true, func():
			Game.take(d.id, 1)
			Game.eat(d.id)
			Game.changed.emit()
			again.call())
		_hook(b, func(): _show(card, d, true))
		list.add_child(b)
	if place != "":
		list.add_child(Style.label("Oppskrifter", 26, Style.RUST, Style.caps))
		for d in Data.list("dishes"):
			if not known(d):
				var u := _row("Ukjent rett", hint(d), "", false, func(): pass)
				_hook(u, func(): _show(card, d, false))
				list.add_child(u)
				continue
			var miss := missing(d)
			var b2 := _row(d.name, "Lag %d porsjon%s" % [int(d.portions), "er" if d.portions > 1 else ""] if miss == "" else "Mangler " + miss, d.id, miss == "", func():
				if missing(d) != "":
					Sfx.play("bump", -14.0, 1.4)
					return
				cook(ui, d)
				again.call())
			_hook(b2, func(): _show(card, d, true))
			list.add_child(b2)
	elif ready.is_empty(): list.add_child(Style.para("Du har ikke noe ferdig mat.", 26, Style.DIM))
	var r := HBoxContainer.new()
	v.add_child(r)
	r.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	Sfx.play("ui_open")
	ui.open(sh)

static func _hook(b: Button, f: Callable) -> void:
	b.focus_entered.connect(f)
	b.mouse_entered.connect(f)

static func _row(a: String, b: String, icon: String, ok: bool, act: Callable) -> Button:
	var x := Style.button("%s\n%s" % [a, b], act, 25)
	x.icon = Style.icon(icon) if icon != "" else null
	x.expand_icon = true
	x.add_theme_constant_override("icon_max_width", 64)
	x.custom_minimum_size.y = 78
	x.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if not ok:
		x.add_theme_color_override("font_color", Color(Style.DIM, 0.75))
		x.add_theme_color_override("icon_normal_color", Color(0.55, 0.52, 0.5))
	return x

static func _show(card: VBoxContainer, d: Dictionary, full: bool) -> void:
	for c in card.get_children(): c.queue_free()
	var pic := TextureRect.new()
	pic.texture = Style.icon(d.id)
	pic.custom_minimum_size = Vector2(0, 280)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	if not full: pic.modulate = Color(0, 0, 0, 0.7)
	card.add_child(pic)
	card.add_child(Style.label(d.name if full else "Ukjent rett", 42, Style.BONE, Style.caps))
	if not full:
		card.add_child(Style.para(hint(d) + ". Før fisken i fangstboka, så kommer resten av seg selv.", 25, Style.DIM, Style.ital))
		return
	card.add_child(Style.para(d.desc, 25, Color("cfc8b2"), Style.ital))
	card.add_child(Style.para("%s i %d timer." % [d.effect, int(d.hours)], 27, Style.SEA if not d.get("odd", false) else Color("9fce9a")))
	var s := float(d.sanity)
	card.add_child(Style.para("%s forstand med en gang. Ett måltid virker om gangen." % ("+%d" % s if s >= 0 else "−%d" % -s), 23, Style.DIM))
	for n in d.needs:
		var h := HBoxContainer.new()
		var t := TextureRect.new()
		var got: Array = pick(n) if n.has("fish") else []
		var ok: bool = got.size() >= int(n.n) if n.has("fish") else Game.count(n.item) >= int(n.n)
		t.texture = Style.icon(got[0].id if not got.is_empty() else (n.item if n.has("item") else group(n.fish)[0]))
		t.custom_minimum_size = Vector2(84, 46)
		t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		h.add_child(t)
		var have: int = Game.count(n.item) if n.has("item") else fishes(n).size()
		var line := "%s  %d/%d" % [Data.thing_name(n.item) if n.has("item") else n.label, have, int(n.n)]
		if not got.is_empty(): line += "   (bruker %s)" % ", ".join(got.map(func(c): return "%s, %s" % [Data.thing_name(c.id).to_lower(), FishBook.weight(c.kg)]))
		var l := Style.para(line, 24, Style.BONE if ok else Style.RUST)
		l.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(l)
		card.add_child(h)

static func group(g: Variant) -> Array:
	if g is Array: return g
	if g == "hvit": return HVIT
	return Data.list("fish").filter(func(f): return f.get("aberration_of") != null).map(func(f): return f.id)

## Oppskriften er kjent når du har fått fisken en gang.
static func known(d: Dictionary) -> bool:
	return d.needs.all(func(n): return not n.has("fish") or group(n.fish).any(func(f): return Game.S.caught.has(f)))

static func hint(d: Dictionary) -> String:
	for n in d.needs:
		if n.has("fish"): return "Trenger noe du ikke har fått ennå" if d.get("odd", false) else "Trenger " + n.label.to_lower()
	return ""

## Brukbar fisk om bord. Fisk som et oppdrag venter på, brukes sist, ellers den billigste først.
static func fishes(n: Dictionary) -> Array:
	var ok := group(n.fish)
	var want := {}
	for q in Game.active_quests():
		for f in Game.stage(q).get("fish", {}): want[f] = true
	var out: Array = Game.S.cargo.filter(func(c): return ok.has(c.id) and Game.freshness(c) >= 0.4)
	out.sort_custom(func(a, b):
		if want.has(a.id) != want.has(b.id): return want.has(b.id)
		return Game.fish_price(a) < Game.fish_price(b))
	return out

static func pick(n: Dictionary) -> Array:
	return fishes(n).slice(0, int(n.n))

static func missing(d: Dictionary) -> String:
	var out := []
	for n in d.needs:
		if n.has("fish"):
			if fishes(n).size() < int(n.n): out.append(n.label.to_lower())
		elif Game.count(n.item) < int(n.n): out.append(Data.thing_name(n.item).to_lower())
	return ", ".join(out)

static func cook(ui: UI, d: Dictionary) -> void:
	for n in d.needs:
		if n.has("fish"):
			for c in pick(n):
				for i in range(Game.S.cargo.size() - 1, -1, -1):
					if is_same(Game.S.cargo[i], c): Game.S.cargo.remove_at(i)
		else: Game.take(n.item, int(n.n))
	Game.pass_time(HOURS)
	Game.give(d.id, int(d.portions))
	Game.S.cooked[d.id] = int(Game.S.cooked.get(d.id, 0)) + 1
	Sfx.play("splash", -12.0, 1.6)
	Sfx.play("clank", -10.0, 1.5)
	if d.get("odd", false): Sfx.one_of("whisper", 4)
	Game.changed.emit()
	Game.update_quests()
