class_name IslePlan
## Each island is laid out by hand on top of its coastline: where the river runs, which road leads to which landmark,
## what stands at the end of it, and where the folk who hunt there have made camp.
## Every offset is in tiles from the island's town. Ground first, then roads, then what stands on it.
##
##   ["patch", x, y, rx, ry, ground]        a stretch of other ground ("land" fills water in)
##   ["lake", x, y, rx, ry, (ground)]       water, or lava on the volcano; "ice" freezes it over
##   ["river", [[x, y], ...], width, (ground)]
##   ["road", [[x, y], ...]]                a road; where it meets water it becomes a bridge
##   ["set", prop, x, y, name]              a landmark, marked on the chart once found
##   ["sight", name, x, y]                  a named place with nothing built on it
##   ["one", prop, x, y] / ["wet", prop, x, y]     a single piece, on land / standing in water
##   ["ring", prop, x, y, rx, ry, n]        n pieces in a ring
##   ["field", prop, x, y, cols, rows, dx, dy]     pieces in rows
##   ["row", prop, x0, y0, x1, y1, n, off, ("wet")]      n pieces along a line; off > 0 puts them down both sides
##   ["scatter", prop, x, y, rx, ry, n]     n pieces strewn about, keeping off roads and out of clearings
##   ["hold", x, y, 1]                      the camp of the zone's folk, built round the mouth of their dungeon (one to an island; a "hold" without the 1 is an outpost from before 0.32.0, and is no longer built)
##   ["vein", x, y, r, n]                   a lode of rare material: which one depends on how dangerous the island is

const HOLDS := {"meadow": "Goblin Camp", "forest": "Satyr Grove", "desert": "Jackal Camp", "tundra": "Troll Camp", "swamp": "Mire Huts", "volcanic": "Imp Shrine",
	"crystal": "Dwarf Diggings", "coast": "Pirate Cove", "autumn": "Strawmen's Field", "fungal": "Spore Camp", "steppe": "Centaur Yurts", "barrens": "Pickers' Camp"}
## The camp at the mouth of each zone's dungeon: the ground it is trodden to, and what stands in it. Places are in tiles from the fire in the middle; the mouth is at the
## back (0, -8), the gate in the palisade to the front (0, 9), and the way between them is kept clear. No two zones' camps are furnished alike.
const CAMPS := {
	"meadow": {"ground": "soil", "bits": [["tent_meadow", -6, -3], ["tent_meadow", 6, -3], ["tent_meadow", -7, 3], ["banner_meadow", -4, -6], ["banner_meadow", 4, -6], ["cage", 7, 3], ["crate", -3, 4], ["crate", -4, 5], ["barrel", 4, 5], ["hay_bale", 8, 0], ["hay_bale", 9, 1], ["dummy", -9, 0]]},
	"forest": {"ground": "soil", "bits": [["tent_forest", -6, -3], ["tent_forest", 6, -2], ["skull_pole", -4, -6], ["skull_pole", 4, -6], ["skull_pole", -3, 6], ["skull_pole", 3, 6], ["fallen_log", -7, 3], ["stump", 6, 3], ["stump", 8, 1], ["glowshrooms", -9, 0], ["glowshrooms", 9, -1], ["glowshrooms", -5, 5], ["cage", 6, 5], ["banner_forest", -8, -2]]},
	"desert": {"ground": "sand", "bits": [["tent_desert", -6, -3], ["tent_desert", 6, -3], ["tent_desert", -7, 3], ["urn", 4, 4], ["urn", 5, 5], ["urn", -3, 5], ["skull_pole", -3, 7], ["skull_pole", 3, 7], ["bones", 3, 2], ["bones", -5, 1], ["skull", 7, 1], ["banner_desert", -4, -6], ["banner_desert", 4, -6], ["crate", 8, 3]]},
	"tundra": {"ground": "path", "bits": [["tent_tundra", -6, -3], ["tent_tundra", 6, -3], ["cairn", -4, -6], ["cairn", 4, -6], ["bone_pile", -7, 3], ["bone_pile", 6, 4], ["icespike", -9, 0], ["icespike", 9, 0], ["icespike", -8, 4], ["icespike", 8, -4], ["banner_tundra", -9, -2], ["cage", 8, 2], ["skull", 3, 3], ["bones", -3, 2]]},
	"swamp": {"ground": "bridge", "bits": [["tent_swamp", -6, -3], ["tent_swamp", 6, -3], ["tent_swamp", -7, 3], ["lantern_post", -4, -6], ["lantern_post", 4, -6], ["lantern_post", -3, 7], ["lantern_post", 3, 7], ["rowboat", 7, 4], ["barrel", -3, 4], ["barrel", -4, 5], ["reeds", -9, 1], ["reeds", 9, -1], ["reeds", -8, -4], ["reeds", 8, 5], ["cage", 8, 1], ["banner_swamp", -9, -2]]},
	"volcanic": {"ground": "ruin_floor", "bits": [["tent_volcanic", -6, -3], ["tent_volcanic", 6, -3], ["torch", -2, -2], ["torch", 2, -2], ["torch", -2, 2], ["torch", 2, 2], ["vent", -6, 4], ["vent", 6, 4], ["skull_pole", -4, -6], ["skull_pole", 4, -6], ["banner_volcanic", -9, 0], ["banner_volcanic", 9, 0], ["urn", -4, 5], ["urn", 4, 5], ["rock_obsidian", -8, 3], ["rock_obsidian", 8, -3]]},
	"crystal": {"ground": "cave_floor", "bits": [["tent_crystal", -6, -3], ["tent_crystal", 6, -3], ["minecart", -7, 3], ["minecart", -5, 4], ["crystal_p", -9, -1], ["crystal_c", 9, -1], ["crystal_c", -8, 5], ["lamp", -4, -6], ["lamp", 4, -6], ["lamp", 3, 6], ["crate", 6, 3], ["crate", 7, 4], ["crate", 5, 5], ["banner_crystal", 8, 1], ["ore_adamant", 9, -3]]},
	"coast": {"ground": "sand", "bits": [["tent_coast", -6, -3], ["tent_coast", 6, -3], ["barrel", 5, 3], ["barrel", 6, 4], ["barrel", 7, 3], ["barrel", -3, 5], ["crate", -6, 3], ["crate", -7, 4], ["crate", -5, 4], ["rowboat", -8, 0], ["lantern_post", -4, -6], ["lantern_post", 4, -6], ["cage", 8, 0], ["driftwood", 3, 5], ["driftwood", -2, 3], ["banner_coast", 9, -3]]},
	"autumn": {"ground": "soil", "bits": [["tent_autumn", -6, -3], ["tent_autumn", 6, -3], ["scarecrow_post", -9, 0], ["scarecrow_post", 9, 0], ["scarecrow_post", -4, 6], ["scarecrow_post", 4, 6], ["hay_bale", -6, 3], ["hay_bale", -7, 4], ["hay_bale", 6, 3], ["hay_bale", 7, 2], ["pumpkin", -3, 2], ["pumpkin", 3, 2], ["pumpkin", 8, 4], ["pumpkin", -9, 3], ["pumpkin", 5, 5], ["banner_autumn", -4, -6], ["banner_autumn", 4, -6]]},
	"fungal": {"ground": "soil", "bits": [["tent_fungal", -6, -3], ["tent_fungal", 6, -3], ["glowshrooms", -3, 3], ["glowshrooms", 4, 4], ["glowshrooms", -8, 2], ["glowshrooms", 8, 3], ["glowshrooms", -5, 6], ["glowshrooms", 6, -5], ["mushrooms", 3, 2], ["mushrooms", -4, 5], ["mushrooms", 7, 1], ["tree_shroomtree0", -9, -1], ["tree_shroomtree1", 9, -1], ["banner_fungal", -4, -6], ["banner_fungal", 4, -6], ["cage", 7, 5], ["stump", -6, 4]]},
	"steppe": {"ground": "soil", "bits": [["tent_steppe", -6, -3], ["tent_steppe", 6, -3], ["tent_steppe", -7, 3], ["prayer_flags", 0, 7], ["skull_pole", -4, -6], ["skull_pole", 4, -6], ["cairn", 8, 2], ["crate", -3, 5], ["dummy", 6, 4], ["banner_steppe", -9, 0], ["banner_steppe", 9, -1]]},
	"barrens": {"ground": "soil", "bits": [["tent_barrens", -6, -3], ["tent_barrens", 6, -3], ["bone_pile", -7, 3], ["bone_pile", -5, 5], ["bone_pile", 6, 4], ["grave0", 8, -1], ["grave1", 9, 1], ["grave0", 8, 3], ["grave1", -9, -1], ["grave0", -9, 1], ["sword_grave", -3, 6], ["sword_grave", 3, 6], ["skull_pole", -4, -6], ["skull_pole", 4, -6], ["banner_barrens", -8, -3], ["cage", 4, 2]]},
}
const ARCH := {"lm_moss_arch": [-2, 2], "lm_sand_arch": [-3, 3], "lm_ice_arch": [-3, 3]}      # you walk through these: only the legs are solid
const VEIN := ["", "", "gilt", "gilt", "prism", "prism", "moon", "moon", "star", "star"]      # (until 0.80.0: by the island's danger level)
const VEIN_REGION := ["gilt", "prism", "moon", "star"]      # 0.80.0: one rare material to a region, in its ore veins
const VEIN_ITEM := {"gilt": "gilt_leaf", "prism": "prism_glass", "moon": "moonsilver", "star": "starglass"}

