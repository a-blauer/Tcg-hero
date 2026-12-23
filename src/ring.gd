class_name Ring
extends RefCounted
## The Ring: the card game of the islands.
##
## Each player brings a deck of twenty cards: creatures, spells and utility cards. You start with three in hand and draw one every
## round. Playing a creature card puts the creature itself into an empty lane; every round each creature strikes once, fastest first:
## the creature facing it in its lane, or the rival player if nothing stands in the way. Spells are used once; utility cards stay in play
## or give you cards and spirit. Whatever falls or is used is gone for the rest of the match. Spirit pays for cards: 0.91.0: you gain two
## every round and keep what you do not spend, up to ten (it was refilled each round, one more each time, up to eight). Every creature
## has keywords or a triggered ability of its own (ABIL). A player has sixteen health; the first to run out loses.

const LANES := 3
## How a master weighs things (see _deep_turn). Three hundred games a setting showed no real difference between settings near these
## (58 to 63 wins in a hundred against the old careful opponent), so they are left plain. The simulator can still vary them: --ringsim-tune.
static var T_HOLD := 0.15       # what committing one more card costs, all else equal
static var T_FREE := 0.3        # what a point of attack with nothing in front of it is worth
static var T_BLEND := 0.65      # how much the round after counts against this one
static var T_SHORT := 8         # how many of the best plans get the longer look
static var T_NOISE := 12.0      # how far a careless player misjudges a play (times 1 - skill). 0.91.0: was 8; with spirit banked, stopping early costs a careless player little, so their misjudged plays carry the difference (the tavern's tiers stay apart)
const HEALTH := 16
const MAX_ROUNDS := 20
const HAND := 4
## 0.91.0: spirit is banked. You start with START, gain INCOME at the start of every round and keep what you do not spend, up to CAP.
## Ten is five rounds of income: enough to save for the dearest card in the game (6) with a cheap one beside it, not enough to hoard a
## whole match away and drop it in one turn. Three in round one lets either a 3-cost creature or two cheap cards open the match.
const START_SPIRIT := 1
const INCOME := 2
const CAP := 10
const BEATS := {"fire": "nature", "nature": "earth", "earth": "storm", "storm": "water", "water": "fire", "frost": "shadow", "shadow": "crystal", "crystal": "frost"}
## How each creature strikes. 0.91.0: Leap (straight past its rival to the player) is gone; those creatures pounce, charge or sting and
## most of them trample (see ABIL). The texts were shortened to fit a card beside its ability.
const MOVE := {
	"bite": ["Bite", "A basic attack."],                              # 1.2.2: it used to add 1 damage to every blow: that is just attack, so it is now in the printed number
	"charge": ["Charge", "+2 attack on the round it is played."],
	"sting": ["Sting", "Poisons what it hits for 1 damage per round."],
	"slam": ["Slam", "Stuns what it hits."],
	"spit": ["Spit", "Ranged. Attacks first."],
	"volley": ["Volley", "Hits every enemy creature for 1 less."],
	"burst": ["Burst", "Also deals 1 damage to the lanes next to it."]}

## 0.91.0: keywords a creature can have: [name, what it does]. Shown on the card by name; the table's panel and the card lists explain them.
const KW := {
	"trample": ["Trample", "Extra damage from a killing hit carries over to your opponent."],
	"guard": ["Guard", "Enemies that would hit you attack this creature instead, for 1 less damage."],
	"swift": ["Swift", "Attacks before creatures without Swift."],
	"lifelink": ["Lifelink", "You heal for the damage it deals to your opponent."],
	"thorns": ["Thorns", "Creatures that attack it take 1 damage."],
	"flying": ["Flying", "Creatures that cannot fly and are not ranged deal only 1 damage to it."],
	"stealth": ["Stealth", "Enemy cards cannot target it on the round it is played."],
	"regenerate": ["Regenerate", "The first time it would die, it stays at 1 health."],
	"sturdy": ["Sturdy", "Takes 1 less damage from creatures' attacks."],
	"chill": ["Chill", "What it hits has 2 less attack next round."],
	"pierce": ["Pierce", "Its attacks go through wards, Sturdy and Flying."],
	"enrage": ["Enrage", "+2 attack while it is damaged."]}
## The mark each keyword has on the table, beside the creature.
const KW_ICON := {"guard": "shield", "swift": "boot", "flying": "feather", "trample": "g_feet_4", "stealth": "jet", "lifelink": "heart", "thorns": "flint", "sturdy": "stone", "chill": "el_frost", "pierce": "w_dagger_3", "enrage": "crit", "regenerate": "egg"}
const KW_ORDER := ["guard", "swift", "flying", "trample", "stealth", "lifelink", "thorns", "sturdy", "chill", "pierce", "enrage", "regenerate"]
## 0.91.0: triggered and lasting abilities: [short label, text]. %d is the creature's number for it (ABIL's third field).
const TRIG := {
	"rally": ["Rally", "Rally: allies next to it have +%d attack."],
	"rally_all": ["Rally", "Allies have +%d attack."],
	"pack": ["Pack", "Pack: +%d attack for each ally."],
	"center_atk": ["Center", "In the center lane: +%d attack."],
	"spell_grow": ["Spellfed", "+%d attack this round for each spell you cast."],
	"feast": ["Feast", "When it kills a creature: +%d attack and +%d health."],
	"hit_steal": ["Sap", "Sap: steals %d attack from what it hits."],
	"surge": ["Surge", "Deals %d more damage to your opponent."],
	"scavenge": ["Scavenge", "When an ally dies: +%d attack."],
	"prism": ["Prism", "Your first spell each round costs %d less."],
	"play_draw": ["On play", "When played: draw a card."],
	"play_heal": ["On play", "When played: you heal %d."],
	"play_ping": ["On play", "When played: deal %d to the creature facing it."],
	"play_zap": ["On play", "When played: deal %d to every enemy creature."],
	"play_stun": ["On play", "When played: stun the creature facing it."],
	"play_bounce": ["On play", "When played: return the creature facing it to hand if it costs %d or less."],
	"play_ward": ["On play", "When played: the allies next to it gain a ward."],
	"play_spirit": ["On play", "When played: gain %d spirit."],
	"play_grow_allies": ["On play", "When played: your other creatures gain +%d health."],
	"play_weaken": ["On play", "When played: the creature facing it has %d less attack."],
	"play_kill": ["On play", "When played: destroy the creature facing it if it costs %d or less."],
	"breath_dmg": ["On death", "When it dies: deal %d to the creature facing it."],
	"breath_heal": ["On death", "When it dies: you heal %d."],
	"breath_draw": ["On death", "When it dies: draw a card."],
	"breath_spirit": ["On death", "When it dies: gain %d spirit."],
	"breath_allies": ["On death", "When it dies: your other creatures gain +%d attack."],
	"breath_return": ["On death", "When it dies: it goes back to your hand, once."],
	"play_poison": ["On play", "When played: poison the creature facing it."],
	"end_heal": ["End of round", "End of round: it heals %d."],
	"end_grow": ["End of round", "End of round: it gains +%d health."],
	"end_atk": ["End of round", "End of round: it gains +%d attack."],
	"end_zap": ["End of round", "End of round: deal %d to the creature facing it."],
	"end_ward": ["End of round", "End of round: it gains a ward."],
	"end_heal_me": ["End of round", "End of round: you heal %d."]}
## 0.91.0: what each creature does in the Ring beyond its move: [keywords, trigger, its number, a move of its own (for the old leapers)].
## Chosen by species from its element, tier and what it is: fire burns, frost chills, nature grows and heals, storm zaps, shadow drains,
## crystal shields, earth guards, water sends things back. The weaker tiers get one thing; the bosses two or three.
const ABIL := {
	"meadow_hopper": ["swift", "", 0], "thistle_boar": ["trample", "", 0], "clover_stag": ["", "rally", 2], "dew_slime": ["", "play_heal", 2],
	"bramble_hen": ["guard", "", 0], "burrow_fox": ["", "play_draw", 0], "honey_beetle": ["", "play_heal", 3], "pasture_ram": ["enrage", "", 0],
	"moss_wolf": ["", "feast", 1, "bite"], "capling": ["", "breath_heal", 2], "bark_stumpkin": ["sturdy", "end_heal", 1], "hollow_owl": ["flying", "", 0],
	"thorn_spider": ["", "play_stun", 0], "fern_raptor": ["stealth,trample", "", 0, "charge"], "elder_bear": ["guard,enrage", "", 0], "gloom_bat": ["lifelink", "", 0],
	"dune_scorpion": ["stealth,pierce", "", 0], "sand_skink": ["", "breath_draw", 0], "prickle_walker": ["thorns", "", 0], "sun_cobra": ["", "play_ping", 2],
	"dust_jackal": ["", "pack", 1], "dune_strider": ["swift", "surge", 1], "dome_tortoise": ["sturdy", "", 0], "sandstone_golem": ["guard,sturdy", "", 0],
	"snow_hare": ["stealth", "", 0], "frost_lynx": ["trample", "", 0, "bite"], "tusk_seal": ["guard,thorns", "", 0], "ice_golem": ["chill", "breath_dmg", 2],
	"woolly_yak": ["trample,sturdy", "", 0], "rime_wisp": ["chill", "", 0], "snowcap_penguin": ["swift", "", 0], "winter_elk": ["chill,trample", "", 0],
	"bog_toad": ["", "play_bounce", 3, "spit"], "mire_slime": ["regenerate", "", 0], "reed_heron": ["pierce,swift", "", 0], "marsh_snapper": ["sturdy", "", 0],
	"mud_eel": ["thorns", "", 0], "lantern_jelly": ["", "end_zap", 1], "bloom_shambler": ["", "play_grow_allies", 2], "fen_croc": ["trample", "feast", 1],
	"cinder_imp": ["", "play_ping", 1], "magma_slime": ["", "breath_dmg", 2], "ash_hound": ["swift", "", 0], "ember_salamander": ["regenerate", "", 0],
	"lava_golem": ["thorns", "breath_dmg", 3], "soot_bat": ["flying", "", 0], "furnace_beetle": ["thorns,sturdy", "", 0], "ember_drake": ["flying", "play_zap", 1],
	"shard_lizard": ["", "end_atk", 1], "prism_moth": ["", "play_ward", 0], "crystal_golem": ["sturdy", "end_ward", 0], "geode_crab": ["sturdy", "breath_draw", 0],
	"glimmer_wisp": ["", "prism", 1], "quartz_ram": ["trample", "", 0], "star_stag": ["stealth", "rally", 1], "gem_serpent": ["", "hit_steal", 1, "burst"],
	"tide_crab": ["sturdy", "", 0], "salt_gull": ["flying", "", 0], "shore_seal": ["", "pack", 1], "reef_jelly": ["thorns", "", 0],
	"tidepool_snail": ["sturdy", "end_heal", 1], "surf_otter": ["", "feast", 1], "sea_serpent": ["", "play_bounce", 4], "harbor_pelican": ["", "play_draw", 0],
	"leaf_hare": ["stealth", "", 0], "acorn_squirrel": ["", "breath_spirit", 2], "maple_stag": ["trample", "end_heal", 1], "harvest_boar": ["", "play_spirit", 1],
	"gourd_golem": ["guard", "breath_allies", 2], "ember_owl": ["", "surge", 1], "thorn_fox": ["thorns", "", 0, "bite"], "scarecrow": ["guard", "scavenge", 1],
	"glow_capling": ["", "end_heal_me", 2], "spore_slime": ["", "play_poison", 0], "mycelid": ["", "play_weaken", 2], "puff_moth": ["flying", "", 0],
	"rot_toad": ["stealth", "", 0], "stalker_spider": ["stealth", "feast", 1, "sting"], "shelf_tortoise": ["guard", "end_heal", 1], "elder_morel": ["regenerate", "play_grow_allies", 3],
	"steppe_runner": ["swift", "", 0], "prairie_pup": ["guard", "", 0], "thunder_ram": ["trample", "surge", 1], "grass_viper": ["stealth,swift", "", 0, "sting"],
	"storm_hawk": ["flying", "", 0], "plains_bison": ["trample", "pack", 1], "dust_devil": ["enrage", "", 0], "stone_sentinel": ["guard,sturdy", "end_zap", 2],
	"bone_beetle": ["", "scavenge", 1], "carrion_bird": ["flying", "breath_heal", 1], "laughing_hyena": ["", "pack", 1], "clay_lizard": ["enrage", "", 0],
	"rib_stalker": ["lifelink", "feast", 1, "bite"], "tar_slime": ["", "hit_steal", 1], "mesa_ram": ["trample", "center_atk", 1], "bone_colossus": ["guard", "scavenge", 2],
	"cave_bat": ["lifelink", "", 0], "ore_crawler": ["pierce", "", 0], "blind_newt": ["regenerate", "", 0], "stalag_crab": ["stealth,sturdy", "", 0],
	"gloom_slime": ["", "breath_spirit", 2], "tunnel_worm": ["trample", "play_stun", 0], "rust_knight": ["guard,regenerate", "", 0], "tomb_scarab": ["", "scavenge", 1],
	"candle_wisp": ["", "breath_return", 0], "mimic": ["stealth", "play_draw", 0], "gargoyle": ["flying,sturdy", "", 0, "slam"], "archive_serpent": ["", "spell_grow", 1],
	"boss_broodmother": ["lifelink", "end_zap", 2, "sting"], "boss_king_slime": ["regenerate", "breath_return", 0], "boss_iron_warden": ["guard,thorns", "end_heal", 2], "boss_wyrm": ["flying", "play_zap", 1],
	"boss_lich_owl": ["flying", "play_draw", 0], "boss_hollow_stag": ["trample", "rally_all", 1], "boss_desert": ["guard,sturdy", "center_atk", 2], "boss_tundra": ["chill,sturdy", "end_grow", 1],
	"boss_swamp": ["stealth,trample", "feast", 2], "boss_volcanic": ["enrage,trample", "breath_dmg", 2], "boss_crystal": ["pierce", "prism", 2], "boss_coast": ["lifelink", "play_bounce", 4],
	"boss_autumn": ["guard", "breath_allies", 2], "boss_fungal": ["regenerate", "end_heal_me", 3], "boss_steppe": ["swift,trample", "surge", 2], "boss_barrens": ["lifelink", "scavenge", 2],
	"boss_final": ["pierce", "play_kill", 4]}

