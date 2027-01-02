class_name Hud
extends Control
## Alt som vises under spill, tegnet for hånd uten bilder.

var boat: Boat
var walker: Walker
var world: World
var rig: CameraRig
var prompt := ""
var depths: Array[float] = []
var _s := 0.0
var t := 0.0
var hint := ""
var hints := []       # [[handling, tekst], ...]
var _box := Style.plate("hud", 10, 0)

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE
	depths.resize(70)
	depths.fill(0.0)

func _process(d: float) -> void:
	t += d
	_s -= d
	if _s <= 0.0 and boat:
		_s = 0.18
		if depths[-1] == 0.0: depths.fill(-Terrain.height(boat.position.x, boat.position.z))
		depths.append(-Terrain.height(boat.position.x, boat.position.z))
		depths.pop_front()
	queue_redraw()

func txt(p: Vector2, s: String, size := 24, col := Style.BONE, font: Font = null, align := HORIZONTAL_ALIGNMENT_LEFT, w := -1.0) -> void:
	var f := font if font else Style.body
	draw_string_outline(f, p, s, align, w, size, 4, Color(0, 0, 0, 0.45))
	draw_string(f, p, s, align, w, size, col)

## Alt som tegnes etter dette, vokser ut fra punktet a.
func _grow(a: Vector2, k: float) -> void:
	draw_set_transform(a * (1.0 - k), 0.0, Vector2(k, k))

func panel(r: Rect2) -> void:
	draw_style_box(_box, r.grow(3))

func _draw() -> void:
	if not Game.playing: return
	var S := Game.S
	var W := 1920.0
	var H := 1080.0
	var k := Style.k
	# Når det fiskes, står det en ramme til høyre, og da må resten holde seg i hjørnene.
	var kr := 1.0 if boat.fishing or not world.gear.trawl.is_empty() else k
	if Game.S.tracked != "":
		_grow(Vector2(W, 0), kr)
		_soft(Rect2(W - 500, 0, 500, 150), true)
		_quest(Vector2(W - 470, 52))
	draw_set_transform(Vector2.ZERO)     # det er ikke plass til større kompass mellom rammene
	_compass(Vector2(W * 0.5, 44))
	_grow(Vector2.ZERO, k)
	_soft(Rect2(0, 0, 420, 254))
	# Klokke og penger
	var hh := int(S.hour)
	var mm := int((S.hour - hh) * 6.0) * 10
	txt(Vector2(36, 58), "Dag %d" % S.day, 30, Style.BONE, Style.caps)
	txt(Vector2(36, 92), "kl. %02d.%02d" % [hh, mm], 26, Style.RUST if Game.is_night() else Style.DIM)
	txt(Vector2(36, 126), "%d kr" % S.money, 26, Style.BONE)
	_candle(Vector2(196, 122), S.sanity / 100.0)
	_hullbar(Vector2(250, 60), S.hull / Game.up("hull"))
	_sky(Vector2(84, 206))
	_meal(Vector2(36, 282))
	if boat.active:
		_grow(Vector2(0, H), k)
		_telegraph(Vector2(40, H - 218))
		_fuel(Vector2(214, H - 212))
		_grow(Vector2(W, H), kr)
		_sonar(Rect2(W - 400, H - 210, 360, 170))
	_grow(Vector2(W * 0.5, H), k)
	if prompt != "":
		var kw := Pad.glyph_w("use", 36.0)
		var w := Style.body.get_string_size(prompt, HORIZONTAL_ALIGNMENT_LEFT, -1, 30).x + 48 + kw
		var r := Rect2(W * 0.5 - w * 0.5, H - 190, w, 54)
		panel(r)
		Pad.glyph(self, r.position + Vector2(12, 27), "use", 36.0)
		draw_string(Style.body, r.position + Vector2(kw + 26, 37), prompt, HORIZONTAL_ALIGNMENT_LEFT, -1, 30, Style.BONE)
	if hint != "": txt(Vector2(0, H - 40), hint, 22, Style.DIM, null, HORIZONTAL_ALIGNMENT_CENTER, W)
	if not hints.is_empty():
		# Har du krefter, ligger loddene til venstre. Da vises bare så mange knapper som får plass ved siden av.
		_grow(Vector2(0, H), k)
		var full := W / k       # bredden i denne målestokken
		var left := 660.0 if Game.S.flags.has("kraft_noen") or Game.S.get("measured", 0.0) > 0.0 else 0.0
		var h := hints.duplicate()
		while h.size() > 1 and Pad.row(null, Vector2.ZERO, h) > (full - left - 420.0 if left > 0.0 else full - (900.0 if boat.active and k > 1.0 else 60.0)): h.pop_back()
		var w := Pad.row(null, Vector2.ZERO, h)
		Pad.row(self, Vector2(left if left > 0.0 else (full - w) * 0.5, H - 46), h)
	draw_set_transform(Vector2.ZERO)
	if Settings.v.fps: txt(Vector2(W - 170, H - 14), "%d fps%s" % [Engine.get_frames_per_second(), "" if Settings.scale_k >= 1.0 else ", %d %%" % int(Settings.scale_k * 100)], 20)

