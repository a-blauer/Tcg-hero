extends Node
## Static game data: species, items, buildings, weapons, biomes.

const TILE := 16
const CHUNK := 16
const WORLD := 1280           # tiles across the world
const OVER := 11088           # rows of the overworld: one continent, the city at its south end and twelve zones stacked north of it
const UNDER_WAS := 1152
const UNDER := UNDER_WAS + 336           # extra rows below the overworld that hold the dungeons and every indoor place
## The zones from south to north: each harder than the one before. (Your own starting zone, if it is not the first of these, changes places with it.)
const ZONE_ORDER := ["meadow", "forest", "autumn", "coast", "swamp", "fungal", "steppe", "desert", "barrens", "volcanic", "crystal", "tundra"]
const BLOCK := 128            # one underground area
const DELVE_W := 208          # a zone's dungeon is larger than that: this many tiles wide
const DELVE_H := 256          # and this many tall. Six to a row: the twelve of them fill the first 512 rows of the underground (block slots 0 to 39)
const DELVE_ROW := 6
const DAY_LEN := 1800.0       # seconds for the whole 24 hours. The waking day, 6 am to 10 pm, is two thirds of it: 20 minutes
const DAY_START := 6.0        # the hour a day begins: you wake, the staff come in, the blimp flies
const SHOP_OPEN := 14.0       # 1.26.0: customers come from 2 to 8 in the afternoon (seven and a half minutes). The rest of the day is for getting ready
const SHOP_CLOSE := 20.0
const WEEK := ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]      # 2.1.0: the first day of a game is a Monday. The shop is closed on Saturday and Sunday (G.weekend)
const SHIFT_FROM := 12.0      # 2.0.1: the staff work one shift, noon to 8, and go home after it ("Their shifts should be from 12 to 8")
const SHIFT_TO := 20.0
const SHIFT_PACE := 1.75      # and get as much done in those eight hours as they did in the fourteen they used to work
const NIGHT := 22.0           # the hour the blimp dock shuts, and a tournament at your own tables has to be over
const BED_FROM := 20.0        # the earliest you can turn in
const PASS_OUT := 2.0         # still up at this hour, you fall asleep where you stand
const LATE_FARE := 40         # what the night crew charges on top to bring you home after midnight
## Pacing: how fast the game hands things out, all in one place. Customers: seconds between them at an empty shop, the least it can ever be,
## and what each point of prosperity takes off. Stations: every station's time is multiplied by this. Essence: the chance an enemy that has
## not fed carries any, the chance for one of their leaders, the chance for a creature. Gold and loot: multipliers on what falls.
## Fittings: small improvements bought one at a time for a single station. [name, what it does, cost]. A station's level makes it faster; fittings change how it works.
const FITTINGS := {"double": ["Wider bench", "20% of batches come out double.", {"gold": 3000, "wood": 40, "resin": 6}],
	"hopper": ["Feed hopper", "Runs at 40% speed with no worker.", {"gold": 5000, "ingot": 8, "leather": 4}]}
const FIT_ORDER := ["double", "hopper"]
const FIT_KINDS := ["prod", "recipe", "press", "paper", "ink", "cut"]
const CASE_LIGHTS := {"gold": 3000, "ingot": 2, "prism_glass": 1}                  # case lighting: cards in a lit case sell for 8% more
## Grand projects: the big things a shop saves up for, bought in this order at the counter. [id, name, gold, what it does].
const PROJECTS := [["skylight", "Skylight", 25000, "+20 appeal."],
	["second_till", "Second Till", 50000, "Counter sales go twice as fast."],
	["vault", "Strongroom", 80000, "Rare and better cards sell for 10% more."],
	["line_shaft", "Line Shaft", 140000, "All stations work 25% faster."],
	["berth", "Private Berth", 240000, "The mail blimp stops at your own dock. Mail orders pay 25% more."],
	["charter", "Guild Charter", 400000, "Cards sell for 12% more."]]
## How many cards a Display Case holds at each level.
const CASE_CAP := [8, 12, 16]
const BINDER_CAP := [16, 24, 32]                                  # a Singles Binder: more room than a case, Commons and Uncommons only
const BIN_CAP := [12, 20, 30]                                     # a Bargain Bin
const BIN_PRICE := 0.5                                            # what a card in the bin sells for, against its ticket
const BIN_BUYERS := ["browser", "kid", "player", "tourist"]       # who will take a card from the bin when nothing else suits
const SNACK_PRICE := [10, 20, 30]      # whole gold since 0.49.1 (it was 6, 9, 12 tenths)
#                                  # gold for a snack, by the level of the Snack Bar
const SNACK_WAIT := 1.5                                           # how much longer a customer with a snack will wait
const SNACK_BUY := 1.2                                            # 0.90.0: and how much likelier they are to buy, for the rest of their visit
const SNACK_WANT := {"kid": 0.85, "browser": 0.6, "player": 0.6, "tourist": 0.7, "collector": 0.4, "patron": 0.5}      # 0.90.0: who stops at the Snack Bar on the way in
const FEATURE_GAIN := [0.15, 0.20, 0.25]                          # what the Deck Table adds to cards of its element
const TRADE_IN := [0.55, 0.75]                                    # what a trade-in costs, against the card's value
const PREORDER_PAY := 1.2
const DOCK_TIME := 5.0                                           # seconds someone on Deliveries takes to carry one crate in
const VEND_NIGHT := 3                                             # packs a Vending Machine sells in a night, for each level
## What else comes out of a tree or a rock, by island: [the extra material, the chance with each one felled or broken].
const NODE_EXTRA := {"wood": {"forest": ["resin", 0.3], "swamp": ["resin", 0.3], "autumn": ["resin", 0.35], "fungal": ["resin", 0.3]},
	"stone": {"desert": ["flint", 0.3], "steppe": ["flint", 0.3], "barrens": ["flint", 0.35], "meadow": ["flint", 0.12]}}      # 0.91.0: no salt or coal from plain rock any more: each comes from a node of its own (ore_salt, ore_coal)
## Playing together. Enemies are counted and built for the tamers who are in the place with them: the same zone above ground, the same dungeon or cave
## below. Someone back in the shop printing is not counted. For each tamer after the first: half as many enemies again, each with three tenths more
## health; a boss, of which there is still only one, seven tenths more. Two tamers meet about twice the health that one does.
const CROWD := {"n": 0.0, "hp": 0.8, "boss": 0.7}      # 0.55.0: with more players there are no more enemies than before; each has four fifths more health for every player after the first
const PACE := {"xp": 0.5, "customer_base": 26.0, "customer_floor": 2.6, "customer_per_prosperity": 0.16, "station": 3.5,
	"essence_foe": 0.2, "essence_leader": 0.4, "essence_creature": 0.0, "essence_study": 0.03, "essence_relic": 0.04, "essence_dry": 0.012, "essence_fed": 0.0, "essence_delve": 0.2, "band_pay": 0.67, "delve_hp": 0.8, "delve_loot": 0.5,      # halved in 0.26.0: eight minutes on the first island gave 28
	"loot_foe": 0.3, "loot_creature": 0.45, "paper_ink": 0.25}

## 1.8.0: what a zone's creatures are worth, over and above their kind and level. Which rare kinds happen to live where had made
## some zones' cards cheaper than those of the zone before: with these, a Common is worth more in every zone than in the last.
const ZONE_PRICE := {"meadow": 1.0, "forest": 0.85, "autumn": 1.0, "coast": 0.95, "swamp": 1.3, "fungal": 0.93, "steppe": 0.78, "desert": 1.47, "barrens": 1.12, "volcanic": 0.76, "crystal": 0.98, "tundra": 1.5}
## 1.8.0: experience from the shop and the card table, as shares of what your next level needs: a sale you ring up yourself, one your staff do, a
## well-made piece and a perfect one, a match won (and more for a stronger rival) or lost, a tournament won.
const LEARN := {"serve": 0.006, "staff": 0.0015, "fine": 0.004, "perfect": 0.008, "win": 0.04, "win_skill": 0.12, "loss": 0.02, "cup": 0.25, "dig": 0.0018, "dug_card": 0.012, "dug_ess": 0.006, "cave": 0.02}      # the last four: what digging teaches: a piece of ore, a damaged card, essence (by rarity: twice, then five times as much), a cavern

const RARITY := ["Common", "Uncommon", "Rare", "Epic", "Mythic"]
const WILD_RARE := 0.05                             # 0.66.4: one wild creature in 20 is a rarer form; which rarity is then rolled from RARITY_WEIGHT (Uncommon to Mythic)
const NODE_ENCHANTED := 0.01                        # 0.66.4: one tree, rock or plant in 100 out in the zones is enchanted on a given day; which rarity is then rolled the same way
const NODE_MORE := [1, 2, 3, 4, 5]                  # an enchanted rock, lode or plant gives this many times what a plain one gives
const AURA_COL := [Color("ffffff"), Color("86f26a"), Color("5fa8ff"), Color("c07aff"), Color("ffcf4a")]      # the glow under something Uncommon to Mythic: the rarity colors, brightened so they show on grass
const FORM_ESSENCE := [0.0, 0.15, 0.10, 0.08, 0.05]      # 0.64.0: a rarer wild creature's essence is this much more likely to be of its own rarity (Uncommon to Mythic)
static var _aura_tex: Texture2D
static func aura() -> Texture2D:
	## A soft round pool of light, drawn once: what lies under a rarer creature or an enchanted tree or rock, tinted to its rarity.
	if _aura_tex == null:
		var g := Gradient.new(); g.set_color(0, Color(1, 1, 1, 1.0)); g.set_color(1, Color(1, 1, 1, 0.0)); g.add_point(0.55, Color(1, 1, 1, 0.6)); g.add_point(0.8, Color(1, 1, 1, 0.18))
		var gt := GradientTexture2D.new(); gt.gradient = g; gt.fill = GradientTexture2D.FILL_RADIAL; gt.fill_from = Vector2(0.5, 0.5); gt.fill_to = Vector2(1.0, 0.5); gt.width = 64; gt.height = 64; _aura_tex = gt
	return _aura_tex
static func aura_sprite(col: Color, w: float, h: float) -> Sprite2D:
	## The pool itself: w by h pixels on the ground, added to what is under it so it reads as light and never hides the grass.
	## 0.92.0: drawn at its own size in whole pixels (FxDraw.pool_tex: three soft bands, brighter to the middle), not a smooth blob stretched to
	## fit: the bands tint the ground in the colour (so it keeps its hue on brown earth too), and a small heart is added over them so it shines.
	var s := Sprite2D.new(); s.texture = FxDraw.pool_tex(int(round(w)), int(round(h))); s.modulate = Color(col.r, col.g, col.b, 0.7); s.z_index = -1
	var core := Sprite2D.new(); core.texture = FxDraw.pool_tex(int(round(w * 0.5)), int(round(h * 0.5))); core.modulate = Color(1, 1, 1, 0.6)
	var m := CanvasItemMaterial.new(); m.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; core.material = m; s.add_child(core); return s
const RARITY_COL := [Color("9a9aa2"), Color("5aa85a"), Color("4a8ae0"), Color("a05ae0"), Color("e8b230")]
# Economy pass (v12.4): the whole curve is set so the Card Works is about eleven hours away, not three. See NOTES.md for the model.
const RARITY_VALUE := [1.5, 3.0, 5.5, 11.0, 25.0]      # 2.1.0: Commons are worth half as much again and Uncommons a third more (they were 1 and 2.2): it is what most customers come in for
const LEVEL_VALUE := 0.10          # what each level of a card adds to its price
const RARITY_WEIGHT := [780.0, 150.0, 52.0, 15.0, 3.0]
const GRADE := {"echo": ["Echo", 1.0, "An old, faded print."], "essence": ["Printed", 2.0, "Printed and cut in a card shop."], "living": ["Living", 2.0, "Made from a creature caught alive."], "pedigree": ["Pedigree", 2.6, "Made from a creature bred in a shop."]}
## Sealed essence comes in five strengths, set by how dangerous its carrier was. Stronger essence holds rarer forms and higher-level creatures.
# Finishes a shop can put on a card, and what each is made with. The materials come only from the more dangerous islands.
const FINISH := {"holo": ["Holographic", 1.8]}       # name, price multiple. 1.5.0: a card comes out of the altar holographic by chance (FINISH_ODDS); no station. 1.5.1: no stamped cards does it
const FINISH_ODDS := {"holo": [0.025, 0.008]}       # the chance, and how much more for each step of the essence's rarity above Common
const SLAB := {6: 0.8, 7: 1.0, 8: 1.2, 9: 1.5, 10: 2.5}                                                        # a graded card's price multiple
const SLAB_ODDS := [[10, 0.08], [9, 0.24], [8, 0.34], [7, 0.24], [6, 0.10]]
const ASK := {"holo": "Do you have any holos?", "graded": "Do you have anything graded?"}
# ---- gear: what the tamer wears. Five places to wear something, six grades of each, and each grade is made from what one tier of island gives.
const GEAR_SLOTS := ["head", "body", "hands", "feet", "charm"]
const GEAR_SLOT_NAME := {"head": "Helm", "body": "Chest", "hands": "Gloves", "feet": "Boots", "charm": "Charm"}
const GEAR_TIER := ["", "Leather", "Iron", "Steel", "Mithril", "Adamant", "Starglass"]      # 0.80.0: the grades are the metals, region by region
const GEAR_LEVEL := [0, 1, 3, 5, 10, 16, 22]                    # the tamer level each grade asks for
const GEAR_COL := [Color("ffffff"), Color("c89a5a"), Color("b8c0cc"), Color("7f93ad"), Color("6ad0d8"), Color("4fb880"), Color("b08af0")]
const GEAR_NAME := {"head": ["", "Leather Cap", "Iron Helm", "Steel Helm", "Mithril Circlet", "Adamant Helm", "Starglass Crown"],
	"body": ["", "Leather Jerkin", "Iron Cuirass", "Steel Cuirass", "Mithril Mail", "Adamant Plate", "Starglass Plate"],
	"hands": ["", "Leather Gloves", "Iron Gauntlets", "Steel Gauntlets", "Mithril Grips", "Adamant Gauntlets", "Starglass Gauntlets"],
	"feet": ["", "Leather Boots", "Iron Greaves", "Steel Greaves", "Mithril Treads", "Adamant Greaves", "Starglass Greaves"],
	"charm": ["", "Clover Charm", "Iron Token", "Steel Signet", "Mithril Lens", "Adamant Locket", "Star Compass"]}
## 0.80.0: the region whose metal a grade is made of. The daily rack only offers a grade once its region is open.
const GEAR_REGION := [0, 0, 0, 1, 2, 3, 3]
const GEAR_WEIGHT := {"head": 1.0, "body": 1.6, "hands": 0.8, "feet": 0.8, "charm": 1.0}
const CHARM_STATS := [{}, {"mana": 16.0}, {"def": 6.0}, {"luck": 8.0}, {"crit": 8.0, "mana": 30.0}, {"essence": 10.0, "hp": 25.0}, {"atk": 10.0, "speed": 6.0, "essence": 8.0}]      # 2.1.4: nothing you wear touches what cards sell for (the third gave +12% on sales): "I dont really want combat gear affecting shop stuff". 1.4.0: each worth about the helm of its grade (GearBudget)
const STAT_TEXT := {"hp": "+%d health", "def": "%d%% less damage taken", "atk": "+%d%% attack", "crit": "+%d%% critical", "speed": "+%d%% speed", "mana": "+%d mana", "regen": "+%d mana per second", "mend": "+%d health per second", "luck": "%d%% chance to take no damage from a hit", "essence": "+%d%% essence from enemies", "steal": "Heals you for %d%% of the damage you deal", "spell": "+%d%% ability damage"}

# ---- The four stats points go into at each level. 2.2.0: no classes ("Remove choosing a class. Instead, have armor and weapons require a certain stat level to equip"): what you put your
# points in decides what you can use (Abil.need), and each of the first three makes its own weapons and abilities hit harder. Inside the game they keep the names they had.
const STATS := ["might", "finesse", "spirit", "vigor"]
const STAT_NAME := {"might": "Strength", "finesse": "Dexterity", "spirit": "Intelligence", "vigor": "Vitality"}
const STAT_GIVE := {"might": {"hp": 1.0}, "finesse": {"crit": 0.2}, "spirit": {"mana": 1.5}, "vigor": {"hp": 5.0}}      # beside 1% more damage a point with their own weapons and abilities (STAT_HIT)
const STAT_HIT := 1.0
const STAT_START := 8                  # points a new hero has (a class gave five, and a gift worth about three)
const PASSIVE_EVERY := 2               # a passive to pick at every second level (a point each level was for abilities as well, and those come with armor now)
const STAT_POINTS := 3                 # and how many more each level brings (two, and one a class put in by itself)
const WEAPON_STAT := {"sword": "might", "greatsword": "might", "axes": "might", "cannon": "might", "dagger": "finesse", "bow": "finesse", "crossbow": "finesse", "staff": "spirit", "wand": "spirit"}
const STAT_WORDS := {"might": "Each point: +1% damage with Strength weapons and abilities, and +1 health.", "finesse": "Each point: +1% damage with Dexterity weapons and abilities, and +0.2% critical.", "spirit": "Each point: +1% damage with Intelligence weapons and abilities, and +1.5 mana.", "vigor": "Each point: +5 health."}
const STAT_FOR := {"might": "Swords, greatswords, axes and cannons", "finesse": "Daggers, bows and crossbows", "spirit": "Staffs and wands", "vigor": "Staying alive"}
const FIRST_WITH := {"sword": "bash", "greatsword": "slam", "axes": "rush", "cannon": "hook", "dagger": "step", "bow": "wolf", "crossbow": "smoke", "staff": "firebolt", "wand": "nova"}      # the ability a new hero begins with, by the weapon they pick: it comes on a piece of leather (G.first_weapon)
const STAT_ICON := {"might": "sword", "vigor": "heart", "finesse": "feather", "spirit": "essence"}

# ---- 1.1.0: what the enemies of each zone carry and its chests hold: two sets of armor (one heavy, one light) and four weapons, one of each
# kind, with the zone's own trick. Their worth goes by the zone: ZONE_GRADE is the crafted grade each zone's gear stands beside.
const ZONE_GRADE := [1.0, 1.5, 2.0, 2.5, 3.0, 3.4, 3.8, 4.2, 4.6, 5.0, 5.5, 6.0]
const ZONE_SETS := {"meadow": ["Meadowguard", "Wildflower"], "forest": ["Thornbark", "Mosswalker"], "autumn": ["Harvest", "Scarecrow"], "coast": ["Tideguard", "Driftweave"],
	"swamp": ["Bogiron", "Mirefoot"], "fungal": ["Sporeshell", "Glowcap"], "steppe": ["Windrider", "Nomad"], "desert": ["Sunforged", "Dunecloak"],
	"barrens": ["Bonewall", "Dustwalker"], "volcanic": ["Emberplate", "Cinderwrap"], "crystal": ["Prismguard", "Glimmerweave"], "tundra": ["Frostbound", "Snowstalker"]}
const ZONE_PIECE := [{"head": "Helm", "body": "Plate", "hands": "Gauntlets", "feet": "Greaves"}, {"head": "Hood", "body": "Tunic", "hands": "Gloves", "feet": "Boots"}]
const ZONE_WEAPONS := {      # 1.12.0: a sword kind, a greatsword kind, a dagger kind, something that shoots, something magic, and in the Greenlands something else to throw or fire (ZW_TYPES)
	"meadow": ["Clover Blade", "Haymaker Scythe", "Shearing Knives", "Lark Bow", "Daisy Wand", "Lucky Horseshoes"], "forest": ["Bramble Saber", "Woodcutter Greataxe", "Thorn Fangs", "Yew Longbow", "Elderwood Staff", "Woodsman's Hatchets"],
	"autumn": ["Harvest Falchion", "Pumpkin Maul", "Reaping Sickles", "Cider Crossbow", "Lantern Staff", "Scattergourd"], "coast": ["Coral Cutlass", "Anchor Maul", "Shell Knives", "Harpoon Thrower", "Pearl Wand"],
	"swamp": ["Leech Blade", "Bog Cleaver", "Viper Fangs", "Reed Crossbow", "Willow Staff"], "fungal": ["Mycelium Blade", "Capbreaker", "Spore Needles", "Puffball Launcher", "Toadstool Wand"],
	"steppe": ["Steppe Saber", "Horselord Glaive", "Twin Kukris", "Horn Bow", "Windcaller Staff"], "desert": ["Sun Khopesh", "Obelisk Hammer", "Scorpion Stings", "Sunshot", "Scarab Wand"],
	"barrens": ["Bone Saw", "Rib Cleaver", "Vulture Talons", "Marrow Bow", "Bone Staff"], "volcanic": ["Magma Edge", "Basalt Maul", "Ember Fangs", "Firespitter", "Cinder Wand"],
	"crystal": ["Prism Blade", "Geode Crusher", "Shard Knives", "Lightcaster", "Prism Staff"], "tundra": ["Rime Blade", "Glacier Greataxe", "Icicle Fangs", "Frostbite Bow", "Snowflake Wand"]}
const ZONE_COL := {"meadow": Color("8fd06a"), "forest": Color("3f9a52"), "autumn": Color("e08a2e"), "coast": Color("4fb8d8"), "swamp": Color("7a9a4a"), "fungal": Color("b07ae0"),
	"steppe": Color("d8c070"), "desert": Color("f0c040"), "barrens": Color("c8b8a0"), "volcanic": Color("f05a30"), "crystal": Color("7ae0f0"), "tundra": Color("b8dcff")}
const ZW_TYPES := {"meadow": ["bow", "wand", "axes"], "forest": ["bow", "staff", "axes"], "autumn": ["crossbow", "staff", "cannon"], "coast": ["crossbow", "wand"], "swamp": ["crossbow", "staff"], "fungal": ["cannon", "wand"],
	"steppe": ["bow", "staff"], "desert": ["cannon", "wand"], "barrens": ["bow", "staff"], "volcanic": ["cannon", "wand"], "crystal": ["crossbow", "staff"], "tundra": ["bow", "wand"]}      # the kinds of a zone's fourth weapon and on: the first three are always a sword, a greatsword and daggers
static func zone_weapon_type(zone: String, k: int) -> String: return String((["sword", "greatsword", "dagger"] + (ZW_TYPES[zone] as Array))[k])
static func lerp_list(l: Array, x: float) -> float:
	var i := clampi(int(floor(x)), 0, l.size() - 1); var j := mini(i + 1, l.size() - 1); return lerpf(float(l[i]), float(l[j]), clampf(x - i, 0.0, 1.0))
static func zone_armor_id(zone: String, set_i: int, slot: String) -> String: return "%s_%d" % [slot, 100 + ZONE_ORDER.find(zone) * 2 + set_i]
static func zone_armor_ids(zone: String) -> Array:
	var out := []
	for s in 2:
		for slot in ["head", "body", "hands", "feet"]: out.append(zone_armor_id(zone, s, slot))
	return out
static func zone_weapon_ids(zone: String) -> Array: return range((ZONE_WEAPONS[zone] as Array).size()).map(func(k): return "%s:%d" % [zone, k])
static func zone_weapon(id: String) -> Dictionary:
	## Everything about one zone weapon: "swamp:2" is the swamp's dagger-kind. The same shape as weapon() gives. 1.12.0: with its level and modifiers
	## (Mods), if its id says it has any, and handling as its own style says (Arsenal).
	var parts := bare(id).split(":"); var zone: String = parts[0]; var k := clampi(int(parts[1]), 0, (ZONE_WEAPONS[zone] as Array).size() - 1); var zi := ZONE_ORDER.find(zone); var eq: float = ZONE_GRADE[zi]; var type := zone_weapon_type(zone, k); var base: Dictionary = Arsenal.style("%s:%d" % [zone, k], type)
	var m := Mods.read(id); var up := 1.0 + Mods.EACH_W * int(m.plus); var stats := {"crit": roundf(2.0 * eq)}
	if eq >= 3.0: stats["atk"] = roundf(1.5 * (eq - 2.0))
	var ms := Mods.stats(m, false, eq)
	for s in ms: stats[s] = float(stats.get(s, 0.0)) + float(ms[s])
	return {"id": id, "zone": zone, "k": k, "type": type, "grade": clampi(int(floor(eq)), 1, 6), "name": Mods.title(String(ZONE_WEAPONS[zone][k]), m, false), "dmg": float(base.dmg) * lerp_list(WEAPON_POWER, eq) * 1.06 * up, "power": lerp_list(WEAPON_POWER, eq) * 1.06 * up,
		"stats": stats, "cost": {}, "level": int(round(lerp_list(GEAR_LEVEL, eq))), "icon": "w_%s_%d" % [type, clampi(int(round(eq)), 1, 6)], "desc": String(base.desc), "heavy": String(base.heavy), "kind": String(base.name), "eq": eq, "plus": int(m.plus), "mods": m.keys, "strip": "actors/wz_%s_%d" % [zone, k]}
# 1.29.1: names and numbers in a sentence. The player found "The berries is growing": whatever puts a name in front of a verb asks many(), and whatever counts things asks n().
static func many(name_: String) -> bool:
	## Whether a name stands for several: "Berries", "Play Tables"; not "Prism Glass", "Lapis", "Bone Colossus" or "House of Cards".
	var s := name_.to_lower(); return s.ends_with("s") and not (s.ends_with("ss") or s.ends_with("us") or s.ends_with("is")) and not (" of " in s or " with " in s or ": " in s)
static func an(name_: String) -> String: return ("an " if name_.left(1).to_lower() in ["a", "e", "i", "o", "u"] else "a ") + name_
static func n(count: int, noun: String) -> String: return "%d %s%s" % [count, noun, "" if count == 1 else "s"]      # "1 card", "2 cards"
static func bare(id: String) -> String: return id.get_slice("~", 0)      # 1.12.0: an id without its modifiers and level (Mods)
static func gear_no(id: String) -> int: return int(bare(id).get_slice("_", 1)) if id != "" else 0      # the number in a piece of armor's id: its grade, or 100 and up for a zone's
static func item_zone(id: String) -> String:
	id = bare(id)
	## The zone a piece of gear or a weapon is from: "" for what is bought or made.
	if ":" in id: return id.split(":")[0]
	var parts := id.split("_")
	if parts.size() == 2 and int(parts[1]) >= 100: return ZONE_ORDER[(int(parts[1]) - 100) / 2]
	return ""
static func gear_art(tier: int) -> int:
	## The grade whose picture a piece is worn as, until it has one of its own: a zone's set stands in the grade beside it.
	return tier if tier < 100 else clampi(int(round(ZONE_GRADE[(tier - 100) / 2])), 1, 6)

## 2.2.0: what a piece is good at goes by the stat its ability asks for, so much for each grade: Strength is thick armor, Dexterity quick and sharp, Intelligence mana and stronger abilities, Vitality
## health. All four are worth the same (GearBudget.kinds). A charm goes by its grade alone (CHARM_STATS).
const GEAR_KIND := {
	"head": {"might": {"hp": 6.5, "def": 0.5}, "finesse": {"hp": 4.5, "crit": 2.0}, "spirit": {"hp": 3.0, "mana": 4.0, "spell": 1.5}, "vigor": {"hp": 8.0}},
	"body": {"might": {"hp": 14.0, "def": 2.0}, "finesse": {"hp": 11.0, "crit": 1.5, "speed": 1.6}, "spirit": {"hp": 10.0, "mana": 8.0, "spell": 2.2}, "vigor": {"hp": 18.5}},
	"hands": {"might": {"atk": 4.0, "hp": 2.0}, "finesse": {"atk": 3.2, "crit": 2.0}, "spirit": {"spell": 4.2, "mana": 7.0}, "vigor": {"hp": 12.0}},
	"feet": {"might": {"hp": 6.0, "speed": 1.1}, "finesse": {"speed": 2.2, "hp": 3.2}, "spirit": {"speed": 1.4, "mana": 6.0, "hp": 2.2}, "vigor": {"hp": 8.7}}}
