class_name Gear
extends Node3D
## Redskap på sjøen: teiner, trål, vrak som kan skrapes og drivgods. Lagres i Game.S (pots, sites, trawl_torn).

const REACH := [0.0, 45.0, 90.0, 180.0]     # hvor djupt trålen når, per trinn
const POT_W := {"taskekrabbe": 1.0, "hummer": 0.8, "trollkrabbe": 1.0, "sjokreps": 1.1, "attearma": 0.4, "aal": 0.4, "ulke": 0.3,
	"brosme": 0.25, "steinbit": 0.12, "hakskjell": 0.4, "skolest": 0.5, "stordypulke": 0.5}
const LOOT := {
	"trebaat": {"name": "Sunken trebåt", "l": {"planke": 5, "skrapjern": 3, "seilduk": 3, "tinnknapp": 0.8, "glasskule": 0.5}},
	"damper": {"name": "Sunken damper", "l": {"skrapjern": 5, "messing": 4, "kobbertraad": 2, "seilduk": 1, "lommeur": 0.8, "skipsklokke": 0.5}},
	"maalebaat": {"name": "Målefartøy", "l": {"messing": 4, "kobbertraad": 4, "skrapjern": 2, "linse": 0.6, "sekstant": 0.6, "kompass_syd": 0.4, "dypblyet": 0.8}},
	"hvalfall": {"name": "Hvalfall", "l": {"hvalbein": 7, "ambra": 0.4, "tinnknapp": 0.4}},
	"navnlaus": {"name": "Noe med rette vinkler", "l": {"dypblyet": 4, "messing": 2, "solvskilling": 0.9, "blyfigur": 0.7, "hvalbein": 1}},
}
const DRIFT := {"planke": 4, "skrapjern": 2, "seilduk": 2, "kaffe": 2, "lefse": 1, "brennevin": 1, "bek": 1, "glasskule": 0.25, "tarete": 1}

var world: World
var boat: Boat
var ui: UI
var sites := []       # {id, p, depth, kind, n: plask-node}
var flotsam := []     # {n, item, t}
var trawl := {}       # tom = ikke ute
var side: Node3D      # det som henger i daviten mens du ser på fangsten
var _pots := []       # noder, samme rekkefølge som S.pots
var _warps := []
var _corks := []
var _ring_mat := ShaderMaterial.new()
var _tick := 0.0
var _drift_wait := 40.0
var _hour := -1
var _knows := {}

func _ready() -> void:
	_ring_mat.shader = load("res://shaders/ring.gdshader")
	_ring_mat.set_shader_parameter("noise", Models.noise)
	_ring_mat.set_shader_parameter("col", Color(0.72, 0.62, 0.42))
	_ring_mat.set_shader_parameter("swirl", 0.35)
	_make_sites()
	_make_rig()