static var PLANS: Dictionary = PlanScale.plans(DRAWN)      # the plans below, at the size the zones are built (PlanScale)
const DRAWN := {
	# Greenmeadow: a river valley of farms. The mill east over the bridge, the Elder Oak north across the water.
	"meadow": [
		["patch", 90, -10, 13, 8, "soil"], ["lake", -74, -12, 9, 6],
		["river", [[-130, -74], [-70, -50], [-30, -54], [8, -42], [34, -14], [40, 22], [70, 46], [130, 72]], 2.2],
		["road", [[9, 1], [30, 2], [54, -8], [78, -24]]], ["road", [[0, -7], [-8, -30], [-16, -62], [-30, -84]]], ["road", [[-8, 4], [-30, 22], [-56, 40]]], ["road", [[2, 8], [8, 40], [22, 70]]],
		["set", "lm_windmill", 80, -28, "The Old Mill"], ["one", "d_sacks", 84, -26], ["one", "d_millstone", 75, -26], ["one", "d_cart", 87, -24], ["one", "d_signpost", 77, -22], ["cache", 87, -25, 2], ["field", "hay_bale", 82, -14, 5, 3, 4, 3], ["one", "scarecrow_post", 98, -6],
		["set", "lm_elder_oak", -32, -90, "The Elder Oak"], ["one", "d_bench", -26, -86], ["one", "cairn", -39, -87], ["one", "lantern_post", -24, -89], ["cache", -25, -87, 2], ["ring", ["flower_w", "flower_y"], -32, -89, 7, 5, 18], ["ring", ["flower_r", "flower_b"], -32, -89, 11, 8, 26],
		["row", "hay_bale", -74, 52, -52, 52, 4, 0], ["sight", "Berryfield Farm", -62, 54],
		["scatter", ["reeds", "flower_b"], -74, -12, 12, 9, 16], ["sight", "Dewpond", -74, -4], ["sight", "Miller's Bridge", 34, 2],
		["hold", 24, 78, 1], ["hold", -94, -24], ["hold", 102, 22], ["vein", -96, 56, 7, 5], ["vein", 58, -92, 7, 5]],
	# Thornwood: thickets with clearings between. The Hollow King in the north-west grove, the old road through the Mossgate to the ruin.
	"forest": [
		["patch", 72, -88, 9, 6, "ruin_floor"], ["lake", -50, 32, 12, 8],
		["road", [[9, -1], [36, -20], [64, -46], [72, -84]]], ["road", [[-8, -4], [-36, -30], [-62, -50]]], ["road", [[-6, 6], [-28, 22], [-40, 28]]], ["road", [[2, 8], [12, 44], [34, 70]]],
		["set", "lm_hollow_tree", -68, -58, "The Hollow King"], ["one", "skull", -63, -55], ["one", "bones", -61, -53], ["one", "d_signpost", -63, -50], ["cache", -61, -55, 2], ["ring", "glowshrooms", -68, -56, 8, 6, 14], ["row", "fallen_log", -90, -40, -50, -36, 3, 0],
		["set", "lm_moss_arch", 64, -47, "The Mossgate"], ["one", "d_column", 58, -46], ["one", "d_column", 70, -46], ["one", "d_column_fallen", 72, -42], ["one", "d_column_fallen", 55, -41], ["cache", 71, -44, 2], ["ring", "standing_stone", 72, -88, 6, 4, 7], ["sight", "The Old Ring", 72, -84],
		["scatter", ["tree_darkoak0", "tree_darkoak1", "tree_pine0"], -84, -70, 22, 16, 46], ["scatter", ["tree_darkoak0", "tree_darkoak1"], 84, -30, 16, 18, 40],
		["scatter", ["tree_pine0", "tree_pine1", "tree_darkoak1"], 70, 56, 20, 16, 44], ["scatter", ["tree_darkoak0", "tree_pine1"], -84, 48, 18, 18, 40],
		["scatter", ["rock_moss", "fern"], 72, -88, 12, 9, 14], ["scatter", "fallen_log", 0, 0, 110, 110, 12], ["scatter", ["reeds", "fern"], -50, 32, 15, 11, 16],
		["hold", 38, 80, 1], ["hold", -98, 10], ["hold", 96, 24], ["vein", 96, -66, 7, 5], ["vein", -30, 98, 7, 5]],
	# Sunscar Dunes: an oasis, the Sun Road with its obelisks, a leviathan's bones in the sand.
	"desert": [
		["patch", -52, -36, 17, 13, "meadow"], ["patch", 64, -56, 16, 9, "sand"], ["patch", -20, -80, 30, 6, "sand"], ["patch", 30, 60, 34, 6, "sand"], ["patch", -90, -30, 8, 26, "sand"],
		["lake", -52, -36, 10, 7],
		["road", [[9, 1], [40, 6], [76, 10], [106, 24]]], ["road", [[-4, 8], [-18, 40], [-30, 68], [-44, 98]]], ["road", [[-8, -3], [-30, -20], [-40, -28]]], ["road", [[4, -8], [30, -36], [54, -50]]],
		["ring", "tree_palm0", -52, -36, 14, 10, 11], ["sight", "Palm Well", -52, -26],
		["set", "lm_ribcage", 62, -56, "The Sand Leviathan"], ["one", "d_tent", 52, -51], ["one", "d_scaffold", 69, -53], ["one", "d_crates", 56, -48], ["one", "d_campfire", 49, -48], ["one", "d_signpost", 62, -46], ["cache", 69, -53, 2],
		["row", ["lm_obelisk", "lm_obelisk", "lm_obelisk_broken"], 46, 8, 100, 22, 5, 4], ["sight", "The Sun Road", 74, 11],
		["set", "lm_sand_arch", -30, 69, "The Wind Arch"], ["one", "cairn", -37, 72], ["one", "cairn", -23, 72], ["one", "bones", -26, 75], ["cache", -23, 72, 2],
		["scatter", ["reeds", "bush_green", "flower_y"], -52, -36, 15, 11, 20], ["scatter", ["bones", "skull"], 62, -56, 16, 9, 16],
		["scatter", "cactus", 30, 60, 30, 8, 16], ["scatter", ["rock_sand", "rock_red"], -20, -80, 26, 6, 14],
		["hold", -98, 24, 1], ["hold", 20, -96], ["hold", 76, 74], ["vein", 108, -40, 7, 5], ["vein", -78, -84, 7, 5]],
	# Frostreach: a frozen lake with a ship locked in it, and a frozen river you can walk down to the sea.
	"tundra": [
		["lake", 58, -46, 30, 19, "ice"], ["lake", -72, 42, 6, 4], ["river", [[62, -28], [70, 8], [56, 44], [62, 96], [66, 130]], 2.0, "ice"],
		["road", [[-8, -4], [-34, -28], [-60, -48], [-84, -76]]], ["road", [[9, -2], [26, -20], [36, -34]]], ["road", [[-6, 6], [-40, 26], [-64, 38]]], ["road", [[0, 8], [-8, 44], [-20, 74]]],
		["set", "lm_frozen_ship", 58, -42, "The Icebound Ship"], ["one", "d_tent", 38, -33], ["one", "d_campfire", 42, -30], ["one", "barrel", 37, -29], ["one", "d_crates", 46, -29], ["cache", 65, -39, 2], ["set", "lm_ice_arch", -60, -49, "The Frost Gate"], ["one", "d_column", -66, -48], ["one", "d_column", -54, -48], ["one", "cairn", -60, -42], ["cache", -53, -46, 2],
		["row", "cairn", 12, -6, 34, -32, 4, 3], ["ring", "rock_snow", -72, 42, 9, 7, 10], ["sight", "The Warm Pool", -72, 48],
		["scatter", "icespike", 58, -46, 34, 22, 26], ["scatter", ["tree_snowpine0", "tree_snowpine1"], -30, -90, 24, 12, 40],
		["hold", -22, 84, 1], ["hold", 102, 32], ["hold", -102, -10], ["vein", 10, -98, 7, 5], ["vein", 96, -66, 7, 5]],
	# Mirefen: black water crossed on boardwalks, with huts on stilts standing in it.
	"swamp": [
		["lake", 42, 30, 34, 21], ["lake", -56, -38, 9, 6], ["patch", 42, 30, 5, 4, "land"], ["patch", 62, 41, 4, 3, "land"], ["patch", 24, 19, 4, 3, "land"],
		["road", [[9, 2], [24, 18], [42, 30], [60, 42], [84, 52]]], ["road", [[42, 30], [48, 8], [62, -16]]], ["road", [[-8, -4], [-34, -22], [-52, -29]]], ["road", [[0, -8], [2, -44], [0, -72]]],
		["wet", "lm_stilt_hut", 30, 40], ["wet", "lm_stilt_hut", 54, 22], ["wet", "lm_stilt_hut", 68, 50], ["wet", "lm_stilt_hut", 30, 12], ["sight", "Reedmoor Stilts", 42, 32],
		["row", "lantern_post", 16, 12, 80, 52, 5, 3, "wet"], ["wet", "rowboat", 46, 42], ["wet", "rowboat", 38, 14],
		["set", "lm_sunken_head", -56, -29, "The Drowned King"], ["one", "lantern_post", -62, -24], ["one", "d_column_fallen", -49, -24], ["one", "d_signpost", -59, -21], ["cache", -49, -26, 2],
		["scatter", "tree_willow0", -44, 52, 20, 16, 34], ["scatter", "reeds", -56, -38, 13, 10, 18], ["scatter", ["reeds", "bush_swamp"], 42, 30, 40, 26, 40],
		["hold", 0, -82, 1], ["hold", -100, -30], ["hold", 100, -34], ["vein", 84, 84, 7, 5], ["vein", -84, 72, 7, 5]],
	# Emberfall: a caldera of open lava, a river of it running to the sea, and the altar where the cult feeds the mountain.
	"volcanic": [
		["patch", 60, -64, 11, 8, "ruin_floor"], ["lake", -52, -52, 20, 13],
		["river", [[-36, -44], [-10, -30], [20, -36], [50, -18], [64, 12], [92, 30], [140, 46]], 1.8],
		["road", [[8, -4], [30, -40], [58, -60]]], ["road", [[-8, -4], [-26, -22], [-34, -32]]], ["road", [[9, 2], [40, 20], [80, 8], [100, -8]]], ["road", [[0, 8], [-4, 44], [-10, 74]]],
		["set", "lm_altar", 60, -64, "The Ember Altar"], ["one", "d_tent", 49, -60], ["one", "d_tent", 71, -60], ["one", "skull_pole", 60, -55], ["cache", 67, -61, 2], ["ring", "torch", 60, -63, 9, 6, 6],
		["set", "lm_obsidian_spire", -88, -50, "The Black Spires"], ["one", "bones", -83, -46], ["one", "skull", -92, -45], ["cache", -81, -47, 2], ["one", "lm_obsidian_spire", -18, -60], ["one", "lm_obsidian_spire", -52, -76], ["ring", "rock_obsidian", -52, -52, 27, 19, 22],
		["scatter", "tree_charred0", 44, 62, 22, 16, 40], ["scatter", "vent", -62, 40, 14, 10, 12],
		["hold", -10, 84, 1], ["hold", 104, -12], ["hold", -104, 12], ["vein", 88, 70, 7, 5], ["vein", -10, -98, 7, 5]],
	# Glimmer Highlands: the Heartshard standing in its geode, and the mine the cutters have driven into the hill.
	"crystal": [
		["patch", 50, -50, 17, 12, "cave_floor"], ["lake", -30, 62, 16, 10],
		["road", [[9, -2], [30, -26], [42, -40]]], ["road", [[-9, -2], [-34, -14], [-58, -27]]], ["road", [[-4, 8], [-16, 36], [-24, 46]]], ["road", [[8, 4], [40, 30], [64, 46]]],
		["set", "lm_great_crystal", 50, -49, "The Heartshard"], ["one", "d_tent", 62, -43], ["one", "d_crates", 58, -40], ["one", "d_scaffold", 40, -47], ["one", "d_campfire", 65, -40], ["cache", 57, -46, 2], ["ring", ["crystal_c", "crystal_p"], 50, -50, 15, 10, 18], ["ring", "flower_glow", 50, -49, 8, 5, 12],
		["set", "lm_mine", -64, -31, "The Cutters' Mine"], ["one", "d_crates", -56, -28], ["one", "d_sacks", -54, -25], ["one", "d_cart", -72, -27], ["one", "lantern_post", -58, -30], ["cache", -57, -28, 2], ["row", "minecart", -54, -21, -26, -7, 3, 0],
		["ring", "tree_crystaltree0", -30, 62, 20, 14, 12], ["sight", "The Mirror", -30, 76], ["row", ["crystal_p", "crystal_c"], 14, -10, 38, -38, 5, 3],
		["scatter", ["ore_adamant", "rock_glim"], -64, -34, 14, 9, 14],
		["hold", 70, 52, 1], ["hold", -100, 40], ["hold", 0, -100], ["vein", 104, -10, 7, 5], ["vein", -80, -84, 7, 5]],
	# Saltwind Coast: a lighthouse on the point, a wreck on the beach, a lagoon, and the pirates' pier.
	"coast": [
		["patch", -56, 44, 28, 19, "sand"], ["patch", 70, 62, 18, 11, "sand"], ["patch", 84, -68, 6, 5, "ruin_floor"],
		["lake", -56, 44, 21, 13], ["lake", -20, -106, 15, 8], ["lake", 30, 22, 3, 2], ["lake", 38, 30, 2, 2], ["lake", 24, 32, 2, 3], ["lake", 40, 18, 2, 2],
		["road", [[9, -2], [40, -30], [70, -56], [83, -66]]], ["road", [[8, 4], [40, 34], [62, 54]]], ["road", [[-2, -8], [-14, -50], [-20, -84], [-20, -107]]], ["road", [[-8, 4], [-24, 18], [-32, 26]]],
		["set", "lm_lighthouse", 84, -69, "Gullrest Light"], ["one", "d_netrack", 77, -66], ["one", "barrel", 90, -66], ["one", "d_bench", 80, -63], ["cache", 91, -66, 2], ["ring", "rock_beach", 84, -68, 8, 6, 9],
		["set", "lm_shipwreck", 70, 60, "The Wreck of the Marigold"], ["one", "d_crates", 81, 64], ["one", "d_netrack", 58, 63], ["cache", 77, 63, 2],
		["ring", "tree_palm0", -56, 44, 25, 17, 14], ["wet", "rowboat", -50, 40], ["sight", "The Lagoon", -56, 60], ["wet", "rowboat", -25, -104], ["wet", "rowboat", -15, -108], ["sight", "The Tide Pools", 32, 26],
		["scatter", ["driftwood", "crate", "barrel", "shell"], 70, 62, 17, 10, 18], ["scatter", ["shell", "seagrass"], 32, 26, 12, 10, 16],
		["hold", -20, -78, 1], ["hold", 104, 12], ["hold", -104, -10], ["vein", 10, 104, 7, 5], ["vein", -90, -64, 7, 5]],
	# Emberleaf Vale: a roofless chapel and its graves, an orchard in rows, a pumpkin patch, and the river between them.
	"autumn": [
		["patch", 60, 42, 15, 10, "soil"], ["patch", -58, -38, 13, 7, "path"],
		["river", [[-130, 26], [-70, 36], [-30, 50], [10, 60], [50, 86], [84, 130]], 2.0],
		["road", [[-8, -4], [-30, -22], [-52, -36]]], ["road", [[0, 8], [-4, 40], [-10, 70], [-22, 96]]], ["road", [[9, 2], [34, 22], [48, 34]]], ["road", [[6, -8], [30, -30], [46, -44]]],
		["set", "lm_chapel", -58, -52, "The Roofless Chapel"], ["one", "d_column_fallen", -49, -50], ["one", "d_column", -67, -51], ["one", "d_bench", -58, -47], ["cache", -51, -49, 2], ["field", ["grave0", "grave1"], -68, -42, 7, 3, 3, 3], ["row", "lantern_post", -72, -32, -44, -32, 3, 0],
		["field", ["tree_maple0", "tree_maple1", "tree_gold0"], 50, -64, 6, 4, 5, 5], ["sight", "The Old Orchard", 62, -44],
		["field", "pumpkin", 50, 36, 8, 5, 3, 3], ["one", "scarecrow_post", 62, 35], ["one", "scarecrow_post", 71, 47], ["row", "hay_bale", 48, 53, 72, 53, 4, 0], ["sight", "The Pumpkin Patch", 60, 55],
		["hold", 98, 0, 1], ["hold", -100, -10], ["hold", -26, 102], ["vein", 30, -100, 7, 5], ["vein", -100, 62, 7, 5]],
	# Sporehollow: the Grandfather Cap in its ring of lesser ones, pools that glow, and a shrine the spores have taken.
	"fungal": [
		["patch", 60, 56, 9, 6, "ruin_floor"], ["lake", 44, -44, 6, 4], ["lake", 58, -36, 5, 4], ["lake", 50, -56, 4, 3], ["lake", 66, -50, 4, 3], ["lake", 36, -32, 3, 3],
		["road", [[-8, -4], [-30, -30], [-44, -46]]], ["road", [[9, -2], [28, -22], [38, -30]]], ["road", [[8, 4], [36, 32], [56, 50]]], ["road", [[0, -8], [2, -50], [0, -80]]],
		["set", "lm_giant_cap", -50, -56, "The Grandfather Cap"], ["one", "d_bench", -44, -52], ["one", "lantern_post", -56, -53], ["cache", -43, -53, 2], ["ring", "glowshrooms", -50, -55, 9, 7, 18], ["ring", ["tree_shroomtree0", "tree_shroomtree1"], -50, -56, 19, 15, 11],
		["sight", "The Glimmer Pools", 50, -42],
		["set", "lm_spore_shrine", 60, 55, "The Spore Shrine"], ["one", "d_column_fallen", 52, 58], ["one", "d_column", 68, 56], ["cache", 67, 58, 2], ["ring", "mushrooms", 44, 70, 5, 4, 12], ["ring", "mushrooms", 78, 66, 5, 4, 12], ["ring", "glowshrooms", 62, 74, 4, 3, 10],
		["scatter", ["glowshrooms", "flower_glow"], 50, -44, 22, 18, 30], ["scatter", ["tree_shroomtree1", "tree_shroomtree0"], -62, 50, 22, 18, 44],
		["hold", 0, -92, 1], ["hold", 104, 0], ["hold", -102, 2], ["vein", 88, -76, 7, 5], ["vein", -70, 90, 7, 5]],
	# Stormcrag: a ring of standing stones on the high plain, a scorched hill the lightning keeps finding, flags along the road.
	"steppe": [
		["patch", 56, -50, 17, 13, "meadow"], ["patch", -64, -50, 16, 11, "volcanic"], ["patch", 62, 52, 26, 7, "barrens"], ["lake", -40, 52, 10, 7],
		["road", [[8, -3], [30, -24], [44, -38]]], ["road", [[-8, -4], [-32, -26], [-50, -40]]], ["road", [[-5, 7], [-22, 30], [-30, 42]]], ["road", [[2, 8], [2, 50], [0, 80]]],
		["set", "lm_dolmen", 56, -49, "The Stone Ring"], ["one", "d_signpost", 50, -41], ["one", "d_campfire", 56, -43], ["cache", 63, -46, 2], ["ring", ["menhir0", "menhir1"], 56, -50, 13, 10, 12], ["row", "prayer_flags", 14, -10, 38, -34, 3, 4],
		["set", "lm_storm_spire", -62, -56, "The Burn"], ["one", "bones", -58, -51], ["cache", -55, -53, 2], ["one", "lm_storm_spire", -76, -44], ["one", "lm_storm_spire", -54, -44],
		["row", "rock_red", 40, 50, 84, 54, 8, 0], ["sight", "Red Ridge", 62, 56], ["sight", "The Watering Hole", -40, 61],
		["scatter", ["tree_charred0", "rock_ash"], -64, -50, 15, 10, 12], ["scatter", ["rock_red", "drygrass"], 62, 52, 24, 6, 16], ["scatter", ["reeds", "tree_acacia0"], -40, 52, 15, 11, 14],
		["hold", 0, 90, 1], ["hold", 102, 10], ["hold", -104, 0], ["vein", 96, -68, 7, 5], ["vein", -90, 70, 7, 5]],
	# The Bone Barrens: where a titan fell, where an army made its last stand, and the gate the pickers built from both.
	"barrens": [
		["patch", 60, -60, 22, 13, "desert"], ["patch", -60, -34, 16, 10, "cave_floor"], ["patch", -50, 60, 9, 6, "ruin_floor"],
		["road", [[8, -4], [30, -30], [44, -46]]], ["road", [[-6, 6], [-28, 34], [-48, 58]]], ["road", [[-8, -3], [-30, -20], [-44, -28]]], ["road", [[0, -8], [2, -50], [0, -80]]],
		["set", "lm_titan_skull", 52, -54, "The Titan"], ["one", "d_scaffold", 61, -52], ["one", "d_crates", 42, -50], ["one", "d_tent", 39, -46], ["one", "d_campfire", 44, -45], ["cache", 59, -51, 2], ["one", "lm_bone_ribs", 74, -66],
		["sight", "The Last Stand", -60, -24], ["set", "lm_ossuary_gate", -50, 58, "The Ossuary Gate"], ["one", "d_crates", -41, 61], ["one", "d_campfire", -58, 63], ["cache", -43, 61, 2], ["row", "skull_pole", -12, 14, -40, 48, 4, 3],
		["scatter", ["bone_pile", "bones", "skull"], 62, -60, 22, 12, 20], ["scatter", "sword_grave", -60, -34, 15, 9, 44], ["scatter", "tree_dead0", 60, 50, 24, 18, 34],
		["hold", 0, -92, 1], ["hold", 100, -4], ["hold", -104, 4], ["vein", 84, 80, 7, 5], ["vein", -84, -80, 7, 5]],
}

