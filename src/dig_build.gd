class_name DigBuild
extends Node2D
## Building under the shop: lights, floors and garden beds. What is put down is kept in G.state.dig: `put` {tile: "torch"}, `floor` {tile: kind}, `beds` {tile: {k: what grows, t: the day it was planted}}.
## A garden bed stands on a laid floor, and grows only where there is light. It gives its crop once a day, for good: this is where a shop's paper and ink come
## from when the wild plants round it have all been picked.

## What the bar holds, a page at a time (TABS). prop: its picture among the world's pieces; lit: how far it lights, in tiles; solid: nobody walks through it; danger: only offered where the layer has it, or once you have the travel tool that goes with it.
const TABS := [["light", "Lights"], ["floor", "Floors"], ["garden", "Garden"], ["work", "Tunnels"], ["mach", "Machines"], ["decor", "Decor"]]
const KINDS := [
	{"id": "torch", "tab": "light", "name": "Torch", "cost": {"wood": 1}, "say": "Light to see and grow by.", "prop": "torch", "lit": 6.5},
	{"id": "lamp", "tab": "light", "name": "Lamp Post", "cost": {"wood": 2, "ingot": 1}, "say": "Lights up twice as far as a torch.", "prop": "lantern_post", "lit": 12.0, "solid": true},
	{"id": "campfire", "tab": "light", "name": "Campfire", "cost": {"wood": 3, "stone": 2}, "say": "Light and warmth. It dries you out and thaws you.", "prop": "campfire", "lit": 7.0, "solid": true},
	{"id": "brazier", "tab": "light", "name": "Brazier", "cost": {"stone": 3, "coal": 1}, "say": "A fire in an iron bowl.", "prop": "brazier", "lit": 8.0, "solid": true},
	{"id": "shroom", "tab": "light", "name": "Glowcap Lamp", "cost": {"mushroom": 2, "wood": 1}, "say": "Lights up without a flame, so gas can't catch fire.", "prop": "shroom_lamp", "lit": 9.0, "solid": true},
	{"id": "crystal", "tab": "light", "name": "Crystal Lamp", "cost": {"crystal": 3, "ingot": 1}, "say": "The brightest light there is. It has no flame.", "prop": "yd_crystal_lamp", "lit": 16.0, "solid": true},
	{"id": "plank", "tab": "floor", "name": "Wood Floor", "cost": {"wood": 1}, "say": "Garden beds need a floor under them."},
	{"id": "slab", "tab": "floor", "name": "Stone Floor", "cost": {"stone": 1}, "say": "Garden beds need a floor under them."},
	{"id": "dark", "tab": "floor", "name": "Dark Boards", "cost": {"wood": 1, "coal": 1}, "say": "Wood smoked dark."},
	{"id": "cobble", "tab": "floor", "name": "Cobbles", "cost": {"stone": 1}, "say": "Like the streets upstairs."},
	{"id": "brick", "tab": "floor", "name": "Brick Floor", "cost": {"stone": 1, "coal": 1}, "say": "Red bricks, laid flat."},
	{"id": "tile", "tab": "floor", "name": "Checkered Tiles", "cost": {"stone": 2}, "say": "Light and dark, by turns."},
	{"id": "marble", "tab": "floor", "name": "Marble Floor", "cost": {"stone": 3}, "say": "For a very fine basement."},
	{"id": "grass", "tab": "floor", "name": "Grass", "cost": {"fiber": 2}, "say": "A lawn under the ground."},
	{"id": "red", "tab": "floor", "name": "Red Carpet", "cost": {"cloth": 1}, "say": "Soft underfoot."},
	{"id": "blue", "tab": "floor", "name": "Blue Carpet", "cost": {"cloth": 1}, "say": "Soft underfoot."},
	{"id": "green", "tab": "floor", "name": "Green Carpet", "cost": {"cloth": 1}, "say": "Soft underfoot."},
	{"id": "bed", "tab": "garden", "name": "Garden Bed", "cost": {"wood": 3, "stone": 1}, "say": "Put it on a floor, near a light. Then plant seeds in it."},
	{"id": "seed_fiber", "tab": "garden", "name": "Flax seeds", "cost": {"seed_fiber": 1}, "say": "Grows fiber for paper, every day."},
	{"id": "seed_woad", "tab": "garden", "name": "Woad seeds", "cost": {"seed_woad": 1}, "say": "Grows woad for cyan ink, every day."},
	{"id": "seed_berries", "tab": "garden", "name": "Berry seeds", "cost": {"seed_berries": 1}, "say": "Grows berries for magenta ink, every day."},
	{"id": "seed_marigold", "tab": "garden", "name": "Marigold seeds", "cost": {"seed_marigold": 1}, "say": "Grows marigolds for yellow ink, every day."},
	{"id": "seed_wood", "tab": "garden", "name": "Acorns", "cost": {"seed_wood": 1}, "say": "Grows wood, every other day."},
	{"id": "seed_wheat", "tab": "garden", "name": "Wheat seeds", "cost": {"seed_wheat": 1}, "say": "Grows wheat to cook with, every day."},
	{"id": "seed_madder", "tab": "garden", "name": "Madder seeds", "cost": {"seed_madder": 1}, "say": "Grows madder for better magenta ink, every day."},
	{"id": "seed_saffron", "tab": "garden", "name": "Saffron bulbs", "cost": {"seed_saffron": 1}, "say": "Grows saffron for the best yellow ink, every day."},
	{"id": "seed_silkweed", "tab": "garden", "name": "Silkweed seeds", "cost": {"seed_silkweed": 1}, "say": "Grows silkweed for silk, every day."},
	{"id": "seed_pumpkin", "tab": "garden", "name": "Pumpkin seeds", "cost": {"seed_pumpkin": 1}, "say": "Grows pumpkins to cook with, every day."},
	{"id": "seed_glowcap", "tab": "garden", "name": "Glowcap spores", "cost": {"seed_glowcap": 1}, "say": "Grows glowcaps to cook with, every day."},
	{"id": "seed_barley", "tab": "garden", "name": "Barley seeds", "cost": {"seed_barley": 1}, "say": "Grows barley to cook with, every day."},
	{"id": "seed_coconut", "tab": "garden", "name": "Coconut sprouts", "cost": {"seed_coconut": 1}, "say": "Grows coconuts to cook with, every day."},
	{"id": "seed_lotus", "tab": "garden", "name": "Lotus seeds", "cost": {"seed_lotus": 1}, "say": "Grows lotus roots to cook with, every day."},
	{"id": "seed_pear", "tab": "garden", "name": "Cactus cuttings", "cost": {"seed_pear": 1}, "say": "Grows prickly pears to cook with, every day."},
	{"id": "seed_chili", "tab": "garden", "name": "Chili seeds", "cost": {"seed_chili": 1}, "say": "Grows chilis to cook with, every day."},
	{"id": "seed_yam", "tab": "garden", "name": "Ash yam sprouts", "cost": {"seed_yam": 1}, "say": "Grows ash yams to cook with, every day."},
	{"id": "seed_starfruit", "tab": "garden", "name": "Starfruit seeds", "cost": {"seed_starfruit": 1}, "say": "Grows starfruit to cook with, every day."},
	{"id": "seed_frostberry", "tab": "garden", "name": "Frostberry cuttings", "cost": {"seed_frostberry": 1}, "say": "Grows frostberries to cook with, every day."},
	{"id": "beam", "tab": "work", "name": "Support Beam", "cost": {"wood": 3}, "say": "Holds up the roof, and holds back loose sand, all around it.", "prop": "dg_beam"},
	{"id": "keg", "tab": "work", "name": "Blast Keg", "cost": {"coal": 3, "wood": 1}, "say": "Click to set it down. Then run! It blows up any rock but brick and bedrock.", "prop": "dg_keg"},
	{"id": "earth", "tab": "work", "name": "Earth Wall", "cost": {"stone": 1}, "say": "Fills in an open tile. Keeps water, sand and creatures out."},
	{"id": "rail", "tab": "work", "name": "Rails", "cost": {"wood": 1}, "say": "Lay them in a line. They join up by themselves."},
	{"id": "cart", "tab": "work", "name": "Mine Cart", "cost": {"ingot": 6, "wood": 4}, "say": "Put it on rails and ride it. Much faster than walking."},
	{"id": "deck", "tab": "work", "name": "Bridge", "cost": {"wood": 2}, "say": "Boards over water or mud.", "danger": "water", "tool": "coast"},
	{"id": "rope", "tab": "work", "name": "Rope Walk", "cost": {"fiber": 2, "wood": 1}, "say": "A narrow way over a chasm.", "danger": "quake", "tool": "steppe"},
	{"id": "cool", "tab": "work", "name": "Cooling Charge", "cost": {"stone": 2, "salt": 1}, "say": "Turns lava to rock you can walk on.", "danger": "lava", "tool": "volcanic"},
	{"id": "rod", "tab": "work", "name": "Lightning Rod", "cost": {"ingot": 2}, "say": "Draws off all the lightning around it.", "prop": "dg_rod", "solid": true, "danger": "lightning", "tool": "crystal"},
	{"id": "hatch", "tab": "mach", "name": "Stock Hatch", "cost": {"wood": 10, "ingot": 3}, "say": "Sends what you carry up to your shop from here.", "prop": "dg_hatch", "solid": true},
	{"id": "digger", "tab": "mach", "name": "Digging Machine", "plan": "dig:digger", "cost": {"ingot": 8, "wood": 10, "gold": 800}, "say": "Digs a straight tunnel away from you, on coal, even while you're gone.", "machine": true},
	{"id": "drill", "tab": "mach", "name": "Ore Drill", "plan": "dig:drill", "cost": {"ingot": 12, "wood": 10, "gold": 1500}, "say": "Goes next to a deep lode, and digs the ore out for you.", "machine": true},
	{"id": "helper", "tab": "mach", "name": "Garden Helper", "plan": "dig:helper", "cost": {"ingot": 5, "wood": 10, "gel": 4, "gold": 1000}, "say": "Picks ripe beds around it and sends the crop to your shop's stock.", "machine": true},
	{"id": "bench", "tab": "decor", "name": "Log Bench", "cost": {"wood": 2}, "say": "Somewhere to sit down.", "prop": "bench_log"},
	{"id": "planter", "tab": "decor", "name": "Planter", "cost": {"wood": 2, "fiber": 2}, "say": "A bit of green.", "prop": "planter", "solid": true},
	{"id": "potplant", "tab": "decor", "name": "Potted Plant", "cost": {"stone": 1, "fiber": 2}, "say": "It doesn't mind the dark.", "prop": "in_plant", "solid": true},
	{"id": "flowers", "tab": "decor", "name": "Flower Bed", "cost": {"fiber": 3}, "say": "Color for the basement.", "prop": "flowerbed"},
	{"id": "armchair", "tab": "decor", "name": "Armchair", "cost": {"wood": 3, "cloth": 1}, "say": "For a rest between digs.", "prop": "in_armchair", "solid": true},
	{"id": "banner", "tab": "decor", "name": "Banner", "cost": {"wood": 1, "cloth": 1}, "say": "Red and gold.", "prop": "in_banner_red", "solid": true},
	{"id": "sign", "tab": "decor", "name": "Signpost", "cost": {"wood": 2}, "say": "It shows on your map.", "prop": "d_signpost", "solid": true},
	{"id": "statue", "tab": "decor", "name": "Statue", "cost": {"stone": 12}, "say": "Somebody who dug here before you.", "prop": "statue", "solid": true},
	{"id": "fountain", "tab": "decor", "name": "Fountain", "cost": {"stone": 20, "ingot": 2}, "say": "You can hear it all through the tunnels.", "prop": "fountain", "solid": true},
	{"id": "move", "tab": "", "name": "Move", "cost": {}, "say": "Click something you built, then click its new spot."},
	{"id": "take", "tab": "", "name": "Take Down", "cost": {}, "say": "Click something you built to get its materials back."}]