# --- Vrak på bunnen --------------------------------------------------------------------
func _make_sites() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 1911
	var pts: Array[Vector2] = []
	# Vrakrester ligger alltid like ved vrakene som stikker opp.
	for p in Data.list("pois"):
		if p.type == "wreck" and p.has("x"): pts.append(Vector2(p.x, p.z) + Vector2.from_angle(rng.randf() * TAU) * 42.0)
	var sh: Dictionary = world.harbors.get(Data.game.get("start_harbor", ""), {})
	if not sh.is_empty():
		# Én enkel plass nær den første havna, så alle får prøve med handdreggen.
		for t in 400:
			var q := Vector2(sh.tip.x, sh.tip.z) + Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(70, 170)
			var d := -Terrain.quick(q.x, q.y)
			if d > 6.0 and d < 11.5 and _free(q, 30.0):
				pts.append(q)
				break
	for t in 3000:
		if pts.size() >= 40: break
		var q := Vector2(rng.randf_range(-1430, 1430), rng.randf_range(-1430, 1430))
		if t < 700:
			# De første legges nær øyene, der det er grunt nok til å begynne.
			var i: Dictionary = Data.list("islands")[rng.randi() % Data.list("islands").size()]
			q = Vector2(i.x, i.z) + Vector2.from_angle(rng.randf() * TAU) * i.radius * rng.randf_range(1.1, 1.9)
			if pts.size() >= 26: continue
		var d := -Terrain.quick(q.x, q.y)
		if t >= 700 and pts.size() < 34 and t < 2300 and d < 92.0: continue   # noen skal ligge djupt nok til å kreve den største dreggen
		if d < 6.0 or d > 158.0 or not _free(q, 40.0): continue
		var ok := true
		for o in pts:
			if o.distance_to(q) < 120.0: ok = false
		if ok: pts.append(q)
	var k := 0
	for p in pts:
		var d := -Terrain.quick(p.x, p.y)
		if d < 4.0: continue
		var kind := "trebaat"
		if Vector2(-1250, 1050).distance_to(p) < 420.0 or rng.randf() < 0.1: kind = "hvalfall"
		elif d > 90.0: kind = "navnlaus"
		elif d > 48.0: kind = "maalebaat"
		elif d > 22.0: kind = "damper" if rng.randf() < 0.7 else "maalebaat"
		var m := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		pm.size = Vector2(17, 17)
		m.mesh = pm
		m.material_override = _ring_mat
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.position = Vector3(p.x, 0, p.y)
		m.visible = false
		add_child(m)
		if d < 60.0:
			var w := Models.make("driftwood" if k % 2 == 0 else "crate")
			w.position = Vector3(3.5, -0.3, 1.0)
			w.rotation = Vector3(0.2, k * 1.7, 0.15)
			w.scale = Vector3.ONE * 0.8
			m.add_child(w)
		sites.append({"id": "v%d" % k, "p": p, "depth": d, "kind": kind, "n": m})
		k += 1

func _free(q: Vector2, r: float) -> bool:
	for h in world.harbors.values():
		if Vector2(h.tip.x, h.tip.z).distance_to(q) < 55.0: return false
	for o in world.obstacles:
		if o[0].distance_to(q) < o[1] + 14.0: return false
	for p in world.poi_pos.values():
		if Vector2(p.x, p.z).distance_to(q) < r: return false
	return true

## Hvor mange ting som ligger igjen. Havet legger fram mer etter fem dager.
func left(s: Dictionary) -> int:
	var rec: Dictionary = Game.S.sites.get(s.id, {})
	if not rec.has("n"): return 2 + hash(s.id + str(Game.S.seed)) % 3
	if int(rec.n) <= 0 and int(Game.S.day) >= int(rec.day) + 5: return 2
	return int(rec.n)

func site_near(p: Vector3, r := 13.0) -> Dictionary:
	for s in sites:
		if s.p.distance_to(Vector2(p.x, p.z)) < r and left(s) > 0: return s
	return {}

func loot(kind: String) -> String: return _pick(LOOT[kind].l)

static func _pick(w: Dictionary) -> String:
	var sum := 0.0
	for k in w: sum += w[k]
	var r := randf() * sum
	for k in w:
		r -= w[k]
		if r <= 0.0: return k
	return w.keys()[0]

## Det som ble hentet opp, og om plassen er tømt eller stengt for i dag.
func site_done(s: Dictionary, taken: int, lost: bool) -> void:
	var n := maxi(0, left(s) - taken)
	if lost: n = 0
	Game.S.sites[s.id] = {"n": n, "day": Game.S.day, "seen": true}

# --- Teiner ------------------------------------------------------------------------------
func own_pots() -> int:
	var n := 0
	for p in Game.S.pots:
		if not p.get("ph", false): n += 1
	return n

func pot_near(p: Vector3, r := 9.5) -> Dictionary:
	var best := {}
	for q in Game.S.pots:
		var d := Vector2(q.x - p.x, q.z - p.z).length()
		if d < r:
			r = d
			best = q
	return best

## Tom tekst betyr at det går an å sette teina her.
func pot_block() -> String:
	var p := boat.position
	var d := -Terrain.quick(p.x, p.z)
	if Game.count("teine") <= 0: return "Du har ingen teiner om bord. De selges i landhandelen."
	if own_pots() >= int(Game.up("pots")): return "Du får ikke passet flere enn dette uten bedre spill."
	if world.threats.in_harbor(p, 45.0): return "For nær kaia."
	if d < 3.5: return "For grunt."
	if d > 125.0: return "Tauet når ikke bunnen her."
	if absf(boat.speed()) > 2.0: return "Stans båten først."
	if not pot_near(p, 14.0).is_empty(): return "Her står det allerede ei teine."
	return ""

