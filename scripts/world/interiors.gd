class_name Interiors
extends Node3D
## Rommene man kan gå inn i. Alt innhold ligger i data/rom.json, modellene lages av tools/blender/pr_rom.py.
## Et rom bygges når døra åpnes, 400 m rett under den, og slettes når man går ut. Imens er resten av verden skjult og står stille.

const DEEP := -400.0
const AMBIENT := 4.2        # malte flater sluker mye lys, så rommene trenger mer enn tallene i rom.json tilsier
const LAMPS := 2.4
const SEG := 10.0          # lengden på én lugar i «Fremad», den samme som i pr_rom.py

var main: Node
var rooms := {}
var on := false
var busy := false
var id := ""
var d := {}
var node: Node3D
var model: Node3D
var env := Environment.new()
var out_pos := Vector3.ZERO   # der man kommer ut igjen
var out_yaw := 0.0
var by_boat := false
var visits := 0
var doors := {}            # id -> bruk-punkt ute
var gallery := Vector3.INF
var _uses := []
var _lamps := []           # {n, e, f, ph}
var _people := []          # {node, pos, yaw, ph, d, says}
var _slept := []
var _glints: MultiMeshInstance3D
var _glint_ids := []
var _glass: ShaderMaterial
var _flame: ShaderMaterial
var _paint: ShaderMaterial    # som ute, men uten regnrenner og med lysere skygger
var _lamp_was := false
var _t := 0.0
var _snd := 6.0
var _slow := 0.0
var _hush := 0.0           # kroa tier når du kommer inn
var _dark := 0.0           # lampene blunker
# Det som ikke står stille
var seats := []
var _wait := 0.0
var loops := 0
var _stage := 0
var _ghost: Node3D
var _stare := 0.0
var _hand_at := -1

func setup(m: Node) -> void:
	main = m
	name = "Interiors"
	process_mode = PROCESS_MODE_PAUSABLE
	var all: Dictionary = Data.read_json("res://data/rom.json", {})
	rooms = all.get("rom", {})
	for n in ["items", "notes", "quests"]:
		for o in all.get(n, []):
			if Data.ids[n].has(o.id): continue
			Data.lists[n].append(o)
			Data.ids[n][o.id] = o
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_EXPONENTIAL
	env.fog_sky_affect = 0.0
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.25
	env.tonemap_white = 1.6
	for r in rooms: _door(r)

# --- Dørene ute ---------------------------------------------------------------------------
## Er denne bygningen åpen? Da flyttes tjenesten ved døra litt til siden.
static func opens(harbor: String, building: int) -> bool:
	if _open.is_empty():
		var all: Dictionary = Data.read_json("res://data/rom.json", {})
		for r in all.get("rom", {}).values():
			if r.inn.has("harbor"): _open["%s/%d" % [r.inn.harbor, int(r.inn.building)]] = true
		_open["-"] = true
	return _open.has("%s/%d" % [harbor, building])
static var _open := {}

func _door(r: String) -> void:
	var o: Dictionary = rooms[r].inn
	var w: World = main.world
	var u := {"r": 1.8, "foot": true, "prio": 1, "label": func(): return rooms[r].label, "act": enter.bind(r), "ok": func(): return true, "room": r}
	if o.has("harbor"):
		var dr: Dictionary = w.harbors[o.harbor].doors[int(o.building)]
		u.pos = dr.p - dr.f * 0.9
		u.out = dr.p + dr.f * 0.2
		u.yaw = atan2(-dr.f.x, -dr.f.z)
	elif o.has("decor"):
		for e in Data.list("decor"):
			if e.model != o.decor or e.island != o.island: continue
			var p := Terrain.place(e.island, e.angle, e.dist)
			var y := deg_to_rad(e.get("yaw", 0.0) - e.angle) + PI
			var f := Vector3(-sin(y), 0, -cos(y))
			u.pos = p + f * float(o.front)
			u.pos.y = Terrain.height(u.pos.x, u.pos.z)
			u.out = p + f * (float(o.front) + 0.9)
			u.yaw = y
			if o.decor == "lighthouse":
				gallery = p + f * 1.75 + Vector3(0, 11.86, 0)
				w.uses.append({"room": r, "pos": gallery, "r": 2.6, "foot": true, "prio": 3, "label": func(): return "Klatre ned i fyret", "act": enter.bind(r, true),
					"ok": func(): return main.walker.active and main.walker.position.y > gallery.y - 2.0})
	else:
		var p := Data.one("pois", o.poi)
		if not w.poi_pos.has(p.id): return
		u.pos = w.poi_pos[p.id]
		u.poi = p.id
		# Første gang undersøker man stedet som før. Etterpå står døra åpen.
		u.ok = func(): return Game.S.visited.has(p.id)
		u.prio = 4
		u.foot = p.has("island")
		u.r = p.get("r", 6.0 if p.type in ["cave", "ruin", "wreck", "lighthouse"] else 3.6) if u.foot else 24.0
	doors[r] = u
	w.uses.append(u)