static func gear_kind(id: String, slot: String, g: float) -> Dictionary:
	## The numbers of a piece with an ability at grade g; empty if it has none (or is a charm).
	var a := Abil.of(id)
	if a == "" or not GEAR_KIND.has(slot): return {}
	var out := {}; var q: Dictionary = GEAR_KIND[slot][String(SKILLS[a].stat)]
	for k in q: out[k] = maxf(1.0, roundf(float(q[k]) * g))
	return out
static func gear(id: String) -> Dictionary:
	## Everything about one piece of gear, worked out from its name: "body_3" is the third grade of body armour.
	var parts := bare(id).split("_"); var slot: String = parts[0]; var t := int(parts[1]); var w: float = GEAR_WEIGHT[slot]; var stats := {}
	if t >= 100:                                                      # 1.1.0: a zone's set: heavy (even) or light (odd), worth a little more than the crafted grade beside it
		var zi := (t - 100) / 2; var light := (t - 100) % 2 == 1; var eq: float = ZONE_GRADE[zi] * 1.1; var zone: String = ZONE_ORDER[zi]
		if not light:
			match slot:
				"head": stats = {"hp": 7.0 * eq, "def": 0.5 * eq}
				"body": stats = {"hp": 15.0 * eq, "def": 2.2 * eq}
				"hands": stats = {"atk": 3.0 * eq, "hp": 4.0 * eq}
				"feet": stats = {"hp": 7.0 * eq, "speed": 1.0 * eq}
		else:
			match slot:
				"head": stats = {"hp": 4.5 * eq, "crit": 1.6 * eq}                      # 1.4.0: a light piece is worth 80-125% of the heavy one (GearBudget); the body was half
				"body": stats = {"hp": 11.0 * eq, "crit": 1.6 * eq, "speed": 1.4 * eq}
				"hands": stats = {"atk": 4.0 * eq, "crit": 1.4 * eq}
				"feet": stats = {"speed": 2.2 * eq, "hp": 3.5 * eq}
		if Abil.of(id) != "": stats = gear_kind(id, slot, eq)
		var m := Mods.read(id); var eg: float = ZONE_GRADE[zi]                   # 1.12.0: its level, and its own modifiers
		for k in stats: stats[k] = maxf(1.0, roundf(float(stats[k]) * (1.0 + Mods.EACH_A * int(m.plus)) + (0.3 if int(m.plus) > 0 else 0.0)))
		var ms := Mods.stats(m, true, eg)
		for k in ms: stats[k] = float(stats.get(k, 0.0)) + float(ms[k])
		return {"id": id, "slot": slot, "tier": t, "name": Mods.title("%s %s" % [String(ZONE_SETS[zone][1 if light else 0]), String(ZONE_PIECE[1 if light else 0][slot])], m, true), "stats": stats, "cost": {}, "eq": eg, "plus": int(m.plus),
			"level": int(round(lerp_list(GEAR_LEVEL, ZONE_GRADE[zi]))), "zone": zone, "set": String(ZONE_SETS[zone][1 if light else 0]), "grade": clampi(int(floor(ZONE_GRADE[zi])), 1, 6), "light": light}
	match slot:
		"head": stats = {"hp": 6.0 * t, "crit": 1.0 * t}
		"body": stats = {"hp": 14.0 * t, "def": 2.0 * t}
		"hands": stats = {"atk": 4.0 * t, "crit": 1.0 * t}
		"feet": stats = {"speed": 1.5 * t, "hp": 5.0 * t}
		"charm": stats = CHARM_STATS[t]
	if slot != "charm" and Abil.of(id) != "": stats = gear_kind(id, slot, t)
	var cost: Dictionary = [{}, {"leather": 3, "cloth": 3}, {"ingot": 4, "leather": 3, "gold": 150}, {"steel": 5, "scaleleather": 3, "silk": 2, "gold": 500}, {"mithril": 6, "drakeleather": 4, "sunweave": 3, "gold": 1500},
		{"adamant": 7, "frostleather": 5, "starweave": 3, "gold": 4000}, {"adamant": 10, "starweave": 6, "starglass": 6, "gold": 9000}][t].duplicate()
	for k in cost: cost[k] = max(1, int(round(float(cost[k]) * w)))
	return {"id": id, "slot": slot, "tier": t, "name": GEAR_NAME[slot][t], "stats": stats, "cost": cost, "level": GEAR_LEVEL[t]}

const STAT_SHORT := {"hp": "+%d health", "def": "-%d%% damage", "atk": "+%d%% attack", "crit": "+%d%% crit", "speed": "+%d%% speed", "mana": "+%d mana", "regen": "+%d regen", "luck": "%d%% to avoid a hit", "essence": "+%d%% essence", "spell": "+%d%% abilities"}
static func stat_short(stats: Dictionary) -> String:
	## The same in few words, for a narrow place: the full line is on the tooltip.
	var out := []
	for k in stats: out.append(String(STAT_SHORT.get(k, STAT_TEXT[k])) % int(round(float(stats[k]))))
	return ", ".join(out) if out.size() <= 2 else ", ".join(out.slice(0, 2)) + ", more"
static func stat_line(stats: Dictionary) -> String:
	var out := []
	for k in stats: out.append(String(STAT_TEXT[k]) % int(round(float(stats[k]))))
	return ",  ".join(out)

const RARE := {"gilt_leaf": 0, "prism_glass": 1, "moonsilver": 2, "starglass": 3}      # 0.80.0: the region whose ore veins hold each rare material
const ESSENCE := ["", "Common", "Uncommon", "Rare", "Epic", "Mythic"]      # 0.62.0: an essence is named for the least it can become (they were Faint, Clear, Bright, Radiant, Prismatic)
const ESSENCE_ODDS := [88.0, 9.0, 2.4, 0.5, 0.1]                           # what an essence drops as, the same in every zone: its floor. Leaders roll one step better
const BOSS_ESSENCE := [3, 3, 3, 3, 3, 3, 4, 4, 4, 5]      # what a boss carries, by the danger of its island (1 to 10 and up): the first island's boss gives Clear, only the last few give Prismatic
const ESSENCE_COL := [Color.WHITE, Color("b8c8d0"), Color("8ae0a0"), Color("6ab8ff"), Color("c88aff"), Color("ffd24a")]
const ESSENCE_LUCK := [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]      # 0.62.0: an essence's rarity is a floor now, not a multiplier
const ESSENCE_CAP := 60
const ESSENCE_STOCK := 240                                           # sealed essence the shop's stock holds
## 0.75.0: the bag is a set of slots. A slot holds one kind of thing, up to STACK of it; more of the same kind takes another slot. Sealed essence
## has its own pouch and takes none. Deep Pockets adds slots.
const BAG_SLOTS := 20
const BAG_SLOTS_MORE := 10
const STACK := 50
const PURSE_LOSS := 0.3                                              # the share of the gold you carry that is dropped when you are knocked out
const BAG_CAP := 100                                                 # (until 0.75.0: how many of each material one player carried)
## 0.84.0: a line for each landmark, shown under its name when you first find it.
const LORE := {"The Old Mill": "The sails still turn when the wind is strong.", "The Elder Oak": "It is older than the city, and older than the road.",
	"The Hollow King": "Something is living in the light inside.", "The Mossgate": "The old road used to go through here.",
	"The Sand Leviathan": "Diggers have never found the end of its tail.", "The Wind Arch": "Travelers leave a stone here for luck.",
	"The Icebound Ship": "It froze in one night, with the crew aboard.", "The Frost Gate": "Nobody built it. It grew here.",
	"The Drowned King": "He watches over the swamp with his eyes shut.", "The Ember Altar": "The cult still keeps the fire burning.",
	"The Black Spires": "Black glass from the heart of the mountain.", "The Heartshard": "It hums when you stand close to it.",
	"The Cutters' Mine": "A few brave miners still work here.", "Gullrest Light": "It has been lit every night for two hundred years.",
	"The Wreck of the Marigold": "Nobody ever came back for her cargo.", "The Roofless Chapel": "The bell still rings during storms.",
	"The Grandfather Cap": "Someone lives inside the stalk.", "The Spore Shrine": "Whatever people worshiped here, the spores have taken over.",
	"The Stone Ring": "Nobody ever counts the same number of stones twice.", "The Burn": "Lightning strikes here in every storm.",
	"The Titan": "It fell here long before the ground turned red.", "The Ossuary Gate": "Grave robbers built it from the bones they found.",
	"The Goblin Lookout": "The hedge goblins keep their cages and jars here.", "Hedge Row": "There are snares on every path through the hedge.",
	"The Cider Orchard": "The goblins burned it to drive the creatures out.",
	"Thornkeep": "The satyrs' fort. They keep the jars inside.", "The Loggers' Camp": "They cut down the trees and take whatever was living in them.", "The Webwood": "The satyrs raise giant spiders here for their silk.", "The Burnt Hamlet": "Raiders burned the village and stayed.", "The Cinder Mill": "The mill burned down along with the harvest.", "The Crowfields": "The crows here watch for anything that moves.", "Smugglers' Reach": "The pirates load their cages here at night.", "The Drowned Fort": "Pirates hold the fort now, and the sea is slowly flooding it.", "Beacon Head": "A fake lighthouse, lit to wreck ships.", "The Sunk Chapel": "The witches brew potions from whatever they find in the swamp.", "Stiltwalk": "The witches took over the village, and the people fled.", "The Sinks": "They are pumping all the water out of the swamp.", "The Rotters' Farm": "Their mushrooms grow on whatever they catch.", "Hulk Hollow": "The mushroom folk chain up anything too big for a cage.", "The Spore Kilns": "The air here is thick and pink.", "The War Camp": "The Khan's own fort.", "The Howling Stones": "The raiders' drums are louder than the wind.", "The Sentinels": "The raiders watch the plains from here.", "The Buried City": "The diggers want what is buried under it.", "The Creature Market": "Everything caught in the desert is sold here.", "The Boneyard": "They boil the bones and use what is left.", "The Pickers' Dig": "Every grave here has been dug up.", "The Ossuary Fields": "Grave robbers sort what they dig up here.", "The Gravediggers' Camp": "They dig at night.", "The Cultists' Camp": "The cult's fort. The fire never goes out.", "The Drake's Roost": "The cult keeps its drakes chained up here.", "The Cult Forge": "This is where the chains are made and the jars are sealed.", "The Deep Cut": "They tore the ground open to get to the crystal.", "The Geode Fields": "Every geode here has been claimed and broken open.", "The Ghoul Warrens": "The goblins pay the ghouls in jars of essence.", "The Trolls' Camp": "The trolls hang furs on the walls.", "The Seals' Shore": "Nothing lives long on this shore.", "The Wraith Barrows": "The trolls dig up graves, and the wraiths wake up."}
const PLACE_XP := 6                                                  # 0.78.0: finding a named place, for each level of its zone
const CHEST_CAP := 200                                               # 0.74.0: how many of each thing one bedroom chest holds
const KEEP := ["potion"]                                             # what stays in your bag when you put everything away: you use it yourself

const BIOMES := ["meadow", "forest", "desert", "tundra", "swamp", "volcanic", "crystal", "coast", "autumn", "fungal", "steppe", "barrens"]
const BIOME := {
	"meadow": {"name": "the Topsoil", "town": "Hearthfield", "ground": "meadow", "col": Color("6cb04e"), "blurb": "Soft earth, old roots and goblin camps. The easiest layer.", "density": 0.085,
		"props2": {"flower_r": 8, "flower_y": 8, "flower_w": 8, "flower_b": 6, "grass": 6, "tree_blossom0": 2}, "props": {"crop_wheat": 2.5, "tree_oak0": 5, "tree_oak1": 5, "tree_blossom0": 1.5, "bush_green": 4, "bush_berry": 0.75, "flower_r": 4, "flower_y": 4, "flower_w": 3, "grass": 10, "rock_stone": 2.5, "ore_iron": 0.4}},
	"forest": {"name": "the Rootwood", "town": "Mosswick", "ground": "forest", "col": Color("3f7a46"), "blurb": "The roots of a very old forest, and brambles that grow back in the dark.", "density": 0.13,
		"props2": {"mushrooms": 2, "glowshrooms": 1, "fern": 8, "stump": 5, "rock_moss": 6, "tree_autumn0": 3}, "props": {"tree_darkoak0": 9, "tree_darkoak1": 9, "tree_pine0": 6, "tree_pine1": 6, "tree_autumn0": 1.5, "fern": 6, "mushrooms": 2, "rock_moss": 2.5, "stump": 2, "bush_dark": 4, "bush_berry": 0.38, "ore_iron": 0.3}},
	"desert": {"name": "the Buried City", "town": "Amberwell", "ground": "desert", "col": Color("dcae68"), "blurb": "Streets under the sand. Loose sand runs into your tunnels.", "density": 0.05,
		"props2": {"rock_sand": 10, "bones": 6, "skull": 4, "standing_stone": 1}, "props": {"cactus": 3, "tree_palm0": 1.5, "rock_sand": 5, "bones": 2, "drygrass": 7, "bush_dry": 4, "tree_dead0": 2, "ore_mithril": 0.6, "ore_coal": 0.15, "ore_salt": 0.25}},
	"tundra": {"name": "the Frozen Deep", "town": "Coldharbor", "ground": "tundra", "col": Color("e6eef6"), "blurb": "Old ice and bitter cold. Stay near your fires.", "density": 0.075,
		"props2": {"icespike": 8, "rock_snow": 8, "frostgrass": 4}, "props": {"tree_snowpine0": 8, "tree_snowpine1": 8, "rock_snow": 4, "icespike": 2.5, "frostgrass": 6, "bush_frost": 2, "ore_adamant": 0.35, "ore_coal": 0.15, "ore_salt": 0.25}},
	"swamp": {"name": "the Black Fen", "town": "Reedmoor", "ground": "swamp", "col": Color("55683c"), "blurb": "Deep mud and marsh gas. Keep torches away from the gas.", "density": 0.12,
		"props2": {"reeds": 8, "reeds_rush": 6, "mushrooms": 2, "tree_snag0": 6}, "props": {"tree_willow0": 3, "tree_willow1": 3, "reeds": 6, "reeds_rush": 4, "lily": 2, "rock_mud": 3, "bush_swamp": 5, "tree_snag0": 3, "mushrooms": 2, "bush_berry": 0.25, "ore_coal": 0.25}},      # 0.92.0: two willows, rushes among the reeds, the fen's own snags
	"volcanic": {"name": "the Fire Below", "town": "Cinderhold", "ground": "volcanic", "col": Color("4c4046"), "blurb": "Ash, obsidian and rivers of lava. Come prepared.", "density": 0.06,
		"props2": {"vent": 8, "rock_obsidian": 8, "bones": 3}, "props": {"crop_yam": 2.5, "tree_charred0": 5, "rock_obsidian": 5, "rock_ash": 5, "vent": 2, "bones": 2, "ore_adamant": 0.55, "ore_coal": 0.2}},
	"crystal": {"name": "the Crystal Halls", "town": "Prismgate", "ground": "crystal", "col": Color("8a78b4"), "blurb": "Crystal everywhere, some of it charged with lightning.", "density": 0.07,
		"props2": {"crystal_p": 8, "crystal_c": 8, "tree_crystaltree0": 5, "flower_glow": 6}, "props": {"crop_starfruit": 2.5, "tree_crystaltree0": 3, "crystal_p": 4, "crystal_c": 4, "rock_glim": 5, "flower_glow": 5, "glowshrooms": 1.5, "ore_adamant": 0.35, "ore_coal": 0.15}},
	"coast": {"name": "the Drowned Shore", "town": "Gullrest", "ground": "sand", "col": Color("e6cf96"), "blurb": "Wet sand, coral and rivers in the dark. Water breaks through the walls.", "density": 0.05,
		"props2": {"shell": 10, "driftwood": 6, "tree_palm0": 4, "tree_palm1": 4}, "props": {"crop_coconut": 2.5, "tree_palm0": 3, "tree_palm1": 3, "driftwood": 3, "shell": 5, "rock_beach": 3, "seagrass": 7, "bush_sea": 4, "bush_berry": 0.38, "ore_coal": 0.5, "ore_salt": 0.35}},      # 0.92.0: two palms
	"autumn": {"name": "the Amber Barrows", "town": "Russetford", "ground": "autumn", "col": Color("9c9440"), "blurb": "Old halls full of leaves and straw, with wasps in the walls.", "density": 0.12,
		"props2": {"pumpkin": 1, "grass_russet": 6, "tree_gold0": 6}, "props": {"tree_maple0": 7, "tree_maple1": 7, "tree_gold0": 5, "tree_autumn0": 5, "bush_ember": 4, "pumpkin": 1.5, "stump": 2, "grass_russet": 8, "rock_stone": 2.5, "bush_berry": 0.5, "ore_iron": 0.3}},      # 0.92.0: the vale's own red shrub and russet grass (world1 art), not the steppe's dry ones
	"fungal": {"name": "the Glowcap Deep", "town": "Capstead", "ground": "fungal", "col": Color("3c6464"), "blurb": "Great mushrooms light the caverns. The spores are hard to breathe.", "density": 0.11,
		"props2": {"glowshrooms": 1, "flower_glow": 8, "mushrooms": 0.5}, "props": {"tree_shroomtree0": 6, "tree_shroomtree1": 6, "glowshrooms": 2.5, "mushrooms": 1.5, "fern": 4, "rock_moss": 3, "flower_glow": 4, "bush_swamp": 3, "ore_coal": 0.25}},
	"steppe": {"name": "the Broken Steppe", "town": "Galeholt", "ground": "steppe", "col": Color("b4ac5c"), "blurb": "Cracked ground, deep chasms and falling rocks.", "density": 0.05,
		"props2": {"standing_stone": 6, "rock_stone": 6, "flower_y": 6}, "props": {"crop_barley": 3, "tree_acacia0": 3, "standing_stone": 1.5, "drygrass": 12, "grass": 6, "rock_stone": 3, "bush_dry": 3, "flower_y": 3, "ore_mithril": 0.6, "ore_coal": 0.2}},
	"barrens": {"name": "the Bone Fields", "town": "Marrowgate", "ground": "barrens", "col": Color("b4684a"), "blurb": "Bones of very old giants, and ghosts that stay out of the light.", "density": 0.055,
		"props2": {"skull": 8, "bones": 10, "rock_red": 6}, "props": {"crop_chili": 2.5, "rock_red": 6, "skull": 3, "bones": 4, "tree_dead0": 3, "cactus": 2, "bush_dry": 3, "ore_mithril": 0.7, "ore_coal": 0.2, "drygrass": 4}},
}
## Each zone's dungeon: the one way underground on its island, behind the camp that guards its mouth. A chain of chambers, each held by more of the
## zone's enemies than the last, then their leader's hall, a barred gate, and the zone's boss.
##   style: "cavern" (dug or worn: round chambers, winding tunnels) or "halls" (built: square rooms, straight passages)
##   floor, wall, alt: the ground it is made of, and a second floor that lies in patches.  pool: what stands in its hollows ("" for none), and how many
##   dark: the colour of the gloom.  strew: what lies about on the floor.  stand: what stands against the walls.  light: what its folk light it with
const DUNGEON := {
	"meadow": {"name": "The Goblin Burrow", "style": "cavern", "floor": "soil", "wall": "wall_earth", "alt": "barrens", "pool": "", "pools": 0, "dark": Color(0.66, 0.58, 0.50), "light": "torch",
		"strew": {"mushrooms": 4, "bones": 2, "fern": 2, "skull": 1}, "stand": ["barrel", "crate", "hay_bale", "rock_stone", "crate"]},
	"forest": {"name": "The Thornroot Warren", "style": "cavern", "floor": "forest", "wall": "wall_root", "alt": "soil", "pool": "water", "pools": 2, "dark": Color(0.48, 0.62, 0.54), "light": "torch",
		"strew": {"glowshrooms": 5, "fern": 4, "mushrooms": 3, "bones": 1}, "stand": ["fallen_log", "stump", "rock_moss", "skull_pole", "rock_moss"]},
	"desert": {"name": "The Sunken Tomb", "style": "halls", "floor": "tomb_floor", "wall": "wall_sandstone", "alt": "sand", "pool": "", "pools": 0, "dark": Color(0.74, 0.62, 0.46), "light": "torch",
		"strew": {"bones": 3, "skull": 2, "drygrass": 1}, "stand": ["urn", "urn", "crate", "rock_sand", "skull_pole"]},
	"tundra": {"name": "The Troll Ice Caves", "style": "cavern", "floor": "tundra", "wall": "wall_ice", "alt": "ice", "pool": "", "pools": 0, "dark": Color(0.56, 0.66, 0.84), "light": "torch",
		"strew": {"bones": 3, "skull": 1, "frostgrass": 2}, "stand": ["icespike", "icespike", "rock_snow", "bone_pile", "cairn"]},
	"swamp": {"name": "The Drowned Hollow", "style": "cavern", "floor": "swamp", "wall": "wall_mud", "alt": "soil", "pool": "water", "pools": 6, "dark": Color(0.50, 0.60, 0.48), "light": "lantern_post",
		"strew": {"reeds": 5, "mushrooms": 3, "bones": 2}, "stand": ["rock_mud", "barrel", "fallen_log", "rock_mud", "crate"]},
	"volcanic": {"name": "The Cinder Vents", "style": "cavern", "floor": "volcanic", "wall": "wall_basalt", "alt": "cave_floor", "pool": "lava", "pools": 5, "dark": Color(0.72, 0.50, 0.46), "light": "torch",
		"strew": {"vent": 3, "bones": 3, "skull": 2}, "stand": ["rock_obsidian", "rock_ash", "rock_obsidian", "urn", "skull_pole"]},
	"crystal": {"name": "The Shardglass Mine", "style": "cavern", "floor": "crystal", "wall": "wall_shard", "alt": "cave_floor", "pool": "", "pools": 0, "dark": Color(0.56, 0.52, 0.78), "light": "lamp",
		"strew": {"flower_glow": 4, "bones": 2, "skull": 1}, "stand": ["crystal_p", "crystal_c", "rock_glim", "minecart", "crate", "ore_adamant"]},
	"coast": {"name": "The Smugglers' Grotto", "style": "cavern", "floor": "sand", "wall": "wall_grotto", "alt": "wet_rock", "pool": "water", "pools": 6, "dark": Color(0.50, 0.64, 0.74), "light": "lantern_post",
		"strew": {"shell": 5, "seagrass": 3, "driftwood": 2, "bones": 1}, "stand": ["barrel", "crate", "rock_beach", "barrel", "crate"]},
	"autumn": {"name": "The Harvest Barrow", "style": "halls", "floor": "soil", "wall": "wall_earth", "alt": "autumn", "pool": "", "pools": 0, "dark": Color(0.74, 0.60, 0.44), "light": "torch",
		"strew": {"pumpkin": 1, "bones": 2, "skull": 1, "mushrooms": 2, "barrow_slab": 0.3}, "stand": ["hay_bale", "barrow_roots", "scarecrow_post", "crate", "hay_bale", "barrow_niche", "barrow_roots", "barrow_niche"]},      # 0.92.0: grave slabs, candlelit burial niches and roots through the walls (world1)
	"fungal": {"name": "The Mycelium Deeps", "style": "cavern", "floor": "fungal", "wall": "wall_fungus", "alt": "soil", "pool": "water", "pools": 3, "dark": Color(0.46, 0.60, 0.66), "light": "shroom_lamp",      # 0.92.0: lit by its own glowcaps (was unlit)
		"strew": {"glowshrooms": 6, "mushrooms": 4, "flower_glow": 3}, "stand": ["tree_shroomtree0", "rock_moss", "tree_shroomtree1", "rock_moss", "stump"]},
	"steppe": {"name": "The Khan's Barrow", "style": "halls", "floor": "ruin_floor", "wall": "ruin_wall", "alt": "soil", "pool": "", "pools": 0, "dark": Color(0.70, 0.64, 0.52), "light": "torch",
		"strew": {"bones": 3, "skull": 2, "drygrass": 2}, "stand": ["urn", "cairn", "skull_pole", "crate", "urn"]},
	"barrens": {"name": "The Ossuary", "style": "halls", "floor": "barrens", "wall": "wall_bone", "alt": "ruin_floor", "pool": "", "pools": 0, "dark": Color(0.62, 0.66, 0.58), "light": "torch",
		"strew": {"bones": 5, "skull": 4}, "stand": ["bone_pile", "grave0", "grave1", "sword_grave", "urn"]},
}
const UNDERGROUND := {
	"cave": {"name": "Caverns", "density": 0.10, "props": {"rock_cave": 6, "rock_ore": 5, "crystal_p": 1.5, "crystal_c": 1.5, "glowshrooms": 4, "bones": 1.5, "skull": 1}},      # 0.91.0: "rock_ore" here is the ore node of the region the cave lies under (ORE_NODE)
	"ruin": {"name": "Ruins", "density": 0.05, "props": {"crate": 5, "urn": 5, "torch": 3, "bones": 2, "skull": 2}},
}
# ---- 2.2.0: abilities and passives. An ability comes with the piece of armor it is on and is yours while you wear it (Abil): "slot" is where it is worn, and no other piece ever has it; "stat" is
## what that piece asks for; "v" is what it does on a piece of level 1 and on one of level 22, written into the description where it says %s. A passive is learned with the point each level brings
## and is always on: "v" is the figure each of its three ranks brings, "lvl" the hero level its first rank asks for. Its "stat" is only the color of its picture.
const SKILLS := {
	"rush": {"name": "Rush", "active": true, "slot": "feet", "stat": "might", "mana": 12, "cd": 5.0, "v": [1.5, 2.8], "desc": "Dash through enemies for %s%% weapon damage. You can't be hurt while dashing."},
	"slam": {"name": "Ground Slam", "active": true, "slot": "feet", "stat": "might", "mana": 16, "cd": 7.0, "v": [1.7, 3.0], "desc": "Slam nearby enemies for %s%% weapon damage, knocking them back and stunning them."},
	"cry": {"name": "War Cry", "active": true, "slot": "head", "stat": "might", "mana": 14, "cd": 16.0, "v": [20, 40], "desc": "Staggers nearby enemies. +%s%% damage for 8 seconds."},
	"hook": {"name": "Chain Hook", "active": true, "slot": "hands", "stat": "might", "mana": 12, "cd": 8.0, "v": [0.8, 1.4], "desc": "Hook an enemy for %s%% weapon damage, pull it in and stun it. Bosses can't be pulled."},
	"edge": {"name": "Keen Edge", "active": false, "stat": "might", "lvl": 1, "v": [6, 12, 18], "desc": "Your weapon does %s%% more damage."},
	"bash": {"name": "Bash", "active": true, "slot": "hands", "stat": "might", "mana": 10, "cd": 6.0, "v": [1.2, 2.1], "desc": "Slam into enemies in front of you for %s%% weapon damage. Stuns for 1.5 seconds."},
	"hold": {"name": "Hold the Line", "active": true, "slot": "body", "stat": "might", "mana": 18, "cd": 20.0, "v": [30, 55], "desc": "For 6 seconds you take %s%% less damage and can't be knocked back."},
	"whirl": {"name": "Whirlwind", "active": true, "slot": "feet", "stat": "might", "mana": 18, "cd": 9.0, "v": [1.0, 1.9], "desc": "Spin twice. Each turn hits every nearby enemy for %s%% weapon damage."},
	"frenzy": {"name": "Frenzy", "active": false, "stat": "might", "lvl": 9, "v": [10, 18, 26], "desc": "When you are below half health, you do %s%% more damage."},
	"poise": {"name": "Poise", "active": false, "stat": "vigor", "lvl": 3, "v": [5, 10, 15], "desc": "You take %s%% less damage."},
	"finish": {"name": "Finisher", "active": false, "stat": "might", "lvl": 6, "v": [15, 30, 45], "desc": "Heavy attacks do %s%% more damage."},
	"thirst": {"name": "Bloodthirst", "active": false, "stat": "might", "lvl": 5, "v": [3, 5, 7], "desc": "Each kill heals %s%% of your health."},
	"firebolt": {"name": "Firebolt", "active": true, "slot": "hands", "stat": "spirit", "mana": 10, "cd": 2.2, "v": [1.4, 2.3], "desc": "A bolt that explodes for %s%% weapon damage and sets enemies on fire."},
	"nova": {"name": "Frost Nova", "active": true, "slot": "body", "stat": "spirit", "mana": 16, "cd": 8.0, "v": [1.0, 1.9], "desc": "A burst of ice around you: %s%% weapon damage, and it slows. From level 16 it freezes."},
	"spark": {"name": "Chain Spark", "active": true, "slot": "head", "stat": "spirit", "mana": 14, "cd": 5.0, "v": [1.3, 2.2], "desc": "Lightning for %s%% weapon damage that jumps to nearby enemies."},
	"starfall": {"name": "Starfall", "active": true, "slot": "head", "stat": "spirit", "mana": 24, "cd": 12.0, "v": [1.2, 2.0], "desc": "Burning shards fall where you aim, each for %s%% weapon damage. More at higher levels."},
	"focus": {"name": "Deep Well", "active": false, "stat": "spirit", "lvl": 2, "v": [10, 20, 30], "desc": "Gives you %s more mana."},
	"flow": {"name": "Flow", "active": false, "stat": "spirit", "lvl": 5, "v": [20, 40, 60], "desc": "Mana regenerates %s%% faster."},
	"potency": {"name": "Potency", "active": false, "stat": "spirit", "lvl": 7, "v": [10, 20, 30], "desc": "Your abilities do %s%% more damage."},
	"spellblade": {"name": "Spellblade", "active": false, "stat": "spirit", "lvl": 9, "v": [30, 50, 70], "desc": "After an ability, your next hit does %s%% more damage."},
	"step": {"name": "Shadowstep", "active": true, "slot": "feet", "stat": "finesse", "mana": 10, "cd": 6.0, "v": [50, 140], "desc": "Appear behind an enemy. Your next hit is a critical that does %s%% more damage."},
	"knives": {"name": "Fan of Knives", "active": true, "slot": "hands", "stat": "finesse", "mana": 14, "cd": 6.0, "v": [0.45, 0.65], "desc": "Throw a fan of poisoned knives, each for %s%% weapon damage. More at higher levels."},
	"smoke": {"name": "Smoke Bomb", "active": true, "slot": "hands", "stat": "finesse", "mana": 16, "cd": 20.0, "v": [2.0, 3.5], "desc": "Blinds nearby enemies for %s seconds. They can't act, and every hit on them is a critical."},
	"mark": {"name": "Death Mark", "active": true, "slot": "head", "stat": "finesse", "mana": 12, "cd": 12.0, "v": [15, 35], "desc": "A marked enemy takes %s%% more damage for 8 seconds. If it dies, the mark moves on."},
	"venom": {"name": "Venom", "active": false, "stat": "finesse", "lvl": 2, "v": [8, 12, 16], "desc": "Your hits poison enemies for %s%% of weapon damage per second for 3 seconds."},
	"precision": {"name": "Precision", "active": false, "stat": "finesse", "lvl": 3, "v": [4, 8, 12], "desc": "Your critical chance is %s%% higher."},
	"ambush": {"name": "Ambush", "active": false, "stat": "finesse", "lvl": 5, "v": [20, 35, 50], "desc": "You do %s%% more damage to enemies at full health."},
	"quick": {"name": "Quick Hands", "active": false, "stat": "finesse", "lvl": 8, "v": [6, 12, 18], "desc": "You attack %s%% faster."},
	"wolf": {"name": "Spirit Wolf", "active": true, "slot": "charm", "stat": "finesse", "mana": 20, "cd": 20.0, "v": [0.5, 0.95], "desc": "A spirit wolf fights for you for 14 seconds. Each bite does %s%% weapon damage."},
	"vines": {"name": "Grasping Vines", "active": true, "slot": "charm", "stat": "spirit", "mana": 16, "cd": 10.0, "v": [0.4, 0.7], "desc": "Vines hold enemies in place for 3 seconds and do %s%% weapon damage per second."},
	"totem": {"name": "Storm Totem", "active": true, "slot": "charm", "stat": "spirit", "mana": 20, "cd": 18.0, "v": [0.45, 0.75], "desc": "For 12 seconds, a totem zaps the nearest enemy each second for %s%% weapon damage."},
	"stampede": {"name": "Stampede", "active": true, "slot": "charm", "stat": "might", "mana": 22, "cd": 14.0, "v": [1.4, 2.6], "desc": "Spirit beasts charge in a line, doing %s%% weapon damage and knocking enemies down."},
	"pack": {"name": "Pack Leader", "active": false, "stat": "spirit", "lvl": 2, "v": [15, 25, 35], "desc": "The ability on your charm does %s%% more damage."},
	"tap": {"name": "Essence Tap", "active": false, "stat": "spirit", "lvl": 3, "v": [4, 7, 10], "desc": "Each kill restores %s mana."},
	"swift": {"name": "Wind Runner", "active": false, "stat": "finesse", "lvl": 5, "v": [5, 10, 15], "desc": "You move %s%% faster."},
	"kin": {"name": "Kinship", "active": false, "stat": "spirit", "lvl": 8, "v": [8, 14, 20], "desc": "While your wolf or totem is out, you do %s%% more damage."},
	"mend": {"name": "Mend", "active": true, "slot": "body", "stat": "vigor", "mana": 30, "cd": 20.0, "v": [16, 28], "desc": "Heal %s%% of your health over 3 seconds."},
	"ward": {"name": "Ward", "active": true, "slot": "body", "stat": "spirit", "mana": 20, "cd": 18.0, "v": [20, 40], "desc": "A shield absorbs damage for 6 seconds, up to %s%% of your maximum health."},
	"blink": {"name": "Blink", "active": true, "slot": "feet", "stat": "spirit", "mana": 12, "cd": 6.0, "v": [90, 130], "desc": "Teleport up to %s tiles away. From level 16 it knocks back enemies where you land."},
	"thorns": {"name": "Thorn Guard", "active": true, "slot": "body", "stat": "finesse", "mana": 14, "cd": 14.0, "v": [1.0, 2.0], "desc": "For 5 seconds, enemies that hit you take %s%% weapon damage and are knocked back."},
	"vigor": {"name": "Vigor", "active": false, "stat": "vigor", "lvl": 1, "v": [12, 24, 36], "desc": "Gives you %s more health."},
	"fleet": {"name": "Fleet", "active": false, "stat": "finesse", "lvl": 3, "v": [10, 20, 30], "desc": "Your dash recharges %s%% faster."},
	"tonic": {"name": "Strong Stomach", "active": false, "stat": "vigor", "lvl": 6, "v": [12, 24, 36], "desc": "Potions heal %s%% more."},
	"laststand": {"name": "Last Stand", "active": false, "stat": "vigor", "lvl": 8, "v": [15, 25, 35], "desc": "When you are below a third of your health, you take %s%% less damage."}}