static func ability(sp: String) -> Array:
	## [keywords, trigger, n, move] for a species: a species with no row of its own (one added later) gets a plain one by its element.
	var a: Array = ABIL.get(sp, [])
	if a.is_empty():
		var el := String(DB.species[sp].element) if DB.species.has(sp) else "earth"
		a = {"fire": ["", "play_ping", 1], "frost": ["chill", "", 0], "nature": ["", "end_heal", 1], "storm": ["", "surge", 1], "water": ["", "play_heal", 1], "shadow": ["stealth", "", 0], "crystal": ["", "play_ward", 0]}.get(el, ["sturdy", "", 0])
	return [Array(String(a[0]).split(",", false)), String(a[1]), int(a[2]), String(a[3]) if a.size() > 3 else ""]

static func trig_text(tr: String, n: int) -> String:
	if tr == "" or not TRIG.has(tr): return ""
	return String(TRIG[tr][1]).replace("%d", str(n))
static func kw_names(kws: Array) -> String:
	var out := []
	for k in KW_ORDER:
		if kws.has(k): out.append(String(KW[k][0]))
	return ", ".join(out)
static func rules_text(st: Dictionary) -> String:
	## Its keywords and ability as one line of plain words: "Guard, Sturdy. End of round: it heals 1."
	var k := kw_names(st.get("kw", [])); var t := trig_text(String(st.get("tr", "")), int(st.get("tn", 0)))
	return (k + "." if k != "" else "") + (" " if k != "" and t != "" else "") + t
static func short_label(st: Dictionary) -> String:
	## A word or two for the small card in the hand: its first keyword, or what kind of ability it has.
	var kws: Array = st.get("kw", [])
	for k in KW_ORDER:
		if kws.has(k): return String(KW[k][0])
	return String(TRIG[st.tr][0]) if TRIG.has(String(st.get("tr", ""))) else ""
static func glossary(kws: Array) -> Array:
	## "Guard: Rival creatures that would hit you hit it instead." for each keyword it has.
	var out := []
	for k in KW_ORDER:
		if kws.has(k): out.append("%s: %s" % [KW[k][0], KW[k][1]])
	return out

static func stats(card: Dictionary) -> Dictionary:
	var s = DB.species[card.sp]; var v := int(card.v); var hm := 1.0; var am := 1.0; var sm := 1.0
	for m in card.mods:
		var d: Dictionary = DB.MODS[m]; hm *= float(d.get("hp", 1.0)); am *= float(d.get("atk", 1.0)); sm *= float(d.get("spd", 1.0))
		if d.has("def"): hm *= 1.2
	var tier: int = clampi(int(s.tier), 1, 6)
	var grade := 1.0 + (0.1 if String(card.get("grade", "living")) == "pedigree" else 0.0)
	var hp_raw = [0, 3.0, 4.0, 6.0, 7.0, 9.0, 11.0][tier] * (1.0 + 0.12 * v) * hm * grade
	var atk_raw = [0, 1.0, 1.8, 2.2, 3.0, 3.8, 4.6][tier] * (1.0 + 0.10 * v) * am
	var ab := ability(String(card.sp)); var pat := String(s.attack) if String(ab[3]) == "" else String(ab[3])
	if not MOVE.has(pat): pat = "bite"                                    # 0.91.0: a move the Ring no longer has (Leap) strikes plainly
	return {"hp": clampi(int(round(hp_raw)), 1, 18), "atk": clampi(int(round(atk_raw)), 1, 8) + (1 if pat == "bite" else 0), "spd": int(round(float(s.spd) * sm)), "cost": tier, "pat": pat, "el": String(s.element), "name": G.inst_name(card),      # 0.91.0: the bosses cost 6 (was 5)
		"kw": ab[0], "tr": ab[1], "tn": ab[2]}

