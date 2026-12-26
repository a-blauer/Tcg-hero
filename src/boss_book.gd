class_name BossBook
## 1.7.0: the thirty-six bosses, three to a zone: a chief in his village, a great beast in its lair, and the lord of the zone. Each carries
## plans of its own (Plans): beat it once and what it carried is yours to learn. "at": where it is: a village's key, a lair's name, or ""
## for the zone's own boss ground. rx, ry: half the width and height of the ring it fights in. cuts: the shares of its health at which it is
## roused. how: one line for the map and the book.
const ALL := {
	"meadow_1": {"name": "Chief Nettlegrin", "title": "The Snare-Maker of the Lookout", "at": "meadow_lookout", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "nature", "gives": ["essence:3"], "how": "He charges after his snares land. Get him to run over one."},
	"meadow_2": {"name": "Old Bristleback", "title": "The Boar No Fence Could Hold", "at": "Old Bristleback", "sp": "thistle_boar", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "nature", "gives": ["gear:2"], "how": "Stand in front of a boulder when it charges, then dodge aside."},
	"meadow_3": {"name": "The Slime King", "title": "Lord of Greenmeadow", "at": "", "cuts": [0.66, 0.33], "el": "nature", "gives": ["trophy:meadow"], "how": "Watch where he will land. When he splits, kill the small slimes before they merge."},
	"forest_1": {"name": "Warlord Briarback", "title": "Keeper of Thornkeep", "at": "forest_thornkeep", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "nature", "gives": ["essence:3"], "how": "Break the drums that rally his warband, or more enemies will keep coming."},
	"forest_2": {"name": "The Broodmother", "title": "Weaver of the Webwood", "at": "Silkmother", "sp": "boss_broodmother", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "nature", "gives": ["essence:3"], "how": "Break her eggs before they hatch. Her web slows you."},
	"forest_3": {"name": "The Hollow Stag", "title": "Lord of Thornwood", "at": "", "cuts": [0.66, 0.33], "el": "nature", "gives": ["trophy:forest"], "how": "Its ghosts run in lanes. Find the empty lane, then attack when it stops."},
	"autumn_1": {"name": "Miller Grist", "title": "He Grinds What He Reaps", "at": "autumn_mill", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "earth", "gives": ["essence:3"], "how": "Keep moving ahead of his millstone, and break his flour sacks before he lights them."},
	"autumn_2": {"name": "Black Wing", "title": "Mother of the Murder", "at": "Carrion Jack", "sp": "foe_murdercrow", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "shadow", "gives": ["essence:3"], "how": "She dives at her own shadow. Get her to dive into a scarecrow."},
	"autumn_3": {"name": "The Harvest Warden", "title": "Lord of Emberleaf", "at": "", "cuts": [0.66, 0.33], "el": "fire", "gives": ["trophy:autumn"], "how": "He vanishes in leaves and attacks from behind. Only one of the scarecrows is him."},
	"coast_1": {"name": "Commodore Bilgewater", "title": "Terror of the Tidelands", "at": "coast_fort", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "water", "gives": ["essence:4"], "how": "Stay away from his powder kegs until he is standing next to one."},
	"coast_2": {"name": "Kingclaw", "title": "The Crab That Ate the Pier", "at": "Kingclaw", "sp": "foe_snapper", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "water", "gives": ["gear:3"], "how": "His shell blocks attacks. Hit him from behind, or after his claw gets stuck."},
	"coast_3": {"name": "The Tide Mother", "title": "Lady of the Coast", "at": "", "cuts": [0.66, 0.33], "el": "water", "gives": ["trophy:coast"], "how": "When the sea draws back, hide behind a rock. Break her eggs."},
	"swamp_1": {"name": "Mother Murkwell", "title": "Head of the Coven", "at": "swamp_coven", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "nature", "gives": ["essence:4"], "how": "Tip over the cauldron she is brewing in before it boils."},
	"swamp_2": {"name": "The Great Gulper", "title": "It Swallowed the Ferry", "at": "Maw", "sp": "foe_gulper", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "nature", "gives": ["tools:1"], "how": "When it breathes in, make it swallow something other than you."},
	"swamp_3": {"name": "Old Snapjaw", "title": "Lord of the Mirelands", "at": "", "cuts": [0.66, 0.33], "el": "nature", "gives": ["trophy:swamp"], "how": "When it goes under, follow the bubbles. After it bites, attack its side."},
	"fungal_1": {"name": "Spore-Lord Mouldmaw", "title": "Farmer of the Quiet Dead", "at": "fungal_farm", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "nature", "gives": ["essence:4"], "how": "Cut down the mushrooms he plants before they burst."},
	"fungal_2": {"name": "Old Rotcap", "title": "The Hill That Woke Up", "at": "The Pale Hulk", "sp": "foe_sporehulk", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "earth", "gives": ["essence:4"], "how": "His fists get stuck when he slams both of them down. Attack then."},
	"fungal_3": {"name": "The Elder Morel", "title": "Lord of the Glowcaps", "at": "", "cuts": [0.66, 0.33], "el": "nature", "gives": ["trophy:fungal"], "how": "It cannot move. Stand on the glowing caps when the air turns poisonous."},
	"steppe_1": {"name": "Khan Gorgut the Red", "title": "Bearer of the Red Banner", "at": "steppe_warcamp", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "earth", "gives": ["essence:4"], "how": "He fights fair while his banner is standing. Knock it down at your own risk."},
	"steppe_2": {"name": "The Hyena Matriarch", "title": "She Laughs Last", "at": "Carrionwing", "sp": "foe_dusthyena", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "earth", "gives": ["gear:4"], "how": "Her pack circles you. When she laughs, turn to face her."},
	"steppe_3": {"name": "The Storm Sentinel", "title": "Lord of the Skysteppe", "at": "", "cuts": [0.66, 0.33], "el": "storm", "gives": ["trophy:steppe"], "how": "Lure the lightning to its own rods. A charged rod shocks it."},
	"desert_1": {"name": "Merchant-Chief Sabbak", "title": "Everything Has a Price", "at": "desert_market", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "earth", "gives": ["essence:4"], "how": "He hides in one of three urns. Hit the one that rattles."},
	"desert_2": {"name": "The Great Scarab", "title": "Roller of the Sun", "at": "Sandmaw", "sp": "foe_scarab", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "earth", "gives": ["tools:2"], "how": "Get its ball to roll into a pillar and bounce back."},
	"desert_3": {"name": "The Buried Colossus", "title": "Lord of the Sunscar", "at": "", "cuts": [0.66, 0.33], "el": "earth", "gives": ["trophy:desert"], "how": "Hide behind a pillar when the sandstorm comes. Its stomps raise new pillars."},
	"barrens_1": {"name": "Digboss Skullhewer", "title": "The Gravedigger", "at": "barrens_dig", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "earth", "gives": ["essence:4"], "how": "Lead his diggers into the graves to fill them."},
	"barrens_2": {"name": "Gravejaw", "title": "The Hound Under the Hill", "at": "Longrib", "sp": "foe_bonehound", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "shadow", "gives": ["essence:4"], "how": "It buries bones and comes back for them. Break the bones first."},
	"barrens_3": {"name": "The Ossuary Walker", "title": "Lord of the Boneyards", "at": "", "cuts": [0.66, 0.33], "el": "shadow", "gives": ["trophy:barrens"], "how": "Break its legs one at a time. Every cage has one way out."},
	"volcanic_1": {"name": "Forge-Master Hammerhand", "title": "The Anvil of the Ashlands", "at": "volcanic_forge", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "fire", "gives": ["gear:5"], "how": "His hammer heats up with every hit. When it glows white, dodge it."},
	"volcanic_2": {"name": "The Slag Golem", "title": "Built from What the Forges Threw Away", "at": "Slagheart", "sp": "foe_slaggolem", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "fire", "gives": ["essence:5"], "how": "Lead it through the quench water to crack its crust."},
	"volcanic_3": {"name": "The Cinder Tyrant", "title": "Lord of the Ashlands", "at": "", "cuts": [0.66, 0.33], "el": "fire", "gives": ["trophy:volcanic"], "how": "Hide behind the black rocks when it breathes fire. No strip burns twice in a row."},
	"crystal_1": {"name": "Foreman Shardgrinder", "title": "Boss of the Deep Claim", "at": "crystal_mine", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "crystal", "gives": ["tools:3"], "how": "Watch for his mine carts, and stand between them."},
	"crystal_2": {"name": "The Great Prism Eye", "title": "It Has Been Watching", "at": "Prismcoil", "sp": "foe_prismeye", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "crystal", "gives": ["essence:5"], "how": "Its beam bounces off its own mirrors. Break the mirrors behind you."},
	"crystal_3": {"name": "The Prism Sovereign", "title": "Lady of the Highlands", "at": "", "cuts": [0.66, 0.33], "el": "crystal", "gives": ["trophy:crystal"], "how": "Her crystals shield her. Move with her beams and break the crystals in order."},
	"tundra_1": {"name": "Chieftain Grimfrost", "title": "The Last Warm Hearth", "at": "tundra_camp", "rx": 150.0, "ry": 104.0, "cuts": [0.5], "el": "frost", "gives": ["essence:5"], "how": "Stay near a fire when the cold comes. He will try to put the fires out."},
	"tundra_2": {"name": "Old Whitemane", "title": "The Avalanche", "at": "Old Frostmane", "sp": "foe_yeti", "rx": 190.0, "ry": 130.0, "cuts": [0.5], "el": "frost", "gives": ["essence:5"], "how": "When the avalanche comes, hide behind the snowballs he throws."},
	"tundra_3": {"name": "The Glacier Heart", "title": "Lord of the White North", "at": "", "cuts": [0.66, 0.33], "el": "frost", "gives": ["trophy:tundra", "gear:6"], "how": "Ice spires shield it. In the whiteout, run toward it, not away."}}