## Mørk skygge som tones ut, så teksten kan leses mot lys himmel.
func _soft(r: Rect2, flip := false) -> void:
	var a := Color(0.03, 0.022, 0.028, 0.72)
	var b := Color(0.03, 0.022, 0.028, 0.0)
	var c := [a, b, b, a] if not flip else [b, a, a, b]
	c[2] = b
	c[3] = b
	draw_polygon(PackedVector2Array([r.position, Vector2(r.end.x, r.position.y), r.end, Vector2(r.position.x, r.end.y)]), PackedColorArray(c))
	draw_style_box(_box, Rect2(r.position + Vector2(18, 12), r.size - Vector2(36, 24)))

## Det du sist spiste, med ei stripe som krymper til virkningen er borte.
func _meal(p: Vector2) -> void:
	var m: Dictionary = Game.S.get("meal", {})
	if m.is_empty() or Game.now() >= float(m.until): return
	var f := Data.one("dishes", m.id)
	var tex := Style.icon(m.id)
	panel(Rect2(p - Vector2(12, 14), Vector2(384, 74)))
	if tex: draw_texture_rect(tex, Rect2(p + Vector2(-4, -8), Vector2(62, 62)), false)
	txt(p + Vector2(68, 14), f.name, 22)
	txt(p + Vector2(68, 36), f.effect, 18, Style.DIM)
	var k := (float(m.until) - Game.now()) / maxf(0.1, float(m.until) - float(m.from))
	draw_rect(Rect2(p + Vector2(68, 45), Vector2(290, 5)), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(p + Vector2(68, 45), Vector2(290 * k, 5)), Color("a08a4a"))

## Himmeluret: sol og måne går i bue over horisonten. Ved siden av står været nå og det som er i vente.
func _sky(c: Vector2) -> void:
	var sky := world.sky
	var hour: float = Game.S.hour
	var r := 40.0
	var night := Game.is_night()
	var arc := PackedVector2Array()
	for i in 25: arc.append(c + Vector2(cos(PI + PI * i / 24.0), sin(PI + PI * i / 24.0)) * r)
	var low := hour < 7.0 or hour > 18.0
	draw_colored_polygon(arc, Color("0b1420") if night else (Color("6b3a30") if low else Color("3f5563")))
	draw_polyline(arc, Style.BONE, 2.0)
	draw_line(c + Vector2(-r - 8, 0), c + Vector2(r + 8, 0), Style.BONE, 2.0)
	# Natta er fra 21 til 05, dagen er resten.
	var k := fposmod(hour - 21.0, 24.0) / 8.0 if night else (hour - 5.0) / 16.0
	var q := c + Vector2(-cos(k * PI), -sin(k * PI)) * (r - 13.0)
	if night:
		draw_circle(q, 8.0, Color("d6d8c4"))
		draw_circle(q + Vector2(4, -2), 7.0, Color("0b1420"))
	else:
		draw_circle(q, 13.0, Color(1.0, 0.7, 0.35, 0.22))
		draw_circle(q, 7.5, Color("f0b35e"))
	for i in 5:
		var a := PI + PI * i / 4.0
		draw_line(c + Vector2(cos(a), sin(a)) * r, c + Vector2(cos(a), sin(a)) * (r + 5.0), Style.DIM, 2.0)
	_weather_icon(c + Vector2(84, -18), sky.weather)
	txt(c + Vector2(114, -16), sky.weather.capitalize(), 26, Style.RUST if sky.weather == "storm" else Style.BONE)
	var nxt := sky.forecast()
	var s := "Barometeret står støtt"
	if sky.forced == "" and nxt != sky.weather and sky.hours_left() < 2.5: s = nxt.capitalize() + " i vente"
	txt(c + Vector2(114, 10), s, 20, Style.RUST if nxt == "storm" and s.ends_with("vente") else Style.DIM)

