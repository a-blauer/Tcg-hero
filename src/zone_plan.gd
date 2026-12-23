class_name ZonePlan
## What ties the zones into one country, and what each zone is made of beyond its old heart.
##
## lay():   the road that runs from the city's North Gate up through every zone to the last, the pass through each ridge and the gate that shuts it, and
##          each zone's blimp station. Laid before the zones' hearts (IslePlan).
## dress(): for a zone that has been built out by hand (ZONES), everything else in it: its coast, its water, its cliffs, its woods and fields, its roads,
##          what hunts where, and what is hidden. Laid after the hearts.
##
## A zone's plan is drawn in tiles from the zone's north-west corner: x runs 0 to 1280 east, y runs 0 (the ridge to the north) to 880 (the ridge, or for the
## first zone the neck of land down to the city, to the south). The features are IslePlan's, with these more:
##   ["cliff", [[x, y], ...], r]            a wall of rock; leave a gap between two for a way through
##   ["bay", x, y, rx, ry]                  the sea let in        ["patch", x, y, rx, ry, "land"]  the sea pushed back (a cape, an islet)
##   ["clear", x, y, rx, ry]                open ground: nothing grows there by chance
##   ["track", [[x, y], ...]]               a footpath          ["boards", [[x, y], ...]]  a walk out over water (two tiles wide; keep it straight)
##   ["wood", props, x, y, rx, ry, n]       trees standing thick  ("grove": the same, where the ground has been cleared)
##   ["grotto", x, y, name, shape]          the hidden mouth of a secret cave (Grotto): shape 0 to 3
##   ["strew", props, x, y, rx, ry, n]      a scatter where the ground has been cleared: only what is listed grows there
##   ["haunt", x, y, r, {...}]              a hunting ground: "foe": which of the zone's enemies ("mA", "mB", "f1", "f2"), "n": [fewest, most] to a party,
##                                          "up": levels above the zone's, "elder": true for a party of old ones, "calm": true for a place nothing hunts
##   ["rare", name, species, x, y]          a named beast with a lair of its own
##   ["cache", x, y, grade]                 a chest hidden on purpose (1 small, 2 good, 3 the best in the zone)
##   ["shrine", x, y, gift]                 an old statue: "hp", "mana", "crit" or "atk"
##   ["spring", x, y]