func set_pot(bait: String) -> void:
	Game.take("teine", 1)
	if bait != "": Game.take(bait, 1)
	var off := -boat.global_basis.x * 3.4
	Game.S.pots.append({"x": snappedf(boat.position.x + off.x, 0.1), "z": snappedf(boat.position.z + off.z, 0.1), "t": Game.now(), "bait": bait})
	_sync_pots()
	Sfx.play("splash", -5.0)
	Game.message.emit("Teina er satt på %.0f m. Kom tilbake i morgen." % -Terrain.quick(boat.position.x, boat.position.z))
	if not Game.S.notes.has("n_teinebok"): Game.apply([{"note": "n_teinebok"}])

## Tar teina ut av lista og blåsa ut av sjøen med én gang.
func lift_pot(p: Dictionary) -> void:
	for i in Game.S.pots.size():
		if is_same(Game.S.pots[i], p):
			Game.S.pots.remove_at(i)
			if i < _pots.size():
				_pots[i].queue_free()
				_pots.remove_at(i)
			return

func pot_catch(p: Dictionary) -> Array:
	var h: float = Game.now() - float(p.t)
	var bait: String = p.get("bait", "")
	var zone := FishSpots.zone(p.x, p.z)
	var bf := Data.one("fish", bait)
	var odd: bool = bf.get("aberration_of") != null
	var full := 2 + (1 if bait != "" else 0)
	var out := []
	for i in full:
		if randf() < (1.0 - exp(-h / (8.0 if bait != "" else 12.0))): out.append(_pot_roll(zone, h, odd))
	if Game.S.flags.has("lars_fred") and h > 8.0:
		var big := _pot_roll(zone, 0.0, false)
		big.kg = Data.one("fish", big.id).kg[1]
		out.append(big)
	return out

func _pot_roll(zone: String, h: float, odd: bool) -> Dictionary:
	var w := {}
	for id in POT_W:
		var f := Data.one("fish", id)
		if not f.is_empty() and f.zone.has(zone) and Game.check(f.get("if")): w[id] = POT_W[id] * f.rarity
	if w.is_empty(): w = {"ulke": 1.0}
	var id := _pick(w)
	var bad: float = 0.04 + (0.30 if odd else 0.0) + (0.25 if h > 50.0 else 0.0) + (100.0 - Game.S.sanity) * 0.0015
	if randf() < bad:
		var alt := Data.list("fish").filter(func(f): return f.get("aberration_of") == id and Game.check(f.get("if")))
		if alt.size() > 0: id = alt.pick_random().id
	return Game.make_fish(id)

## Lager og fjerner blåser så de stemmer med tilstanden.
func _sync_pots() -> void:
	while _pots.size() > Game.S.pots.size(): _pots.pop_back().queue_free()
	for i in Game.S.pots.size():
		var ph: bool = Game.S.pots[i].get("ph", false)
		if i < _pots.size() and _pots[i].get_meta("ph") != ph:
			_pots[i].queue_free()
			_pots[i] = _float_node(ph)
		elif i >= _pots.size(): _pots.append(_float_node(ph))

func _float_node(ph: bool) -> Node3D:
	var n := Models.make("pot_float", Color("8d9a93") if ph else null)
	n.scale = Vector3.ONE * 1.25
	n.set_meta("ph", ph)
	add_child(n)
	return n

## Noen øver på å sette teiner. Kommer om natta når du har minst to ute.
func _haunt() -> void:
	if not Game.is_night() or own_pots() < 2 or Game.S.flags.has("lars_fred") or Game.S.flags.has("ekstra_3"): return
	if Game.S.pots.any(func(p): return p.get("ph", false)) or int(Game.S.extra_day) == int(Game.S.day): return
	if randf() < 0.30: spawn_extra()