const PASSIVES := ["edge", "vigor", "focus", "venom", "pack", "poise", "precision", "tap", "fleet", "thirst", "flow", "ambush", "swift", "finish", "tonic", "potency", "quick", "laststand", "kin", "frenzy", "spellblade"]      # in the order they open

const PERKS := {
	"sword": [["riposte", "Riposte", "When you parry, you hit the attacker back for triple damage.", 2, 600], ["bulwark", "Bulwark", "Blocking costs half as much mana.", 4, 2400]],
	"greatsword": [["momentum", "Momentum", "The third swing hits 50% harder.", 2, 600], ["quake", "Quake", "A full whirlwind, or the move you have instead, stuns enemies.", 4, 2400]],
	"dagger": [["backstab", "Backstab", "You do 40% more damage to stunned enemies.", 2, 600], ["frenzy", "Frenzy", "Fury lasts eight seconds.", 4, 2400]],
	"crossbow": [["quiver", "Spare Bolt", "Every third bolt needs no reloading.", 2, 600], ["barbed", "Barbed Bolts", "Your bolts do 25% more damage.", 4, 2400]],
	"bow": [["steady", "Steady Aim", "Arrows do up to 30% more damage the farther they fly.", 2, 600], ["fleetfoot", "Moving Target", "Drawing your bow no longer slows you.", 4, 2400]],
	"axes": [["bothways", "Return Blade", "Axes do 40% more damage on the way back.", 2, 600], ["goodcatch", "Quick Hands", "Catching an axe speeds up your attacks for 2 seconds.", 4, 2400]],
	"cannon": [["quickload", "Quick Loader", "You reload 25% faster.", 2, 600], ["grapeshot", "Grapeshot", "Each shot fires two more pellets.", 4, 2400]],
	"staff": [["manaflow", "Mana Flow", "Each hit restores one more mana.", 2, 600], ["widecast", "Wide Blast", "Your third cast bursts over a wider area.", 4, 2400]],
	"wand": [["fifth", "Extra Page", "You can gather two more orbs.", 2, 600], ["resonance", "Resonance", "Every fifth spark does double damage.", 4, 2400]],
}
## The boss at the end of each island's route: which creature it is, and the name it goes by. Each fights by a pattern of its own (BOSS_MOVES).
const ISLE_BOSS := {"meadow": "boss_king_slime", "forest": "boss_hollow_stag", "desert": "boss_desert", "tundra": "boss_tundra", "swamp": "boss_swamp", "volcanic": "boss_volcanic",
	"crystal": "boss_crystal", "coast": "boss_coast", "autumn": "boss_autumn", "fungal": "boss_fungal", "steppe": "boss_steppe", "barrens": "boss_barrens"}
const ISLE_BOSS_NAME := {"meadow": "The Slime King", "forest": "The Hollow Stag", "desert": "The Buried Colossus", "tundra": "The Glacier Heart", "swamp": "Old Snapjaw", "volcanic": "The Cinder Tyrant",
	"crystal": "The Prism Sovereign", "coast": "The Tide Mother", "autumn": "The Harvest Warden", "fungal": "The Elder Morel", "steppe": "The Storm Sentinel", "barrens": "The Ossuary Walker"}
## What an ordinary enemy or creature does besides its main attack: [up close, from a distance, every fourth blow once it is of tier 2 or more].
const MOVESET := {"bite": ["bite", "leap", "sting"], "sting": ["sting", "charge", "burst"], "slam": ["slam", "charge", "burst"], "charge": ["bite", "charge", "slam"], "leap": ["bite", "leap", "slam"],
	"spit": ["burst", "spit", "volley"], "volley": ["burst", "volley", "spit"], "burst": ["burst", "spit", "leap"]}
## An enemy's ability, by the attack its kind is known for; the second is for seasoned ones (tier 3 and up). Everyday blows are DB-free: see Creature.plain().
const ABILITY := {"bite": ["leap", "slam"], "sting": ["burst", "charge"], "slam": ["slam", "charge"], "charge": ["charge", "slam"], "leap": ["leap", "burst"],
	"spit": ["volley", "burst"], "volley": ["volley", "leap"], "burst": ["burst", "volley"]}
## 0.57.0: every enemy has an ability of its own family's kind; a leader (tier 3) has two and uses the second every third time.
## Meadow goblins net you and rally each other; forest satyrs ambush and heal; desert jackals hex the ground and rally; the tundra's trolls shake
## the ground and breathe frost; swamp folk hex, heal and drag you in; the volcano's rain fire; crystal folk spin shards and cut crosses;
## the coast harpoons you and charges in threes; autumn's reap in wide sweeps and call crows; the fungal spread lingering spores and call
## their young; steppe riders charge in threes and rain arrows; the barrens raise the dead and burst.
const FOE_ABILITY := {
	"foe_poacher": ["sweep"], "foe_snarer": ["net"], "foe_poacher_captain": ["rally", "sweep"], "foe_mauler": ["rush"], "foe_hornet": ["burst"],
	"foe_goblin": ["ambush"], "foe_goblin_spear": ["ambush"], "foe_goblin_shaman": ["heal", "volley"], "foe_lurker": ["net"], "foe_stump": ["cloud"],
	"foe_raider": ["sweep"], "foe_hexer": ["hex"], "foe_warlord": ["rally", "rush"], "foe_dunestalker": ["volley"], "foe_scarab": ["ambush"],
	"foe_troll": ["quake"], "foe_rimestalker": ["breath"], "foe_troll_chief": ["cage", "quake"], "foe_yeti": ["leap", "quake"], "foe_chillwraith": ["nova"],
	"foe_lizard": ["charge"], "foe_bogwitch": ["hex"], "foe_mire_seer": ["heal", "pools"], "foe_gulper": ["harpoon"], "foe_leech": ["drain"],
	"foe_cultist": ["burst"], "foe_cinder": ["rain"], "foe_pyre_priest": ["rain", "volley"], "foe_magmahound": ["rush"], "foe_slaggolem": ["quake", "slam"],
	"foe_ghoul": ["drain"], "foe_cutter": ["spin"], "foe_baron": ["cross", "spin"], "foe_shardstalker": ["ambush"], "foe_prismeye": ["lines"],
	"foe_deckhand": ["sweep"], "foe_harpooner": ["harpoon"], "foe_reef_captain": ["rally", "charge"], "foe_snapper": ["slam"], "foe_brineeel": ["rush"],
	"foe_scarecrow": ["sweep"], "foe_crowcaller": ["summon"], "foe_harvest_king": ["cage", "sweep"], "foe_gourd": ["leap"], "foe_murdercrow": ["leap"],
	"foe_rotter": ["cloud"], "foe_sporepriest": ["heal"], "foe_mold_mother": ["summon", "cloud"], "foe_sporehulk": ["quake", "cloud"], "foe_moldcrawler": ["burst"],
	"foe_marauder": ["charge"], "foe_howler": ["rain"], "foe_khan": ["rush", "rally"], "foe_dusthyena": ["ambush"], "foe_vulture": ["leap"],
	"foe_bonepicker": ["sweep"], "foe_gravewarden": ["summon"], "foe_ossuary": ["cross", "sweep"], "foe_bonehound": ["rush"], "foe_gravewisp": ["nova"]}
const FOE_ADDS := {"foe_crowcaller": "foe_murdercrow", "foe_mold_mother": "foe_moldcrawler", "foe_gravewarden": "foe_gravewisp"}      # what each summoner calls
const ABILITY_NAME := {"sweep": "Sweep", "net": "Net", "rally": "Rally", "rush": "Rush", "burst": "Burst", "ambush": "Ambush", "heal": "Mend", "volley": "Volley", "cloud": "Spore Cloud", "hex": "Hex", "quake": "Quake", "breath": "Frost Breath",
	"cage": "Cage", "leap": "Leap", "nova": "Nova", "charge": "Charge", "pools": "Pools", "harpoon": "Harpoon", "drain": "Drain", "rain": "Rain", "slam": "Slam", "spin": "Shard Spin", "cross": "Cross", "lines": "Beams", "summon": "Call"}
const VILLAGERS := ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l"]      # the townsfolk sheets: actors/villager_<letter>
## Everyone else in town: the twelve above and forty-eight more (art_src/gen_humans.py "crowd"), for customers and the people in the street. Staff keep to the first twelve. Everyone has a portrait (1.18.0).
const TOWNSFOLK := ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m01", "m02", "m03", "m04", "m05", "m06", "m07", "m08", "m09", "m10", "m11", "m12", "m13", "m14", "m15", "m16", "m17", "m18", "m19", "m20", "m21", "m22", "m23", "m24",
	"m25", "m26", "m27", "m28", "m29", "m30", "m31", "m32", "m33", "m34", "m35", "m36", "m37", "m38", "m39", "m40", "m41", "m42", "m43", "m44", "m45", "m46", "m47", "m48"]
const COLLECTORS := ["trader", "collector_a", "collector_b", "collector_c", "collector_d", "collector_e", "collector_f", "collector_g"]      # 1.21.0: the shop's collectors and patrons (art92_people.py FINE): there was one of each
const FINE_FOLK := ["merchant", "patron_a", "patron_b", "patron_c", "patron_d", "patron_e", "patron_f", "patron_g"]
func names(fem: bool, staff := false) -> Array: return (FOLK_W if fem else FOLK_M) if staff else (CUSTOMER_W if fem else CUSTOMER_M)
const BOSS_HP := 1400.0          # an island boss's health on a level 1 island
const BOSS_ATK := 28.0           # and what an ordinary blow from it does there: a slam is half as much again
const KIND_WORDS := {"quad": "four-legged", "bird": "bird", "blob": "slime", "bug": "insect", "shroom": "mushroom", "biped": "two-legged", "floater": "floating", "serpent": "serpent", "golem": "golem", "seal": "seal", "frog": "frog", "crab": "crab"}      # a creature's kind, as the set of its zone counts it
const BOSS_STUN_HITS := 30      # blows in a row (no gap of four seconds) that stun a boss or an alpha, for each player it was built for
const BOSS_GUARD := 0.55         # the share of a blow that gets through while it is not winded
## 0.68.0: every zone boss has a move that is its alone (BOSS_SIG), opens with it, comes back to it, and uses it the moment it is roused or enraged.
const BOSS_MOVES := {"boss_king_slime": ["bounce", "pools", "summon", "bounce", "slam", "burst"], "boss_hollow_stag": ["stampede", "rush", "sweep", "stampede", "rush", "cross"], "boss_autumn": ["leafstorm", "cross", "summon", "leafstorm", "rain", "spin"], "boss_coast": ["tide", "nova", "summon", "tide", "burst", "pools"], "boss_swamp": ["gulp", "rush", "drain", "gulp", "leap", "pools"], "boss_fungal": ["bloom", "cloud", "nova", "bloom", "rain", "pools"], "boss_steppe": ["storm", "quake", "lines", "storm", "slam", "cross"], "boss_desert": ["burrow", "quake", "lines", "burrow", "charge", "rain"], "boss_barrens": ["bonecage", "leap", "summon", "bonecage", "spin", "cage"], "boss_volcanic": ["eruption", "rush", "breath", "eruption", "rush", "slam"], "boss_crystal": ["prism", "volley", "cross", "prism", "cage", "nova"], "boss_tundra": ["blizzard", "breath", "cage", "blizzard", "quake", "lines"], "boss_broodmother": ["leap", "summon", "volley", "leap", "lines"], "boss_iron_warden": ["slam", "lines", "charge", "slam", "rain"], "boss_wyrm": ["volley", "spin", "charge", "lines", "rain"], "boss_lich_owl": ["burst", "rain", "spin", "volley", "summon"], "boss_final": ["slam", "spin", "rain", "lines", "summon", "charge", "burst"]}
## 0.70.0: how each zone boss's fight is built, beyond its moves. split: roused, it breaks into smaller ones that must all die before it reforms. wards: things stand round its
## ground that heal it, shield it or raise its dead until they are broken. away: it leaves the field and the ground itself attacks, then it comes back under you.
## 0.72.0: what each boss does between its moves, as the creature it is: a slime hops, a stag charges, a scarecrow swings its scythe, a nautilus and a
## crystal queen shoot from where they are, a crocodile bites, a colossus pounds the ground, a bone walker stabs with its legs.
const BOSS_PLAIN := {"boss_king_slime": "leap", "boss_hollow_stag": "charge", "boss_autumn": "sweep", "boss_coast": "spit", "boss_swamp": "bite", "boss_fungal": "spit", "boss_steppe": "slam", "boss_desert": "slam", "boss_barrens": "sting", "boss_volcanic": "bite", "boss_crystal": "spit", "boss_tundra": "sweep"}
const BOSS_SPEED := {"boss_coast": 0.45, "boss_tundra": 0.7, "boss_desert": 0.75, "boss_volcanic": 1.2, "boss_hollow_stag": 1.15, "boss_crystal": 1.1}      # how fast each gets about, against the usual
const BOSS_AIR := {"boss_king_slime": "8ae06a", "boss_hollow_stag": "9af0d0", "boss_autumn": "ff9a3a", "boss_coast": "8ad0ff", "boss_swamp": "7aa05a", "boss_fungal": "d0a0ff", "boss_steppe": "f8e860", "boss_desert": "e8c880", "boss_barrens": "e8e0d0", "boss_volcanic": "ff6a2a", "boss_crystal": "f08ad8", "boss_tundra": "c8f0ff"}      # what drifts off each as it stands: slime, wisps, leaves, spray, spores, sparks, sand, bone dust, embers, glints, snow
const BOSS_KIT := {"boss_king_slime": {"mech": "split", "text": "Hops and lands hard. When it gets angry, it splits. Kill every slime before they merge."}, "boss_fungal": {"mech": "split", "text": "It cannot move. When angry, it splits into small mushrooms. Kill them before they rejoin.", "rooted": true}, "boss_hollow_stag": {"mech": "wards", "ward": "mend", "prop": "standing_stone", "text": "Charges again and again. Its spirit stones heal it, so break them between charges."}, "boss_barrens": {"mech": "wards", "ward": "raise", "prop": "skull_pole", "text": "Stabs and leaps. Its bone totems raise the dead, so break them."}, "boss_crystal": {"mech": "wards", "ward": "shield", "prop": "crystal_p", "text": "Attacks with light from a distance. Its crystals shield it, so break them first."}, "boss_tundra": {"mech": "wards", "ward": "shield", "prop": "icespike", "text": "Slow and tough. Ice spires shield it and its breath slows you. Break the spires."}, "boss_swamp": {"mech": "away", "text": "Sinks into the swamp and comes up underneath you. Keep moving."}, "boss_desert": {"mech": "away", "text": "Burrows, then bursts out of the ground under you, again and again."}, "boss_coast": {"mech": "wards", "ward": "raise", "prop": "shell", "text": "Barely moves, but its eggs keep hatching. Break them, then move in close."}, "boss_autumn": {"mech": "blink", "text": "Vanishes into leaves and appears behind you. Turn around and dodge the scythe."}, "boss_steppe": {"mech": "storm", "text": "Lightning chases you for the whole fight. Never stand still."}, "boss_volcanic": {"mech": "trail", "text": "Never stops charging, and leaves a trail of fire. Don't get trapped."}}
const WARD_SHIELD := 0.15        # what a shielded boss takes of each blow
const BOSS_SIG := {"boss_king_slime": ["bounce", "Royal Bounce", "Leaps at you three times, landing on each mark."], "boss_hollow_stag": ["stampede", "Ghost Stampede", "Ghost stags charge in lanes. One lane is clear."], "boss_autumn": ["leafstorm", "Leafstorm", "A spiral of leaves. Move along with it."], "boss_coast": ["tide", "Riptide", "Three waves, each with a gap. Run through the gaps."], "boss_swamp": ["gulp", "The Gulp", "Pulls you in, then bites. Break away at the last moment."], "boss_fungal": ["bloom", "Spore Bloom", "A ring of spores closes in three times, then stays for a while."], "boss_steppe": ["storm", "Chain Lightning", "Six lightning strikes chase you."], "boss_desert": ["burrow", "Sandburst", "It sinks into the sand and bursts out underneath you."], "boss_barrens": ["bonecage", "Bone Cage", "Three rings of bone close in. Each one has one way out."], "boss_volcanic": ["eruption", "Eruption", "Strips of fire erupt, first one set and then the other."], "boss_crystal": ["prism", "Prism Beams", "Three beams of light rotate around it. Move with them."], "boss_tundra": ["blizzard", "Whiteout", "Everything far away from it freezes. Run in close, then dodge its slam."]}
const SIG_KINDS := ["bounce", "stampede", "leafstorm", "tide", "gulp", "bloom", "storm", "burrow", "bonecage", "eruption", "prism", "blizzard"]
const BOSS_ADDS := {"boss_desert": "sand_skink", "boss_tundra": "snow_hare", "boss_swamp": "mire_slime", "boss_volcanic": "cinder_imp", "boss_crystal": "prism_moth", "boss_coast": "reef_jelly", "boss_autumn": "acorn_squirrel", "boss_fungal": "glow_capling", "boss_steppe": "prairie_pup", "boss_barrens": "bone_beetle", "boss_broodmother": "thorn_spider", "boss_king_slime": "gloom_slime", "boss_iron_warden": "rust_knight", "boss_wyrm": "cave_bat", "boss_lich_owl": "candle_wisp", "boss_hollow_stag": "moss_wolf", "boss_final": "gargoyle"}
const CRY := {"quad": "cry_growl", "humanoid": "cry_growl", "biped": "cry_growl", "bird": "cry_chirp", "serpent": "cry_hiss", "blob": "cry_bloop", "bug": "cry_chirp", "crab": "cry_hiss", "floater": "cry_squeak", "frog": "cry_bloop", "golem": "cry_rumble", "shroom": "cry_squeak", "seal": "cry_growl"}
## What a hand is naturally good at. "at" is the kind of post where it counts; "gain" is how much.
const KNACKS := {
	"people": {"name": "Friendly", "at": "counter", "gain": 0.06, "desc": "Gets 6% more for every card at the counter."},
	"maker": {"name": "Careful maker", "at": "prod", "gain": 0.30, "desc": "Works 30% faster at vats, mills, card cutters and benches."},
	"printer": {"name": "Printer's eye", "at": "press", "gain": 0.30, "desc": "Runs a card press 30% faster."},
	"bench": {"name": "Recipe expert", "at": "recipe", "gain": 0.30, "desc": "Works 30% faster at any station that uses recipes."},
	"steady": {"name": "Steady worker", "at": "any", "gain": 0.12, "desc": "Works 12% faster at any back-room station."}}
## Staff learn their trade by working: the days at a post that earn each rank, and what the ranks are called. What a promotion brings is in src/crew.gd (1.19.0).
const HAND_STEPS := [0.0, 2.0, 5.0, 10.0, 18.0]
const HAND_TITLES := ["Apprentice", "Junior", "Skilled", "Senior", "Master"]
# ---- the trade: what makes a card shop a business with somewhere to go
## Reputation ranks: [reputation needed, what the town calls you, what the rank brings]. Reputation comes from sales, special orders and goals.
## 1.16.0: each also opens stations and machines (src/ranks.gd), so they come about as fast as the zones do: --peek --only=econ260 prints what a shop day earns.
const REP_RANKS := [
	[0, "Unknown stall", "A sign, a display case and a cash register."],
	[60, "Back-street stall", "Special orders."],
	[180, "Corner shop", "Card players start coming in for cards for their decks. You can set your own prices."],
	[380, "Known shop", "Collectors start visiting and want rare cards. +1 special order."],
	[680, "Busy shop", "Customers wait 50% longer before they give up."],
	[1080, "Respected shop", "Travelers start visiting and want cards from one layer. +1 special order."],
	[1600, "Town favorite", "20% more customers."],
	[2250, "Collectors' favorite", "Patrons start visiting. They want Epic cards and better."],
	[3050, "Known far and wide", "Every card sells for 5% more."],
	[4000, "Famous shop", "+1 special order."],
	[5100, "Grand card shop", "25% more customers."],
	[6400, "Legendary shop", "Every card sells for 10% more. This is the top rank."]]
const REP_WAS := [0, 30, 100, 220, 400, 650, 980, 1400, 1950, 2650, 3500, 4600]      # 1.21.0: what each rank asked for before: an older save keeps its rank, and how far along it is to the next (G._reps330)
## Who comes through the door. rank: the reputation rank they first appear at; w: how common;
## wait: seconds of patience at the counter; rep: reputation for serving them; say: what they say if nothing in the cases suits.
const PATRONS := {
	"browser": {"name": "Browser", "rank": 1, "w": 50, "wait": 45.0, "rep": 1, "wants": "any card they like"},
	"kid": {"name": "Youngster", "rank": 1, "w": 22, "wait": 32.0, "rep": 1, "wants": "a cheap common card"},
	"player": {"name": "Card player", "rank": 3, "w": 22, "wait": 45.0, "rep": 2, "wants": "a good card for their deck"},
	"collector": {"name": "Collector", "rank": 4, "w": 16, "wait": 60.0, "rep": 3, "wants": "a Rare card or better, or any holo or graded card"},
	"tourist": {"name": "Traveler", "rank": 6, "w": 14, "wait": 40.0, "rep": 2, "wants": "a card from one layer"},
	"patron": {"name": "Patron", "rank": 8, "w": 7, "wait": 30.0, "rep": 6, "wants": "an Epic card or better"}}