# --- Inn og ut -----------------------------------------------------------------------------
func enter(r: String, from_top := false) -> void:
	if busy or on: return
	busy = true
	var u: Dictionary = doors[r]
	by_boat = not u.foot
	var w: Walker = main.walker
	out_pos = u.get("out", w.position)
	out_yaw = u.get("yaw", w.rig.yaw + PI)
	if u.has("out"): out_pos.y = maxf(Terrain.height(out_pos.x, out_pos.z), 0.0) + 0.15
	main.boat.active = false
	w.active = false
	Sfx.play("door", -6.0)
	await main.ui.black(1.0, 0.4)
	build(r)
	var s: Array = d.start
	var p := Vector3(s[0], 0.05, s[1])
	var yaw := deg_to_rad(s[2])
	if from_top:
		p = Vector3(0.9, 3.15, -4.1)
		yaw = PI * 0.6
	w.inside = true
	_lamp_was = w.lamp_on
	if d.get("mork", false): w.lamp_on = true
	w.floor_y = DEEP - 6.0
	w.stone = d.get("gulv", "wood") == "stone"
	main._foot(node.position + p, yaw)
	if d.has("inn_lyd"): Sfx.play(d.inn_lyd, -8.0)
	main.world.threats.clear()
	_world(false)
	await get_tree().physics_frame
	await main.ui.black(0.0, 0.6)
	busy = false
	if visits == 0: main.ui.title(d.navn, d.under, 4.0)

func leave(top := false) -> void:
	if busy or not on: return
	busy = true
	main.walker.active = false
	Sfx.play("door", -6.0)
	await main.ui.black(1.0, 0.4)
	var boat := by_boat
	quit()
	if top: main._foot(gallery + Vector3(0, 0.1, 0), atan2(gallery.x - out_pos.x, gallery.z - out_pos.z))
	elif boat: main._sail()
	else: main._foot(out_pos, out_yaw)
	main.world.sky.snap()
	await get_tree().physics_frame
	main.save_now()
	await main.ui.black(0.0, 0.6)
	busy = false

## Rydder rommet med én gang. Brukes også ved lasting, besvimelse og når man går til menyen.
func quit() -> void:
	if not on: return
	on = false
	main.walker.inside = false
	if d.get("mork", false): main.walker.lamp_on = _lamp_was
	main.rig.cam.environment = null
	for k in d.get("sloyfer", {}): Sfx.loop(k, 0.0)
	_world(true)
	node.queue_free()
	node = null
	id = ""

