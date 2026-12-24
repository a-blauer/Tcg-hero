class_name Trophy
extends RefCounted
## 1.16.0: what the lord of each zone leaves behind the first time it is beaten. The Grand Card Hall needs one for every stage, that of the stage's own zone;
## once the stage is built it stands on a plinth inside. Which ones the shop has is among its plans: "trophy:<zone>" (Plans). Art: art_src/art260_trophies.py.
const NAMES := {"meadow": "Slime King's Crown", "forest": "Hollow Stag's Antlers", "autumn": "Harvest Warden's Lantern", "coast": "Tide Mother's Shell", "swamp": "Old Snapjaw's Beak", "fungal": "Elder Morel's Cap",
	"steppe": "Storm Sentinel's Helm", "desert": "Buried Colossus's Fist", "barrens": "Ossuary Walker's Skull", "volcanic": "Cinder Tyrant's Horn", "crystal": "Prism Sovereign's Scepter", "tundra": "Glacier's Frozen Heart"}
const AT := [2.1, 4.0, 5.9, 7.8, 9.7, 11.6, 22.1, 24.0, 25.9, 27.8, 29.7, 31.6]      # where each plinth stands along the front of the room, in tiles from its left wall
static func name_of(z: String) -> String: return String(NAMES.get(z, ""))
static func mine(z: String) -> bool: return (G.state.get("unlocks", []) as Array).has("trophy:" + z)
static func lord(z: String) -> String: return String(BossBook.ALL[z + "_3"].name).replace("The ", "the ")
static func stage(z: String) -> Dictionary:
	for s in GrandHall.STAGES: if String(s.zone) == z: return s
	return GrandHall.STAGES[0]
static func icon(z: String, n := 24) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = DB.t("ui/trophy%d" % n); a.region = Rect2(DB.ZONE_ORDER.find(z) * n, 0, n, n); return a
static func where(z: String) -> String: return "Beat %s in %s." % [lord(z), String(DB.BIOME[z].name)]

static func show_in(w, r: Rect2i, nodes: Array) -> Array:
	## Inside the Hall: one plinth for each stage that stands. Returns a prompt for each: up close you see it large.
	var out := []; var row := r.end.y - 1
	for i in GrandHall.stage():
		var z := String(GrandHall.STAGES[i].zone); var at := Vector2((r.position.x + float(AT[i])) * 16.0, (row + 1) * 16.0 - 2.0); var s := Sprite2D.new(); s.texture = DB.t("world/trophy_plinth"); s.centered = false; s.offset = Vector2(-11, -18); s.position = at
		var tr := Sprite2D.new(); tr.texture = icon(z, 24); tr.centered = false; tr.position = Vector2(-12, -37); s.add_child(tr); w.ents.add_child(s); nodes.append(s)
		for x in [int(floor(at.x / 16.0 - 0.4)), int(floor(at.x / 16.0 + 0.4))]: w.solid[row * World.N + x] |= 4
		out.append({"pos": at + Vector2(0, -14), "r": 20.0, "text": name_of(z), "cb": func(): w.hud.treasure.show_find({"tex": icon(z, 48), "name": name_of(z), "sub": "From %s, in %s." % [lord(z), String(DB.BIOME[z].name)], "col": Color("ffd24a"), "tier": 3}), "poi": "house"})
	return out
