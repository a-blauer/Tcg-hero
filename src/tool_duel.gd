class_name ToolDuel
## 1.24.0: the travel tools are not for sale any more. Each of the eleven belongs to somebody who sits at the back table of the Gilded Hand, one after another,
## and plays for it. A buy-in (what the tool used to cost) is good for three tries. Win one of them and the way is open to everyone who plays in this shop, for
## nothing; lose all three and it takes another buy-in. You play your own deck: twenty-five cards of your own, none lent by the house.
## Their decks are laid out here card by card and are the same in every save, so that how hard each one is can be worked out: `dev_tools/duels.gd` plays them
## against what a player's deck usually is by then. Each has rarer cards than the last and plays better (skill, then deep: how far it plans); how rare they are
## makes no difference in the game (1.27.0), so what makes a deck hard is how well its cards go together and how well it is played.
## State: G.state.tool_duel = {zone: {"left": tries paid for, "paid": how many buy-ins, "lost": games lost, "seen": the cards they have shown}}. That it has been
## won is in G.state.travel (Travel.won).
const TRIES := 3
const LEVELS := [["Easy", Color("8ee08a")], ["Fair", Color("ffe08a")], ["Tough", Color("ffa860")], ["Master", Color("ff7a8a")]]      # as at the other tables (DB.TAVERN_TIERS)
## cards: "kind:how many:rarity" (0 Common to 4 Mythic; "2,1" gives each of them its own)      spells: "id:how many"
const FOES := {
	"forest": {"name": "Hattie Briggs", "short": "Hattie", "job": "Trims the hedges in the park", "level": 0, "skill": -0.25, "deep": 0, "plays": "Plants that block and heal.",
		"cards": ["capling:2:0", "bark_stumpkin:2:0", "bramble_hen:2:0", "honey_beetle:2:0", "thistle_boar:1:0", "burrow_fox:1:0", "thorn_spider:1:0", "elder_bear:1:0", "clover_stag:1:0", "dew_slime:1:0", "pasture_ram:1:0"], "spells": ["mend:2", "bark:2", "tonic:2", "wild_growth:2", "spark:1", "snare:1"],
		"hello": "You want these shears? Beat me at cards, and they're yours. I'm not very good at it.", "lost": "Good game! Do you want to play again?", "out": "That was your last try. You can pay for more tries if you like.",
		"won": "You beat me! Here are the shears. Be careful with the thorns."},
	"autumn": {"name": "Walt Bixby", "short": "Walt", "job": "Keeps bees outside of town", "level": 0, "skill": 0.06, "deep": 0, "plays": "Lots of small, quick creatures.",
		"cards": ["leaf_hare:2:0", "meadow_hopper:2:0", "thorn_fox:2:1", "acorn_squirrel:1:0", "honey_beetle:1:0", "ember_owl:1:1", "harvest_boar:1:1", "maple_stag:1:1", "gourd_golem:1:1", "burrow_fox:1:0", "moss_wolf:1:1", "fern_raptor:1:1"], "spells": ["venom:2", "summoning_circle:1", "spark:1", "tonic:1", "quicken:1", "mend:1", "adrenaline:1", "whet:1", "insight:1"],
		"hello": "The wasps down there are mean. My smoker puts them to sleep. Beat me, and it's yours.", "lost": "That was close. Do you want to try again?", "out": "That was your last try. Come back when you want another one.",
		"won": "You won! Here's the smoker. Keep it lit, and walk slowly."},
	"coast": {"name": "Captain Dyer", "short": "The captain", "job": "Runs the ferry on the river", "level": 1, "skill": 0.17, "deep": 0, "plays": "Sea creatures that work together.",
		"cards": ["tide_crab:2:1", "shore_seal:2:1", "tidepool_snail:2:1", "harbor_pelican:2:1", "surf_otter:2:2,1", "salt_gull:2:1", "reef_jelly:2:1", "sea_serpent:1:1"], "spells": ["pack_unity:1", "kin_fury:1", "snare:1", "mend:2", "insight:1", "bark:1", "gust:1", "mass_mend:1", "spark:1"],
		"hello": "You need bridges down there, and I have the rope for them. Beat me, and you can have it.", "lost": "Not bad, but not good enough. Do you want to try again?", "out": "You lost all three games. Change your deck a little, and come back.",
		"won": "You won, fair and square. Here's the rope. Tie it tight."},
	"swamp": {"name": "Otis Pickett", "short": "Otis", "job": "Catches eels in the marsh", "level": 1, "skill": 0.25, "deep": 0, "plays": "Traps and poison.",
		"cards": ["mire_slime:2:1", "mud_eel:2:1", "marsh_snapper:2:2,1", "bog_toad:2:1", "reef_jelly:1:1", "reed_heron:1:1", "lantern_jelly:2:1", "bloom_shambler:1:1", "fen_croc:1:2", "thorn_spider:1:1"], "spells": ["bog_trap:2", "snap_trap:2", "venom:2", "pitfall:1", "snare:1", "plague:1", "vengeance:1"],
		"hello": "You can't walk through the mud down there without these shoes. Beat me, and they're yours.", "lost": "You walked right into my trap. Do you want to try again?", "out": "That was your last try. Watch out for my traps next time.",
		"won": "You didn't fall for a single trap! Here are the shoes."},
	"fungal": {"name": "Dr. Abbott", "short": "Dr. Abbott", "job": "The town doctor", "level": 1, "skill": 0.42, "deep": 0, "plays": "Heals faster than you can hurt her.",
		"cards": ["glow_capling:2:2", "shelf_tortoise:2:2", "spore_slime:1:2", "puff_moth:1:1", "mycelid:2:2", "honey_beetle:2:1", "bark_stumpkin:1:2", "maple_stag:1:2", "stalker_spider:1:3", "elder_morel:1:2", "gloom_bat:1:2"], "spells": ["siphon:2", "mass_mend:1", "spring:1", "bulwark:1", "tonic:1", "plague:1", "stoneskin:1", "feast:1", "mend:1"],
		"hello": "The air down there will make you sick. Beat me, and you can have my mask.", "lost": "I can heal faster than you can hurt me. Do you want to try again?", "out": "That was your last try. Get some rest, and then come back.",
		"won": "Well done. Here's the mask. Don't take it off down there."},
	"steppe": {"name": "Roy Colter", "short": "Roy", "job": "Guides climbers in the mountains", "level": 2, "skill": 0.58, "deep": 0, "plays": "Charges hard from the first round.",
		"cards": ["steppe_runner:2:2", "thunder_ram:2:2", "dust_devil:2:2", "prairie_pup:2:2", "grass_viper:1:2", "thistle_boar:1:2", "fern_raptor:1:3", "storm_hawk:2:2", "plains_bison:1:2", "meadow_hopper:1:2"], "spells": ["rally_cry:1", "overexert:1", "adrenaline:1", "war_drum:1", "whet:1", "zap:1", "overcharge:1", "quicken:1", "blood_rite:1", "fury:1"],
		"hello": "You need this climbing rig to get across the chasms. Beat me, and it's yours.", "lost": "You waited too long. Do you want to try again?", "out": "That was your last try. Take a break, and then come back.",
		"won": "You won! Here's the rig. Check every knot twice."},
	"desert": {"name": "Leila Amari", "short": "Leila", "job": "Leads caravans across the desert", "level": 2, "skill": 0.36, "deep": 0, "plays": "Picks off your creatures one by one.",
		"cards": ["dune_scorpion:2:2", "dune_strider:1:2", "sun_cobra:2:3", "sand_skink:2:2", "dust_jackal:1:3", "prickle_walker:2:2", "dome_tortoise:2:3,2", "sandstone_golem:2:3", "burrow_fox:1:2"], "spells": ["cull:1", "firebolt:1", "mend:1", "spikes:1", "insight:1", "pitfall:1", "tonic:1", "wither:1", "venom:1", "zap:1"],
		"hello": "These goggles keep the sand out of your eyes. Beat me, and they're yours.", "lost": "You played your best card too early. Do you want to try again?", "out": "That was your last try. You've seen my deck now. Use that next time.",
		"won": "That was a good game. Here are the goggles. Take a lot of water with you, too."},
	"barrens": {"name": "Edgar Poole", "short": "Edgar", "job": "Digs the graves at the old cemetery", "level": 2, "skill": 1.0, "deep": 0, "plays": "Gets stronger when creatures die.",
		"cards": ["bone_beetle:2:3", "carrion_bird:2:3", "laughing_hyena:2:3", "rib_stalker:2:3", "sand_skink:2:3", "mud_eel:1:3", "candle_wisp:1:3", "spore_slime:1:3", "gourd_golem:1:3", "bone_colossus:1:3"], "spells": ["bone_altar:1", "second_wind:1", "devour:1", "scavenge:1", "ossuary_bell:1", "blood_rite:1", "zap:1", "siphon:1", "exhume:1", "heirloom:1"],
		"hello": "The ghosts down there are afraid of this lantern. Beat me, and you can have it.", "lost": "My creatures keep coming back. You have to plan for that. Do you want to try again?", "out": "That was your last try. Come back any time.",
		"won": "It's been years since I lost a game! Here's the lantern. Keep it lit."},
	"volcanic": {"name": "Greta Stahl", "short": "Greta", "job": "Runs the furnaces at the foundry", "level": 3, "skill": 1.0, "deep": 2, "plays": "Burns down whatever you play.",
		"cards": ["cinder_imp:2:3", "magma_slime:2:3", "furnace_beetle:2:3", "ember_drake:2:4,3", "soot_bat:2:3", "ash_hound:2:3", "sun_cobra:2:3", "lava_golem:1:4"], "spells": ["fireball:2", "firebolt:1", "zap:1", "spark:1", "crescendo:1", "smite:1", "inferno:1", "meteor:1", "chain:1"],
		"hello": "These charges turn lava into rock. Beat me, and I'll give you some.", "lost": "You were too slow. You have to stop my fires early. Do you want to try again?", "out": "That was your last try. Come back with a better deck.",
		"won": "Well played! Here are the charges. Throw one, and then step back."},
	"crystal": {"name": "Professor Hobbs", "short": "The professor", "job": "Studies lightning at the university", "level": 3, "skill": 1.0, "deep": 2, "plays": "Spell after spell in one round.",
		"cards": ["glimmer_wisp:2:4,3", "quartz_ram:2:4,3", "shard_lizard:2:4", "burrow_fox:2:3", "prism_moth:1:3", "furnace_beetle:1:3", "harvest_boar:1:3", "archive_serpent:2:4", "star_stag:1:4", "boss_lich_owl:1:4"], "spells": ["zap:2", "spark:1", "venom:1", "arcane_echo:1", "momentum:1", "chain:1", "crescendo:1", "insight:1", "firebolt:1"],
		"hello": "This rod keeps the lightning away from you. Beat me, and it's yours.", "lost": "I knew what you were going to play. Do you want to try again?", "out": "That was your last try. Change something in your deck, and come back.",
		"won": "I didn't expect that! Well played. The rod is yours."},
	"tundra": {"name": "Ingrid Solberg", "short": "Ingrid", "job": "The best player in the north", "level": 3, "skill": 1.0, "deep": 2, "plays": "Freezes you, then finishes you.",
		"cards": ["snow_hare:2:4", "rime_wisp:2:4", "frost_lynx:2:4", "tusk_seal:2:4", "stalker_spider:1:4", "woolly_yak:2:4", "winter_elk:2:4", "ice_golem:1:4", "boss_tundra:1:4"], "spells": ["frost_nova:1", "storm:1", "banish:1", "war_drum:1", "siphon:1", "zap:1", "snare:1", "execute:1", "venom:1", "overcharge:1"],
		"hello": "You'll freeze down there without a warm coat. Beat me, and you can have mine.", "lost": "That was better than most people do. Do you want to try again?", "out": "That was your last try. I hope you'll come back.",
		"won": "I haven't lost in years. Well played! Here's the coat. Stay warm."}}

