class_name ToolDuel
## 1.24.0: the travel tools are not for sale any more. Each of the eleven belongs to somebody who sits at the back table of the Gilded Hand, one after another,
## and plays for it. A buy-in (what the tool used to cost) is good for three tries. Win one of them and the way is open to everyone who plays in this shop, for
## nothing; lose all three and it takes another buy-in. You play your own deck: twenty cards of your own, none lent by the house.
## Their decks are laid out here card by card and are the same in every save, so that how hard each one is can be worked out: `dev_tools/duels.gd` plays them
## against what a player's deck usually is by then. Each has better cards than the last (their rarity) and plays better (skill, then deep: how far it plans).
## State: G.state.tool_duel = {zone: {"left": tries paid for, "paid": how many buy-ins, "lost": games lost, "seen": the cards they have shown}}. That it has been
## won is in G.state.travel (Travel.won).
const TRIES := 3
const LEVELS := [["Easy", Color("8ee08a")], ["Fair", Color("ffe08a")], ["Tough", Color("ffa860")], ["Master", Color("ff7a8a")]]      # as at the other tables (DB.TAVERN_TIERS)
## cards: "kind:how many:rarity" (0 Common to 4 Mythic; "2,1" gives each of them its own)      spells: "id:how many"
const FOES := {
	"forest": {"name": "Hattie Briggs", "short": "Hattie", "job": "Trims hedges in Thornwood", "level": 0, "skill": 0.10, "deep": 0, "plays": "Plants that block and heal.",
		"cards": ["capling:2:0", "bark_stumpkin:2:0", "bramble_hen:2:0", "thistle_boar:1:0", "burrow_fox:1:0", "meadow_hopper:1:0", "moss_wolf:1:0", "thorn_spider:1:0", "fern_raptor:1:0"], "spells": ["mend:2", "bark:2", "tonic:2", "wild_growth:1", "spark:1"],
		"hello": "You want these shears? Beat me at cards and they're yours. I'm not that good, so go ahead.", "lost": "Good game! Want to go again?", "out": "That was your last try. I'll be here all day if you want more.",
		"won": "You got me! Here, take the shears. Watch your sleeves on those thorns."},
	"autumn": {"name": "Walt Bixby", "short": "Walt", "job": "Keeps bees in Emberleaf Vale", "level": 0, "skill": 0.30, "deep": 0, "plays": "Lots of small, quick creatures.",
		"cards": ["honey_beetle:2:0", "acorn_squirrel:1:0", "leaf_hare:2:0", "thorn_fox:2:1", "harvest_boar:2:1", "ember_owl:1:1", "maple_stag:1:1", "gourd_golem:1:1"], "spells": ["venom:2", "summoning_circle:1", "spark:1", "tonic:1", "quicken:1", "mend:1", "adrenaline:1"],
		"hello": "The wasps up there are mean. My smoker puts them to sleep. Win it and it's yours.", "lost": "Close one. Shuffle up and try me again.", "out": "That was your last try. Come find me when you want another.",
		"won": "Well, I'll be. Take the smoker. Keep it lit, and walk slowly."},
	"coast": {"name": "Captain Dyer", "short": "The captain", "job": "Runs the ferry on the Saltwind Coast", "level": 1, "skill": 0.32, "deep": 0, "plays": "Sea creatures that work together.",
		"cards": ["tide_crab:2:1", "shore_seal:1:1", "reef_jelly:1:1", "tidepool_snail:2:1", "surf_otter:2:2,1", "harbor_pelican:2:1", "salt_gull:1:1", "sea_serpent:1:1"], "spells": ["pack_unity:2", "dart:1", "snare:1", "mend:1", "insight:1", "whet:1", "gust:1"],
		"hello": "My ferry needs repairs, so you'll need a bridge. I have the rope. Show me you can play.", "lost": "Not bad. It takes more than that at sea.", "out": "Three games, three losses. Go fix that deck.",
		"won": "Fair and square. The rope is yours. Tie it tight."},
	"swamp": {"name": "Otis Pickett", "short": "Otis", "job": "Catches eels in Mirefen", "level": 1, "skill": 0.34, "deep": 0, "plays": "Traps and poison.",
		"cards": ["mire_slime:2:1", "mud_eel:2:1", "bog_toad:2:1", "reed_heron:1:1", "marsh_snapper:2:2,1", "lantern_jelly:1:1", "bloom_shambler:1:1", "fen_croc:1:2"], "spells": ["bog_trap:2", "snap_trap:2", "venom:2", "weary:1", "snare:1"],
		"hello": "I walked out of Mirefen in these shoes. Nobody does that without them. Let's play.", "lost": "You stepped right in that one. Try again?", "out": "You're stuck. Come back when you've figured out my traps.",
		"won": "Huh. You saw every trap. Take the shoes. They're broken in."},
	"fungal": {"name": "Dr. Abbott", "short": "Dr. Abbott", "job": "The doctor in Sporehollow", "level": 1, "skill": 0.60, "deep": 0, "plays": "Heals faster than you can hurt her.",
		"cards": ["glow_capling:2:2", "spore_slime:2:2", "mycelid:2:2", "puff_moth:1:1", "rot_toad:1:2", "stalker_spider:1:3", "shelf_tortoise:2:2", "elder_morel:1:2"], "spells": ["siphon:2", "mass_mend:1", "spring:1", "bulwark:1", "wither:1", "plague:1", "mend:1"],
		"hello": "One breath of those spores will put you in my clinic. Beat me and you can have my mask.", "lost": "My cards heal faster than yours hurt. Think about that.", "out": "That's three. Get some rest, then come see me again.",
		"won": "Good work. Wear the mask tight, and don't take it off to talk."},
	"steppe": {"name": "Roy Colter", "short": "Roy", "job": "Guides climbers on Stormcrag Steppe", "level": 2, "skill": 0.63, "deep": 0, "plays": "Charges hard from the first round.",
		"cards": ["steppe_runner:2:2", "thunder_ram:2:2", "storm_hawk:1:2", "grass_viper:2:2", "plains_bison:2:2", "dust_devil:2:2", "prairie_pup:1:2"], "spells": ["rally_cry:1", "overexert:1", "adrenaline:1", "shove:1", "whet:1", "provoke:1", "insight:1", "quicken:1"],
		"hello": "You don't climb the Sheer Cliffs on luck. You climb them with this rig. Win it off me.", "lost": "You hesitated. Don't do that on the cliffs.", "out": "Three falls. Catch your breath, then rope in again.",
		"won": "Strong finish. The rig is yours. Check every knot twice."},
	"desert": {"name": "Leila Amari", "short": "Leila", "job": "Leads caravans across Sunscar Dunes", "level": 2, "skill": 0.74, "deep": 0, "plays": "Picks off your creatures one by one.",
		"cards": ["sand_skink:2:2", "dune_scorpion:2:2", "dust_jackal:1:3", "sun_cobra:2:3,2", "dune_strider:1:2", "prickle_walker:1:2", "dome_tortoise:1:3", "sandstone_golem:2:2"], "spells": ["cull:1", "spikes:1", "pitfall:1", "insight:1", "firebolt:1", "whet:1", "mend:1", "tonic:1"],
		"hello": "I've crossed the dunes forty times. These goggles saved my eyes. Play me for them.", "lost": "You showed me your best card too early.", "out": "Three games. You know my deck now, so use that.",
		"won": "Nicely played. Take the goggles, and bring more water than you think you need."},
	"barrens": {"name": "Edgar Poole", "short": "Edgar", "job": "Digs graves in the Bone Barrens", "level": 2, "skill": 0.80, "deep": 0, "plays": "Gets stronger when creatures die.",
		"cards": ["bone_beetle:2:3", "carrion_bird:1:3", "laughing_hyena:1:2", "clay_lizard:1:3", "rib_stalker:2:3", "tar_slime:2:3", "mesa_ram:1:2", "scarecrow:1:3", "bone_colossus:1:3"], "spells": ["bone_altar:1", "vengeance:1", "soul_pact:1", "exhume:1", "mend:1", "siphon:1", "hex:1", "bone_armor:1"],
		"hello": "The ghosts leave me alone because of this lantern. They won't leave you alone. Shall we?", "lost": "What you beat has a way of coming back. Plan for it.", "out": "That's three for me. I'm patient. Come back any time.",
		"won": "Ha! It's been years since I lost. Keep the lantern lit."},
	"volcanic": {"name": "Greta Stahl", "short": "Greta", "job": "Runs the furnaces in Emberfall", "level": 3, "skill": 1.0, "deep": 2, "plays": "Burns down whatever you play.",
		"cards": ["cinder_imp:2:3", "magma_slime:1:3", "ash_hound:2:3", "ember_salamander:2:3", "furnace_beetle:2:3", "clay_lizard:1:3", "lava_golem:1:4", "ember_drake:1:4"], "spells": ["focus:1", "fireball:2", "firebolt:1", "crescendo:1", "smite:1", "meteor:1", "inferno:1"],
		"hello": "One of these charges turns lava into rock. I don't give them away. Deal the cards.", "lost": "Too slow. You have to stop my fires early.", "out": "You're burned out. Come back with a better deck.",
		"won": "That's how it's done. Here's your charge. Throw it, then step back."},
	"crystal": {"name": "Professor Hobbs", "short": "The professor", "job": "Studies lightning in the Glimmer Highlands", "level": 3, "skill": 1.0, "deep": 1, "plays": "Spell after spell in one round.",
		"cards": ["glimmer_wisp:2:3", "prism_moth:2:3", "shard_lizard:2:4", "geode_crab:1:3", "quartz_ram:1:4", "gem_serpent:2:4", "star_stag:1:4", "crystal_golem:1:4"], "spells": ["arcane_echo:1", "momentum:1", "chain:1", "crescendo:1", "study:1", "zap:1", "doppelganger:1", "fireball:1"],
		"hello": "I've been struck by lightning eleven times. Never while holding this rod. Your move.", "lost": "I knew what you would play three rounds ago.", "out": "A useful experiment. Change one thing in your deck and try again.",
		"won": "Remarkable! I didn't see that coming. The rod is yours."},
	"tundra": {"name": "Ingrid Solberg", "short": "Ingrid", "job": "The best player in Frostreach", "level": 3, "skill": 1.0, "deep": 2, "plays": "Freezes you, then finishes you.",
		"cards": ["snowcap_penguin:2:4", "snow_hare:2:4", "rime_wisp:1:4", "frost_lynx:2:4", "woolly_yak:1:4", "ice_golem:2:4", "winter_elk:2:4"], "spells": ["frost_nova:1", "storm:1", "banish:1", "war_drum:1", "royal_decree:1", "execute:1", "siphon:1", "armory:1"],
		"hello": "I haven't lost a game in nine winters. Beat me and I'll give you the coat off my back.", "lost": "Better. Still not good enough.", "out": "That's three. Most people don't come back. I hope you do.",
		"won": "So that's what losing feels like. Take the coat. You need it more than I do."}}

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
static func strength(cards: Array) -> int:
	## As it is counted everywhere (the hero's deck page, the tournaments): its eight strongest creatures.
	var p: Array = cards.filter(func(c): return not Ring.is_spell(c)).map(func(c): return Ring.power(c)); p.sort(); p.reverse(); return p.slice(0, 8).reduce(func(a, x): return a + int(x), 0)
static func element(z: String) -> String:
	## What most of their creatures are, or "" if there is no such thing.
	var n := {}; var best := ""
	for c in deck(z): if not Ring.is_spell(c): var el := String(Ring.stats(c).el); n[el] = int(n.get(el, 0)) + 1
	for el in n: if best == "" or int(n[el]) > int(n[best]): best = String(el)
	return best if best != "" and int(n[best]) >= 6 else ""
static func beaten_by(el: String) -> String:
	for k in Ring.BEATS: if String(Ring.BEATS[k]) == el: return String(k)
	return ""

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
	return ["\"%s\"" % String(f.won), "Your team already has the %s." % tool if had else "You won the %s! %s" % [tool, "Everyone here has %s now." % ("them" if Travel.plural(z) else "it") if Net.on else "The way into %s is open." % String(DB.BIOME[z].name)]]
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
