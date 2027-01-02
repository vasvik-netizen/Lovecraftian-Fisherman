extends Node
## Spiller teiner, trål, vrak og sideoppdraget med vanlige taster, slik en spiller ville gjort. Brukes av tools/scenarier/sjo_*.txt.
var dv: Node
var main: Node

func ok(b: bool, s: String) -> void: print("OK   " if b else "FAIL ", s)

func frames(n: int) -> void:
	for i in n: await get_tree().process_frame

func press(a: String) -> void: await dv._do("press " + a)

func hold(a: String, on: bool) -> void:
	if on: Input.action_press(a)
	else: Input.action_release(a)

## Trykker knappen som begynner med teksten.
func click(t: String) -> bool:
	if main.ui.stack.is_empty(): return false
	for b in main.ui.stack[-1].find_children("*", "Button", true, false):
		if b.text.begins_with(t) and not b.disabled:
			b.pressed.emit()
			await frames(3)
			return true
	ok(false, "fant ikke knappen " + t)
	return false

func open_water(lo: float, hi: float) -> Vector3:
	for i in 4000:
		var a := i * 0.37
		var q := Vector2(0, 900) + Vector2.from_angle(a) * (60.0 + i * 0.3)
		var d := -Terrain.quick(q.x, q.y)
		if d > lo and d < hi and main.world.gear._free(q, 30.0) and main.world.gear.site_near(Vector3(q.x, 0, q.y), 40.0).is_empty(): return Vector3(q.x, 0, q.y)
	return Vector3.ZERO

func at(p: Vector3, yaw := 0.6) -> void:
	main.boat.place(p, yaw)
	main.rig.set_mode("boat3")
	await frames(30)

# --- Teiner -----------------------------------------------------------------------------
func pots() -> void:
	Game.give("teine", 3)
	Game.give("sei", 1)
	var p := open_water(10.0, 24.0)
	await at(p)
	await press("gear")
	ok(main.ui.stack.size() == 1, "redskapskassa åpnes")
	await frames(3)
	await dv._do("shot redskap")
	await click("Sett ei teine")
	await frames(3)
	await dv._do("shot egn")
	await click("Sei")
	ok(Game.S.pots.size() == 1 and Game.count("teine") == 2 and Game.count("sei") == 0, "teina er satt med egn")
	await frames(20)
	await press("gear")
	ok(main.world.gear.pot_block() != "", "to teiner kan ikke stå oppå hverandre")
	main.ui.close_all()
	Game.pass_time(23.0)
	main.world.sky.snap()
	await frames(20)
	ok(not main.use.is_empty() and main.use.label.call().begins_with("Trekk"), "kan trekke teina")
	await dv._do("shot teine_blaase")
	await press("use")
	ok(main.ui.hauling.on, "trekking starter")
	await haul_pot("teine_trekk")
	ok(Game.count("teine") == 3, "teina er om bord igjen")
	ok(main.ui.stack.size() == 1, "fangsten vises")
	await frames(5)
	await dv._do("shot teine_fangst")
	await click("Ta med alt")
	var n: int = Game.S.cargo.size()
	main.ui.close_all()
	main.world.gear.hang("")
	ok(n > 0, "fangst i rommet: %d" % n)
	# Gjennomsnitt over mange, for balansen.
	for z in [[4.0, 8.0], [10.0, 24.0], [30.0, 55.0], [65.0, 110.0]]:
		var q := Vector3.ZERO
		for i in 6000:
			var c := Vector2(randf_range(-1400, 1400), randf_range(-1400, 1400))
			var d := -Terrain.quick(c.x, c.y)
			if d > z[0] and d < z[1]:
				q = Vector3(c.x, 0, c.y)
				break
		var sum := 0
		for i in 200:
			for f in main.world.gear.pot_catch({"x": q.x, "z": q.z, "t": Game.now() - 12.0, "bait": "sei"}): sum += Game.fish_price(f)
		print("INFO teine %d-%d m, 12 timer med egn: %.0f kr" % [z[0], z[1], sum / 200.0])

func stats() -> void:
	var kinds := {}
	for s in main.world.gear.sites: kinds[s.kind] = kinds.get(s.kind, 0) + 1
	print("INFO vrak per type ", kinds)
	var hits := 0
	var runs := 0
	var was := false
	for k in 40:
		for i in 1000:
			var r := Gear.rock(-900.0 + i, -780.0 + k * 40.0)
			if r and not was: runs += 1
			was = r
			hits += int(r)
	print("INFO stein: %.1f %% av bunnen, én per %.0f m" % [hits / 400.0, 40000.0 / maxf(1.0, runs)])

