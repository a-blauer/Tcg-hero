class_name Packs
## 1.26.0: booster packs. People pay extra for a pack because they do not know what is inside, and the rules follow from that:
## - there has to be a set to draw from: KNOW_C different Commons and KNOW_R different Rares (or better) you can print;
## - every card in a pack is a different one;
## - what a pack fetches over its cards (extra) grows with how many Rares or better you can print, from nothing at KNOW_R to EXTRA at FULL;
## - it sells for what its cards fetch that day, and selling it counts as selling them (sold): the same cheap cards packed again and again lose their price.
## A pack in G.boosters() is {uid, c: [[market key, worth], ...], q: how well it was sealed}, or {uid, v: worth} for one from before this and for a set of your own.

const COMMONS := 5
const RARES := 1
const KNOW_C := 8
const KNOW_R := 3
const FULL := 12
const EXTRA := 0.6
const OLD := 1.3                 # what the rack adds to a pack whose worth is set
const COUNTS := 0.6              # what a card sold in a pack counts for on the market, against one sold by itself
const LEAST := 30

# ------------------------------------------------------------------ the set
static func known() -> Array:
	## [different Commons you can print, different Rares or better].
	var c := 0; var r := 0
	for sp in G.state.get("printed", {}):
		if not DB.species.has(String(sp)) or String(DB.species[sp].biome) == "boss": continue
		var on: Array = G.state.printed[sp]
		if bool(on[0]): c += 1
		for v in range(2, 5): if bool(on[v]): r += 1
	return [c, r]
static func ready() -> bool: var k := known(); return int(k[0]) >= KNOW_C and int(k[1]) >= KNOW_R
static func extra(rares := -1) -> float:
	## How much more a pack fetches than the cards in it, as a share.
	if rares < 0: rares = int(known()[1])
	return EXTRA * clampf(float(rares - KNOW_R) / float(FULL - KNOW_R), 0.0, 1.0)
static func set_words() -> String:
	## What your set still lacks, or "".
	var k := known(); var need := []
	if int(k[0]) < KNOW_C: need.append("%d Commons (you know %d)" % [KNOW_C, int(k[0])])
	if int(k[1]) < KNOW_R: need.append("%d Rares or better (you know %d)" % [KNOW_R, int(k[1])])
	return "" if need.is_empty() else "Learn %s first." % " and ".join(need)
static func extra_words() -> String:
	var r := int(known()[1]); var e := int(round(extra(r) * 100.0))
	if r >= FULL: return "Packs sell for %d%% more than their cards. That is the most they can." % e
	return ("Packs sell for %d%% more than their cards." % e if e > 0 else "Packs sell for what their cards are worth.") + " Each new Rare or better you learn adds %d%%." % int(round(EXTRA * 100.0 / (FULL - KNOW_R)))

# ------------------------------------------------------------------ sealing one
static func pool(rare: bool, spares := false) -> Array:
	## The cards that could go in a pack, cheapest first: Commons, or Rares and better. Plain cards with no job. With spares, the best copy of each is kept back.
	var all: Array = G.state.cards.filter(func(c): return not c.has("spell") and (int(c.v) >= 2 if rare else int(c.v) == 0) and G.card_free(c) and not c.get("worn", false) and String(c.get("finish", "")) == "" and int(c.get("slab", 0)) == 0 and not G.is_promo(c) and not c.has("trophy"))
	all.sort_custom(func(a, b): return G.card_value(a) > G.card_value(b)); var out := []; var seen := {}
	for c in all:
		var k := G.mkey(c)
		if spares and not seen.has(k): seen[k] = true; continue
		out.append(c)
	out.reverse(); return out
static func next(spares := false) -> Array:
	## The six cards the next pack would be made of, all different: the cheapest Commons and the cheapest Rare. Empty if there are not enough.
	var out := []; var seen := {}
	for c in pool(false, spares):
		var k := G.mkey(c)
		if out.size() < COMMONS and not seen.has(k): seen[k] = true; out.append(c)
	var r := pool(true, spares); return out + r.slice(0, RARES) if out.size() == COMMONS and r.size() >= RARES else []