static var cur := ""            # the feature being laid, and what was arranged on purpose but could not be set down (a zone's builder reads this: tests)
static var misses: Array = []
static var arranged: Array = []      # the tiles of everything solid that was arranged on purpose (not strewn, not a camp's own fence)
static func lay(w: World, b: String, part := -1) -> void:
	## A zone's old heart: its plan is drawn in tiles from the crossroads in the middle of it. part 0: the ground; part 1: what is set down on it
	## (0.88.0: the roads are laid between the two, RoadNet). The ground takes nothing from the rng, so each part starts it afresh.
	var rng := RandomNumberGenerator.new(); rng.seed = hash([int(World.LAND_SEED), b, 77])
	lay_feats(w, b, PLANS[b], w.centers[b], rng, [0] if part == 0 else ([1, 2] if part == 1 else [0, 1, 2]))
	if part == 0: return
	_crossroads(w, b)
	_pigments(w, b, w.centers[b], rng)                              # last of all: what the inks are ground from, wherever there is room left

static func lay_feats(w: World, b: String, feats: Array, c: Vector2i, rng: RandomNumberGenerator, stages := [0, 1, 2]) -> void:
	## Lays a list of features. Every place in the list is counted in tiles from c: a zone's heart for its old plan, the zone's north-west corner for the
	## country round it (ZonePlan). What is hand-built does not turn on the save's seed: the same game for everybody.
	var liquid := "lava" if b == "volcanic" else "water"; var zi := maxi(0, w.order.find(b))
	var K: float = World.PLAN_K
	var at := func(x, y) -> Vector2i: return c + Vector2i(roundi(x), roundi(y))
	var sc := func(_x, _y) -> float: return 1.0
	if stages.has(0):
		for f in feats:                                              # 0.99.1: where the villages will be, before any of the zone is laid
			if String(f[0]) != "post": continue
			var V := Outpost.village(String(f[1]))
			if not V.is_empty(): w.village_rects.append(Rect2(Vector2(at.call(f[2], f[3])) - Vector2(int(V.w) / 2, int(V.h) / 2), Vector2(int(V.w), int(V.h))))
	for stage in stages:                                           # the ground first (water, rock, yards), then what is arranged on it, then what is merely strewn about, which fits round the rest
		# (0.88.0: the trails out from statues and lairs, cut before any rock since 0.67.0, are RoadNet's footpaths now)
		var strewn: bool = stage == 2
		for f in feats:
			var k: String = f[0]
			if (k in ["scatter", "wood", "strew", "grove"]) != strewn: continue
			if k == "post":                                             # 0.97.0: an outpost: its yard with the ground, what stands in it with what is arranged
				if stage == 0: Outpost.ground(w, b, String(f[1]), at.call(f[2], f[3]))
				elif stage == 1: Outpost.build(w, b, String(f[1]), at.call(f[2], f[3]), rng)
				continue
			if not strewn and (k in ["one", "wet", "ring", "field", "row"]) != (stage == 1): continue
			cur = "%s %s %s" % [b, k, str(f[1]).left(28)]
			var loose := 3 if k in ["strew", "grove"] else 0          # "strew" and "grove": a scatter and a wood that are meant for a clearing
			match k:
				"cliff":                                                # a wall of rock along a line of points; leave a gap between two cliffs for a way through
					for i in f[1].size() - 1: w.plan_rock(Vector2(c) + Vector2(f[1][i][0], f[1][i][1]), Vector2(c) + Vector2(f[1][i + 1][0], f[1][i + 1][1]), float(f[2]), zi)
				"bay": w.plan_ell(at.call(f[1], f[2]), f[3], f[4], liquid)      # the sea let in: the same as a lake, named for where it is
				"clear": w.plan_clear(at.call(f[1], f[2]), int(f[3]), int(f[4]))      # open ground: nothing grows here by chance
				"track": RoadNet.drawn(w, b, c, f[1], 0.8, false)     # 0.88.0: a footpath drawn by hand is RoadNet's to lay, unless it runs out into the water (a jetty)
				"boards": RoadNet.drawn(w, b, c, f[1], 1.6, true)     # a walk laid out over water: as wide as a road, so nobody has to tiptoe
				"haunt":                                                # a hunting ground: [x, y, r, {what hunts here}]
					var hd: Dictionary = (f[4] as Dictionary).duplicate(); var hp: Vector2i = at.call(f[1], f[2]); hd["pos"] = Vector2(hp.x * 16 + 8, hp.y * 16 + 8); hd["r"] = float(f[3]) * 16.0; hd["biome"] = b; w.haunts.append(hd)
				"rare":                                                 # a named beast with a lair of its own: [name, species, x, y]
					var rt: Vector2i = at.call(f[3], f[4]); var great := BossBook.lair(b, str(f[1])) != ""
					if great: _lair(w, b, rt)                                    # 1.7.0: a great beast's lair is a place to fight in
					else: w.plan_ell(rt, 5, 4, "land"); w.plan_clear(rt, 4, 3)
					w.plan_pois.append({"kind": "rare", "tx": rt.x, "ty": rt.y, "biome": b, "slot": -1, "name": str(f[1]) if not great else String(BossBook.ALL[BossBook.lair(b, str(f[1]))].name), "lair": str(f[1]), "sp": str(f[2])})
				"cache":                                                # a chest hidden on purpose: [x, y, how good (1 to 3)]
					var ct: Vector2i = at.call(f[1], f[2]); w.plan_clear(ct, 1, 1)
					w.plan_pois.append({"kind": "chest", "tx": ct.x, "ty": ct.y, "biome": b, "slot": -1, "cache": int(f[3])})
				"grotto":                                               # the hidden mouth of a secret cave: [x, y, name, shape (0 to 3)]. A knuckle of rock stands behind it
					var gt: Vector2i = at.call(f[1], f[2]); var gs: int = Grotto.FIRST_SLOT + w.grottos
					if gs <= Grotto.LAST_SLOT:
						w.grottos += 1; w.plan_rock(Vector2(gt.x - 3, gt.y - 5), Vector2(gt.x + 3, gt.y - 5), 2.3, zi)
						w.plan_ell(gt + Vector2i(0, 2), 5, 3, "land"); w.plan_clear(gt + Vector2i(0, 1), 5, 4)
						w.plan_pois.append({"kind": "cave", "tx": gt.x, "ty": gt.y, "biome": b, "slot": gs, "name": str(f[3]), "shape": int(f[4])})
				"shrine":                                               # an old statue set here on purpose: [x, y, which gift (hp, mana, crit, atk)]
					var st: Vector2i = at.call(f[1], f[2]); w.plan_ell(st + Vector2i(0, 1), 3, 2, "land"); w.plan_clear(st, 2, 2)
					w.plan_pois.append({"kind": "statue", "tx": st.x, "ty": st.y, "biome": b, "slot": -1, "boon": str(f[3])})
				"spring":
					var pt: Vector2i = at.call(f[1], f[2]); w.plan_ell(pt + Vector2i(0, 1), 3, 2, "land"); w.plan_clear(pt, 2, 2)
					w.plan_pois.append({"kind": "spring", "tx": pt.x, "ty": pt.y, "biome": b, "slot": -1})
				"wood", "grove":                                        # trees standing thick: [props, x, y, rx, ry, how many]
					var got := 0
					for tries in int(f[6]) * 4:
						if got >= int(f[6]): break
						var a := rng.randf() * TAU; var r := sqrt(rng.randf()); var wm: Vector2i = at.call(f[2], f[3])
						if _put(w, _pick(f[1], rng), wm + Vector2i(roundi(cos(a) * r * f[4]), roundi(sin(a) * r * f[5])), loose): got += 1
				"patch": var sk: float = sc.call(f[1], f[2]); w.plan_ell(at.call(f[1], f[2]), f[3] * sk, f[4] * sk, str(f[5]))
				"lake": var sk: float = sc.call(f[1], f[2]); w.plan_ell(at.call(f[1], f[2]), f[3] * sk, f[4] * sk, liquid if f.size() < 6 else str(f[5]))
				"river": _river(w, b, c, f[1], float(f[2]), liquid if f.size() < 4 else str(f[3]))
				"road": RoadNet.drawn(w, b, c, f[1], 1.15, false)
				"set":
					var t: Vector2i = at.call(f[2], f[3]); var m: Dictionary = DB.props[f[1]]; var half := int(m.w) / 32 + 3
					w.plan_ell(t + Vector2i(0, -1), half, 4, "land"); w.plan_clear(t + Vector2i(0, -1), half, 4); _put(w, str(f[1]), t, 2); _sight(w, b, t + Vector2i(0, 2), str(f[4]))
				"sight": _sight(w, b, at.call(f[2], f[3]), str(f[1]))
				"one": _put(w, str(f[1]), at.call(f[2], f[3]), 1)
				"wet": _put(w, str(f[1]), at.call(f[2], f[3]), 2)
				"ring":
					var rc: Vector2i = at.call(f[2], f[3])
					for i in int(f[6]):
						var a := TAU * i / float(f[6]) + rng.randf_range(-0.08, 0.08)
						_put(w, _pick(f[1], rng), rc + Vector2i(roundi(cos(a) * f[4]), roundi(sin(a) * f[5])), 1)
				"field":
					var fc: Vector2i = at.call(f[2], f[3])
					for j in int(f[5]):
						for i in int(f[4]): _put(w, _pick(f[1], rng), fc + Vector2i(i * int(f[6]), j * int(f[7])), 1)
				"row":
					var a: Vector2 = w.warp(b, Vector2(f[2], f[3]) * K); var z: Vector2 = w.warp(b, Vector2(f[4], f[5]) * K); var side := (z - a).normalized().orthogonal(); var n := int(f[6])
					for i in n:
						var p := a.lerp(z, (i + 0.5) / float(n))
						for s in ([1.0, -1.0] if float(f[7]) > 0.0 else [0.0]):
							var q = p + side * float(f[7]) * s; _put(w, _pick(f[1], rng), c + Vector2i(roundi(q.x), roundi(q.y)), 2 if f.size() > 8 else 1)
				"scatter", "strew":
					var placed := 0; var want := maxi(3, roundi(int(f[6]) * K))      # a smaller patch of ground holds fewer
					for tries in want * 6:
						if placed >= want: break
						var a := rng.randf() * TAU; var r := sqrt(rng.randf()); var sk: float = sc.call(f[2], f[3]); var smid: Vector2i = at.call(f[2], f[3])
						var t := smid + Vector2i(roundi(cos(a) * r * f[4] * sk), roundi(sin(a) * r * f[5] * sk))
						if Vector2(t - w.centers[b]).length() < 14.0: continue
						if _put(w, _pick(f[1], rng), t, loose): placed += 1
				"hold":
					if f.size() > 3: _camp(w, b, c, at.call(f[1], f[2]))
				"vein":
					var kind: String = VEIN_REGION[G.region_of(b)]
					if kind == "" or true: continue                           # 0.55.0: no clumps of lodes any more; ZonePlan scatters single ones over each zone
					var t: Vector2i = at.call(f[1], f[2]); w.plan_ell(t, float(f[3]) + 2.0, float(f[3]) + 1.0, "land"); w.plan_clear(t, int(f[3]) + 1, int(f[3])); var got := 0
					for tries in 60:
						if got >= int(f[4]): break
						var a := rng.randf() * TAU; var r := sqrt(rng.randf()) * float(f[3])
						if _put(w, "vein_" + kind, t + Vector2i(roundi(cos(a) * r), roundi(sin(a) * r * 0.75)), 2): got += 1
					_sight(w, b, t + Vector2i(0, 2), DB.ITEMS[VEIN_ITEM[kind]][0] + " lode")

