extends Node3D
## Limer alt sammen: lasting, meny, spilløkt, samhandling og musikk.

var world: World
var boat: Boat
var walker: Walker
var rig: CameraRig
var ui: UI
var inne := Interiors.new()   # hus, huler og vrak man kan gå inn i
var ready_to_play := false
var use := {}
var _slow := 0.0
var _ashore_harbor := ""
var _t := 0.0
var _saved_t := 0.0
var decor: BoatDecor
var mood := Mood.new()          # musikk og lydbilde
var moments := Moments.new()    # små øyeblikk på reisen
var jevn := Jevn.new()          # senker oppløsningen når det går tregt
var scener := Scener.new()      # åpning, ankomst og søvn

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	Style.setup()
	ui = UI.new()
	ui.main = self
	add_child(ui)
	ui.fade.color.a = 1.0
	var load_l := Style.label("", 34, Style.DIM, Style.caps)
	load_l.position = Vector2(120, 960)
	load_l.z_index = 60
	ui.root.add_child(load_l)
	world = World.new()
	world.process_mode = PROCESS_MODE_PAUSABLE
	add_child(world)
	rig = CameraRig.new()
	add_child(rig)
	rig.cam.position = Vector3(0, 40, 0)
	var t0 := Time.get_ticks_msec()
	await world.build(func(s: String, k: float):
		if OS.get_cmdline_user_args().size() > 0: print("LAST %5d ms %s" % [Time.get_ticks_msec() - t0, s])
		load_l.text = "%s … %d %%" % [s, int(k * 100)]
		await get_tree().process_frame)
	boat = Boat.new()
	boat.world = world
	boat.process_mode = PROCESS_MODE_PAUSABLE
	add_child(boat)
	walker = Walker.new()
	walker.world = world
	walker.rig = rig
	walker.process_mode = PROCESS_MODE_PAUSABLE
	add_child(walker)
	rig.boat = boat
	rig.walker = walker
	world.threats.boat = boat
	world.threats.walker = walker
	world.gear.boat = boat
	world.fysikk.boat = boat
	world.fysikk.walker = walker
	for n in [world.life, world.traffic, world.routines]:
		n.boat = boat
		n.walker = walker
	world.gear.ui = ui
	ui.trawl_panel.gear = world.gear
	ui.hud.boat = boat
	ui.hud.walker = walker
	ui.hud.world = world
	ui.hud.rig = rig
	add_child(jevn)
	add_child(inne)
	inne.setup(self)
	for n in [mood, moments, scener]:
		n.main = self
		add_child(n)
	world.act_poi.connect(_poi)
	world.act_npc.connect(func(n):
		for r in world.npcs:
			if is_same(r.d, n): rig.talk(r)
		ui.talk(n.dialogue, n))
	world.act_service.connect(func(h, s): ui.service(s, h.id))
	world.threats.scare.connect(func(p):
		rig.shake = maxf(rig.shake, p)
		Pad.rumble(p * 0.5, p, 0.6)
		Sfx.play("sting", -4.0 + p * 2.0))
	boat.bumped.connect(func(p):
		rig.shake = maxf(rig.shake, p)
		Pad.rumble(p * 0.4, p, 0.35))
	Pad.unplugged.connect(func(): if Game.playing and ui.stack.is_empty() and not boat.fishing: ui.pause())
	Game.where = place_name
	decor = BoatDecor.new()
	decor.boat = boat
	boat.model.add_child(decor)
	ui.fishing.done.connect(_fished)
	ui.hauling.done.connect(_hauled)
	ui.salvage.done.connect(_salvaged)
	Game.request.connect(_request)
	Game.blackout.connect(_blackout)
	load_l.queue_free()
	ready_to_play = true
	to_menu()
	if OS.get_cmdline_user_args().has("--fartstest"):
		await Fartstest.start(self)
		print(FileAccess.get_file_as_string("user://fartstest.txt"))
		get_tree().quit()
	elif OS.get_cmdline_user_args().size() > 0:
		Settings.v.auto = false     # prøvene skal se like ut på alle maskiner
		Settings.v.tips = false
		var dv: Node = load("res://scripts/dev/driver.gd").new()
		dv.main = self
		add_child(dv)

