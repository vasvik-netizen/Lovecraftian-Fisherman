class_name Portrait
extends Control
## Det malte portrettet i samtalene. Bildene ligger i assets/portretter og lages av tools/folk.

const H := 1060.0
static var _eyes := {}
var id := ""
var pic := TextureRect.new()
var mt := ShaderMaterial.new()
var t := 0.0
var bright := 1.0
var wrong := 0.0
var _wait := 2.5

static func path(npc: Dictionary) -> String:
	return "res://assets/portretter/%s.webp" % npc.get("portrait", npc.get("id", ""))

static func has(npc: Dictionary) -> bool:
	return npc.has("id") and ResourceLoader.exists(path(npc))

func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	mt.shader = load("res://shaders/portrett.gdshader")
	pic.material = mt
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	add_child(pic)

func _ready() -> void:
	mt.set_shader_parameter("noise", Models.noise)

## Tomt oppslag er fortelleren: den forrige blir stående i skyggen.
func show_who(who: Dictionary) -> void:
	bright = 1.0 if not who.is_empty() else 0.42
	var face: String = who.get("portrait", who.get("id", ""))      # samme ansikt kan høre til to innslag
	if who.is_empty() or face == id: return
	id = face
	pic.visible = has(who)
	if not pic.visible: return
	pic.texture = load(path(who))
	var s := pic.texture.get_size()
	pic.size = Vector2(H * s.x / s.y, H)
	pic.position = Vector2(clampf(470.0 - pic.size.x * 0.5, 0.0, 200.0), 1080.0 - H)
	if _eyes.is_empty(): _eyes = Data.read_json("res://assets/portretter/oyne.json", {"-": []})
	var e := PackedVector2Array()
	for q in _eyes.get(id, []): e.append(Vector2(q[0], q[1]))
	mt.set_shader_parameter("eye_n", mini(e.size(), 4))
	e.resize(4)
	mt.set_shader_parameter("eyes", e)
	mt.set_shader_parameter("aspect", s.x / s.y)
	pic.modulate.a = 0.0
	var tw := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	tw.tween_property(pic, "modulate:a", 1.0, 0.35)
	tw.tween_property(pic, "position:x", pic.position.x, 0.5).from(pic.position.x - 60.0)

func _process(d: float) -> void:
	t += d
	# Med lav forstand mister ansiktet øynene, et øyeblikk om gangen.
	var mad := clampf(1.0 - Game.S.get("sanity", 100.0) / 45.0, 0.0, 1.0)
	_wait -= d
	if mad > 0.0 and _wait < 0.0:
		wrong = 0.25 + 0.7 * mad
		_wait = randf_range(3.0, 9.0) * (1.4 - mad)
	wrong = maxf(wrong - d, 0.0)
	mt.set_shader_parameter("wrong", clampf(wrong * 5.0, 0.0, 1.0))
	mt.set_shader_parameter("t", t)
	var c: float = mt.get_shader_parameter("bright") if mt.get_shader_parameter("bright") != null else 1.0
	mt.set_shader_parameter("bright", move_toward(c, bright, d * 3.0))
	mt.set_shader_parameter("night", 1.0 if Game.is_night() else 0.0)
