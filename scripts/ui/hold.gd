class_name HoldView
extends Control
## Lasterommet som rutenett. Dra fisk med musa, eller flytt ruta med piltaster og styrekryss. R snur.

const C := 62.0
var drag: Variant = null
var off := Vector2.ZERO
var old := {}
var hover: Variant = null
signal picked(c: Variant)
var cur := Vector2i.ZERO      # ruta som er valgt uten mus
var grip := Vector2i.ZERO     # hvilken del av fisken ruta holder i
var keys := false             # fisken som dras, flyttes uten mus

func _ready() -> void:
	custom_minimum_size = Vector2(Game.HOLD_W, Game.hold_size().y) * C + Vector2(4, 4)
	Game.changed.connect(queue_redraw)
	focus_mode = FOCUS_ALL
	focus_entered.connect(func(): _point())
	focus_exited.connect(func():
		if keys: _undo()
		queue_redraw())

func _at(p: Vector2) -> Variant:
	for c in Game.S.cargo:
		if Rect2(Vector2(c.x, c.y) * C, Vector2(Game.fish_cells(c)) * C).has_point(p): return c
	return null

func help() -> Array:
	if drag != null and keys: return [["use", "Legg ned"], ["rotate", "Snu"], ["stop", "Angre"]]
	return [["use", "Løft"]]

func _point() -> void:
	var h: Variant = _at((Vector2(cur) + Vector2(0.5, 0.5)) * C)
	if h != null and drag == null:
		hover = h
		picked.emit(h)
	queue_redraw()

func _undo() -> void:
	if drag != null: drag.merge(old, true)
	drag = null
	keys = false
	queue_redraw()

## Piltaster og håndkontroll. Ved kanten får menyen ta over, så en kommer seg ut av rutenettet.
func _keys(e: InputEvent) -> bool:
	if e is InputEventJoypadMotion and not ["ui_left", "ui_right", "ui_up", "ui_down"].any(func(a): return Input.is_action_just_pressed(a)): return false
	for k in [["ui_left", Vector2i.LEFT], ["ui_right", Vector2i.RIGHT], ["ui_up", Vector2i.UP], ["ui_down", Vector2i.DOWN]]:
		if not e.is_action_pressed(k[0], true): continue
		var n: Vector2i = cur + k[1]
		if not Game.cell_ok(n.x, n.y): return drag != null
		cur = n
		_point()
		return true
	if e.is_action_pressed("ui_accept"):
		if drag == null:
			drag = _at((Vector2(cur) + Vector2(0.5, 0.5)) * C)
			if drag == null: return true
			keys = true
			grip = cur - Vector2i(int(drag.x), int(drag.y))
			old = {"x": drag.x, "y": drag.y, "r": drag.r}
			Sfx.play("ui_click")
		elif keys:
			var g := cur - grip
			if Game.fits(drag, g.x, g.y):
				drag.x = g.x
				drag.y = g.y
				drag = null
				keys = false
				Sfx.play("ui_click")
			else: Sfx.play("bump", -12.0, 1.5)
		queue_redraw()
		return true
	if e.is_action_pressed("ui_cancel") and drag != null and keys:
		_undo()
		return true
	return false

func _gui_input(e: InputEvent) -> void:
	if _keys(e):
		accept_event()
		return
	if keys and e is InputEventMouse: return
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
		if keys: grip = Vector2i(mini(grip.y, Game.fish_cells(drag).x - 1), mini(grip.x, Game.fish_cells(drag).y - 1))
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
		var p := get_local_mouse_position() - off if not keys else Vector2(cur - grip) * C
		var g := (p / C).round()
		var ok := Game.fits(drag, int(g.x), int(g.y))
		draw_rect(Rect2(g * C, Vector2(Game.fish_cells(drag)) * C), Color(0.4, 0.7, 0.4, 0.35) if ok else Color(0.8, 0.25, 0.15, 0.35))
		_one(drag, p, 0.85)
	if has_focus() and (Pad.on or keys): draw_rect(Rect2(Vector2(cur) * C, Vector2(C, C)), Style.BONE, false, 4.0)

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