func _weather_icon(p: Vector2, w: String) -> void:
	var col := Style.BONE
	if w == "klart":
		if Game.is_night():
			for v in [Vector2(-9, -6), Vector2(6, -10), Vector2(9, 5), Vector2(-4, 7)]:
				draw_line(p + v - Vector2(4, 0), p + v + Vector2(4, 0), col, 2.0)
				draw_line(p + v - Vector2(0, 4), p + v + Vector2(0, 4), col, 2.0)
		else:
			draw_circle(p, 7.0, Color("f0b35e"))
			for i in 8: draw_line(p + Vector2.from_angle(i * PI / 4) * 11, p + Vector2.from_angle(i * PI / 4) * 16, Color("f0b35e"), 2.5)
		return
	if w == "skodde":
		for i in 4: draw_line(p + Vector2(-16 + (i % 2) * 6, -9 + i * 7), p + Vector2(10 + (i % 2) * 6, -9 + i * 7), col, 3.0)
		return
	var cc := Color("8f9a9c") if w == "storm" else col
	for b in [[-9, 0, 7], [0, -5, 9], [10, 0, 7]]: draw_circle(p + Vector2(b[0], b[1]), b[2], cc)
	draw_rect(Rect2(p + Vector2(-9, 0), Vector2(19, 7)), cc)
	if w == "regn":
		for i in 3: draw_line(p + Vector2(-7 + i * 8, 11), p + Vector2(-11 + i * 8, 19), Style.SEA, 2.5)
	if w == "storm": draw_polyline(PackedVector2Array([p + Vector2(3, 6), p + Vector2(-4, 14), p + Vector2(3, 14), p + Vector2(-3, 23)]), Color("ffd27a"), 3.0)

func _candle(p: Vector2, k: float) -> void:
	# Forstanden er et lys som brenner ned.
	var h := 14.0 + 52.0 * k
	draw_rect(Rect2(p.x - 9, p.y - h, 18, h), Color("d8cfae") if k > 0.3 else Color("b9a58a"))
	draw_rect(Rect2(p.x - 9, p.y - h, 5, h), Color(1, 1, 1, 0.25))
	draw_rect(Rect2(p.x - 17, p.y, 34, 5), Color("6d5a3a"))
	var fl := sin(t * 11.0) * 1.8 + sin(t * 23.0) * (1.0 if k > 0.3 else 3.2)
	var f := PackedVector2Array([Vector2(p.x - 6, p.y - h - 4), Vector2(p.x + fl, p.y - h - 14 - 14 * (0.4 + k * 0.6)), Vector2(p.x + 6, p.y - h - 4), Vector2(p.x, p.y - h)])
	draw_colored_polygon(f, Color("ffbf5e") if k > 0.3 else Color("7fd6a5"))
	draw_circle(Vector2(p.x + fl * 0.3, p.y - h - 9), 20.0, Color(1.0, 0.7, 0.3, 0.10))

func _hullbar(p: Vector2, k: float) -> void:
	var pts := func(f: float) -> PackedVector2Array:
		return PackedVector2Array([p + Vector2(0, 0), p + Vector2(130 * f, 0), p + Vector2(130 * f - (22 if f > 0.98 else 0), 24), p + Vector2(18, 24)])
	draw_colored_polygon(pts.call(1.0), Color(0, 0, 0, 0.5))
	if k > 0.16: draw_colored_polygon(pts.call(clampf(k, 0.0, 1.0)), Color("5f7f62") if k > 0.35 else Style.RUST)
	var o: PackedVector2Array = pts.call(1.0)
	o.append(o[0])
	draw_polyline(o, Style.BONE, 2.0)
	txt(p + Vector2(0, 50), "Skrog %d" % ceili(Game.S.hull), 20, Style.DIM)