static func possible(spares := false) -> int:
	## How many packs the cards in stock would make.
	if not ready(): return 0
	var n := {}; var r := pool(true, spares).size() / RARES
	for c in pool(false, spares): var k := G.mkey(c); n[k] = int(n.get(k, 0)) + 1
	var m := 0
	while m < r:
		var got := 0
		for k in n: got += mini(int(n[k]), m + 1)
		if got < COMMONS * (m + 1): break
		m += 1
	return m
static func why(spares := false) -> String:
	## Why no pack can be sealed now, or "".
	var s := set_words()
	if s != "": return s
	if not next(spares).is_empty(): return ""
	var kinds := {}
	for c in pool(false, spares): kinds[G.mkey(c)] = true
	var w := "spare " if spares else ""; return "Needs %d different %sCommons and a %sRare or better. You have %d and %d." % [COMMONS, w, w, kinds.size(), pool(true, spares).size()]
static func seal(spares := false) -> Dictionary:
	## Seals the next pack. {} if there is none to seal.
	if not ready(): return {}
	var cs := next(spares)
	if cs.is_empty(): return {}
	var p := {"uid": G.uid(), "c": cs.map(func(c): return [G.mkey(c), G.card_value(c)]), "q": 1.0}
	for c in cs: G.remove_card(c)
	G.boosters().append(p); G.state.stats["packs"] = int(G.state.stats.get("packs", 0)) + 1; G.flag("pack"); G.changed.emit(); return p
static func again(p: Dictionary) -> void:
	## One more just like it: Big batches.
	var t := p.duplicate(true); t["uid"] = G.uid(); G.boosters().append(t); G.state.stats["packs"] = int(G.state.stats.get("packs", 0)) + 1

# ------------------------------------------------------------------ selling one
static func of_cards(cs: Array) -> int:
	## What these six cards would sell for as a pack today, in tenths.
	return price({"c": cs.map(func(c): return [G.mkey(c), G.card_value(c)]), "q": 1.0})
static func apart(p: Dictionary) -> int:
	## And what they would bring one by one.
	var v := 0.0
	for e in p.get("c", []): v += float(e[1]) * G.demand(String(e[0]))
	return Coin.q(v * _mult())
static func _mult() -> float: return float(DB.PRICE_TIERS[G.price_tier()][1]) * G.rank_price()
static func price(p: Dictionary) -> int:
	if not p.has("c"): return Coin.q(maxf(LEAST, float(p.get("v", 0)) * OLD) * _mult())
	var v := 0.0
	for e in p.c: v += float(e[1]) * G.demand(String(e[0]))
	return Coin.q(maxf(LEAST, v * (1.0 + extra()) * float(p.get("q", 1.0))) * _mult())
static func by_uid(id: int) -> Dictionary:
	for p in G.boosters(): if int(p.uid) == id: return p
	return {}
static func sold(p: Dictionary, share := 1.0) -> void:
	## Off the shelf, and everything in it counts on the market.
	G.boosters().erase(p)
	for e in p.get("c", []): G.key_sold(String(e[0]), COUNTS * share)
static func dearest() -> Array:
	## Every pack in stock, the most expensive first.
	var l: Array = G.boosters().map(func(p): return [price(p), p]); l.sort_custom(func(a, b): return int(a[0]) > int(b[0])); return l.map(func(q): return q[1])
static func older(d: Dictionary) -> void:
	## Packs from before 1.26.0 were only a number: what they were worth.
	var out := []
	for p in d.get("boosters", []):
		if p is Dictionary: out.append(p)
		else: d["next_uid"] = int(d.get("next_uid", 1)) + 1; out.append({"uid": int(d.next_uid), "v": int(p)})
	d["boosters"] = out
