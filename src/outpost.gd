class_name Outpost
## 0.97.0: the hostiles' outposts. Every wild zone is held by its own poachers or wreckers, and what they have built stands at its named places:
## walled camps with corner towers and a gate, their huts, the racks where they hang what they have taken, the carts and cages they carry
## creatures off in, and the jars they seal the creatures' souls into. A jar can be broken: the essence in it is yours to make into a card.
##
## A plan names an outpost with ["post", key, x, y]: x and y are where its middle stands, in the zone plan's own measure (PlanScale moves it in
## as it does everything else). Everything in an outpost is laid out in tiles from that middle, not scaled, since it is sized to the screen.
## Its parts, in LAYOUTS[key].parts:
##   ["fort", hw, hh, gates]          a palisade from (-hw, -hh) to (hw, hh) with a tower at each corner and a gate in the middle of each side
##                                    named in gates ("S", "N"). Walls come in pieces three tiles long, so hw and hh are both multiples of 3.
##   ["p", prop, dx, dy]              one piece exactly here       ["a", prop, dx, dy]   one piece, moved a little if the tile is taken
##   ["jar", dx, dy]                  a soul jar                   ["row", prop, dx0, dy0, dx1, dy1, n]   n pieces along a line
##   ["strew", [props], dx, dy, rx, ry, n]     a scatter over the yard, round everything else
##   ["ground", dx, dy, rx, ry, kind] trodden ground of another kind
## "{z}" in a piece's name is the zone's own way of building (art97_outposts.py STYLES): "hut_{z}" is a Greenmeadow hut in Greenmeadow.
## guard: who holds it, by their place among the zone's enemies (G.zone_foe): they are home once a day, and come out when you walk up.

