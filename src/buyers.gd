class_name Buyers
## 1.26.0: what customers can spend. A card you have learned can be printed as often as you like, so what limits the shop is who comes in, and everybody comes in
## with a budget (roll): most have a little, a few have a lot, and a better-known shop draws people with more. They take the best card they can pay for
## (Game.customer_pick), so an expensive card waits for somebody who can afford it, and a shop does best with something for everyone. How often somebody comes in
## who would take a card at its price is per_day(); word() says it for the player. plan() goes by it: the press's mix of best sellers, and what the staff print.
## All money here is in tenths of a gold, as everywhere.

const TYPICAL := [320, 360, 390, 410, 440, 480, 520, 620, 720, 830, 950, 1100]      # what a browser brings on average, by the shop's rank. --peek --only=econ260 shows what a day comes to
const PURSE := {"browser": 1.0, "kid": 0.35, "player": 1.3, "collector": 2.6, "tourist": 1.4, "patron": 5.0}      # and the others, against a browser
const SPREAD := 0.95             # how far apart they are: at this, one in seven has twice the average and one in forty-five has five times
const LEAST := 30                # nobody comes in with less than 3 gold
const PACK_MORE := 2.0           # for a booster pack they go this much higher: it is six cards
const AWAY_PAY := 0.85           # what a sale brings while only the clerk is there, against one made while you are in
const DAYS := 1.5                # how far ahead the press plans

static func mean(kind: String) -> float: return float(TYPICAL[clampi(G.rep_rank(), 1, TYPICAL.size()) - 1]) * float(PURSE.get(kind, 1.0)) * G.crowded()
static func roll(kind: String) -> int:
	## What one customer has to spend today.
	if G.sure_sale: return 1 << 40                                     # the tests: money is no object
	return maxi(LEAST, int(mean(kind) * exp(SPREAD * randfn(0.0, 1.0) - SPREAD * SPREAD / 2.0)))
static func share(kind: String, price: float) -> float:
	## How many of this kind of customer could pay a price, from 0 to 1.
	if price <= LEAST: return 1.0
	return 1.0 - _below((log(price / mean(kind)) + SPREAD * SPREAD / 2.0) / SPREAD)
static func _below(z: float) -> float: return 1.0 / (1.0 + exp(-0.07056 * z * z * z - 1.5976 * z))      # the bell curve, near enough
static func kinds() -> Array: return DB.PATRONS.keys().filter(func(k): return G.rep_rank() >= int(DB.PATRONS[k].rank))
static func _likes(card: Dictionary, kind: String) -> float:
	## How many of this kind would look at a card at all: a Traveler only at cards from their own zone.
	if kind == "tourist": return 0.0 if card.has("spell") or not G.isles_seen().has(String(DB.species[card.sp].biome)) else 1.0 / maxf(1.0, G.isles_seen().size())
	return 1.0 if G.suits(card, kind, "") else 0.0
static func per_day(card: Dictionary, price := -1.0) -> float:
	## How many of a day's customers would buy a card at its ticket, if nothing in the shop suited them better.
	if price < 0.0: price = float(G.ticket(card))
	var all := 0.0; var n := 0.0
	for k in kinds():
		var w := float(DB.PATRONS[k].w); all += w; var l := _likes(card, String(k))
		if l > 0.0: n += w * l * share(String(k), price) * G.buy_chance(String(k))
	return G.customers_per_day() * n / maxf(1.0, all)
static func rate(card: Dictionary, price := -1.0) -> String:
	## How often somebody comes in who would buy it: "3 a day", "1 every 4 days".
	var r := per_day(card, price); return "%d a day" % int(round(r)) if r >= 0.75 else ("1 every %d days" % int(round(1.0 / r)) if r >= 0.05 else "hardly any")
const BIDDERS := [3.2, 2.3, 1.8, 1.5]      # what the richest people at an auction have, against what a Patron brings on average: the richest gets the best lot, the next the next
static func bidder(i: int) -> int: return Coin.q(mean("patron") * float(BIDDERS[clampi(i, 0, BIDDERS.size() - 1)]))
static func word(card: Dictionary, price := -1.0) -> Array:
	## [how quickly it sells, the theme color for it, the same in numbers].
	var r := per_day(card, price); var line := "About %d customers a day would buy it at this price." % int(round(r)) if r >= 1.5 else ("About one customer a day would buy it at this price." if r >= 0.8 else "About one customer every %d days can afford it." % maxi(2, int(round(1.0 / maxf(0.02, r)))))
	if r >= 4.0: return ["Sells fast", "Good", line]
	if r >= 1.0: return ["Sells most days", "", line]
	if r >= 0.25: return ["Sells now and then", "Warn", line]
	return ["Rarely sells", "Bad", line]

