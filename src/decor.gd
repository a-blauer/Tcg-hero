class_name Decor
## 0.90.0: decorating the shop. Every piece has an appeal value, a set it belongs to, a kind (rug, wall piece, furniture, plant, light or
## showpiece) and a spot: "floor" (stands on the boards), "rug" (lies under everything, and can be walked on), or "wall" (hangs on a
## room's back wall). Appeal, added up by the rules below, is one of the main things that brings customers in (G.traffic()).
## Art: art_src/gen_decor.py (assets/buildings/decor.png); the older pieces (well, lamp, bench...) keep theirs in the fixtures sheet.

## The sets. A set's bonus comes from how many different pieces of it stand on the shop floor.
const THEMES := {
	"tavern": ["Cozy Tavern", Color("c0784a")], "grove": ["Forest Grove", Color("5aa85a")], "seaside": ["Seaside", Color("4aa0d0")],
	"arcane": ["Arcane Library", Color("9a7ae0")], "steam": ["Clockwork Workshop", Color("d0904a")], "royal": ["Royal Court", Color("d84a6a")],
	"fame": ["Hall of Fame", Color("e8b230")], "winter": ["Winterfest", Color("8ad0e0")], "harvest": ["Harvest", Color("e8843a")],
	"print": ["Old Print Shop", Color("7a9ac0")], "wild": ["Monster Museum", Color("9ab04a")]}
const THEME_ORDER := ["tavern", "grove", "seaside", "arcane", "steam", "royal", "fame", "winter", "harvest", "print", "wild"]
const SET_TIERS := [[3, 5], [5, 12], [8, 25]]       # [different pieces of one set on the shop floor, appeal]: the best tier reached counts; a whole set of fewer than 8 counts as 8
const CATS := {"rug": "Rugs", "wall": "Wall", "furniture": "Furniture", "plant": "Plants", "light": "Lights", "showpiece": "Showpieces",
	"part": "Walls and Pillars", "over": "Ceiling", "window": "Windows", "outside": "Outside"}
const CAT_ORDER := ["furniture", "wall", "rug", "plant", "light", "showpiece", "part", "over", "window", "outside"]
## 0.93.0: where a piece goes. "floor" stands on the boards; "rug" lies under everything; "wall" hangs on a back wall (two rows, see
## WALL_ROWS) or on the face of a freestanding wall ("part"); "over" hangs from the ceiling and leaves the floor free; "window" sits in one
## of the front windows' panes ("glass", seen from inside and from the street) or in the box under it ("box"); "street" stands on the
## pavement in front of the shop. A piece names its spot when its kind (cat) does not settle it.
const SPOT_OF_CAT := {"rug": "rug", "wall": "wall", "part": "part", "over": "over", "window": "window", "outside": "street"}
## 0.93.0: a back wall, and a freestanding wall's face, have two rows a wall piece can hang in: 0 at eye level, 1 high. A tall piece takes both.
const ROW_NAMES := ["Eye level", "High"]
const ROW_LIFT := 18                  # pixels the high row hangs above the eye-level row
## 0.93.0: the freestanding walls: how many columns of their face take wall pieces, and how many rows.
const FACES := {"d_display_wall": [3, 2], "d_half_wall": [2, 1], "d_pillar": [1, 2]}
const VARIETY := 2.0                  # appeal for each kind of piece (rug, wall, furniture...) on the shop floor
const COPIES := [1.0, 0.5]            # 1.10.1: the first of a piece counts in full and a second for half. Any more of the same add nothing.
const BACK_K := 0.3                   # pieces in the back room, the loft or upstairs: customers hardly see them
const STREET_K := 1.25                # pieces near the shop's front, seen from the street
const STREET_ROWS := 3                # how many rows from the front wall count as "near the front"
const WINDOW_CARD := 3.0              # appeal for each card in a Window Display, times one more than its rarity
const SKYLIGHT := 20.0                # the Skylight project
const TRAFFIC_CAP := 3.0              # appeal can at most quadruple the customers
const TRAFFIC_K := 160.0              # appeal at which it gives about 63% of that
## The names of the appeal levels, [appeal, name].
const LEVELS := [[0, "Bare"], [15, "Plain"], [40, "Tidy"], [80, "Inviting"], [140, "Charming"], [220, "Delightful"], [320, "Splendid"], [450, "Legendary"]]