static func _crossroads(w: World, b: String) -> void:
	## 0.63.1: the place where a zone's roads meet is a place, not a bare patch: the zone's banner at its head, a bench either side of it, and a light at
	## each corner. All of it stands on the rim, off the roads, so nothing is in a rider's way.
	var c: Vector2i = w.centers[b]; cur = "%s crossroads" % b
	var light := "brazier" if b in ["volcanic", "barrens", "desert"] else ("lamp" if b == "crystal" else "lantern_post")
	var clear := func(t: Vector2i, step: int) -> Vector2i:              # the nearest tile along the rim that no road runs through
		for k in [0, 1, 2, 3, 4, 5]:
			var q := t + Vector2i(k * step, 0); var free := true
			for dx in [-1, 0, 1]:
				if w.plan_hit(q + Vector2i(dx, 0), ["road"]) or w.plan_hit(q + Vector2i(dx, 1), ["road"]): free = false
			if free: return q
		return t
	var bt: Vector2i = clear.call(c + Vector2i(0, -6), 1)
	_put(w, "banner_" + b, bt, 1)
	for sx in [-1, 1]:
		_put(w, "bench", clear.call(c + Vector2i(sx * 4, -5), sx), 1)
		_put(w, light, c + Vector2i(sx * 7, -3), 1); _put(w, light, c + Vector2i(sx * 7, 4), 1)

