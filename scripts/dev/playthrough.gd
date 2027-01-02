extends Node
## Spiller oppdragene slik en spiller ville gjort: seiler, går, snakker, fisker, handler og sover med spillets egne taster og knapper.
## Kalles fra driver.gd: playthrough mode=main|all from=<lagring.json> until=<oppdrag> only=<oppdrag> end=<slutt> secs=<sekunder> snap=<mappe> seed=<tall>
## Skriver Q (oppdrag ferdig), STAT og FAIL. Ingenting gis gratis uten at det skrives JUKS.

var main: Node
var opt := {}
var aborted := false      # båten gikk ned eller forstanden tok slutt
var read_s := 0.0         # anslått lesetid
var casts := 0
var lost := 0
var faints := 0
var hits := 0
var earned := 0
var catches := {}
var t0 := 0
var talked := {}          # npc -> tilstand sist vi snakket, så vi ikke spør på nytt i ring
var tried := {}           # ting -> antall kast
var sea: AStarGrid2D
var sea_isles := 0
var land := {}
var skip := {"t01": true, "larsgrunnen": true}   # teinene prøves i sea_test.gd
var over := false
var ended := ""
var last_done := 0.0
var fail_n := 0

const SC := 10.0
const KEEP := ["lommeur", "skipsklokke", "sekstant"]
const WANT := [["rod", 1], ["hold", 1], ["engine", 1], ["rod", 2], ["hull", 1], ["light", 1], ["engine", 2], ["hold", 2], ["rod", 3], ["light", 2], ["hull", 2], ["engine", 3], ["hold", 3], ["rod", 4], ["hull", 3], ["engine", 4]]
## Hvor ofte hånda ser på måleren (sekunder), og når den drar og slipper.
const HAND := {"rask": [0.14, 0.3, 0.5, 0.76], "vanlig": [0.3, 0.6, 0.45, 0.8], "treg": [0.5, 1.0, 0.4, 0.84]}
var hand := "vanlig"
var mal := ""             # fisken vi er ute etter, så dybden blir riktig
const PICK := {"nils": "nils_rett", "tall": "tall_falske", "knebel": "knebel_gudrun", "nattverd": "m10_ga", "anton": "anton_borte", "falck": "falck_vendt"}

func run(args: String) -> void:
	for a in args.split(" ", false): opt[a.get_slice("=", 0)] = a.get_slice("=", 1)
	t0 = Time.get_ticks_msec()
	seed(int(opt.get("seed", "7")))
	Game.blackout.connect(func(r):
		aborted = true
		faints += 1
		say("HAVARI", r))
	Game.quest_changed.connect(_quest)
	Game.request.connect(func(k, a):
		if k == "ending":
			over = true
			ended = a)
	main.boat.bumped.connect(func(_p): hits += 1)
	if opt.has("from") and not FileAccess.file_exists(opt.from):
		print("FAIL mangler ", opt.from)
		return
	if opt.has("from"):
		var f := FileAccess.open(Game.slot_path(0), FileAccess.WRITE)
		f.store_string(FileAccess.get_file_as_string(opt.from))
		f.close()
		await main.play(0, false)
	else: await main.play(0, true)
	if not opt.has("end"): opt.end = "brent"
	hand = opt.get("hand", "vanlig")
	if opt.has("kamp"):
		await fights()
		return
	if opt.has("gang"):
		await reach()
		return
	if opt.has("ruter"):
		routes()
		return
	if opt.has("soner"):
		var c := {}
		for d in 12:
			Game.S.day = d + 1
			main.world.spots.respawn()
			for q in main.world.spots.spots: c[q.zone] = c.get(q.zone, 0) + 1
		print("SONER per dag ", c.keys().map(func(k): return "%s %.1f" % [k, c[k] / 12.0]))
		return
	if opt.has("seed"): Game.S.seed = int(opt.seed)
	last_done = Game.S.played
	await wait(2.0)
	await clear_ui()
	while not over and fail_n <= 6:
		if secs() > float(opt.get("secs", "3000")):
			say("TID UTE")
			break
		if aborted:
			aborted = false
			release()
			await wait(4.0)
			await clear_ui()
			continue
		if not await step(): break
	release()
	if not over and opt.has("snap"): snap("sist")
	stat("SLUTT" if over else "STOPP")
	if ended != "": await check_end()
	print("AKTIVE ", Game.S.quests)
	print("FLAGG ", Game.S.flags.keys())

## Slutten skal vises, kunne lukkes og føre til menyen, og lagringen skal kunne åpnes igjen.
func check_end() -> void:
	await frames(5)
	var en := Data.one("endings", ended)
	var shown := labels(main.ui.stack[-1], []) if not main.ui.stack.is_empty() else []
	print("OK   " if shown.has(en.title) else "FAIL ", "slutt vises: ", ended, " ", en.title)
	if opt.has("bilde"): await shot("slutt_" + ended)
	over = false
	await press("Legg bort")
	if opt.has("etter"):      # bli i verden og ta oppdragene som hører til slutten
		await press("Spill videre")
		await wait(6.0)
		await clear_ui()
		print("OK   " if Game.playing and Game.S.ending == ended and main.walker.active else "FAIL ", "spiller videre etter ", ended)
		opt.only = {"brent": "e01,e02", "fullfort": "e03,e04", "bli": "e05,e06", "falskt": "e07,e08"}[ended]
		tried.clear()
		aborted = false
		var ids: Array = Array(opt.only.split(","))
		while fail_n <= 6 and secs() < float(opt.get("secs", "3000")) and not ids.all(func(q): return Game.S.quests.get(q, "") == "done"):
			if aborted:
				aborted = false
				release()
				await wait(4.0)
				await clear_ui()
			elif not await step(): break
		print("OK   " if ids.all(func(q): return Game.S.quests.get(q, "") == "done") else "FAIL ", "oppdragene etter slutten ", ids)
		stat("ETTER")
		return
	await wait(1.0)
	await press("Hovedmeny")
	await wait(3.0)
	print("OK   " if main.rig.mode == "menu" and not Game.playing else "FAIL ", "slutt fører til menyen")
	await main.play(0, false)
	await wait(2.0)
	print("OK   " if Game.playing and Game.S.ending == ended else "FAIL ", "lagringen åpnes etter slutten")
	over = true

func labels(n: Node, out: Array) -> Array:
	if n is Label: out.append(n.text)
	for c in n.get_children(): labels(c, out)
	return out

func shot(name: String) -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			RenderingServer.render_loop_enabled = true
			for i in 6: await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("%s/%s.png" % [a.trim_prefix("--out="), name])
			RenderingServer.render_loop_enabled = false

func secs() -> float: return (Time.get_ticks_msec() - t0) / 1000.0
func say(a: String, b := "") -> void: print("%s | dag %d kl %04.1f spilt %d min | %s" % [a, Game.S.day, Game.S.hour, Game.S.played / 60.0, b])
func fail(s: String) -> void:
	fail_n += 1
	say("FAIL", s)