## Every piece. kind "decor" so it goes through the same build, move and remove flow as fixtures. hall: shop level; rank: reputation rank;
## region: a region (1 to 3) whose map a pilot must have. light: it glows at night.
const CATALOG := {
	# ---- Rustic Tavern
	"d_rag_rug": {"name": "Rag Rug", "cost": {"fiber": 8, "berries": 3}, "appeal": 3, "theme": "tavern", "cat": "rug", "hall": 1},
	"d_antlers": {"name": "Mounted Antlers", "cost": {"wood": 4, "hide": 3}, "appeal": 4, "theme": "tavern", "cat": "wall", "hall": 1},
	"d_settle": {"name": "High-backed Settle", "cost": {"wood": 16, "hide": 2}, "appeal": 5, "theme": "tavern", "cat": "furniture", "hall": 1},
	"d_lantern_hook": {"name": "Wall Lantern", "cost": {"ore": 1, "wood": 2}, "appeal": 3, "theme": "tavern", "cat": "wall", "hall": 1, "light": true},
	"d_shields": {"name": "Crossed Shields", "cost": {"wood": 10, "ingot": 3}, "appeal": 6, "theme": "tavern", "cat": "wall", "hall": 2},
	"d_drying_herbs": {"name": "Drying Herbs", "cost": {"fiber": 4, "marigold": 2}, "appeal": 2, "theme": "tavern", "cat": "wall", "hall": 1},
	"d_hearth": {"name": "Stone Fireplace", "cost": {"stone": 80, "wood": 30, "ingot": 4, "gold": 400}, "appeal": 20, "theme": "tavern", "cat": "showpiece", "hall": 2, "light": true},
	"bench": {"name": "Bench", "cost": {"wood": 8}, "appeal": 2, "theme": "tavern", "cat": "furniture", "hall": 1},
	# ---- Forest Grove
	"oak": {"name": "Potted Tree", "cost": {"wood": 4, "fiber": 4}, "appeal": 2, "theme": "grove", "cat": "plant", "hall": 1},
	"blossom": {"name": "Potted Blossom", "cost": {"wood": 4, "berries": 6}, "appeal": 3, "theme": "grove", "cat": "plant", "hall": 1},
	"flowerbed": {"name": "Flower Planter", "cost": {"stone": 6, "berries": 4}, "appeal": 3, "theme": "grove", "cat": "plant", "hall": 1},
	"d_fern": {"name": "Potted Fern", "cost": {"wood": 2, "fiber": 6}, "appeal": 3, "theme": "grove", "cat": "plant", "hall": 1},
	"d_moss_rug": {"name": "Moss Rug", "cost": {"fiber": 10, "resin": 1}, "appeal": 3, "theme": "grove", "cat": "rug", "hall": 1},
	"d_toadstool": {"name": "Toadstool Seat", "cost": {"wood": 4, "mushroom": 3}, "appeal": 3, "theme": "grove", "cat": "furniture", "hall": 1},
	"d_birdhouse": {"name": "Birdhouse", "cost": {"wood": 8, "feather": 3}, "appeal": 4, "theme": "grove", "cat": "furniture", "hall": 1},
	"d_ivy_trellis": {"name": "Ivy Trellis", "cost": {"wood": 6, "fiber": 10}, "appeal": 5, "theme": "grove", "cat": "wall", "hall": 1},
	"d_hanging_basket": {"name": "Hanging Basket", "cost": {"fiber": 6, "berries": 3}, "appeal": 3, "theme": "grove", "cat": "wall", "hall": 1},
	"d_bonsai": {"name": "Bonsai", "cost": {"wood": 10, "stone": 6, "resin": 3}, "appeal": 6, "theme": "grove", "cat": "plant", "hall": 2},
	"d_stump_table": {"name": "Stump Table", "cost": {"wood": 14}, "appeal": 3, "theme": "grove", "cat": "furniture", "hall": 1},
	"d_flower_cart": {"name": "Flower Cart", "cost": {"wood": 24, "berries": 10, "fiber": 10, "gold": 120}, "appeal": 8, "theme": "grove", "cat": "plant", "hall": 2},
	"d_grove_tree": {"name": "Indoor Oak", "cost": {"wood": 80, "stone": 30, "resin": 10, "gold": 600}, "appeal": 22, "theme": "grove", "cat": "showpiece", "hall": 3},
	# ---- Seaside: needs the Tidelands
	"d_fish_net": {"name": "Fishing Net", "cost": {"fiber": 10, "shell": 4}, "appeal": 4, "theme": "seaside", "cat": "wall", "hall": 1, "region": 1},
	"d_rope_rug": {"name": "Rope Rug", "cost": {"fiber": 12, "salt": 2}, "appeal": 3, "theme": "seaside", "cat": "rug", "hall": 1, "region": 1},
	"d_anchor": {"name": "Ship's Anchor", "cost": {"ingot": 5, "shell": 2}, "appeal": 5, "theme": "seaside", "cat": "furniture", "hall": 1, "region": 1},
	"d_ship_wheel": {"name": "Ship's Wheel", "cost": {"wood": 10, "ingot": 2, "shell": 3}, "appeal": 6, "theme": "seaside", "cat": "wall", "hall": 1, "region": 1},
	"d_lighthouse": {"name": "Lighthouse Model", "cost": {"stone": 10, "shell": 6, "prism_glass": 1}, "appeal": 6, "theme": "seaside", "cat": "light", "hall": 1, "region": 1, "light": true},
	"d_porthole": {"name": "Porthole", "cost": {"ingot": 2, "shell": 2}, "appeal": 4, "theme": "seaside", "cat": "wall", "hall": 1, "region": 1},
	"d_coral_jar": {"name": "Coral Jar", "cost": {"shell": 6, "salt": 2}, "appeal": 4, "theme": "seaside", "cat": "plant", "hall": 1, "region": 1},
	"d_deck_chair": {"name": "Deck Chair", "cost": {"wood": 6, "cloth": 3}, "appeal": 4, "theme": "seaside", "cat": "furniture", "hall": 1, "region": 1},
	"d_sea_chart": {"name": "Sea Chart", "cost": {"paper": 6, "ink_c": 2, "shell": 2}, "appeal": 5, "theme": "seaside", "cat": "wall", "hall": 1, "region": 1},
	"d_shell_lamp": {"name": "Shell Lamp", "cost": {"shell": 4, "ingot": 1}, "appeal": 4, "theme": "seaside", "cat": "light", "hall": 1, "region": 1, "light": true},
	"d_aquarium": {"name": "Jellyfish Tank", "cost": {"prism_glass": 6, "steel": 6, "shell": 12, "gel": 6, "gold": 1500}, "appeal": 28, "theme": "seaside", "cat": "showpiece", "hall": 3, "region": 1, "light": true},
	"fountain": {"name": "Fish Tank", "cost": {"stone": 150, "steel": 4, "gold": 800}, "appeal": 12, "theme": "seaside", "cat": "showpiece", "hall": 4},
	# ---- Arcane Library
	"brazier": {"name": "Reading Lamp", "cost": {"ingot": 1, "wood": 6}, "appeal": 2, "theme": "arcane", "cat": "light", "hall": 1, "light": true},
	"d_bookcase": {"name": "Tall Bookcase", "cost": {"wood": 30, "paper": 20}, "appeal": 7, "theme": "arcane", "cat": "furniture", "hall": 2},
	"d_globe": {"name": "Globe", "cost": {"wood": 6, "ingot": 3, "gilt_leaf": 1}, "appeal": 6, "theme": "arcane", "cat": "furniture", "hall": 2},
	"d_crystal_ball": {"name": "Crystal Ball", "cost": {"crystal": 4, "ingot": 2}, "appeal": 8, "theme": "arcane", "cat": "light", "hall": 2, "rank": 4, "light": true},
	"d_star_rug": {"name": "Star Rug", "cost": {"cloth": 8, "ink_c": 3, "ink_y": 1}, "appeal": 6, "theme": "arcane", "cat": "rug", "hall": 2, "rank": 3},
	"d_candelabra": {"name": "Candelabra", "cost": {"ingot": 3, "resin": 2}, "appeal": 4, "theme": "arcane", "cat": "light", "hall": 2, "light": true},
	"d_scroll_rack": {"name": "Scroll Rack", "cost": {"wood": 6, "paper": 10}, "appeal": 4, "theme": "arcane", "cat": "wall", "hall": 2},
	"d_potion_shelf": {"name": "Potion Shelf", "cost": {"wood": 6, "gel": 4, "potion": 2}, "appeal": 5, "theme": "arcane", "cat": "wall", "hall": 2},
	"d_armchair": {"name": "Wingback Chair", "cost": {"wood": 10, "leather": 4, "cloth": 4}, "appeal": 5, "theme": "arcane", "cat": "furniture", "hall": 2},
	"d_orrery": {"name": "Brass Orrery", "cost": {"ingot": 6, "steel": 2, "crystal": 2, "gold": 300}, "appeal": 12, "theme": "arcane", "cat": "showpiece", "hall": 3, "light": true},
	# ---- Clockwork Workshop
	"d_gear_clock": {"name": "Gear Clock", "cost": {"ingot": 6, "steel": 2}, "appeal": 6, "theme": "steam", "cat": "wall", "hall": 3},
	"d_pipe_lamp": {"name": "Pipe Lamp", "cost": {"ingot": 4, "coal": 2}, "appeal": 4, "theme": "steam", "cat": "light", "hall": 3, "light": true},
	"d_boiler": {"name": "Copper Boiler", "cost": {"ingot": 8, "steel": 3, "coal": 4}, "appeal": 7, "theme": "steam", "cat": "furniture", "hall": 3},
	"d_riveted_mat": {"name": "Riveted Mat", "cost": {"ingot": 4, "cloth": 4}, "appeal": 4, "theme": "steam", "cat": "rug", "hall": 3},
	"d_gauge_panel": {"name": "Gauge Panel", "cost": {"ingot": 4, "prism_glass": 1}, "appeal": 5, "theme": "steam", "cat": "wall", "hall": 3},
	"d_tinker_table": {"name": "Tinker's Table", "cost": {"wood": 12, "ingot": 4}, "appeal": 5, "theme": "steam", "cat": "furniture", "hall": 3},
	"d_airship_model": {"name": "Airship Model", "cost": {"wood": 8, "cloth": 6, "ingot": 3}, "appeal": 9, "theme": "steam", "cat": "furniture", "hall": 3},
	"d_automaton": {"name": "Clockwork Automaton", "cost": {"steel": 10, "ingot": 10, "gilt_leaf": 2, "gold": 900}, "appeal": 18, "theme": "steam", "cat": "showpiece", "hall": 4, "light": true},
	# ---- Royal Court
	"well": {"name": "Longcase Clock", "cost": {"stone": 30}, "appeal": 3, "theme": "royal", "cat": "furniture", "hall": 1},
	"d_red_runner": {"name": "Red Carpet", "cost": {"cloth": 10, "madder": 3}, "appeal": 5, "theme": "royal", "cat": "rug", "hall": 2, "rank": 5},
	"d_royal_banner": {"name": "Royal Banner", "cost": {"silk": 3, "gilt_leaf": 1}, "appeal": 5, "theme": "royal", "cat": "wall", "hall": 2, "rank": 5},
	"d_gilt_candelabrum": {"name": "Gilded Candelabrum", "cost": {"gilt_leaf": 2, "ingot": 3}, "appeal": 7, "theme": "royal", "cat": "light", "hall": 2, "rank": 5, "light": true},
	"d_urn": {"name": "Marble Urn", "cost": {"stone": 12, "gilt_leaf": 1, "ink_c": 1}, "appeal": 6, "theme": "royal", "cat": "plant", "hall": 2, "rank": 5},
	"d_gilt_mirror": {"name": "Gilded Mirror", "cost": {"prism_glass": 1, "gilt_leaf": 2}, "appeal": 6, "theme": "royal", "cat": "wall", "hall": 2, "rank": 5},
	"d_tapestry": {"name": "Grand Tapestry", "cost": {"silk": 6, "cloth": 10, "ink_m": 2, "gold": 200}, "appeal": 10, "theme": "royal", "cat": "wall", "hall": 3, "rank": 6},
	"d_armor": {"name": "Suit of Armor", "cost": {"steel": 8, "leather": 2}, "appeal": 10, "theme": "royal", "cat": "furniture", "hall": 3, "rank": 6},
	"d_throne": {"name": "Velvet Throne", "cost": {"wood": 20, "silk": 4, "gilt_leaf": 3, "gold": 500}, "appeal": 14, "theme": "royal", "cat": "showpiece", "hall": 3, "rank": 6},
	"d_crown_case": {"name": "Crown on a Cushion", "cost": {"gilt_leaf": 4, "moonsilver": 2, "silk": 2, "gold": 800}, "appeal": 16, "theme": "royal", "cat": "showpiece", "hall": 4, "rank": 7, "region": 2},
	# ---- Hall of Fame
	"stone_marker": {"name": "Card Standee", "cost": {"stone": 25}, "appeal": 2, "theme": "fame", "cat": "furniture", "hall": 1},
	"d_framed_card": {"name": "Framed Rare Card", "cost": {"wood": 4, "paper": 2, "ink_m": 1}, "appeal": 4, "theme": "fame", "cat": "wall", "hall": 1},
	"d_poster": {"name": "Tournament Poster", "cost": {"paper": 4, "ink_c": 1, "ink_m": 1}, "appeal": 3, "theme": "fame", "cat": "wall", "hall": 1},
	"d_mascot": {"name": "Mascot Standee", "cost": {"paper": 12, "wood": 4, "ink_y": 2}, "appeal": 6, "theme": "fame", "cat": "furniture", "hall": 2},
	"d_card_pedestal": {"name": "Card Pedestal", "cost": {"stone": 8, "gilt_leaf": 1}, "appeal": 6, "theme": "fame", "cat": "furniture", "hall": 2},
	"d_plaque": {"name": "Champion's Plaque", "cost": {"wood": 4, "gilt_leaf": 1}, "appeal": 5, "theme": "fame", "cat": "wall", "hall": 2, "rank": 3},
	"d_champion_rug": {"name": "Champion's Rug", "cost": {"cloth": 12, "ink_y": 3, "gilt_leaf": 1}, "appeal": 7, "theme": "fame", "cat": "rug", "hall": 2, "rank": 4},
	"d_trophy_case": {"name": "Trophy Case", "cost": {"wood": 20, "prism_glass": 2, "gilt_leaf": 3, "gold": 500}, "appeal": 14, "theme": "fame", "cat": "showpiece", "hall": 3, "rank": 5},
	"d_neon_sign": {"name": "Glowing Sign", "cost": {"prism_glass": 4, "steel": 2, "gold": 800}, "appeal": 12, "theme": "fame", "cat": "wall", "hall": 3, "light": true},
	"d_jukebox": {"name": "Jukebox", "cost": {"wood": 14, "ingot": 4, "prism_glass": 2, "gold": 600}, "appeal": 12, "theme": "fame", "cat": "showpiece", "hall": 3, "light": true},
	"d_big_plush": {"name": "Giant Plush", "cost": {"cloth": 20, "fiber": 30, "gold": 600}, "appeal": 16, "theme": "fame", "cat": "showpiece", "hall": 3},
	"d_creature_statue": {"name": "Wyvern Statue", "cost": {"stone": 120, "mithril": 4, "gilt_leaf": 4, "gold": 1500}, "appeal": 26, "theme": "fame", "cat": "showpiece", "hall": 4, "region": 2},
	"hero_statue": {"name": "Founder's Statue", "cost": {"stone": 250, "mithril": 6, "gold": 3000}, "appeal": 30, "theme": "fame", "cat": "showpiece", "hall": 5},
	# ---- Winterfest
	"d_candle_cluster": {"name": "Candle Cluster", "cost": {"resin": 3, "stone": 2}, "appeal": 3, "theme": "winter", "cat": "light", "hall": 1, "light": true},
	"d_wreath": {"name": "Wreath", "cost": {"fiber": 6, "berries": 3}, "appeal": 3, "theme": "winter", "cat": "wall", "hall": 1},
	"d_fir_tree": {"name": "Festive Fir", "cost": {"wood": 10, "fiber": 6, "gilt_leaf": 1}, "appeal": 8, "theme": "winter", "cat": "plant", "hall": 2, "light": true},
	"d_garland": {"name": "Pine Garland", "cost": {"fiber": 10, "berries": 4}, "appeal": 5, "theme": "winter", "cat": "wall", "hall": 2, "light": true},
	"d_snow_globe": {"name": "Snow Globe", "cost": {"prism_glass": 1, "stone": 4}, "appeal": 6, "theme": "winter", "cat": "furniture", "hall": 2},
	# ---- Harvest
	"d_pumpkins": {"name": "Pumpkin Pile", "cost": {"pumpkin": 4}, "appeal": 4, "theme": "harvest", "cat": "plant", "hall": 1},
	"d_corn_sheaf": {"name": "Corn Sheaf", "cost": {"wheat": 4}, "appeal": 3, "theme": "harvest", "cat": "wall", "hall": 1},
	"d_scarecrow": {"name": "Scarecrow", "cost": {"wood": 6, "fiber": 8, "cloth": 2}, "appeal": 5, "theme": "harvest", "cat": "furniture", "hall": 2},
	# ---- no set
	"lamp": {"name": "Standing Lamp", "cost": {"ingot": 1, "wood": 4}, "appeal": 2, "theme": "", "cat": "light", "hall": 2, "light": true},
	"fence": {"name": "Rope Barrier", "cost": {"wood": 1}, "appeal": 0, "theme": "", "cat": "furniture", "hall": 1, "drag": true},
	"hedge": {"name": "Low Shelf", "cost": {"fiber": 2}, "appeal": 0, "theme": "", "cat": "furniture", "hall": 1, "drag": true},
	"d_woven_rug": {"name": "Woven Rug", "cost": {"fiber": 8}, "appeal": 2, "theme": "", "cat": "rug", "hall": 1},
	"d_runner": {"name": "Hall Runner", "cost": {"fiber": 6}, "appeal": 2, "theme": "", "cat": "rug", "hall": 1},
	"d_wall_clock": {"name": "Wall Clock", "cost": {"wood": 4, "ore": 1}, "appeal": 3, "theme": "", "cat": "wall", "hall": 1},
	"d_wall_shelf": {"name": "Wall Shelf", "cost": {"wood": 6}, "appeal": 3, "theme": "", "cat": "wall", "hall": 1},
	"d_realm_map": {"name": "Map of the Realm", "cost": {"paper": 8, "ink_c": 1, "ink_k": 1}, "appeal": 5, "theme": "", "cat": "wall", "hall": 1},
	"d_window_box": {"name": "Painted Window", "cost": {"wood": 6, "fiber": 4, "berries": 3}, "appeal": 4, "theme": "", "cat": "wall", "hall": 1},
	"d_side_table": {"name": "Side Table", "cost": {"wood": 6, "stone": 2}, "appeal": 3, "theme": "", "cat": "furniture", "hall": 1},
	"d_sofa": {"name": "Sofa", "cost": {"wood": 12, "cloth": 8}, "appeal": 6, "theme": "", "cat": "furniture", "hall": 2},
	"d_wall_sconce": {"name": "Wall Sconce", "cost": {"ingot": 1, "resin": 1}, "appeal": 2, "theme": "", "cat": "wall", "hall": 1, "light": true},
	"d_lattice_screen": {"name": "Ivy Screen", "cost": {"wood": 10, "fiber": 8}, "appeal": 5, "theme": "grove", "cat": "furniture", "hall": 1},
	# ---- Print Shop (0.93.0): the shop's own working things. Saves from before 0.93.0 had these drawn on the walls and floor; they come back as pieces in storage.
	"d_card_case": {"name": "Card Display Case", "cost": {"wood": 6, "prism_glass": 1}, "appeal": 4, "theme": "print", "cat": "wall", "hall": 1},
	"d_proof_frame": {"name": "Framed First Print", "cost": {"wood": 3, "paper": 1, "ink_k": 1}, "appeal": 3, "theme": "print", "cat": "wall", "hall": 1},
	"d_cat_chair": {"name": "Shop Cat's Chair", "cost": {"wood": 8, "cloth": 2}, "appeal": 5, "theme": "print", "cat": "furniture", "hall": 1},
	# ---- freestanding walls (0.93.0): they take wall pieces on their faces
	"d_display_wall": {"name": "Display Wall", "cost": {"wood": 24, "stone": 6}, "appeal": 3, "theme": "", "cat": "part", "hall": 1},
	"d_half_wall": {"name": "Half Wall", "cost": {"wood": 12, "stone": 4}, "appeal": 2, "theme": "", "cat": "part", "hall": 1},
	"d_pillar": {"name": "Pillar", "cost": {"stone": 16}, "appeal": 2, "theme": "", "cat": "part", "hall": 1},
	# ---- ceiling (0.93.0): they hang overhead and leave the floor free
	"d_string_lights": {"name": "String Lights", "cost": {"ingot": 2, "prism_glass": 1}, "appeal": 5, "theme": "winter", "cat": "over", "hall": 1, "light": true},
	"d_paper_lanterns": {"name": "Paper Lanterns", "cost": {"paper": 8, "resin": 2}, "appeal": 5, "theme": "", "cat": "over", "hall": 1, "light": true},
	"d_bunting": {"name": "Bunting", "cost": {"cloth": 4, "fiber": 4}, "appeal": 4, "theme": "fame", "cat": "over", "hall": 1},
	"d_chandelier": {"name": "Chandelier", "cost": {"ingot": 6, "gilt_leaf": 2, "resin": 3, "gold": 300}, "appeal": 12, "theme": "royal", "cat": "over", "hall": 2, "rank": 5, "light": true},
	"d_hanging_fern": {"name": "Hanging Fern", "cost": {"fiber": 6, "wood": 2}, "appeal": 3, "theme": "grove", "cat": "over", "hall": 1},
	"d_card_mobile": {"name": "Card Mobile", "cost": {"paper": 4, "wood": 2, "ink_c": 1}, "appeal": 4, "theme": "print", "cat": "over", "hall": 1},
	"d_hanging_banners": {"name": "Hanging Banners", "cost": {"cloth": 6, "silk": 1}, "appeal": 6, "theme": "royal", "cat": "over", "hall": 2},
	# ---- windows (0.93.0): in the front windows' panes, seen from inside and from the street
	"d_win_cards": {"name": "Card Window Display", "cost": {"paper": 6, "wood": 2}, "appeal": 5, "theme": "fame", "cat": "window", "hall": 1, "curb": true},
	"d_win_paint": {"name": "Window Lettering", "cost": {"ink_y": 1, "ink_k": 1}, "appeal": 4, "theme": "print", "cat": "window", "hall": 1, "curb": true},
	"d_win_holly": {"name": "Holly Window", "cost": {"fiber": 4, "berries": 4}, "appeal": 4, "theme": "winter", "cat": "window", "hall": 1, "curb": true},
	"d_win_curtains": {"name": "Window Curtains", "cost": {"cloth": 6}, "appeal": 3, "theme": "royal", "cat": "window", "hall": 1, "curb": true},
	"d_win_lights": {"name": "Window Lights", "cost": {"ingot": 1, "prism_glass": 1}, "appeal": 4, "theme": "winter", "cat": "window", "hall": 1, "curb": true, "light": true},
	"d_win_flowers": {"name": "Window Box", "cost": {"wood": 4, "berries": 4, "fiber": 2}, "appeal": 4, "theme": "grove", "cat": "window", "hall": 1, "curb": true, "slot": "box"},
	# ---- outside (0.93.0): on the pavement in front of the shop
	"d_planter_box": {"name": "Planter Box", "cost": {"wood": 6, "fiber": 4, "berries": 2}, "appeal": 4, "theme": "grove", "cat": "outside", "hall": 1, "curb": true},
	"d_topiary": {"name": "Topiary", "cost": {"stone": 4, "fiber": 6}, "appeal": 4, "theme": "royal", "cat": "outside", "hall": 1, "curb": true},
	"d_street_bench": {"name": "Street Bench", "cost": {"wood": 10, "ingot": 1}, "appeal": 3, "theme": "", "cat": "outside", "hall": 1, "curb": true},
	"d_chalk_board": {"name": "Chalkboard Sign", "cost": {"wood": 4, "stone": 2}, "appeal": 4, "theme": "print", "cat": "outside", "hall": 1, "curb": true},
	"d_street_lamp": {"name": "Street Lamp", "cost": {"ingot": 3, "prism_glass": 1}, "appeal": 4, "theme": "", "cat": "outside", "hall": 1, "curb": true, "light": true},
	"d_fern_urn": {"name": "Fern Urn", "cost": {"stone": 6, "fiber": 4}, "appeal": 3, "theme": "grove", "cat": "outside", "hall": 1, "curb": true},
	"d_card_spinner": {"name": "Card Spinner", "cost": {"ingot": 2, "paper": 6}, "appeal": 5, "theme": "fame", "cat": "outside", "hall": 1, "curb": true},
	# ---- 1.10.1: the third sheet (art_src/art211_decor.py)
	"d_tavern_table": {"name": "Card Table for Two", "cost": {"wood": 18, "cloth": 2, "resin": 1}, "appeal": 7, "theme": "tavern", "cat": "furniture", "hall": 1, "light": true},
	"d_boar_head": {"name": "Mounted Boar", "cost": {"wood": 6, "hide": 6, "ingot": 1}, "appeal": 8, "theme": "tavern", "cat": "wall", "hall": 1},
	"d_wine_rack": {"name": "Wine Rack", "cost": {"wood": 20, "berries": 10}, "appeal": 7, "theme": "tavern", "cat": "furniture", "hall": 1},
	"d_koi_pond": {"name": "Koi Pond", "cost": {"stone": 70, "wood": 10, "fiber": 12, "gold": 500}, "appeal": 22, "theme": "grove", "cat": "showpiece", "hall": 2},
	"d_mushroom_lamp": {"name": "Glowing Mushrooms", "cost": {"wood": 4, "mushroom": 6, "gel": 2}, "appeal": 7, "theme": "grove", "cat": "light", "hall": 1, "light": true},
	"d_flower_arch": {"name": "Rose Arch", "cost": {"wood": 14, "fiber": 12, "berries": 8}, "appeal": 9, "theme": "grove", "cat": "plant", "hall": 2},
	"d_treasure_chest": {"name": "Treasure Chest", "cost": {"wood": 12, "ingot": 4, "gold": 250}, "appeal": 12, "theme": "seaside", "cat": "showpiece", "hall": 2, "region": 1},
	"d_ship_bottle": {"name": "Ship in a Bottle", "cost": {"wood": 8, "prism_glass": 1, "cloth": 2}, "appeal": 8, "theme": "seaside", "cat": "furniture", "hall": 1, "region": 1},
	"d_jelly_lamps": {"name": "Jellyfish Lamps", "cost": {"gel": 6, "shell": 4, "ingot": 1}, "appeal": 8, "theme": "seaside", "cat": "over", "hall": 1, "region": 1, "light": true},
	"d_telescope": {"name": "Brass Telescope", "cost": {"ingot": 6, "wood": 8, "prism_glass": 1}, "appeal": 10, "theme": "arcane", "cat": "furniture", "hall": 2},
	"d_floating_books": {"name": "Floating Books", "cost": {"paper": 12, "crystal": 2}, "appeal": 8, "theme": "arcane", "cat": "over", "hall": 2, "light": true},
	"d_rune_circle": {"name": "Star Circle", "cost": {"cloth": 14, "ink_c": 4, "crystal": 3}, "appeal": 11, "theme": "arcane", "cat": "rug", "hall": 2, "rank": 3, "light": true},
	"d_gramophone": {"name": "Gramophone", "cost": {"wood": 8, "ingot": 4}, "appeal": 8, "theme": "steam", "cat": "furniture", "hall": 2},
	"d_model_railway": {"name": "Model Railway", "cost": {"wood": 24, "ingot": 6, "steel": 2, "gold": 450}, "appeal": 18, "theme": "steam", "cat": "showpiece", "hall": 3},
	"d_grand_piano": {"name": "Grand Piano", "cost": {"wood": 50, "steel": 4, "silk": 2, "gold": 900}, "appeal": 22, "theme": "royal", "cat": "showpiece", "hall": 3, "rank": 5},
	"d_marble_bust": {"name": "Marble Bust", "cost": {"stone": 20, "gilt_leaf": 1}, "appeal": 7, "theme": "royal", "cat": "furniture", "hall": 2, "rank": 4},
	"d_giant_card": {"name": "Giant Card", "cost": {"wood": 12, "paper": 16, "ink_c": 2, "ink_m": 2, "ink_y": 2}, "appeal": 12, "theme": "fame", "cat": "showpiece", "hall": 1},
	"d_prize_machine": {"name": "Prize Machine", "cost": {"ingot": 8, "prism_glass": 2, "cloth": 8, "gold": 500}, "appeal": 17, "theme": "fame", "cat": "showpiece", "hall": 3, "light": true},
	"d_pennants": {"name": "Tournament Pennants", "cost": {"cloth": 6, "wood": 2}, "appeal": 6, "theme": "fame", "cat": "wall", "hall": 1},
	"d_ice_sculpture": {"name": "Ice Swan", "cost": {"frostberry": 6, "stone": 12, "crystal": 1}, "appeal": 12, "theme": "winter", "cat": "showpiece", "hall": 2, "region": 3},
	"d_snowman": {"name": "Snowman", "cost": {"cloth": 3, "fiber": 10, "coal": 1}, "appeal": 6, "theme": "winter", "cat": "furniture", "hall": 1},
	"d_stockings": {"name": "Row of Stockings", "cost": {"cloth": 5, "wood": 1}, "appeal": 5, "theme": "winter", "cat": "wall", "hall": 1},
	"d_harvest_table": {"name": "Harvest Feast", "cost": {"wood": 20, "pumpkin": 2, "wheat": 6, "cloth": 2}, "appeal": 11, "theme": "harvest", "cat": "furniture", "hall": 1, "light": true},
	"d_jack_lantern": {"name": "Pumpkin Lantern", "cost": {"pumpkin": 3, "resin": 1}, "appeal": 6, "theme": "harvest", "cat": "light", "hall": 1, "light": true},
	"d_sunflowers": {"name": "Vase of Sunflowers", "cost": {"marigold": 5, "stone": 4}, "appeal": 6, "theme": "harvest", "cat": "plant", "hall": 1},
	"d_apple_tree": {"name": "Potted Apple Tree", "cost": {"wood": 14, "berries": 8, "fiber": 6}, "appeal": 7, "theme": "harvest", "cat": "plant", "hall": 1},
	"d_antique_press": {"name": "Antique Hand Press", "cost": {"ingot": 14, "wood": 16, "steel": 2, "gold": 400}, "appeal": 18, "theme": "print", "cat": "showpiece", "hall": 2},
	"d_card_tower": {"name": "House of Cards", "cost": {"paper": 14, "wood": 6}, "appeal": 8, "theme": "print", "cat": "furniture", "hall": 1},
	"d_type_case": {"name": "Case of Metal Type", "cost": {"wood": 6, "ingot": 2}, "appeal": 6, "theme": "print", "cat": "wall", "hall": 1},
	"d_ink_shelf": {"name": "Shelf of Inks", "cost": {"wood": 4, "ink_c": 1, "ink_m": 1, "ink_y": 1, "ink_k": 1}, "appeal": 6, "theme": "print", "cat": "wall", "hall": 1},
	"d_drying_line": {"name": "Prints on a Line", "cost": {"paper": 8, "fiber": 4, "ink_c": 1}, "appeal": 6, "theme": "print", "cat": "over", "hall": 1},
	# ---- Monster Museum (1.10.1): what a hunter brings home
	"d_dragon_skull": {"name": "Dragon Skull", "cost": {"stone": 20, "hide": 10, "wood": 10, "gold": 300}, "appeal": 14, "theme": "wild", "cat": "wall", "hall": 2},
	"d_slime_lamp": {"name": "Slime Lamp", "cost": {"gel": 8, "ingot": 1}, "appeal": 7, "theme": "wild", "cat": "light", "hall": 1, "light": true},
	"d_geode": {"name": "Split Geode", "cost": {"stone": 24, "crystal": 5}, "appeal": 12, "theme": "wild", "cat": "light", "hall": 2, "light": true},
	"d_fossil": {"name": "Fossil Slab", "cost": {"stone": 14, "wood": 2}, "appeal": 6, "theme": "wild", "cat": "wall", "hall": 1},
	"d_dragon_egg": {"name": "Dragon Egg", "cost": {"stone": 10, "ingot": 2, "coal": 2, "gold": 120}, "appeal": 9, "theme": "wild", "cat": "furniture", "hall": 2},
	"d_skeleton": {"name": "Beast Skeleton", "cost": {"stone": 60, "wood": 30, "ingot": 6, "gold": 1200}, "appeal": 26, "theme": "wild", "cat": "showpiece", "hall": 3},
	"d_beast_rug": {"name": "Paw Print Rug", "cost": {"cloth": 8, "woad": 2}, "appeal": 6, "theme": "wild", "cat": "rug", "hall": 1},
	"d_paper_dragon": {"name": "Paper Dragon", "cost": {"paper": 16, "cloth": 6, "resin": 3}, "appeal": 11, "theme": "wild", "cat": "over", "hall": 2, "light": true},
	"d_plush_shelf": {"name": "Shelf of Plushies", "cost": {"cloth": 8, "fiber": 6, "wood": 4}, "appeal": 7, "theme": "wild", "cat": "wall", "hall": 1},
	# ---- 1.10.1, of no set
	"d_chess_table": {"name": "Chess Table", "cost": {"wood": 14, "stone": 4, "cloth": 2}, "appeal": 7, "theme": "", "cat": "furniture", "hall": 1},
	"d_beanbag": {"name": "Beanbag Chair", "cost": {"cloth": 6, "fiber": 8}, "appeal": 4, "theme": "", "cat": "furniture", "hall": 1},
	"d_paint_green": {"name": "Painting: The Greenlands", "cost": {"wood": 3, "paper": 4, "ink_c": 1, "ink_y": 1}, "appeal": 6, "theme": "", "cat": "wall", "hall": 1},
	"d_paint_tide": {"name": "Painting: The Tidelands", "cost": {"wood": 3, "paper": 4, "ink_c": 2}, "appeal": 7, "theme": "", "cat": "wall", "hall": 1, "region": 1},
	"d_paint_dry": {"name": "Painting: The Drylands", "cost": {"wood": 3, "paper": 4, "ink_m": 1, "ink_y": 2}, "appeal": 8, "theme": "", "cat": "wall", "hall": 1, "region": 2},
	"d_paint_high": {"name": "Painting: The High Reaches", "cost": {"wood": 3, "paper": 4, "ink_c": 1, "ink_k": 2}, "appeal": 9, "theme": "", "cat": "wall", "hall": 1, "region": 3},
	"d_stained_glass": {"name": "Stained Glass Window", "cost": {"prism_glass": 4, "ingot": 4, "gold": 350}, "appeal": 15, "theme": "", "cat": "wall", "hall": 2, "light": true},
	"d_big_rug": {"name": "Great Hall Rug", "cost": {"cloth": 24, "madder": 4, "gold": 150}, "appeal": 11, "theme": "", "cat": "rug", "hall": 2},
	"d_cactus": {"name": "Potted Cactus", "cost": {"stone": 4, "fiber": 6}, "appeal": 4, "theme": "", "cat": "plant", "hall": 1},
	"d_palm": {"name": "Potted Palm", "cost": {"wood": 8, "fiber": 10, "stone": 6}, "appeal": 6, "theme": "", "cat": "plant", "hall": 1},
	"d_cafe_table": {"name": "Table with a Parasol", "cost": {"wood": 12, "cloth": 6, "stone": 4}, "appeal": 8, "theme": "", "cat": "outside", "hall": 1, "curb": true},
	"d_light_tree": {"name": "Tree with Lights", "cost": {"wood": 8, "fiber": 6, "resin": 3}, "appeal": 7, "theme": "winter", "cat": "outside", "hall": 1, "curb": true, "light": true},
	"d_stone_guardian": {"name": "Stone Guardian", "cost": {"stone": 30, "ingot": 2}, "appeal": 8, "theme": "wild", "cat": "outside", "hall": 2, "curb": true},
	"d_win_plush": {"name": "Plushies in the Window", "cost": {"cloth": 5, "fiber": 5}, "appeal": 6, "theme": "wild", "cat": "window", "hall": 1, "curb": true},
}
## 0.93.0: the finishes for a room's walls and floor ([name, appeal on the shop floor, set]) and what each room has to begin with.
const WALL_FINISHES := {"wainscot": ["Cream and Walnut", 0, ""], "brick": ["Red Brick", 2, "tavern"], "boards": ["Plank Boards", 2, "tavern"],
	"dado": ["Plaster and Teal", 2, ""], "stripe": ["Sage Stripe", 4, "grove"], "damask": ["Red Damask", 6, "royal"], "stone": ["Dressed Stone", 4, "royal"],
	"navy": ["Navy Panels", 5, "seaside"], "tile": ["White Tile", 3, "print"], "starry": ["Starry Night", 6, "arcane"], "leafy": ["Green Sprig", 5, "grove"]}
