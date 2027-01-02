extends Node
## All tilstand som lagres, pluss regler for vilkår, effekter, oppdrag, last og penger.

signal changed
signal message(text: String)
signal quest_changed(id: String, done: bool)
signal request(kind: String, arg: Variant)   # open, talk, ending, event, note
signal blackout(reason: String)
signal record(c: Dictionary, old: float)   # ny rekord i fangstboka

const BASE := {"engine": 6.5, "hull": 100.0, "rod": 3.0, "light": 28.0, "hold": 20.0, "sonar": 25.0, "trawl": 0.0, "dredge": 12.0, "pots": 3.0}
const FUEL_MAX := 100.0
const HOUR_SECONDS := 50.0   # et døgn = 20 minutter
const HOLD_W := 8

var S := {}
var playing := false
var slot := 0
var _busy_quests := false
var where: Callable   # gir navnet på stedet spilleren er, til fangstboka

func fresh() -> Dictionary:
	return {
		"v": 1, "flags": {}, "money": int(Data.game.get("start_money", 60)), "day": 1, "hour": 8.0,
		"quests": {}, "tracked": "", "items": {}, "cargo": [], "upgrades": {}, "sanity": 100.0, "hull": 100.0, "fuel": 70.0,
		"visited": {}, "caught": {}, "notes": [], "harbor": Data.game.get("start_harbor", ""), "explored": {},
		"on_foot": true, "pos": [], "boat": [], "seed": randi() % 100000, "played": 0.0, "ending": "", "pity": 0,
		"pots": [], "sites": {}, "trawl_torn": false, "extra_day": 0,
		"meal": {}, "cooked": {}, "look": {}, "book": [],
		"tips": [], "rigg": {"agn": "blink", "dyp": 1},
		"handel": {"solgt": {}, "rykte": {}, "tavle": {}, "mine": [], "nr": 0, "levert": 0},
	}

func start_new(s: int) -> void:
	slot = s
	S = fresh()
	playing = true
	var q: Array = Data.game.get("start_quest", [])
	if q.size() == 2: start_quest(q[0], q[1])

# --- Verdier ---------------------------------------------------------------
func up(slot_name: String) -> float:
	match slot_name:   # mat i magen
		"rod": return _up(slot_name) + buff("styrke")
		"light": return _up(slot_name) * (1.0 + 0.3 * buff("nattsyn"))
	return _up(slot_name)

func _up(slot_name: String) -> float:
	var t := int(S.upgrades.get(slot_name, 0))
	if t == 0: return BASE[slot_name]
	return float(Data.upgrade(slot_name, t).get("value", BASE[slot_name]))

## Virkningen av det siste måltidet, 0 til 1 (styrke kan være mer). 0 når det er brukt opp.
func buff(kind: String) -> float:
	var m: Dictionary = S.get("meal", {})
	if m.is_empty() or now() >= float(m.until): return 0.0
	return float(Data.one("dishes", m.id).get("gives", {}).get(kind, 0.0))

func eat(id: String) -> void:
	var r := Data.one("dishes", id)
	if r.is_empty(): return
	S.meal = {"id": id, "from": now(), "until": now() + float(r.hours)}
	if r.has("sanity"): sanity(float(r.sanity))
	message.emit("%s. %s" % [r.name, r.taste])
	Sfx.play("ui_back", -4.0, 0.7)

func is_night() -> bool:
	return S.hour >= 21.0 or S.hour < 5.0

func hold_size() -> Vector2i:
	return Vector2i(HOLD_W, ceili(up("hold") / HOLD_W))

func cell_ok(x: int, y: int) -> bool:
	return x >= 0 and x < HOLD_W and y >= 0 and y * HOLD_W + x < int(up("hold"))

# --- Vilkår ----------------------------------------------------------------
func check(c: Variant) -> bool:
	if c == null: return true
	if c is Array:
		for x in c:
			if not check(x): return false
		return true
	for k in c:
		if not _check1(k, c[k]): return false
	return true