func stat(tag: String) -> void:
	var p := pos()
	print("STAT %s dag=%d spilt=%.0fmin lest=%.0fmin kr=%d tjent=%d forstand=%d skrog=%d diesel=%d kast=%d mistet=%d stoet=%d havari=%d fail=%d oppgr=%s ferdig=%d pos=%d,%d vegg=%ds" % [tag, Game.S.day, Game.S.played / 60.0, read_s / 60.0, Game.S.money, earned,
		Game.S.sanity, Game.S.hull, Game.S.fuel, casts, lost, hits, faints, fail_n, JSON.stringify(Game.S.upgrades), Game.S.quests.values().count("done"), p.x, p.y, secs()])

func snap(tag: String) -> void:
	main.save_now()
	DirAccess.make_dir_recursive_absolute(opt.snap)
	DirAccess.copy_absolute(ProjectSettings.globalize_path(Game.slot_path(0)), "%s/%s.json" % [opt.snap, tag])

var _snap_due := ""
func _quest(id: String, done: bool) -> void:
	if not done: return
	say("Q %s" % id, "%s  +%.0f min, %d kr, forstand %d, skrog %d" % [Data.one("quests", id).title, (Game.S.played - last_done) / 60.0, Game.S.money, Game.S.sanity, Game.S.hull])
	last_done = Game.S.played
	_snap_due = id
	if opt.get("until", "") == id: over = true

# --- Velge hva som skal gjøres ------------------------------------------------
func step() -> bool:
	if _snap_due != "" and opt.has("snap"):
		snap(_snap_due)
		stat(_snap_due)
		_snap_due = ""
	if opt.get("end", "") == "hjem" and Game.S.quests.get("m04", "") == "done":
		await talk("ellen", "hjem_spurt")
		return true
	var goals := []
	var last_main: bool = Game.S.quests.get("m19", "") == "s3"
	for q in Game.active_quests():
		if skip.has(q): continue
		if opt.has("only") and not q in opt.only.split(","): continue
		var side: bool = Data.one("quests", q).type == "side"
		if side and opt.get("mode", "main") == "main" and not opt.has("only"): continue
		if q == "m19" and last_main: continue
		var st := Game.stage(q)
		var w := goal_pos(st)
		var cost: float = w.distance_to(pos()) + (0.0 if not side else 120.0 + hard(st) * 900.0)
		goals.append([cost, "stage", q])
	if opt.get("mode", "main") == "all" or opt.has("only"):
		for g in givers(): goals.append([npc_pos(g[1]).distance_to(pos()) + 60.0, "giver", g[0], g[1]])
		if not opt.has("only"):
			for p in Data.list("pois"):
				if Game.S.visited.has(p.id) or skip.has(p.id) or not main.world.poi_pos.has(p.id) or p.id in ["blanke_felt", "klokkegropa"] or not Game.check(p.get("if")): continue
				goals.append([poi2(p.id).distance_to(pos()) + 200.0, "poi", p.id])
	if goals.is_empty() and last_main and not skip.has("m19"): goals.append([0.0, "stage", "m19"])
	if goals.is_empty():
		say("INGEN MÅL")
		return false
	goals.sort_custom(func(a, b): return a[0] < b[0])
	var g: Array = goals[0]
	if opt.has("v"): say("MÅL", str(g))
	await upkeep()
	if aborted: return true
	var before := JSON.stringify([Game.S.quests, Game.S.visited, Game.S.items, Game.S.cargo.size(), Game.S.caught.size(), Game.S.flags])
	match g[1]:
		"stage": await do_stage(g[2])
		"giver": await talk(g[3], "")
		"poi": await visit(g[2])
	if aborted or over: return true
	if before == JSON.stringify([Game.S.quests, Game.S.visited, Game.S.items, Game.S.cargo.size(), Game.S.caught.size(), Game.S.flags]):
		var k := "stopp_" + str(g[2])
		tried[k] = tried.get(k, 0) + 1
		if tried[k] >= 3:
			fail("kommer ikke videre: %s %s" % [g, Game.S.quests.get(g[2], "")])
			skip[g[2]] = true
	return true

func givers() -> Array:
	var out := []
	for n in main.world.npcs:
		if not Game.check(n.d.get("if")): continue
		var dlg := Data.dialogue(n.d.dialogue)
		for id in dlg.nodes:
			if dlg.start.any(func(s): return s.node == id and not Game.check(s.get("if"))): continue
			for c in dlg.nodes[id].get("choices", []):
				for e in c.get("do", []):
					if e.has("quest") and not Game.S.quests.has(e.quest[0]) and Game.check(c.get("if")) and not skip.has(e.quest[0]):
						if opt.has("only") and not e.quest[0] in opt.only.split(","): continue
						out.append([e.quest[0], n.d.id])
	return out

## Hvor vanskelig: fisk som ikke kan tas med dagens snøre.
func hard(st: Dictionary) -> float:
	var h := 0.0
	for r in needs(st):
		if Game.is_fish(r[0]) and Game.count(r[0]) < r[1]:
			h += 0.6 + clampf(Data.one("fish", r[0]).strength - Game.up("rod"), 0.0, 4.0)
		elif not Game.is_fish(r[0]) and Game.count(r[0]) < r[1]: h += 0.3
	if st.done_if.get("flag", "") == "s02_ferdig" and Game.S.money < 400: h += 3.0
	return h

func goal_pos(st: Dictionary) -> Vector2:
	var mk: Dictionary = st.get("marker", {})
	if mk.has("npc"): return npc_pos(mk.npc)
	if mk.has("poi"): return poi2(mk.poi)
	if mk.has("harbor"): return v2(main.world.harbors[mk.harbor].tip)
	if mk.has("island"): return Vector2(Data.one("islands", mk.island).x, Data.one("islands", mk.island).z)
	return pos()

## Hva må vi ha med for å få flagget dette steget venter på?
func needs(st: Dictionary) -> Array:
	var c: Variant = st.done_if
	if not c is Dictionary: return []
	if c.has("has"): return [[c.has[0], int(c.has[1])]]
	if c.has("any") and c.any[0].has("has"): return []
	var fl: String = c.get("flag", "")
	if fl == "": return []
	for n in Data.list("npcs"):
		var dlg := Data.dialogue(n.dialogue)
		for id in dlg.nodes:
			for ch in dlg.nodes[id].get("choices", []):
				if sets(ch.get("do", []), fl):
					var all := has_in(ch.get("if"))
					for s in dlg.start:
						if s.node == id: all.append_array(has_in(s.get("if")))
					return all
		for s in dlg.start:
			if sets(dlg.nodes[s.node].get("do", []), fl): return has_in(s.get("if"))
	return []

func sets(es: Array, fl: String) -> bool: return es.any(func(e): return e.get("set", "") == fl)
func has_in(c: Variant) -> Array:
	var out := []
	for d in (c if c is Array else [c]):
		if d is Dictionary and d.has("has"): out.append([d.has[0], int(d.has[1])])
	return out

