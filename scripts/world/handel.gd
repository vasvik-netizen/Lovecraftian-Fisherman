class_name Handel
extends RefCounted
## Priser, metning, rykte og bestillingene på oppslagstavlene. Tallene ligger i Game.S.handel, resten i data/handel.json.

const MAX := 4          # så mange bestillinger kan man ha samtidig
const TITLE := ["fremmed", "et kjent fjes", "en vi stoler på", "en av oss"]

static func D() -> Dictionary: return Data.handel
static func S() -> Dictionary: return Game.S.handel
static func has_board(h: String) -> bool: return D().harbors.has(h)

# --- Priser ---------------------------------------------------------------------------
static func rep(h: String) -> int: return int(S().rykte.get(h, 0))
static func rank(h: String) -> String: return TITLE[0 if rep(h) < 1 else (1 if rep(h) < 3 else (2 if rep(h) < 7 else 3))]

## Hvor mange av arten mottaket fortsatt sitter på. Halvparten blir borte hvert døgn.
static func stock(h: String, id: String) -> float:
	var e: Array = S().solgt.get(h, {}).get(id, [0.0, 0])
	return float(e[0]) * pow(0.5, maxf(0.0, Game.S.day - float(e[1])))

static func like(h: String, f: Dictionary) -> float:
	var p: Dictionary = D().harbors.get(h, {})
	if p.get("god", []).has(f.shape): return 1.3
	return 0.8 if p.get("daarlig", []).has(f.shape) else 1.0

static func factor(h: String, id: String, more := 0) -> float:
	var f := Data.one("fish", id)
	var day := 0.92 + 0.16 * (absi(hash("%s %s %d" % [h, id, int(Game.S.day)])) % 1000) / 1000.0
	return like(h, f) * day * maxf(0.5, 1.0 / (1.0 + 0.05 * (stock(h, id) + more))) * (1.0 + minf(0.15, 0.02 * rep(h)))

static func price(c: Dictionary, h: String, more := 0) -> int:
	if not Game.is_fish(c.id) or h == "": return Game.fish_price(c)
	return maxi(1, roundi(Game.fish_price(c) * factor(h, c.id, more)))

static func sold(h: String, id: String) -> void:
	if not Game.is_fish(id) or h == "": return
	if not S().solgt.has(h): S().solgt[h] = {}
	S().solgt[h][id] = [stock(h, id) + 1.0, int(Game.S.day)]

## Det som står etter prisen: god pris, dårlig pris eller mettet.
static func word(h: String, id: String) -> String:
	if not Game.is_fish(id) or h == "": return ""
	if stock(h, id) >= 5.0: return "mottaket har nok"
	var k := like(h, Data.one("fish", id))
	return "god pris" if k > 1.1 else ("dårlig pris" if k < 0.9 else "")

static func groups(list: Array) -> String: return ", ".join(list.map(func(s): return D().grupper[s]))

static func about(h: String) -> String:
	var p: Dictionary = D().harbors.get(h, {})
	if p.is_empty(): return ""
	return "Betaler godt for %s. Betaler dårlig for %s." % [groups(p.god), groups(p.daarlig)]

# --- Tavla -------------------------------------------------------------------------------
## Dagens lapper. De lages første gang noen ser på tavla den dagen, og blir stående til neste dag.
static func notes(h: String) -> Array:
	var t: Dictionary = S().tavle.get(h, {})
	if int(t.get("dag", 0)) != int(Game.S.day):
		t = {"dag": int(Game.S.day), "lapper": []}
		var rng := RandomNumberGenerator.new()
		rng.seed = hash("%s %d %d" % [h, int(Game.S.day), int(Game.S.seed)])
		var seen := []
		for i in 3:
			var o := _freight(h, rng) if i == 2 else {}
			if o.is_empty(): o = _fish(h, rng, seen)
			if not o.is_empty(): t.lapper.append(o)
		S().tavle[h] = t
	return t.lapper