const LAYOUTS := {
	# ============================================================ GREENMEADOW: the Hedge Goblins, trapping the meadow's creatures for their souls
	"meadow_lookout": {"name": "The Goblin Lookout", "w": 12, "h": 9, "ground": "soil", "guard": ["f2", "f1", "f1", "f1", "f1", "mA"],
		"parts": [["fort", 12, 9, "S"],
			["p", "hut_{z}", -6, -4], ["p", "hut_{z}", 6, -4], ["p", "bonfire", 0, 1], ["p", "banner_meadow", -2, -6], ["p", "banner_meadow", 2, -6],
			["p", "tent_meadow", -9, 0], ["p", "tent_meadow", 9, 0], ["p", "soul_bench", 0, -3],
			["p", "cage_beast", -8, 4], ["p", "cage_beast", -8, 7], ["p", "cage_beast", -4, 4], ["p", "cart_cages", 7, 6], ["p", "rack_{z}", 9, 3], ["p", "rack_{z}", 4, 4],
			["p", "crate_stack", 4, -7], ["p", "crate_stack", -3, -7],
			["jar", -2, -2], ["jar", 2, -2], ["jar", -6, 6], ["jar", 3, 6], ["p", "skull_pole", -3, 8], ["p", "skull_pole", 3, 8], ["p", "dummy", -5, 1],
			["strew", ["crate", "barrel", "hay_bale"], 0, 0, 10, 7, 8]]},
	"meadow_hedgerow": {"name": "Hedge Row", "w": 16, "h": 6, "ground": "", "guard": ["f1", "f1", "f1", "mA"],
		"parts": [["p", "hut_{z}", 0, -2], ["p", "rack_{z}", -5, 1], ["p", "rack_{z}", 5, 1], ["p", "campfire", 0, 3], ["p", "soul_bench", -6, -3], ["p", "tent_meadow", 7, -3], ["p", "cage_beast", -9, 3], ["p", "cage_beast", 9, 3],
			["jar", -2, 4], ["jar", 3, 4],
			["row", "snare", -16, 6, 16, 6, 9], ["row", "snare", -14, -6, 14, -6, 7], ["p", "cart_cages", 12, -1], ["p", "crate_stack", -12, -1]]},
	"meadow_orchard": {"name": "The Cider Orchard", "w": 16, "h": 9, "ground": "", "guard": ["f1", "f1", "f2", "mA", "mA"],
		"parts": [["ground", -7, 0, 8, 6, "soil"], ["ground", 7, 0, 9, 8, "path"],
			["p", "hut_{z}", -9, -4], ["p", "tent_meadow", -13, 2], ["p", "soul_bench", -4, -5], ["p", "bonfire", -6, 1], ["p", "cart_cages", -9, 6], ["p", "cage_beast", -3, 5],
			["p", "rack_{z}", -13, -2], ["p", "tower_{z}", -1, -7],
			["row", "tree_charred0", 2, -7, 16, -7, 4], ["row", "tree_charred0", 2, -3, 16, -3, 4], ["row", "tree_charred0", 2, 1, 16, 1, 4], ["row", "tree_charred0", 2, 5, 16, 5, 4],
			["jar", 6, -5], ["jar", 11, -1], ["jar", 4, 3], ["jar", -2, 0],
			["strew", ["stump", "fallen_log", "stump", "crate", "barrel"], 4, 0, 13, 8, 14]]},
	# ============================================================ THORNWOOD: the Thorn Goblins, felling the old wood and farming its lurkers for silk
	"forest_thornkeep": {"name": "Thornkeep", "w": 15, "h": 12, "ground": "soil", "guard": ["f2", "f2", "f1", "f1", "f1", "f1", "mB"],
		"parts": [["fort", 15, 12, "S"],
			["p", "hut_{z}", -8, -7], ["p", "hut_{z}", 0, -8], ["p", "hut_{z}", 8, -7], ["p", "bonfire", 0, 0], ["p", "soul_bench", -6, -1], ["p", "tower_{z}", 6, 0],
			["p", "log_pile", -10, 4], ["p", "log_pile", 10, 8], ["p", "cage_beast", -5, 6], ["p", "cage_beast", -11, 9], ["p", "web_frame", 11, 3], ["p", "rack_{z}", 4, 6],
			["p", "banner_forest", -2, -4], ["p", "banner_forest", 2, -4], ["p", "skull_pole", -3, 11], ["p", "skull_pole", 3, 11],
			["jar", -2, 3], ["jar", 3, 3], ["jar", -9, 1], ["jar", 7, 10],
			["strew", ["crate", "barrel", "stump"], 0, 2, 12, 8, 10]]},
	"forest_logging": {"name": "The Loggers' Camp", "w": 18, "h": 10, "ground": "", "guard": ["f1", "f1", "f1", "f2", "mA"],
		"parts": [["ground", 0, 0, 14, 8, "soil"],
			["p", "hut_{z}", -10, -5], ["p", "hut_{z}", -2, -6], ["p", "tower_{z}", 9, -7], ["p", "campfire", -6, 1], ["p", "soul_bench", 3, -2],
			["p", "log_pile", 6, 3], ["p", "log_pile", 12, 3], ["p", "log_pile", 9, 8], ["p", "saw_bench", 0, 4], ["p", "saw_bench", -6, 6], ["p", "cart_cages", -12, 4],
			["p", "cage_beast", -14, -1], ["p", "rack_{z}", 14, -2], ["jar", -3, 1], ["jar", 4, 7], ["jar", -9, 8],
			["strew", ["stump", "stump", "stump", "fallen_log"], 0, 0, 18, 10, 34]]},
	"forest_webwood": {"name": "The Webwood", "w": 15, "h": 9, "ground": "", "guard": ["f1", "f2", "mA", "mA", "mA"],
		"parts": [["p", "web_frame", -10, -5], ["p", "web_frame", -4, -6], ["p", "web_frame", 4, -6], ["p", "web_frame", 10, -5], ["p", "web_frame", -12, 2], ["p", "web_frame", 12, 2],
			["p", "hut_{z}", 0, 0], ["p", "soul_bench", -6, 2], ["p", "campfire", 6, 3], ["p", "cage_beast", -3, 6], ["p", "cage_beast", 3, 6], ["p", "cart_cages", 9, 7],
			["jar", -7, -1], ["jar", 7, -1], ["jar", 0, 5], ["strew", ["tree_darkoak0", "tree_darkoak1", "bush_dark", "fern"], 0, 0, 15, 9, 22]]},

	# ============================================================ EMBERLEAF VALE: the Straw Reavers, who burned the farms and took what lived on them
	"autumn_hamlet": {"name": "The Burnt Hamlet", "w": 18, "h": 11, "ground": "", "guard": ["f1", "f1", "f2", "f2", "mA", "mB"],
		"parts": [["ground", 0, 1, 15, 8, "path"],
			["p", "ruin_cottage", -11, -5], ["p", "ruin_cottage", 0, -6], ["p", "ruin_cottage", 11, -5], ["p", "ruin_cottage", -12, 6], ["p", "ruin_cottage", 12, 7],
			["p", "bonfire", 0, 2], ["p", "tent_autumn", -4, 4], ["p", "tent_autumn", 5, 5], ["p", "soul_bench", 0, -1], ["p", "cage_beast", -6, 9], ["p", "cart_cages", 4, 10],
			["p", "rack_{z}", 7, 0], ["p", "well", -6, 0], ["jar", -3, 1], ["jar", 4, 2], ["jar", -9, 1], ["jar", 9, 2],
			["strew", ["tree_charred0", "hay_bale", "pumpkin", "barrel"], 0, 0, 18, 11, 18]]},
	"autumn_mill": {"name": "The Cinder Mill", "w": 15, "h": 9, "ground": "", "guard": ["f2", "f1", "f1", "mB", "mA"],
		"parts": [["ground", 0, 0, 12, 7, "soil"],
			["p", "mill_burnt", 0, -2], ["p", "hut_{z}", -10, -4], ["p", "tower_{z}", 10, -5], ["p", "bonfire", -5, 3], ["p", "soul_bench", 6, 2],
			["p", "cage_beast", -11, 4], ["p", "cage_beast", -8, 7], ["p", "cart_cages", 10, 6], ["p", "rack_{z}", 4, 6],
			["jar", -3, 5], ["jar", 3, 4], ["jar", 8, -1], ["strew", ["hay_bale", "d_sacks", "pumpkin", "tree_charred0"], 0, 0, 15, 9, 16]]},
	"autumn_crowfields": {"name": "The Crowfields", "w": 18, "h": 10, "ground": "", "guard": ["f2", "f1", "f1", "mB", "mB"],
		"parts": [["row", "scarecrow_post", -16, -7, 16, -7, 7], ["row", "scarecrow_post", -16, 7, 16, 7, 7],
			["row", "crow_perch", -14, -2, 14, -2, 5], ["p", "tent_autumn", -6, 2], ["p", "tent_autumn", 6, 2], ["p", "hut_{z}", 0, 1], ["p", "campfire", 0, 4],
			["p", "soul_bench", -10, 3], ["p", "cage_beast", 10, 3], ["p", "cage_beast", 13, 0], ["jar", -3, 5], ["jar", 3, 5], ["jar", -12, 0],
			["strew", ["crop_wheat", "crop_wheat", "pumpkin", "hay_bale"], 0, 0, 18, 10, 40]]},

	# ============================================================ THE TIDELANDS: the Goblin Pirates, netting the reef bare
	"coast_reach": {"name": "Smugglers' Reach", "w": 16, "h": 10, "ground": "", "keep_water": true, "guard": ["f2", "f1", "f1", "f1", "mA"],
		"parts": [["p", "hut_{z}", -9, -4], ["p", "hut_{z}", -1, -5], ["p", "tower_{z}", 8, -6], ["p", "bonfire", -4, 1], ["p", "soul_bench", 3, -1],
			["p", "rack_{z}", -12, 2], ["p", "rack_{z}", 9, 0], ["p", "cart_cages", -8, 5], ["p", "cage_beast", 4, 3], ["p", "crate_stack", 12, 3],
			["jar", -2, 3], ["jar", 7, 3], ["jar", -12, -2], ["strew", ["barrel", "crate", "driftwood", "d_netrack"], 0, 0, 16, 8, 12]]},
	"coast_fort": {"name": "The Drowned Fort", "w": 15, "h": 10, "ground": "sand", "guard": ["f2", "f2", "f1", "f1", "mB"],
		"parts": [["row", "ruin_wall", -12, -8, 12, -8, 8], ["p", "ruin_keep", -10, -1], ["row", "ruin_wall", 4, 8, 14, 8, 3],
			["p", "tent_coast", 2, -3], ["p", "tent_coast", 8, -3], ["p", "hut_{z}", 6, 3], ["p", "bonfire", -2, 3], ["p", "soul_bench", 0, -5],
			["p", "cage_beast", -5, 7], ["p", "cart_cages", 11, 6], ["p", "banner_coast", -4, -2], ["jar", -3, 0], ["jar", 3, 1], ["jar", 12, -1],
			["strew", ["barrel", "crate", "rock_beach", "shell"], 0, 0, 15, 10, 14]]},
	"coast_beacon": {"name": "Beacon Head", "w": 12, "h": 9, "ground": "", "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "beacon_false", 0, -3], ["p", "tent_coast", -6, 0], ["p", "tent_coast", 6, 0], ["p", "hut_{z}", -7, 6], ["p", "soul_bench", 5, 5],
			["p", "cage_beast", -1, 5], ["p", "rack_{z}", 9, -4], ["jar", -3, 2], ["jar", 3, 2], ["jar", 0, 8], ["strew", ["barrel", "crate", "rock_beach"], 0, 0, 12, 9, 10]]},

	# ============================================================ THE MIRE: the bog witches, draining the fen and boiling what lived in it
	"swamp_coven": {"name": "The Sunk Chapel", "w": 15, "h": 10, "ground": "", "guard": ["f2", "f2", "f1", "mB", "mA"],
		"parts": [["p", "hut_{z}", -9, -5], ["p", "hut_{z}", 9, -5], ["p", "cauldron", 0, 2], ["p", "cauldron", -6, 4], ["p", "cauldron", 6, 4], ["p", "soul_bench", 0, -3],
			["row", "totem_hex", -14, 9, 14, 9, 8], ["row", "totem_hex", -14, -9, 14, -9, 6], ["p", "rack_{z}", -11, 2], ["p", "cage_beast", 11, 1],
			["jar", -3, 5], ["jar", 3, 5], ["jar", -8, 0], ["jar", 8, 0], ["strew", ["skull", "bones", "reeds", "urn"], 0, 0, 15, 10, 16]]},
	"swamp_stilts": {"name": "The Crocodile's Shallows", "w": 15, "h": 9, "ground": "", "keep_water": true, "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "cauldron", -6, -6], ["p", "cauldron", 6, -7], ["p", "soul_bench", 10, -3], ["p", "rack_{z}", -12, -3], ["p", "cage_beast", 12, 2],
			["p", "totem_hex", -14, 4], ["p", "totem_hex", 14, 6], ["jar", -9, -2], ["jar", 9, 1], ["jar", 0, -8], ["strew", ["reeds", "reeds", "lily", "skull"], 0, 0, 15, 9, 20]]},
	"swamp_pumps": {"name": "The Sinks", "w": 18, "h": 10, "ground": "soil", "guard": ["f1", "f1", "f2", "mB", "mA"],
		"parts": [["p", "pump_rig", -10, -3], ["p", "pump_rig", 0, -5], ["p", "pump_rig", 10, -3], ["p", "hut_{z}", -6, 4], ["p", "hut_{z}", 7, 5],
			["p", "cauldron", 0, 3], ["p", "soul_bench", -13, 5], ["p", "cage_beast", 14, 1], ["p", "cart_cages", 13, 7], ["p", "rack_{z}", 0, 8],
			["jar", -3, 1], ["jar", 4, 1], ["jar", -10, 8], ["strew", ["reeds", "bones", "rock_mud", "urn"], 0, 0, 18, 10, 16]]},

	# ============================================================ THE SPORELANDS: the Spore Goblins, who grow their caps on what they catch
	"fungal_farm": {"name": "The Rotters' Farm", "w": 18, "h": 11, "ground": "soil", "guard": ["f1", "f1", "f2", "mA", "mA"],
		"parts": [["p", "spore_bed", -12, -6], ["p", "spore_bed", -6, -6], ["p", "spore_bed", 0, -6], ["p", "spore_bed", -12, -2], ["p", "spore_bed", -6, -2], ["p", "spore_bed", 0, -2],
			["p", "spore_vat", 8, -5], ["p", "spore_vat", 12, -2], ["p", "hut_{z}", 9, 4], ["p", "hut_{z}", -10, 6], ["p", "soul_bench", -2, 4], ["p", "campfire", 3, 6],
			["p", "rack_{z}", -5, 8], ["p", "cage_beast", 14, 8], ["p", "cart_cages", 4, 10], ["jar", -4, 1], ["jar", 5, 1], ["jar", -13, 2], ["jar", 14, 3],
			["strew", ["mushrooms", "glowshrooms", "barrel"], 0, 0, 18, 11, 14]]},
	"fungal_hollow": {"name": "Hulk Hollow", "w": 15, "h": 12, "ground": "soil", "guard": ["f2", "f1", "f1", "mB", "mB"],
		"parts": [["fort", 15, 12, "S"], ["p", "hut_{z}", -8, -6], ["p", "hut_{z}", 8, -6], ["p", "spore_vat", 0, -6], ["p", "bonfire", 0, 1], ["p", "soul_bench", -6, 0],
			["p", "chain_post", -9, 5], ["p", "chain_post", 9, 5], ["p", "cage_beast", -5, 7], ["p", "cage_beast", 5, 7], ["p", "rack_{z}", 9, 0],
			["jar", -2, 4], ["jar", 3, 4], ["jar", -10, 9], ["jar", 11, 9], ["strew", ["glowshrooms", "mushrooms", "crate"], 0, 0, 12, 9, 10]]},
	"fungal_glow": {"name": "The Spore Kilns", "w": 15, "h": 9, "ground": "", "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "spore_vat", -6, -3], ["p", "spore_vat", 6, -3], ["p", "spore_bed", 0, -6], ["p", "hut_{z}", -9, 4], ["p", "soul_bench", 4, 3], ["p", "campfire", 0, 2],
			["p", "cage_beast", 9, 6], ["p", "rack_{z}", -2, 7], ["jar", -3, 1], ["jar", 3, 0], ["jar", 11, 1], ["strew", ["glowshrooms", "glowshrooms", "mushrooms"], 0, 0, 15, 9, 24]]},

	# ============================================================ THE WINDSTEPPE: the Hobgoblin Khan's raiders, running the herds down
	"steppe_warcamp": {"name": "The War Camp", "w": 18, "h": 12, "ground": "soil", "guard": ["f3", "f2", "f2", "f1", "f1", "f1", "mB"],
		"parts": [["fort", 18, 12, "SN"], ["p", "yurt_great", 0, -5], ["p", "hut_{z}", -11, -6], ["p", "hut_{z}", 11, -6], ["p", "hut_{z}", -12, 1], ["p", "hut_{z}", 12, 1],
			["p", "corral", -8, 8], ["p", "corral", 8, 8], ["p", "bonfire", 0, 3], ["p", "war_drum", -4, 1], ["p", "war_drum", 4, 1], ["p", "soul_bench", 0, -1],
			["p", "banner_steppe", -3, -9], ["p", "banner_steppe", 3, -9], ["p", "rack_{z}", -6, -1], ["p", "rack_{z}", 6, -1],
			["jar", -2, 6], ["jar", 2, 6], ["jar", -14, -2], ["jar", 14, -2], ["strew", ["crate", "barrel", "hay_bale"], 0, 0, 15, 9, 10]]},
	"steppe_stones": {"name": "The Howling Stones", "w": 15, "h": 9, "ground": "", "guard": ["f2", "f1", "f1", "mA", "mA"],
		"parts": [["p", "hut_{z}", -8, -4], ["p", "hut_{z}", 8, -4], ["p", "war_drum", 0, -1], ["p", "bonfire", 0, 3], ["p", "corral", -9, 5], ["p", "soul_bench", 8, 2],
			["p", "rack_{z}", 11, 6], ["jar", -3, 1], ["jar", 3, 1], ["jar", 0, 7], ["strew", ["bones", "skull", "drygrass"], 0, 0, 15, 9, 16]]},
	"steppe_sentinels": {"name": "The Sentinels", "w": 18, "h": 6, "ground": "", "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "tower_{z}", -14, -1], ["p", "tower_{z}", 0, -2], ["p", "tower_{z}", 14, -1], ["p", "hut_{z}", -6, 1], ["p", "hut_{z}", 7, 2], ["p", "campfire", 0, 3],
			["p", "soul_bench", -10, 4], ["p", "cage_beast", 11, 4], ["jar", -2, 4], ["jar", 3, 5], ["jar", 15, 3], ["strew", ["drygrass", "bones", "barrel"], 0, 0, 18, 6, 12]]},

	# ============================================================ THE SUNSCORCH: the Dune Goblins, digging up the old city and selling what they catch
	"desert_dig": {"name": "The Buried City", "w": 18, "h": 11, "ground": "", "guard": ["f2", "f1", "f1", "f1", "mB"],
		"parts": [["p", "dig_pit", -6, 2], ["p", "dig_pit", 8, 4], ["p", "winch", -10, -3], ["p", "winch", 4, -1], ["p", "d_scaffold", 12, -4], ["p", "hut_{z}", -12, -7], ["p", "hut_{z}", 0, -7],
			["p", "pillar_desert", -15, 2], ["p", "pillar_desert", -15, 6], ["p", "pillar_desert", 15, 0], ["p", "soul_bench", 10, -8], ["p", "bonfire", -14, 9],
			["p", "cart_cages", 14, 9], ["p", "rack_{z}", 6, -7], ["jar", -1, 7], ["jar", 3, 9], ["jar", -12, 3], ["jar", 15, 4],
			["strew", ["d_column_fallen", "urn", "rock_sand", "d_sacks"], 0, 0, 18, 11, 16]]},
	"desert_market": {"name": "The Creature Market", "w": 15, "h": 9, "ground": "sand", "guard": ["f2", "f1", "f1", "mA"],
		"parts": [["p", "stall_cages", -8, -4], ["p", "stall_cages", 8, -4], ["p", "stall_cages", -8, 3], ["p", "stall_cages", 8, 3], ["p", "hut_{z}", 0, -6],
			["p", "soul_bench", 0, 1], ["p", "well", 0, 5], ["p", "cart_cages", -13, 7], ["jar", -3, 2], ["jar", 3, 2], ["jar", 13, 7],
			["strew", ["d_sacks", "urn", "crate", "barrel"], 0, 0, 15, 9, 12]]},
	"desert_boneyard": {"name": "The Boneyard", "w": 15, "h": 9, "ground": "", "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "tent_desert", -8, -3], ["p", "tent_desert", 8, -3], ["p", "hut_{z}", 0, 5], ["p", "bonfire", 0, -1], ["p", "soul_bench", -7, 4], ["p", "rack_{z}", 8, 3],
			["p", "bone_cart", 11, 7], ["jar", -3, 2], ["jar", 3, 1], ["jar", -12, 6], ["strew", ["bone_pile", "bones", "skull", "cactus"], 0, 0, 15, 9, 16]]},

	# ============================================================ THE ASHEN BARRENS: the Bone Pickers, robbing the old graves
	"barrens_dig": {"name": "The Pickers' Dig", "w": 18, "h": 10, "ground": "path", "guard": ["f2", "f1", "f1", "mB", "mA"],
		"parts": [["row", "grave_open", -15, -6, 15, -6, 8], ["row", "grave_open", -15, -2, 3, -2, 5], ["p", "spoil_heap", 8, -1], ["p", "spoil_heap", 13, -2],
			["p", "hut_{z}", -10, 5], ["p", "hut_{z}", 10, 5], ["p", "bonfire", 0, 4], ["p", "soul_bench", 0, 1], ["p", "bone_cart", -4, 8], ["p", "rack_{z}", 5, 8],
			["jar", -3, 5], ["jar", 3, 6], ["jar", -14, 1], ["jar", 15, 2], ["strew", ["grave0", "grave1", "bones", "skull"], 0, 0, 18, 10, 20]]},
	"barrens_ossuary": {"name": "The Ossuary Fields", "w": 15, "h": 12, "ground": "path", "guard": ["f2", "f2", "f1", "f1", "mB"],
		"parts": [["fort", 15, 12, "S"], ["p", "hut_{z}", -8, -7], ["p", "hut_{z}", 8, -7], ["p", "bonfire", 0, 0], ["p", "soul_bench", 0, -5],
			["p", "rack_{z}", -9, 0], ["p", "rack_{z}", 9, 0], ["p", "rack_{z}", -9, 5], ["p", "rack_{z}", 9, 5], ["p", "bone_cart", -4, 8], ["p", "spoil_heap", 5, 8],
			["jar", -3, 3], ["jar", 3, 3], ["jar", -11, -3], ["jar", 11, -3], ["strew", ["bone_pile", "bones", "skull", "urn"], 0, 0, 12, 9, 14]]},
	"barrens_well": {"name": "The Gravediggers' Camp", "w": 12, "h": 6, "ground": "", "guard": ["f1", "f1", "mA"],
		"parts": [["p", "well", 0, 0], ["p", "tent_barrens", -7, -2], ["p", "tent_barrens", 7, -2], ["p", "campfire", 0, 3], ["p", "soul_bench", -6, 4], ["p", "bone_cart", 7, 4],
			["jar", -3, 2], ["jar", 3, 2], ["strew", ["bones", "skull", "grave0"], 0, 0, 12, 6, 10]]},

	# ============================================================ THE CINDERPEAKS: the pyre cult, chaining drakes and burning souls
	"volcanic_cult": {"name": "The Cultists' Camp", "w": 15, "h": 12, "ground": "soil", "guard": ["f3", "f2", "f1", "f1", "f1", "mB"],
		"parts": [["fort", 15, 12, "S"], ["p", "lm_altar", 0, -5], ["p", "hut_{z}", -9, -6], ["p", "hut_{z}", 9, -6], ["p", "brazier", -4, -1], ["p", "brazier", 4, -1],
			["p", "soul_bench", 0, 1], ["p", "chain_post", -9, 3], ["p", "cage_beast", -8, 7], ["p", "rack_{z}", 9, 3], ["p", "cage_beast", 8, 7],
			["jar", -3, 4], ["jar", 3, 4], ["jar", -11, -1], ["jar", 11, -1], ["strew", ["bones", "skull", "rock_obsidian"], 0, 0, 12, 9, 10]]},
	"volcanic_roost": {"name": "The Drake's Roost", "w": 18, "h": 10, "ground": "", "guard": ["f2", "f1", "f1", "mB", "mA"],
		"parts": [["p", "chained_drake", -9, -3], ["p", "chained_drake", 8, -4], ["p", "chained_drake", 0, 5], ["p", "hut_{z}", -12, 5], ["p", "tower_{z}", 13, 4],
			["p", "bonfire", 0, -2], ["p", "soul_bench", -4, 1], ["p", "chain_post", 5, 1], ["p", "rack_{z}", 6, 8], ["jar", -6, 6], ["jar", 4, -1], ["jar", 12, -1],
			["strew", ["bones", "rock_obsidian", "vent"], 0, 0, 18, 10, 14]]},
	"volcanic_forge": {"name": "The Cult Forge", "w": 15, "h": 9, "ground": "", "guard": ["f2", "f1", "f1", "mB"],
		"parts": [["p", "forge_great", 0, -3], ["p", "hut_{z}", -10, -3], ["p", "hut_{z}", 10, -3], ["p", "soul_bench", -5, 4], ["p", "rack_{z}", 5, 4], ["p", "chain_post", 0, 6],
			["p", "cart_cages", -11, 6], ["jar", -2, 2], ["jar", 3, 2], ["jar", 11, 6], ["strew", ["rock_obsidian", "vent", "crate"], 0, 0, 15, 9, 12]]},

	# ============================================================ THE CRYSTAL REACHES: the Shard Goblins, cutting the ground open
	"crystal_mine": {"name": "The Deep Cut", "w": 18, "h": 11, "ground": "", "guard": ["f2", "f1", "f1", "f1", "mB"],
		"parts": [["ground", 0, 0, 15, 9, "path"], ["p", "lm_mine", -8, -5], ["p", "crane_mine", 6, -4], ["p", "crane_mine", 13, 3], ["p", "dig_pit_slate", -2, 3],
			["p", "hut_{z}", -13, 4], ["p", "soul_bench", 4, 6], ["p", "crystal_heap", -8, 8], ["p", "crystal_heap", 9, 9], ["p", "rack_{z}", -12, -1],
			["row", "minecart", -6, 0, 8, 0, 4], ["jar", -4, 8], ["jar", 1, 9], ["jar", 14, -2], ["strew", ["crystal_c", "rock_glim", "crate"], 0, 0, 18, 11, 14]]},
	"crystal_claims": {"name": "The Geode Fields", "w": 18, "h": 10, "ground": "", "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["row", "claim_stake", -16, -7, 16, -7, 9], ["row", "claim_stake", -16, 7, 16, 7, 9], ["p", "tent_crystal", -8, -2], ["p", "tent_crystal", 8, -2],
			["p", "hut_{z}", 0, -3], ["p", "campfire", 0, 2], ["p", "soul_bench", -6, 3], ["p", "crystal_heap", 6, 3], ["p", "cart_cages", 12, 4],
			["jar", -3, 4], ["jar", 3, 4], ["jar", -13, 2], ["strew", ["crystal_p", "crystal_c", "rock_glim"], 0, 0, 18, 10, 18]]},
	"crystal_warrens": {"name": "The Ghoul Warrens", "w": 15, "h": 12, "ground": "soil", "guard": ["f2", "f1", "mB", "mB", "mA"],
		"parts": [["fort", 15, 12, "S"], ["p", "hut_{z}", -8, -7], ["p", "hut_{z}", 8, -7], ["p", "crystal_heap", 0, -6], ["p", "bonfire", 0, 1], ["p", "soul_bench", -6, 1],
			["p", "cage_beast", 6, 4], ["p", "cage_beast", -6, 7], ["p", "rack_{z}", 9, 0], ["jar", -2, 5], ["jar", 3, 5], ["jar", -11, -2], ["jar", 11, 8],
			["strew", ["crystal_c", "bones", "skull"], 0, 0, 12, 9, 10]]},

	# ============================================================ THE FROSTFANGS: the Ice Trolls, skinning the herds and robbing the barrows
	"tundra_camp": {"name": "The Trolls' Camp", "w": 15, "h": 12, "ground": "", "guard": ["f3", "f2", "f1", "f1", "mB"],
		"parts": [["fort", 15, 12, "S"], ["p", "hut_{z}", -8, -7], ["p", "hut_{z}", 8, -7], ["p", "hut_{z}", 0, -8], ["p", "bonfire", 0, 0], ["p", "soul_bench", 0, -4],
			["p", "rack_{z}", -10, 0], ["p", "rack_{z}", -10, 4], ["p", "rack_{z}", 10, 0], ["p", "cage_beast", 9, 6], ["p", "cart_cages", -6, 8],
			["jar", -3, 3], ["jar", 3, 3], ["jar", 11, -3], ["jar", -12, 8], ["strew", ["bones", "crate", "rock_snow"], 0, 0, 12, 9, 10]]},
	"tundra_seals": {"name": "The Seals' Shore", "w": 15, "h": 9, "ground": "", "keep_water": true, "guard": ["f1", "f1", "f2", "mA"],
		"parts": [["p", "hut_{z}", -8, -4], ["p", "hut_{z}", 6, -5], ["p", "try_pot", 0, 0], ["p", "rack_{z}", -10, 3], ["p", "rack_{z}", -5, 4], ["p", "rack_{z}", 9, 2],
			["p", "soul_bench", 4, 5], ["p", "cart_cages", -2, 7], ["p", "crate_stack", 9, 7], ["jar", -3, 2], ["jar", 3, 2], ["jar", 12, -1],
			["strew", ["bones", "barrel", "rock_snow"], 0, 0, 15, 9, 10]]},
	"tundra_barrows": {"name": "The Wraith Barrows", "w": 18, "h": 10, "ground": "", "guard": ["f2", "f1", "mB", "mB"],
		"parts": [["p", "barrow_mound", -10, -4], ["p", "barrow_mound", 2, -6], ["p", "barrow_mound", 12, -2], ["p", "barrow_mound", -6, 6],
			["p", "spoil_heap", -3, 1], ["p", "spoil_heap", 8, 4], ["p", "tent_tundra", 3, 3], ["p", "campfire", 0, 5], ["p", "soul_bench", 12, 7], ["p", "bone_cart", -13, 3],
			["jar", -1, 3], ["jar", 5, 7], ["jar", -12, -1], ["strew", ["rock_snow", "bones", "icespike"], 0, 0, 18, 10, 14]]},

}

