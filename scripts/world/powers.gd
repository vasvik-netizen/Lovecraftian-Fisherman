class_name Powers
extends Node3D
## Kreftene fra merkesteinene. Hver bruk koster forstand, og du blir litt bedre målt.
## Tallene og tekstene ligger i data/krefter.json. En kraft er lært når flagget kraft_<id> er satt.

var T: Threats
var left := {}         # id -> sekunder igjen av virkningen
var cool := {}         # id -> sekunder til den kan brukes igjen
var lure := 0.0        # fisk_spots legger denne til sjansen for forvrengt fisk
var found := []        # [punkt, farge] som loddet har vist
var hud: Control
var _rings := []
var _hands := []
var _ghost: ShaderMaterial
var _glow := OmniLight3D.new()
var _day := -1
var _called := {}
var _open := 0.0       # hindrer at samme trykk åpner og lukker

func _ready() -> void:
	if not InputMap.has_action("power"):
		InputMap.add_action("power", 0.3)
		var e := InputEventKey.new()
		e.physical_keycode = KEY_Q
		InputMap.action_add_event("power", e)
	_ghost = ShaderMaterial.new()
	_ghost.shader = load("res://shaders/blank.gdshader")
	_glow.light_color = Color("9fce9a")
	_glow.omni_range = 26.0
	_glow.light_energy = 0.0
	_glow.visible = false
	add_child(_glow)

func on(id: String) -> bool: return left.get(id, 0.0) > 0.0
func knows(id: String) -> bool: return Game.S.get("flags", {}).has("kraft_" + id)
func known() -> Array: return Data.list("powers").filter(func(p): return knows(p.id))
func measured() -> float: return float(Game.S.get("measured", 0.0))

func measure(v: float) -> void:
	if Game.S.flags.has("k_behold"): v *= 0.5
	Game.S.measured = clampf(measured() + v, 0.0, 100.0)

func clear() -> void:
	for id in left.keys(): _end(id)
	left.clear()
	found.clear()
	lure = 0.0
	for r in _rings: r.n.queue_free()
	_rings.clear()

func _me() -> Vector3: return T.boat.global_position if T.boat.active else T.walker.global_position

## Tom tekst betyr at kraften kan brukes nå.
func block(p: Dictionary) -> String:
	if on(p.id): return "Virker i %d sekunder til." % ceili(left[p.id])
	if cool.get(p.id, 0.0) > 0.0: return "Klar om %d sekunder." % ceili(cool[p.id])
	if Game.S.sanity <= p.sanity + 1.0: return "Du har ikke forstand nok igjen."
	if p.id == "kall" and not T.boat.active: return "Bare på sjøen."
	if p.id == "kall" and -Terrain.quick(T.boat.position.x, T.boat.position.z) < 3.0: return "Det er for grunt her."
	return ""

# --- Vinduet ---------------------------------------------------------------------------------------
func _unhandled_input(e: InputEvent) -> void:
	if not e.is_action_pressed("power") or not Game.playing or T.boat == null: return
	var ui: UI = T.world.gear.ui
	if ui == null or not ui.stack.is_empty() or T.boat.fishing or T.world.get("indoors"): return
	if not (T.boat.active or T.walker.active): return
	menu(ui)

func menu(ui: UI) -> void:
	if known().is_empty():
		Game.message.emit("Du har ingen krefter. Det står steiner på øyene som har flere enn de trenger.")
		return
	var m := roundi(measured())
	var w := ui._window("Lånte krefter", Vector2(1040, 900), "Målt: %d av 100. %s" % [m, _verdict(m)])
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	for p in Data.list("powers"):
		if not knows(p.id): continue
		var why := block(p)
		var b := Style.button("%s    koster %d forstand%s\n%s" % [p.name, int(p.sanity), "    " + why if why != "" else "", p.desc], func():
			ui.close(sh)
			cast(p.id), 25)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.disabled = why != ""
		list.add_child(b)
	v.add_child(Style.button("La være", func(): ui.close(sh)))
	Sfx.play("ui_open")
	ui.open(sh)

static func _verdict(m: int) -> String:
	if m < 15: return "De har så vidt hørt om deg."
	if m < 40: return "De har begynt på et skjema."
	if m < 70: return "De kjenner deg igjen på vekta."
	return "Det mangler bare et par tall."

# --- Bruk ------------------------------------------------------------------------------------------
func cast(id: String) -> bool:
	var p: Dictionary = Data.one("powers", id)
	if p.is_empty() or not knows(id) or block(p) != "": return false
	Game.S.sanity = maxf(1.0, Game.S.sanity - p.sanity)
	measure(p.measure)
	cool[id] = float(p.cool)
	if p.secs > 0.0: left[id] = float(p.secs)
	Sfx.play("kraft")
	Sfx.one_of("whisper", 4, -3.0)
	_flash(26.0 if id != "navn" else 60.0)
	T.scare.emit(0.25)
	call("_use_" + id)
	Game.changed.emit()
	return true