func to_menu() -> void:
	ui.close_all()
	inne.quit()
	Game.playing = false
	Game.S = {"hour": 19.7, "day": 1, "seed": 3, "sanity": 100.0, "flags": {}, "upgrades": {}, "fuel": 100.0}
	world.threats.clear()
	world.gear.clear()
	walker.active = false
	boat.active = false
	boat.lamp_on = true
	var h: Dictionary = world.harbors[Data.game.start_harbor]
	var out: Vector3 = (h.tip - h.center).normalized()
	boat.place(h.tip + out * 34.0 + Vector3(-out.z, 0, out.x) * 9.0, h.yaw + 2.4)
	rig.mode = "menu"
	rig.global_position = h.tip + out * 50.0 + Vector3(-out.z, 0, out.x) * 6.0 + Vector3(0, 2.4, 0)
	rig.look_at(h.tip + Vector3(0, 7.5, 0) + Vector3(-out.z, 0, out.x) * 9.0)
	world.sky.snap()
	Sfx.music("theme")
	ui.menu()
	ui.fade.color.a = 1.0
	ui.black(0.0, 2.0)

func play(slot: int, fresh: bool) -> void:
	await ui.black(1.0, 0.6)
	ui.close_all()
	if fresh: Game.start_new(slot)
	elif not Game.load_slot(slot):
		to_menu()
		return
	if Game.S.flags.has("umaloya_synlig"): world.reveal("umaloya")
	decor.dress()
	FishBook.reward()
	world.spots.respawn()
	_restore()
	world.sky.snap()
	get_tree().paused = false
	Pad.cursor()
	if fresh: ui.read(Data.game.title, Data.game.intro, scener.opening)
	ui.black(0.0, 1.5)
	save_now()

func _restore() -> void:
	inne.quit()
	boat.lamp_on = false
	boat.fishing = false
	world.gear.clear()
	world.fysikk.nullstill()
	var h: Dictionary = world.harbors.get(Game.S.harbor, world.harbors.values()[0])
	if Game.S.boat.size() == 3: boat.place(Vector3(Game.S.boat[0], 0, Game.S.boat[1]), Game.S.boat[2])
	else: boat.place(h.berth, h.yaw)
	if Game.S.on_foot:
		var p: Vector3 = h.deck
		if Game.S.pos.size() == 3: p = Vector3(Game.S.pos[0], Game.S.pos[1], Game.S.pos[2])
		p.y = maxf(p.y, Terrain.height(p.x, p.z))      # bakken kan ha endret seg siden lagringen
		_foot(p + Vector3(0, 0.1, 0), h.yaw + PI)
	else: _sail()

func save_now() -> bool:
	if not Game.playing: return false
	# Er du inne, lagres plassen utenfor døra.
	var at := inne.out_pos if inne.on else walker.position
	Game.S.on_foot = not inne.by_boat if inne.on else walker.active
	Game.S.pos = [at.x, at.y, at.z]
	Game.S.boat = [boat.position.x, boat.position.z, boat.rotation.y]
	return Game.save()

func _foot(p: Vector3, yaw: float) -> void:
	boat.active = false
	boat.gear = 1
	walker.active = true
	walker.place(p, yaw)
	rig.pitch = -0.12
	rig.mode = "walk1" if rig.first_walk else "walk3"

func _sail() -> void:
	walker.active = false
	boat.active = true
	rig.set_mode("boat1" if rig.first_boat else "boat3")

# --- Hvert bilde ------------------------------------------------------------------------
func _process(d: float) -> void:
	_t += d
	if not ready_to_play: return
	if rig.mode == "menu":
		rig.global_position.y = 2.4 + sin(_t * 0.4) * 0.25
		return
	if scener.on:
		use = {}
		ui.hud.prompt = ""
		return
	if rig.mode == "talk" and not _locked(): rig.end_talk()
	if not Game.playing or get_tree().paused:
		ui.hud.prompt = ""
		return
	Game.S.played += d
	Game.pass_time(d / Game.HOUR_SECONDS)
	_mind(d)
	if Game.S.sanity <= 0.0:
		Game.faint("sanity")
		return
	use = {} if boat.fishing else _find_use()
	ui.hud.prompt = use.label.call() if not use.is_empty() else ""
	_slow -= d
	if _slow <= 0.0:
		_slow = 0.5
		ChartView.mark(boat.position if boat.active else walker.position)
		Game.update_quests()
		Handel.tick()
		_music()
		_hints()
	_saved_t += d
	if _saved_t > 180.0 and world.threats.danger < 0.1 and not boat.fishing:
		_saved_t = 0.0
		save_now()

