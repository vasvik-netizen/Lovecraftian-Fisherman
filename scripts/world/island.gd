class_name Island
extends Node3D
## Bygger én øy: terreng, planter, havn, folk og funnsteder.

var d: Dictionary
var world: Node3D
var near := Node3D.new()      # detaljer som bare vises tett på
var mid := Node3D.new()       # trær, hus
var low: MeshInstance3D
var high: MeshInstance3D
var rng := RandomNumberGenerator.new()
var blocked := []             # [Vector2, radius] der det ikke skal vokse trær
var tight := []               # det samme for gress og lyng
var statics := []             # modeller som slås sammen til få tegnekall

func build(data: Dictionary, w: Node3D) -> void:
	d = data
	world = w
	rng.seed = int(d.seed)
	add_child(near)
	add_child(mid)
	high = _mesh(1)
	low = _mesh(4)
	for h in Data.list("harbors"):
		if h.island == d.id: _harbor(h)
	for o in Data.list("decor"):
		if o.island == d.id: _decor(o)
	for p in Data.list("pois"):
		if p.get("island", "") == d.id: _block(Terrain.place(d.id, p.angle, p.dist), 5.0)
	for p in Data.list("npcs"):
		if p.get("island", "") == d.id: _block(Terrain.place(d.id, p.angle, p.dist), 3.0)
	_scatter()
	_cliffs()

func finish() -> void:
	world.fysikk.overta(self)
	for parent in [mid, near]: _merge(parent)

## Slår sammen alt som står stille. Uten dette blir ei havn flere hundre tegnekall.
func _merge(parent: Node3D) -> void:
	for glow in [false, true]:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var n := 0
		for s in statics:
			if s.get_parent() != parent: continue
			for mi: MeshInstance3D in Models.meshes(s):
				if mi.mesh == null: continue
				for i in mi.mesh.get_surface_count():
					if (mi.get_surface_override_material(i) == Models.glow) == glow:
						st.append_from(mi.mesh, i, mi.global_transform)
						n += 1
		if n == 0: continue
		var out := MeshInstance3D.new()
		out.mesh = st.commit()
		out.material_override = Models.glow if glow else Models.body
		parent.add_child(out)
	for s in statics:
		if s.get_parent() == parent:
			for mi: MeshInstance3D in Models.meshes(s): mi.mesh = null

func _mesh(step: int) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = Terrain.mesh(d.id, step)
	m.material_override = world.terrain_mat
	add_child(m)
	return m

func _block(p: Vector3, r: float) -> void:
	blocked.append([Vector2(p.x, p.z), r])

func update(cam: Vector3) -> void:
	var q: float = Vector2(cam.x - d.x, cam.z - d.z).length() - d.radius
	var s: float = [0.7, 1.0, 1.4][Settings.q()] * Settings.far_k
	high.visible = q < [90.0, 200.0, 360.0][Settings.q()]
	low.visible = not high.visible
	near.visible = q < 110.0 * s
	mid.visible = q < 750.0 * s

func put(model: String, pos: Vector3, yaw: float, parent: Node3D, solid := false, scale := 1.0) -> Node3D:
	var n := Models.make(model)
	parent.add_child(n)
	n.global_position = pos
	n.rotation.y = yaw
	n.scale = Vector3.ONE * scale
	# Løv er luft: av trær og busker er det bare stammen som stopper noen.
	if solid and model in Models.KORT: world.trunks.append([Vector2(pos.x, pos.z), 0.25 * scale])
	elif solid: Models.collider(n)
	# Husene har et eget lag med småting: garn, tau, stiger, skodder og ved.
	if solid and Settings.q() > 0 and Models.has("rik_" + model): put("rik_" + model, pos, yaw, near, false, scale)
	# Planter svaier etter høyden over sin egen fot, så de kan ikke slås sammen med resten.
	if model in Models.KORT:
		if d.id == "umaloya":
			for mi: MeshInstance3D in Models.meshes(n): mi.set_surface_override_material(0, Models.plant_live)
		return n
	if model == "klessnor":
		for mi: MeshInstance3D in Models.meshes(n):
			mi.set_surface_override_material(0, Models.plagg())
			mi.visibility_range_end = 120.0
		return n
	statics.append(n)
	return n