## Skjuler verden og stanser det som regner på den, så rommet får hele maskinen for seg selv.
func _world(show: bool) -> void:
	var w: World = main.world
	w.indoors = not show
	w.set_meta("inside", not show)
	w.visible = show
	main.boat.visible = show
	if show:
		for e in _slept:
			if not is_instance_valid(e[0]): continue
			e[0].set_process(e[1])
			e[0].set_physics_process(e[2])
		_slept.clear()
		return
	for n in [w] + w.get_children():
		_slept.append([n, n.is_processing(), n.is_physics_processing()])
		n.set_process(false)
		n.set_physics_process(false)
	for l in ["sea_rough", "night"]: Sfx.loop(l, 0.0)
	Sfx.loop("sea_calm", d.get("sloyfer", {}).get("sea_calm", 0.0))
	Sfx.loop("wind", d.get("sloyfer", {}).get("wind", 0.06))
	# Regnet høres på taket, men ikke i berget.
	Sfx.loop("rain", snappedf(w.sky.now.rain * (0.0 if d.get("rom_klang", false) else 0.42), 0.06))

# --- Bygging -------------------------------------------------------------------------------
func build(r: String) -> void:
	on = true
	id = r
	d = rooms[r]
	_t = 0.0
	_snd = 5.0
	_dark = 0.0
	_wait = 3.0
	_stage = 0
	loops = 0
	_stare = 0.0
	_hand_at = -1
	_ghost = null
	seats = []
	_uses = []
	_lamps = []
	_people = []
	visits = int(Game.S.flags.get("rom_%s_inne" % id, 0))
	Game.S.flags["rom_%s_inne" % id] = visits + 1
	node = Node3D.new()
	add_child(node)
	var at: Vector3 = doors[r].pos
	node.position = Vector3(at.x, DEEP, at.z)
	model = Models.make("rom_" + r, null, true)
	node.add_child(model)
	_glass = null
	if _flame == null:
		_flame = ShaderMaterial.new()
		_flame.shader = load("res://shaders/glow.gdshader")
		_flame.set_shader_parameter("energy", 1.15)
		_paint = ShaderMaterial.new()
		_paint.shader = load("res://shaders/prop.gdshader")
		_paint.set_shader_parameter("malt", Models.malt)
		_paint.set_shader_parameter("wear", 0.45)
	_paint.set_shader_parameter("lift", d.get("loft", 0.62))
	for mi: MeshInstance3D in Models.meshes(model):
		var n := String(mi.name)
		if n.begins_with("Rom") or n.begins_with("Koll") or n == "Hylle" or n == "Doer": Models.collider(mi)
		if n.begins_with("Koll"): mi.visible = false
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var mt := mi.get_surface_override_material(i)
			if mt == Models.glow_fx: mi.set_surface_override_material(i, _flame)
			elif mt == Models.body: mi.set_surface_override_material(i, _paint)
		if n.begins_with("Vindu"):
			_glass = ShaderMaterial.new()
			_glass.shader = load("res://shaders/rom_vindu.gdshader")
			_glass.set_shader_parameter("malt", Models.malt)
			mi.material_override = _glass
	for l in d.lys: _lamp(Vector3(l[0], l[1], l[2]), Color(l[3]), l[4], l[5], l[6])
	for l in d.get("vinduslys", []): _lamp(Vector3(l[0], l[1], l[2]), Color.WHITE, l[3], l[4], -1.0)
	for m in d.get("modeller", []):
		var n := Models.make(m[0])
		node.add_child(n)
		n.position = Vector3(m[1], m[2], m[3])
		n.rotation.y = deg_to_rad(m[4])
		n.scale = Vector3.ONE * float(m[5])
	for p in d.get("folk", []):
		if _hours(p): _person(Data.one("npcs", p.npc), p)
	for p in d.get("gjester", []):
		if _hours(p): _person({}, p)
	for t in d.ting: _uses.append(t)
	_apply_moves()
	_start_room()
	var a: Array = d.luft
	env.ambient_light_color = Color(a[0])
	env.ambient_light_energy = a[1] * AMBIENT
	env.fog_light_color = Color(a[2])
	env.fog_density = a[3]
	env.glow_enabled = Settings.q() == 2
	env.glow_intensity = 0.6
	env.glow_hdr_threshold = 0.95
	main.rig.cam.environment = env
	SkyRig.innelys(Color(a[2]), a[3])
	_daylight()
	_make_glints()