func spawn_extra() -> void:
	if Game.S.pots.any(func(p): return p.get("ph", false)): return   # aldri mer enn én om gangen
	var mine: Array = Game.S.pots.filter(func(p): return not p.get("ph", false))
	if mine.is_empty(): return
	var a: Dictionary = mine.pick_random()
	for t in 60:
		var q := Vector2(a.x, a.z) + Vector2.from_angle(randf() * TAU) * randf_range(20.0, 34.0)
		if -Terrain.quick(q.x, q.y) < 3.5 or not _free(q, 16.0): continue
		if q.distance_to(Vector2(boat.position.x, boat.position.z)) < 14.0: continue
		if not pot_near(Vector3(q.x, 0, q.y), 13.0).is_empty(): continue
		Game.S.pots.append({"x": snappedf(q.x, 0.1), "z": snappedf(q.y, 0.1), "t": Game.now(), "bait": "", "ph": true})
		Game.S.extra_day = Game.S.day
		_sync_pots()
		return

func extra_stage() -> int:
	for i in [1, 2, 3]:
		if not Game.S.flags.has("ekstra_%d" % i): return i
	return 3

# --- Trål ----------------------------------------------------------------------------------
func trawl_block() -> String:
	var tier := int(Game.S.upgrades.get("trawl", 0))
	if tier == 0: return "Terna er ikke rigget for trål. Det gjør de på slippen."
	if Game.S.trawl_torn: return "Trålen er revet. Bøt den med én seilduk, eller få det gjort på slippen."
	var d := -Terrain.quick(boat.position.x, boat.position.z)
	if world.threats.in_harbor(boat.position, 60.0): return "Ikke i havna."
	if d < 9.0: return "For grunt til å slippe trålen."
	if d > REACH[tier]: return "For djupt. Denne trålen når %d m." % int(REACH[tier])
	return ""

func shoot() -> void:
	var back := boat.global_basis.z
	trawl = {"p": boat.position + back * 12.0, "len": 12.0, "bag": [], "lift": 0.0, "state": "ute", "ten": 0.0, "t": 0.0, "acc": 0.0, "pull": 0.0,
		"next_pull": randf_range(45.0, 110.0), "cell": Vector2i(9999, 9999), "free": 0.0, "ok": false, "why": "", "msg_t": 0.0}
	for n in _warps + _corks: n.visible = true
	Sfx.play("anchor", -10.0, 0.9)
	Sfx.play("splash", -6.0)
	Game.message.emit(Pad.fill("Trålen går ut. Hold rolig fart, og løft med {reel} over stein."))

## Steiner på bunnen, like hver gang. Samme svar for skjermen og for trålen.
static func rock(x: float, z: float) -> bool:
	var i := floori(x / 16.0)
	var j := floori(z / 16.0)
	var h := absi(hash(Vector2i(i, j)))
	if h % 100 >= 34: return false
	var c := Vector2(i * 16.0 + 8.0 + (h >> 8) % 7 - 3.0, j * 16.0 + 8.0 + (h >> 12) % 7 - 3.0)
	return c.distance_to(Vector2(x, z)) < 5.5