func _mind(d: float) -> void:
	var p := boat.position if boat.active else walker.position
	var rate := 0.0
	if inne.on: rate = inne.rate()
	elif world.threats.in_harbor(p, 110.0): rate = 0.25
	elif Game.is_night():
		rate = -0.17
		if (boat.active and boat.lamp_on) or (walker.active and walker.lamp_on): rate = -0.07
		if world.sky.weather == "skodde": rate -= 0.05
	else: rate = 0.04
	if rate < 0.0: rate *= 1.0 - 0.5 * Game.buff("mot")
	world.threats.wait += d * 0.4 * Game.buff("stille")   # det som leter, leter lenger
	Game.S.sanity = clampf(Game.S.sanity + rate * d, 0.0, 100.0)
	Sfx.loop("heartbeat", clampf(world.threats.danger * 0.9 + (0.4 if Game.S.sanity < 25.0 else 0.0), 0.0, 1.0), 1.0 + world.threats.danger * 0.6)

func _music() -> void:
	if inne.on:
		inne.loops_now()
		return
	var p := boat.position if boat.active else walker.position
	mood.music(p)
	var tav := 0.0
	if walker.active:
		for h in world.harbors.values():
			if h.d.buildings.has("tavern") and h.center.distance_to(walker.position) < 45.0: tav = 0.35
	Sfx.loop("tavern", tav)

func _hints() -> void:
	var s := []
	if Game.S.played < 420.0:
		if boat.active: s = [[["gear_up", "gear_down"], "maskin"], ["use", "bruk"], ["gear", "redskap"], ["galley", "bysse"], ["lamp", "lykt"], ["view", "synsvinkel"], ["map", "kart"], ["journal", "dagbok"]]
		elif Game.S.played < 120.0: s = [["run", "løp"], ["use", "bruk"], ["lamp", "lykt"], ["view", "synsvinkel"], ["map", "kart"], ["journal", "dagbok"]]
	ui.hud.hints = s

func _find_use() -> Dictionary:
	if inne.on or inne.busy: return inne.find()
	var best := {}
	var bd := 1e9
	if boat.active:
		var p := boat.position
		var g := world.gear
		if not g.trawl.is_empty():
			if g.trawl.state == "inn": return {}
			return {"label": func(): return "Kapp vaieren" if g.trawl.state in ["hekta", "noe"] else "Ta inn trålen", "act": g.haul_in}
		if absf(boat.speed()) > 3.2: return {}
		for id in world.harbors:
			var h: Dictionary = world.harbors[id]
			if Vector2(h.tip.x - p.x, h.tip.z - p.z).length() < 19.0:
				return {"label": func(): return "Legg til: " + h.d.name, "act": _dock.bind(id)}
		for u in world.uses:
			if u.foot or not u.ok.call(): continue
			var q: float = Vector2(u.pos.x - p.x, u.pos.z - p.z).length() - u.get("prio", 0)
			if q < u.r - u.get("prio", 0) and q < bd:
				bd = q
				best = u
		if not best.is_empty(): return best
		var pot := g.pot_near(p)
		if not pot.is_empty(): return {"label": func(): return "Trekk teina" if not pot.get("ph", false) else "Trekk teina. Den er ikke din.", "act": _haul_pot.bind(pot)}
		var fl := g.flotsam_near(p)
		if not fl.is_empty(): return {"label": func(): return "Ta opp drivgodset", "act": g.pick_up.bind(fl)}
		# Er land nærmere enn fisken eller vraket, går man i land.
		var l: Variant = boat.landing()
		var ld := 1e9 if l == null else Vector2(l.x - p.x, l.z - p.z).length()
		var st := g.site_near(p)
		if not st.is_empty() and st.p.distance_to(Vector2(p.x, p.z)) < ld and ui.sea.dredge_block(st) == "": return {"label": func(): return "Skrap bunnen, %.0f m" % st.depth, "act": start_salvage.bind(st)}
		var s := world.spots.near(p)
		if not s.is_empty() and s.p.distance_to(Vector2(p.x, p.z)) < ld: return {"label": func(): return "Fisk her", "act": _fish.bind(s)}
		if l != null: return {"label": func(): return "Gå i land", "act": func(): _foot(l + Vector3(0, 0.1, 0), boat.rotation.y)}
		return {}
	var w := walker.position
	if not world.fysikk.baerer.is_empty(): return world.fysikk.bruk(walker)
	for u in world.uses:
		if not u.foot or not u.ok.call(): continue
		var q := Vector2(u.pos.x - w.x, u.pos.z - w.z).length()
		if q < u.r and absf(u.pos.y - w.y) < 4.0:
			q -= u.get("prio", 0) * 0.6
			if q < bd:
				bd = q
				best = u
	if best.is_empty(): best = world.fysikk.bruk(walker)
	if best.is_empty() and Vector2(boat.position.x - w.x, boat.position.z - w.z).length() < (9.0 if _ashore_harbor != "" else 24.0):
		return {"label": func(): return "Gå om bord i Terna", "act": _board}
	return best

