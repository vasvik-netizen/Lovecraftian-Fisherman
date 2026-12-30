extends Node
## Prøver av rommene. «rom alle» går inn i hvert rom, ser at alt kan nås til fots, bruker alt og går ut igjen.
## «rom inn <id>» går rett inn, «rom se x,y,z,tx,ty,tz» setter kameraet fritt i rommet, «rom sta x,z,grader» flytter deg.

var dv: Node
var main: Node

func inn(a: String) -> void:
	await main.inne.enter(a)
	await frames(10)

func ut(_a := "") -> void:
	await main.inne.leave()
	await frames(5)

func se(a: String) -> void:
	var v := a.split_floats(",")
	var o: Vector3 = main.inne.node.position
	main.rig.mode = "free"
	main.walker.model.scale = Vector3.ONE * 0.001
	main.ui.hud.modulate.a = 0.0
	main.ui.toasts.visible = false
	main.rig.global_position = o + Vector3(v[0], v[1], v[2])
	main.rig.look_at(o + Vector3(v[3], v[4], v[5]))
	await frames(4)

func sta(a: String) -> void:
	var v := a.split_floats(",")
	main._foot(main.inne.node.position + Vector3(v[0], 0.05 if v.size() < 4 else v[3], v[1]), deg_to_rad(v[2]))
	await frames(30)

func frames(n: int) -> void:
	for i in n: await get_tree().physics_frame

func say(ok: bool, s: String) -> void:
	print("OK   " if ok else "FAIL ", s)

func alle(only := "") -> void:
	var I: Interiors = main.inne
	Game.S.hour = 20.0
	for r in I.rooms:
		if only != "" and only != r: continue
		say(I.doors.has(r), "dør finnes: " + r)
		if not I.doors.has(r): continue
		var u: Dictionary = I.doors[r]
		if u.has("poi"): Game.S.visited[u.poi] = true
		var harbor := "" if not I.rooms[r].inn.has("harbor") else str(I.rooms[r].inn.harbor)
		if harbor != "": Game.S.harbor = harbor
		if u.foot: main._foot(u.get("out", u.pos + Vector3(0, 0.2, 0)), 0.0)
		else:
			main._sail()
			main.boat.place(u.pos + Vector3(14, 0, 0), 0.0)
		await frames(10)
		if u.foot: main.walker.place(Vector3(u.pos.x, main.walker.position.y, u.pos.z) if u.has("poi") else main.walker.position, 0.0)
		main.boat.vel = Vector3.ZERO
		await frames(5)
		var got: Dictionary = main._find_use()
		say(not got.is_empty() and got.label.call() == u.label.call(), "%s: ledetekst ved døra: %s" % [r, got.label.call() if not got.is_empty() else "ingen"])
		var before: Vector3 = main.walker.position
		await inn(r)
		say(I.on and main.walker.position.y < -390.0, r + ": inne")
		await frames(40)
		say(absf(main.walker.position.y - I.DEEP) < 0.3, "%s: står på golvet (%.2f)" % [r, main.walker.position.y - I.DEEP])
		main.save_now()
		say(Game.S.pos[1] > -5.0 and Game.S.on_foot == u.foot, r + ": lagres utenfor døra")
		await reach(r)
		for t in I.d.ting.duplicate():
			if t.get("ut", false) or t.get("galleri", false) or t.has("tjeneste"): continue
			I.use(t)
			await get_tree().process_frame
			say(not main.ui.stack.is_empty(), "%s: %s" % [r, t.id])
			main.ui.close_all()
			I.use(t)
			main.ui.close_all()
		for i in 60 * 25: await get_tree().process_frame
		await ut()
		say(not I.on and main.world.visible and main.boat.visible and main.world.is_processing(), r + ": ute igjen")
		say(main.walker.active == u.foot and main.boat.active != u.foot, r + ": rett kropp ute")
		say(main.rig.cam.environment == null, r + ": lyset er tilbake")
	if only != "": return
	say(Game.S.quests.get("s25", "") == "done", "oppdraget Brødsmuler er fullført")
	say(Game.count("blyantstubb") == 9, "ni stubber")
	await gallery()
	await fall()