func _decor(o: Dictionary) -> void:
	var p := Terrain.place(d.id, o.angle, o.dist)
	if o.has("at"): p = Vector3(d.x + o.at[0], Terrain.height(d.x + o.at[0], d.z + o.at[1]), d.z + o.at[1])
	var n := put(o.model, p, deg_to_rad(o.get("yaw", 0.0) - o.angle) + PI, mid, o.get("solid", false) or o.model == "whale_carcass")
	_block(p, 7.0)
	tight.append([Vector2(p.x, p.z), 5.0])
	if o.get("beam", false): world.add_beam(n)

const FRONT := {"boathouse": 10.2, "church": 8.6, "tavern": 7.4, "lighthouse": 5.4}

# --- Havn --------------------------------------------------------------------
func _harbor(h: Dictionary) -> void:
	var out := Terrain.dir(h.angle)
	var o3 := Vector3(out.x, 0, out.y)
	var side := Vector3(-out.y, 0, out.x)
	var rr := minf(34.0, d.radius * 0.24)
	var c := Terrain.place(d.id, h.angle, 1.0 - rr * 0.95 / d.radius)
	_block(c, rr * 1.15)
	var pl := Landmarks.harbor(h.id)
	# Finn strandlinja og bygg kaia utover til det er dypt nok.
	var p := c
	while Terrain.height(p.x, p.z) > 1.15 and p.distance_to(c) < 120.0: p += o3
	var yaw := atan2(-out.x, -out.y)
	var start := p - o3 * 3.0
	var k := 0
	var q := start
	while k < 20:
		q = start + o3 * (k * 4.0)
		q.y = 0.0
		put(pl.get("pier", "pier_section"), q, yaw, mid, true)
		world.obstacles.append([Vector2(q.x, q.z), 2.0])
		k += 1
		var by2 := q + side * 5.7
		if k > 4 and Terrain.height(q.x, q.z) < -3.6 and Terrain.height(by2.x, by2.z) < -3.0 and Terrain.height(by2.x - o3.x * 4.0, by2.z - o3.z * 4.0) < -2.4: break
	var tip := q + o3 * 5.0
	for e in [[-6.5, 9.0], [-7.5, -7.0]]:
		var b: Vector3 = tip + side * e[0] + o3 * e[1]
		if pl.get("bukk", true) and Terrain.height(b.x, b.z) < -1.5 and Terrain.height(b.x, b.z) > -7.0:
			put("palebukk", Vector3(b.x, 0, b.z), k * 1.3, mid)
			world.obstacles.append([Vector2(b.x, b.z), 0.8])
	var pe := put(pl.get("pier_end", "pier_end"), tip, yaw, mid, true)
	world.obstacles.append([Vector2(tip.x, tip.z), 3.6])
	var glow := Color(pl.get("lamp", "ffb86b"))
	var lamp := pe.find_child("Lamp*", true, false)
	world.add_lamp(lamp.global_position if lamp else pe.to_global(Vector3(1.94, 3.4, -2.64)), glow, 16.0, mid)
	var berth := tip - o3 * 5.0 + side * 5.7
	berth.y = 0.0
	world.harbors[h.id] = {"d": h, "tip": tip, "berth": berth, "yaw": yaw, "center": c, "deck": Vector3(tip.x, 1.2, tip.z) - o3 * 5.0, "island": d.id}
	# Hus i bue rundt plassen, med døra mot midten.
	var n: int = h.buildings.size()
	var doors := []
	var houses := []
	for i in n:
		var a := 0.0 if n == 1 else lerpf(-1.95, 1.95, i / float(n - 1))
		var v := (-o3).rotated(Vector3.UP, -a)
		var r := rr * (0.86 if absf(a) < 1.0 else 0.8)
		var bp := c + v * r
		if h.buildings[i] == "lighthouse": bp = c + v * r * 1.15
		var to := c - bp
		var by := atan2(-to.x, -to.z) + rng.randf_range(-0.12, 0.12)
		var front: float = FRONT.get(h.buildings[i], 5.6)
		var model: String = h.buildings[i]
		# Eget hus og egen plass, hvis havna har det.
		var own: Array = pl.get("buildings", [])
		if i < own.size():
			model = own[i].model
			front = own[i].front
			bp = Landmarks.at(c, o3, own[i].x, own[i].z)
			by = yaw + deg_to_rad(own[i].yaw)
		bp.y = Terrain.height(bp.x, bp.z)
		var b := put(model, bp, by, mid, true, own[i].get("scale", 1.0) if i < own.size() else 1.0)
		houses.append(b)
		tight.append([Vector2(bp.x, bp.z), 6.5])
		var fwd := -b.global_basis.z
		var door = bp + fwd * front
		door.y = Terrain.height(door.x, door.z)
		doors.append({"p": door, "f": fwd, "s": b.global_basis.x})
		if h.buildings[i] == "lighthouse": world.add_beam(b)
		if i % 2 == 0: world.add_lamp(door + Vector3(0, 2.6, 0), glow.lerp(Color(1.0, 0.66, 0.36), 0.4), 11.0, mid)
	world.harbors[h.id].doors = doors
	world.marks.dress(h, self, c, o3, yaw, houses)
	_props(h, c, rr, side, o3, doors)
	# Folk foran husene sine, tjenester ved døra.
	var used := {}
	var loose := 0
	for npc in Data.list("npcs"):
		if npc.get("harbor", "") != h.id: continue
		var np: Vector3
		var face: Vector3
		if npc.has("at"):
			# Fast plass: [x langs land, z mot sjøen, vending], eller ["kai", meter fra enden, vending]. 0 grader ser mot sjøen.
			var sp: Array = npc.at
			np = tip - o3 * float(sp[1]) - side * 1.15 if sp[0] is String else Landmarks.at(c, o3, sp[0], sp[1])
			face = o3.rotated(Vector3.UP, deg_to_rad(float(sp[2])))
		elif npc.get("building") != null and int(npc.building) < doors.size():
			var dr: Dictionary = doors[int(npc.building)]
			var cnt: int = used.get(int(npc.building), 0)
			used[int(npc.building)] = cnt + 1
			np = dr.p + dr.f * 0.8 + dr.s * (1.9 + cnt * 1.7)
			face = dr.f
		else:
			np = c + side * (5.0 - loose * 9.0) + o3 * (6.0 + loose * 2.0)
			face = -o3 if loose % 2 else side
			loose += 1
		np.y = 1.2 if npc.get("at", [0])[0] is String else Terrain.height(np.x, np.z)
		world.add_npc(npc, np, atan2(-face.x, -face.z), near)
	var where := {"market": ["shop", 0], "store": ["shop", 0], "shipyard": ["boathouse", 1], "bed": ["tavern", -1]}
	var stack := {}
	for s in h.services:
		var bi: int = h.buildings.find(where[s][0])
		if bi < 0 and s == "bed": bi = h.buildings.find("house_a")
		if bi < 0: bi = clampi(where[s][1], 0, n - 1)
		bi = int(pl.get("service_at", {}).get(s, bi))
		var cnt2: int = stack.get(bi, 0)
		stack[bi] = cnt2 + 1
		if Interiors.opens(h.id, bi): cnt2 += 1    # døra er til å gå inn i
		var dr2: Dictionary = doors[bi]
		# Egne hus har «front» tett på veggen, så tjenesten må stå utenfor den.
		var inn := 0.5 if bi < pl.get("buildings", []).size() else 1.4
		world.add_service(h, s, dr2.p - dr2.f * inn - dr2.s * (cnt2 * 2.4), near)
	if Handel.has_board(h.id): _board(h, c, start, o3, side, yaw)