func _hours(p: Dictionary) -> bool:
	var h: float = Game.S.hour
	return (h >= p.fra and h < p.til) if p.fra < p.til else (h >= p.fra or h < p.til)

func _lamp(p: Vector3, c: Color, r: float, e: float, flick: float) -> void:
	var o := OmniLight3D.new()
	o.position = p
	o.light_color = c
	o.omni_range = r
	o.omni_attenuation = 0.8
	e *= LAMPS
	o.light_energy = e
	o.light_specular = 0.3
	node.add_child(o)
	_lamps.append({"n": o, "e": e, "f": flick, "ph": randf() * 9.0})

## Lyset utenfra følger klokka og været da døra ble åpnet, og timene som går inne.
func _daylight() -> void:
	var h: float = Game.S.hour
	var day := smoothstep(5.0, 8.0, h) * (1.0 - smoothstep(18.5, 21.0, h))
	var warm := maxf(1.0 - absf(h - 6.8) / 1.6, 1.0 - absf(h - 19.2) / 1.8)
	var gloom: float = main.world.sky.now.gloom
	var c := Color(0.035, 0.055, 0.085).lerp(Color(0.60, 0.66, 0.66) * (1.0 - gloom * 0.55), day)
	c = c.lerp(Color(0.72, 0.42, 0.24), clampf(warm, 0.0, 1.0) * 0.6 * (1.0 - gloom))
	if _glass:
		_glass.set_shader_parameter("col", c)
		_glass.set_shader_parameter("regn", main.world.sky.now.rain)
	for l in _lamps:
		if l.f >= 0.0: continue
		l.n.light_color = c.lerp(Color.WHITE, 0.15)
		l.n.light_energy = l.e * maxf(0.10, c.get_luminance() * 2.2)

func _person(who: Dictionary, p: Dictionary) -> Dictionary:
	var n := Models.make(p.get("modell", who.get("model", "fisher")), Color(p.tint) if p.has("tint") else null)
	node.add_child(n)
	n.position = Vector3(p.at[0], -float(p.get("ned", 0.0)), p.at[1])
	n.rotation.y = deg_to_rad(p.at[2])
	var rec := {"node": n, "pos": n.global_position, "yaw": n.rotation.y, "ph": randf() * 9.0, "d": who, "says": p.get("sier", []), "n": 0}
	_people.append(rec)
	return rec

func _part(n: String) -> Node3D:
	return model.find_child(n, true, false)

func _apply_moves() -> void:
	for t in d.ting:
		if not t.has("flytt") or not Game.S.flags.has(flag(t)): continue
		var m := _part(t.flytt.del)
		m.position = Vector3(t.flytt.til[0], t.flytt.til[1], t.flytt.til[2])

func flag(t: Dictionary) -> String:
	return "rom_%s_%s" % [id, t.id]

func _make_glints() -> void:
	_glints = MultiMeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.17, 0.17)
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/rom_glimt.gdshader")
	q.material = mt
	_glints.multimesh = MultiMesh.new()
	_glints.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_glints.multimesh.mesh = q
	_glints.custom_aabb = AABB(Vector3(-20, -5, -50), Vector3(40, 15, 60))
	_glints.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.add_child(_glints)
	_refresh_glints()

func _refresh_glints() -> void:
	var l: Array = d.ting.filter(func(t): return not t.get("ut", false) and not t.has("tjeneste") and not t.get("galleri", false) and not Game.S.flags.has(flag(t)) and Game.check(t.get("hvis")))
	_glints.multimesh.instance_count = l.size()
	for i in l.size(): _glints.multimesh.set_instance_transform(i, Transform3D(Basis(), Vector3(l[i].at[0], l[i].at[1] + 0.16, l[i].at[2])))