const KEYS := [KEY_1, KEY_2, KEY_3, KEY_4, KEY_5, KEY_6, KEY_7, KEY_8, KEY_9, KEY_0, KEY_MINUS, KEY_EQUAL]      # the key for each of them
const FLOORS := {"plank": 6, "slab": 7, "tile": 16, "cobble": 17, "brick": 18, "marble": 19, "red": 20, "blue": 21, "green": 22, "grass": 23, "deck": 24, "rope": 25, "cool": 26, "dark": 27}      # DigGen's numbers
const OVER_WHAT := {"deck": [DigGen.F_WATER, DigGen.F_MUD], "rope": [DigGen.F_DEEP], "cool": [DigGen.F_LAVA]}      # what a way over goes over
const FOUND := {"torch": "torch", "lantern_post": "lamp", "brazier": "brazier", "bonfire": "bonfire", "campfire": "campfire"}      # lights that were burning here before you came can be moved and taken down too
const BONFIRE := {"id": "bonfire", "tab": "", "name": "Bonfire", "cost": {"wood": 3}, "say": "", "prop": "bonfire", "lit": 9.0, "solid": true}
const BURNS := {"torch": 6.5, "lantern_post": 9.0, "bonfire": 9.0, "brazier": 6.5, "campfire": 6.5, "yd_forest_lamp": 7.0, "yd_autumn_lantern": 7.0, "yd_coast_lamp": 7.0, "yd_swamp_lamp": 7.0, "yd_fungal_lamp": 7.0, "yd_steppe_lamp": 7.0, "yd_desert_lamp": 7.0, "yd_barrens_lamp": 7.0, "yd_volcanic_lamp": 7.0, "yd_crystal_lamp": 7.0, "yd_tundra_brazier": 7.0}      # and what was burning down here before you came
const CROPS := {"fiber": 9, "woad": 3, "berries": 3, "marigold": 3, "madder": 3, "saffron": 3, "silkweed": 3, "wood": 6, "wheat": 4, "pumpkin": 3, "glowcap": 3, "barley": 3, "coconut": 3, "lotus": 3, "pear": 3, "chili": 3, "yam": 3, "starfruit": 3, "frostberry": 3}      # what a bed gives
const ROWS := ["fiber", "woad", "berries", "marigold", "", "madder", "saffron", "silkweed", "wood", "wheat", "pumpkin", "glowcap", "barley", "coconut", "lotus", "pear", "chili", "yam", "starfruit", "frostberry"]      # the rows of assets/dig/beds.png
const SLOW := {"wood": 2.0}       # days to a full crop, where it is not one
static var _by := {}
static func kind_of(id: String) -> Dictionary:
	if _by.is_empty():
		for k in KINDS: _by[String(k.id)] = k
		_by["bonfire"] = BONFIRE
	if id == "keg" and G.have("dig_keg") > 0: return (_by.keg as Dictionary).merged({"cost": {"dig_keg": 1}}, true)      # (one you found or bought goes first)
	return _by.get(id, {})
