class_name Foil
## Cards that were not printed in your shop: booster packs from outside, and damaged cards dug up from the ground.
## A pack holds five cards. How good a pack is says which rarities it leans to and how far away its cards come from. What it costs at Vellum & Vane is worked
## out from what is in it (price): its cards are worth less than that on average (BACK), so buying packs loses gold in the long run, but now and then there
## is a card in one worth many times its price. At the tavern a Fair player or better plays for one, against your buy-in (G.tavern_match).
## A damaged card shows nothing of what it is until its dirt comes off at the Restoration Table. What it is, is settled when it first lies on the bench, and
## stays so (next_old): whoever stops halfway finds the same card there the next time, and cannot try again for a better one.
## None of these cards teach you to print them.

const NEAR := ["meadow", "forest", "autumn"]
const MID := ["coast", "swamp", "fungal"]
const FAR := ["steppe", "desert", "barrens", "volcanic", "crystal", "tundra"]
## spell_at: the card that is, half the time, a spell or utility card. rows: for each of the five cards, how often it is Common, Uncommon, Rare, Epic, Mythic; plain: how many of them are of the cheaper creatures (TIERS);
## from: how often from each part of the world; holo: how often the last card is holographic; day: how many Vellum & Vane has for you in a day
const TIERS := [[0, 5.0, 4.0, 2.4, 1.1, 0.45], [0, 6.0, 1.6, 0.25, 0.0, 0.0]]      # how often each tier of creature turns up: as anywhere (G.roll_species), and among the plain ones
const KINDS := {
	1: {"name": "Bronze Pack", "rows": [[100, 0, 0, 0, 0], [100, 0, 0, 0, 0], [100, 0, 0, 0, 0], [55, 45, 0, 0, 0], [0, 75, 16, 6, 3]], "plain": 4, "spell_at": 3, "from": [92, 7, 1], "holo": 0.03, "day": 6},
	2: {"name": "Silver Pack", "rows": [[72, 28, 0, 0, 0], [72, 28, 0, 0, 0], [72, 28, 0, 0, 0], [0, 100, 0, 0, 0], [0, 0, 76, 18, 6]], "plain": 4, "spell_at": 3, "from": [52, 40, 8], "holo": 0.06, "day": 3},
	3: {"name": "Gold Pack", "rows": [[40, 60, 0, 0, 0], [40, 60, 0, 0, 0], [0, 72, 28, 0, 0], [0, 0, 90, 10, 0], [0, 0, 34, 48, 18]], "plain": 3, "spell_at": 1, "from": [12, 46, 42], "holo": 0.12, "day": 1}}
const OLD := {"row": [60, 27, 10, 2.5, 0.5], "from": [77, 17, 6], "holo": 0.05}
const BACK := 0.76                 # the share of its price that a pack's cards are worth on average

static func name_of(k: int) -> String: return String(KINDS[k].name)
static func item(k: int) -> String: return "pack_%d" % k
static func poster(k: int) -> String:
	## The creature on the front of a kind of pack, where only one is shown: one from the zones its cards come from, a new one every week.
	var z: String = [NEAR, MID, FAR][k - 1][absi(hash([int(G.state.seed), int(G.state.day) / 7, k])) % [NEAR, MID, FAR][k - 1].size()]; var ids: Array = (DB.by_biome[z] as Array).filter(func(sp): return int(DB.species[sp].tier) >= 2); return String(ids[absi(hash([int(G.state.day) / 7, k, 3])) % ids.size()])

# ------------------------------------------------------------------ what comes out
static func _pick(w: Array) -> int:
	var t := 0.0
	for x in w: t += float(x)
	var r := G.rng.randf() * t
	for i in w.size():
		r -= float(w[i]); if r < 0.0: return i
	return w.size() - 1
