extends Node
## Prøver monstrene, nattfarene og kreftene. Brukes av tools/scenarier/skrekk_*.txt.
var dv: Node
var main: Node
var T: Threats
const SEA := Vector3(-430, 0, -820)

func ok(b: bool, s: String) -> void: print("OK   " if b else "FAIL ", s)

func secs(s: float) -> void:
	for i in int(s * 60): await get_tree().process_frame

func reset(foot := false) -> void:
	T = main.world.threats
	main.ui.close_all()
	T.clear()
	T.wait = 9999.0
	T.horn_cd = 0.0
	T.powers.cool.clear()
	Game.S.flags["terna_faatt"] = true
	Game.S.hour = 22.0
	Game.S.day = 3
	Game.S.sanity = 100.0
	Game.S.hull = 100.0
	Game.S.measured = 0.0
	Game.S.cargo = []
	main.boat.lamp_on = false
	main.walker.lamp_on = false
	Input.action_release("fwd")
	if foot:
		main._foot(main.world.poi_pos.merke_klokk + Vector3(6, 0.6, 8), 0.0)
		T.land._wait = 9999.0
	else:
		main._sail()
		main.boat.place(SEA, 2.6)
	await secs(0.5)

func one(id: String) -> Dictionary:
	# Noen trenger flere forsøk for å finne plass.
	for i in 30:
		T._spawn(id)
		if T.has(id): return T.active[-1]
	ok(false, id + " fikk ikke plass")
	return {}

# --- Til havs ------------------------------------------------------------------------------
func sea() -> void:
	await reset()
	Game.add_fish(Game.make_fish("sei"))
	main.boat.lamp_on = true
	var a := one("draug")
	await secs(35.0)
	var q: float = a.n.position.distance_to(main.boat.position)
	ok(q > 12.0 and q < 30.0 and Game.S.cargo.size() == 1, "lykta holder draugen ute, %.0f m" % q)
	main.boat.lamp_on = false
	await secs(12.0)
	ok(Game.S.cargo.is_empty(), "uten lykt tar draugen fisken")
	ok(Game.S.notes.has("n_b_draug"), "notatet om draugen er skrevet")

	await reset()
	a = one("klynger")
	await secs(9.0)
	ok(a.hands.all(func(h): return h.on > 0.0), "hendene er om bord")
	T.horn()
	await secs(0.2)
	ok(a.hands.filter(func(h): return h.off >= 0.0).size() == 2, "tåkeluren løsner to")
	main.boat._gear(4)
	Input.action_press("left")
	await secs(14.0)
	Input.action_release("left")
	ok(not T.has("klynger"), "hard sving løsner resten, skrog %.0f" % Game.S.hull)

	await reset()
	a = one("blindhval")
	var h0: float = Game.S.hull
	await secs(62.0)
	ok(Game.S.hull == h0 and not T.has("blindhval"), "stille båt slipper unna blindhvalen")

func sea2() -> void:
	await reset()
	var a := one("blindhval")
	main.boat._gear(4)
	await secs(45.0)
	ok(a.heard > 3.0, "blindhvalen hører maskinen, skrog %.0f" % Game.S.hull)

	await reset()
	a = one("sluk")
	main.boat.place(a.n.position + Vector3(12, 0, 0), 0.0)
	await secs(50.0)
	ok(Game.S.hull > 60.0 and Game.S.hull < 95.0 and not T.has("sluk") and main.boat.active, "sluket spytter ut båten, skrog %.0f" % Game.S.hull)

	await reset()
	a = one("sluk")
	await secs(8.0)
	main.boat.place(a.n.position + Vector3(30, 0, 0), -PI / 2)
	main.boat._gear(4)
	await secs(12.0)
	var out: Vector3 = main.boat.position - a.n.position
	ok(out.length() > 40.0, "startmotoren klarer seg ut fra kanten, %.0f m" % out.length())

func sea3() -> void:
	await reset()
	var a := {}
	for i in 60:
		a = one("agn")
		if a.is_empty() or not a.real: break
		T.clear()
	main.boat.place(a.n.position + Vector3(4, 0, 4), 0.0)
	await secs(9.0)
	ok(Game.S.hull < 90.0 and Game.S.hull > 55.0 and main.boat.active, "kjeften biter og slipper, skrog %.0f" % Game.S.hull)

	await reset()
	for i in 60:
		a = one("agn")
		if a.is_empty() or a.real: break
		T.clear()
	var kr: int = Game.S.money
	main.boat.place(a.n.position + Vector3(4, 0, 4), 0.0)
	await secs(1.0)
	ok(Game.S.money > kr and Game.S.hull == 100.0, "et ekte menneske kan reddes")

	await reset()
	for id in Deep.IDS:
		one(id)
		await secs(1.0)
		T.clear()
	ok(T.active.is_empty(), "alt ryddes bort")