static func shut(id: String) -> String:
	## Whose plans it still takes, in a few words, or "".
	var p := String(kind_of(id).get("plan", "")); return "" if p == "" or Plans.known(p) else "%s has the plans" % String(BossBook.ALL[Plans.from(p)].name)
static func offered(k: Dictionary) -> bool:
	## Whether the bar shows it here: ways over things, and what goes with a danger, only once they are any use.
	if not k.has("danger"): return true
	return String(DigThemes.of(Dig.lv).danger) == String(k.danger) or Travel.mine(String(k.tool))
const GROW := 1.0                 # days from planting, or from the last picking, to a full crop
const ARM := 118.0                # how far from you you can build

var d: Dig; var w: World
var on := false; var pick := 0; var at := Vector2i(-1, -1); var why := ""
var just := Vector2i(-1, -1)      # where the last piece went: nothing is said about it while the pointer is still there
var bar: PanelContainer; var line: Label; var cells: Array = []; var laying := false
var beds := {}                    # tile -> its sprite
var over := {}                    # test 3: what the pointer is on: {kind: "light", "bed" or "floor", key, t (its tile), name, node, prop}
var carry := {}                   # what is being moved. It stays where it was until it is put down somewhere else
var taking := ""; var took := ""  # what sort of thing is being taken down while the button is held, so that a floor does not go with the torch on it
var rims: Array = []; var rim_on = null
var t := 0.0; var grow_t := 0.0

func setup(dig: Dig) -> void: d = dig; w = d.w; z_index = 42
static func now() -> float: return float(G.state.day) + float(G.state.time) / DB.DAY_LEN

# ------------------------------------------------------------------ light
func lit(p: Vector2i) -> bool:
	## Whether anything lights this tile: a torch or a lamp you put up, those that were here, or daylight from above.
	for k in Dig.st().put:
		var i := int(k); var far := float(kind_of(String(Dig.st().put[k])).get("lit", 0.0))
		if far > 0.0 and Vector2(i % Dig.W - p.x, i / Dig.W - p.y).length() <= far: return true
	for c in d.gen.caves:
		if not c.known or (c.at as Vector2).distance_to(Vector2(p)) > 14.0 + maxf(c.r.x, c.r.y): continue
		for q in c.props: if BURNS.has(q[0]) and Vector2(int(q[1]) - p.x, int(q[2]) - p.y).length() <= float(BURNS[q[0]]) and not gone(Dig.world_i(int(q[1]), int(q[2]))): return true
	for id in d.life.shafts: if (d.gen.caves[int(id) - 1].at as Vector2).distance_to(Vector2(p)) <= 7.0 * float(d.gen.caves[int(id) - 1].get("shaft", d.gen.caves[int(id) - 1].get("glow", 1.0))): return true
	return false

static func gone(i: int) -> bool: return (Dig.st().get("cut", {}) as Dictionary).has(str(i))      # one of those that were here, taken down or moved

func seed_from(kind: String, id: String, pos: Vector2) -> void:
	## A plant picked down here may leave you a seed: about one in three, and the first of each kind always does.
	if not CROPS.has(kind) or (kind == "fiber" and not id.begins_with("clump_") and not id.begins_with("reeds")): return
	var sd := "seed_" + kind; var had: Array = G.state.dig.get("seeds", [])
	if had.has(sd) and randf() > {"fiber": 0.26, "wood": 0.12}.get(kind, 0.34): return
	if kind == "wood" and not id.begins_with("tree_"): return
	if not had.has(sd): G.state.dig["seeds"] = had + [sd]; G.tip("seeds", "Seeds! Plant them in a garden bed. Press %s in the basement to build one." % G.key_name("build"))
	w.drop_item(sd, pos + Vector2(randf_range(-6, 6), randf_range(-2, 6)), {}, true)

# ------------------------------------------------------------------ what is there
func props_in(k: Vector2i) -> Array:
	var out := []
	for q in Dig.st().put:
		var i := int(q); var x := i % Dig.W + Dig.X0; var y := i / Dig.W + Dig.Y0
		if x >> 4 == k.x and y >> 4 == k.y: out.append({"id": String(kind_of(String(Dig.st().put[q])).get("prop", "torch")), "tx": x, "ty": y, "hp": 1, "alive": true, "node": null, "put": q}); w.solid[y * World.N + x] |= 2 if kind_of(String(Dig.st().put[q])).get("solid", false) else 0
	return out
func beds_in(k: Vector2i) -> void:
	for q in Dig.st().beds:
		var i := int(q)
		if (i % Dig.W + Dig.X0) >> 4 == k.x and (i / Dig.W + Dig.Y0) >> 4 == k.y: _bed_node(q, k)
func _bed_node(q: String, k: Vector2i) -> void:
	var i := int(q); var s := Sprite2D.new(); s.texture = DB.t("dig/beds"); s.region_enabled = true; s.centered = false; s.offset = Vector2(-20, -34); s.position = Dig.p_of(Vector2i(i % Dig.W, i / Dig.W)) + Vector2(8, 3)
	w.ents.add_child(s); w.chunks[k].nodes.append(s); beds[q] = s; _bed_look(q)
	for o in 2: w.solid[Dig.world_i(i % Dig.W + o, i / Dig.W)] |= 2
static func grown(b: Dictionary) -> float: return clampf((now() - float(b.t)) / float(SLOW.get(String(b.k), GROW)), 0.0, 1.0) if String(b.k) != "" else 0.0
func _bed_look(q: String) -> void:
	if not beds.has(q) or not is_instance_valid(beds[q]): beds.erase(q); return
	var b: Dictionary = Dig.st().beds[q]; var g := grown(b); var st := 0 if g < 0.18 else (1 if g < 0.5 else (2 if g < 1.0 else 3)); (beds[q] as Sprite2D).region_rect = Rect2(st * 40, (ROWS.find(String(b.k)) if String(b.k) != "" else 4) * 40, 40, 40)
func bed_at(p: Vector2i) -> String:
	for o in [0, -1]: if Dig.st().beds.has(str(p.y * Dig.W + p.x + o)): return str(p.y * Dig.W + p.x + o)
	return ""