const WALL_ORDER := ["wainscot", "brick", "boards", "dado", "stripe", "leafy", "navy", "tile", "stone", "damask", "starry"]
const FLOOR_FINISHES := {"": ["Plain Boards", 0, ""], "oak": ["Light Oak", 3, ""], "walnut": ["Walnut", 4, "tavern"], "parquet": ["Parquet", 5, "royal"],
	"checker": ["Checkerboard", 5, "fame"], "flag": ["Flagstone", 3, "tavern"], "terra": ["Terracotta", 3, "harvest"], "blue_tile": ["Blue Tile", 5, "seaside"],
	"slate": ["Slate", 3, "steam"], "green_carpet": ["Green Carpet", 5, "grove"], "violet_carpet": ["Violet Carpet", 6, "arcane"]}
const FLOOR_ORDER := ["", "oak", "walnut", "parquet", "checker", "flag", "terra", "blue_tile", "slate", "green_carpet", "violet_carpet"]
const DEFAULT_WALL := {"front": "wainscot", "back": "brick", "loft": "boards", "up": "dado"}
const ROOMS := {"front": "Shop Floor", "back": "Back Room", "loft": "Loft", "up": "Upstairs"}
const FINISH_COST := {"gold": 60}     # to redo a room's walls or its floor
## 0.93.0: the shop front, seen from the street: the paint on its panels and the wood of its frames ([name, colour, curb appeal]).
const FRONT_PAINT := {"green": ["Leaf Green", "2f6a48", 0], "blue": ["Harbor Blue", "2f4a7a", 3], "red": ["Wine Red", "7a2f3a", 3], "plum": ["Plum", "5a3a6e", 3],
	"charcoal": ["Charcoal", "38343f", 3], "cream": ["Cream", "cdbf9c", 3], "teal": ["Teal", "2f6a6a", 3]}