func do_stage(q: String) -> void:
	var st := Game.stage(q)
	var c: Variant = st.done_if
	var mk: Dictionary = st.get("marker", {})
	if q == "m01" and st.id == "s3":
		await fish_any(func(): return Game.S.quests.m01 != "s3")
		return
	if q == "s24" and st.id in ["s1", "s2"]:
		var have := 0
		for i in range(1, 7): have += int(Game.S.flags.has("vers_%d" % i))
		for n in main.world.npcs:
			for id in Data.dialogue(n.d.dialogue).nodes:
				for ch in Data.dialogue(n.d.dialogue).nodes[id].get("choices", []):
					for i in range(1, 7):
						if sets(ch.get("do", []), "vers_%d" % i) and Game.check(ch.get("if")) and (have < 3 or st.id == "s2"):
							await talk(n.d.id, "vers_%d" % i)
							return
		await talk("sanna", "tre_vers" if st.id == "s1" else "seks_vers")
		return
	if q == "s24" and st.id == "s3":
		await visit("sommervers")
		return
	if c is Dictionary and c.has("explored"):      # seil til det stedet kartet er tommest
		var far: Array = main.world.poi_pos.keys().filter(func(p): return not tried.has("k_" + p))
		far.sort_custom(func(x, y): return poi2(x).distance_to(pos()) > poi2(y).distance_to(pos()))
		tried["k_" + far[0]] = 1
		if not main.boat.active: await board()
		await sail(poi2(far[0]), 60.0)
		say("KART", "%d av %d ruter" % [Game.S.explored.size(), int(float(c.explored) * 1024)])
		return
	if c is Dictionary and c.has("flags") and q[0] == "e":      # noe å hente hos flere
		for f in c.flags[1]:
			if not Game.S.flags.has(f):
				await talk(f.get_slice("_", 1), f)
				return
	for r in needs(st):
		if Game.count(r[0]) < r[1]:
			if mk.get("poi", "") != "" and not Game.S.visited.has(mk.poi): break
			await acquire(r[0], r[1])
			return
	if c is Dictionary and c.get("flag", "") == "s02_ferdig" and Game.S.money < 400:
		await earn(420)
		return
	if q == "m10" and st.id == "s1" and not Game.is_night(): await until_night(true)
	if aborted: return
	if mk.has("poi"): await visit(mk.poi)
	elif mk.has("npc"): await talk(mk.npc, c.get("flag", ""))
	elif mk.has("harbor"): await talk("elias" if opt.get("knebel", "") == "knebel_elias" else "gudrun", "")

# --- Skaffe ting ---------------------------------------------------------------
func acquire(id: String, n: int) -> void:
	if Game.is_fish(id):
		await fish_for(id, n)
		return
	for p in Data.list("pois"):
		if Game.S.visited.has(p.id) or not Game.check(p.get("if")) or not main.world.poi_pos.has(p.id): continue
		for e in p.get("do", []):
			if e.has("give") and e.give[0] == id:
				await visit(p.id)
				return
	var it := Data.one("items", id)
	if it.kind in ["material", "consumable"] and id != "dypblyet" and it.price > 0:
		var price := int(it.price * 1.4) * (n - Game.count(id))
		if Game.S.money < price: await earn(price + 10)
		if aborted: return
		await service("store", func(): await buy(id, n))
		return
	if id == "sekstant" and Game.S.quests.get("s02", "") != "done":
		if not Game.S.quests.has("s02"): await talk("magda", "")
		else: await do_stage("s02")
		return
	fail("vet ikke hvordan jeg skaffer " + id)
	Game.S.items[id] = n
	say("JUKS", id)

func buy(id: String, n: int) -> void:
	var nm := Data.thing_name(id)
	while Game.count(id) < n:
		if not await press(nm + "    "): return

func earn(kr: int) -> void:
	var guard := 0
	while Game.S.money < kr and not aborted and guard < 12 and secs() < float(opt.get("secs", "3000")):
		guard += 1
		await fish_any(func(): return fill() > 0.75)
		if aborted: return
		await service("market", sell)

func fill() -> float:
	var n := 0
	for c in Game.S.cargo: n += Game.fish_cells(c).x * Game.fish_cells(c).y
	return n / Game.up("hold")

func wanted() -> Dictionary:
	var out := {}
	for q in Game.active_quests():
		for r in needs(Game.stage(q)): out[r[0]] = maxi(out.get(r[0], 0), r[1])
		if q == "s05" and Game.S.quests[q] == "s1": out["knurr"] = 1
		if q == "s07": out.merge({"talltorsk": 1, "passerflyndre": 1})
		if q == "s08": out["kjennemus"] = 1
		if q == "s15": out.merge({"hakskjell": 3, "taskekrabbe": 2})
		if q == "s11": out["varselkonge"] = 1
	return out

func sell() -> void:
	var keep := wanted()
	var kept := {}
	var m0: int = Game.S.money
	var any_keep: bool = Game.S.cargo.any(func(c): return keep.has(c.id))
	if not any_keep and Game.S.cargo.size() > 0: await press("Selg all fisk")
	else:
		for c in Game.S.cargo.duplicate():
			if keep.has(c.id) and kept.get(c.id, 0) < keep[c.id]:
				kept[c.id] = kept.get(c.id, 0) + 1
				continue
			await press("%s, %.1f kg" % [Data.thing_name(c.id), c.kg])
	for id in Game.S.items.keys():
		if Data.one("items", id).kind == "relic" and not id in KEEP:
			while Game.count(id) > 0:
				if not await press(Data.thing_name(id) + " ×"): break
	earned += Game.S.money - m0

# --- Stell av båt og kropp -----------------------------------------------------
func upkeep() -> void:
	# Kjøp det neste på lista når vi likevel har råd og er ved en slipp.
	var h := here()
	for id in Game.S.items.keys():
		var it := Data.one("items", id)
		if it.kind != "consumable": continue
		while Game.count(id) > 0 and ((Game.S.sanity < 45.0 and it.use[0].has("sanity")) or (Game.S.hull < Game.up("hull") * 0.45 and it.use[0].has("hull"))): await consume(id)
	if (Game.S.fuel < 22.0 or Game.S.hull < Game.up("hull") * 0.4) and Game.S.money > 15 and (h == "" or not Data.one("harbors", h).services.has("shipyard")):
		await service("shipyard", func():
			await press("Reparer skrog")
			await press("Fyll diesel"))
		if aborted: return
		h = here()
	if h == "": return
	var srv: Array = Data.one("harbors", h).services
	if srv.has("market") and Game.S.cargo.size() > 0 and fill() > 0.3: await service("market", sell)
	if aborted: return
	if srv.has("shipyard"):
		var fix: bool = Game.S.hull < Game.up("hull") * 0.7 or Game.S.fuel < 55.0
		var u := next_up()
		var can: bool = not u.is_empty() and Game.S.money >= up_cost(u) + 20 and (srv.has("store") or missing(u).is_empty())
		if can and srv.has("store"):
			for m in missing(u): await service("store", func(): await buy(m, int(u.materials[m])))
		if fix or can:
			await service("shipyard", func():
				await press("Reparer skrog")
				await press("Fyll diesel")
				if can and await press("%s: %s (trinn" % [main.ui.SLOTS[u.slot], u.name]): say("KJØPT", u.name))
	if aborted: return
	if srv.has("bed") and (Game.S.sanity < 45.0 or (Game.is_night() and Game.S.sanity < 85.0)) and not needs_night(): await sleep("Sov til morgenen")

func needs_night() -> bool:
	return Game.S.quests.get("m10", "") == "s1" and Game.is_night()

func next_up() -> Dictionary:
	for w in WANT:
		if int(Game.S.upgrades.get(w[0], 0)) < w[1]: return Data.upgrade(w[0], w[1])
	return {}