func tick(dt: float) -> void:
	t += dt; grow_t -= dt
	if grow_t <= 0.0:
		grow_t = 1.0
		for q in Dig.st().beds:
			var b: Dictionary = Dig.st().beds[q]; var i := int(q)
			if String(b.k) != "" and grown(b) < 1.0 and not lit(Vector2i(i % Dig.W, i / Dig.W)): b.t = float(b.t) + 1.0 / DB.DAY_LEN      # in the dark nothing grows
			_bed_look(q)
	if on: _aim(); queue_redraw()

func near_bed() -> Dictionary:
	## The bed you are standing by, for the interact key: ripe, you pick it and every other ripe one close by.
	var pp: Vector2 = w.player.position; var best := ""; var bd := 30.0
	for q in Dig.st().beds:
		var i := int(q); var c := Dig.p_of(Vector2i(i % Dig.W, i / Dig.W)) + Vector2(8, 0); var dd := c.distance_to(pp)
		if dd < bd: bd = dd; best = q
	if best == "": return {}
	var b: Dictionary = Dig.st().beds[best]; var i2 := int(best); var pos := Dig.p_of(Vector2i(i2 % Dig.W, i2 / Dig.W)) + Vector2(8, 0); var nm := String(DB.ITEMS[b.k][0]).to_lower() if String(b.k) != "" else ""
	if nm == "": return {"pos": pos, "r": 30.0, "text": "Empty garden bed  (press %s to plant)" % G.key_name("build"), "cb": func(): if not on: open()}
	if grown(b) >= 1.0: return {"pos": pos, "r": 30.0, "text": "Pick the %s" % nm, "cb": pick_all}
	if not lit(Vector2i(i2 % Dig.W, i2 / Dig.W)): return {"pos": pos, "r": 30.0, "text": "Too dark for the %s to grow" % nm, "cb": func(): Sfx.play("error", 0.4)}
	return {"pos": pos, "r": 30.0, "text": "The %s %s growing  (%d%%)" % [nm, "are" if DB.many(nm) else "is", int(grown(b) * 100.0)], "cb": func(): Sfx.play("ui_click", 0.4)}
func pick_all() -> void:
	var pp: Vector2 = w.player.position; var n := 0
	for q in Dig.st().beds:
		var b: Dictionary = Dig.st().beds[q]; var i := int(q); var c := Dig.p_of(Vector2i(i % Dig.W, i / Dig.W)) + Vector2(8, 0)
		if c.distance_to(pp) > 74.0 or grown(b) < 1.0: continue
		for k in int(CROPS[b.k]): w.drop_item(String(b.k), c + Vector2(randf_range(-10, 10), -6), {}, true)
		b.t = now(); n += 1; _bed_look(q); w.puff(c + Vector2(0, -10), 5, Color("7ab04a"), 12.0, 0.35)
	if n > 0: Sfx.play("rustle", 1.0); Sfx.play("snip", 0.5); G.flag("harvest"); G.state.stats["harvests"] = int(G.state.stats.get("harvests", 0)) + n; G.note("harvest", n)

# ------------------------------------------------------------------ putting things down
func open() -> void:
	if on: close(); return
	_first(); on = true; w.player.hands_off = true; _make_bar(); Sfx.play("ui_open", 0.6); G.tip("digbuild", "Click to place, right-click to take down. Build a farm down here for paper and ink.")
func _first() -> void:
	## Test 2: what the bar opens on: while a garden is the goal, the garden bed, and then the seeds you have, so that nobody has to look for them.
	var i := int(G.state.journal); var goal := String(DB.JOURNAL[i][0]) if i < DB.JOURNAL.size() else ""
	var bare: bool = (Dig.st().beds as Dictionary).values().any(func(b): return String(b.k) == ""); var seed_ := ""
	for k in KINDS: if String(k.id).begins_with("seed_") and G.have(String(k.id)) > 0 and (seed_ == "" or seed_ == "seed_fiber"): seed_ = String(k.id)
	if bare and seed_ != "": pick = _at_id(seed_)
	elif goal == "bed": pick = _at_id("bed")
	tab = String(KINDS[pick].tab) if String(KINDS[pick].tab) != "" else tab
static func _at_id(id: String) -> int: return KINDS.find_custom(func(k): return String(k.id) == id)
var tab := "light"
func shelf() -> Array:
	## The numbers of what the open page of the bar holds; the two tools stand at its end.
	var out := []
	for i in KINDS.size(): if String(KINDS[i].tab) == tab and offered(KINDS[i]) and (not String(KINDS[i].id).begins_with("seed_") or G.have(String(KINDS[i].id)) > 0 or String(KINDS[i].id) in ["seed_fiber", "seed_woad", "seed_berries", "seed_marigold"]): out.append(i)
	return out + [_at_id("move"), _at_id("take")]
func _turn(n: int) -> void:
	var k := 0
	for i in TABS.size(): if String(TABS[i][0]) == tab: k = i
	_open_tab(String(TABS[posmod(k + n, TABS.size())][0]))
func _open_tab(t_: String) -> void: tab = t_; _carry({}); pick = int(shelf()[0]); Sfx.play("ui_click", 0.8); _make_bar()
func close() -> void:
	if not on: return
	_carry({}); over = {}; _rim(null, false); on = false; laying = false; taking = ""; w.hud.dock_box.visible = true; w.hud.pdock_box.visible = true
	if w.player != null: w.player.hands_off = false
	if bar != null: bar.get_parent().queue_free(); bar = null
	Sfx.play("ui_close", 0.5); queue_redraw()
func _choose(i: int) -> void: _carry({}); pick = i; Sfx.play("ui_click", 0.8); _fill()
func _step(n: int) -> void: var s := shelf(); _choose(int(s[posmod(s.find(pick) + n, s.size())]))

func input(e: InputEvent) -> bool:
	## The keys and the mouse while building. True: it was meant for this.
	if not on: return false
	if e is InputEventKey and e.pressed and not e.echo and KEYS.has(e.physical_keycode):
		var s := shelf(); var n := KEYS.find(e.physical_keycode); if n < s.size(): _choose(int(s[n]))
		return true
	if e is InputEventKey and e.pressed and not e.echo and e.physical_keycode == KEY_TAB: _turn(-1 if e.shift_pressed else 1); return true
	if e.is_action_pressed("ui_cancel") and not carry.is_empty(): _carry({}); Sfx.play("ui_close", 0.5); return true
	if e.is_action_pressed("ui_cancel") or e.is_action_pressed("build"): close(); return true
	if e is InputEventMouseButton and e.pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP: _step(-1); return true
		if e.button_index == MOUSE_BUTTON_WHEEL_DOWN: _step(1); return true
	return false

