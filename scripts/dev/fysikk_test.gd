extends Node
## Prøver fysikken. «fysikk land», «tonne», «sjo», «klart», «regn», «storm» og «kai» i driveren.
var dv: Node
var main: Node
var f: Fysikk

func _ready() -> void: f = main.world.fysikk
func ok(b: bool, s: String) -> void: print("OK   " if b else "FAIL ", s)
func steg(n: int) -> void: for i in n: await get_tree().physics_frame

## Finner en ting av slaget på land med fri plass rundt, og stiller spilleren foran den.
func finn(k: String) -> Dictionary:
	var best := {}
	var bm := 1e9
	for r in f.ting.vardholmen:
		if r.k != k or r.has("flyter"): continue
		var p: Vector3 = r.t.origin
		var sl := Terrain.slope(p.x, p.z).length()
		if sl < bm and f._plass(main.world.islands.vardholmen, Vector2(p.x, p.z), 0.0) or best.is_empty():
			bm = sl
			best = r
	return best

func foran(r: Dictionary, l := 1.1) -> Vector3:
	var p: Vector3 = r.t.origin
	for i in 16:
		var v := Vector3.FORWARD.rotated(Vector3.UP, i * TAU / 16.0)
		var q := p - v * l
		q.y = Terrain.height(q.x, q.z) + 0.05
		main._foot(q, atan2(-v.x, -v.z))
		await steg(20)
		if Vector2(main.walker.position.x - q.x, main.walker.position.z - q.z).length() < 0.12 and not f.foran(main.walker).is_empty() and is_same(f.foran(main.walker), r): return v
	return Vector3.ZERO

func land() -> void:
	var n := {}
	for id in f.ting: n[id] = f.ting[id].size()
	print("INFO løse ting per øy: ", n)
	var r := finn("crate")
	var v: Vector3 = await foran(r)
	ok(v != Vector3.ZERO and r.body != null, "står foran ei kasse som har fått kropp")
	ok(f.ute.size() <= 90, "antall kropper i nærheten: %d, våkne: %d" % [f.ute.size(), f.ute.filter(func(x): return not x.body.sleeping).size()])
	await steg(150)
	print("INFO våkne etter 3 s: %d" % f.ute.filter(func(x): return not x.body.sleeping).size())
	v = await foran(r)
	# Dytte
	var p0: Vector3 = r.body.global_position
	Input.action_press("fwd")
	await steg(70)
	Input.action_release("fwd")
	ok(r.body.global_position.distance_to(p0) > 0.5, "kassa flytter seg når spilleren går mot den: %.2f m" % r.body.global_position.distance_to(p0))
	await steg(150)
	ok(r.body.sleeping, "kassa kommer til ro")
	# Løfte og kaste
	v = await foran(r)
	var u: Dictionary = f.bruk(main.walker)
	ok(u.has("label") and u.label.call() == "Løft kassa", "kan løftes")
	f.loft(r)
	await steg(40)
	ok(r.body.global_position.y > main.walker.position.y + 0.3 and not f.baerer.is_empty(), "kassa bæres, %.2f m over bakken" % (r.body.global_position.y - main.walker.position.y))
	await dv._do("shot fysikk_baerer")
	main.rig.pitch = -0.1
	p0 = main.walker.position
	f.kast()
	await steg(200)
	ok(r.body.global_position.distance_to(p0) > 2.0, "kassa kastes %.1f m" % r.body.global_position.distance_to(p0))