static func foe(z: String) -> Dictionary: return FOES[z]
static func who(z: String) -> String: return String(FOES[z].name)
static func place() -> String: return String(DB.SHOPS["tavern"].name)
static func actor(z: String) -> String: return "actors/rival_" + z
static func now() -> String: return Travel.next()      # whose turn it is to sit at the back table: the zone whose tool is next, or "" when all are won
static func number(z: String) -> int: return FOES.keys().find(z) + 1

# ------------------------------------------------------------------ their deck
static func deck(z: String) -> Array: return cards_of(FOES[z].cards, FOES[z].spells)
static func cards_of(cards: Array, spells: Array) -> Array:
	var out := []
	for w: String in cards:
		var q := w.split(":"); var vs := q[2].split(",")
		for i in int(q[1]): out.append({"uid": -100 - out.size(), "sp": q[0], "v": int(vs[mini(i, vs.size() - 1)]), "mods": [], "lvl": 1, "grade": "living", "gen": 0})
	for w: String in spells:
		var q2 := w.split(":")
		for i in int(q2[1]): out.append(Ring.spell_card(q2[0]))
	return out

# ------------------------------------------------------------------ the buy-in and the tries
static func book(z: String) -> Dictionary:
	if not (G.state.get("tool_duel") is Dictionary): G.state["tool_duel"] = {}
	if not G.state.tool_duel.has(z): G.state.tool_duel[z] = {"left": 0, "paid": 0, "lost": 0, "seen": []}
	return G.state.tool_duel[z]
