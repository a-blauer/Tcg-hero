class_name LurkPatch
extends RefCounted
## 1.1.0: a patch of tall grass an ambush lies in. It is the warning: taller and thicker than the grass round it, and it shakes just before they spring.
## The tufts are separate sprites among everything else that stands on the ground, so you walk behind some and in front of others.
const GRASS := {"meadow": "grass", "forest": "grass", "autumn": "grass_russet", "coast": "seagrass", "swamp": "reeds", "fungal": "reeds_rush", "steppe": "drygrass",
	"desert": "drygrass", "barrens": "drygrass", "volcanic": "drygrass", "crystal": "frostgrass", "tundra": "frostgrass"}
var tufts: Array = []
var at := Vector2.ZERO
var world
var of: Array = []               # 1.9.0: what it was made of, so the other players' games can stand the same one up

static func make(w, pos: Vector2, biome: String) -> LurkPatch:
	var lp := LurkPatch.new(); lp.world = w; lp.at = pos; lp.of = ["grass", biome]
	var id: String = GRASS.get(biome, "grass"); var m: Dictionary = DB.props[id]; var r := RandomNumberGenerator.new(); r.seed = hash(pos)
	for i in 16:
		var a := r.randf() * TAU; var k := sqrt(r.randf()); var big := i < 10
		var p := pos + Vector2(cos(a) * 34.0 * k, sin(a) * 17.0 * k).round()
		var s := Sprite2D.new(); s.texture = DB.prop_tex(id); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2)
		s.scale = Vector2(2, 2) if big else Vector2.ONE; s.position = p; s.flip_h = r.randf() < 0.5; s.material = w.sway_mat
		w.ents.add_child(s); lp.tufts.append(s)
	return lp

static func rubble(w, pos: Vector2, ids: Array) -> LurkPatch:
	## Below ground there is no grass: an ambush waits behind a heap of what the place is strewn with. Nothing in it stops you.
	var lp := LurkPatch.new(); lp.world = w; lp.at = pos; lp.of = ["rubble", ids]; var r := RandomNumberGenerator.new(); r.seed = hash(pos)
	ids = ids.filter(func(id): return DB.props.has(id))
	for i in 9:
		if ids.is_empty(): break
		var id: String = ids[i % ids.size()]; var m: Dictionary = DB.props[id]; var a := r.randf() * TAU; var k := sqrt(r.randf())
		var s := Sprite2D.new(); s.texture = DB.prop_tex(id); s.centered = false; s.offset = Vector2(-int(m.w) / 2, -int(m.h) + 2)
		s.position = pos + Vector2(cos(a) * 30.0 * k, sin(a) * 13.0 * k + 6.0).round(); s.flip_h = r.randf() < 0.5
		w.ents.add_child(s); lp.tufts.append(s)
	return lp

static func again(w, pos: Vector2, what: Array) -> LurkPatch:
	## 1.9.0: the same patch, in another player's game.
	return make(w, pos, String(what[1])) if String(what[0]) == "grass" else rubble(w, pos, what[1])

func shake(secs: float) -> void:
	Net.show("grass", at, [secs])
	for s in tufts:
		if not is_instance_valid(s): continue
		var x0: float = s.position.x; var tw: Tween = s.create_tween()
		for i in int(secs / 0.08): tw.tween_property(s, "position:x", x0 + (1.0 if i % 2 == 0 else -1.0) * (2.0 if s.scale.x > 1.0 else 1.0), 0.04); tw.tween_property(s, "position:x", x0, 0.04)

func free_all() -> void:
	for s in tufts:
		if is_instance_valid(s): s.queue_free()
	tufts.clear()