const HEALTH := [0.75, 1.0, 1.4]      # against DB.BOSS_HP: a chief, a great beast, the lord of a zone
const BLOWS := [0.8, 0.9, 1.0]       # and against DB.BOSS_ATK
## 1.8.0: and some want a little more or less than their rank says: [health, blows]. Set from what a test player makes of each (--peek --only=boss171):
## a chief should last it about a minute and a half, a beast two minutes, a lord two and a half, and none should land more than some twenty blows.
const TUNE := {"meadow_3": [1.0, 0.75], "forest_1": [0.65, 0.9], "forest_2": [0.8, 1.0], "forest_3": [0.75, 0.85], "autumn_1": [1.15, 1.0], "autumn_2": [1.0, 0.7], "coast_1": [1.3, 1.1], "swamp_1": [0.55, 0.85], "steppe_1": [1.25, 1.1], "steppe_2": [1.0, 0.72], "steppe_3": [1.15, 1.1],
	"desert_1": [0.75, 0.9], "desert_3": [1.0, 0.8], "barrens_1": [1.2, 0.8], "barrens_3": [0.75, 1.0], "volcanic_1": [1.25, 1.1], "volcanic_2": [0.75, 0.75], "volcanic_3": [1.15, 1.1], "crystal_1": [1.2, 1.0], "crystal_2": [0.65, 1.0], "crystal_3": [0.75, 0.9], "tundra_2": [1.0, 0.8], "tundra_3": [1.0, 1.2]}