func haul_pot(shot := "") -> void:
	var h: Hauling = main.ui.hauling
	var g := 0
	var shown := false
	while h.on and g < 6000:
		g += 1
		await get_tree().process_frame
		if not shown and h.rope < 0.7 and shot != "":
			shown = true
			await dv._do("shot " + shot)
		if h.on and absf(wrapf(h.needle - h.zone, -PI, PI)) < 0.12: await press("reel")
	print("INFO trekking tok %.0f s" % (g / 60.0))

# --- Sideoppdraget ---------------------------------------------------------------------------
func extra() -> void:
	Game.give("teine", 3)
	var p := open_water(12.0, 24.0)
	for i in 2:
		await at(p + Vector3(i * 26.0, 0, 0))
		main.world.gear.set_pot("")
		await frames(5)
	main.ui.close_all()
	ok(Game.S.pots.size() == 2, "to teiner ute")
	for i in [1, 2, 3]:
		Game.S.hour = 23.0
		Game.S.day += 1
		main.world.sky.snap()
		await at(p + Vector3(0, 0, 60))
		main.world.gear.spawn_extra()
		var ph: Array = Game.S.pots.filter(func(x): return x.get("ph", false))
		ok(ph.size() == 1, "ekstra blåse %d" % i)
		if ph.is_empty(): return
		await at(Vector3(ph[0].x + 5.0, 0, ph[0].z))
		await frames(40)
		ok(Game.S.quests.has("t01"), "oppdraget er i gang")
		if i == 1: await dv._do("shot ekstra_blaase")
		await press("use")
		await haul_pot("ekstra_trekk" if i == 3 else "")
		await frames(5)
		if i != 2: await dv._do("shot ekstra_%d" % i)
		await click("Legg bort")
		if i < 3:
			await frames(3)
			await click("Resten går")
		await frames(10)
		main.ui.close_all()
		ok(Game.S.quests["t01"] == "s%d" % (i + 1), "steg %s" % Game.S.quests["t01"])
	var q: Vector3 = main.world.poi_pos["larsgrunnen"]
	await at(q + Vector3(8, 0, 0))
	await frames(40)
	ok(not main.use.is_empty(), "Larsgrunnen kan brukes")
	await press("use")
	await frames(3)
	await click("Legg bort")
	await frames(40)
	main.ui.close_all()
	ok(Game.S.quests["t01"] == "done", "oppdraget er fullført")

# --- Trål -------------------------------------------------------------------------------------
func trawl() -> void:
	Game.S.upgrades["trawl"] = 1
	var g: Gear = main.world.gear
	var p := open_water(18.0, 40.0)
	await at(p, 1.0)
	await press("gear")
	await frames(2)
	await click("Slipp trålen")
	ok(not g.trawl.is_empty(), "trålen er ute")
	g.trawl.next_pull = 9999.0
	# Følger kart og løfter over stein, slik panelet viser dem.
	main.boat._gear(3)
	var t := 0.0
	var snags := 0
	var shot := 0
	while t < 110.0 and not g.trawl.is_empty():
		await get_tree().process_frame
		t += 1.0 / 60.0
		if g.trawl.is_empty(): break
		var b: Boat = main.boat
		_steer(b)
		var dir: Vector3 = (b.position - g.trawl.p).normalized()
		var soon := false
		for s in [1.0, 2.5, 4.0]:
			var c: Vector3 = g.trawl.p + dir * s
			if Gear.rock(c.x, c.z): soon = true
		hold("reel", soon and g.trawl.state == "ute")
		if g.trawl.state == "hekta":
			if snags == 0 and shot < 9:
				shot = 9
				await dv._do("shot traal_bunntak")
			b._gear(0)
		elif b.gear == 0:
			snags += 1
			b._gear(3)
		if shot == 0 and t > 20.0 and Gear.rock(b.position.x + dir.x * 12.0, b.position.z + dir.z * 12.0):
			shot = 1
			await dv._do("shot traal")
	hold("reel", false)
	hold("left", false)
	hold("right", false)
	if g.trawl.is_empty():
		ok(false, "trålen røk")
		return
	print("INFO trål 110 s: %d i posen, %d bunntak" % [g.trawl.bag.size(), snags])
	ok(g.trawl.bag.size() > 0, "trålen fisker")
	# Bunntak med vilje, løst med bakk.
	g.trawl.state = "hekta"
	g.trawl.ten = 0.35
	main.boat._gear(0)
	await frames(200)
	ok(g.trawl.get("state", "") == "ute", "bakk løser bunntaket")
	main.boat._gear(1)
	await press("use")
	await frames(420)
	ok(g.trawl.is_empty() and main.ui.stack.size() == 1, "posen er på dekk")
	await dv._do("shot traal_fangst")
	await click("Ta med alt")
	main.ui.close_all()
	g.hang("")