func _board() -> void:
	if not Game.S.flags.has("terna_faatt"):
		Game.message.emit("Signes båt. Jørn på slippen passer på henne.")
		return
	_ashore_harbor = ""
	Sfx.play("step_wood1")
	_sail()

func _dock(id: String) -> void:
	var h: Dictionary = world.harbors[id]
	boat.active = false
	await ui.black(1.0, 0.35)
	var first: bool = not Game.S.visited.has(id)
	Game.S.visited[id] = true
	Game.S.harbor = id
	_ashore_harbor = id
	boat.place(h.berth, h.yaw)
	boat.lamp_on = false
	world.threats.clear()
	_foot(h.deck, h.yaw + PI)
	Sfx.play("tau_kast", -3.0)
	Game.update_quests()
	save_now()
	if first: await scener.arrival(id)
	await ui.black(0.0, 0.5)
	var ashore := Game.unload()
	if ashore != "": Game.message.emit("Båret i land: " + ashore)
	if first and not scener.shown: ui.title(h.d.name, h.d.desc, 5.0)

func _unhandled_input(e: InputEvent) -> void:
	if scener.on: return
	if not Game.playing: 
		if (e.is_action_pressed("pause") or e.is_action_pressed("ui_cancel")) and ui.stack.size() > 1: ui.back()
		return
	if e.is_action_pressed("pause") or (not ui.stack.is_empty() and e.is_action_pressed("ui_cancel")):
		if ui.stack.is_empty(): ui.pause()
		elif not _locked(): ui.back()
		return
	# Styrekrysset flytter valget i menyer. Der skal det ikke åpne kart eller last.
	if e is InputEventJoypadButton and not ui.stack.is_empty() and not e.is_action_pressed("journal"): return
	for k in [["journal", "Oppdrag"], ["map", "Kart"], ["hold", "Last"]]:
		if e.is_action_pressed(k[0]):
			if ui.stack.is_empty() and not boat.fishing: ui.journal(k[1])
			elif ui.stack.size() == 1 and ui.stack[0].has_meta("journal"): ui.close()
			return
	if get_tree().paused or boat.fishing: return
	if e.is_action_pressed("view"): rig.toggle()
	elif e.is_action_pressed("reel") and walker.active and not world.fysikk.baerer.is_empty(): world.fysikk.kast()
	elif e.is_action_pressed("galley"): Galley.open(ui, "byssa" if boat.active else "")
	elif e.is_action_pressed("gear") and boat.active and world.gear.trawl.is_empty(): ui.sea.menu()
	elif e.is_action_pressed("use") and not use.is_empty():
		var u := use
		use = {}
		u.act.call()

## Hvor er vi? Til fangstboka.
func place_name() -> String:
	var p := boat.position if boat.active else walker.position
	var best := "på åpent hav"
	var bd := 260.0
	for i in Data.list("islands"):
		if not Terrain.isl.has(i.id): continue
		var q := Vector2(i.x - p.x, i.z - p.z).length() - float(i.radius)
		if q < bd:
			bd = q
			best = "ved " + i.name
	return best

## Samtaler og funn må leses ferdig, så effektene alltid blir gitt.
func _locked() -> bool:
	return ui.stack.any(func(c): return c.has_meta("locked"))

# --- Handlinger ------------------------------------------------------------------------
func _fish(s: Dictionary) -> void:
	boat.fishing = true
	boat.gear = 1
	ui.fishing.rig(s, maxf(4.0, -Terrain.quick(boat.position.x, boat.position.z)), world.spots)

func _fished(c: Dictionary, s: Dictionary) -> void:
	boat.fishing = false
	if c.is_empty(): return
	s.stock -= 1
	var f := Data.one("fish", c.id)
	var first := Game.caught(c)
	var ok := Game.add_fish(c)
	if f.get("aberration_of") != null: Game.sanity(-4.0)
	ui.catch_card(c, first, ok)
	Game.update_quests()

func _haul_pot(p: Dictionary) -> void:
	boat.fishing = true
	boat.gear = 1
	ui.hauling.begin(p, maxf(3.0, -Terrain.quick(p.x, p.z)))