static func _look(z: String) -> Dictionary: return (G.state.get("tool_duel", {}) as Dictionary).get(z, {})      # the same without writing anything
static func left(z: String) -> int: return clampi(int(_look(z).get("left", 0)), 0, TRIES)
static func met(z: String) -> bool: return int(_look(z).get("paid", 0)) > 0
static func own_cards() -> int: return mini(G.ring_deck().size(), Ring.DECK)
static func why(z: String) -> String:
	## Why you cannot sit down with them just now, or "".
	if Travel.mine(z): return "You already won the %s." % Travel.name_of(z)
	if now() != z: return "Beat %s first." % who(now())
	if own_cards() < Ring.DECK: return "You need %d cards of your own in your deck. You have %d." % [Ring.DECK, own_cards()]
	if left(z) <= 0 and G.funds() < Travel.price(z): return "You need %s more gold for the buy-in." % Coin.s(Travel.price(z) - G.funds())
	return ""
static func pay(z: String) -> bool:
	## The buy-in: three tries.
	if left(z) > 0 or why(z) != "" or not G.pay({"gold": int(Travel.TOOLS[z].price)}): return false
	var b := book(z); b.left = TRIES; b.paid = int(b.paid) + 1; G.state.stats["buyins"] = int(G.state.stats.get("buyins", 0)) + 1; G.changed.emit(); return true