# --- Til fots ------------------------------------------------------------------------------
func land() -> void:
	await reset(true)
	var L: Nightfolk = T.land
	var me: Vector3 = main.walker.position
	L.spawn("landmaaler", me + Vector3(-10, 0, -8))
	var a: Dictionary = L.out[0]
	main.walker.lamp_on = true
	for i in 60:
		if Game.S.measured > 5.0: break
		await secs(0.5)
	ok(a.state != "gaar" and Game.S.measured > 5.0, "landmåleren ser lykta og måler deg, målt %.0f" % Game.S.measured)

	await reset(true)
	L.spawn("landmaaler", main.walker.position + Vector3(-22, 0, -14))
	a = L.out[0]
	a.goal = a.n.position
	await secs(4.0)
	ok(a.state == "gaar", "i mørket og i ro blir du ikke sett på avstand")

	await reset(true)
	main.walker.lamp_on = true
	L.spawn("gast", main.walker.position + Vector3(-5, 0, 4))
	await secs(10.0)
	ok(Game.S.sanity > 90.0, "lykta holder gasten unna")
	main.walker.lamp_on = false
	L.dark_t = 0.0
	await secs(9.0)
	ok(Game.S.sanity < 90.0, "gasten tar den som slukker, forstand %.0f" % Game.S.sanity)

	await reset(true)
	L.spawn("hender")
	await secs(1.0)
	me = main.walker.position
	Input.action_press("fwd")
	await secs(5.0)
	Input.action_release("fwd")
	ok(main.walker.position.distance_to(me) > 2.3 and Game.S.sanity > 80.0, "du kan gå deg løs fra hendene, %.1f m, forstand %.0f" % [main.walker.position.distance_to(me), Game.S.sanity])

	# Trygge steder
	await reset(true)
	var tv := Data.one("islands", "taravaeret")
	main._foot(Vector3(tv.x, Terrain.height(tv.x, tv.z) + 0.3, tv.z), 0.0)
	await secs(0.3)
	ok(not L.allowed(), "ingenting henter noen på Taraværet")

# --- Kreftene --------------------------------------------------------------------------------
func powers() -> void:
	await reset()
	var P: Powers = T.powers
	ok(not P.cast("lodd"), "kan ikke bruke en kraft du ikke har")
	# Alle steinene, slik de gis i spillet.
	for p in Data.list("pois"):
		if p.get("model", "") == "merkestein":
			main._poi(p)
			await secs(0.1)
			main.ui.close_all()
			ok(Terrain.on_trail(p.island, main.world.poi_pos[p.id].x, main.world.poi_pos[p.id].z) or range(24).any(func(k): return Terrain.on_trail(p.island, main.world.poi_pos[p.id].x + cos(k) * 5.0, main.world.poi_pos[p.id].z + sin(k) * 5.0)), "sti til " + p.id)
	ok(P.known().size() == 6, "alle seks lært")
	ok(Game.S.quests.get("k01", "") == "s2", "oppdraget går videre til Lyktekona")
	await dv._do("press power")
	await secs(0.1)
	ok(main.ui.stack.size() == 1, "Q åpner vinduet")
	main.ui.close_all()
	for p in Data.list("powers"):
		await reset()
		if p.id in ["stille", "navn"]: one("draug")
		await secs(1.0)
		if p.id == "hender": main.boat._gear(4)
		var before: float = Game.S.sanity
		ok(P.cast(p.id) and Game.S.sanity <= before - p.sanity + 0.5 and Game.S.measured >= p.measure - 0.5, "%s koster %d og måler %d" % [p.name, p.sanity, p.measure])
		ok(not P.cast(p.id), p.name + " må hvile")
		await secs(6.0)
		match p.id:
			"hender": ok(main.boat.speed() > Game.up("engine") + 2.0, "hendene skyver, %.1f m/s" % main.boat.speed())
			"stille", "navn": ok(T.active.is_empty(), p.name + " senker det som er ute")
			"kall": ok(not main.world.spots.near(main.boat.position).is_empty() and P.lure > 0.4, "fisken kom")
			"blankt": ok(T.hidden(), "du er skjult")
			"lodd": ok(P.found.size() > 1, "loddet viser %d ting" % P.found.size())
		await secs(p.secs)
		ok(not P.on(p.id), p.name + " tar slutt")
	ok(main.boat.model.find_children("*", "MeshInstance3D", true, false).all(func(m): return m.material_override == null), "båten får utseendet tilbake")
	await reset()
	Game.S.money = 400
	P.measure(100.0)
	await secs(0.5)
	ok(Game.S.measured < 60.0 and Game.S.money == 340 and Game.S.notes.has("n_oppgjor"), "fullt mål gir oppgjør")
	Game.S.day += 2
	await secs(0.2)
	ok(Game.S.measured < 30.0, "målet synker for hver dag, nå %.0f" % Game.S.measured)
	Game.apply([{"set": "k_slipp"}])
	await secs(0.2)
	ok(Game.S.quests.get("k01", "") == "done" and Game.S.measured == 0.0, "oppdraget kan fullføres")
	# Gammel lagring uten de nye feltene
	Game.S.erase("measured")
	main.save_now()
	Game.load_slot(Game.slot)
	await secs(0.3)
	ok(P.measured() == 0.0, "gamle lagringer virker")