static func _fish(h: String, rng: RandomNumberGenerator, seen: Array) -> Dictionary:
	var rod := Game.up("rod")
	var odd: bool = rng.randf() < 0.2 and Game.S.caught.keys().any(func(id): return Data.one("fish", id).get("aberration_of") != null)
	var pool := Data.list("fish").filter(func(f):
		var base: Dictionary = Data.one("fish", f.aberration_of) if f.get("aberration_of") != null else f
		return (f.get("aberration_of") != null) == odd and not seen.has(f.id) and f.strength <= rod + 1.0 and base.rarity >= 0.35 and Game.check(f.get("if")) and base.zone != ["avgrunn"])
	if pool.is_empty(): return {}
	var f: Dictionary = pool[rng.randi() % pool.size()]
	seen.append(f.id)
	var o := {"slag": "fisk", "fra": h, "til": h, "fisk": f.id, "n": 1, "kg": 0.0, "frist": int(Game.S.day) + rng.randi_range(2, 4), "ord": _word(h, rng)}
	if not odd and rng.randf() < 0.35:
		o.kg = snappedf(lerpf(f.kg[0], f.kg[1], 0.5), 0.1)     # én, men den må være stor
		o.kr = 20 + roundi(f.price * 3.2)
	else:
		if not odd: o.n = clampi(mini(roundi(70.0 / f.price), int(12 / (f.size[0] * f.size[1]))), 1, 6)
		o.kr = 12 + roundi(f.price * o.n * (1.9 if not odd else 1.6))
	return o

static func _freight(h: String, rng: RandomNumberGenerator) -> Dictionary:
	var to: Array = D().harbors.keys().filter(func(x): return x != h and Game.S.visited.has(x))
	if to.is_empty(): return {}
	var t: String = to[rng.randi() % to.size()]
	var a := Data.one("islands", Data.one("harbors", h).island)
	var b := Data.one("islands", Data.one("harbors", t).island)
	return {"slag": "frakt", "fra": h, "til": t, "frist": int(Game.S.day) + 2, "kr": 20 + roundi(Vector2(a.x - b.x, a.z - b.z).length() * 0.05),
		"ord": D().frakt[rng.randi() % D().frakt.size()]}

static func _word(h: String, rng: RandomNumberGenerator) -> String:
	var k: Array = D().harbors[h].kjenner
	return k[rng.randi() % k.size()]

static func text(o: Dictionary) -> String:
	if o.slag == "frakt": return "Frakt til %s" % Data.one("harbors", o.til).name
	var n := Data.thing_name(o.fisk)
	return "%s på minst %.1f kg" % [n, o.kg] if float(o.kg) > 0.0 else ("%s ×%d" % [n, int(o.n)] if int(o.n) > 1 else "Én " + n.to_lower())

static func due(o: Dictionary) -> String:
	var d := int(o.frist) - int(Game.S.day)
	return "siste frist i dag" if d <= 0 else ("frist i morgen" if d == 1 else "frist om %d dager" % d)

## Tom tekst når det går an å ta oppdraget.
static func block(o: Dictionary) -> String:
	if S().mine.size() >= MAX: return "Du har alt %d bestillinger." % MAX
	if o.slag == "frakt" and not _room(): return "Kassa får ikke plass i lasterommet."
	return ""

static func _room() -> bool:
	var c := Game.make_thing("frakt")
	for y in Game.hold_size().y:
		for x in Game.HOLD_W:
			if Game.fits(c, x, y): return true
	return false

static func accept(o: Dictionary) -> bool:
	if block(o) != "": return false
	notes(o.fra).erase(o)
	S().nr = int(S().nr) + 1
	o["nr"] = S().nr
	S().mine.append(o)
	if o.slag == "frakt":
		var c := Game.make_thing("frakt")
		c["nr"] = o.nr
		Game.add_fish(c)
	return true

## Det i lasta som dekker bestillingen. De minst verdifulle først.
static func goods(o: Dictionary) -> Array:
	if o.slag == "frakt": return Game.S.cargo.filter(func(c): return c.id == "frakt" and int(c.get("nr", 0)) == int(o.nr))
	var l: Array = Game.S.cargo.filter(func(c): return c.id == o.fisk and c.kg >= float(o.kg))
	l.sort_custom(func(a, b): return Game.fish_price(a) < Game.fish_price(b))
	return l.slice(0, int(o.n))

static func ready(o: Dictionary, h: String) -> bool:
	return o.til == h and goods(o).size() >= int(o.get("n", 1))

static func deliver(o: Dictionary, h: String) -> bool:
	if not ready(o, h): return false
	for c in goods(o): Game.S.cargo.erase(c)
	S().mine.erase(o)
	Game.S.money += int(o.kr)
	S().rykte[o.fra] = rep(o.fra) + 1
	S().levert = int(S().levert) + 1
	Game.message.emit("+%d kr. I %s er du nå %s." % [int(o.kr), Data.one("harbors", o.fra).name, rank(o.fra)])
	Sfx.play("coin")
	Game.changed.emit()
	return true

## Gir opp, eller går ut på dato. Kassa går tilbake, og ryktet synker ett hakk.
static func drop(o: Dictionary) -> void:
	if o.slag == "frakt": for c in goods(o): Game.S.cargo.erase(c)
	S().mine.erase(o)
	S().rykte[o.fra] = maxi(0, rep(o.fra) - 1)
	Game.changed.emit()

