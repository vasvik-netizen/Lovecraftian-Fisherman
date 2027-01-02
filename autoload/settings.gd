extends Node
## Innstillinger, tastekart og grafikkvalitet.

signal changed

const PATH := "user://settings.json"
const TEXT := [["Vanlig", 1.0], ["Stor", 1.13], ["Større", 1.26], ["Størst", 1.4]]
const QUALITY := ["Lav (Raspberry Pi)", "Middels", "Høy"]
const RES := [[960, 540], [1280, 720], [1600, 900], [1920, 1080]]

var v := {
	"quality": 2, "res": 3, "fullscreen": true, "vol_master": 0.9, "vol_music": 0.6, "vol_sfx": 0.9,
	"sens": 1.0, "invert_y": false, "shake": true, "flash": true, "fps": false,
	"pad_sens": 1.0, "rumble": true, "pad_icons": 0,
	"auto": true, "text": 0, "tips": true, "keys": {},
}
var is_pi := false
var scale_k := 1.0      # settes av Jevn når maskinen ikke henger med
var far_k := 1.0
var testing := false    # fartstesten kjører

const KEYS := {
	"fwd": [KEY_W, KEY_UP], "back": [KEY_S, KEY_DOWN], "left": [KEY_A, KEY_LEFT], "right": [KEY_D, KEY_RIGHT],
	"use": [KEY_E], "view": [KEY_V], "lamp": [KEY_F], "horn": [KEY_H], "run": [KEY_SHIFT],
	"stop": [KEY_X], "reel": [KEY_SPACE], "journal": [KEY_J, KEY_TAB], "map": [KEY_M], "hold": [KEY_I],
	"rotate": [KEY_R], "gear": [KEY_G], "pause": [KEY_ESCAPE], "galley": [KEY_K], "power": [KEY_Q], "zoom": [KEY_Z],
	"gear_up": [KEY_W, KEY_UP], "gear_down": [KEY_S, KEY_DOWN], "tab_prev": [KEY_PAGEUP], "tab_next": [KEY_PAGEDOWN],
}
const PADS := {
	"use": JOY_BUTTON_A, "view": JOY_BUTTON_Y, "lamp": JOY_BUTTON_X, "horn": JOY_BUTTON_LEFT_STICK, "run": JOY_BUTTON_LEFT_STICK,
	"stop": JOY_BUTTON_B, "reel": JOY_BUTTON_RIGHT_SHOULDER, "journal": JOY_BUTTON_BACK, "map": JOY_BUTTON_DPAD_UP,
	"hold": JOY_BUTTON_DPAD_DOWN, "rotate": JOY_BUTTON_X, "gear": JOY_BUTTON_DPAD_RIGHT, "pause": JOY_BUTTON_START,
	"galley": JOY_BUTTON_DPAD_LEFT, "power": JOY_BUTTON_LEFT_SHOULDER, "zoom": JOY_BUTTON_RIGHT_STICK,
	"tab_prev": JOY_BUTTON_LEFT_SHOULDER, "tab_next": JOY_BUTTON_RIGHT_SHOULDER,
}
# Avtrekkerne (gear_up, gear_down) leses av Pad, som gjør dem om til ett trykk om gangen.
const AXES := {"fwd": [JOY_AXIS_LEFT_Y, -1.0], "back": [JOY_AXIS_LEFT_Y, 1.0], "left": [JOY_AXIS_LEFT_X, -1.0], "right": [JOY_AXIS_LEFT_X, 1.0]}