const FOUND_R := 6                # how far inside its wall you must come for an outpost to go on your map (tiles past its half size)

# ==================================================================== 0.98.0: villages
## An outpost with a map in data/villages/<key>.txt is a village, drawn tile by tile (art_src/villages98.py draws them): one grid of the
## ground, one of what stands on it and who lives there, its middle at the outpost's place. It replaces the outpost's LAYOUTS entry.
## The map's ground: a space leaves the land as it is; the rest is laid exactly, and nothing grows there by chance.
const V_GROUND := {".": "land", ",": "soil", ":": "path", "=": "road", "o": "cobble", "~": "water", "#": "rock", "s": "sand", "i": "ice", "r": "ruin_floor", "k": "planks", "^": "lava"}      # "=": boards over water (a bridge), a path on land
## What stands: one piece at each letter, its footing's bottom row on that tile ("{z}" is the zone's own way of building). A map's own
## "legend" lines add to these or change them.
const V_THINGS := {"H": "hut_{z}", "R": "hut_round_{z}", "L": "hall_{z}", "S": "store_{z}", "T": "tower_{z}", "W": "wall_{z}", "V": "wallv_{z}", "G": "gate_{z}",
	"N": "tent_{z}", "P": "pen_{z}", "f": "fence_{z}", "F": "fencev_{z}", "b": "barrel", "c": "crate", "k": "crate_stack", "h": "hay_bale", "q": "sacks",
	"y": "loot_pile", "x": "cage_beast", "X": "cart_cages", "r": "rack_{z}", "D": "hide_line", "j": "jar_soul", "J": "soul_bench", "O": "bonfire",
	"o": "campfire", "p": "spit_{z}", "l": "log_pile", "K": "chop_block", "e": "bench_log", "I": "totem_goblin", "n": "banner_{z}", "U": "goblin_flag",
	"i": "skull_pole", "u": "lantern_post", "w": "well", "d": "dummy", "t": "trap_pile", "m": "cabbages", "A": "tree_oak0", "a": "tree_oak1",
	"z": "bush_green", "Z": "bush_berry", "v": "flower_y", "^": "rock_moss", "&": "stump", "%": "fern", "$": "snare", "!": "crop_wheat"}
