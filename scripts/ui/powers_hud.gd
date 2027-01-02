class_name PowersHud
extends Control
## Seks blylodd for kreftene, og ei målesnor som viser hvor godt målt du er. Tegnes bare når du har noen.

const ORDER := ["lodd", "hender", "stille", "kall", "blankt", "navn"]
const GREEN := Color("9fce9a")
var powers: Powers
var base: Hud
var _box := Style.plate("hud", 10, 0)
var t := 0.0

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE

func _process(d: float) -> void:
	t += d
	visible = base.visible and (Game.S.get("flags", {}).has("kraft_noen") or powers.measured() > 0.0)
	if visible:
		base.hint = ""     # begynnerhjelpen ville ligget oppå loddene
		queue_redraw()

func _draw() -> void:
	var o := Vector2(382, 868)
	draw_set_transform(Vector2(0, 1080 * (1.0 - Style.k)), 0.0, Vector2.ONE * Style.k)
	draw_style_box(_box, Rect2(o - Vector2(3, 3), Vector2(262, 178)))
	var gw := Pad.glyph(self, o + Vector2(12, 23), "power", 28.0)
	base_txt(o + Vector2(20 + gw, 30), "Lånte krefter", 22, Style.BONE)
	for i in ORDER.size():
		var c := o + Vector2(38 + (i % 3) * 62, 66 + (i / 3) * 60)
		_weight(c, ORDER[i])
	_tape(Rect2(o + Vector2(206, 42), Vector2(36, 118)))
	draw_set_transform(Vector2.ZERO)
	for f in powers.found: _mark(f[0], f[1])
	if powers.on("blankt"): draw_rect(Rect2(700, 14, 520, 60), Color(0.05, 0.045, 0.05, 0.93))

func base_txt(p: Vector2, s: String, size: int, c: Color) -> void:
	draw_string_outline(Style.body, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color(0, 0, 0, 0.45))
	draw_string(Style.body, p, s, HORIZONTAL_ALIGNMENT_LEFT, -1, size, c)

func _weight(c: Vector2, id: String) -> void:
	var p := Data.one("powers", id)
	if not powers.knows(id):
		draw_arc(c, 21, 0, TAU, 20, Color(Style.DIM, 0.25), 1.5)
		return
	var ok: bool = powers.block(p) == ""
	var active := powers.on(id)
	draw_circle(c, 23, Color("2b3134") if ok or active else Color("1a1c1e"))
	draw_arc(c, 23, 0, TAU, 24, Style.BONE if ok else Color(Style.DIM, 0.5), 2.0)
	if active: draw_arc(c, 27, -PI / 2, -PI / 2 + TAU * powers.left[id] / float(p.secs), 28, GREEN, 4.0)
	elif powers.cool.get(id, 0.0) > 0.0: draw_arc(c, 27, -PI / 2, -PI / 2 + TAU * (1.0 - powers.cool[id] / float(p.cool)), 28, Color(Style.DIM, 0.8), 3.0)
	_glyph(c, id, GREEN if active else (Style.BONE if ok else Color(Style.DIM, 0.55)))

func _glyph(c: Vector2, id: String, k: Color) -> void:
	match id:
		"lodd":
			draw_line(c + Vector2(0, -15), c + Vector2(0, 2), k, 2.0)
			draw_colored_polygon(PackedVector2Array([c + Vector2(-5, 2), c + Vector2(5, 2), c + Vector2(3, 13), c + Vector2(-3, 13)]), k)
		"hender":
			draw_rect(Rect2(c + Vector2(-7, 0), Vector2(14, 11)), k)
			for i in 4: draw_line(c + Vector2(-5.5 + i * 3.7, 1), c + Vector2(-6.5 + i * 4.3, -11 + absf(i - 1.5) * 2), k, 3.0)
			draw_line(c + Vector2(7, 5), c + Vector2(13, -2), k, 3.0)
		"stille":
			for i in 3: draw_line(c + Vector2(-13 + i * 3, -6 + i * 7), c + Vector2(13 - i * 3, -6 + i * 7), k, 2.5)
		"kall":
			draw_arc(c + Vector2(-2, 7), 12, PI * 1.18, PI * 1.82, 10, k, 2.5)
			draw_arc(c + Vector2(-2, -7), 12, PI * 0.18, PI * 0.82, 10, k, 2.5)
			draw_colored_polygon(PackedVector2Array([c + Vector2(8, 0), c + Vector2(15, -7), c + Vector2(15, 7)]), k)
		"blankt": draw_dashed_line(c + Vector2(-11, -11), c + Vector2(11, -11), k, 2.5, 5.0); draw_dashed_line(c + Vector2(11, -11), c + Vector2(11, 11), k, 2.5, 5.0); draw_dashed_line(c + Vector2(11, 11), c + Vector2(-11, 11), k, 2.5, 5.0); draw_dashed_line(c + Vector2(-11, 11), c + Vector2(-11, -11), k, 2.5, 5.0)
		"navn":
			for i in 4: draw_line(c + Vector2(-9 + i * 5, -11), c + Vector2(-10 + i * 5, 10), k, 2.5)
			draw_line(c + Vector2(-14, 6), c + Vector2(12, -7), k, 2.5)

## Målesnora: loddet synker mot bunnen etter hvert som du blir målt.
func _tape(r: Rect2) -> void:
	var m: float = powers.measured() / 100.0
	draw_rect(r, Color(0, 0, 0, 0.45))
	for i in 11:
		var y := r.position.y + 6 + i * (r.size.y - 12) / 10.0
		draw_line(Vector2(r.position.x, y), Vector2(r.position.x + (14 if i % 5 == 0 else 8), y), Color(Style.DIM, 0.8), 1.5)
	var x := r.position.x + 24
	var y2 := r.position.y + 6 + m * (r.size.y - 22)
	var c := GREEN if m < 0.7 else Color("c22a3a")
	draw_line(Vector2(x, r.position.y), Vector2(x, y2), Style.BONE, 1.5)
	draw_colored_polygon(PackedVector2Array([Vector2(x - 5, y2), Vector2(x + 5, y2), Vector2(x + 3, y2 + 12), Vector2(x - 3, y2 + 12)]), c)

## Det loddet har funnet, vises under kompasset.
func _mark(p: Vector3, col: Color) -> void:
	var rig: CameraRig = base.rig
	var me: Vector3 = base.boat.position if base.boat.active else base.walker.position
	var yaw := -rig.yaw if rig.mode != "boat1" else -(base.boat.rotation.y + rig.yaw)
	var v := Vector2(p.x - me.x, p.z - me.z)
	var a := wrapf(rad_to_deg(atan2(v.x, -v.y)) - rad_to_deg(yaw), -180, 180)
	if absf(a) > 62.0: return
	var c := Vector2(960 + a * 4.0, 84 + sin(t * 3.0) * 2.0)
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, -8), c + Vector2(7, 0), c + Vector2(0, 8), c + Vector2(-7, 0)]), col)
	draw_string_outline(Style.body, c + Vector2(-40, 28), "%d m" % int(v.length()), HORIZONTAL_ALIGNMENT_CENTER, 80, 18, 4, Color(0, 0, 0, 0.5))
	draw_string(Style.body, c + Vector2(-40, 28), "%d m" % int(v.length()), HORIZONTAL_ALIGNMENT_CENTER, 80, 18, col)