# --- Bruk ------------------------------------------------------------------------------------
## Det nærmeste man ser på. Kalles fra main._find_use når man er inne.
func find() -> Dictionary:
	if busy or not on: return {}
	var w: Vector3 = main.walker.position - node.position
	var look: Vector3 = -main.rig.cam.global_basis.z
	var best := {}
	var bd := 1e9
	for t in _uses:
		if not Game.check(t.get("hvis")): continue
		var at := Vector3(t.at[0], t.at[1], t.at[2])
		var s := _score(at, w, look, t.r, t.get("dy", 2.0))
		if s < bd:
			bd = s
			var label: String = d.get("ut_navn", "Gå ut") if t.get("ut", false) else t.navn
			best = {"label": func(): return label, "act": use.bind(t)}
	for p in _people:
		var s := _score(p.pos - node.position + Vector3(0, 1.0, 0), w, look, 1.7, 2.0)
		if s >= bd or not p.node.visible: continue
		if p.d.is_empty() and p.says.is_empty(): continue
		bd = s
		best = {"label": func(): return "Snakk med " + p.d.name if not p.d.is_empty() else "Snakk med en gjest", "act": _speak.bind(p)}
	var u: Array = d.ut
	var e := _score(Vector3(u[0], 1.0, u[2]), w, look, d.get("ut_r", 1.25), 2.0)
	if e < bd: best = {"label": func(): return d.get("ut_navn", "Gå ut"), "act": leave}
	return best

func _score(at: Vector3, w: Vector3, look: Vector3, r: float, dy: float) -> float:
	var v := at - w
	var dist := Vector2(v.x, v.z).length()
	if dist > r or v.y < -1.0 or v.y > dy: return 1e9
	return dist - Vector2(v.x, v.z).normalized().dot(Vector2(look.x, look.z).normalized()) * 0.7

func _speak(p: Dictionary) -> void:
	if p.d.is_empty():
		main.ui.toast(p.says[p.n % p.says.size()])
		p.n += 1
		return
	main.rig.talk(p)
	main.ui.talk(p.d.dialogue, p.d)

func use(t: Dictionary) -> void:
	if t.get("ut", false):
		leave()
		return
	if t.get("galleri", false):
		leave(true)
		return
	if t.has("lyd"): Sfx.play(t.lyd, -4.0)
	if t.has("tjeneste"):
		main.ui.service(t.tjeneste)
		return
	var f := flag(t)
	var first: bool = not Game.S.flags.has(f)
	var text: Array = t.tekst if t.has("tekst") else call("_txt_" + t.dyn)
	if not first and t.has("etter"): text = t.etter
	# Effektene gis før teksten vises, så ingenting går tapt om spillet lukkes imens.
	Game.S.flags[f] = true
	main.ui.read(t.navn, text)
	if first:
		if t.has("do"): Game.apply(t.do.filter(func(e): return not e.has("give") or Data.ids.items.has(e.give[0])))
		if t.get("stubb", false):
			Game.start_quest("s25", "s1")
			Game.give("blyantstubb", 1)
			Game.update_quests()
		if t.has("flytt"):
			var v: Array = t.flytt.til
			create_tween().set_trans(Tween.TRANS_SINE).tween_property(_part(t.flytt.del), "position", Vector3(v[0], v[1], v[2]), 1.6).set_delay(0.3)
	if t.has("do_hver"): Game.apply(t.do_hver)
	if t.has("sett"): _stage = maxi(_stage, 1)
	_refresh_glints()
	main.save_now()

# --- Tekst som avhenger av deg -----------------------------------------------------------------
func _txt_bu_pult() -> Array:
	if visits == 0: return ["Et ark med ei halv setning: «Når du kommer inn, så sett deg ikke i stolen før»", "Blyanten er spisset i dag. Sponet ligger på gulvet, ennå krøllet."]
	return [["Setninga er ferdig: «Når du kommer inn, så sett deg ikke i stolen før den har snudd seg.»", "Blyanten er spisset igjen."],
		["Et nytt ark. «Du kom tilbake. Det var fint. Du har fått våte sokker.»", "Det har du."],
		["«Jeg skriver bare når du ikke ser. Det er ikke for å skremme deg. Det er for at det skal bli pent.»"],
		["Arket er blankt. Noen har strøket hånda over det, til det ble glatt.", "Blyanten er spisset så langt ned at det nesten ikke er mer igjen."]][mini(visits - 1, 3)]

