class_name Learn
## 1.26.0: what essence is for. At the Essence Altar it teaches you a card: NEED of one rarity for a new card of that rarity (2.0.1: 4 of any of them; it was 4 Common,
## 2 Uncommon, 1 of anything better). It is always a card you do not know yet: a creature from a zone you have been to, or one time in four a spell or utility card. Once you know a card you
## can print it at the Card Press as often as you like, for paper and ink. What is known is G.state.printed and G.state.found_spells, as before.
const NEED := [4, 4, 4, 4, 4]

const START := [1, 1, 2]         # the tiers of the three Commons a new shop knows
const START_ESSENCE := 3         # and what is in its stock: with the first you bring home, enough for a new card
static func start() -> void:
	var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.seed), "grandmother"])
	if G.state.get("printed", {}).is_empty():
		for t in START:
			var l: Array = (DB.by_biome[String(G.state.start_biome)] as Array).filter(func(sp): return int(DB.species[sp].tier) == int(t) and not G.printed(String(sp), 0)); var sp := String(l[r.randi() % l.size()]); G.mark_printed(sp, 0); G.mark_seen(sp, 0)
	for i in START_ESSENCE: G.state.packs.append({"b": G.ESS, "g": 1})
static func need(v: int) -> int: return maxi(1, int(NEED[v]) - (1 if G.has_study("breed") else 0))      # Steady Hands: one less
static func have(v: int) -> int: return (G.state.get("packs", []) as Array).filter(func(p): return int(p.g) == v + 1).size()
static func fresh(v: int) -> Dictionary:
	## The cards of one rarity still to be learned: {"zones": {zone: [creatures]}, "spells": [ids], "n": how many}.
	var out := {"zones": {}, "spells": [], "n": 0}
	for b in G.essence_zones():
		var l: Array = (DB.by_biome.get(b, []) as Array).filter(func(sp): return not G.printed(String(sp), v))
		if not l.is_empty(): out.zones[b] = l; out.n += l.size()
	out.spells = Ring.shown_order().filter(func(id): return G.spell_rarity(String(id)) == v and not G.spell_found(String(id))); out.n += (out.spells as Array).size(); return out
static func left(v: int) -> int: return int(fresh(v).n)
static func total(v: int) -> int:
	## All the cards of a rarity you could learn where you have been: known or not.
	var n: int = Ring.shown_order().filter(func(id): return G.spell_rarity(String(id)) == v).size()
	for b in G.essence_zones(): n += (DB.by_biome.get(b, []) as Array).size()
	return n
static func can(v: int) -> int:
	## How many cards of a rarity the essence in stock would teach.
	return mini(have(v) / need(v), left(v))
static func why(v: int) -> String:
	if left(v) == 0: return "You know every %s card from the layers you have been to. Go farther down to find more." % String(DB.RARITY[v])
	if have(v) < need(v): return "You need %d %s essence. You have %d." % [need(v), String(DB.RARITY[v]), have(v)]
	return ""
static func ready() -> int:
	## The rarest card the essence in stock would teach now, or -1.
	for v in range(4, -1, -1): if can(v) > 0: return v
	return -1
static func one(v: int) -> Dictionary:
	## Learns one new card. Returns it as a plain card, or {}.
	if why(v) != "": return {}
	var spend := need(v)
	if not (GrandHall.has("archive") and G.rng.randf() < G.ARCHIVE_KEEP):      # the Archive: one time in five it costs nothing
		for i in range(G.state.packs.size() - 1, -1, -1):
			if spend > 0 and int(G.state.packs[i].g) == v + 1: G.state.packs.remove_at(i); spend -= 1
	var f := fresh(v); var key := ""; var spells: Array = f.spells; var zones: Array = (f.zones as Dictionary).keys(); var spell: bool = not spells.is_empty() and (zones.is_empty() or (G.imbue_only == "spell" or (G.imbue_only == "" and G.rng.randf() < G.SPELL_SHARE)))
	if spell: var id := String(spells[G.rng.randi() % spells.size()]); G.mark_spell_found(id); key = "s:" + id
	else:
		var z := String(zones[G.rng.randi() % zones.size()]); var sp := G.roll_species(z, f.zones[z]); G.mark_printed(sp, v); G.mark_seen(sp, v); G.mark_owned(sp); key = "%s:%d" % [sp, v]
	G.log_found(key); G.state.stats["opened"] = int(G.state.stats.get("opened", 0)) + 1; G.note("opened")
	if v == 4: G.flag("mythic")
	var card := G.key_card(key); card["uid"] = G.uid(); card["ess"] = [G.ESS, v + 1]; card["art"] = 0; G.just_found[int(card.uid)] = true; return card
static func many(v: int, n: int) -> Array:
	var out := []
	for i in n:
		var c := one(v)
		if c.is_empty(): break
		out.append(c)
	return _done(out)
static func all() -> Array:
	## Everything the essence in stock can teach, Commons first.
	var out := []
	for v in 5:
		while can(v) > 0:
			var c := one(v)
			if c.is_empty(): break
			out.append(c)
	return _done(out)
static func _done(out: Array) -> Array:
	if out.is_empty(): return out
	out.sort_custom(func(a, c): return G.card_value(a) < G.card_value(c)); G.flag("learn"); G.tip("print", "Now print it. Choose the card at the Card Press. Each one takes paper and ink."); G.changed.emit(); return out