func _compass(c: Vector2) -> void:
	var yaw := -rig.yaw if rig.mode != "boat1" else -(boat.rotation.y + rig.yaw)
	var deg := rad_to_deg(yaw)
	panel(Rect2(c.x - 260, c.y - 26, 520, 46))
	var names := {0: "N", 45: "NØ", 90: "Ø", 135: "SØ", 180: "S", 225: "SV", 270: "V", 315: "NV"}
	for a in range(0, 360, 15):
		var q := wrapf(a - deg, -180, 180)
		if absf(q) > 62: continue
		var x := c.x + q * 4.0
		var fade := 1.0 - absf(q) / 70.0
		if names.has(a): draw_string(Style.caps, Vector2(x - 30, c.y + 9), names[a], HORIZONTAL_ALIGNMENT_CENTER, 60, 26, Color(Style.RUST if a == 0 else Style.BONE, fade))
		else: draw_line(Vector2(x, c.y - 6), Vector2(x, c.y + 6), Color(Style.DIM, fade), 2)
	draw_line(Vector2(c.x, c.y - 26), Vector2(c.x, c.y - 16), Style.RUST, 3)
	if boat.active:
		for b in world.gear.blips():
			var bv := Vector2(b[0].x - boat.position.x, b[0].z - boat.position.z)
			var ba := wrapf(rad_to_deg(atan2(bv.x, -bv.y)) - deg, -180, 180)
			if absf(ba) < 62.0: draw_circle(Vector2(c.x + ba * 4.0, c.y + 14), 3.5, b[1])
	var m: Variant = marker()
	if m != null:
		var me := walker.position if walker.active else boat.position
		var v := Vector2(m.x - me.x, m.z - me.z)
		var a2 := wrapf(rad_to_deg(atan2(v.x, -v.y)) - deg, -180, 180)
		var x2 := c.x + clampf(a2, -63, 63) * 4.0
		draw_colored_polygon(PackedVector2Array([Vector2(x2, c.y + 22), Vector2(x2 - 9, c.y + 38), Vector2(x2 + 9, c.y + 38)]), Style.RUST)
		txt(Vector2(x2 - 60, c.y + 60), "%d m" % int(v.length()), 20, Style.RUST, null, HORIZONTAL_ALIGNMENT_CENTER, 120)

func marker() -> Variant:
	var id: String = Game.S.tracked
	if id == "" or not Game.S.quests.has(id): return null
	return locate(Game.stage(id).get("marker", {}))

func locate(m: Dictionary) -> Variant:
	if m.has("npc"):
		for n in world.npcs:
			if n.d.id == m.npc: return n.pos
	if m.has("poi"): return world.poi_pos.get(m.poi)
	if m.has("harbor") and world.harbors.has(m.harbor): return world.harbors[m.harbor].tip
	if m.has("island"):
		var i := Data.one("islands", m.island)
		if not i.is_empty(): return Vector3(i.x, 0, i.z)
	return null

func _quest(p: Vector2) -> void:
	var id: String = Game.S.tracked
	if id == "" or Game.S.quests.get(id, "done") == "done": return
	txt(p, Data.one("quests", id).title, 30, Style.BONE, Style.caps, HORIZONTAL_ALIGNMENT_RIGHT, 434)
	var s: String = Game.stage_text(id)
	draw_multiline_string_outline(Style.body, p + Vector2(0, 32), s, HORIZONTAL_ALIGNMENT_RIGHT, 434, 22, 5, 4, Color(0, 0, 0, 0.45))
	draw_multiline_string(Style.body, p + Vector2(0, 32), s, HORIZONTAL_ALIGNMENT_RIGHT, 434, 22, 5, Color("cfc8b2"))