## Who lives there: g a guard who walks about near home, s a sentry who keeps his post, M one of the zone's lesser monsters kept by them,
## B the chief (a map's "chief" line: who, of the zone's folk, and the title), C the chief's war chest, E where the road comes in.
const V_FOLK := {"g": 26.0, "s": 0.0, "M": 30.0}
static var villages := {}


static func village(key: String) -> Dictionary:
	## A village's map, read the first time it is asked for ({} when the outpost has none): {name, chief, w, h, ground, things, legend}.
	if villages.has(key): return villages[key]
	var path := "res://data/villages/%s.txt" % key; var V := {}
	if FileAccess.file_exists(path):
		V = {"name": key, "chief": "", "ground": [], "things": [], "legend": {}}; var sect := ""
		for line in FileAccess.get_file_as_string(path).split("\n"):
			if line.begins_with("|"):
				if sect != "": (V[sect] as Array).append(line.substr(1).trim_suffix("|"))
			elif line.begins_with("name "): V.name = line.substr(5)
			elif line.begins_with("chief "): V.chief = line.substr(6)
			elif line.begins_with("legend "): V.legend[line.substr(7, 1)] = line.substr(9)
			elif line == "ground" or line == "things": sect = line
		V["h"] = (V.ground as Array).size(); V["w"] = 0
		for r in V.ground: V.w = maxi(int(V.w), String(r).length())
	villages[key] = V; return V