## Oppslagstavla står der kaia møter land, på den siden det er plass.
func _board(h: Dictionary, c: Vector3, start: Vector3, o3: Vector3, side: Vector3, yaw: float) -> void:
	var best := Vector3.INF
	var far := -1.0
	for back in [1.5, 3.5, 5.5, 7.5, 9.5]:
		for k in [3.4, -3.4, 4.6, -4.6]:
			var p: Vector3 = start - o3 * back + side * k
			p.y = Terrain.height(p.x, p.z)
			if p.y < 1.0: continue
			var room := 9.0
			for s in statics: room = minf(room, Vector2(s.global_position.x - p.x, s.global_position.z - p.z).length())
			for u in world.uses: room = minf(room, Vector2(u.pos.x - p.x, u.pos.z - p.z).length() - 1.5)
			if room > far + 0.3:
				far = room
				best = p
	if far < 0.0: best = Landmarks.at(c, o3, 3.4, 6.0)
	var m := MeshInstance3D.new()
	m.mesh = Handel.board_mesh(h.id)
	m.material_override = Models.body
	m.visibility_range_end = 140.0
	near.add_child(m)
	m.global_position = best
	m.rotation.y = yaw        # lappene vender inn mot tunet
	_block(best, 2.5)
	tight.append([Vector2(best.x, best.z), 1.2])
	world.trunks.append([Vector2(best.x, best.z), 0.5])
	world.add_service(h, "board", best - o3 * 1.5, near)

