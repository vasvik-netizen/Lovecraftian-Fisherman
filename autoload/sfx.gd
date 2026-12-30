extends Node
## Lyd: korte effekter, sløyfer med mykt volum og musikk med overgang.

const LOOPS := ["reel_loop", "winch", "heartbeat", "engine", "sea_calm", "sea_rough", "wind", "night", "rain", "underwater", "tavern", "sluk_loop",
	"ild", "vann", "klokkeverk", "maskin",
	"kai", "brenning", "furu", "lyng", "skrog", "rigg", "fabrikk", "tare", "uro",
	"theme", "sail_day", "sail_night", "harbor", "island", "chase",
	"havn_natt", "havn_skjelvika", "havn_klokkar", "havn_flate", "havn_krogh", "havn_null", "havn_umal",
	"sjo_morgen", "sjo_kveld", "sjo_skodde", "sjo_storm"]
## Sløyfer som høres utenfra. De dempes sammen når du er i styrhuset eller innendørs (muffle).
const UTE := ["sea_calm", "sea_rough", "wind", "night", "rain", "kai", "brenning", "furu", "lyng", "skrog", "rigg", "fabrikk", "tare"]
const GAIN := {"foghorn": -5.0, "gull1": -14.0, "gull2": -14.0, "gull3": -14.0, "whisper1": -9.0, "whisper2": -9.0, "whisper3": -9.0,
	"whisper4": -9.0, "growl": -4.0, "ui_click": -14.0, "ui_open": -12.0, "ui_back": -13.0, "page": -8.0, "coin": -8.0, "creak1": -12.0,
	"creak2": -12.0, "creak3": -12.0, "bell": -8.0, "step_grass1": -9.0, "step_grass2": -9.0, "step_grass3": -9.0, "quest": -8.0,
	"quest_done": -7.0, "catch": -6.0, "catch_wrong": -5.0, "sting": -5.0,
	"draug_skrik": -5.0, "hvalsang": -3.0, "rop": -6.0, "gast_skrik": -7.0, "maaler_klikk": -4.0, "kraft": -5.0,
	"tau1": -13.0, "tau2": -13.0, "tau3": -13.0, "kast1": -11.0, "kast2": -11.0, "kast3": -11.0, "gren": -8.0, "ugle": -13.0, "lom": -12.0,
	"thunder1": 0.0, "thunder2": 0.0, "thunder3": 0.0}

## Styrke på sløyfer som ellers overdøver resten. Maskinen lå 8 dB over alt annet til sammen.
const TRIM := {"engine": 0.32}

var cache := {}
var loops := {}     # id -> {p, target}
var music_id := ""
var music_a: AudioStreamPlayer      # det som spiller
var music_b: AudioStreamPlayer      # det som tones ut
var motif: AudioStreamPlayer        # korte motiver (sting)
var _low := AudioEffectLowPassFilter.new()
var _klang := AudioEffectReverb.new()
var _cut := 20000.0
var _cut_to := 20000.0

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	AudioServer.add_bus()
	var u := AudioServer.bus_count - 1
	AudioServer.set_bus_name(u, "Ute")
	AudioServer.set_bus_send(u, "Amb")
	AudioServer.add_bus_effect(u, _low)
	AudioServer.set_bus_effect_enabled(u, 0, false)
	_klang.room_size = 0.82
	_klang.damping = 0.45
	_klang.wet = 0.2
	_klang.dry = 0.9
	_klang.hipass = 0.15
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Sfx"), _klang)
	room(false)
	music_a = _player("Music")
	music_b = _player("Music")
	motif = _player("Music")

## Klang på alle effekter, til kirka og hulene. Av ellers, så den ikke koster noe.
func room(on: bool) -> void:
	AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Sfx"), 0, on)

## Demper alt som høres utenfra. 20000 er åpent.
func muffle(hz: float) -> void:
	_cut_to = hz

func _player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	p.volume_db = -60
	add_child(p)
	return p

func stream(id: String) -> AudioStream:
	if not cache.has(id):
		var path := "res://assets/audio/%s.ogg" % id
		var s: AudioStream = load(path) if ResourceLoader.exists(path) else null
		if s is AudioStreamOggVorbis: s.loop = LOOPS.has(id)
		cache[id] = s
	return cache[id]

func play(id: String, vol := 0.0, pitch := 1.0) -> void:
	var s := stream(id)
	if s == null: return
	var p := _player("Sfx")
	p.stream = s
	p.volume_db = vol + GAIN.get(id, 0.0)
	p.pitch_scale = pitch
	p.finished.connect(p.queue_free)
	p.play()

func one_of(base: String, n: int, vol := 0.0) -> void:
	play(base + str(randi_range(1, n)), vol, randf_range(0.93, 1.07))

func at(id: String, node: Node3D, vol := 0.0, dist := 40.0) -> void:
	var s := stream(id)
	if s == null: return
	var p := AudioStreamPlayer3D.new()
	p.stream = s
	p.bus = "Sfx"
	p.unit_size = dist * 0.25
	p.max_distance = dist * 6.0
	p.volume_db = vol + GAIN.get(id, 0.0) + 4.0
	node.add_child(p)
	p.finished.connect(p.queue_free)
	p.play()

