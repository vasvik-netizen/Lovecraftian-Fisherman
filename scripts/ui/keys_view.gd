class_name KeysView
extends Control
## Bytte av taster. Er tasten opptatt, bytter de to handlingene plass.

const ROWS := [["fwd", "Fram, mer fart"], ["back", "Bakover, mindre fart"], ["left", "Venstre"], ["right", "Høyre"], ["use", "Bruk, snakk, legg til"], ["reel", "Dra inn, kast"], ["stop", "Stopp, avbryt"], ["run", "Løp"],
	["lamp", "Lykt"], ["horn", "Tåkelur"], ["view", "Synsvinkel"], ["zoom", "Avstand"], ["power", "Krefter"], ["gear", "Redskap"], ["galley", "Bysse"],
	["journal", "Dagbok"], ["map", "Kart"], ["hold", "Last"], ["rotate", "Snu lasta"]]
const TAKEN := [KEY_ESCAPE, KEY_ENTER, KEY_KP_ENTER, KEY_UP, KEY_DOWN, KEY_LEFT, KEY_RIGHT, KEY_PAGEUP, KEY_PAGEDOWN]
var action := ""
var done: Callable

static func open(ui: UI) -> void:
	var w := ui._window("Taster", Vector2(1000, 980), "Velg en handling, og trykk tasten du vil ha. Piltastene virker alltid også.")
	var sh: Control = w[0]
	var v: VBoxContainer = w[1]
	var g := GridContainer.new()
	g.columns = 2
	for r in ROWS:
		var b := Style.button("%s:  %s" % [r[1], Settings.key_name(r[0])], func(): _ask(ui, sh, r), 25)
		b.size_flags_horizontal = SIZE_EXPAND_FILL
		g.add_child(b)
	v.add_child(Style.scroll(g))
	v.add_child(Style.button("Sett tilbake alle", func():
		Settings.v.keys = {}
		Settings.bind_keys()
		Settings.save()
		ui._reopen(sh, open.bind(ui))))
	v.add_child(Style.button("Ferdig", func(): ui.close(sh)))
	ui.open(sh)

static func _ask(ui: UI, sh: Control, r: Array) -> void:
	var w := ui._window(r[1], Vector2(700, 300))
	w[0].set_meta("locked", true)
	w[1].add_child(Style.para("Trykk tasten du vil bruke. Esc avbryter.", 30))
	var k := KeysView.new()
	k.focus_mode = FOCUS_ALL
	k.action = r[0]
	k.done = func():
		ui.close(w[0])
		ui._reopen(sh, open.bind(ui))
	w[1].add_child(k)
	ui.open(w[0])

func _input(e: InputEvent) -> void:
	if not done.is_valid() or is_queued_for_deletion(): return
	if e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_B:
		get_viewport().set_input_as_handled()
		_end()
	if not e is InputEventKey or not e.pressed or e.echo: return
	get_viewport().set_input_as_handled()
	var c: int = e.physical_keycode if e.physical_keycode != 0 else e.keycode
	if c in TAKEN and c != KEY_ESCAPE:
		Game.message.emit("Den tasten er i bruk i menyene.")
		return
	if c != KEY_ESCAPE: Settings.rebind(action, c)
	_end()

func _end() -> void:
	var f := done
	done = Callable()
	f.call_deferred()
