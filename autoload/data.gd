extends Node
## Leser alt innhold fra res://data. Ingen spillregler her.

var game := {}
var lists := {}   # navn -> Array
var ids := {}     # navn -> {id: Dictionary}
var places := {}  # særpreg per havn, øy og funnsted (bare utseende)

const LISTS := ["islands", "harbors", "npcs", "pois", "fish", "items", "upgrades", "notes", "quests", "endings", "decor", "powers"]

func _ready() -> void:
	game = read_json("res://data/game.json", {})
	# sjo.json har redskap, oppgraderinger og funn som hører til arbeidet på sjøen, samlet i én fil.
	# krefter.json har merkesteinene, kreftene og det som står om det som går der ute.
	var more := [read_json("res://data/sjo.json", {}), read_json("res://data/krefter.json", {})]
	for n in LISTS:
		var arr: Array = read_json("res://data/%s.json" % n, [])
		for x in more: arr.append_array(x.get(n, []))
		lists[n] = arr
		var m := {}
		for o in arr:
			if o.has("id"):
				m[o.id] = o
		ids[n] = m
	places = read_json("res://data/places.json", {})
	# Utseendet til funnstedene legges oppå innholdet, så pois.json slipper å vite om modeller.
	for id in places.get("pois", {}):
		if ids.pois.has(id): ids.pois[id].merge(places.pois[id])

func read_json(path: String, fallback: Variant) -> Variant:
	if not FileAccess.file_exists(path):
		return fallback
	var r: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if r == null:
		push_error("Ugyldig JSON: " + path)
		return fallback
	return r

func list(n: String) -> Array:
	return lists.get(n, [])

func one(n: String, id: String) -> Dictionary:
	return ids[n].get(id, {})

func dialogue(id: String) -> Dictionary:
	return read_json("res://data/dialogues/%s.json" % id, {})

func thing_name(id: String) -> String:
	if ids.fish.has(id): return ids.fish[id].name
	if ids.items.has(id): return ids.items[id].name
	return id

## Fisk eller gjenstand, for alt som kan ligge i lasterommet.
func thing(id: String) -> Dictionary:
	return ids.fish[id] if ids.fish.has(id) else ids.items.get(id, {})

func upgrade(slot: String, tier: int) -> Dictionary:
	for u in lists.upgrades:
		if u.slot == slot and int(u.tier) == tier:
			return u
	return {}