func _check1(k: String, a: Variant) -> bool:
	match k:
		"flag": return S.flags.has(a)
		"not_flag": return not S.flags.has(a)
		"flags": return a[1].filter(func(f): return S.flags.has(f)).size() >= int(a[0])
		"has": return count(a[0]) >= int(a[1])
		"money": return S.money >= int(a)
		"quest": return S.quests.get(a[0], "") == a[1]
		"quest_active": return S.quests.has(a) and S.quests[a] != "done"
		"quest_done": return S.quests.get(a, "") == "done"
		"quest_not": return not S.quests.has(a)
		"time": return is_night() == (a == "natt")
		"day": return S.day >= int(a)
		"caught": return S.caught.has(a)
		"visited": return S.visited.has(a)
		"explored": return S.explored.size() >= float(a) * ChartView.N * ChartView.N
		"sanity_below": return S.sanity < float(a)
		"any":
			for x in a:
				if check(x): return true
			return false
	push_warning("Ukjent vilkår: " + k)
	return true

# --- Effekter --------------------------------------------------------------
func apply(effects: Variant) -> void:
	if effects == null: return
	for e in effects:
		for k in e: _apply1(k, e[k])
	changed.emit()
	update_quests()

func _apply1(k: String, a: Variant) -> void:
	match k:
		"set":
			S.flags[a] = true
			request.emit("flag", a)
		"clear": S.flags.erase(a)
		"give": give(a[0], int(a[1]))
		"take": take(a[0], int(a[1]))
		"money":
			S.money = maxi(0, S.money + int(a))
			message.emit("%s%d kr" % ["+" if a > 0 else "−", absi(int(a))])
			Sfx.play("coin")
		"quest": start_quest(a[0], a[1])
		"note":
			if not S.notes.has(a):
				S.notes.append(a)
				request.emit("note", a)
		"sanity": sanity(float(a))
		"hull": S.hull = clampf(S.hull + float(a), 0.0, up("hull"))
		"open", "talk", "ending", "event": request.emit(k, a)
		"sound": Sfx.play(a)
		"message": message.emit(a)
		"meal": eat(a)
		"hours": pass_time(float(a))
		_: push_warning("Ukjent effekt: " + k)

func sanity(d: float) -> void:
	if d < 0.0: d *= 1.0 - 0.4 * buff("mot")
	S.sanity = clampf(S.sanity + d, 0.0, 100.0)
	if d <= -5.0: Sfx.one_of("whisper", 4)

func pass_time(h: float) -> void:
	S.hour += h
	while S.hour >= 24.0:
		S.hour -= 24.0
		S.day += 1

# --- Gjenstander og last ---------------------------------------------------
func is_fish(id: String) -> bool:
	return Data.ids.fish.has(id)

func count(id: String) -> int:
	if is_fish(id):
		var n := 0
		for c in S.cargo:
			if c.id == id: n += 1
		return n
	return int(S.items.get(id, 0))

func give(id: String, n: int) -> void:
	if is_fish(id):
		for i in n: add_fish(make_fish(id))
	else:
		S.items[id] = int(S.items.get(id, 0)) + n
	message.emit("Fikk %s%s" % [Data.thing_name(id), " ×%d" % n if n > 1 else ""])

func take(id: String, n: int) -> void:
	if is_fish(id):
		for i in range(S.cargo.size() - 1, -1, -1):
			if n > 0 and S.cargo[i].id == id:
				S.cargo.remove_at(i)
				n -= 1
	else:
		S.items[id] = int(S.items.get(id, 0)) - n
		if S.items[id] <= 0: S.items.erase(id)

## Hvor mange av et agn som er igjen. Pilken tar aldri slutt.
func baits(id: String) -> int:
	var it: String = Data.bait(id).item
	return 99 if it == "" else count(it)

## Fisk i lasta kan skjæres til agn. Forvrengt fisk gir vrangagn.
func cut_bait(c: Dictionary) -> int:
	var n := clampi(ceili(float(c.kg) * 3.0), 2, 8)
	S.cargo.erase(c)
	give("agn_vrang" if Data.one("fish", c.id).get("aberration_of") != null else "agn_fisk", n)
	return n

func make_fish(id: String) -> Dictionary:
	var f := Data.one("fish", id)
	var t := pow(randf(), 1.6 - 0.6 * buff("nese"))
	return {"id": id, "kg": snappedf(lerpf(f.kg[0], f.kg[1], t), 0.1), "t": S.day * 24.0 + S.hour, "x": 0, "y": 0, "r": 0}

## Skrap og funn fra sjøen ligger i lasterommet til du legger til kai.
func make_thing(id: String) -> Dictionary:
	if is_fish(id): return make_fish(id)
	return {"id": id, "kg": 0.0, "t": now(), "x": 0, "y": 0, "r": 0}