func _hauled(p: Dictionary, ok: bool) -> void:
	boat.fishing = false
	if not ok: return
	var bag := world.gear.pot_catch(p) if not p.get("ph", false) else []
	var hrs: float = Game.now() - float(p.t)
	world.gear.lift_pot(p)
	world.gear.hang("crab_pot")
	var put_away := func(): world.gear.hang("")
	if p.get("ph", false):
		ui.sea.extra_pot(put_away)
		return
	Game.S.items["teine"] = Game.count("teine") + 1
	var sub := "Den har stått i %d timer." % int(hrs)
	if hrs > 50.0: sub += " Luka er lukket på en annen måte enn du gjorde det."
	elif bag.is_empty(): sub += " Den er tom. Det tar gjerne et halvt døgn."
	ui.sea.haul("Teina", sub, bag, put_away, [["Egn og sett den igjen", ui.sea.bait]])
	save_now()

func start_salvage(s: Dictionary) -> void:
	boat.fishing = true
	boat.gear = 1
	ui.salvage.begin(s, world.gear.left(s), world.gear)

func _salvaged(s: Dictionary, got: Array, lost: bool) -> void:
	boat.fishing = false
	world.gear.site_done(s, got.size(), lost)
	if got.is_empty(): return
	var bag := []
	for id in got: bag.append(Game.make_thing(id))
	world.gear.hang("dregg")
	ui.sea.haul(Gear.LOOT[s.kind].name, "Det bæres i land når du legger til kai.", bag, func(): world.gear.hang(""))

func _poi(p: Dictionary) -> void:
	var talks: bool = p.get("do", []).any(func(e): return e.has("talk"))
	if p.id == "blanke_felt" and Game.S.flags.has("etter"):
		ui.read(p.name, ["Det er bare hav her nå, samme vei du ser." if not Game.after("fullfort") else "Det er ikke blankt lenger. Det står et tall i vannet, og det er riktig."])
	elif Game.S.visited.has(p.id) and not talks:
		ui.read(p.name, p.get("after", p.text))
	elif not Game.check(p.get("if")):
		ui.read(p.name, [p.get("hint", "Her er det ingenting å gjøre ennå.")])
	else:
		# Effektene gis først, så ingenting går tapt om spillet lukkes mens teksten vises.
		Game.S.visited[p.id] = true
		ui.read(p.name, p.text)
		Game.apply(p.get("do", []))
		save_now()

func _request(kind: String, a: Variant) -> void:
	match kind:
		"open": ui.later(func(): ui.service(a))
		"talk": ui.later(func(): ui.talk(a, {}))
		"note":
			ui.toast("Nytt notat: " + Data.one("notes", a).get("title", ""))
		"event": world.threats.event(a)
		"flag":
			if a == "umaloya_synlig": world.reveal("umaloya")
		"ending":
			var en := Data.one("endings", a)
			Game.S.ending = a
			save_now()
			ui.close_all()
			Sfx.music("ending")
			ui.read(en.get("title", "Slutt"), en.get("text", []), func(): _after(a))

## Etter slutten: bli i Nattværet, eller gå til menyen. Går du til menyen, står lagringen like før valget.
func _after(id: String) -> void:
	var w := ui._window("Og så?", Vector2(820, 470), "Velger du å bli, gjelder slutten resten av dette spillet." if id != "hjem" else "")
	w[0].set_meta("locked", true)
	w[1].add_child(Style.button("Snu og bli i Nattværet" if id == "hjem" else "Spill videre", func(): _go_on(id)))
	w[1].add_child(Style.button("Hovedmeny", func():
		ui.close_all()
		to_menu()))
	ui.open(w[0])

func _go_on(id: String) -> void:
	ui.close_all()
	await ui.black(1.0, 1.0)
	world.threats.clear()
	Game.go_on()
	_restore()
	world.sky.snap()
	save_now()
	Sfx.music("")
	ui.read("Senere", Data.etter.epiloger[id].text)
	await ui.black(0.0, 2.0)

func _blackout(reason: String) -> void:
	boat.active = false
	Sfx.play("druknet", -2.0)
	if ui.fishing.state != "off": ui.fishing.stop(false)
	if ui.hauling.on: ui.hauling.stop(false)
	if ui.salvage.on: ui.salvage.stop(false)
	ui.close_all()
	await ui.black(1.0, 1.2)
	inne.quit()
	world.threats.clear()
	world.gear.clear()
	Game.unload()
	var h: Dictionary = world.harbors.get(Game.S.harbor, world.harbors.values()[0])
	boat.place(h.berth, h.yaw)
	_ashore_harbor = Game.S.harbor
	_foot(h.deck, h.yaw + PI)
	world.sky.snap()
	save_now()
	ui.read("Du våkner på kaia", ["Klærne er våte. Noen har fortøyd Terna, med knuter du ikke kan.",
		"Skroget ga etter. Halve fangsten er borte." if reason == "hull" else "Det siste du husker, er at du telte noe. Halve fangsten er borte."])
	await ui.black(0.0, 1.5)