func _txt_is_blokk() -> Array:
	if _ghost and _stage >= 2: return ["Blokka er hel og klar, uten en sprekk. Hulrommet inni har form som et menneske.", "Golvet foran er vått."]
	return ["En ung mann med lukkede øyne. Noen har festet en lapp på utsida: «Nummer 17. Ikke tin før betaling.»", "Du er nesten sikker på at øynene var lukket da du kom bort hit også."]

## Brevet handler om det du faktisk har gjort.
func _txt_brev_pult() -> Array:
	var S := Game.S
	var a := "«Kjære deg. Du har %d kroner i lomma og %s i båten." % [int(S.money), _catch()]
	var b := "Skroget er %s. Du har vært ute i %s, og du har sovet for lite." % ["helt" if S.hull > Game.up("hull") * 0.8 else "sprukket, men du sier det ikke til noen", "én dag" if S.day < 2 else "mange dager, og jeg vet hvor mange"]
	var c: String = ["Du tenkte på meg da du åpnet døra.»", "Du sa at du ikke skulle komme tilbake hit. Du sa det høyt, i båten.»", "Du leser dette med venstre hånd på pulten. Nå flyttet du den.»"][mini(visits, 2)]
	return [a + " " + b, c, "Blekket er vått. Den siste prikken er ikke satt ennå." if visits < 2 else "Mens du ser på, setter noen den siste prikken."]

func _catch() -> String:
	var S := Game.S
	if S.cargo.is_empty(): return "ingenting"
	return Data.thing_name(S.cargo[-1].id).to_lower() + (" og litt til" if S.cargo.size() > 1 else "")

# --- Hvert bilde ---------------------------------------------------------------------------------
func _process(dt: float) -> void:
	_slow -= dt
	if _slow <= 0.0:
		_slow = 0.5
		_evening()
		if on: _daylight()
	if not on or node == null: return
	_t += dt
	_dark = maxf(0.0, _dark - dt)
	for l in _lamps:
		if l.f < 0.0: continue
		var k: float = 1.0 - l.f * (0.5 + 0.5 * sin(_t * 9.0 + l.ph) * sin(_t * 5.3 + l.ph * 2.0) + 0.3 * sin(_t * 23.0 + l.ph))
		l.n.light_energy = l.e * k * (0.0 if _dark > 0.0 else 1.0)
	var cp: Vector3 = main.rig.global_position
	for p in _people:
		if not p.node.visible: continue
		_idle(p, cp)
	if busy: return
	_snd -= dt
	if _snd <= 0.0:
		_snd = randf_range(6.0, 17.0)
		var s: Array = d.get("lyder", [])
		if not s.is_empty(): Sfx.play(s[randi() % s.size()], -14.0, randf_range(0.8, 1.1))
	var f := "_tick_" + id
	if has_method(f): call(f, dt)
	# Skulle du falle gjennom noe, står du ved døra igjen.
	if main.walker.position.y < DEEP - 3.0: main.walker.place(node.position + Vector3(d.start[0], 0.1, d.start[1]), main.rig.yaw)

func loops_now() -> void:
	for k in d.get("sloyfer", {}): Sfx.loop(k, d.sloyfer[k] * (0.12 if k == "tavern" and (_hush > 0.0 or _people.is_empty()) else 1.0))
	Sfx.music(d.get("musikk", ""))

## Folk som er inne, skal ikke stå ute samtidig.
func _evening() -> void:
	if not Game.playing: return
	for r in rooms:
		for p in rooms[r].get("folk", []):
			for n in main.world.npcs:
				if n.d.id == p.npc: n.inne = _hours(p)

func _idle(p: Dictionary, cp: Vector3) -> void:
	var head: Node3D = p.node.find_child("Head", true, false)
	if head == null: return
	var want := Vector3(sin(_t * 0.7 + p.ph) * 0.05, sin(_t * 0.31 + p.ph) * 0.3, 0)
	if _hush > 0.0 or p.pos.distance_to(cp) < 2.4:
		var to: Vector3 = p.node.global_transform.affine_inverse() * cp
		want = Vector3(0, clampf(atan2(-to.x, -to.z), -1.2, 1.2), 0)
	head.rotation = head.rotation.lerp(want, 0.06)

