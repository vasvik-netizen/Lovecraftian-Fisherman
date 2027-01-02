extends Node
## Håndkontroll: hvem som styrer nå, navn og tegning av knapper, rystelser og avtrekkere.
## Tastene selv står i Settings.KEYS og Settings.PADS. Les alltid handlinger, aldri KEY_ eller JOY_.

signal changed

var on := false          # sist brukt: håndkontroll (sann) eller tastatur og mus
var id := 0
var _down := {}          # avtrekkere som er trykket inn
var _run := false

const TRIGGERS := {JOY_AXIS_TRIGGER_RIGHT: "gear_up", JOY_AXIS_TRIGGER_LEFT: "gear_down"}
const ICONS := ["Automatisk", "Xbox", "PlayStation", "Nintendo"]
const NAMES := [   # A, B, X, Y, tilbake, start, V3, H3, LB, RB, LT, RT
	["A", "B", "X", "Y", "View", "Menu", "LS", "RS", "LB", "RB", "LT", "RT"],
	["kryss", "ring", "firkant", "trekant", "Share", "Options", "L3", "R3", "L1", "R1", "L2", "R2"],
	["B", "A", "Y", "X", "minus", "pluss", "LS", "RS", "L", "R", "ZL", "ZR"]]
const ORDER := [JOY_BUTTON_A, JOY_BUTTON_B, JOY_BUTTON_X, JOY_BUTTON_Y, JOY_BUTTON_BACK, JOY_BUTTON_START,
	JOY_BUTTON_LEFT_STICK, JOY_BUTTON_RIGHT_STICK, JOY_BUTTON_LEFT_SHOULDER, JOY_BUTTON_RIGHT_SHOULDER]
const DPAD := {JOY_BUTTON_DPAD_UP: "kryss opp", JOY_BUTTON_DPAD_DOWN: "kryss ned", JOY_BUTTON_DPAD_LEFT: "kryss venstre", JOY_BUTTON_DPAD_RIGHT: "kryss høyre"}
const WORDS := {KEY_SPACE: "mellomrom", KEY_SHIFT: "Shift", KEY_ESCAPE: "Esc", KEY_TAB: "Tab", KEY_PAGEUP: "PgUp", KEY_PAGEDOWN: "PgDn"}

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	Input.joy_connection_changed.connect(func(dev: int, here: bool):
		if not here and dev == id and on:
			_use(false)
			_down.clear()
			unplugged.emit())

signal unplugged

func _input(e: InputEvent) -> void:
	if e is InputEventJoypadButton:
		if e.pressed: _use(true, e.device)
	elif e is InputEventJoypadMotion:
		if absf(e.axis_value) > 0.5: _use(true, e.device)
		if TRIGGERS.has(e.axis): _trigger(e)
	elif (e is InputEventKey or e is InputEventMouseButton) and e.pressed: _use(false)
	elif e is InputEventMouseMotion and e.relative.length() > 3.0: _use(false)

func _use(pad: bool, dev := 0) -> void:
	if pad: id = dev
	if pad == on: return
	on = pad
	cursor()
	changed.emit()

## Avtrekkerne gir bølger av små verdier. Her blir de til ett trykk og ett slipp.
func _trigger(e: InputEventJoypadMotion) -> void:
	var was: bool = _down.get(e.axis, false)
	var now: bool = e.axis_value > (0.3 if was else 0.5)
	if now == was: return
	_down[e.axis] = now
	var a := InputEventAction.new()
	a.action = TRIGGERS[e.axis]
	a.pressed = now
	Input.parse_input_event(a)

## Musepekeren vises bare i menyer, og bare for den som bruker mus.
func cursor() -> void:
	var play: bool = Game.playing and not get_tree().paused
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if play else (Input.MOUSE_MODE_HIDDEN if on else Input.MOUSE_MODE_VISIBLE)