func _aim() -> void:
	if w.hud.blocking() or not d.on(): close(); return
	var m := w.get_global_mouse_position(); var id := String(KINDS[pick].id); var tool: bool = id in ["move", "take"]; var held := not carry.is_empty()
	if held: id = String(carry.id)
	var p := Dig.t_of(m - Vector2(8 if id == "bed" else 0, 0)); at = p; over = {} if held else thing_at(m); why = why_not(id, p, held) if held or not tool else ("" if not over.is_empty() and near(over) else "Too far away")
	var free: bool = bar == null or not bar.get_global_rect().has_point(bar.get_global_mouse_position())      # (a click on the bar chooses, and builds nothing)
	var lb := Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and free; var rb := Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and free
	if held:                                                           # something is in your hands: here it goes, or back where it was
		if rb: _carry({}); taking = "-"; Sfx.play("ui_close", 0.5)
		elif lb and not laying:
			laying = true
			if why == "": _set_down(p)
			else: Sfx.play("error", 0.4)
		elif not lb: laying = false
	elif rb or (lb and id == "take"):
		if taking == "": taking = String(over.get("kind", "-")); took = ""
		if String(over.get("kind", "")) == taking and String(over.key) != took and near(over): took = String(over.key); take_down(over)
	elif lb and id == "move":
		if not laying and not over.is_empty() and not String(over.kind) in ["floor", "rail"] and near(over): _carry(over); Sfx.play("grab", 0.8)
		elif not laying: Sfx.play("error", 0.4)
		laying = true
	elif lb:
		if why == "": place(id, p); laying = true; just = p
		elif not laying: laying = true; Sfx.play("error", 0.4)
	else: laying = false; taking = ""
	if not lb and not rb: taking = ""
	if p != just: just = Vector2i(-1, -1)
	var show_it: bool = tool or (not over.is_empty() and not String(over.kind) in ["floor", "rail"] and why != "")
	_rim(over.get("node") if show_it and not over.is_empty() and near(over) and not (id == "move" and String(over.kind) in ["floor", "rail"]) else null, id == "take")

func near(th: Dictionary) -> bool: return Dig.p_of(th.t).distance_to(w.player.position) <= ARM
func thing_at(m: Vector2) -> Dictionary:
	## Test 3: what the pointer is on, by its picture (a lamp is a good deal taller than the tile it stands on): a light, yours or one that was here, a bed,
	## or else a floor you laid.
	var best := {}; var front := -1e9; var c := Vector2i((m / 256.0).floor())
	for ky in range(c.y - 1, c.y + 2):
		for kx in range(c.x - 1, c.x + 2):
			for pr in w.chunk_props.get(Vector2i(kx, ky), []):
				if (not pr.has("put") and not FOUND.has(String(pr.id))) or not pr.alive or pr.node == null or not is_instance_valid(pr.node): continue
				var s: Sprite2D = pr.node; var r := Rect2(s.position + s.offset, s.texture.get_size()).grow_individual(3, 1, 3, 2)
				if r.has_point(m) and s.position.y > front:
					var t0 := Vector2i(int(pr.tx) - Dig.X0, int(pr.ty) - Dig.Y0); front = s.position.y; var L := kind_of(String(Dig.st().put.get(String(pr.put), "torch")) if pr.has("put") else String(FOUND[String(pr.id)]))
					best = {"kind": "light", "id": String(L.id), "key": str(t0.y * Dig.W + t0.x), "t": t0, "name": String(L.name), "node": s, "prop": pr, "cost": L.cost}
	for q in beds:
		if not is_instance_valid(beds[q]): continue
		var s2: Sprite2D = beds[q]; var r2 := Rect2(s2.position + s2.offset + Vector2(2, 12), Vector2(36, 28))
		if r2.has_point(m) and s2.position.y > front: front = s2.position.y; best = {"kind": "bed", "id": "bed", "key": String(q), "t": Vector2i(int(q) % Dig.W, int(q) / Dig.W), "name": "Garden Bed", "node": s2, "cost": _kind("bed").cost}
	if best.is_empty() and mach != null: best = mach.thing_at(m)
	if best.is_empty() and d.rails != null: best = d.rails.thing_at(m)
	if best.is_empty():
		var p := Dig.t_of(m); var key := str(p.y * Dig.W + p.x)
		if d.rails != null and d.rails.has(p): return {"kind": "rail", "id": "rail", "key": key, "t": p, "name": "Rails", "cost": _kind("rail").cost}
		if Dig.st().floor.has(key): var fk := String(FLOORS.find_key(int(Dig.st().floor[key]))); best = {"kind": "floor", "id": fk, "key": key, "t": p, "name": String(_kind(fk).name), "cost": _kind(fk).cost}
	return best

func _carry(th: Dictionary) -> void:
	## Something is picked up to be moved (or let go of again): until it is put down it stands where it was, faintly.
	if not carry.is_empty() and carry.get("node") != null and is_instance_valid(carry.node): carry.node.modulate.a = 1.0
	carry = th
	if not carry.is_empty() and carry.get("node") != null and is_instance_valid(carry.node): _rim(null, false); carry.node.modulate.a = 0.35

func _own(p: Vector2i) -> bool: return not carry.is_empty() and (p == carry.t or (String(carry.kind) == "bed" and p == carry.t + Vector2i(1, 0)))      # where what is being moved stands now
func _taken(p: Vector2i) -> bool: return not _own(p) and ((w.solid[Dig.world_i(p.x, p.y)] & 3) != 0 or w.prop_at.has(Dig.world_i(p.x, p.y)) or Dig.st().put.has(str(p.y * Dig.W + p.x)) or bed_at(p) != "" or (d.rails != null and d.rails.has(p)))
func why_not(id: String, p: Vector2i, moving := false) -> String:
	if not DigGen.inside(p.x, p.y) or d.standing(p.x, p.y): return "Dig it out first"
	if Dig.lv >= DigThemes.LAST and not id in ["torch", "lamp"]: return "Not down here"
	if not moving and shut(id) != "": return shut(id)
	if Dig.p_of(p).distance_to(w.player.position) > ARM: return "Too far away"
	var c: Dictionary = {} if moving else _kind(id).cost
	if id.begins_with("seed_"):
		var q := bed_at(p)
		if q == "": return "Plant seeds in a garden bed"
		if String(Dig.st().beds[q].k) != "": return "Something grows here already"
		return "" if G.can_pay(c, true) else "You have none of these"
	if not G.can_pay(c, true): return "Costs " + G.cost_words(c)
	var i := p.y * Dig.W + p.x; var f := int(d.gen.floor_[i])
	if OVER_WHAT.has(id): return "" if f in OVER_WHAT[id] else {"deck": "This goes over water or mud", "rope": "This goes over a chasm", "cool": "This goes on lava"}[id]
	if FLOORS.has(id): return "That is there already" if f == int(FLOORS[id]) else ("Build a way over it first" if DigGen.wet(f) else ("That's a bridge" if f in [24, 25, 26] else ""))
	if id in ["rail", "cart"]: return d.rails.why_not(id, p)
	if id == "earth": return "Something is in the way" if _taken(p) or Dig.st().floor.has(str(i)) else ("You are standing there" if p == Dig.t_of(w.player.position) or w.creatures.any(func(o): return is_instance_valid(o) and Dig.t_of(o.position) == p) else ("Not here" if DigGen.wet(f) or int(d.gen.cav[i]) in [1, 2] else ""))
	if kind_of(id).get("machine", false) and mach != null: return mach.why_not(id, p)
	var feet := Dig.t_of(w.player.position)
	if id == "bed":
		for o in 2:
			var q := p + Vector2i(o, 0)
			if d.standing(q.x, q.y): return "Dig it out first"
			if _taken(q): return "Something is in the way"
			if q == feet: return "You are standing there"
			if int(d.gen.floor_[q.y * Dig.W + q.x]) < DigGen.F_PLANK or int(d.gen.floor_[q.y * Dig.W + q.x]) == DigGen.F_WATER: return "Lay a floor here first"
		return "" if lit(p) else "Too dark here. Put up a torch"
	if _taken(p): return "Something is in the way"
	if DigGen.wet(f): return "Build a way over it first"
	return "You are standing there" if p == feet and kind_of(id).get("solid", false) else ""