static func tuned(id: String) -> Array: return TUNE.get(id, [1.0, 1.0])
static var _tags := {}
static func page(id: String) -> Dictionary:
	var d: Dictionary = (ALL[id] as Dictionary).duplicate(); d["id"] = id; d["zone"] = id.get_slice("_", 0); d["rank"] = int(id.get_slice("_", 1)); return d
static func tune(tag: String) -> String:
	## 1.8.0: what is played while a boss is up: a village's chief, a great beast, a zone's lord, or the lord of a whole region.
	if tag.begins_with("chief_"): return "boss_chief"
	if tag.begins_with("isle_"): return "boss_lord" if DB.ZONE_ORDER.find(tag.substr(5)) % 3 == 2 else "boss"
	return "boss_beast" if tag != "vault" else "boss_lord"
static func tag_of(id: String) -> String:
	## What its record is kept under (G.state.poi, and the inst's tag).
	match int(id.get_slice("_", 1)):
		1: return "chief_" + String(ALL[id].at)
		2: return "beast_" + id.get_slice("_", 0)
	return "isle_" + id.get_slice("_", 0)
static func by_tag(tag: String) -> String:
	if _tags.is_empty():
		for id in ALL: _tags[tag_of(id)] = id
	return String(_tags.get(tag, ""))
static func lair(b: String, nm: String) -> String:
	## The great beast that lives in a named lair, or "".
	var id := b + "_2"; return id if ALL.has(id) and String(ALL[id].at) == nm else ""
static func of_zone(b: String) -> Array: return [b + "_1", b + "_2", b + "_3"]
static var _boxes := {}
static func species(id: String) -> String:
	var pg := page(id); return String(DB.ISLE_BOSS[pg.zone]) if int(pg.rank) == 3 else String(pg.get("sp", G.zone_foe(String(pg.zone), "f2")))