func missing(u: Dictionary) -> Array:
	return u.materials.keys().filter(func(m): return Game.count(m) < int(u.materials[m]))

func up_cost(u: Dictionary) -> int:
	var k := int(u.price)
	for m in missing(u): k += int(Data.one("items", m).price * 1.4) * (int(u.materials[m]) - Game.count(m)) if m != "dypblyet" else 99999
	return k

func consume(id: String) -> void:
	main.ui.journal("Kiste")
	await frames(3)
	await press(Data.thing_name(id) + " ×")
	await clear_ui()

func here() -> String:
	if not main.walker.active: return ""
	for id in main.world.harbors:
		if main.world.harbors[id].center.distance_to(main.walker.position) < 110.0: return id
	return ""

func service(s: String, f: Callable) -> void:
	var h := here()
	if h == "" or not Data.one("harbors", h).services.has(s):
		h = nearest(s)
		await go_harbor(h)
	if aborted: return
	var p := Vector3.INF
	for u in main.world.uses:
		if u.foot and u.pos.distance_to(main.world.harbors[h].center) < 80.0 and u.label.call() == main.world.SERVICE[s]: p = u.pos
	if p == Vector3.INF:
		fail("fant ikke " + s + " i " + h)
		return
	if not await walk(p, 1.6, main.world.SERVICE[s]): return
	await use(main.world.SERVICE[s])
	await f.call()
	await clear_ui()

func nearest(s: String) -> String:
	var best := ""
	var bd := 1e9
	for id in main.world.harbors:
		if not Data.one("harbors", id).services.has(s): continue
		var d := v2(main.world.harbors[id].tip).distance_to(pos())
		if d < bd:
			bd = d
			best = id
	return best

func sleep(t: String) -> void:
	await service("bed", func():
		await press(t)
		await wait(4.0))

func until_night(n: bool) -> void:
	if Game.is_night() == n: return
	await sleep("Hvil til kvelden" if n else "Sov til morgenen")

# --- Fiske ---------------------------------------------------------------------
func fish_any(done: Callable) -> void:
	var guard := 0
	while not done.call() and not aborted and guard < 30 and secs() < float(opt.get("secs", "3000")):
		guard += 1
		if Game.S.sanity < 35.0 or Game.S.hull < Game.up("hull") * 0.4: return
		if not await cast_at(["fjaere", "kyst", "sokkel", "djup"]): return

func fish_for(id: String, n: int) -> void:
	var f := Data.one("fish", id)
	var base: Dictionary = f if f.get("aberration_of") == null else Data.one("fish", f.aberration_of)
	var guard := 0
	if base.strength > Game.up("rod") + 2.0:
		var u := Data.upgrade("rod", int(Game.S.upgrades.get("rod", 0)) + 1)
		if missing(u).has("dypblyet"):
			fail("mangler dypbly til " + u.name)
			Game.give("dypblyet", 2)
			say("JUKS", "dypblyet")
		await earn(up_cost(u) + 15)
		if aborted or Game.S.money < up_cost(u): return
		for m in missing(u): await service("store", func(): await buy(m, int(u.materials[m])))
		if aborted: return
		await service("shipyard", func():
			if await press("Snøre: %s (trinn" % u.name): say("KJØPT", u.name))
		return
	while Game.count(id) < n and not aborted and secs() < float(opt.get("secs", "3000")):
		guard += 1
		if guard > 25: return
		if base.time != "alle": await until_night(base.time == "natt")
		if aborted: return
		if fill() > 0.8:
			await service("market", sell)
			if aborted: return
			if base.time != "alle": await until_night(base.time == "natt")
		if Game.S.sanity < 35.0 or Game.S.hull < Game.up("hull") * 0.4:
			await go_harbor(nearest("bed"))
			return
		tried[id] = tried.get(id, 0) + 1
		var limit := int(opt.get("grind", "60"))
		if tried[id] > limit:
			fail("%s: %d kast uten nok" % [id, limit])
			for i in n - Game.count(id):
				if not Game.add_fish(Game.make_fish(id)): Game.S.cargo.append(Game.make_fish(id))
			say("JUKS", id)
			return
		mal = id
		var gikk: bool = await cast_at(base.zone)
		mal = ""
		if not gikk: return
	if Game.count(id) >= n: say("FISK", "%s ×%d etter %d kast" % [id, n, tried.get(id, 0)])

func cast_at(zones: Array) -> bool:
	var best := {}
	var bd := 1e9
	var me := pos()
	for s in main.world.spots.spots:
		if s.stock <= 0 or not s.zone in zones or s.has("nei"): continue
		var d: float = s.p.distance_to(me)
		if d < bd:
			bd = d
			best = s
	if best.is_empty():
		say("TOMT", "ingen plasser i %s" % [zones])
		await sleep("Sov til morgenen")
		return not aborted
	if bd > 12.0 or main.walker.active:
		if not await sail(best.p, 11.0):
			best.nei = true
			return not aborted
	for i in 240:
		if aborted: return false
		if not main.use.is_empty() and main.use.label.call() == "Fisk her": break
		await frames(1)
	if main.use.is_empty() or main.use.label.call() != "Fisk her":
		best.nei = true
		return true
	await use("Fisk her")
	casts += 1
	var f: Control = main.ui.fishing
	var cd := -1.0
	var hold := false
	var react := 0.0
	var was := main.boat.fishing as bool
	var t := 0.0
	while f.state != "off" and not aborted and t < 180.0:
		await frames(1)
		t += 1.0 / 60.0
		if f.state == "rig":
			if t < 0.3: continue
			var vil: int = FishSpots.LAG.find(Data.taste(Data.one("fish", mal)).dyp) if mal != "" else 1
			await tap("reel" if f.lag == vil else ("back" if f.lag < vil else "fwd"))
			continue
		if f.state == "bite":
			if cd < 0.0: cd = randf_range(0.25, 0.75)
			cd -= 1.0 / 60.0
			if cd <= 0.0:
				key("reel", true)
				await frames(1)
				key("reel", false)
				cd = 9.0
		elif f.state == "wait": cd = -1.0
		elif f.state == "fight":
			react -= 1.0 / 60.0
			if react <= 0.0:
				react = randf_range(HAND[hand][0], HAND[hand][1])
				hold = f.tension < (HAND[hand][3] if hold else HAND[hand][2])
			key("reel", hold)
	key("reel", false)
	await frames(2)
	if was and main.ui.stack.is_empty(): lost += 1
	elif not main.ui.stack.is_empty():
		var c: String = f.inst.id
		catches[c] = catches.get(c, 0) + 1
		if opt.has("v"): say("FANGST", "%s i %s" % [c, best.zone])
	await clear_ui()
	return not aborted

## Går fra kaia til alle folk, tjenester og funn i hver havn, slik at ingenting er sperret av hus eller pynt.
func reach() -> void:
	main.world.reveal("umaloya")
	var bad := 0
	var n := 0
	for id in main.world.harbors:
		if opt.gang != "1" and not id in opt.gang.split(","): continue
		var h: Dictionary = main.world.harbors[id]
		var d: Dictionary = Terrain.isl[h.island].d
		for u in main.world.uses:
			if not u.foot or v2(u.pos).distance_to(Vector2(d.x, d.z)) > d.radius * 1.6: continue
			if u.has("room") and not u.ok.call(): continue    # stengt til funnet er undersøkt
			n += 1
			Game.S.hour = 12.0
			Game.S.sanity = 100.0
			main._foot(h.deck + Vector3(0, 0.1, 0), h.yaw + PI)
			await frames(5)
			for rec in main.world.npcs: rec.node.visible = true
			if not await walk(u.pos, 1.6, u.label.call()): bad += 1
	print("OK   " if bad == 0 else "FAIL ", "gangveger: %d av %d nås" % [n - bad, n])