func tonne() -> void:
	var r: Dictionary
	var v: Vector3
	var u: Dictionary
	var p0: Vector3
	r = finn("barrel")
	v = await foran(r)
	u = f.bruk(main.walker)
	ok(u.has("label") and u.label.call() == "Velt tønna", "tønna kan veltes")
	p0 = r.body.global_position
	u.act.call()
	await steg(40)
	await dv._do("shot fysikk_tonne")
	await steg(200)
	ok(r.body.global_basis.y.y < 0.5, "tønna ligger")
	print("INFO tønna rullet %.1f m" % r.body.global_position.distance_to(p0))
	# Steinen ruller
	var st: Array = f.ting.vardholmen.filter(func(x): return x.k.begins_with("rock"))
	ok(st.size() > 10, "%d løse steiner på øya" % st.size())
	st.sort_custom(func(a, b): return Terrain.slope(a.t.origin.x, a.t.origin.z).length() > Terrain.slope(b.t.origin.x, b.t.origin.z).length())
	r = st[0]
	main._foot(r.t.origin + Vector3(1.5, 0.3, 0), 0.0)
	await steg(40)
	p0 = r.body.global_position
	var g := Terrain.slope(p0.x, p0.z)
	r.body.sleeping = false
	r.body.apply_central_impulse(Vector3(-g.x, 0.1, -g.y).normalized() * r.body.mass * 3.0)
	await steg(300)
	ok(r.t.origin.y < p0.y - 0.3, "steinen ruller %.1f m og %.1f m ned" % [r.t.origin.distance_to(p0), p0.y - r.t.origin.y])
	# Ingen faller gjennom
	var under: Array = f.ute.filter(func(x): return not x.has("flyter") and x.t.origin.y < Terrain.height(x.t.origin.x, x.t.origin.z) - 0.5)
	ok(under.is_empty(), "ingenting har falt gjennom bakken")

func sjo() -> void:
	var h: Dictionary = main.world.harbors[Data.game.start_harbor]
	main._foot(h.deck, h.yaw + PI)
	await steg(300)
	var fl: Array = f.ute.filter(func(x): return x.has("flyter"))
	ok(fl.size() >= 3, "%d ting flyter ved kaia" % fl.size())
	for r in fl: print("INFO ", r.k, " y=%.2f sjø=%.2f vekk=%.1f m" % [r.t.origin.y, Ocean.height(r.t.origin.x, r.t.origin.z), (r.t.origin - r.hjem.origin).length()])
	ok(fl.all(func(r): return absf(r.t.origin.y - Ocean.height(r.t.origin.x, r.t.origin.z)) < 0.9), "de følger havflata")
	for k in ["crate", "barrel", "chest", "driftwood", "crab_pot", "rope_coil", "rock_a"]:
		var p: Vector3 = h.tip + (h.tip - h.center).normalized() * 25.0
		p.y = 3.0
		var b := f.legg_ut(k, p)
		await steg(330)
		var y := b.global_position.y - Ocean.height(b.global_position.x, b.global_position.z)
		ok((y > -1.0) == (Fysikk.TING[k].flyt < 1.0) and b.linear_velocity.length() < 3.0, "%s %s (%.1f m)" % [k, "flyter" if y > -1.0 else "synker", y])
		b.queue_free()
	ok(f.tau.liner.size() == 2, "to fortøyninger")
	print("INFO tau stramt %.2f" % f.tau.stramt())
	await dv._do("shot fysikk_tau")

func vaer(w: String) -> void:
	var b: Boat = main.boat
	main._sail()
	b.place(Vector3(0, 0, 1300), 0.6)
	main.world.sky.force(w, 200.0)
	Ocean.amp = SkyRig.WEATHER[w].amp
	for i in 120: await get_tree().process_frame
	var p0 := b.position
	var mr := 0.0
	var mp := 0.0
	var my := 0.0
	for i in 600:
		await get_tree().process_frame
		mr = maxf(mr, absf(b.rotation.z))
		mp = maxf(mp, absf(b.rotation.x))
		my = maxf(my, absf(b.position.y - Ocean.height(b.position.x, b.position.z)))
	var drift := Vector2(b.position.x - p0.x, b.position.z - p0.z).length()
	ok(mr < 0.5 and mp < 0.4 and my < 1.3, "%s: ruller %.0f°, stamper %.0f°, avvik fra flata %.2f m" % [w, rad_to_deg(mr), rad_to_deg(mp), my])
	ok(drift < {"klart": 1.0, "regn": 4.0, "storm": 12.0}[w], "%s: driver %.1f m på 10 s" % [w, drift])
	b._gear(4)
	p0 = b.position
	for i in 900: await get_tree().process_frame
	print("INFO %s full fart: %.1f m/s, %.0f m på 15 s" % [w, b.speed(), b.position.distance_to(p0)])
	b._gear(1)
	if w == "storm": await dv._do("shot fysikk_storm")