## Bærer alt som ikke er fisk opp i kista. Gir teksten som skal vises, eller tom tekst.
func unload() -> String:
	var got := {}
	for i in range(S.cargo.size() - 1, -1, -1):
		var id: String = S.cargo[i].id
		if is_fish(id) or id == "frakt": continue    # frakt blir om bord til den er framme
		got[id] = got.get(id, 0) + 1
		S.items[id] = int(S.items.get(id, 0)) + 1
		S.cargo.remove_at(i)
	var out := []
	for id in got: out.append("%s%s" % [Data.thing_name(id), " ×%d" % got[id] if got[id] > 1 else ""])
	return ", ".join(out)

func now() -> float:
	return S.day * 24.0 + S.hour

func fish_cells(c: Dictionary) -> Vector2i:
	var s: Array = Data.thing(c.id).size
	return Vector2i(int(s[1]), int(s[0])) if int(c.r) == 1 else Vector2i(int(s[0]), int(s[1]))

func fits(c: Dictionary, x: int, y: int) -> bool:
	var s := fish_cells(c)
	for i in s.x:
		for j in s.y:
			if not cell_ok(x + i, y + j): return false
	var r := Rect2i(x, y, s.x, s.y)
	for o in S.cargo:
		if is_same(o, c): continue
		if r.intersects(Rect2i(Vector2i(int(o.x), int(o.y)), fish_cells(o))): return false
	return true

## Legger fisken i første ledige plass. Falsk hvis det ikke er plass.
func add_fish(c: Dictionary) -> bool:
	for r in 2:
		c.r = r
		for y in hold_size().y:
			for x in HOLD_W:
				if fits(c, x, y):
					c.x = x
					c.y = y
					S.cargo.append(c)
					return true
	return false

func repack() -> void:
	var old: Array = S.cargo
	var sorted := old.duplicate()
	sorted.sort_custom(func(a, b): return fish_cells(a).x * fish_cells(a).y > fish_cells(b).x * fish_cells(b).y)
	S.cargo = []
	for c in sorted:
		if not add_fish(c):
			S.cargo = old   # klarte ikke bedre, behold slik det var
			return

func freshness(c: Dictionary) -> float:
	if not is_fish(c.id): return 1.0
	var h: float = S.day * 24.0 + S.hour - float(c.t)
	return clampf(1.0 - maxf(0.0, h - 12.0) / 72.0, 0.25, 1.0)

func fish_price(c: Dictionary) -> int:
	if not is_fish(c.id):
		var it := Data.thing(c.id)
		return int(it.price * (1.0 if it.kind == "relic" else 0.5))
	var f := Data.one("fish", c.id)
	var span: float = maxf(0.01, f.kg[1] - f.kg[0])
	var t: float = clampf((c.kg - f.kg[0]) / span, 0.0, 1.0)
	return maxi(1, roundi(f.price * lerpf(0.8, 1.6, t) * freshness(c) * float(c.get("q", 1.0))))   # q: trålt fisk er klemt

func caught(c: Dictionary) -> bool:
	var first: bool = not S.caught.has(c.id)
	var rec: Dictionary = S.caught.get(c.id, {"n": 0, "best": 0.0})
	rec.n += 1
	var old := float(rec.best)
	if c.kg > old:
		rec.best = c.kg
		rec["best_day"] = S.day
		rec["best_at"] = where.call() if where.is_valid() else ""
	rec["min"] = minf(rec.get("min", c.kg if first else old), c.kg)
	if first:
		rec["day"] = S.day
		rec["at"] = where.call() if where.is_valid() else ""
	S.caught[c.id] = rec
	if not first and c.kg > old:
		c["rec"] = old
		record.emit(c, old)
	FishBook.reward()
	return first

# --- Oppdrag ---------------------------------------------------------------
func stage(qid: String) -> Dictionary:
	var q := Data.one("quests", qid)
	for s in q.get("stages", []):
		if s.id == S.quests.get(qid, ""): return s
	return {}

func start_quest(id: String, st: String) -> void:
	if S.quests.get(id, "") == "done" or not Data.ids.quests.has(id): return
	var is_new: bool = not S.quests.has(id)
	S.quests[id] = st
	if is_new:
		if S.tracked == "" or Data.one("quests", id).type == "main": S.tracked = id
		quest_changed.emit(id, false)