## Prøver fiskekampen alene: andel vunnet og sekunder per kamp, for hver kampstil. kamp=<stil,stil|alle>
func fights() -> void:
	main._sail()
	var f: Control = main.ui.fishing
	f.set_process(false)
	for c in f.done.get_connections(): f.done.disconnect(c.callable)
	for st in (Fishing.KAMP.keys() if opt.kamp == "alle" else Array(opt.kamp.split(","))):
		for c in [[3, 3], [5, 3], [8, 6], [10, 10]]:
			Game.S.upgrades["rod"] = {3: 0, 4: 1, 6: 2, 8: 3, 10: 4}[c[1]]
			var line := "KAMP %-6s fisk %2d snøre %2d:" % [st, c[0], c[1]]
			for h in ["rask", "vanlig", "treg"]:
				var won := 0
				var tt := 0.0
				var n := 60
				for k in n:
					var fd: Dictionary = Data.one("fish", "torsk").duplicate()
					fd.strength = c[0]
					f.begin(fd, {"stock": 1}, 45.0)
					f.style = st
					f.state = "fight"
					f.length = f.start_len
					f.tension = 0.45
					f.prove = false
					var react := 0.2
					var t := 0.0
					while f.state == "fight" and t < 120.0:   # regnes ut her, uten å vente på bilder
						t += 1.0 / 60.0
						f.t += 1.0 / 60.0
						react -= 1.0 / 60.0
						if react <= 0.0:
							react = randf_range(HAND[h][0], HAND[h][1])
							f.prove = f.tension < (HAND[h][3] if f.prove else HAND[h][2])
						f._fight(1.0 / 60.0)
					tt += t
					won += int(f.length <= 0.0)
					f.state = "off"
				line += "  %s %d %% %.0fs" % [h, won * 100 / n, tt / n]
			print(line)

func npc_rec(id: String) -> Dictionary:
	for n in main.world.npcs:
		if n.d.id == id: return n
	return {}

func npc_pos(id: String) -> Vector2:
	var n := npc_rec(id)
	return Vector2(9999, 9999) if n.is_empty() else v2(n.pos)

func talk(id: String, want: String) -> void:
	var n := npc_rec(id)
	if n.is_empty() or not Game.check(n.d.get("if")):
		if not n.is_empty() and n.d.get("if", {}) is Dictionary and n.d["if"].get("time", "") == "natt":
			await until_night(true)
			if aborted: return
		else:
			fail("finner ikke " + id)
			tried["stopp_x"] = 0
			return
	var isl: String = n.d.get("island", "")
	if n.d.has("harbor"): await go_harbor(n.d.harbor)
	else: await go_island(isl, n.pos)
	if aborted: return
	await wait(0.5)
	if not await walk(n.pos, 2.2, "Snakk med " + n.d.name): return
	var dlg := Data.dialogue(n.d.dialogue)
	await converse(dlg, want, "Snakk med " + n.d.name)

func converse(dlg: Dictionary, want: String, label := "") -> void:
	var node := ""
	for s in dlg.start:
		if Game.check(s.get("if")):
			node = s.node
			break
	if label != "":
		if not await use(label): return
	var used := {}
	var guard := 0
	while guard < 120 and not over and not main.ui.stack.is_empty():
		guard += 1
		var nd: Dictionary = dlg.nodes[node]
		for t in nd.text: read_s += t.length() / 17.0
		for i in nd.text.size() - 1: await press("Videre")
		var opts := []
		for c in nd.get("choices", []):
			if Game.check(c.get("if")): opts.append(c)
		if opts.is_empty():
			if not nd.get("choices", []).is_empty(): fail("samtale uten svar: " + node)
			await press("Gå")
			break
		var best := {}
		var bs := -1e9
		for c in opts:
			var s := score(dlg, c, want, used, node)
			if s > bs:
				bs = s
				best = c
		used[node + best.text] = true
		if opt.has("prat"): say("PRAT", "%s: «%s» av %s (poeng %.0f)" % [node, best.text, opts.map(func(o): return o.text), bs])
		if not await press(best.text, true):
			fail("fant ikke svaret «%s» i %s" % [best.text, node])
			break
		if best.get("goto") == null or best.goto == "": break
		node = best.goto
	if guard >= 120: fail("samtale i ring: " + node)
	if not over: await frames(4)
	if not over: await clear_ui()

func score(dlg: Dictionary, c: Dictionary, want: String, used: Dictionary, node: String) -> float:
	var s := 0.0
	if used.has(node + c.text): s -= 50.0
	for e in c.get("do", []):
		if e.has("quest") and str(e.quest[0])[0] == "e": s += 60.0
		if e.has("ending"): return 1000.0 if e.ending == opt.get("end", "") else -1000.0
		if e.has("open") or e.has("hours"): s -= 40.0
		if e.has("quest") and opt.get("mode", "main") == "main" and not opt.has("only"): s -= 45.0
		elif e.has("quest"): s += 8.0
		if e.has("set"):
			s += 5.0
			if e.set == want: s += 60.0
			for k in PICK:
				if e.set == opt.get(k, PICK[k]): s += 70.0
	var g: Variant = c.get("goto")
	if g == null or g == "": s -= 20.0
	else:
		var end := leads(dlg, g, {})
		if end.has("ending:" + opt.get("end", "-")): s += 200.0
		elif end.keys().any(func(k): return k.begins_with("ending:")): s -= 300.0
		if want != "" and end.has(want): s += 15.0
		for k in PICK:
			if end.has(opt.get(k, PICK[k])): s += 14.0
	return s

func leads(dlg: Dictionary, id: String, seen: Dictionary) -> Dictionary:
	var out := {}
	if seen.has(id) or id in ["hub", "valg", "velg"] and seen.size() > 0: return out
	seen[id] = true
	var n: Dictionary = dlg.nodes.get(id, {})
	for e in n.get("do", []):
		if e.has("set"): out[e.set] = true
	for c in n.get("choices", []):
		if not Game.check(c.get("if")): continue
		for e in c.get("do", []):
			if e.has("set"): out[e.set] = true
			if e.has("ending"): out["ending:" + e.ending] = true
		if c.get("goto") != null: out.merge(leads(dlg, c.goto, seen))
	return out