static func _v_ground(w: World, b: String, key: String, V: Dictionary, t: Vector2i) -> void:
	## Stage 0 of a village: its ground laid tile by tile, nothing left to grow on it, and its folk, chief, chest and gate noted on its place.
	var W := int(V.w); var H := int(V.h); var x0 := t.x - W / 2; var y0 := t.y - H / 2
	var kinds := {}                                                  # the ground's kinds, each a byte grid of the map (built whole, then laid)
	for y in H:
		var row: String = V.ground[y]
		for x in mini(W, row.length()):
			var ch := row[x]
			if x >= 3 and y >= 3 and x < W - 3 and y < H - 3:          # 0.99.1: the inside, whatever its ground, grows nothing by chance; its edge blends with what is round it
				w.kept[(y0 + y) * World.N + x0 + x] = true; w.cleared[((y0 + y) / 2) * World.N + (x0 + x) / 2] = true
			elif y < (V.things as Array).size() and x < String(V.things[y]).length() and String(V.things[y])[x] != " ":
				w.cleared[((y0 + y) / 2) * World.N + (x0 + x) / 2] = true      # nor where the map sets something down at its edge
			if ch == " " or not V_GROUND.has(ch): continue
			var g: String = V_GROUND[ch]
			if not kinds.has(g): kinds[g] = []
			(kinds[g] as Array).append(y * W + x)
			if ch == ".":                                            # grass: the zone's own ground, over whatever was laid here before (an old camp's yard)
				if not kinds.has("nat"): kinds["nat"] = []
				(kinds["nat"] as Array).append(y * W + x)
			if ch == "=":                                            # a bridge's boards stand over water
				if not kinds.has("water"): kinds["water"] = []
				(kinds["water"] as Array).append(y * W + x)
			w.cleared[((y0 + y) / 2) * World.N + (x0 + x) / 2] = true
	for g in ["land", "nat", "soil", "sand", "ruin_floor", "planks", "path", "cobble", "water", "lava", "ice", "rock", "road"]:      # land first: the rest is laid over it, and a bridge over the water
		if not kinds.has(g): continue
		var m := PackedByteArray(); m.resize(W * H)
		for i in kinds[g]: m[int(i)] = 1
		w.plan_mask(x0, y0, W, H, m, String(DB.BIOME[b].ground) if g == "nat" else g, int(w.rock_g[mini(maxi(0, w.order.find(b)), 10)]) if g == "rock" else -1)
	var folk := []; var chief := []; var chest := []; var gate := [0, H / 2]
	for y in H:
		var row: String = V.things[y] if y < (V.things as Array).size() else ""
		for x in row.length():
			var ch := row[x]; var d := [x - W / 2, y - H / 2]
			if V_FOLK.has(ch): folk.append(d + [ch])
			elif ch == "B": chief = d
			elif ch == "C": chest = d
			elif ch == "E": gate = d
	var poi := {"kind": "outpost", "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "name": String(V.name), "key": key, "hw": W / 2, "hh": H / 2, "guard": ["f1"],
		"village": true, "folk": folk, "gate": gate}
	if not chief.is_empty() and BossBook.by_tag("chief_" + key) != "": w.rings.append([t + Vector2i(int(chief[0]), int(chief[1])), 10.0, 7.0, "sand" if b in ["coast", "desert"] else "soil"])      # 1.7.0: his dueling ring
	if not chief.is_empty() and String(V.chief) != "":
		var cw := String(V.chief).split(" ", false, 1); poi["chief"] = chief + [cw[0], cw[1] if cw.size() > 1 else ""]
	w.post_pois.append(poi)
	if not chest.is_empty():                                         # the chief's war chest: a chest hidden on purpose, the best kind, locked while the chief has never been beaten
		w.post_more.append({"kind": "chest", "tx": t.x + int(chest[0]), "ty": t.y + int(chest[1]), "biome": b, "slot": -1, "cache": 3, "look": "chest_war", "lock": "chief_" + key,
			"lock_name": String(poi.get("chief", [0, 0, "", "the chief"])[3])})


