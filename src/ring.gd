class_name Ring
extends RefCounted
## The Ring: the card game of the islands.
##
## Each player brings a deck of twenty-five cards: creatures, spells and utility cards. At the start of every round you draw until you hold four, and then
## choose: one more card or one more spirit (2.1.0; it was one card a round, from a hand of three). Playing a creature card puts the creature itself into an
## empty lane; every round each creature strikes once, fastest first: the creature facing it in its lane, or the other player if nothing stands in the way.
## Spells are used once; utility cards stay in play or give you cards and spirit. Whatever falls or is used is gone for the rest of the match. Spirit pays for
## cards: you gain two every round and keep what you do not spend, up to ten. Every creature does something of its own (data/ring_cards.json). A player has
## twenty health; the first to run out loses.

const LANES := 3
## How a master weighs things (see _deep_turn). Three hundred games a setting showed no real difference between settings near these
## (58 to 63 wins in a hundred against the old careful opponent), so they are left plain. (They were measured with a simulator of their own, gone since 1.27.0.)
static var T_HOLD := 0.15       # what committing one more card costs, all else equal
static var T_FREE := 0.3        # what a point of attack with nothing in front of it is worth
static var T_BLEND := 0.65      # how much the round after counts against this one
static var T_SHORT := 7         # how many of the best plays get the longer look
static var T_NOISE := 12.0      # how far a careless player misjudges a play (times 1 - skill). 0.91.0: was 8; with spirit banked, stopping early costs a careless player little, so their misjudged plays carry the difference (the tavern's tiers stay apart)
const HEALTH := 20                # 2.1.0: his word (it was 16), with the bigger deck and hand
const MAX_ROUNDS := 20
const HAND := 4                   # 2.1.0: at the start of every round you draw until you hold this many. (It was one card a round: "right now you almost always have very few cards in hand")
const LOAN := 1                   # 2.1.0: the extra spirit you may choose is borrowed: this much less in the next round ("lets do borrowed"). Given away, it won 93 games of 100 against the card
## 0.91.0: spirit is banked. You start with START, gain INCOME at the start of every round and keep what you do not spend, up to CAP.
## Ten is five rounds of income: enough to save for the dearest card in the game (6) with a cheap one beside it, not enough to hoard a
## whole match away and drop it in one turn. Three in round one lets either a 3-cost creature or two cheap cards open the match.
const START_SPIRIT := 1
const INCOME := 2
const CAP := 10
## 1.27.0: the words a creature can have on its card besides what is written on it: [name, what it does]. There are eleven, and each is on at least two cards.
## What only one card does is written out on that card (data/ring_cards.json), so there is no word to learn for it.
const KW := {
	"guard": ["Guard", "Enemies that would hit you attack this creature instead, for 1 less damage."],
	"swift": ["Swift", "Attacks before creatures without Swift."],
	"charge": ["Charge", "+2 attack on the round it is played."],
	"flying": ["Flying", "Creatures that can't fly deal only 1 damage to it."],
	"trample": ["Trample", "Extra damage from a killing hit carries over to your opponent."],
	"lifelink": ["Lifelink", "You heal for the damage it deals to your opponent."],
	"poison": ["Poison", "What it hits takes 1 damage at the end of every round."],
	"chill": ["Chill", "What it hits has 2 less attack until the end of next round."],
	"thorns": ["Thorns", "Creatures that attack it take 1 damage."],
	"sturdy": ["Sturdy", "Takes 1 less damage from attacks."],
	"regenerate": ["Regenerate", "The first time it would die, it stays at 1 health."]}
## The mark each keyword has on the table, beside the creature.
const KW_ICON := {"guard": "shield", "swift": "boot", "charge": "w_sword_4", "flying": "feather", "trample": "g_feet_4", "lifelink": "heart", "poison": "gel", "thorns": "flint", "sturdy": "stone", "chill": "el_frost", "regenerate": "egg"}
const KW_ORDER := ["guard", "swift", "charge", "flying", "trample", "lifelink", "poison", "thorns", "sturdy", "chill", "regenerate"]
## Two more words the cards use, for whoever points at them.
const WORDS := {"ward": ["Ward", "Blocks the next damage that creature would take. Then it is gone."], "stun": ["Stun", "A stunned creature misses its next attack."],
	"poison": ["Poison", "A poisoned creature takes 1 damage at the end of every round."], "chill": ["Chill", "A chilled creature has 2 less attack until the end of next round."]}

# ------------------------------------------------------------------ 1.27.0: the creature cards
## Every creature card does something no other one does, or has more attack, health or speed than you can get for its cost anywhere else. How rare a copy is
## changes how it looks and what it sells for, and nothing in a match. data/ring_cards.json has a row for each: cost, atk, hp, spd (1 to 9), its keywords (kw),
## what it does (fx, with its number n), the words on the card (text), what to use it for (tip) and the kinds of deck it belongs in (deck).
## What an fx means is told by how it begins: play_ when it is played, die_ when it dies, end_ at the end of every round, hurt_ when it is damaged or attacked,
## kill_ when it kills, mourn_ when an ally dies, cast_ when you cast a spell. The rest are always so. They are all worked out below, each in one place.
const CARDS := "res://data/ring_cards.json"
const LOOK := {"moss_wolf": "bite", "fern_raptor": "charge", "frost_lynx": "bite", "bog_toad": "spit", "thorn_fox": "bite", "stalker_spider": "sting", "rib_stalker": "bite", "gargoyle": "slam", "boss_broodmother": "sting", "bloom_shambler": "volley", "tusk_seal": "slam"}      # how a creature strikes on the table: only a picture
const DOES := {"play_draw": "Draws a card", "play_refill": "Draws cards", "play_twin": "Finds its twin", "play_regain": "Spell returned", "play_steal": "Steals spirit", "play_push": "Pushes it aside", "play_swallow": "Swallows it", "play_eat": "Destroys it", "play_mimic": "Copies it", "play_raise": "Raises the dead", "play_untrap": "Breaks traps", "play_break": "Breaks a card", "asleep": "Asleep", "start_ward": "Ward"}      # what a creature does as it is played, where the numbers do not show it
static var _rows := {}
static var _made := {}
static func rows() -> Dictionary:
	if _rows.is_empty():
		_rows = JSON.parse_string(FileAccess.get_file_as_string(CARDS))
		for sp in _rows:
			for f in ["cost", "atk", "hp", "spd", "n"]: _rows[sp][f] = int(_rows[sp][f])
	return _rows
static func row(sp: String) -> Dictionary:
	## A creature's row. One that has none (a species added later) is a plain body for its size.
	if rows().has(sp): return _rows[sp]
	var t: int = clampi(int(DB.species[sp].tier), 1, 6); return {"cost": t, "atk": t + 1, "hp": 2 * t + 1, "spd": 5, "kw": [], "fx": "", "n": 0, "text": "", "tip": "", "deck": ""}
static func stats(card: Dictionary) -> Dictionary:
	## What a creature card is in a match. It is the same for every copy of a card, and nobody may change it: what a match does to a creature is kept with the creature (_unit).
	var sp := String(card.sp)
	if card.has("tok"): return _token_stats(card)
	if not _made.has(sp):
		var r := row(sp); var look := String(LOOK.get(sp, DB.species[sp].attack))
		_made[sp] = {"hp": int(r.hp), "atk": int(r.atk), "spd": int(r.spd), "cost": int(r.cost), "pat": look if look != "leap" else "bite", "el": String(DB.species[sp].element), "kw": r.kw, "tr": String(r.fx), "tn": int(r.n), "text": String(r.text), "tip": String(r.tip)}
	return _made[sp]
static func _token_stats(card: Dictionary) -> Dictionary:
	## A creature another card makes: a spiderling, half a slime. tok: [attack, health, what it is called].
	var t: Array = card.tok; return {"hp": int(t[1]), "atk": int(t[0]), "spd": 5, "cost": 0, "pat": "bite", "el": String(DB.species[card.sp].element), "kw": [], "tr": "", "tn": 0, "text": "", "tip": "", "name": String(t[2])}
static func name_of(card: Dictionary) -> String: return String(SPELLS[card.spell].name) if is_spell(card) else (String(card.tok[2]) if card.has("tok") else String(DB.species[card.sp].name))
static func kw_names(kws: Array) -> String:
	var out := []
	for k in KW_ORDER:
		if kws.has(k): out.append(String(KW[k][0]))
	return ", ".join(out)
static func rules_text(st: Dictionary) -> String:
	## Its keywords and what it does as one line of plain words: "Guard, Thorns. End of round: it heals 3."
	var k := kw_names(st.get("kw", [])); var t := String(st.get("text", ""))
	return (k + "." if k != "" else "") + (" " if k != "" and t != "" else "") + t
static func glossary(kws: Array) -> Array:
	## "Guard: Enemies that would hit you attack this creature instead." for each keyword it has.
	var out := []
	for k in KW_ORDER:
		if kws.has(k): out.append("%s: %s" % [KW[k][0], KW[k][1]])
	return out