const PAINT_ORDER := ["green", "blue", "teal", "red", "plum", "charcoal", "cream"]
const FRONT_FRAME := {"oak": ["Oak", "6a4630", 0], "walnut": ["Walnut", "4b2a1b", 2], "white": ["Painted White", "d8d2c4", 2], "black": ["Black", "2b2536", 2], "brass": ["Brass", "a8803a", 3]}
const FRAME_ORDER := ["oak", "walnut", "white", "black", "brass"]
## 0.93.0: the awning's stripes, once the shop's sign brings one: [name, how far round the colour wheel from its red, curb appeal].
const FRONT_AWNING := {"red": ["Cherry Red", 0.0, 0], "green": ["Forest Green", 0.33, 2], "blue": ["Harbor Blue", 0.58, 2], "plum": ["Plum", 0.8, 2], "gold": ["Mustard", 0.11, 2]}
const AWNING_ORDER := ["red", "green", "blue", "plum", "gold"]
const FRONT_FIRST := {"paint": "green", "frame": "oak", "awning": "red"}      # how the front was built: free to go back to
const FRONT_COST := {"gold": 80}      # to repaint the front, or refit its frames
## 0.93.0: what brings people to the door and what keeps them there. Curb appeal (the windows, the pavement, the paint) is what the street
## sees; shop appeal is the inside. Both bring people in, the street's view far more; the inside keeps them browsing and spending.
const CURB_TRAFFIC := 1.8
const SHOP_TRAFFIC := 0.6
const SPREAD := 4.0                   # each third of the shop floor with at least SPREAD_N pieces in it
const SPREAD_N := 3
const SPREAD_ALL := 6.0               # and all three
static var trying := {}                  # 1.10.1: a finish being tried on in the Build screen: {part, id, room}. Only seen here, and nothing is paid until it is confirmed.
static func facade(key: String) -> String:
	if not trying.is_empty() and String(trying.part) == key: return String(trying.id)
	var f: Dictionary = (G.state.get("facade", {}) as Dictionary) if not G.state.is_empty() else {}
	return String(f.get(key, FRONT_FIRST.get(key, "")))
