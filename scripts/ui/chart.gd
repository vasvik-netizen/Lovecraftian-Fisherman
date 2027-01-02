class_name ChartView
extends Control
## Signes kart. Fylles ut av seg selv etter hvert som du seiler.

const N := 32
var hud: Hud
var paper := ColorRect.new()
var mat := ShaderMaterial.new()
var over := Control.new()

static func mark(p: Vector3) -> void:
	var e: Dictionary = Game.S.explored
	var i := int((p.x / Terrain.WORLD + 0.5) * N)
	var j := int((p.z / Terrain.WORLD + 0.5) * N)
	for dj in range(-2, 3):
		for di in range(-2, 3):
			if di * di + dj * dj > 5: continue
			var k := "%d,%d" % [i + di, j + dj]
			var v := 2 if di == 0 and dj == 0 else 1
			if int(e.get(k, 0)) < v: e[k] = v

func _ready() -> void:
	custom_minimum_size = Vector2(820, 820)
	paper.set_anchors_preset(PRESET_FULL_RECT)
	mat.shader = load("res://shaders/chart.gdshader")
	mat.set_shader_parameter("hmap", Terrain.tex)
	mat.set_shader_parameter("noise", Models.noise)
	paper.material = mat
	paper.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(paper)
	over.set_anchors_preset(PRESET_FULL_RECT)
	over.mouse_filter = MOUSE_FILTER_IGNORE
	over.draw.connect(_ink)
	add_child(over)
	refresh()

func refresh() -> void:
	var img := Image.create(N, N, false, Image.FORMAT_L8)
	for k in Game.S.explored:
		var p: PackedStringArray = k.split(",")
		var x := int(p[0])
		var y := int(p[1])
		if x >= 0 and y >= 0 and x < N and y < N: img.set_pixel(x, y, Color.WHITE)
	mat.set_shader_parameter("seen", ImageTexture.create_from_image(img))
	over.queue_redraw()

func to_map(x: float, z: float) -> Vector2:
	return Vector2(x / Terrain.WORLD + 0.5, z / Terrain.WORLD + 0.5) * size

func seen(x: float, z: float) -> bool:
	return Game.S.explored.has("%d,%d" % [int((x / Terrain.WORLD + 0.5) * N), int((z / Terrain.WORLD + 0.5) * N)])

func _ink() -> void:
	var ink := Color("2b2638")
	var rng := RandomNumberGenerator.new()
	# Dybdetall i Signes håndskrift der du faktisk har vært.
	for k in Game.S.explored:
		if int(Game.S.explored[k]) < 2: continue
		var p: PackedStringArray = k.split(",")
		var x := (int(p[0]) + 0.5) / N * Terrain.WORLD - Terrain.WORLD * 0.5
		var z := (int(p[1]) + 0.5) / N * Terrain.WORLD - Terrain.WORLD * 0.5
		var h := Terrain.quick(x, z)
		if h > -2.0: continue
		rng.seed = hash(k)
		var q := to_map(x, z) + Vector2(rng.randf_range(-7, 7), rng.randf_range(-5, 9))
		over.draw_string(Style.hand, q - Vector2(8, 0), str(int(-h / 1.88)), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Color(ink, 0.8))
	for i in Data.list("islands"):
		if Terrain.isl.has(i.id) and seen(i.x, i.z + i.radius) or seen(i.x, i.z - i.radius) or seen(i.x + i.radius, i.z) or seen(i.x - i.radius, i.z):
			if Terrain.isl.has(i.id):
				over.draw_string(Style.hand, to_map(i.x, i.z) - Vector2(110, -6), i.name, HORIZONTAL_ALIGNMENT_CENTER, 220, 36, ink)
	for h in hud.world.harbors.values():
		if Game.S.visited.has(h.d.id):
			var q2 := to_map(h.tip.x, h.tip.z)
			over.draw_circle(q2, 5, Color("7b2f1f"))
			over.draw_string(Style.hand, q2 + Vector2(9, 7), h.d.name, HORIZONTAL_ALIGNMENT_LEFT, -1, 25, Color("7b2f1f"))
	for id in hud.world.poi_pos:
		if Game.S.visited.has(id):
			var q3 := to_map(hud.world.poi_pos[id].x, hud.world.poi_pos[id].z)
			over.draw_line(q3 - Vector2(5, 5), q3 + Vector2(5, 5), ink, 2)
			over.draw_line(q3 - Vector2(5, -5), q3 + Vector2(5, -5), ink, 2)
	hud.world.gear.ink(over, to_map)
	for id in Game.active_quests():
		var m: Variant = hud.locate(Game.stage(id).get("marker", {}))
		if m == null: continue
		var q4 := to_map(m.x, m.z)
		var main: bool = id == Game.S.tracked
		over.draw_arc(q4, 13 if main else 9, 0.3, TAU + 0.1, 18, Color("a5351c") if main else Color("8a6a2c"), 3.0)
	for o in Game.S.handel.mine:     # bestillinger: en liten lapp ved havna
		var t := to_map(hud.world.harbors[o.til].tip.x, hud.world.harbors[o.til].tip.z)
		over.draw_rect(Rect2(t - Vector2(14, 16), Vector2(9, 11)), Color("3f6a63"))
	var me := hud.walker.position if hud.walker.active else hud.boat.position
	var yaw := hud.walker.model.rotation.y if hud.walker.active else hud.boat.rotation.y
	var c := to_map(me.x, me.z)
	var f := Vector2(-sin(yaw), -cos(yaw))
	over.draw_colored_polygon(PackedVector2Array([c + f * 15, c - f * 9 + f.orthogonal() * 8, c - f * 9 - f.orthogonal() * 8]), Color("a5351c"))
