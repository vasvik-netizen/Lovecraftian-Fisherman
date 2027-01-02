extends Node
## Leser alt innhold fra res://data. Ingen spillregler her.

var game := {}
var lists := {}   # navn -> Array
var ids := {}     # navn -> {id: Dictionary}
var handel := {}  # priser og tavler per havn, se scripts/world/handel.gd
var etter := {}   # livet etter slutten: {epiloger, npcs, quests, replikker, samtaler}
var agn := {}     # agn, og hva hver art liker: {baits, fish}
var places := {}  # særpreg per havn, øy og funnsted (bare utseende)

const LISTS := ["islands", "harbors", "npcs", "pois", "fish", "items", "upgrades", "notes", "quests", "endings", "decor", "powers", "dishes", "looks"]

func _ready() -> void:
	game = read_json("res://data/game.json", {})
	# sjo.json har redskap, oppgraderinger og funn som hører til arbeidet på sjøen, samlet i én fil.
	# krefter.json har merkesteinene, kreftene og det som står om det som går der ute.
	# mat.json: råvarer, retter og oppskrifter. pynt.json: maling og pynt til båten.
	agn = read_json("res://data/agn.json", {})
	handel = read_json("res://data/handel.json", {})
	etter = read_json("res://data/etter.json", {})
	var more := [read_json("res://data/sjo.json", {}), read_json("res://data/krefter.json", {}), read_json("res://data/mat.json", {}), read_json("res://data/pynt.json", {}), agn, handel, etter]
	for n in LISTS:
		var arr: Array = read_json("res://data/%s.json" % n, [])
		for x in more:
			if x.get(n) is Array: arr.append_array(x[n])
		lists[n] = arr
		var m := {}
		for o in arr:
			if o.has("id"):
				m[o.id] = o
		ids[n] = m
	# Ferdige retter ligger i kista som ting en kan spise.
	for d in lists.dishes:
		var it := {"id": d.id, "name": d.name, "kind": "consumable", "price": 0, "size": [1, 1], "use": [{"meal": d.id}], "desc": "%s %s i %d timer." % [d.desc, d.effect, int(d.hours)]}
		lists.items.append(it)
		ids.items[d.id] = it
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
	var d: Dictionary = read_json("res://data/dialogues/%s.json" % id, {"start": [], "nodes": {}})
	# Det folk sier etter slutten, går foran det de sa før.
	var e: Dictionary = etter.get("samtaler", {}).get(id, {})
	if not e.is_empty():
		d.start = e.start + d.start
		d.nodes.merge(e.nodes)
	return d if not d.start.is_empty() else {}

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

## Hva fisken liker og hvordan den kjemper. Forvrengte fisker har smaken til den de ligner, men drar i takt.
func taste(f: Dictionary) -> Dictionary:
	var odd: bool = f.get("aberration_of") != null
	var t: Dictionary = agn.get("fish", {}).get(f.aberration_of if odd else f.id, {"agn": ["blink"], "dyp": "midt", "vaer": [], "kamp": "jevn"})
	if odd:
		t = t.duplicate()
		t.kamp = "takt"
	return t

func bait(id: String) -> Dictionary:
	for b in agn.baits:
		if b.id == id: return b
	return agn.baits[0]