static func front_table(key: String) -> Dictionary: return {"paint": FRONT_PAINT, "frame": FRONT_FRAME, "awning": FRONT_AWNING}.get(key, {})
static func awning_col(id: String) -> Color:
	## The awning's stripe colour for a choice, for the Decorate screen's tiles.
	return Color.from_hsv(fposmod(0.025 + float(FRONT_AWNING.get(id, FRONT_AWNING.red)[1]), 1.0), 0.62, 0.78)
static func paint_col() -> Color: return Color(String(FRONT_PAINT.get(facade("paint"), FRONT_PAINT.green)[1]))
static func frame_col() -> Color: return Color(String(FRONT_FRAME.get(facade("frame"), FRONT_FRAME.oak)[1]))
## 0.93.0: wall pieces too tall for one row: they take both the eye-level and the high row.
## 1.10.1: crates, bales, barrels and brooms: never decorations. They are gone from the catalog; an older save gets back in full what each cost (G.decor_retire).
const RETIRED := {"crates": {"wood": 6}, "d_kegs": {"wood": 18, "ore": 2}, "d_barrel_table": {"wood": 10}, "d_umbrella_stand": {"wood": 4, "hide": 1}, "d_hay_bale": {"fiber": 12}, "d_fruit_barrel": {"wood": 6, "berries": 6}, "d_gift_pile": {"paper": 6, "cloth": 2}, "d_card_boxes": {"paper": 6}, "d_paper_rolls": {"paper": 8, "wood": 2}, "d_broom": {"wood": 2, "fiber": 2}, "d_mop_bucket": {"wood": 2, "ore": 1}, "d_blank_crate": {"wood": 4, "paper": 2}, "d_tool_pegs": {"wood": 4, "ore": 1}, "d_orders_board": {"wood": 4, "paper": 3}, "d_stock_shelf": {"wood": 6, "paper": 4}, "d_bargain_crate": {"wood": 4, "paper": 2}, "d_flower_barrel": {"wood": 4, "berries": 4}}
const TALL := ["d_ivy_trellis", "d_hanging_basket", "d_ship_wheel", "d_royal_banner", "d_tapestry", "d_gilt_mirror", "d_boar_head", "d_dragon_skull", "d_stained_glass"]