static func _pigments(w: World, b: String, c: Vector2i, rng: RandomNumberGenerator) -> void:
	## What the four inks are ground from, strewn in patches over every island: one kind for each colour. The more dangerous the island the richer its kinds,
	## and a richer island still has a patch or two of the kind below.
	var lv := int(G.biome_level.get(b, 1)); var tr := 0 if lv <= 3 else (1 if lv <= 6 else 2)
	var use := [0.0, 0.0, 0.0, 0.0]                                  # what this island's own creatures take to print: the colour they use most grows thickest here
	for sp in DB.by_biome.get(b, []):
		var cm: Array = DB.species[sp].get("cmyk", [1, 1, 1, 1])
		for i in 4: use[i] += float(cm[i])
	var most := 0
	for i in 4:
		if use[i] > use[most]: most = i
	for ci in 4:
		for step in ([0] if tr == 0 else [0, -1]):
			var item: String = DB.PIGMENT_TIER[tr + step][ci]; var id := "bush_berry" if item == "berries" else ("ore_coal" if item == "coal" else "pig_" + item); var patches := 0      # 0.91.0: coal for black ink is dug from coal seams, the same as the Smelter's
			## 1.7.0: an ink plant grows in a garden: ten to fourteen of one kind in crooked rows, thick enough to take in a few sweeps, and one of them in
			## bloom each day (World.node_magic). Fewer places than there were, each worth the walk. Berries least of all: they grow on the farms too.
			var wanted: int = (6 if ci == most else 4) if step == 0 else 2
			if id == "bush_berry": wanted = mini(wanted, 3)
			var solid_one: bool = int(DB.props[id].solid) == 1; var many := 8 if solid_one or id == "bush_berry" else rng.randi_range(10, 14)
			for tries in 90:
				if patches >= wanted: break
				var near: bool = step == 0 and patches < 1 and tries < 50
				var a := rng.randf() * TAU; var d := rng.randf_range(16.0, 36.0) if near else rng.randf_range(40.0, 300.0); var mid := c + Vector2i(roundi(cos(a) * d), roundi(sin(a) * d * 0.8)); var tiles: Array = []; var spots: Array = []
				if w.gardens.any(func(g): return Vector2(g.mid - mid).length() < (16.0 if near else 34.0)): continue
				spots = _patch(rng, many + 6, solid_one, id)
				var room := 0
				for q in spots.slice(0, many): if w._land(mid + q) and not w.plan_wet(mid + q) and not w.placed.has((mid.y + q.y) * World.N + mid.x + q.x) and not w.kept.has((mid.y + q.y) * World.N + mid.x + q.x) and not w.plan_hit(mid + q, ["road"]): room += 1
				if room < many * 3 / 4: continue
				for q in spots:
					if tiles.size() >= many: break
					if _put(w, id, mid + q, 0): tiles.append((mid.y + q.y) * World.N + mid.x + q.x)
				if tiles.size() < many / 2: continue
				patches += 1; w.pig_patches.append({"biome": b, "tx": mid.x, "ty": mid.y, "ink": ci})
				var gid := w.gardens.size(); w.gardens.append({"mid": mid, "tiles": tiles, "id": id})
				for q in tiles: w.garden_of[q] = gid
				w.sites.append({"kind": "garden", "id": id, "ink": ci, "tx": mid.x, "ty": mid.y, "biome": b, "tiles": tiles})

