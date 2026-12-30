extends Node
## Regner ut terrenget på forhånd, så spillet starter raskt på Raspberry Pi.
func _ready() -> void:
	Game.S = Game.fresh()
	Terrain.prepare()
	Terrain.bake_all("res://assets/baked/terreng.bin")
	print("terreng ferdig: ", FileAccess.get_file_as_bytes("res://assets/baked/terreng.bin").size() / 1024, " kB")
	get_tree().quit()