static func tick() -> void:
	for o in S().mine.duplicate():
		if int(o.frist) < int(Game.S.day):
			drop(o)
			Game.message.emit("For seint: %s, %s." % [text(o).to_lower() if o.slag == "frakt" else text(o), Data.one("harbors", o.fra).name])

# --- Vinduet -----------------------------------------------------------------------------
static func open(ui: UI, h: String) -> void:
	var w := ui._window("Oppslagstavla", Vector2(1160, 920), "I %s er du %s." % [Data.one("harbors", h).name, rank(h)])
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var again := func(): ui._reopen(sh, open.bind(ui, h))
	var list := VBoxContainer.new()
	v.add_child(Style.scroll(list))
	var add := func(t: String, act: Callable, off := false, icon := ""):
		var b := Style.button(t, func():
			act.call()
			again.call(), 24)
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		b.disabled = off
		if icon != "":
			b.icon = Style.icon(icon)
			b.expand_icon = true
			b.add_theme_constant_override("icon_max_width", 84)
			b.custom_minimum_size.y = 84
		list.add_child(b)
	if not S().mine.is_empty(): list.add_child(Style.label("Dine bestillinger", 28, Style.RUST, Style.caps))
	for o in S().mine:
		var t := "%s    %d kr    %s" % [text(o), int(o.kr), due(o)]
		if ready(o, h): add.call("Lever: " + t, func(): deliver(o, h), false, o.get("fisk", "frakt"))
		else:
			var left := "Leveres i %s." % Data.one("harbors", o.til).name
			if o.slag == "fisk": left += " Du har %d av %d." % [goods(o).size(), int(o.n)]
			add.call("Si fra deg: %s\n%s" % [t, left], func(): drop(o), false, o.get("fisk", "frakt"))
	list.add_child(Style.label("Nye lapper", 28, Style.RUST, Style.caps))
	for o in notes(h):
		var b := block(o)
		add.call("%s    %d kr    %s\n%s" % [text(o), int(o.kr), due(o), b if b != "" else o.ord], func():
			if accept(o): Sfx.play("page"), b != "", o.get("fisk", "frakt"))
	if notes(h).is_empty(): list.add_child(Style.para("Bare stifter igjen. Det kommer nye lapper i morgen.", 25, Style.DIM))
	v.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	Sfx.play("page")
	ui.open(sh)

## Hva de betaler for i havnene du har vært i.
static func elsewhere(ui: UI) -> void:
	var p := []
	for h in D().harbors:
		if Game.S.visited.has(h) and Data.one("harbors", h).services.has("market"): p.append("%s: %s" % [Data.one("harbors", h).name, about(h)])
	p.append("Selger du mye av det samme på ett sted, synker prisen. Det tar noen dager før den er oppe igjen.")
	ui.read("Priser på øyene", p)

# --- Tavla på kaia --------------------------------------------------------------------------
static func _box(st: SurfaceTool, c: Vector3, s: Vector3, col: Color, mat: int) -> void:
	col = col.srgb_to_linear()
	col.a = (mat * 8 + 4) / 255.0
	for n: Vector3 in [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD]:
		var u := Vector3.UP if absf(n.y) < 0.5 else Vector3.BACK
		var r := u.cross(n)
		for q in [[-1, -1], [1, 1], [1, -1], [-1, -1], [-1, 1], [1, 1]]:
			var o: Vector3 = (n + r * q[0] + u * q[1]) * s * 0.5
			st.set_color(col)
			st.set_normal(n)
			st.set_uv(Vector2(o.dot(r), o.dot(u)) / 1.6)
			st.add_vertex(c + o)

static func board_mesh(key: String) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var wood := Color("5a4636")
	for x in [-0.85, 0.85]: _box(st, Vector3(x, 0.9, 0), Vector3(0.13, 2.6, 0.13), wood, 0)
	for i in 5: _box(st, Vector3(0, 1.06 + i * 0.235, 0.02), Vector3(1.62, 0.22, 0.05), wood.darkened(0.12 * (i % 2)), 0)
	_box(st, Vector3(0, 2.3, 0), Vector3(2.1, 0.07, 0.42), wood.darkened(0.3), 0)
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(key)
	for i in 7:
		_box(st, Vector3(-0.62 + (i % 4) * 0.4 + rng.randf_range(-0.05, 0.05), 1.3 + (i / 4) * 0.48 + rng.randf_range(-0.08, 0.08), 0.05 + i * 0.002), Vector3(rng.randf_range(0.2, 0.32), rng.randf_range(0.24, 0.4), 0.012), Color("b9aa86").darkened(rng.randf() * 0.25), 14)
	st.generate_tangents()
	return st.commit()