func _kind(id: String) -> Dictionary: return kind_of(id)
var mach: DigMachines
func wall_at(_i: int) -> String: return ""

func place(id: String, p: Vector2i) -> void:
	var i := p.y * Dig.W + p.x; var key := str(i); var c := Dig.p_of(p)
	if id.begins_with("seed_"):
		if not G.pay(_kind(id).cost, true): return
		var q := bed_at(p); Dig.st().beds[q] = {"k": id.trim_prefix("seed_"), "t": now()}; _bed_look(q); Sfx.play("rustle", 0.8); w.puff(c, 3, Color("5a3a26"), 7.0, 0.3); G.flag("bed"); _fill(); return
	if not G.pay(_kind(id).cost, true): return
	Sfx.src = c; var k := Vector2i((p.x + Dig.X0) >> 4, (p.y + Dig.Y0) >> 4)
	if FLOORS.has(id):
		Dig.st().floor[key] = int(FLOORS[id]); d.lay(p, int(FLOORS[id])); Sfx.play("place", 0.6)
		if id == "cool": w.puff(c, 6, Color("d8d4e0"), 12.0, 0.8); Sfx.play("foe_chill", 0.5)
	elif id == "earth": d.danger.wall_up(i, DigGen.SOIL); Sfx.play("dig_break", 0.7)
	elif id == "rail": d.rails.lay(p); Sfx.play("place", 0.55)
	elif id == "cart": d.rails.set_cart(p); Sfx.play("build", 0.7)
	elif id == "keg": mach.keg(p); Sfx.play("place", 0.8)
	elif kind_of(id).get("machine", false): mach.put(id, p); Sfx.play("build", 0.7)
	elif id == "bed":
		Dig.st().beds[key] = {"k": "", "t": 0.0}; Sfx.play("build", 0.5)
		if w.chunks.has(k): _bed_node(key, k)
	else: _stand(id, p); Sfx.play("place", 0.8); G.flag("light")
	w.fx("dust", 4, c, 0, Color.WHITE, 12.0, 0.8); Sfx.src = Vector2.INF; G.changed.emit(); _fill()
func _stand(id: String, p: Vector2i) -> void:
	## A light on this tile.
	var key := str(p.y * Dig.W + p.x); var k := Vector2i((p.x + Dig.X0) >> 4, (p.y + Dig.Y0) >> 4); Dig.st().put[key] = id
	if not w.chunk_props.has(k): return
	var pr := {"id": String(kind_of(id).prop), "tx": p.x + Dig.X0, "ty": p.y + Dig.Y0, "hp": 1, "alive": true, "node": null, "put": key}; w.chunk_props[k].append(pr); w.solid[Dig.world_i(p.x, p.y)] |= 2 if kind_of(id).get("solid", false) else 0
	if w.chunks.has(k): var n0: int = w.chunks[k].nodes.size(); w._spawn_prop(k, pr); pr["bits"] = w.chunks[k].nodes.slice(n0); d.dress(pr)
func match_put() -> void:
	## Playing together: the lights and everything else set up here stand as the friend's game says.
	var have := {}
	for k in w.chunk_props:
		if not d.has_chunk(k): continue
		for p in (w.chunk_props[k] as Array).duplicate():
			if not p.has("put"): continue
			var q := String(p.put); var is_ := String(Dig.st().put.get(q, ""))
			if is_ != "" and String(kind_of(is_).get("prop", "torch")) == String(p.id): have[q] = true; continue
			w.solid[int(p.ty) * World.N + int(p.tx)] &= ~2; p.alive = false; (w.chunk_props[k] as Array).erase(p)
			for n in p.get("bits", []): if is_instance_valid(n): n.queue_free()
			w.take_away(p)
	for q in Dig.st().put:
		if not have.has(q) and not kind_of(String(Dig.st().put[q])).is_empty(): var i := int(q); _stand(String(Dig.st().put[q]), Vector2i(i % Dig.W, i / Dig.W))
	if not carry.is_empty() and String(carry.get("kind", "")) != "machine" and not is_instance_valid(carry.get("node")): _carry({})
func match_beds() -> void:
	for q in beds.keys():
		if Dig.st().beds.has(q): continue
		var i := int(q); if is_instance_valid(beds[q]): beds[q].queue_free()
		beds.erase(q); for o in 2: w.solid[Dig.world_i(i % Dig.W + o, i / Dig.W)] &= ~2
	for q in Dig.st().beds:
		var i := int(q); var k := Vector2i((i % Dig.W + Dig.X0) >> 4, (i / Dig.W + Dig.Y0) >> 4)
		if beds.has(q) and is_instance_valid(beds[q]): _bed_look(q)
		elif w.chunks.has(k) and w.chunks[k].sprite != null: _bed_node(q, k)
func _lift(th: Dictionary) -> void:
	## A light or a bed is not there any more.
	var p: Vector2i = th.t; _rim(null, false)
	if String(th.kind) == "machine": mach.lift(th); return
	if String(th.kind) == "cart": d.rails.drop_cart(th.m); return
	if String(th.kind) == "rail": d.rails.take(p); return
	if String(th.kind) == "bed":
		Dig.st().beds.erase(th.key); if beds.has(th.key) and is_instance_valid(beds[th.key]): beds[th.key].queue_free()
		beds.erase(th.key); for o in 2: w.solid[Dig.world_i(p.x + o, p.y)] &= ~2
		return
	var pr: Dictionary = th.prop; var k := Vector2i(int(pr.tx) >> 4, int(pr.ty) >> 4); w.solid[Dig.world_i(p.x, p.y)] &= ~2
	if pr.has("put"): Dig.st().put.erase(String(pr.put))
	else: var i := Dig.world_i(p.x, p.y); w.harvested[i] = World.NEVER; Dig.st().get_or_add("cut", {})[str(i)] = World.NEVER      # one that was here: gone for good
	for n in pr.get("bits", []): if is_instance_valid(n): n.queue_free()
	w.take_away(pr); pr.alive = false; if w.chunk_props.has(k): w.chunk_props[k].erase(pr)
