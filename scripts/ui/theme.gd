class_name Style
extends RefCounted
## Farger, fonter og felles byggeklosser for skjermbildene.

const BONE := Color("e4dbc3")
const DIM := Color("bdb9a2")
const RUST := Color("c8713d")
const SEA := Color("6fa39b")
const INK := Color("241f1c")
const DARK := Color(0.063, 0.055, 0.063, 0.94)
const WINE := Color("5a1f24")
static var k := 1.0      # tekststørrelsen fra innstillingene

static func px(size: float) -> int: return roundi(size * k)

static var body: Font
static var ital: Font
static var head: Font
static var caps: Font
static var hand: Font
static var theme: Theme

static func box(bg: Color, border := Color("5d5a4a"), w := 2, pad := 22) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(w)
	s.set_corner_radius_all(3)
	s.set_content_margin_all(pad)
	return s

## Malt flate fra assets/ui (lages av tools/ui_flater.py).
static func plate(n: String, edge := 14, pad := 22) -> StyleBoxTexture:
	var s := StyleBoxTexture.new()
	s.texture = load("res://assets/ui/%s.png" % n)
	s.set_texture_margin_all(edge)
	s.set_content_margin_all(pad)
	return s

static func setup() -> Theme:
	if theme: return theme
	body = load("res://assets/fonts/Alegreya.ttf")
	ital = load("res://assets/fonts/Alegreya-Italic.ttf")
	head = load("res://assets/fonts/IMFeENrm28P.ttf")
	caps = load("res://assets/fonts/IMFeENsc28P.ttf")
	hand = load("res://assets/fonts/ReenieBeanie.ttf")
	theme = Theme.new()
	theme.default_font = body
	theme.default_font_size = 26     # bare for det som ikke går gjennom px()
	theme.set_color("font_color", "Label", BONE)
	theme.set_color("font_color", "Button", BONE)
	theme.set_color("font_hover_color", "Button", Color.WHITE)
	theme.set_color("font_focus_color", "Button", Color.WHITE)
	theme.set_color("font_pressed_color", "Button", RUST)
	theme.set_color("font_disabled_color", "Button", Color("948c7a"))
	for e in [["normal", "knapp"], ["hover", "knapp_paa"], ["pressed", "knapp_ned"], ["disabled", "knapp_av"]]:
		var k := plate(e[1], 12, 11)
		k.content_margin_left = 18
		k.content_margin_right = 18
		theme.set_stylebox(e[0], "Button", k)
	# Fokus: lys ramme, og vinrødt som skinner gjennom så teksten fortsatt er lett å lese.
	var fb := box(Color(0.55, 0.13, 0.15, 0.28), BONE, 2, 11)
	theme.set_stylebox("focus", "Button", fb)
	theme.set_stylebox("panel", "PanelContainer", plate("panel", 22, 30))
	theme.set_constant("separation", "VBoxContainer", 10)
	theme.set_constant("separation", "HBoxContainer", 14)
	return theme

static func label(t: String, size := 26, col := BONE, font: Font = null) -> Label:
	var l := Label.new()
	l.text = t
	l.add_theme_font_size_override("font_size", px(size))
	l.add_theme_color_override("font_color", col)
	if font: l.add_theme_font_override("font", font)
	return l

## Vinrød tavle med overskrift, øverst i vinduene.
static func plaque(t: String, size := 42) -> PanelContainer:
	var p := PanelContainer.new()
	var st := plate("tittel", 14, 6)
	st.content_margin_left = 34
	st.content_margin_right = 34
	p.add_theme_stylebox_override("panel", st)
	p.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	p.add_child(label(t, size, BONE, caps))
	return p

static func para(t: String, size := 26, col := BONE, font: Font = null) -> Label:
	var l := label(t, size, col, font)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

static func button(t: String, cb: Callable, size := 26) -> Button:
	var b := Button.new()
	b.text = t
	b.add_theme_font_size_override("font_size", px(size))
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.pressed.connect(func():
		Sfx.play("ui_click")
		cb.call())
	return b

static var _icons := {}

## Bildene må holdes i live her, ellers er de borte før _draw er ferdig.
static func icon(id: String) -> Texture2D:
	if _icons.has(id): return _icons[id]
	var p := "res://assets/icons/%s.png" % id
	_icons[id] = load(p) if ResourceLoader.exists(p) else null
	return _icons[id]

static func scroll(content: Control) -> ScrollContainer:
	var s := ScrollContainer.new()
	s.size_flags_vertical = Control.SIZE_EXPAND_FILL
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.follow_focus = true
	content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(content)
	return s