static func _v_build(w: World, b: String, key: String, V: Dictionary, t: Vector2i) -> void:
	## Stage 1 of a village: every piece exactly where the map puts it.
	var W := int(V.w); var H := int(V.h); var x0 := t.x - W / 2; var y0 := t.y - H / 2
	var leg: Dictionary = V_THINGS.duplicate(); leg.merge(V.legend, true)
	IslePlan.cur = "%s village %s" % [b, key]
	for y in H:
		var row: String = V.things[y] if y < (V.things as Array).size() else ""
		for x in row.length():
			var ch := row[x]
			if not leg.has(ch): continue
			IslePlan._put(w, String(leg[ch]).replace("{z}", style(b)), Vector2i(x0 + x, y0 + y), 2)


static func style(b: String) -> String: return b


static func walled(key: String) -> bool:
	if not village(key).is_empty(): return true
	for part in LAYOUTS.get(key, {}).get("parts", []):
		if String(part[0]) == "fort": return true
	return false


static func size_of(key: String) -> Vector2i:
	var V := village(key)
	if not V.is_empty(): return Vector2i(int(V.w) / 2, int(V.h) / 2)
	var L: Dictionary = LAYOUTS.get(key, {})
	return Vector2i(int(L.get("w", 10)), int(L.get("h", 8)))