func _trawl(dt: float) -> void:
	var tr := trawl
	tr.t += dt
	var to := boat.position - (tr.p as Vector3)
	to.y = 0.0
	tr.len = move_toward(tr.len, 14.0 if tr.state == "inn" else 52.0, dt * (9.0 if tr.state != "inn" else 8.0))
	if to.length() > tr.len: tr.p = boat.position - to.normalized() * tr.len
	var sp := absf(boat.speed())
	var pos: Vector3 = tr.p
	var depth := -Terrain.quick(pos.x, pos.z)
	var reach: float = REACH[int(Game.S.upgrades.get("trawl", 0))]
	tr.depth = depth
	boat.tow_k = 0.58
	boat.tow = Vector3.ZERO
	var steer: bool = boat.active and not get_tree().paused
	match tr.state:
		"inn":
			Sfx.loop("winch", 0.8)
			boat.tow_k = 0.3
			if tr.len <= 14.5: _land()
			return
		"ute":
			var lifting: bool = steer and Input.is_action_pressed("reel")
			tr.lift = move_toward(tr.lift, 1.0 if lifting else 0.0, dt * (1.5 if lifting else 0.9))
			Sfx.loop("winch", 0.45 if lifting and tr.lift < 1.0 else 0.0, 1.2)
			tr.ok = false
			if tr.len < 45.0: tr.why = "Trålen går ut"
			elif depth > reach: tr.why = "Når ikke bunnen"
			elif tr.lift > 0.25: tr.why = "Løftet"
			elif sp < 0.9: tr.why = "For sakte"
			elif sp > 3.7: tr.why = "For fort"
			else:
				tr.ok = true
				tr.why = "Fisker"
			if tr.ok: _fill(dt, pos)
			tr.free = maxf(0.0, tr.free - dt)
			if tr.len > 45.0 and sp > 0.5 and tr.free <= 0.0 and depth <= reach and tr.lift < 0.55 and (depth < 5.5 or rock(pos.x, pos.z)):
				tr.state = "hekta"
				tr.ten = 0.35
				tr.pull = 0.0
				Sfx.play("wire")
				Sfx.play("clank", -4.0)
				world.threats.scare.emit(0.25)
				Game.message.emit("Bunntak! Slå bakk.")
			elif tr.ok and tr.t > tr.next_pull:
				tr.next_pull = tr.t + randf_range(70.0, 160.0)
				if randf() < world.threats.fear() * (0.5 if depth < 45.0 else 0.8): grab()
		"hekta":
			boat.tow_k = 0.12
			tr.ten = clampf(tr.ten + dt * (0.34 if boat.gear >= 3 else 0.16 if boat.gear == 2 else -0.05), 0.0, 1.0)
			tr.pull = maxf(0.0, tr.pull + dt * (1.0 if boat.gear == 0 else -0.5))
			if boat.gear > 1: boat.tow = -boat.vel * 0.8
			if tr.pull > 2.2:
				tr.state = "ute"
				tr.free = 7.0
				Game.message.emit("Trålen slapp.")
				Sfx.play("creak2")
			elif tr.ten >= 1.0: tear("Vaieren skrek, og så ble den lett. Trålen er revet.")
		"noe":
			# Noe går motsatt vei. Full maskin holder igjen, og da mister det til slutt interessen.
			var back := (pos - boat.position).normalized()
			back.y = 0.0
			boat.tow = back * 1.9
			var hold: bool = boat.gear == 4
			tr.pull += dt * (1.0 if hold else -0.35)
			tr.pull = maxf(tr.pull, 0.0)
			tr.ten = clampf(tr.ten + dt * (0.055 if hold else 0.012), 0.0, 1.0)
			Game.S.sanity = maxf(0.0, Game.S.sanity - dt * 0.7)
			if fmod(tr.t, 4.0) < dt: Sfx.play("wire", -4.0, randf_range(0.7, 0.9))
			world.threats.pull = 0.75
			if tr.pull > 11.0:
				tr.state = "ute"
				tr.free = 8.0
				world.threats.pull = 0.0
				Game.message.emit("Det slapp. Posen er tyngre enn før.")
				Sfx.play("growl", -8.0, 0.6)
				_gift()
			elif tr.ten >= 1.0: tear("Det tok trålen. Rykket kom to ganger, som en høflig takk.")

func grab() -> void:
	trawl.state = "noe"
	trawl.ten = 0.2
	trawl.pull = 0.0
	Game.message.emit("Noe har tatt tak i trålen, og det går andre veien. Full maskin, eller kapp!")
	Sfx.play("growl", -4.0, 0.6)
	Sfx.play("wire")
	world.threats.scare.emit(0.7)

func _gift() -> void:
	var z := FishSpots.zone(trawl.p.x, trawl.p.z)
	for i in 2:
		var alt := Data.list("fish").filter(func(f): return f.get("aberration_of") != null and f.zone.has(z) and Game.check(f.get("if")))
		if alt.size() > 0: trawl.bag.append(_bagged(alt.pick_random().id))
	trawl.bag.append(Game.make_thing(["lommeur", "blyfigur", "solvskilling", "glasskule"].pick_random()))
	trawl.odd = true

func _bagged(id: String) -> Dictionary:
	var c := Game.make_thing(id)
	if Game.is_fish(id): c.q = 0.55
	return c