static func defs() -> Dictionary:
	## The catalog as DB.BUILDINGS entries: kind "decor", a short line about it, and the spot it takes.
	var out := {}
	for id in CATALOG:
		var d: Dictionary = CATALOG[id].duplicate(true); d["kind"] = "decor"; d["spot"] = spot_of_cat(String(d.cat))
		if id in TALL: d["tall"] = true
		d["desc"] = _desc(d); out[id] = d
	return out
static func _desc(d: Dictionary) -> String:
	var t := String(d.theme)
	return ("%s set." % String(THEMES[t][0])) if t != "" else ("For an aisle. Click and drag." if d.get("drag", false) else "No set.")
static func spot_of_cat(cat: String) -> String: return String(SPOT_OF_CAT.get(cat, "floor"))
static func is_tall(type: String) -> bool: return type in TALL
static func slot(type: String) -> String: return String(CATALOG[type].get("slot", "glass")) if CATALOG.has(type) else ""      # a window piece: in the glass, or in the box under it
static func copy_k(i: int) -> float: return float(COPIES[i]) if i < COPIES.size() else 0.0      # what the copy after i others of the same piece is worth
static func outside(type: String) -> bool: return spot(type) in ["street", "window"]      # seen from the street: it counts toward curb appeal
static func blocks(type: String) -> bool: return not CATALOG.has(type) or spot(type) in ["floor", "part"]      # stands on the floor tiles and takes them
static func is_decor(type: String) -> bool: return CATALOG.has(type)
static func spot(type: String) -> String: return spot_of_cat(String(CATALOG[type].cat)) if CATALOG.has(type) else "floor"
static func level_name(a: float) -> String:
	var nm := "Bare"
	for l in LEVELS:
		if a >= float(l[0]): nm = String(l[1])
	return nm