func _steer(b: Boat) -> void:
	# Holder seg på passe djup ved å svinge mot der bunnen er riktig.
	var best := 0.0
	var bs := 1e9
	for a in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		var y: float = b.rotation.y + a
		var s := absf(a) * 3.0
		for r in [30.0, 60.0, 90.0]:
			var q: Vector3 = b.position + Vector3(-sin(y), 0, -cos(y)) * r
			s += absf(-Terrain.quick(q.x, q.z) - 28.0)
			if not main.world.gear._free(Vector2(q.x, q.z), 10.0): s += 60.0
		if s < bs:
			bs = s
			best = a
	hold("left", best > 0.2)
	hold("right", best < -0.2)

func grab() -> void:
	Game.S.upgrades["trawl"] = 2
	Game.S.hour = 23.5
	main.world.sky.snap()
	var g: Gear = main.world.gear
	await at(open_water(40.0, 80.0), 2.0)
	g.shoot()
	main.boat._gear(3)
	main.boat.lamp_on = true
	await frames(500)
	if g.trawl.state == "hekta": g.trawl.state = "ute"
	g.grab()
	main.boat._gear(4)
	await frames(240)
	await dv._do("shot traal_noe")
	await frames(600)
	ok(g.trawl.get("state", "") == "ute" and g.trawl.bag.size() >= 3, "det slapp, og posen er tung")
	g.grab()
	await frames(20)
	await press("use")
	ok(g.trawl.is_empty() and Game.S.trawl_torn, "kappet vaier gir revet trål")
	Game.give("seilduk", 1)
	await press("gear")
	await click("Bøt trålen")
	ok(not Game.S.trawl_torn and Game.count("seilduk") == 0, "trålen er bøtt")
	main.ui.close_all()

# --- Vrak -----------------------------------------------------------------------------------------
func salvage() -> void:
	Game.S.upgrades["dredge"] = 3
	var g: Gear = main.world.gear
	print("INFO vrakplasser: %d, djup %s" % [g.sites.size(), str(g.sites.map(func(s): return int(s.depth)))])
	var base := 0
	for s in g.sites:
		if s.depth <= Game.BASE.dredge: base += 1
	ok(base >= 1, "%d vrak kan skrapes uten utstyr" % base)
	var k := 0
	for s in g.sites:
		if s.depth > Game.up("dredge") or k >= 3: continue
		# Én av hvert slag: grunt og lyst, damper om natta, og det djupeste.
		if s.kind != ["trebaat", "damper", "navnlaus"][k]: continue
		k += 1
		Game.S.hour = 14.0 if k != 2 else 23.0
		main.world.sky.snap()
		await at(Vector3(s.p.x + 6.0, 0, s.p.y))
		await frames(30)
		if k == 1: await dv._do("shot vrak_ring")
		ok(not main.use.is_empty() and main.use.label.call().begins_with("Skrap"), "kan skrape %s på %.0f m" % [s.kind, s.depth])
		await press("use")
		var had := g.left(s)
		await dredge("vrak_%d" % k)
		await frames(4)
		if not main.ui.stack.is_empty():
			if k == 1: await dv._do("shot vrak_fangst")
			await click("Ta med alt")
			main.ui.close_all()
			g.hang("")
		ok(g.left(s) < had, "vraket har %d igjen av %d" % [g.left(s), had])
	var mats: int = Game.S.cargo.filter(func(c): return not Game.is_fish(c.id)).size()
	ok(mats > 0, "%d funn i rommet" % mats)
	var out := Game.unload()
	ok(out != "" and Game.S.cargo.filter(func(c): return not Game.is_fish(c.id)).is_empty(), "båret i land: " + out)

## Midten av åpningen mellom spantene rundt x, i den høyden dreggen er. Spantene heller.
func opening(z: Salvage, x: float) -> float:
	var at_y := func(q: Array, y: float) -> float: return lerpf(q[0].x, q[1].x, clampf((q[0].y - y) / (q[0].y - q[1].y), 0.0, 1.0))
	var y := z.g.y if not z.held.is_empty() else z.bot - 40.0
	for k in z.ribs.size() - 1:
		if x >= at_y.call(z.ribs[k], y) and x < at_y.call(z.ribs[k + 1], y):
			return (at_y.call(z.ribs[k], z.g.y) + at_y.call(z.ribs[k + 1], z.g.y)) * 0.5
	return x