func visit(id: String) -> void:
	var p := Data.one("pois", id)
	var c: Variant = p.get("if")
	if not main.world.poi_pos.has(id):
		fail("stedet finnes ikke ennå: " + id)
		return
	if c is Dictionary and c.has("time"): await until_night(c.time == "natt")
	if aborted: return
	var q: Vector3 = main.world.poi_pos[id]
	var lb: String = "Undersøk: " + p.name
	if p.has("island"):
		await go_island(p.island, q)
		if aborted: return
		if not await walk(q, 2.4, lb): return
	else:
		if not await sail(v2(q), 8.0 if p.type == "bottle" else 15.0): return
	if not Game.check(c):
		say("VENT", "vilkår ikke oppfylt ved " + id)
		return
	if not await use(lb): return
	for t in p.text: read_s += t.length() / 17.0
	var talk_id := ""
	for e in p.get("do", []):
		if e.has("talk"): talk_id = e.talk
	if talk_id != "":
		await press("Legg bort")
		await frames(6)
		await converse(Data.dialogue(talk_id), "")
	elif not over: await clear_ui()

# --- Forflytning -----------------------------------------------------------------
func pos() -> Vector2: return v2(main.boat.position if main.boat.active else main.walker.position)
func poi2(id: String) -> Vector2: return v2(main.world.poi_pos.get(id, Vector3(9999, 0, 9999)))
func v2(p: Vector3) -> Vector2: return Vector2(p.x, p.z)

func go_harbor(h: String) -> void:
	if here() == h: return
	var hb: Dictionary = main.world.harbors[h]
	var out := (v2(hb.tip) - v2(hb.center)).normalized()
	for k in 3:
		if not await sail(v2(hb.tip) + out * 14.0, 6.0) and aborted: return
		await wait(2.0)
		if await use("Legg til: " + hb.d.name): break
	await wait(2.0)
	if here() != h and not aborted: fail("kom ikke til kai i " + h)
	await upkeep_dock()

func upkeep_dock() -> void:
	if aborted or here() == "": return
	var srv: Array = Data.one("harbors", here()).services
	if srv.has("market") and Game.S.cargo.size() > 2: await service("market", sell)

func go_island(isl: String, target: Vector3) -> void:
	var d := Data.one("islands", isl)
	if main.walker.active and pos().distance_to(Vector2(d.x, d.z)) < d.radius * 1.5: return
	for h in main.world.harbors:
		if main.world.harbors[h].island == isl:
			await go_harbor(h)
			return
	# Uten havn: finn den nærmeste stranda båten kommer inn til.
	build_sea()
	var best := Vector2.INF
	var bd := 1e9
	var from := free_cell(v2(main.boat.position))
	for k in 72:
		var a := k * TAU / 72.0
		for r in range(int(d.radius * 0.5), int(d.radius * 1.9), 5):
			var q := Vector2(d.x, d.z) + Vector2.from_angle(a) * r
			if sea.is_point_solid(cell(q)): continue
			var q2 := centre(cell(q))
			if not main.world.spots.near(Vector3(q2.x, 0, q2.y), 16.0).is_empty(): continue    # der ville E bety å fiske
			var near := false
			for r2 in [8.0, 12.0, 16.0]:
				for j in 12:
					var o: Vector2 = q2 + Vector2.from_angle(j * TAU / 12.0) * r2
					var hh := Terrain.height(o.x, o.y)
					if hh > 0.5 and hh < 3.3 and Terrain.slope(o.x, o.y).length() < 0.9: near = true
			if near and q2.distance_to(v2(target)) < bd and not sea.get_id_path(from, cell(q)).is_empty():
				bd = q2.distance_to(v2(target))
				best = q2
			break
	if best == Vector2.INF:
		fail("ingen landingsplass på " + isl)
		skip_stage()
		return
	if not await sail(best, 5.0) and aborted: return
	for i in 40:
		if await use("Gå i land"): return
		await wait(0.5)
	fail("kom ikke i land på %s, fikk «%s»" % [isl, "" if main.use.is_empty() else main.use.label.call()])

func skip_stage() -> void: aborted = true

func board() -> bool:
	if main.boat.active: return true
	var b := v2(main.boat.position)
	for id in main.world.harbors:
		var h: Dictionary = main.world.harbors[id]
		if v2(h.berth).distance_to(b) < 3.0: 
			if not await walk(h.deck, 1.5, "Gå om bord"): return false
			return await use("Gå om bord")
	if not await walk(main.boat.position, 4.0, "Gå om bord"): return false
	return await use("Gå om bord")

func cell(p: Vector2) -> Vector2i: return Vector2i(clampi(roundi((p.x + 1530.0) / SC), 0, 306), clampi(roundi((p.y + 1530.0) / SC), 0, 306))
func centre(c: Vector2i) -> Vector2: return Vector2(c.x * SC - 1530.0, c.y * SC - 1530.0)

func build_sea() -> void:
	if sea != null and sea_isles == Terrain.isl.size(): return
	sea_isles = Terrain.isl.size()
	sea = AStarGrid2D.new()
	sea.region = Rect2i(0, 0, 307, 307)
	sea.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	sea.update()
	for j in 307:
		for i in 307:
			var p := centre(Vector2i(i, j))
			if Terrain.quick(p.x, p.y) > -8.0:
				var top := -99.0
				for o in [Vector2.ZERO, Vector2(5, 0), Vector2(-5, 0), Vector2(0, 5), Vector2(0, -5)]: top = maxf(top, Terrain.height(p.x + o.x, p.y + o.y))
				if top > -1.5: sea.set_point_solid(Vector2i(i, j))
				elif top > -3.0: sea.set_point_weight_scale(Vector2i(i, j), 2.0)
	for o in main.world.obstacles:
		var r: float = o[1] + 5.0
		for j in range(-3, 4):
			for i in range(-3, 4):
				var c := cell(o[0]) + Vector2i(i, j)
				if sea.is_in_boundsv(c) and centre(c).distance_to(o[0]) < r: sea.set_point_solid(c)

## Kan båten komme til alle kaier og alle funnsteder til havs?
func routes() -> void:
	build_sea()
	var home: Vector3 = main.world.harbors["vardhamna"].berth
	var a := free_cell(Vector2(home.x, home.z))
	var to := {}
	for h in main.world.harbors: to["kai " + h] = main.world.harbors[h].berth
	for q in Data.list("pois"):
		if q.has("x"): to["funn " + q.id] = Vector3(q.x, 0, q.z)
	var ok := 0
	for k in to:
		var p := Vector2(to[k].x, to[k].z)
		var c := free_cell(p)
		if sea.get_id_path(a, c).is_empty(): print("FAIL ingen seilas til ", k, " ", p)
		elif centre(c).distance_to(p) > 25.0: print("FAIL for grunt ved ", k, " ", p, " nærmest ", centre(c))
		else: ok += 1
	print("OK   " if ok == to.size() else "FAIL ", "seilas: %d av %d" % [ok, to.size()])

func free_cell(p: Vector2) -> Vector2i:
	var c := cell(p)
	if not sea.is_point_solid(c): return c
	var best := c
	var bd := 1e9
	for j in range(-6, 7):
		for i in range(-6, 7):
			var q := c + Vector2i(i, j)
			if sea.is_in_boundsv(q) and not sea.is_point_solid(q) and centre(q).distance_to(p) < bd:
				bd = centre(q).distance_to(p)
				best = q
	return best

func sail(to: Vector2, near: float) -> bool:
	if not await board():
		if not aborted: fail("kom ikke om bord")
		return false
	if pos().distance_to(to) < near: return true
	build_sea()
	for k in 5:
		if await _sail_path(to, near): return true
		if aborted: return false
		# Står fast: bakk ut og prøv på nytt.
		main.boat._gear(0)
		key("left", k % 2 == 0)
		await wait(5.0)
		key("left", false)
		main.boat._gear(1)
	fail("båten sitter fast på veg til %s fra %s" % [to, pos()])
	return false