static func _patch(rng: RandomNumberGenerator, n: int, wide: bool, id: String) -> Array:
	## 1.9.0: how a patch of one plant grows: not in rows. One of four habits: a clump thick in the middle, two clumps run together, a drift that bends
	## across the ground, or (what grows from a web of threads under the soil) a ring. Each plant after the first seeds itself a step or two from one
	## already there, no two stand shoulder to shoulder in a line, and one or two stray off on their own.
	var out: Array = [Vector2i.ZERO]; var gap := 2 if wide else 1; var habit := rng.randi_range(0, 2)
	if (id.contains("cap") or id.contains("shroom")) and rng.randf() < 0.7: habit = 3
	var lean := rng.randf_range(-0.7, 0.7); var second := Vector2(rng.randf_range(4.0, 5.5) * (1.0 if rng.randf() < 0.5 else -1.0), rng.randf_range(-2.0, 2.0)); var bend := rng.randf_range(-0.05, 0.05)
	if habit == 3: out.clear()
	var r3 := 3.6 if not wide else 4.6; var a0 := rng.randf() * TAU
	for tries in 600:
		if out.size() >= n: break
		var q := Vector2i.ZERO
		match habit:
			3: var a := a0 + rng.randf() * TAU * 0.86; q = Vector2i(roundi(cos(a) * r3 * rng.randf_range(0.9, 1.15)), roundi(sin(a) * r3 * 0.72 * rng.randf_range(0.9, 1.15)))
			2: var u := rng.randf_range(-7.0, 7.0); q = Vector2i(roundi(u), roundi(u * lean * 0.5 + u * u * bend + rng.randf_range(-1.3, 1.3)))
			_:
				var from: Vector2i = out[rng.randi() % out.size()]; var a := rng.randf() * TAU; var d := rng.randf_range(1.2, 2.6) * (1.5 if wide else 1.0); q = from + Vector2i(roundi(cos(a) * d * 1.2), roundi(sin(a) * d))
				var c := Vector2.ZERO if habit == 0 or tries % 2 == 0 else second
				if Vector2((q.x - c.x) / (4.6 if habit == 0 else 3.4), (q.y - c.y) / (3.4 if habit == 0 else 2.6)).length() > rng.randf_range(0.75, 1.15) * (1.3 if wide else 1.0): continue
		var ok := true
		for o in out:
			var e := (q - (o as Vector2i)).abs()
			if e.x + e.y < gap + 1 and not (gap == 1 and e == Vector2i(1, 1)) or (e.y == 0 and e.x < gap + 1) or (e.x == 0 and e.y < gap + 1): ok = false; break
		if ok: out.append(q)
	if out.size() > 6:                                               # the strays
		var a := rng.randf() * TAU
		for k in 2: out.insert(5 + k, Vector2i(roundi(cos(a + k * 1.9) * rng.randf_range(6.0, 7.5)), roundi(sin(a + k * 1.9) * rng.randf_range(4.0, 5.0))))
	return out

static func _pick(v, rng: RandomNumberGenerator) -> String:
	return str(v[rng.randi() % v.size()]) if v is Array else str(v)

static func _line(w: World, b: String, c: Vector2i, pts: Array, r: float, g: String) -> void:
	## A road or a river. Each stretch is laid in short pieces, so it bends with the island's shape.
	if g == "road" and pts.size() >= 3:                               # 0.72.0: a road or a footpath bends; it does not turn corners
		var wp := []
		for q in pts: wp.append(Vector2(c) + w.warp(b, Vector2(q[0], q[1]) * World.PLAN_K))
		var cv: Array = ZonePlan.curve(wp)
		for i in cv.size() - 1: w.plan_seg(cv[i], cv[i + 1], r, g)
		return
	for i in pts.size() - 1:
		var a := Vector2(pts[i][0], pts[i][1]) * World.PLAN_K; var z := Vector2(pts[i + 1][0], pts[i + 1][1]) * World.PLAN_K; var n := maxi(1, ceili(a.distance_to(z) / 9.0)); var last := Vector2(c) + w.warp(b, a)
		for j in range(1, n + 1):
			var nx := Vector2(c) + w.warp(b, a.lerp(z, j / float(n))); w.plan_seg(last, nx, r, g); last = nx

static func _river(w: World, b: String, c: Vector2i, pts: Array, r: float, g: String) -> void:
	## 1.7.0: a river winds. The places it runs through are the drawn ones; between them it swings from side to side in long bends with shorter ones
	## on them, and it widens into slow reaches and narrows again. Its two ends stay where they were drawn, so it still meets the lake or the river it
	## runs into, and it swings no closer to a village than it was drawn.
	var wp := []
	for q in pts: wp.append(Vector2(c) + w.warp(b, Vector2(q[0], q[1]) * World.PLAN_K))
	var cv: Array = ZonePlan.curve(wp, 3.0)
	if cv.size() < 4: return _line(w, b, c, pts, r, g)
	var run := [0.0]
	for i in range(1, cv.size()): run.append(float(run[i - 1]) + (cv[i] as Vector2).distance_to(cv[i - 1]))
	var whole: float = run[-1]; var salt := float(hash([b, pts[0][0], pts[0][1]]) % 997); var out := []; var wide := []
	for i in cv.size():
		var p: Vector2 = cv[i]; var side := ((cv[mini(i + 1, cv.size() - 1)] as Vector2) - (cv[maxi(i - 1, 0)] as Vector2)).normalized().orthogonal(); var d: float = run[i]
		var ease := clampf(minf(d, whole - d) / 22.0, 0.0, 1.0); var amp := minf(8.0, whole * 0.09) * ease
		var swing := sin(d * TAU / 58.0 + salt) * 0.62 + sin(d * TAU / 31.0 + salt * 1.7) * 0.30 + w.n_det.get_noise_2d(d * 1.4 + salt * 13.0, salt * 7.0) * 0.55
		var q := p + side * swing * amp
		for vr in w.village_rects:
			if (vr as Rect2).grow(r + 5.0).has_point(q) or (vr as Rect2).grow(r + 5.0).has_point(p): q = p; break
		out.append(q); wide.append(maxf(1.3, r * (1.0 + 0.42 * sin(d * TAU / 47.0 + salt * 2.3) * ease)))
	for i in out.size() - 1: w.plan_seg(out[i], out[i + 1], float(wide[i]), g)