static func level_span(a: float) -> Array:
	## [this level's floor, the next level's floor or -1 at the top].
	for i in LEVELS.size():
		if i + 1 >= LEVELS.size() or a < float(LEVELS[i + 1][0]): return [float(LEVELS[i][0]), float(LEVELS[i + 1][0]) if i + 1 < LEVELS.size() else -1.0]
	return [0.0, -1.0]
static func traffic_of(a: float) -> float: return TRAFFIC_CAP * (1.0 - exp(-maxf(0.0, a) / TRAFFIC_K))      # what appeal adds to customers, as a share (0.5 = 50% more)

# ------------------------------------------------------------------ where things stand: the game's world tells us, once it has been built
static var world_ref = null
static func room_of(type: String, tx: int, ty: int, tw := 1, th := 1) -> String:
	## "front" (the shop floor), "street" (the shop floor, near the front), "out" (in the front windows or on the pavement: seen from the
	## street, curb appeal), or "back" (anywhere else in the shop).
	if outside(type): return "out"
	if world_ref == null or not is_instance_valid(world_ref): return "front"
	if world_ref.town != null and world_ref.town.front != null and world_ref.town.street_rect().has_point(Vector2i(tx, ty)): return "out"      # a plant set out on the pavement
	var side := String(world_ref.shop_side(Vector2i(tx, ty)))
	if side != "front": return "back"
	if spot(type) == "wall": return "front"
	var fr: Rect2i = world_ref.shop_rect()
	return "street" if ty + th > fr.end.y - STREET_ROWS else "front"

