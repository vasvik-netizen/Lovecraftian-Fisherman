class_name Mood
extends Node
## Musikk og lydbilde. Musikken følger sted, tid, vær og fare, og tar pauser så sjøen får slippe til.
## Lydbildet er sløyfer som får styrke etter hvor du står. Styrken går i trinn (se regelen i README).

const PLAY := 165.0        # så lenge spiller et stykke før det tar pause
const FADE := 7.0
var main: Node
var world: World
var picked := ""           # stykket som passer her
var _want := ""
var _held := 0.0           # hvor lenge det nye valget har stått fast
var _played := 0.0
var _rest := 0.0
var _hunted := false
var _port := ""            # havna du er i lydkretsen til
var _away := true          # har vært langt nok unna til at ankomsten skal merkes
var _tick := 0.0
var _burst := 8.0
var _hour := -1.0
var _shore := 99.0
var _menu := false

static func data() -> Dictionary:
	if _d.is_empty(): _d = Data.read_json("res://data/stemning.json", {})
	return _d
static var _d := {}

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	world = main.world

func at() -> Vector3:
	return main.boat.position if main.boat.active else main.walker.position

## Nærmeste havn: [id, meter til kaia].
func port(p: Vector3) -> Array:
	var best := ["", 1e9]
	for id in world.harbors:
		var h: Dictionary = world.harbors[id]
		var q := minf(Vector2(h.tip.x - p.x, h.tip.z - p.z).length(), Vector2(h.center.x - p.x, h.center.z - p.z).length())
		if q < best[1]: best = [id, q]
	return best

# --- Musikk ------------------------------------------------------------------------------------
## Kalles hvert halve sekund mens du er ute.
func music(p: Vector3) -> void:
	var dg: float = world.threats.danger
	_hunted = dg > (0.35 if _hunted else 0.6)
	if _hunted:
		_want = "chase"
		picked = "chase"
		_played = 0.0
		_rest = 0.0
		Sfx.music("chase", 1.2)
		return
	var w := choose(p)
	if w != _want:
		_want = w
		_held = 0.0
	_held += 0.5
	if w != picked and (_held >= 3.0 or picked == ""):
		var calm := picked != "chase"
		picked = w
		_played = 0.0
		_rest = 0.0
		Sfx.music(w, FADE if calm else 5.0)
		return
	# Pauser. Stormen og havnene puster kortere enn åpen sjø.
	if _rest > 0.0:
		_rest -= 0.5
		if _rest <= 0.0:
			_played = 0.0
			Sfx.music(picked, 6.0)
		return
	Sfx.music(picked, FADE)   # tilbake etter rom og motiver
	_played += 0.5
	if _played > PLAY and picked != "sjo_storm":
		_rest = randf_range(28.0, 45.0) if _port != "" else randf_range(45.0, 80.0)
		Sfx.music("", 9.0)

func choose(p: Vector3) -> String:
	var q := port(p)
	if _port != "" and (q[0] != _port or q[1] > 190.0): _port = ""
	if _port == "" and q[1] < 145.0: _port = q[0]
	var night := Game.is_night()
	if _port != "": return data().havner.get(_port, {}).get("natt" if night else "dag", "harbor")
	var w: String = world.sky.weather
	if w == "storm": return "sjo_storm"
	if w == "skodde": return "sjo_skodde"
	if main.walker.active: return "sjo_skodde" if night else "island"
	if night: return "sail_night"
	var h: float = Game.S.hour
	if h < 6.15: return ""                       # stille før sola kommer
	if h < 10.0: return "sjo_morgen"
	return "sjo_kveld" if h > 16.5 else "sail_day"

## Uroen under musikken: 0 til 1.
func unease() -> float:
	var t := world.threats
	var u := clampf((60.0 - Game.S.sanity) / 60.0, 0.0, 1.0) * 0.55
	if not t.active.is_empty() or not t.stalkers.is_empty(): u = maxf(u, 0.35)
	u = maxf(u, t.danger * 1.1 if not _hunted else 0.25)
	return clampf(u, 0.0, 0.85)

