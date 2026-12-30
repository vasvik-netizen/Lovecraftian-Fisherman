class_name HoldView
extends Control
## Lasterommet som rutenett. Dra fisk med musa, R snur.

const C := 62.0
var drag: Variant = null
var off := Vector2.ZERO
var old := {}
var hover: Variant = null
signal picked(c: Variant)

func _ready() -> void:
	custom_minimum_size = Vector2(Game.HOLD_W, Game.hold_size().y) * C + Vector2(4, 4)
	Game.changed.connect(queue_redraw)

func _at(p: Vector2) -> Variant:
	for c in Game.S.cargo:
		if Rect2(Vector2(c.x, c.y) * C, Vector2(Game.fish_cells(c)) * C).has_point(p): return c
	return null

func _gui_input(e: InputEvent) -> void:
	if e is InputEventMouseMotion:
		if drag == null:
			var h: Variant = _at(e.position)
			if h != null and not is_same(h, hover):
				hover = h
				picked.emit(h)
		queue_redraw()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT:
		if e.pressed:
			drag = _at(e.position)
			if drag != null:
				off = e.position - Vector2(drag.x, drag.y) * C
				old = {"x": drag.x, "y": drag.y, "r": drag.r}
				picked.emit(drag)
		elif drag != null: _drop()
	elif e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_RIGHT and e.pressed: _rot()

func _drop() -> void:
	var g := ((get_local_mouse_position() - off) / C).round()
	if Game.fits(drag, int(g.x), int(g.y)):
		drag.x = int(g.x)
		drag.y = int(g.y)
		Sfx.play("ui_click")
	else: drag.merge(old, true)
	drag = null
	queue_redraw()

func _rot() -> void:
	if drag != null:
		drag.r = 1 - int(drag.r)
		off = Vector2(C, C) * 0.5
		queue_redraw()

func _input(e: InputEvent) -> void:
	if is_visible_in_tree() and e.is_action_pressed("rotate"): _rot()

func _draw() -> void:
	var s := Game.hold_size()
	for y in s.y:
		for x in s.x:
			if Game.cell_ok(x, y):
				draw_rect(Rect2(x * C + 1, y * C + 1, C - 2, C - 2), Color(0.16, 0.13, 0.10, 0.9))
				draw_rect(Rect2(x * C + 1, y * C + 1, C - 2, C - 2), Color(0.42, 0.36, 0.27, 0.7), false, 1.0)
	for c in Game.S.cargo:
		if not is_same(c, drag): _one(c, Vector2(c.x, c.y) * C, 1.0)
	if drag != null:
		var p := get_local_mouse_position() - off
		var g := (p / C).round()
		var ok := Game.fits(drag, int(g.x), int(g.y))
		draw_rect(Rect2(g * C, Vector2(Game.fish_cells(drag)) * C), Color(0.4, 0.7, 0.4, 0.35) if ok else Color(0.8, 0.25, 0.15, 0.35))
		_one(drag, p, 0.85)

func _one(c: Dictionary, p: Vector2, a: float) -> void:
	var sz := Vector2(Game.fish_cells(c)) * C
	var f := Data.thing(c.id)
	var fr := Game.freshness(c)
	draw_rect(Rect2(p + Vector2(3, 3), sz - Vector2(6, 6)), Color(0.22, 0.17, 0.11, 0.8 * a) if not Game.is_fish(c.id) else Color(0.12, 0.2, 0.2, 0.75 * a) if f.get("aberration_of") == null else Color(0.24, 0.08, 0.16, 0.85 * a))
	draw_rect(Rect2(p + Vector2(3, 3), sz - Vector2(6, 6)), Color(Style.SEA if fr > 0.75 else (Style.RUST if fr < 0.5 else Style.DIM), a), false, 2.0)
	var tex := Style.icon(c.id)
	if tex == null: return
	var base := Vector2(sz.y, sz.x) if int(c.r) == 1 else sz
	var ts := tex.get_size()
	var k := minf((base.x - 8) / ts.x, (base.y - 4) / ts.y)
	draw_set_transform(p + sz * 0.5, PI * 0.5 if int(c.r) == 1 else 0.0)
	draw_texture_rect(tex, Rect2(-ts * k * 0.5, ts * k), false, Color(1, 1, 1, a).lerp(Color(0.6, 0.65, 0.4, a), 1.0 - fr))
	draw_set_transform(Vector2.ZERO)
