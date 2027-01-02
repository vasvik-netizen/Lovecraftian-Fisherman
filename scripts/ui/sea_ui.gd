class_name SeaUI
extends RefCounted
## Vinduer for arbeidet på sjøen: redskap, egn og det som kommer opp.

var ui: UI

func gear() -> Gear: return ui.main.world.gear

# --- Redskapskassa -----------------------------------------------------------------------
func menu() -> void:
	var g := gear()
	var w := ui._window("Redskap", Vector2(860, 640))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var pb := g.pot_block()
	var out := g.own_pots()
	_row(v, "Sett ei teine    (%d om bord, %d ute)" % [Game.count("teine"), out], pb, func():
		ui.close(sh)
		bait())
	var tb := g.trawl_block()
	if Game.S.trawl_torn and Game.count("seilduk") > 0:
		_row(v, "Bøt trålen med én seilduk", "", func():
			Game.take("seilduk", 1)
			Game.S.trawl_torn = false
			Sfx.play("repair")
			ui._reopen(sh, menu))
	else:
		_row(v, "Slipp trålen", tb, func():
			ui.close(sh)
			g.shoot())
	var s := g.site_near(g.boat.position)
	_row(v, "Kast dreggen", "Ingen vrak under båten. Se etter ringer og rusk på vannet." if s.is_empty() else dredge_block(s), func():
		ui.close(sh)
		ui.main.start_salvage(s))
	v.add_child(ui_gap())
	v.add_child(Style.button("Legg bort", func(): ui.close(sh)))
	Sfx.play("ui_open")
	ui.open(sh)

func ui_gap() -> Control:
	var c := Control.new()
	c.size_flags_vertical = Control.SIZE_EXPAND_FILL
	return c

func _row(v: VBoxContainer, t: String, block: String, act: Callable) -> void:
	var b := Style.button(t + ("\n" + block if block != "" else ""), act, 27)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	b.disabled = block != ""
	v.add_child(b)

func dredge_block(s: Dictionary) -> String:
	if s.depth > Game.up("dredge"): return "Det ligger på %.0f m. Dreggen når %.0f m." % [s.depth, Game.up("dredge")]
	return ""