## 0.78.0: the places of each zone, by the names they were built under: where the name is said when you first come to it, in the plan's own measure.
## They are added to the chart after everything older, so nothing a save has already found changes its number.
const PLACES := {
	"meadow": [["The Gateway Fields", 620, 870], ["Hedge Row", 520, 692], ["The Elderwood", 250, 420], ["Mirror Tarn", 250, 200], ["The North Downs", 620, 190], ["The Goblin Lookout", 1000, 150], ["The Quiet Dell", 1150, 120], ["Miller's Rise", 990, 480], ["The Cider Orchard", 860, 764], ["The Salt Marsh", 1110, 700], ["West Cove", 100, 680], ["The Hornets' Hollow", 370, 712]],
	"forest": [["Southgate Glen", 900, 832], ["Woodcutters' Landing", 770, 590], ["Blackmere", 300, 560], ["Mourner's Rise", 130, 596], ["Smugglers' Cove", 130, 424], ["The Glimmering", 190, 168], ["Owl Heights", 690, 150], ["Thornkeep", 1044, 156], ["Bear Hills", 1040, 410], ["The Webwood", 1050, 640], ["The Wreck", 1144, 732], ["Hunters' Hollow", 1076, 802], ["Rotfen", 560, 772], ["The Deepwood", 210, 810], ["The Sunken Road", 660, 308]],
	"autumn": [["The Hop Yard", 630, 580], ["Lantern Lake", 440, 384], ["The Barrowdowns", 190, 300], ["The Burnt Hamlet", 560, 222], ["The Goldwood", 250, 150], ["The Crowfields", 1034, 250], ["The Cinder Mill", 990, 612], ["The Stag's Dell", 1088, 420], ["Gourd Hollow", 1076, 790], ["The Vineyard", 700, 780], ["The West Shore", 300, 520]],
	"coast": [["Gull Sound", 890, 410], ["Smugglers' Reach", 196, 572], ["The Palm Grove", 190, 208], ["The Teeth", 152, 394], ["The Salt Pans", 1010, 169], ["The Drowned Fort", 1156, 262], ["Beacon Head", 1178, 96], ["The Tide Flats", 1060, 740], ["Eelmere", 840, 592], ["Pelican Point", 370, 740]],
	"swamp": [["Lantern Landing", 600, 480], ["The Long Mere", 300, 430], ["The Sunk Chapel", 470, 300], ["The Gulper Deeps", 560, 240], ["Witchlight Hollow", 240, 180], ["The Toad's Pond", 150, 632], ["Stiltwalk", 640, 772], ["The Sinks", 1000, 722], ["The Crocodile's Shallows", 1040, 470], ["The Shambler's Thicket", 1080, 210]],
	"fungal": [["The Capwood", 220, 220], ["The Rotters' Farm", 300, 440], ["The Old Circle", 150, 340], ["The Rot", 240, 700], ["The Glowdeep", 760, 172], ["Hulk Hollow", 820, 420], ["Sporefall Lake", 970, 480], ["The Puffball Meadow", 1080, 760], ["The South Pond", 700, 760]],
	"steppe": [["Skywater", 200, 190], ["The Howling Stones", 160, 440], ["The Vultures' Roost", 320, 560], ["The War Camp", 1060, 240], ["Ram's Crag", 1140, 104], ["The Sentinels", 560, 114], ["The Storm Field", 1080, 480], ["Windrest", 1000, 770], ["The Viper's Gulch", 240, 761]],
	"desert": [["The Caravan Rest", 800, 560], ["Sunbreak", 200, 200], ["The Hidden Cove", 124, 406], ["The Boneyard", 160, 562], ["The Buried City", 300, 760], ["The Cactus Garden", 640, 240], ["The Tortoise's Rock", 812, 406], ["The Wadi", 995, 400], ["The Mirage Pools", 1090, 153], ["The Salt Flat", 1040, 756]],
	"barrens": [["The Ossuary Fields", 460, 380], ["The Seeps", 204, 494], ["Mesa Heights", 260, 310], ["The Hyena Dens", 600, 780], ["The Last Field", 1000, 700], ["The Pickers' Dig", 1100, 460], ["The Titan's Spine", 1087, 223], ["The North Well", 1100, 100], ["The Stalker's Gully", 190, 722]],
	"volcanic": [["The Sanctum", 200, 200], ["The Obsidian Maze", 240, 460], ["The Drake's Roost", 276, 700], ["The Kettles", 640, 760], ["The Vents", 760, 560], ["The Lava Fields", 1000, 540], ["The Ashfall", 900, 160], ["The Cultists' Camp", 1100, 240]],
	"crystal": [["Star Lake", 300, 180], ["The Ram's Ledge", 560, 190], ["The Ghoul Warrens", 1040, 160], ["The Deep Cut", 1062, 441], ["The Geode Fields", 1000, 740], ["The Warden's Stand", 180, 480], ["Wisp Hollow", 220, 720], ["The Serpent's Coil", 619, 808]],
	"tundra": [["Glasswater", 260, 420], ["The Trolls' Camp", 240, 180], ["The Yeti Peaks", 600, 130], ["The Golem's Rest", 1053, 143], ["The Seals' Shore", 1110, 440], ["The Wraith Barrows", 1000, 560], ["The Rimestalker Dens", 1040, 780], ["The Lynx's Wood", 420, 620], ["The Elk's Vale", 260, 740]],
}
static func name_places(w: World) -> void:
	for i in w.order.size():
		var b: String = w.order[i]
		for pl in PLACES.get(b, []):
			var t := Vector2i(roundi(PlanScale.x(pl[1], true)), w.zone_y0(i) + roundi(PlanScale.y(pl[2], true)))
			w.pois.append({"id": w.pois.size(), "kind": "sight", "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "name": String(pl[0]), "place": true})

const OAKS := ["tree_oak0", "tree_oak1", "tree_oak0", "tree_blossom0"]
static var ZONES: Dictionary = PlanScale.zones(DRAWN)      # the plans below, at the size the zones are built (PlanScale)
const DRAWN := {
	# ============================================================ GREENMEADOW
	# A farm valley. The road from the North Gate runs up through fields to the crossroads, where the Silverrun is bridged; the goblins' camp is in the hedges
	# just south of it. West is the Elderwood, with Mirror Tarn on the shelf above it. North are the open Downs and the pass. East is Miller's Rise, a horseshoe
	# of rock; beyond it the salt marsh and the jetty. The Quiet Dell in the north-east corner is walled in: its way in is behind the trees on its south side.
	"meadow": {"ponds": false,
		"in": [[618, 940], [600, 870], [590, 790], [600, 710], [612, 650], [626, 600]],
		"out": [[650, 500], [690, 410], [750, 310], [810, 210], [866, 110], [896, 40]],
		"plan": [
			# ---- the coast
			["bay", 62, 618, 54, 38], ["patch", 118, 628, 30, 20, "sand"], ["patch", 100, 668, 26, 12, "sand"],
			["bay", 1238, 300, 50, 30], ["patch", 1176, 308, 20, 26, "sand"],
			["patch", 1238, 96, 36, 26, "land"],
			# ---- water: Mirror Tarn on the shelf, the Silverrun down through the crossroads to the marsh, and the Brambleburn joining it from the north-east
			["lake", 250, 168, 46, 28], ["patch", 252, 170, 7, 5, "land"],
			["river", [[286, 186], [330, 250], [392, 330], [452, 420], [510, 486]], 2.2],
			["river", [[770, 632], [850, 676], [950, 700], [1050, 742], [1130, 760], [1215, 772]], 2.6],
			["river", [[1010, 236], [930, 300], [860, 372], [790, 452], [716, 520], [682, 572]], 1.6],
			["lake", 1098, 690, 12, 8], ["lake", 1134, 712, 9, 6], ["lake", 1078, 718, 7, 5], ["lake", 1152, 676, 6, 5],
			["lake", 372, 706, 7, 5],
			# ---- rock: the Shelf above the Elderwood (two ways up), Miller's Rise (open to the south-west), the Quiet Dell (a gap behind the trees)
			["cliff", [[108, 232], [200, 244], [300, 236], [384, 240]], 3.0], ["cliff", [[412, 238], [470, 226], [520, 198], [548, 150], [556, 96], [548, 30]], 3.0],
			["cliff", [[104, 232], [96, 180]], 3.0],
			["cliff", [[872, 486], [880, 430], [950, 392], [1040, 404], [1092, 462], [1076, 540], [1000, 574], [930, 566], [894, 530]], 3.2],
			["cliff", [[1076, 40], [1068, 120], [1090, 196], [1136, 214]], 3.0], ["cliff", [[1162, 216], [1206, 204], [1226, 150]], 3.0],
			# ---- ground
						["patch", 860, 762, 54, 26, "meadow"], ["patch", 300, 380, 16, 11, "meadow"], ["patch", 1150, 120, 34, 46, "meadow"],
			["patch", 990, 480, 40, 34, "path"], ["patch", 1000, 150, 16, 11, "soil"],
			["clear", 620, 190, 130, 74], ["clear", 640, 170, 60, 110], ["clear", 300, 380, 17, 12], ["clear", 172, 452, 12, 9], ["clear", 176, 306, 4, 3], ["clear", 860, 762, 56, 28], ["clear", 1150, 124, 30, 40],
			["clear", 1000, 150, 17, 12],
			# ---- roads and paths
			["road", [[628, 560], [566, 566], [470, 582], [380, 600], [290, 612], [206, 624], [150, 632]]],
			["road", [[722, 538], [790, 548], [850, 528], [884, 508]]], ["road", [[790, 548], [856, 610], [950, 660], [1040, 708], [1100, 738], [1146, 742]]],
			["road", [[1146, 742], [1180, 748], [1206, 752]]],
			["track", [[470, 582], [432, 508], [366, 436], [302, 388]]], ["track", [[302, 388], [262, 330], [330, 280], [398, 244], [340, 196], [296, 150], [252, 138]]],
			["boards", [[252, 138], [252, 166]]],
			["track", [[750, 310], [690, 232], [624, 190], [520, 150], [430, 118]]], ["track", [[810, 210], [900, 176], [980, 156]]],
			["track", [[590, 790], [700, 772], [806, 762], [900, 762]]], ["track", [[600, 870], [520, 768], [436, 722], [366, 716]]],
			["track", [[884, 508], [930, 492], [990, 480]]], ["track", [[980, 156], [1060, 220], [1148, 230], [1150, 190]]],
			# ---- the Gateway Fields: what the city eats
						["set", "well", 650, 904, ""], ["spring", 660, 912],
			["row", "lantern_post", 612, 968, 592, 800, 5, 4],
			["haunt", 620, 900, 100, {"calm": true}], ["haunt", 640, 560, 34, {"calm": true}],
			# ---- the Goblin Hedges and Hedge Row: patrols out of the camp
			["wood", ["bush_green", "bush_green", "bush_berry", "tree_oak0"], 664, 690, 44, 16, 60], ["wood", ["bush_green", "tree_oak1"], 716, 640, 14, 40, 40], ["wood", ["bush_green", "bush_dark"], 520, 690, 40, 22, 70],
			["post", "meadow_hedgerow", 512, 696], ["haunt", 520, 692, 64, {"foe": "f1", "n": [2, 3]}], ["cache", 438, 716, 1],
			# ---- the Elderwood: oaks standing thick, a glade in the middle of it, and something old living at the far end
			["wood", OAKS, 300, 330, 120, 60, 1300], ["wood", OAKS, 240, 440, 120, 60, 1300], ["wood", OAKS, 420, 440, 70, 60, 700], ["wood", ["tree_oak0", "tree_oak1", "bush_green", "fern"], 170, 520, 70, 40, 420],
			["scatter", ["fern", "mushrooms", "fallen_log", "stump"], 280, 400, 150, 110, 90],
			["ring", "standing_stone", 300, 380, 9, 6, 8], ["shrine", 300, 378, "hp"], ["ring", ["flower_w", "flower_b"], 300, 380, 13, 9, 22],
			["haunt", 250, 420, 110, {"foe": "mB", "n": [2, 3], "up": 1}],
			["rare", "Old Bristleback", "thistle_boar", 172, 452], ["ring", "fallen_log", 172, 452, 9, 7, 5],
			["ring", ["tree_oak0", "tree_oak1"], 176, 306, 6, 5, 11], ["cache", 176, 306, 2],
			# ---- Mirror Tarn, up on the shelf: the boards out to the islet are on the north shore, behind the reeds
			["scatter", ["reeds", "reeds", "flower_b"], 250, 168, 56, 36, 70], ["ring", "tree_blossom0", 250, 168, 58, 38, 16],
			["cache", 252, 170, 3], ["cache", 140, 122, 1], ["wet", "rowboat", 216, 184],
			# ---- the North Downs: open grass, the Seven Sisters, hornets
			["ring", ["menhir0", "menhir1"], 622, 182, 12, 8, 7], ["shrine", 622, 180, "crit"], ["strew", ["flower_y", "flower_w", "flower_r", "grass"], 620, 190, 120, 70, 260],
			["scatter", ["rock_stone", "grass"], 520, 120, 50, 30, 30], ["haunt", 620, 190, 118, {"foe": "mA", "n": [3, 4]}], ["cache", 432, 112, 1],
			# ---- the Goblin Lookout in the north-east: the hedge goblins' fort, where the caged creatures are kept and their souls are jarred (0.97.0)
			["post", "meadow_lookout", 1010, 152], ["cache", 1080, 150, 2],
			# ---- the Quiet Dell: nothing hunts here
			["wood", OAKS, 1150, 226, 30, 10, 60], ["strew", ["flower_w", "flower_y", "flower_b", "flower_r", "flower_glow"], 1150, 120, 30, 42, 190], ["ring", "tree_blossom0", 1150, 110, 22, 30, 16],
			["shrine", 1150, 104, "atk"], ["cache", 1176, 70, 3], ["rare", "Whitecrown", "clover_stag", 1136, 150], ["haunt", 1150, 120, 60, {"calm": true}],
			# ---- Miller's Rise: bare rock inside the horseshoe, and what keeps it
			["scatter", ["rock_stone", "rock_stone", "rock_moss", "cairn"], 990, 480, 44, 36, 70], ["ring", "cairn", 1040, 450, 5, 4, 5], ["cache", 1040, 450, 2],
			["haunt", 990, 480, 54, {"foe": "mB", "n": [2, 2], "up": 2, "elder": true}], ["cache", 748, 504, 1],
			["scatter", ["rock_stone", "rock_moss"], 870, 80, 60, 30, 40],
			# ---- the Cider Orchard: burned by the goblins, who camp in what is left of it (0.97.0)
			["post", "meadow_orchard", 860, 764], ["field", ["tree_blossom0", "tree_oak1"], 780, 806, 4, 2, 12, 12], ["shrine", 952, 806, "mana"], ["cache", 958, 792, 1],
			# ---- the salt marsh and the jetty
			["scatter", ["reeds", "reeds", "bush_green", "flower_b"], 1110, 700, 70, 44, 200], ["wet", "rowboat", 1212, 760], ["wet", "rowboat", 1140, 716], ["row", "lantern_post", 1150, 746, 1204, 754, 3, 0],
			["scatter", ["driftwood", "shell", "crate"], 1196, 740, 14, 22, 16], ["spring", 1064, 676], ["rare", "Mudjaw", "dew_slime", 1100, 664],
			# ---- the West Cove
			["scatter", ["driftwood", "shell", "shell", "rock_beach", "barrel"], 118, 640, 30, 24, 34], ["wet", "rowboat", 86, 628], ["scatter", "rock_beach", 104, 684, 16, 6, 14], ["cache", 100, 680, 2],
			["cache", 1196, 318, 1],
			# ---- the Hornet Hollows
			["scatter", ["flower_y", "flower_r", "flower_w", "fallen_log", "stump"], 370, 714, 80, 46, 170], ["scatter", ["reeds", "flower_b"], 372, 706, 12, 9, 16],
			["haunt", 370, 712, 86, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}], ["rare", "The Hollow Queen", "foe_hornet", 300, 742], ["cache", 296, 748, 1],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 760, 316, "Badger's Hole", 0], ["grotto", 176, 586, "Smugglers' Cellar", 1],
		]},
	# ============================================================ THORNWOOD
	# Old dark forest. The road comes in by the south-east pass, past the woodcutters' landing (the blimp station, up a side track), and climbs north-west to
	# the crossroads; from there it runs north to the pass. West of the crossroads the Thornwater runs down into Blackmere, with the Hermit's Isle in the middle
	# of it (boards on the north shore). The Sunken Road, broken now, runs north-east from the Old Ring to Thornkeep, a crag the goblins hold. The Thornwall,
	# a line of rock with one gap, parts the middle of the wood from the east: Bear Hills and the Den, the Webwood below them, a wreck on the shore.
	# Owl Heights in the north is walled on three sides and entered from its north corners. The Glimmering in the north-west is hidden behind rock.
	"forest": {"ponds": false, "station": [770, 590],
		"in": [[896, 836], [870, 770], [800, 706], [716, 660], [630, 604], [548, 530], [490, 478]],
		"out": [[424, 372], [404, 300], [418, 220], [396, 140], [384, 60]],
		"plan": [
			# ---- the coast: Smugglers' Cove in the west, the wreck in the east
			["bay", 64, 420, 56, 30], ["patch", 128, 424, 12, 15, "sand"],
			["bay", 1196, 720, 44, 28], ["patch", 1142, 722, 12, 16, "sand"],
			# ---- water: Blackmere and its isle, the Thornwater down into it, the Blackwater out to the sea, the tarn on the Heights, the pools of Rotfen
			["lake", 236, 664, 62, 38], ["lake", 292, 644, 28, 20], ["lake", 186, 688, 30, 18], ["patch", 240, 665, 10, 7, "land"],
			["river", [[378, 482], [352, 530], [322, 580], [300, 626]], 1.6],
			["river", [[184, 696], [150, 728], [108, 742], [40, 750]], 2.4],
			["lake", 730, 140, 16, 10],
			["patch", 560, 772, 84, 52, "swamp"],
			["lake", 520, 750, 10, 7], ["lake", 562, 794, 12, 7], ["lake", 602, 756, 9, 6], ["lake", 540, 812, 8, 5], ["lake", 612, 800, 10, 6], ["lake", 492, 786, 7, 5], ["lake", 584, 730, 7, 5],
			["river", [[1090, 470], [1130, 500], [1170, 508], [1240, 512]], 1.8],
			# ---- rock: Owl Heights, the Glimmering's wall, the cove's, Thornkeep, the Den, the Thornwall
			["cliff", [[560, 64], [546, 150], [560, 214], [640, 234], [730, 238], [822, 222], [852, 160], [840, 64]], 3.0],
			["cliff", [[112, 226], [190, 236], [264, 218], [282, 160], [266, 100]], 3.0],
			["cliff", [[172, 376], [190, 420], [178, 466]], 3.0],
			["cliff", [[1056, 376], [1060, 366], [1074, 360], [1088, 366], [1092, 382], [1086, 398], [1072, 404], [1060, 398], [1058, 390]], 3.0],
			["cliff", [[880, 300], [898, 380], [884, 448]], 3.0], ["cliff", [[892, 484], [912, 560], [896, 622]], 3.0],
			# ---- ground
			["patch", 190, 168, 26, 18, "fungal"], ["patch", 1044, 152, 18, 24, "ruin_floor"], ["patch", 770, 590, 15, 11, "soil"], ["patch", 900, 828, 18, 11, "meadow"],
			["patch", 790, 440, 16, 11, "soil"], ["patch", 1074, 382, 14, 19, "path"], ["patch", 1070, 640, 12, 9, "soil"], ["patch", 130, 598, 14, 10, "meadow"],
			["patch", 690, 150, 104, 58, "meadow"], ["patch", 180, 806, 12, 9, "soil"], ["patch", 1076, 802, 12, 8, "soil"],
			["clear", 190, 168, 26, 18], ["clear", 770, 590, 16, 12], ["clear", 900, 828, 18, 11], ["clear", 560, 772, 84, 52], ["clear", 790, 440, 17, 12], ["clear", 1070, 640, 13, 10], ["clear", 130, 598, 14, 10],
			["clear", 690, 150, 100, 54], ["clear", 180, 806, 12, 9], ["clear", 1076, 802, 12, 8], ["clear", 128, 424, 12, 15], ["clear", 1142, 722, 12, 16], ["clear", 240, 665, 10, 7],
			# ---- the Sunken Road: paved once, broken now, from the Old Ring to the gate of Thornkeep
			["river", [[512, 348], [580, 326], [640, 312]], 1.3, "ruin_floor"], ["river", [[676, 304], [740, 290], [800, 280]], 1.3, "ruin_floor"],
			["river", [[836, 272], [910, 258], [988, 244]], 1.3, "ruin_floor"], ["river", [[1004, 240], [1034, 216], [1044, 190], [1044, 160]], 1.5, "ruin_floor"],
			["row", "standing_stone", 520, 346, 636, 312, 4, 3], ["row", "standing_stone", 840, 272, 984, 244, 4, 3], ["scatter", ["rock_moss", "fern", "rock_moss"], 660, 308, 20, 8, 12], ["scatter", ["rock_moss", "fern"], 818, 276, 20, 8, 12],
			# ---- tracks
			["track", [[716, 660], [742, 628], [766, 600]]],
			["track", [[800, 706], [716, 742], [644, 762]]], ["track", [[484, 816], [390, 808], [290, 800], [200, 804]]],
			["track", [[392, 470], [398, 500], [352, 530], [290, 524], [244, 548]]], ["boards", [[240, 622], [240, 662]]],
			["track", [[362, 392], [300, 404], [226, 374], [166, 360], [134, 406]]], ["track", [[226, 374], [236, 460], [244, 548]]], ["track", [[132, 440], [150, 520], [132, 588]]],
			["track", [[396, 140], [330, 78], [272, 70], [206, 144]]],
			["track", [[396, 140], [480, 70], [564, 40], [640, 100], [690, 150]]], ["track", [[690, 150], [790, 110], [846, 40], [920, 110], [962, 238], [992, 244]]],
			["track", [[630, 604], [700, 520], [776, 452]]], ["track", [[804, 446], [850, 464], [888, 466], [950, 470], [996, 472]]],
			["track", [[1008, 242], [1012, 300], [992, 384], [996, 472], [1012, 546], [1040, 600]]],
			["track", [[870, 770], [950, 720], [1010, 670], [1056, 646]]], ["track", [[1056, 646], [1100, 690], [1134, 718]]], ["track", [[896, 836], [980, 816], [1066, 802]]],
			# ---- Southgate Glen: the first clearing inside the pass. Nothing hunts here
			["strew", ["flower_w", "flower_b", "fern", "mushrooms"], 900, 828, 17, 10, 44], ["ring", ["tree_darkoak0", "tree_darkoak1"], 900, 828, 21, 13, 20],
			["one", "lantern_post", 892, 838], ["one", "lantern_post", 901, 819], ["one", "bench", 907, 830], ["spring", 912, 822], ["haunt", 900, 832, 36, {"calm": true}], ["haunt", 430, 440, 34, {"calm": true}],
			["wood", ["bush_dark", "bush_dark", "tree_darkoak0"], 840, 836, 16, 10, 40], ["cache", 838, 838, 1],
			# ---- the woodcutters' landing: stumps and stacked logs round the blimp station
			["ring", ["stump", "stump", "stump", "fallen_log"], 770, 590, 14, 10, 18], ["ring", "stump", 770, 590, 11, 8, 7], ["one", "crate", 781, 595], ["one", "crate", 782, 596], ["one", "barrel", 759, 595], ["row", "fallen_log", 754, 583, 764, 583, 3, 0],
			["haunt", 770, 590, 30, {"calm": true}],
			# ---- the goblins' patrols below the warren, and the camp they keep at the gap in the Thornwall
			["haunt", 470, 610, 60, {"foe": "f1", "n": [2, 3]}],
			["post", "forest_logging", 790, 440], ["cache", 726, 388, 2],      # 0.97.0: the loggers' camp, felling the wood round it
			# ---- Blackmere: willows and reeds, a hermit's hut out on the isle
			["scatter", ["reeds", "reeds", "tree_willow0", "fern"], 236, 664, 74, 48, 150], ["ring", "tree_willow0", 240, 618, 12, 5, 9],
			["one", "lm_stilt_hut", 238, 663], ["cache", 245, 668, 3], ["wet", "rowboat", 248, 652], ["wet", "rowboat", 306, 660], ["one", "lantern_post", 236, 668],
			["haunt", 300, 560, 50, {"foe": "mA", "n": [2, 3]}],
			# ---- Mourner's Rise, west of the mere: old graves, and a statue over them
			["ring", ["grave0", "grave1", "grave0", "sword_grave"], 130, 598, 10, 7, 12], ["shrine", 130, 596, "hp"], ["scatter", ["flower_w", "fern"], 130, 598, 13, 9, 20],
			# ---- Smugglers' Cove, behind its rock
			["wet", "rowboat", 104, 418], ["strew", ["driftwood", "shell", "rock_beach", "barrel", "crate"], 128, 424, 10, 13, 20], ["one", "tent_forest", 133, 418], ["one", "campfire", 130, 424], ["cache", 135, 432, 2],
			["haunt", 130, 424, 28, {"foe": "f1", "n": [3, 3], "up": 1}],
			# ---- the Glimmering: a hollow where everything gives light. Nothing hunts here
			["strew", ["glowshrooms", "glowshrooms", "flower_glow", "mushrooms"], 190, 168, 24, 16, 120], ["ring", ["tree_darkoak0", "tree_darkoak1", "tree_pine0"], 190, 168, 29, 21, 54],
			["ring", "standing_stone", 190, 162, 8, 5, 7], ["shrine", 190, 160, "mana"], ["spring", 204, 176], ["cache", 174, 160, 2], ["haunt", 190, 168, 40, {"calm": true}], ["cache", 108, 64, 1],
			# ---- Owl Heights: open upland, pines, a tarn, a ring of old stones
			["grove", ["tree_pine0", "tree_pine1"], 616, 130, 44, 40, 190], ["grove", ["tree_pine0", "tree_pine1"], 788, 172, 40, 34, 150], ["strew", ["rock_moss", "fern", "flower_w", "flower_w", "flower_y"], 690, 150, 96, 52, 340],
			["ring", ["menhir0", "menhir1"], 676, 190, 10, 7, 7], ["shrine", 676, 188, "crit"], ["strew", ["reeds", "flower_b"], 730, 140, 20, 13, 22],
			["rare", "Nightwing", "hollow_owl", 796, 128], ["ring", "tree_dead0", 796, 128, 7, 5, 6], ["cache", 600, 196, 1],
			["haunt", 690, 150, 90, {"foe": "mA", "n": [2, 3], "up": 1}],
			# ---- Thornkeep: the goblins' stockade, where the Thornwood's creatures are caged and jarred (0.97.0: it was a ring of rock)
			["post", "forest_thornkeep", 1044, 156], ["shrine", 978, 104, "atk"], ["cache", 1112, 104, 3],
			# ---- Bear Hills and the Den
			["clear", 1070, 290, 70, 30], ["grove", ["tree_pine0", "tree_pine1", "tree_darkoak1"], 1070, 290, 70, 30, 330], ["clear", 1150, 430, 40, 40], ["grove", ["tree_pine0", "tree_pine1"], 1150, 430, 40, 40, 250],
			["rare", "Ursa the Old", "elder_bear", 1076, 380], ["one", "bones", 1068, 372], ["one", "bone_pile", 1082, 372], ["one", "bones", 1070, 392], ["one", "rock_moss", 1066, 384], ["cache", 1084, 392, 2], ["one", "skull", 1050, 386],
			["haunt", 1040, 410, 56, {"foe": "mB", "n": [2, 2], "up": 2, "elder": true}],
			# ---- the Webwood: the trees stand close, and what lives in the middle of it is patient
			["clear", 1050, 640, 100, 60], ["grove", ["tree_darkoak0", "tree_darkoak1", "tree_darkoak0", "tree_dead0"], 1050, 640, 100, 60, 900], ["strew", ["mushrooms", "fern", "fern", "bones"], 1050, 640, 96, 56, 220],
			["ring", "tree_dead0", 1070, 640, 13, 10, 12], ["ring", ["bones", "skull", "bone_pile"], 1070, 640, 8, 6, 8], ["rare", "Silkmother", "thorn_spider", 1070, 638],
			["cache", 1124, 604, 2], ["cache", 960, 700, 1], ["haunt", 1050, 640, 96, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}],
			["post", "forest_webwood", 1000, 650],      # 0.97.0: the goblins' silk farm at the edge of the Webwood
			# ---- the wreck
			["wet", "lm_shipwreck", 1166, 718], ["strew", ["driftwood", "shell", "rock_beach", "barrel", "crate"], 1142, 722, 10, 14, 20], ["cache", 1144, 732, 2],
			# ---- Hunters' Hollow, in the south-east corner
			["one", "tent_forest", 1070, 798], ["one", "campfire", 1077, 804], ["one", "skull_pole", 1084, 800], ["one", "cage", 1082, 806], ["haunt", 1076, 802, 60, {"foe": "f1", "n": [2, 3]}], ["cache", 1104, 814, 1],
			# ---- Rotfen: dead trees standing in black water
			["strew", ["tree_dead0", "tree_dead0", "tree_willow0", "reeds", "reeds", "mushrooms"], 560, 772, 80, 48, 420], ["strew", ["stump", "fallen_log", "rock_moss"], 560, 772, 78, 46, 70],
			["rare", "Grandfather Rot", "foe_stump", 560, 770], ["cache", 616, 826, 2], ["cache", 478, 756, 1], ["haunt", 560, 772, 84, {"foe": "mB", "n": [2, 3], "up": 1}],
			# ---- the Deepwood, south of the Blackwater: wolves
			["clear", 210, 810, 110, 40], ["grove", ["tree_pine0", "tree_pine1", "tree_darkoak0"], 210, 810, 110, 40, 660], ["strew", ["fern", "fern", "mushrooms", "stump"], 210, 810, 100, 36, 160],
			["rare", "Greyfang", "moss_wolf", 180, 806], ["ring", ["bones", "fallen_log"], 180, 806, 9, 7, 6], ["cache", 118, 832, 1], ["haunt", 210, 810, 84, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- and the wood north of the Hollow King
			["clear", 250, 300, 90, 50], ["grove", ["tree_darkoak0", "tree_darkoak1", "tree_darkoak0", "tree_pine0"], 250, 300, 90, 50, 680], ["strew", ["fern", "mushrooms", "rock_moss"], 250, 300, 86, 46, 140], ["haunt", 250, 300, 70, {"foe": "mB", "n": [2, 2]}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 960, 780, "The Root Cellar", 2], ["grotto", 480, 150, "Owl's Hollow", 3],
		]},
	# ============================================================ EMBERLEAF VALE
	# Harvest country gone wrong. The road comes in by the south-west pass and runs north-east across the vale to the crossroads, over the Emberrun by the
	# old bridge; from there north to the pass. The Emberrun rises in Lantern Lake in the west (boards out to its isle from the west shore) and runs east
	# past the crossroads and the Cinder Mill to the sea. North of the lake the Ember Scarp, a line of rock with one gap, shuts off the burnt hamlet and
	# the Goldwood beyond it. The Barrowdowns are the red moor in the west. The stag's dell in the east is ringed with rock: its way in is on the
	# south-west side, behind the maples.
	"autumn": {"ponds": false, "station": [630, 580],
		"in": [[392, 830], [440, 770], [520, 720], [610, 680], [700, 630], [780, 590], [798, 566]],
		"out": [[834, 400], [850, 320], [830, 240], [856, 150], [862, 60]],
		"plan": [
			# ---- the coast
			["bay", 60, 600, 50, 28], ["patch", 124, 604, 12, 14, "sand"],
			# ---- water: Lantern Lake and its isle, the Emberrun above and below the crossroads, the millpond, and the smaller meres
			["lake", 440, 384, 34, 22], ["patch", 440, 384, 7, 5, "land"],
			["river", [[690, 496], [620, 470], [540, 440], [470, 398]], 2.0],
			["river", [[904, 600], [960, 650], [1040, 676], [1130, 690], [1250, 700]], 2.4], ["lake", 1012, 664, 14, 9],
			["lake", 1100, 216, 12, 8], ["lake", 130, 384, 12, 8], ["lake", 300, 640, 14, 9], ["lake", 700, 150, 10, 6],
			# ---- rock: the Ember Scarp, the great barrow, the stag's dell, the wall above Gourd Hollow
			["cliff", [[330, 330], [420, 316], [520, 322]], 3.0], ["cliff", [[548, 326], [640, 340], [720, 330]], 3.0],
			["cliff", [[183, 306], [181, 298], [186, 292], [194, 292], [199, 298], [197, 306]], 2.2],
			["cliff", [[1066, 436], [1062, 414], [1076, 398], [1100, 396], [1114, 412], [1112, 434], [1096, 444], [1080, 446]], 3.0],
			["cliff", [[1010, 762], [1040, 742], [1090, 738], [1130, 758]], 3.0],
			# ---- ground
			["patch", 190, 300, 56, 38, "barrens"], ["patch", 560, 222, 24, 16, "soil"], ["patch", 548, 214, 5, 4, "ruin_floor"], ["patch", 573, 216, 5, 4, "ruin_floor"], ["patch", 560, 233, 6, 4, "ruin_floor"],
			["patch", 1034, 250, 30, 20, "soil"], ["patch", 300, 130, 12, 9, "meadow"], ["patch", 630, 580, 15, 11, "soil"], ["patch", 980, 606, 20, 12, "soil"], ["patch", 1076, 790, 26, 16, "soil"],
			["patch", 1088, 420, 18, 18, "meadow"], ["patch", 700, 780, 26, 14, "soil"], ["patch", 384, 838, 16, 10, "meadow"],
			["clear", 190, 300, 56, 38], ["clear", 560, 222, 24, 16], ["clear", 1034, 250, 30, 20], ["clear", 300, 130, 12, 9], ["clear", 630, 580, 16, 12], ["clear", 980, 606, 20, 12], ["clear", 1004, 626, 8, 6],
			["clear", 1076, 790, 26, 16], ["clear", 1088, 420, 18, 18], ["clear", 700, 780, 26, 14], ["clear", 384, 838, 16, 10], ["clear", 124, 604, 12, 14], ["clear", 440, 384, 7, 5],
			# ---- tracks
			["track", [[656, 656], [640, 612], [632, 588]]],
			["track", [[520, 720], [490, 620], [490, 520]]], ["track", [[490, 520], [460, 450], [446, 418]]], ["boards", [[400, 384], [437, 384]]],
			["track", [[490, 520], [520, 470], [530, 400], [534, 300], [556, 242]]],
			["track", [[446, 418], [360, 404], [270, 352], [222, 322]]], ["track", [[270, 352], [200, 460], [150, 560], [130, 598]]],
			["track", [[556, 240], [450, 200], [360, 160], [304, 140]]], ["track", [[572, 226], [680, 230], [760, 250], [830, 240]]],
			["track", [[850, 320], [940, 290], [1010, 262]]],
			["track", [[868, 504], [930, 560], [984, 612]]],
			["track", [[780, 600], [860, 660], [950, 720], [1040, 772], [1062, 786]]],
			["track", [[610, 680], [660, 740], [692, 770]]],
			# ---- Southgate: the first ground inside the pass. Nothing hunts here
			["strew", ["flower_y", "flower_r", "grass_russet"], 384, 838, 15, 9, 40], ["ring", ["tree_maple0", "tree_maple1", "tree_gold0"], 384, 838, 19, 12, 20],
			["one", "lantern_post", 386, 846], ["one", "lantern_post", 398, 826], ["one", "bench", 376, 836], ["spring", 372, 828], ["haunt", 384, 838, 36, {"calm": true}], ["haunt", 820, 470, 34, {"calm": true}],
			["wood", ["bush_ember", "bush_ember", "tree_maple0"], 336, 838, 14, 9, 36], ["cache", 334, 840, 1],
			# ---- the hop yard, round the blimp station
			["field", "bush_berry", 612, 566, 3, 3, 3, 4], ["field", "bush_berry", 642, 566, 3, 3, 3, 4], ["one", "crate", 642, 588], ["one", "barrel", 618, 588], ["one", "hay_bale", 644, 590], ["haunt", 630, 580, 30, {"calm": true}],
			# ---- Lantern Lake. Nothing hunts here
			["ring", "lantern_post", 440, 384, 38, 26, 8], ["ring", ["tree_gold0", "tree_maple0", "tree_gold0"], 440, 384, 44, 31, 26], ["scatter", ["reeds", "grass_russet"], 440, 384, 40, 28, 40],
			["cache", 441, 385, 3], ["shrine", 446, 414, "mana"], ["wet", "rowboat", 462, 376], ["haunt", 440, 384, 52, {"calm": true}],
			# ---- the Barrowdowns: red moor, old stones, and the crows that keep them
			["strew", ["rock_stone", "cairn", "grass_russet", "grass_russet", "grave1", "standing_stone"], 190, 300, 52, 34, 150],
			["one", "lm_dolmen", 150, 288], ["one", "lm_dolmen", 228, 276], ["ring", ["menhir0", "menhir1"], 236, 318, 8, 5, 7], ["shrine", 236, 316, "crit"],
			["cache", 190, 298, 3], ["one", "skull_pole", 184, 310], ["one", "skull_pole", 196, 310], ["rare", "Carrion Jack", "foe_murdercrow", 156, 328], ["ring", ["bones", "bone_pile"], 156, 328, 7, 5, 6],
			["cache", 118, 252, 1], ["haunt", 190, 300, 60, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}],
			# ---- the burnt hamlet behind the Scarp
			["post", "autumn_hamlet", 560, 222], ["shrine", 520, 274, "atk"], ["cache", 600, 274, 2],      # 0.97.0: the reavers camp in the farms they burned
			["rare", "Cinderwing", "ember_owl", 640, 192], ["ring", "tree_charred0", 640, 192, 7, 5, 6],
			# ---- the Goldwood, and the glade in it
			["clear", 300, 130, 100, 50], ["grove", ["tree_gold0", "tree_gold0", "tree_maple1"], 300, 130, 100, 50, 780], ["strew", ["grass_russet", "grass_russet", "bush_ember", "stump"], 300, 130, 96, 46, 200],
			["ring", ["flower_y", "flower_r"], 300, 130, 9, 6, 18], ["shrine", 300, 128, "hp"], ["rare", "Emberbrush", "thorn_fox", 236, 154], ["ring", "fallen_log", 236, 154, 8, 6, 5], ["cache", 364, 98, 2],
			["haunt", 250, 150, 64, {"foe": "mA", "n": [2, 3]}],
			# ---- the Crowfields: pumpkins nobody picks, and the callers who watch them
			["post", "autumn_crowfields", 1034, 250], ["scatter", ["reeds", "grass_russet"], 1110, 206, 15, 11, 16], ["cache", 1090, 302, 2],
			["haunt", 1100, 120, 60, {"foe": "mA", "n": [3, 4], "up": 1}], ["cache", 1160, 84, 1], ["cache", 704, 62, 1],
			# ---- the Cinder Mill and its pond
			["post", "autumn_mill", 990, 612], ["scatter", ["reeds", "grass_russet"], 1012, 664, 17, 12, 16], ["cache", 1062, 600, 2],      # 0.97.0: burned by the reavers
			# ---- the stag's dell. Nothing hunts here
			["wood", ["tree_maple0", "tree_maple1", "tree_gold0"], 1064, 448, 14, 8, 40], ["strew", ["flower_y", "flower_r", "flower_w", "grass_russet"], 1088, 420, 15, 15, 60],
			["rare", "Goldhorn", "maple_stag", 1090, 420], ["spring", 1100, 408], ["cache", 1078, 408, 2], ["haunt", 1088, 420, 30, {"calm": true}],
			# ---- Gourd Hollow, under its wall
			["field", "pumpkin", 1058, 782, 7, 4, 3, 3], ["strew", ["pumpkin", "pumpkin", "grass_russet", "stump"], 1076, 790, 24, 14, 50], ["one", "scarecrow_post", 1056, 778], ["one", "scarecrow_post", 1084, 796],
			["rare", "Bigrind", "gourd_golem", 1096, 792], ["cache", 1118, 774, 2], ["haunt", 1076, 790, 60, {"foe": "mB", "n": [2, 3], "up": 1}],
			# ---- the vineyard
			["field", "bush_berry", 682, 772, 8, 4, 5, 4], ["one", "tent_autumn", 726, 772], ["one", "crate", 724, 780], ["one", "barrel", 728, 781], ["one", "barrel", 729, 779], ["haunt", 700, 780, 50, {"foe": "f1", "n": [2, 3]}], ["cache", 732, 790, 1],
			# ---- the west shore, and the pond inland of it
			["wet", "rowboat", 98, 600], ["strew", ["driftwood", "shell", "rock_beach", "crate"], 124, 604, 10, 12, 16], ["cache", 128, 612, 2],
			["scatter", ["reeds", "grass_russet"], 300, 640, 17, 12, 18], ["cache", 318, 650, 1], ["haunt", 300, 520, 60, {"foe": "mB", "n": [2, 2]}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 700, 420, "The Cider Cellar", 0], ["grotto", 1120, 560, "Foxfire Cave", 1],
		]},
	# ============================================================ SALTWIND COAST
	# Sand, palms and salt water. The road comes in by the south-east pass and runs north-west to the crossroads between the Lagoon and the Marigold's
	# wreck; from there it goes round the pirates' cove and north-west to the pass. Gull Sound is the sea let in on the east side: Seal Rocks lie off its
	# north shore (boards out to them), the serpent's bar on its south shore. Otter Creek runs from the pool behind the cove north-east into the Sound
	# and shuts off the north-east: the salt pans, the drowned fort and the beacon head, reached by two footbridges near the blimp station. The Brine runs
	# from the Lagoon south-west into Smugglers' Reach, where the harpooners camp and a sandbar leads out to an islet.
	"coast": {"ponds": false, "station": [790, 262],
		"in": [[856, 830], [820, 760], [760, 700], [700, 640], [650, 570], [610, 510], [584, 468]],
		"out": [[500, 392], [450, 340], [420, 280], [380, 200], [340, 120], [306, 50]],
		"plan": [
			# ---- the sea let in: Gull Sound in the east with Seal Rocks and the serpent's bar, Smugglers' Reach in the west with its islet, the beacon head
			["bay", 1210, 420, 210, 86], ["patch", 1100, 373, 18, 11, "land"], ["patch", 1050, 486, 18, 9, "land"],
			["bay", 50, 640, 170, 56], ["patch", 120, 605, 10, 7, "land"], ["patch", 120, 592, 4, 8, "land"],
			["patch", 1236, 96, 30, 22, "land"],
			# ---- water: Otter Creek, the Brine, Eelmere, the salt pans, the pools of the tide flats
			["river", [[514, 300], [600, 240], [700, 210], [800, 200], [900, 230], [980, 300], [1020, 396]], 1.8],
			["river", [[452, 464], [404, 520], [336, 584], [262, 628], [214, 640]], 2.2],
			["lake", 840, 560, 30, 18], ["lake", 868, 548, 14, 10],
			["patch", 1010, 169, 34, 20, "path"],
			["lake", 992, 161, 6, 4], ["lake", 1010, 161, 6, 4], ["lake", 1028, 161, 6, 4], ["lake", 992, 177, 6, 4], ["lake", 1010, 177, 6, 4], ["lake", 1028, 177, 6, 4],
			["lake", 1030, 726, 5, 3], ["lake", 1052, 734, 4, 3], ["lake", 1076, 728, 6, 4], ["lake", 1044, 754, 6, 3], ["lake", 1072, 758, 4, 3], ["lake", 1094, 746, 5, 4], ["lake", 1018, 746, 4, 3], ["lake", 1100, 724, 4, 3], ["lake", 1060, 712, 4, 2], ["lake", 1084, 770, 5, 3],
			# ---- rock: the Teeth, standing in the sand of the west shore
			["cliff", [[140, 340], [152, 362]], 2.6], ["cliff", [[164, 384], [156, 408]], 2.6], ["cliff", [[144, 430], [158, 448]], 2.6],
			# ---- ground
			["patch", 190, 208, 11, 8, "meadow"], ["patch", 196, 572, 14, 10, "sand"],
			["clear", 190, 208, 11, 8], ["clear", 196, 572, 14, 10], ["clear", 1060, 740, 56, 36], ["clear", 1100, 373, 18, 11], ["clear", 1050, 486, 18, 9], ["clear", 120, 602, 10, 12],
			["clear", 1010, 169, 34, 20], ["clear", 856, 836, 16, 10], ["clear", 790, 262, 16, 12], ["clear", 1180, 92, 10, 8],
			# ---- tracks
			["track", [[603, 344], [700, 300], [786, 268]]], ["track", [[790, 250], [766, 204], [704, 146]]], ["track", [[800, 262], [880, 262], [940, 240], [984, 190]]],
			["track", [[1040, 160], [1110, 120], [1170, 98]]], ["track", [[984, 300], [1050, 320], [1100, 338]]], ["boards", [[1100, 336], [1100, 366]]],
			["track", [[440, 420], [380, 440], [300, 480], [230, 530], [204, 558]]], ["track", [[300, 480], [310, 560], [316, 640], [300, 720], [296, 770]]],
			["track", [[380, 200], [300, 196], [206, 208]]],
			["track", [[820, 760], [900, 750], [990, 742]]], ["track", [[760, 700], [800, 640], [822, 594]]],
			# ---- Southgate: the first ground inside the pass. Nothing hunts here
			["ring", "tree_palm0", 856, 836, 19, 12, 16], ["strew", ["shell", "seagrass", "bush_sea"], 856, 836, 15, 9, 30],
			["one", "lantern_post", 852, 844], ["one", "lantern_post", 862, 824], ["one", "bench", 848, 834], ["spring", 870, 828], ["haunt", 856, 836, 36, {"calm": true}], ["haunt", 520, 410, 34, {"calm": true}],
			["wood", ["bush_sea", "bush_sea", "tree_palm1"], 810, 842, 14, 9, 36], ["cache", 808, 844, 1],
			# ---- the landing above Gull Sound, round the blimp station
			["ring", "tree_palm1", 790, 262, 15, 11, 10], ["one", "crate", 801, 268], ["one", "crate", 802, 269], ["one", "barrel", 779, 268], ["one", "lantern_post", 782, 272], ["one", "lantern_post", 798, 272], ["haunt", 790, 262, 30, {"calm": true}],
			# ---- Gull Sound: Seal Rocks off the north shore, the serpent's bar on the south
			["wet", "rowboat", 1090, 352], ["wet", "rowboat", 1112, 357], ["one", "lantern_post", 1098, 340],
			["rare", "Old Whiskers", "shore_seal", 1094, 372], ["cache", 1108, 375, 3], ["strew", ["rock_beach", "shell", "driftwood"], 1100, 373, 16, 9, 14],
			["rare", "The Sound Serpent", "sea_serpent", 1050, 490], ["strew", ["shell", "driftwood", "seagrass"], 1050, 488, 16, 7, 12], ["cache", 1086, 514, 2],
			["haunt", 890, 410, 60, {"foe": "mA", "n": [3, 4]}],
			# ---- Smugglers' Reach: the harpooners' camp, a wreck in the shallows, and the islet at the end of the bar
			["post", "coast_reach", 196, 572], ["wet", "ship_moored", 214, 626], ["wet", "rowboat", 170, 616], ["wet", "lm_shipwreck", 150, 660], ["cache", 120, 540, 2],      # 0.97.0: the pirates' harbor
			["cache", 120, 606, 3], ["strew", ["shell", "rock_beach", "driftwood"], 120, 604, 8, 5, 8],
			# ---- the palm grove in the north-west. Nothing hunts here
			["clear", 190, 210, 70, 40], ["grove", ["tree_palm0", "tree_palm1"], 190, 210, 70, 40, 440], ["strew", ["bush_sea", "seagrass", "shell"], 190, 210, 66, 36, 110], ["ring", ["flower_w", "flower_y"], 190, 208, 8, 6, 16], ["shrine", 190, 206, "hp"], ["spring", 201, 214], ["cache", 148, 182, 2], ["haunt", 190, 208, 44, {"calm": true}],
			# ---- the Teeth
			["scatter", ["rock_beach", "rock_beach", "shell", "driftwood"], 150, 394, 26, 60, 60], ["cache", 150, 396, 1], ["haunt", 152, 394, 50, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- across Otter Creek: the salt pans
			["one", "tent_coast", 1050, 160], ["one", "crate", 1001, 169], ["one", "crate", 1019, 169], ["one", "barrel", 983, 169], ["one", "barrel", 1037, 169], ["one", "crate", 1040, 176], ["one", "lantern_post", 978, 186], ["one", "lantern_post", 1042, 152],
			["cache", 1052, 182, 2], ["haunt", 1010, 169, 50, {"foe": "f1", "n": [3, 4], "up": 1}],
			# ---- the drowned fort
			["post", "coast_fort", 1156, 262], ["shrine", 770, 80, "atk"], ["cache", 628, 68, 2], ["cache", 600, 72, 1],      # 0.97.0: the pirates hold the old fort
			# ---- the beacon head
			["post", "coast_beacon", 1174, 110], ["shrine", 1150, 58, "crit"], ["cache", 1180, 176, 1],      # 0.97.0: the wreckers' false light
			# ---- the tide flats in the south-east
			["strew", ["shell", "shell", "seagrass", "rock_beach", "seagrass"], 1060, 740, 52, 32, 170], ["rare", "Kingclaw", "tide_crab", 1062, 744], ["shrine", 1022, 712, "mana"], ["cache", 1112, 772, 2],
			["haunt", 1060, 740, 70, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}],
			# ---- Eelmere
			["scatter", ["seagrass", "seagrass", "bush_sea"], 846, 558, 40, 26, 60], ["rare", "Longtooth", "foe_brineeel", 884, 592], ["cache", 800, 548, 1], ["haunt", 846, 560, 60, {"foe": "mB", "n": [2, 3], "up": 1}],
			# ---- the south-west: Pelican Point beyond the Brine, the deckhands' beat on this side of it
			["ring", "tree_palm0", 296, 784, 10, 7, 9], ["rare", "Greatbill", "harbor_pelican", 296, 784], ["cache", 262, 806, 2], ["haunt", 370, 740, 56, {"foe": "mB", "n": [2, 2]}],
			["cache", 110, 780, 1], ["haunt", 600, 760, 60, {"foe": "f1", "n": [2, 3]}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 700, 720, "The Tide Cellar", 2], ["grotto", 420, 120, "Corsair's Hole", 3],
		]},
	# ============================================================ MIREFEN
	# (0.92.0: the snags here are the fen's own, tree_snag0; rushes, reeds_rush, grow among the reeds; the old willows, tree_willow1, stand in Witchlight Hollow)
	# More water than land, and the water is everywhere: the chance pools are kept here, and the tracks cross them on boards. The road comes in by the
	# south-west pass and runs north-east to the crossroads beside Reedmoor's stilts; from there north-east again to the pass. The Long Mere fills the
	# west: a boardwalk runs out from its east shore to the Witch's Isle, and on from there to Heron Rock. Three slow rivers: one from the Gulper Deeps
	# past the sunk chapel into the Long Mere, one out of the Mere to the western sea, one from Reedmoor's water south-east past the Sinks to the sea.
	"swamp": {"station": [600, 480],
		"in": [[306, 836], [350, 770], [430, 710], [520, 650], [610, 590], [690, 530], [730, 490]],
		"out": [[776, 440], [820, 390], [850, 300], [880, 210], [920, 120], [938, 50]],
		"plan": [
			# ---- water: the Long Mere and its isles, the Gulper Deeps, the lizards' lake, the crocodile's shallows, the Sinks, and the three rivers
			["lake", 300, 430, 110, 60], ["lake", 230, 470, 50, 30], ["lake", 360, 396, 50, 30],
			["patch", 300, 430, 15, 11, "land"], ["patch", 362, 432, 6, 5, "land"], ["patch", 238, 402, 9, 6, "land"],
			["lake", 560, 200, 46, 28], ["lake", 484, 306, 10, 7],
			["river", [[548, 228], [510, 270], [496, 302], [450, 350], [410, 384]], 2.0],
			["river", [[192, 446], [140, 470], [90, 480], [20, 484]], 2.4],
			["river", [[826, 512], [900, 580], [960, 650], [1040, 690], [1140, 700], [1260, 706]], 2.4],
			["lake", 640, 772, 40, 24], ["patch", 640, 772, 4, 3, "land"],
			["lake", 1100, 474, 44, 28], ["patch", 1100, 474, 12, 5, "land"], ["patch", 1100, 474, 12, 5, "sand"],
			["lake", 1000, 724, 14, 9], ["patch", 1000, 725, 4, 3, "land"],
			["lake", 962, 716, 5, 3], ["lake", 972, 742, 6, 4], ["lake", 1030, 706, 5, 4], ["lake", 1040, 734, 6, 4], ["lake", 1022, 752, 5, 3], ["lake", 984, 754, 4, 3], ["lake", 1054, 716, 4, 3], ["lake", 950, 736, 4, 3], ["lake", 1012, 696, 5, 3], ["lake", 1064, 746, 5, 3],
			["lake", 150, 652, 16, 10],
			# ---- rock: the mudbank behind the huts
			["cliff", [[640, 330], [700, 316], [760, 322]], 3.0],
			# ---- ground
			["patch", 470, 300, 15, 12, "land"], ["patch", 240, 180, 24, 17, "land"], ["patch", 600, 480, 17, 13, "land"], ["patch", 1040, 470, 12, 10, "land"], ["patch", 306, 840, 18, 12, "land"],      # dry ground first: the chance pools do not ask
			["patch", 470, 300, 13, 10, "ruin_floor"], ["patch", 240, 180, 22, 15, "meadow"], ["patch", 600, 480, 15, 11, "path"], ["patch", 1040, 470, 10, 8, "path"], ["patch", 306, 840, 16, 10, "meadow"],
			["clear", 300, 430, 15, 11], ["clear", 238, 402, 9, 6], ["clear", 470, 300, 13, 10], ["clear", 240, 180, 22, 15], ["clear", 600, 480, 16, 12], ["clear", 1040, 470, 10, 8], ["clear", 306, 840, 16, 10],
			["clear", 1000, 722, 60, 38], ["clear", 1100, 474, 12, 5], ["clear", 1080, 210, 70, 44],
			# ---- tracks: boards wherever they meet water
			["track", [[610, 590], [606, 530], [602, 490]]],
			["track", [[520, 650], [480, 560], [430, 470], [424, 432]]], ["boards", [[426, 432], [313, 432]]], ["boards", [[288, 426], [288, 404]]], ["boards", [[288, 404], [245, 404]]],
			["track", [[430, 470], [446, 400], [452, 330], [462, 310]]], ["track", [[470, 288], [500, 250], [540, 236]]], ["track", [[610, 200], [700, 230], [790, 280], [850, 300]]],
			["track", [[458, 300], [380, 250], [300, 200], [262, 186]]],
			["track", [[350, 770], [260, 720], [176, 652]]], ["track", [[176, 650], [170, 560], [150, 472], [150, 400], [200, 300], [226, 196]]],
			["track", [[520, 650], [560, 720], [598, 772]]], ["boards", [[598, 772], [684, 772]]], ["boards", [[640, 746], [640, 800]]],
			["track", [[610, 590], [700, 640], [800, 690], [900, 720], [940, 722]]],
			["track", [[838, 523], [900, 530], [980, 500], [1034, 476]]], ["boards", [[1050, 474], [1090, 474]]],
			["track", [[880, 210], [960, 214], [1026, 212]]],
			# ---- Southgate. Nothing hunts here
			["ring", "tree_willow0", 306, 840, 19, 12, 14], ["strew", ["flower_b", "flower_w", "reeds"], 306, 840, 15, 9, 34],
			["one", "lantern_post", 302, 848], ["one", "lantern_post", 314, 828], ["one", "bench", 298, 838], ["spring", 322, 830], ["haunt", 306, 840, 36, {"calm": true}], ["haunt", 754, 471, 34, {"calm": true}],
			["wood", ["bush_swamp", "bush_swamp", "tree_willow1"], 260, 846, 14, 9, 36], ["cache", 258, 848, 1],
			# ---- the Lantern Landing, round the blimp station
			["ring", "lantern_post", 600, 480, 14, 10, 8], ["one", "crate", 611, 486], ["one", "crate", 612, 487], ["one", "barrel", 589, 486], ["haunt", 600, 480, 30, {"calm": true}],
			# ---- the Long Mere: the witches' isle at the end of the long boards, and Heron Rock beyond it
			["ring", "tree_snag0", 300, 430, 13, 9, 9], ["one", "lm_stilt_hut", 296, 425], ["one", "campfire", 301, 432], ["one", "skull_pole", 294, 434], ["one", "skull_pole", 307, 434], ["one", "lantern_post", 311, 429],
			["shrine", 306, 425, "atk"], ["cache", 292, 435, 3], ["haunt", 300, 430, 22, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}],
			["one", "lantern_post", 418, 430], ["one", "lantern_post", 362, 430], ["wet", "rowboat", 404, 440], ["wet", "rowboat", 330, 446],
			["rare", "Greywing", "reed_heron", 238, 402], ["cache", 248, 410, 2], ["scatter", ["reeds", "reeds_rush", "bush_swamp"], 300, 430, 120, 70, 200],
			# ---- the sunk chapel (0.92.0: the fen's own, leaning and half drowned: lm_sunk_chapel, the size and footing of lm_chapel)
			["shrine", 418, 278, "crit"], ["cache", 522, 278, 2], ["post", "swamp_coven", 470, 334],      # 0.97.0: the witches' coven (0.99.0: round the sunk chapel, which is in its map)
			# ---- the Gulper Deeps
			["scatter", ["reeds", "reeds_rush", "tree_snag0"], 560, 200, 54, 34, 70], ["rare", "Maw", "foe_gulper", 560, 236], ["cache", 612, 180, 1], ["haunt", 560, 206, 60, {"foe": "mB", "n": [2, 3], "up": 1}], ["cache", 700, 80, 1],
			# ---- Witchlight Hollow. Nothing hunts here
			["strew", ["flower_glow", "flower_glow", "glowshrooms", "mushrooms"], 240, 180, 20, 13, 90], ["ring", "tree_willow1", 240, 180, 25, 18, 20], ["ring", "lantern_post", 240, 178, 9, 6, 6],
			["shrine", 240, 176, "hp"], ["spring", 252, 186], ["cache", 222, 172, 2], ["haunt", 240, 180, 40, {"calm": true}],
			["haunt", 140, 300, 60, {"foe": "mA", "n": [3, 4]}], ["cache", 104, 300, 1],
			# ---- the toad's pond in the south-west
			["scatter", ["reeds", "bush_swamp", "mushrooms"], 150, 652, 20, 14, 30], ["rare", "Kingtoad", "bog_toad", 150, 634], ["cache", 158, 640, 2], ["haunt", 150, 650, 56, {"foe": "mA", "n": [3, 4], "up": 1}],
			["haunt", 450, 800, 60, {"foe": "mA", "n": [2, 3]}],
			# ---- Stiltwalk: the lizardfolk's village, out on the water
			["wet", "lm_stilt_hut", 622, 764], ["wet", "lm_stilt_hut", 656, 762], ["wet", "lm_stilt_hut", 660, 782], ["wet", "lm_stilt_hut", 624, 784],
			["row", "lantern_post", 602, 772, 680, 772, 4, 2, "wet"], ["wet", "rowboat", 612, 778], ["wet", "rowboat", 668, 768], ["cache", 643, 771, 2],
			["haunt", 640, 772, 50, {"foe": "f1", "n": [3, 4], "up": 1, "elder": true}],
			# ---- the Sinks: pool after pool, and something worth having in the middle of the largest
			["post", "swamp_pumps", 1000, 722], ["strew", ["reeds", "reeds_rush", "rock_mud", "tree_snag0", "mushrooms", "bush_swamp"], 1000, 722, 56, 34, 120], ["shrine", 930, 700, "mana"], ["cache", 1070, 770, 3],      # 0.97.0: draining the bog ["cache", 1170, 790, 1],
			# ---- the crocodile's shallows, and the hunters camped on the shore
			["rare", "Grinjaw", "fen_croc", 1110, 474], ["cache", 1120, 500, 2], ["post", "swamp_stilts", 1030, 466],      # 0.97.0: the witches' hunters on the shore
			["wet", "rowboat", 1062, 482], ["scatter", ["reeds", "bush_swamp"], 1100, 474, 50, 34, 50],
			# ---- the shambler's thicket in the north-east
			["grove", ["tree_willow0", "tree_willow1", "tree_snag0"], 1080, 210, 70, 44, 460], ["strew", ["reeds_rush", "mushrooms", "bush_swamp", "rock_mud"], 1080, 210, 66, 40, 150],
			["rare", "Mossback", "bloom_shambler", 1090, 214], ["ring", "tree_snag0", 1090, 214, 8, 6, 7], ["cache", 1132, 192, 2], ["haunt", 1080, 210, 56, {"foe": "mB", "n": [2, 2], "up": 2, "elder": true}], ["cache", 1128, 96, 1],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 900, 400, "The Sunk Cellar", 0], ["grotto", 420, 640, "Leech Hole", 1],
		]},
	# ============================================================ SPOREHOLLOW
	# A forest of mushrooms. The road comes in by the south-east pass and climbs north-west to the crossroads between the Spore Shrine and the Glimmer
	# Pools; from there it swings east of the pools and north-west to the pass. The Glowwater runs out of Sporefall Lake in the east, under the road, and
	# south-west to the cove: the Rot and the Puffball Meadow lie south of it, everything else north. Sporefall Lake has two islets (boards from the west
	# shore). The Glowdeep in the north is a canyon open only at its west end. The Rot's best chest is in the cup of rock behind the altar.
	"fungal": {"ponds": false, "station": [800, 560],
		"in": [[936, 830], [900, 770], [830, 720], [750, 660], [670, 600], [600, 540], [580, 470], [530, 450]],
		"out": [[540, 440], [600, 380], [590, 290], [520, 200], [450, 120], [424, 50]],
		"plan": [
			# ---- water: Sporefall Lake and its islets, the Glowwater down to the cove, the toad's pond
			["lake", 1040, 420, 56, 36], ["patch", 1040, 420, 9, 7, "land"], ["patch", 1076, 436, 6, 5, "land"],
			["bay", 70, 600, 56, 24],
			["river", [[994, 440], [900, 474], [800, 506], [700, 530], [630, 566], [560, 622], [470, 656], [370, 644], [280, 606], [190, 600], [120, 600]], 2.0],
			["lake", 560, 762, 14, 9],
			# ---- rock: the Glowdeep, the cup behind the Rot's altar, a scarp above Hulk Hollow
			["cliff", [[640, 152], [720, 144], [800, 152], [880, 148], [896, 172], [880, 196], [800, 200], [720, 196], [640, 192]], 3.0],
			["cliff", [[204, 702], [212, 724], [240, 736], [268, 724], [276, 702]], 3.0],
			["cliff", [[760, 362], [820, 344], [880, 358]], 3.0],
			# ---- ground
			["patch", 300, 440, 22, 13, "soil"], ["patch", 240, 700, 30, 20, "soil"], ["patch", 240, 702, 12, 9, "ruin_floor"], ["patch", 820, 420, 14, 10, "soil"], ["patch", 1080, 760, 20, 14, "meadow"],
			["patch", 800, 560, 15, 11, "path"], ["patch", 140, 618, 10, 8, "sand"], ["patch", 936, 838, 16, 10, "meadow"],
			["clear", 300, 440, 22, 13], ["clear", 240, 700, 30, 20], ["clear", 820, 420, 14, 10], ["clear", 1080, 760, 20, 14], ["clear", 800, 560, 16, 12], ["clear", 140, 618, 10, 8], ["clear", 936, 838, 16, 10],
			["clear", 220, 220, 80, 50], ["clear", 760, 172, 130, 20], ["clear", 1040, 420, 9, 7], ["clear", 1076, 436, 6, 5], ["clear", 140, 440, 12, 9],
			# ---- tracks
			["track", [[750, 660], [780, 610], [798, 568]]],
			["track", [[540, 226], [600, 182], [644, 172], [860, 172]]],
			["track", [[436, 395], [380, 420], [324, 438]]], ["track", [[278, 440], [200, 440], [154, 440]]], ["track", [[160, 446], [220, 540], [240, 600], [240, 680]]],
			["track", [[380, 270], [300, 240], [236, 222]]], ["track", [[520, 200], [440, 250], [380, 270]]],
			["track", [[600, 380], [700, 400], [804, 422]]], ["track", [[834, 422], [900, 420], [980, 420]]], ["boards", [[980, 420], [1033, 420]]], ["boards", [[1048, 422], [1048, 436]]], ["boards", [[1048, 436], [1071, 436]]],
			["track", [[900, 770], [1000, 770], [1060, 762]]], ["track", [[226, 690], [180, 650], [148, 624]]],
			# ---- Southgate. Nothing hunts here
			["ring", ["tree_shroomtree0", "tree_shroomtree1"], 936, 838, 19, 12, 14], ["strew", ["flower_glow", "mushrooms", "fern"], 936, 838, 15, 9, 36],
			["one", "lantern_post", 930, 846], ["one", "lantern_post", 944, 826], ["one", "bench", 926, 836], ["spring", 950, 830], ["haunt", 936, 838, 36, {"calm": true}], ["haunt", 480, 441, 34, {"calm": true}],
			["wood", ["bush_swamp", "bush_swamp", "tree_shroomtree0"], 890, 844, 14, 9, 36], ["cache", 888, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "glowshrooms", 800, 560, 14, 10, 14], ["one", "lantern_post", 792, 570], ["one", "lantern_post", 808, 570], ["one", "crate", 811, 566], ["one", "barrel", 789, 566], ["haunt", 800, 560, 30, {"calm": true}],
			# ---- the Capwood: the caps stand thick, and the oldest of them walks
			["grove", ["tree_shroomtree0", "tree_shroomtree1"], 220, 220, 80, 50, 600], ["strew", ["glowshrooms", "mushrooms", "fern", "rock_moss"], 220, 220, 76, 46, 220],
			["shrine", 220, 216, "hp"], ["ring", "flower_glow", 220, 217, 6, 4, 12], ["rare", "The Morel King", "elder_morel", 170, 240], ["cache", 272, 190, 2], ["haunt", 220, 220, 64, {"foe": "mA", "n": [2, 3]}], ["cache", 300, 70, 1],
			# ---- the rotters' farm
			["post", "fungal_farm", 300, 440], ["cache", 380, 492, 2], ["haunt", 400, 560, 50, {"foe": "f1", "n": [2, 3]}],
			# ---- the old circle in the west
			["ring", ["menhir0", "menhir1"], 140, 440, 9, 6, 8], ["ring", "glowshrooms", 140, 440, 12, 8, 14], ["shrine", 140, 438, "crit"], ["cache", 108, 470, 1], ["haunt", 150, 340, 50, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- the Rot, south of the Glowwater: the priests' altar, and the cup of rock behind it (0.92.0: an altar gone to rot, lm_rot_altar, and the fen's snags)
			["strew", ["tree_snag0", "mushrooms", "bones", "rock_moss", "tree_snag0"], 240, 700, 28, 18, 70], ["one", "lm_rot_altar", 240, 708], ["one", "brazier", 231, 702], ["one", "brazier", 249, 702], ["shrine", 240, 696, "atk"],
			["one", "banner_fungal", 228, 696], ["one", "banner_fungal", 252, 696], ["cache", 240, 724, 3], ["haunt", 240, 700, 36, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}],
			["wet", "rowboat", 118, 606], ["strew", ["shell", "driftwood", "rock_moss"], 140, 618, 8, 6, 10], ["cache", 143, 621, 2],
			# ---- the Glowdeep: one way in, and something waiting at the far end
			["strew", ["glowshrooms", "glowshrooms", "flower_glow", "rock_moss", "bones"], 760, 172, 110, 14, 150], ["rare", "Glimmerfang", "stalker_spider", 806, 172], ["cache", 874, 172, 2],
			["haunt", 760, 172, 60, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}], ["cache", 620, 118, 1],
			# ---- Hulk Hollow
			["post", "fungal_hollow", 820, 420], ["rare", "The Pale Hulk", "foe_sporehulk", 905, 432], ["cache", 900, 470, 2],      # 0.97.0: the goblins' fort, the old hulk driven up the hollow
			["post", "fungal_glow", 980, 300],
			# ---- Sporefall Lake: the tortoise's islet, and the one beyond it
			["rare", "Old Shellback", "shelf_tortoise", 1040, 420], ["cache", 1077, 437, 3], ["one", "lantern_post", 978, 418], ["wet", "rowboat", 1006, 432], ["scatter", ["glowshrooms", "bush_swamp", "fern"], 1040, 420, 64, 44, 70],
			["haunt", 970, 480, 50, {"foe": "mA", "n": [3, 4]}], ["cache", 1150, 90, 1], ["cache", 1176, 600, 1],
			# ---- the Puffball Meadow. Nothing hunts here
			["strew", ["flower_glow", "flower_glow", "flower_w", "mushrooms"], 1080, 760, 18, 12, 110], ["ring", ["tree_shroomtree0", "tree_shroomtree1"], 1080, 760, 23, 16, 18],
			["shrine", 1080, 756, "mana"], ["spring", 1092, 766], ["cache", 1064, 752, 2], ["haunt", 1080, 760, 40, {"calm": true}],
			# ---- the toad's pond, and what walks the south
			["scatter", ["bush_swamp", "mushrooms", "fern"], 560, 762, 18, 13, 24], ["rare", "Bloat", "rot_toad", 560, 746], ["cache", 584, 770, 1], ["haunt", 700, 760, 60, {"foe": "mB", "n": [2, 2]}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 700, 280, "The Spore Vault", 2], ["grotto", 420, 760, "Glowworm Cave", 3],
		]},
	# ============================================================ STORMCRAG STEPPE
	# Open grass under a big sky. The Long Scarp runs east to west across the south: below it the low plain, where the road comes in by the south-west
	# pass, above it the high steppe. The road climbs through the middle gap in the scarp to the watering hole and the crossroads, and on north to the
	# pass. The Galewater runs from Skywater in the north-west down to the watering hole. The marauders' war camp is in the north-east, the Howling
	# Stones in the west, the Sentinels in the north, Ram's Crag in the far north-east corner, the viper's gulch under the scarp in the south-west.
	"steppe": {"ponds": false, "station": [520, 300],
		"in": [[426, 830], [470, 770], [540, 710], [620, 650], [690, 590], [730, 520], [770, 474]],
		"out": [[820, 400], [800, 330], [830, 250], [860, 170], [876, 90], [880, 40]],
		"plan": [
			# ---- water: Skywater and its islet, and the Galewater down to the watering hole
			["lake", 200, 190, 40, 26], ["patch", 200, 190, 6, 5, "land"],
			["river", [[236, 204], [320, 260], [400, 340], [470, 420], [540, 470], [640, 490], [750, 486]], 1.8],
			# ---- rock: the Long Scarp (three gaps), Ram's Crag, the viper's gulch
			["cliff", [[110, 636], [230, 624], [330, 634]], 3.2], ["cliff", [[366, 640], [470, 660], [560, 692]], 3.2],
			["cliff", [[650, 640], [760, 620], [870, 630]], 3.2], ["cliff", [[910, 628], [1000, 620], [1120, 640], [1220, 632]], 3.2],
			["cliff", [[1118, 122], [1114, 106], [1124, 96], [1140, 96], [1148, 108], [1144, 122], [1130, 126]], 3.0],
			["cliff", [[250, 732], [200, 740], [150, 730], [140, 760], [150, 790], [200, 782], [250, 792]], 3.0],
			# ---- ground
			["patch", 1060, 240, 20, 14, "soil"], ["patch", 320, 560, 16, 11, "soil"], ["patch", 560, 120, 14, 10, "ruin_floor"], ["patch", 1080, 480, 18, 13, "volcanic"], ["patch", 1000, 770, 18, 12, "meadow"],
			["patch", 520, 300, 15, 11, "path"], ["patch", 160, 440, 30, 16, "path"], ["patch", 426, 838, 16, 10, "meadow"],
			["clear", 1060, 240, 20, 14], ["clear", 320, 560, 16, 11], ["clear", 560, 120, 14, 10], ["clear", 1080, 480, 18, 13], ["clear", 1000, 770, 18, 12], ["clear", 520, 300, 16, 12], ["clear", 160, 440, 30, 16], ["clear", 426, 838, 16, 10],
			["clear", 200, 760, 50, 18], ["clear", 1131, 110, 14, 12], ["clear", 200, 190, 6, 5],
			# ---- tracks
			["track", [[750, 391], [650, 350], [540, 306]]], ["track", [[506, 300], [420, 270], [330, 240], [256, 204]]], ["boards", [[200, 222], [200, 194]]],
			["track", [[690, 590], [560, 560], [420, 520], [300, 480], [192, 444]]], ["track", [[360, 764], [350, 700], [348, 640], [330, 566], [300, 480]]],
			["track", [[470, 770], [360, 764], [258, 761]]],
			["track", [[830, 250], [940, 240], [1038, 240]]], ["track", [[860, 170], [760, 150], [660, 130], [576, 122]]], ["track", [[1060, 226], [1090, 170], [1112, 134], [1122, 126]]],
			["track", [[884, 485], [980, 482], [1060, 480]]],
			["track", [[540, 710], [700, 740], [860, 760], [980, 770]]],
			# ---- Southgate. Nothing hunts here
			["ring", "tree_acacia0", 426, 838, 19, 12, 10], ["strew", ["flower_y", "grass", "drygrass"], 426, 838, 15, 9, 40],
			["one", "lantern_post", 420, 846], ["one", "lantern_post", 434, 826], ["one", "bench", 416, 836], ["spring", 440, 830], ["haunt", 426, 838, 36, {"calm": true}], ["haunt", 800, 431, 34, {"calm": true}],
			["wood", ["bush_dry", "bush_dry", "tree_acacia0"], 380, 844, 14, 9, 36], ["cache", 378, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "standing_stone", 520, 300, 14, 10, 8], ["one", "prayer_flags", 520, 290], ["one", "crate", 531, 306], ["one", "barrel", 509, 306], ["haunt", 520, 300, 30, {"calm": true}],
			# ---- Skywater. Nothing hunts here
			["ring", "tree_acacia0", 200, 190, 46, 31, 16], ["scatter", ["reeds", "grass", "flower_y"], 200, 190, 46, 31, 50], ["cache", 201, 190, 3], ["shrine", 250, 198, "mana"], ["one", "prayer_flags", 200, 226],
			["haunt", 200, 190, 52, {"calm": true}], ["cache", 110, 80, 1], ["haunt", 420, 180, 60, {"foe": "mA", "n": [3, 4]}],
			# ---- the Howling Stones
			["row", "standing_stone", 132, 432, 188, 432, 6, 0], ["row", "standing_stone", 132, 448, 188, 448, 6, 0], ["ring", ["menhir0", "menhir1"], 160, 440, 7, 4, 6], ["shrine", 160, 440, "crit"],
			["cache", 126, 440, 2], ["post", "steppe_stones", 170, 504],      # 0.97.0: the raiders camp under the stones
			# ---- the vultures' roost
			["one", "lm_ribcage", 320, 556], ["strew", ["bones", "skull", "tree_dead0", "bone_pile"], 320, 560, 14, 9, 22], ["rare", "Carrionwing", "foe_vulture", 336, 566], ["cache", 302, 568, 1],
			["haunt", 320, 560, 56, {"foe": "mB", "n": [2, 3], "up": 1}], ["haunt", 600, 560, 60, {"foe": "f1", "n": [3, 4], "up": 1}],
			# ---- the marauders' war camp
			["post", "steppe_warcamp", 1060, 240], ["shrine", 990, 200, "atk"], ["cache", 1130, 290, 3],      # 0.97.0: the Khan's stockade
			# ---- Ram's Crag
			["rare", "Stormhorn", "thunder_ram", 1131, 111], ["cache", 1140, 104, 2], ["strew", ["rock_stone", "drygrass"], 1131, 110, 10, 8, 12],
			# ---- the Sentinels
			["one", "lm_dolmen_steppe", 560, 114], ["one", "pillar_steppe", 550, 114], ["one", "pillar_steppe", 570, 114], ["one", "pillar_steppe", 550, 126], ["one", "pillar_steppe", 570, 126],
			["rare", "The Last Sentinel", "stone_sentinel", 560, 123], ["cache", 573, 118, 2], ["cache", 700, 60, 1], ["post", "steppe_sentinels", 560, 182],
			# ---- the storm field
			["one", "lm_storm_spire", 1072, 476], ["one", "lm_storm_spire", 1090, 480], ["one", "lm_storm_spire", 1080, 490], ["strew", ["tree_charred0", "rock_ash", "rock_ash"], 1080, 480, 16, 11, 16], ["cache", 1097, 487, 2],
			["haunt", 1080, 480, 50, {"foe": "mB", "n": [2, 3], "up": 1}],
			# ---- the low plain: Windrest, where nothing hunts; the old bull; the hyenas' ground
			["one", "prayer_flags", 992, 764], ["one", "prayer_flags", 1008, 764], ["one", "prayer_flags", 1000, 778], ["strew", ["flower_y", "flower_y", "grass"], 1000, 770, 16, 10, 70],
			["shrine", 1000, 767, "hp"], ["spring", 1012, 776], ["cache", 985, 763, 2], ["haunt", 1000, 770, 40, {"calm": true}],
			["rare", "Thunderhoof", "plains_bison", 1084, 742], ["haunt", 820, 790, 70, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}], ["haunt", 640, 810, 56, {"foe": "f1", "n": [2, 3]}],
			["cache", 1140, 816, 1], ["cache", 702, 660, 1],
			# ---- the viper's gulch
			["strew", ["rock_stone", "bush_dry", "bones", "drygrass"], 200, 761, 44, 14, 44], ["rare", "Old Rattle", "grass_viper", 200, 761], ["cache", 158, 760, 2], ["haunt", 240, 761, 50, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 560, 780, "The Wolf Hole", 0], ["grotto", 960, 330, "Thunder Cave", 1],
		]},
	# ============================================================ SUNSCAR DUNES
	# Sand and stone. The road comes in by the south-east pass, joins the Sun Road between its obelisks and follows it to the crossroads; from there it
	# runs north past the Palm Well to the pass. The Wadi is a dry river between two walls of rock in the east, open at both ends. Sunbreak, the raiders'
	# fort, is a ring of rock in the north-west with its gate to the south. The Buried City lies in the south-west, the Boneyard in the west, a cactus
	# garden in the north, the Mirage Pools beyond the Wadi's north mouth, the salt flat in the south-east.
	"desert": {"ponds": false, "station": [800, 560],
		"in": [[876, 834], [830, 770], [760, 710], [690, 650], [620, 580], [590, 520], [576, 494], [546, 480], [510, 476], [479, 471]],
		"out": [[474, 440], [470, 380], [430, 300], [380, 220], [350, 130], [342, 50]],
		"plan": [
			# ---- water: there is little. The Mirage Pools, and a cove on the west shore
			["patch", 1090, 140, 24, 17, "land"], ["patch", 1090, 140, 22, 15, "meadow"], ["lake", 1090, 138, 14, 9], ["lake", 1070, 150, 6, 4],
			["bay", 60, 400, 50, 26],
			# ---- rock: the Wadi's two walls, Sunbreak's ring, the tortoise's rock
			["cliff", [[960, 200], [980, 300], [960, 400], [990, 500], [970, 600]], 3.2], ["cliff", [[1010, 200], [1030, 300], [1010, 400], [1040, 500], [1020, 600]], 3.2],
			["cliff", [[194, 222], [182, 218], [176, 200], [182, 184], [200, 178], [218, 184], [224, 200], [218, 218], [206, 222]], 3.0],
			["cliff", [[786, 392], [800, 384], [814, 392]], 2.4],
			# ---- ground
			["river", [[985, 206], [1005, 300], [985, 400], [1015, 500], [995, 594]], 2.0, "path"],
			["patch", 200, 200, 18, 17, "ruin_floor"], ["patch", 300, 760, 14, 9, "ruin_floor"], ["patch", 268, 748, 7, 5, "ruin_floor"], ["patch", 332, 772, 7, 5, "ruin_floor"],
			["patch", 1060, 760, 40, 26, "path"], ["patch", 800, 560, 15, 11, "path"], ["patch", 876, 838, 16, 10, "meadow"],
			["clear", 200, 200, 18, 17], ["clear", 300, 760, 36, 18], ["clear", 1060, 760, 40, 26], ["clear", 800, 560, 16, 12], ["clear", 876, 838, 16, 10], ["clear", 1090, 140, 22, 15],
			["clear", 160, 562, 20, 14], ["clear", 640, 240, 40, 26], ["clear", 800, 400, 10, 8], ["clear", 122, 404, 10, 8],
			# ---- tracks
			["track", [[690, 650], [750, 600], [796, 566]]],
			["track", [[380, 220], [300, 236], [214, 240], [200, 228]]],
			["track", [[620, 580], [520, 650], [420, 720], [324, 758]]], ["track", [[426, 568], [390, 660], [330, 744]]],
			["track", [[350, 530], [280, 548], [184, 560]]],
			["track", [[430, 300], [540, 270], [604, 246]]],
			["track", [[576, 494], [680, 450], [786, 406]]], ["track", [[814, 404], [900, 500], [960, 610], [995, 606]]], ["track", [[985, 196], [1030, 160], [1066, 146]]],
			["track", [[830, 770], [940, 764], [1022, 758]]],
			# ---- Southgate. Nothing hunts here
			["ring", "tree_palm0", 876, 838, 19, 12, 12], ["strew", ["drygrass", "flower_y", "bush_dry"], 876, 838, 15, 9, 30],
			["one", "lantern_post", 870, 846], ["one", "lantern_post", 884, 826], ["one", "bench", 866, 836], ["spring", 890, 830], ["haunt", 876, 838, 36, {"calm": true}], ["haunt", 470, 470, 34, {"calm": true}],
			["wood", ["bush_dry", "bush_dry", "cactus"], 830, 844, 14, 9, 36], ["cache", 828, 846, 1],
			# ---- the caravan rest, round the blimp station
			["ring", "tree_palm0", 800, 560, 14, 10, 8], ["one", "tent_desert", 812, 556], ["one", "urn", 789, 566], ["one", "urn", 790, 567], ["one", "crate", 811, 566], ["haunt", 800, 560, 30, {"calm": true}],
			["one", "wagon", 787, 556],                                     # 0.92.0: a caravan's wagon, unhitched at the rest
			# ---- Sunbreak: the raiders' fort
			["row", "pillar_desert", 200, 216, 200, 196, 3, 5], ["one", "tent_desert", 188, 198], ["one", "tent_desert", 212, 198], ["one", "brazier", 190, 210], ["one", "brazier", 210, 210],
			["one", "banner_desert", 192, 186], ["one", "banner_desert", 208, 186], ["one", "urn", 186, 206], ["one", "cage", 214, 206], ["shrine", 200, 189, "atk"], ["cache", 213, 190, 3],
			["one", "skull_pole", 193, 228], ["one", "skull_pole", 207, 228], ["haunt", 200, 200, 34, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}], ["cache", 140, 300, 1],
			["haunt", 300, 380, 56, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- the cove
			["ring", "tree_palm0", 122, 404, 9, 7, 6], ["wet", "rowboat", 100, 400], ["strew", ["shell", "driftwood", "rock_sand"], 122, 404, 8, 6, 10], ["cache", 124, 406, 2],
			# ---- the Boneyard
			["one", "lm_ribcage", 150, 556], ["one", "lm_ribcage", 172, 568], ["strew", ["bones", "bone_pile", "skull", "rock_sand"], 160, 562, 18, 12, 30], ["rare", "Sandmaw", "foe_dunestalker", 160, 576], ["cache", 140, 566, 2],
			["post", "desert_boneyard", 242, 560],      # 0.97.0: the diggers boil the bones here
			# ---- the Buried City
			["row", "pillar_desert", 288, 760, 312, 760, 3, 6], ["one", "lm_sand_head", 284, 752], ["one", "lm_sand_head", 320, 768], ["one", "lm_obelisk", 300, 748], ["one", "lm_obelisk_broken", 276, 770],      # 0.92.0: the dunes' own sunken head (the swamp keeps its drowned king)
			["one", "urn", 266, 750], ["one", "urn", 270, 746], ["one", "urn", 330, 774], ["rare", "The Sandstone Warden", "sandstone_golem", 300, 766], ["shrine", 268, 744, "crit"], ["cache", 335, 771, 3],
			["strew", ["rock_sand", "bones", "drygrass"], 300, 760, 34, 16, 30], ["haunt", 300, 760, 44, {"foe": "f2", "n": [3, 4], "up": 1}], ["haunt", 540, 770, 56, {"foe": "mB", "n": [2, 2]}], ["cache", 600, 764, 1],
			["post", "desert_dig", 300, 676], ["post", "desert_market", 884, 420],      # 0.97.0: the diggers' dig above the old city, and where they sell what they catch
			# ---- the cactus garden
			["grove", ["cactus"], 640, 240, 40, 26, 160], ["strew", ["drygrass", "rock_sand", "bush_dry"], 640, 240, 38, 24, 50], ["shrine", 640, 238, "hp"], ["rare", "Old Prickle", "prickle_walker", 668, 250], ["cache", 612, 226, 2],
			["haunt", 640, 240, 56, {"foe": "mA", "n": [2, 3]}], ["cache", 700, 70, 1], ["haunt", 700, 520, 56, {"foe": "f1", "n": [2, 3]}],
			# ---- the tortoise's rock
			["rare", "Domeback", "dome_tortoise", 800, 402], ["cache", 812, 406, 1],
			# ---- the Wadi: a dry river between two walls
			["strew", ["rock_sand", "bones", "bush_dry"], 995, 400, 14, 180, 60], ["cache", 1003, 396, 2], ["haunt", 995, 400, 60, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}], ["cache", 1150, 600, 1],
			# ---- the Mirage Pools. Nothing hunts here
			["ring", "tree_palm0", 1090, 140, 20, 14, 14], ["strew", ["flower_y", "flower_w", "drygrass"], 1090, 140, 19, 13, 40], ["shrine", 1090, 152, "mana"], ["spring", 1106, 146], ["cache", 1069, 128, 2],
			["haunt", 1090, 140, 44, {"calm": true}],
			# ---- the salt flat, and the raiders camped on it
			["ring", "spikes", 1040, 756, 13, 9, 18], ["one", "tent_desert", 1032, 752], ["one", "tent_desert", 1048, 752], ["one", "tent_desert", 1040, 762], ["one", "campfire", 1040, 757], ["one", "cage", 1047, 760], ["one", "banner_desert", 1040, 748],
			["one", "wagon", 1031, 761],                                    # 0.92.0: and one the raiders took
			["cache", 1045, 751, 2], ["haunt", 1040, 756, 50, {"foe": "f1", "n": [3, 4], "up": 1}], ["rare", "Sunscale", "sun_cobra", 1088, 772], ["strew", ["rock_sand", "bones", "drygrass"], 1060, 760, 38, 24, 40],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 620, 370, "The Cool Cellar", 2], ["grotto", 224, 640, "The Jackal Hole", 3],
		]},
	# ============================================================ THE BONE BARRENS
	# Red ground, old bones. The road comes in by the south-west pass and climbs north-east past the Ossuary Gate to the crossroads; from there it swings
	# east of the pickers' camp and north to the pass. Mesa Heights in the north-west is a tableland walled all round, with one ramp on its south side.
	# The Titan's spine runs north-east from the skull to the Hand. The Red Wall shuts the Last Field off from the north: go round its west end.
	"barrens": {"ponds": false, "station": [500, 520],
		"in": [[346, 830], [400, 770], [480, 710], [560, 650], [640, 590], [720, 548], [756, 500], [772, 460]],
		"out": [[800, 430], [860, 420], [900, 360], [910, 270], [900, 180], [916, 90], [920, 40]],
		"plan": [
			# ---- water: the Seeps, and nothing else
			["lake", 200, 480, 8, 5], ["lake", 184, 496, 6, 4], ["lake", 216, 500, 7, 5], ["lake", 196, 516, 5, 4], ["lake", 226, 478, 5, 3],
			# ---- rock: Mesa Heights, the Red Wall, the stalker's gully
			["cliff", [[224, 250], [200, 240], [190, 200], [210, 160], [260, 146], [310, 160], [330, 200], [318, 240], [280, 252], [250, 254]], 3.2],
			["cliff", [[840, 600], [940, 580], [1040, 600], [1140, 590]], 3.2],
			["cliff", [[200, 700], [150, 690], [110, 700], [104, 722], [110, 744], [150, 752], [200, 742]], 3.0],
			# ---- ground
			["patch", 1100, 100, 18, 12, "meadow"], ["patch", 600, 780, 16, 11, "soil"], ["patch", 1100, 460, 18, 12, "soil"], ["patch", 500, 520, 15, 11, "path"], ["patch", 346, 838, 16, 10, "path"],
			["clear", 1100, 100, 18, 12], ["clear", 600, 780, 16, 11], ["clear", 1100, 460, 18, 12], ["clear", 500, 520, 16, 12], ["clear", 346, 838, 16, 10],
			["clear", 460, 380, 40, 22], ["clear", 204, 494, 30, 26], ["clear", 1000, 700, 40, 24], ["clear", 1080, 228, 10, 8], ["clear", 260, 200, 60, 44], ["clear", 150, 722, 44, 18],
			# ---- tracks
			["track", [[560, 650], [520, 590], [502, 528]]],
			["track", [[736, 414], [640, 400], [540, 388], [502, 384]]], ["track", [[430, 380], [330, 430], [236, 484]]], ["track", [[330, 430], [290, 340], [240, 266], [238, 246]]],
			["track", [[480, 710], [540, 750], [584, 776]]], ["track", [[640, 590], [740, 640], [840, 690], [958, 700]]],
			["track", [[860, 420], [960, 440], [1080, 458]]], ["track", [[910, 270], [990, 250], [1068, 234]]], ["track", [[900, 180], [1000, 130], [1082, 104]]],
			["track", [[346, 830], [260, 780], [206, 724]]],
			# ---- Southgate. Nothing hunts here
			["ring", "rock_red", 346, 838, 19, 12, 12], ["strew", ["drygrass", "bush_dry", "cactus"], 346, 838, 15, 9, 24],
			["one", "lantern_post", 340, 846], ["one", "lantern_post", 354, 826], ["one", "bench", 336, 836], ["spring", 360, 830], ["haunt", 346, 838, 36, {"calm": true}], ["haunt", 780, 442, 34, {"calm": true}],
			["wood", ["bush_dry", "bush_dry", "tree_dead0"], 300, 844, 14, 9, 36], ["cache", 298, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "skull_pole", 500, 520, 14, 10, 6], ["one", "tent_barrens", 518, 512], ["one", "crate", 513, 528], ["one", "barrel", 489, 526], ["haunt", 500, 520, 30, {"calm": true}], ["haunt", 584, 584, 50, {"foe": "f1", "n": [2, 3]}],
			# ---- the Ossuary Fields: graves in rows, and what will not lie in them
			["post", "barrens_ossuary", 460, 380], ["shrine", 400, 330, "hp"], ["cache", 530, 420, 2], ["cache", 600, 300, 1],      # 0.97.0: the pickers' bone yard
			# ---- the Seeps
			["strew", ["bones", "tree_dead0", "skull", "rock_red"], 204, 494, 28, 24, 40], ["rare", "Black Bubble", "tar_slime", 204, 490], ["cache", 170, 476, 2], ["haunt", 204, 494, 50, {"foe": "mA", "n": [3, 4]}], ["cache", 120, 320, 1],
			# ---- Mesa Heights: one way up
			["strew", ["rock_red", "rock_red", "cactus", "drygrass", "bones"], 260, 200, 56, 40, 130], ["rare", "Redhorn", "mesa_ram", 292, 190], ["ring", ["menhir0", "menhir1"], 260, 172, 7, 4, 6], ["shrine", 260, 172, "crit"],
			["cache", 214, 180, 3], ["haunt", 260, 310, 50, {"foe": "mB", "n": [2, 2], "up": 1}], ["cache", 600, 70, 1],
			# ---- the hyenas' dens
			["ring", "rock_red", 600, 780, 13, 9, 10], ["strew", ["bones", "bone_pile", "skull"], 600, 780, 13, 8, 18], ["rare", "Cackle", "laughing_hyena", 600, 782], ["cache", 622, 788, 2],
			["haunt", 600, 780, 60, {"foe": "mB", "n": [2, 3], "up": 1, "elder": true}],
			# ---- the Last Field, under the Red Wall
			["field", "sword_grave", 972, 688, 10, 5, 6, 6], ["one", "banner_barrens", 968, 684], ["one", "banner_barrens", 1032, 684], ["one", "banner_barrens", 1000, 720], ["strew", ["bones", "bone_pile", "skull", "rock_red"], 1000, 700, 38, 22, 50],
			["shrine", 1000, 682, "atk"], ["cache", 1036, 716, 2], ["cache", 1160, 820, 1], ["post", "barrens_well", 1000, 772],      # 0.97.0: the gravediggers' camp below the field
			# ---- the pickers' dig
			["post", "barrens_dig", 1100, 460], ["cache", 1172, 408, 2], ["haunt", 1000, 380, 56, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- the Titan's spine, and the Hand at the end of it
			["row", "lm_bone_ribs", 936, 326, 1050, 250, 4, 0], ["ring", "rock_red", 1080, 228, 9, 7, 9], ["rare", "The Colossus", "bone_colossus", 1078, 232], ["cache", 1087, 223, 3],
			# ---- the well in the north-east. Nothing hunts here
			["set", "well", 1100, 101, ""], ["ring", ["grave0", "grave1"], 1100, 100, 11, 8, 8], ["strew", ["flower_w", "grass", "flower_w"], 1100, 100, 16, 10, 50], ["shrine", 1100, 93, "mana"], ["spring", 1112, 106], ["cache", 1085, 95, 2],
			["haunt", 1100, 100, 40, {"calm": true}],
			# ---- the stalker's gully
			["strew", ["rock_red", "bones", "bush_dry"], 150, 722, 40, 14, 30], ["rare", "Longrib", "rib_stalker", 150, 722], ["cache", 116, 722, 1], ["haunt", 190, 722, 40, {"foe": "mB", "n": [2, 2], "up": 1}],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 640, 240, "The Marrow Hole", 0], ["grotto", 860, 760, "Pickers' Cellar", 1],
		]},
	# ============================================================ EMBERFALL
	# Fire country. The road comes in by the south-east pass and climbs north-west to the crossroads, keeping south of the lava; from there it bridges the
	# lava river and runs north-west to the pass. The river of lava runs from the caldera east to the Lava Fields, where the Cinder Isle stands in the
	# largest of the burning lakes (boards from the north bank). The Ember Run, a second flow, shuts the cult's sanctum off in the north-west. South of
	# the river: the vents, the Kettles (the one green place), and the drake's roost in the far south-west.
	"volcanic": {"ponds": false, "station": [800, 300],
		"in": [[916, 830], [870, 770], [800, 710], [730, 650], [690, 590], [660, 540]],
		"out": [[530, 440], [540, 380], [520, 320], [470, 250], [430, 170], [406, 90], [402, 50]],
		"plan": [
			# ---- fire: the river on to the Lava Fields, the Cinder Isle, the Ember Run, pools; and the Kettles' water
			["river", [[660, 508], [760, 500], [860, 470], [972, 452]], 1.8],
			["lake", 1020, 440, 50, 32], ["patch", 1020, 440, 10, 7, "land"], ["lake", 1090, 524, 14, 9], ["lake", 960, 544, 10, 7],
			["river", [[330, 110], [318, 220], [340, 320], [322, 396]], 1.6], ["lake", 318, 408, 12, 8],
			["lake", 186, 704, 6, 4],
			["patch", 640, 760, 22, 15, "land"], ["patch", 640, 760, 20, 13, "meadow"], ["lake", 632, 756, 5, 3, "water"], ["lake", 648, 762, 5, 3, "water"], ["lake", 640, 770, 4, 3, "water"],
			# ---- rock: the sanctum's ring, the drake's roost
			["cliff", [[194, 222], [182, 218], [176, 200], [182, 184], [200, 178], [218, 184], [224, 200], [218, 218], [206, 222]], 3.0],
			["cliff", [[230, 680], [200, 672], [174, 684], [166, 704], [178, 724], [204, 732], [230, 724]], 3.0],
			# ---- ground
			["patch", 200, 200, 18, 17, "ruin_floor"], ["patch", 800, 300, 15, 11, "path"], ["patch", 1100, 240, 16, 11, "path"], ["patch", 916, 838, 16, 10, "path"],
			["clear", 200, 200, 18, 17], ["clear", 800, 300, 16, 12], ["clear", 1100, 240, 16, 11], ["clear", 916, 838, 16, 10], ["clear", 640, 760, 20, 13], ["clear", 240, 460, 40, 26],
			["clear", 900, 160, 60, 36], ["clear", 760, 560, 16, 11], ["clear", 1020, 440, 10, 7], ["clear", 200, 702, 30, 26], ["clear", 760, 120, 10, 8],
			# ---- tracks
			["track", [[520, 320], [640, 300], [786, 302]]], ["track", [[800, 312], [880, 380], [940, 430], [962, 440]]], ["boards", [[962, 440], [1012, 440]]],
			["track", [[800, 290], [780, 200], [764, 132]]], ["track", [[780, 200], [850, 170]]], ["track", [[940, 170], [1020, 210], [1084, 238]]],
			["track", [[430, 170], [360, 200], [260, 236], [202, 228]]],
			["track", [[486, 432], [430, 450], [340, 462], [284, 462]]],
			["track", [[510, 566], [440, 620], [340, 670], [244, 700]]],
			["track", [[730, 650], [690, 710], [658, 748]]], ["track", [[690, 590], [740, 570]]],
			# ---- Southgate. Nothing hunts here
			["ring", "rock_obsidian", 916, 838, 19, 12, 12], ["strew", ["rock_ash", "tree_charred0", "bones"], 916, 838, 15, 9, 16],
			["one", "brazier", 910, 846], ["one", "brazier", 924, 826], ["one", "bench", 906, 836], ["spring", 930, 830], ["haunt", 916, 838, 36, {"calm": true}], ["haunt", 520, 462, 34, {"calm": true}],
			["wood", ["rock_ash", "tree_charred0", "rock_obsidian"], 872, 844, 14, 9, 30], ["cache", 870, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "brazier", 800, 300, 14, 10, 6], ["one", "crate", 811, 306], ["one", "urn", 789, 306], ["haunt", 800, 300, 30, {"calm": true}], ["haunt", 700, 400, 56, {"foe": "f1", "n": [2, 3]}],
			# ---- the cult's sanctum, beyond the Ember Run
			["one", "lm_altar", 200, 190], ["ring", "torch", 200, 192, 9, 6, 6], ["one", "brazier", 190, 210], ["one", "brazier", 210, 210], ["one", "tent_volcanic", 188, 202], ["one", "tent_volcanic", 212, 202],
			["one", "banner_volcanic", 190, 186], ["one", "banner_volcanic", 210, 186], ["one", "urn", 186, 208], ["one", "urn", 214, 208], ["shrine", 200, 200, "atk"], ["cache", 214, 189, 3],
			["one", "skull_pole", 193, 228], ["one", "skull_pole", 207, 228], ["haunt", 200, 200, 34, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}],
			# ---- the obsidian maze
			["field", "lm_obsidian_spire", 212, 446, 4, 3, 18, 13], ["strew", ["rock_obsidian", "rock_obsidian", "rock_ash"], 240, 460, 38, 24, 70], ["shrine", 239, 466, "crit"],
			["rare", "Slagheart", "foe_slaggolem", 276, 440], ["cache", 203, 478, 2], ["haunt", 240, 460, 56, {"foe": "mB", "n": [2, 3], "up": 1}], ["cache", 130, 560, 2],
			# ---- the drake's roost
			["strew", ["rock_obsidian", "bones", "rock_ash", "bone_pile"], 200, 702, 26, 22, 30], ["rare", "Emberwing", "ember_drake", 206, 702], ["cache", 178, 694, 2], ["post", "volcanic_roost", 280, 700],      # 0.97.0: where the cult chains its drakes
			["haunt", 380, 620, 56, {"foe": "mA", "n": [3, 4], "up": 1}], ["cache", 420, 700, 1],
			# ---- the Kettles: hot springs, and grass. Nothing hunts here
			["strew", ["flower_w", "grass", "reeds", "flower_y"], 640, 760, 18, 11, 50], ["shrine", 640, 750, "hp"], ["spring", 656, 752], ["cache", 621, 766, 2], ["haunt", 640, 760, 40, {"calm": true}],
			# ---- the vents
			["field", "vent", 750, 554, 4, 3, 6, 5], ["rare", "Scald", "ember_salamander", 778, 566], ["cache", 744, 570, 1], ["post", "volcanic_forge", 650, 560],      # 0.97.0: the cult's forge, west of the vents
			# ---- the Lava Fields and the Cinder Isle
			["rare", "Kiln", "lava_golem", 1018, 441], ["cache", 1027, 437, 3], ["one", "brazier", 960, 436], ["haunt", 1000, 540, 50, {"foe": "mB", "n": [2, 3]}], ["cache", 1150, 330, 1], ["cache", 1150, 760, 1],
			# ---- the Ashfall: burnt trees standing in ash, and the shrine at its edge
			["grove", ["tree_charred0"], 900, 160, 60, 36, 320], ["strew", ["rock_ash", "rock_ash", "bones", "vent"], 900, 160, 56, 32, 120], ["rare", "Sootwing", "soot_bat", 930, 150], ["cache", 870, 181, 2],
			["haunt", 900, 160, 64, {"foe": "mA", "n": [3, 5], "up": 1, "elder": true}], ["ring", "rock_obsidian", 760, 120, 7, 5, 8], ["shrine", 760, 120, "mana"], ["cache", 640, 70, 1],
			# ---- the cultists' camp in the north-east
			["post", "volcanic_cult", 1100, 240], ["cache", 1040, 290, 2],      # 0.97.0: the cult's fort
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 620, 650, "The Steam Cellar", 2], ["grotto", 640, 180, "The Cinder Hole", 3],
		]},
	# ============================================================ THE GLIMMER HIGHLANDS
	# Crystal country. The road comes in by the south-west pass and climbs north-east, west of the Mirror, to the crossroads; from there north through the
	# wide gap in the Shelf to the pass. The Shelf is a wall of rock across the north third: above it Star Lake (boards from the north shore to its isle),
	# the ram's ledge and the ghouls' warrens. The Glimmer Run comes down from Star Lake through the Shelf's narrow gap to the sluice above the mine.
	# The Deep Cut, the cutters' quarry, is a ring of rock in the east with its gate to the west.
	"crystal": {"ponds": false, "station": [510, 612],
		"in": [[406, 836], [450, 780], [520, 720], [600, 660], [670, 590], [690, 520], [704, 470], [730, 450]],
		"out": [[756, 420], [760, 360], [780, 280], [770, 200], [790, 110], [798, 50]],
		"plan": [
			# ---- water: Star Lake and its isle, the Glimmer Run down to the sluice
			["lake", 300, 180, 44, 28], ["patch", 300, 180, 7, 5, "land"],
			["river", [[344, 196], [440, 230], [540, 260], [620, 292], [650, 340], [652, 372]], 1.8], ["lake", 652, 382, 10, 7],
			# ---- rock: the Shelf (two gaps), the Deep Cut, the ram's ledge
			["cliff", [[140, 300], [260, 284], [380, 296], [500, 280], [600, 290]], 3.2], ["cliff", [[640, 290], [700, 300]], 3.2], ["cliff", [[840, 290], [960, 280], [1080, 296], [1190, 286]], 3.2],
			["cliff", [[530, 150], [540, 126], [564, 116], [588, 128], [594, 150]], 3.0],
			# ---- ground
			["patch", 1062, 441, 20, 19, "cave_floor"], ["patch", 220, 720, 20, 13, "fungal"], ["patch", 1040, 160, 16, 11, "soil"], ["patch", 510, 612, 15, 11, "path"], ["patch", 406, 838, 16, 10, "path"],
			["clear", 1062, 441, 20, 19], ["clear", 220, 720, 20, 13], ["clear", 1040, 160, 16, 11], ["clear", 510, 612, 16, 12], ["clear", 406, 838, 16, 10],
			["clear", 1000, 740, 44, 28], ["clear", 180, 480, 20, 14], ["clear", 300, 180, 7, 5], ["clear", 562, 136, 22, 14], ["clear", 600, 800, 10, 8],
			# ---- tracks
			["track", [[600, 660], [550, 630], [516, 618]]],
			["track", [[802, 402], [900, 400], [1000, 440], [1034, 454]]],
			["track", [[600, 660], [760, 700], [900, 730], [958, 738]]],
			["track", [[504, 612], [400, 560], [290, 510], [204, 484]]], ["track", [[406, 836], [320, 780], [242, 728]]],
			["track", [[770, 200], [640, 180], [480, 190], [380, 150], [304, 142]]], ["boards", [[300, 146], [300, 176]]], ["track", [[640, 180], [600, 170], [564, 156]]],
			["track", [[770, 200], [900, 180], [1022, 162]]],
			# ---- Southgate. Nothing hunts here
			["ring", "tree_crystaltree0", 406, 838, 19, 12, 12], ["strew", ["flower_glow", "rock_glim", "glowshrooms"], 406, 838, 15, 9, 24],
			["one", "lamp", 400, 846], ["one", "lamp", 414, 826], ["one", "bench", 396, 836], ["spring", 420, 830], ["haunt", 406, 838, 36, {"calm": true}], ["haunt", 760, 442, 34, {"calm": true}],
			["wood", ["rock_glim", "crystal_c", "tree_crystaltree0"], 362, 844, 14, 9, 30], ["cache", 360, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "lamp", 510, 612, 14, 10, 6], ["one", "crate", 521, 618], ["one", "crate", 522, 619], ["one", "barrel", 499, 618], ["haunt", 510, 612, 30, {"calm": true}], ["haunt", 560, 540, 50, {"foe": "f1", "n": [2, 3]}],
			# ---- Star Lake, up on the Shelf. Nothing hunts here
			["ring", "tree_crystaltree0", 300, 180, 50, 33, 16], ["scatter", ["flower_glow", "rock_glim", "glowshrooms"], 300, 180, 52, 35, 60], ["cache", 301, 181, 3], ["shrine", 256, 208, "mana"],
			["haunt", 300, 180, 52, {"calm": true}], ["rare", "Starcrown", "star_stag", 226, 140], ["cache", 480, 70, 1],
			# ---- the ram's ledge
			["rare", "Glasshorn", "quartz_ram", 562, 140], ["cache", 562, 124, 2], ["strew", ["rock_glim", "crystal_c"], 562, 136, 18, 10, 14], ["haunt", 560, 190, 50, {"foe": "mA", "n": [3, 4]}],
			# ---- the ghouls' warrens
			["post", "crystal_warrens", 1040, 160], ["cache", 968, 212, 2],      # 0.97.0
			# ---- the Deep Cut: the cutters' quarry
			["post", "crystal_mine", 1062, 441], ["shrine", 990, 392, "atk"], ["cache", 1130, 480, 3],      # 0.97.0: the cut opened wide, cranes over it
			["haunt", 1062, 441, 30, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}], ["haunt", 940, 400, 44, {"foe": "f2", "n": [2, 3]}], ["cache", 1150, 600, 1],
			# ---- the geode fields
			["post", "crystal_claims", 1000, 740], ["strew", ["rock_glim", "flower_glow", "glowshrooms"], 1000, 740, 42, 26, 50], ["rare", "Geodeback", "geode_crab", 1090, 700], ["cache", 1070, 790, 2], ["cache", 1150, 820, 1], ["haunt", 900, 620, 56, {"foe": "mB", "n": [2, 3]}],
			# ---- the warden's stand in the west
			["one", "lm_great_crystal", 170, 474], ["one", "lm_great_crystal", 190, 474], ["one", "lm_great_crystal", 180, 490], ["ring", ["crystal_c", "crystal_p"], 180, 480, 17, 11, 14], ["rare", "The Quartz Warden", "crystal_golem", 180, 481],
			["shrine", 180, 468, "crit"], ["cache", 159, 486, 2], ["haunt", 180, 480, 56, {"foe": "mB", "n": [2, 3], "up": 1}], ["cache", 130, 600, 1], ["haunt", 400, 400, 56, {"foe": "mA", "n": [3, 4], "up": 1}], ["cache", 560, 480, 1],
			# ---- Wisp Hollow. Nothing hunts here
			["strew", ["flower_glow", "flower_glow", "glowshrooms"], 220, 720, 18, 11, 100], ["ring", "tree_crystaltree0", 220, 720, 23, 16, 14], ["shrine", 220, 716, "hp"], ["spring", 232, 726], ["cache", 205, 712, 2],
			["haunt", 220, 720, 40, {"calm": true}],
			# ---- the serpent's coil
			["ring", ["crystal_c", "crystal_p"], 600, 800, 9, 7, 10], ["rare", "Prismcoil", "gem_serpent", 600, 800], ["cache", 619, 808, 2],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 900, 520, "The Geode", 0], ["grotto", 420, 480, "The Singing Cave", 1],
		]},
	# ============================================================ FROSTREACH
	# The end of the road. It comes in by the south-east pass and climbs north-west to the crossroads between the Icebound Ship and the Frost Gate; there
	# is no pass beyond. Glasswater in the west is a lake frozen hard enough to walk on, with the trolls' throne on the rise in the middle of it. The
	# Yeti Peaks in the north are a ring of rock entered from the south-west, with a wall across the inside. The Icewall runs across the north-east.
	"tundra": {"ponds": false, "station": [840, 612],
		"in": [[796, 836], [770, 770], [740, 700], [700, 640], [660, 590], [630, 520], [612, 470]],
		"plan": [
			# ---- ice and water: Glasswater and the rise in it, the seals' bay, the warm spring in the vale
			["lake", 260, 420, 90, 56, "ice"], ["patch", 260, 420, 12, 9, "tundra"],
			["bay", 1200, 420, 70, 36],
			["patch", 260, 740, 18, 12, "land"], ["patch", 260, 740, 16, 10, "meadow"], ["lake", 266, 746, 5, 3],
			# ---- rock: the Yeti Peaks, the Icewall
			["cliff", [[560, 206], [520, 196], [510, 140], [540, 90], [600, 72], [660, 90], [690, 140], [680, 196], [640, 208], [600, 210]], 3.2], ["cliff", [[560, 170], [600, 160], [640, 170]], 3.0],
			["cliff", [[820, 300], [920, 290], [1020, 304], [1100, 296]], 3.2],
			# ---- ground
			["patch", 240, 180, 18, 12, "path"], ["patch", 1040, 780, 16, 11, "path"], ["patch", 840, 612, 15, 11, "path"], ["patch", 796, 838, 16, 10, "path"],
			["clear", 240, 180, 18, 12], ["clear", 1040, 780, 16, 11], ["clear", 840, 612, 16, 12], ["clear", 796, 838, 16, 10], ["clear", 260, 420, 12, 9], ["clear", 260, 740, 60, 36],
			["clear", 1000, 560, 36, 22], ["clear", 600, 130, 80, 66], ["clear", 1040, 150, 12, 9], ["clear", 420, 620, 56, 34], ["clear", 1116, 424, 12, 16],
			# ---- tracks
			["track", [[740, 700], [800, 650], [836, 620]]], ["track", [[846, 612], [920, 590], [966, 566]]], ["track", [[1030, 560], [1080, 500], [1112, 444]]],
			["track", [[516, 356], [420, 290], [320, 220], [258, 188]]], ["track", [[516, 356], [420, 380], [352, 404]]],
			["track", [[796, 836], [900, 810], [1022, 784]]],
			["track", [[636, 398], [760, 330], [800, 250], [900, 190], [1026, 154]]], ["track", [[516, 356], [540, 280], [576, 218]]],
			["track", [[536, 470], [460, 540], [430, 600]]], ["track", [[430, 640], [340, 700], [290, 730]]],
			# ---- Southgate. Nothing hunts here
			["ring", ["tree_snowpine0", "tree_snowpine1"], 796, 838, 19, 12, 14], ["strew", ["frostgrass", "bush_frost", "rock_snow"], 796, 838, 15, 9, 24],
			["one", "lantern_post", 790, 846], ["one", "lantern_post", 804, 826], ["one", "bench", 786, 836], ["spring", 810, 830], ["haunt", 796, 838, 36, {"calm": true}], ["haunt", 600, 432, 34, {"calm": true}],
			["wood", ["bush_frost", "bush_frost", "tree_snowpine0"], 752, 844, 14, 9, 36], ["cache", 750, 846, 1],
			# ---- the landing, round the blimp station
			["ring", "cairn", 840, 612, 14, 10, 6], ["one", "lantern_post", 832, 622], ["one", "lantern_post", 848, 622], ["one", "crate", 851, 618], ["one", "barrel", 829, 618], ["haunt", 840, 612, 30, {"calm": true}],
			["haunt", 760, 540, 50, {"foe": "f1", "n": [2, 3]}], ["cache", 860, 440, 1],
			# ---- Glasswater: the trolls' throne on the rise in the middle of the ice
			["strew", ["icespike", "icespike", "rock_snow"], 260, 420, 86, 52, 70],
			["ring", "icespike", 260, 420, 11, 8, 10], ["one", "lm_altar", 260, 415], ["one", "brazier", 252, 422], ["one", "brazier", 268, 422], ["one", "banner_tundra", 252, 414], ["one", "banner_tundra", 268, 414], ["one", "bone_pile", 254, 426],
			["shrine", 260, 424, "atk"], ["cache", 267, 418, 3], ["haunt", 260, 420, 26, {"foe": "f2", "n": [3, 4], "up": 2, "elder": true}], ["cache", 120, 600, 1],
			# ---- the trolls' camp in the north-west
			["post", "tundra_camp", 240, 180], ["cache", 310, 230, 2], ["cache", 120, 80, 1], ["haunt", 440, 300, 50, {"foe": "mA", "n": [3, 4], "up": 1}],
			# ---- the Yeti Peaks: in by the south-west, round the wall, and up
			["strew", ["rock_snow", "icespike", "bones", "bone_pile"], 600, 130, 70, 56, 90], ["rare", "Old Frostmane", "foe_yeti", 600, 122], ["cache", 600, 90, 3], ["shrine", 652, 150, "crit"],
			["haunt", 600, 130, 60, {"foe": "mB", "n": [2, 3], "up": 1, "elder": true}], ["haunt", 820, 190, 56, {"foe": "mB", "n": [2, 2], "up": 1}],
			# ---- the golem's rest, beyond the Icewall
			["ring", "icespike", 1040, 150, 10, 7, 12], ["rare", "Glacierheart", "ice_golem", 1040, 150], ["cache", 1053, 143, 2], ["cache", 1160, 80, 1],
			# ---- the seals' shore
			["strew", ["rock_snow", "icespike", "frostgrass"], 1116, 424, 10, 14, 16], ["rare", "Ivory", "tusk_seal", 1130, 400], ["cache", 1150, 470, 2], ["post", "tundra_seals", 1076, 462],
			# ---- the barrows of the wraiths
			["post", "tundra_barrows", 1000, 560], ["strew", ["rock_snow", "icespike", "bones"], 1000, 560, 34, 20, 20], ["shrine", 1000, 502, "mana"], ["cache", 1074, 606, 2],
			# ---- the rimestalkers' dens in the south-east
			["ring", "rock_snow", 1040, 780, 14, 9, 12], ["one", "tent_tundra", 1034, 776], ["one", "tent_tundra", 1046, 776], ["one", "campfire", 1040, 781], ["one", "bone_pile", 1032, 784], ["cache", 1047, 786, 2],
			["haunt", 1040, 780, 50, {"foe": "f1", "n": [3, 4], "up": 1}],
			# ---- the lynx's wood
			["grove", ["tree_snowpine0", "tree_snowpine1"], 420, 620, 56, 34, 290], ["strew", ["frostgrass", "bush_frost", "rock_snow"], 420, 620, 52, 30, 80], ["rare", "Palefang", "frost_lynx", 420, 622], ["cache", 460, 640, 1],
			["haunt", 420, 620, 56, {"foe": "mA", "n": [3, 4]}],
			# ---- the elk's vale: a warm spring, and grass. Nothing hunts here
			["grove", ["tree_snowpine0", "tree_snowpine1"], 260, 740, 60, 36, 300], ["strew", ["flower_w", "grass", "frostgrass"], 260, 740, 15, 9, 50], ["shrine", 260, 732, "hp"], ["spring", 250, 738], ["cache", 238, 750, 2],
			["haunt", 260, 740, 44, {"calm": true}], ["rare", "Whitetine", "winter_elk", 332, 772],
			# ---- the secret caves: a mouth under a knuckle of rock, off the paths
			["grotto", 820, 760, "The Bear Hole", 2], ["grotto", 400, 180, "The Blue Cave", 3],
		]},
}