static func _card(row: Array, from: Array, holo: float, not_these := {}, plain := false) -> Dictionary:
	var c := {}
	for t in 12:
		var v := _pick(row); var z: Array = [NEAR, MID, FAR][_pick(from)]; var ids: Array = DB.by_biome[String(z[G.rng.randi() % z.size()])]; var tw: Array = TIERS[1 if plain else 0]; var sp := String(ids[_pick(ids.map(func(q): return tw[int(DB.species[q].tier)]))]); c = {"sp": sp, "v": v, "mods": [], "lvl": level_of(String(DB.species[sp].biome)), "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0}
		if not not_these.has(sp): break
	if G.rng.randf() < holo: c["finish"] = "holo"
	return c
static func level_of(zone: String) -> int: return maxi(1, G.level_of(zone))
static func roll(k: int) -> Array:
	## The five cards of a pack, the least rare first; no creature twice.
	var out := []; var seen := {}; var d: Dictionary = KINDS[k]
	for i in d.rows.size():
		if i == int(d.spell_at) and G.rng.randf() < 0.5: var sc := _spell(d.rows[i]); if not sc.is_empty(): out.append(sc); continue
		var c := _card(d.rows[i], d.from, float(d.holo) if i == d.rows.size() - 1 else 0.0, seen, i < int(d.plain)); seen[c.sp] = true; out.append(c)
	out.sort_custom(func(a, b): return int(a.v) * 1000000 + G.card_value(a) < int(b.v) * 1000000 + G.card_value(b)); return out      # (a holo Common is still turned over before a Rare)
static func _spell(row: Array) -> Dictionary:
	## A spell or utility card of a rarity that turns up in this row.
	var v := _pick(row); var ids: Array = Ring.SPELL_ORDER.filter(func(id): return Ring.rarity_of(String(id)) == v); return {"spell": String(ids[G.rng.randi() % ids.size()]), "v": v} if not ids.is_empty() else {}

# ------------------------------------------------------------------ packs you have
static func held(k: int) -> int: return int((G.state.get("foil", {}) as Dictionary).get(str(k), 0))
static func all_held() -> int: return held(1) + held(2) + held(3)
static func add(k: int, n := 1) -> void:
	if not G.state.has("foil"): G.state["foil"] = {}
	G.state.foil[str(k)] = held(k) + n; G.changed.emit()
static func open(k: int) -> Array:
	## Tears one open. Its cards are put with yours, and returned to be shown.
	if held(k) <= 0: return []
	G.state.foil[str(k)] = held(k) - 1; var out := []; var n0: int = G.state.cards.size()
	for c in roll(k):
		if c.has("spell"): G.grant_spell(String(c.spell))
		else: G.make_card(c, "essence")
	out = G.state.cards.slice(n0); G.state.stats["packs_opened"] = int(G.state.stats.get("packs_opened", 0)) + 1; G.flag("pack"); return out
static func left_today(k: int) -> int:
	## How many of these Vellum & Vane still has for you today.
	var q: Dictionary = G.state.get("foil_sold", {}); return int(KINDS[k].day) - (int((q.get("n", {}) as Dictionary).get(str(k), 0)) if int(q.get("day", -1)) == int(G.state.day) else 0)
static func why(k: int) -> String:
	if left_today(k) <= 0: return "Sold out. More tomorrow."
	return "" if G.funds() >= price(k) else "You need %s gold." % Coin.s(price(k))
static func buy(k: int) -> bool:
	if why(k) != "": return false
	if int((G.state.get("foil_sold", {}) as Dictionary).get("day", -1)) != int(G.state.day): G.state["foil_sold"] = {"day": int(G.state.day), "n": {}}
	G._take(price(k)); G.state.foil_sold.n[str(k)] = int(G.state.foil_sold.n.get(str(k), 0)) + 1; add(k); return true
static func old() -> Dictionary:
	var c := _card(OLD.row, OLD.from, float(OLD.holo)); c["art"] = G.rng.randi() % 10000; c["no"] = G.rng.randi() % 9999; return c      # no: which one it is, for its wear and its dirt
static func next_old() -> Dictionary:
	## 2.0.1: The damaged card that comes onto this player's bench next.
	var p: Dictionary = G.state.player; var n = p.get("old_next")
	if not (n is Dictionary and DB.species.has(String(n.get("sp", ""))) and n.has("no")): n = old(); p["old_next"] = n
	return n
static func called(c: Dictionary) -> String: return ("Holo " if String(c.get("finish", "")) == "holo" else "") + G.inst_name(c)
static func old_in_hand() -> bool: return G.restoring <= -20      # one is on this player's bench now

# ------------------------------------------------------------------ what it is worth
static var _means := {}
static func _mean(row: Array, from: Array, holo: float, plain := false) -> float:
	## What one card is worth on average, over everything it could be.
	var out := 0.0; var fs := 0.0; var rs := 0.0
	for x in from: fs += float(x)
	for x in row: rs += float(x)
	for f in 3:
		var zs: Array = [NEAR, MID, FAR][f]
		for z in zs:
			var ids: Array = DB.by_biome[z]; var tw := 0.0; var sum := 0.0
			for sp in ids:
				var w: float = TIERS[1 if plain else 0][int(DB.species[sp].tier)]; tw += w
				for v in 5: if float(row[v]) > 0.0: sum += w * float(row[v]) / rs * float(G.card_value({"sp": sp, "v": v, "mods": [], "lvl": level_of(z), "grade": "essence", "gen": 0, "bond": 0, "bonus": 1.0}))
			out += float(from[f]) / fs / zs.size() * sum / tw
	return out * (1.0 + holo * (float(DB.FINISH.holo[1]) - 1.0))
static func mean(k: int) -> float:
	var key := "%d:%d" % [k, int(G.state.get("renown", 0))]
	if not _means.has(key):
		var d: Dictionary = KINDS[k]; var t := 0.0
		for i in d.rows.size():
			var one := _mean(d.rows[i], d.from, float(d.holo) if i == d.rows.size() - 1 else 0.0, i < int(d.plain))
			if i == int(d.spell_at): one = one * 0.5 + _spell_mean(d.rows[i]) * 0.5
			t += one
		_means[key] = t
	return float(_means[key])
static func _spell_mean(row: Array) -> float:
	var out := 0.0; var rs := 0.0
	for x in row: rs += float(x)
	for v in 5:
		if float(row[v]) <= 0.0: continue
		var ids: Array = Ring.SPELL_ORDER.filter(func(id): return Ring.rarity_of(String(id)) == v); var s := 0.0
		for id in ids: s += float(G.spell_value(String(id)))
		out += float(row[v]) / rs * s / maxf(1.0, ids.size())
	return out
static func old_mean() -> float: return _mean(OLD.row, OLD.from, float(OLD.holo))
static func price(k: int) -> int:
	## In tenths of a gold piece, like all gold: a round number.
	var p := mean(k) / BACK; var step := 50.0; return int(ceilf(p / step) * step)
static func odds(k: int) -> Array:
	## How many packs, on average, for one with a Rare or better, an Epic or better, a Mythic.
	var out := []
	for v in [2, 3, 4]:
		var none := 1.0
		for row in KINDS[k].rows:
			var t := 0.0; var hit := 0.0
			for q in 5: t += float(row[q]); hit += float(row[q]) if q >= v else 0.0
			none *= 1.0 - hit / t
		out.append(1.0 / maxf(0.0001, 1.0 - none))
	return out