## Oppdragsteksten med det som er samlet inn så langt, for steg som trenger fisk.
func stage_text(qid: String) -> String:
	var st := stage(qid)
	var s: String = st.get("text", "")
	var parts := []
	for f in st.get("fish", {}): parts.append("%s %d/%d" % [Data.thing_name(f), mini(count(f), int(st.fish[f])), int(st.fish[f])])
	return s if parts.is_empty() else s + "\n" + ", ".join(parts)

## Fisk som mangler i et pågående oppdrag.
func quest_fish() -> Array:
	var out := []
	for q in active_quests():
		var need: Dictionary = stage(q).get("fish", {})
		for f in need:
			if count(f) < int(need[f]) and not out.has(f): out.append(f)
	return out

func active_quests() -> Array:
	return S.quests.keys().filter(func(q): return S.quests[q] != "done")

func update_quests() -> void:
	if _busy_quests or not playing: return
	_busy_quests = true
	var moved := true
	var guard := 0
	while moved and guard < 50:
		moved = false
		guard += 1
		for id in active_quests():
			var st := stage(id)
			if st.is_empty() or not check(st.get("done_if", {})): continue
			moved = true
			var next: Variant = st.get("next")
			S.quests[id] = next if next != null else "done"
			for e in st.get("do", []):
				for k in e: _apply1(k, e[k])
			if next == null:
				if S.tracked == id: S.tracked = ""
				for e in Data.one("quests", id).get("reward", []):
					for k in e: _apply1(k, e[k])
				if S.tracked == "":
					var rest := active_quests()
					rest.sort_custom(func(a, b): return Data.one("quests", a).type < Data.one("quests", b).type)
					S.tracked = rest[0] if rest.size() > 0 else ""
			quest_changed.emit(id, next == null)
	_busy_quests = false
	if guard > 1: changed.emit()

# --- Livet etter slutten ---------------------------------------------------
## Gjør valget til en del av verden. Kalles når spilleren velger å spille videre.
func go_on() -> void:
	var id: String = S.ending
	S.hour = 8.0
	S.sanity = maxf(S.sanity, 80.0)
	S.cargo = S.cargo.filter(func(c): return not is_fish(c.id) and c.id != "frakt")
	unload()
	S.harbor = Data.game.start_harbor
	S.boat = []
	S.pos = []
	S.on_foot = true
	if id == "hjem":              # du snudde, og historien er der du slapp den
		S.ending = ""
		S.flags.erase("hjem_spurt")
		S.day += 2
		return
	S.day += 7
	S.flags["etter"] = true
	S.flags["etter_" + id] = true
	S.handel.mine.clear()
	S.hull = up("hull")
	S.fuel = FUEL_MAX
	if id == "brent":
		S.explored = {}
		S.items.erase("sjokartet")
	start_quest(Data.etter.epiloger[id].quest, "s0")
	S.tracked = Data.etter.epiloger[id].quest

func after(id: String) -> bool: return S.get("flags", {}).has("etter_" + id)

# --- Tap av båt eller forstand ---------------------------------------------
func faint(reason: String) -> void:
	var kept := []
	for i in S.cargo.size():
		if i % 2 == 0: kept.append(S.cargo[i])
	S.cargo = kept
	S.sanity = 55.0
	S.hull = maxf(S.hull, up("hull") * 0.5)
	S.fuel = maxf(S.fuel, 30.0)
	S.day += 1
	S.hour = 9.0
	blackout.emit(reason)

# --- Lagring ---------------------------------------------------------------
func slot_path(i: int) -> String:
	return "user://lagring_%d.json" % i

func save() -> bool:
	if not playing: return false
	S.saved_at = Time.get_unix_time_from_system()
	# Skriv til midlertidig fil først, så et strømbrudd ikke ødelegger lagringen.
	var tmp := slot_path(slot) + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null: return false
	f.store_string(JSON.stringify(S))
	f.close()
	return DirAccess.rename_absolute(tmp, slot_path(slot)) == OK

func peek(i: int) -> Dictionary:
	if not FileAccess.file_exists(slot_path(i)): return {}
	var r: Variant = JSON.parse_string(FileAccess.get_file_as_string(slot_path(i)))
	return r if r is Dictionary else {}

func load_slot(i: int) -> bool:
	var d := peek(i)
	if d.is_empty(): return false
	S = fresh()
	S.merge(d, true)
	S.money = int(S.money)
	S.day = int(S.day)
	slot = i
	playing = true
	return true
