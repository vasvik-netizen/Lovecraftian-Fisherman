extends Node
## Lyd: korte effekter, sløyfer med mykt volum og musikk med overgang.

const LOOPS := ["reel_loop", "winch", "heartbeat", "engine", "sea_calm", "sea_rough", "wind", "night", "rain", "underwater", "tavern",
	"theme", "sail_day", "sail_night", "harbor", "island", "chase"]
const GAIN := {"foghorn": -5.0, "gull1": -14.0, "gull2": -14.0, "gull3": -14.0, "whisper1": -9.0, "whisper2": -9.0, "whisper3": -9.0,
	"whisper4": -9.0, "growl": -4.0, "ui_click": -14.0, "ui_open": -12.0, "ui_back": -13.0, "page": -8.0, "coin": -8.0, "creak1": -12.0,
	"creak2": -12.0, "creak3": -12.0, "bell": -8.0, "step_grass1": -9.0, "step_grass2": -9.0, "step_grass3": -9.0, "quest": -8.0,
	"quest_done": -7.0, "catch": -6.0, "catch_wrong": -5.0, "sting": -5.0,
	"thunder1": 0.0, "thunder2": 0.0, "thunder3": 0.0}

var cache := {}
var loops := {}     # id -> {p, target}
var music_id := ""
var music_a: AudioStreamPlayer
var music_b: AudioStreamPlayer

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	music_a = _player("Music")
	music_b = _player("Music")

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
		var p := _player("Amb")
		p.stream = stream(id)
		p.play(randf() * 2.0)
		loops[id] = {"p": p, "target": 0.0, "now": 0.0}
	loops[id].target = level
	pitch = maxf(0.05, pitch)
	if absf(loops[id].p.pitch_scale - pitch) > 0.004: loops[id].p.pitch_scale = pitch

func music(id: String) -> void:
	if id == music_id: return
	music_id = id
	var t := music_a
	music_a = music_b
	music_b = t
	music_a.stream = stream(id) if id != "" else null
	music_a.volume_db = -50
	if music_a.stream: music_a.play()

func _process(d: float) -> void:
	for id in loops:
		var l: Dictionary = loops[id]
		l.now = move_toward(l.now, l.target, d * 0.8)
		_vol(l.p, linear_to_db(maxf(l.now, 0.0001)))
		var still: bool = l.now <= 0.001 and l.target <= 0.001
		if l.p.stream_paused != still: l.p.stream_paused = still
	_vol(music_a, move_toward(music_a.volume_db, -4.0, d * 22.0))
	_vol(music_b, move_toward(music_b.volume_db, -60.0, d * 16.0))
	if music_b.volume_db <= -59.0 and music_b.playing: music_b.stop()

## Setter styrken bare når den endrer seg. Hver endring lager nye data i lydtråden,
## og Godot 4.6 kan krasje der hvis det skjer for mange sløyfer hvert eneste bilde.
func _vol(p: AudioStreamPlayer, db: float) -> void:
	if p.volume_db != db: p.volume_db = db