# ------------------------------------------------------------------ appeal
static func breakdown(state: Dictionary, extra := {}) -> Dictionary:
	## Everything the shop's appeal is made of: {total, rows: [[label, points, note]], sets: {theme: n}, pieces: {uid: points}, cats: [..]}.
	## extra: a piece that is not placed yet, {type, tx, ty, tw, th}, counted as if it were: for the build menu's preview.
	var pieces := []                                                     # [uid, type, where, base]
	var fix_pts := 0.0
	for b in state.get("buildings", []):
		var ty := String(b.type)
		if not DB.BUILDINGS.has(ty): continue
		var d: Dictionary = DB.BUILDINGS[ty]
		if String(d.kind) == "decor":
			var at: Dictionary = DB.fix(ty, int(b.get("rot", 0)))
			pieces.append([int(b.get("uid", 0)), ty, room_of(ty, int(b.tx), int(b.ty), int(at.tw), int(at.th)), float(d.get("appeal", 0))])
		elif d.has("appeal") and room_of(ty, int(b.tx), int(b.ty)) != "back": fix_pts += float(d.appeal)      # a fixture on the shop floor that looks the part
	if not extra.is_empty():
		var et := String(extra.type)
		pieces.append([-1, et, room_of(et, int(extra.tx), int(extra.ty), int(extra.get("tw", 1)), int(extra.get("th", 1))), float(DB.BUILDINGS[et].get("appeal", 0))])
	var by_type := {}
	for p in pieces: by_type[p[1]] = (by_type.get(p[1], []) as Array) + [p]
	var deco := 0.0; var per := {}; var sets := {}; var cats := {}
	for ty in by_type:
		var list: Array = by_type[ty]
		list.sort_custom(func(p1, p2): return _where_k(String(p1[2])) > _where_k(String(p2[2])))      # the best-placed copy counts in full
		for i in list.size():
			var p: Array = list[i]; var pts: float = float(p[3]) * _where_k(String(p[2])) * copy_k(i)
			deco += pts; per[int(p[0])] = pts
		var on_floor: bool = list.any(func(p): return String(p[2]) != "back")
		if on_floor and float(list[0][3]) > 0.0:
			var th := String(Decor.CATALOG[ty].theme) if Decor.CATALOG.has(ty) else ""
			if th != "": sets[th] = int(sets.get(th, 0)) + 1
			cats[String(Decor.CATALOG[ty].cat) if Decor.CATALOG.has(ty) else "furniture"] = true
	var rows := []; var out_pts := 0.0
	for p in pieces:
		if String(p[2]) == "out": out_pts += float(per.get(int(p[0]), 0.0))
	var out_n: int = pieces.filter(func(p): return String(p[2]) == "out").size()
	rows.append(["Decorations", deco - out_pts, "%d pieces" % (pieces.size() - out_n)])
	var set_pts := 0.0
	for th in THEME_ORDER:
		var n: int = int(sets.get(th, 0)); var b := set_bonus(n, th)
		if b > 0.0: set_pts += b; rows.append(["%s set" % String(THEMES[th][0]), b, "%d pieces" % n])
	var var_pts: float = VARIETY * cats.size()
	if var_pts > 0.0: rows.append(["Variety", var_pts, "%d kinds of piece" % cats.size()])
	var spread := _spread(pieces, state)                                  # 0.93.0: a shop dressed from end to end, not in one corner
	if spread > 0.0: rows.append(["Dressed end to end", spread, "pieces across the shop floor"])
	var fin := 0.0                                                         # 0.93.0: each room's walls and floor
	for room in ROOMS:
		var f: Dictionary = (state.get("finish", {}) as Dictionary).get(room, {})
		var wf := String(f.get("wall", DEFAULT_WALL.get(room, ""))); var ff := String(f.get("floor", ""))
		var k := 1.0 if room == "front" else BACK_K
		fin += k * (float(WALL_FINISHES.get(wf, ["", 0])[1]) + float(FLOOR_FINISHES.get(ff, ["", 0])[1]))
	if fin > 0.0: rows.append(["Walls and floors", fin, "the finish of each room"])
	if fix_pts > 0.0: rows.append(["Fixtures", fix_pts, "on the shop floor"])
	var win := 0.0; var gal := 0.0
	var win_cap := 3 * (state.get("buildings", []) as Array).filter(func(b): return String(b.type) == "window_display").size()
	for c in state.get("cards", []):
		if c.get("win", false) and win_cap > 0: win += WINDOW_CARD * (1 + int(c.v))
		if c.get("show", false): gal += 1.0 + int(c.v) * 1.5
	if win > 0.0: rows.append(["Window display", win, "rarer cards count for more"])
	if gal > 0.0: rows.append(["Card Gallery", gal, "cards on show"])
	var floor_n := 0
	for r in state.get("roads", []):
		if world_ref == null or String(world_ref.shop_side(Vector2i(int(r[0]), int(r[1])))) == "front": floor_n += 1
	var flo := minf(10.0, floor_n * 0.1)
	if flo > 0.0: rows.append(["Flooring", flo, "carpet and tiles"])
	var sky := SKYLIGHT if (state.get("projects", []) as Array).has("skylight") else 0.0
	if sky > 0.0: rows.append(["Skylight", sky, ""])
	var shop := deco - out_pts + set_pts + var_pts + spread + fin + fix_pts + win + gal + flo + sky
	# ---- curb appeal: what the street sees
	if out_pts > 0.0: rows.append(["In the windows and outside", out_pts, "%d pieces" % out_n])
	var fa: Dictionary = state.get("facade", {})
	var paint := float(FRONT_PAINT.get(String(fa.get("paint", "green")), [0, 0, 0])[2]) + float(FRONT_FRAME.get(String(fa.get("frame", "oak")), [0, 0, 0])[2])
	if G.front_has("awning"): paint += float(FRONT_AWNING.get(String(fa.get("awning", "red")), [0, 0, 0])[2])
	if paint > 0.0: rows.append(["Front paint and frames", paint, "seen from the street"])
	var curb := out_pts + paint
	return {"total": shop + curb, "shop": shop, "curb": curb, "rows": rows, "sets": sets, "pieces": per, "cats": cats.keys(), "extra": float(per.get(-1, 0.0))}
static func _spread(pieces: Array, state: Dictionary) -> float:
	## The shop floor in three, end to end: each third with a few different pieces in it counts, and all three more. (1.10.1: different: a row of one chair is no dressing.)
	if world_ref == null or not is_instance_valid(world_ref): return 0.0
	var fr: Rect2i = world_ref.shop_rect(); var kinds := [{}, {}, {}]; var by := {}
	for b in state.get("buildings", []): by[int(b.get("uid", 0))] = b
	for p in pieces:
		if String(p[2]) not in ["front", "street"] or not by.has(int(p[0])): continue
		var b: Dictionary = by[int(p[0])]; var at: Dictionary = DB.fix(String(b.type), int(b.get("rot", 0))); var cx := float(b.tx) + float(at.tw) / 2.0
		kinds[clampi(int((cx - fr.position.x) * 3.0 / float(fr.size.x)), 0, 2)][String(p[1])] = true
	var full: int = kinds.filter(func(k): return k.size() >= SPREAD_N).size()
	return SPREAD * full + (SPREAD_ALL if full == 3 else 0.0)
static func traffic_mix(shop: float, curb: float) -> float: return traffic_of(curb * CURB_TRAFFIC + shop * SHOP_TRAFFIC)
static func _where_k(w: String) -> float: return STREET_K if w == "street" else (1.0 if w in ["front", "out"] else BACK_K)
static func set_bonus(n: int, theme := "") -> float:
	## A set's bonus for n different pieces on the shop floor. A small set, complete, counts as the top tier.
	var b := 0.0
	for t in SET_TIERS:
		if n >= int(t[0]): b = float(t[1])
	if theme != "" and n >= set_size(theme): b = float(SET_TIERS[-1][1])
	return b
static func next_tier(n: int, theme := "") -> Array:
	## [pieces needed, appeal] for the next tier of a set, or [] past the last.
	for t in SET_TIERS:
		if n < int(t[0]):
			if theme != "" and int(t[0]) >= set_size(theme): return [set_size(theme), int(SET_TIERS[-1][1])]      # the whole of a small set
			return t
	return []
static func set_size(theme: String) -> int:
	var n := 0
	for id in CATALOG:
		if String(CATALOG[id].theme) == theme: n += 1
	return n
