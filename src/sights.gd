class_name Sights
## 1.1.3: small set pieces strewn through the open country of every zone, so that there is always something to walk toward and nothing looks
## sown from a bag: a ring of standing stones, a wrecked caravan, a fairy ring, a field of ice spikes, a hanged-lantern graveyard, a
## crystal circle. Each zone has its own. They are not kept anywhere: the land is cut into squares of CELL tiles, and whether a square
## holds one, which, and where in the square, all come from the square's own number, so they are the same in every game and cost nothing.
## World asks at(...) for each tile as it grows a chunk: the prop that stands there, "-" for ground kept clear round a set piece (only
## grass and flowers grow there), or "" for a tile that is nobody's.

const CELL := 30                     # tiles to a square
const ODDS := 62                     # squares in a hundred that hold a set piece
const R := 7                         # the farthest a piece stands from its middle

static func ring(r: float, n: int, ids: Array, turn := 0.0) -> Array:
	var out := []
	for i in n:
		var a := TAU * (float(i) / float(n)) + turn
		out.append([roundi(cos(a) * r), roundi(sin(a) * r * 0.8), String(ids[i % ids.size()])])
	return out

static func strew(ids: Array, spots: Array) -> Array:
	var out := []
	for i in spots.size(): out.append([int(spots[i][0]), int(spots[i][1]), String(ids[i % ids.size()])])
	return out

const A := [[-4, -2], [3, -3], [-2, 3], [4, 2], [0, -4], [-5, 1], [5, -1], [1, 4], [-3, -4], [2, 1], [-1, -1], [3, 4]]      # a loose scatter
const B := [[-2, -1], [2, -1], [0, 2], [-3, 2], [3, 2], [0, -3], [-1, 0], [1, 0]]                                               # a tight knot
static var _sets := {}