static func ground(w: World, b: String, key: String, t: Vector2i) -> void:
	## Stage 0: the yard. Its ground is trodden, nothing grows on it by chance, and it is named on the chart: a place where the zone's folk are.
	var V := village(key)
	if not V.is_empty(): _v_ground(w, b, key, V, t); return
	var L: Dictionary = LAYOUTS.get(key, {})
	if L.is_empty(): push_warning("Outpost: no layout " + key); return
	var hw := int(L.w); var hh := int(L.h)
	if String(L.get("ground", "")) != "": w.plan_ell(t, hw - 0.5, hh - 0.5, String(L.ground))      # trodden in the middle; grass stays in the corners and outside the wall
	if not L.get("keep_water", false): w.plan_ell(t, hw + 2, hh + 2, "land")      # a harbor or a fen keeps its water: what stands in it is set there on purpose
	w.plan_clear(t, hw + 2, hh + 2)
	for part in L.parts:
		if String(part[0]) == "ground": w.plan_ell(t + Vector2i(int(part[1]), int(part[2])), float(part[3]), float(part[4]), String(part[5]))
	w.post_pois.append({"kind": "outpost", "tx": t.x, "ty": t.y, "biome": b, "slot": -1, "name": String(L.name), "key": key, "hw": hw, "hh": hh, "guard": L.guard})