func _sail_path(to: Vector2, near: float) -> bool:
	var goal := free_cell(to)
	var path := sea.get_point_path(free_cell(pos()), goal)
	if path.is_empty():
		fail("ingen seilas fra %s til %s" % [pos(), to])
		return false
	var pts := []
	for p in path: pts.append(p + Vector2(-1530, -1530) if sea.cell_size == Vector2(SC, SC) else p * SC + Vector2(-1530, -1530))
	if centre(goal).distance_to(to) < 12.0 and not sea.is_point_solid(cell(to)): pts.append(to)
	var i := 0
	var t := 0.0
	var mark := pos()
	var mark_t := 0.0
	while true:
		await frames(1)
		if aborted or not main.boat.active:
			release()
			return false
		if not main.ui.stack.is_empty(): await clear_ui()
		t += 1.0 / 60.0
		var me := pos()
		var left := me.distance_to(pts[-1])
		if me.distance_to(to) < near or left < 3.0: break
		while i < pts.size() - 1 and (me.distance_to(pts[i]) < 14.0 or clear_line(me, pts[i + 1])): i += 1
		var v: Vector2 = pts[i] - me
		var e := wrapf(atan2(-v.x, -v.y) - main.boat.rotation.y, -PI, PI)
		key("left", e > 0.05)
		key("right", e < -0.05)
		var sp: float = main.boat.speed()
		var g := 4
		if absf(e) > 1.0 and v.length() < 40.0: g = 2
		if left < 12.0 + sp * sp * 0.75: g = 2 if sp < 2.2 else 1
		main.boat._gear(g)
		if Game.is_night() != main.boat.lamp_on and int(t * 60) % 60 == 0: await tap("lamp")
		if main.world.threats.has("follower") and main.world.threats.danger > 0.5 and main.world.threats.horn_cd <= 0.0: await tap("horn")
		if t - mark_t > 14.0:
			if me.distance_to(mark) < 5.0:
				release()
				return false
			mark = me
			mark_t = t
	release()
	main.boat._gear(1)
	for k in 600:
		if absf(main.boat.speed()) < 1.5: break
		if main.boat.speed() > 2.0 and pos().distance_to(to) > near * 0.3: main.boat._gear(1)
		else: main.boat._gear(0)
		await frames(1)
	main.boat._gear(1)
	return pos().distance_to(to) < near + 9.0 or near < 6.0

func clear_line(a: Vector2, b: Vector2) -> bool:
	var n := int(a.distance_to(b) / 5.0) + 1
	if n > 60: return false
	for k in n + 1:
		var c := cell(a.lerp(b, k / float(n)))
		if sea.is_point_solid(c) or sea.get_point_weight_scale(c) > 1.5: return false
	return true

# --- Til fots ----------------------------------------------------------------------
const LC := 2.0
## Gangnett med høyder: kaia kan bare nås fra enden, ikke fra fjæra ved siden av.
func land_grid(id: String) -> Dictionary:
	if land.has(id): return land[id]
	var b: Dictionary = Terrain.isl[id]
	var n := int((b.n - 1) * 4.0 / LC)
	var g := AStar2D.new()
	g.reserve_space(n * n)
	var ys := PackedFloat32Array()
	ys.resize(n * n)
	ys.fill(-99.0)
	var space: PhysicsDirectSpaceState3D = main.walker.get_world_3d().direct_space_state
	var sh := PhysicsShapeQueryParameters3D.new()
	var sp := SphereShape3D.new()
	sp.radius = 0.45
	sh.shape = sp
	sh.exclude = [main.walker.get_rid()]
	for j in n:
		for i in n:
			var x: float = b.ox + i * LC
			var z: float = b.oz + j * LC
			var h := Terrain.height(x, z)
			var k := j * n + i
			if h < -9.0: continue
			if h < 0.35 or on_pier(id, Vector2(x, z), h): continue
			var free := true
			var bru: bool = Terrain.isl[id].vann.klopper.any(func(q): return Vector2(q[0] - x, q[2] - z).length() < 3.9)
			# Den øverste kula når like høyt som hodet, så vi ikke går inn under et lavt takskjegg.
			for up in [0.62, 1.2, 0.5, 1.45]:
				sp.radius = 0.35 if up in [0.5, 1.45] else 0.45
				sh.transform = Transform3D(Basis(), Vector3(x, h + up, z))
				if not bru and not space.intersect_shape(sh, 1).is_empty(): free = false
			if not free: continue
			ys[k] = h
	for t in main.world.trunks:
		var ci := roundi((t[0].x - b.ox) / LC)
		var cj := roundi((t[0].y - b.oz) / LC)
		for j in range(maxi(cj - 1, 0), mini(cj + 2, n)):
			for i in range(maxi(ci - 1, 0), mini(ci + 2, n)):
				if Vector2(b.ox + i * LC, b.oz + j * LC).distance_to(t[0]) < t[1] + 0.45: ys[j * n + i] = -99.0
	for j in n:
		for i in n:
			var k := j * n + i
			if ys[k] < -50.0: continue
			var x: float = b.ox + i * LC
			var z: float = b.oz + j * LC
			g.add_point(k, Vector2(x, z), 1.0 if Terrain.on_trail(id, x, z) else 1.6 + minf(20.0, Terrain.slope(x, z).length() ** 2 * 12.0))
			for o in [[-1, 0], [0, -1], [-1, -1], [1, -1]]:
				var i2: int = i + o[0]
				var j2: int = j + o[1]
				if i2 < 0 or j2 < 0 or i2 >= n: continue
				var k2 := j2 * n + i2
				if ys[k2] < -50.0: continue
				if o[0] != 0 and o[1] != 0 and (ys[j * n + i2] < -50.0 or ys[j2 * n + i] < -50.0): continue
				if absf(ys[k] - ys[k2]) > 2.2: continue
				if _vegg(space, Vector3(x, ys[k], z), Vector3(b.ox + i2 * LC, ys[k2], b.oz + j2 * LC)): continue
				g.connect_points(k, k2)
	# Kaia går vi midt på, fra plassen og ut.
	var next := n * n
	for h in main.world.harbors.values():
		if h.island != id: continue
		var c := v2(h.center)
		var o := (v2(h.tip) - c).normalized()
		var last := -1
		for s in range(0, int(v2(h.deck).distance_to(c)) + 1):
			var p := c + o * s
			if not on_pier(id, p, Terrain.height(p.x, p.y)): continue
			if last < 0: last = g.get_closest_point(p - o)
			g.add_point(next, p, 0.8)
			g.connect_points(last, next)
			last = next
			next += 1
	land[id] = {"g": g, "n": n}
	return land[id]

## Husene er hule, så et punkt inne i et hus kan se ledig ut. Da er det veggen mellom punktene som stenger.
func _vegg(space: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3) -> bool:
	for up in [0.9, 1.6]:
		if not space.intersect_ray(PhysicsRayQueryParameters3D.create(a + Vector3.UP * up, b + Vector3.UP * up, 1, [main.walker.get_rid()])).is_empty(): return true
	return false

