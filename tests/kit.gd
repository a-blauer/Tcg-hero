class_name Kit
## Things the tests and the picture modes need that the game itself does not do: random cards by the handful, as essence used to make them until 1.26.0.
static func roll(zone: String, g: int) -> Dictionary:
	## A creature from a zone ("" or any other word: any zone that has been visited), of the essence's rarity or now and then better.
	var zones := G.essence_zones(); var pool: String = zone if DB.by_biome.has(zone) else String(zones[G.rng.randi() % zones.size()]); var inst := G.make_inst(G.roll_species(pool), maxi(1, G.level_of(pool if DB.BIOMES.has(pool) else String(G.state.start_biome))), 1.0)
	for tries in 400:
		if int(inst.v) >= g - 1: break
		inst["v"] = G.roll_variant(1.0)
	inst["v"] = maxi(int(inst.v), clampi(g - 1, 0, 4)); return inst
static func spell(g: int) -> String:
	var ids: Array = Ring.SPELL_ORDER.filter(func(q): return Ring.rarity_of(q) >= clampi(g - 1, 0, 4)); var w: Array = ids.map(func(id): return float([5.0, 4.0, 2.4, 1.1, 0.45][Ring.rarity_of(id)])); var r: float = G.rng.randf() * float(w.reduce(func(a, x): return a + x, 0.0))
	for i in ids.size():
		r -= float(w[i])
		if r <= 0.0: return String(ids[i])
	return String(ids[0])
static func cards(zone: String, g: int, n: int, kind := "") -> Array:
	## Up to n cards on the print queue, each for a sheet of paper and one essence of that rarity. They count as known. kind: "creature", "spell", or either.
	var out := []
	if kind == "": kind = G.imbue_only
	for i in n:
		var at := -1
		for k in G.state.packs.size():
			if int(G.state.packs[k].g) == g:
				at = k; break
		if at < 0 or G.paper_ready() < 1: break
		G.state.packs.remove_at(at); G.take_paper(); var card: Dictionary
		if kind == "spell" or (kind == "" and G.rng.randf() < G.SPELL_SHARE): card = G.key_card("s:" + spell(g)); G.mark_spell_found(String(card.spell))
		else: var it := roll(zone, g); card = G.key_card("%s:%d" % [it.sp, int(it.v)]); card["lvl"] = int(it.lvl); card["mods"] = (it.mods as Array).duplicate(); G.mark_printed(String(it.sp), int(it.v)); G.mark_seen(String(it.sp), int(it.v)); G.mark_owned(String(it.sp))
		card.merge({"uid": G.uid(), "stall": false, "show": false, "mint": false, "art": G.rng.randi() % 10000, "ess": [zone, g]}, true); G.roll_finish(card, g)
		G.line().append({"c": card, "st": 0, "qs": [G.PLAIN_Q, G.PLAIN_Q, 0.0, 0.0]}); G.state.stats.pressed += 1; G.state.stats["opened"] = int(G.state.stats.get("opened", 0)) + 1; out.append(card)
	out.sort_custom(func(a, c): return G.card_value(a) < G.card_value(c)); G.changed.emit(); return out
static func all() -> Array:
	var out := []; var st: Array = G.essence_stacks(); st.reverse()
	for s in st: out.append_array(cards(String(s.b), int(s.g), int(s.n)))
	return out
static func know(c := 8, r := 3) -> void:
	## The shop knows at least so many Commons and Rares: a set to make booster packs from.
	for sp in DB.species_list:
		var k := Packs.known()
		if int(k[0]) >= c and int(k[1]) >= r: return
		if String(DB.species[sp].biome) == "boss": continue
		if int(k[0]) < c and not G.printed(String(sp), 0): G.mark_printed(String(sp), 0)
		elif int(k[1]) < r and not G.printed(String(sp), 2): G.mark_printed(String(sp), 2)
static func card(sp: String, v: int, more := {}) -> Dictionary:
	## A plain card in stock.
	var c := {"uid": G.uid(), "sp": sp, "v": v, "mods": [], "lvl": 1, "grade": "essence", "gen": 0, "stall": false, "show": false, "bond": 0, "bonus": 1.0, "mint": false}; c.merge(more, true); G.state.cards.append(c); return c
static func for_packs(n := 1, copies := 1) -> void:
	## The cards for n booster packs: five different Commons and a Rare for each, and so many copies of every one.
	know()
	for i in n: for k in copies:
		for j in 5: card(String(DB.species_list[j]), 0)
		card(String(DB.species_list[5 + i]), 2)
