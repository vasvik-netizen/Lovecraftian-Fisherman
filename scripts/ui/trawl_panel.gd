class_name TrawlPanel
extends Control
## Bunnen slik vaieren kjenner den: posen, steinene som kommer og hvor stramt det er.

var gear: Gear
var t := 0.0

func _ready() -> void:
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE

func _process(d: float) -> void:
	visible = Game.playing and gear != null and not gear.trawl.is_empty() and gear.ui.stack.is_empty()
	t += d
	if visible: queue_redraw()

func _draw() -> void:
	if gear == null or gear.trawl.is_empty(): return
	var tr := gear.trawl
	var r := Rect2(1330, 240, 550, 420)
	draw_rect(r, Color(0.02, 0.05, 0.06, 0.88))
	var bad: bool = tr.state in ["hekta", "noe"]
	draw_rect(r, Color("e0502c") if bad and fmod(t, 0.6) < 0.35 else Color("6d6852"), false, 2.0)
	var ttl: String = {"hekta": "Bunntak! Slå bakk", "noe": "Noe drar. Full maskin!", "inn": "Tar inn trålen"}.get(tr.state, tr.why)
	draw_string(Style.caps, r.position + Vector2(0, 40), ttl, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 29, Style.RUST if bad else (Style.BONE if tr.ok else Color("d0b050")))
	var b := gear.boat
	var w := Rect2(r.position.x + 8, r.position.y + 58, r.size.x - 16, 232)
	draw_rect(w, Color(0.03, 0.12, 0.13, 1.0))
	# Fra posen (venstre) og framover forbi baugen, så langt loddet når.
	var tail: Vector3 = tr.p
	var head := -b.global_basis.z
	var toward := b.position - tail
	toward.y = 0.0
	var tl := toward.length()
	toward = toward.normalized()
	var ahead := clampf(Game.up("sonar") * 0.9, 20.0, 90.0)
	var total := tl + ahead + 12.0
	var n := 70
	var hs := PackedFloat32Array()
	var stone := []
	var deep := 12.0
	for i in n:
		var s := -12.0 + total * i / (n - 1.0)
		var q := tail + toward * s if s < tl else b.position + head * (s - tl)
		var dd := -Terrain.quick(q.x, q.z)
		hs.append(dd)
		stone.append(Gear.rock(q.x, q.z) or dd < 5.5)
		deep = maxf(deep, dd * 1.2)
	# Kartet er i trinn på noen meter. Jevn det ut, så bunnen ser ut som bunn.
	for k in 2:
		var o := hs.duplicate()
		for i in range(2, n - 2): hs[i] = (o[i - 2] + o[i - 1] + o[i] + o[i + 1] + o[i + 2]) / 5.0
	var X := func(i: float) -> float: return w.position.x + i / (n - 1.0) * w.size.x
	var Y := func(dd: float) -> float: return w.position.y + 14 + clampf(dd / deep, 0.0, 1.0) * (w.size.y - 22)
	for i in n - 1:
		var y0: float = Y.call(hs[i])
		var y1: float = Y.call(hs[i + 1])
		var x0: float = X.call(i)
		var x1: float = X.call(i + 1)
		draw_colored_polygon(PackedVector2Array([Vector2(x0, y0), Vector2(x1, y1), Vector2(x1, w.end.y + 1), Vector2(x0, w.end.y + 1)]), Color("4c5f49"))
		if stone[i]:
			draw_colored_polygon(PackedVector2Array([Vector2(x0 - 1, y0 + 2), Vector2(x0 + 3, y0 - 17), Vector2(x1 + 1, y1 - 13), Vector2(x1 + 3, y1 + 2)]), Color("c8713d") if i * total / n > 8.0 else Color("7a5236"))
	draw_line(Vector2(w.position.x, w.position.y + 14), Vector2(w.end.x, w.position.y + 14), Color("a9c7bd"), 2.0)
	var pi_ := 12.0 / total * (n - 1)
	var bi := (12.0 + tl) / total * (n - 1)
	var ty: float = Y.call(minf(tr.get("depth", 10.0), Gear.REACH[int(Game.S.upgrades.trawl)])) - 6.0 - tr.lift * 34.0
	if tr.len < 45.0: ty = lerpf(w.position.y + 16, ty, clampf((tr.len - 12.0) / 34.0, 0.0, 1.0))
	var bp := Vector2(X.call(bi), w.position.y + 12)
	var tp := Vector2(X.call(pi_), ty)
	draw_line(bp, tp + Vector2(12, 0), Color("e8dfc6").lerp(Color("e0502c"), tr.ten if bad else 0.0), 2.0 + (tr.ten * 2.0 if bad else 0.0))
	draw_colored_polygon(PackedVector2Array([bp + Vector2(-17, -6), bp + Vector2(19, -6), bp + Vector2(12, 5), bp + Vector2(-14, 5)]), Style.BONE)
	var k: float = tr.bag.size() / Game.up("trawl")
	var sz := 9.0 + 9.0 * k
	draw_colored_polygon(PackedVector2Array([tp + Vector2(14, -sz * 0.9), tp + Vector2(14, sz * 0.5), tp + Vector2(-8, sz * 0.55), tp + Vector2(-22, 0), tp + Vector2(-8, -sz * 0.75)]), Color("a08c5e"))
	if tr.state == "noe":
		# Det er for stort til at skjermen får med seg formen.
		var gy := tp.y + 8
		for i in 5:
			var a := t * 1.7 + i * 1.3
			draw_line(Vector2(w.position.x, gy + sin(a) * 18 + i * 7 - 14), tp + Vector2(-16, sin(a * 1.4) * 5), Color(0, 0.005, 0.01, 0.95), 7.0 - i)
	# Målere
	var y2 := w.end.y + 30
	_bar(Vector2(r.position.x + 16, y2), "Pose %d/%d" % [tr.bag.size(), int(Game.up("trawl"))], k, Color("a08a4a"))
	if bad: _bar(Vector2(r.position.x + 16, y2 + 46), "Vaier", tr.ten, Color("e0502c"))
	else: _speed(Vector2(r.position.x + 16, y2 + 46))
	var foot := Pad.fill("{reel} løfter over stein")
	if tr.state == "hekta" or tr.state == "noe": foot = Pad.fill("{use} kapper vaieren")
	elif tr.get("on_spot", false) and tr.ok: foot = "Du går gjennom en stim"
	draw_string(Style.body, Vector2(r.position.x, r.end.y - 14), foot, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 22, Style.DIM)

func _bar(p: Vector2, label: String, k: float, c: Color) -> void:
	draw_string(Style.body, p + Vector2(0, 6), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Style.BONE)
	draw_rect(Rect2(p + Vector2(140, -10), Vector2(376, 16)), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(p + Vector2(140, -10), Vector2(376 * clampf(k, 0, 1), 16)), c)

func _speed(p: Vector2) -> void:
	draw_string(Style.body, p + Vector2(0, 6), "Fart", HORIZONTAL_ALIGNMENT_LEFT, -1, 22, Style.BONE)
	var o := p + Vector2(140, -10)
	draw_rect(Rect2(o, Vector2(376, 16)), Color(0, 0, 0, 0.6))
	draw_rect(Rect2(o + Vector2(376 * 0.9 / 6.0, 0), Vector2(376 * 2.8 / 6.0, 16)), Color("3f5f47"))
	var x := clampf(absf(gear.boat.speed()) / 6.0, 0.0, 1.0) * 376
	draw_rect(Rect2(o + Vector2(x - 2, -4), Vector2(5, 24)), Style.BONE)