static func sit(z: String) -> bool:
	## One try is used up as the cards are dealt, so leaving the table early is a loss.
	if why(z) != "" or (left(z) <= 0 and not pay(z)): return false
	book(z).left = left(z) - 1; G.changed.emit(); return true
static func tries(n: int) -> String: return "%d %s left" % [n, "try" if n == 1 else "tries"]
static func deck_line() -> String:
	## What to do about a deck that is not full yet.
	var n := Ring.DECK - own_cards(); var deck_: Array = G.state.player.deck
	var some: bool = G.binder().any(func(c): return not c.has("spell") and not deck_.has(int(c.uid)) and G.deck_copies(String(c.sp)) < Ring.COPIES) or G.spells().keys().any(func(id): return G.spell_in_deck(String(id)) < mini(Ring.COPIES, G.spell_free(String(id))))
	return ("Put %d more of your own cards in your deck (%s)" % [n, G.key_name("cards")]) if some else "Make %d more %s for your own deck" % [n, "card" if n == 1 else "cards"]

# ------------------------------------------------------------------ a game
static func game(z: String) -> Dictionary:
	## What the card table is told (RingWindow). sit() has been called for this game; "again" does it for the next.
	var f: Dictionary = FOES[z]
	var cfg := {"title": place(), "name": who(z), "short": String(f.short), "deck": deck(z), "skill": float(f.skill), "deep": int(f.deep), "actor": actor(z), "hue": -1.0, "face": actor(z), "own": true, "duel": z, "can_again": false,
		"again_says": _again_says.bind(z), "on_again": _again.bind(z), "saw": _saw.bind(z), "on_leave": _left_early.bind(z)}
	cfg["on_end"] = func(w: int) -> Array: var had := Travel.mine(z); var rows := _ended(w, z); cfg["won_tool"] = w == 0 and not had and Travel.mine(z); return rows
	return cfg
static func _ended(w: int, z: String) -> Array:
	var f: Dictionary = FOES[z]; var tool := Travel.name_of(z); var b := book(z); var had := Travel.mine(z)      # (a friend may have won it while this game went on)
	if w < 0: b.left = mini(TRIES, left(z) + 1); G.changed.emit(); return ["A draw doesn't use up a try. You have %s." % tries(left(z))]
	if w > 0:
		b.lost = int(b.lost) + 1; G.changed.emit()
		if had: return ["Your team already has the %s." % tool]
		return ["\"%s\"" % String(f.lost if left(z) > 0 else f.out), ("You have %s." % tries(left(z))) if left(z) > 0 else "Another %d tries cost %s gold." % [TRIES, Coin.s(Travel.price(z))]]
	Travel.win(z)
	return ["\"%s\"" % String(f.won), "Your team already has the %s." % tool if had else "You won the %s! %s" % [tool, "Everyone here has %s now." % ("them" if Travel.plural(z) else "it") if Net.on else "The lift can go to %s now." % String(DB.BIOME[z].name)]]
static func _again_says(w: int, z: String) -> String:
	## What the button at the end says, or "" for none.
	if Travel.mine(z) or w == 0: return ""
	if left(z) > 0: return "Try again (%d left)" % left(z)
	return "Pay %s to play" % Coin.s(Travel.price(z)) if why(z) == "" else ""
static func _again(rw, z: String) -> void:
	var paid := left(z) == 0
	if not sit(z): Sfx.play("error"); return
	Sfx.play("coin" if paid else "ui_click", 0.7); rw._start()
static func _saw(key: String, z: String) -> void:
	var s: Array = book(z).seen
	if not s.has(key): s.append(key)
static func _left_early(z: String) -> void:
	if Travel.mine(z): return
	book(z).lost = int(book(z).lost) + 1; G.toast.emit("You left the table, so you lost that try. %s" % ("You have %s." % tries(left(z)) if left(z) > 0 else "It was your last one."), "house"); G.changed.emit()