func _set_down(p: Vector2i) -> void:
	## What was being moved stands here now, and costs nothing. A bed keeps what grows in it.
	var th := carry; _carry({})
	if p == th.t: Sfx.play("place", 0.6); return
	var c := Dig.p_of(p); Sfx.src = c
	if String(th.kind) == "bed":
		var b: Dictionary = Dig.st().beds[th.key]; _lift(th); var key := str(p.y * Dig.W + p.x); Dig.st().beds[key] = b; var k := Vector2i((p.x + Dig.X0) >> 4, (p.y + Dig.Y0) >> 4)
		if w.chunks.has(k): _bed_node(key, k)
	elif String(th.kind) == "machine": mach.move(th, p)
	elif String(th.kind) == "cart": th.m.x = p.x; th.m.y = p.y
	else: _lift(th); _stand(String(th.id), p)
	Sfx.play("place", 0.8); w.fx("dust", 4, c, 0, Color.WHITE, 12.0, 0.8); Sfx.src = Vector2.INF; G.changed.emit(); _fill()
func _rim(n, red: bool) -> void:
	## A bright line round what the pointer is on: gold to move it, red to take it down.
	var want = [n, red] if n != null and is_instance_valid(n) else null
	if (want == null and rim_on == null) or (want != null and rim_on != null and want[0] == rim_on[0] and want[1] == rim_on[1]): return
	for r in rims: if is_instance_valid(r): r.queue_free()
	rims.clear(); rim_on = want
	if want == null: return
	if edge_mat == null: edge_mat = ReachMark.flat().duplicate(); edge_mat.set_shader_parameter("col", Color("ff6a5a"))
	for o in [Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		var r := Sprite2D.new(); r.texture = n.texture; r.region_enabled = n.region_enabled; r.region_rect = n.region_rect; r.centered = n.centered; r.offset = n.offset; r.flip_h = n.flip_h; r.position = o; r.material = edge_mat if red else ReachMark.flat(); r.show_behind_parent = true; n.add_child(r); rims.append(r)
static var edge_mat: ShaderMaterial
func _back(cost: Dictionary, p: Vector2i) -> void:
	for k in cost:
		if k == "gold": continue                                     # (what a machine cost in gold is spent)
		for n in int(cost[k]): var q := Pickup.new(); q.world = w; q.item = String(k); q.inst = {}; q.comes = true; q.position = Dig.p_of(p) + Vector2(randf_range(-5, 5), randf_range(-3, 3)); w.ents.add_child(q)
func take_down(th: Dictionary) -> void:
	## What stands here, or the floor you laid, comes up, and what it was made of comes back. A plant in a bed leaves its seeds.
	if th.is_empty() or not near(th): return
	var p: Vector2i = th.t
	if String(th.kind) == "floor":
		if DigGen.wet(int(d.under[int(th.key)])) and (Dig.t_of(w.player.position) - p).length() < 1.5: Sfx.play("error", 0.4); return      # (not the plank you stand on)
		Dig.st().floor.erase(th.key); d.lay(p, int(d.under[int(th.key)]))
	else:
		var grew := String(Dig.st().beds[th.key].k) if String(th.kind) == "bed" else ""; _lift(th)
		if grew != "": _back({"seed_" + grew: 1}, p)
	_back(th.cost, p); over = {}; Sfx.play("grab", 0.9); G.changed.emit(); _fill()

# ------------------------------------------------------------------ the bar at the foot of the screen
var on_bar: Array = []             # what it shows now
func _make_bar() -> void:
	if bar != null: bar.get_parent().queue_free(); bar = null
	var holder := CenterContainer.new(); holder.position = Vector2(0, 294); holder.size = Vector2(640, 64); holder.mouse_filter = Control.MOUSE_FILTER_IGNORE; w.hud.root.add_child(holder); holder.pivot_offset = Vector2(320, 64); holder.scale = w.hud.dock_box.scale
	w.hud.dock_box.visible = false; w.hud.pdock_box.visible = false                      # it stands where the belt and the abilities are
	bar = PanelContainer.new(); bar.add_theme_stylebox_override("panel", UIKit.piece("hud_belt", 12, 6, 12, 6, 11, 2, 11, 3, true)); holder.add_child(bar); var v := UIKit.vbox(0); bar.add_child(v)
	var heads := UIKit.hbox(2); heads.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(heads)
	for q in TABS:
		var b := Button.new(); b.text = String(q[1]); b.focus_mode = Control.FOCUS_NONE; b.flat = true; b.add_theme_font_size_override("font_size", 13); b.custom_minimum_size = Vector2(46, 14); var on_: bool = String(q[0]) == tab
		for st_ in ["normal", "hover", "pressed", "focus"]: b.add_theme_stylebox_override(st_, StyleBoxEmpty.new())
		b.add_theme_color_override("font_color", Color("ffe08a") if on_ else Color("c9a88a")); b.add_theme_color_override("font_hover_color", Color("fff3d0")); b.pressed.connect(_open_tab.bind(String(q[0]))); heads.add_child(b)
	var tk := UIKit.label("Tab", "Light"); tk.add_theme_font_size_override("font_size", 11); tk.modulate.a = 0.6; tk.tooltip_text = "Press Tab for the next page"; heads.add_child(tk)
	line = UIKit.label("", "Light"); line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; line.custom_minimum_size = Vector2(300, 13); line.add_theme_font_size_override("font_size", 12); v.add_child(line)
	var row := UIKit.hbox(4); row.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(row); cells.clear(); on_bar = shelf()
	for n_ in on_bar.size():
		var i: int = on_bar[n_]
		if String(KINDS[i].id) == "move": var gap := ColorRect.new(); gap.color = Color("411907"); gap.custom_minimum_size = Vector2(1, 18); gap.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(gap)
		var c := Control.new(); c.custom_minimum_size = Vector2(24, 24); c.mouse_filter = Control.MOUSE_FILTER_STOP; row.add_child(c); var k: Dictionary = KINDS[i]
		var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", UIKit.piece("hud_pouch", 4, 4, 4, 4, 0, 0, 0, 0)); p.size = Vector2(24, 24); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(p)
		var ic := TextureRect.new(); ic.texture = _icon(String(k.id)); ic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; ic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; ic.position = Vector2(3, 3); ic.size = Vector2(18, 18); ic.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(ic)
		var n := UIKit.label("", "Light"); n.add_theme_font_size_override("font_size", 11); n.add_theme_constant_override("outline_size", 3); n.add_theme_color_override("font_outline_color", UIKit.NIGHT); n.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT; n.position = Vector2(-8, 12); n.size = Vector2(32, 13); n.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(n)
		var ring := ReferenceRect.new(); ring.editor_only = false; ring.border_color = Color("ffe08a"); ring.border_width = 1.0; ring.size = Vector2(24, 24); ring.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(ring)
		c.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: _choose(i)); c.tooltip_text = String(k.name); cells.append([c, ic, n, ring])
	_fill()
