class_name UI
extends CanvasLayer
## Alle skjermbilder over spillet. Én stabel, og spillet står stille når noe er åpent.

var hud: Hud
var fishing: Fishing
var hauling: Hauling
var salvage: Salvage
var tips := Tips.new()
var trawl_panel: TrawlPanel
var sea := SeaUI.new()
var nav := PadNav.new()
var root := Control.new()
var stack: Array[Control] = []
var toasts := VBoxContainer.new()
var fade := ColorRect.new()
var vignette := ColorRect.new()
var banner := Label.new()
var banner_sub := Label.new()
var banner_t := 0.0
var main: Node
var queue: Array[Callable] = []

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	layer = 5
	root.theme = Style.setup()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)
	vignette.set_anchors_preset(Control.PRESET_FULL_RECT)
	vignette.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var vm := ShaderMaterial.new()
	vm.shader = load("res://shaders/vignette.gdshader")
	vm.set_shader_parameter("noise", Models.noise)
	vignette.material = vm
	root.add_child(vignette)
	add_child(Brush.new())
	hud = Hud.new()
	root.add_child(hud)
	fishing = Fishing.new()
	fishing.process_mode = Node.PROCESS_MODE_PAUSABLE
	root.add_child(fishing)
	hauling = Hauling.new()
	hauling.process_mode = Node.PROCESS_MODE_PAUSABLE
	root.add_child(hauling)
	salvage = Salvage.new()
	salvage.process_mode = Node.PROCESS_MODE_PAUSABLE
	root.add_child(salvage)
	trawl_panel = TrawlPanel.new()
	root.add_child(trawl_panel)
	tips.main = main
	root.add_child(tips)
	sea.ui = self
	Settings.changed.connect(_text_size)
	_text_size()
	nav.ui = self
	root.add_child(nav)
	toasts.position = Vector2(36, 250)
	toasts.custom_minimum_size = Vector2(520, 0)
	toasts.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(toasts)
	for b: Label in [banner, banner_sub]:
		b.set_anchors_preset(Control.PRESET_TOP_WIDE)
		b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		b.add_theme_constant_override("outline_size", 10)
		b.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.6))
		b.modulate.a = 0.0
		root.add_child(b)
	banner.offset_top = 200
	banner.add_theme_font_override("font", Style.caps)
	banner.add_theme_font_size_override("font_size", 64)
	banner_sub.offset_top = 280
	banner_sub.add_theme_font_override("font", Style.ital)
	banner_sub.add_theme_font_size_override("font_size", 30)
	banner_sub.add_theme_color_override("font_color", Style.DIM)
	fade.color = Color(0.01, 0.015, 0.02, 0)
	fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.z_index = 50
	root.add_child(fade)
	Game.message.connect(toast)
	Game.quest_changed.connect(_quest)

## Rammene for fiske og redskap er tegnet for hånd, så de vokser som helhet.
func _text_size() -> void:
	for e in [[fishing, Vector2(1880, 510), 1.2], [hauling, Vector2(1880, 510), 1.2], [trawl_panel, Vector2(1880, 450), 1.4]]:
		e[0].set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)     # uten størrelse tegnes ikke en skalert ramme
		e[0].pivot_offset = e[1]
		e[0].scale = Vector2.ONE * minf(Style.k, e[2])
	toasts.position.y = 250.0 * Style.k
	banner.add_theme_font_size_override("font_size", Style.px(64))
	banner_sub.add_theme_font_size_override("font_size", Style.px(30))
	banner_sub.offset_top = 200 + 80 * Style.k

func _process(d: float) -> void:
	banner_t -= d
	var a := move_toward(banner.modulate.a, 1.0 if banner_t > 0.0 else 0.0, d * 1.5)
	banner.modulate.a = a
	banner_sub.modulate.a = a
	hud.visible = Game.playing and stack.is_empty()
	if Game.playing:
		var m: ShaderMaterial = vignette.material
		m.set_shader_parameter("mad", clampf(1.0 - Game.S.sanity / 55.0, 0.0, 1.0))
		m.set_shader_parameter("t", hud.t)