static func lay(w: World) -> void:
	var trunk := []
	for i in 12:
		var b: String = w.order[i]; var heart := Vector2(w.centers[b]); var o := Vector2(0, w.zone_y0(i)); var Z: Dictionary = ZONES.get(b, {})
		# the way in from the south: the North Gate for the first zone, the pass through the ridge below for every other
		var from := Vector2(w.gate_tile()) + Vector2(0, -2) if i == 0 else Vector2(w.pass_tile(i - 1)) + Vector2(0, 9)
		## 0.72.0: the main road of a region is one road: laid as a single curve from where it begins, through each crossroads, to where it ends, so it
		## never turns a corner at a crossroads or where one zone meets the next.
		if i % 3 == 0:                                                 # 1.5.0: a later region's road begins on the far bank of the barrier below it
			trunk = [from] if i == 0 else [Vector2(w.pass_tile(i - 1)) + Vector2(0, -w.barrier_half(i - 1, float(w.pass_tile(i - 1).x)) - 4.0)]
		## It goes from crossroads to crossroads by the easiest line (the old waypoints led to the gated passes, which are gone).
		var towns := _villages_of(b, i, w)                                # 1.5.0: the main road keeps out of the villages (each has its own gate and lanes)
		if not trunk.is_empty(): trunk += way(w, trunk[-1], heart, i * 11 + 1, _camp_of(w, b), towns)
		else: trunk = [heart]
		if i < 11 and i % 3 == 2:                                      # 1.5.0: the road runs on to the near bank of the barrier, where a way over is first looked for
			var pb := w.pass_tile(i); trunk += way(w, heart, Vector2(pb) + Vector2(0, w.barrier_half(i, float(pb.x)) + 4.0), i * 11 + 2, _camp_of(w, b), towns)
		if i % 3 == 2 or i == 11: path(w, trunk, 1.5, true); trunk = []
		if i < 11 and i % 3 == 2: w.passes.append({"kind": "pass", "k": i, "biome": b, "tiles": [], "shut": false, "sea": true, "tx": w.pass_tile(i).x, "ty": w.pass_tile(i).y})      # a barrier: nothing to walk through until a way is built
		elif i < 11:
			var p := w.pass_tile(i)
			trunk += way(w, heart, Vector2(p), i * 11 + 2, _camp_of(w, b), towns)      # it crosses into the next zone at the same place as ever: the way in is where people look for it
			w.plan_clear(p, 4, 6)
			var tiles := []
			for dx in [-1, 0, 1]: tiles.append(Vector2i(p.x + dx, p.y))
			var shut := false                                        # 0.69.0: inside a region nothing bars the way: the road simply runs on into the next zone
			if shut:
				for t in tiles: w.solid_extra[t.y * World.N + t.x] = true
			var pp := {"kind": "pass", "tx": p.x, "ty": p.y, "biome": b, "slot": -1, "k": i, "tiles": tiles, "shut": shut, "name": "The pass to %s" % String(DB.BIOME[w.order[i + 1]].name)}
			w.passes.append(pp)                                       # kept for who asks about passes; no longer a place on the map
		# the blimp stations: 1.5.0: three in every zone, the first included, each a clearing at the end of a track of its own. The first is the
		# zone's own (as it always was), laid here; the other two (more_stations) lie in the zone's west and east, once its water and rock are known.
		var want0: Vector2i = (Vector2i(int(Z.station[0]), int(Z.station[1]) + w.zone_y0(i)) if Z.has("station") else w.centers[b] + Vector2i(int(World.STATION[i][0]), int(World.STATION[i][1]))) if i > 0 else w.centers[b] + Vector2i(220, 120)
		var site := w._find_site(want0, 8)
		Landing.ground(w, site, b, 0)
		w.stations[b] = site + Vector2i(-1, -2)
		if i > 0 and not Z.has("station"): wander(w, heart, Vector2(site) + Vector2(0, 3), 1.15, i * 11 + 3, _camp_of(w, b))
		w.plan_pois.append({"kind": "station", "si": 0, "tx": site.x, "ty": site.y + 2, "biome": b, "slot": -1, "name": World.station_name(b, 0)})
	w.plan_clear(w.gate_tile() + Vector2i(0, -6), 4, 7)