func bait() -> void:
	var w := ui._window("Egn teina", Vector2(860, 760), "Krabbe er ikke kresen. Det er mer et spørsmål om hva annet som kjenner lukta.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	var go := func(id: String):
		ui.close(sh)
		gear().set_pot(id)
	var seen := {}
	var fish: Array = Game.S.cargo.filter(func(c): return Game.is_fish(c.id))
	fish.sort_custom(func(a, b): return Game.fish_price(a) < Game.fish_price(b))
	for c in fish:
		if seen.has(c.id): continue
		seen[c.id] = true
		var odd: bool = Data.one("fish", c.id).get("aberration_of") != null
		list.add_child(Style.button("%s ×%d    verdt %d kr%s" % [Data.thing_name(c.id), Game.count(c.id), Game.fish_price(c), "    tiltrekker seg mer av samme slag" if odd else ""], go.bind(c.id), 25))
	list.add_child(Style.button("Uten egn    færre krabber, og de bruker lengre tid", go.bind(""), 25))
	v.add_child(Style.button("La være", func(): ui.close(sh)))
	ui.open(sh)

# --- Fangsten på dekk ----------------------------------------------------------------------
## Viser det som kom opp. Det som ikke tas med, går på sjøen igjen.
func haul(ttl: String, sub: String, bag: Array, done := Callable(), extra := []) -> void:
	for c in bag:
		if not Game.is_fish(c.id) or c.has("seen"): continue
		c["seen"] = true
		c["ny"] = Game.caught(c)
		if Data.one("fish", c.id).get("aberration_of") != null: Game.sanity(-2.0)
	var any_odd: bool = bag.any(func(c): return Data.thing(c.id).get("aberration_of") != null)
	Sfx.play("catch_wrong" if any_odd else "catch")
	_haul_page(ttl, sub, bag, done, extra)

func _haul_page(ttl: String, sub: String, bag: Array, done: Callable, extra: Array) -> void:
	var w := ui._window(ttl, Vector2(880, 940), sub)
	var sh: Control = w[0]
	sh.set_meta("locked", true)
	# Til høyre, så du ser det som henger i daviten.
	sh.get_child(0).position = Vector2(1890 - sh.get_child(0).size.x, 60 if sh.get_child(0).size.y < 970 else 15)
	sh.color = Color(0, 0.01, 0.015, 0.2)
	var v: VBoxContainer = w[1]
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var hv := HoldView.new()
	h.add_child(hv)
	var list := VBoxContainer.new()
	h.add_child(Style.scroll(list))
	var again := func(): ui._reopen(sh, _haul_page.bind(ttl, sub, bag, done, extra))
	for c in bag:
		var sz: Array = Data.thing(c.id).size
		var t := "%s%s" % [Data.thing_name(c.id), "    ny art" if c.get("ny", false) else ""]
		t += "\n%s%d×%d ruter, %d kr" % ["%.1f kg, " % c.kg if Game.is_fish(c.id) else "", int(sz[0]), int(sz[1]), Game.fish_price(c)]
		var b := Style.button(t, func():
			if _stow(c):
				bag.erase(c)
				Sfx.play("ui_click")
			else: ui.toast("Det er ikke plass.")
			again.call(), 24)
		b.icon = Style.icon(c.id)
		b.expand_icon = true
		b.add_theme_constant_override("icon_max_width", 70)
		b.custom_minimum_size.y = 74
		list.add_child(b)
	if bag.is_empty(): list.add_child(Style.para("Ingenting igjen på dekk.", 25, Style.DIM))
	var r := HFlowContainer.new()
	r.add_theme_constant_override("h_separation", 12)
	r.add_theme_constant_override("v_separation", 10)
	v.add_child(r)
	if not bag.is_empty():
		r.add_child(Style.button("Ta med alt som får plass", func():
			var order := bag.duplicate()
			order.sort_custom(func(a, b): return Game.fish_price(a) > Game.fish_price(b))
			for c in order:
				if _stow(c): bag.erase(c)
			again.call()))
		r.add_child(Style.button("Stu om lasta", func():
			Game.repack()
			again.call()))
	var finish := func(after: Callable):
		if not bag.is_empty(): Sfx.play("splash", -6.0)
		ui.close(sh)
		if done.is_valid(): done.call()
		Game.changed.emit()
		Game.update_quests()
		if after.is_valid(): after.call()
	for x in extra: r.add_child(Style.button(x[0], finish.bind(x[1])))
	r.add_child(Style.button("Ferdig" if bag.is_empty() else "Resten går på sjøen", finish.bind(Callable())))
	ui.open(sh)

func _stow(c: Dictionary) -> bool:
	c.erase("ny")
	c.erase("seen")
	return Game.add_fish(c)

# --- Teina du ikke har satt -------------------------------------------------------------------
const EXTRA := {
	1: [["Teina er ny, men tauet er gammelt. Knutene er dine. Du kjenner igjen den ene feilen du alltid gjør.",
		"Inni ligger tre krabber på rad, sortert etter størrelse, og ei lefse på en asjett. Krabbene er pynt. Lefsa er egnet."], [{"note": "n_lars1"}, {"give": ["lefse", 1]}, {"sanity": -6}], "taskekrabbe"],
	2: [["Denne er større. Du må bruke begge hendene og foten mot rekka.",
		"Inni er det et lys i en stake, og det brenner. Ved siden av ligger ei strikkejakke, tørr og varm, med navnet ditt sydd inn i kragen.",
		"Døra i teina går bare én vei."], [{"note": "n_lars2"}, {"sanity": -9}], "trollkrabbe"],
	3: [["Spillet stønner. Det som kommer opp, er på størrelse med et lite kjøkken.",
		"Det er en krakk, et bord og en kopp kaffe som damper. Det er et vindu med gardiner, sydd fast i garnet. Ved bordet er det plass til én.",
		"Stolen er trukket litt ut, slik man gjør for en gjest. Du blir stående lenge med hånda på kniven før du kapper tauet."], [{"note": "n_lars3"}, {"sanity": -14}, {"give": ["kaffe", 1]}], ""],
}

func extra_pot(done: Callable) -> void:
	var i := gear().extra_stage()
	var e: Array = EXTRA[i]
	Sfx.play("sting", -6.0)
	var fx: Array = [{"quest": ["t01", "s1"]}] if not Game.S.quests.has("t01") else []
	fx.append_array(e[1])
	fx.append({"set": "ekstra_%d" % i})
	Game.apply(fx)
	ui.read("Teina du ikke har satt", e[0], func():
		if e[2] == "": done.call()
		else:
			var bag := []
			for k in 3: bag.append(Game.make_fish(e[2]))
			bag.sort_custom(func(a, b): return a.kg < b.kg)
			haul("Teina du ikke har satt", "Sortert. Den minste er til venstre.", bag, done))