func _fill(dt: float, pos: Vector3) -> void:
	var tr := trawl
	if tr.bag.size() >= int(Game.up("trawl")): return
	var s := world.spots.near(pos, 20.0)
	tr.on_spot = not s.is_empty()
	tr.acc += dt / (2.4 if tr.on_spot else 11.0)
	if tr.acc < 1.0: return
	tr.acc -= 1.0
	if tr.on_spot: s.stock -= 1
	if randf() < 0.05: tr.bag.append(_bagged(_pick({"skrapjern": 5, "seilduk": 2, "glasskule": 1, "tinnknapp": 1})))
	else: tr.bag.append(_bagged(world.spots.roll(FishSpots.zone(pos.x, pos.z), 3.0 + 2.0 * int(Game.S.upgrades.trawl)).id))
	Sfx.play("creak3", -6.0, 1.3)

func haul_in() -> void:
	if trawl.is_empty() or trawl.state == "inn": return
	if trawl.state in ["hekta", "noe"]:
		tear("Du kapper vaieren. Det er stille med én gang.")
		return
	trawl.state = "inn"
	boat.gear = 1
	Game.message.emit("Du tar inn trålen.")

func tear(msg: String) -> void:
	var bag: Array = trawl.bag
	_trawl_off()
	Game.S.trawl_torn = true
	Game.message.emit(msg)
	Sfx.play("line_snap", 3.0, 0.6)
	world.threats.scare.emit(0.6)
	if bag.size() > 1: Game.message.emit("Fangsten gikk med.")

func _trawl_off() -> void:
	trawl = {}
	boat.tow_k = 1.0
	boat.tow = Vector3.ZERO
	world.threats.pull = 0.0
	Sfx.loop("winch", 0.0)
	for n in _warps + _corks: n.visible = false

func _land() -> void:
	var bag: Array = trawl.bag
	var odd: bool = trawl.get("odd", false)
	_trawl_off()
	Sfx.play("splash", -4.0)
	if bag.is_empty():
		Game.message.emit("Posen er tom. Den er vrengt, pent og ordentlig.")
		return
	hang("cod_end")
	ui.sea.haul("Trålposen", "Det er noe mellom fiskene som er pakket inn." if odd else "Alt ligger på dekk og prøver å bli til sjø igjen.", bag, func(): hang(""))

## Henger en modell i daviten på babord side. Tom tekst tar den bort.
func hang(m: String) -> void:
	if side: side.queue_free()
	side = null
	if m == "": return
	# Opphenget sitter over tingen, så den kan svinge som en pendel når båten ruller.
	side = Node3D.new()
	side.position = Vector3(0, 4.5, 4.7) if m == "cod_end" else Vector3(-2.2, 2.65, -0.9)
	var n := Models.make(m)
	n.position.y = -1.2
	if m == "crab_pot": n.rotation.y = 0.5
	side.add_child(n)
	_pendel = Vector4(0.25, 0.0, 0.35, 0.0)
	boat.add_child(side)

var _pendel := Vector4.ZERO    # vinkel og fart om x, vinkel og fart om z, mot loddlinja
func _sving(dt: float) -> void:
	dt = minf(dt, 0.05)
	_pendel.y += (-Fysikk.G / 1.2 * sin(_pendel.x) - _pendel.y * 0.5 - boat.pitch_acc) * dt
	_pendel.x = clampf(_pendel.x + _pendel.y * dt, -0.9, 0.9)
	_pendel.w += (-Fysikk.G / 1.2 * sin(_pendel.z) - _pendel.w * 0.5 - boat.roll_acc) * dt
	_pendel.z = clampf(_pendel.z + _pendel.w * dt, -0.9, 0.9)
	side.rotation = Vector3(_pendel.x - boat.rotation.x, 0, _pendel.z - boat.rotation.z)

func _make_rig() -> void:
	var mt := StandardMaterial3D.new()
	mt.albedo_color = Color("2c2a27")
	var cm := CylinderMesh.new()
	cm.top_radius = 0.022
	cm.bottom_radius = 0.022
	cm.height = 1.0
	cm.radial_segments = 4
	cm.rings = 0
	cm.material = mt
	for i in 3:
		var m := MeshInstance3D.new()
		m.mesh = cm
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.visible = false
		add_child(m)
		_warps.append(m)
	var sm := SphereMesh.new()
	sm.radius = 0.24
	sm.height = 0.44
	sm.radial_segments = 8
	sm.rings = 4
	var mk := StandardMaterial3D.new()
	mk.albedo_color = Color("a5602f")
	sm.material = mk
	for i in 7:
		var c := MeshInstance3D.new()
		c.mesh = sm
		c.visible = false
		add_child(c)
		_corks.append(c)