func _props(h: Dictionary, c: Vector3, rr: float, side: Vector3, o3: Vector3, doors: Array) -> void:
	var kinds: Array = ["crate", "barrel", "net_rack", "fish_rack", "rope_coil", "crab_pot", "cart", "bench", "anchor", "lamp_post", "crate", "barrel", "fish_rack", "crab_pot"]
	kinds = Landmarks.harbor(h.id).get("props", kinds)
	if kinds.is_empty(): return
	for i in 14 + int(rr * 0.2):
		var a := rng.randf() * TAU
		var r := rr * rng.randf_range(0.42, 0.62)
		var p := c + Vector3(cos(a) * r, 0, sin(a) * r)
		# Hold gangveien ned til kaia fri.
		if absf((p - c).dot(side)) < 3.5: continue
		if Terrain.on_trail(d.id, p.x, p.z): continue
		p.y = Terrain.height(p.x, p.z)
		if p.y < 0.8: continue
		# Aldri foran ei dør eller oppi noe annet.
		if doors.any(func(e): return e.p.distance_to(p) < 4.5): continue
		if blocked.any(func(e): return e[1] < 10.0 and e[0].distance_to(Vector2(p.x, p.z)) < e[1]): continue
		put(kinds[i % kinds.size()], p, rng.randf() * TAU, near, true)
	# Tette klynger av utstyr inntil husveggene og langs kanten av tunet.
	var heaps: Array = Landmarks.harbor(h.id).get("heaps", ["klynge_a", "klynge_b", "klynge_d", "klynge_e", "klynge_c"])
	if heaps.is_empty(): return
	var spots := []
	for e in doors:
		for k in [-1.0, 1.0]: spots.append([e.p - e.f * 1.7 + e.s * k * rng.randf_range(5.6, 6.6), atan2(-e.f.x, -e.f.z)])
	for i in [8, 16, 22][Settings.q()]:
		var a := rng.randf() * TAU
		spots.append([c + Vector3(cos(a), 0, sin(a)) * rr * rng.randf_range(0.55, 1.0), rng.randf() * TAU])
	var n := 0
	for e in spots:
		var p: Vector3 = e[0]
		p.y = Terrain.height(p.x, p.z)
		var q := Vector2(p.x, p.z)
		if p.y < 1.0 or absf((p - c).dot(side)) < 5.0 or Terrain.slope(p.x, p.z).length() > 0.3: continue
		if doors.any(func(o): return o.p.distance_to(p) < 5.0): continue
		if blocked.any(func(o): return o[1] < 10.0 and o[0].distance_to(q) < o[1] + 1.0): continue
		var path := false
		for k in 8:
			if Terrain.on_trail(d.id, p.x + cos(k * TAU / 8.0) * 3.0, p.z + sin(k * TAU / 8.0) * 3.0): path = true
		if path: continue
		put(heaps[n % heaps.size()], p, e[1], near, true)
		_block(p, 3.0)
		tight.append([q, 1.8])
		n += 1