static func _villages_of(b: String, i: int, w: World) -> Array:
	## The villages of a zone as [middle, how far round them a road keeps]: known from the plan before anything is laid.
	var out := []
	for f in (ZONES.get(b, {}) as Dictionary).get("plan", []):
		if String(f[0]) != "post": continue
		var V := Outpost.village(String(f[1]))
		if not V.is_empty(): out.append([Vector2(float(f[2]), float(f[3]) + w.zone_y0(i)), Vector2(float(V.w), float(V.h)).length() * 0.5 + 4.0])
	return out

static func more_stations(w: World) -> void:
	## 1.5.0: each zone's second and third stations (its West Field and East Field), laid once the zone's ground is (its water and rock known) and
	## before the roads, which find their own way to them. Each is a clearing on open ground that can be walked to from the zone's crossroads,
	## clear of the villages, the hunting grounds and the named beasts' lairs.
	RoadNet._load()
	for i in 12:
		var b: String = w.order[i]; var Z: Dictionary = ZONES.get(b, {}); var y0 := w.zone_y0(i)
		var wants: Array = [Vector2i(int(World.N * 0.24), y0 + int(World.ZH * 0.32)), Vector2i(int(World.N * 0.76), y0 + int(World.ZH * 0.68))]
		if i % 2 == 1: wants = [Vector2i(int(World.N * 0.24), y0 + int(World.ZH * 0.68)), Vector2i(int(World.N * 0.76), y0 + int(World.ZH * 0.32))]      # zigzag from zone to zone
		var keep_off := []
		for f in Z.get("plan", []):
			match String(f[0]):
				"haunt": keep_off.append([Vector2(float(f[1]), float(f[2]) + y0), float(f[3]) + 14.0])
				"rare": keep_off.append([Vector2(float(f[3]), float(f[4]) + y0), 16.0])
		for rc in w.village_rects: keep_off.append([(rc as Rect2).get_center(), (rc as Rect2).size.length() * 0.5 + 16.0])
		for k in w.stations: keep_off.append([Vector2(w.stations[k]), 60.0])
		# finding them walks the zone's ground, which takes a while: what was found is kept beside the roads in data/roads.json (--bake-roads),
		# under a digest of what it was found from, and only found again when that has changed
		var sig := _stations_sig(w, i, wants, keep_off); var kept = (RoadNet.baked.get("stations", {}) as Dictionary).get(b, null); var sites := []
		if kept is Dictionary and String(kept.get("sig", "")) == sig and not RoadNet.force and not OS.get_cmdline_user_args().has("--bake-roads"):
			for s in kept.s: sites.append(Vector2i(int(s[0]), int(s[1])))
		else:
			var reach := _reach(w, i)
			for si in [1, 2]: var s2 := _station_site(w, wants[si - 1], keep_off, reach); sites.append(s2); keep_off.append([Vector2(s2), 60.0])
		if not RoadNet.fresh.has("stations"): RoadNet.fresh["stations"] = {}
		RoadNet.fresh.stations[b] = {"sig": sig, "s": sites.map(func(s): return [s.x, s.y])}
		for si in [1, 2]:
			var site: Vector2i = sites[si - 1]
			Landing.ground(w, site, b, si)
			w.stations["%s#%d" % [b, si]] = site + Vector2i(-1, -2)
			w.plan_pois.append({"kind": "station", "si": si, "tx": site.x, "ty": site.y + 2, "biome": b, "slot": -1, "name": World.station_name(b, si)})