const DECK := 25                # cards to a deck: creatures, spells and utility together (2.1.0: it was 20)
const COPIES := 2               # 1.6.0: two of any card in a deck (it was one), a spell by name, a creature by kind whatever its rarity
const HAND_MAX := 7
## Spell cards are used once and gone. Utility cards stay on your side of the table for the rest of the match (one of each at a time), or
## give you cards and spirit. kind: "spell" or "utility". on: what it is aimed at ("foe" a rival creature, "own" one of yours, "" nothing).
## op and n say what it does (see cast). Stronger cards cost more spirit. 0.91.0: re-costed for banked spirit (two a round): most cards
## that cost 3 or more cost one or two less, so that a round's income still buys a real play.
const SPELLS := {
	"spark": {"name": "Spark", "kind": "spell", "cost": 1, "on": "foe", "op": "dmg", "n": 2, "text": "Deal 2 damage to a creature."},
	"firebolt": {"name": "Firebolt", "kind": "spell", "cost": 2, "on": "foe", "op": "dmg", "n": 4, "text": "Deal 4 damage to a creature."},
	"fireball": {"name": "Fireball", "kind": "spell", "cost": 3, "on": "foe", "op": "blast", "n": 5, "text": "Deal 5 damage to a creature and 1 to those next to it."},
	"banish": {"name": "Banish", "kind": "spell", "cost": 5, "on": "foe", "op": "kill", "n": 99, "text": "Destroy a creature."},
	"cull": {"name": "Cull", "kind": "spell", "cost": 2, "on": "foe", "op": "kill", "n": 3, "text": "Destroy a creature with 3 health or less."},
	"storm": {"name": "Hailstorm", "kind": "spell", "cost": 3, "on": "", "op": "dmg_all", "n": 2, "text": "Deal 2 damage to every enemy creature."},
	"dart": {"name": "Dart", "kind": "spell", "cost": 2, "on": "", "op": "face", "n": 3, "text": "Deal 3 damage to your opponent."},
	"meteor": {"name": "Meteor", "kind": "spell", "cost": 4, "on": "", "op": "face", "n": 4, "text": "Deal 4 damage to your opponent."},
	"snare": {"name": "Snare", "kind": "spell", "cost": 1, "on": "foe", "op": "stun", "n": 1, "text": "Stun a creature. It misses its next attack."},
	"venom": {"name": "Venom", "kind": "spell", "cost": 1, "on": "foe", "op": "venom", "n": 1, "text": "Deal 1 damage to a creature and poison it for 1 more each round."},
	"wither": {"name": "Wither", "kind": "spell", "cost": 1, "on": "foe", "op": "atk", "n": -2, "text": "Give a creature -2 attack for the match."},
	"gust": {"name": "Gust", "kind": "spell", "cost": 3, "on": "foe", "op": "bounce", "n": 1, "text": "Return an enemy creature to its owner's hand. Draw a card."},
	"mend": {"name": "Mend", "kind": "spell", "cost": 1, "on": "own", "op": "heal", "n": 3, "text": "Heal one of your creatures by 3."},
	"whet": {"name": "Whetstone", "kind": "spell", "cost": 1, "on": "own", "op": "atk", "n": 2, "text": "Give one of your creatures +2 attack for the match."},
	"fury": {"name": "Fury", "kind": "spell", "cost": 2, "on": "own", "op": "atk", "n": 3, "text": "Give one of your creatures +3 attack for the match."},
	"bark": {"name": "Barkskin", "kind": "spell", "cost": 1, "on": "own", "op": "hp", "n": 2, "text": "Give one of your creatures 2 health."},
	"ward": {"name": "Ward", "kind": "spell", "cost": 1, "on": "own", "op": "shield", "n": 1, "text": "Block the next damage one of your creatures would take."},
	"quicken": {"name": "Quicken", "kind": "spell", "cost": 0, "on": "own", "op": "haste", "n": 1, "text": "Make one of your creatures attack first this round."},
	"frenzy": {"name": "Frenzy", "kind": "spell", "cost": 2, "on": "own", "op": "twice", "n": 1, "text": "Make one of your creatures attack twice this round."},
	"recall": {"name": "Recall", "kind": "spell", "cost": 0, "on": "own", "op": "bounce", "n": 1, "text": "Return one of your creatures to your hand, fully healed."},
	"tonic": {"name": "Tonic", "kind": "spell", "cost": 1, "on": "", "op": "heal_me", "n": 4, "text": "You heal 4."},
	"feast": {"name": "Banquet", "kind": "spell", "cost": 2, "on": "", "op": "heal_me", "n": 6, "draw": 1, "text": "You heal 6. Draw a card."},
	"insight": {"name": "Insight", "kind": "utility", "cost": 1, "on": "", "op": "draw", "n": 2, "text": "Draw 2 cards."},
	"study": {"name": "Deep Study", "kind": "utility", "cost": 2, "on": "", "op": "draw", "n": 3, "text": "Draw 3 cards."},
	"kindle": {"name": "Kindle", "kind": "utility", "cost": 1, "on": "", "op": "spirit", "n": 1, "later": true, "text": "Next round you gain 1 more spirit. Draw a card."},
	"wellspring": {"name": "Wellspring", "kind": "utility", "cost": 3, "on": "", "op": "aura", "n": 1, "text": "Stays in play. You gain 1 more spirit every round. Draw a card."},
	"war_drum": {"name": "War Drum", "kind": "utility", "cost": 3, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your creatures have +1 attack."},
	"spring": {"name": "Healing Spring", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your creatures heal 1 every round."},
	"spikes": {"name": "Spike Pit", "kind": "utility", "cost": 1, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Enemy creatures take 1 damage when played."},
	"lantern": {"name": "Scholar's Lantern", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Draw 1 more card every round."},
	"bulwark": {"name": "Bulwark", "kind": "utility", "cost": 1, "on": "", "op": "aura", "n": 1, "text": "Stays in play. You take 1 less damage from every attack."},
	"focus": {"name": "Focus Stone", "kind": "utility", "cost": 0, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your damage spells deal 1 more damage."},
	# ---- 0.59.0: thirty-four more. New kinds: a TRAP lies face down until the rival sets it off; GEAR is worn by one of your creatures until it falls;
	# a FIELD changes the rules for both players until another field replaces it. Some cards cost health, a creature, or next round's spirit.
	"zap": {"name": "Zap", "kind": "spell", "cost": 1, "on": "foe", "op": "ping", "n": 1, "text": "Deal 1 damage to a creature. Draw a card."},
	"siphon": {"name": "Siphon", "kind": "spell", "cost": 2, "on": "foe", "op": "drain", "n": 3, "text": "Deal 3 damage to a creature. You heal 2."},
	"smite": {"name": "Smite", "kind": "spell", "cost": 4, "on": "foe", "op": "dmg", "n": 7, "text": "Deal 7 damage to a creature."},
	"chain": {"name": "Chain Lightning", "kind": "spell", "cost": 3, "on": "foe", "op": "chain", "n": 3, "text": "Deal 3 damage to a creature, 2 to another and 1 to a third."},
	"inferno": {"name": "Inferno", "kind": "spell", "cost": 6, "on": "", "op": "dmg_all", "n": 4, "text": "Deal 4 damage to every enemy creature."},
	"crescendo": {"name": "Crescendo", "kind": "spell", "cost": 2, "on": "foe", "op": "combo", "n": 2, "text": "Deal 2 damage to a creature, +2 for each spell you cast earlier this round."},
	"execute": {"name": "Execute", "kind": "spell", "cost": 3, "on": "foe", "op": "kill", "n": 6, "text": "Destroy a creature with 6 health or less."},
	"plague": {"name": "Plague", "kind": "spell", "cost": 3, "on": "", "op": "poison_all", "n": 1, "text": "Deal 1 damage to every enemy creature and poison them all."},
	"frost_nova": {"name": "Frost Nova", "kind": "spell", "cost": 4, "on": "", "op": "stun_all", "n": 1, "text": "Stun every enemy creature."},
	"rally_cry": {"name": "Rally Cry", "kind": "spell", "cost": 2, "on": "", "op": "atk_round", "n": 2, "text": "Your creatures have +2 attack this round."},
	"stoneskin": {"name": "Stoneskin", "kind": "spell", "cost": 2, "on": "own", "op": "hp", "n": 6, "text": "Give one of your creatures 6 health."},
	"mass_mend": {"name": "Mass Mend", "kind": "spell", "cost": 2, "on": "", "op": "heal_all", "n": 2, "text": "Heal each of your creatures by 2."},
	"cleanse": {"name": "Cleanse", "kind": "spell", "cost": 0, "on": "own", "op": "cleanse", "n": 1, "text": "Cure your creature of poison, stun, chill and lost attack. Heal it by 1."},
	"second_wind": {"name": "Second Wind", "kind": "spell", "cost": 1, "on": "", "op": "revive", "n": 1, "text": "Return your most recently killed creature to your hand."},
	"bargain": {"name": "Bargain", "kind": "utility", "cost": 1, "on": "", "op": "pact", "n": 2, "lose": 2, "text": "Draw 2 cards. You lose 2 health."},
	"soul_pact": {"name": "Soul Pact", "kind": "utility", "cost": 1, "on": "", "op": "pact", "n": 3, "lose": 4, "text": "Draw 3 cards. You lose 4 health."},
	"offering": {"name": "Offering", "kind": "utility", "cost": 1, "on": "own", "op": "sacrifice", "n": 2, "spirit": 1, "text": "Sacrifice one of your creatures. Draw 2 cards and gain 1 spirit."},
	"overcharge": {"name": "Overcharge", "kind": "utility", "cost": 0, "on": "", "op": "surge", "n": 2, "debt": 2, "text": "Gain 2 spirit and draw a card. Next round you gain 2 less."},
	"dispel": {"name": "Dispel", "kind": "spell", "cost": 1, "on": "", "op": "dispel", "n": 1, "text": "Destroy enemy traps, their newest utility card and the field."},
	"armory": {"name": "Armory", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Creatures you play start with a ward."},
	"bone_altar": {"name": "Bone Altar", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Losing a creature deals 1 damage to your opponent."},
	"toll_gate": {"name": "Toll Gate", "kind": "utility", "cost": 1, "on": "", "op": "aura", "n": 1, "text": "Stays in play. Your opponent's spell, trap, gear and field cards cost 1 more."},
	"snap_trap": {"name": "Snap Trap", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 2, "text": "The next creature your opponent plays takes 2 damage."},
	"hush": {"name": "Hush", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next spell your opponent casts does nothing."},
	"vengeance": {"name": "Vengeance", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 3, "text": "When one of your creatures dies, your opponent takes 3 damage."},
	"pitfall": {"name": "Pitfall", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 2, "text": "The next creature to hit you directly takes 2 damage and is stunned."},
	"thorn_mail": {"name": "Thorn Mail", "kind": "gear", "cost": 2, "on": "own", "op": "equip", "n": 1, "text": "It gains 2 health and has Thorns."},
	"lifeline": {"name": "Lifeline", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Regenerate: the first time it would die, it stays at 1 health."},
	"twin_fang": {"name": "Twin Fang", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "Each time it attacks, your opponent also takes 1 damage."},
	"banner": {"name": "Banner", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It and the creatures next to it have +1 attack."},
	"full_moon": {"name": "Full Moon", "kind": "field", "cost": 1, "on": "", "op": "field", "n": 1, "text": "Every creature has +1 attack. Draw a card."},
	"drought": {"name": "Drought", "kind": "field", "cost": 1, "on": "", "op": "field", "n": 1, "text": "Nothing can heal, neither creatures nor players."},
	"fog": {"name": "Fog", "kind": "field", "cost": 2, "on": "", "op": "field", "n": 1, "text": "Spell cards cannot target creatures."},
	# ---- 0.91.0: fifty more. Stat boosts that last or do not, for one creature, a lane or the next creature; cards that spend a creature's
	# health, attack or life for something else; lane swaps, copies, silences and counters; card flow; cards that count spells, elements or rarity.
	"adrenaline": {"name": "Adrenaline", "kind": "spell", "cost": 1, "on": "own", "op": "atk_temp", "n": 3, "text": "Give one of your creatures +3 attack this round."},
	"wild_growth": {"name": "Wild Growth", "kind": "spell", "cost": 1, "on": "own", "op": "grow", "n": 1, "text": "Give one of your creatures +1 attack and +1 health."},
	"overgrowth": {"name": "Overgrowth", "kind": "spell", "cost": 4, "on": "own", "op": "grow", "n": 3, "text": "Give one of your creatures +3 attack and +3 health."},
	"verdant_surge": {"name": "Verdant Surge", "kind": "spell", "cost": 2, "on": "", "op": "grow_all", "n": 1, "text": "Each of your creatures gains +1 attack and +1 health."},
	"hallow": {"name": "Hallowed Lane", "kind": "utility", "cost": 2, "on": "own", "op": "lane_mark", "n": 1, "text": "Your creature in this lane has +1 attack and takes 1 less damage."},
	"summoning_circle": {"name": "Summoning Circle", "kind": "utility", "cost": 2, "on": "", "op": "prep", "n": 2, "text": "The next creature you play has +2 attack and +2 health."},
	"vigor_totem": {"name": "Totem of Vigor", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 2, "text": "Stays in play. Creatures you play start with +2 health."},
	"kin_fury": {"name": "Kindred Fury", "kind": "spell", "cost": 1, "on": "own", "op": "kin_atk", "n": 1, "text": "Give a creature +1 attack for each creature you have."},
	"pack_unity": {"name": "Pack Unity", "kind": "spell", "cost": 2, "on": "", "op": "kin_rally", "n": 2, "life": 2, "text": "If you have 3 creatures, they have +2 attack and +2 health this round."},
	"blood_price": {"name": "Blood Price", "kind": "spell", "cost": 0, "on": "own", "op": "hp_hit", "n": 2, "lose": 2, "text": "Your creature loses 2 health and deals 2 damage to the one facing it."},
	"last_charge": {"name": "Last Charge", "kind": "spell", "cost": 1, "on": "own", "op": "sac_hit", "n": 1, "text": "Sacrifice a creature. The one facing it takes its health as damage."},
	"meditate": {"name": "Meditate", "kind": "utility", "cost": 1, "on": "own", "op": "atk_draw", "n": 3, "text": "Your creature loses all attack. Draw a card for each point, up to 3."},
	"spirit_tap": {"name": "Spirit Tap", "kind": "utility", "cost": 0, "on": "own", "op": "hurt_spirit", "n": 1, "dmg": 2, "text": "Deal 2 damage to one of your creatures. Gain 1 spirit."},
	"shield_wall": {"name": "Shield Wall", "kind": "spell", "cost": 1, "on": "own", "op": "exhaust_ward", "n": 1, "text": "Your creature skips its next attack. Your others gain a ward."},
	"devour": {"name": "Devour", "kind": "spell", "cost": 2, "on": "own", "op": "devour", "n": 1, "text": "Sacrifice a creature. Your strongest gains its attack and health."},
	"bone_armor": {"name": "Bone Armor", "kind": "spell", "cost": 1, "on": "own", "op": "hp_ward", "n": 2, "text": "Your creature loses 2 health. It and the allies next to it gain a ward."},
	"life_for_life": {"name": "Life for Life", "kind": "spell", "cost": 1, "on": "own", "op": "sac_heal", "n": 1, "text": "Sacrifice your creature. You heal by the health it had. Draw a card."},
	"blood_rite": {"name": "Blood Rite", "kind": "spell", "cost": 0, "on": "own", "op": "pay_rally", "n": 3, "lose": 2, "text": "You lose 2 health. Give one of your creatures +3 attack this round."},
	"overexert": {"name": "Overexert", "kind": "spell", "cost": 1, "on": "own", "op": "overexert", "n": 1, "text": "Your creature attacks twice this round, then skips its next attack."},
	"bog_trap": {"name": "Bog Trap", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next creature your opponent plays is stunned."},
	"counter_charm": {"name": "Counter Charm", "kind": "trap", "cost": 1, "on": "", "op": "trap", "n": 1, "text": "The next utility card your opponent plays does nothing."},
	"sidestep": {"name": "Sidestep", "kind": "spell", "cost": 0, "on": "own", "op": "shift", "n": 1, "text": "Move your creature one lane over, swapping places if needed."},
	"shove": {"name": "Shove", "kind": "spell", "cost": 1, "on": "foe", "op": "shift", "n": 1, "text": "Move an enemy creature one lane over, swapping places if needed."},
	"tidal_wave": {"name": "Tidal Wave", "kind": "spell", "cost": 3, "on": "", "op": "bounce_weak", "n": 3, "text": "Return all enemy creatures with 3 health or less to hand."},
	"mirror_image": {"name": "Mirror Image", "kind": "spell", "cost": 2, "on": "own", "op": "clone", "n": 1, "text": "Copy your creature into an empty lane. The copy has 1 health."},
	"doppelganger": {"name": "Doppelganger", "kind": "spell", "cost": 4, "on": "foe", "op": "clone_foe", "n": 1, "text": "Copy an enemy creature into your empty lane at half health."},
	"steal_strength": {"name": "Steal Strength", "kind": "spell", "cost": 2, "on": "foe", "op": "steal_atk", "n": 2, "text": "An enemy creature loses 2 attack this round. Yours facing it gains 2."},
	"silence": {"name": "Silence", "kind": "spell", "cost": 1, "on": "foe", "op": "silence", "n": 1, "text": "A creature loses its keywords and its text for the match."},
	"weary": {"name": "Weary", "kind": "spell", "cost": 2, "on": "foe", "op": "stun2", "n": 2, "text": "An enemy creature misses its next two attacks."},
	"disarm": {"name": "Disarm", "kind": "spell", "cost": 1, "on": "foe", "op": "disarm", "n": 2, "text": "An enemy creature has 2 less attack and attacks last this round."},
	"provoke": {"name": "Provoke", "kind": "spell", "cost": 1, "on": "own", "op": "give_kw", "kw": "guard", "n": 2, "text": "Give one of your creatures Guard this round and 2 health."},
	"take_wing": {"name": "Take Wing", "kind": "spell", "cost": 0, "on": "own", "op": "give_kw", "kw": "flying", "n": 0, "text": "Give one of your creatures Flying this round."},
	"vampiric": {"name": "Vampiric Kiss", "kind": "spell", "cost": 1, "on": "own", "op": "give_kw", "kw": "lifelink", "n": 0, "text": "Give one of your creatures Lifelink this round."},
	"stampede": {"name": "Stampede", "kind": "spell", "cost": 2, "on": "", "op": "stampede", "n": 1, "text": "Your creatures gain Trample and +1 attack this round."},
	"hex": {"name": "Hex", "kind": "spell", "cost": 3, "on": "foe", "op": "hex", "n": 1, "text": "An enemy creature loses its keywords and its text, and has 1 attack."},
	"shatter": {"name": "Shatter", "kind": "spell", "cost": 1, "on": "foe", "op": "shatter", "n": 1, "text": "Remove a creature's buffs and gear. Deal 1 damage to it."},
	"earthquake": {"name": "Earthquake", "kind": "spell", "cost": 3, "on": "", "op": "quake", "n": 3, "text": "Deal 3 damage to every creature without Flying, including yours."},
	"rummage": {"name": "Rummage", "kind": "utility", "cost": 1, "on": "", "op": "rummage", "n": 2, "text": "Discard a card from your hand. Draw 2 cards."},
	"kindred_call": {"name": "Kindred Call", "kind": "utility", "cost": 1, "on": "", "op": "tutor_el", "n": 1, "text": "Draw a creature card, or any card if you have none left."},
	"arcane_search": {"name": "Arcane Search", "kind": "utility", "cost": 1, "on": "", "op": "tutor_spell", "n": 1, "text": "Draw a spell or utility card, or any card if you have none left."},
	"exhume": {"name": "Exhume", "kind": "spell", "cost": 4, "on": "", "op": "reanimate", "n": 1, "text": "Choose one of your dead creatures. It returns to an empty lane, at half health."},
	"return_to_earth": {"name": "Return to Earth", "kind": "utility", "cost": 1, "on": "", "op": "recycle", "n": 1, "text": "Shuffle your dead creatures back into your deck. Draw a card."},
	"scavenge": {"name": "Gather the Fallen", "kind": "utility", "cost": 2, "on": "", "op": "grave_draw", "n": 4, "text": "Draw a card for each of your creatures that has died, up to 4."},
	"arcane_echo": {"name": "Arcane Echo", "kind": "utility", "cost": 1, "on": "", "op": "combo_draw", "n": 1, "text": "Draw a card, and 1 more for each spell you cast earlier this round."},
	"momentum": {"name": "Momentum", "kind": "utility", "cost": 1, "on": "", "op": "combo_spirit", "n": 1, "text": "Gain 1 spirit, and 1 more for each spell you cast earlier this round."},
	"royal_decree": {"name": "Royal Decree", "kind": "spell", "cost": 1, "on": "", "op": "truce", "n": 0, "text": "No creature attacks this round, yours or theirs."},
	"heirloom": {"name": "Heirloom", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "When it dies: draw 2 cards."},
	"prism_burst": {"name": "Prism Burst", "kind": "spell", "cost": 2, "on": "foe", "op": "el_dmg", "n": 1, "text": "Deal 1 damage to a creature, +1 for each creature you have in play."},
	"ossuary_bell": {"name": "Ossuary Bell", "kind": "utility", "cost": 2, "on": "", "op": "aura", "n": 1, "text": "Stays in play. When one of your creatures dies, gain 1 spirit."},
	"feather_cloak": {"name": "Feather Cloak", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Flying."},
	"war_harness": {"name": "War Harness", "kind": "gear", "cost": 2, "on": "own", "op": "equip", "n": 1, "text": "It has Trample and +1 attack."},
	"blood_charm": {"name": "Blood Charm", "kind": "gear", "cost": 1, "on": "own", "op": "equip", "n": 1, "text": "It has Lifelink and +1 attack."},
	"tower_shield": {"name": "Tower Shield", "kind": "gear", "cost": 2, "on": "own", "op": "equip", "n": 1, "text": "It has Guard and +2 health."},
	"thunderstorm": {"name": "Thunderstorm", "kind": "field", "cost": 1, "on": "", "op": "field", "n": 1, "rounds": 4, "text": "At the end of each round for 4 rounds, every creature takes 1 damage."},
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
	"exhume": "egg", "return_to_earth": "el_earth", "scavenge": "shell", "arcane_echo": "pop", "momentum": "mana", "royal_decree": "gold", "heirloom": "g_charm_5", "prism_burst": "crystal", "ossuary_bell": "shell",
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
	if not is_spell(card):
		var st := stats(card); var k := int(st.cost)
		if s.is_empty(): return k
		match String(st.tr):                                                # 1.27.0: two creatures get cheaper as the match goes on
			"herd": k -= int(st.tn) * _count(s, side)
			"cheap_grave": k -= int(st.tn) * (s.grave[side] as Array).size()
		return maxi(1, k)
	var c := int(SPELLS[card.spell].cost)
	if s.is_empty(): return c
	if int(s.chain[side]) == 0 and String(SPELLS[card.spell].kind) == "spell": c = maxi(0, c - _others(s, side, -1, "first_cheap"))      # 0.91.0: a creature that makes the first spell of the round cheaper
	if has_aura(s, 1 - side, "toll_gate") and String(SPELLS[card.spell].kind) != "utility": c += 1
	return c
static func has_aura(s: Dictionary, side: int, id: String) -> bool: return (s.aura[side] as Array).has(id)

# ------------------------------------------------------------------ 0.91.0: keywords and abilities on the table
# ------------------------------------------------------------------ keywords and abilities on the table
static func has_kw(s: Dictionary, u, kw: String) -> bool:
	## Whether a creature on the table has that keyword now: its own (unless silenced), one a spell gave it, its gear's, or the field's.
	if u == null: return false
	if not bool(u.get("mute", false)) and ((u.kw as Array).has(kw) or (u.get("tmp", []) as Array).has(kw)): return true
	if String(GEAR_KW.get(String(u.get("gear", "")), "")) == kw: return true
	if s.is_empty(): return false
	if kw == "trample":                                                    # the Hollow Stag gives it to the others
		for side in 2:
			var l := _lane_of(s, side, u)
			if l >= 0: return _others(s, side, l, "lead") > 0
	return kw == "lifelink" and String(s.get("field", "")) == "blood_moon"
static func _tr(u) -> String: return "" if u == null or bool(u.get("mute", false)) else String(u.get("tr", ""))
static func kws_of(s: Dictionary, u) -> Array:
	var out := []
	for k in KW_ORDER:
		if has_kw(s, u, k): out.append(k)
	return out
static func power(card: Dictionary) -> int:
	## Which of two creatures is the bigger one: by cost, then by attack and health. (Not how good a card is: they are all worth what they cost.)
	if is_spell(card): return 3 + 2 * int(SPELLS[card.spell].cost)
	var st := stats(card); return 10 * int(st.cost) + int(st.hp) + 2 * int(st.atk)
static func mean_cost(deck: Array) -> float:
	## What the cards of a deck cost on average, in spirit.
	var n := 0
	for c in deck: n += int(SPELLS[c.spell].cost) if is_spell(c) else int(stats(c).cost)
	return float(n) / maxi(1, deck.size())

static func spirit_for(round_: int) -> int: return mini(CAP, START_SPIRIT + INCOME * round_)      # 0.91.0: the most spirit a player can have in that round (they bank it)

static func new_game(deck_a: Array, deck_b: Array, seed_: int) -> Dictionary:
	var r := RandomNumberGenerator.new(); r.seed = seed_
	var s := {"units": [[null, null, null], [null, null, null]], "hp": [HEALTH, HEALTH], "deck": [deck_a.duplicate(), deck_b.duplicate()], "hand": [[], []], "spirit": [START_SPIRIT, START_SPIRIT], "round": 0, "first": r.randi() % 2, "seed": seed_, "n": 0,
		"aura": [[], []], "gone": [0, 0], "trap": [[], []], "field": "", "chain": [0, 0], "next": [0, 0], "grave": [[], []], "notes": [], "mark": [[0, 0, 0], [0, 0, 0]], "prep": [0, 0], "used": [[], []], "truce": false, "pick": [false, false], "took": ["", ""], "left": 0}
	for side in 2:
		var d: Array = s.deck[side]
		for i in range(d.size() - 1, 0, -1):
			var j := r.randi_range(0, i); var tmp = d[i]; d[i] = d[j]; d[j] = tmp
	begin_round(s); return s

static func _draw(s: Dictionary, side: int) -> void:
	if s.deck[side].is_empty() or s.hand[side].size() >= HAND_MAX: return
	s.hand[side].append(s.deck[side].pop_front())

static func gain(s: Dictionary, side: int, n: int) -> void:
	## 0.91.0: spirit gained, never past the cap.
	s.spirit[side] = clampi(int(s.spirit[side]) + n, 0, maxi(CAP, int(s.spirit[side])))

static func income(s: Dictionary, side: int) -> int: return INCOME + (1 if has_aura(s, side, "wellspring") else 0) + int(s.next[side])

static func begin_round(s: Dictionary) -> void:
	## A new round: each player gains two spirit and keeps what they had, up to ten (0.91.0); each draws until they hold four cards and then has a choice to make (2.1.0: pick,
	## choose), and what lasts from round to round does its work.
	s.round = int(s.round) + 1; s.first = 1 - int(s.first); s.truce = false
	for side in 2:
		s.spirit[side] = clampi(int(s.spirit[side]) + income(s, side), 0, CAP); s.next[side] = 0; s.chain[side] = 0; s.pick[side] = true; s.took[side] = ""
		while s.hand[side].size() < HAND and not s.deck[side].is_empty(): _draw(s, side)
		if has_aura(s, side, "lantern"): _draw(s, side)
		for u in s.units[side]:
			if u == null: continue
			_lapse(u)
			if bool(u.get("tire", false)): u.tire = false; u.stun = true
			if int(u.chill) > 0: u.chill = int(u.chill) - 1
			if has_aura(s, side, "spring") and heals(s): u.hp = mini(int(u.max), int(u.hp) + 1)

static func _lapse(u: Dictionary) -> void:
	## What a creature had for one round only is over.
	u.fresh = false; u.rally = 0; u.haste = false; u.twice = false; u.late = false; u.tmp = []; _lose_extra(u)
static func _lose_extra(u: Dictionary) -> void:
	## 2.1.2: health for one round (Pack Unity) is used up before a creature's own (`extra` is what is left of it), and what is left of it goes. That kills nobody and heals nobody.
	if int(u.extra_max) <= 0: return
	u.max = maxi(1, int(u.max) - int(u.extra_max)); u.hp = clampi(int(u.hp) - int(u.extra), 1, int(u.max)); u.extra = 0; u.extra_max = 0

static func choose(s: Dictionary, side: int, what: String) -> bool:
	## 2.1.0: once in each of your turns: "card" draws one more card, "spirit" gains one more spirit now and one less next round. Whoever has not chosen when the fight begins draws the card.
	if not bool(s.pick[side]) or why_not(s, side, what) != "": return false
	s.pick[side] = false; s.took[side] = what
	if what == "spirit": gain(s, side, 1); s.next[side] = int(s.next[side]) - LOAN
	else: _draw(s, side)
	return true
static func why_not(s: Dictionary, side: int, what: String) -> String:
	## "" if that can be chosen now, else why it would be for nothing.
	if what == "spirit": return "You can't hold more than %d spirit" % CAP if int(s.spirit[side]) >= CAP else ""
	return "Your deck is empty" if s.deck[side].is_empty() else ("You can't hold more than %d cards" % HAND_MAX if s.hand[side].size() >= HAND_MAX else "")
static func _unchosen(s: Dictionary) -> void:
	for sd in 2: if bool(s.pick[sd]): if not choose(s, sd, "card"): choose(s, sd, "spirit"); s.pick[sd] = false
static func _most(cs: Array, spirit: int) -> int:
	## The most of that spirit that cards of these costs can use up.
	var can := 1; for c in cs: can |= can << int(c)
	for q in range(spirit, -1, -1): if can & (1 << q): return q
	return 0
static func _ai_choice(s: Dictionary, side: int, skill: float, rng: RandomNumberGenerator) -> String:
	## What the computer takes: the spirit when it can use one more of it right now, else the card. A beginner often just draws.
	if why_not(s, side, "card") != "": return "spirit"
	if why_not(s, side, "spirit") != "" or s.hand[side].size() < 3 or rng.randf() < 0.6 - 1.2 * skill: return "card"
	var cs: Array = (s.hand[side] as Array).map(func(c): return cost_of(s, side, c)); var sp := int(s.spirit[side]); return "spirit" if _most(cs, sp + 1) > _most(cs, sp) else "card"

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
	var c := cost_of(s, side, s.hand[side][hi])
	if c > int(s.spirit[side]): return "Costs %d spirit, but you have %d" % [c, s.spirit[side]]
	if s.units[side][lane] != null: return "That lane is taken"
	return ""

static func _unit(s: Dictionary, card: Dictionary) -> Dictionary:
	var st := stats(card); s.n = int(s.n) + 1
	return {"card": card, "st": st, "hp": int(st.hp), "max": int(st.hp), "fresh": true, "stun": false, "brace": false, "poison": 0, "rally": 0, "id": int(s.n), "buff": 0, "shield": false, "chill": 0, "haste": false, "twice": false, "late": false, "extra": 0, "extra_max": 0, "gear": "",
		"kw": (st.kw as Array).duplicate(), "tr": String(st.tr), "tn": int(st.tn), "mute": false, "regen": false, "tmp": [], "daze": 0, "tire": false, "rest": false, "held": null}

static func summon(s: Dictionary, side: int, hi: int, lane: int) -> bool:
	if can_summon(s, side, hi, lane) != "": return false
	var card: Dictionary = s.hand[side][hi]; var c := cost_of(s, side, card); var u := _unit(s, card)
	s.hand[side].remove_at(hi); s.spirit[side] = int(s.spirit[side]) - c; s.units[side][lane] = u
	_arrive(s, side, lane, u); _beside(s)
	return true

static func _arrive(s: Dictionary, side: int, lane: int, u: Dictionary) -> void:
	## What happens as a creature takes its lane: what waits for it, then its own "When played".
	var foe := 1 - side
	if int(s.prep[side]) > 0: u.buff = int(u.buff) + int(s.prep[side]); u.max = int(u.max) + int(s.prep[side]); u.hp = int(u.hp) + int(s.prep[side]); s.prep[side] = 0      # Summoning Circle
	if has_aura(s, side, "vigor_totem"): u.max = int(u.max) + 2; u.hp = int(u.hp) + 2
	if has_aura(s, side, "armory") or _tr(u) == "start_ward": u.shield = true
	if _tr(u) == "asleep": u.rest = true
	if has_aura(s, foe, "spikes"): _hurt(s, side, lane, 1, [], [], "spell")
	if s.units[side][lane] != null and _spring(s, foe, "snap_trap"): _hurt(s, side, lane, int(SPELLS["snap_trap"].n), [], [], "spell")
	if s.units[side][lane] != null and _spring(s, foe, "bog_trap"): _stun(u)
	if s.units[side][lane] == null or int(s.units[side][lane].id) != int(u.id): return
	var n := int(u.tn); var tg = s.units[foe][lane]; var me := [side, lane]
	match _tr(u):                                                       # 1.27.0: each of these is one card's own
		"play_draw":
			for i in n: _draw(s, side)
		"play_refill":
			while s.hand[side].size() < n and not (s.deck[side] as Array).is_empty(): _draw(s, side)
		"play_twin":
			for i in s.deck[side].size():
				if not is_spell(s.deck[side][i]) and String(s.deck[side][i].sp) == String(u.card.sp):
					if s.hand[side].size() < HAND_MAX: s.hand[side].append(s.deck[side].pop_at(i))
					break
		"play_regain":
			if not (s.used[side] as Array).is_empty() and s.hand[side].size() < HAND_MAX: s.hand[side].append((s.used[side] as Array).pop_back())
		"play_heal": _mend(s, side, n)
		"play_steal":
			var got := mini(n, int(s.spirit[foe])); s.spirit[foe] = int(s.spirit[foe]) - got; gain(s, side, got)
		"play_face": s.hp[foe] = maxi(0, int(s.hp[foe]) - n)
		"play_ping": _hurt(s, foe, lane, n, [], me, "trig")
		"play_zap_all":
			for l in LANES: _hurt(s, foe, l, n, [], me, "trig")
		"play_quake": _quake(s, side, lane, n, [])
		"play_destroy_all":
			for sd in 2:
				for l in LANES:
					if s.units[sd][l] != null and int(s.units[sd][l].id) != int(u.id): _hurt(s, sd, l, 0, [], me, "kill")
		"play_eat":
			if tg != null and int(tg.hp) <= n: _hurt(s, foe, lane, 0, [], me, "kill")
		"play_stun": _stun(tg)
		"play_chill_all":
			for v in s.units[foe]: _chill(v)
		"play_weaken":
			if tg != null: tg.buff = int(tg.buff) - n
		"play_push":
			if tg != null: _shift(s, foe, lane)
		"play_swallow":
			if tg != null and int(tg.st.cost) <= n: _lapse(tg); u.held = tg; s.units[foe][lane] = null
		"play_bounce_all":
			for l in LANES:
				var v = s.units[foe][l]
				if v != null and int(v.st.cost) <= n: _leave(s, foe, l, true)
		"play_mimic":
			if tg != null: u.buff = maxi(0, int(tg.st.atk) + int(tg.buff)) - int(u.st.atk); u.max = maxi(1, int(tg.hp) - int(tg.extra)); u.hp = int(u.max)
		"play_rally":
			for v in s.units[side]:
				if v != null and int(v.id) != int(u.id): v.rally = int(v.rally) + n
		"play_ward_near":
			for l in [lane - 1, lane + 1]:
				if l >= 0 and l < LANES and s.units[side][l] != null: s.units[side][l].shield = true
		"play_volley":                                                      # 2.1.0: a real attack on each of them, so what stings whoever attacks it stings the Shambler
			for l in LANES: if s.units[foe][l] != null and _alive(s, side, lane, u): _blow(s, side, lane, u, l, atk_of(s, side, u), [])
		"play_untrap": (s.trap[foe] as Array).clear()
		"play_break":
			if not (s.aura[foe] as Array).is_empty(): (s.aura[foe] as Array).pop_back()
		"play_raise":
			var to := _free_lane(s, side)
			if to >= 0 and not (s.grave[side] as Array).is_empty(): s.units[side][to] = _unit(s, (s.grave[side] as Array).pop_back())

static func _leave(s: Dictionary, side: int, lane: int, to_hand: bool, ev := []) -> void:
	## A creature leaves its lane without falling: back to its owner's hand (one that has no card of its own is simply gone).
	var u = s.units[side][lane]
	if u == null: return
	s.units[side][lane] = null; ev.append({"t": "leave", "side": side, "lane": lane, "id": int(u.id)})
	if to_hand and not bool(u.card.get("token", false)) and s.hand[side].size() < HAND_MAX: s.hand[side].append(u.card)
	_let_out(s, side, lane, u, ev); _beside(s, ev)

const PICK_DEAD := -2; const PICK_HAND := -3      # 2.1.0: a "target" that is a card: [PICK_DEAD, which of your dead creatures], [PICK_HAND, which card in your hand]
static func choices(s: Dictionary, side: int, card: Dictionary) -> Array:
	## 2.1.0: the cards you choose among when you play this one: [[target, card], ...]. Empty for a card that asks nothing.
	match String(SPELLS[card.spell].op):
		"reanimate": return range(s.grave[side].size()).filter(func(i): return not is_spell(s.grave[side][i])).map(func(i): return [[PICK_DEAD, i], s.grave[side][i]])
		"rummage": return range(s.hand[side].size()).filter(func(i): return not is_same(s.hand[side][i], card)).map(func(i): return [[PICK_HAND, i], s.hand[side][i]])
	return []
static func worst(s: Dictionary, side: int) -> int:
	## The card in a hand that is least use now: the dearest one there is no spirit for, or the cheapest.
	var at := 0; var bv := -INF
	for i in s.hand[side].size():
		var c := cost_of(s, side, s.hand[side][i]); var v := float(c - int(s.spirit[side])) * 2.0 if c > int(s.spirit[side]) + INCOME else -float(c)
		if v > bv: bv = v; at = i
	return at
static func targets(s: Dictionary, side: int, card: Dictionary) -> Array:
	## Where a spell or utility card can be aimed: [[side, lane], ...], or [[-1, -1]] for one that is aimed at nothing. Empty: it cannot be played now.
	var d: Dictionary = SPELLS[card.spell]; var out := []; var op := String(d.op)
	if String(d.on) == "":
		match op:
			"aura":
				if has_aura(s, side, String(card.spell)): return []
			"dmg_all", "poison_all", "stun_all":
				if not _any(s, 1 - side): return []
			"atk_round", "grow_all", "stampede":
				if not _any(s, side): return []
			"kin_rally":
				if _count(s, side) < LANES: return []
			"truce":
				if bool(s.truce): return []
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
		var ch := choices(s, side, card); return ch.map(func(q): return q[0]) if not ch.is_empty() else [[-1, -1]]
	if String(s.field) == "fog" and String(d.kind) == "spell": return []     # Fog: no spell can pick a creature
	var ts := (1 - side) if String(d.on) == "foe" else side; var rods: bool = ts != side and _others(s, ts, -1, "rod") > 0      # 1.27.0: a Dome Tortoise draws every spell to itself
	for l in LANES:
		var u = s.units[ts][l]
		if u == null: continue
		if ts != side and (_tr(u) == "untouchable" or (rods and _tr(u) != "rod")): continue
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
		if op == "pay_rally" and int(s.hp[side]) <= int(d.lose): continue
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
			"kin_rally": return "You need 3 creatures in play"
		if String(dd.on) == "foe" and _any(s, 1 - side): return "It can't target any of them"
		return "There is nothing to use it on"
	if int(t[0]) == -1 and int(ok[0][0]) < 0: return ""                   # (aimed at nothing, or the choice left to the game)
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
	var a = s.units[side][lane]; s.units[side][lane] = s.units[side][to]; s.units[side][to] = a; _beside(s)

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
	var more := (1 if has_aura(s, side, "focus") else 0) + _others(s, side, -1, "spell_power"); var prior := int(s.chain[side])
	if String(d.kind) == "spell":
		s.chain[side] = prior + 1; (s.used[side] as Array).append(card)
		if String(d.op) != "dispel" and _spring(s, foe, "hush"): _on_cast(s, side); return true         # Hush: the spell is spent and does nothing
	if String(d.kind) == "utility" and _spring(s, foe, "counter_charm"): return true                 # 0.91.0: Counter Charm does the same to a utility card
	match String(d.op):
		"drain":
			_hurt(s, ts, tl, n + more, [], [], "spell")
			if heals(s): s.hp[side] = int(s.hp[side]) + 2
		"ping": _hurt(s, ts, tl, n + more, [], [], "spell"); _draw(s, side)
		"venom":
			_poison(u); _hurt(s, ts, tl, 1 + more, [], [], "spell")
		"chain":
			var hit := [tl]
			for l in LANES:
				if l != tl and s.units[ts][l] != null: hit.append(l)
			for i in hit.size(): _hurt(s, ts, int(hit[i]), maxi(1, n - i) + more, [], [], "spell")
		"combo": _hurt(s, ts, tl, n + 2 * prior + more, [], [], "spell")
		"poison_all":
			for l in LANES:
				if s.units[foe][l] != null: _poison(s.units[foe][l]); _hurt(s, foe, l, 1 + more, [], [], "spell")
		"stun_all":
			for v in s.units[foe]: _stun(v)
		"atk_round":
			for v in s.units[side]:
				if v != null: v.rally = int(v.rally) + n
		"heal_all":
			for v in s.units[side]:
				if v != null: v.hp = mini(int(v.max), int(v.hp) + n)
		"cleanse":
			u.poison = 0; u.stun = false; u.chill = 0; u.buff = maxi(0, int(u.buff)); u.daze = 0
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
			s.field = String(card.spell); s.left = int(d.get("rounds", 0))
			if String(card.spell) == "full_moon": _draw(s, side)
		"dmg": _hurt(s, ts, tl, n + more, [], [], "spell")
		"blast":
			for l in [tl - 1, tl + 1]:
				if l >= 0 and l < LANES and s.units[ts][l] != null: _hurt(s, ts, l, 1 + more, [], [], "spell")
			_hurt(s, ts, tl, n + more, [], [], "spell")
		"kill": _hurt(s, ts, tl, 0, [], [], "kill")
		"dmg_all":
			for l in LANES:
				if s.units[foe][l] != null: _hurt(s, foe, l, n + more, [], [], "spell")
		"face": s.hp[foe] = max(0, int(s.hp[foe]) - n - more)
		"stun": _stun(u)
		"atk": u.buff = int(u.buff) + n
		"hp": u.max = int(u.max) + n; u.hp = int(u.hp) + n
		"heal":
			if heals(s): u.hp = mini(int(u.max), int(u.hp) + n)
		"shield": u.shield = true
		"haste": u.haste = true; u.late = false                             # (first or last: the card played later decides)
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
			u.buff = int(u.buff) + n * _count(s, side)
		"kin_rally":
			for v in s.units[side]:
				if v != null: v.rally = int(v.rally) + n; var hv := int(d.life); v.max = int(v.max) + hv; v.hp = int(v.hp) + hv; v.extra = int(v.extra) + hv; v.extra_max = int(v.extra_max) + hv
		"hp_hit":
			if s.units[foe][tl] != null: _hurt(s, foe, tl, n + more, [], [], "spell")
			_lose(s, side, tl, int(d.lose))
		"sac_hit":
			var dmg := int(u.hp); _fall(s, side, tl, [])
			if s.units[foe][tl] != null: _hurt(s, foe, tl, dmg, [], [], "spell")
		"atk_draw":
			var lost := mini(n, maxi(0, int(u.st.atk) + int(u.buff))); u.buff = -int(u.st.atk)
			for i in lost: _draw(s, side)
		"hurt_spirit": _hurt(s, side, tl, int(d.dmg), [], [], "spell"); gain(s, side, n)      # 2.1.0: (it cost the creature an attack)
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
		"pay_rally": s.hp[side] = maxi(1, int(s.hp[side]) - int(d.lose)); u.rally = int(u.rally) + n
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
		"stun2": _stun(u); u.daze = 1 if u.stun else 0
		"disarm": u.rally = int(u.rally) - n; u.late = true; u.haste = false     # 1.4.0: 2 less attack this round (the round's bonus is cleared each round); 2.1.2: and it goes last
		"give_kw":                                                          # 1.4.0: a spell gives a keyword for this round only; gear gives it for the match
			(u.tmp as Array).append(String(d.kw))
			if n > 0: u.max = int(u.max) + n; u.hp = int(u.hp) + n
		"stampede":
			for v in s.units[side]:
				if v != null: (v.tmp as Array).append("trample"); v.rally = int(v.rally) + n
		"hex": u.mute = true; u.tmp = []; u.buff = 1 - int(u.st.atk)
		"shatter":
			_lose_extra(u); u.shield = false; u.gear = ""; u.buff = mini(0, int(u.buff)); u.rally = mini(0, int(u.rally)); u.tmp = []; u.haste = false; u.twice = false      # 2.1.0: all it has gained goes
			u.max = mini(int(u.max), int(u.st.hp) + int(u.get("up", 0))); u.hp = mini(int(u.hp), int(u.max)); _hurt(s, ts, tl, n + more, [], [], "spell")
		"quake":
			for sd in 2:
				for l in LANES:
					var v = s.units[sd][l]
					if v != null and not has_kw(s, v, "flying"): _hurt(s, sd, l, n + (more if sd == foe else 0), [], [], "spell")
		"rummage":
			if not s.hand[side].is_empty():
				var at_h := int(t[1]) if ts == PICK_HAND else worst(s, side); if ts == PICK_HAND and at_h > hi: at_h -= 1      # (counted before the Rummage itself had left the hand)
				s.hand[side].remove_at(clampi(at_h, 0, s.hand[side].size() - 1)); s.gone[side] = int(s.gone[side]) + 1
			for i in n: _draw(s, side)
		"tutor_el":
			var k := -1
			for i in s.deck[side].size():
				var c2: Dictionary = s.deck[side][i]
				if not is_spell(c2): k = i; break
			if k >= 0 and s.hand[side].size() < HAND_MAX: s.hand[side].append(s.deck[side].pop_at(k))
			else: _draw(s, side)
		"tutor_spell":
			var k2 := -1
			for i in s.deck[side].size():
				if is_spell(s.deck[side][i]): k2 = i; break
			if k2 >= 0 and s.hand[side].size() < HAND_MAX: s.hand[side].append(s.deck[side].pop_at(k2))
			else: _draw(s, side)
		"reanimate":
			var best_c = s.grave[side][tl] if ts == PICK_DEAD and tl < s.grave[side].size() else null
			if best_c == null: for c3 in s.grave[side]: if not is_spell(c3) and (best_c == null or power(c3) > power(best_c)): best_c = c3
			if best_c != null:
				(s.grave[side] as Array).remove_at((s.grave[side] as Array).find(best_c))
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
		"truce": s.truce = true
		"el_dmg": _hurt(s, ts, tl, n + _count(s, side) + more, [], [], "spell")
	_beside(s)
	if String(d.kind) == "spell": _on_cast(s, side)
	return true

static func _lose(s: Dictionary, side: int, lane: int, n: int, ev := []) -> void:
	## A creature pays health for something: no ward or keyword stops it.
	var u = s.units[side][lane]
	if u == null: return
	u.hp = int(u.hp) - n; u.extra = maxi(0, int(u.extra) - n)
	if int(u.hp) <= 0: _fall(s, side, lane, ev)
static func _on_cast(s: Dictionary, side: int) -> void:
	## 1.27.0: what your creatures do when you cast a spell, once the spell has done its work.
	for l in LANES:
		var v = s.units[side][l]; var n := int(v.tn) if v != null else 0
		match _tr(v):
			"cast_atk": v.rally = int(v.rally) + n
			"cast_ward": v.shield = true
			"cast_draw":
				for i in n: _draw(s, side)
			"cast_zap_all":
				for q in LANES: _hurt(s, 1 - side, q, n, [], [side, l], "trig")

static func atk_of(s: Dictionary, side: int, u: Dictionary) -> int:
	## What a creature strikes for, before what it hits is counted: its own attack, what spells have added or taken, the War Drum, a chill, its gear, the field,
	## what it does itself, and what the creatures round it do.
	var a := int(u.st.atk) + int(u.buff) + int(u.rally) + (1 if has_aura(s, side, "war_drum") else 0) - (2 if int(u.chill) > 0 else 0) + (1 if String(s.field) == "full_moon" else 0)
	if String(u.gear) in ["war_harness", "blood_charm"]: a += 1
	var lane := _lane_of(s, side, u); var foe := 1 - side; var n := int(u.tn)
	if lane >= 0:
		for nb in [lane - 1, lane + 1]:                                 # a Banner beside it
			if nb >= 0 and nb < LANES and s.units[side][nb] != null and String(s.units[side][nb].gear) == "banner": a += 1
		if String(u.gear) == "banner": a += 1
		if int(s.mark[side][lane]) > 0: a += 1                           # Hallowed Lane
		a += _near(s, side, lane, "near_grow") + _others(s, side, lane, "lead") - _others(s, foe, -1, "foes_weak")
		if _tr(s.units[foe][lane]) == "face_weak": a -= int(s.units[foe][lane].tn)
	match _tr(u):
		"center":
			if lane == 1: a += n
		"pack": a += n * (_count(s, side) - 1)
		"alone":
			if _count(s, side) == 1: a += n
		"grave_atk": a += n * (s.grave[side] as Array).size()
		"enrage":
			if int(u.hp) < int(u.max): a += n
	return maxi(0, a)

static func _fall(s: Dictionary, side: int, lane: int, ev: Array) -> void:
	## A creature leaves the table for good: it is out of the match, and whatever waits on that happens.
	var u = s.units[side][lane]
	if u == null: return
	ev.append({"t": "fall", "side": side, "lane": lane, "id": u.id}); s.units[side][lane] = null; s.gone[side] = int(s.gone[side]) + 1
	var fx := _tr(u); var n := int(u.tn); var foe := 1 - side; var me := [side, lane]
	if not bool(u.card.get("token", false)):
		if s.hand[side].size() < HAND_MAX and ((fx == "die_return" and not bool(u.card.get("back", false))) or _others(s, side, lane, "others_return") > 0):
			var home: Dictionary = (u.card as Dictionary).duplicate(); if fx == "die_return": home["back"] = true      # 2.1.0: a Candle Wisp comes back once
			s.hand[side].append(home); _trig_ev(ev, side, lane, u, "Back to hand")
		else: (s.grave[side] as Array).append(u.card)
	_let_out(s, side, lane, u, ev)
	if String(u.gear) == "heirloom":
		for i in 2: _draw(s, side)
		_trig_ev(ev, side, lane, u, "Draws 2 cards")
	if has_aura(s, side, "bone_altar"): s.hp[foe] = maxi(0, int(s.hp[foe]) - 1)
	if has_aura(s, side, "ossuary_bell"): gain(s, side, 1)
	if _spring(s, side, "vengeance"): s.hp[foe] = maxi(0, int(s.hp[foe]) - int(SPELLS["vengeance"].n))
	match fx:
		"die_draw":
			for i in n: _draw(s, side)
			_trig_ev(ev, side, lane, u, "Draws a card" if n == 1 else "Draws %d cards" % n)
		"die_spirit": gain(s, side, n); _trig_ev(ev, side, lane, u, "+%d spirit" % n)
		"die_ping":
			if s.units[foe][lane] != null: _trig_ev(ev, side, lane, u, "Bursts"); _hurt(s, foe, lane, n, ev, me, "splash")
		"die_quake": _trig_ev(ev, side, lane, u, "Bursts"); _quake(s, side, lane, n, ev)
		"die_poison_all":
			_trig_ev(ev, side, lane, u, "Poisons all")
			for l in LANES: if s.units[foe][l] != null: _poison(s.units[foe][l], n); _trig_ev(ev, foe, l, s.units[foe][l], "Poisoned", {"poison": int(s.units[foe][l].poison)})
		"die_stun_all":
			_trig_ev(ev, side, lane, u, "Stuns all")
			for l in LANES: if s.units[foe][l] != null: _stun(s.units[foe][l]); _trig_ev(ev, foe, l, s.units[foe][l], "Stunned", {"stun": bool(s.units[foe][l].stun)})
		"die_allies_atk":
			for v in s.units[side]: if v != null: _grown(s, ev, side, v, n, 0)
		"die_ward_all":
			for l in LANES: if s.units[side][l] != null: s.units[side][l].shield = true; _trig_ev(ev, side, l, s.units[side][l], "Ward", {"shield": true})
		"die_split":
			_token(s, side, lane, u.card, 2, n, "Half a Slime King", ev); var to := _free_lane(s, side)
			if to >= 0: _token(s, side, to, u.card, 2, n, "Half a Slime King", ev)
	_beside(s, ev)
	for l in LANES:                                                     # an ally has died
		var v = s.units[side][l]
		if v == null or int(v.id) > int(u.id) and bool(v.card.get("token", false)): continue
		match _tr(v):
			"mourn_grow": _grown(s, ev, side, v, int(v.tn), int(v.tn))
			"mourn_face": _trig_ev(ev, side, l, v, "%d damage" % int(v.tn)); _face(s, foe, int(v.tn), ev, [side, l])

static func _trig_ev(ev: Array, side: int, lane: int, u: Dictionary, text: String, more := {}) -> void:
	var e := {"t": "trig", "side": side, "lane": lane, "id": int(u.id), "text": text}; e.merge(more, true); ev.append(e)
static func _grown(s: Dictionary, ev: Array, side: int, u: Dictionary, atk: int, hp: int) -> void:
	## A creature has more attack, more health or both from now on, and the table shows it.
	u.buff = int(u.buff) + atk; u.max = int(u.max) + hp; u.hp = int(u.hp) + hp; var w := []
	if atk != 0: w.append("%+d attack" % atk)
	if hp != 0: w.append("%+d health" % hp)
	if int(u.hp) > 0: _trig_ev(ev, side, _lane_of(s, side, u), u, ", ".join(w), {"left": int(u.hp), "atk": atk_of(s, side, u)})

static func _hurt(s: Dictionary, side: int, lane: int, dmg: int, ev: Array, from: Array, kind := "hit", pierce := false) -> int:
	## Damage to a creature. kind: "hit" a creature's attack, "splash" what an attack or a death does besides, "trig" and "zap" an ability, "spell", "poison", and "kill",
	## which is no damage: it is simply destroyed. Returns how much was left over once it fell (for Trample): 0 if it stands, or nothing got through.
	var u = s.units[side][lane]
	if u == null: return 0
	var before := int(u.hp)
	if kind != "kill":
		var fx := _tr(u)
		if fx == "hidden" and bool(u.fresh): ev.append({"t": "block", "side": side, "lane": lane, "id": u.id}); return 0
		if kind in ["hit", "splash"] and has_kw(s, u, "sturdy") and not pierce: dmg = maxi(1, dmg - 1)      # Sturdy
		if kind != "poison":
			if int(s.mark[side][lane]) > 0: dmg = maxi(1, dmg - 1)       # Hallowed Lane
			if _near(s, side, lane, "near_less") > 0: dmg = maxi(1, dmg - 1)
		if fx == "cap": dmg = mini(dmg, int(u.tn))
		if u.shield and dmg > 0 and kind != "poison" and not pierce: u.shield = false; ev.append({"t": "block", "side": side, "lane": lane, "id": u.id}); return 0
		if u.shield and pierce: u.shield = false                        # it breaks the ward on its way through
		u.hp = int(u.hp) - dmg; u.extra = maxi(0, int(u.extra) - dmg); ev.append({"t": kind, "from": from, "side": side, "lane": lane, "dmg": dmg, "left": max(0, int(u.hp)), "id": u.id, "stun": bool(u.stun), "poison": int(u.poison), "chill": int(u.chill)})
		if dmg > 0:
			match fx:                                                       # each time it takes damage
				"hurt_atk": _grown(s, ev, side, u, int(u.tn), 0)
				"hurt_face": _trig_ev(ev, side, lane, u, "%d damage" % int(u.tn)); _face(s, 1 - side, int(u.tn), ev, [side, lane])
				"hurt_heal_me": _mend(s, side, int(u.tn), ev, u, lane)
	else: u.hp = 0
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

static func _at_player(s: Dictionary, side: int, lane: int, u: Dictionary, atk: int, ev: Array, more := {}) -> void:
	## A creature's blow that would land on the other player: a Guard takes it instead, for 1 less. What the player does take heals whoever has Lifelink.
	var foe := 1 - side; var g := _guard_of(s, foe)
	if g >= 0:
		var e2 := ev.size(); _blow(s, side, lane, u, g, atk if _tr(u) == "pierce" else maxi(1, atk - 1), ev)
		if ev.size() > e2: ev[e2]["guard"] = true
		return
	var dealt := _face(s, foe, atk + (int(u.tn) if _tr(u) == "surge" else 0), ev, [side, lane], more)
	if dealt <= 0: return
	if has_kw(s, u, "lifelink") and heals(s): s.hp[side] = int(s.hp[side]) + dealt; ev.append({"t": "heal_p", "side": side, "n": dealt, "left": int(s.hp[side]), "id": u.id})
	if _tr(u) == "face_draw": _draw(s, side); _trig_ev(ev, side, lane, u, "Draws a card")

static func order(s: Dictionary) -> Array:
	## Who strikes when this round: whoever is made to go first, then Swift, then by speed; ties go to whoever plays first. Whoever is made to go last goes last, whatever else it has.
	var list := []
	for side in 2:
		for lane in LANES:
			var u = s.units[side][lane]
			if u != null: list.append([side, lane, (-20000 if u.late else (5000 if u.haste or _near(s, side, lane, "near_first") > 0 else 0)) + (2500 if has_kw(s, u, "swift") else 0) + int(u.st.spd) * 4 + (2 if side == int(s.first) else 0) + (1 if lane == 0 else 0), u.id])
	list.sort_custom(func(a, b): return a[2] > b[2] or (a[2] == b[2] and a[3] < b[3]))
	return list

static func aims_of(s: Dictionary, side: int, lane: int, u: Dictionary) -> Array:
	## The lanes of the creatures it attacks: what faces it. Empty: it attacks the player (or whoever guards them).
	var foe := 1 - side; var out := []
	match _tr(u):
		"straight": pass
		"weakest":
			for l in LANES: if s.units[foe][l] != null and (out.is_empty() or int(s.units[foe][l].hp) < int(s.units[foe][out[0]].hp)): out = [l]
		_: if s.units[foe][lane] != null: out = [lane]
	return out
static func _strike(s: Dictionary, side: int, lane: int, u: Dictionary, ev: Array) -> bool:
	## A creature attacks once. Returns whether it killed something.
	var foe := 1 - side; var atk := atk_of(s, side, u) + (2 if has_kw(s, u, "charge") and bool(u.fresh) else 0); var aims := aims_of(s, side, lane, u)
	ev.append({"t": "act", "side": side, "lane": lane, "pat": u.st.pat, "id": u.id})
	if atk <= 0: return false                                           # it goes through the motion and does nothing
	if aims.is_empty() and _guard_of(s, foe) < 0 and _spring(s, foe, "pitfall"): _stun(u); _hurt(s, side, lane, int(SPELLS["pitfall"].n), ev, [], "spell"); return false      # Pitfall
	if String(u.gear) == "twin_fang": _face(s, foe, 1, ev, [side, lane])
	if aims.is_empty(): _at_player(s, side, lane, u, atk, ev); return false
	var killed := false
	for l in aims:
		if not _alive(s, side, lane, u): break                            # what it attacked has killed it
		if s.units[foe][l] != null: killed = _blow(s, side, lane, u, l, atk, ev) or killed
	return killed

static func resolve(s: Dictionary) -> Array:
	## Plays out the round's fighting and returns what happened, in order, for the table to show.
	_unchosen(s); var ev := []; s["ev"] = ev                             # 0.88.0: lets _say note where in the fight a trap went off (no effect on the rules)
	if not bool(s.truce):                                               # 1.27.0: Royal Decree: nobody attacks this round
		for o in order(s):
			var side: int = o[0]; var lane: int = o[1]; var u = s.units[side][lane]
			if u == null or int(u.id) != int(o[3]): continue                 # it fell before its turn came
			if int(s.hp[0]) <= 0 or int(s.hp[1]) <= 0: break
			if u.rest: u.rest = false; ev.append({"t": "rest", "side": side, "lane": lane, "id": u.id}); continue      # asleep on its first round, or getting its breath back
			if u.stun:
				if int(u.get("daze", 0)) > 0: u.daze = int(u.daze) - 1      # Weary: one more round to come
				else: u.stun = false; u.brace = true
				ev.append({"t": "stunned", "side": side, "lane": lane, "id": u.id}); continue
			u.brace = false
			var fx := _tr(u); var blows := 1 + (1 if u.twice else 0) + (1 if fx == "twice" or (fx == "first_twice" and u.fresh) else 0); var again := 2 if fx == "kill_again" else 0
			while blows > 0 and _alive(s, side, lane, u) and not u.stun and int(s.hp[0]) > 0 and int(s.hp[1]) > 0:
				blows -= 1
				if _strike(s, side, lane, u, ev) and again > 0: again -= 1; blows += 1
			if fx == "slow": u.rest = true
	for side in 2:
		for lane in LANES:
			var u = s.units[side][lane]
			if u != null and int(u.poison) > 0: _hurt(s, side, lane, int(u.poison), ev, [], "poison")
	if String(s.field) == "thunderstorm":                                # 0.91.0
		for side in 2:
			for lane in LANES: _hurt(s, side, lane, 1, ev, [], "zap")
		s.left = int(s.left) - 1                                          # 2.1.0: it blows over after four rounds
		if int(s.left) <= 0: s.field = ""; _say(s, int(s.first), "The Thunderstorm is over.")
	for side in [int(s.first), 1 - int(s.first)]:                       # 0.91.0: "End of round"
		var here: Array = (s.units[side] as Array).filter(func(v): return v != null)      # (whoever comes only now waits until the next)
		for u in here:
			if int(s.hp[0]) <= 0 or int(s.hp[1]) <= 0: break
			var at := _lane_of(s, side, u)
			if at >= 0: _round_end(s, side, at, u, ev)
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
		"mark": [s.mark[0].duplicate(), s.mark[1].duplicate()], "prep": s.prep.duplicate(), "used": [s.used[0].duplicate(), s.used[1].duplicate()], "truce": s.truce, "pick": s.pick.duplicate(), "took": s.took.duplicate(), "left": s.left}
	for side in 2:
		for l in LANES:
			if s.units[side][l] != null: c.units[side][l] = _twin(s.units[side][l])
	return c
static func _twin(v: Dictionary) -> Dictionary:
	## A copy of a creature, with whatever it has swallowed, and what that has swallowed (2.1.3: a toad inside a toad was still the real one, and the computer's trying things out changed it).
	var u := v.duplicate(); u.kw = (u.kw as Array).duplicate(); u.tmp = (u.tmp as Array).duplicate()
	if u.held != null: u.held = _twin(u.held)
	return u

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
			v += (float(int(u.hp) - int(u.extra)) * 0.55 + float(a) * 1.0 + (1.0 if u.shield else 0.0) + (1.2 if String(u.gear) != "" else 0.0) + _kw_worth(s, sd, u, a)) * sign
			var fac = s.units[1 - sd][l]
			if not guarded:
				if fac == null: free += a
				elif _tr(u) == "straight": free += a
				elif has_kw(s, u, "trample"): free += maxi(0, a - int(fac.hp))
			if int(u.poison) > 0: v -= 0.6 * sign
			if u.stun or u.rest: v -= 0.5 * float(a) * sign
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
					if u != null and (_tr(u) in ["end_heal", "end_heal_one", "end_heal_me", "end_heal_allies", "end_heal_all", "hurt_heal_me"] or has_kw(s, u, "lifelink")): healers += 1.0
				v += 1.1 * healers * (-1.0 if sd == side else 1.0)
		"fog":
			var mine := 0
			for c in s.hand[side]:
				if is_spell(c) and String(SPELLS[c.spell].kind) == "spell" and String(SPELLS[c.spell].on) != "": mine += 1
			v += 0.4 * float(s.hand[1 - side].size()) - 0.9 * float(mine)
	return v

## 1.27.0: about what a creature's own ability is worth to whoever has it, beyond its numbers, as the computer sees it: [for each point of its number, flat]. An attack point
## counts 1, a health point 0.55. What an ability has done already (a kill, a card drawn, a bonus in atk_of) shows in the position itself and is not counted here.
const FX_WORTH := {"near_grow": [0.2, 0.4], "near_less": [0.0, 0.7], "near_first": [0.0, 0.5], "lead": [0.5, 0.6], "foes_weak": [0.0, 0.8], "face_weak": [0.4, 0.0], "alone": [0.1, 0.0], "grave_atk": [0.0, 0.4], "herd": [0.0, 0.0],
	"straight": [0.0, 0.4], "weakest": [0.0, 0.5], "execute": [0.4, 0.0], "bully": [0.0, 1.6], "prey": [0.0, 0.8], "stunner": [0.0, 1.8], "steal_atk": [1.2, 0.0], "pierce": [0.0, 0.4], "twice": [0.0, 1.0], "surge": [0.35, 0.0],
	"cap": [0.0, 2.2], "hardy": [0.0, 0.3], "untouchable": [0.0, 0.8], "rod": [0.0, 0.8], "spell_power": [0.8, 0.0], "first_cheap": [0.9, 0.0], "others_return": [0.0, 1.6], "slow": [0.0, -1.5], "melt": [-0.4, 0.0],
	"hurt_atk": [0.9, 0.0], "hurt_face": [1.1, 0.0], "hurt_heal_me": [0.8, 0.0], "hurt_poison": [0.9, 0.0], "hurt_stun": [0.0, 1.8], "hurt_weaken": [1.0, 0.0], "kill_grow": [0.5, 0.0], "kill_ward": [0.0, 0.6], "kill_again": [0.0, 1.5],
	"end_grow": [2.0, 0.0], "end_atk": [1.5, 0.0], "end_health": [0.6, 0.0], "end_heal": [0.4, 0.0], "end_heal_one": [0.5, 0.0], "end_ward": [0.0, 2.0], "end_heal_me": [1.2, 0.0], "end_heal_allies": [0.4, 0.0], "end_heal_all": [1.3, 0.0], "end_allies_grow": [2.2, 0.0],
	"end_zap": [0.8, 0.0], "end_zap_all": [1.8, 0.0], "end_face": [2.2, 0.0], "end_draw": [2.0, 0.0], "end_spirit": [1.6, 0.0], "end_spawn": [0.0, 2.4], "end_bounce": [0.0, 2.6], "end_return": [0.0, 0.0],
	"die_draw": [0.6, 0.0], "die_spirit": [0.4, 0.0], "die_ping": [0.35, 0.0], "die_quake": [0.2, 0.0], "die_poison_all": [0.0, 1.0], "die_stun_all": [0.0, 1.0], "die_allies_atk": [0.5, 0.0], "die_ward_all": [0.0, 0.9], "die_split": [0.0, 4.0], "die_return": [0.0, 1.0],
	"mourn_grow": [0.6, 0.0], "mourn_face": [0.7, 0.0], "cast_atk": [0.3, 0.0], "cast_ward": [0.0, 0.8], "cast_draw": [0.0, 1.6], "cast_zap_all": [0.8, 0.0]}

static func _kw_worth(s: Dictionary, side: int, u: Dictionary, a: int) -> float:
	## 0.91.0: what a creature's keywords and ability are worth beyond its numbers, as a rough guide for the computer's play.
	var w := 0.0
	if has_kw(s, u, "guard"): w += 0.9
	if has_kw(s, u, "lifelink"): w += 0.35 * float(a)
	if has_kw(s, u, "thorns"): w += 0.5
	if has_kw(s, u, "sturdy"): w += 0.7
	if has_kw(s, u, "flying"): w += 0.8
	if has_kw(s, u, "poison"): w += 0.8
	if has_kw(s, u, "regenerate") and not bool(u.regen): w += 1.2
	if has_kw(s, u, "swift"): w += 0.3
	if has_kw(s, u, "chill"): w += 0.4
	var fx := _tr(u)
	if FX_WORTH.has(fx) and not (fx == "kill_grow" and bool(u.get("fed", false))):
		var q: Array = FX_WORTH[fx]; w += float(q[0]) * int(u.tn) + float(q[1])
	if u.get("held") != null: var h: Dictionary = u.held; w += 0.6 * (float(h.hp) * 0.55 + float(int(h.st.atk) + int(h.buff)))      # what it has swallowed is off the table for as long as it lives
	return w

static func _after(s: Dictionary, side: int) -> float:
	var c := clone(s); resolve(c); return _score(c, side)

static func same_as(card: Dictionary) -> String: return "s:" + String(card.spell) if is_spell(card) else "%s%s%s" % [card.sp, card.get("tok", ""), card.get("back", "")]      # two cards in hand with the same one do the same
static func moves(s: Dictionary, side: int, once := false) -> Array:
	## Everything `side` could play right now: ["summon", hand index, lane] and ["cast", hand index, [side, lane]]. once: a second copy of a card in hand is left out, as
	## there is nothing it does that the first does not (whoever thinks without mistakes has less to think about).
	var out := []; var had := {}
	for hi in s.hand[side].size():
		var card: Dictionary = s.hand[side][hi]
		if once:
			var k := same_as(card)
			if had.has(k): continue
			had[k] = true
		if is_spell(card):
			if cost_of(s, side, card) > int(s.spirit[side]): continue
			var ts := targets(s, side, card); if not ts.is_empty() and int(ts[0][0]) < -1: ts = [[-1, -1]]      # (a card to choose is chosen by the game itself: `worst`, or the biggest of the dead)
			for t in ts: out.append(["cast", hi, t])
		else:
			if cost_of(s, side, card) > int(s.spirit[side]): continue
			for l in LANES:
				if s.units[side][l] == null: out.append(["summon", hi, l])
	return out

static func play(s: Dictionary, side: int, m: Array) -> bool:
	return summon(s, side, int(m[1]), int(m[2])) if String(m[0]) == "summon" else cast(s, side, int(m[1]), m[2])

static func _look(s: Dictionary, side: int, deep: int) -> float:
	## What a position is worth once this round is fought; for a master (deep 2) blended with the round after it, played plainly by both.
	var c := clone(s); resolve(c); var v := _score(c, side)
	if deep >= 2 and not finished(c):
		c.round = int(c.round) + 1; c.first = 1 - int(c.first); c.truce = false
		for sd in 2:
			c.spirit[sd] = clampi(int(c.spirit[sd]) + income(c, sd), 0, CAP); c.next[sd] = 0; c.chain[sd] = 0      # 0.91.0: banked spirit and two more
			for u in c.units[sd]:
				if u != null: _lapse(u)
		var scratch := RandomNumberGenerator.new(); scratch.seed = int(s.seed) + int(s.round) * 31
		_greedy(c, side, 1.0, scratch, 0, true); resolve(c); v = (1.0 - T_BLEND) * v + T_BLEND * _score(c, side)
	return v

static func _greedy(s: Dictionary, side: int, skill: float, rng: RandomNumberGenerator, deep: int, plain := false) -> Array:
	## Plays cards one at a time, each time the one that leaves the round looking best, until nothing helps. Returns what was played:
	## [["summon", lane, card] or ["cast", [side, lane], card], ...]. plain: a master picturing the next round does not look for what one card makes room for (a hand
	## full of such cards took a whole second; it plays 35 turns in 1000 differently for it, and 0.35 s is the longest).
	var done := []; var once := skill >= 1.0; var stands := NAN            # (stands: what the table is worth as it is, when the play before this one has been weighed already)
	for step in 8:
		var copies := {}; for card in s.hand[side]: var k := same_as(card); copies[k] = int(copies.get(k, 0)) + 1
		var hid: Array = s.trap[1 - side]; s.trap[1 - side] = []          # a trap lies face down: nobody plans round one they cannot see
		var base := stands if not is_nan(stands) else _look(s, side, deep); var best_v := base + 0.35; var best := []; var plans := []; var then_ := NAN
		for m in moves(s, side, once): var c0 := clone(s); play(c0, side, m); plans.append([m, c0, _look(c0, side, mini(deep, 1)), int(copies[same_as(s.hand[side][int(m[1])])]) if once else 1])
		if deep >= 2:                                                      # 1.27.0: only the plays that look best after this round are followed into the next
			plans.sort_custom(func(a, b): return a[2] > b[2]); var short := []; var taken := 0
			for q in plans:                                               # (2.1.3: every copy of a card counts here, so that nobody thinks further than before, only faster)
				if taken >= T_SHORT: break
				short.append(q); taken += int(q[3])
			plans = short
			for q in plans: q[2] = _look(q[1], side, deep)
		for q in plans:
			var m: Array = q[0]; var c: Dictionary = q[1]; var v: float = float(q[2]) - T_HOLD + rng.randf_range(-1.0, 1.0) * (1.0 - skill) * T_NOISE
			if String(m[0]) == "cast" and not plain:
				var md: Dictionary = SPELLS[s.hand[side][int(m[1])].spell]
				if String(md.op) in ["spirit", "surge", "sacrifice", "bounce", "hurt_spirit", "combo_spirit", "rummage", "tutor_el", "tutor_spell", "prep", "shift"] and (String(md.on) != "foe"):      # a card that makes room for another: judged with the best card it lets you play after it
					var after := -INF; var then = null
					for m2 in moves(c, side, once):
						var c2 := clone(c); play(c2, side, m2); var v2 := _look(c2, side, mini(deep, 1)) - 2.0 * T_HOLD
						if v2 > after: after = v2; then = c2
					if then != null and deep >= 2: after = _look(then, side, deep) - 2.0 * T_HOLD
					if after > -INF: v = maxf(v, after + rng.randf_range(-1.0, 1.0) * (1.0 - skill) * T_NOISE)
				elif String(md.op) == "pact" and s.hand[side].size() <= 3 and int(s.hp[side]) >= 8 + int(md.lose): v += 1.6 * float(md.lose) + 0.6 * float(md.n)      # health for cards: worth it with an empty hand and health to spare
			if v > best_v: best_v = v; best = m; then_ = float(q[2])
		s.trap[1 - side] = hid
		if best.is_empty(): break
		if deep == 0 and rng.randf() > 0.6 + 0.4 * skill: break           # a beginner sometimes just stops
		var card: Dictionary = s.hand[side][int(best[1])]
		play(s, side, best); done.append([best[0], best[2], card]); stands = then_ if hid.is_empty() else NAN      # (a trap may have changed what came of it)
	return done

static func ai_turn(s: Dictionary, side: int, skill: float, rng: RandomNumberGenerator, deep := 0) -> Array:
	## The cards one side plays this round. skill 0 plays almost at random, 1 always takes the play that leaves the round looking best.
	## `deep` is for the masters: 1 plays without mistakes, 2 also weighs the round after. Nobody sees the other's hand or anyone's next draw.
	if bool(s.pick[side]): choose(s, side, _ai_choice(s, side, 1.0 if deep > 0 else skill, rng))
	return _greedy(s, side, 1.0 if deep > 0 else skill, rng, deep)

static func auto_deck(cards: Array, n := DECK, spells := {}) -> Array:
	## A sensible deck from a collection. 1.27.0: every way of playing (STYLE) is tried, and the one that suits these cards best is built: fifteen creatures along its curve,
	## those that belong in it first, then its own spells, then whatever else there is.
	var kinds := {}
	for c in cards:
		if c.has("spell"): continue
		var k := String(c.sp); if not kinds.has(k): kinds[k] = []
		if (kinds[k] as Array).size() < COPIES: kinds[k].append(c)
	var best := []; var best_v := -INF
	for style in STYLE:
		var st: Dictionary = STYLE[style]; var out := []; var used := {}; var v := 0.0; var have := {}
		for want in (st.curve as Array).slice(0, n):
			var k := _pick(kinds, used, int(want), String(style))
			if k == "": break
			v += _suits(k, int(want), String(style), int(used.get(k, 0))); out.append(kinds[k][int(used.get(k, 0))]); used[k] = int(used.get(k, 0)) + 1
		for turn in 2:
			for id in (st.spells if turn == 0 else SPELL_ORDER):
				var most: int = 1 if turn == 0 else COPIES
				while out.size() < n and int(have.get(id, 0)) < mini(most, int(spells.get(id, 0))): out.append(spell_card(String(id))); have[id] = int(have.get(id, 0)) + 1; v += 2.0 if turn == 0 else 0.0
		while out.size() < n:                                             # not enough spells: more creatures
			var k := _pick(kinds, used, 2, String(style))
			if k == "": break
			out.append(kinds[k][int(used.get(k, 0))]); used[k] = int(used.get(k, 0)) + 1
		if v > best_v: best_v = v; best = out
	return best
static func more_for(deck: Array, pool: Array, n: int, spells := {}) -> Array:
	## 2.1.0: n more cards for a deck there is already: from these creature cards and as many of each of these spells, the ones that suit it. First what its curve lacks, then the
	## spells its kind of deck is built round, then whatever there is.
	var folk: Array = deck.filter(func(c): return not is_spell(c)); var out := []; var used := {}; var have := {}; var style := "balanced"; var best := 0.5 * folk.size()
	for c in deck: if is_spell(c): have[String(c.spell)] = int(have.get(String(c.spell), 0)) + 1
	for st in STYLE:
		var its: int = folk.filter(func(c): return String(row(String(c.sp)).deck).split(",").has(st)).size()
		if its > best: best = its; style = st
	var kinds := {}
	for c in pool:
		if is_spell(c): continue
		var k := String(c.sp); var in_it: int = folk.filter(func(o): return String(o.sp) == k).size(); if not kinds.has(k): kinds[k] = []
		if in_it + (kinds[k] as Array).size() < COPIES: kinds[k].append(c)
	var want: Array = (STYLE[style].curve as Array).duplicate()
	for c in folk:
		var cost := int(stats(c).cost); var at := 0
		for i in want.size(): if absi(int(want[i]) - cost) < absi(int(want[at]) - cost): at = i
		if not want.is_empty(): want.remove_at(at)
	want.append_array([2, 3, 1, 2, 3])
	for turn in 3:
		if turn != 1:
			for w in (want.slice(0, maxi(0, 15 - folk.size())) if turn == 0 else want):
				var k := _pick(kinds, used, int(w), style)
				if k == "" or out.size() >= n: break
				out.append(kinds[k][int(used.get(k, 0))]); used[k] = int(used.get(k, 0)) + 1
		else:
			for id in (STYLE[style].spells as Array) + SPELL_ORDER:
				while out.size() < n and int(have.get(id, 0)) < COPIES and int(spells.get(id, 0)) > 0: out.append(spell_card(String(id))); have[id] = int(have.get(id, 0)) + 1; spells[id] = int(spells[id]) - 1
	return out
static func _suits(sp: String, want: int, style: String, already: int) -> float:
	## How well a creature fills a place that wants a card of this cost in this kind of deck.
	var rw := row(sp); return (3.0 if style == "balanced" or String(rw.deck).split(",").has(style) else 0.0) - 4.0 * absf(float(int(rw.cost) - want)) - float(already)
static func _pick(kinds: Dictionary, used: Dictionary, want: int, style: String) -> String:
	var best := ""; var bv := -INF
	for k in kinds:
		if int(used.get(k, 0)) >= (kinds[k] as Array).size(): continue
		var v := _suits(String(k), want, style, int(used.get(k, 0)))
		if v > bv: bv = v; best = String(k)
	return best

# ------------------------------------------------------------------ 1.27.0: the parts the creature cards share
static func _lane_of(s: Dictionary, side: int, u: Dictionary) -> int:
	for l in LANES:
		var v = s.units[side][l]
		if v != null and int(v.id) == int(u.id): return l
	return -1
static func _count(s: Dictionary, side: int) -> int: return (s.units[side] as Array).filter(func(v): return v != null).size()
static func _others(s: Dictionary, side: int, lane: int, fx: String) -> int:
	## The numbers of all creatures on that side that do this, but for the one in `lane`, added up.
	var n := 0
	for l in LANES:
		var v = s.units[side][l]
		if v != null and l != lane and _tr(v) == fx: n += maxi(1, int(v.tn))
	return n
static func _beside(s: Dictionary, ev := []) -> void:
	## 2.1.0: the health a Clover Stag gives whoever stands next to it comes and goes with it. Asked for whenever somebody has come, gone or moved. Losing it kills nobody.
	for side in 2:
		for l in LANES:
			var u = s.units[side][l]
			if u == null: continue
			var up := _near(s, side, l, "near_grow"); var more := up - int(u.get("up", 0))
			if more == 0: continue
			u["up"] = up; u.max = maxi(1, int(u.max) + more); u.hp = maxi(1, int(u.hp) + more)
			if not ev.is_empty(): _trig_ev(ev, side, l, u, "%+d health" % more, {"left": int(u.hp), "atk": atk_of(s, side, u)})
static func _near(s: Dictionary, side: int, lane: int, fx: String) -> int:
	## The same for the creatures in the lanes beside it.
	var n := 0
	for l in [lane - 1, lane + 1]:
		if l >= 0 and l < LANES and _tr(s.units[side][l]) == fx: n += maxi(1, int(s.units[side][l].tn))
	return n
static func _stun(u) -> void:
	if u != null and _tr(u) != "hardy": u.stun = true
static func _poison(u, n := 1) -> void:
	if u != null and _tr(u) != "hardy": u.poison = maxi(int(u.poison), n)      # 1.27.0: how much it takes at the end of every round
static func _chill(u) -> void:
	if u != null and _tr(u) != "hardy": u.chill = 2
static func _token(s: Dictionary, side: int, lane: int, card: Dictionary, atk: int, hp: int, nm: String, ev := []) -> void:
	## A creature that another one makes stands in that lane, if it is free. It has no card of its own: once it leaves it is gone.
	if s.units[side][lane] != null: return
	var c := card.duplicate(); c["token"] = true; c["tok"] = [atk, hp, nm]; var u := _unit(s, c); s.units[side][lane] = u; ev.append({"t": "join", "side": side, "lane": lane, "id": int(u.id), "u": u.duplicate()})
static func _free_lane(s: Dictionary, side: int) -> int:
	for l in [1, 0, 2]: if s.units[side][l] == null: return l
	return -1
static func _mend(s: Dictionary, side: int, n: int, ev := [], u = null, lane := -1) -> void:
	## A player heals. With a creature: it is that one's doing, and the table shows it.
	if not heals(s) or n <= 0: return
	s.hp[side] = int(s.hp[side]) + n
	if u != null: _trig_ev(ev, side, lane, u, "+%d health" % n, {"php": [side, int(s.hp[side])]})
static func _quake(s: Dictionary, side: int, lane: int, n: int, ev: Array) -> void:
	## Every creature but the one in that lane is hurt. All of them at once: whoever falls does not save the next.
	var me = s.units[side][lane]; var hit := []
	for sd in 2:
		for l in LANES:
			var v = s.units[sd][l]
			if v != null and (me == null or int(v.id) != int(me.id)): hit.append([sd, l, int(v.id)])
	for q in hit: if s.units[q[0]][q[1]] != null and int(s.units[q[0]][q[1]].id) == int(q[2]): _hurt(s, q[0], q[1], n, ev, [side, lane], "zap" if not ev.is_empty() else "trig")
static func _let_out(s: Dictionary, side: int, lane: int, u: Dictionary, ev: Array) -> void:
	## 1.27.0: what a Bog Toad has swallowed gets out: into the lane facing it, or another free one, or its owner's hand.
	if u.get("held") == null: return
	var v: Dictionary = u.held; u.held = null; var foe := 1 - side; var to := lane if s.units[foe][lane] == null else _free_lane(s, foe)
	if to >= 0: s.units[foe][to] = v; ev.append({"t": "join", "side": foe, "lane": to, "id": int(v.id), "u": v.duplicate()})
	elif s.hand[foe].size() < HAND_MAX and not bool(v.card.get("token", false)): s.hand[foe].append(v.card)
static func _alive(s: Dictionary, side: int, lane: int, u: Dictionary) -> bool: return s.units[side][lane] != null and int(s.units[side][lane].id) == int(u.id)
static func _blow(s: Dictionary, side: int, lane: int, u: Dictionary, at: int, atk: int, ev: Array) -> bool:
	## One creature's attack lands on another. Returns whether that one fell.
	var foe := 1 - side; var tg: Dictionary = s.units[foe][at]; var fx := _tr(u); var n := int(u.tn); var pierce := fx == "pierce"; var tid := int(tg.id); var dmg := atk
	if (fx == "bully" and int(tg.hp) < int(u.hp)) or (fx == "prey" and (tg.stun or tg.brace or int(tg.poison) > 0)): dmg *= 2
	if has_kw(s, tg, "flying") and not has_kw(s, u, "flying") and not pierce: dmg = mini(dmg, 1)      # Flying: ground blows only graze it
	if fx == "stunner" and not tg.brace: _stun(tg)
	if has_kw(s, u, "poison"): _poison(tg)
	if has_kw(s, u, "chill"): _chill(tg)
	if fx == "steal_atk" and int(tg.st.atk) + int(tg.buff) > 0: _grown(s, ev, foe, tg, -n, 0); _grown(s, ev, side, u, n, 0)
	var over := _hurt(s, foe, at, dmg, ev, [side, lane], "hit", pierce)
	if fx == "execute" and _alive(s, foe, at, tg) and int(tg.hp) <= n: _trig_ev(ev, side, lane, u, "Finishes it"); _hurt(s, foe, at, 0, ev, [side, lane], "kill")
	var fell := not _alive(s, foe, at, tg)
	if _alive(s, side, lane, u):
		if fell and fx == "kill_grow" and not bool(u.get("fed", false)): u["fed"] = true; _grown(s, ev, side, u, n, n)      # 2.1.0: only the first time
		if fell and fx == "kill_ward": u.shield = true; _trig_ev(ev, side, lane, u, "Ward", {"shield": true})
		if over > 0 and has_kw(s, u, "trample"): _at_player(s, side, lane, u, over, ev, {"trample": true})      # 0.91.0: Trample: what was left over goes on through
		_struck(s, side, lane, u, at, tg, ev)
	return fell
static func _struck(s: Dictionary, side: int, lane: int, u: Dictionary, at: int, tg: Dictionary, ev: Array) -> void:
	## What it costs a creature (u) to attack that one (tg), whether it still stands or not.
	var foe := 1 - side; var from := [foe, at]
	match _tr(tg):
		"hurt_poison": _poison(u, int(tg.tn)); _trig_ev(ev, side, lane, u, "Poisoned", {"poison": int(u.poison)})
		"hurt_stun": _stun(u); _trig_ev(ev, side, lane, u, "Stunned", {"stun": bool(u.stun)})
		"hurt_weaken": _grown(s, ev, side, u, -int(tg.tn), 0)
	var thorny: int = (1 if String(tg.gear) == "thorn_mail" else 0) + (1 if has_kw(s, tg, "thorns") else 0)
	if thorny > 0 and _alive(s, side, lane, u): _hurt(s, side, lane, thorny, ev, from, "splash")      # Thorn Mail, Thorns
static func _round_end(s: Dictionary, side: int, lane: int, u: Dictionary, ev: Array) -> void:
	var n := int(u.tn); var foe := 1 - side; var others: Array = (s.units[side] as Array).filter(func(v): return v != null and int(v.id) != int(u.id))
	match _tr(u):
		"end_heal", "end_heal_one":
			if heals(s) and int(u.hp) < int(u.max): var was := int(u.hp); u.hp = mini(int(u.max), int(u.hp) + n); _trig_ev(ev, side, lane, u, "+%d" % (int(u.hp) - was), {"left": int(u.hp)})
		"end_health": _grown(s, ev, side, u, 0, n)
		"end_atk": _grown(s, ev, side, u, n, 0)
		"end_grow": _grown(s, ev, side, u, n, n)
		"end_ward":
			if not u.shield: u.shield = true; _trig_ev(ev, side, lane, u, "Ward", {"shield": true})
		"end_zap":
			if s.units[foe][lane] != null: _trig_ev(ev, side, lane, u, "%d damage" % n); _hurt(s, foe, lane, n, ev, [side, lane], "zap")
		"end_zap_all":
			if _any(s, foe):
				_trig_ev(ev, side, lane, u, "%d damage to all" % n)
				for l in LANES: _hurt(s, foe, l, n, ev, [side, lane], "zap")
		"end_face": _trig_ev(ev, side, lane, u, "%d damage" % n); _face(s, foe, n, ev, [side, lane])
		"end_heal_me": _mend(s, side, n, ev, u, lane)
		"end_heal_allies", "end_heal_all":
			if not heals(s): return
			var hurt: Array = (others + ([u] if _tr(u) == "end_heal_all" else [])).filter(func(v): return int(v.hp) < int(v.max))
			for v in hurt: v.hp = mini(int(v.max), int(v.hp) + n); _trig_ev(ev, side, _lane_of(s, side, v), v, "+%d" % n, {"left": int(v.hp)})
			if _tr(u) == "end_heal_all": _mend(s, side, n, ev, u, lane)
		"end_allies_grow":
			for v in others: _grown(s, ev, side, v, n, n)
		"end_draw":
			for i in n: _draw(s, side)
			_trig_ev(ev, side, lane, u, "Draws a card")
		"end_spirit": gain(s, side, n); _trig_ev(ev, side, lane, u, "+%d spirit" % n)
		"end_spawn":
			var to := _free_lane(s, side)
			if to >= 0: _token(s, side, to, {"sp": "thorn_spider", "v": 0, "mods": [], "lvl": 1}, 1, 1, "Spiderling", ev)
		"end_bounce":
			if s.units[foe][lane] != null and s.hand[foe].size() < HAND_MAX: _trig_ev(ev, side, lane, u, "Sends it back"); _leave(s, foe, lane, true, ev)
		"end_return":
			if s.hand[side].size() < HAND_MAX: _leave(s, side, lane, true, ev)
		"melt": _trig_ev(ev, side, lane, u, "Melts", {"left": maxi(0, int(u.hp) - n)}); _lose(s, side, lane, n, ev)

# ------------------------------------------------------------------ decks built on purpose
## How a deck can be meant to play: in words, what its fifteen creatures cost, and the ten cards that go with them (2.1.0: it was twelve and eight). Which creatures belong in it is on
## their rows (`deck`).
const STYLE := {
	"rush": {"words": "a fast, aggressive deck", "curve": [1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5], "spells": ["adrenaline", "blood_rite", "war_drum", "fury", "dart", "whet", "meteor", "quicken", "zap", "rally_cry"]},
	"wall": {"words": "a slow deck of tough creatures", "curve": [1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 6], "spells": ["fireball", "stoneskin", "spring", "snap_trap", "zap", "bulwark", "vigor_totem", "thorn_mail", "venom", "cull"]},
	"control": {"words": "a deck full of tricks", "curve": [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 5, 5, 6], "spells": ["venom", "zap", "fireball", "siphon", "cull", "shove", "storm", "insight", "chain", "wither"]},
	"pack": {"words": "a deck of creatures that help each other", "curve": [1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 4, 5, 6], "spells": ["kin_fury", "prism_burst", "pack_unity", "banner", "war_drum", "mass_mend", "zap", "venom", "verdant_surge", "whet"]},
	"death": {"words": "a deck that gets stronger as its creatures die", "curve": [1, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 4, 5, 6], "spells": ["second_wind", "bone_altar", "devour", "ossuary_bell", "scavenge", "blood_rite", "zap", "venom", "overcharge", "offering"]},
	"spell": {"words": "a deck built around its spells", "curve": [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 6], "spells": ["zap", "spark", "venom", "arcane_echo", "momentum", "firebolt", "crescendo", "chain", "cull", "overcharge"]},
	"balanced": {"words": "a well-rounded deck", "curve": [1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5, 6], "spells": ["spark", "venom", "zap", "fireball", "stoneskin", "insight", "banner", "siphon", "study", "chain"]}}

static func style_of(who: String) -> String:
	## How somebody likes to play. It is always the same for the same person.
	return String(DB.RING_MASTERS[who].style) if DB.RING_MASTERS.has(who) else String(STYLE.keys()[absi(hash(who)) % STYLE.size()])
static func deck_by(who: String, zones: Array, seed_: int, luck: float, made: int) -> Array:
	## 1.27.0: the deck of somebody from these zones. All cards are worth what they cost, so what makes one deck better than another is how well its cards go together:
	## made 0 is whatever cards they have, 1 a deck with a plan, 2 a good one, 3 a very good one and 4 as good as they come.
	## The better ones have cards from the caves and ruins too, and the best a boss or two.
	return npc_deck(String(zones[0]), seed_, luck) if made <= 0 else built_deck(style_of(who), zones + [[], [], ["cave", "ruin"], ["cave", "ruin", "boss"], ["cave", "ruin", "boss"]][clampi(made, 0, 4)], seed_, luck, [0, 20, 40, 75, 200][clampi(made, 0, 4)])
static func built_deck(style: String, biomes: Array, seed_: int, luck: float, looked_at := 45) -> Array:
	## A deck chosen, not dealt: so many creatures from the player's zones are looked over (looked_at), and the fifteen that suit the way this
	## player plays are kept, one for each step of a spirit curve; with them go the ten other cards the style is built round.
	var r := RandomNumberGenerator.new(); r.seed = seed_; var keep := G.rng; G.rng = r; var pool := []; var st: Dictionary = STYLE.get(style, STYLE["balanced"])
	for i in maxi(looked_at, 18):
		var ids: Array = DB.by_biome[String(biomes[i % biomes.size()])]; pool.append({"sp": String(ids[r.randi() % ids.size()]), "v": G.roll_variant(luck), "mods": [], "lvl": 1, "grade": "living", "gen": 0})
	G.rng = keep
	var out := []; var kinds := {}; var used := {}
	for c in pool:
		if not kinds.has(c.sp): kinds[c.sp] = []
		if (kinds[c.sp] as Array).size() < COPIES: kinds[c.sp].append(c)
	for want in st.curve:
		var k := _pick(kinds, used, int(want), style)
		if k == "": break
		var card: Dictionary = kinds[k][int(used.get(k, 0))]; used[k] = int(used.get(k, 0)) + 1; card["uid"] = -100 - out.size(); out.append(card)
	for id in st.spells: out.append(spell_card(String(id)))
	return out

static func master(cfg: Dictionary, who: String, seed_: int, luck: float) -> Dictionary:
	## If this player is one of the masters, gives the match their own deck, their way of playing, and a line that says so.
	if not DB.RING_MASTERS.has(who): return cfg
	var m: Dictionary = DB.RING_MASTERS[who]; cfg["deck"] = built_deck(String(m.style), (m.from as Array) + ["cave", "ruin", "boss"], seed_, luck, int(m.looked)); cfg["deep"] = int(m.deep)
	cfg["style"] = "%s plays %s." % [String(m.short), String(STYLE[m.style].words)]; return cfg

static func npc_deck(biome: String, seed_: int, luck := -1.0) -> Array:
	## The cards a player from that zone would carry: sixteen of its creatures, and nine spells and utility cards. Players from the
	## gentler zones carry only the cheap ones; further north the dear ones turn up too.
	var r := RandomNumberGenerator.new(); r.seed = seed_; var keep := G.rng; G.rng = r; var out := []
	var lv := int(G.biome_level.get(biome, 1))
	if luck < 0.0: luck = 1.0 + 0.4 * lv
	var have := {}; var tries := 0
	while out.size() < 16 and tries < 250:
		tries += 1; var inst := G.make_inst(G.roll_species(biome), 1, luck); var key := String(inst.sp)
		if int(have.get(key, 0)) >= COPIES and tries < 200: continue        # two of any creature in a deck, whatever its rarity
		have[key] = int(have.get(key, 0)) + 1; out.append({"uid": -100 - out.size(), "sp": inst.sp, "v": inst.v, "mods": [], "lvl": 1, "grade": "living", "gen": 0})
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
