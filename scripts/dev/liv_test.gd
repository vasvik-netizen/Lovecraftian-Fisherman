class_name LivTest
## Prøver dyreliv, båttrafikk, dagsrutiner og båtdeler. Kjøres av kommandoen «liv» i driveren (tools/scenarier/liv.txt).

static func run(main: Node) -> void:
	await _people(main)
	await _walk(main)
	await _boats(main)
	_animals(main)
	await _upgrades(main)

## Alle faste plasser må kunne nås til fots, til alle tider, uten at folk står oppå hverandre.
static func _people(main: Node) -> void:
	var w: World = main.world
	var ro: Routines = w.routines
	var n := 0
	for id in w.harbors:
		if not Details.data().rutiner.keys().any(func(k): return w.npcs.any(func(r): return r.d.id == k and r.d.get("harbor", "") == id)): continue
		var h: Dictionary = w.harbors[id]
		main._foot(h.deck, 0.0)
		for i in 20: await main.get_tree().physics_frame
		if not ro.nav.has(id): ro._start(id, h)
		var v: Dictionary = ro.nav[id]
		while not v.ok: ro._scan(v, 4000)
		var here := w.npcs.filter(func(r): return r.d.get("harbor", "") == id)
		for r in here:
			for s in ro._spots(r):
				n += 1
				var way := ro.path(id, h.deck, s[1])
				if s[1].y < 0.7: print("FAIL plass i vann ", r.d.id, " kl ", s[0], " ", s[1])
				if way.is_empty(): print("FAIL ingen vei til ", r.d.id, " kl ", s[0], " ", s[1])
				elif way[-1].distance_to(s[1]) > 2.2: print("FAIL for langt unna veien ", r.d.id, " kl ", s[0], " ", way[-1].distance_to(s[1]))
		for hour in 24:
			var at := []
			for r in here:
				var sp := ro._spots(r)
				var p: Vector3 = r.pos
				if not sp.is_empty():
					p = sp[-1][1]
					for s in sp:
						if hour >= s[0]: p = s[1]
				for o in at:
					if o[0].distance_to(p) < 1.3: print("FAIL to på samme plass kl ", hour, " ", o[1], " ", r.d.id)
				at.append([p, r.d.id])
	print("OK   faste plasser ", n)

## En hel gåtur: Birger fra kaia til krodøra, mens du ser på.
static func _walk(main: Node) -> void:
	var w: World = main.world
	var h: Dictionary = w.harbors.vardhamna
	Game.S.hour = 17.0
	main._foot(h.deck, 0.0)
	for i in 90: await main.get_tree().physics_frame
	var b: Dictionary = w.npcs.filter(func(r): return r.d.id == "birger")[0]
	var from: Vector3 = b.pos
	Game.S.hour = 18.45
	var walked := false
	for i in 60 * 75:
		await main.get_tree().process_frame
		if b.get("walk", false): walked = true
		elif walked: break
		if walked and b.pos.y < 0.5:
			print("FAIL Birger går i vannet ", b.pos)
			break
	if not walked: print("FAIL Birger gikk ikke")
	elif b.get("walk", false): print("FAIL Birger kom ikke fram ", b.pos)
	else: print("OK   Birger gikk %.0f m til kroa" % from.distance_to(b.pos))
	Game.S.hour = 11.0

## Båtene skal holde seg på dypt vann hele døgnet og ikke ligge i havneinnløpene.
static func _boats(main: Node) -> void:
	var tr: Traffic = main.world.traffic
	var bad := {}
	var seen := 0
	for step in 96:
		Game.S.hour = step * 0.25
		tr._hour = -1.0
		for i in 3: await main.get_tree().process_frame
		for b in tr.boats:
			if b.gone: continue
			seen += 1
			if Terrain.height(b.pos.x, b.pos.z) > -1.4: bad[b.id] = [step * 0.25, b.pos, Terrain.height(b.pos.x, b.pos.z)]
			for h in main.world.harbors.values():
				if b.pos.distance_to(h.berth) < 9.0: bad[b.id] = ["ved kaiplassen", h.d.id]
	for k in bad: print("FAIL båt på grunn ", k, " ", bad[k])
	Game.S.hour = 11.0
	print("OK   båter ", tr.boats.size(), ", prøvd ", seen, " ganger")

static func _animals(main: Node) -> void:
	var l: Wildlife = main.world.life
	var n := 0
	for k in l.pop:
		for a in l.pop[k]:
			n += 1
			if k in ["sau", "katt", "hone"] and Terrain.height(a.p.x, a.p.z) < 0.5: print("FAIL landdyr i vann ", k, " ", a.p)
			if k in ["aerfugl"] and Terrain.height(a.p.x, a.p.z) > -0.3: print("FAIL ender på land ", a.p)
	print("OK   dyr ", n)

static func _upgrades(main: Node) -> void:
	var d: BoatDetail = main.boat.detail
	main._sail()
	var was: Dictionary = Game.S.upgrades.duplicate()
	for t in 5:
		for k in ["engine", "hull", "rod", "light", "hold", "sonar"]: Game.S.upgrades[k] = t
		d.refresh()
		if t > 0 and (d.kit.mesh == null or d.kit.mesh.get_surface_count() > 2): print("FAIL båtdeler trinn ", t)
	Game.S.upgrades = was
	for m in ["boat1", "boat3"]:
		main.rig.set_mode(m)
		for i in 5: await main.get_tree().process_frame
		if d.cabin.visible != (m == "boat1") or d.man_helm.visible != (m == "boat3"): print("FAIL om bord i ", m)
	print("OK   båtdeler")