func klart() -> void: await vaer("klart")
func storm() -> void: await vaer("storm")
func regn() -> void: await vaer("regn")

func kai() -> void:
	var b: Boat = main.boat
	# Uten noen om bord blir hun liggende
	main.world.sky.force("storm", 100.0)
	var h: Dictionary = main.world.harbors[Data.game.start_harbor]
	b.place(h.berth, h.yaw)
	main._foot(h.deck, h.yaw + PI)
	for i in 900: await get_tree().process_frame
	ok(b.position.distance_to(h.berth) < 2.0, "fortøyd i storm: %.2f m fra plassen" % b.position.distance_to(h.berth))
	# Påkjørt tønne
	main._sail()
	main.world.sky.force("klart", 100.0)
	b.place(Vector3(0, 0, 1300), 0.0)
	var t := f.legg_ut("barrel", b.position + Vector3(0.3, 0.3, -16))
	await steg(60)
	var q := t.global_position
	b._gear(4)
	for i in 500: await get_tree().process_frame
	ok(t.global_position.distance_to(q) > 1.0, "båten skyver ei tønne %.1f m" % t.global_position.distance_to(q))
	t.queue_free()

func se(fra: Vector3, til: Vector3, navn: String) -> void:
	main.rig.mode = "free"
	main.rig.global_position = fra
	main.rig.look_at(til)
	await steg(4)
	main.world.sky.snap()
	await dv._do("shot " + navn)

func bilder() -> void:
	var h: Dictionary = main.world.harbors[Data.game.start_harbor]
	var ut: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	var side := Vector3(-ut.z, 0, ut.x)
	Game.S.hour = 11.0
	main.boat.place(h.berth, h.yaw)
	main._foot(h.deck, h.yaw + PI)
	await steg(200)
	await se(h.berth - side * 5.5 + ut * 6.5 + Vector3(0, 3.4, 0), h.berth - side * 2.0 + ut * 1.5 + Vector3(0, 1.0, 0), "b_tau")
	await se(h.tip - side * 13.0 + ut * 2.0 + Vector3(0, 2.6, 0), h.tip - side * 7.0 - ut * 14.0, "b_flyt")
	var r := finn("crate")
	await foran(r)
	f.loft(r)
	await steg(50)
	var w: Walker = main.walker
	var b := Basis(Vector3.UP, w.model.rotation.y)
	await se(w.position + b * Vector3(2.4, 1.5, -1.6), w.position + b * Vector3(0, 1.0, -0.4), "b_baerer")

func bilder2() -> void:
	var w: Walker = main.walker
	Game.S.hour = 11.0
	var t := finn("barrel")
	await foran(t)
	f.velt(t, w)
	await steg(32)
	var m: Vector3 = t.t.origin
	await se(w.position + (w.position - m).cross(Vector3.UP).normalized() * -2.6 + Vector3(0, 2.2, 0), m + Vector3(0, 0.3, 0), "b_velt")
	main.world.sky.force("storm", 99.0)
	await steg(200)
	for n in main.world.islands.vardholmen.near.get_children():
		if n.scene_file_path.ends_with("klessnor.glb"):
			await se(n.global_position + n.global_basis * Vector3(1.5, 1.9, 6.0), n.global_position + Vector3(0, 1.2, 0), "b_klaer")
			break