static func sets(b: String) -> Array:
	## The set pieces of a zone: each a list of [dx, dy, prop].
	if _sets.has(b): return _sets[b]
	var s := []
	match b:
		"meadow":
			s = [ring(3.6, 7, ["menhir0", "menhir1"]) + [[0, 0, "flower_w"], [1, 0, "flower_b"], [-1, 1, "flower_w"], [0, 1, "flower_y"]],
				[[-3, -2, "tree_blossom0"], [0, -2, "tree_blossom0"], [3, -2, "tree_blossom0"], [-3, 2, "tree_blossom0"], [0, 2, "tree_blossom0"], [3, 2, "tree_blossom0"], [-5, 0, "fence_meadow"], [5, 0, "fence_meadow"], [0, 0, "bench_log"], [1, 4, "apple_crates"]],
				[[-3, -1, "stook"], [-1, -2, "stook"], [1, -1, "stook"], [3, -2, "stook"], [-2, 1, "stook"], [2, 1, "hay_bale"], [0, 3, "scarecrow_post"], [4, 1, "cart"]],
				[[0, 0, "ruin_cottage"], [-4, 1, "ruin_wall"], [4, 2, "well"], [-2, 3, "bush_berry"], [3, -3, "tree_oak1"], [-4, -3, "tree_oak0"], [1, 4, "flower_r"], [2, 4, "flower_r"]],
				ring(4.4, 9, ["tree_oak0", "tree_oak1", "bush_green"]) + [[0, 0, "campfire"], [-2, 1, "bench_log"], [2, 1, "bench_log"]]]
		"forest":
			s = [ring(2.4, 8, ["mushrooms"]) + [[0, 0, "glowshrooms"], [4, -3, "tree_darkoak0"], [-4, -3, "tree_darkoak1"], [0, 5, "fern"]],
				[[-3, 0, "fallen_log"], [2, -2, "fallen_log"], [1, 3, "fallen_log"], [-1, -3, "stump"], [4, 1, "stump"], [-4, 3, "stump"], [0, 1, "mushrooms"], [-2, 2, "fern"], [3, -4, "fern"], [5, 3, "glowshrooms"]],
				[[0, 0, "campfire"], [-3, -1, "log_pile"], [3, -1, "lumber_stack"], [-2, 2, "chop_block"], [2, 2, "saw_bench"], [0, -3, "tree_pine1"], [5, 2, "stump"], [-5, 2, "stump"]],
				ring(3.4, 6, ["menhir1", "menhir0"]) + [[0, 0, "glowshrooms"], [1, 1, "fern"], [-1, -1, "fern"], [5, 4, "tree_darkoak0"], [-5, -4, "tree_darkoak1"]],
				ring(5.0, 11, ["tree_pine0", "tree_pine1", "tree_darkoak0"]) + [[0, 0, "glowshrooms"], [1, 0, "glowshrooms"], [0, 1, "mushrooms"], [-1, 0, "fern"]]]
		"desert":
			s = [strew(["bones", "skull", "bone_pile", "bones", "skull_pole", "bones", "skull", "drygrass"], A),
				ring(3.6, 6, ["tree_palm0"]) + [[0, 0, "well"], [1, 1, "drygrass"], [-1, 1, "bush_dry"], [0, -1, "drygrass"], [2, 0, "water_jars"]],
				[[-3, -2, "pillar_desert"], [3, -2, "pillar_desert"], [-3, 2, "pillar_desert"], [3, 2, "pillar_desert"], [0, 0, "urn"], [1, 0, "urn"], [-5, 0, "ruin_wall"], [0, 4, "bones"], [5, 3, "cactus"]],
				[[0, 0, "wagon"], [-3, 1, "crate"], [3, 1, "barrel"], [-2, -2, "water_jars"], [2, -2, "bones"], [4, -1, "skull"], [-4, 3, "cactus"], [1, 3, "crate"]],
				ring(4.0, 7, ["standing_stone", "rock_sand"]) + [[0, 0, "brazier"], [0, 2, "bones"], [-1, -2, "skull"]]]
		"tundra":
			s = [ring(3.6, 8, ["icespike"]) + [[0, 0, "icespike"], [1, 0, "icespike"], [0, 1, "frostgrass"]],
				[[0, 0, "campfire"], [-3, -1, "sled_tundra"], [3, -1, "hide_line"], [-2, 2, "crate"], [2, 2, "fish_rack"], [0, -3, "tree_snowpine1"], [5, 1, "rock_snow"]],
				[[-4, 0, "cairn"], [0, -1, "cairn"], [4, 0, "cairn"], [-2, 1, "prayer_flags"], [2, 1, "prayer_flags"], [0, 3, "frostgrass"], [-5, -3, "tree_snowpine0"], [5, -3, "tree_snowpine1"]],
				[[0, 0, "ice_hole"], [-2, -1, "fish_rack"], [2, -1, "crate"], [3, 2, "barrel"], [-3, 2, "sled_tundra"], [0, 3, "icespike"], [5, -2, "icespike"]],
				ring(4.6, 10, ["tree_snowpine0", "tree_snowpine1", "rock_snow"]) + [[0, 0, "menhir0"], [1, 1, "bush_frost"], [-1, 1, "bush_frost"]]]
		"swamp":
			s = [[[-3, -1, "grave0"], [-1, -2, "grave1"], [1, -1, "grave0"], [3, -2, "grave_open"], [-2, 2, "grave1"], [2, 2, "grave0"], [0, 0, "lantern_post"], [-5, 0, "tree_snag0"], [5, 1, "tree_snag0"], [0, 4, "reeds"]],
				[[0, 0, "campfire"], [-3, -1, "eel_trap"], [-1, -3, "eel_trap"], [3, -1, "fish_rack"], [2, 2, "barrel"], [-2, 2, "torch"], [4, 3, "reeds_rush"], [-4, 3, "reeds"]],
				ring(2.6, 8, ["mushrooms"]) + [[0, 0, "totem_hex"], [-4, -2, "skull_pole"], [4, -2, "skull_pole"], [0, 4, "bones"], [-5, 2, "tree_snag0"]],
				[[-3, 0, "ruin_wall"], [3, -1, "ruin_wall"], [0, -2, "urn"], [1, 2, "urn"], [-1, 3, "reeds"], [4, 3, "tree_willow0"], [-5, -3, "tree_willow1"], [0, 0, "bones"]],
				ring(4.4, 9, ["tree_willow0", "tree_snag0", "tree_willow1"]) + [[0, 0, "bottle_tree"], [1, 2, "mushrooms"], [-2, 1, "reeds_rush"]]]
		"volcanic":
			s = [strew(["vent", "rock_obsidian", "vent", "bones", "vent", "rock_ash", "vent", "rock_obsidian", "vent", "bones"], A),
				[[0, 0, "slag_heap"], [-3, 1, "slag_heap"], [3, -1, "minecart"], [-2, -2, "anvil_block"], [2, 2, "crate"], [0, 3, "brazier"], [5, 1, "rock_obsidian"]],
				strew(["tree_charred0", "tree_charred0", "tree_charred0", "bones", "tree_charred0", "tree_charred0", "skull", "tree_charred0", "rock_ash"], A),
				ring(3.6, 8, ["rock_obsidian"]) + [[0, 0, "brazier"], [0, 2, "bones"], [-1, -2, "skull"], [2, 0, "bone_pile"]],
				[[-3, -2, "pillar_barrens"], [3, -2, "pillar_barrens"], [0, 0, "bonfire"], [-4, 2, "skull_pole"], [4, 2, "skull_pole"], [0, 4, "vent"], [-2, -4, "vent"]]]
		"crystal":
			s = [ring(3.6, 8, ["crystal_c", "crystal_p"]) + [[0, 0, "crystal_heap"], [1, 1, "flower_glow"], [-1, 1, "flower_glow"], [0, -1, "flower_glow"]],
				strew(["flower_glow", "glowshrooms", "flower_glow", "tree_crystaltree0", "flower_glow", "glowshrooms", "flower_glow", "tree_crystaltree0", "flower_glow", "glowshrooms", "flower_glow", "flower_glow"], A),
				[[0, 0, "dig_pit"], [-3, 0, "spoil_heap"], [3, -1, "minecart"], [2, 2, "crate"], [-2, 2, "lantern_post"], [0, -3, "crystal_heap"], [5, 2, "crystal_c"]],
				[[-3, -2, "tree_crystaltree0"], [3, -2, "tree_crystaltree0"], [-3, 3, "tree_crystaltree0"], [3, 3, "tree_crystaltree0"], [0, 0, "crystal_heap"], [-1, 1, "crystal_p"], [1, -1, "crystal_c"], [0, 4, "flower_glow"]],
				ring(4.6, 12, ["crystal_p", "rock_glim", "crystal_c"]) + ring(2.0, 5, ["flower_glow"]) + [[0, 0, "menhir1"]]]
		"coast":
			s = [strew(["driftwood", "crate", "driftwood", "barrel", "anchor", "shell", "driftwood", "shell", "seagrass", "shell"], A),
				[[0, 0, "campfire"], [-3, -1, "fish_rack"], [3, -1, "fish_rack"], [-2, 2, "barrel"], [2, 2, "crate"], [0, -3, "tree_palm1"], [5, 2, "shell"], [-5, 2, "driftwood"]],
				ring(3.8, 7, ["tree_palm0", "tree_palm1"]) + [[0, 0, "shell"], [1, 1, "seagrass"], [-1, 0, "shell"], [0, -1, "bush_sea"]],
				[[0, 0, "cannon"], [-3, 0, "crate_stack"], [3, 1, "barrel_stack"], [-1, 2, "barrel"], [2, -2, "anchor"], [5, -1, "driftwood"]],
				ring(3.4, 6, ["rock_beach"]) + [[0, 0, "anchor"], [1, 1, "shell"], [-1, 1, "shell"], [0, -1, "driftwood"], [4, 3, "tree_palm0"]]]
		"autumn":
			s = [strew(["pumpkin", "pumpkin", "pumpkin_pile", "pumpkin", "scarecrow_post", "pumpkin", "pumpkin", "pumpkin", "fence_autumn", "pumpkin", "pumpkin", "hay_bale"], A),
				[[0, 0, "cider_press"], [-3, 1, "apple_crates"], [3, 1, "apple_crates"], [-2, -2, "barrel_stack"], [3, -2, "cart"], [0, 3, "barrel"], [-5, -1, "tree_maple0"], [5, 3, "tree_gold0"]],
				[[0, 0, "mill_burnt"], [-4, 2, "stook"], [4, 2, "stook"], [0, 4, "stook"], [-3, -3, "crow_perch"], [4, -3, "tree_autumn0"], [-5, 0, "stump"]],
				ring(4.2, 8, ["tree_maple0", "tree_gold0", "tree_maple1", "tree_autumn0"]) + [[0, 0, "campfire"], [-2, 1, "bench_log"], [2, 1, "bench_log"]],
				ring(3.4, 6, ["menhir0", "menhir1"]) + [[0, 0, "pumpkin_pile"], [1, 1, "grass_russet"], [-1, 1, "grass_russet"], [5, -3, "tree_gold0"]]]
		"fungal":
			s = [[[-3, -1, "spore_bed"], [-1, -1, "spore_bed"], [1, -1, "spore_bed"], [3, -1, "spore_bed"], [-4, 1, "shroom_lamp"], [4, 1, "shroom_lamp"], [0, 2, "cap_basket"], [2, 3, "glowshrooms"]],
				ring(4.4, 7, ["tree_shroomtree0", "tree_shroomtree1"]) + ring(1.6, 5, ["glowshrooms"]) + [[0, 0, "flower_glow"]],
				strew(["glowshrooms", "flower_glow", "glowshrooms", "mushrooms", "flower_glow", "glowshrooms", "flower_glow", "glowshrooms", "fern", "flower_glow", "glowshrooms", "mushrooms"], A),
				[[0, 0, "spore_vat"], [-3, 0, "cap_basket"], [3, -1, "crate"], [-2, 2, "shroom_lamp"], [2, 2, "shroom_lamp"], [0, -3, "tree_shroomtree1"], [5, 2, "mushrooms"]],
				ring(3.2, 10, ["mushrooms", "glowshrooms"]) + [[0, 0, "menhir1"], [5, 3, "tree_shroomtree0"], [-5, -3, "tree_shroomtree1"]]]
		"steppe":
			s = [ring(3.6, 7, ["standing_stone"]) + [[0, 0, "tail_standard"], [1, 1, "drygrass"], [-1, 1, "flower_y"]],
				[[0, 0, "campfire"], [-3, -1, "saddle_rail"], [3, -1, "hide_line"], [-2, 2, "crate"], [2, 2, "tail_standard"], [0, -3, "tree_acacia0"], [5, 2, "drygrass"]],
				[[0, 0, "barrow_mound"], [0, 3, "barrow_slab"], [-4, 2, "cairn"], [4, 2, "cairn"], [-3, -3, "drygrass"], [3, -3, "drygrass"]],
				[[-3, -1, "tree_acacia0"], [3, -2, "tree_acacia0"], [0, 2, "tree_acacia0"], [0, 0, "bench_log"], [-1, 1, "drygrass"], [2, 1, "flower_y"], [-4, 3, "rock_stone"], [4, 3, "grass"]],
				[[-3, -2, "pillar_steppe"], [3, -2, "pillar_steppe"], [-3, 2, "pillar_steppe"], [3, 2, "pillar_steppe"], [0, 0, "brazier"], [0, 4, "cairn"], [5, 0, "standing_stone"]]]
		"barrens":
			s = [strew(["bone_pile", "bones", "skull", "bones", "bone_cart", "bones", "skull", "bone_pile", "bones", "skull", "bones", "bone_pile"], A),
				[[-3, -1, "sword_grave"], [-1, -2, "sword_grave"], [1, -1, "sword_grave"], [3, -2, "sword_grave"], [-2, 2, "grave0"], [2, 2, "grave1"], [0, 0, "sword_grave"], [-5, -3, "crow_perch"], [5, 3, "bones"]],
				[[0, 0, "ruin_keep"], [-5, 2, "ruin_wall"], [5, 2, "ruin_wall"], [-3, 4, "pillar_barrens"], [3, 4, "pillar_barrens"], [0, 5, "bones"]],
				[[-2, 0, "jar_soul"], [0, -1, "jar_soul"], [2, 0, "jar_soul"], [0, 2, "soul_bench"], [-4, -2, "brazier"], [4, -2, "brazier"], [0, 4, "skull"]],
				ring(3.8, 8, ["pillar_barrens", "skull_pole"]) + [[0, 0, "bonfire"], [0, 2, "bone_pile"], [-2, -1, "skull_heap"]]]
	var out := []
	for st in s:                                                      # each as offset -> prop, without anything the game has no picture of
		var d := {}
		for e in st:
			if DB.props.has(String(e[2])) and absi(int(e[0])) <= R and absi(int(e[1])) <= R: d[Vector2i(int(e[0]), int(e[1]))] = String(e[2])
		if d.size() >= 3: out.append(d)
	_sets[b] = out; return out

static var _cell := Vector2i(-99999, 0); static var _cb := ""; static var _mid := Vector2i.ZERO; static var _pat := {}
static func at(b: String, tx: int, ty: int, salt: int) -> String:
	var c := Vector2i(floori(float(tx) / CELL), floori(float(ty) / CELL))
	if c != _cell or b != _cb:
		_cell = c; _cb = b; _pat = {}
		var h := absi(hash([salt, c.x, c.y, 7717])); var all := sets(b)
		if not all.is_empty() and h % 100 < ODDS:
			_mid = c * CELL + Vector2i(R + 1 + (h / 100) % (CELL - 2 * R - 2), R + 1 + (h / 4100) % (CELL - 2 * R - 2)); _pat = all[(h / 170000) % all.size()]
	if _pat.is_empty(): return ""
	var d := Vector2i(tx, ty) - _mid
	if _pat.has(d): return String(_pat[d])
	return "-" if absi(d.x) <= R and absi(d.y) <= R - 1 else ""
