class_name Tips
extends Control
## Hjelp underveis: et kort råd første gang det er bruk for det. Hvert råd vises én gang per spill.

var main: Node
var now := {}
var left := 0.0
var pause := 3.0
var _tick := 0.0
var _a := 0.0
var _box := Style.plate("hud", 10, 0)

## [id, hvor lenge, tekst]. ok_<id> sier når det er bruk for rådet. De øverste går foran.
const LIST := [
	["rigg", 14.0, "Velg agn med {left} og {right}, og dybde med {fwd} og {back}. Hver art har sin smak. Det du lærer, står i fangstboka."],
	["kamp", 14.0, "Hold {reel} når fisken hviler, og slipp når den drar. Snøret ryker hvis merket blir stående i det røde."],
	["vrang", 12.0, "Den fisken var ikke en art. Den betaler seg godt, men lyset ditt brenner litt fortere for hver av dem."],
	["skrog", 10.0, "Skroget er skadet. På en slipp kan du reparere. Går det helt i stykker, mister du halve lasta."],
	["forstand", 11.0, "Lyset øverst er forstanden din, og det brenner ned. Kaffe, mat, ei seng og lysene i havna hjelper."],
	["diesel", 9.0, "Det er lite diesel igjen. Fyll på en slipp, og gå på halv fart til du er der."],
	["kveld", 14.0, "Klokka 21 blir det natt. {lamp} tenner lykta. Fisken er en annen om natta, og det er det andre også. Ei seng i havna er tryggest."],
	["ga", 11.0, "Gå med {fwd}, {left}, {back} og {right}. Hold {run} for å løpe."],
	["bruk", 9.0, "{use} snakker med folk, åpner dører og tar opp ting."],
	["pil", 12.0, "Den røde pila øverst viser vegen til oppdraget. {journal} åpner dagboka, og {map} åpner kartet."],
	["baat", 13.0, "{gear_up} og {gear_down} flytter maskinen ett hakk om gangen. {left} og {right} styrer roret. {stop} stanser."],
	["sakte", 10.0, "Du må gå sakte for å legge til. Ta ned farten i god tid, for Terna er tung."],
	["ringer", 11.0, "Ringene på vannet er fisk. Legg deg inntil, stans båten og trykk {use}."],
	["last", 10.0, "Lasterommet er snart fullt. {hold} åpner det. Der kan du flytte og snu fisken, eller skjære den til agn."],
	["selg", 11.0, "Mottakene betaler ulikt for ulike slag, og mindre når de har nok. Spør hva de vil ha andre steder."],
	["tavle", 10.0, "På oppslagstavla henger det nye bestillinger hver dag. De gir bedre betalt enn mottaket."],
	["kraft", 11.0, "{power} åpner kreftene du har lånt. Hver gang koster det litt av lyset ditt."]]

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	set_anchors_preset(PRESET_FULL_RECT)
	mouse_filter = MOUSE_FILTER_IGNORE

func _first() -> bool: return Game.S.played < 3600.0
func ok_ga() -> bool: return _first() and main.walker.active
func ok_bruk() -> bool: return _first() and main.walker.active and not main.use.is_empty()
func ok_pil() -> bool: return _first() and Game.S.played > 30.0 and main.walker.active
func ok_baat() -> bool: return _first() and main.boat.active
func ok_sakte() -> bool: return _first() and main.boat.active and absf(main.boat.speed()) > 3.2 and Game.S.played > 60.0 and main.world.threats.in_harbor(main.boat.position, 60.0) and Game.S.tips.has("ringer")
func ok_ringer() -> bool: return main.boat.active and Game.S.caught.is_empty() and not main.world.spots.best.is_empty() and main.world.spots.best.p.distance_to(Vector2(main.boat.position.x, main.boat.position.z)) < 110.0
func ok_rigg() -> bool: return main.ui.fishing.state == "rig"
func ok_kamp() -> bool: return main.ui.fishing.state in ["cast", "wait", "fight"]
func ok_vrang() -> bool: return Game.S.caught.keys().any(func(id): return Data.one("fish", id).get("aberration_of") != null)
func ok_skrog() -> bool: return Game.S.hull < Game.up("hull") * 0.6
func ok_forstand() -> bool: return Game.S.sanity < 50.0
func ok_diesel() -> bool: return main.boat.active and Game.S.fuel < 25.0
func ok_kveld() -> bool: return Game.S.hour > 18.8 and Game.S.hour < 21.5
func ok_last() -> bool:
	var n := 0
	for c in Game.S.cargo: n += Game.fish_cells(c).x * Game.fish_cells(c).y
	return main.boat.active and n > Game.up("hold") * 0.75
func _at(what: String) -> bool: return main.walker.active and not main.use.is_empty() and main.use.label.call() == World.SERVICE[what]
func ok_selg() -> bool: return _at("market")
func ok_tavle() -> bool: return _at("board")
func ok_kraft() -> bool: return Game.S.flags.has("kraft_noen")

func _process(d: float) -> void:
	visible = Game.playing and main.ui.stack.is_empty() and not main.scener.on
	if not visible: return
	# Fisken venter ikke, så de to rådene tar plassen til det som står der.
	for t in LIST.slice(0, 2):
		if Settings.v.tips and not now.is_empty() and now.id != t[0] and not Game.S.tips.has(t[0]) and call("ok_" + t[0]): show_tip(t)
	if not now.is_empty():
		left -= d
		_a = move_toward(_a, 1.0 if left > 0.0 else 0.0, d * 3.0)
		queue_redraw()
		# Har du alt gått videre fra fiskevalget, skal rådet om det også bort.
		if now.id == "rigg" and not ok_rigg(): left = minf(left, 0.0)
		if left <= 0.0 and _a <= 0.0:
			now = {}
			pause = 5.0
		return
	pause -= d
	_tick -= d
	if _tick > 0.0 or not Settings.v.tips or main.world.threats.danger > 0.3: return
	_tick = 0.4
	for t in LIST:
		if Game.S.tips.has(t[0]) or (pause > 0.0 and not t[0] in ["rigg", "kamp"]) or not call("ok_" + t[0]): continue
		show_tip(t)
		return

func show_tip(t: Array) -> void:
	Game.S.tips.append(t[0])
	now = {"id": t[0], "text": t[2]}
	left = t[1]
	Sfx.play("page", -12.0)

func _draw() -> void:
	if now.is_empty(): return
	var k := Style.k
	var size := int(24 * k)
	var w := minf(440.0 * k, 620.0)
	var s := Pad.fill(now.text)
	if Pad.on: s = s.replace("? og ?", "stikka")
	var h := Style.body.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, w - 40, size).y
	var r := Rect2(36, 560, w, h + 34)
	modulate.a = _a
	draw_style_box(_box, r)
	draw_rect(Rect2(r.position + Vector2(4, 6), Vector2(5, r.size.y - 12)), Style.RUST)
	draw_multiline_string(Style.body, r.position + Vector2(24, 18 + size * 0.85), s, HORIZONTAL_ALIGNMENT_LEFT, w - 40, size, -1, Style.BONE)