## Professions: what you get better at by doing it yourself. [name, icon, how it is learned, the bench it belongs to].
const PROFS := {"paper": ["Papermaking", "paper", "Make sheets by hand at the Paper Vat.", "sheet"], "ink": ["Ink grinding", "ink_k", "Grind pigment by hand at the Ink Mill.", "stir"],
	"print": ["Printing", "blank_card", "Print sheets by hand at the Card Press.", "press"], "cut": ["Cutting", "deck", "Cut cards by hand at the Card Cutter.", "cut"],
	"charisma": ["Charisma", "heart", "Serve customers, chat and haggle at the counter.", ""]}
## The axe and pick, by grade: each better grade takes one more off a tree or a rock with every blow, and is likelier to shake one more piece out of it.
const TOOLS := [{"name": "Old tools", "cost": {}}, {"name": "Iron tools", "cost": {"gold": 60, "ingot": 8}}, {"name": "Steel tools", "cost": {"gold": 250, "steel": 10}}, {"name": "Mithril tools", "cost": {"gold": 1500, "mithril": 8}}, {"name": "Adamant tools", "cost": {"gold": 6000, "adamant": 8}}]
## The lantern you carry, by grade: how much farther it reaches than the first (1), and what the next one takes at your own Crafting Table. Each has something in it that glows in the rock.
# ---- 2.2.0: what a digging machine can be given ("lets have the machine have its own upgrades"). Bought at the machine, for that machine, and kept when it is picked up. v: what it does, from what
# it comes with to the last step: how many times as fast, pieces it holds, tiles to a coal, tiles wide. Gold in tenths, a third of a day to a day of what a shop takes where the metal is found.
const RIG_UPS := ["saw", "hopper", "boiler", "wide"]
const RIG := {
	"saw": {"name": "Saw", "v": [1.0, 1.4, 1.9, 2.5], "say": "Digs faster.", "cost": [{"steel": 6, "gold": 5000}, {"mithril": 6, "gold": 25000}, {"adamant": 6, "gold": 70000}]},
	"hopper": {"name": "Hopper", "v": [60, 120, 240], "say": "Holds more before it has to stop.", "cost": [{"ingot": 8, "wood": 10, "gold": 1500}, {"steel": 8, "gold": 12000}]},
	"boiler": {"name": "Boiler", "v": [8, 16], "say": "Each coal lasts twice as long.", "cost": [{"ingot": 6, "steel": 4, "gold": 3500}]},
	"wide": {"name": "Wide saw", "v": [1, 3], "say": "Digs a tunnel three tiles wide.", "cost": [{"adamant": 12, "gold": 120000}]}}
const LANTERNS := [{"name": "Old lantern", "reach": 1.0, "cost": {}}, {"name": "Gilded lantern", "reach": 1.2, "cost": {"ingot": 4, "gilt_leaf": 6}}, {"name": "Prism lantern", "reach": 1.4, "cost": {"steel": 4, "prism_glass": 8}},
	{"name": "Moon lantern", "reach": 1.65, "cost": {"mithril": 4, "moonsilver": 8}}, {"name": "Star lantern", "reach": 1.95, "cost": {"adamant": 4, "starglass": 10}}]
const DIG_SPEED := [100, 180, 300, 430, 490]      # how fast each grade of tools digs, in the ground as it comes, measured (percent of the first; test 2: a tunnel is one tile wide with all of them)
const TOOL_YIELD := 0.15           # the chance of one more piece, for each grade above iron
const SKILL_FX := ["rush", "slam", "cry", "firebolt", "nova", "spark", "starfall", "mend", "ward", "blinkout", "blinkin", "hook", "thorns", "stepin", "knives", "smoke", "mark", "wolf", "vines", "totem", "stampede", "wardbreak"]      # the effects one player may show another
## 1.10.0: running soles, cheapest first: each pair makes your run quicker than the one before. (They took the place of the mounts, and a mount already
## bought became the pair of the same standing: Game._soles.) Sold at Stride & Sole, on the square.
const RUN_PACE := 0.45                  # how much faster than a walk a plain run is
const SOLES := [
	{"name": "Cork Soles", "price": 800, "speed": 0.52, "icon": "wood", "say": "Light and springy. They'll last you a season."},
	{"name": "Hide Soles", "price": 2000, "speed": 0.60, "icon": "hide", "say": "They grip wet stone, and even wetter grass."},
	{"name": "Resin Soles", "price": 4500, "speed": 0.68, "icon": "resin", "say": "They bounce back a little with every step."},
	{"name": "Feather Soles", "price": 9000, "speed": 0.76, "icon": "feather", "say": "So light you'll check that you're still wearing them."},
	{"name": "Prism Soles", "price": 18000, "speed": 0.84, "icon": "prism_glass", "say": "Leave them by the door, but keep them out of the sun."},
	{"name": "Starglass Soles", "price": 40000, "speed": 0.95, "icon": "starglass", "say": "I had to throw out my first pair to get these right."}]
const PROF_ORDER := ["paper", "ink", "print", "cut", "charisma"]
const PROF_MAX := 10
const PROF_TIERS := [3, 6, 10]        # the levels at which you pick one of two perks (the third, at mastery, since 0.50.0)
const PROF_XP := [6, 10, 15]          # for a piece of hand work, by how well it was done: rough, good, great
const PROF_EACH := {"paper": "Green zones are 2% wider per level.", "ink": "Green zones are 2% wider per level.", "print": "The lever's green zone is 2% wider per level.",
	"cut": "Cutting is 2% more forgiving per level.", "charisma": "When you serve, opening offers are 1% higher per level."}
## Perks: id -> [profession, tier (0 or 1), name, what it does, how much]. One of the two in a tier is yours to pick when you reach its level.
const PROF_PERKS := {
	"pulp_saver": ["paper", 0, "Thrifty pulp", "Every sheet needs one less fiber.", 1.0], "fine_felt": ["paper", 0, "Fine felt", "Rough work at the paper bench makes as many sheets as good work.", 1.0],
	"double_dip": ["paper", 1, "Double dip", "When you work by hand, one batch in four gives an extra sheet.", 0.25], "steady_frame": ["paper", 1, "Steady frame", "The paper bench's green zones are 15% wider.", 0.15],
	"rich_grind": ["ink", 0, "Rich grind", "All pigment makes one more ink.", 1.0], "fine_sieve": ["ink", 0, "Fine sieve", "Rough grinding makes as much ink as good grinding.", 1.0],
	"thin_coat": ["ink", 1, "Strong color", "Printing a card takes 15% less ink.", 0.15], "steady_pestle": ["ink", 1, "Steady pestle", "The ink bench's green zones are 15% wider.", 0.15],
	"long_roller": ["print", 0, "Well-loaded roller", "The roller holds 50% more ink.", 0.5], "sharp_eye": ["print", 0, "Printer's eye", "Cards you print by hand are a quarter grade better.", 0.25],
	"light_touch": ["print", 1, "Light touch", "The press lever's green zone is 15% wider.", 0.15], "forgiving_plate": ["print", 1, "Easy inking", "A plate can take four coats of ink before it blots.", 1.0],
	"sharp_blade": ["cut", 0, "Sharp blade", "Cards you cut by hand are a quarter grade better.", 0.25], "steady_knife": ["cut", 0, "Steady knife", "Cutting is 15% more forgiving.", 0.15],
	"offcuts": ["cut", 1, "Offcuts", "When you cut by hand, one run in four gives back a sheet of paper.", 0.25], "clean_edge": ["cut", 1, "Clean edge", "Cards your staff cut are a quarter grade better.", 0.25],
	"warm_welcome": ["charisma", 0, "Warm welcome", "Customers are 5% more likely to buy.", 0.05], "read_room": ["charisma", 0, "Read the room", "You see roughly how far a customer would go.", 1.0],
	"patient_ear": ["charisma", 1, "Patience", "Customers will listen to one more counter-offer.", 1.0], "good_memory": ["charisma", 1, "Second try", "If a card you show doesn't suit a customer, you can show one more.", 1.0],
	# mastery (level 10): the two best of each trade
	"master_felt": ["paper", 2, "Master's felt", "Great work at the paper bench makes one more sheet per batch.", 1.0], "full_vat": ["paper", 2, "Full vat", "Every batch you make by hand gives one more sheet.", 1.0],
	"master_sieve": ["ink", 2, "Master's sieve", "Great grinding makes one more ink from each pigment.", 1.0], "rich_stone": ["ink", 2, "Fine millstone", "All pigment makes two more ink.", 2.0],
	"master_eye": ["print", 2, "Master's eye", "Cards you print by hand are half a grade better.", 0.5], "lean_ink": ["print", 2, "Lean ink", "Printing a card takes 20% less ink.", 0.2],
	"master_blade": ["cut", 2, "Master's blade", "Cards you cut by hand are half a grade better.", 0.5], "spare_sheet": ["cut", 2, "Spare sheet", "When you cut by hand, one run in two gives back a sheet of paper.", 0.5],
	"silver_tongue": ["charisma", 2, "Silver tongue", "Customers go closer to the full price when you haggle.", 0.15], "house_favorite": ["charisma", 2, "House favorite", "Customers are 8% more likely to buy.", 0.08]}
const BENCH_PROF := {"sheet": "paper", "stir": "ink", "press": "print", "cut": "cut"}
## Regulars: the people who come into the shop have names, and remember how they were treated.
## 1.21.0: everyday names, a woman's for a woman and a man's for a man (Looks.fem says which a picture is). They used to be Odalys, Tolliver and Ysolde, given to anyone.
const CUSTOMER_W := ["Emma", "Olivia", "Sophie", "Grace", "Lily", "Chloe", "Hannah", "Emily", "Sarah", "Anna", "Julia", "Laura", "Megan", "Rachel", "Rebecca", "Kate", "Lucy", "Molly", "Amy", "Alice",
	"Claire", "Nina", "Maria", "Elena", "Rosa", "Carmen", "Diana", "Helen", "Ruth", "Martha", "Nora", "Ella", "Mia", "Zoe", "Ava", "Ivy", "Holly", "Jenny", "Jessica", "Nicole",
	"Amanda", "Andrea", "Angela", "Audrey", "Beth", "Bonnie", "Brenda", "Carla", "Carol", "Cathy", "Cindy", "Daisy", "Dana", "Dawn", "Debbie", "Denise", "Donna", "Doris", "Edith", "Eileen",
	"Elaine", "Ellen", "Erin", "Eva", "Faith", "Fiona", "Frances", "Gail", "Gina", "Gloria", "Heather", "Heidi", "Hope", "Irene", "Iris", "Jane", "Janet", "Jean", "Jill", "Joan",
	"Joy", "Joyce", "Judy", "June", "Karen", "Kathy", "Kelly", "Kim", "Kristen", "Lauren", "Leah", "Linda", "Lisa", "Lori", "Lynn", "Mary", "Maya", "Melissa", "Michelle", "Monica",
	"Nancy", "Naomi", "Natalie", "Pam", "Patricia", "Paula", "Priya", "Rose", "Ruby", "Sally", "Samantha", "Sandra", "Sharon", "Stella", "Susan", "Tanya", "Tara", "Teresa", "Tina", "Vanessa",
	"Vicky", "Violet", "Wendy", "Yolanda"]
const CUSTOMER_M := ["Jack", "Ben", "Tom", "James", "Daniel", "Sam", "Luke", "Adam", "Ryan", "Matt", "Nick", "Alex", "Chris", "Kevin", "Brian", "Eric", "Mark", "Paul", "Peter", "John",
	"David", "Michael", "Steve", "Scott", "Andrew", "Anthony", "Aaron", "Albert", "Allen", "Arthur", "Barry", "Bill", "Bob", "Brad", "Brandon", "Bruce", "Calvin", "Carl", "Carlos", "Charlie",
	"Colin", "Craig", "Dale", "Dean", "Dennis", "Derek", "Diego", "Donald", "Doug", "Dylan", "Earl", "Eddie", "Edward", "Ethan", "Evan", "Frank", "Fred", "Gary", "George", "Gerald",
	"Glenn", "Gordon", "Grant", "Greg", "Harold", "Harry", "Henry", "Howard", "Ian", "Isaac", "Ivan", "Jacob", "Jake", "Jason", "Jeff", "Jeremy", "Jerry", "Jim", "Joe", "Joel",
	"Jose", "Josh", "Juan", "Justin", "Keith", "Ken", "Kyle", "Larry", "Lee", "Leo", "Leon", "Liam", "Logan", "Louis", "Marcus", "Mario", "Martin", "Mason", "Max", "Mike",
	"Nathan", "Neil", "Noah", "Oliver", "Omar", "Oscar", "Owen", "Patrick", "Phil", "Ralph", "Ray", "Richard", "Rick", "Robert", "Roger", "Ron", "Ross", "Russell", "Sean", "Simon",
	"Stuart", "Ted", "Terry", "Theo", "Tim", "Tony", "Travis", "Troy", "Tyler", "Victor", "Vincent", "Walter", "Warren", "Wayne", "Will", "Zach"]
const REGULAR_CAP := 220              # how many townsfolk are kept track of at once. New faces keep coming after that: the stranger you know least is forgotten to make room
const RETURN_CHANCE := 0.33           # how often the next customer is someone who has been in before, once there are plenty of them (G.visitor)
const RETURN_DAYS := [3, 2]           # 1.21.0: days before someone comes in again: a stranger, and someone who likes the shop (three hearts)
const STRANGER_WEIGHT := 0.15         # among those, how likely one you never spoke to is to be the one: the people who come back are mostly the ones you got to know
const LOYAL := {"sale": 6, "clerk": 2, "back": 4, "chat": 5, "show": 8, "fair": 2, "left": -8, "heart": 20}
## Not everyone who comes in buys. How likely each kind is to take what they picked up to the counter, before anything else is counted.
const BUY_CHANCE := {"browser": 0.55, "kid": 0.65, "player": 0.7, "collector": 0.75, "tourist": 0.7, "patron": 0.85}
const BUY_EXACT := 0.2             # added when the case holds exactly what they came in asking for
const BUY_GOODS := 0.8             # someone who came in for sleeves or a binder nearly always leaves with them
const PRICE_TIERS := [["Bargain", 0.85, 0.72, "Prices are 15% lower. More customers come, and each sale gives 50% more reputation."], ["Fair", 1.0, 1.0, "Normal prices."], ["Premium", 1.2, 1.0, "Prices are 20% higher. 1 in 4 customers walks away."]]
## Daily goals: [id, what counts, how many (low, high), words, gold a point]. Three are drawn each morning.
const DAILY := [["sold", "sold", 2, 6, "Sell %d cards", 10], ["gold", "gold", 80, 500, "Earn %s gold from sales", 0.2], ["served", "served", 2, 5, "Serve %d customers yourself", 10], ["made", "made", 4, 14, "Print and cut %d cards", 4], ["opened", "opened", 1, 2, "Learn %d new cards", 25, "Learn a new card"],
	["kills", "kills", 8, 24, "Beat %d enemies under the shop", 3], ["rare", "rare", 1, 2, "Sell %d Rare or better cards", 35, "Sell a Rare or better card"], ["happy", "exact", 1, 3, "Sell %d customers the exact card they wanted", 22, "Sell a customer the exact card they wanted"], ["order", "order", 1, 1, "Fill %d special orders", 45, "Fill a special order"], ["goods", "goods", 2, 6, "Sell %d sleeves, binders, mats or packs", 7],
	["dug", "dug", 100, 360, "Dig out %d tiles", 0.3], ["ess", "ess", 4, 12, "Dig up %d pieces of essence", 7], ["caves", "caves", 1, 3, "Find %d new caverns", 24, "Find a new cavern"], ["harvest", "harvest", 2, 8, "Pick %d garden beds", 8], ["restore", "restore", 1, 3, "Restore %d old cards", 16, "Restore an old card"]]
## Milestones: [id, name, what is counted, the steps, reputation a step]. Each step is claimed for reputation and gold.
const MILESTONES := [
	["dug", "Miner", "tiles dug out", [500, 2500, 10000, 30000], 25], ["caverns", "Explorer", "caverns found", [10, 40, 120, 300], 25], ["sites", "Raider", "towns, forts and camps cleared", [2, 9, 30, 80], 30], ["harvests", "Gardener", "garden beds picked", [10, 60, 250, 800], 20], ["machines", "Engineer", "machines built", [1, 5, 15], 30],
	["sold", "Shopkeeper", "cards sold", [10, 50, 200, 600, 1500], 20], ["earned", "Gold earned", "gold earned", [1000, 10000, 50000, 250000, 1000000], 25], ["opened", "Card scholar", "cards learned", [10, 40, 120, 300], 20],
	["orders", "Special deliveries", "special orders filled", [3, 10, 30, 80], 30], ["goods", "Outfitter", "sleeves, binders, mats and packs sold", [15, 80, 300, 1000], 20], ["restored", "Restorer", "worn cards restored", [5, 25, 100, 300], 25],
	["mail", "By mail", "mail orders sent", [3, 12, 40, 100], 30], ["auctions", "Auctioneer", "lots sold at auction", [3, 15, 50, 150], 30], ["forms", "Card discoverer", "different cards in your Codex", [20, 60, 150, 300, 575], 25], ["sets", "Completist", "layer sets completed", [1, 3, 6, 12], 40],
	["isles", "Deep digger", "layers reached", [2, 4, 8, 12], 25], ["staff", "Employer", "staff hired", [1, 2, 3], 20], ["masters", "Good boss", "staff promoted to Skilled or better", [1, 2, 3], 30], ["rival", "Beating the competition", "weeks you outsold Vellum & Vane", [1, 3, 6, 12], 40], ["mysets", "Publisher", "sets of your own released", [1, 3, 6], 50], ["ladder", "Card sharp", "tavern regulars beaten", [1, 3, 6], 35],
	["size", "Builder", "shop size", [2, 3, 4, 5, 6], 40], ["finish", "Finisher", "holo cards made or cards graded", [5, 25, 100], 25], ["relics", "Relic hunter", "relics recovered", [1, 3, 6, 12], 50]]
const ORDER_NAMES := ["Mrs. Carter", "Tommy Reed", "Captain Hayes", "Miss Ashby", "Mr. Brooks", "Mr. Aldridge", "The mayor", "Mrs. Finch", "Miss Palmer", "Mr. Foster"]
const ORDER_WAS := ["Mrs. Quill", "Young Tobias", "The Harbormaster", "Dame Ashby", "A blimp captain", "Brother Aldous", "The Alderman", "Widow Finch", "A traveling tutor", "The Lamplighter"]      # what they were called before 1.21.0

## The shops of Inkhaven: who keeps each one, what it is for, and which house on the square it is.
## "at" is the house's top-left tile, counted from the middle of the city.
const SHOPS := {
	"market": {"name": "Hesper's Stall", "what": "Seeds, materials", "keeper": "Hesper Vane", "hello": "Seeds, paper, hides, potions. And I buy whatever you dig up.", "house": "npc_stall2_market", "at": [-13, 6], "actor": "actors/keeper_market", "hue": -1.0},
	"bakery": {"name": "Crumb & Kettle", "what": "Bakery", "keeper": "Nell Harrow", "hello": "Staff work slower when they're hungry. I have fresh meals every day.", "house": "city2_bakery", "at": [-25, 5], "actor": "actors/keeper_bakery", "hue": -1.0},
	"apoth": {"name": "The Green Bottle", "what": "Apothecary", "keeper": "Mirin Vale", "hello": "Red potions heal you. I can only make a few a day.", "house": "city2_apoth", "at": [18, 5], "actor": "actors/keeper_apoth", "hue": -1.0},
	"smith": {"name": "Hammer & Tongs", "what": "Smith", "keeper": "Bram Ironhand", "hello": "I get five new pieces every morning. I also upgrade weapons.", "house": "city2_smith", "at": [18, -5], "actor": "actors/keeper_smith", "hue": -1.0},
	"outfit": {"name": "Needle & Rivet", "what": "Outfitter", "keeper": "Odette Marl", "hello": "I get new pieces every morning.", "house": "city2_outfit", "at": [24, 5], "actor": "actors/keeper_outfit", "hue": -1.0},
	"exchange": {"name": "Collectors' Exchange", "what": "Card dealer", "keeper": "Lumen Arkwright", "hello": "I have different cards every day. Take a look.", "house": "city2_exchange", "at": [8, -10], "actor": "actors/keeper_exchange", "hue": -1.0},
	"tavern": {"name": "The Gilded Hand", "what": "Tavern", "keeper": "Old Thrum", "hello": "Everybody in here plays cards. Sit down if you brought a deck.", "house": "city2_tavern", "at": [-27, -5], "actor": "actors/keeper_tavern", "hue": -1.0},
	"guild": {"name": "Heroes' Guild", "what": "Guild hall", "keeper": "Captain Dory", "hello": "The jobs are on the board. We pay you when they're done.", "house": "city2_guild", "at": [-17, -10], "actor": "actors/keeper_guild", "hue": -1.0},
	"rival": {"name": "Vellum & Vane", "what": "Rival card shop", "keeper": "Corvin Vane", "hello": "Hello. How is business? Mine is very good, thank you.", "house": "city2_rival", "at": [-11, 17], "actor": "actors/keeper_rival", "hue": -1.0},
	"stable": {"name": "Stride & Sole", "what": "Running soles", "keeper": "Tobin Reed", "hello": "Good soles make you faster. Do you want to try a pair?", "house": "npc_stall2_travel", "at": [-8, -32], "actor": "actors/keeper_stable", "hue": -1.0}
	,"arena": {"name": "Champions' Hall", "what": "Tournaments", "keeper": "Steward Halvard", "hello": "The Regional Championship is every tenth day. Doors open at 5 pm.", "house": "city2_arena", "at": [35, -4], "actor": "actors/keeper_arena", "hue": -1.0}}
const SHOP_ORDER := ["market", "bakery", "apoth", "smith", "outfit", "exchange", "tavern", "guild", "rival", "stable", "arena"]
## 1.2.0: the tournaments at the Champions' Hall (1.6.0: now only the last; the rest are held at card shops). Every third day, from 5 pm, eight players and one bracket: a quarter-final, a semi-final
## and the final, with a match for third place between the two who lose their semi-finals. "prize" is gold for 1st, 2nd and 3rd; the
## champion also takes a card of rarity "v". "skill" is how well the field plays and "luck" how rare its cards are in the first round (each
## round after is harder: TOUR_STEP), "made" how well its decks are put together (Ring.deck_by), "deep" how many turns ahead everybody in it plans; "lo".."hi" the zone levels its decks are drawn from.
const TOUR_EVERY := 10     # 1.6.0: the Regional Championship at the Champions' Hall, every tenth day (it was every third, for all four)
const TOUR_HOUR := 17.0
const TOUR_STEP := [0.05, 0.4]      # added to skill and to luck for every round you go up the bracket
const TOURNEYS := [
	{"name": "Local Open", "fee": 60, "prize": [420, 150, 75], "v": 2, "skill": 0.10, "luck": 0.2, "made": 0, "lo": 1, "hi": 3, "host": [1, 1]},
	{"name": "Town Cup", "fee": 200, "prize": [1500, 520, 260], "v": 3, "skill": 0.46, "luck": 1.45, "made": 1, "lo": 3, "hi": 6, "host": [2, 4]},
	{"name": "Masters Cup", "fee": 600, "prize": [4800, 1700, 800], "v": 3, "skill": 0.61, "luck": 1.8, "made": 2, "lo": 5, "hi": 8, "host": [3, 7]},
	{"name": "Regional Championship", "fee": 1500, "prize": [20000, 7000, 3500], "v": 4, "skill": 1.0, "deep": 2, "luck": 2.9, "made": 4, "lo": 7, "hi": 10}]
## 1.6.0: the first three are played at your own shop, when you host them ("host": how many sets of Play Tables, and the reputation rank,
## it takes); their "prize" is no longer paid: winners share the buy-ins (HOST_CUT). The last is the Regional Championship at the
## Champions' Hall, every TOUR_EVERY days: the hardest field, gold prizes, and for the champion a card there is no other of.
const HOST_SEATS := 4          # players at one set of Play Tables: two tables, two players to a match, face to face
const HOST_GAP := 3            # days from one tournament you host to the next you can
const HOST_NOTICE := 4.0       # hours before 5 pm a tournament must be announced to be played that night; later, it is the next night
const HOST_CUT := [0.35, 0.15, 0.10]      # of the buy-ins taken, what 1st, 2nd and 3rd win; the shop keeps the rest
const HOST_MATCH := [0.45, 0.85]          # hours a match between two players lasts
const HOST_LATE := 1.5                    # hours the bracket waits for you to play your match before it goes to your opponent
const HOST_WAIT := 1.25                   # hours a player waits for someone to take their buy-in before going home
const TOUR_ROUNDS := ["Quarter-final", "Semi-final", "Final"]
const TOUR_TARGET := [75, 55, 45, 35]      # 1.4.0: how often an ordinary player with a sensible deck (tests/balance.gd) should win a match in each tournament (2.1.3: measured 74, 59, 47 and 36 with his cards; the last field already has the best decks there are, and was to be 30)
const TOUR_MASTERS := ["Lady Ashgrove", "Corvane of the Dunes", "Maelis, the Champion"]      # the three masters of the Ring (RING_MASTERS) enter the top two tournaments, and are the ones to beat
const TOUR_W := ["Anna Marsh", "Julie Barnes", "Sarah Lowe", "Kate Dane", "Rosie Pike", "Helen Gale", "Wendy Frost", "Tina Moss", "Ellen Webb", "Maggie Cole", "Laura Flint", "Nora Hill", "Beth Rowe", "Diane Cross"]
const TOUR_M := ["Paul Hale", "Dan Reeve", "Jack Tanner", "Sam Hollis", "Marcus Bell", "Joe Marlow", "Ellis Park", "Ben Starling", "Peter Wray", "Tom Barker", "Rick Ashton", "Will Thorne", "Greg Shaw", "Henry Stone"]
const TOUR_LOOKS := {"Lady Ashgrove": "master_ashgrove", "Corvane of the Dunes": "master_corvane", "Maelis, the Champion": "master_maelis"}      # 1.21.0: the masters of the Ring look like nobody else
## The regulars at the Gilded Hand, weakest first: beat all six for Card sharp. [name, the island their deck comes from, skill, prize in gold, what they say]. 0.88.0: they sit at the tables on some days (TAVERN_PLAYERS); the prize column is no longer paid: the pot is.
const REGULARS := [
	["Jory the Pot-boy", "meadow", 0.2, 60, "I only learned this game last week. Go easy on me."],
	["Petra Quickfingers", "forest", 0.35, 140, "Loser buys the drinks. Do we have a deal?"],
	["Garrick of the Docks", "coast", 0.5, 300, "I just finished work. I have time for a game."],
	["Sister Isolde", "tundra", 0.65, 600, "You need patience to win at this game. Have a seat."],
	["Corwin Blackglass", "crystal", 0.8, 1200, "Nobody has beaten me in three years."],
	["The Gilded Hand", "volcanic", 1.0, 2500, "They named this tavern after me. Let's see what you can do."]]
## 0.88.0: who plays at the Gilded Hand's tables: [name, the zone their deck comes from, skill, tier]. Five of them sit down each day (see
## G.tavern_tables). The tier is written over their heads, and it is how they really play: Easy players carry a deck from the first zones
## and make mistakes, Fair ones the middle zones, Tough ones the north and seldom slip, and Masters build their decks (RING_MASTERS).
const TAVERN_PLAYERS := [
	["Jory the Pot-boy", "meadow", 0.2, 0], ["Petra Quickfingers", "forest", 0.3, 0], ["Wyn Applecart", "autumn", 0.2, 0], ["Tamsin Reed", "meadow", 0.25, 0],
	["Garrick of the Docks", "coast", 0.45, 1], ["Brenna Mossfoot", "swamp", 0.4, 1], ["Fenn Undercap", "fungal", 0.4, 1], ["Hale the Drover", "steppe", 0.4, 1],
	["Sister Isolde", "tundra", 0.85, 2], ["Dunstan Sandmere", "desert", 0.9, 2], ["Rurik Ashfist", "volcanic", 0.9, 2], ["Maeve of the Barrens", "barrens", 0.9, 2],
	["Corwin Blackglass", "crystal", 1.0, 3], ["The Gilded Hand", "volcanic", 1.0, 3]]