func on_pier(id: String, p: Vector2, h: float) -> bool:
	if h > 1.3: return false
	for hb in main.world.harbors.values():
		if hb.island != id: continue
		var o := (v2(hb.tip) - v2(hb.center)).normalized()
		var r := p - v2(hb.center)
		if r.dot(o) > 0.0 and absf(r.dot(o.orthogonal())) < 2.6: return true
	return false

## Nærmeste punkt vi faktisk står på. Under kaia er det fjæra som gjelder.
func foot_node(l: Dictionary) -> int:
	var g: AStar2D = l.g
	var k := g.get_closest_point(pos())
	if k < l.n * l.n or main.walker.position.y > 0.9: return k
	var off := []
	for i in range(l.n * l.n, l.n * l.n + 200):
		if g.has_point(i) and not g.is_point_disabled(i):
			g.set_point_disabled(i)
			off.append(i)
	k = g.get_closest_point(pos())
	for i in off: g.set_point_disabled(i, false)
	return k

func walk(to: Vector3, near: float, label: String) -> bool:
	if not main.walker.active: return false
	var isl := ""
	for id in Terrain.isl:
		var d: Dictionary = Terrain.isl[id].d
		if Vector2(d.x, d.z).distance_to(v2(to)) < d.radius * 1.75 + 60.0: isl = id
	if isl == "": return false
	var l := land_grid(isl)
	var t := 0.0
	key("run", true)
	for k in 6:
		to = where_now(label, to)
		var path: PackedVector2Array = l.g.get_point_path(foot_node(l), l.g.get_closest_point(v2(to)))
		if path.is_empty():
			release()
			var naer := []
			for q in l.g.get_point_ids():
				if l.g.get_point_position(q).distance_to(v2(to)) < 60.0 and not l.g.get_id_path(q, foot_node(l)).is_empty(): naer.append([l.g.get_point_position(q).distance_to(v2(to)), l.g.get_point_position(q)])
			naer.sort()
			# Målet kan ligge i ei lita lomme i rutenettet, bak en vegg eller nedi fjæra. Da går vi så nær det går an. Om det er nær nok, avgjør hits_label.
			if not naer.is_empty() and naer[0][0] < 22.0: path = l.g.get_point_path(foot_node(l), l.g.get_closest_point(naer[0][1]))
		if path.is_empty():
			fail("ingen veg til fots på %s fra %s til %s (%s)" % [isl, pos(), v2(to), label])
			return false
		var pts := []
		pts.assign(Array(path))
		pts.append(v2(to))
		var i := 0
		var mark := pos()
		var mt := t
		var stuck := false
		while not stuck:
			var me := pos()
			if hits_label(label, to, near):
				release()
				await frames(10)
				return true
			while i < pts.size() - 1 and me.distance_to(pts[i]) < 0.7: i += 1
			var v: Vector2 = pts[i] - me
			main.rig.yaw = atan2(-v.x, -v.y)
			key("fwd", true)
			await frames(1)
			if aborted:
				release()
				return false
			if not main.ui.stack.is_empty(): await clear_ui()
			t += 1.0 / 60.0
			if t - mt > 2.5:
				stuck = pos().distance_to(mark) < 1.0 or v2(where_now(label, to)).distance_to(v2(to)) > 1.5
				mark = pos()
				mt = t
			if t > 260.0: stuck = true
		if opt.has("v"):
			var w: Walker = main.walker
			var col := []
			for ci in w.get_slide_collision_count(): col.append([w.get_slide_collision(ci).get_position(), w.get_slide_collision(ci).get_normal()])
			say("STUSS", "%s bakke %.2f fart %s mot %s kollisjon %s gulv %s" % [w.position, w.ground(), w.velocity, pts[i], col, w.is_on_floor()])
		# Klem deg løs sidelengs, som en spiller ville gjort.
		main.rig.yaw += [1.6, -1.6, 2.6, -2.6, 3.1, 0.8][k]
		await wait(0.8)
	release()
	fail("kom ikke fram til fots: %s, står i %s, skulle til %s" % [label, pos(), v2(to)])
	return false

## Folk har dagsrutiner og kan ha gått siden vi la i vei. Finn dem der de er nå.
func where_now(label: String, to: Vector3) -> Vector3:
	var best := to
	var bd := 90.0
	for u in main.world.uses:
		if not u.foot or u.label.call() != label: continue
		var d := v2(u.pos).distance_to(v2(to))
		if d < bd:
			bd = d
			best = u.pos
	return best

func hits_label(label: String, to: Vector3, _near: float) -> bool:
	if opt.has("gang") and pos().distance_to(v2(to)) < 2.4: return true
	return not main.use.is_empty() and main.use.label.call().begins_with(label)

# --- Taster og knapper --------------------------------------------------------------
func key(a: String, on: bool) -> void:
	if on == Input.is_action_pressed(a): return
	if on: Input.action_press(a)
	else: Input.action_release(a)
	if a == "reel":
		var e := InputEventAction.new()
		e.action = a
		e.pressed = on
		Input.parse_input_event(e)

func tap(a: String) -> void:
	for on in [true, false]:
		var e := InputEventAction.new()
		e.action = a
		e.pressed = on
		Input.parse_input_event(e)
		await frames(2)

func release() -> void:
	for k in ["fwd", "back", "left", "right", "run", "reel"]: key(k, false)

func frames(n: int) -> void:
	for i in n: await get_tree().process_frame

func wait(s: float) -> void: await frames(int(s * 60.0))

func use(label: String) -> bool:
	for i in 90:
		if aborted: return false
		if not main.use.is_empty() and main.use.label.call().begins_with(label): break
		await frames(1)
	if main.use.is_empty() or not main.use.label.call().begins_with(label):
		if label != "Gå i land": say("BRUK", "ventet «%s», fikk «%s»" % [label, "" if main.use.is_empty() else main.use.label.call()])
		return false
	await tap("use")
	await frames(3)
	return true

func buttons(n: Node, out: Array) -> Array:
	if n is Button and not n.is_queued_for_deletion(): out.append(n)
	for c in n.get_children(): buttons(c, out)
	return out

func press(text: String, exact := false) -> bool:
	await frames(2)
	if main.ui.stack.is_empty(): return false
	for b in buttons(main.ui.stack[-1], []):
		if (b.text == text if exact else b.text.begins_with(text)) and not b.disabled:
			b.pressed.emit()
			# I samtaler viser første trykk hele teksten.
			if is_instance_valid(b) and b.is_inside_tree() and not b.is_queued_for_deletion() and not main.ui.stack.is_empty() and main.ui.stack[-1].has_meta("locked"): b.pressed.emit()
			await frames(2)
			return true
	return false

func clear_ui() -> void:
	var g := 0
	while not main.ui.stack.is_empty() and g < 40 and not over:
		g += 1
		var bs := buttons(main.ui.stack[-1], [])
		var hit := false
		for b in bs:
			if b.text in ["Legg bort", "Legg den i rommet", "Slipp den ut", "Ferdig", "Lukk", "Gå", "Ikke nå", "Ha det."]:
				b.pressed.emit()
				hit = true
				break
		if not hit and bs.size() > 0: bs[-1].pressed.emit()
		await frames(3)
	if g >= 40 and not over: fail("får ikke lukket skjermbildet")