static func _stations_sig(w: World, i: int, wants: Array, keep_off: Array) -> String:
	## A digest of what a zone's further stations are found from: everything laid by hand on its ground so far, and what they keep clear of.
	var zr := w.zone_rect(i); var seen := {}; var parts := PackedStringArray(["st1", str(wants), str(keep_off), str(w.barrier_half(i, 640.0))])
	for by in range(maxi(0, zr.position.y) / World.BUCKET, zr.end.y / World.BUCKET + 1):
		for bx in range(0, World.N / World.BUCKET + 1):
			for st in w.plan_stamps.get(by * 1000 + bx, []):
				if seen.has(st.n): continue
				seen[st.n] = true
				if int(st.k) == 2: parts.append("%d %s m %d %d %d" % [int(st.n), st.g, int(st.x0), int(st.y0), hash(st.m)])
				elif int(st.k) == 0: parts.append("%d %s %d %d %d %d" % [int(st.n), st.g, roundi(st.cx), roundi(st.cy), roundi(st.rx * 10.0), roundi(st.ry * 10.0)])
				else: parts.append("%d %s %d %d %d %d %d" % [int(st.n), st.g, roundi(st.ax * 10.0), roundi(st.ay * 10.0), roundi(st.vx * 10.0), roundi(st.vy * 10.0), roundi(st.r * 10.0)])
	return "\n".join(parts).md5_text()