static func level(id: String) -> int: return G.rec_level(G.level_of(id.get_slice("_", 0)) + (2 if id.ends_with("_3") else 1))
static func sheet(id: String) -> String:
	## The sheet it is drawn from: one row of square frames, the first of them at rest.
	var own: String = {"1": "chiefs/" + String(ALL[id].at), "2": "beasts/" + id.get_slice("_", 0)}.get(id.get_slice("_", 1), "")
	return own if own != "" and ResourceLoader.exists("res://assets/creatures/%s.png" % own) else species(id)
static func picture(id: String) -> AtlasTexture:
	## It at rest, cut close: for the map, the board and the list of bosses.
	var sh := sheet(id); var z := int(DB.species[species(id)].size) if sh == species(id) else DB.t("creatures/" + sh).get_height()
	if not _boxes.has(id): _boxes[id] = DB.t("creatures/" + sh).get_image().get_region(Rect2i(0, 0, z, z)).get_used_rect()
	return DB.atlas("creatures/" + sh, Rect2(_boxes[id]))
## Where each one's face is in its picture, for the small frames (1.18.0: they used to show the middle of it: a back, a shell, a claw).
const FACE := {"meadow_1": [32, 20], "meadow_2": [100, 60], "meadow_3": [78, 30], "forest_1": [36, 20], "forest_2": [88, 54], "forest_3": [84, 42], "autumn_1": [28, 20], "autumn_2": [108, 24], "autumn_3": [36, 32],
	"coast_1": [56, 20], "coast_2": [62, 66], "coast_3": [78, 56], "swamp_1": [26, 28], "swamp_2": [72, 50], "swamp_3": [96, 52], "fungal_1": [32, 26], "fungal_2": [64, 54], "fungal_3": [44, 66],
	"steppe_1": [42, 22], "steppe_2": [106, 28], "steppe_3": [66, 40], "desert_1": [46, 28], "desert_2": [90, 46], "desert_3": [74, 28], "barrens_1": [30, 20], "barrens_2": [106, 30], "barrens_3": [96, 24],
	"volcanic_1": [44, 28], "volcanic_2": [54, 26], "volcanic_3": [108, 22], "crystal_1": [28, 18], "crystal_2": [58, 50], "crystal_3": [48, 32], "tundra_1": [44, 26], "tundra_2": [66, 30], "tundra_3": [90, 48]}
static func framed(id: String, sz: Vector2, k := 1.0) -> Control:
	## Its portrait: stood on its zone's color in a dark frame. k: how large it is drawn (0.5 for the small ones). One too large for a small frame shows its face (FACE).
	var fr := ColorRect.new(); fr.color = Color("30130a"); fr.custom_minimum_size = sz; fr.size = sz; fr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var sky := ColorRect.new(); sky.color = (DB.ZONE_COL[id.get_slice("_", 0)] as Color).lerp(Color("f3e8cc"), 0.55); fr.add_child(sky); sky.position = Vector2(1, 1); sky.size = sz - Vector2(2, 2); sky.clip_contents = true; sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var gr := ColorRect.new(); gr.color = sky.color.darkened(0.16); sky.add_child(gr); gr.position = Vector2(0, roundf(sky.size.y * 0.8)); gr.size = sky.size; gr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var tr := TextureRect.new(); tr.name = "face"; tr.texture = picture(id); tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; sky.add_child(tr)
	var d: Vector2 = tr.texture.get_size() * k
	if k == 1.0 and (d.y > sky.size.y - 6.0 or d.x > sky.size.x - 6.0):   # 1.10.1: all of it, feet and horns, drawn a little smaller rather than cut off
		d = (d * minf((sky.size.y - 6.0) / d.y, (sky.size.x - 6.0) / d.x)).floor(); tr.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	tr.size = d; tr.position = Vector2(roundf((sky.size.x - d.x) / 2.0), 3.0 if d.y > sky.size.y - 5.0 else roundf(sky.size.y - 4.0 - d.y))
	if k < 1.0 and FACE.has(id) and (d.x > sky.size.x or d.y > sky.size.y):
		var p := (sky.size * 0.5 - Vector2(FACE[id][0], FACE[id][1]) * k).round()
		tr.position = Vector2(clampf(p.x, sky.size.x - d.x - 2.0, 2.0) if d.x > sky.size.x else tr.position.x, clampf(p.y, sky.size.y - d.y, 2.0) if d.y > sky.size.y else tr.position.y)
	return fr