# --- Lydbilde ------------------------------------------------------------------------------------
static func st(x: float) -> float: return snappedf(clampf(x, 0.0, 1.0), 0.06)

func _process(d: float) -> void:
	_tick -= d
	if _tick > 0.0 or not main.ready_to_play: return
	_tick = 0.4
	var inside: bool = main.inne.on
	Sfx.room(inside and main.inne.d.get("rom_klang", false))
	if inside:
		Sfx.muffle(1500.0)
		for l in ["kai", "brenning", "furu", "lyng", "skrog", "rigg", "fabrikk", "tare"]: Sfx.loop(l, 0.0)
		Sfx.loop("uro", st((40.0 - Game.S.sanity) / 60.0))
		return
	Sfx.muffle(3000.0 if main.rig.mode == "boat1" else 20000.0)
	var p: Vector3 = main.boat.position if not Game.playing else at()
	_scape(p)
	if not Game.playing or get_tree().paused:
		Sfx.loop("uro", 0.0)
		return
	Sfx.loop("uro", st(unease()))
	_passage()
	_arrive(p)
	_burst -= 0.4
	if _burst <= 0.0: _odd(p)

func _scape(p: Vector3) -> void:
	var n: Dictionary = world.sky.now
	var q := port(p)
	var foot: bool = main.walker.active
	var near := 1.0 - clampf((q[1] - 25.0) / 70.0, 0.0, 1.0)      # ved kaia
	_shore = shore(p)
	var land := clampf(_shore / 70.0, 0.0, 1.0) if foot else 0.0  # innover på øya blir sjøen fjernere
	var night: float = 1.0 - world.sky.light_level
	var gust: float = world.sky.gust
	Sfx.loop("rain", st(minf(n.rain * 0.95, 0.9)))
	Sfx.loop("sea_calm", st(clampf(1.1 - n.amp, 0.12, 0.8) * 0.7 * (1.0 - 0.7 * land) * (1.0 - 0.45 * near)))
	Sfx.loop("sea_rough", st((n.amp - 0.45) * 0.85 * (1.0 - 0.55 * land) * (1.0 - 0.4 * near)))
	Sfx.loop("wind", maxf(0.05, st(n.wind * 0.62 * (1.0 + gust * 0.35) * (1.0 - 0.25 * near))))
	Sfx.loop("night", st((night if Game.is_night() else 0.0) * 0.55 * (1.0 - n.rain * 0.8)))
	Sfx.loop("kai", st(near * 0.62))
	var surf: float = (1.0 - clampf(_shore / 60.0, 0.0, 1.0)) * (0.22 + n.amp * 0.55) * (1.0 - 0.7 * near)
	Sfx.loop("brenning", st(surf))
	var i := isle(p)
	var on := 0.0 if i.is_empty() else 1.0 - smoothstep(0.8, 1.35, Vector2(i.x - p.x, i.z - p.z).length() / float(i.radius))
	var bio: String = i.get("biome", "")
	Sfx.loop("furu", st(on * (0.18 + n.wind * 0.55) if bio == "furu" else 0.0))
	Sfx.loop("lyng", st(on * n.wind * 0.7 if foot and bio in ["gress", "aske", "myr"] else 0.0))
	var own: String = data().havner.get(q[0], {}).get("sloyfe", "")
	for l in ["fabrikk", "tare"]: Sfx.loop(l, st((1.0 - clampf((q[1] - 20.0) / 130.0, 0.0, 1.0)) * 0.6) if own == l else 0.0)
	var b: Boat = main.boat
	Sfx.loop("skrog", st(absf(b.speed()) / 8.0 * 0.75 if b.active else 0.0), 0.92 + clampf(absf(b.speed()) * 0.018, 0.0, 0.2))
	Sfx.loop("rigg", st((n.wind * (1.0 + gust * 0.3) - 0.7) * 0.7 if b.active or near > 0.3 else 0.0))