# ------------------------------------------------------------------ the next customers, thought up
static func crowd(r: RandomNumberGenerator, n: int) -> Array:
	## n customers as they might come in: [[what kind, the zone they like, what they have to spend, how many cards they would take (0: they only look)], ...].
	var out := []; var ks := kinds(); var isles := G.isles_seen(); var all_w := 0.0
	for k in ks: all_w += G._patron_w(String(k))
	for i in n:
		var x := r.randf() * all_w; var kind := "browser"; var isle := String(isles[r.randi() % isles.size()])
		for k in ks:
			x -= G._patron_w(String(k))
			if x <= 0.0: kind = String(k); break
		var purse := maxi(LEAST, int(mean(kind) * exp(SPREAD * r.randfn(0.0, 1.0) - SPREAD * SPREAD / 2.0))); var cards := 1 if r.randf() <= G.buy_chance(kind) else 0
		for q in G.ALSO: if r.randf() <= float(q) and cards == G.ALSO.find(q) + 1: cards += 1
		out.append([kind, isle, purse, cards])
	return out
static func _crowd_rng() -> RandomNumberGenerator: var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.seed), int(G.state.day), "crowd"]); return r      # the same ones all day, so that an answer holds still
static func _first(from: Array, purse: int, kind: String, isle: String) -> int:
	## The dearest of these (they lie dearest first) that somebody likes and can pay for, or -1.
	for y in from.size(): if int(from[y].v) <= purse and G.suits(from[y].c, kind, isle): return y
	return -1
static func mix(pool: Array, n: int) -> Array:
	## Up to n of these cards to put on show, so that there is something for every budget: what the next customers would take beside what is there already; then the cheapest.
	var priced := func(c: Dictionary) -> Dictionary: return {"v": G.ticket(c), "c": c}
	var dear := func(a: Dictionary, c: Dictionary) -> bool: return a.v > c.v
	var shown: Array = G.state.cards.filter(func(c): return c.get("stall", false) and not c.get("held", false)).map(priced); var left: Array = pool.map(priced); shown.sort_custom(dear); left.sort_custom(dear); var out := []; var r := _crowd_rng()
	for round_i in 8:
		for who in crowd(r, maxi(4, int(G.customers_per_day() * DAYS))):
			var purse := int(who[2])
			for q in int(who[3]):
				if out.size() >= n or left.is_empty(): return out
				var at := _first(shown, purse, who[0], who[1])
				if at >= 0: purse -= int(shown[at].v); shown.remove_at(at); continue
				at = _first(left, purse, who[0], who[1])
				if at < 0: break
				purse -= int(left[at].v); out.append(left[at].c); left.remove_at(at)
	while out.size() < n and not left.is_empty(): out.append(left.pop_back().c)
	return out

# ------------------------------------------------------------------ what to print next
static func _mult() -> float: return G.shop_mult() * float(DB.PRICE_TIERS[G.price_tier()][1]) * G.rank_price()
static func plan(n: int, top := 5, spells := -1, enough := false) -> Array:
	## Up to n cards worth printing now, as market keys: what the next customers would take. A day and a half of them (DAYS) are thought up, tastes, budgets and all (the
	## same ones all day, so the answer holds still); each has first pick of what is made and not sold yet, and whoever finds nothing there wants the best card
	## they like and can pay for. Out of all that is wanted, n are drawn, the dearer the likelier. When more is asked for than they want, the next days' customers
	## are thought up too. top: the rarest it may choose (1 Common to 5 Mythic). spells: how many may be spells, a quarter of the run if not given. enough (the
	## staff): stop when the shop has what it can sell.
	if spells < 0: spells = int(floor(float(n) * G.ASSORTED_SPELLS))
	var left := G.unsold(); var m := _mult(); var cands := []; var stock := []; var want := []; var r := _crowd_rng()
	for k in left:
		var c0 := G.key_card(String(k)); var sw := G.sale_weight(c0); var d0 := {"worth": float(G.card_value(c0)) * m, "t": G.trend(String(k)), "s": G.glut_of(String(k))}
		for q in int(left[k]): stock.append({"v": _now(d0), "c": c0}); d0.s = float(d0.s) + sw      # each copy for a little less than the one before, as they will go
	for k in G.reprint_forms():
		var c := G.key_card(String(k))
		if int(c.v) + 1 > top or (c.has("spell") and spells <= 0) or (enough and G.staff_enough(String(k), int(left.get(String(k), 0)))): continue
		var d := {"k": String(k), "worth": float(G.card_value(c)) * m, "t": G.trend(String(k)), "s": G.glut_of(String(k)) + float(left.get(String(k), 0)) * G.sale_weight(c), "w": G.sale_weight(c), "sp": c.has("spell"), "c": c, "n": int(left.get(String(k), 0))}; d["v"] = _now(d); cands.append(d)
	if cands.is_empty() or n <= 0: return []
	stock.sort_custom(func(a, c): return a.v > c.v); cands.sort_custom(func(a, c): return a.v > c.v); var people := maxi(4, int(G.customers_per_day() * DAYS))
	for round_i in 1 if enough else 12:
		if round_i > 0 and want.size() >= n: break
		for who in crowd(r, people):
			var purse := int(who[2])
			for q in int(who[3]):
				var at := _first(stock, purse, who[0], who[1])
				if at >= 0: purse -= int(stock[at].v); stock.remove_at(at); continue
				var to := -1
				for y in cands.size(): if int(cands[y].v) <= purse and G.suits(cands[y].c, who[0], who[1]) and not (enough and int(cands[y].n) >= G.STAFF_KEEP): to = y; break
				if to < 0: break
				var d: Dictionary = cands[to]; want.append([String(d.k), int(d.v), bool(d.sp)]); purse -= int(d.v); d.n = int(d.n) + 1; d.s = float(d.s) + float(d.w); d.v = _now(d)
				while to + 1 < cands.size() and int(cands[to + 1].v) > int(d.v): cands[to] = cands[to + 1]; to += 1      # its price has come down a little: it moves back in the line
				cands[to] = d
	var out := []; r.seed = hash([int(G.state.day), int(G.state.stats.get("made", 0)), int(G.state.stats.pressed), "draw"])
	while out.size() < n and not want.is_empty():
		var total := 0.0
		for w in want: total += sqrt(float(w[1]))
		var at := want.size() - 1; var x := r.randf() * total
		for y in want.size():
			x -= sqrt(float(want[y][1]))
			if x <= 0.0: at = y; break
		var w: Array = want.pop_at(at)
		if w[2]:
			if spells <= 0: continue
			spells -= 1
		out.append(w[0])
	return out if enough or n < 3 else _varied(out, cands, ceili(n * 0.6), spells)