# --- Planter og stein ----------------------------------------------------------
const FLORA := {
	"gress": {"pine_b": 6, "birch_dead": 10, "rock_a": 26, "rock_c": 14, "grass_tuft": 1300, "heather": 900, "driftwood": 12, "kelp_pile": 18},
	"furu": {"pine_a": 210, "pine_b": 120, "tree_twisted": 14, "rock_a": 30, "rock_c": 16, "grass_tuft": 800, "heather": 800, "driftwood": 14, "kelp_pile": 16},
	"stein": {"birch_dead": 10, "rock_a": 60, "rock_b": 60, "rock_c": 46, "grass_tuft": 520, "heather": 520, "driftwood": 20, "kelp_pile": 22},
	"myr": {"tree_twisted": 22, "birch_dead": 26, "reed": 1000, "rock_a": 12, "grass_tuft": 800, "heather": 300, "driftwood": 26, "kelp_pile": 50},
	"aske": {"birch_dead": 14, "tree_twisted": 8, "rock_a": 40, "rock_b": 34, "rock_c": 24, "grass_tuft": 90, "driftwood": 20, "kelp_pile": 8},
}

# Kommer etter alt det andre og låner tilfeldighetene, så ingenting annet flytter seg.
const EKSTRA := {
	"gress": {"bregne": 160, "kjeks": 170},
	"furu": {"bregne": 420, "kjeks": 60},
	"stein": {"bregne": 70, "kjeks": 60},
	"myr": {"bregne": 120, "kjeks": 200},
	"aske": {},
}

func _scatter() -> void:
	var area: float = pow(d.radius / 200.0, 2.0)
	var dens: float = [0.35, 0.8, 1.2][Settings.q()]
	var flora: Dictionary = FLORA[d.biome].duplicate()
	flora.merge(Landmarks.island(d.id).get("flora", {}), true)
	var trail := Landskap.trail(d.id)
	var state := 0
	if d.id != "umaloya":
		for k in EKSTRA[d.biome]: flora[k] = EKSTRA[d.biome][k]
	for kind in flora:
		if state == 0 and kind in ["bregne", "kjeks"]: state = rng.state
		var small: bool = kind in ["bregne", "kjeks", "grass_tuft", "heather", "reed", "kelp_pile", "flower_tuft", "kelp_tall"]
		var beach: bool = kind in ["driftwood", "kelp_pile", "reed"]
		var tree: bool = kind.begins_with("pine") or kind.begins_with("birch") or kind == "tree_twisted"
		var want := int(flora[kind] * area * (dens * 3.5 if small else maxf(dens, 0.7)))
		# De nye tustene er tettere enn de gamle, så lav kvalitet trenger færre av dem.
		if Settings.q() == 0 and kind in ["grass_tuft", "heather", "bregne", "kjeks"]: want = int(want * 0.4)
		var list: Array[Transform3D] = []
		var tries := 0
		var heart := Vector3.ZERO
		var left := 0
		while list.size() < want and tries < want * 6:
			tries += 1
			var a := rng.randf() * 360.0
			var t := rng.randf_range(0.93, 1.0) if beach else sqrt(rng.randf()) * 0.95
			if kind == "kelp_tall": t = rng.randf_range(0.78, 0.98)    # tare på feil side av flomålet
			var p := Terrain.place(d.id, a, t)
			# De fleste småplantene står der folk går. Langt fra stien er det nok med noen få.
			if small and not beach and left <= 0 and not trail.is_empty() and rng.randf() < 0.7:
				var c: Vector2 = trail[rng.randi() % trail.size()] + Vector2.from_angle(a) * rng.randf_range(3.0, 17.0)
				p = Vector3(c.x, Terrain.height(c.x, c.y), c.y)
			# Plantene står i klynger, ikke jevnt utover: noen få spirer, og resten tett rundt dem.
			if small and not beach and left > 0:
				left -= 1
				var off := Vector2.from_angle(a) * (0.4 + rng.randf() * rng.randf() * 3.4)
				p = Vector3(heart.x + off.x, 0, heart.z + off.y)
				p.y = Terrain.height(p.x, p.z)
			elif small:
				heart = p
				left = rng.randi_range(3, 11)
			if p.y < (0.1 if beach else 1.7): continue
			var sl := Terrain.slope(p.x, p.z).length()
			if (small or tree) and (sl > 0.75 or Terrain.vann(d.id, p.x, p.z)): continue
			if tree and _sparse(p): continue
			var bad := Terrain.on_trail(d.id, p.x, p.z)
			for b in (tight if small else blocked):
				if Vector2(p.x, p.z).distance_to(b[0]) < b[1]: bad = true
			if bad: continue
			var s := rng.randf_range(0.7, 1.45) * (1.5 if small else 1.0)
			if kind == "kelp_tall": s *= 0.62
			var up := Vector3.UP
			var yaw := rng.randf() * TAU
			if tree: yaw = rng.randf_range(-0.5, 0.5)    # alle bøyd av samme vind
			list.append(Transform3D(Basis(up, yaw).scaled(Vector3(s, s * rng.randf_range(0.85, 1.2), s)), p - Vector3(0, 0.12, 0)))
			if tree and d.radius < 400: world.trunks.append([Vector2(p.x, p.z), 0.35 * s])
			elif kind.begins_with("rock") and s > 0.9: world.trunks.append([Vector2(p.x, p.z), 0.85 * s])
		_multi(kind, list, near if small or beach else mid, (Models.plant_live if d.id == "umaloya" else Models.plant) if small or tree else Models.body)
	if state != 0: rng.state = state

