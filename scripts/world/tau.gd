class_name Tau
extends MeshInstance3D
## Tau som henger: punkter med treghet som trekkes av tyngde og vind og holdes sammen i riktig lengde (Verlet).
## Brukes til fortøyningene mellom Terna og kaia.

const N := 11
var fys: Fysikk
var liner := []        # {a: Callable, b: Callable, l: lengde, p: punkter, o: forrige}
var _kai := ""
var _im := ImmediateMesh.new()

func _ready() -> void:
	mesh = _im
	top_level = true
	var m := StandardMaterial3D.new()
	m.albedo_color = Color("4a3c28")
	m.roughness = 1.0
	material_override = m
	custom_aabb = AABB(Vector3(-2000, -20, -2000), Vector3(4000, 60, 4000))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func lag() -> void:
	_kai = ""
	liner.clear()
	_im.clear_surfaces()

## Kaia båten ligger ved, eller tom tekst.
func _ved() -> String:
	var b := fys.boat
	if b.active: return ""
	for id in fys.world.harbors:
		if Vector2(fys.world.harbors[id].berth.x - b.position.x, fys.world.harbors[id].berth.z - b.position.z).length() < 4.0: return id
	return ""

func _fest(h: Dictionary) -> void:
	var b := fys.boat
	var ut: Vector3 = ((h.tip - h.center) * Vector3(1, 0, 1)).normalized()
	var side: Vector3 = ((h.berth - h.tip) * Vector3(1, 0, 1))
	side = (side - ut * side.dot(ut)).normalized()
	var mot := signf(b.global_basis.x.dot(-side))    # hvilken side av båten som vender mot kaia
	for e in [[Vector3(0.62 * mot, 1.72, -3.7), 2.2], [Vector3(1.10 * mot, 1.12, 3.7), -3.4]]:
		# Let innover til det er planker å feste i. Kaiene er ulikt brede.
		var feste: Vector3 = h.berth - side * 3.75 + ut * e[1] + Vector3(0, 1.28, 0)
		for k in 20:
			var q: Vector3 = h.berth - side * (2.4 + k * 0.2) + ut * e[1]
			var hit := get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3(0, 2.4, 0), q + Vector3(0, 0.6, 0), 1))
			if hit:
				feste = hit.position - side * 0.18 + Vector3(0, 0.05, 0)
				break
		var fra: Vector3 = e[0]
		var a := b.global_transform * fra
		var l := a.distance_to(feste) * 1.10 + 0.15
		var p := PackedVector3Array()
		for i in N: p.append(a.lerp(feste, i / (N - 1.0)))
		liner.append({"fra": fra, "til": feste, "l": l, "p": p, "o": p.duplicate()})

func _physics_process(d: float) -> void:
	if fys.boat == null or not Game.playing: return
	var k := _ved()
	if k != _kai:
		_kai = k
		liner.clear()
		_im.clear_surfaces()
		if k != "": _fest(fys.world.harbors[k])
	if liner.is_empty(): return
	var cam := get_viewport().get_camera_3d()
	if cam == null or cam.global_position.distance_to(fys.boat.position) > 70.0: return
	for s in liner:
		var p: PackedVector3Array = s.p
		var o: PackedVector3Array = s.o
		var g := Vector3(fys.vind.x * 0.25, -Fysikk.G, fys.vind.z * 0.25) * d * d
		for i in range(1, N - 1):
			var x := p[i]
			p[i] = x + (x - o[i]) * 0.985 + g
			o[i] = x
		p[0] = fys.boat.global_transform * (s.fra as Vector3)
		p[N - 1] = s.til
		var w: float = s.l / (N - 1)
		for it in 8:
			for i in N - 1:
				var v := p[i + 1] - p[i]
				var l := v.length()
				if l <= w or l < 0.001: continue      # tau kan ikke skyve
				var c := v * ((l - w) / l)
				if i == 0: p[1] -= c
				elif i == N - 2: p[i] += c
				else:
					p[i] += c * 0.5
					p[i + 1] -= c * 0.5
		s.p = p
		s.o = o
	_tegn()

func _tegn() -> void:
	_im.clear_surfaces()
	_im.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in liner:
		var p: PackedVector3Array = s.p
		var ring := []
		for i in N:
			var t := (p[mini(i + 1, N - 1)] - p[maxi(i - 1, 0)]).normalized()
			var x := t.cross(Vector3.UP if absf(t.y) < 0.95 else Vector3.RIGHT).normalized()
			ring.append([x, t.cross(x)])
		for i in N - 1:
			for k in 4:
				for c in [[i, k], [i + 1, k], [i, k + 1], [i, k + 1], [i + 1, k], [i + 1, k + 1]]:
					var a: float = c[1] * TAU / 4.0
					var n: Vector3 = ring[c[0]][0] * cos(a) + ring[c[0]][1] * sin(a)
					_im.surface_set_normal(n)
					_im.surface_add_vertex(p[c[0]] + n * 0.028)
	_im.surface_end()

## Hvor hardt tauene drar i båten akkurat nå, 0 når de er slakke.
func stramt() -> float:
	var m := 0.0
	for s in liner: m = maxf(m, (s.p[0] as Vector3).distance_to(s.p[N - 1]) / s.l)
	return m