const DECK := 20                # cards to a deck: creatures, spells and utility together
const COPIES := 2               # 1.6.0: two of any card in a deck (it was one), a spell by name, a creature by kind whatever its rarity
const HAND_MAX := 7
## Spell cards are used once and gone. Utility cards stay on your side of the table for the rest of the match (one of each at a time), or
## give you cards and spirit. kind: "spell" or "utility". on: what it is aimed at ("foe" a rival creature, "own" one of yours, "" nothing).
## op and n say what it does (see cast). Stronger cards cost more spirit. 0.91.0: re-costed for banked spirit (two a round): most cards
## that cost 3 or more cost one or two less, so that a round's income still buys a real play.
const SPELLS := {
	"spark": {"name": "Spark", "kind": "spell", "cost": 1, "on": "foe", "op": "dmg", "n": 2, "text": "Deal 2 damage to a creature."},
	"firebolt": {"name": "Firebolt", "kind": "spell", "cost": 2, "on": "foe", "op": "dmg", "n": 3, "text": "Deal 3 damage to a creature."},
	"fireball": {"name": "Fireball", "kind": "spell", "cost": 3, "on": "foe", "op": "blast", "n": 5, "text": "Deal 5 damage to a creature and 1 to those next to it."},
	"banish": {"name": "Banish", "kind": "spell", "cost": 5, "on": "foe", "op": "kill", "n": 99, "text": "Destroy a creature."},
	"cull": {"name": "Cull", "kind": "spell", "cost": 2, "on": "foe", "op": "kill", "n": 3, "text": "Destroy a creature with 3 health or less."},
	"storm": {"name": "Hailstorm", "kind": "spell", "cost": 3, "on": "", "op": "dmg_all", "n": 2, "text": "Deal 2 damage to every enemy creature."},
	"dart": {"name": "Dart", "kind": "spell", "cost": 2, "on": "", "op": "face", "n": 3, "text": "Deal 3 damage to your opponent."},
	"meteor": {"name": "Meteor", "kind": "spell", "cost": 5, "on": "", "op": "face", "n": 6, "text": "Deal 6 damage to your opponent."},
	"snare": {"name": "Snare", "kind": "spell", "cost": 1, "on": "foe", "op": "stun", "n": 1, "text": "Stun a creature. It misses its next attack."},
	"venom": {"name": "Venom", "kind": "spell", "cost": 1, "on": "foe", "op": "venom", "n": 1, "text": "Deal 1 damage to a creature and poison it for 1 more each round."},
	"wither": {"name": "Wither", "kind": "spell", "cost": 2, "on": "foe", "op": "atk", "n": -2, "text": "Give a creature -2 attack for the match."},
	"gust": {"name": "Gust", "kind": "spell", "cost": 3, "on": "foe", "op": "bounce", "n": 1, "text": "Return an enemy creature to its owner's hand. Draw a card."},
	"mend": {"name": "Mend", "kind": "spell", "cost": 1, "on": "own", "op": "heal", "n": 3, "text": "Heal one of your creatures by 3."},
	"whet": {"name": "Whetstone", "kind": "spell", "cost": 1, "on": "own", "op": "atk", "n": 2, "text": "Give one of your creatures +2 attack for the match."},
	"fury": {"name": "Fury", "kind": "spell", "cost": 2, "on": "own", "op": "atk", "n": 3, "text": "Give one of your creatures +3 attack for the match."},
	"bark": {"name": "Barkskin", "kind": "spell", "cost": 1, "on": "own", "op": "hp", "n": 3, "text": "One of your creatures gains 3 health."},
	"ward": {"name": "Ward", "kind": "spell", "cost": 1, "on": "own", "op": "shield", "n": 1, "text": "Protect one of your creatures from the next damage it would take."},
	"quicken": {"name": "Quicken", "kind": "spell", "cost": 0, "on": "own", "op": "haste", "n": 1, "text": "One of your creatures attacks first this round."},
	"frenzy": {"name": "Frenzy", "kind": "spell", "cost": 2, "on": "own", "op": "twice", "n": 1, "text": "One of your creatures attacks twice this round."},
	"recall": {"name": "Recall", "kind": "spell", "cost": 0, "on": "own", "op": "bounce", "n": 1, "text": "Return one of your creatures to your hand, fully healed."},
	"tonic": {"name": "Tonic", "kind": "spell", "cost": 1, "on": "", "op": "heal_me", "n": 3, "text": "You heal 3."},
	"feast": {"name": "Banquet", "kind": "spell", "cost": 3, "on": "", "op": "heal_me", "n": 6, "draw": 1, "text": "You heal 6. Draw a card."},
	"insight": {"name": "Insight", "kind": "utility", "cost": 2, "on": "", "op": "draw", "n": 2, "text": "Draw 2 cards."},
	"study": {"name": "Deep Study", "kind": "utility", "cost": 3, "on": "", "op": "draw", "n": 3, "text": "Draw 3 cards."},
	"kindle": {"name": "Kindle", "kind": "utility", "cost": 1, "on": "", "op": "spirit", "n": 1, "later": true, "text": "Next round you gain 1 more spirit. Draw a card."},
	"wellspring": {"name": "Wellspring", "kind": "utility", "cost": 3, "on": "", "op": "aura", "n": 1, "text": "Stays in play. You gain 1 more spirit every round. Draw a card."},
	"war_drum": {"name": "War Drum", "kind": "utility", "cost": 3, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your creatures have +1 attack."},
	"spring": {"name": "Healing Spring", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your creatures heal 1 every round."},
	"spikes": {"name": "Spike Pit", "kind": "utility", "cost": 1, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Enemy creatures take 1 damage when played."},
	"lantern": {"name": "Scholar's Lantern", "kind": "utility", "cost": 3, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Draw 1 more card every round."},
	"bulwark": {"name": "Bulwark", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. You take 1 less damage from every attack."},
	"focus": {"name": "Focus Stone", "kind": "utility", "cost": 0, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your damage spells deal 1 more damage."},
	# ---- 0.59.0: thirty-four more. New kinds: a TRAP lies face down until the rival sets it off; GEAR is worn by one of your creatures until it falls;
	# a FIELD changes the rules for both players until another field replaces it. Some cards cost health, a creature, or next round's spirit.
	"zap": {"name": "Zap", "kind": "spell", "cost": 1, "on": "foe", "op": "ping", "n": 1, "text": "Deal 1 damage to a creature. Draw a card."},
	"siphon": {"name": "Siphon", "kind": "spell", "cost": 2, "on": "foe", "op": "drain", "n": 3, "text": "Deal 3 damage to a creature. You heal 2."},
	"smite": {"name": "Smite", "kind": "spell", "cost": 4, "on": "foe", "op": "dmg", "n": 7, "text": "Deal 7 damage to a creature."},
	"chain": {"name": "Chain Lightning", "kind": "spell", "cost": 4, "on": "foe", "op": "chain", "n": 3, "text": "Deal 3 damage to a creature, 2 to another and 1 to a third."},
	"inferno": {"name": "Inferno", "kind": "spell", "cost": 6, "on": "", "op": "dmg_all", "n": 4, "text": "Deal 4 damage to every enemy creature."},
	"crescendo": {"name": "Crescendo", "kind": "spell", "cost": 2, "on": "foe", "op": "combo", "n": 2, "text": "Deal 2 damage to a creature, +2 for each spell you cast earlier this round."},
	"execute": {"name": "Execute", "kind": "spell", "cost": 3, "on": "foe", "op": "kill", "n": 6, "text": "Destroy a creature with 6 health or less."},
	"plague": {"name": "Plague", "kind": "spell", "cost": 3, "on": "", "op": "poison_all", "n": 1, "text": "Deal 1 damage to every enemy creature and poison them all."},
	"frost_nova": {"name": "Frost Nova", "kind": "spell", "cost": 4, "on": "", "op": "stun_all", "n": 1, "text": "Stun every enemy creature."},
	"rally_cry": {"name": "Rally Cry", "kind": "spell", "cost": 2, "on": "", "op": "atk_round", "n": 2, "text": "Your creatures have +2 attack this round."},
	"stoneskin": {"name": "Stoneskin", "kind": "spell", "cost": 2, "on": "own", "op": "hp", "n": 6, "text": "One of your creatures gains 6 health."},
	"mass_mend": {"name": "Mass Mend", "kind": "spell", "cost": 2, "on": "", "op": "heal_all", "n": 2, "text": "Heal each of your creatures by 2."},
	"cleanse": {"name": "Cleanse", "kind": "spell", "cost": 0, "on": "own", "op": "cleanse", "n": 1, "text": "Cure your creature of poison, stun, chill and lost attack. Heal it by 1."},
	"second_wind": {"name": "Second Wind", "kind": "spell", "cost": 1, "on": "", "op": "revive", "n": 1, "text": "Return your most recently killed creature to your hand."},
	"bargain": {"name": "Bargain", "kind": "utility", "cost": 0, "on": "", "op": "pact", "n": 1, "lose": 1, "text": "Draw 1 card. You lose 1 health."},
	"soul_pact": {"name": "Soul Pact", "kind": "utility", "cost": 1, "on": "", "op": "pact", "n": 3, "lose": 3, "text": "Draw 3 cards. You lose 3 health."},
	"offering": {"name": "Offering", "kind": "utility", "cost": 1, "on": "own", "op": "sacrifice", "n": 2, "spirit": 1, "text": "Sacrifice one of your creatures. Draw 2 cards and gain 1 spirit."},
	"overcharge": {"name": "Overcharge", "kind": "utility", "cost": 0, "on": "", "op": "surge", "n": 2, "debt": 2, "text": "Gain 2 spirit and draw a card. Next round you gain 2 less."},
	"dispel": {"name": "Dispel", "kind": "spell", "cost": 1, "on": "", "op": "dispel", "n": 1, "text": "Destroy your opponent's traps and newest utility card. Remove the field."},
	"armory": {"name": "Armory", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Creatures you play start with a ward."},
	"bone_altar": {"name": "Bone Altar", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. When one of your creatures dies, your opponent takes 1 damage."},
	"toll_gate": {"name": "Toll Gate", "kind": "utility", "cost": 1, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your opponent's spell, trap, gear and field cards cost 1 more."},
	"snap_trap": {"name": "Snap Trap", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 3, "text": "The next creature your opponent plays takes 3 damage."},
	"hush": {"name": "Hush", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next spell your opponent casts does nothing."},
	"vengeance": {"name": "Vengeance", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 3, "text": "The next time one of your creatures dies, your opponent takes 3 damage."},
	"pitfall": {"name": "Pitfall", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 2, "text": "The next creature to hit you directly takes 2 damage and is stunned."},
	"thorn_mail": {"name": "Thorn Mail", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It gains 2 health and has Thorns."},
	"lifeline": {"name": "Lifeline", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Regenerate: the first time it would die, it stays at 1 health."},
	"twin_fang": {"name": "Twin Fang", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "Each time it attacks, your opponent also takes 1 damage."},
	"banner": {"name": "Banner", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It and the creatures next to it have +1 attack."},
	"full_moon": {"name": "Full Moon", "kind": "field", "cost": 1, "on": "", "op": "field", "n": 1, "text": "Every creature has +1 attack. Draw a card."},
	"drought": {"name": "Drought", "kind": "field", "cost": 1, "on": "", "op": "field", "n": 1, "text": "Nothing can heal, neither creatures nor players."},
	"fog": {"name": "Fog", "kind": "field", "cost": 2, "on": "", "op": "field", "n": 1, "text": "Spell cards cannot target creatures."},
	# ---- 0.91.0: fifty more. Stat boosts that last or do not, for one creature, a lane or the next creature; cards that spend a creature's
	# health, attack or life for something else; lane swaps, copies, silences and counters; card flow; cards that count spells, elements or rarity.
	"adrenaline": {"name": "Adrenaline", "kind": "spell", "cost": 1, "on": "own", "op": "atk_temp", "n": 3, "text": "One of your creatures has +3 attack this round."},
	"wild_growth": {"name": "Wild Growth", "kind": "spell", "cost": 1, "on": "own", "op": "grow", "n": 1, "text": "One of your creatures gains +1 attack and +1 health."},
	"overgrowth": {"name": "Overgrowth", "kind": "spell", "cost": 4, "on": "own", "op": "grow", "n": 3, "text": "One of your creatures gains +3 attack and +3 health."},
	"verdant_surge": {"name": "Verdant Surge", "kind": "spell", "cost": 2, "on": "", "op": "grow_all", "n": 1, "text": "Each of your creatures gains +1 attack and +1 health."},
	"hallow": {"name": "Hallowed Lane", "kind": "utility", "cost": 2, "on": "own", "op": "lane_mark", "n": 1, "text": "Bless its lane: your creature there has +1 attack and takes 1 less damage."},
	"summoning_circle": {"name": "Summoning Circle", "kind": "utility", "cost": 2, "on": "", "op": "prep", "n": 2, "text": "The next creature you play has +2 attack and +2 health."},
	"vigor_totem": {"name": "Totem of Vigor", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 2, "text": "Stays in play. Creatures you play start with +2 health."},
	"kin_fury": {"name": "Kindred Fury", "kind": "spell", "cost": 1, "on": "own", "op": "kin_atk", "n": 1, "text": "Your creature gains +1 attack, plus 1 for each ally of its element."},
	"pack_unity": {"name": "Pack Unity", "kind": "spell", "cost": 1, "on": "", "op": "kin_rally", "n": 2, "text": "This round, your creatures that share an element have +2 attack."},
	"blood_price": {"name": "Blood Price", "kind": "spell", "cost": 1, "on": "own", "op": "hp_hit", "n": 3, "lose": 2, "text": "Your creature loses 2 health and deals 3 damage to the creature facing it."},
	"last_charge": {"name": "Last Charge", "kind": "spell", "cost": 1, "on": "own", "op": "sac_hit", "n": 1, "text": "Sacrifice your creature. It deals its health as damage to the creature facing it."},
	"meditate": {"name": "Meditate", "kind": "utility", "cost": 1, "on": "own", "op": "atk_draw", "n": 3, "text": "Your creature loses all its attack. Draw a card for each point lost, up to 3."},
	"spirit_tap": {"name": "Spirit Tap", "kind": "utility", "cost": 0, "on": "own", "op": "atk_spirit", "n": 2, "text": "Give your creature -1 attack for the match. Gain 2 spirit."},
	"shield_wall": {"name": "Shield Wall", "kind": "spell", "cost": 1, "on": "own", "op": "exhaust_ward", "n": 1, "text": "Your creature skips its next attack. Your other creatures gain a ward."},
	"devour": {"name": "Devour", "kind": "spell", "cost": 2, "on": "own", "op": "devour", "n": 1, "text": "Sacrifice your creature. Your strongest creature gains its attack and health."},
	"bone_armor": {"name": "Bone Armor", "kind": "spell", "cost": 1, "on": "own", "op": "hp_ward", "n": 2, "text": "Your creature loses 2 health. It and the allies next to it gain a ward."},
	"life_for_life": {"name": "Life for Life", "kind": "spell", "cost": 0, "on": "own", "op": "sac_heal", "n": 1, "text": "Sacrifice your creature. You heal by the health it had. Draw a card."},
	"blood_rite": {"name": "Blood Rite", "kind": "spell", "cost": 0, "on": "own", "op": "pay_atk", "n": 2, "lose": 2, "text": "You lose 2 health. One of your creatures gains +2 attack."},
	"overexert": {"name": "Overexert", "kind": "spell", "cost": 1, "on": "own", "op": "overexert", "n": 1, "text": "Your creature attacks twice this round, then skips its next attack."},
	"bog_trap": {"name": "Bog Trap", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next creature your opponent plays is stunned."},
	"counter_charm": {"name": "Counter Charm", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next utility card your opponent plays does nothing."},
	"sidestep": {"name": "Sidestep", "kind": "spell", "cost": 0, "on": "own", "op": "shift", "n": 1, "text": "Move your creature one lane over, swapping places if needed."},
	"shove": {"name": "Shove", "kind": "spell", "cost": 1, "on": "foe", "op": "shift", "n": 1, "text": "Move an enemy creature one lane over, swapping places if needed."},
	"tidal_wave": {"name": "Tidal Wave", "kind": "spell", "cost": 3, "on": "", "op": "bounce_weak", "n": 3, "text": "Return every enemy creature with 3 health or less to its owner's hand."},
	"mirror_image": {"name": "Mirror Image", "kind": "spell", "cost": 2, "on": "own", "op": "clone", "n": 1, "text": "Copy your creature into an empty lane. The copy has 1 health."},
	"doppelganger": {"name": "Doppelganger", "kind": "spell", "cost": 4, "on": "foe", "op": "clone_foe", "n": 1, "text": "Copy an enemy creature into one of your empty lanes, at half health."},
	"steal_strength": {"name": "Steal Strength", "kind": "spell", "cost": 2, "on": "foe", "op": "steal_atk", "n": 2, "text": "This round, an enemy creature loses 2 attack and yours facing it gains 2."},
	"silence": {"name": "Silence", "kind": "spell", "cost": 1, "on": "foe", "op": "silence", "n": 1, "text": "A creature loses its keywords and ability for the match."},
	"weary": {"name": "Weary", "kind": "spell", "cost": 2, "on": "foe", "op": "stun2", "n": 2, "text": "An enemy creature misses its next two attacks."},
	"disarm": {"name": "Disarm", "kind": "spell", "cost": 0, "on": "foe", "op": "disarm", "n": 2, "text": "An enemy creature has 2 less attack this round."},
	"provoke": {"name": "Provoke", "kind": "spell", "cost": 1, "on": "own", "op": "give_kw", "kw": "guard", "n": 2, "text": "One of your creatures has Guard this round and gains 2 health."},
	"take_wing": {"name": "Take Wing", "kind": "spell", "cost": 0, "on": "own", "op": "give_kw", "kw": "flying", "n": 0, "text": "One of your creatures has Flying this round."},
	"vampiric": {"name": "Vampiric Kiss", "kind": "spell", "cost": 0, "on": "own", "op": "give_kw", "kw": "lifelink", "n": 0, "text": "One of your creatures has Lifelink this round."},
	"stampede": {"name": "Stampede", "kind": "spell", "cost": 2, "on": "", "op": "stampede", "n": 2, "text": "Your creatures gain Trample and +2 attack this round."},
	"hex": {"name": "Hex", "kind": "spell", "cost": 3, "on": "foe", "op": "hex", "n": 1, "text": "An enemy creature loses its keywords and ability and has 1 attack."},
	"shatter": {"name": "Shatter", "kind": "spell", "cost": 1, "on": "foe", "op": "shatter", "n": 2, "text": "Destroy a creature's ward and gear, then deal 2 damage to it."},
	"earthquake": {"name": "Earthquake", "kind": "spell", "cost": 3, "on": "", "op": "quake", "n": 3, "text": "Deal 3 damage to every creature without Flying, including yours."},
	"rummage": {"name": "Rummage", "kind": "utility", "cost": 0, "on": "", "op": "rummage", "n": 2, "text": "Discard the first card in your hand. Draw 2 cards."},
	"kindred_call": {"name": "Kindred Call", "kind": "utility", "cost": 1, "on": "own", "op": "tutor_el", "n": 1, "text": "Draw a creature of its element from your deck, or any card if there are none."},
	"arcane_search": {"name": "Arcane Search", "kind": "utility", "cost": 1, "on": "", "op": "tutor_spell", "n": 1, "text": "Draw the first spell or utility card in your deck, or any card if there are none."},
	"exhume": {"name": "Exhume", "kind": "spell", "cost": 4, "on": "", "op": "reanimate", "n": 1, "text": "Your best dead creature returns to an empty lane, at half health."},
	"return_to_earth": {"name": "Return to Earth", "kind": "utility", "cost": 1, "on": "", "op": "recycle", "n": 1, "text": "Shuffle your dead creatures back into your deck. Draw a card."},
	"scavenge": {"name": "Gather the Fallen", "kind": "utility", "cost": 2, "on": "", "op": "grave_draw", "n": 3, "text": "Draw a card for each of your creatures that has died, up to 3."},
	"arcane_echo": {"name": "Arcane Echo", "kind": "utility", "cost": 1, "on": "", "op": "combo_draw", "n": 1, "text": "Draw a card, and 1 more for each spell you cast earlier this round."},
	"momentum": {"name": "Momentum", "kind": "utility", "cost": 1, "on": "", "op": "combo_spirit", "n": 1, "text": "Gain 1 spirit, and 1 more for each spell you cast earlier this round."},
	"royal_decree": {"name": "Royal Decree", "kind": "spell", "cost": 3, "on": "own", "op": "rarity_buff", "n": 0, "text": "Your creature gains 1 attack and 1 health for each level of its rarity."},
	"heirloom": {"name": "Heirloom", "kind": "utility", "cost": 1, "on": "", "op": "rarity_draw", "n": 1, "text": "Draw a card, or 2 if you have an Epic or Mythic creature in play."},
	"prism_burst": {"name": "Prism Burst", "kind": "spell", "cost": 2, "on": "foe", "op": "el_dmg", "n": 1, "text": "Deal 1 damage to a creature, +1 per element among your creatures."},
	"ossuary_bell": {"name": "Ossuary Bell", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. When one of your creatures dies, gain 1 spirit."},
	"feather_cloak": {"name": "Feather Cloak", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Flying."},
	"war_harness": {"name": "War Harness", "kind": "gear", "cost": 2, "on": "own", "op": "equip", "n": 1, "text": "It has Trample and +1 attack."},
	"blood_charm": {"name": "Blood Charm", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Lifelink."},
	"tower_shield": {"name": "Tower Shield", "kind": "gear", "cost": 2, "on": "own", "op": "equip", "n": 1, "text": "It has Guard and +2 health."},
	"thunderstorm": {"name": "Thunderstorm", "kind": "field", "cost": 2, "on": "", "op": "field", "n": 1, "text": "At the end of each round, every creature takes 1 damage."},
	"blood_moon": {"name": "Blood Moon", "kind": "field", "cost": 2, "on": "", "op": "field", "n": 1, "text": "Every creature has Lifelink."}}
## What keyword each piece of gear gives the creature wearing it.
const GEAR_KW := {"feather_cloak": "flying", "war_harness": "trample", "blood_charm": "lifelink", "tower_shield": "guard"}
## How rare each spell or utility card is: 0 Common to 4 Mythic. Rarer cards are imbued less often, sell for more, and turn up in fewer decks.
const SPELL_RARITY := {"spark": 0, "venom": 0, "mend": 0, "whet": 0, "quicken": 0, "tonic": 0, "dart": 0, "bark": 0, "firebolt": 0, "snare": 0, "insight": 0, "zap": 0, "cleanse": 0, "bargain": 0,
	"ward": 1, "recall": 1, "kindle": 1, "cull": 1, "wither": 1, "gust": 1, "spikes": 1, "focus": 1, "siphon": 1, "rally_cry": 1, "stoneskin": 1, "mass_mend": 1, "offering": 1, "dispel": 1, "snap_trap": 1, "vengeance": 1, "thorn_mail": 1, "banner": 1, "full_moon": 1,
	"fury": 2, "fireball": 2, "storm": 2, "feast": 2, "study": 2, "wellspring": 2, "spring": 2, "lantern": 2, "bulwark": 2, "smite": 2, "chain": 2, "crescendo": 2, "execute": 2, "plague": 2, "soul_pact": 2, "overcharge": 2, "bone_altar": 2, "toll_gate": 2, "pitfall": 2, "twin_fang": 2, "drought": 2,
	"frenzy": 3, "war_drum": 3, "banish": 3, "frost_nova": 3, "armory": 3, "hush": 3, "lifeline": 3, "fog": 3,
	"meteor": 4, "inferno": 4, "second_wind": 4,
	# 0.91.0
	"adrenaline": 0, "wild_growth": 0, "summoning_circle": 0, "pack_unity": 0, "blood_price": 0, "spirit_tap": 0, "life_for_life": 0, "overexert": 0, "bog_trap": 0, "sidestep": 0, "silence": 0, "disarm": 0, "provoke": 0, "rummage": 0, "kindred_call": 0,
	"kin_fury": 1, "hallow": 1, "vigor_totem": 1, "last_charge": 1, "meditate": 1, "shield_wall": 1, "bone_armor": 1, "blood_rite": 1, "counter_charm": 1, "shove": 1, "steal_strength": 1, "weary": 1, "take_wing": 1, "vampiric": 1, "shatter": 1, "arcane_search": 1, "return_to_earth": 1, "heirloom": 1, "prism_burst": 1, "ossuary_bell": 1, "feather_cloak": 1, "tower_shield": 1,
	"overgrowth": 2, "verdant_surge": 2, "devour": 2, "mirror_image": 2, "stampede": 2, "hex": 2, "earthquake": 2, "scavenge": 2, "arcane_echo": 2, "momentum": 2, "royal_decree": 2, "war_harness": 2, "blood_charm": 2, "thunderstorm": 2,
	"tidal_wave": 3, "exhume": 3, "blood_moon": 3,
	"doppelganger": 4}
const TRAP_MAX := 2             # how many traps one player can have lying at once
static func rarity_of(id: String) -> int: return int(SPELL_RARITY.get(id, 0))
static func shown_order() -> Array:
	## Every spell and utility card in the order a list shows them: commonest first, and cheapest first within a rarity.
	var ids: Array = SPELL_ORDER.duplicate(); ids.sort_custom(func(a, b): return rarity_of(a) * 100 + int(SPELLS[a].cost) * 10 < rarity_of(b) * 100 + int(SPELLS[b].cost) * 10 or (rarity_of(a) * 100 + int(SPELLS[a].cost) * 10 == rarity_of(b) * 100 + int(SPELLS[b].cost) * 10 and SPELL_ORDER.find(a) < SPELL_ORDER.find(b)))
	return ids
const SPELL_ICON := {"spark": "el_storm", "firebolt": "el_fire", "fireball": "el_fire", "banish": "el_shadow", "cull": "w_dagger_3", "storm": "el_frost", "dart": "w_crossbow_1", "meteor": "star", "snare": "tether", "venom": "gel",
	"wither": "dust", "gust": "feather", "mend": "heart", "whet": "w_sword_2", "fury": "w_greatsword_3", "bark": "wood", "ward": "shield", "quicken": "boot", "frenzy": "crit", "recall": "paw", "tonic": "potion", "feast": "food",
	"zap": "el_storm", "siphon": "gel", "smite": "w_greatsword_5", "chain": "el_storm", "inferno": "el_fire", "crescendo": "star", "execute": "w_dagger_5", "plague": "sulphur", "frost_nova": "el_frost", "rally_cry": "w_sword_4",
	"stoneskin": "stone", "mass_mend": "heart", "cleanse": "salt", "second_wind": "egg", "bargain": "gold", "soul_pact": "jet", "offering": "meat", "overcharge": "starglass", "dispel": "soot", "armory": "g_body_5", "bone_altar": "shell",
	"toll_gate": "lock", "snap_trap": "tether", "hush": "feather", "vengeance": "w_dagger_2", "pitfall": "flint", "thorn_mail": "g_body_2", "lifeline": "g_charm_3", "twin_fang": "w_dagger_4", "banner": "hide", "full_moon": "moonsilver", "drought": "dust", "fog": "pop",
	"insight": "book", "study": "paper", "kindle": "mana", "wellspring": "essence", "war_drum": "hammer", "spring": "el_water", "spikes": "flint", "lantern": "gilt_leaf", "bulwark": "g_body_3", "focus": "crystal",
	"adrenaline": "crit", "wild_growth": "el_nature", "overgrowth": "wood", "verdant_surge": "el_nature", "hallow": "star", "summoning_circle": "essence", "vigor_totem": "heart", "kin_fury": "paw", "pack_unity": "paw",
	"blood_price": "meat", "last_charge": "w_sword_4", "meditate": "book", "spirit_tap": "mana", "shield_wall": "shield", "devour": "meat", "bone_armor": "shell", "life_for_life": "heart", "blood_rite": "jet", "overexert": "boot",
	"bog_trap": "gel", "counter_charm": "lock", "sidestep": "boot", "shove": "hammer", "tidal_wave": "el_water", "mirror_image": "crystal", "doppelganger": "starglass", "steal_strength": "w_dagger_3", "silence": "feather", "weary": "dust",
	"disarm": "w_dagger_2", "provoke": "shield", "take_wing": "feather", "vampiric": "gel", "stampede": "hide", "hex": "el_shadow", "shatter": "stone", "earthquake": "stone", "rummage": "bag", "kindred_call": "paw", "arcane_search": "book",
	"exhume": "egg", "return_to_earth": "el_earth", "scavenge": "shell", "arcane_echo": "pop", "momentum": "mana", "royal_decree": "gold", "heirloom": "g_charm_3", "prism_burst": "crystal", "ossuary_bell": "shell",
	"feather_cloak": "feather", "war_harness": "hide", "blood_charm": "g_charm_3", "tower_shield": "g_body_5", "thunderstorm": "el_storm", "blood_moon": "moonsilver"}
## The order cards are listed in. New cards are added at the END, so that a spare card's place in the list (which the Goods Rack remembers) never changes.
## 0.91.0: Stash (more spirit next round) meant nothing once spirit is banked; Spirit Tap takes its place in the list, and a Stash you own becomes one.
const SPELL_ORDER := ["spark", "venom", "mend", "whet", "quicken", "recall", "kindle", "firebolt", "dart", "snare", "bark", "ward", "tonic", "insight", "spikes", "focus",
	"cull", "wither", "gust", "fury", "wellspring", "spring", "lantern", "bulwark", "fireball", "storm", "frenzy", "feast", "study", "war_drum", "banish", "meteor",
	"zap", "cleanse", "bargain", "spirit_tap", "siphon", "rally_cry", "stoneskin", "mass_mend", "offering", "dispel", "snap_trap", "vengeance", "thorn_mail", "banner", "full_moon",
	"smite", "chain", "crescendo", "execute", "plague", "soul_pact", "overcharge", "bone_altar", "toll_gate", "pitfall", "twin_fang", "drought", "frost_nova", "armory", "hush", "lifeline", "fog", "inferno", "second_wind",
	"adrenaline", "wild_growth", "overgrowth", "verdant_surge", "hallow", "summoning_circle", "vigor_totem", "kin_fury", "pack_unity", "blood_price", "last_charge", "meditate", "shield_wall", "devour", "bone_armor",
	"life_for_life", "blood_rite", "overexert", "bog_trap", "counter_charm", "sidestep", "shove", "tidal_wave", "mirror_image", "doppelganger", "steal_strength", "silence", "weary", "disarm", "provoke", "take_wing",
	"vampiric", "stampede", "hex", "shatter", "earthquake", "rummage", "kindred_call", "arcane_search", "exhume", "return_to_earth", "scavenge", "arcane_echo", "momentum", "royal_decree", "heirloom", "prism_burst",
	"ossuary_bell", "feather_cloak", "war_harness", "blood_charm", "tower_shield", "thunderstorm", "blood_moon"]
## 0.91.0: cards that are no longer made, and what a copy you already own becomes.
const RETIRED := {"stash": "spirit_tap"}
static func fix_id(id: String) -> String:
	## The card an id stands for today: itself, what a retired card became, or "" if it was never a card.
	if SPELLS.has(id): return id
	return String(RETIRED.get(id, ""))
const STARTER := {}             # 0.60.0: nobody starts with spell or utility cards. (Until then: twelve Commons.)      # what every player is given to begin with: twelve cards

static func is_spell(card) -> bool: return card is Dictionary and card.has("spell")
static func spell_card(id: String) -> Dictionary: return {"spell": id}
static func cost_of(s: Dictionary, side: int, card: Dictionary) -> int:
	if not is_spell(card): return int(stats(card).cost)
	var c := int(SPELLS[card.spell].cost)
	if s.is_empty(): return c
	if int(s.chain[side]) == 0 and String(SPELLS[card.spell].kind) == "spell": c = maxi(0, c - _prism(s, side))      # 0.91.0: a creature with Prism makes the first spell of the round cheaper
	if has_aura(s, 1 - side, "toll_gate") and String(SPELLS[card.spell].kind) != "utility": c += 1
	return c
static func _prism(s: Dictionary, side: int) -> int:
	var n := 0
	for u in s.units[side]:
		if u != null and _tr(u) == "prism": n = maxi(n, int(u.tn))
	return n
static func has_aura(s: Dictionary, side: int, id: String) -> bool: return (s.aura[side] as Array).has(id)

# ------------------------------------------------------------------ 0.91.0: keywords and abilities on the table
static func has_kw(s: Dictionary, u, kw: String) -> bool:
	## Whether a creature on the table has that keyword now: its own (unless silenced), one a spell gave it, its gear's, or the field's.
	if u == null: return false
	if not bool(u.get("mute", false)) and ((u.kw as Array).has(kw) or (u.get("tmp", []) as Array).has(kw)): return true
	if String(GEAR_KW.get(String(u.get("gear", "")), "")) == kw: return true
	return kw == "lifelink" and not s.is_empty() and String(s.get("field", "")) == "blood_moon"
static func _tr(u) -> String: return "" if u == null or bool(u.get("mute", false)) else String(u.get("tr", ""))
static func kws_of(s: Dictionary, u) -> Array:
	var out := []
	for k in KW_ORDER:
		if has_kw(s, u, k): out.append(k)
	return out
static func ranged(u) -> bool: return String(u.st.pat) in ["spit", "volley"]

static func power(card: Dictionary) -> int:
	if is_spell(card): return 3 + 2 * int(SPELLS[card.spell].cost)
	var st := stats(card); return int(st.hp) + 2 * int(st.atk)

static func deck_power(deck: Array) -> int:
	var n := 0
	for c in deck: n += power(c)
	return n

static func spirit_for(round_: int) -> int: return mini(CAP, START_SPIRIT + INCOME * round_)      # 0.91.0: the most spirit a player can have in that round (they bank it)

static func new_game(deck_a: Array, deck_b: Array, seed_: int) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_
	var s := {"units": [[null, null, null], [null, null, null]], "hp": [HEALTH, HEALTH], "deck": [deck_a.duplicate(), deck_b.duplicate()], "hand": [[], []], "spirit": [START_SPIRIT, START_SPIRIT], "round": 0, "first": r.randi() % 2, "seed": seed_, "n": 0,
		"aura": [[], []], "gone": [0, 0], "trap": [[], []], "field": "", "chain": [0, 0], "next": [0, 0], "grave": [[], []], "notes": [], "mark": [[0, 0, 0], [0, 0, 0]], "prep": [0, 0]}
	for side in 2:
		var d: Array = s.deck[side]
		for i in range(d.size() - 1, 0, -1):
			var j := r.randi_range(0, i); var tmp = d[i]; d[i] = d[j]; d[j] = tmp
		for i in HAND - 1: _draw(s, side)
	begin_round(s); return s

static func _draw(s: Dictionary, side: int) -> void:
	if s.deck[side].is_empty() or s.hand[side].size() >= HAND_MAX: return
	s.hand[side].append(s.deck[side].pop_front())

static func gain(s: Dictionary, side: int, n: int) -> void:
	## 0.91.0: spirit gained, never past the cap.
	s.spirit[side] = clampi(int(s.spirit[side]) + n, 0, maxi(CAP, int(s.spirit[side])))

static func income(s: Dictionary, side: int) -> int: return INCOME + (1 if has_aura(s, side, "wellspring") else 0) + int(s.next[side])

static func begin_round(s: Dictionary) -> void:
	## A new round: each player gains two spirit and keeps what they had, up to ten (0.91.0); each draws a card, and what lasts from round
	## to round does its work.
	s.round = int(s.round) + 1; s.first = 1 - int(s.first)
	for side in 2:
		s.spirit[side] = clampi(int(s.spirit[side]) + income(s, side), 0, CAP); s.next[side] = 0; s.chain[side] = 0; _draw(s, side)
		if has_aura(s, side, "lantern"): _draw(s, side)
		for u in s.units[side]:
			if u == null: continue
			u.fresh = false; u.rally = 0; u.haste = false; u.twice = false; u.disarm = false; u.tmp = []
			if bool(u.get("tire", false)): u.tire = false; u.stun = true
			if int(u.chill) > 0: u.chill = int(u.chill) - 1
			if has_aura(s, side, "spring") and heals(s): u.hp = mini(int(u.max), int(u.hp) + 1)

static func heals(s: Dictionary) -> bool: return String(s.field) != "drought"
static func _say(s: Dictionary, side: int, text: String) -> void: (s.notes as Array).append({"side": side, "text": text, "at": (s.ev as Array).size() if s.has("ev") else -1})      # 0.88.0: "at" is how many fight events came before it, so the table can tell it at that strike
static func _spring(s: Dictionary, side: int, id: String) -> bool:
	## If `side` has that trap lying, it goes off: it is taken up and both players are told.
	if not (s.trap[side] as Array).has(id): return false
	(s.trap[side] as Array).erase(id); _say(s, side, "%s is triggered." % String(SPELLS[id].name)); return true

static func can_summon(s: Dictionary, side: int, hi: int, lane: int) -> String:
	## "" if the creature card can be played there, otherwise the reason in plain words.
	if hi < 0 or hi >= s.hand[side].size(): return "No such card"
	if is_spell(s.hand[side][hi]): return "That is not a creature"
	var st := stats(s.hand[side][hi])
	if int(st.cost) > int(s.spirit[side]): return "Costs %d spirit, but you have %d" % [st.cost, s.spirit[side]]
	if s.units[side][lane] != null: return "That lane is taken"
	return ""

static func _unit(s: Dictionary, card: Dictionary) -> Dictionary:
	var st := stats(card); s.n = int(s.n) + 1
	return {"card": card, "st": st, "hp": int(st.hp), "max": int(st.hp), "fresh": true, "stun": false, "brace": false, "poison": 0, "rally": 0, "id": int(s.n), "buff": 0, "shield": false, "chill": 0, "haste": false, "twice": false, "gear": "",
		"kw": (st.kw as Array).duplicate(), "tr": String(st.tr), "tn": int(st.tn), "mute": false, "regen": false, "tmp": [], "daze": 0, "tire": false, "disarm": false}

static func summon(s: Dictionary, side: int, hi: int, lane: int) -> bool:
	if can_summon(s, side, hi, lane) != "": return false
	var card: Dictionary = s.hand[side][hi]; var u := _unit(s, card)
	s.hand[side].remove_at(hi); s.spirit[side] = int(s.spirit[side]) - int(u.st.cost); s.units[side][lane] = u
	_arrive(s, side, lane, u)
	return true

static func _arrive(s: Dictionary, side: int, lane: int, u: Dictionary) -> void:
	## What happens as a creature takes its lane: what waits for it, then its own "When played".
	var foe := 1 - side
	if int(s.prep[side]) > 0: u.buff = int(u.buff) + int(s.prep[side]); u.max = int(u.max) + int(s.prep[side]); u.hp = int(u.hp) + int(s.prep[side]); s.prep[side] = 0      # Summoning Circle
	if has_aura(s, side, "vigor_totem"): u.max = int(u.max) + 2; u.hp = int(u.hp) + 2
	if has_aura(s, side, "armory"): u.shield = true
	if has_aura(s, foe, "spikes"): _hurt(s, side, lane, 1, [], [], "spell")
	if s.units[side][lane] != null and _spring(s, foe, "snap_trap"): _hurt(s, side, lane, int(SPELLS["snap_trap"].n), [], [], "spell")
	if s.units[side][lane] != null and _spring(s, foe, "bog_trap"): u.stun = true
	if s.units[side][lane] == null or int(s.units[side][lane].id) != int(u.id): return
	var n := int(u.tn); var tg = s.units[foe][lane]
	match _tr(u):
		"play_draw": _draw(s, side)
		"play_heal":
			if heals(s): s.hp[side] = int(s.hp[side]) + n
		"play_ping":
			if tg != null: _hurt(s, foe, lane, n, [], [side, lane], "trig")
		"play_zap":
			for l in LANES:
				if s.units[foe][l] != null: _hurt(s, foe, l, n, [], [side, lane], "trig")
		"play_stun":
			if tg != null: tg.stun = true
		"play_bounce":
			if tg != null and int(tg.st.cost) <= n and s.hand[foe].size() < HAND_MAX: _leave(s, foe, lane, true)
		"play_ward":
			for nb in [lane - 1, lane + 1]:
				if nb >= 0 and nb < LANES and s.units[side][nb] != null: s.units[side][nb].shield = true
		"play_spirit": gain(s, side, n)
		"play_grow_allies":
			for l in LANES:
				var v = s.units[side][l]
				if v != null and l != lane: v.max = int(v.max) + n; v.hp = int(v.hp) + n
		"play_weaken":
			if tg != null: tg.buff = int(tg.buff) - n
		"play_poison":
			if tg != null: tg.poison = 9
		"play_kill":
			if tg != null and int(tg.st.cost) <= n: tg.shield = false; _hurt(s, foe, lane, 999, [], [side, lane], "trig")

static func _leave(s: Dictionary, side: int, lane: int, to_hand: bool) -> void:
	## A creature leaves its lane without falling: back to its owner's hand (a copy made by a spell is simply gone).
	var u = s.units[side][lane]
	if u == null: return
	s.units[side][lane] = null
	if to_hand and not bool(u.card.get("token", false)) and s.hand[side].size() < HAND_MAX: s.hand[side].append(u.card)

static func targets(s: Dictionary, side: int, card: Dictionary) -> Array:
	## Where a spell or utility card can be aimed: [[side, lane], ...], or [[-1, -1]] for one that is aimed at nothing. Empty: it cannot be played now.
	var d: Dictionary = SPELLS[card.spell]; var out := []; var op := String(d.op)
	if String(d.on) == "":
		match op:
			"aura":
				if has_aura(s, side, String(card.spell)): return []
			"dmg_all", "poison_all", "stun_all":
				if not _any(s, 1 - side): return []
			"atk_round", "grow_all", "stampede", "kin_rally":
				if not _any(s, side): return []
			"heal_all":
				if not heals(s) or not (s.units[side] as Array).any(func(v): return v != null and int(v.hp) < int(v.max)): return []
			"revive", "recycle", "grave_draw":
				if (s.grave[side] as Array).is_empty(): return []
			"reanimate":
				if not (s.grave[side] as Array).any(func(c): return not is_spell(c)) or not (s.units[side] as Array).has(null): return []
			"bounce_weak":
				if not (s.units[1 - side] as Array).any(func(v): return v != null and int(v.hp) <= int(d.n)): return []
			"quake":
				var any_q := false
				for sd in 2:
					for v in s.units[sd]:
						if v != null and not has_kw(s, v, "flying"): any_q = true
				if not any_q: return []
			"dispel":
				if (s.trap[1 - side] as Array).is_empty() and (s.aura[1 - side] as Array).is_empty() and String(s.field) == "": return []
			"trap":
				if (s.trap[side] as Array).has(String(card.spell)) or (s.trap[side] as Array).size() >= TRAP_MAX: return []
			"field":
				if String(s.field) == String(card.spell): return []
		return [[-1, -1]]
	if String(s.field) == "fog" and String(d.kind) == "spell": return []     # Fog: no spell can pick a creature
	var ts := (1 - side) if String(d.on) == "foe" else side
	for l in LANES:
		var u = s.units[ts][l]
		if u == null: continue
		if ts != side and bool(u.fresh) and has_kw(s, u, "stealth"): continue      # 0.91.0: Stealth, the round it is played (shadow's old Lurk, for good, is gone)
		if op == "kill" and int(u.hp) > int(d.n): continue
		if op == "bounce" and s.hand[ts].size() >= HAND_MAX: continue
		if op == "heal" and (int(u.hp) >= int(u.max) or not heals(s)): continue
		if op == "equip" and String(u.gear) != "": continue
		if op == "cleanse" and not (int(u.poison) > 0 or u.stun or int(u.chill) > 0 or int(u.buff) < 0 or int(u.hp) < int(u.max)): continue
		if op in ["hp_hit", "sac_hit"] and s.units[1 - side][l] == null: continue      # it needs a rival creature facing it
		if op == "atk_draw" and int(u.st.atk) + int(u.buff) <= 0: continue
		if op == "devour" and not (s.units[side] as Array).any(func(v): return v != null and int(v.id) != int(u.id)): continue
		if op in ["clone", "clone_foe"] and not (s.units[side] as Array).has(null): continue
		if op == "give_kw" and has_kw(s, u, String(d.kw)): continue
		if op == "silence" and bool(u.mute): continue
		if op == "lane_mark" and int(s.mark[side][l]) > 0: continue
		if op == "pay_atk" and int(s.hp[side]) <= int(d.lose): continue
		out.append([ts, l])
	return out
static func _any(s: Dictionary, side: int) -> bool:
	for u in s.units[side]:
		if u != null: return true
	return false

static func can_cast(s: Dictionary, side: int, hi: int, t: Array) -> String:
	if hi < 0 or hi >= s.hand[side].size() or not is_spell(s.hand[side][hi]): return "No such card"
	var card: Dictionary = s.hand[side][hi]; var c := cost_of(s, side, card)
	if c > int(s.spirit[side]): return "Costs %d spirit, but you have %d" % [c, s.spirit[side]]
	var ok: Array = targets(s, side, card)
	if ok.is_empty():
		var dd: Dictionary = SPELLS[card.spell]
		if String(s.field) == "fog" and String(dd.kind) == "spell" and String(dd.on) != "": return "Fog: spells cannot target creatures"
		match String(dd.op):
			"aura", "field": return "Already in play"
			"trap": return "That trap is already set" if (s.trap[side] as Array).has(String(card.spell)) else "You can only have %d traps set" % TRAP_MAX
			"revive", "recycle", "grave_draw": return "None of your creatures has died"
			"reanimate": return "You need a dead creature and an empty lane"
			"equip": return "Each creature can only wear one piece of gear"
			"clone", "clone_foe": return "You have no empty lane"
			"hp_hit", "sac_hit": return "There must be an enemy creature facing it"
			"lane_mark": return "That lane is already yours"
		return "There is nothing to use it on"
	for q in ok:
		if int(q[0]) == int(t[0]) and int(q[1]) == int(t[1]): return ""
	return "Pick one of your creatures" if String(SPELLS[card.spell].on) == "own" else "Pick an enemy creature"

static func _strongest(s: Dictionary, side: int, but_id := -1):
	var best = null
	for v in s.units[side]:
		if v != null and int(v.id) != but_id and (best == null or atk_of(s, side, v) * 2 + int(v.hp) > atk_of(s, side, best) * 2 + int(best.hp)): best = v
	return best

static func _shift(s: Dictionary, side: int, lane: int) -> void:
	## One lane over: to an empty lane beside it if there is one (the right first), else swapping with the creature to its right (left from the right lane).
	var to := -1
	for nb in [lane + 1, lane - 1]:
		if nb >= 0 and nb < LANES and s.units[side][nb] == null: to = nb; break
	if to < 0: to = lane + 1 if lane < LANES - 1 else lane - 1
	var a = s.units[side][lane]; s.units[side][lane] = s.units[side][to]; s.units[side][to] = a

static func _copy_into(s: Dictionary, side: int, card: Dictionary, hp: int) -> void:
	## A copy of a creature, made by a spell: it stands in the first empty lane, fights like the creature, and is gone when it leaves.
	var lane := -1
	for l in [1, 0, 2]:
		if s.units[side][l] == null: lane = l; break
	if lane < 0: return
	var c := card.duplicate(); c["token"] = true; var u := _unit(s, c); u.max = maxi(1, hp); u.hp = u.max; s.units[side][lane] = u

static func cast(s: Dictionary, side: int, hi: int, t: Array) -> bool:
	## Plays a spell or utility card from the hand. It is used up: it does not go back to the deck.
	if can_cast(s, side, hi, t) != "": return false
	var card: Dictionary = s.hand[side][hi]; var d: Dictionary = SPELLS[card.spell]; var n := int(d.n); var foe := 1 - side
	s.spirit[side] = int(s.spirit[side]) - cost_of(s, side, card); s.hand[side].remove_at(hi); s.gone[side] = int(s.gone[side]) + 1
	var ts := int(t[0]); var tl := int(t[1]); var u = s.units[ts][tl] if ts >= 0 else null
	var more := 1 if has_aura(s, side, "focus") else 0; var prior := int(s.chain[side])
	if String(d.kind) == "spell":
		s.chain[side] = prior + 1
		for v in s.units[side]:                                         # 0.91.0: Spellfed creatures
			if v != null and _tr(v) == "spell_grow": v.rally = int(v.rally) + int(v.tn)
		if String(d.op) != "dispel" and _spring(s, foe, "hush"): return true                           # Hush: the spell is spent and does nothing
	if String(d.kind) == "utility" and _spring(s, foe, "counter_charm"): return true                 # 0.91.0: Counter Charm does the same to a utility card
	match String(d.op):
		"drain":
			_hurt(s, ts, tl, n + more, [], [], "spell")
			if heals(s): s.hp[side] = int(s.hp[side]) + 2
		"ping": _hurt(s, ts, tl, n + more, [], [], "spell"); _draw(s, side)
		"venom":
			u.poison = 9; _hurt(s, ts, tl, 1 + more, [], [], "spell")
		"chain":
			var hit := [tl]
			for l in LANES:
				if l != tl and s.units[ts][l] != null: hit.append(l)
			for i in hit.size(): _hurt(s, ts, int(hit[i]), maxi(1, n - i) + more, [], [], "spell")
		"combo": _hurt(s, ts, tl, n + 2 * prior + more, [], [], "spell")
		"poison_all":
			for l in LANES:
				if s.units[foe][l] != null: s.units[foe][l].poison = 9; _hurt(s, foe, l, 1 + more, [], [], "spell")
		"stun_all":
			for v in s.units[foe]:
				if v != null: v.stun = true
		"atk_round":
			for v in s.units[side]:
				if v != null: v.rally = int(v.rally) + n
		"heal_all":
			for v in s.units[side]:
				if v != null: v.hp = mini(int(v.max), int(v.hp) + n)
		"cleanse":
			u.poison = 0; u.stun = false; u.chill = 0; u.buff = maxi(0, int(u.buff)); u.daze = 0; u.disarm = false
			if heals(s): u.hp = mini(int(u.max), int(u.hp) + n)
		"revive":
			if s.hand[side].size() < HAND_MAX: s.hand[side].append((s.grave[side] as Array).pop_back())
		"pact":
			for i in n: _draw(s, side)
			s.hp[side] = maxi(1, int(s.hp[side]) - int(d.lose))             # it cannot be the thing that finishes you
		"sacrifice":
			_fall(s, ts, tl, [])
			for i in n: _draw(s, side)
			gain(s, side, int(d.get("spirit", n)))
		"surge": gain(s, side, n); s.next[side] = int(s.next[side]) - int(d.debt); _draw(s, side)
		"dispel":
			(s.trap[foe] as Array).clear(); s.field = ""
			if not (s.aura[foe] as Array).is_empty(): (s.aura[foe] as Array).pop_back()
		"trap": (s.trap[side] as Array).append(String(card.spell))
		"equip":
			u.gear = String(card.spell)
			if String(card.spell) == "thorn_mail": u.max = int(u.max) + 2; u.hp = int(u.hp) + 2
			if String(card.spell) == "tower_shield": u.max = int(u.max) + 2; u.hp = int(u.hp) + 2
		"field":
			s.field = String(card.spell)
			if String(card.spell) == "full_moon": _draw(s, side)
		"dmg": _hurt(s, ts, tl, n + more, [], [], "spell")
		"blast":
			for l in [tl - 1, tl + 1]:
				if l >= 0 and l < LANES and s.units[ts][l] != null: _hurt(s, ts, l, 1 + more, [], [], "spell")
			_hurt(s, ts, tl, n + more, [], [], "spell")
		"kill": u.shield = false; _hurt(s, ts, tl, 999, [], [], "spell")
		"dmg_all":
			for l in LANES:
				if s.units[foe][l] != null: _hurt(s, foe, l, n + more, [], [], "spell")
		"face": s.hp[foe] = max(0, int(s.hp[foe]) - n - more)
		"stun": u.stun = true
		"poison": u.poison = 9
		"atk": u.buff = int(u.buff) + n
		"hp": u.max = int(u.max) + n; u.hp = int(u.hp) + n
		"heal":
			if heals(s): u.hp = mini(int(u.max), int(u.hp) + n)
		"shield": u.shield = true
		"haste": u.haste = true
		"twice": u.twice = true
		"bounce":
			if ts == side: _leave(s, ts, tl, true)
			else: _leave(s, ts, tl, true); _draw(s, side)
		"heal_me":
			if heals(s): s.hp[side] = int(s.hp[side]) + n
			for i in int(d.get("draw", 0)): _draw(s, side)
		"draw":
			for i in n: _draw(s, side)
		"spirit":                                                           # 1.4.0: Kindle's spirit comes next round (free spirit now and a card was too strong)
			if d.get("later", false): s.next[side] = int(s.next[side]) + n
			else: gain(s, side, n)
			_draw(s, side)
		"aura":
			s.aura[side].append(String(card.spell))
			if String(card.spell) == "wellspring": _draw(s, side)
		# ---- 0.91.0
		"atk_temp": u.rally = int(u.rally) + n
		"grow": u.buff = int(u.buff) + n; u.max = int(u.max) + n; u.hp = int(u.hp) + n
		"grow_all":
			for v in s.units[side]:
				if v != null: v.buff = int(v.buff) + n; v.max = int(v.max) + n; v.hp = int(v.hp) + n
		"lane_mark": s.mark[side][tl] = 1
		"prep": s.prep[side] = int(s.prep[side]) + n
		"kin_atk":
			var kin := 0
			for v in s.units[side]:
				if v != null and int(v.id) != int(u.id) and String(v.st.el) == String(u.st.el): kin += 1
			u.buff = int(u.buff) + n + kin
		"kin_rally":
			for v in s.units[side]:
				if v != null and (s.units[side] as Array).any(func(w): return w != null and int(w.id) != int(v.id) and String(w.st.el) == String(v.st.el)): v.rally = int(v.rally) + n
		"hp_hit":
			if s.units[foe][tl] != null: _hurt(s, foe, tl, n + more, [], [], "spell")
			_lose(s, side, tl, int(d.lose))
		"sac_hit":
			var dmg := int(u.hp); _fall(s, side, tl, [])
			if s.units[foe][tl] != null: _hurt(s, foe, tl, dmg, [], [], "spell")
		"atk_draw":
			var lost := mini(n, maxi(0, int(u.st.atk) + int(u.buff))); u.buff = -int(u.st.atk)
			for i in lost: _draw(s, side)
		"atk_spirit": u.buff = int(u.buff) - 1; gain(s, side, n)
		"exhaust_ward":
			u.stun = true
			for v in s.units[side]:
				if v != null and int(v.id) != int(u.id): v.shield = true
		"devour":
			var best = _strongest(s, side, int(u.id)); var a := maxi(0, int(u.st.atk) + int(u.buff)); var h := maxi(0, int(u.hp))
			_fall(s, side, tl, [])
			if best != null: best.buff = int(best.buff) + a; best.max = int(best.max) + h; best.hp = int(best.hp) + h
		"hp_ward":
			_lose(s, side, tl, n)
			for l in [tl - 1, tl, tl + 1]:
				if l >= 0 and l < LANES and s.units[side][l] != null: s.units[side][l].shield = true
		"sac_heal":
			var h2 := maxi(0, int(u.hp)); _fall(s, side, tl, [])
			if heals(s): s.hp[side] = int(s.hp[side]) + h2
			_draw(s, side)
		"pay_atk": s.hp[side] = maxi(1, int(s.hp[side]) - int(d.lose)); u.buff = int(u.buff) + n
		"overexert": u.twice = true; u.tire = true
		"shift": _shift(s, ts, tl)
		"bounce_weak":
			for l in LANES:
				var v = s.units[foe][l]
				if v != null and int(v.hp) <= n and s.hand[foe].size() < HAND_MAX: _leave(s, foe, l, true)
		"clone": _copy_into(s, side, u.card, 1)
		"clone_foe": _copy_into(s, side, u.card, int(ceil(int(u.hp) / 2.0)))
		"steal_atk":
			u.rally = int(u.rally) - n                                       # 1.4.0: for this round, like every spell (it used to be for the match)
			if s.units[side][tl] != null: s.units[side][tl].rally = int(s.units[side][tl].rally) + n
		"silence": u.mute = true; u.tmp = []
		"stun2": u.stun = true; u.daze = 1
		"disarm": u.rally = int(u.rally) - n                                 # 1.4.0: 2 less attack this round (the round's bonus is cleared each round)
		"give_kw":                                                          # 1.4.0: a spell gives a keyword for this round only; gear gives it for the match
			(u.tmp as Array).append(String(d.kw))
			if n > 0: u.max = int(u.max) + n; u.hp = int(u.hp) + n
		"stampede":
			for v in s.units[side]:
				if v != null: (v.tmp as Array).append("trample"); v.rally = int(v.rally) + n
		"hex": u.mute = true; u.tmp = []; u.buff = 1 - int(u.st.atk)
		"shatter":
			u.shield = false
			if String(u.gear) != "": u.gear = ""
			_hurt(s, ts, tl, n + more, [], [], "spell")
		"quake":
			for sd in 2:
				for l in LANES:
					var v = s.units[sd][l]
					if v != null and not has_kw(s, v, "flying"): _hurt(s, sd, l, n + (more if sd == foe else 0), [], [], "spell")
		"rummage":
			if not s.hand[side].is_empty(): s.hand[side].remove_at(0); s.gone[side] = int(s.gone[side]) + 1
			for i in n: _draw(s, side)
		"tutor_el":
			var k := -1
			for i in s.deck[side].size():
				var c2: Dictionary = s.deck[side][i]
				if not is_spell(c2) and String(DB.species[c2.sp].element) == String(u.st.el): k = i; break
			if k >= 0 and s.hand[side].size() < HAND_MAX: s.hand[side].append(s.deck[side].pop_at(k))
			else: _draw(s, side)
		"tutor_spell":
			var k2 := -1
			for i in s.deck[side].size():
				if is_spell(s.deck[side][i]): k2 = i; break
			if k2 >= 0 and s.hand[side].size() < HAND_MAX: s.hand[side].append(s.deck[side].pop_at(k2))
			else: _draw(s, side)
		"reanimate":
			var best_c = null
			for c3 in s.grave[side]:
				if not is_spell(c3) and (best_c == null or power(c3) > power(best_c)): best_c = c3
			if best_c != null:
				(s.grave[side] as Array).erase(best_c)
				for l in [1, 0, 2]:
					if s.units[side][l] == null:
						var nu := _unit(s, best_c); nu.hp = maxi(1, int(ceil(int(nu.max) / 2.0))); nu.fresh = true; s.units[side][l] = nu; break
		"recycle":
			var back: Array = (s.grave[side] as Array).filter(func(c4): return not is_spell(c4)); s.grave[side] = []
			var r := RandomNumberGenerator.new(); r.seed = int(s.seed) + int(s.round) * 977 + side
			for c4 in back: (s.deck[side] as Array).insert(r.randi_range(0, s.deck[side].size()), c4)
			_draw(s, side)
		"grave_draw":
			for i in mini(n, (s.grave[side] as Array).size()): _draw(s, side)
		"combo_draw":
			for i in n + prior: _draw(s, side)
		"combo_spirit": gain(s, side, n + prior)
		"rarity_buff":
			var k3 := n + int(u.card.get("v", 0)); u.buff = int(u.buff) + k3; u.max = int(u.max) + k3; u.hp = int(u.hp) + k3
		"rarity_draw":
			_draw(s, side)
			if (s.units[side] as Array).any(func(v): return v != null and int(v.card.get("v", 0)) >= 3): _draw(s, side)
		"el_dmg":
			var els := {}
			for v in s.units[side]:
				if v != null: els[String(v.st.el)] = true
			_hurt(s, ts, tl, n + els.size() + more, [], [], "spell")
	return true

static func _lose(s: Dictionary, side: int, lane: int, n: int) -> void:
	## A creature pays health for something: no ward or keyword stops it.
	var u = s.units[side][lane]
	if u == null: return
	u.hp = int(u.hp) - n
	if int(u.hp) <= 0: _fall(s, side, lane, [])

static func atk_of(s: Dictionary, side: int, u: Dictionary) -> int:
	## What a creature strikes for, before its move and its target are counted: its own attack, what spells have added or taken, the War Drum,
	## a chill, its gear, the field, and (0.91.0) its own ability and its neighbors'.
	if bool(u.get("disarm", false)): return 0
	var a := int(u.st.atk) + int(u.buff) + int(u.rally) + (1 if has_aura(s, side, "war_drum") else 0) - (2 if int(u.chill) > 0 else 0) + (1 if String(s.field) == "full_moon" else 0)
	if String(u.gear) == "war_harness": a += 1
	var lane := -1
	for l in LANES:
		var v = s.units[side][l]
		if v != null and int(v.id) == int(u.id): lane = l
	if lane >= 0:
		for nb in [lane - 1, lane + 1]:                                 # a Banner or a Rally beside it
			if nb >= 0 and nb < LANES and s.units[side][nb] != null:
				var w = s.units[side][nb]
				if String(w.gear) == "banner": a += 1
				if _tr(w) == "rally": a += int(w.tn)
		if String(u.gear) == "banner": a += 1
		if int(s.mark[side][lane]) > 0: a += 1                           # Hallowed Lane
		for l in LANES:
			var w2 = s.units[side][l]
			if w2 != null and l != lane and _tr(w2) == "rally_all": a += int(w2.tn)
		if _tr(u) == "center_atk" and lane == 1: a += int(u.tn)
		if _tr(u) == "pack":
			for l in LANES:
				if l != lane and s.units[side][l] != null: a += int(u.tn)
	if has_kw(s, u, "enrage") and int(u.hp) < int(u.max): a += 2
	return maxi(0, a)

static func _fall(s: Dictionary, side: int, lane: int, ev: Array) -> void:
	## A creature leaves the table for good: it is out of the match, and whatever waits on that happens.
	var u = s.units[side][lane]
	if u == null: return
	ev.append({"t": "fall", "side": side, "lane": lane, "id": u.id}); s.units[side][lane] = null; s.gone[side] = int(s.gone[side]) + 1
	var token: bool = bool(u.card.get("token", false))
	if not token: (s.grave[side] as Array).append(u.card)
	if has_aura(s, side, "bone_altar"): s.hp[1 - side] = maxi(0, int(s.hp[1 - side]) - 1)
	if has_aura(s, side, "ossuary_bell"): gain(s, side, 1)
	if _spring(s, side, "vengeance"): s.hp[1 - side] = maxi(0, int(s.hp[1 - side]) - int(SPELLS["vengeance"].n))
	var n := int(u.tn); var foe := 1 - side; var tg = s.units[foe][lane]
	match _tr(u):                                                       # 0.91.0: its last breath
		"breath_dmg":
			if tg != null: _trig_ev(ev, side, lane, u, "On death"); _hurt(s, foe, lane, n, ev, [side, lane], "splash")
		"breath_heal":
			if heals(s): s.hp[side] = int(s.hp[side]) + n; _trig_ev(ev, side, lane, u, "+%d health" % n, {"php": [side, int(s.hp[side])]})
		"breath_draw": _draw(s, side); _trig_ev(ev, side, lane, u, "Draws a card")
		"breath_spirit": gain(s, side, n); _trig_ev(ev, side, lane, u, "+%d spirit" % n)
		"breath_allies":
			for v in s.units[side]:
				if v != null: v.buff = int(v.buff) + n
			_trig_ev(ev, side, lane, u, "Allies +%d attack" % n)
		"breath_return":
			if not token and not bool(u.card.get("back", false)) and s.hand[side].size() < HAND_MAX:
				(s.grave[side] as Array).erase(u.card); var c := (u.card as Dictionary).duplicate(); c["back"] = true; s.hand[side].append(c); _trig_ev(ev, side, lane, u, "Back to hand")
	for v in s.units[side]:                                             # Scavenge: an ally has fallen (0.91.0: any creature at first; it won 72 games in 100)
		if v != null and _tr(v) == "scavenge": v.buff = int(v.buff) + int(v.tn)

static func _trig_ev(ev: Array, side: int, lane: int, u: Dictionary, text: String, more := {}) -> void:
	var e := {"t": "trig", "side": side, "lane": lane, "id": int(u.id), "text": text}; e.merge(more, true); ev.append(e)

static func _hurt(s: Dictionary, side: int, lane: int, dmg: int, ev: Array, from: Array, kind := "hit", pierce := false) -> int:
	## Damage to a creature. Returns how much was left over once it fell (for Trample): 0 if it stands, or nothing got through.
	var u = s.units[side][lane]
	if u == null: return 0
	if kind in ["hit", "splash"] and has_kw(s, u, "sturdy") and not pierce: dmg = maxi(1, dmg - 1)      # Sturdy
	if int(s.mark[side][lane]) > 0 and kind != "poison": dmg = maxi(1, dmg - 1)                  # Hallowed Lane
	if u.shield and dmg > 0 and kind != "poison" and not pierce: u.shield = false; ev.append({"t": "block", "side": side, "lane": lane, "id": u.id}); return 0
	if u.shield and pierce: u.shield = false                            # Pierce breaks the ward on its way through
	var before := int(u.hp)
	u.hp = int(u.hp) - dmg; ev.append({"t": kind, "from": from, "side": side, "lane": lane, "dmg": dmg, "left": max(0, int(u.hp)), "id": u.id})
	if int(u.hp) <= 0:
		if String(u.gear) == "lifeline": u.gear = ""; u.hp = 1; _say(s, side, "Lifeline holds."); return 0      # it stays, at 1
		if has_kw(s, u, "regenerate") and not bool(u.regen): u.regen = true; u.hp = 1; _trig_ev(ev, side, lane, u, "Regenerates", {"left": 1}); return 0
		_fall(s, side, lane, ev)
		return maxi(0, dmg - before)
	return 0

static func _face(s: Dictionary, side: int, dmg: int, ev: Array, from: Array, more := {}) -> int:
	if has_aura(s, side, "bulwark"): dmg = maxi(1, dmg - 1)
	s.hp[side] = max(0, int(s.hp[side]) - dmg); var e := {"t": "face", "from": from, "side": side, "dmg": dmg, "left": int(s.hp[side])}; e.merge(more, true); ev.append(e)
	return dmg

static func _guard_of(s: Dictionary, side: int) -> int:
	## The lane of the creature with Guard that takes the blows meant for that player (the toughest, if there are several), or -1.
	var best := -1
	for l in LANES:
		var v = s.units[side][l]
		if v != null and has_kw(s, v, "guard") and (best < 0 or int(v.hp) > int(s.units[side][best].hp)): best = l
	return best

static func _at_player(s: Dictionary, side: int, lane: int, u: Dictionary, dmg: int, ev: Array, more := {}) -> int:
	## A creature's blow that would land on the rival player: a Guard takes it instead. Returns what the player took, for Lifelink (1.6.0:
	## nothing when a Guard took it: Lifelink heals only for damage done to the rival player).
	var foe := 1 - side; var g := _guard_of(s, foe)
	if g >= 0:
		var e2 := ev.size(); _hurt(s, foe, g, dmg if has_kw(s, u, "pierce") else maxi(1, dmg - 1), ev, [side, lane], "hit", has_kw(s, u, "pierce"))      # 1.4.0: for 1 less
		if ev.size() > e2: ev[e2]["guard"] = true
		return 0
	return _face(s, foe, dmg, ev, [side, lane], more)

static func order(s: Dictionary) -> Array:
	## Who strikes when this round: the quickened first, then Swift, then ranged, then by speed; ties go to whoever plays first.
	var list := []
	for side in 2:
		for lane in LANES:
			var u = s.units[side][lane]
			if u != null: list.append([side, lane, (5000 if u.haste else 0) + (2500 if has_kw(s, u, "swift") else 0) + (1000 if u.st.pat == "spit" else 0) + int(u.st.spd) * 4 + (2 if side == int(s.first) else 0) + (1 if lane == 0 else 0), u.id])
	list.sort_custom(func(a, b): return a[2] > b[2] or (a[2] == b[2] and a[3] < b[3]))
	return list

static func _strike(s: Dictionary, side: int, lane: int, u: Dictionary, ev: Array) -> void:
	var foe := 1 - side; var atk := atk_of(s, side, u); var pat: String = u.st.pat; var from := [side, lane]; var tg = s.units[foe][lane]
	var surge := int(u.tn) if _tr(u) == "surge" else 0; var pierce := has_kw(s, u, "pierce"); var life := has_kw(s, u, "lifelink"); var dealt := 0
	if pat == "charge" and u.fresh: atk += 2
	ev.append({"t": "act", "side": side, "lane": lane, "pat": pat, "id": u.id})
	if atk <= 0: return                                                 # disarmed: it goes through the motion and does nothing
	var direct: bool = tg == null or (pat == "volley" and not _any(s, foe))
	if direct and _guard_of(s, foe) < 0 and _spring(s, foe, "pitfall"): u.stun = true; _hurt(s, side, lane, int(SPELLS["pitfall"].n), ev, [], "spell"); return      # Pitfall
	if String(u.gear) == "twin_fang": _face(s, foe, 1, ev, from)
	if pat == "volley":
		var any := false
		for l in LANES:
			var v = s.units[foe][l]
			if v != null: any = true; _hurt(s, foe, l, max(1, atk - 1), ev, from, "hit", pierce)      # 0.56.0: no element bonus on a volley: it was winning 61 games in 100
		if not any: dealt += _at_player(s, side, lane, u, 1 + surge, ev)
		if life and dealt > 0 and heals(s): s.hp[side] = int(s.hp[side]) + dealt; ev.append({"t": "heal_p", "side": side, "n": dealt, "left": int(s.hp[side]), "id": u.id})
		return
	if tg == null:
		dealt = _at_player(s, side, lane, u, atk + surge, ev)
		if life and dealt > 0 and heals(s): s.hp[side] = int(s.hp[side]) + dealt; ev.append({"t": "heal_p", "side": side, "n": dealt, "left": int(s.hp[side]), "id": u.id})
		return
	var dmg := atk + (1 if BEATS.get(u.st.el, "") == tg.st.el else 0)
	if has_kw(s, tg, "flying") and not has_kw(s, u, "flying") and not ranged(u) and not pierce: dmg = mini(dmg, 1)      # 0.91.0: Flying: ground blows only graze it
	if pat == "slam" and not tg.brace: tg.stun = true
	if pat == "sting": tg.poison = 9
	if has_kw(s, u, "chill"): tg.chill = 2                              # Chill: through the rest of this round and the next
	if _tr(u) == "hit_steal": tg.buff = int(tg.buff) - int(u.tn); u.buff = int(u.buff) + int(u.tn)
	var thorny: int = (1 if String(tg.gear) == "thorn_mail" else 0) + (1 if has_kw(s, tg, "thorns") else 0); var tid := int(tg.id)
	var over := _hurt(s, foe, lane, dmg, ev, from, "hit", pierce)
	var fell: bool = s.units[foe][lane] == null or int(s.units[foe][lane].id) != tid
	if fell and _tr(u) == "feast" and s.units[side][lane] != null and int(s.units[side][lane].id) == int(u.id):
		u.buff = int(u.buff) + int(u.tn); u.max = int(u.max) + int(u.tn); u.hp = int(u.hp) + int(u.tn); _trig_ev(ev, side, lane, u, "Feast", {"left": int(u.hp)})
	if over > 0 and has_kw(s, u, "trample"): dealt += _at_player(s, side, lane, u, over, ev, {"trample": true})      # 0.91.0: Trample: what was left over goes on through
	if life and dealt > 0 and heals(s): s.hp[side] = int(s.hp[side]) + dealt; ev.append({"t": "heal_p", "side": side, "n": dealt, "left": int(s.hp[side]), "id": u.id})
	if thorny > 0 and s.units[side][lane] != null: _hurt(s, side, lane, thorny, ev, [foe, lane], "splash")      # Thorn Mail, Thorns
	if pat == "burst":
		for l in [lane - 1, lane + 1]:
			if l >= 0 and l < LANES and s.units[foe][l] != null: _hurt(s, foe, l, 1, ev, from, "splash")

static func resolve(s: Dictionary) -> Array:
	## Plays out the round's fighting and returns what happened, in order, for the table to show.
	var ev := []; s["ev"] = ev                                           # 0.88.0: lets _say note where in the fight a trap went off (no effect on the rules)
	for o in order(s):
		var side: int = o[0]; var lane: int = o[1]; var u = s.units[side][lane]
		if u == null or int(u.id) != int(o[3]): continue                 # it fell before its turn came
		if int(s.hp[0]) <= 0 or int(s.hp[1]) <= 0: break
		if u.stun:
			if int(u.get("daze", 0)) > 0: u.daze = int(u.daze) - 1      # Weary: one more round to come
			else: u.stun = false; u.brace = true
			ev.append({"t": "stunned", "side": side, "lane": lane, "id": u.id}); continue
		u.brace = false
		_strike(s, side, lane, u, ev)
		if u.twice and s.units[side][lane] != null and int(s.units[side][lane].id) == int(u.id) and int(s.hp[0]) > 0 and int(s.hp[1]) > 0: _strike(s, side, lane, u, ev)
	for side in 2:
		for lane in LANES:
			var u = s.units[side][lane]
			if u != null and int(u.poison) > 0: _hurt(s, side, lane, 1, ev, [], "poison")
	if String(s.field) == "thunderstorm":                                # 0.91.0
		for side in 2:
			for lane in LANES:
				if s.units[side][lane] != null: _hurt(s, side, lane, 1, ev, [], "zap")
	for side in 2:                                                      # 0.91.0: "End of round"
		for lane in LANES:
			var u = s.units[side][lane]
			if u == null: continue
			var n := int(u.tn)
			match _tr(u):
				"end_heal":
					if heals(s) and int(u.hp) < int(u.max): u.hp = mini(int(u.max), int(u.hp) + n); _trig_ev(ev, side, lane, u, "+%d" % n, {"left": int(u.hp)})
				"end_grow": u.max = int(u.max) + n; u.hp = int(u.hp) + n; _trig_ev(ev, side, lane, u, "+%d health" % n, {"left": int(u.hp)})
				"end_atk": u.buff = int(u.buff) + n; _trig_ev(ev, side, lane, u, "+%d attack" % n)
				"end_zap":
					if s.units[1 - side][lane] != null: _trig_ev(ev, side, lane, u, "Zap"); _hurt(s, 1 - side, lane, n, ev, [side, lane], "zap")
				"end_ward":
					if not u.shield: u.shield = true; _trig_ev(ev, side, lane, u, "Ward")
				"end_heal_me":
					if heals(s): s.hp[side] = int(s.hp[side]) + n; _trig_ev(ev, side, lane, u, "+%d health" % n, {"php": [side, int(s.hp[side])]})
	s.erase("ev"); return ev

static func finished(s: Dictionary) -> bool: return int(s.hp[0]) <= 0 or int(s.hp[1]) <= 0 or int(s.round) > MAX_ROUNDS
static func winner(s: Dictionary) -> int:
	## 0 or 1, or -1 for a draw.
	if int(s.hp[0]) == int(s.hp[1]): return -1
	return 0 if int(s.hp[0]) > int(s.hp[1]) else 1

static func clone(s: Dictionary) -> Dictionary:
	## A copy to try things out on. Cards themselves are shared: nothing ever changes them.
	var c := {"units": [[null, null, null], [null, null, null]], "hp": s.hp.duplicate(), "deck": [s.deck[0].duplicate(), s.deck[1].duplicate()], "hand": [s.hand[0].duplicate(), s.hand[1].duplicate()],
		"spirit": s.spirit.duplicate(), "round": s.round, "first": s.first, "seed": s.seed, "n": s.n, "aura": [s.aura[0].duplicate(), s.aura[1].duplicate()], "gone": s.gone.duplicate(),
		"trap": [s.trap[0].duplicate(), s.trap[1].duplicate()], "field": s.field, "chain": s.chain.duplicate(), "next": s.next.duplicate(), "grave": [s.grave[0].duplicate(), s.grave[1].duplicate()], "notes": [],
		"mark": [s.mark[0].duplicate(), s.mark[1].duplicate()], "prep": s.prep.duplicate()}
	for side in 2:
		for l in LANES:
			if s.units[side][l] != null:
				var u: Dictionary = s.units[side][l].duplicate(); u.kw = (u.kw as Array).duplicate(); u.tmp = (u.tmp as Array).duplicate(); c.units[side][l] = u
	return c

static func _score(s: Dictionary, side: int) -> float:
	## Who is ahead, as `side` sees it: health, what stands on the field, what stays in play, and cards and spirit in hand.
	var v := float(int(s.hp[side]) - int(s.hp[1 - side])) * 1.6
	if int(s.hp[1 - side]) <= 0: v += 60.0
	if int(s.hp[side]) <= 0: v -= 60.0
	for sd in 2:
		var sign := 1.0 if sd == side else -1.0; var free := 0; var guarded := _guard_of(s, 1 - sd) >= 0
		for l in LANES:
			var u = s.units[sd][l]
			if u == null: continue
			var a := atk_of(s, sd, u)
			v += (float(u.hp) * 0.55 + float(a) * 1.0 + (1.0 if u.shield else 0.0) + (1.2 if String(u.gear) != "" else 0.0) + _kw_worth(s, sd, u, a)) * sign
			var fac = s.units[1 - sd][l]
			if not guarded:
				if fac == null: free += a
				elif has_kw(s, u, "trample"): free += maxi(0, a - int(fac.hp))
			if int(u.poison) > 0: v -= 0.6 * sign
			if u.stun: v -= 0.5 * float(a) * sign
		v += T_FREE * float(free) * sign
		if free >= int(s.hp[1 - sd]): v += 8.0 * sign                    # it wins next round if nothing is done about it
		v += 2.2 * float((s.aura[sd] as Array).size()) * sign + 1.8 * float((s.trap[sd] as Array).size()) * sign + 0.7 * float(int(s.next[sd])) * sign
		v += (1.1 * float(int(s.prep[sd])) + 1.2 * float(int(s.mark[sd][0]) + int(s.mark[sd][1]) + int(s.mark[sd][2]))) * sign
	v += 0.45 * float(s.hand[side].size())                               # its own hand only: the rival's is the rival's business
	v += 0.3 * float(mini(int(s.spirit[side]), CAP - INCOME))            # 0.91.0: spirit kept is spirit next round (but not past what the cap lets it keep)
	match String(s.field):                                               # a field is the same for both: it is worth what it costs the other player more than you
		"drought":
			for sd in 2:
				var healers := (2.0 if has_aura(s, sd, "spring") else 0.0)
				for u in s.units[sd]:
					if u != null and (_tr(u) in ["end_heal", "end_heal_me", "breath_heal", "play_heal"] or has_kw(s, u, "lifelink")): healers += 1.0
				v += 1.1 * healers * (-1.0 if sd == side else 1.0)
		"fog":
			var mine := 0
			for c in s.hand[side]:
				if is_spell(c) and String(SPELLS[c.spell].kind) == "spell" and String(SPELLS[c.spell].on) != "": mine += 1
			v += 0.4 * float(s.hand[1 - side].size()) - 0.9 * float(mine)
	return v

static func _kw_worth(s: Dictionary, side: int, u: Dictionary, a: int) -> float:
	## 0.91.0: what a creature's keywords and ability are worth beyond its numbers, as a rough guide for the rivals' play.
	var w := 0.0
	if has_kw(s, u, "guard"): w += 0.9
	if has_kw(s, u, "lifelink"): w += 0.35 * float(a)
	if has_kw(s, u, "thorns"): w += 0.5
	if has_kw(s, u, "sturdy"): w += 0.7
	if has_kw(s, u, "flying"): w += 0.8
	if has_kw(s, u, "regenerate") and not bool(u.regen): w += 1.2
	if has_kw(s, u, "swift"): w += 0.3
	if has_kw(s, u, "chill"): w += 0.3
	match _tr(u):
		"end_heal", "end_grow", "end_atk", "end_zap", "end_ward", "end_heal_me", "scavenge": w += 1.0
		"breath_dmg", "breath_heal", "breath_draw", "breath_spirit", "breath_allies", "breath_return": w += 0.8
		"feast", "hit_steal": w += 0.6
		"prism": w += 0.8
	return w

static func _after(s: Dictionary, side: int) -> float:
	var c := clone(s); resolve(c); return _score(c, side)

static func moves(s: Dictionary, side: int) -> Array:
	## Everything `side` could play right now: ["summon", hand index, lane] and ["cast", hand index, [side, lane]].
	var out := []
	for hi in s.hand[side].size():
		var card: Dictionary = s.hand[side][hi]
		if is_spell(card):
			if cost_of(s, side, card) > int(s.spirit[side]): continue
			for t in targets(s, side, card): out.append(["cast", hi, t])
		else:
			if int(stats(card).cost) > int(s.spirit[side]): continue
			for l in LANES:
				if s.units[side][l] == null: out.append(["summon", hi, l])
	return out

static func play(s: Dictionary, side: int, m: Array) -> bool:
	return summon(s, side, int(m[1]), int(m[2])) if String(m[0]) == "summon" else cast(s, side, int(m[1]), m[2])

static func _look(s: Dictionary, side: int, deep: int) -> float:
	## What a position is worth once this round is fought; for a master (deep 2) blended with the round after it, played plainly by both.
	var c := clone(s); resolve(c); var v := _score(c, side)
	if deep >= 2 and not finished(c):
		c.round = int(c.round) + 1; c.first = 1 - int(c.first)
		for sd in 2:
			c.spirit[sd] = clampi(int(c.spirit[sd]) + income(c, sd), 0, CAP); c.next[sd] = 0; c.chain[sd] = 0      # 0.91.0: banked spirit and two more
			for u in c.units[sd]:
				if u != null: u.fresh = false; u.haste = false; u.twice = false; u.rally = 0; u.tmp = []; u.disarm = false
		var scratch := RandomNumberGenerator.new(); scratch.seed = int(s.seed) + int(s.round) * 31
		_greedy(c, side, 1.0, scratch, 0); resolve(c); v = (1.0 - T_BLEND) * v + T_BLEND * _score(c, side)
	return v

static func _greedy(s: Dictionary, side: int, skill: float, rng: RandomNumberGenerator, deep: int) -> Array:
	## Plays cards one at a time, each time the one that leaves the round looking best, until nothing helps. Returns what was played:
	## [["summon", lane, card] or ["cast", [side, lane], card], ...].
	var done := []
	for step in 8:
		var hid: Array = s.trap[1 - side]; s.trap[1 - side] = []          # a trap lies face down: nobody plans round one they cannot see
		var base := _look(s, side, deep); var best_v := base + 0.35; var best := []
		for m in moves(s, side):
			var c := clone(s); play(c, side, m)
			var v := _look(c, side, deep) - T_HOLD + rng.randf_range(-1.0, 1.0) * (1.0 - skill) * T_NOISE
			if String(m[0]) == "cast":
				var md: Dictionary = SPELLS[s.hand[side][int(m[1])].spell]
				if String(md.op) in ["spirit", "surge", "sacrifice", "bounce", "atk_spirit", "combo_spirit", "rummage", "tutor_el", "tutor_spell", "prep", "shift"] and (String(md.on) != "foe"):      # a card that makes room for another: judged with the best card it lets you play after it
					var after := -INF
					for m2 in moves(c, side):
						var c2 := clone(c); play(c2, side, m2); after = maxf(after, _look(c2, side, deep) - 2.0 * T_HOLD)
					if after > -INF: v = maxf(v, after + rng.randf_range(-1.0, 1.0) * (1.0 - skill) * T_NOISE)
				elif String(md.op) == "pact" and s.hand[side].size() <= 3 and int(s.hp[side]) >= 8 + int(md.lose): v += 1.6 * float(md.lose) + 0.6 * float(md.n)      # health for cards: worth it with an empty hand and health to spare
			if v > best_v: best_v = v; best = m
		s.trap[1 - side] = hid
		if best.is_empty(): break
		if deep == 0 and rng.randf() > 0.6 + 0.4 * skill: break           # a beginner sometimes just stops
		var card: Dictionary = s.hand[side][int(best[1])]
		play(s, side, best); done.append([best[0], best[2], card])
	return done

static func ai_turn(s: Dictionary, side: int, skill: float, rng: RandomNumberGenerator, deep := 0) -> Array:
	## The cards one side plays this round. skill 0 plays almost at random, 1 always takes the play that leaves the round looking best.
	## `deep` is for the masters: 1 plays without mistakes, 2 also weighs the round after. Nobody sees the other's hand or anyone's next draw.
	return _greedy(s, side, 1.0 if deep > 0 else skill, rng, deep)

static func auto_deck(cards: Array, n := DECK, spells := {}) -> Array:
	## A sensible deck from a collection: up to twelve creatures in a spread of costs, strongest first within each, and the rest spells.
	var pool := cards.filter(func(c): return not c.has("spell")); pool.sort_custom(func(a, b): return power(a) > power(b))
	var out := []; var per := {}; var want := mini(12, n); var seen := {}
	for c in pool:
		var k := int(stats(c).cost); var key := String(c.sp)
		if int(seen.get(key, 0)) >= COPIES: continue                         # two of any creature, whatever its rarity
		if int(per.get(k, 0)) < 4 and out.size() < want: out.append(c); per[k] = int(per.get(k, 0)) + 1; seen[key] = int(seen.get(key, 0)) + 1
	for c in pool:
		var key2 := String(c.sp)
		if out.size() < want and int(seen.get(key2, 0)) < COPIES and not out.has(c): out.append(c); seen[key2] = int(seen.get(key2, 0)) + 1
	for id in SPELL_ORDER:
		for i in mini(COPIES, int(spells.get(id, 0))):
			if out.size() < n: out.append(spell_card(id))
	return out

# ------------------------------------------------------------------ decks built on purpose
## 0.91.0: "kw" weighs the keywords a style wants, as "pat" weighs moves (Leap is gone from the weights).
const STYLE := {
	"rush": {"words": "a fast, aggressive deck", "curve": [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4], "hp": 0.35, "atk": 1.4, "spd": 0.25, "pat": {"charge": 2.0, "bite": 1.2, "spit": 1.0}, "el": {"storm": 1.5, "fire": 0.8},
		"kw": {"trample": 2.5, "swift": 1.5, "enrage": 1.0, "surge": 1.5},
		"spells": ["adrenaline", "blood_rite", "zap", "war_drum", "overcharge", "fury", "dart", "venom"]},
	"wall": {"words": "a slow deck of tough creatures", "curve": [1, 2, 2, 2, 3, 3, 3, 4, 4, 4, 5, 5], "hp": 0.9, "atk": 0.7, "spd": 0.0, "pat": {"slam": 2.0, "sting": 2.2, "volley": 1.0}, "el": {"earth": 1.5, "nature": 1.5, "water": 0.8},
		"kw": {"guard": 2.5, "sturdy": 1.5, "regenerate": 1.5, "thorns": 1.0, "lifelink": 1.0},
		"spells": ["mend", "spring", "bulwark", "provoke", "tonic", "lifeline", "hallow", "vigor_totem"]},
	"control": {"words": "a deck that hits all your creatures at once", "curve": [1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5], "hp": 0.55, "atk": 1.0, "spd": 0.1, "pat": {"volley": 2.5, "burst": 2.0, "spit": 1.5, "sting": 1.2, "slam": 1.2}, "el": {"crystal": 1.5, "frost": 1.2, "shadow": 0.8},
		"kw": {"chill": 1.5, "flying": 1.0, "end_zap": 1.5, "play_ping": 1.0, "prism": 1.5},
		"spells": ["venom", "zap", "fireball", "siphon", "wither", "disarm", "silence", "insight"]},
	"balanced": {"words": "a well-rounded deck", "curve": [1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5], "hp": 0.55, "atk": 1.0, "spd": 0.1, "pat": {"charge": 0.6, "bite": 0.6, "spit": 0.8, "volley": 0.8, "burst": 0.8, "sting": 0.8, "slam": 0.8}, "el": {},
		"kw": {"trample": 0.8, "guard": 0.8, "flying": 0.8, "lifelink": 0.8},
		"spells": ["spark", "venom", "zap", "fireball", "royal_decree", "rummage", "hallow", "siphon"]}}

static func built_deck(style: String, biomes: Array, seed_: int, luck: float, looked_at := 18) -> Array:
	## Twenty cards chosen, not dealt: three dozen creatures from the player's zones are looked over, and the twelve that suit the way this
	## player plays are kept, one for each step of a spirit curve; with them go the eight spells and utility cards that the style is built round.
	var r := RandomNumberGenerator.new(); r.seed = seed_; var keep := G.rng; G.rng = r; var pool := []; var st: Dictionary = STYLE.get(style, STYLE["balanced"])
	for i in maxi(looked_at * 2, 30):
		var inst := G.make_inst(G.roll_species(String(biomes[i % biomes.size()])), 1, luck); pool.append({"sp": inst.sp, "v": inst.v, "mods": inst.mods, "lvl": 1, "grade": "living", "gen": 0})
	G.rng = keep
	var out := []; var seen_sp := {}; var seen_el := {}
	for want in st.curve:
		var best := -1; var best_v := -INF
		for i in pool.size():
			var cs := stats(pool[i]); var v := float(cs.hp) * float(st.hp) + float(cs.atk) * float(st.atk) + float(cs.spd) * float(st.spd) * 0.1 + float((st.pat as Dictionary).get(String(cs.pat), 0.0)) + float((st.el as Dictionary).get(String(cs.el), 0.0))
			for k in cs.kw: v += float((st.kw as Dictionary).get(String(k), 0.0))
			v += float((st.kw as Dictionary).get(String(cs.tr), 0.0))
			v -= absf(float(int(cs.cost) - int(want))) * 4.0                      # the right cost for this step of the curve matters most
			if int(seen_sp.get(pool[i].sp, 0)) >= COPIES: continue              # two of any creature in a deck, whatever its rarity
			v -= 1.6 * float(int(seen_sp.get(pool[i].sp, 0)))                    # and not a dozen forms of the same creature
			if not seen_el.has(String(cs.el)): v += 0.6                         # and not all one element, which one counter would beat
			if v > best_v: best_v = v; best = i
		if best < 0: continue
		var card: Dictionary = pool[best]; pool.remove_at(best); seen_sp[card.sp] = int(seen_sp.get(card.sp, 0)) + 1; seen_el[String(stats(card).el)] = true; card["uid"] = -100 - out.size(); out.append(card)
	for id in st.spells: out.append(spell_card(String(id)))
	return out

static func master(cfg: Dictionary, who: String, seed_: int, luck: float) -> Dictionary:
	## If this player is one of the masters, gives the match their own deck, their way of playing, and a line that says so.
	if not DB.RING_MASTERS.has(who): return cfg
	var m: Dictionary = DB.RING_MASTERS[who]; cfg["deck"] = built_deck(String(m.style), m.from, seed_, luck, int(m.looked)); cfg["deep"] = int(m.deep)
	cfg["style"] = "%s plays %s." % [String(m.short), String(STYLE[m.style].words)]; return cfg

static func npc_deck(biome: String, seed_: int, luck := -1.0) -> Array:
	## Twenty cards a player from that zone would carry: thirteen of its creatures, and seven spells and utility cards. Players from the
	## gentler zones carry only the cheap ones; further north the dear ones turn up too.
	var r := RandomNumberGenerator.new(); r.seed = seed_; var keep := G.rng; G.rng = r; var out := []
	var lv := int(G.biome_level.get(biome, 1))
	if luck < 0.0: luck = 1.0 + 0.4 * lv
	var have := {}; var tries := 0
	while out.size() < 13 and tries < 200:
		tries += 1; var inst := G.make_inst(G.roll_species(biome), 1, luck); var key := String(inst.sp)
		if int(have.get(key, 0)) >= COPIES and tries < 150: continue        # two of any creature in a deck, whatever its rarity
		have[key] = int(have.get(key, 0)) + 1; out.append({"uid": -100 - out.size(), "sp": inst.sp, "v": inst.v, "mods": inst.mods, "lvl": 1, "grade": "living", "gen": 0})
	G.rng = keep
	var top := 2 + lv / 2; var pool := []                                 # the dearest card they can have: 2 spirit in the first zone, 6 in the last
	for id in SPELL_ORDER:
		if int(SPELLS[id].cost) <= top and rarity_of(id) <= 1 + lv / 3: pool.append(id)      # and the rarer ones only further north: Commons and Uncommons in the first zones, Mythics in the last
	var got := {}
	while out.size() < DECK:
		var id: String = pool[r.randi() % pool.size()]
		if int(got.get(id, 0)) >= COPIES: continue
		got[id] = int(got.get(id, 0)) + 1; out.append(spell_card(id))
	return out

static func can_rally(_s: Dictionary, _side: int, _lane: int) -> String: return "Rallying is no longer part of the Ring"      # 0.56.0: removed; kept so old callers load
static func rally(_s: Dictionary, _side: int, _lane: int) -> bool: return false