func open(c: Control) -> void:
	stack.append(c)
	root.add_child(c)
	root.move_child(nav, -1)
	root.move_child(fade, -1)
	get_tree().paused = true
	Pad.cursor()
	await get_tree().process_frame
	if is_instance_valid(c): _focus(c)

func _focus(c: Control) -> void:
	nav.focus(c)

## B eller Esc: det samme som knappen nederst i vinduet.
func back() -> void:
	if stack.is_empty() or stack[-1].has_meta("locked"): return
	if stack[-1].has_meta("back"): (stack[-1].get_meta("back") as Callable).call()
	else: close()

func close(c: Control = null) -> void:
	if stack.is_empty(): return
	if c == null: c = stack[-1]
	stack.erase(c)
	c.queue_free()
	if stack.is_empty():
		get_tree().paused = false
		if Game.playing: Pad.cursor()
		if queue.size() > 0: (queue.pop_front() as Callable).call_deferred()
	else: _focus(stack[-1])

func close_all() -> void:
	queue.clear()
	while not stack.is_empty(): close()

## Vis nå, eller når det som er åpent lukkes.
func later(f: Callable) -> void:
	if stack.is_empty(): f.call()
	else: queue.append(f)

func toast(s: String) -> void:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Style.plate("hud", 12, 12))
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	p.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	p.add_child(Style.label(Pad.fill(s), 24))
	toasts.add_child(p)
	if toasts.get_child_count() > 6: toasts.get_child(0).queue_free()
	var tw := p.create_tween()
	tw.tween_interval(4.0)
	tw.tween_property(p, "modulate:a", 0.0, 0.8)
	tw.tween_callback(p.queue_free)

func title(a: String, b := "", secs := 4.0) -> void:
	banner.text = a
	banner_sub.text = b
	banner_t = secs

func _quest(id: String, done: bool) -> void:
	var q := Data.one("quests", id)
	if done:
		title(q.title, "Oppdrag fullført")
		Sfx.play("quest_done")
	elif Game.S.quests[id] == q.stages[0].id:
		title(q.title, "Nytt oppdrag")
		Sfx.play("quest")
	else:
		toast("Oppdrag oppdatert: " + q.title)
		Sfx.play("page")

func black(to: float, secs: float) -> void:
	var tw := create_tween()
	tw.tween_property(fade, "color:a", to, secs)
	await tw.finished

# --- Byggeklosser ---------------------------------------------------------------
func _shade() -> Control:
	var c := ColorRect.new()
	c.color = Color(0.02, 0.012, 0.015, 0.62)
	c.set_anchors_preset(Control.PRESET_FULL_RECT)
	return c

func _window(ttl: String, size: Vector2, sub := "") -> Array:
	var sh := _shade()
	var p := PanelContainer.new()
	size = (size * Style.k).min(Vector2(1860, maxf(size.y, 1050)))
	p.size = size
	p.position = (Vector2(1920, 1080) - size) * 0.5
	sh.add_child(p)
	var v := VBoxContainer.new()
	p.add_child(v)
	if ttl != "": v.add_child(Style.plaque(ttl))
	if sub != "": v.add_child(Style.para(sub, 23, Style.DIM, Style.ital))
	return [sh, v]

## Leseside for funn, brev og slutter.
func read(ttl: String, paras: Array, cb := Callable(), author := "") -> void:
	var sh := _shade()
	var p := PanelContainer.new()
	var st := Style.box(Color("cfc09c"), Color("4a3b28"), 2, 54)
	st.shadow_color = Color(0, 0, 0, 0.5)
	st.shadow_size = 18
	p.add_theme_stylebox_override("panel", st)
	p.size = Vector2(800 * Style.k, 900)
	p.position = Vector2(960 - p.size.x * 0.5, 90)
	sh.add_child(p)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 18)
	p.add_child(v)
	v.add_child(Style.para(ttl, 48, Style.INK, Style.head))
	if author != "": v.add_child(Style.label(author, 24, Color("6b5437"), Style.ital))
	var tv := VBoxContainer.new()
	tv.add_theme_constant_override("separation", 18)
	for t in paras: tv.add_child(Style.para(t, 28, Style.INK))
	v.add_child(Style.scroll(tv))
	var away := func():
		close(sh)
		if cb.is_valid(): cb.call()
	sh.set_meta("back", away)
	var b := Style.button("Legg bort", away)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	v.add_child(b)
	Sfx.play("page")
	open(sh)