# --- Lesing ------------------------------------------------------------------------
func look() -> Vector2:
	if not on: return Vector2.ZERO
	var j := Vector2(Input.get_joy_axis(id, JOY_AXIS_RIGHT_X), Input.get_joy_axis(id, JOY_AXIS_RIGHT_Y))
	var l := j.length()
	if l < 0.16: return Vector2.ZERO
	# Fint nær midten, raskt ytterst.
	return j / l * pow(clampf((l - 0.16) / 0.8, 0.0, 1.0), 1.6)

## Dra inn, heve og trekke: mellomrom og venstre museknapp, eller A, RB og RT.
func reel_held() -> bool:
	if on: return Input.is_action_pressed("reel") or Input.is_action_pressed("use") or _down.get(JOY_AXIS_TRIGGER_RIGHT, false)
	return Input.is_action_pressed("reel") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)

func reel_pressed(e: InputEvent) -> bool:
	if e.is_echo(): return false
	if e.is_action_pressed("reel") or e.is_action_pressed("use"): return true
	if on and e.is_action_pressed("gear_up"): return true
	return e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT

## Shift holdes inne. Med håndkontroll er det nok å trykke stikka én gang, til du stopper.
func running(move: Vector2) -> bool:
	if not on: return Input.is_action_pressed("run")
	if Input.is_action_just_pressed("run"): _run = not _run
	if move.length() < 0.2: _run = false
	return _run

func rumble(weak: float, strong: float, secs := 0.2) -> void:
	if on and Settings.v.rumble: Input.start_joy_vibration(id, clampf(weak, 0, 1), clampf(strong, 0, 1), secs)

# --- Navn på knapper -----------------------------------------------------------------
func brand() -> int:
	var k := int(Settings.v.pad_icons)
	if k > 0: return k - 1
	var n := Input.get_joy_name(id).to_lower()
	for w in ["playstation", "sony", "dualshock", "dualsense", "ps3", "ps4", "ps5"]:
		if n.contains(w): return 1
	for w in ["nintendo", "switch", "joy-con", "pro controller"]:
		if n.contains(w): return 2
	return 0

func tag(action: String) -> String:
	if action == "styr": return "Venstre stikke" if on else "A/D"
	if on:
		var ax: int = TRIGGERS.values().find(action)
		if ax >= 0: return NAMES[brand()][11 - ax]
		var b: int = Settings.PADS.get(action, -1)
		if DPAD.has(b): return DPAD[b]
		var i := ORDER.find(b)
		return NAMES[brand()][i] if i >= 0 else "?"
	var ks: Array = Settings.keys.get(action, [])
	if ks.is_empty(): return "?"
	return WORDS.get(ks[0], OS.get_keycode_string(ks[0]))

## Bytter ut {use}, {reel} og de andre handlingene med knappen spilleren faktisk har.
func fill(s: String) -> String:
	var i := s.find("{")
	while i >= 0:
		var j := s.find("}", i)
		if j < 0: break
		s = s.substr(0, i) + tag(s.substr(i + 1, j - i - 1)) + s.substr(j + 1)
		i = s.find("{", i)
	return s

# --- Tegning ---------------------------------------------------------------------------
const FACE := {JOY_BUTTON_A: Color("6f9a63"), JOY_BUTTON_B: Color("b4513f"), JOY_BUTTON_X: Color("557f9c"), JOY_BUTTON_Y: Color("c49a45")}

func glyph_w(action: String, h := 34.0) -> float:
	var t := tag(action)
	if on and (FACE.has(Settings.PADS.get(action, -1)) or DPAD.has(Settings.PADS.get(action, -1))): return h
	return maxf(h, Style.body.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, int(h * 0.72)).x + h * 0.5)