const REACH_CELL := 4              # the grid a zone's open ground is walked on to find where a station can go, in tiles

static func _open(w: World, t: Vector2i) -> bool:
	return w._land(t) and not w.plan_wet(t) and not w.plan_hit(t, ["rock", "water", "lava"]) and w.barrier_at(t) < 0

static func _reach(w: World, i: int) -> Dictionary:
	## Which cells of zone i's ground can be walked to from its crossroads, as the plan lays it (water, rock and barriers): one byte a cell.
	var zr := w.zone_rect(i); var C := REACH_CELL; var W := zr.size.x / C; var H := zr.size.y / C
	var can := PackedByteArray(); can.resize(W * H); var seen := PackedByteArray(); seen.resize(W * H)
	var open := func(cx: int, cy: int) -> bool: return _open(w, zr.position + Vector2i(cx * C + C / 2, cy * C + C / 2))
	var h: Vector2i = (w.centers[w.order[i]] - zr.position) / C; var start := -1
	for r in 12:                                                     # the crossroads, or the nearest open cell to it
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var cx := h.x + dx; var cy := h.y + dy
				if start < 0 and cx >= 0 and cy >= 0 and cx < W and cy < H and open.call(cx, cy): start = cy * W + cx
		if start >= 0: break
	if start < 0: return {"zr": zr, "W": W, "H": H, "can": can}
	var q := PackedInt32Array([start]); seen[start] = 1; can[start] = 1; var head := 0
	while head < q.size():
		var cur := q[head]; head += 1; var cx := cur % W; var cy := cur / W
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var nx: int = cx + d.x; var ny: int = cy + d.y
			if nx < 0 or ny < 0 or nx >= W or ny >= H or seen[ny * W + nx] == 1: continue
			seen[ny * W + nx] = 1
			if open.call(nx, ny): can[ny * W + nx] = 1; q.append(ny * W + nx)
	return {"zr": zr, "W": W, "H": H, "can": can}