## Setter ønsket styrke (0-1) på en sløyfe. Kalles gjerne hvert bilde.
func loop(id: String, level: float, pitch := 1.0) -> void:
	if not loops.has(id):
		if level <= 0.001 or stream(id) == null: return
		var p := _player("Ute" if UTE.has(id) else ("Music" if id == "uro" else "Amb"))
		p.stream = stream(id)
		p.play(randf() * 2.0)
		loops[id] = {"p": p, "target": 0.0, "now": 0.0, "pitch": pitch}
	loops[id].target = level
	loops[id].pitch = maxf(0.05, pitch)

## Spill i et punkt i verden, uten at noe må stå der.
func far(id: String, pos: Vector3, vol := 0.0, dist := 60.0, pitch := 1.0) -> AudioStreamPlayer3D:
	var s := stream(id)
	if s == null: return null
	var p := AudioStreamPlayer3D.new()
	p.stream = s
	p.bus = "Sfx"
	p.unit_size = dist * 0.25
	p.max_distance = dist * 6.0
	p.volume_db = vol + GAIN.get(id, 0.0) + 4.0
	p.pitch_scale = pitch
	add_child(p)
	p.global_position = pos
	p.finished.connect(p.queue_free)
	p.play()
	return p

## Bytter musikk over «secs» sekunder. Et stykke fortsetter der det slapp, og tom id gir stillhet.
func music(id: String, secs := 2.5) -> void:
	if id == music_id: return
	if music_id != "" and music_a.playing: _pos[music_id] = music_a.get_playback_position()
	var back: bool = id != "" and id == _old and music_b.playing    # på vei ut, men ombestemte seg
	_old = music_id
	music_id = id
	var t := music_a
	music_a = music_b
	music_b = t
	var k := _ka
	_ka = _kb if back else 0.0
	_kb = k
	_rate = 1.0 / maxf(0.2, secs)
	if back: return
	music_a.stop()
	music_a.stream = stream(id) if id != "" else null
	music_a.volume_db = -60.0
	if music_a.stream: music_a.play(0.0 if id in ["theme", "chase", "ending"] else float(_pos.get(id, 0.0)))

## Et kort motiv oppå musikken. Musikken viker mens det spiller.
func sting(id: String, vol := -3.0, under := -26.0) -> void:
	var s := stream(id)
	if s == null: return
	motif.stream = s
	motif.volume_db = vol
	motif.play()
	duck(under, s.get_length() * 0.72)

func duck(db: float, secs: float) -> void:
	_duck_to = db
	_duck_left = secs

## Alt som går i sløyfe blir helt stille, også musikken og maskinen.
func hush(secs: float) -> void:
	_hush = secs

## Godot 4.6 frigjør gamle lydstyrkedata ett til to bilder etter at de er byttet, selv om lydtråden leser dem.
## Det krasjer bare når bildene går mye fortere enn lyden (hurtigkjørte prøver, ingen bildesperre). Settings har derfor
## et tak på bildefrekvensen, og her sendes endringer bare hvert femtiende millisekund, målt i virkelig tid.
const PUSH_MS := 50
var _pushed := 0
const LEVEL := -1.5
var _ka := 0.0          # styrke 0-1 på det som spiller og det som tones ut
var _kb := 0.0
var _rate := 0.4
var _old := ""
var _pos := {}          # id -> hvor stykket slapp
var _duck := 0.0
var _duck_to := 0.0
var _duck_left := 0.0
var _hush := 0.0

func _process(d: float) -> void:
	_hush -= d
	_duck_left -= d
	for id in loops: loops[id].now = move_toward(loops[id].now, 0.0 if _hush > 0.0 and id != "heartbeat" else loops[id].target, d * 0.8)
	_ka = move_toward(_ka, 1.0, d * _rate)
	_kb = move_toward(_kb, 0.0, d * _rate)
	_duck = move_toward(_duck, -60.0 if _hush > 0.0 else (_duck_to if _duck_left > 0.0 else 0.0), d * (24.0 if _hush > 0.0 or _duck_left > 0.0 else 9.0))
	var ms := Time.get_ticks_msec()
	if ms - _pushed < PUSH_MS: return
	_pushed = ms
	for id in loops:
		var l: Dictionary = loops[id]
		var still: bool = l.now <= 0.001 and l.target <= 0.001
		if l.p.stream_paused != still: l.p.stream_paused = still
		if still: continue
		_vol(l.p, linear_to_db(maxf(l.now * TRIM.get(id, 1.0), 0.0001)))
		if absf(l.p.pitch_scale - l.pitch) > 0.004: l.p.pitch_scale = l.pitch
	_vol(music_a, _db(_ka))
	_vol(music_b, _db(_kb))
	if _kb <= 0.0 and music_b.playing: music_b.stop()
	if absf(_cut - _cut_to) > 20.0:
		_cut = lerpf(_cut, _cut_to, 0.25)
		_low.cutoff_hz = _cut
		AudioServer.set_bus_effect_enabled(AudioServer.get_bus_index("Ute"), 0, _cut < 16000.0)

func _db(k: float) -> float:
	return maxf(-60.0, LEVEL + _duck + linear_to_db(maxf(sin(k * PI * 0.5), 0.0001)))

func _vol(p: AudioStreamPlayer, db: float) -> void:
	if absf(p.volume_db - db) > 0.05: p.volume_db = db