## Tegner knappen med venstre kant i p.x og midten i p.y. Gir bredden.
func glyph(ci: CanvasItem, p: Vector2, action: String, h := 34.0, a := 1.0) -> float:
	var w := glyph_w(action, h)
	var b: int = Settings.PADS.get(action, -1) if on else -1
	var c := p + Vector2(w * 0.5, 0)
	var ink := Color(Style.INK, a)
	var bone := Color(Style.BONE, a)
	if FACE.has(b):
		ci.draw_circle(c, h * 0.5, Color(Style.INK, a))
		ci.draw_circle(c, h * 0.44, Color(FACE[b], a) if brand() != 1 else Color("3a3835", a))
		if brand() == 1: _shape(ci, c, b, h * 0.22, bone)
		else: ci.draw_string(Style.body, c + Vector2(-h, h * 0.24), tag(action), HORIZONTAL_ALIGNMENT_CENTER, h * 2.0, int(h * 0.7), bone)
	elif DPAD.has(b):
		var t := h * 0.17
		ci.draw_rect(Rect2(c - Vector2(t, h * 0.5), Vector2(t * 2, h)), Color(Style.DIM, a * 0.55))
		ci.draw_rect(Rect2(c - Vector2(h * 0.5, t), Vector2(h, t * 2)), Color(Style.DIM, a * 0.55))
		var v: Vector2 = {JOY_BUTTON_DPAD_UP: Vector2.UP, JOY_BUTTON_DPAD_DOWN: Vector2.DOWN, JOY_BUTTON_DPAD_LEFT: Vector2.LEFT, JOY_BUTTON_DPAD_RIGHT: Vector2.RIGHT}[b]
		var m := c + v * h * 0.33
		ci.draw_rect(Rect2(m - Vector2(t, t), Vector2(t * 2, t * 2)).grow(1.0), bone)
	else:
		var r := Rect2(p - Vector2(0, h * 0.5), Vector2(w, h))
		ci.draw_rect(r, bone)
		ci.draw_rect(Rect2(r.position + Vector2(0, h - 4), Vector2(w, 4)), Color(0, 0, 0, 0.28 * a))
		ci.draw_string(Style.body, Vector2(r.position.x, p.y + h * 0.24), tag(action), HORIZONTAL_ALIGNMENT_CENTER, w, int(h * 0.72), ink)
	return w

func _shape(ci: CanvasItem, c: Vector2, b: int, r: float, col: Color) -> void:
	var w := maxf(2.0, r * 0.3)
	match b:
		JOY_BUTTON_A:
			ci.draw_line(c - Vector2(r, r), c + Vector2(r, r), col, w)
			ci.draw_line(c - Vector2(r, -r), c + Vector2(r, -r), col, w)
		JOY_BUTTON_B: ci.draw_arc(c, r * 1.05, 0, TAU, 20, col, w)
		JOY_BUTTON_X: ci.draw_rect(Rect2(c - Vector2(r, r), Vector2(r, r) * 2.0), col, false, w)
		JOY_BUTTON_Y: ci.draw_polyline(PackedVector2Array([c + Vector2(0, -r * 1.1), c + Vector2(r * 1.1, r * 0.85), c + Vector2(-r * 1.1, r * 0.85), c + Vector2(0, -r * 1.1)]), col, w)

## Rekke med knapper og tekst: [["use", "Velg"], ...]. Gir hele bredden, og tegner bare når ci er satt.
func row(ci: CanvasItem, p: Vector2, list: Array, size := 22, a := 1.0) -> float:
	var x := p.x
	var h := size * 1.35
	for e in list:
		for act in (e[0] if e[0] is Array else [e[0]]):
			x += (glyph(ci, Vector2(x, p.y), act, h, a) if ci else glyph_w(act, h)) + 5.0
		if ci:
			ci.draw_string_outline(Style.body, Vector2(x + 4, p.y + size * 0.34), e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color(0, 0, 0, 0.5 * a))
			ci.draw_string(Style.body, Vector2(x + 4, p.y + size * 0.34), e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, size, Color(Style.BONE, 0.9 * a))
		x += 4 + Style.body.get_string_size(e[1], HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + 26
	return x - p.x - 26