static func _station_site(w: World, want: Vector2i, keep_off: Array, reach: Dictionary) -> Vector2i:
	## A clearing for one of a zone's further stations: the nearest to where it is wanted that lies on open ground that can be walked to, well
	## clear of water and rock all round, and of what keep_off lists ([middle, how far]).
	var zr: Rect2i = reach.zr; var C := REACH_CELL; var W: int = reach.W; var H: int = reach.H; var can: PackedByteArray = reach.can
	var walkable := func(p: Vector2i) -> bool:
		var c := (p - zr.position) / C
		return c.x >= 0 and c.y >= 0 and c.x < W and c.y < H and can[c.y * W + c.x] == 1
	for ring in range(0, 90):
		for a in range(0, maxi(1, ring * 6)):
			var ang: float = a * TAU / float(maxi(1, ring * 6)); var p := want + Vector2i(int(cos(ang) * ring * 3), int(sin(ang) * ring * 3))
			if p.y - zr.position.y < 30 or zr.end.y - p.y < 30 or not walkable.call(p): continue
			var clear := true
			for k in keep_off:
				if Vector2(p).distance_to(k[0]) < float(k[1]): clear = false; break
			if not clear: continue
			var ok := true                                             # well inland and out of the water: a field at the water's edge gets its road from one side only
			for y in range(p.y - 15, p.y + 16, 3):
				for x in range(p.x - 15, p.x + 16, 3):
					if not _open(w, Vector2i(x, y)): ok = false; break
				if not ok: break
			if ok: return p
	return w._find_site(want, 8)