## Kantete klipper langs vannkanten og i de bratte bakkene. De gir øya mørk silhuett og bryter opp det myke terrenget.
func _cliffs() -> void:
	var r2 := RandomNumberGenerator.new()
	r2.seed = int(d.seed) + 77
	var amount: float = Landmarks.island(d.id).get("cliffs", 1.0) * [0.4, 0.8, 1.0][Settings.q()]
	var shore := int(d.radius * 0.34 * amount)
	var steep := int(d.radius * d.radius * 0.0016 * amount)
	var set_out := []
	for i in (shore + steep) * 14:
		var at_sea := shore > 0
		if not at_sea and steep <= 0: break
		var p := Terrain.place(d.id, r2.randf() * 360.0, r2.randf_range(0.97, 1.015) if at_sea else sqrt(r2.randf_range(0.06, 0.92)))
		if at_sea and (p.y < -0.9 or p.y > 1.5): continue
		var g := Terrain.slope(p.x, p.z)
		if not at_sea and (p.y < 3.0 or g.length() < 0.34): continue
		var s := r2.randf_range(0.55, 1.25) * (1.0 if at_sea else 1.15)
		var c := Vector2(p.x, p.z)
		# God plass til stier, hus, folk og kaier.
		if blocked.any(func(b): return b[0].distance_to(c) < b[1] + 4.5 * s) or Terrain.vann(d.id, c.x, c.y): continue
		if set_out.any(func(b): return b.distance_to(c) < 7.0): continue
		if world.obstacles.any(func(b): return b[0].distance_to(c) < b[1] + 9.0): continue
		var near_path := false
		for k in 12:
			for r in [2.5, 5.5]:
				if Terrain.on_trail(d.id, p.x + cos(k * TAU / 12.0) * r * s, p.z + sin(k * TAU / 12.0) * r * s): near_path = true
		if near_path: continue
		set_out.append(c)
		if at_sea: shore -= 1
		else: steep -= 1
		var kind: String = ["klippe_b", "klippe_a", "klippe_b", "klippe_c"][r2.randi() % 4] if at_sea else ["klippe_b", "klippe_a", "klippe_b"][r2.randi() % 3]
		put(kind, p - Vector3(0, 0.35 + g.length() * 2.4, 0), atan2(-g.y, g.x) + r2.randf_range(-0.4, 0.4), mid, false, s)
		world.trunks.append([c, 2.3 * s])

func _sparse(p: Vector3) -> bool:
	return Terrain.isl[d.id].noise.get_noise_2d(p.x * 1.7 + 333.0, p.z * 1.7) < -0.12

func _multi(kind: String, list: Array[Transform3D], parent: Node3D, mat: Material) -> void:
	if list.is_empty(): return
	# Del i fire ruter, så det som er bak kameraet slipper å tegnes.
	var parts := {}
	for t in list:
		var key := Vector2i(int(t.origin.x > d.x), int(t.origin.z > d.z))
		if not parts.has(key): parts[key] = []
		parts[key].append(t)
	for key in parts:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = Models.mesh(kind)
		mm.instance_count = parts[key].size()
		for i in parts[key].size(): mm.set_instance_transform(i, parts[key][i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if parent == mid else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi)