## 1.25.0: each of them has a face and a figure of their own (art92_people.py FINE, art360_named.py), and something to say as you sit down: [sheet, before the first game, once you have beaten them].
const TAVERN_FACES := {
	"Jory the Pot-boy": ["player_jory", "I only learned this game last week. Go easy on me.", "Do you want to play again? I have some time left."],
	"Petra Quickfingers": ["player_petra", "Loser buys the drinks. Do we have a deal?", "You beat me last time. I want to win my money back."],
	"Wyn Applecart": ["player_wyn", "I'm in town for the day. Do you want to play?", "Hello again! I want to see if I can beat you this time."],
	"Tamsin Reed": ["player_tamsin", "My brother taught me how to play. I'm better than him now.", "I've been practicing since our last game."],
	"Garrick of the Docks": ["player_garrick", "I just finished work. I have time for a game.", "Nobody at the docks believes that you beat me."],
	"Brenna Mossfoot": ["player_brenna", "Don't mind the frog. He just likes to watch.", "Good to see you. Are you ready for another game?"],
	"Fenn Undercap": ["player_fenn", "Hello. Want to play? I was hoping somebody would come.", "Hello again! I was hoping you'd come back."],
	"Hale the Drover": ["player_hale", "I've been on the road for six days. I could use a game.", "I thought about our last game the whole way here."],
	"Sister Isolde": ["player_isolde", "You need patience to win at this game. Have a seat.", "You played well last time. Let's see if you can do it again."],
	"Dunstan Sandmere": ["player_dunstan", "Where I come from, people play until sunrise. Have a seat.", "I've changed my deck since our last game."],
	"Rurik Ashfist": ["player_rurik", "Sit down and shuffle. I don't talk much when I play.", "You're a good player. Sit down."],
	"Maeve of the Barrens": ["player_maeve", "I don't lose very often. Are you sure you want to play?", "I know how you play now. It won't be as easy this time."],
	"Corwin Blackglass": ["player_corwin", "Nobody has beaten me in three years.", "You're the first one to beat me in three years. Again?"],
	"The Gilded Hand": ["player_gilded", "They named this tavern after me. Let's see what you can do.", "Not many people have beaten me. Let's play again."]}
## 1.29.0: how well the Easy players really play (Ring.ai_turn's skill; below 0 they misjudge more than at random and often stop after one card), and the one in your very first game.
## The player lost to them again and again. Since every card is worth what it costs (1.27.0) a poor deck is hardly poorer than a good one, so only how they play can make them easy;
## they keep their full health, as the player asked. Simulated: a careless beginner wins about 82% of these games, an ordinary player 90% (it was 56% and 66%); the first game 89% and 95%.
const EASY_PLAY := -0.25
const FIRST_PLAY := -0.4
## 0.88.0: each tier: its name, what each player puts up to play (in tenths: the winner takes both), the color it is written in, and the
## deck they carry: how rare its cards are, and how well it is put together (Ring.deck_by). The masters' are in RING_MASTERS.
const TAVERN_TIERS := [["Easy", 50, Color("8ee08a"), 0.8, 0], ["Fair", 200, Color("ffe08a"), 2.4, 1], ["Tough", 300, Color("ffa860"), 3.2, 3], ["Master", 800, Color("ff7a8a"), 3.2, 3]]      # a buy-in is about what a usual player wins back in packs (Foil): half his games against a Fair player, two in five against the others
## The masters of the Ring. Everyone else plays one move at a time, with a deck as well made as the table or the tournament they sit at (Ring.deck_by). These build
## the best decks there are (style: see Ring.STYLE; from: the zones they pick from; looked: how many creatures they choose their twelve from)
## and plan a whole turn at once (deep 1), the best of them a round ahead as well (deep 2).
const RING_MASTERS := {
	"Corwin Blackglass": {"short": "Corwin", "style": "control", "from": ["crystal", "tundra"], "deep": 1, "looked": 50},
	"The Gilded Hand": {"short": "The Gilded Hand", "style": "rush", "from": ["volcanic", "desert"], "deep": 2, "looked": 60},
	"Lady Ashgrove": {"short": "Lady Ashgrove", "style": "wall", "from": ["forest", "swamp", "fungal"], "deep": 1, "looked": 50},
	"Corvane of the Dunes": {"short": "Corvane", "style": "rush", "from": ["desert", "barrens", "steppe"], "deep": 2, "looked": 50},
	"Maelis, the Champion": {"short": "Maelis", "style": "balanced", "from": ["volcanic", "crystal", "tundra", "barrens"], "deep": 2, "looked": 75}}
## What the apothecary and the bakery sell, a few of each a day: [item, price, how many a day].
const COUNTER_GOODS := {"apoth": [["potion", 28, 8]], "bakery": [["food", 30, 6]]}

const FOLK_W := ["Abby", "Bridget", "Cassie", "Christine", "Connie", "Debra", "Dorothy", "Evelyn", "Georgia", "Jackie", "Jasmine", "Josie", "Kayla", "Kendra", "Lena", "Lindsay", "Maggie", "Marie", "Paige", "Penny", "Rita", "Sadie", "Sylvia", "Tess", "Tracy", "Vera", "Yvonne"]      # your staff, and the people in the street
const FOLK_M := ["Andy", "Brett", "Cody", "Curtis", "Darren", "Dominic", "Felix", "Gabe", "Gavin", "Hank", "Hugo", "Hunter", "Jared", "Jesse", "Kurt", "Lance", "Lewis", "Marvin", "Miles", "Mitch", "Norman", "Pete", "Randy", "Reggie", "Rob", "Seth", "Shane", "Spencer", "Stan", "Todd", "Trevor", "Vince", "Wade", "Wes"]
const FOLK_LINES := ["Everything is fine here. How are you?", "People really like the cards.", "I'm on my feet all day, but I like this job.", "I'm learning a lot here.", "I hear you digging under the floor sometimes.", "Let me know if you need anything.",
	"Be careful when you go down there.", "I like working here.", "Take some potions with you when you go down.", "I told my family about the shop. They want to come and see it."]
const TRADERS := {"meadow": ["Hesper Vane", "New faces and new cards. Have a seat."], "forest": ["Old Thrum", "Watch your step. What did you bring me?"], "desert": ["Sahir of the Well", "Let's get out of the sun first. Then we'll talk business."],
	"tundra": ["Inga Coldhand", "Close the door, it's freezing. Now, let's see those cards."], "swamp": ["Mother Reed", "Wipe your feet. Not that it helps much around here."], "volcanic": ["Cinder Jack", "Hot enough for you? Let's trade."],
	"crystal": ["Lumen Arkwright", "Everything here is sharp, including the prices."], "coast": ["Captain Dory", "Good to see you. Let's trade."], "autumn": ["Rowan Pike", "It's always harvest season in Russetford."],
	"fungal": ["Pip Undercap", "Don't lick anything. Want to see some cards?"], "steppe": ["Tarn Windreader", "There's a storm coming tonight, so let's be quick."], "barrens": ["Bonesetter Lyle", "Everything here is for sale."]}
const MENTOR := {
	"What should I do next?": "",
	"Where do cards come from?": "Pick a card you know at the Card Press, print it, and cut it at the Card Cutter. Each one takes 1 paper and some ink. You can print a card you know as often as you like. Staff on Card Production can do it for you.",
	"How do I learn new cards?": "Essence glows in the ground under your shop. Dig it up and take it to the Essence Altar in your back room. 4 essence of one rarity teach you a new card of that rarity: 4 Common for a Common card, 4 Rare for a Rare one. It's always a card you don't know yet, from a layer you have been to.",
	"Where do I find better essence?": "The ground has Common and Uncommon essence in it. Rare essence and better is in crystals, in the big chests of camps, towns and forts, and with leaders and bosses. The farther down you go, the more of it there is, and every new layer adds its creatures to the cards you can learn.",
	"What about the creatures themselves?": "Some of them have essence on them, but digging finds more. Beat a whole camp, or the leader of a town or a fort, and the big chest there unlocks.",
	"How is the shop laid out?": "The front room has the counter, the display cases and anything customers use. The back room (through the Staff door) has your stations and stock. The build menu shows where each fixture goes.",
	"How do I unlock stations?": "Raise your shop's rank. Selling cards, filling special orders and finishing the day's goals all earn reputation, and every rank unlocks new stations and better machines for good. The Grow page of the shop menu (H) lists them. Bosses teach you weapons, armor and tools.",
	"How do I get staff to make things?": "Assign someone to a station on the Staff page of the shop menu (H). Then open the station and choose Load to put materials in from your stock. You decide how much. They use only what you load, and the rest of your stock is left alone. You can work any station by hand without loading it.",
	"What do staff cost?": "Everyone on your staff is paid each working day, from the shop's gold first and then from your purse. Anyone you can't pay stays home until you can. Days at work make them ready for a promotion, which raises their wage and gives an upgrade you choose. You can have three people on staff at a time. If you don't need someone, put them on leave. They cost nothing and keep all they have learned.",
	"How does the shop sell?": "The shop is open from 2 pm to 8 pm, Monday to Friday. Customers bring cards from your cases to the counter. Serve them or hire a clerk (H, then Staff). Their first offer is low, so ask for more.",
	"Why don't my expensive cards sell?": "Every customer comes in with a budget. Most have a little to spend, and only a few can afford a Rare or better, so those cards wait longer for a buyer. Keep some cheap cards out for everyone else. A better-known shop draws customers with more money.",
	"How do I fight well?": "Enemies draw back, then flash red right before they hit. When you see the flash, dash, step back, or block to parry. If they miss, they lose their balance for a moment, so hit them then. If the ground has a line around it, something is about to land there. Heavy attacks interrupt enemies and break shields. The last hit of a combo is heavy, and so is an attack right after a dash. You can also charge one: hold the attack button and let go when your weapon flashes. The right button does something different with almost every weapon. It takes mana, and a few seconds to come back. A zone weapon's charged attack takes mana too. Landing hits gives mana back.",
	"How do I gain levels?": "Fight enemies, find new places, serve customers, work the stations well, and play cards.",
	"How do I go farther down?": "Take the lift by the stairs in your basement. To go one layer down you have to beat the lord of the layer you are on, and you need the right tool. Someone at the Gilded Hand plays cards for each tool. Pay the buy-in and you get three tries. You need a full deck of your own: 25 cards.",
	"How do I dig?": "Hold the left mouse button on the wall. What glows or glitters in it is worth digging up. If a wall sounds hollow, there is a cavern behind it. Harder rock takes better tools, which you make at a Crafting Table. Nothing in the ground grows back, so grow what you need in garden beds.",
	"What can I build underground?": "Press B underground to open the build bar. Put up lights, lay floors, plant a garden, and hold up the roof with beams. A mine cart on rails takes you through long tunnels fast. Bosses have the plans for machines that dig, drill and pick your garden for you.",
	"What is the Grand Card Hall?": "The empty lot south of the square. Your grandmother always wanted to build it. Bring gold, materials and food from each layer, and the trophy of its lord, and it goes up in twelve stages. Each one helps your shop.",
	"What is the Ring?": "The card game everyone here plays. Beat a Fair player or better at the Gilded Hand and you win a booster pack. The tools for the lift are won at cards too.",
	"What are the relics for?": "The lord of each layer guards a relic. Each one makes you or your shop better for good. The way to the bottom opens once all twelve lords are beaten."}
const CITY := "Inkhaven"            # the name of the home town, used everywhere it is shown
const INTRO := ["Your grandmother ran a card shop in " + CITY + ". Every card showed a creature she had met.",
	"Cards are made with essence, and essence comes out of the ground. She dug up her own.",
	"Every year she went a little deeper. She never said what she found down there.",
	"Now it is all yours: the shop, her old card press, a sword, a pick, and the basement door.",
	"She dreamed of a Grand Card Hall for the town. Sell enough cards and you can build it."]
const ENDING := ["The Hollow King falls apart. For the first time, it is quiet at the bottom of the shaft.", "He had been taking the essence out of the world from below for a very long time.",
	"There is writing on the wall behind him. You know that hand. She got this far, too.", "What he took goes back up, one layer after another.",
	"Your shop is on every map now. The binder is almost full.", "There is always another card to find."]
const HALL_HOST := {"name": "The Grand Card Hall", "what": "The building plans", "keeper": "Curator Odell", "hello": "Your ten best cards are on the wall. People pay just to look at them.", "actor": "actors/keeper_hall", "hue": -1.0}
const HALL_ENDING := ["The last gold leaf goes onto the lantern, and the whole town comes out to look up.", "Your grandmother drew this building on the back of a card, years before you were born.", "A card on every wall, a table for every player, and a bell that rings for every winner.", "People will still be trading cards here long after all of us are gone."]
const TIERS := ["", "Stall", "Card Shop", "Emporium", "Warehouse", "Factory", "Card Works"]
const RELICS := {
	"meadow": ["Shepherd's Bell", "Enemies drop essence 15% more often."], "forest": ["Hunter's Charm", "Rarer creatures appear more often."], "coast": ["Tidewalker Boots", "You move 10% faster."],
	"swamp": ["Bog Lantern", "Potions restore 70% of your health."], "desert": ["Sunstone", "+12% attack."], "autumn": ["Harvest Sickle", "Harvesting gives you twice as much."],
	"steppe": ["Storm Feather", "You can dash one more time in a row."], "fungal": ["Spore Pouch", "Every station works 20% faster."], "tundra": ["Frost Heart", "+40 max health."],
	"barrens": ["Bone Die", "+6% critical chance."], "crystal": ["Prism Lens", "You start every Ring match with 2 more health."], "volcanic": ["Ember Seal", "Cards you print are worth 15% more."],
}
const STUDIES := [
	["eyes", "Sharp Eyes", "Rarer creatures appear 25% more often.", 1000, 2], ["hand", "Clean Kill", "+20% experience.", 1500, 2],
	["rations", "Field Rations", "Your staff eat half as many meals.", 2000, 2], ["pens", "Bigger Essence Bag", "Carry 30 more essence.", 2500, 2],
	["press", "Fine Presswork", "Cards you print are worth 10% more.", 4000, 3], ["patter", "Sales Pitch", "Clerks sell 50% faster.", 5000, 3],
	["pockets", "Deep Pockets", "+10 bag slots and +200 stock.", 6000, 3], ["feet", "Fleet Feet", "+8% move speed.", 7500, 3],
	["hide", "Thick Hide", "+25 max health.", 12000, 4], ["edge", "Keen Edge", "+10% attack.", 15000, 4],
	["bargain", "Hard Bargain", "Your cards are worth 8% more.", 18000, 4], ["lines", "Tracker's Eye", "Essence has a 20% chance to be one rarity higher.", 22000, 4],
	["wind", "Second Wind", "You can dash one more time in a row.", 40000, 5], ["breed", "Steady Hands", "Learning a card takes 1 less essence.", 50000, 5],
	["slot", "Ring Expert", "You start every Ring match with 2 more health.", 70000, 5], ["printer", "Master Printer", "Staff at the Card Press print twice as fast.", 150000, 6],
]
const ATTACK_TEXT := {
	"bite": "Lunges and bites for 100% of its attack.", "sting": "Two quick jabs, 70% of attack each.", "charge": "Charges in a straight line for 120% of attack.",
	"leap": "Leaps onto its target for 130% of attack.", "slam": "Slams the ground around itself for 140% of attack.", "spit": "Fires one shot for 100% of attack.",
	"volley": "Fires a fan of shots, 80% of attack each.", "burst": "Throws eight shots in a ring, 80% of attack each.",
}
const ELEMENT := {"nature": "Nature", "earth": "Earth", "fire": "Fire", "frost": "Frost", "water": "Water", "storm": "Storm", "crystal": "Crystal", "shadow": "Shadow"}      # 1.28.1: only a name. A deck gives its owner nothing out in the zones any more
## What sets one wild creature apart from others of its kind: how much of each it has, times what its kind has. 1.27.0: only out in the zones. A card is its creature
## and its rarity and nothing else, so every copy of it plays the same.
const MODS := {
	"swift": {"name": "Swift", "spd": 1.3}, "stout": {"name": "Stout", "hp": 1.35}, "fierce": {"name": "Fierce", "atk": 1.3}, "keen": {"name": "Keen", "atk": 1.15, "haste": 0.8},
	"giant": {"name": "Giant", "hp": 1.6, "atk": 1.2, "scale": 1.3}, "runt": {"name": "Runt", "hp": 0.7, "spd": 1.15, "scale": 0.78}, "elder": {"name": "Elder", "hp": 1.25, "atk": 1.25},
	"hardy": {"name": "Hardy", "def": 0.8}, "feral": {"name": "Feral", "atk": 1.4, "hp": 0.85, "hostile": true}, "gentle": {"name": "Gentle", "passive": true}, "radiant": {"name": "Radiant", "glow": true},
}
const MOD_ROLL := ["swift", "stout", "fierce", "keen", "giant", "runt", "elder", "hardy", "feral", "gentle", "radiant"]
const MOD_WEIGHT := [10, 10, 10, 8, 5, 6, 4, 8, 6, 6, 2]

