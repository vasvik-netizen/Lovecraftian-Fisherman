class_name Brush
extends CanvasLayer
## Penselfilteret over 3D-bildet. Av på kvalitet Lav, så Raspberry Pi slipper det.

var rect := ColorRect.new()

func _ready() -> void:
	layer = 1
	rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/pensel.gdshader")
	rect.material = m
	add_child(rect)
	Settings.changed.connect(_quality)
	_quality()

func _quality() -> void:
	visible = Settings.q() > 0
	(rect.material as ShaderMaterial).set_shader_parameter("radius", 2 if Settings.q() == 2 else 1)