func _use_lodd() -> void:
	found.clear()
	var me := _me()
	if T.boat.active:
		var best := {}
		for s in T.world.spots.spots:
			if s.stock > 0 and (best.is_empty() or _d2(s.p, me) < _d2(best.p, me)): best = s
		if not best.is_empty(): found.append([Vector3(best.p.x, 0, best.p.y), Color("8fc4b4")])
		var site := {}
		for s in T.world.gear.sites:
			if T.world.gear.left(s) > 0 and (site.is_empty() or s.p.distance_squared_to(Vector2(me.x, me.z)) < site.p.distance_squared_to(Vector2(me.x, me.z))): site = s
		if not site.is_empty(): found.append([Vector3(site.p.x, 0, site.p.y), Style.RUST])
	# De tre nærmeste stedene du ikke har vært.
	var near := []
	for id in T.world.poi_pos:
		var o := Data.one("pois", id)
		if Game.S.visited.has(id) or not Game.check(o.get("if")): continue
		if not T.boat.active and not o.has("island"): continue
		near.append([T.world.poi_pos[id].distance_to(me), T.world.poi_pos[id]])
	near.sort_custom(func(a, b): return a[0] < b[0])
	for q in near.slice(0, 3): found.append([q[1], Style.BONE])

static func _d2(p: Vector2, q: Vector3) -> float: return p.distance_squared_to(Vector2(q.x, q.z))

func _use_hender() -> void:
	for i in 8:
		var h := Models.make("haand", null, true)
		add_child(h)
		_hands.append({"n": h, "f": h.find_child("Fingre", true, false), "i": i})

func _use_stille() -> void:
	T.world.sky.force("klart", float(Data.one("powers", "stille").secs))
	T.sink_all()
	T.land.clear()

func _use_kall() -> void:
	var b := T.boat
	var z := FishSpots.zone(b.position.x, b.position.z)
	var f := -b.global_basis.z * 5.0
	var s := {"p": Vector2(b.position.x + f.x, b.position.z + f.z), "zone": z, "stock": 4}
	# Bytter ut den plassen som ligger lengst unna, så antallet er det samme.
	var spots: Array = T.world.spots.spots
	var far := 0
	for i in spots.size():
		if _d2(spots[i].p, b.position) > _d2(spots[far].p, b.position): far = i
	if spots.size() < FishSpots.N: spots.append(s)
	else: spots[far] = s
	_called = s
	Sfx.play("splash", 0.0, 1.3)

func _use_blankt() -> void:
	for n in [T.boat.model, T.walker.model]:
		for mi: MeshInstance3D in Models.meshes(n): mi.material_override = _ghost

func _use_navn() -> void:
	T.sink_all()
	T.land.clear()
	for s in T.stalkers: s.n.queue_free()
	T.stalkers.clear()
	T.wait = maxf(T.wait, 60.0)
	Sfx.play("leviathan", -6.0, 0.8)
	T.scare.emit(0.8)

func _end(id: String) -> void:
	match id:
		"hender":
			for h in _hands: h.n.queue_free()
			_hands.clear()
		"blankt":
			for n in [T.boat.model, T.walker.model]:
				for mi: MeshInstance3D in Models.meshes(n): mi.material_override = null
		"lodd": found.clear()
		"stille":
			if T.world.sky.forced == "klart": T.world.sky.forced_left = minf(T.world.sky.forced_left, 1.0)

func _flash(r: float) -> void:
	var m := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2.ONE * r * 2.0
	pm.subdivide_width = 22
	pm.subdivide_depth = 22
	var mt := T.water_mat()
	mt.set_shader_parameter("ring", 0.0)
	mt.set_shader_parameter("flat_y", 0.0 if T.boat.active else 1.0)
	pm.material = mt
	m.mesh = pm
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
	m.global_position = _me() * (Vector3(1, 0, 1) if T.boat.active else Vector3.ONE) + Vector3(0, 0.35, 0)
	_rings.append({"n": m, "m": mt, "t": 0.0})
	_glow.visible = true
	_glow.light_energy = 6.0

# --- Hvert bilde ---------------------------------------------------------------------------------------
func _process(dt: float) -> void:
	if not Game.playing or T.boat == null: return
	if hud == null and T.world.gear.ui:
		_make_hud(T.world.gear.ui)
		_light_stones()
	for id in left.keys():
		left[id] -= dt
		if left[id] <= 0.0:
			left.erase(id)
			_end(id)
	for id in cool.keys(): cool[id] = maxf(0.0, cool[id] - dt)
	for i in range(_rings.size() - 1, -1, -1):
		var r: Dictionary = _rings[i]
		r.t += dt / 2.2
		if r.t >= 1.0:
			r.n.queue_free()
			_rings.remove_at(i)
			continue
		T.light_water(r.m, 1.0)
		r.m.set_shader_parameter("ring", r.t)
	if _glow.visible:
		_glow.global_position = _me() + Vector3(0, 3.0, 0)
		_glow.light_energy = move_toward(_glow.light_energy, 0.0, dt * 3.5)
		_glow.visible = _glow.light_energy > 0.01
	lure = 0.55 if not _called.is_empty() and _called.stock > 0 and T.boat.active and _d2(_called.p, T.boat.position) < 400.0 else 0.0
	if on("hender"): _push(dt)
	if on("stille"):
		# Bølgene legger seg også. Været styrer dem ellers.
		Ocean.amp = lerpf(Ocean.amp, 0.05, clampf(minf(left.stille / 6.0, 1.0) * 0.5, 0.0, 0.5))
	_ledger(dt)