func _ready() -> void:
	is_pi = OS.has_feature("arm64") and OS.has_feature("linux")
	if is_pi:
		v.quality = 0
		v.res = 1
		v.text = 1     # lav oppløsning trenger større bokstaver
	var saved: Variant = null
	if FileAccess.file_exists(PATH):
		saved = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	if saved is Dictionary:
		for k in saved:
			if v.has(k): v[k] = saved[k]
	for a in KEYS:
		InputMap.add_action(a, 0.22)
	bind_keys()
	for a in PADS:
		var e := InputEventJoypadButton.new()
		e.device = -1   # alle håndkontroller
		e.button_index = PADS[a]
		InputMap.action_add_event(a, e)
	for a in AXES:
		var e := InputEventJoypadMotion.new()
		e.device = -1
		e.axis = AXES[a][0]
		e.axis_value = AXES[a][1]
		InputMap.action_add_event(a, e)
	# Menyene: Godot kobler ikke håndkontroll til disse av seg selv.
	for u in [["ui_accept", JOY_BUTTON_A], ["ui_cancel", JOY_BUTTON_B], ["ui_up", JOY_BUTTON_DPAD_UP, JOY_AXIS_LEFT_Y, -1.0], ["ui_down", JOY_BUTTON_DPAD_DOWN, JOY_AXIS_LEFT_Y, 1.0],
		["ui_left", JOY_BUTTON_DPAD_LEFT, JOY_AXIS_LEFT_X, -1.0], ["ui_right", JOY_BUTTON_DPAD_RIGHT, JOY_AXIS_LEFT_X, 1.0]]:
		var ub := InputEventJoypadButton.new()
		ub.device = -1
		ub.button_index = u[1]
		InputMap.action_add_event(u[0], ub)
		if u.size() < 4: continue
		var um := InputEventJoypadMotion.new()
		um.device = -1
		um.axis = u[2]
		um.axis_value = u[3]
		InputMap.action_add_event(u[0], um)
	for b in ["Music", "Sfx", "Amb"]:
		AudioServer.add_bus()
		AudioServer.set_bus_name(AudioServer.bus_count - 1, b)
		AudioServer.set_bus_send(AudioServer.bus_count - 1, "Master")
	apply()

# --- Taster --------------------------------------------------------------------------
var keys := {}                                       # handling -> taster som gjelder nå
const SAME := {"gear_up": "fwd", "gear_down": "back"}   # følger alltid en annen handling

func primary(a: String) -> int:
	a = SAME.get(a, a)
	return int(v.keys.get(a, KEYS[a][0]))

func bind_keys() -> void:
	var first := {}
	for a in KEYS: first[primary(a)] = SAME.get(a, a)
	for a in KEYS:
		var l := [primary(a)]
		for k in KEYS[a].slice(1):
			if first.get(k, a) == a: l.append(k)     # reservetasten kan være tatt av noe annet
		keys[a] = l
		for e in InputMap.action_get_events(a):
			if e is InputEventKey: InputMap.action_erase_event(a, e)
		for k in l:
			var e := InputEventKey.new()
			e.physical_keycode = k
			InputMap.action_add_event(a, e)

func rebind(a: String, code: int) -> void:
	var old := primary(a)
	for o in KEYS:
		if not SAME.has(o) and o != a and primary(o) == code: v.keys[o] = old
	v.keys[a] = code
	bind_keys()
	save()

func key_name(a: String) -> String:
	var c := primary(a)
	return Pad.WORDS.get(c, OS.get_keycode_string(c))

func q() -> int:
	return int(v.quality)

func apply() -> void:
	Style.k = TEXT[clampi(int(v.text), 0, 3)][1]
	var size: Array = RES[clampi(int(v.res), 0, 3)]
	var root := get_tree().root
	# Bildet tegnes aldri større enn 1920x1080. UI bruker alltid 1920x1080-koordinater.
	root.content_scale_size = Vector2i(size[0], size[1])
	root.content_scale_factor = size[0] / 1920.0
	scale_3d()
	root.msaa_3d = [Viewport.MSAA_DISABLED, Viewport.MSAA_2X, Viewport.MSAA_4X][q()]
	Engine.max_fps = [30, 60, 120][q()]
	if DisplayServer.get_name() != "headless" and not OS.get_cmdline_user_args().has("--windowed"):
		var want := DisplayServer.WINDOW_MODE_FULLSCREEN if v.fullscreen else DisplayServer.WINDOW_MODE_WINDOWED
		if DisplayServer.window_get_mode() != want:
			DisplayServer.window_set_mode(want)
	_vol("Master", v.vol_master)
	_vol("Music", v.vol_music)
	_vol("Sfx", v.vol_sfx)
	_vol("Amb", v.vol_sfx)
	changed.emit()

## Hvor mange punkter 3D-bildet tegnes med. Aldri grovere enn 360 linjer.
func scale_3d() -> void:
	var base: float = [0.75, 1.0, 1.0][q()]
	var least: float = Jevn.MIN_LINES / (RES[clampi(int(v.res), 0, 3)][1] * base)
	get_tree().root.scaling_3d_scale = base * clampf(maxf(scale_k, least), 0.1, 1.0)

func _vol(bus: String, x: float) -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index(bus), linear_to_db(maxf(x, 0.0001)))

func save() -> void:
	var f := FileAccess.open(PATH, FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(v))
	apply()
