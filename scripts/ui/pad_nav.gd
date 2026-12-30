class_name PadNav
extends Control
## Menyer uten mus: hvor valget står, gjentatte trykk, blaing, rulling og hjelpelinja nederst.
## sh.set_meta("tabs", func(k)) blar med LB og RB. "flip" blar med LT og RT. "first" er kontrollen som velges først.

const DIRS := ["ui_up", "ui_down", "ui_left", "ui_right"]
var ui: UI
var _dir := ""
var _wait := 0.0

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	Pad.changed.connect(func():
		queue_redraw()
		if Pad.on and top() and get_viewport().gui_get_focus_owner() == null: focus(top()))

func top() -> Control:
	return ui.stack[-1] if not ui.stack.is_empty() else null

func focusables(c: Node, out := []) -> Array:
	for x in c.get_children():
		if x is Control and x.visible and not x.is_queued_for_deletion():
			if x.focus_mode == Control.FOCUS_ALL: out.append(x)
			focusables(x, out)
	return out

func index(sh: Control) -> int:
	return focusables(sh).find(get_viewport().gui_get_focus_owner())

func focus(c: Control) -> void:
	var fs := focusables(c)
	if fs.is_empty(): return
	var at := int(c.get_meta("focus_at", -1))
	if at >= 0:
		c.remove_meta("focus_at")
		fs[mini(at, fs.size() - 1)].grab_focus()
		return
	var own := get_viewport().gui_get_focus_owner()
	if own and c.is_ancestor_of(own): return
	var f: Variant = c.get_meta("first") if c.has_meta("first") else null
	if is_instance_valid(f) and f.is_inside_tree():
		f.grab_focus()
		return
	for x in fs:
		if x is HoldView or x.has_meta("tab"): continue
		x.grab_focus()
		return
	fs[0].grab_focus()

func _unhandled_input(e: InputEvent) -> void:
	var c := top()
	if c == null: return
	var hit := true
	if c.has_meta("tabs") and e.is_action_pressed("tab_next"): c.get_meta("tabs").call(1)
	elif c.has_meta("tabs") and e.is_action_pressed("tab_prev"): c.get_meta("tabs").call(-1)
	elif Pad.on and c.has_meta("flip") and e.is_action_pressed("gear_up"): c.get_meta("flip").call(1)
	elif Pad.on and c.has_meta("flip") and e.is_action_pressed("gear_down"): c.get_meta("flip").call(-1)
	elif e.is_action_pressed("ui_down", true): _scroll(90.0)    # kom hit fordi det ikke er flere knapper den veien
	elif e.is_action_pressed("ui_up", true): _scroll(-90.0)
	else: hit = false
	if hit: get_viewport().set_input_as_handled()

func _scroll(dy: float) -> void:
	var c := top()
	if c == null: return
	var own := get_viewport().gui_get_focus_owner()
	var best: ScrollContainer = null
	for s in c.find_children("*", "ScrollContainer", true, false):
		if not s.is_visible_in_tree() or s.get_v_scroll_bar().max_value <= s.size.y: continue
		if best == null or (own and s.is_ancestor_of(own)): best = s
	if best: best.scroll_vertical += int(dy)

func _process(d: float) -> void:
	visible = Pad.on and top() != null
	if not visible:
		_dir = ""
		return
	queue_redraw()
	var l := Pad.look()
	if absf(l.y) > 0.05: _scroll(l.y * d * 1500.0)
	# Hold inne for å flytte flere hakk. Skyvebryterne gjentar selv.
	var now := ""
	for a in DIRS:
		if Input.get_action_strength(a) > 0.5: now = a
	if now != _dir:
		_dir = now
		_wait = 0.38
		return
	if now == "": return
	_wait -= d
	if _wait > 0.0: return
	_wait = 0.1
	if get_viewport().gui_get_focus_owner() is Slider and now in ["ui_left", "ui_right"]: return
	var e := InputEventAction.new()
	e.action = now
	e.pressed = true
	get_viewport().push_input(e)

func _draw() -> void:
	var c := top()
	if c == null: return
	var own := get_viewport().gui_get_focus_owner()
	var row := []
	if own is HoldView: row = own.help()
	else: row.append(["use", "Velg"])
	if not c.has_meta("locked") and (Game.playing or ui.stack.size() > 1) and not (own is HoldView and own.drag != null): row.append(["stop", "Tilbake"])
	if c.has_meta("tabs"): row.append([["tab_prev", "tab_next"], "Bytt side"])
	if c.has_meta("flip"): row.append([["gear_down", "gear_up"], "Bla"])
	for x in c.get_meta("help", []): row.append(x)
	var w := Pad.row(null, Vector2.ZERO, row)
	var p := Vector2(1920 - 44 - w, 1052)
	draw_rect(Rect2(p.x - 20, p.y - 22, w + 40, 44), Color(0.03, 0.022, 0.028, 0.86))
	Pad.row(self, p, row)