static func _sight(w: World, b: String, t: Vector2i, name: String) -> void:
	if name != "": w.plan_pois.append({"kind": "sight", "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "name": name})

static func _put(w: World, id: String, t: Vector2i, mode: int) -> bool:
	## What is arranged on purpose (a tent, a brazier, a lantern in a row) and finds its tile taken, wet or in a road steps aside to the nearest free tile,
	## so a yard drawn for a bigger zone is still whole in a smaller one. Trees round a pool are left out where the water is: that is how they were drawn.
	if _put_at(w, id, t, mode): return true
	if mode != 1 or id.begins_with("tree_") or not DB.props.has(id): return false
	if cur.contains(" ring ") and not misses.is_empty() and String(misses.back()[3]) == "a road": return false      # a fence leaves its gap where the road comes through
	for ring in [1, 2, 3]:
		for dy in range(-ring, ring + 1):
			for dx in range(-ring, ring + 1):
				if maxi(absi(dx), absi(dy)) != ring: continue
				if _put_at(w, id, t + Vector2i(dx, dy), mode, true):
					if not misses.is_empty(): misses.pop_back()
					return true
				if not misses.is_empty() and (misses.back()[2] as Vector2i) == t + Vector2i(dx, dy): misses.pop_back()
	return false
static func free_row(w: World, t: Vector2i, r: int) -> bool:
	## Whether the tiles each side of one, and those just behind and before them, are dry, off the roads and empty.
	for dy in range(-1, 2):
		for dx in range(-r, r + 1):
			var q := t + Vector2i(dx, dy); var i := q.y * World.N + q.x
			if w.placed.has(i) or w.solid_extra.has(i) or not w._land(q) or w.plan_wet(q) or w.plan_hit(q, ["road"]): return false
	return true
static func _solid_prop(id: String) -> bool:
	var m: Dictionary = DB.props[id]; return m.get("foot") != null and m.get("harvest") == null
static var singles: Array = []        # 1.20.0: the single tufts and flowers the plans drawn by hand have put down: [tile, ...]
static func grown(w: World, i_zone: int) -> void:
	## 1.20.0: a zone's single tufts and flowers become the clumps they are now, two in five of them ("grows" in props.json). Once everything that looks for a
	## place by chance has found one (the ink gardens, the lodes): so that all of it stands where it always stood.
	var y0: int = w.zone_y0(i_zone); var rest := []
	for i in singles:
		var y: int = int(i) / World.N
		if y < y0 or (y >= y0 + World.ZH and i_zone > 0): rest.append(i); continue
		var g = DB.props[w.placed[i]].get("grows") if w.placed.has(i) else null
		if g == null: continue
		if absi(hash([int(i) % World.N, y, 300])) % 5 > 1 or String(w.placed.get(i - 1, "")).begins_with("clump_") or String(w.placed.get(i + 1, "")).begins_with("clump_"): w.placed.erase(i)
		else: w.placed[i] = "clump_" + String((g as Dictionary).get(w.order[i_zone], g[""]))
	singles = rest
static func _put_at(w: World, id: String, t: Vector2i, mode: int, second := false) -> bool:
	## mode 0: strewn (keeps off water, roads and clearings).  1: arranged (keeps off water).  2: exactly here.  3: strewn in a clearing (keeps off water and roads).
	if w.on_ring(t): return false                                    # 1.7.0: a boss's floor is kept clear
	if not DB.props.has(id) or t.x < 8 or t.y < 8 or t.x >= World.N - 8 or t.y >= World.OH - 8: return false
	var i := t.y * World.N + t.x
	if w.beside.has(i): return false                                  # 1.10.1: where a big ore rock lies
	if w.placed.has(i) or w.solid_extra.has(i):
		if mode in [1, 2]: misses.append([cur, id, t, "taken by " + String(w.placed.get(i, "something's footing"))])
		return false
	if mode != 2 and w.kept.has(i): return false                      # 0.99.0: a village's own ground: only its map's pieces stand there
	if mode != 2 and (not w._land(t) or w.plan_wet(t)):
		if mode == 1: misses.append([cur, id, t, "water"])
		return false
	if mode != 2 and w.pads.has(i): return false                      # 1.9.0: a blimp landing's yard is furnished by hand (Landing)
	if mode == 4 and w.plan_hit(t, ["road"]): return false            # 1.7.0: from a zone's drawn dressing: anywhere but a road
	if mode == 0 and (w.cleared.has((t.y / 2) * World.N + t.x / 2) or w.plan_hit(t, ["road"])): return false
	if mode == 1 and _solid_prop(id):
		if w.plan_hit(t, ["road"]) or w.plan_hit(t + Vector2i(1, 0), ["road"]) or w.plan_hit(t + Vector2i(-1, 0), ["road"]) or w.plan_hit(t + Vector2i(0, 1), ["road"]) or w.plan_hit(t + Vector2i(0, -1), ["road"]): misses.append([cur, id, t, "a road"]); return false      # nothing solid is arranged in a road
		for sb in w.stations:                                         # nor on a blimp station's yard
			var sd: Vector2i = t - (w.stations[sb] as Vector2i) - Vector2i(1, 2)
			if absi(sd.x) < 9 and (sd.x / 7.6) * (sd.x / 7.6) + (sd.y / 5.6) * (sd.y / 5.6) < 1.0: misses.append([cur, id, t, "a station yard"]); return false
	if mode == 3:
		if w.plan_hit(t, ["road"]): return false
		for q in w.plan_pois:                                         # and off whatever was put in the clearing on purpose
			var room := 5 if String(q.kind) == "rare" else 2
			if absi(int(q.tx) - t.x) <= room and absi(int(q.ty) - t.y) <= room: return false
	w.placed[i] = id
	if mode != 4 and DB.props[id].has("grows"): singles.append(i)
	var m: Dictionary = DB.props[id]
	if mode == 1 and _solid_prop(id): arranged.append(i)
	if ARCH.has(id) or m.has("legs") or (m.get("wild", {}) as Dictionary).has("legs"):         # (1.18.0: or a thing you walk under or through, whose entry says which of its tiles are solid: so many aside, or [aside, down])
		for dx in ARCH.get(id, m.get("legs", (m.get("wild", {}) as Dictionary).get("legs", []))): w.solid_extra[i + (int(dx[1]) * World.N + int(dx[0]) if dx is Array else int(dx))] = true
	elif m.has("across"):
		for o in m.across: w.beside[i + int(o)] = true               # 1.18.0: a wide thing to gather: nothing else is put on its tiles
	elif m.get("foot") != null and m.harvest == null:
		var fw := int(m.foot[0]); var fh := int(m.foot[1]); var x0 := t.x - (fw - 1) / 2
		for yy in range(t.y - fh + 1, t.y + 1):
			for xx in range(x0, x0 + fw): w.solid_extra[yy * World.N + xx] = true
	return true

## 0.68.0: what stands round each optional boss's ground: [floor, what rings it, what stands at the four corners, what lies about]. Each is its zone's own.
## 1.7.0: the ground of each lord whose fight is out in the open, built by hand: the floor and the band round it, what stands about the ring by
## turns, what rises behind the lord, the two that mark the way in, what lines the road up to it, and what lies about outside.
const ARENAS := {
	"meadow": {"floor": "soil", "band": "path", "ring": ["menhir0", "hedge1", "menhir1", "hedge2"], "back": "lm_moss_arch", "side": ["banner_meadow", "statue"], "gate": "banner_meadow", "way": ["lantern_post", "hedge0"], "bits": ["barrel", "crate", "bones", "stump"]},
	"forest": {"floor": "soil", "band": "grass", "ring": ["standing_stone", "skull_pole", "menhir1", "tree_dead0"], "back": "lm_hollow_tree", "side": ["skull_pole", "menhir0"], "gate": "banner_forest", "way": ["skull_pole", "glowshrooms"], "bits": ["glowshrooms", "stump", "fallen_log", "bones"]},
	"coast": {"floor": "sand", "band": "path", "ring": ["d_column", "rock_beach", "standing_stone", "d_column"], "back": "lm_shipwreck", "side": ["anchor", "banner_coast"], "gate": "banner_coast", "way": ["lantern_post", "anchor"], "bits": ["shell", "driftwood", "barrel", "crate"]},
	"steppe": {"floor": "soil", "band": "path", "ring": ["pillar_steppe", "standing_stone", "menhir1", "standing_stone"], "back": "lm_storm_spire", "side": ["pillar_steppe", "banner_steppe"], "gate": "banner_steppe", "way": ["cairn", "pillar_steppe"], "bits": ["bones", "skull", "d_column_fallen", "hay_bale"]},
	"desert": {"floor": "sand", "band": "path", "ring": ["pillar_desert", "standing_stone", "pillar_desert", "cactus"], "back": "lm_sand_head", "side": ["lm_obelisk_broken", "banner_desert"], "gate": "pillar_desert", "way": ["brazier", "pillar_desert"], "bits": ["urn", "bones", "skull", "d_column_fallen"]},
	"volcanic": {"floor": "ruin_floor", "band": "soil", "ring": ["rock_obsidian", "brazier", "d_column", "rock_obsidian"], "back": "lm_obsidian_spire", "side": ["brazier", "banner_volcanic"], "gate": "banner_volcanic", "way": ["brazier", "chain_post"], "bits": ["vent", "bones", "skull", "urn"]},
	"crystal": {"floor": "ruin_floor", "band": "path", "ring": ["crystal_p", "d_column", "crystal_c", "d_column"], "back": "lm_great_crystal", "side": ["crystal_heap", "banner_crystal"], "gate": "banner_crystal", "way": ["lamp", "crystal_c"], "bits": ["crystal_heap", "urn", "d_column_fallen", "rock_glim"]},
	"fungal": {"floor": "soil", "band": "grass", "ring": ["shroom_lamp", "standing_stone", "glowshrooms", "menhir1"], "back": "lm_giant_cap", "side": ["shroom_lamp", "banner_fungal"], "gate": "banner_fungal", "way": ["shroom_lamp", "glowshrooms"], "bits": ["mushrooms", "glowshrooms", "bones", "stump"]}}
static func _arena(w: World, b: String, c: Vector2i, t: Vector2i) -> void:
	## An optional boss's own ground: an oval floor with a trodden band about it, stones and columns round it with gaps to walk through, something great
	## standing behind, and a road in from the south between two rows of lights. Nothing stands inside: what the fight needs, it brings.
	var A: Dictionary = ARENAS.get(b, ARENAS["meadow"]); var rx := 14; var ry := 10; w.rings.append([t, 13.2, 9.4, String(A.floor)])
	w.plan_ell(t, rx + 6, ry + 6, "land"); w.plan_clear(t, rx + 6, ry + 6)
	if String(A.band) != "grass": w.plan_ell(t, rx + 1, ry + 1, String(A.band))
	w.plan_ell(t, rx - 1, ry - 1, String(A.floor))
	var ring: Array = A.ring
	for i in 20:
		var a := TAU * (i + 0.5) / 20.0; var q := t + Vector2i(roundi(cos(a) * (rx + 2)), roundi(sin(a) * (ry + 2)))
		if absf(angle_difference(a, PI * 0.5)) < 0.32 or absf(angle_difference(a, -PI * 0.5)) < 0.42: continue      # the way in, from the south; and room for what stands at the back
		_put(w, String(ring[i % ring.size()]), q, 2)
	_put(w, String(A.back), t + Vector2i(0, -ry - 2), 2)
	for sx in [-1, 1]:
		_put(w, String(A.side[0]), t + Vector2i(sx * 6, -ry - 2), 2); _put(w, String(A.side[1]), t + Vector2i(sx * 9, -ry - 1), 2)
		_put(w, String(A.gate), t + Vector2i(sx * 4, ry + 1), 2)
		for k in 3: _put(w, String(A.way[k % 2]), t + Vector2i(sx * 3, ry + 3 + k * 2), 2)
	var bits: Array = A.bits
	for i in bits.size() * 3: _put(w, String(bits[i % bits.size()]), t + Vector2i(roundi(cos(i * 1.9 + 0.4) * (rx + 4)), roundi(sin(i * 1.9 + 0.4) * (ry + 4))), 1)
	var gate := Vector2(t) + Vector2(0, ry + 2)
	w.plan_seg(Vector2(t) + Vector2(0, ry - 1), gate, 1.3, "road", true, 1)      # 0.88.0: the road on from the gate is RoadNet's
	w.plan_pois.append({"kind": "hold", "tx": t.x, "ty": t.y + ry + 3, "biome": b, "slot": -1, "big": true, "name": String(DB.ISLE_BOSS_NAME[b]) + "'s ground", "arena": true})
	w.plan_pois.append({"kind": "arena", "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "name": String(DB.ISLE_BOSS_NAME[b])})

## 1.7.0: the lairs of the twelve great beasts (BossBook): the floor, what stands round it and what it has left lying about.
const LAIRS := {
	"meadow": ["soil", ["rock_stone", "tree_oak0", "hedge0", "rock_moss"], ["bones", "stump", "fallen_log"]], "forest": ["soil", ["web_frame", "tree_dead0", "cocoon_rack", "tree_darkoak0"], ["bones", "silk_spools", "skull"]],
	"autumn": ["soil", ["scarecrow_post", "tree_dead0", "crow_perch", "stook"], ["pumpkin", "bones", "d_sacks"]], "coast": ["sand", ["rock_beach", "d_netrack", "rock_beach", "anchor"], ["shell", "bones", "driftwood", "barrel"]],
	"swamp": ["soil", ["tree_dead0", "reeds", "rock_mud", "rowboat"], ["bones", "skull", "barrel"]], "fungal": ["soil", ["shroom_lamp", "rock_moss", "glowshrooms", "stump"], ["mushrooms", "bones", "glowshrooms"]],
	"steppe": ["soil", ["rock_stone", "bone_pile", "skull_pole", "cairn"], ["bones", "skull", "bone_pile"]], "desert": ["sand", ["pillar_desert", "cactus", "rock_sand", "d_column"], ["urn", "bones", "d_column_fallen"]],
	"barrens": ["soil", ["grave0", "bone_pile", "grave1", "lm_bone_ribs"], ["bones", "skull", "bone_pile"]], "volcanic": ["soil", ["slag_heap", "rock_ash", "vent", "rock_obsidian"], ["slag_heap", "bones", "vent"]],
	"crystal": ["soil", ["crystal_c", "rock_glim", "crystal_p", "crystal_c"], ["crystal_p", "bones", "rock_glim"]], "tundra": ["path", ["rock_snow", "icespike", "cairn", "rock_snow"], ["bones", "bone_pile", "skull"]]}
static func _lair(w: World, b: String, t: Vector2i) -> void:
	var A: Array = LAIRS[b]; var rx := 13; var ry := 9; w.rings.append([t, 12.6, 9.0, String(A[0]), "lair"]); w.plan_ell(t, rx + 3, ry + 3, "land"); w.plan_clear(t, rx + 3, ry + 3); w.plan_ell(t + Vector2i(1, 0), rx - 2, ry - 2, String(A[0])); w.plan_ell(t + Vector2i(-3, 1), rx - 4, ry - 3, String(A[0]))
	var ring: Array = A[1]
	for i in 15:
		var a := TAU * i / 15.0; if absf(angle_difference(a, PI * 0.5)) < 0.35 or absf(sin(a)) < 0.3 or i % 5 == 4 or (b == "fungal" and sin(a) > 0.0): continue      # open to the south, and at either end
		var rq := t + Vector2i(roundi(cos(a) * (rx + 1)), roundi(sin(a) * (ry + 1)))
		if w.village_rects.any(func(vr): return (vr as Rect2).grow(2.0).has_point(Vector2(rq))): continue      # a village next door keeps its own ground
		_put(w, String(ring[i % ring.size()]), rq, 2)
	var bits: Array = A[2]
	for i in 9:
		if absf(sin(i * 2.4 + 0.7)) < 0.4 or (b == "fungal" and sin(i * 2.4 + 0.7) > 0.0): continue
		var bt := t + Vector2i(roundi(cos(i * 2.4 + 0.7) * (rx + 2)), roundi(sin(i * 2.4 + 0.7) * (ry + 2)))
		if not w.village_rects.any(func(vr): return (vr as Rect2).grow(2.0).has_point(Vector2(bt))): _put(w, String(bits[i % bits.size()]), bt, 1)

static func _camp(w: World, b: String, c: Vector2i, t: Vector2i) -> void:
	## The camp of a zone's folk, and the one way underground on its island. The mouth of their dungeon stands at the back; a palisade rings the camp, open only to the
	## south; so whoever wants in walks through the camp. A path runs from the gate round to the side the town lies on.
	if not G.has_dungeon(b): _arena(w, b, c, t); return                 # 0.68.0: only a region's gate boss is at the bottom of a dungeon. The others hold a ground of their own, up here
	var C: Dictionary = CAMPS[b]; var rx := 12; var ry := 9; var flip := -1 if hash(b) % 2 == 0 else 1      # no two islands pitch camp quite the same way
	w.plan_ell(t, rx + 3, ry + 3, "land"); w.plan_ell(t, rx - 1, ry - 1, String(C.ground)); w.plan_clear(t, rx + 3, ry + 3)
	var m := t + Vector2i(0, -ry + 1); _put(w, "mouth_" + b, m, 2)
	var last := Vector2i(-99, -99)
	for i in 96:
		var a := TAU * i / 96.0; var q := t + Vector2i(roundi(cos(a) * rx), roundi(sin(a) * ry))
		if absf(angle_difference(a, PI * 0.5)) < 0.26 or (q.y <= m.y + 1 and absi(q.x - m.x) <= 4): continue      # the gate to the south; the mouth fills the back
		if q.y == last.y and absi(q.x - last.x) < 2: continue
		if _put(w, "spikes", q, 2): last = q
	_put(w, "campfire", t, 2)
	for it in C.bits: _put(w, str(it[0]), t + Vector2i(int(it[1]) * flip, int(it[2])), 2)
	var gate := Vector2(t) + Vector2(0, ry + 2)
	w.plan_seg(Vector2(t) + Vector2(0, ry - 2), gate, 1.15, "road", false, 1)      # 0.88.0: through the gate; the road on from it, round the palisade to wherever it is wanted, is RoadNet's
	w.plan_pois.append({"kind": "hold", "tx": t.x, "ty": t.y + 1, "biome": b, "slot": -1, "big": true, "name": String(HOLDS[b])})
	w.plan_pois.append({"kind": "mouth", "tx": m.x, "ty": m.y + 1, "biome": b, "slot": DB.BIOMES.find(b), "name": String(DB.DUNGEON[b].name)})