func _push(dt: float) -> void:
	var b := T.boat
	var k: float = clampf(left.hender, 0.0, 1.0)
	if b.active and absf(b.power) > 0.05 and not b.fishing:
		var f := -b.global_basis.z
		var goal := Game.up("engine") * 1.9 + 3.0
		if b.power > 0.0 and b.speed() < goal: b.vel += Vector3(f.x, 0, f.z).normalized() * dt * 6.5 * k
	for h in _hands:
		var n: Node3D = h.n
		var s := -1.0 if h.i % 2 else 1.0
		var row: int = h.i / 2
		var ph: float = Ocean.time * 3.4 + row * 1.3 + (0.8 if s > 0.0 else 0.0)
		if b.active:
			var p: Vector3 = b.global_transform * Vector3(s * (1.75 + 0.10 * sin(ph)), 0, 2.9 - row * 1.55 - 0.5 * sin(ph))
			p.y = Ocean.height(p.x, p.z) - 1.55 * (1.0 - k) - 0.65 + 0.12 * cos(ph)
			n.position = p
			n.rotation = Vector3(-0.30 + 0.32 * sin(ph), b.rotation.y, s * 0.34)
			n.scale = Vector3.ONE * 1.05
			if h.f: h.f.rotation = Vector3(-0.5 - 0.2 * sin(ph), 0, 0)
		else:
			# På land griper de det som jager deg, eller vinker deg videre.
			var c := T.walker.global_position
			for a in T.land.out:
				if a.id != "hender": c = a.n.global_position
			if not T.stalkers.is_empty(): c = T.stalkers[0].n.global_position
			var an: float = h.i * TAU / 8.0
			var q := c + Vector3(cos(an), 0, sin(an)) * 0.95
			n.position = Vector3(q.x, Terrain.height(q.x, q.z) - 0.5 - 1.2 * (1.0 - k), q.z)
			n.rotation = Vector3(-0.35, -an - PI * 0.5, 0)
			n.scale = Vector3.ONE * 0.7
			if h.f: h.f.rotation.x = -0.7 - 0.4 * sin(ph)

## Målet: synker for hver dag, fortere på Taraværet. Er det fullt, blir det gjort opp.
func _ledger(dt: float) -> void:
	if _day < 0 or Game.S.day < _day: _day = Game.S.day
	if Game.S.day > _day:
		Game.S.measured = maxf(0.0, measured() - 12.0 * (Game.S.day - _day))
		_day = Game.S.day
	if Game.S.flags.has("k_slipp"):
		Game.S.measured = 0.0
		if Game.is_night(): Game.S.sanity = minf(100.0, Game.S.sanity + dt * 0.05)
		return
	if measured() <= 0.0: return
	var i := Data.one("islands", "taravaeret")
	if Vector2(_me().x - i.x, _me().z - i.z).length() < i.radius * 1.3: Game.S.measured = maxf(0.0, measured() - dt * 0.4)
	if measured() >= 100.0 and not T.boat.fishing: _settle()

func _settle() -> void:
	Game.S.measured = 45.0
	var fee := mini(int(Game.S.money * 0.15), 150)
	Game.S.money -= fee
	var lost := 0
	for k in range(Game.S.cargo.size() - 1, -1, -1):
		if Game.is_fish(Game.S.cargo[k].id) and k % 3 == 0:
			Game.S.cargo.remove_at(k)
			lost += 1
	Game.S.sanity = maxf(8.0, Game.S.sanity - 22.0)
	Sfx.play("leviathan", -3.0, 0.7)
	Sfx.play("sting")
	T.scare.emit(1.5)
	_flash(50.0)
	Game.message.emit("Du er ferdig målt. Oppgjør: %d kr%s." % [fee, " og en del av fangsten" if lost > 0 else ""])
	Game.apply([{"note": "n_oppgjor"}])

## Strekene på steinene lyser så vidt opp blyplata, så de kan finnes i mørket.
func _light_stones() -> void:
	for p in Data.list("pois"):
		if p.get("model", "") != "merkestein" or not T.world.poi_pos.has(p.id): continue
		var at: Vector3 = T.world.poi_pos[p.id]
		var y: float = T.world._facing(at, p.island, 0.0)
		var l := OmniLight3D.new()
		l.light_color = Color("9fce9a")
		l.omni_range = 5.5
		l.light_energy = 1.7
		l.distance_fade_enabled = true
		l.distance_fade_begin = 60.0
		l.distance_fade_length = 20.0
		add_child(l)
		l.global_position = at + Vector3(-sin(y) * 1.7, 1.3, -cos(y) * 1.7)

func _make_hud(ui: UI) -> void:
	hud = PowersHud.new()
	hud.powers = self
	ui.root.add_child(hud)
	ui.root.move_child(hud, ui.hud.get_index() + 1)
	hud.base = ui.hud