static func dress(w: World, part := -1) -> void:
	## part 0: the ground of every zone; part 1: what is set down on it (0.88.0: RoadNet lays the roads between the two).
	for i in 12:
		var b: String = w.order[i]
		if not ZONES.has(b): continue
		var rng := RandomNumberGenerator.new(); rng.seed = hash([World.LAND_SEED, b, 78])
		IslePlan.lay_feats(w, b, ZONES[b].plan, Vector2i(0, w.zone_y0(i)), rng, [0] if part == 0 else ([1, 2] if part == 1 else [0, 1, 2]))
		if part == 0: continue
		if i >= 1:
			# 0.55.0: the zone's rare material is no longer found in clumps. Twenty-eight single lodes are scattered over the whole zone, well apart,
			# on open ground: rare to come across, but always some standing somewhere.
			var kind: String = IslePlan.VEIN_REGION[G.region_of(b)]; var got: Array = []; var y0: int = w.zone_y0(i)
			if kind != "":
				for tries in 4000:
					if got.size() >= LODES: break
					var t := Vector2i(rng.randi_range(40, World.N - 40), y0 + rng.randi_range(30, World.ZH - 30)); var near := false
					for q in got:
						if Vector2(q - t).length() < 70.0: near = true; break
					if near or not w._land(t) or w.plan_wet(t) or w.plan_hit(t, ["road"]) or w.blocked(Vector2(t.x * 16 + 8, t.y * 16 + 8)): continue
					if not (w._land(t + Vector2i(0, 1)) and w._land(t + Vector2i(1, 0)) and w._land(t + Vector2i(-1, 0)) and w._land(t + Vector2i(0, -1))): continue
					if IslePlan._put(w, "vein_" + kind, t, 1): got.append(t)
		_ore_beds(w, b, i)
		dressing(w, b, i)

static var _dress := {}
static func dress_data() -> Dictionary:
	if OS.get_cmdline_user_args().has("--undressed"): return {}         # the land alone, for the script that draws the dressing
	if _dress.is_empty() and FileAccess.file_exists("res://data/dress.json"): _dress = JSON.parse_string(FileAccess.get_file_as_string("res://data/dress.json"))
	return _dress
static func dress_ground(w: World) -> void:
	## 1.7.0: the ground a dressed zone's fields and woods stand on, known before anything is laid (World._wild reads it).
	w.dress_g.clear(); w.dressed.clear(); w.scenery.clear(); w.sites.clear(); w.flats.clear(); w.seams.clear(); w.seam_of.clear(); w.garden_of.clear(); w.gardens.clear()
	for b in dress_data():
		var D: Dictionary = _dress[b]; var y0: int = w.zone_y0(w.order.find(b)); var g: Array = D.ground; w.dressed[b] = true
		for q in range(0, g.size(), 4):
			var id := int(w.gi[String(D.kinds[int(g[q + 3])])]); var row := (y0 + int(g[q])) * World.N
			for x in range(int(g[q + 1]), int(g[q + 2]) + 1): w.dress_g[row + x] = id
		for st in D.sites: var e: Dictionary = (st as Dictionary).duplicate(); e["biome"] = b; e["tx"] = int(st.x); e["ty"] = int(st.y) + y0; w.sites.append(e)
static func dressing(w: World, b: String, i: int) -> void:
	## What stands in a dressed zone (data/dress.json, made by art_src/zone_dress.py). A name that ends in "!" is scenery: it is there to be looked at,
	## walked round and hidden behind, and an axe does nothing to it.
	if not dress_data().has(b): return
	var P: Dictionary = _dress[b].props; var y0: int = w.zone_y0(i); IslePlan.cur = b + " dressing"
	for q in w.placed.keys():                                         # the trees its plan stood up are scenery as well: the ones to fell stand together, in the timber stands
		if String(w.placed[q]).begins_with("tree_") and int(q) / World.N >= y0 and int(q) / World.N < y0 + World.ZH: w.scenery[q] = true
	for id in P:
		var nm := String(id).trim_suffix("!"); var still := String(id).ends_with("!"); var L: Array = P[id]
		for q in range(0, L.size(), 2):
			var t := Vector2i(int(L[q]), y0 + int(L[q + 1]))
			if w.village_rects.any(func(r): return (r as Rect2).has_point(Vector2(t))): continue
			if nm.begins_with("furrow"): w.flats[t.y * World.N + t.x] = nm; continue
			if IslePlan._put_at(w, nm, t, 4) and still: w.scenery[t.y * World.N + t.x] = true

const SEAM := {"ore_salt": 5, "ore_coal": 5}      # 1.7.0: how many pieces a seam runs to (six for the region's ore)
const LODES := 28              # single lodes of rare material in each zone past the first
const ORE_BEDS := 8            # 0.91.0: clumps of the region's own ore node in each zone, set by the rock where there is rock
const COAL_BEDS := 3           # small coal seams in each zone past the Tidelands: the Smelter needs coal for mithril and adamant too
const SALT_BEDS := {"meadow": 1, "coast": 4, "desert": 3, "tundra": 3}      # salt deposits; the first lies at the zone's salt marsh, pans or flat
static func _ore_beds(w: World, b: String, i: int) -> void:
	## 0.91.0: the ore of a zone is found in beds: three to five of the region's ore nodes together, by a cliff or an outcrop if one can be found,
	## well apart from each other and from the crossroads. Ore also lies about singly (the zone's own props table), but these are where to go for it.
	var rng := RandomNumberGenerator.new(); rng.seed = hash([World.LAND_SEED, b, 91]); var reg := G.region_of(b); var y0: int = w.zone_y0(i)
	var want := [[String(DB.ORE_NODE[reg]), ORE_BEDS, 3, 5]]
	if reg >= 2: want.append(["ore_coal", COAL_BEDS, 2, 3])
	if SALT_BEDS.has(b): want.append(["ore_salt", int(SALT_BEDS[b]), 3, 4])
	var beds: Array = []; var cliffs: Array = []; var seen := {}
	for by in range(y0 / World.BUCKET, (y0 + World.ZH) / World.BUCKET + 1):      # the cliffs laid in this zone, each once
		for bx in range(World.N / World.BUCKET + 1):
			for st in w.plan_stamps.get(by * 1000 + bx, []):
				if String(st.g) == "rock" and int(st.k) == 1 and not seen.has(int(st.n)) and float(st.ay) >= y0 and float(st.ay) < y0 + World.ZH: seen[int(st.n)] = true; cliffs.append(st)
	for wt in want:
		var sites: Array = []
		if wt[0] == "ore_salt":
			for pl in PLACES.get(b, []):
				if String(pl[0]).contains("Salt"): sites.append(Vector2i(roundi(PlanScale.x(pl[1], true)), y0 + roundi(PlanScale.y(pl[2], true))))
		var made := 0; var at_site := 0
		for tries in 700:
			if made >= int(wt[1]): break
			if not sites.is_empty() and at_site >= 40: sites.pop_front(); at_site = 0      # a named place where no bed will lie: the next, or anywhere
			var named := not sites.is_empty(); var t: Vector2i
			if named: at_site += 1; t = (sites[0] as Vector2i) + Vector2i(rng.randi_range(-9, 9), rng.randi_range(-6, 6))      # on the dry ground at the place itself
			elif not cliffs.is_empty() and tries < 400:                  # at the foot of a cliff, a few tiles out from its face, first
				var st: Dictionary = cliffs[rng.randi() % cliffs.size()]; var v := Vector2(st.vx, st.vy); var side := v.orthogonal().normalized() if v.length() > 0.5 else Vector2.RIGHT.rotated(rng.randf() * TAU)
				t = Vector2i((Vector2(st.ax, st.ay) + v * rng.randf() + side * (1.0 if rng.randf() < 0.5 else -1.0) * (float(st.r) + rng.randf_range(3.0, 5.0))).round())
			else: t = Vector2i(rng.randi_range(40, World.N - 40), y0 + rng.randi_range(30, World.ZH - 30))      # and anywhere on open ground if the zone has too little rock
			if not w._land(t) or w.plan_wet(t) or w.plan_hit(t, ["road"]) or Vector2(t - w.centers[b]).length() < 26.0: continue
			var near := false
			for q in beds:
				if Vector2(q - t).length() < 70.0: near = true; break
			if near and not named: continue
			## 1.7.0: the pieces of a bed run into one another: a seam. The first lies open; breaking it uncovers the next, and so on to the pocket at its end
			## (World.seam_next). So a bed is one place to stand and work, not five rocks to walk between.
			var n: int = SEAM.get(String(wt[0]), 6); var tiles: Array = []; var at := t; var way := rng.randf_range(-0.7, 0.7) + (0.0 if rng.randf() < 0.5 else PI); var turn := rng.randf_range(-0.35, 0.35)      # 1.9.0: a vein bends as it goes; it does not run along a ruler
			for k in 60:
				if tiles.size() >= n: break
				var q := at + (Vector2i(0, 0) if tiles.is_empty() else Vector2i(roundi(cos(way) * rng.randf_range(1.5, 2.4)), roundi(sin(way) * rng.randf_range(1.0, 1.9))))
				if tiles.size() > 0 and q == at: way += 0.4; continue
				if IslePlan._put(w, String(wt[0]), q, 3 if named else 0): tiles.append(q.y * World.N + q.x); at = q; way += turn + rng.randf_range(-0.35, 0.35)
				else: way += rng.randf_range(-1.1, 1.1)
			if tiles.size() >= 3:
				var sid := w.seams.size(); w.seams.append(tiles)
				for k in tiles.size(): w.seam_of[tiles[k]] = Vector2i(sid, k)
				w.sites.append({"kind": "seam", "id": String(wt[0]), "tx": t.x, "ty": t.y, "biome": b, "tiles": tiles})
				made += 1; beds.append(t); w.ore_beds.append({"biome": b, "tx": t.x, "ty": t.y, "id": String(wt[0])})
				if named: sites.pop_front(); at_site = 0
static func _by_rock(w: World, t: Vector2i) -> bool:
	## Whether a cliff or an outcrop stands within a few tiles.
	for o in [Vector2i(4, 0), Vector2i(-4, 0), Vector2i(0, 4), Vector2i(0, -4), Vector2i(3, 3), Vector2i(-3, 3), Vector2i(3, -3), Vector2i(-3, -3), Vector2i(8, 0), Vector2i(-8, 0), Vector2i(0, 7), Vector2i(0, -7), Vector2i(6, 5), Vector2i(-6, 5), Vector2i(6, -5), Vector2i(-6, -5)]:
		var q: Vector2i = t + o
		if w.plan_hit(q, ["rock"]) or w.rock_ids.has(w._tile(q.x, q.y)): return true
	return false
static func _pts(list: Array, o: Vector2) -> Array:
	var out := []
	for q in list: out.append(o + Vector2(q[0], q[1]))
	return out

static func _camp_of(w: World, b: String) -> Vector2:
	## Where a zone's camp will be pitched (IslePlan lays it after the roads): a road is led round it, not through its palisade.
	for f in IslePlan.PLANS[b]:
		if f[0] == "hold" and f.size() > 3: return Vector2(w.centers[b]) + Vector2(f[1], f[2])
	return Vector2(-999, -999)

static func curve(pts: Array, step := 5.0) -> Array:
	## 0.72.0: a road is a curve, not a string of straight pieces. The same places, joined the way a cart would take them: a smooth line through every
	## point (Catmull-Rom), with no corner anywhere along it. Points closer together than a few tiles are dropped first, so a kink cannot survive.
	var p := []
	for q in pts:
		if p.is_empty() or (q as Vector2).distance_to(p[-1]) > 6.0: p.append(q as Vector2)
	if p.size() >= 2 and (pts[-1] as Vector2) != p[-1]: p[-1] = pts[-1] as Vector2
	if p.size() < 3: return p
	var out := [p[0]]
	for i in p.size() - 1:
		var p0: Vector2 = p[maxi(0, i - 1)]; var p1: Vector2 = p[i]; var p2: Vector2 = p[i + 1]; var p3: Vector2 = p[mini(p.size() - 1, i + 2)]
		var n := maxi(1, ceili(p1.distance_to(p2) / step))
		for j in range(1, n + 1):
			var t := j / float(n); var t2 := t * t; var t3 := t2 * t
			out.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3))
	return out
static func path(w: World, pts: Array, r: float, cut := false) -> void:
	## A road through the given places, drawn by hand: now one smooth curve through them. cut: it goes through rock laid by hand (a region's main road does).
	var c := curve(pts)
	for i in c.size() - 1: w.plan_seg(c[i], c[i + 1], r, "road", cut, 0 if r >= 1.4 else 1, true)      # 0.88.0: the network every other road joins

static func way(w: World, a: Vector2, z: Vector2, salt: int, shun := Vector2(-999, -999), round_by: Array = []) -> Array:
	## The places a road passes on its way from a to z (z last, a left out): a few gentle bends, one for every forty tiles or so, eased out toward both
	## ends. If the straight line would cross `shun` (a camp), it is led round it first; and round each of `round_by` ([middle, how far to keep off]: the villages).
	if shun.x > -900.0:
		var t := clampf((shun - a).dot(z - a) / maxf(1.0, (z - a).length_squared()), 0.0, 1.0); var near := a.lerp(z, t)
		if near.distance_to(shun) < 34.0 and t > 0.05 and t < 0.95:
			var away := (near - shun).normalized() if near.distance_to(shun) > 1.0 else (z - a).normalized().orthogonal()
			var via := shun + away * 46.0; return way(w, a, via, salt * 3 + 1, Vector2(-999, -999), round_by) + way(w, via, z, salt * 3 + 2, Vector2(-999, -999), round_by)
	var d := a.distance_to(z); var n := maxi(1, int(d / 42.0)); var side := (z - a).normalized().orthogonal(); var amp := minf(26.0, d * 0.08); var pts := []
	for j in range(1, n):
		var t := j / float(n); pts.append(a.lerp(z, t) + side * w.n_det.get_noise_2d(t * d * 0.07 + salt * 57.0, salt * 131.0) * amp * sin(PI * t))
	pts.append(z)
	for m in round_by:                                               # only a road that would really run into a village is led round it
		var mc: Vector2 = m[0]; var mr: float = float(m[1]); var line := curve([a] + pts); var hit := -1
		for k in line.size():
			if (line[k] as Vector2).distance_to(mc) < mr: hit = k; break
		if hit < 0: continue
		var tt := clampf((mc - a).dot(z - a) / maxf(1.0, (z - a).length_squared()), 0.0, 1.0); var near := a.lerp(z, tt)
		var away := (near - mc).normalized() if near.distance_to(mc) > 1.0 else (z - a).normalized().orthogonal()
		var rest := round_by.filter(func(o): return o != m)
		var via := mc + away * (mr + 30.0); return way(w, a, via, salt * 3 + 1, Vector2(-999, -999), rest) + way(w, via, z, salt * 3 + 2, Vector2(-999, -999), rest)
	return pts
static func wander(w: World, a: Vector2, z: Vector2, r: float, salt: int, shun := Vector2(-999, -999)) -> void:
	## A road from a to z that does not run ruled (0.72.0: as one curve through the bends of way()).
	path(w, [a] + way(w, a, z, salt, shun), r)