func _telegraph(p: Vector2) -> void:
	panel(Rect2(p, Vector2(160, 178)))
	for i in 5:
		var y := p.y + 34 + (4 - i) * 31.0
		var on := boat.gear == i
		draw_string(Style.caps, Vector2(p.x + 44, y), Boat.NAMES[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Style.BONE if on else Color(Style.DIM, 0.6))
		draw_circle(Vector2(p.x + 24, y - 8), 6.0 if on else 3.0, Style.RUST if on else Style.DIM)

func _fuel(p: Vector2) -> void:
	panel(Rect2(p, Vector2(150, 172)))
	txt(p + Vector2(14, 38), "%.1f knop" % (absf(boat.speed()) * 1.944), 26, Style.BONE)
	txt(p + Vector2(14, 74), "Diesel", 20, Style.DIM)
	var k: float = Game.S.fuel / Game.FUEL_MAX
	draw_rect(Rect2(p + Vector2(14, 84), Vector2(122, 12)), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(p + Vector2(14, 84), Vector2(122 * k, 12)), Style.RUST if k < 0.2 else Color("a08a4a"))
	txt(p + Vector2(14, 128), "Lykt " + ("på" if boat.lamp_on else "av"), 20, Color("ffcf7a") if boat.lamp_on else Style.DIM)

func _sonar(r: Rect2) -> void:
	# Ekkolodd: bunnprofilen under båten, begrenset av loddets rekkevidde.
	panel(r)
	var reach := Game.up("sonar")
	var top := r.position.y + 40
	var hgt := r.size.y - 52
	var d: float = depths[-1]
	var scale := clampf(maxf(10.0, depths.max() * 1.25), 10.0, reach * 1.1)
	var pts := PackedVector2Array()
	for i in depths.size():
		pts.append(Vector2(r.position.x + 6 + i * (r.size.x - 12) / (depths.size() - 1.0), top + clampf(depths[i] / scale, 0.0, 1.0) * hgt))
	var fill := pts.duplicate()
	fill.append(Vector2(r.end.x - 6, r.end.y - 6))
	fill.append(Vector2(r.position.x + 6, r.end.y - 6))
	draw_rect(Rect2(r.position.x + 6, top, r.size.x - 12, hgt + 6), Color(0.035, 0.055, 0.06, 0.9))
	for i in pts.size() - 1:
		draw_colored_polygon(PackedVector2Array([pts[i], pts[i + 1], Vector2(pts[i + 1].x, r.end.y - 6), Vector2(pts[i].x, r.end.y - 6)]) if pts[i].y < r.end.y - 7 or pts[i + 1].y < r.end.y - 7 else PackedVector2Array([Vector2(pts[i].x, r.end.y - 7), Vector2(pts[i + 1].x, r.end.y - 7), Vector2(pts[i].x, r.end.y - 6)]), Color(0.30, 0.35, 0.29, 0.95))
	var s := world.spots.near(boat.position, 26.0)
	if not s.is_empty():
		for i in 7:
			var q := Vector2(r.end.x - 60 + sin(t * 0.9 + i * 2.1) * 34, top + hgt * (0.3 + 0.06 * i) + sin(t * 1.3 + i) * 5)
			draw_arc(q, 7, PI * 1.15, PI * 1.85, 6, Color("d8e6b0"), 2.5)
	# Vrak viser seg som en kantete ujevnhet på bunnen, hvis loddet når ned.
	if d <= reach and not world.gear.site_near(boat.position, 24.0).is_empty():
		var by := top + clampf(d / scale, 0.0, 1.0) * hgt
		draw_polyline(PackedVector2Array([Vector2(r.end.x - 92, by), Vector2(r.end.x - 84, by - 16), Vector2(r.end.x - 66, by - 12), Vector2(r.end.x - 62, by - 24), Vector2(r.end.x - 48, by - 10), Vector2(r.end.x - 34, by)]), Style.RUST, 3.0)
	txt(r.position + Vector2(12, 30), "%.0f m" % d if d <= reach else "mer enn %.0f m" % reach, 26, Style.BONE if d > 3.0 else Style.RUST)
	txt(r.position + Vector2(r.size.x - 172, 29), {"fjaere": "Fjære", "kyst": "Kyst", "sokkel": "Sokkel", "djup": "Djup", "avgrunn": "Marbakken", "myr": "Tareskog"}[FishSpots.zone(boat.position.x, boat.position.z)] if d <= reach else "Ukjent", 22, Style.DIM, null, HORIZONTAL_ALIGNMENT_RIGHT, 160)