const TALK_W := 940.0

# --- Samtaler -------------------------------------------------------------------
func talk(did: String, npc: Dictionary) -> void:
	var dlg := Data.dialogue(did)
	if dlg.is_empty(): return
	var node := ""
	for s in dlg.start:
		if Game.check(s.get("if")):
			node = s.node
			break
	if node == "": return
	var sh := Control.new()
	sh.set_meta("locked", true)
	sh.set_anchors_preset(Control.PRESET_FULL_RECT)
	var back := ColorRect.new()
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bm := ShaderMaterial.new()
	bm.shader = load("res://shaders/samtale.gdshader")
	bm.set_shader_parameter("noise", Models.noise)
	back.material = bm
	sh.add_child(back)
	var pic := Portrait.new()
	sh.add_child(pic)
	sh.set_meta("pic", pic)
	var p := PanelContainer.new()
	p.custom_minimum_size.x = TALK_W
	var col := VBoxContainer.new()
	col.position = Vector2(1920 - TALK_W - 70, 0)
	col.size = Vector2(TALK_W, 1080 - 64)
	col.alignment = BoxContainer.ALIGNMENT_END
	col.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sh.add_child(col)
	col.add_child(p)
	sh.modulate.a = 0.0
	sh.create_tween().tween_property(sh, "modulate:a", 1.0, 0.25)
	open(sh)
	Sfx.play("ui_open")
	_node(dlg, node, npc, sh, p)

func _node(dlg: Dictionary, id: String, npc: Dictionary, sh: Control, p: PanelContainer) -> void:
	var n: Dictionary = dlg.nodes.get(id, {})
	if n.is_empty():
		push_warning("Mangler samtalenode " + id)
		close(sh)
		return
	Game.apply(n.get("do", []))
	if not is_instance_valid(sh) or not stack.has(sh): return   # en slutt kan ha lukket alt
	var who: Dictionary = npc
	if n.has("speaker"): who = {} if n.speaker == "" else Data.one("npcs", n.speaker)
	var texts: Array = n.text if n.text is Array else [n.text]
	_page(dlg, n, texts, 0, who, npc, sh, p)

func _page(dlg: Dictionary, n: Dictionary, texts: Array, i: int, who: Dictionary, npc: Dictionary, sh: Control, p: PanelContainer) -> void:
	for c in p.get_children():
		p.remove_child(c)
		c.queue_free()
	var pic: Portrait = sh.get_meta("pic")
	pic.show_who(who)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	p.add_child(v)
	if not who.is_empty():
		var h := HBoxContainer.new()
		h.add_child(Style.label(who.name, 42, Style.BONE, Style.caps))
		var tt := Style.label(who.get("title", ""), 23, Style.DIM, Style.ital)
		tt.size_flags_vertical = Control.SIZE_SHRINK_END
		h.add_child(tt)
		v.add_child(h)
		v.add_child(HSeparator.new())
	var l := Style.para(texts[i], 30, Style.BONE if not who.is_empty() else Color("b9c7c0"), null if not who.is_empty() else Style.ital)
	l.custom_minimum_size.x = TALK_W - 50
	v.add_child(l)
	l.visible_ratio = 0.0
	var tw := l.create_tween()
	tw.tween_property(l, "visible_ratio", 1.0, clampf(texts[i].length() / 75.0, 0.3, 3.5))
	var opts := []
	if i < texts.size() - 1: opts.append(["Videre", func(): _page(dlg, n, texts, i + 1, who, npc, sh, p)])
	else:
		for c in n.get("choices", []):
			if not Game.check(c.get("if")): continue
			opts.append([c.text, func():
				Game.apply(c.get("do", []))
				if not stack.has(sh): return
				var g: Variant = c.get("goto")
				if g == null or g == "": close(sh)
				else: _node(dlg, g, npc, sh, p)])
		if opts.is_empty(): opts.append(["Gå", func(): close(sh)])
	var first: Button = null
	for o in opts:
		var b := Style.button(o[0], func():
			if l.visible_ratio < 1.0 and tw.is_valid():
				tw.kill()
				l.visible_ratio = 1.0
			else: o[1].call(), 27)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.custom_minimum_size.x = TALK_W - 50
		v.add_child(b)
		if first == null: first = b
	first.grab_focus.call_deferred()