## Kan spilleren se punktet nå?
func seen(p: Vector3) -> bool:
	return main.rig.cam.is_position_in_frustum(p) or main.rig.cam.is_position_in_frustum(p + Vector3(0, 0.7, 0))

func _me() -> Vector3:
	return main.walker.position - node.position

# --- Det som skjer når du ikke ser etter ------------------------------------------------------------
func _start_room() -> void:
	match id:
		"kro": _hush = 4.5
		"kirke":
			for z in d.benker.z:
				for x in d.benker.x: seats.append(Vector3(x, 0, z))
			seats.shuffle()
		"fremad":
			for i in 3: _part("Sover%d" % (i + 1)).visible = false
		"hule": _part("Haand").visible = false
		"iskjeller": _ice()
	if id != "kro": _hush = 0.0

func _tick_kro(dt: float) -> void:
	_hush = maxf(0.0, _hush - dt)
	_wait -= dt
	if _wait < 0.0 and _me().distance_to(Vector3(4.0, 0, -8.1)) < 3.0:
		_wait = randf_range(40.0, 80.0)
		Sfx.play("bank", -6.0)

## Kirka fylles når du ser en annen veg. De sitter vendt mot alteret, helt til det er mange nok.
func _tick_kirke(dt: float) -> void:
	_wait -= dt
	var dark := 1.0 if Game.is_night() else 0.0
	var most := int(2 + dark * 6 + (100.0 - Game.S.sanity) / 25.0)
	if _wait <= 0.0:
		_wait = randf_range(5.0, 11.0) * (1.0 - 0.5 * dark)
		if _people.size() < most and _t > 9.0:
			for i in seats.size():
				var p: Vector3 = node.position + seats[i]
				if seen(p + Vector3(0, 0.8, 0)) or p.distance_to(main.walker.position) < 2.6: continue
				var l: Array = d.benker.modeller
				var rec := _person({}, {"modell": l[_people.size() % l.size()], "at": [seats[i].x, seats[i].z, 0], "ned": d.benker.ned, "tint": "2c3634"})
				rec.still = true
				seats.remove_at(i)
				Sfx.play("creak%d" % randi_range(1, 3), -10.0)
				if _people.size() > 1: Game.sanity(-1.5)
				break
	# Når det er mange, snur de seg. Bare mens du ser bort.
	for r in _people:
		var head: Node3D = r.node.find_child("Head", true, false)
		if _people.size() >= 5 and not seen(r.pos + Vector3(0, 0.9, 0)):
			var to: Vector3 = r.node.global_transform.affine_inverse() * main.walker.position
			head.rotation = Vector3(0, clampf(atan2(-to.x, -to.z), -2.4, 2.4), 0)
		else: r.ph = r.ph
	# Går du bort til en av dem og ser vekk, er plassen tom og våt.
	for r in _people.duplicate():
		if r.pos.distance_to(main.walker.position) < 2.2 and not seen(r.pos + Vector3(0, 0.8, 0)):
			seats.append(r.pos - node.position - Vector3(0, r.pos.y - node.position.y, 0))
			r.node.queue_free()
			_people.erase(r)
			Sfx.play("drypp", -4.0)

## Stolen snur seg mot døra når du ser bort, og siden mot deg.
func _tick_bu(dt: float) -> void:
	_wait -= dt
	var c := Vector3(0.1, 0, -4.05)
	if _wait > 0.0 or seen(node.position + c + Vector3(0, 0.5, 0)): return
	_wait = randf_range(14.0, 30.0)
	var s := _part("Stol")
	var v := _me() - c
	var a := PI if _stage == 0 and visits == 0 else atan2(-v.x, -v.z)
	_stage += 1
	s.transform = Transform3D(Basis(Vector3.UP, a), c + Vector3(0, 0, 0.12)) * Transform3D(Basis(), -c)
	Sfx.play("creak1", -12.0)
	if _stage > 1: Game.sanity(-1.0)