func dredge(shot: String) -> void:
	var z: Salvage = main.ui.salvage
	if not z.on: return
	var t := 0.0
	var shown := false
	while z.on and t < 150.0:
		await get_tree().process_frame
		t += 1.0 / 60.0
		var up := false
		var tx := z.g.x
		var goal := Vector2.INF
		if not z.held.is_empty():
			up = true
			goal = z.g
		else:
			for x in z.things:
				if not x.taken and (goal == Vector2.INF or absf(x.p.x - z.g.x) < absf(goal.x - z.g.x)): goal = x.p
		if goal != Vector2.INF:
			tx = opening(z, goal.x)
			# Vent over spantene til dreggen henger over åpningen.
			if not up and absf(tx - z.g.x) > 14.0 and z.g.y > z.bot - 250.0 and z.g.y < z.bot - 90.0: up = true
		hold("reel", up)
		hold("right", tx - z.g.x > 8.0 + z.v.x * 0.5)
		hold("left", tx - z.g.x < -8.0 + z.v.x * 0.5)
		if not shown and z.held.size() > 0 and t > 3.0:
			shown = true
			await dv._do("shot " + shot)
		if shown and not z.hand.is_empty() and z.hand.t > 3.0 and not z.has_meta("armshot"):
			z.set_meta("armshot", true)
			await dv._do("shot vrak_haand")
	for a in ["reel", "left", "right"]: hold(a, false)
	print("INFO skraping tok %.0f s, slitasje %.0f %%, fikk %s" % [t, z.wear * 100, str(z.got)])
	if z.on: z.stop(false)

func drift() -> void:
	var g: Gear = main.world.gear
	await at(open_water(15.0, 40.0))
	g.drop_flotsam(main.boat.position + Vector3(5.0, 0, -2.0))
	await frames(40)
	ok(not main.use.is_empty() and main.use.label.call().begins_with("Ta opp"), "drivgods kan tas opp")
	await dv._do("shot drivgods")
	await press("use")
	await frames(4)
	ok(g.flotsam.is_empty(), "drivgodset er tatt")
	main.ui.close_all()

## Lagring og gammel lagring uten de nye feltene.
func saves() -> void:
	Game.S.pots = [{"x": 1.0, "z": 900.0, "t": 30.0, "bait": "sei"}]
	Game.save()
	Game.load_slot(Game.slot)
	await frames(5)
	ok(Game.S.pots.size() == 1 and main.world.gear._pots.size() == 1, "teiner lagres")
	for k in ["pots", "sites", "trawl_torn", "extra_day"]: Game.S.erase(k)
	Game.save()
	Game.load_slot(Game.slot)
	await frames(5)
	ok(Game.S.pots.is_empty() and main.world.gear._pots.is_empty(), "gammel lagring åpnes")
	main.ui.journal("Kart")
	await frames(3)
	main.ui.close_all()

## Uten løfting skal trålen sette seg fast av seg selv, og steinene skal synes på skjermen i god tid.
func snag() -> void:
	Game.S.upgrades["trawl"] = 1
	Game.S.upgrades["sonar"] = 1
	var g: Gear = main.world.gear
	await at(open_water(18.0, 40.0), 1.0)
	g.shoot()
	g.trawl.next_pull = 9999.0
	main.boat._gear(3)
	var t := 0.0
	var shown := false
	while t < 255.0 and not g.trawl.is_empty() and g.trawl.state == "ute":
		await get_tree().process_frame
		t += 1.0 / 60.0
		# Går båten i ring over rein bunn, flyttes den og prøver en annen kurs.
		if fmod(t, 85.0) > 84.98:
			g._trawl_off()
			await at(open_water(18.0, 40.0) + Vector3(0, 0, t), 1.0 + t * 0.02)
			g.shoot()
			g.trawl.next_pull = 9999.0
			main.boat._gear(3)
		_steer(main.boat)
		var dir: Vector3 = (main.boat.position - g.trawl.p).normalized()
		var c: Vector3 = g.trawl.p + dir * 16.0
		if not shown and t > 12.0 and Gear.rock(c.x, c.z):
			shown = true
			await dv._do("shot traal_stein")
	ok(g.trawl.get("state", "") == "hekta", "bunntak uten løfting etter %.0f s" % t)
	await frames(30)
	await dv._do("shot traal_bunntak")
	main.boat._gear(0)
	await frames(240)
	ok(g.trawl.get("state", "") == "ute", "slapp av bakk")