# --- Tjenester i havna ------------------------------------------------------------
var harbor := ""      # havna vi handler i

func service(s: String, h := "") -> void:
	harbor = h if h != "" else str(Game.S.harbor)
	match s:
		"board": Handel.open(self, harbor)
		"market": _market()
		"store": _store()
		"shipyard": _yard()
		"bed": _bed()
		"stove": Galley.open(self, "komfyren")

func _money_row(v: VBoxContainer) -> void:
	v.add_child(Style.label("Du har %d kr" % Game.S.money, 27, Style.RUST))

func _reopen(sh: Control, f: Callable, stay := true) -> void:
	var keep := queue
	queue = []
	var at := nav.index(sh)
	close(sh)
	queue = keep
	f.call()
	# Valget blir stående der det var, så en kan selge eller kjøpe flere på rad.
	if stay and not stack.is_empty(): stack[-1].set_meta("focus_at", at)

func _market() -> void:
	var w := _window("Fiskemottak", Vector2(1240, 860), "Vekta er justert. Av hvem, står det ikke noe om. " + Handel.about(harbor))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	_money_row(v)
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var hv := HoldView.new()
	h.add_child(hv)
	var list := VBoxContainer.new()
	h.add_child(Style.scroll(list))
	var sum := 0
	var nth := {}
	for c in Game.S.cargo:
		if c.id == "frakt": continue
		var pr := Handel.price(c, harbor)
		sum += Handel.price(c, harbor, nth.get(c.id, 0))     # hver ny av samme slag gir litt mindre
		nth[c.id] = nth.get(c.id, 0) + 1
		list.add_child(Style.button("%s, %.1f kg    %d kr    %s" % [Data.thing_name(c.id), c.kg, pr, Handel.word(harbor, c.id)], func():
			Game.S.cargo.erase(c)
			Handel.sold(harbor, c.id)
			_sell(pr)
			_reopen(sh, _market), 24))
	for id in Game.S.items.keys():
		var it := Data.one("items", id)
		if it.get("kind", "") in ["relic", "material"] and it.price > 0:
			var pr2 := int(it.price if it.kind == "relic" else it.price * 0.5)
			list.add_child(Style.button("%s ×%d    %d kr" % [it.name, Game.S.items[id], pr2], func():
				Game.take(id, 1)
				_sell(pr2)
				_reopen(sh, _market), 24))
	if list.get_child_count() == 0: list.add_child(Style.para("Du har ingenting å selge.", 25, Style.DIM))
	var r := HBoxContainer.new()
	v.add_child(r)
	if not nth.is_empty():
		r.add_child(Style.button("Selg all fisk, %d kr" % sum, func():
			for c in Game.S.cargo.duplicate():
				if c.id == "frakt": continue
				Handel.sold(harbor, c.id)
				Game.S.cargo.erase(c)
			_sell(sum)
			_reopen(sh, _market)))
	r.add_child(Style.button("Priser andre steder", func(): Handel.elsewhere(self)))
	r.add_child(Style.button("Ferdig", func(): close(sh)))
	open(sh)

func _sell(kr: int) -> void:
	Game.S.money += kr
	Sfx.play("coin")
	Game.changed.emit()
	Game.update_quests()