static func build(w: World, b: String, key: String, t: Vector2i, rng: RandomNumberGenerator) -> void:
	## Stage 1: what stands in the yard.
	var V := village(key)
	if not V.is_empty(): _v_build(w, b, key, V, t); menace(w, b, key, t, int(V.w) / 2, int(V.h) / 2, rng); return
	var L: Dictionary = LAYOUTS.get(key, {})
	if L.is_empty(): return
	var z := style(b)
	var nm := func(id: String) -> String: return id.replace("{z}", z)
	IslePlan.cur = "%s outpost %s" % [b, key]
	for part in L.parts:
		match String(part[0]):
			"fort": _fort(w, z, t, int(part[1]), int(part[2]), String(part[3]))
			"p": IslePlan._put(w, nm.call(String(part[1])), t + Vector2i(int(part[2]), int(part[3])), 1 if L.get("keep_water", false) else 2)      # by the water, nothing stands in it by mistake
			"a": IslePlan._put(w, nm.call(String(part[1])), t + Vector2i(int(part[2]), int(part[3])), 1)
			"jar": IslePlan._put(w, "jar_soul", t + Vector2i(int(part[1]), int(part[2])), 1)
			"row":
				var a := Vector2(int(part[2]), int(part[3])); var e := Vector2(int(part[4]), int(part[5])); var n := int(part[6])
				for i in n:
					var q := a.lerp(e, (i + 0.5) / float(n)); IslePlan._put(w, nm.call(String(part[1])), t + Vector2i(roundi(q.x), roundi(q.y)), 1)
			"strew":
				var props: Array = part[1]; var placed := 0
				for tries in int(part[6]) * 8:
					if placed >= int(part[6]): break
					var a := rng.randf() * TAU; var r := sqrt(rng.randf())
					var q := t + Vector2i(int(part[2]), int(part[3])) + Vector2i(roundi(cos(a) * r * float(part[4])), roundi(sin(a) * r * float(part[5])))
					if IslePlan._put(w, nm.call(String(props[rng.randi() % props.size()])), q, 3): placed += 1


static func menace(w: World, b: String, key: String, t: Vector2i, hw: int, hh: int, rng: RandomNumberGenerator) -> void:
	## 1.1.0: what makes a camp look like a place you should think twice about. Round all of it, a few tiles out from its edge, a broken ring of
	## sharpened stakes, skulls on poles, the zone's banners and burning braziers, with a watchtower out at each corner; and in its middle the
	## war drum, a totem and a heap of skulls. Nothing is set down in a road or in water, so the ways in stay open; the fires light it at night.
	var z := style(b); IslePlan.cur = "%s menace %s" % [b, key]
	var rx := float(hw) + 4.0; var ry := float(hh) + 3.0; var n := int((rx + ry) * PI / 3.4); var a0 := rng.randf() * TAU
	var cycle := ["spikes", "skull_pole", "spikes", "brazier", "banner_" + z, "spikes", "skull_pole", "brazier"]
	for i in n:
		var a := a0 + TAU * i / float(n); var q := t + Vector2i(roundi(cos(a) * rx), roundi(sin(a) * ry))
		if w.ground_at(q) == w.gi.path or w.ground_at(q + Vector2i(1, 0)) == w.gi.path or w.ground_at(q + Vector2i(-1, 0)) == w.gi.path: continue      # a way in
		IslePlan._put(w, String(cycle[i % cycle.size()]), q, 3)
	for c in [Vector2(-0.74, -0.74), Vector2(0.74, -0.74), Vector2(-0.74, 0.74), Vector2(0.74, 0.74)]:      # the watchtowers, out past the ring
		IslePlan._put(w, "tower_" + z, t + Vector2i(roundi(c.x * (rx + 3.0)), roundi(c.y * (ry + 3.0))), 3)
	for part in [["war_drum", Vector2i(-3, 2)], ["totem_hex" if b in ["swamp", "fungal", "desert", "barrens", "volcanic", "crystal"] else "totem_goblin", Vector2i(3, 2)], ["skull_heap", Vector2i(0, 4)]]:
		IslePlan._put(w, String(part[0]), t + (part[1] as Vector2i), 1)
	while not IslePlan.misses.is_empty() and String(IslePlan.misses.back()[0]) == IslePlan.cur: IslePlan.misses.pop_back()      # what found no room here is no fault of the map's

static func _fort(w: World, z: String, t: Vector2i, hw: int, hh: int, gates: String) -> void:
	## A palisade round the yard: a tower at each corner, the wall in three-tile pieces between them, and a gate in the middle of the south (and
	## north) side, where one piece is left out.
	for c in [Vector2i(-hw, -hh + 1), Vector2i(hw - 1, -hh + 1), Vector2i(-hw, hh), Vector2i(hw - 1, hh)]: IslePlan._put(w, "tower_" + z, t + c, 2)
	for row in [-hh + 1, hh]:
		var gate: bool = (row == hh and gates.contains("S")) or (row != hh and gates.contains("N"))
		var x := -hw + 3
		while x + 1 <= hw - 2:
			if gate and x == 0: IslePlan._put(w, "gate_" + z, t + Vector2i(0, row), 2)
			else: IslePlan._put(w, "wall_" + z, t + Vector2i(x, row), 2)
			x += 3
	for col in [-hw, hw]:
		var y := -hh + 4
		while y <= hh - 2:
			IslePlan._put(w, "wallv_" + z, t + Vector2i(col, y), 2); y += 3