## Fyller golvet fra døra med en kapsel like stor som spilleren, og ser at hver ting er innen rekkevidde.
func reach(r: String) -> void:
	var I: Interiors = main.inne
	var sp: PhysicsDirectSpaceState3D = main.get_world_3d().direct_space_state
	var starts := [[Vector3(I.d.start[0], 0, I.d.start[1]), 0.0]]
	if r == "fyr":
		starts.append([Vector3(0.9, 0, -4.1), 3.1])
		await stairs()
	var spots := []
	if I._part("Doer"):
		# Lugarene må gås gjennom én gang for å få døra opp.
		for i in 3:
			await sta("0,-25.0,0")
			main.walker.position.z = I.node.position.z - 25.4
			await frames(40)
		say(I.loops == 3, "fremad: tre lugarer til (%d)" % I.loops)
		await frames(5)
	for s in starts:
		var q := PhysicsShapeQueryParameters3D.new()
		var c := CapsuleShape3D.new()
		c.radius = 0.28
		c.height = 1.5
		q.shape = c
		q.exclude = [main.walker.get_rid()]
		var todo := [Vector2i(roundi(s[0].x / 0.25), roundi(s[0].z / 0.25))]
		var done := {todo[0]: true}
		while not todo.is_empty():
			var k: Vector2i = todo.pop_back()
			var p := Vector3(k.x * 0.25, s[1], k.y * 0.25)
			spots.append(p)
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var n: Vector2i = k + o
				if done.has(n) or absi(n.x) > 60 or n.y < -180 or n.y > 4: continue
				done[n] = true
				var w: Vector3 = I.node.position + Vector3(n.x * 0.25, s[1] + (0.98 if r != "hule" else 1.15), n.y * 0.25)
				q.transform = Transform3D(Basis(), w)
				if sp.intersect_shape(q, 1).is_empty() and not sp.intersect_ray(PhysicsRayQueryParameters3D.create(w, w - Vector3(0, 2.0, 0))).is_empty(): todo.append(n)
	for t in I.d.ting:
		var best := 1e9
		for p in spots:
			var v: Vector3 = Vector3(t.at[0], t.at[1], t.at[2]) - p
			if v.y > -1.0 and v.y < float(t.get("dy", 2.0)): best = minf(best, Vector2(v.x, v.z).length())
		say(best < t.r - 0.08 or t.has("hvis"), "%s: når %s (%.2f av %.2f)" % [r, t.id, best, t.r])
		if t.has("flytt") and t.flytt.del == "Hylle": await _niche(t, sp)
	say(spots.size() > 40, "%s: %d ruter å gå på" % [r, spots.size()])

func _niche(t: Dictionary, sp: PhysicsDirectSpaceState3D) -> void:
	var I: Interiors = main.inne
	I.use(t)
	main.ui.close_all()
	await frames(150)
	var a: Vector3 = I.node.position + Vector3(0.85, 1.0, -9.4)
	say(sp.intersect_ray(PhysicsRayQueryParameters3D.create(a, a + Vector3(0, 0, -1.3))).is_empty(), "butikk: hylla går til side")

## Går opp trappa i fyret med vanlige taster.
func stairs() -> void:
	main._foot(main.inne.node.position + Vector3(sin(0.6) * 2.9, 0.05, cos(0.6) * 2.9 - 3.6), 0.0)
	for i in 60 * 14:
		var p: Vector3 = main.walker.position - main.inne.node.position
		var a := atan2(p.x, p.z + 3.6) + 0.25
		var to := Vector3(sin(a) * 3.0, 0, cos(a) * 3.0 - 3.6) - p
		main.rig.yaw = atan2(-to.x, -to.z)
		Input.action_press("fwd")
		await get_tree().process_frame
		if p.y > 3.05: break
	Input.action_release("fwd")
	var y: float = main.walker.position.y - main.inne.node.position.y
	say(y > 3.0, "fyr: opp trappa (%.2f m)" % y)

func gallery() -> void:
	await main.inne.enter("fyr")
	await main.inne.leave(true)
	await frames(90)
	var y: float = main.walker.position.y - main.inne.gallery.y
	say(absf(y) < 0.4, "galleriet bærer (%.2f)" % y)
	var u: Dictionary = main._find_use()
	say(not u.is_empty() and u.label.call() == "Klatre ned i fyret", "galleriet: ned igjen")
	Input.action_press("fwd")
	await frames(240)
	Input.action_release("fwd")
	say(main.walker.position.y > main.inne.gallery.y - 1.0, "galleriet: rekkverket holder")

## Besvimer man inne, våkner man på kaia med verden på plass.
func fall() -> void:
	Game.S.harbor = "vardhamna"
	await main.inne.enter("kirke")
	Game.S.sanity = 0.0
	for i in 60 * 6: await get_tree().process_frame
	main.ui.close_all()
	await frames(60)
	say(not main.inne.on and main.world.visible and main.walker.active and main.walker.position.y > -2.0, "besvimelse inne: tilbake på kaia")