func _store() -> void:
	var w := _window("Landhandel", Vector2(1100, 860), "Alt står der det alltid har stått.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	_money_row(v)
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	for it in Data.list("items"):
		if it.price <= 0 or it.get("unsold", false) or not (it.kind in ["consumable", "gear", "food"] or (it.kind == "material" and it.id != "dypblyet")): continue
		var pr := int(it.price * (1.4 if it.kind == "material" else 1.0))
		var b := Style.button("%s%s    %d kr    (har %d)\n%s" % [it.name, " ×%d" % it.pack if it.has("pack") else "", pr, Game.count(it.id), it.desc], func():
			Game.S.money -= pr
			Game.give(it.id, int(it.get("pack", 1)))
			_sell(0)
			_reopen(sh, _store), 24)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.disabled = Game.S.money < pr
		list.add_child(b)
	v.add_child(Style.button("Ferdig", func(): close(sh)))
	open(sh)

const SLOTS := {"engine": "Motor", "hull": "Skrog", "rod": "Snøre", "light": "Lykt", "hold": "Lasterom", "sonar": "Lodd", "trawl": "Trål", "dredge": "Dregg", "pots": "Teinespill"}

func _yard() -> void:
	var w := _window("Slipp og verksted", Vector2(1240, 920))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	_money_row(v)
	var r := HBoxContainer.new()
	v.add_child(r)
	var need := int(ceilf(Game.up("hull") - Game.S.hull))
	var rep := Style.button("Reparer skrog, %d kr" % ceili(need * 0.5), func():
		var pay := mini(Game.S.money, ceili(need * 0.5))
		Game.S.money -= pay
		Game.S.hull = minf(Game.up("hull"), Game.S.hull + pay * 2.0)
		Sfx.play("repair")
		_reopen(sh, _yard))
	rep.disabled = need <= 0 or Game.S.money <= 0
	r.add_child(rep)
	var lit := int(ceilf(Game.FUEL_MAX - Game.S.fuel))
	var fu := Style.button("Fyll diesel, %d kr" % ceili(lit * 0.2), func():
		var pay := mini(Game.S.money, ceili(lit * 0.2))
		Game.S.money -= pay
		Game.S.fuel = minf(Game.FUEL_MAX, Game.S.fuel + pay / 0.2)
		Sfx.play("coin")
		_reopen(sh, _yard))
	fu.disabled = lit <= 1 or Game.S.money <= 0
	r.add_child(fu)
	r.add_child(Style.button("Maling, navn og pynt", func():
		close(sh)
		Paintshop.open(self)))
	if Game.S.trawl_torn:
		var bt := Style.button("Bøt trålen, 35 kr", func():
			Game.S.money -= 35
			Game.S.trawl_torn = false
			Sfx.play("repair")
			_reopen(sh, _yard))
		bt.disabled = Game.S.money < 35
		r.add_child(bt)
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	for s in SLOTS:
		var tier := int(Game.S.upgrades.get(s, 0))
		var u := Data.upgrade(s, tier + 1)
		if u.is_empty():
			list.add_child(Style.label("%s: bedre enn dette blir det ikke." % SLOTS[s], 24, Style.DIM))
			continue
		var mats := []
		var ok: bool = Game.S.money >= u.price
		for m in u.materials:
			mats.append("%s %d/%d" % [Data.thing_name(m), Game.count(m), int(u.materials[m])])
			if Game.count(m) < int(u.materials[m]): ok = false
		var b := Style.button("%s: %s (trinn %d)    %d kr    %s\n%s" % [SLOTS[s], u.name, tier + 1, u.price, ", ".join(mats), u.desc], func():
			Game.S.money -= int(u.price)
			for m in u.materials: Game.take(m, int(u.materials[m]))
			var before := Game.up("hull")
			Game.S.upgrades[s] = tier + 1
			if s == "hull": Game.S.hull += Game.up("hull") - before
			Sfx.play("repair")
			toast("Montert: " + u.name)
			_reopen(sh, _yard), 23)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.disabled = not ok
		list.add_child(b)
	v.add_child(Style.button("Ferdig", func(): close(sh)))
	open(sh)

func _bed() -> void:
	var w := _window("Leie seng", Vector2(760, 420), "Senga er redd opp. Noen har ligget i den, men den er kald.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	v.add_child(Style.button("Sov til morgenen (kl. 6)", func(): _sleep(sh, 6.0)))
	v.add_child(Style.button("Hvil til kvelden (kl. 21)", func(): _sleep(sh, 21.0)))
	v.add_child(Style.button("Ikke nå", func(): close(sh)))
	open(sh)

func _sleep(sh: Control, to: float) -> void:
	await black(1.0, 0.8)
	var h := fposmod(to - Game.S.hour, 24.0)
	if h < 0.5: h += 24.0
	main.set_meta("sov_med", Game.S.sanity)
	Game.pass_time(h)
	Game.S.sanity = minf(100.0, Game.S.sanity + h * 7.0)
	await main.scener.dream()
	close(sh)
	main.world.sky.snap()
	Game.update_quests()
	main.save_now()
	await main.scener.wake(to)
	await black(0.0, 1.2)
	title("Dag %d" % Game.S.day, main.world.sky.weather.capitalize())

# --- Fangst ------------------------------------------------------------------------
func catch_card(c: Dictionary, first: bool, stowed: bool) -> void:
	var f := Data.one("fish", c.id)
	var ab: bool = f.get("aberration_of") != null
	var w := _window("", Vector2(760, 640))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	sh.color = Color(0, 0.01, 0.015, 0.35)
	if c.has("rec"): v.add_child(Style.label("Ny rekord. Den forrige var %.1f kg" % c.rec, 24, Style.RUST, Style.caps))
	if first: v.add_child(Style.label("Ny art" if not ab else "Dette er ikke en art", 24, Style.RUST, Style.caps))
	v.add_child(Style.label(f.name, 48, Style.BONE, Style.caps))
	v.add_child(Style.label(f.latin, 24, Style.DIM, Style.ital))
	var tr := TextureRect.new()
	tr.texture = Style.icon(c.id)
	tr.custom_minimum_size = Vector2(0, 230)
	tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	v.add_child(tr)
	v.add_child(Style.label("%.1f kg, verdt omtrent %d kr" % [c.kg, Game.fish_price(c)], 28))
	v.add_child(Style.para(f.desc, 25, Color("cfc8b2")))
	if not stowed: v.add_child(Style.para("Lasterommet er fullt. Den må ut igjen.", 25, Style.RUST))
	v.add_child(Style.button("Legg den i rommet" if stowed else "Slipp den ut", func(): close(sh)))
	Sfx.play("catch_wrong" if ab else "catch")
	open(sh)

# --- Dagbok --------------------------------------------------------------------------
func journal(tab := "Oppdrag") -> void:
	var w := _window("", Vector2(1500, 1000))
	var tabs := ["Oppdrag", "Kart", "Last", "Kiste", "Fisk", "Notater"]
	w[0].set_meta("tabs", func(k): _reopen(w[0], journal.bind(tabs[posmod(tabs.find(tab) + k, tabs.size())]), false))
	var sh: Control = w[0]
	sh.set_meta("journal", true)
	var v: VBoxContainer = w[1]
	var r := HBoxContainer.new()
	v.add_child(r)
	for t in tabs:
		var b := Style.button("Fangstbok" if t == "Fisk" else t, func(): _reopen(sh, journal.bind(t), false), 28)
		b.set_meta("tab", true)
		b.add_theme_font_override("font", Style.caps)
		if t == tab: b.add_theme_color_override("font_color", Style.RUST)
		r.add_child(b)
	var sp := Control.new()
	sp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	r.add_child(sp)
	var shut := Style.button("Lukk", func(): close(sh), 28)
	shut.set_meta("tab", true)
	r.add_child(shut)
	match tab:
		"Oppdrag": _tab_quests(v, sh)
		"Kart":
			var c := ChartView.new()
			c.hud = hud
			c.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			v.add_child(c)
		"Last": _tab_hold(v, sh)
		"Kiste": _tab_items(v, sh)
		"Fisk": FishBook.build(self, sh, v)
		"Notater": _tab_notes(v)
	Sfx.play("page")
	open(sh)

func _tab_quests(v: VBoxContainer, sh: Control) -> void:
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	var act := Game.active_quests()
	act.sort_custom(func(a, b): return Data.one("quests", a).type < Data.one("quests", b).type)
	for id in act:
		var q := Data.one("quests", id)
		var b := Style.button("%s%s\n%s\n%s" % ["► " if id == Game.S.tracked else "", q.title, q.summary, "– " + Game.stage_text(id)], func():
			Game.S.tracked = id
			_reopen(sh, journal.bind("Oppdrag")), 25)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		list.add_child(b)
	for o in Game.S.handel.mine:
		list.add_child(Style.para("Bestilling: %s. Leveres i %s, %d kr, %s." % [Handel.text(o), Data.one("harbors", o.til).name, int(o.kr), Handel.due(o)], 24, Style.SEA))
	for id in Game.S.quests:
		if Game.S.quests[id] == "done": list.add_child(Style.label("Fullført: " + Data.one("quests", id).title, 23, Style.DIM))

func _tab_hold(v: VBoxContainer, sh: Control) -> void:
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(h)
	var hv := HoldView.new()
	h.add_child(hv)
	var side := VBoxContainer.new()
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(side)
	var info := VBoxContainer.new()
	side.add_child(info)
	info.add_child(Style.para(Pad.fill("Flytt lasta dit du vil ha den. {rotate} snur.") + " Skrap og funn bæres i land når du legger til kai.", 24, Style.DIM))
	hv.picked.connect(func(c):
		for x in info.get_children(): x.queue_free()
		var f := Data.thing(c.id)
		info.add_child(Style.label(f.name, 36, Style.BONE, Style.caps))
		info.add_child(Style.label("%.1f kg    %d kr    %d %% fersk%s" % [c.kg, Game.fish_price(c), int(Game.freshness(c) * 100), "    klemt i trål" if c.has("q") else ""] if Game.is_fish(c.id) else "%d kr" % Game.fish_price(c), 25))
		info.add_child(Style.para(f.desc, 24, Color("cfc8b2")))
		if Game.is_fish(c.id): info.add_child(Style.button("Skjær til agn", func():
			Game.cut_bait(c)
			Sfx.play("ui_click")
			_reopen(sh, journal.bind("Last")), 24))
		info.add_child(Style.button("Kast på sjøen", func():
			Game.S.cargo.erase(c)
			Sfx.play("splash", -8.0)
			_reopen(sh, journal.bind("Last")), 24)))
	side.add_child(Style.button("Stu om lasta", func():
		Game.repack()
		hv.queue_redraw(), 25))

func _tab_items(v: VBoxContainer, sh: Control) -> void:
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	for id in Game.S.items:
		var it := Data.one("items", id)
		if it.is_empty(): continue
		var usable: bool = it.kind == "consumable"
		var b := Style.button("%s ×%d%s\n%s" % [it.name, Game.S.items[id], "    (bruk)" if usable else "", it.desc], func():
			if not usable: return
			Game.take(id, 1)
			Game.apply(it.use)
			_reopen(sh, journal.bind("Kiste")), 24)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		list.add_child(b)
	if list.get_child_count() == 0: list.add_child(Style.para("Kista er tom.", 26, Style.DIM))

func _tab_notes(v: VBoxContainer) -> void:
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	for id in Game.S.notes:
		var n := Data.one("notes", id)
		if n.is_empty(): continue
		list.add_child(Style.button("%s\n%s" % [n.title, n.get("author", "")], func(): read(n.title, n.text, Callable(), n.get("author", "")), 25))
	if list.get_child_count() == 0: list.add_child(Style.para("Ingen notater ennå.", 26, Style.DIM))

# --- Pause og innstillinger ------------------------------------------------------------
func pause() -> void:
	var w := _window("Pause", Vector2(620, 620))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	v.add_child(Style.button("Fortsett", func(): close(sh), 30))
	v.add_child(Style.button("Lagre", func(): toast("Lagret." if main.save_now() else "Kunne ikke lagre."), 30))
	v.add_child(Style.button("Innstillinger", settings, 30))
	v.add_child(Style.button("Styring", controls, 30))
	v.add_child(Style.button("Lagre og gå til hovedmenyen", func():
		main.save_now()
		main.to_menu(), 30))
	open(sh)

func controls() -> void:
	ControlsView.open(self)

func settings() -> void:
	var w := _window("Innstillinger", Vector2(900, 940))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var again := func():
		Settings.save()
		_reopen(sh, settings)
	var all := v
	v = VBoxContainer.new()
	all.add_child(Style.scroll(v))
	v.add_child(Style.button("Tekststørrelse: " + Settings.TEXT[int(Settings.v.text)][0], func():
		Settings.v.text = (int(Settings.v.text) + 1) % 4
		again.call()))
	v.add_child(Style.button("Grafikk: " + Settings.QUALITY[Settings.q()], func():
		Settings.v.quality = (Settings.q() + 1) % 3
		again.call()))
	var rs: Array = Settings.RES[int(Settings.v.res)]
	v.add_child(Style.button("Oppløsning: %d × %d" % [rs[0], rs[1]], func():
		Settings.v.res = (int(Settings.v.res) + 1) % 4
		again.call()))
	for o in [["fullscreen", "Fullskjerm"], ["shake", "Kamerarystelser"], ["flash", "Sterke lynglimt"], ["invert_y", "Omvendt opp og ned"], ["fps", "Vis bilder per sekund"], ["auto", "Senk oppløsningen når det går tregt"], ["tips", "Hjelp underveis"]]:
		v.add_child(Style.button("%s: %s" % [o[1], "på" if Settings.v[o[0]] else "av"], func():
			Settings.v[o[0]] = not Settings.v[o[0]]
			again.call()))
	for o in [["vol_master", "Lydstyrke", 1.0], ["vol_music", "Musikk", 1.0], ["vol_sfx", "Lyder", 1.0], ["sens", "Musefølsomhet", 3.0]]:
		var h := HBoxContainer.new()
		var l := Style.label(o[1], 26)
		l.custom_minimum_size.x = 260 * Style.k
		h.add_child(l)
		var s := HSlider.new()
		s.min_value = 0.0 if o[2] == 1.0 else 0.2
		s.max_value = o[2]
		s.step = 0.05
		s.value = Settings.v[o[0]]
		s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		s.custom_minimum_size.y = 40
		s.value_changed.connect(func(x):
			Settings.v[o[0]] = x
			Settings.save())
		h.add_child(s)
		v.add_child(h)
	if not Game.playing: v.add_child(Style.button("Kjør fartstest, omtrent et halvt minutt", func(): Fartstest.start(main)))
	v.add_child(Style.button("Taster", func(): KeysView.open(self)))
	v.add_child(Style.button("Håndkontroll", func(): ControlsView.settings(self)))
	all.add_child(Style.button("Ferdig", func(): close(sh)))
	open(sh)

# --- Hovedmeny ---------------------------------------------------------------------------
func menu() -> void:
	var sh := Control.new()
	sh.set_anchors_preset(Control.PRESET_FULL_RECT)
	var v := VBoxContainer.new()
	v.position = Vector2(150, 250)
	v.custom_minimum_size = Vector2(560, 0)
	sh.add_child(v)
	var tl := Style.label(Data.game.title, 128, Style.BONE, Style.head)
	tl.add_theme_constant_override("outline_size", 12)
	tl.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.45))
	v.add_child(tl)
	v.add_child(Style.label(Data.game.subtitle, 28, Color("c9c4ae"), Style.ital))
	var gap := Control.new()
	gap.custom_minimum_size.y = 50
	v.add_child(gap)
	var last := -1
	var best := 0.0
	for i in 3:
		var d := Game.peek(i)
		if d.get("saved_at", 0.0) > best:
			best = d.saved_at
			last = i
	if last >= 0: v.add_child(Style.button("Fortsett", func(): main.play(last, false), 34))
	v.add_child(Style.button("Nytt spill", func(): _slots(true), 34))
	if last >= 0: v.add_child(Style.button("Åpne lagret spill", func(): _slots(false), 34))
	v.add_child(Style.button("Innstillinger", settings, 34))
	v.add_child(Style.button("Styring", controls, 34))
	v.add_child(Style.button("Avslutt", func(): get_tree().quit(), 34))
	open(sh)

func _slots(fresh: bool) -> void:
	var w := _window("Nytt spill" if fresh else "Åpne lagret spill", Vector2(860, 480))
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	for i in 3:
		var d := Game.peek(i)
		var t := "Plass %d: tom" % (i + 1)
		if not d.is_empty(): t = "Plass %d: dag %d, %d kr%s" % [i + 1, int(d.day), int(d.money), " (blir overskrevet)" if fresh else ""]
		var b := Style.button(t, func(): main.play(i, fresh), 28)
		b.disabled = d.is_empty() and not fresh
		v.add_child(b)
	v.add_child(Style.button("Tilbake", func(): close(sh), 28))
	open(sh)