## Meter til nærmeste strandlinje, grovt regnet.
func shore(p: Vector3) -> float:
	var wet := Terrain.height(p.x, p.z) < 0.0
	for r in [5.0, 11.0, 20.0, 32.0, 48.0]:
		for k in 8:
			var a := TAU * k / 8.0
			if (Terrain.height(p.x + cos(a) * r, p.z + sin(a) * r) < 0.0) != wet: return r
	return 70.0

func isle(p: Vector3) -> Dictionary:
	for i in Data.list("islands"):
		if world.islands.has(i.id) and Vector2(i.x - p.x, i.z - p.z).length() < i.radius * 1.35: return i
	return {}

## Enkeltlyder som gir stedet liv: vindkast, tau, fisk som vaker, lom og ugle.
func _odd(p: Vector3) -> void:
	_burst = randf_range(7.0, 18.0)
	if world.threats.danger > 0.3 or Sfx._hush > 0.0: return
	var n: Dictionary = world.sky.now
	var h: float = Game.S.hour
	var q := port(p)
	var i := isle(p)
	var foot: bool = main.walker.active
	var l := []
	if n.wind > 0.5: l.append_array(["kast", "kast"])
	if q[1] < 60.0: l.append_array(["tau", "tau"])
	if n.amp < 0.8 and _shore < 40.0 or main.boat.active and n.amp < 0.7: l.append("vak")
	if q[1] > 60.0 and q[1] < 260.0 and main.boat.active: l.append("boyeklokke")
	if (h > 18.5 and h < 22.0 or h > 4.0 and h < 7.0) and n.rain < 0.2 and _shore < 69.0: l.append_array(["lom", "lom"])
	if foot and i.get("biome", "") == "furu" and Game.is_night(): l.append_array(["ugle", "gren"])
	if l.is_empty(): return
	var a := randf() * TAU
	var o := p + Vector3(cos(a), 0.05, sin(a)) * randf_range(14.0, 40.0)
	match l.pick_random():
		"kast": Sfx.play("kast%d" % randi_range(1, 3), -2.0 + n.wind * 3.0, randf_range(0.9, 1.1))
		"tau": Sfx.far("tau%d" % randi_range(1, 3), world.harbors[q[0]].tip, 4.0, 40.0, randf_range(0.9, 1.1))
		"vak": Sfx.far("vak%d" % randi_range(1, 2), o, -2.0, 30.0, randf_range(0.9, 1.2))
		"boyeklokke": Sfx.far("boyeklokke", world.harbors[q[0]].tip, 0.0, 90.0)
		"lom": Sfx.far("lom", p + Vector3(cos(a), 0.1, sin(a)) * 90.0, 4.0, 80.0, randf_range(0.95, 1.05))
		"ugle": Sfx.far("ugle", o + Vector3(0, 6, 0), 2.0, 50.0)
		"gren": Sfx.far("gren", o, 2.0, 40.0)

# --- Døgnet og ankomst ------------------------------------------------------------------------------
func _passage() -> void:
	var h: float = Game.S.hour
	var was := _hour
	_hour = h
	if was < 0.0 or absf(h - was) > 0.3 or world.threats.danger > 0.2 or main.scener.on: return
	var fair: bool = world.sky.weather in ["klart", "skyet", "skodde"]
	if was < 6.0 and h >= 6.0 and fair: Sfx.sting("soloppgang")
	if was < 19.4 and h >= 19.4 and fair: Sfx.sting("kveld")

## Første glimt av ei havn når du kommer fra sjøen.
func _arrive(p: Vector3) -> void:
	var q := port(p)
	if q[1] > 340.0: _away = true
	if not _away or q[1] > 200.0: return
	_away = false
	if not main.boat.active or world.threats.danger > 0.2 or not main.ui.stack.is_empty(): return
	Sfx.sting("ankomst", -5.0, -14.0)
	main.ui.title(world.harbors[q[0]].d.name, "", 3.5)