func _icon(id: String) -> Texture2D:
	if id.begins_with("seed_"): return DB.icon(id)
	if kind_of(id).has("prop"): return DB.prop_tex(String(kind_of(id).prop))
	if kind_of(id).get("machine", false): return DigThings.thing_tex("dg_" + id)
	if id == "rail": return DB.atlas("dig/rails", Rect2(160, 0, 16, 16))
	if id == "cart": return DB.atlas("dig/rails", Rect2(66, 22, 28, 22))
	if id == "earth": return DB.atlas("dig/%s_tops" % d.gen.z, Rect2(270, 14, 28, 28))
	if id == "bed": return DB.atlas("dig/beds", Rect2(3, 179, 34, 21))
	if id in ["move", "take"]: return DB.atlas("dig/tools", Rect2(0 if id == "move" else 18, 0, 18, 18))
	return DB.atlas("dig/laid", Rect2(laid_at(int(FLOORS[id])) * 256, 0, 32, 32))
static func laid_at(fl: int) -> int: return fl - 6 if fl < 9 else fl - 13      # its square in assets/dig/laid.png
func _fill() -> void:
	if bar == null: return
	for n_ in on_bar.size():
		var i: int = on_bar[n_]; var k: Dictionary = kind_of(String(KINDS[i].id)); var c: Array = cells[n_]; var many := 99999
		for m in k.cost: many = mini(many, G.have(String(m)) / int(k.cost[m]) if String(m) != "gold" else G.funds() / maxi(1, Coin.q(int(k.cost[m]))))
		if shut(String(k.id)) != "": many = 0
		(c[2] as Label).text = "" if k.cost.is_empty() or shut(String(k.id)) != "" else (str(many) if many < 1000 else "999"); (c[1] as TextureRect).modulate = (Color.WHITE if many > 0 else Color(0.5, 0.45, 0.45, 0.8)) if shut(String(k.id)) == "" else Color(0.12, 0.08, 0.10, 0.9); (c[3] as Control).visible = i == pick
	var kk: Dictionary = kind_of(String(KINDS[pick].id))
	if shut(String(kk.id)) != "": line.text = "%s.  Beat %s to get the plans." % [String(kk.name), String(BossBook.ALL[Plans.from(String(kk.plan))].name)]; return
	line.text = "%s.  %s" % [String(kk.name) if String(kk.id).begins_with("seed_") or kk.cost.is_empty() else "%s: %s" % [String(kk.name), G.cost_words(kk.cost)], String(kk.say)]

func _say(words: String, at_: Vector2, col := Color("ffb0a0")) -> void:
	draw_string_outline(DB.fonts["Jersey10-Regular"], at_ + Vector2(-120, 0), words, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, 4, Color("1a1220")); draw_string(DB.fonts["Jersey10-Regular"], at_ + Vector2(-120, 0), words, HORIZONTAL_ALIGNMENT_CENTER, 240, 16, col)
func _draw() -> void:
	## Where the next piece would go: its own picture, seen through, or red with the reason it can't. With one of the two tools: what the pointer is on, and what a click does to it.
	if not on or at.x < 0: return
	var id := String(KINDS[pick].id); var held := not carry.is_empty(); var o := Dig.p_of(at) - Vector2(8, 8)
	var top := o + Vector2(8, -8)
	if not over.is_empty(): top = Dig.p_of(over.t) + Vector2(0, -14) if String(over.kind) in ["floor", "rail"] else (over.node.position + over.node.offset + Vector2(20 if String(over.kind) == "bed" else over.node.texture.get_width() / 2.0, 6 if String(over.kind) == "bed" else -5) if is_instance_valid(over.node) else top)
	if held: id = String(carry.id)
	elif id in ["move", "take"]:
		if over.is_empty() or (id == "move" and String(over.kind) in ["floor", "rail"]): return
		if not near(over): _say("Too far away", top); return
		if String(over.kind) in ["floor", "rail"]: draw_rect(Rect2(Dig.p_of(over.t) - Vector2(8, 8), Vector2(16, 16)), Color("ff6a5a"), false, 1.0)
		_say(("Click to move the %s" if id == "move" else "Click to take down the %s") % String(over.name).to_lower(), top, Color("fff0b4") if id == "move" else Color("ffb0a0")); return
	elif at == just and why != "": return
	var ok := why == ""; var c := Color(0.75, 1.0, 0.7, 0.75) if ok else Color(1.0, 0.45, 0.4, 0.6); var r := Rect2(o, Vector2(32 if id == "bed" else 16, 16))
	if FLOORS.has(id): draw_texture_rect_region(DB.t("dig/laid"), r, Rect2(laid_at(int(FLOORS[id])) * 256 + posmod(at.x, 16) * 16, posmod(at.y, 16) * 16, 16, 16), c)
	elif id == "bed": draw_texture_rect_region(DB.t("dig/beds"), Rect2(o + Vector2(-4, -23), Vector2(40, 40)), carry.node.region_rect if held and is_instance_valid(carry.node) else Rect2(0, 160, 40, 40), c)
	elif kind_of(id).get("machine", false): var mx: Texture2D = DigThings.thing_tex("dg_" + id, mach.face(at) if id == "digger" else 0); draw_texture(mx, o + Vector2(8 - mx.get_width() / 2, 14 - mx.get_height()), c)
	elif id == "rail": draw_texture_rect_region(DB.t("dig/rails"), r, Rect2(d.rails.joins(at) * 16, 0, 16, 16), c)
	elif id == "cart": var sd: int = 2 if (d.rails.joins(at) & 10) != 0 or d.rails.joins(at) == 0 else 6; for h in 2: draw_texture_rect_region(DB.t("dig/rails"), Rect2(o + Vector2(-8, -10), Vector2(32, 28)), Rect2((sd - 2 + h * 2) * 32, 16, 32, 28), c)
	elif id == "earth": draw_texture_rect_region(DB.t("dig/%s_tops" % d.gen.z), r, Rect2(256 + posmod(at.x, 16) * 16, posmod(at.y, 16) * 16, 16, 16), c)
	elif kind_of(id).has("prop"): var tx := DB.prop_tex(String(kind_of(id).prop)); draw_texture(tx, o + Vector2(8 - tx.get_width() / 2, 13 - tx.get_height() + 2), c)
	else: draw_texture(DB.icon(id), o + Vector2(0, -10), c)
	draw_rect(r, Color(c.r, c.g, c.b, 0.9), false, 1.0)
	if kind_of(id).has("lit") or id == "beam" or id == "rod": draw_arc(o + Vector2(8, 8), float(kind_of(id).get("lit", 5.0 if id == "beam" else 9.0)) * 16.0, 0, TAU, 64, Color(1.0, 0.86, 0.5, 0.22), 1.0)
	if held: _say(why if not ok else "Click to put it here", o + Vector2(8, -28), Color("ffb0a0") if not ok else Color("c8ffb8"))
	elif not ok and not over.is_empty() and not String(over.kind) in ["floor", "rail"] and near(over) and not id.begins_with("seed_"): _say("Right-click to take down the %s" % String(over.name).to_lower(), top)
	elif not ok: _say(why, o + Vector2(8, -14))