## Den perfekte hånda følger etter deg ut.
func _tick_hule(dt: float) -> void:
	if _stage == 0 or not Game.S.flags.has("rom_hule_perfekt"): return
	_wait -= dt
	var h := _part("Haand")
	if _wait > 0.0: return
	var w: Vector3 = main.walker.position
	if h.visible and seen(h.global_position):
		_stare += dt
		return
	for i in range(d.hender.size() - 1, -1, -1):
		var q: Array = d.hender[i]
		var p := node.position + Vector3(q[0], q[1], q[2])
		var dist := p.distance_to(w)
		if i == _hand_at or dist < 2.5 or dist > 8.0 or seen(p): continue
		h.position = Vector3(q[0], q[1], q[2])
		h.rotation.y = deg_to_rad(q[3])
		var f := Vector3(sin(h.rotation.y), 0, cos(h.rotation.y))      # inntil berget
		var hit := node.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(p + f * 0.4, p - f * 1.8))
		if hit: h.global_position = hit.position + hit.normal * 0.04
		h.visible = true
		_hand_at = i
		_wait = 3.0
		Sfx.play("drypp", -8.0)
		if _stare > 0.4: Game.sanity(-2.0)
		_stare = 0.0
		return

## Blokker av klar is med noen inni.
func _ice() -> void:
	var mt := ShaderMaterial.new()
	mt.shader = load("res://shaders/rom_is.gdshader")
	mt.set_shader_parameter("malt", Models.malt)
	for i in d["is"].size():
		var q: Array = d["is"][i]
		var o := MeshInstance3D.new()
		var b := BoxMesh.new()
		b.size = Vector3(1.15, 2.0, 1.05)
		o.mesh = b
		o.material_override = mt
		o.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.add_child(o)
		o.position = Vector3(q[0], 1.08, q[1])
		Models.collider(o)
		var n := Models.make(q[2], Color("4a5c60"))
		node.add_child(n)
		n.position = Vector3(q[0], 0.09, q[1])
		n.rotation.y = deg_to_rad(q[3]) + PI
		if i == 1: _ghost = n

## Etter at du har lest registeret, er det én mindre i isen og én mer i rommet.
func _tick_iskjeller(dt: float) -> void:
	if _ghost == null: return
	var g := _ghost
	match _stage:
		1:
			if not seen(g.global_position + Vector3(0, 0.8, 0)):
				_stage = 2
				g.position = Vector3(0.5, 0, -2.3)
				g.rotation.y = PI
				Sfx.play("is", -2.0)
				Sfx.one_of("step_stone", 3, -4.0)
		2:
			var p := g.global_position + Vector3(0, 1.2, 0)
			if seen(p): _stare += dt
			var near := p.distance_to(main.walker.position) < 4.2
			if (_stare > 1.4 and not seen(p)) or near:
				if near:
					_dark = 0.7
					main.world.threats.scare.emit(0.7)
				g.visible = false
				_stage = 3
				Game.sanity(-7.0)

## Bak lugaren er det en lugar til. Den er lik, til siste flekk, så du merker ikke at du flyttes.
func _tick_fremad(_dt: float) -> void:
	var door := _part("Doer")
	if door == null: return
	if loops < 3 and _me().z < -4.0 - SEG * 2.0 - 1.2:
		loops += 1
		main.walker.position.z += SEG
		main.rig.global_position.z += SEG
		_dark = 0.45
		_part("Sover%d" % loops).visible = true
		Sfx.play("clank", -9.0)
		Sfx.play("pust", -10.0 + loops * 3.0)
		Game.sanity(-2.0)
		if loops == 3:
			door.queue_free()
			Sfx.play("creak2", -3.0)

func rate() -> float:
	return d.get("ro_natt", d.get("ro", 0.0)) if Game.is_night() else d.get("ro", 0.0)