const ITEMS := {
	"pack_1": ["Bronze Pack", "A booster pack of 5 cards. Tear it open to see what is inside."], "pack_2": ["Silver Pack", "A booster pack of 5 cards. One is always Rare or better."], "pack_3": ["Gold Pack", "A booster pack of 5 cards, from all over. Two are always Rare or better."],
	"old_card": ["Damaged Card", "Too dirty and torn to tell what it is. Restore it at a Restoration Table to find out."],
	"seed_fiber": ["Flax Seed", "Plant them in a garden bed for fiber, which makes paper."], "seed_woad": ["Woad Seed", "Plant them in a garden bed for cyan ink."], "seed_berries": ["Berry Seed", "Plant them in a garden bed for magenta ink."], "seed_marigold": ["Marigold Seed", "Plant them in a garden bed for yellow ink."],
	"seed_wood": ["Acorns", "Plant them in a garden bed for wood, every other day."], "seed_wheat": ["Wheat Seed", "Plant them in a garden bed for wheat, to cook with."], "seed_madder": ["Madder Seed", "Plant them in a garden bed for better magenta ink."],
	"seed_silkweed": ["Silkweed Seed", "Plant them in a garden bed for silkweed, to weave into silk."], "seed_saffron": ["Saffron Bulb", "Plant them in a garden bed for the best yellow ink."], "seed_pumpkin": ["Pumpkin Seed", "Plant them in a garden bed for pumpkins, to cook with."],
	"seed_glowcap": ["Glowcap Spores", "Plant them in a garden bed for glowcaps, to cook with."], "seed_barley": ["Barley Seed", "Plant them in a garden bed for barley, to cook with."], "seed_coconut": ["Coconut Sprout", "Plant them in a garden bed for coconuts, to cook with."], "seed_lotus": ["Lotus Seed", "Plant them in a garden bed for lotus roots, to cook with."], "seed_pear": ["Cactus Cutting", "Plant them in a garden bed for prickly pears, to cook with."], "seed_chili": ["Chili Seed", "Plant them in a garden bed for chilis, to cook with."], "seed_yam": ["Ash Yam Sprout", "Plant them in a garden bed for ash yams, to cook with."], "seed_starfruit": ["Starfruit Seed", "Plant them in a garden bed for starfruit, to cook with."], "seed_frostberry": ["Frostberry Cutting", "Plant them in a garden bed for frostberries, to cook with."], "dig_keg": ["Blast Keg", "Press B underground to set it down. Then run! It breaks almost any rock."],
	"dig_digger": ["Digging Machine", "Packed up and ready. Press F underground to set it down in front of you."], "dig_drill": ["Ore Drill", "Packed up and ready. Press F underground to set it down in front of you."],
	"dig_helper": ["Garden Helper", "Packed up and ready. Press F underground to set it down in front of you."],
	"ingot": ["Iron Bar", "Smelted iron. Used for iron gear and second-model machines."], "leather": ["Leather", "Tanned hide. Used for leather and iron gear, and machine belts."], "cloth": ["Linen", "Woven fiber. Used for leather gear and machine felts."],
	"steel": ["Steel Bar", "Iron smelted with coal. Used for steel gear and third-model machines."], "mithril": ["Mithril Bar", "Used for mithril gear and fourth-model machines."],
	"adamant": ["Adamant Bar", "Used for adamant gear and fifth-model machines."],
	"mithril_ore": ["Mithril Ore", "From blue-veined rock in the Broken Steppe and below. Smelts into mithril with coal."],
	"adamant_ore": ["Adamant Ore", "From green-crystal rock in the Fire Below and deeper. Smelts into adamant with coal."],
	"scalehide": ["Scaled Hide", "From animals of the wet layers, or from Hesper's Stall. Tans into scaleleather."], "drakehide": ["Drake Hide", "From animals of the dry layers, or from Hesper's Stall. Tans into drakeleather."],
	"frostpelt": ["Frost Pelt", "From animals of the deepest layers, or from Hesper's Stall. Tans into frostleather."],
	"scaleleather": ["Scaleleather", "Tanned scaled hide. Used for steel gear."], "drakeleather": ["Drakeleather", "Tanned drake hide. Used for mithril gear."],
	"frostleather": ["Frostleather", "Tanned frost pelt. Used for adamant gear."],
	"silkweed": ["Silkweed", "Fluffy pods from the wet layers, or from a garden bed. Woven into silk."], "sunthread": ["Sunthread", "Golden fiber from plants in the dry layers. Woven into sunweave."],
	"starthread": ["Starthread", "Glowing fiber from plants in the deepest layers. Woven into starweave."],
	"silk": ["Silk", "Woven silkweed. Used for steel gear and better machine felts."], "sunweave": ["Sunweave", "Woven sunthread. Used for mithril gear."],
	"starweave": ["Starweave", "Woven starthread. Used for adamant and starglass gear."],
	"resin": ["Resin", "From old roots, honeycomb and trees in the wet layers. Glues sleeves and binders."], "flint": ["Flint", "From rock in the dry layers. Used to upgrade weapons."],
	"salt": ["Salt", "White crust from the Drowned Shore, the Buried City and the Frozen Deep. Preserves food."], "coal": ["Coal", "From black seams in the rock. Smelts steel, burns in machines, or grinds into 5 black ink."],
	"wood": ["Wood", "Timber from trees. Used in most buildings."], "stone": ["Stone", "Cut from rocks and quarries."], "fiber": ["Fiber", "Grass and reeds. Made into paper, and woven into linen."],
	"ore": ["Iron Ore", "From rust-streaked rock in the upper layers. Smelts into iron, or steel with coal."], "crystal": ["Crystal", "Crystal shards from the hollow stones in the rock. Used in high-grade work."], "berries": ["Berries", "Grind them into 3 magenta ink, or use them in food and potions."],
	"hide": ["Hide", "From animals in the upper layers, or from Hesper's Stall. Tans into leather."], "meat": ["Meat", "Cooked into meals."], "feather": ["Feather", "Light and soft."], "shell": ["Shell", "Hard pieces of shell from crabs and insects."],
	"gel": ["Gel", "Slime residue. Used for potions, sleeves and restoring worn cards."], "dust": ["Glimmer Dust", "Fine powder left behind by strange creatures."], "scale": ["Scale", "Tough serpent scales."],
	"gilt_leaf": ["Gilt Leaf", "Gold leaf from glowing veins in the upper layers. Used for signs and the best fixtures."], "prism_glass": ["Prism Glass", "Rainbow glass from glowing veins in the wet layers."],
	"moonsilver": ["Moonsilver", "Pale, shining metal from glowing veins in the dry layers."], "starglass": ["Starglass", "Dark glass full of lights, from glowing veins in the deepest layers."],
	"paper": ["Paper", "Made from fiber. Every card takes 1 paper."], "ink": ["Old ink", "Leftover ink from before inks came in four colors."], "blank_card": ["Blank Card", "Ready to become a card."],
	"woad": ["Woad leaf", "A blue-flowered plant. Grinds into 3 cyan ink."], "azurite": ["Azurite", "Blue-banded rock. Grinds into 5 cyan ink."], "lapis": ["Lapis", "Deep blue stone flecked with gold. Grinds into 9 cyan ink."],
	"madder": ["Madder root", "A shrub with red roots. Grinds into 5 magenta ink."], "carmine": ["Carmine shell", "Crimson shells from wet rocks. Grinds into 9 magenta ink."],
	"marigold": ["Marigold", "Orange flowers. Grinds into 3 yellow ink."], "sulphur": ["Sulfur", "Yellow crust from rocks. Grinds into 5 yellow ink."], "saffron": ["Saffron", "Purple flowers with red threads. Grinds into 9 yellow ink."],
	"soot": ["Soot", "From burnt stumps. Grinds into 3 black ink."], "jet": ["Jet", "Glossy black stone. Grinds into 9 black ink."],
	"ink_c": ["Cyan ink", "Blue printing ink."], "ink_m": ["Magenta ink", "Red printing ink."], "ink_y": ["Yellow ink", "Yellow printing ink."], "ink_k": ["Black ink", "Black printing ink. Every card uses some."],
	"sleeves": ["Card Sleeves", "A pack of clear sleeves. Sold from a Goods Rack."], "binder": ["Binder", "A ring binder with nine pockets per page. Sold from a Goods Rack."], "playmat": ["Playmat", "A woven mat for playing the Ring. Sold from a Goods Rack."],
	"potion": ["Potion", "Restores 45% health. Press Q."], "food": ["Simple Meal", "Fills a little of your food bar. Staff eat one a day."],
	"dish1": ["Country Plate", "From plants of the upper layers. Fills more, and gives +10 health while you are fed."],
	"dish2": ["Sailor's Bowl", "From plants of the wet layers. Fills more, and gives +3% attack while you are fed."],
	"dish3": ["Miner's Roast", "From plants of the dry layers. Fills most of the bar. +4% critical chance while fed."],
	"dish4": ["Winter Feast", "Fills the whole bar. While you are fed: +15 health and 4% less damage taken."],
	"wheat": ["Wheat", "Grows in garden beds. Baked into Country Plates."], "mushroom": ["Mushroom", "Grows all over the upper layers. Cooked into Country Plates."],
	"pumpkin": ["Pumpkin", "Grows in the Amber Barrows. Cooked into Country Plates."], "coconut": ["Coconut", "From the palms of the Drowned Shore. Cooked into Sailor's Bowls."],
	"lotus": ["Lotus Root", "Grows in the pools of the Black Fen. Cooked into Sailor's Bowls."], "glowcap": ["Glowcap", "A glowing mushroom from the Glowcap Deep. Cooked into Sailor's Bowls."],
	"barley": ["Barley", "Grows wild in the Broken Steppe. Cooked into Miner's Roasts."], "pear": ["Prickly Pear", "Fruit from the cactus of the Buried City. Cooked into Miner's Roasts."],
	"chili": ["Chili", "Grows in the Bone Fields. Cooked into Miner's Roasts."], "yam": ["Ash Yam", "Grows in the warm ash of the Fire Below. Cooked into Winter Feasts."],
	"starfruit": ["Starfruit", "Grows in the Crystal Halls. Cooked into Winter Feasts."], "frostberry": ["Frostberries", "Grow on bushes in the Frozen Deep. Cooked into Winter Feasts."],
}
const ITEM_ORDER := ["old_card", "seed_fiber", "seed_woad", "seed_berries", "seed_marigold", "seed_wood", "seed_wheat", "seed_madder", "seed_silkweed", "seed_saffron", "seed_pumpkin", "seed_glowcap", "seed_barley", "seed_coconut", "seed_lotus", "seed_pear", "seed_chili", "seed_yam", "seed_starfruit", "seed_frostberry", "dig_keg", "dig_digger", "dig_drill", "dig_helper", "wood", "stone", "fiber", "ore", "resin", "flint", "salt", "coal", "crystal", "berries", "hide", "meat", "feather", "shell", "gel", "dust", "scale", "food", "gilt_leaf", "prism_glass", "moonsilver", "starglass", "woad", "azurite", "lapis", "madder", "carmine", "marigold", "sulphur", "saffron", "soot", "jet", "paper", "ink_c", "ink_m", "ink_y", "ink_k", "sleeves", "binder", "playmat", "potion", "ingot", "steel", "mithril", "adamant", "mithril_ore", "adamant_ore", "leather", "scaleleather", "drakeleather", "frostleather", "scalehide", "drakehide", "frostpelt", "cloth", "silk", "sunweave", "starweave", "silkweed", "sunthread", "starthread", "dish1", "dish2", "dish3", "dish4", "wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]
const SELL_PRICE := {"dish1": 6, "dish2": 12, "dish3": 20, "dish4": 32, "wheat": 2, "mushroom": 2, "pumpkin": 2, "coconut": 4, "lotus": 4, "glowcap": 4, "barley": 6, "pear": 6, "chili": 6, "yam": 9, "starfruit": 9, "frostberry": 9, "ingot": 12, "leather": 9, "cloth": 6, "steel": 24, "mithril": 45, "adamant": 80, "mithril_ore": 10, "adamant_ore": 18, "scalehide": 6, "drakehide": 11, "frostpelt": 18, "scaleleather": 18, "drakeleather": 32, "frostleather": 55, "silkweed": 3, "sunthread": 6, "starthread": 10, "silk": 14, "sunweave": 26, "starweave": 45, "wood": 1, "stone": 1, "fiber": 1, "ore": 4, "resin": 3, "flint": 3, "salt": 3, "coal": 4, "crystal": 8, "berries": 1, "woad": 1, "marigold": 1, "soot": 1, "madder": 3, "azurite": 3, "sulphur": 3, "lapis": 9, "carmine": 9, "saffron": 9, "jet": 9, "ink_c": 2, "ink_m": 2, "ink_y": 2, "ink_k": 2, "hide": 3, "meat": 2, "feather": 2, "shell": 3, "gel": 2, "dust": 5, "scale": 4, "food": 2, "gilt_leaf": 14, "prism_glass": 30, "moonsilver": 55, "starglass": 95, "paper": 3, "ink": 3, "blank_card": 8, "sleeves": 6, "binder": 20, "playmat": 40, "potion": 12}
const RECIPES := []                                               # nothing is made in the bag: every step belongs to a station in the back room

# ------------------------------------------------------------------ the production line
## The four printing inks, and what each is ground from: {pigment: [ink, how much ink one unit gives]}. The richer pigments are found further from home.
const INKS := ["ink_c", "ink_m", "ink_y", "ink_k"]
const INK_WORD := {"ink_c": "cyan", "ink_m": "magenta", "ink_y": "yellow", "ink_k": "black"}
const INK_COL := {"ink_c": Color("19a8d8"), "ink_m": Color("d81f8a"), "ink_y": Color("f4d020"), "ink_k": Color("2a2630")}
const PIGMENT := {"woad": ["ink_c", 3], "azurite": ["ink_c", 5], "lapis": ["ink_c", 9], "berries": ["ink_m", 3], "madder": ["ink_m", 5], "carmine": ["ink_m", 9],
	"marigold": ["ink_y", 3], "sulphur": ["ink_y", 5], "saffron": ["ink_y", 9], "soot": ["ink_k", 3], "coal": ["ink_k", 5], "jet": ["ink_k", 9]}
const INK_PER_CARD := 0.7           # how much of a creature's own colours one card takes: ink was the bottleneck of the early game
const PIGMENT_TIER := [["woad", "berries", "marigold", "soot"], ["azurite", "madder", "sulphur", "coal"], ["lapis", "carmine", "saffron", "jet"]]      # by how dangerous the island is
## Equipment. A station is not levelled up: its machine is replaced by a better one. Each model works faster and finer than the last, and eats more.
const LINE := ["paper_mill", "ink_vat", "card_press", "card_cutter"]                   # the four stations every card passes through, in order
const LINE_STEP := {"paper_mill": "Paper", "ink_vat": "Ink", "card_press": "Print", "card_cutter": "Cut"}
const MODELS := {"paper_mill": ["Washtub and Frame", "Oak Vat", "Stamper Mill", "Beater Engine", "Wire Machine"], "ink_vat": ["Mortar and Pestle", "Muller and Slab", "Stone Ink Mill", "Roller Mill", "Triple Roll Mill"],
	"card_press": ["Tabletop Press", "Iron Hand Press", "Platen Press", "Cylinder Press", "Rotary Press"], "card_cutter": ["Knife and Rule", "Board Shear", "Lever Guillotine", "Iron Guillotine", "Die Cutter"]}
## 0.80.0: materials go up in tiers, one tier to a region. A region's rocks, beasts and plants give its own raw stuff; the Smelter, the Tannery and the
## Loom work it up. The second model of any machine is iron work, the third steel, the fourth mithril and the fifth adamant, so a better machine
## needs the next region's material.
const METAL := ["", "ingot", "steel", "mithril", "adamant"]
const LEATHERS := ["", "leather", "scaleleather", "drakeleather", "frostleather"]
const CLOTHS := ["", "cloth", "silk", "sunweave", "starweave"]
const TIER_WORD := ["", "Iron", "Steel", "Mithril", "Adamant"]
const ORE_NODE := ["ore_iron", "ore_coal", "ore_mithril", "ore_adamant"]      # 0.91.0: each region's own ore node, which gives exactly its material (iron ore, coal, mithril ore, adamant ore)
## What a region turns a drop into: ore that an enemy or a chest gives in the Tidelands is coal, a hide there is scaled, and so on. (0.91.0: not what a node gives: that is always its own)
const REGION_RAW := {"ore": ["ore", "coal", "mithril_ore", "adamant_ore"], "hide": ["hide", "scalehide", "drakehide", "frostpelt"], "scale": ["scale", "scalehide", "scale", "scale"]}
const HIDES := {"hide": 30, "scalehide": 80, "drakehide": 160, "frostpelt": 300}      # 2.1.3: what a hide costs at Hesper's Stall, in tenths: animals under the shop never come back, and everything asks for leather
## 2.4.0: what lies about in a town, a fort or a camp under the shop is worth something: break it and it is yours. [what it gives, how many at least, how many blows with a plain tool]. Logs take an axe and stone
## a pickaxe, as everywhere; the rest breaks under any blow. "store" is a bit of everything. Only there: the same pieces in Inkhaven are somebody's. (World._stores; each is a piece of its own, "gd_" and its name.)
const STORES := {"log_pile": ["wood", 4, 5], "lumber_stack": ["wood", 5, 5], "yd_forest_planks": ["wood", 3, 4], "yd_forest_wood": ["wood", 3, 4], "spoil_heap": ["stone", 3, 4], "yd_volcanic_coal": ["coal", 3, 4], "yd_volcanic_orecart": ["ore", 2, 5],
	"crystal_heap": ["crystal", 2, 4], "yd_crystal_shards": ["crystal", 2, 4], "yd_volcanic_ingots": ["ingot", 1, 4], "crate_stack": ["store", 2, 3], "barrel_stack": ["store", 2, 3], "yd_tundra_sled": ["store", 2, 3], "yd_barrens_finds": ["store", 2, 3], "bone_cart": ["store", 1, 3],
	"d_sacks": ["food", 1, 2], "yd_meadow_apples": ["food", 1, 3], "yd_meadow_honey": ["food", 1, 3], "yd_meadow_churns": ["food", 1, 3], "yd_meadow_barrow": ["food", 1, 3], "yd_meadow_hives": ["food", 1, 3], "fish_rack": ["food", 1, 3], "yd_tundra_fish": ["food", 1, 3],
	"yd_coast_racks": ["food", 1, 3], "in_kegs": ["food", 1, 3], "cabbages": ["food", 1, 1], "pumpkin_pile": ["pumpkin", 2, 3], "yd_coast_nets": ["fiber", 2, 3], "yd_swamp_reeds": ["fiber", 3, 2], "in_bolts": ["fiber", 2, 3], "web_frame": ["thread", 1, 3],
	"in_packs": ["paper", 2, 3], "in_herbrack": ["ink", 1, 3], "yd_swamp_jars": ["ink", 1, 2], "jar_rack": ["soul", 1, 3], "yd_tundra_furs": ["hide", 2, 3], "yd_steppe_saddles": ["hide", 2, 3], "loot_pile": ["gold", 1, 3],
	"rack_meadow": ["hide", 1, 2], "rack_forest": ["hide", 1, 2], "rack_steppe": ["hide", 1, 2], "rack_tundra": ["hide", 1, 2], "rack_swamp": ["hide", 1, 2], "rack_volcanic": ["hide", 1, 2], "rack_autumn": ["fiber", 2, 2], "rack_coast": ["food", 1, 2], "rack_fungal": ["mushroom", 1, 2],
	"rack_desert": ["food", 1, 2], "rack_barrens": ["store", 1, 2], "rack_crystal": ["ink", 1, 2]}
const INGOTS := ["ingot", "steel", "mithril", "adamant"]                # the metal of each region
func _goods() -> void:
	for k in STORES:
		var m: Dictionary = (props[k] as Dictionary).duplicate(true); var g: Array = STORES[k]; var f: Array = m.foot if m.get("foot") is Array else [1, 1]; var by := []
		for y in int(f[1]): for x in int(f[0]): if y > 0 or x != int(f[0]) / 2: by.append(x - int(f[0]) / 2 - y * WORLD)
		m.merge({"harvest": g[0], "yields": g[1], "hp": g[2], "goods": 1, "across": by}, true); props["gd_" + String(k)] = m
const REGION_THREAD := ["", "silkweed", "sunthread", "starthread"]       # what a region's grass and reeds give besides fiber, now and then
const THREAD_CHANCE := 0.35
## Which materials a machine of each kind is built from, and how much of each against the rest. Each model of it takes PART_N of its material.
const PART_N := [0, 6, 9, 12, 16]
const STATION_PARTS := {"paper_mill": {"metal": 1.0, "cloth": 0.6}, "ink_vat": {"metal": 1.0, "leather": 0.4}, "card_press": {"metal": 1.4, "leather": 0.4}, "card_cutter": {"metal": 1.2, "leather": 0.3},
	"smelter": {"metal": 1.0, "leather": 0.5}, "tannery": {"metal": 0.5, "leather": 1.0}, "loom": {"metal": 0.5, "cloth": 1.0}, "kitchen": {"metal": 1.0, "cloth": 0.3}, "alchemist": {"metal": 0.7, "cloth": 0.4},
	"sleeve_cutter": {"metal": 0.8, "cloth": 0.6}, "binder_bench": {"metal": 0.5, "leather": 1.0}, "pack_sealer": {"metal": 0.8, "cloth": 0.4}, "market_stall": {"metal": 0.6, "cloth": 0.6},
	"singles_binder": {"leather": 1.0, "cloth": 0.4}, "bargain_bin": {"metal": 0.4, "cloth": 0.5}, "deck_table": {"cloth": 1.0, "metal": 0.3}, "preorder_desk": {"metal": 0.6, "leather": 0.6},
	"vending_machine": {"metal": 1.3}, "goods_rack": {"metal": 0.8, "cloth": 0.3}, "restoration_table": {"metal": 0.4, "cloth": 1.0}}
static func model_parts(type: String, t: int) -> Dictionary:
	## The material for model t + 1 of a machine of this kind: its family of each, of tier t (1 iron, 2 steel, 3 mithril, 4 adamant).
	t = clampi(t, 1, 4); var w: Dictionary = STATION_PARTS.get(type, {"metal": 1.0, "leather": 0.4, "cloth": 0.4}); var out := {}
	for fam in w:
		var id: String = {"metal": METAL, "leather": LEATHERS, "cloth": CLOTHS}[fam][t]
		out[id] = maxi(1, int(round(float(PART_N[t]) * float(w[fam]))))
	return out
## (Until 0.81.0: what staff on the Gathering task brought back. Gathering is a business now: GATHER_REGION.)
const GATHER := [["wood", 30], ["stone", 22], ["fiber", 18], ["berries", 14], ["meat", 6], ["ore", 6], ["hide", 3], ["resin", 2]]
## 0.76.0: a meal a day. What having eaten today gives you, until tomorrow; an unfed member of staff works at HUNGRY_PACE.
## 0.82.0: you have a food bar. A meal fills some of it, a better dish more; it empties over a day (FULL_DAY seconds of the clock). While there is
## anything in it you have FED, and the best dish you ate since it was last empty adds its own small bonus.
const FED := {"hp": 15.0, "speed": 4.0, "mend": 0.5}                  # mend: health back each second (regen is mana)
const MEALS := {"food": {"fill": 30, "tier": 0, "buff": {}}, "dish1": {"fill": 45, "tier": 1, "buff": {"hp": 10.0}}, "dish2": {"fill": 60, "tier": 2, "buff": {"atk": 3.0}},
	"dish3": {"fill": 75, "tier": 3, "buff": {"crit": 4.0}}, "dish4": {"fill": 100, "tier": 4, "buff": {"hp": 15.0, "def": 4.0}}}
const MEAL_ORDER := ["food", "dish1", "dish2", "dish3", "dish4"]
const FULL_DAY := 1800.0                                              # a full bar lasts a whole day of the clock
const CROPS := ["wheat", "mushroom", "pumpkin", "coconut", "lotus", "glowcap", "barley", "pear", "chili", "yam", "starfruit", "frostberry"]
const HUNGRY_PACE := 0.5
const GATHER_TIME := 3.0                                              # x PACE.station (3.5): one thing about every ten seconds from each gatherer, some 110 in a shop day
const GATHER_POSTS := 3
## 0.73.0: the smith and the outfitter each put out five pieces a day, for gold alone. What a grade costs there (in tenths of a gold piece): dearer
## than making it, since somebody else did the work. Armor is priced by how much of it there is (GEAR_WEIGHT).
const WARE_N := 5
const WARE_WEAPON := [0, 450, 1000, 3000, 7500, 17500, 37500]
const WARE_GEAR := [0, 200, 500, 1300, 3800, 10000, 22500]
static func tool_craft(g: int) -> Dictionary:
	## What the next grade of axe and pick takes at your own Crafting Table: the smith's materials worked up yourself, and no gold.
	var c: Dictionary = (TOOLS[g].cost as Dictionary).duplicate(); c.erase("gold")
	c["wood"] = 6 + 4 * g; return c
## What you get back of the materials for making gear well at the Crafting Table: rough, good and great work.
const CRAFT_BACK := [0.0, 0.15, 0.3]
const MODEL_WORDS := ["", "Plain", "Sturdy", "Master's"]                                # for stations off the line: three models
## How each model is worked by hand, in a line: what you are told when you think of buying it. Every model is a different machine, and a different piece of work.
const MODEL_WORK := {
	"paper_mill": ["Dip the frame, lift it out, and tilt it until it is level.", "A hoist lifts and levels the sheet. You time the dip.", "Water-powered hammers beat the rags. Move each load along in time. 4 batches.", "A roller beats the pulp. Set how hard it presses. 5 batches.", "Pulp runs onto a moving wire. Set the thickness and cut the sheets. 6 batches."],
	"ink_vat": ["Crush the pigment, stir to the right color, and bottle it.", "Grind the paste smooth on the slab, then scrape it into the jar.", "A hand-cranked mill that can't spill. Turn it and watch the color. 2 batches.", "Two steel rollers and three passes. Set the gap for each pass. 4 batches.", "Three rollers and one pass. Run them fast without overheating. 5 batches."],
	"card_press": ["Ink each plate, place the sheet, and pull once for each color.", "Prints all the colors in one pull. Ink it, crank the bed in, and pull.", "Inks and opens by itself. Feed in a card each time it opens. 2 runs.", "Place a sheet and turn the wheel at a steady pace. 2 runs.", "Prints from a roll of paper. Run it fast and keep every ink in the green. 3 runs."],
	"card_cutter": ["Follow each cut line with the knife.", "A guide lines up each cut. Push the sheet to it and pull the blade.", "Cuts a whole stack. Line it up, then pull the lever in one motion. 2 runs.", "Moves the stack for you. Set the clamp and pull the lever. 3 runs.", "A die cuts three rounded cards at once. Line up and stamp. 4 runs."],
	"alchemist": ["Pour each ingredient by hand, up to its mark.", "Each pump adds one measure. Count them.", "Everything pours at once. Close each tap at its mark."], "kitchen": ["Cut, knead or mash, then cook over an open hearth. Watch the heat.", "An iron stove with steadier heat than a fire. 2 meals at a time.", "A steel stove that heats up fast and holds its temperature. 3 meals at a time."],      # 0.88.0: the kitchen cooks the recipe now, not pours it
	"pack_sealer": ["Seal each edge by hand at a steady speed.", "A belt carries packs under the press. Click to stamp each seam. 2 packs.", "Wraps and seals by itself. Drop the cards into each pocket. 3 packs."],
	"smelter": ["Pump the bellows to keep it hot, then skim off the slag.", "A hotter fire and a wider skimmer. 2 batches at a time.", "The hottest fire and the widest skimmer. 3 batches at a time."],
	"tannery": ["Scrape the hide clean in steady strokes, then lace it into the frame.", "A long scraper, and cords that tighten in pairs. 2 batches at a time.", "A roller of blades, and one peg that tightens all four cords. 3 batches at a time."],
	"loom": ["Pass the shuttle across, then pack each row down with the beater.", "Pull the cord and the shuttle flies across. 2 batches at a time.", "It weaves by itself. Tie any threads that break. 3 batches at a time."],
	# 1.7.1: the three goods stations each have work of their own (they all used to cut)
	"sleeve_cutter": ["Press the hot bar until the film turns clear, then lift it.", "A foot press seals two seams at once. 2 batches.", "The film feeds itself through hot rollers. Keep the heat right. 3 batches."],
	"binder_bench": ["Punch the holes along the line, then stitch the cover.", "A stitching wheel spaces the holes. Keep a steady hand. 2 batches.", "A pedal sewing machine sews the cover. Steer it around the corners. 3 batches."],
	"mat_loom": ["Lift the threads the pattern asks for, then throw the shuttle.", "Pedals lift the threads. Press the right one each row. 2 batches.", "Punched cards set the pattern. Keep in time with the loom. 3 batches."],
	"workshop": CUT_WORK}
const CUT_WORK := ["Follow each cut line with the knife.", "A guide lines up each cut. Push the sheet to it and pull the blade.", "Cuts a whole stack. Line it up, then pull the lever in one motion."]
## How many runs' worth one piece of hand work turns out on each model: the better machines do more at a time.
const MODEL_FIRST := {"card_cutter": 2}     # 1.5.0: a station that starts above its first model: a new Card Cutter is a Board Shear (cutting by hand along dotted lines is gone)
const MODEL_BATCH := {"paper_mill": [1, 1, 4, 5, 6], "ink_vat": [1, 1, 2, 4, 5], "card_press": [1, 1, 2, 2, 3], "card_cutter": [1, 1, 2, 3, 4],
	"smelter": [1, 2, 3], "tannery": [1, 2, 3], "loom": [1, 2, 3], "kitchen": [1, 2, 3], "sleeve_cutter": [1, 2, 3], "binder_bench": [1, 2, 3], "mat_loom": [1, 2, 3], "pack_sealer": [1, 2, 3]}      # 1.7.1: every better machine turns out more by hand than the one before it (checked: _faster171)
## 1.7.1: great work in a row pays extra: [pieces in a row, the share of the work given on top]. A perfect piece (PERFECT or better) counts as two.
const STREAK := [[3, 0.1], [6, 0.2], [10, 0.3]]
const PERFECT := 0.98
const TIER_SPEED := [1.0, 1.0, 1.5, 2.2, 3.2, 4.5]
const TIER_USE := [1.0, 1.0, 1.0, 1.5, 2.0, 2.5]                                         # a finer machine eats more for each thing it makes
## What a better machine costs in gold (whole pieces), model 2 to model 5, and the better versions of every other station. 2.1.3: about half a day of what a shop takes in by the time each of
## them opens, a whole day for the press ("7 gold for the 2nd press is far too cheap": they had stayed as they were while what a shop earns had gone up tenfold). Earnings a day by shop rank,
## measured with --peek --only=econ260: 200 at rank 2, 450 at 3, 1000 at 4, 2000 at 5, 2600 at 6, 4200 at 7, 6000 at 8, 8300 at 9, 10000 at 10, 13500 at 11. What opens at a rank, a larger shop,
## its signs, the studies and the side businesses follow the same measure. A shop is at a rank for about a week, and all that opens in that time comes to between a third and nine tenths of what it earns.
const MODEL_GOLD := {"paper_mill": [80, 900, 3500, 9000], "ink_vat": [150, 1200, 4500, 10000], "card_press": [250, 2500, 7000, 15000], "card_cutter": [200, 2000, 6000, 13000]}
const KIT_GOLD := [120, 2500]
static func model_gold(type: String, n: int) -> int:
	## The gold for model n of a station, in tenths.
	return 10 * int(MODEL_GOLD[type][clampi(n - 2, 0, 3)]) if MODEL_GOLD.has(type) else 10 * int(KIT_GOLD[clampi(n - 2, 0, 1)])
const QUALITY := ["", "Rough", "Plain", "Good", "Fine", "Pristine"]
const QUALITY_VALUE := [1.0, 0.6, 0.8, 1.0, 1.2, 1.45]
const QUALITY_COL := [Color("8a8070"), Color("a08a6a"), Color("8a8a92"), Color("5a8ad0"), Color("b06ad0"), Color("e8b230")]
const RUN := 3                                                                          # how many cards one run by hand prints or cuts


const WEAPONS := {
	"sword": {"name": "Sword and Shield", "tex": "w_sword", "desc": "Three-hit combo. The last cut is wide and heavy.",
		"combo": [[0.87, 0.11, 0.17, 34, 62, 90], [0.87, 0.11, 0.17, 34, 62, 80], [1.47, 0.16, 0.30, 40, 80, 150]], "dash": 0.9, "special": "guard", "dmg": 10, "cost": {},
		"knock": 110.0, "perhit": 1.0, "charge": {"id": "lunge", "time": 0.55, "coef": 3.2, "slow": 0.5}, "heavy": "Charged attack: a long lunge that breaks shields."},
	"greatsword": {"name": "Greatsword", "tex": "w_greatsword", "desc": "Slow, wide swings that stagger.",
		"combo": [[1.33, 0.2, 0.3, 46, 85, 110], [1.33, 0.2, 0.3, 46, 85, 110], [1.75, 0.26, 0.42, 50, 110, 170]], "dash": 1.25, "special": "whirl", "dmg": 11, "cost": {"gold": 300, "ore": 12, "wood": 10},
		"knock": 150.0, "perhit": 1.0, "charge": {"id": "slam", "time": 0.85, "coef": 4.2, "slow": 0.4}, "heavy": "Charged attack: a slam that stuns everything in front of you."},
	"dagger": {"name": "Twin Daggers", "tex": "w_dagger", "desc": "Five quick cuts, one hand and then the other.",
		"combo": [[0.65, 0.084, 0.126, 31, 55, 60], [0.65, 0.084, 0.126, 31, 55, 60], [0.65, 0.084, 0.126, 31, 55, 60], [0.75, 0.084, 0.14, 31, 55, 70], [1.4, 0.14, 0.308, 35, 70, 130]], "dash": 1.1, "special": "parry", "dmg": 10, "cost": {"gold": 420, "ore": 16, "hide": 8},
		"knock": 60.0, "perhit": 0.7, "charge": {"id": "flit", "time": 0.45, "coef": 0.975, "slow": 0.6}, "heavy": "Charged attack: dash through enemies and cut each one twice."},
	"crossbow": {"name": "Crossbow", "tex": "w_crossbow", "desc": "One strong bolt at a time, then a quick reload.",
		"combo": [[1.86, 0.0, 0.14, 0, 0, 0]], "dash": 1.0, "special": "burst", "shot": {}, "dmg": 9, "cost": {"gold": 520, "ore": 14, "wood": 20, "feather": 10},
		"ammo": 1, "reload": 0.55, "knock": 110.0, "perhit": 1.0, "charge": {"id": "heavybolt", "time": 0.65, "coef": 2.6, "slow": 0.5}, "heavy": "Charged attack: one heavy bolt that throws an enemy back."},
	# 1.12.0: five more. A row of "combo" for these is [how hard, seconds to draw or raise it, seconds after, 0, 0, 0] (Arsenal)
	"bow": {"name": "Bow", "tex": "w_bow", "desc": "Quick arrows, and nothing to reload.",
		"combo": [[1.11, 0.15, 0.17, 0, 0, 0]], "dash": 1.0, "special": "hop", "dmg": 9, "cost": {"gold": 420, "wood": 24, "fiber": 12, "feather": 8}, "shot": {"kind": "arrow", "speed": 440.0, "life": 0.68}, "knock": 80.0, "perhit": 1.0,
		"charge": {"id": "fulldraw", "time": 0.70, "coef": 2.8, "slow": 0.5}, "heavy": "Charged attack: a full draw that goes through every enemy in line."},
	"axes": {"name": "Throwing Axes", "tex": "w_axes", "desc": "Throw one from each hand. They come back and hit again.",
		"combo": [[1.16, 0.10, 0.12, 0, 0, 0]], "dash": 1.1, "special": "cross", "dmg": 10, "cost": {"gold": 420, "ore": 14, "wood": 12, "hide": 6}, "shot": {"kind": "axe", "speed": 300.0, "range": 100.0, "back": 0.5}, "knock": 70.0, "perhit": 0.6,
		"charge": {"id": "bigthrow", "time": 0.60, "coef": 2.3, "slow": 0.5}, "heavy": "Charged attack: a heavy throw that breaks shields and comes back."},
	"cannon": {"name": "Hand Cannon", "tex": "w_cannon", "desc": "A spray of shot, strongest up close, then a reload.",
		"combo": [[0.49, 0.06, 0.16, 0, 0, 0]], "ammo": 1, "reload": 0.62, "dash": 1.0, "special": "bomb", "dmg": 9, "cost": {"gold": 560, "ore": 20, "wood": 10, "coal": 6}, "shot": {"kind": "pellet", "n": 5, "fan": 0.34, "speed": 430.0, "life": 0.26}, "knock": 60.0, "perhit": 0.3,
		"charge": {"id": "ball", "time": 0.80, "coef": 2.9, "slow": 0.4}, "heavy": "Charged attack: a cannonball that explodes on whatever it hits."},
	"staff": {"name": "Staff", "tex": "w_staff", "desc": "Two bolts of magic, then an orb that bursts.",
		"combo": [[0.96, 0.12, 0.17, 0, 0, 0], [0.96, 0.12, 0.17, 0, 0, 0], [1.39, 0.20, 0.26, 0, 0, 0]], "dash": 1.0, "special": "wave", "dmg": 9, "cost": {"gold": 420, "wood": 20, "crystal": 6}, "shot": {"kind": "bolt", "speed": 290.0, "life": 0.75, "ramp": "magic_blue"}, "knock": 70.0, "perhit": 0.8,
		"charge": {"id": "orb", "time": 0.80, "coef": 3.0, "slow": 0.45}, "heavy": "Charged attack: a huge slow orb that bursts over a wide area."},
	"wand": {"name": "Wand and Tome", "tex": "w_wand", "desc": "Fast sparks that turn toward enemies.",
		"combo": [[0.88, 0.06, 0.125, 0, 0, 0]], "dash": 0.8, "special": "motes", "dmg": 8, "cost": {"gold": 420, "wood": 8, "fiber": 10, "crystal": 8}, "shot": {"kind": "spark", "speed": 270.0, "life": 0.85, "ramp": "magic_violet", "turn": 4.2}, "knock": 40.0, "perhit": 0.5,
		"charge": {"id": "ray", "time": 0.70, "coef": 2.5, "slow": 0.5}, "heavy": "Charged attack: a beam of light that hits everything in a line."},
}
const WEAPON_ORDER := ["sword", "greatsword", "dagger", "crossbow", "bow", "axes", "cannon", "staff", "wand"]
## Every kind of weapon comes in six grades: the first bought from the smith, the rest forged one after another at your own Crafting Table. The kind decides how it fights; the grade, how hard it hits.
const WEAPON_NAMES := {"sword": ["", "Militia Sword", "Iron Longsword", "Steel Falchion", "Mithril Blade", "Adamant Saber", "Starglass Edge"],
	"greatsword": ["", "Old Claymore", "Iron Zweihander", "Steel Greatblade", "Mithril Cleaver", "Adamant Greatsword", "Starglass Colossus"],
	"dagger": ["", "Twin Knives", "Iron Stilettos", "Steel Fangs", "Mithril Kris", "Adamant Talons", "Starglass Needles"],
	"crossbow": ["", "Hunting Crossbow", "Iron Arbalest", "Steel Repeater", "Mithril Longshot", "Adamant Ballista", "Starglass Piercer"],
	"bow": ["", "Hunting Bow", "Iron Recurve", "Steel Warbow", "Mithril Longbow", "Adamant Greatbow", "Starglass Arc"], "axes": ["", "Throwing Hatchets", "Iron Tomahawks", "Steel Throwing Axes", "Mithril Whirlers", "Adamant Choppers", "Starglass Crescents"],
	"cannon": ["", "Hand Cannon", "Iron Blunderbuss", "Steel Thunderer", "Mithril Culverin", "Adamant Bombard", "Starglass Mortar"], "staff": ["", "Apprentice Staff", "Iron Crook", "Steel Scepter", "Mithril Rod", "Adamant Greatstaff", "Starglass Pillar"],
	"wand": ["", "Hazel Wand", "Iron Wand", "Steel Wand", "Mithril Wand", "Adamant Wand", "Starglass Wand"]}
const WEAPON_POWER := [0.0, 1.0, 1.4, 1.9, 2.6, 3.5, 4.6]
## How much more health the wild things of a zone have than their level alone gives them. A tamer who keeps blade and armor up to date gains attack faster
## than a level gives an enemy health: in Thornwood an enemy takes about eight blows, and without this one in the Glimmer Highlands took two, so nothing
## there ever landed a blow of its own. These numbers bring every zone back to Thornwood's eight (worked out with the tamer at the zone's recommended
## level, in the best grade that level may wear, blade honed half as often as upgraded). Enemy attack needs nothing: a blow costs about a
## tenth of your health in every zone already. Cards are not touched: a card keeps the numbers printed on it.
## 0.88.0: worked out again for the hero a player really has there (tests/balance88.gd): set, meal, deck, studies, relics and skill points as well, and
## the blade honed about as often as a player can afford. With all that, most zones' rank and file went down in four to six blows and the far north's
## in three. These bring the zone's common enemies (its lesser monster and its first two ranks of folk) back to about eight, none lowered; the coast
## and the steppe a little under, since their lesser monsters (snappers, dust hyenas) already took nine or ten.
const DEPTH_HP := {"meadow": 1.0, "forest": 1.5, "autumn": 1.55, "coast": 1.55, "swamp": 2.25, "fungal": 2.1, "steppe": 2.25, "desert": 3.4, "barrens": 3.55, "volcanic": 4.3, "crystal": 7.0, "tundra": 8.3}
const WEAPON_TRAIT := [{}, {}, {"crit": 4.0}, {"crit": 6.0, "atk": 3.0},      # 0.80.0: the steel grade hits a little harder (it gave +5% on shop sales, which a weapon has no business doing)
	 {"crit": 8.0, "speed": 4.0}, {"crit": 10.0, "steal": 1.5}, {"crit": 12.0, "steal": 2.5, "atk": 8.0}]
const STEAL_CAP := 4.0            # 0.67.0: lifesteal from everything together never passes this many percent of a blow
const STEAL_HIT := 0.015          # and one blow never gives back more than this share of your health
const REGION := ["The Upper Layers", "The Wet Layers", "The Dry Layers", "The Deepest Layers"]      # 0.67.0: the twelve zones in four regions of three, south to north. Only the last zone of each has a boss that bars the way on.
const WEAPON_TINT := [Color("ffffff"), Color("ffffff"), Color("ffffff"), Color("c8d4e8"), Color("c4f4f4"), Color("a8e8b8"), Color("dcc0ff")]
static func weapon(type: String, g: int) -> Dictionary:
	## Everything about one weapon: its kind and its grade.
	g = clampi(g, 1, 6); var base: Dictionary = WEAPONS[type]
	var cost: Dictionary = [{}, base.cost, {"ingot": 7, "leather": 2, "gold": 400}, {"steel": 9, "scaleleather": 3, "gold": 1200}, {"mithril": 11, "drakeleather": 3, "gold": 3000}, {"adamant": 13, "frostleather": 4, "gold": 7000}, {"adamant": 16, "starweave": 4, "starglass": 8, "gold": 15000}][g]
	return {"id": "%s_%d" % [type, g], "type": type, "grade": g, "name": WEAPON_NAMES[type][g], "dmg": float(base.dmg) * float(WEAPON_POWER[g]), "stats": WEAPON_TRAIT[g], "cost": cost, "level": GEAR_LEVEL[g], "icon": "w_%s_%d" % [type, g], "desc": String(base.desc), "kind": String(base.name)}

## kind: what the building does. rate = seconds per cycle.
## 0.90.0: a var, not a const, so the decorations (src/decor.gd, Decor.CATALOG) can be added to it when the game starts.
var BUILDINGS := {
	"blimp_dock": {"name": "Blimp Dock", "desc": "The mail blimp comes and goes from here.", "cost": {}, "hall": 0, "kind": "blimp"},
	"imbue_altar": {"name": "Essence Altar", "desc": "Use essence here to learn new cards. Then print them at the Card Press.", "cost": {}, "hall": 0, "kind": "imbue"},      # 1.0.3: every shop has one in its back room from the start
	"mailbox": {"name": "Letter Box", "desc": "Letters from collectors asking for a card. Fill their orders here.", "cost": {}, "hall": 0, "kind": "orders"},
	"town_hall": {"name": "Checkout Counter", "desc": "Customers pay here. Press E to serve the next in line.", "cost": {}, "hall": 0, "kind": "hall"},
	"cottage": {"name": "Staff Lockers", "desc": "Your staff work 10% faster.", "cost": {"wood": 20, "stone": 8}, "hall": 1, "kind": "home"},
	"lumber_camp": {"name": "Crate Bench", "desc": "No longer built: staff on the Gathering task bring in wood.", "cost": {"wood": 15, "stone": 5}, "hall": 1, "kind": "prod", "out": {"wood": 1}, "rate": 7.0},
	"quarry": {"name": "Ballast Bin", "desc": "No longer built: staff on the Gathering task bring in stone.", "cost": {"wood": 25, "stone": 10}, "hall": 1, "kind": "prod", "out": {"stone": 1}, "rate": 9.0, "bonus": ["ore", 0.2]},
	"farm": {"name": "Grow Racks", "desc": "No longer built: staff on the Gathering task bring in food and fiber.", "cost": {"wood": 20, "fiber": 10}, "hall": 1, "kind": "prod", "out": {"food": 2}, "rate": 10.0, "bonus2": [["fiber", 0.6], ["berries", 0.4]]},
	"card_press": {"name": "Card Press", "desc": "Prints the cards you know, as many as you like. Takes paper and ink.", "cost": {"wood": 25, "stone": 10}, "hall": 1, "kind": "press", "rate": 12.0},
	"storehouse": {"name": "Stock Shelves", "desc": "+150 of each material in stock.", "cost": {"wood": 40, "stone": 20}, "hall": 1, "kind": "store"},
	"grading_desk": {"name": "Grading Desk", "desc": "Grades a card from 6 to 10. A 10 is worth 2.5 times as much. A 6 is worth less.", "cost": {"wood": 80, "mithril": 10, "moonsilver": 8, "gold": 18000}, "hall": 1, "kind": "grade"},
	"master_press": {"name": "Master Press", "desc": "A grand old press, kept as a display piece.", "cost": {"wood": 200, "adamant": 20, "starglass": 10, "gold": 120000}, "hall": 1, "kind": "master"},
	"card_cutter": {"name": "Card Cutter", "desc": "Cuts printed cards apart, ready for the Finished Cards bin.", "cost": {"wood": 15, "stone": 5}, "hall": 1, "kind": "cut", "rate": 8.0},
	"paper_mill": {"name": "Paper Vat", "desc": "Turns fiber into paper. The first step of every card.", "cost": {"wood": 15, "stone": 5}, "hall": 1, "kind": "paper", "rate": 9.0},
	"ink_vat": {"name": "Ink Mill", "desc": "Grinds pigments into cyan, magenta, yellow and black ink.", "cost": {"stone": 15, "wood": 5}, "hall": 1, "kind": "ink", "rate": 7.0},
	"goods_rack": {"name": "Goods Rack", "desc": "Sells sleeves, binders, playmats and packs along with your cards.", "cost": {"wood": 40, "ingot": 2}, "hall": 1, "kind": "rack", "rate": 45.0, "appeal": 3},
	"sleeve_cutter": {"name": "Sleeve Cutter", "desc": "Makes card sleeves for the Goods Rack.", "cost": {"wood": 30, "ingot": 4}, "hall": 1, "kind": "recipe", "rate": 10.0,
		"recipes": [{"in": {"resin": 1, "fiber": 2}, "out": {"sleeves": 3}}, {"in": {"gel": 1, "fiber": 2}, "out": {"sleeves": 2}}, {"in": {"hide": 1}, "out": {"sleeves": 1}}]},
	"binder_bench": {"name": "Binder Bench", "desc": "Makes binders for the Goods Rack.", "cost": {"wood": 50, "leather": 8, "ingot": 4, "gold": 3000}, "hall": 1, "kind": "recipe", "rate": 16.0,
		"recipes": [{"in": {"hide": 2, "paper": 3, "resin": 1}, "out": {"binder": 2}}, {"in": {"hide": 2, "paper": 3}, "out": {"binder": 1}}, {"in": {"fiber": 6, "paper": 3}, "out": {"binder": 1}}]},
	"mat_loom": {"name": "Mat Loom", "desc": "Makes playmats for the Goods Rack.", "cost": {"wood": 100, "cloth": 20, "steel": 4, "gold": 7500}, "hall": 1, "kind": "recipe", "rate": 24.0,
		"recipes": [{"in": {"fiber": 8, "ink_c": 3}, "out": {"playmat": 1}}, {"in": {"feather": 6, "ink_m": 3}, "out": {"playmat": 2}}]},
	"pack_sealer": {"name": "Pack Sealer", "desc": "Makes a pack of 5 different Commons and a Rare. It sells for more as you learn more Rares.", "cost": {"wood": 40, "ingot": 6, "resin": 4, "gold": 2000}, "hall": 1, "kind": "seal", "rate": 20.0},
	"appraisal_desk": {"name": "Appraisal Desk", "desc": "More customers leave worn cards to restore, and more can wait at once.", "cost": {"wood": 50, "leather": 4, "ingot": 2, "gold": 4500}, "hall": 1, "kind": "appraise", "appeal": 4},
	"restoration_table": {"name": "Restoration Table", "desc": "Restores the damaged cards you dig up, and customers' worn ones. Uses gel and paper.", "cost": {"wood": 20, "stone": 8, "gel": 4}, "hall": 1, "kind": "restore", "rate": 40.0},
	"mail_desk": {"name": "Mail-order Desk", "desc": "Fills high-paying blimp orders with your spare duplicates.", "cost": {"wood": 80, "paper": 30, "leather": 6, "gold": 8000}, "hall": 1, "kind": "mail", "rate": 60.0},
	"auction_block": {"name": "Auction Block", "desc": "Auction a card overnight. It can sell for far more than it's worth.", "cost": {"wood": 120, "stone": 60, "steel": 6, "gold": 25000}, "hall": 1, "kind": "auction", "appeal": 8},
	"window_display": {"name": "Window Display", "desc": "Shows three of your best cards. Not for sale. Better cards add more appeal.", "cost": {"wood": 50, "ingot": 4, "gold": 2000}, "hall": 1, "kind": "window", "appeal": 4},
	"cellar_hatch": {"name": "Cellar", "desc": "Cards stored here gain 2% value every night, up to 50%.", "cost": {"stone": 150, "wood": 60, "ingot": 6, "gold": 6000}, "hall": 1, "kind": "cellar"},
	"type_desk": {"name": "Typesetter's Desk", "desc": "Design and print your own six-card set. Launch day brings in a crowd.", "cost": {"wood": 80, "steel": 6, "paper": 40, "gold": 45000}, "hall": 1, "kind": "sets", "appeal": 2},
	"bargain_bin": {"name": "Bargain Bin", "desc": "Sells cards at half price to customers who find nothing else.", "cost": {"wood": 25, "fiber": 10}, "hall": 1, "kind": "bin", "appeal": 1},
	"singles_binder": {"name": "Singles Binder", "desc": "Sells 16 Common and Uncommon cards (24, then 32 when upgraded).", "cost": {"wood": 30, "paper": 20, "leather": 3}, "hall": 1, "kind": "stall", "rate": 30.0, "appeal": 2},
	"snack_bar": {"name": "Snack Bar", "desc": "Customers buy snacks on the way in. After eating, they buy 20% more often and wait longer.", "cost": {"wood": 60, "stone": 15, "food": 20, "gold": 800}, "hall": 1, "kind": "snacks", "appeal": 3},
	"deck_table": {"name": "Deck Table", "desc": "Cards of one element sell for 15% more (20%, then 25% when upgraded).", "cost": {"wood": 60, "cloth": 6, "gold": 3500}, "hall": 1, "kind": "decks", "appeal": 3},
	"trade_counter": {"name": "Trade-in Counter", "desc": "Customers sell you their spare cards, some from layers you haven't reached.", "cost": {"wood": 70, "stone": 20, "ingot": 4, "gold": 5000}, "hall": 1, "kind": "tradein", "appeal": 3},
	"preorder_desk": {"name": "Preorder Desk", "desc": "+1 special order (2, then 3 when upgraded). Orders pay 20% more and give you 2 extra days.", "cost": {"wood": 60, "paper": 30, "ingot": 3, "gold": 4000}, "hall": 1, "kind": "preorder", "appeal": 2},
	"vending_machine": {"name": "Vending Machine", "desc": "Sells up to 3 packs a night without staff (6, then 9 when upgraded).", "cost": {"steel": 10, "ingot": 10, "stone": 20, "gold": 14000}, "hall": 1, "kind": "vending", "appeal": 2},
	"market_stall": {"name": "Display Case", "desc": "Holds 8 cards for sale (12, then 16 when upgraded).", "cost": {"wood": 30, "fiber": 10}, "hall": 1, "kind": "stall", "rate": 30.0},
	"townhouse": {"name": "Staff Room", "desc": "Your staff work 10% faster and learn 50% faster.", "cost": {"wood": 60, "stone": 50, "gold": 1500}, "hall": 1, "kind": "home", "appeal": 2},
	"smelter": {"name": "Smelter", "desc": "Smelts ore into iron, steel, mithril and adamant bars.", "cost": {"stone": 20, "ore": 6, "wood": 10}, "hall": 1, "kind": "recipe", "rate": 14.0,
		"recipes": [{"in": {"ore": 2, "wood": 2}, "out": {"ingot": 1}}, {"in": {"ore": 2, "coal": 2}, "out": {"steel": 1}}, {"in": {"mithril_ore": 2, "coal": 1}, "out": {"mithril": 1}}, {"in": {"adamant_ore": 2, "coal": 2}, "out": {"adamant": 1}}]},
	"tannery": {"name": "Tannery", "desc": "Tans hides into leather, whichever layer they come from.", "cost": {"wood": 40, "hide": 4}, "hall": 1, "kind": "recipe", "rate": 14.0,
		"recipes": [{"in": {"hide": 1}, "out": {"leather": 1}}, {"in": {"hide": 2, "salt": 1}, "out": {"leather": 3}}, {"in": {"scalehide": 1}, "out": {"scaleleather": 1}}, {"in": {"drakehide": 1}, "out": {"drakeleather": 1}}, {"in": {"frostpelt": 1}, "out": {"frostleather": 1}}]},
	"loom": {"name": "Loom", "desc": "Weaves fiber into linen, and special threads into cloth.", "cost": {"wood": 50, "fiber": 20}, "hall": 1, "kind": "recipe", "rate": 12.0,
		"recipes": [{"in": {"fiber": 4}, "out": {"cloth": 1}}, {"in": {"fiber": 3, "feather": 1}, "out": {"cloth": 2}}, {"in": {"silkweed": 3}, "out": {"silk": 1}}, {"in": {"sunthread": 3}, "out": {"sunweave": 1}}, {"in": {"starthread": 3}, "out": {"starweave": 1}}]},
	"craft_table": {"name": "Crafting Table", "desc": "Make your own weapons and armor.", "cost": {"wood": 30, "stone": 10}, "hall": 1, "kind": "craft"},
	"kitchen": {"name": "Staff Kitchen", "desc": "Cooks meals, from simple ones to dishes that make you stronger.", "cost": {"stone": 30, "wood": 30}, "hall": 1, "kind": "recipe", "rate": 10.0,
		"recipes": [{"in": {"meat": 1}, "out": {"food": 1}}, {"in": {"berries": 3}, "out": {"food": 1}}, {"in": {"meat": 1, "berries": 2}, "out": {"food": 3}}, {"in": {"meat": 1, "berries": 2, "salt": 1}, "out": {"food": 5}},
			{"in": {"wheat": 2, "meat": 1}, "out": {"dish1": 2}}, {"in": {"mushroom": 2, "meat": 1}, "out": {"dish1": 2}}, {"in": {"pumpkin": 1, "wheat": 1}, "out": {"dish1": 2}},
			{"in": {"coconut": 1, "meat": 1}, "out": {"dish2": 2}}, {"in": {"lotus": 2, "meat": 1}, "out": {"dish2": 2}}, {"in": {"glowcap": 2, "salt": 1}, "out": {"dish2": 2}},
			{"in": {"barley": 2, "meat": 2}, "out": {"dish3": 2}}, {"in": {"pear": 2, "meat": 1}, "out": {"dish3": 2}}, {"in": {"chili": 1, "meat": 2}, "out": {"dish3": 2}},
			{"in": {"yam": 2, "meat": 2}, "out": {"dish4": 2}}, {"in": {"starfruit": 2, "meat": 1}, "out": {"dish4": 2}}, {"in": {"frostberry": 3, "meat": 1}, "out": {"dish4": 2}}]},
	"workshop": {"name": "Workbench", "desc": "No longer built: a Sleeve Cutter makes sleeves, and soot is gathered.", "cost": {"wood": 70, "stone": 40, "ore": 8}, "hall": 3, "kind": "recipe", "rate": 14.0,
		"recipes": [{"in": {"wood": 3}, "out": {"soot": 1}}, {"in": {"hide": 1, "resin": 1}, "out": {"sleeves": 2}}]},
	"alchemist": {"name": "Alchemy Bench", "desc": "Brews potions from berries and gel.", "cost": {"wood": 30, "stone": 40, "gel": 4}, "hall": 1, "kind": "recipe", "rate": 16.0,
		"recipes": [{"in": {"berries": 3, "gel": 1}, "out": {"potion": 1}}, {"in": {"berries": 5}, "out": {"potion": 1}}, {"in": {"dust": 2, "gel": 1}, "out": {"potion": 2}}]},
	"tavern": {"name": "Play Tables", "desc": "Customers play the Ring here, and you can hold tournaments. Four seats.", "cost": {"wood": 120, "stone": 60, "food": 40, "gold": 1500}, "hall": 1, "kind": "tavern", "appeal": 12},
	"library": {"name": "Study Shelves", "desc": "Pay for studies that permanently improve your hero and shop.", "cost": {"wood": 100, "stone": 120, "paper": 30, "gold": 1200}, "hall": 1, "kind": "study", "appeal": 8},
	"museum": {"name": "Card Gallery", "desc": "Visitors pay daily to see your best cards. You keep them.", "cost": {"stone": 200, "wood": 100, "silk": 8, "gold": 30000}, "hall": 1, "kind": "museum", "appeal": 10},
	"cobble": {"name": "Tiled floor", "desc": "Stone floor. Drag to place, right-click to remove.", "cost": {"stone": 2}, "hall": 2, "kind": "road", "appeal": 0},
	"training_yard": {"name": "Training Dummy", "desc": "Hits back lightly. Practice dashing and parrying.", "cost": {"wood": 20, "fiber": 10}, "hall": 1, "kind": "train", "appeal": 1},
	"road": {"name": "Carpet", "desc": "Drag to place, right-click to remove.", "cost": {"stone": 1}, "hall": 1, "kind": "road", "appeal": 0},
}
## Goods sold from a Goods Rack: the ticket price, and how keen each kind of customer is on it (2 if not listed).
const GOODS := {
	"sleeves": {"price": 16, "like": {"kid": 4, "player": 5, "browser": 3}},
	"binder": {"price": 48, "like": {"collector": 6, "tourist": 3}},
	"playmat": {"price": 95, "like": {"player": 5, "patron": 6, "collector": 1}},
	"booster": {"price": 0, "like": {"kid": 6, "browser": 4, "tourist": 4, "collector": 1, "patron": 1}},
	"spellcard": {"price": 0, "like": {"player": 7, "collector": 4, "kid": 3, "browser": 3, "tourist": 2, "patron": 3}}}      # 0.56.0: your spare spell and utility cards. Players want them most
const GOODS_ORDER := ["sleeves", "binder", "playmat", "booster"]      # 0.60.0: spell cards left the rack: they sell from Display Cases and Singles Binders
const GOODS_NAME := {"sleeves": "Card Sleeves", "binder": "Binder", "playmat": "Playmat", "booster": "Booster Pack", "spellcard": "Spell cards"}
## How likely each kind of customer is to add something from the rack to the card they are buying.
const ADD_ON := {"browser": 0.3, "kid": 0.45, "player": 0.55, "collector": 0.45, "tourist": 0.35, "patron": 0.5}
const PACK_SIZE := 6           # 1.0.2: five Commons and a Rare (Packs)
const SET_SIZE := 6               # creatures in a set of your own
const RIVAL_PRICE := 40000
## The sign over the street door, plainest first: what it costs to hang, and how many more people it brings in.
## 0.90.0: each sign also puts up the shop front's banners, then its awning, then its string lights (G.front_has), which were bought apart before.
const SIGNS := [{"name": "Painted board", "cost": {}, "traffic": 0.0}, {"name": "Hanging sign", "cost": {"gold": 1000, "wood": 20}, "traffic": 0.45},
	{"name": "Gilded sign", "cost": {"gold": 8000, "gilt_leaf": 4}, "traffic": 0.85}, {"name": "Lantern sign", "cost": {"gold": 45000, "gilt_leaf": 8, "prism_glass": 4}, "traffic": 1.6}]
## Bringing customers in. A new shop with nothing done for it sees one customer every PACE.customer_base seconds; everything below adds to that.
const TRAFFIC := {"rank": 0.05, "board": 0.12, "flier_days": 3, "flier_batch": 6}      # 0.90.0: appeal's share is Decor.traffic_of; the crier and word of mouth are gone
const FLIER_COST := {"paper": 3, "ink_k": 1}
const STOREFRONT_ORDER := ["banner", "awning", "lights"]      # 0.90.0: no longer sold; kept so an older save is refunded what it paid (G._retire_market90)
const STOREFRONT := {
	"board": {"name": "Sandwich Board", "desc": "A folding sign on the street by your door.", "cost": {"gold": 120, "wood": 10}, "traffic": 0.2, "rank": 0},
	"banner": {"name": "Street Banners", "desc": "Two tall banners in red and gold, one at each end of the shop front.", "cost": {"gold": 400, "fiber": 30}, "traffic": 0.25, "rank": 1},
	"awning": {"name": "Striped Awning", "desc": "A red and cream awning over the door.", "cost": {"gold": 900, "wood": 40, "fiber": 40}, "traffic": 0.25, "rank": 2},
	"lights": {"name": "String Lights", "desc": "Warm lights along the front of the shop.", "cost": {"gold": 1600, "steel": 4, "prism_glass": 2}, "traffic": 0.3, "rank": 4},
	"led": {"name": "LED Sign", "desc": "A lit sign over the door that people can read from across the square.", "cost": {"gold": 6000, "ore": 60, "crystal": 30}, "traffic": 0.6, "rank": 6}}
const BOARDS := ["bakery", "apoth", "smith", "outfit", "tavern", "guild"]      # six notice boards (named for the shops they once stood beside: saves keep those names)
## Where each stands, in tiles from the middle of the square (0.48.0): one at each corner of the quarter you can walk, one half way down each side street.
static var BOARD_AT: Dictionary = CityPlan.spots("boards")
## Operations: buildings in the city you can buy and set up as workshops, and the distributors who buy in bulk.
const LOTS := [{"id": "tannery", "name": "The Old Tannery", "price": 2500, "hall": 1},      # 0.81.0: the first is cheap and open from the start, for a Gathering Company
	 {"id": "shed", "name": "Riverside Shed", "price": 9000, "hall": 3}, {"id": "barn", "name": "Mill Lane Barn", "price": 18000, "hall": 4},
	{"id": "store", "name": "Dockside Store", "price": 35000, "hall": 4}, {"id": "yard", "name": "Coopers' Yard", "price": 60000, "hall": 5}, {"id": "works", "name": "Lantern Row Works", "price": 100000, "hall": 5}]
static var LOT_SITES: Dictionary = CityPlan.spots("lots")      # where each stands on Mill Row, the street south of the square: its top-left tile from the middle of the city
const WORKS_ORDER := ["gather", "paper", "ink", "print", "pack"]
const WORKS := {
	"gather": {"name": "Gathering Company", "desc": "A crew brings in raw materials from the layers you choose.", "per": [24, 36, 52, 72, 96], "run": [20, 30, 50, 70, 90], "setup": 1000, "hall": 1},
	"paper": {"name": "Paper Mill", "desc": "Makes paper daily.", "per": [60, 100, 160, 240, 340], "run": [30, 50, 80, 120, 170], "setup": 4000, "hall": 3},
	"ink": {"name": "Ink Works", "desc": "Grinds all four inks daily.", "per": [16, 28, 44, 64, 88], "run": [30, 60, 90, 140, 190], "setup": 5000, "hall": 3},
	"print": {"name": "Essence Cultivator", "desc": "Gathers essence every day, once you have beaten a layer's lord.", "per": [6, 10, 16, 22, 30], "run": [40, 70, 110, 160, 220], "setup": 12000, "hall": 3},
	"pack": {"name": "Pack Plant", "desc": "Seals your spare cards into packs.", "per": [4, 8, 12, 18, 24], "run": [30, 50, 80, 120, 170], "setup": 10000, "hall": 3}}
## 0.81.0: what a Gathering Company's crew brings back from each region, and how often each: the scarcer a thing, the more seldom.
const GATHER_REGION := [[["wood", 30], ["stone", 22], ["fiber", 18], ["berries", 12], ["meat", 6], ["ore", 8], ["hide", 5], ["resin", 3], ["wheat", 4], ["mushroom", 3], ["pumpkin", 2]],
	[["wood", 20], ["stone", 15], ["fiber", 14], ["coal", 9], ["scalehide", 6], ["silkweed", 6], ["salt", 4], ["meat", 6], ["shell", 3], ["coconut", 3], ["lotus", 3], ["glowcap", 3]],
	[["wood", 10], ["stone", 20], ["fiber", 10], ["mithril_ore", 8], ["drakehide", 6], ["sunthread", 6], ["flint", 5], ["meat", 6], ["barley", 3], ["pear", 3], ["chili", 3]],
	[["wood", 14], ["stone", 18], ["fiber", 8], ["adamant_ore", 7], ["frostpelt", 6], ["starthread", 5], ["salt", 4], ["crystal", 3], ["meat", 6], ["yam", 3], ["starfruit", 3], ["frostberry", 3]]]
const DISTRIBUTORS := [{"id": "hartwell", "name": "Hartwell Hobbies", "wants": "common", "base": 20, "pay": 0.75, "rank": 3}, {"id": "lantern", "name": "Blue Lantern Games", "wants": "pack", "base": 4, "pay": 0.85, "rank": 5},
	{"id": "copper", "name": "Copperline Wholesale", "wants": "uncommon", "base": 10, "pay": 0.8, "rank": 7}]
static var GRAND_HALL_SITE: Rect2i = CityPlan.hall()                      # on the High Street, south of the square
const LOFT_COST := {"gold": 8000, "wood": 400, "stone": 300}
const FRONT := ["town_hall", "mailbox", "market_stall", "tavern", "museum", "goods_rack", "appraisal_desk", "auction_block", "window_display", "bargain_bin", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine"]      # fixtures customers use: they go on the shop floor
func side_of(type: String) -> String:      # 0.90.0: not static: BUILDINGS is a var now
	## Where a fixture may stand: "front" (the shop floor), "back" (the back room) or "any" (decor and floor coverings).
	if FRONT.has(type): return "front"
	return "any" if BUILDINGS[type].kind in ["decor", "road"] else "back"
const BUILD_ORDER := ["road", "cobble", "fence", "hedge", "oak", "blossom", "brazier", "stone_marker", "training_yard", "cottage", "craft_table", "smelter", "tannery", "loom", "card_press", "card_cutter", "well", "bench", "flowerbed", "kitchen", "library", "storehouse", "paper_mill", "ink_vat", "grading_desk", "master_press", "market_stall", "bargain_bin", "window_display", "goods_rack", "singles_binder", "snack_bar", "deck_table", "trade_counter", "preorder_desk", "vending_machine", "cellar_hatch", "sleeve_cutter", "pack_sealer", "lamp", "townhouse", "binder_bench", "appraisal_desk", "restoration_table", "mat_loom", "mail_desk", "type_desk", "auction_block", "alchemist", "tavern", "museum", "fountain", "hero_statue"]
const DECOR_SIZE := {"well": [1, 1], "lamp": [1, 1], "bench": [2, 1], "flowerbed": [2, 1], "fountain": [3, 1], "hero_statue": [2, 2], "road": [1, 1], "cobble": [1, 1], "fence": [1, 1], "hedge": [1, 1], "oak": [1, 1], "blossom": [1, 1], "crates": [1, 1], "stone_marker": [1, 1], "brazier": [1, 1], "training_yard": [1, 1]}
const DECOR_PROP := {"hedge": "bush_green", "oak": "tree_oak0", "blossom": "tree_blossom0", "crates": "crate", "stone_marker": "standing_stone", "brazier": "torch", "training_yard": "dummy"}
const TINTS := [["Natural", Color(1, 1, 1)], ["Warm", Color(1.0, 0.9, 0.78)], ["Cool", Color(0.82, 0.92, 1.0)], ["Mossy", Color(0.86, 1.0, 0.84)], ["Rose", Color(1.0, 0.86, 0.9)], ["Dusk", Color(0.84, 0.8, 0.96)], ["Honey", Color(1.0, 0.84, 0.58)], ["Sea", Color(0.68, 0.86, 0.94)], ["Ember", Color(1.0, 0.7, 0.6)], ["Ash", Color(0.8, 0.78, 0.76)]]      # 0.93.0: four more paints, added at the end so saved choices keep their colour
const HALL_UPGRADES := [
	{}, {},
	{"cost": {"wood": 60, "stone": 40, "gold": 1500}, "note": "Separate front and back rooms, with space for more stations."},
	{"cost": {"wood": 150, "stone": 120, "ingot": 12, "gilt_leaf": 8, "gold": 12000}, "note": "Expands into the building next door, for a much bigger shop floor."},
	{"cost": {"wood": 300, "stone": 280, "steel": 20, "prism_glass": 10, "gold": 45000}, "note": "A warehouse with a much bigger back room. Unlocks the Fish Tank."},
	{"cost": {"wood": 600, "stone": 600, "mithril": 30, "moonsilver": 12, "gold": 150000}, "note": "A factory, with a huge back room."},
	{"cost": {"wood": 1500, "stone": 1500, "adamant": 40, "starglass": 16, "gold": 400000}, "note": "The biggest card business in the world."},
]
## The order was changed in 0.40: going underground and clearing a dungeon come before the goal that needs islands opened, since only bosses open islands.
const JOURNAL_MOVED := {5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 10, 11: 12, 12: 13, 13: 14}      # where a goal number from an older save is now
## 1.8.0: the first hour was put in a new order: a card, a sale and a game of cards first (the shop comes with an old press and cutter, and paper and ink
## for the first few cards), then the vat and the mill. This is where a goal number from a save before that is now.
## 1.14.0: a travel tool and the Hall's first stage come after the first cave, and the finished Hall comes last. Where a goal number from before is now.
const JOURNAL_240 := {8: 10, 9: 11, 10: 12, 11: 13, 12: 14, 13: 15, 14: 16, 15: 17, 16: 18, 17: 19, 18: 20, 19: 21, 20: 22}
const JOURNAL_260 := {10: 9, 11: 10}      # 1.16.0: breaking ground for the Hall comes after hiring and expanding
const JOURNAL_380 := {1: 0, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 16, 16: 17, 17: 18, 18: 19, 19: 20, 20: 21, 21: 22, 22: 23, 23: 24}      # 1.26.0: the first card is one you know already, then essence, then a new card
const JOURNAL_390 := {1: 4, 2: 5, 3: 6, 4: 7, 5: 8, 6: 9, 7: 10, 8: 11, 9: 12, 10: 13, 11: 14, 12: 15, 13: 16, 14: 17, 15: 18, 16: 19, 17: 20, 18: 21, 19: 22, 20: 23, 21: 24, 22: 25, 23: 26, 24: 27}      # 1.27.0: the first card is four goals: print it, cut it, store it, put it in a case
const JOURNAL_360 := {9: 8, 10: 11, 11: 12, 12: 13}      # 1.24.0: a deck of your own comes before the first travel tool, which is played for with it
const JOURNAL_180 := {0: 0, 1: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 6, 7: 8, 8: 9, 9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 14: 15, 15: 15}
const STARTER := {"paper": 12, "ink_c": 30, "ink_m": 30, "ink_y": 30, "ink_k": 30}      # what is in the stock of a new shop (1.29.0: ink for some thirty cards: it was eight of each)
const JOURNAL := [
	["print", "Print your first cards", "Your grandmother left you three cards to print. Choose them at the Card Press."],
	["card", "Cut them out", "Printed cards still have to be cut. Take them to the Card Cutter, also in the back room."],
	["store", "Put them in storage", "Your cards are in the Finished Cards bin in the back room. Send them to storage."],
	["case", "Fill the Display Case", "Customers buy what they can see. Put your cards in the Display Case out front."],
	["below", "Look in the basement", "Your grandmother never said how far down the Basement goes. The door is by the counter."],
	["dig", "Dig up some essence", "Point at the earth and hold the left mouse button. Dig up four pieces of glowing essence."],
	["learn", "Learn a new card", "4 Common essence at the Essence Altar teach you a new card. You can print it for good."],
	["sell", "Make a sale", "Open from 2 pm to 8 pm, Monday to Friday. Fill your Display Case and serve customers."],
	["seeds", "Buy some seeds", "Ink is made from plants. Buy woad, berry and marigold seeds at Hesper's stall in town."],
	["bed", "Plant a garden", "In the basement, press B. Put garden beds on a lit floor, then plant your seeds in them."],
	["duel", "Play a game of cards", "Sit down with an Easy player at the Gilded Hand, on the square. The house lends you cards."],
	["blank", "Make your own ink", "Plants take a day to grow. Pick them (E) and grind them at an Ink Mill. Coal makes black."],
	["press", "Make your own paper", "Your paper won't last. Build a Paper Vat (B) and work flax or tall grass into paper (F)."],
	["restore", "Restore a damaged card", "Old cards in the ground are too dirty to read. Build a Restoration Table and clean one."],
	["tools", "Make iron tools", "Smelt iron bars, then make iron tools at a Crafting Table. They dig faster and cut slate."],
	["five", "Fill your display case", "Make eight cards. Customers have different budgets, so put out some cheap ones too."],
	["worker", "Hire some help", "Hire up to three people on the Staff page (H). A clerk serves customers while you dig."],
	["camp", "Clear out a goblin camp", "Goblins have dug in, east of your basement. Beat them all and their chest is yours."],
	["pack", "Open a booster pack", "Beat a Fair player or better at the Gilded Hand. Vellum & Vane sells packs too, for more."],
	["king", "Beat the Slime King", "He's behind a locked gate, north of your basement. The first goblin chest has the key."],
	["hall1", "Break ground", "The Slime King's crown goes in the Grand Card Hall. Pay for its first stage in town."],
	["deck", "Build a deck", "Put 25 of your own cards in your deck (C). Don't sell them all. Spell cards count too."],
	["tool", "Win the Bramble Shears", "Brambles block the lift shaft. Hattie Briggs plays for her shears at the Gilded Hand."],
	["down", "Take the lift down", "The lift by the basement stairs goes to the Rootwood now. New creatures mean new cards."],
	["hall2", "Grow the business", "Press H for the shop menu and expand the shop."],
	["chief", "Raid the great camp", "Chief Nettlegrin runs the biggest camp in the Topsoil. He has plans for a digging machine."],
	["machine", "Build a digging machine", "Press B underground and open Machines. It digs while it has coal, even when you're gone."],
	["cup", "Play in a tournament", "Put 25 of your own cards in your deck. Host a tournament at your Play Tables and enter it."],
	["fourth", "Reach the fourth layer", "It takes two more lords and two more tools. Make steel tools first: the rock gets harder."],
	["mythic", "The rarest card", "The last bosses carry Mythic essence, and the biggest chests have it now and then."],
	["eighth", "Reach the eighth layer", "Somewhere under the Broken Steppe there is a whole city, buried in sand."],
	["bottom", "Reach the bottom", "Twelve layers, twelve lords. Nobody knows what is under the last one."],
	["keeper", "Face what is down there", "It has been taking the world's essence for a very long time. Go and stop it."],
	["grand", "Finish the Grand Card Hall", "Twelve trophies, twelve stages. Build the Hall your grandmother dreamed of."],
]
## Test 2: the goals of the first test, in their order: a save from it keeps its place (Game._goals_dig).
const JOURNAL_DIG3 := ["print", "card", "store", "case", "below", "dig", "learn", "sell", "seeds", "bed", "duel", "blank", "press", "restore", "tools", "five", "worker", "camp", "pack", "king", "hall1", "deck", "hall2", "cup", "mythic"]      # and of the second and third
const JOURNAL_DIG1 := ["print", "card", "store", "case", "below", "dig", "learn", "sell", "restore", "duel", "bed", "press", "blank", "tools", "five", "worker", "camp", "pack", "king", "hall1", "deck", "hall2", "cup", "mythic"]

## Each goal again in a few words: the one thing to do now. This is the line that stays at the left of the screen.
const JOURNAL_NOW := ["Print a card at the Card Press", "Cut your printed card at the Card Cutter", "Store your cards at the Finished Cards bin", "Put your cards in a Display Case", "Go down to the Basement, by the counter", "Dig up essence under the shop", "Learn a new card at the Essence Altar", "Put cards in your display case and make a sale", "Buy seeds at Hesper's stall on the square", "Plant a garden in your basement", "Play an Easy player at the Gilded Hand", "Grind ink at the Ink Mill", "Make paper at the Paper Vat", "Restore a damaged card", "Make iron tools", "Make eight cards in all", "Hire someone in the shop menu (H)", "Find the goblin camp, east of your basement", "Win a booster pack at the Gilded Hand", "Beat the Slime King", "Pay for the first stage of the Grand Card Hall", "Put 25 of your own cards in your deck (C)", "Win the Bramble Shears at the Gilded Hand", "Take the lift down to the Rootwood", "Expand the shop from the shop menu (H)", "Beat Chief Nettlegrin in the great camp", "Build a digging machine underground", "Fill your deck and play in a tournament", "Reach the Drowned Shore", "Find a Mythic card", "Reach the Buried City", "Reach the bottom", "Beat the Hollow King", "Finish the Grand Card Hall"]

## What finishing each goal gives, in the same order. Mostly the stuff the next goal needs, sometimes reputation or experience, now and then gold:
## in 0.25 every one of them paid gold and nothing else.  Keys: items {id: n}, essence [how many, strength], rep, xp, gold.
const JOURNAL_REWARD := [
	{"items": {"paper": 2}},
	{"items": {"paper": 2}},
	{"xp": 10},
	{"items": {"potion": 1}},
	{"items": {"wood": 8}},
	{"essence": [1, 1]},
	{"gold": 40, "items": {"potion": 1}},
	{"items": {"wood": 10, "stone": 4}},
	{"items": {"wood": 12, "stone": 4}},
	{"items": {"coal": 3, "stone": 12, "wood": 5}},
	{"xp": 40},
	{"items": {"paper": 4, "wood": 10, "stone": 6, "seed_fiber": 1}},
	{"items": {"wood": 10, "stone": 10, "gel": 4}},
	{"items": {"paper": 4, "seed_woad": 1}},
	{"items": {"potion": 3}},
	{"xp": 60},
	{"items": {"food": 15}},
	{"essence": [2, 2]},
	{"gold": 100},
	{"rep": 40, "items": {"potion": 2}},
	{"rep": 50, "essence": [2, 1]},
	{"xp": 75, "items": {"gilt_leaf": 2}},
	{"xp": 80, "items": {"potion": 2, "seed_madder": 1}},
	{"xp": 60, "essence": [2, 2]},
	{"rep": 40},
	{"items": {"ingot": 6, "coal": 10}},
	{"xp": 120, "items": {"coal": 15}},
	{"rep": 60},
	{"xp": 200, "essence": [1, 3]},
	{"gold": 500},
	{"xp": 400, "essence": [1, 4]},
	{"xp": 600, "items": {"potion": 5}},
	{"gold": 5000, "rep": 200},
	{"gold": 10000, "rep": 300},
]

var species := {}          # id -> dict
var species_list := []
var by_biome := {}         # biome -> [ids]
var foes_by_biome := {}    # biome -> [enemy ids]: the bad folk who hunt that island's creatures
var props := {}
var batlas := {}
var fatlas := {}
var icons := {}
var icons24 := {}
var ground_order := []
var ground_rim := {}
var ground_shore := {}              # 0.92.0: the colours of the shallows and the foam along a shore (data/ground.json "shore")
var ground_apron := {}              # 0.92.0 round 2: a ground's 2 px band fading into the one beneath it (data/ground.json "apron")
var mask_variants := 4
var tex := {}
var fonts := {}
var theme: Theme

func _ready() -> void:
	var inks: Dictionary = _json("res://data/cmyk.json")                 # what each creature's card takes to print: cyan, magenta, yellow, black
	for s in _json("res://data/creatures.json"):
		s["cmyk"] = inks.get(s.id, [1, 1, 1, 1])
		species[s.id] = s; species_list.append(s.id)
		if not by_biome.has(s.biome): by_biome[s.biome] = []
		by_biome[s.biome].append(s.id)
	for s in _json("res://data/enemies.json"):          # enemies fight like creatures but are never cards, so they stay out of the lists above
		species[s.id] = s
		if not foes_by_biome.has(s.biome): foes_by_biome[s.biome] = []
		foes_by_biome[s.biome].append(s.id)
	props = _json("res://data/props.json"); _goods(); batlas = _json("res://data/buildings_atlas.json"); fatlas = _json("res://data/fixtures_atlas.json")
	BUILDINGS.merge(Decor.defs(), true)                                # 0.90.0: the decorations, and their pictures (a sheet of their own)
	var dat: Dictionary = _json("res://data/decor_atlas.json")
	for k in dat: var m1: Dictionary = dat[k]; m1["decor"] = true; fatlas[k] = m1
	dat = _json("res://data/decor2_atlas.json")                          # 0.93.0: the redrawn and new pieces (art_src/art93_decor.py) take the place of the old pictures
	for k in dat: var m2: Dictionary = dat[k]; m2["decor2"] = true; fatlas[k] = m2
	dat = _json("res://data/decor3_atlas.json")                          # 1.10.1: the third sheet (art_src/art211_decor.py)
	for k in dat: var m3: Dictionary = dat[k]; m3["decor3"] = true; fatlas[k] = m3
	for k in fatlas:                       # shop fixtures are drawn from four sides; the view that faces you is the one menus show
		if String(k).ends_with("_0") and BUILDINGS.has(String(k).left(-2)): var m0: Dictionary = fatlas[k].duplicate(); m0["fix"] = true; batlas[String(k).left(-2)] = m0
	icons = _json("res://data/icons.json")
	icons24 = _json("res://data/icons24.json") if FileAccess.file_exists("res://data/icons24.json") else {}      # 0.92.0: the same icons drawn at 24 px (art92_uiart_icons24.py)
	var g = _json("res://data/ground.json"); ground_order = g.order; ground_rim = g.rim; mask_variants = int(g.variants); ground_shore = g.get("shore", {}); ground_apron = g.get("apron", {})
	# Text. Words are drawn at the full resolution of the screen, not at the game's 640 x 360, in a face made for reading small
	# (Barlow Semi Condensed); the old names stay as keys so every caller is unchanged. Headings keep the pixel display face, at
	# its own size (20 or 40), where each of its pixels lands on whole pixels.
	for k in [["Jersey10-Regular", "BarlowSemiCondensed-Medium"], ["Jersey15-Regular", "BarlowSemiCondensed-SemiBold"], ["Jersey20-Regular", "Jersey20-Regular"]]:
		var f: FontFile = load("res://assets/fonts/%s.ttf" % k[1]); var pixel: bool = String(k[1]).begins_with("Jersey")
		f.antialiasing = TextServer.FONT_ANTIALIASING_NONE if pixel else TextServer.FONT_ANTIALIASING_GRAY
		f.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED if pixel else TextServer.SUBPIXEL_POSITIONING_AUTO
		f.hinting = TextServer.HINTING_NONE if pixel else TextServer.HINTING_LIGHT; f.force_autohinter = false; f.oversampling = 1.0 if pixel else 0.0
		fonts[k[0]] = f
	for id in DECOR_SIZE:
		if id in ["road", "cobble"]: batlas[id] = {"x": 0, "y": 0, "w": 16, "h": 16, "tw": 1, "th": 1, "props": true}
		elif not batlas.has(id):           # pieces with indoor art of their own keep it
			var m = props[DECOR_PROP.get(id, id)]; batlas[id] = {"x": m.x, "y": m.y, "w": m.w, "h": m.h, "tw": DECOR_SIZE[id][0], "th": DECOR_SIZE[id][1], "props": true}
	theme = UIKit.make_theme()

func _json(path: String):
	var f := FileAccess.open(path, FileAccess.READ)
	return JSON.parse_string(f.get_as_text())

func t(path: String) -> Texture2D:
	if not tex.has(path): tex[path] = load("res://assets/" + path + ".png")
	return tex[path]
const SHEET_STAYS := 240            # seconds a creature's sheet is kept after the last of them has gone
var tex_seen := {}
func spare() -> void:
	## 1.18.0: lets go of the creatures' sheets that nobody has been drawn from for a while. All of them together are close to three gigabytes, and somebody who
	## walks through all twelve zones in one sitting used to end up holding most of that. World asks for it every so often.
	var now := Time.get_ticks_msec() / 1000; Clay.spare()
	for k in tex.keys():
		if not String(k).begins_with(Clay.DIR): continue
		var q: Texture2D = tex[k]
		if q == null: continue
		if q.get_reference_count() > 2 or not tex_seen.has(k): tex_seen[k] = now      # (this list holds it, and so does q)
		elif now - int(tex_seen[k]) > SHEET_STAYS: tex.erase(k); tex_seen.erase(k)

func portrait(actor: String, small := false) -> Texture2D:
	## A person's portrait, head and shoulders, drawn at three times the detail of their sprite (art_src/gen_portraits.py): 64 px, or 32 px for a row in a list.
	var path := "portraits/" + actor.get_file() + ("_s" if small else "")
	return t(path) if ResourceLoader.exists("res://assets/" + path + ".png") else t(actor)

const DIG_ICONS := {"dig_digger": 35, "dig_drill": 36, "dig_helper": 37, "lantern_0": 30, "lantern_1": 31, "lantern_2": 32, "lantern_3": 33, "lantern_4": 34, "old_card": 0, "pack_1": 1, "pack_2": 2, "pack_3": 3, "seed_woad": 4, "seed_marigold": 5, "seed_berries": 6, "seed_fiber": 7, "old_key": 8, "pick_0": 9, "pick_1": 10, "pick_2": 11, "pick_3": 12, "seed_wood": 13, "seed_wheat": 14, "seed_madder": 15, "seed_saffron": 16, "seed_silkweed": 17, "dig_keg": 18, "pick_4": 19, "seed_pumpkin": 20, "seed_glowcap": 21, "seed_barley": 22, "seed_coconut": 23, "seed_lotus": 24, "seed_pear": 25, "seed_chili": 26, "seed_yam": 27, "seed_starfruit": 28, "seed_frostberry": 29}      # what the dig brought with it (assets/dig/items.png)
func icon(id: String) -> AtlasTexture:
	var key := "icon:" + id
	if DIG_ICONS.has(id) and not tex.has(key): var da := AtlasTexture.new(); da.atlas = t("dig/items"); da.region = Rect2(int(DIG_ICONS[id]) * 24, 0, 16, 16); tex[key] = da
	if not tex.has(key):
		if not icons.has(id): var up := UIKit.sprite("ups16", id); if up != null: tex[key] = up; return up      # 1.19.0: the marks of the Staff page: promote, leave, wages and the upgrades
		var a := AtlasTexture.new(); a.atlas = t("ui/icons")
		var p = icons.get(id, icons["star"]); a.region = Rect2(p[0], p[1], 16, 16); tex[key] = a
	return tex[key]

func icon24(id: String) -> AtlasTexture:
	## 0.92.0: an icon drawn at 24 px, for a place that shows it larger (a Bag slot, a gear list). Null if it has none: show the 16 px one as it is.
	var key := "icon24:" + id
	if DIG_ICONS.has(id): 
		if not tex.has(key): var da := AtlasTexture.new(); da.atlas = t("dig/items"); da.region = Rect2(int(DIG_ICONS[id]) * 24, 16, 24, 24); tex[key] = da
		return tex[key]
	if not icons24.has(id): return null
	if not tex.has(key):
		var a := AtlasTexture.new(); a.atlas = t("ui/icons24"); var p = icons24[id]; a.region = Rect2(p[0], p[1], 24, 24); tex[key] = a
	return tex[key]

func sheet_of(m: Dictionary) -> String:
	return "buildings/decor3" if m.has("decor3") else ("buildings/decor2" if m.has("decor2") else "buildings/decor")

func atlas(path: String, r: Rect2) -> AtlasTexture:
	var a := AtlasTexture.new(); a.atlas = t(path); a.region = r; return a

func building_tex(id: String) -> AtlasTexture:
	var key := "b:" + id
	if not tex.has(key):
		var m = batlas[id]
		if id in ["road", "cobble"]: tex[key] = atlas("world/ground", Rect2(ground_order.find("rug" if id == "road" else "tile") * 128, 0, 16, 16))
		else: tex[key] = atlas("world/props" if m.has("props") else (sheet_of(m) if m.has("decor") or m.has("decor2") or m.has("decor3") else ("buildings/fixtures" if m.has("fix") else "buildings/buildings")), Rect2(m.x, m.y, m.w, m.h))
	return tex[key]

## Which way a fixture faces for each quarter turn: toward you, left, away, right.
const FACE := [Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 0)]
const FACE_NAME := ["Faces the front", "Faces left", "Faces the back", "Faces right"]
func look(type: String, lvl := 1) -> String:
	## Which build of a station to draw: every equipment model is its own machine ("paper_mill@3"), the first model has the bare name.
	for l in range(lvl, 1, -1):
		if fatlas.has("%s@%d_0" % [type, l]): return "%s@%d" % [type, l]
	return type
func fix(type: String, rot := 0, lvl := 1) -> Dictionary:
	## Size and picture of a fixture turned `rot` quarter turns. A long fixture turned side-on takes a tall footprint.
	var k := "%s_%d" % [look(type, lvl), posmod(rot, 4)]
	return fatlas[k] if fatlas.has(k) else batlas[type]
func frames(type: String, lvl := 1) -> int:
	## How many frames a machine has to move through while it works: 1 for a thing that does not move.
	var lk := look(type, lvl); var n := 1
	while fatlas.has("%s_0_f%d" % [lk, n]): n += 1
	return n
func fixture_tex(type: String, rot := 0, lvl := 1, frame := 0) -> AtlasTexture:
	var k := "%s_%d" % [look(type, lvl), posmod(rot, 4)]
	if frame > 0 and fatlas.has("%s_f%d" % [k, frame]): k = "%s_f%d" % [k, frame]
	if not fatlas.has(k): return building_tex(type)
	if not tex.has("f:" + k): var m = fatlas[k]; tex["f:" + k] = atlas(sheet_of(m) if m.has("decor") or m.has("decor2") or m.has("decor3") else "buildings/fixtures", Rect2(m.x, m.y, m.w, m.h))
	return tex["f:" + k]

func prop_tex(id: String, n := 0) -> AtlasTexture:
	## 1.7.0: trees, rocks and plants have several looks (art171_install.py); n picks one, the same n always the same.
	var m: Dictionary = props[id]; var lk: Array = m.get("looks", []); var i := posmod(n, lk.size()) if not lk.is_empty() else 0
	var key := "p:" + id + (":%d" % i if i > 0 else "")
	if not tex.has(key): tex[key] = atlas(String(m.get("sheet", "world/looks")), Rect2(lk[i][0], lk[i][1], m.w, m.h)) if not lk.is_empty() else (atlas(String(m.own[0]), Rect2(m.own[1], m.own[2], m.w, m.h)) if m.has("own") else atlas(String(m.get("sheet", "world/props")), Rect2(m.x, m.y, m.w, m.h)))      # 1.18.0: "sheet": a piece kept on another sheet; "own": the same, with its place there (art280_yards.py)
	return tex[key]

func creature_frame(sp: String, v: int, frame: int) -> AtlasTexture: return Clay.picture(sp, v, frame)      # one plain picture of a creature

func draw_creature(ci: CanvasItem, sp_id: String, v: int, frame: int, into: Rect2, mod := Color.WHITE, flip := false, max_scale := 3) -> void:
	## Draws one creature standing on the bottom edge of `into`, as large as whole-pixel scaling allows.
	## Creatures are drawn to scale in the world, so a card or a list has to zoom in on the small ones.
	var o := Clay.old(frame); var tx := Clay.pic(sp_id, v, String(o[0]), int(o[1]), int(o[2])); var b := tx.get_size()
	var k: float = clampf(floorf(minf(into.size.x / b.x, into.size.y / b.y)), 1.0, float(max_scale))
	if b.x > into.size.x or b.y > into.size.y: k = minf(into.size.x / b.x, into.size.y / b.y)
	var w := b.x * k; var h := b.y * k
	ci.draw_texture_rect_region(tx, Rect2(into.position.x + (into.size.x - w) / 2.0, into.end.y - h, -w if flip else w, h), Rect2(Vector2.ZERO, b), mod)

func form_name(sp: String, v: int) -> String:
	## 1.7.0: a creature by its rarity and its name ("Rare Burrow Fox"). The forms used to have names of their own (Wildmark, Pale, Gilded).
	var n := String(species[sp].name)
	if v <= 0: return n
	return "%s (%s)" % [n, RARITY[v]] if n.begins_with("The ") else "%s %s" % [RARITY[v], n]

static func place(z: String) -> String: var n := String(BIOME[z].name) if BIOME.has(z) else z; return n.left(1).to_upper() + n.substr(1)      # the name of a layer as a title; BIOME has it as it stands in a sentence: "the Rootwood"
func biome_info(b: String) -> Dictionary:
	return BIOME[b] if BIOME.has(b) else {"name": {"cave": "The Tunnels", "ruin": "The Old Halls", "boss": "The Bottom"}.get(b, b), "town": "", "col": Color("5c5464"), "blurb": ""}

func ability_text(sp: String) -> String:
	var s = species[sp]; var t: String = ATTACK_TEXT[s.attack]
	if s.attack == "volley": t = "Fires a fan of %d shots, 80%% of attack each." % (5 if int(s.tier) >= 4 else 3)
	return t

func cost_text(cost: Dictionary) -> String:
	var parts := []
	for k in cost:
		parts.append("%s %s" % [Coin.s(cost[k]) if k == "gold" else str(int(cost[k])), "gold" if k == "gold" else ITEMS[k][0].to_lower()])
	return ", ".join(parts)
