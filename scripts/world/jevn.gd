class_name Jevn
extends Node
## Holder farten jevn. Blir bildene for trege, tegnes 3D-bildet med færre punkter og det fjerne forenkles. Menyer og tekst er alltid skarpe.

## Hvert trinn: [del av oppløsningen, del av avstanden til det fjerne]
const STEPS := [[1.0, 1.0], [0.9, 0.92], [0.8, 0.84], [0.72, 0.76], [0.64, 0.68], [0.56, 0.6]]
const MIN_LINES := 360.0      # aldri grovere enn dette
const WINDOW := 2.5
var step := 0
var _slow := 0
var _good := 0.0
var _patience := 15.0         # sekunder med god fart før vi prøver finere bilde
var _since_up := 99.0
var _n := 0
var _sum := 0.0
var _last := 0

func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	Settings.changed.connect(func():
		if not Settings.v.auto: reset())

func reset() -> void:
	step = 0
	_slow = 0
	_good = 0.0
	_patience = 15.0
	_since_up = 99.0
	_use()

static func target() -> float:
	var t := 60.0 if Engine.max_fps <= 0 else minf(60.0, Engine.max_fps)
	var hz := DisplayServer.screen_get_refresh_rate()
	return minf(t, hz) if hz > 20.0 else t

func _process(_d: float) -> void:
	# Klokka brukes i stedet for d, for d er jevnet ut og har et tak.
	var now := Time.get_ticks_usec()
	var dt := (now - _last) / 1e6
	_last = now
	if not Settings.v.auto or not Game.playing or get_tree().paused or dt > 0.4 or Settings.testing: return
	_n += 1
	_sum += dt
	if _sum < WINDOW: return
	feed(_n / _sum, _sum, target())
	_n = 0
	_sum = 0.0

## Ett måleresultat. Skilt ut så det kan prøves uten å tegne.
func feed(fps: float, secs: float, want: float) -> void:
	_since_up += secs
	if fps < want * 0.88:
		_good = 0.0
		_slow += 1
		if _slow < 2 or step >= STEPS.size() - 1: return
		_slow = 0
		if _since_up < 20.0: _patience = minf(_patience * 2.0, 240.0)    # det var for tidlig å prøve finere
		step += 2 if fps < want * 0.6 and step < STEPS.size() - 2 else 1
		_use()
		return
	_slow = 0
	_good += secs
	if step > 0 and fps > want * 0.96 and _good >= _patience:
		step -= 1
		_good = 0.0
		_since_up = 0.0
		_use()

func _use() -> void:
	Settings.scale_k = STEPS[step][0]
	Settings.far_k = STEPS[step][1]
	Settings.scale_3d()