static func _varied(out: Array, cands: Array, most: int, spells: int) -> Array:
	## A mix is a mix: never more than three in five of the same card, while you know another one to print. (A new shop knows three cards, and its first five were all the dearest.)
	var has := {}; var keep := []
	for k in out: if int(has.get(k, 0)) < most: has[k] = int(has.get(k, 0)) + 1; keep.append(k)
	for i in out.size() - keep.size():
		var best := ""; var least := most
		for c in cands: if int(has.get(c.k, 0)) < least and (not c.sp or spells > 0): best = String(c.k); least = int(has.get(c.k, 0))
		if best == "": best = String(out[0])
		has[best] = int(has.get(best, 0)) + 1; keep.append(best)
	return keep
static func _now(d: Dictionary) -> int: return int(float(d.worth) * maxf(G.DEMAND_FLOOR, float(d.t) / (1.0 + float(d.s))))

# ------------------------------------------------------------------ while you are out
static var _t := 0.0
static func away(dt: float) -> void:
	## The clerk goes on selling while nobody else is in the shop, to the same customers with the same budgets: one every customer_gap, at a little less than you would get.
	if G.at_shop or not G.shop_hours() or not G.state.get("shop_open", false) or not G.clerk(): _t = 0.0; return
	_t += dt
	while _t >= G.customer_gap():
		_t -= G.customer_gap(); one()
static func one() -> int:
	## One customer served by the clerk alone. Returns the gold taken, in tenths.
	var who := G.roll_patron(); var kind := String(who.kind); var purse := roll(kind); var got := 0; var racks: bool = G.rack_level() > 0 and not G.goods_stock().is_empty()
	if racks and randf() < 0.25:
		if randf() < float(DB.BUY_GOODS): got = G.sell_goods(G.pick_goods(kind, true, -1, purse), false, AWAY_PAY * G.counter_gain())
		return got
	var pick := G.customer_pick("", kind, String(who.isle), purse)
	if pick.is_empty(): G.today()["lost"] = int(G.today().lost) + 1; return 0
	if randf() > G.buy_chance(kind, bool(pick.exact)): pick.card.erase("held"); return 0
	var also: Array = G.customer_also(pick.card, kind, String(who.isle), 1.0, purse - int(pick.price)); var n := G.basket_goods(kind, 1 + also.size())
	for q in [pick] + also + ([G.also_one(pick.card, kind, String(who.isle))] if Crew.one_more() else []):
		if q.is_empty(): continue
		var price := Coin.q(float(q.price) * AWAY_PAY * G.counter_gain(q.card)); G.ring_up(q.card, price, kind, bool(q.get("exact", false))); got += price
	if n > 0: got += G.sell_goods(G.pick_goods(kind, false, n, maxi(0, purse - got)), false, AWAY_PAY * G.counter_gain())
	G.case_refill(); return got