func _draw_rig() -> void:
	var b := boat.global_transform
	var tail: Vector3 = trawl.p
	var dir := tail - boat.position
	dir.y = 0.0
	dir = dir.normalized() if dir.length() > 0.1 else boat.global_basis.z
	var sidev := Vector3(-dir.z, 0, dir.x)
	for i in 2:
		var s := -1.0 if i == 0 else 1.0
		var a := b * Vector3(s * 0.95, 1.5, 4.2)
		var e := boat.position + dir * 17.0 + sidev * s * 2.6
		e.y = Ocean.height(e.x, e.z) - 0.3
		_wire(_warps[i], a, e)
	# Korkene viser hvor posen går, litt bak der vaierne skjærer ned.
	var far: float = clampf(trawl.len, 12.0, 40.0)
	for i in _corks.size():
		var u := (i / 6.0 - 0.5) * 2.0
		var q := boat.position + dir * (far - absf(u) * 5.0) + sidev * u * 5.5
		_corks[i].position = Vector3(q.x, Ocean.height(q.x, q.z) + (0.02 if trawl.state != "hekta" else -0.35), q.z)
	_warps[2].visible = false

func _wire(m: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var v := b - a
	var up := v.normalized()
	var x := up.cross(Vector3.FORWARD).normalized()
	m.global_transform = Transform3D(Basis(x, up * v.length(), x.cross(up)), (a + b) * 0.5)

# --- Drivgods -------------------------------------------------------------------------------
func drop_flotsam(p := Vector3.INF) -> void:
	if p == Vector3.INF:
		var a := boat.rotation.y + randf_range(-0.9, 0.9)
		p = boat.position + Vector3(-sin(a), 0, -cos(a)) * randf_range(150, 260)
	if -Terrain.quick(p.x, p.z) < 4.0 or not _free(Vector2(p.x, p.z), 20.0): return
	var n := world.fysikk.legg_ut(["barrel", "crate", "barrel", "chest"].pick_random(), p)
	n.linear_velocity = Vector3(randf_range(-0.25, 0.25), 0, randf_range(-0.25, 0.25))
	flotsam.append({"n": n, "t": 0.0})

func flotsam_near(p: Vector3, r := 7.5) -> Dictionary:
	for f in flotsam:
		if Vector2(f.n.position.x - p.x, f.n.position.z - p.z).length() < r: return f
	return {}

func pick_up(f: Dictionary) -> void:
	f.n.queue_free()
	flotsam.erase(f)
	Sfx.play("splash", -9.0, 1.2)
	if randf() < 0.10 + world.threats.fear() * 0.15:
		Game.sanity(-6.0)
		Sfx.play("catch_wrong", -4.0)
		ui.read("Drivgods", [["Tønna er full av venstrestøvler. Alle er pusset, og alle er i din størrelse.",
			"Kassa er tom, men den er varm inni, som ei seng noen nettopp har stått opp av.",
			"I tønna ligger det ei tønne. I den ligger det ei tønne til. I den minste ligger det et bilde av båten din, sett nedenfra."].pick_random(),
			"På bunnen ligger det en uniformsknapp. Du legger den i lomma, for det virker uhøflig å la være."])
		Game.give("tinnknapp", 1)
		return
	var got := []
	for i in randi_range(1, 2): got.append(_pick(DRIFT))
	for id in got: Game.give(id, 1)
	Sfx.play("coin", -4.0, 0.8)

# --- Hvert bilde ------------------------------------------------------------------------------
func clear() -> void:
	hang("")
	if not trawl.is_empty(): _trawl_off()
	for f in flotsam: f.n.queue_free()
	flotsam.clear()
	_knows.clear()
	while not _pots.is_empty(): _pots.pop_back().queue_free()

func _process(dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or boat == null: return
	if side: _sving(dt)
	var cp := cam.global_position
	var t := Ocean.time
	_ring_mat.set_shader_parameter("t", t * 0.35)
	_ring_mat.set_shader_parameter("light", 0.25 + 0.75 * world.sky.light_level)
	if not Game.playing:
		if not _pots.is_empty(): clear()
		return
	if _pots.size() != Game.S.pots.size(): _sync_pots()
	for i in _pots.size():
		var p: Dictionary = Game.S.pots[i]
		var n: Node3D = _pots[i]
		n.visible = Vector2(p.x - cp.x, p.z - cp.z).length() < 520.0
		if not n.visible: continue
		var ph: bool = p.get("ph", false)
		n.position.x = p.x
		n.position.z = p.z
		# Den du ikke har satt, står helt i ro. Flagget dens peker mot vinden.
		if ph:
			n.position.y = Ocean.height(p.x, p.z)
			n.rotation = Vector3(0, 2.2 + PI, 0)
		else:
			if not n.has_meta("ri"): n.set_meta("ri", {"str": n.scale})
			var f: Dictionary = n.get_meta("ri")
			f.vend = 2.2 + sin(t * 0.4 + i) * 0.25
			world.fysikk.ri(f, n, dt)
	for s in sites:
		var near := Vector2(s.p.x - cp.x, s.p.y - cp.z).length() < 260.0
		s.n.visible = near and left(s) > 0
		if s.n.visible: s.n.position.y = Ocean.height(s.p.x, s.p.y) + 0.3
	for i in range(flotsam.size() - 1, -1, -1):
		var f: Dictionary = flotsam[i]
		f.t += dt
		if f.t > 400.0 or f.n.position.distance_to(boat.position) > 420.0:
			f.n.queue_free()
			flotsam.remove_at(i)
	if not trawl.is_empty():
		_trawl(dt)
		if not trawl.is_empty(): _draw_rig()
	_tick -= dt
	if _tick <= 0.0:
		_tick = 0.5
		_slow()
	if boat.active:
		_drift_wait -= dt * (2.2 if world.sky.weather in ["storm", "regn"] else 1.0)
		if _drift_wait <= 0.0:
			_drift_wait = randf_range(90.0, 190.0)
			if flotsam.size() < 3 and not world.threats.in_harbor(boat.position): drop_flotsam()

func _slow() -> void:
	var hr := int(Game.S.hour)
	if hr != _hour:
		_hour = hr
		_haunt()
	if not boat.active: return
	var p := Vector2(boat.position.x, boat.position.z)
	for s in sites:
		var d: float = s.p.distance_to(p)
		if d < 45.0 and not Game.S.sites.has(s.id):
			Game.S.sites[s.id] = {"seen": true}
			if not Game.S.flags.has("dregg_tips"):
				Game.S.flags["dregg_tips"] = true
				Game.message.emit("Det ligger noe på bunnen her. Stans i ringen og kast dreggen.")
	if not Game.S.quests.has("t01"):
		for q in Game.S.pots:
			if q.get("ph", false) and Vector2(q.x, q.z).distance_to(p) < 60.0:
				Sfx.one_of("whisper", 4, -4.0)
				Game.message.emit("Det er ei blåse for mye her.")
				Game.apply([{"quest": ["t01", "s1"]}])
				return

## Prikker på kompasset: [posisjon, farge].
func blips() -> Array:
	var out := []
	for p in Game.S.pots:
		var d := Vector2(p.x - boat.position.x, p.z - boat.position.z).length()
		if d < 400.0: out.append([Vector3(p.x, 0, p.z), Color("9fb0a4") if p.get("ph", false) else Color("d9a35c")])
	return out

## Merker på Signes kart.
func ink(over: Control, to_map: Callable) -> void:
	for p in Game.S.pots:
		var q: Vector2 = to_map.call(p.x, p.z)
		var c := Color("4d5a55") if p.get("ph", false) else Color("7a4a1c")
		over.draw_arc(q, 4.5, 0, TAU, 12, c, 2.0)
		over.draw_line(q + Vector2(0, -4), q + Vector2(0, -12), c, 1.5)
	for s in sites:
		if not Game.S.sites.has(s.id): continue
		var q: Vector2 = to_map.call(s.p.x, s.p.y)
		var c := Color("2b2638", 0.9 if left(s) > 0 else 0.3)
		over.draw_line(q + Vector2(-7, 3), q + Vector2(7, 3), c, 2.0)
		for i in [-4, 0, 4]: over.draw_line(q + Vector2(i, 3), q + Vector2(i, -3), c, 1.5)
