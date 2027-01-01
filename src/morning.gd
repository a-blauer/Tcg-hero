class_name Morning
## 1.26.0: what the window at the start of a day says (MorningWindow): what the shop is running low on (low), and what to do next (ideas). Both are worked out
## from how things stand at that moment. One idea can be pinned: it stays on the note at the left, with how far along it is (at), until it is done (step).
## The pin is each player's own (G.state.player.pin), so playing together everybody has theirs, and so has seen() whether they have had today's window.
## An idea: {id, icon, title, why, hint (where or how, on the note), want (how many; 0 for something that is done or not), from (where its count began), s (how pressing)}

static var in_test := false      # in the tests and the pictures the window comes up by itself only if this is set
const MOST := 5                  # ideas in the window
const LEAST := 6                 # even a new shop plans for this many sales a day
const PIG_AT := {"woad": "Blue flowers, in a garden below", "berries": "Berry bushes, in a garden below", "marigold": "Orange flowers, in a garden below", "soot": "Burnt stumps in the Rootwood", "azurite": "Blue-banded rocks in the Drowned Shore", "madder": "Shrubs with red roots, from the Amber Barrows down", "sulphur": "Yellow crust on rocks in the Drowned Shore",
	"coal": "Dig it up under the shop", "lapis": "Deep blue stone in the Broken Steppe", "carmine": "Shells on wet rocks in the Buried City", "saffron": "Purple flowers in the Broken Steppe", "jet": "Glossy black stone in the Bone Fields"}
const SAME := {"dig": ["ess"], "restore": ["old", "build:restoration_table"], "bed": ["garden", "item"], "tools": ["mytools", "build:smelter"], "king": ["boss:meadow_3"], "below": ["ess"], "print": ["print", "one"], "card": ["print", "one"], "store": ["case"], "case": ["case"], "foe": ["ess"], "learn": ["learn", "ess"], "sell": ["case"], "press": ["item:fiber", "paper", "build:paper_mill"], "blank": ["ink", "item", "build:ink_vat"], "five": ["print"], "worker": ["hire"], "deck": ["deck"], "tool": ["tool", "deck"], "down": ["layer"], "chief": ["boss:meadow_1"],
	"fourth": ["tool", "layer"], "eighth": ["tool", "layer"], "bottom": ["tool", "layer"], "machine": ["item"], "hall2": ["size"], "hall1": ["hall", "boss:meadow_3"], "grand": ["hall"], "study": ["build:library"], "cup": ["cup"]}      # what would only say the main goal over again
const FAMILY := {"lantern": "north", "old": "cards", "garden": "make", "mytools": "north", "paper": "make", "ink": "make", "item": "make", "hire": "staff", "promote": "staff", "job": "staff", "load": "staff", "meals": "staff", "wages": "staff", "build": "grow", "model": "grow", "size": "grow", "hall": "grow", "tool": "north", "zone": "north", "layer": "north", "boss": "north",
	"deck": "north", "learn": "learn", "ess": "learn", "print": "cards", "case": "cards", "cheap": "cards", "want": "cards", "wish": "cards", "one": "cards", "pack": "cards", "goods": "cards", "order": "order"}
const ROOM := {"make": 2, "staff": 2, "grow": 1, "north": 1, "learn": 1, "cards": 2, "order": 1}      # so that the five are not all of one kind

# ------------------------------------------------------------------ how the shop stands
static func sells() -> int:
	## About how many cards the shop sells in a day.
	var y: Dictionary = G.state.get("yesterday", {}); return clampi(maxi(int(y.get("sold", 0)), int(round(G.customers_per_day() * 0.5))), LEAST, 40)
static func on_show() -> Array: return G.state.cards.filter(func(c): return c.get("stall", false))
static func to_sell() -> int: return G.state.cards.filter(func(c): return c.get("stall", false) or G.card_free(c)).size()
static func _station(type: String) -> Variant:
	for b in G.state.buildings: if String(b.type) == type: return b
	return null
static func ink_use(n: int) -> Dictionary:
	## How much of each ink the next n cards worth printing would take.
	var press = _station("card_press"); var b: Dictionary = press if press != null else {"type": "card_press", "lvl": 1}; var keys := Buyers.plan(mini(n, 12)); var out := {}
	for k in keys:
		var c := G.ink_cost(G.key_card(String(k)), b)
		for i in c: out[i] = float(out.get(i, 0.0)) + float(c[i])
	for i in out: out[i] = float(out[i]) / keys.size() * n
	return out
static func ink_for(k: String, n: int, use: Dictionary) -> int:
	## About how many cards what there is of an ink would print.
	return int(floor(float(G.count(k)) / maxf(0.01, float(use.get(k, 0.0)) / n)))
static func _region() -> int:
	var far := 0
	for z in DB.ZONE_ORDER.size(): if bool(G.town(String(DB.ZONE_ORDER[z])).found): far = z
	return far / 3
static func pigment(k: String) -> String:
	## The plant or stone to look for to make an ink: the best the hero can reach.
	return "coal" if k == "ink_k" else String(DB.PIGMENT_TIER[0][DB.INKS.find(k)])      # (the dig: black ink comes from coal)
static func _s(n: int) -> String: return "" if n == 1 else "s"
static func _name(k: String) -> String: return String(DB.ITEMS[k][0])
static func _a(name: String) -> String:
	## "a Pack Sealer", "an Ink Mill", "Play Tables".
	return name if DB.many(name) else DB.an(name)

# ------------------------------------------------------------------ what is running low
static func low() -> Array:
	## The worst first: [{icon, name, n (how much there is, in words), says, bad (there is none left, or somebody is waiting for it)}].
	var out := []; var n := sells(); var cards := to_sell(); var paper := G.count("paper"); var use := ink_use(n)
	if not Crew.unpaid().is_empty(): _low(out, "gold", "Gold for wages", Coin.s(G.funds()), "%s gold short of today's wages." % Coin.s(maxi(0, Crew.owed() - G.funds())), true, 0.0)
	elif Crew.bill() > 0 and G.funds() < Crew.bill(): _low(out, "gold", "Gold", Coin.s(G.funds()), "Tomorrow's wages are %s." % Coin.s(Crew.bill()), false, 0.4)
	if cards < n: _low(out, "deck", "Cards to sell", str(cards), "You sell about %d a day." % n, cards == 0, float(cards) / n)
	if paper < n: _low(out, "paper", "Paper", str(paper), "Enough for %d card%s." % [paper, _s(paper)] if paper > 0 else "You can't print without it.", paper == 0, float(paper) / n)
	for k in DB.INKS:
		if float(use.get(k, 0.0)) <= 0.0: continue
		var m := ink_for(k, n, use)
		if m < n: _low(out, k, _name(k), str(G.count(k)), "Enough for about %d card%s." % [m, _s(m)] if m > 0 else "Too little to print most cards.", m == 0, float(m) / n)
	if paper < n:
		var need := (n - paper) * _fiber(); var f := G.have("fiber")
		if f < need: _low(out, "fiber", "Fiber", str(f), "Paper is made from it.", f == 0, 0.1 + float(f) / need)
	for b in G.state.buildings:
		if Loads.loads(b) and Loads.manned(b) and Loads.empty(b): _low(out, "hammer", String(DB.BUILDINGS[b.type].name), "Empty", "Load %s so your staff can work." % Loads.what(b), true, 0.05)
	var eat := G.eaters().size(); var meals := G.meals_in_stock()
	if eat > 0 and meals < eat * 2: _low(out, "food", "Meals", str(meals), "Your staff eat %d a day." % eat, meals == 0, float(meals) / (eat * 2.0))
	if G.rack_level() > 0 and _goods() < 3: _low(out, "sleeves", "Goods to sell", str(_goods()), "Sleeves, binders, playmats and packs.", _goods() == 0, 0.3 + _goods() * 0.1)
	var p := G.have("potion")
	if p < 2: _low(out, "potion", "Potions", str(p), "Each one restores 45% of your health.", false, 0.35 + p * 0.2)
	out.sort_custom(func(a, b): return float(a.k) - (1.0 if a.bad else 0.0) < float(b.k) - (1.0 if b.bad else 0.0)); return out
static func _low(out: Array, icon: String, name: String, n: String, says: String, bad: bool, k: float) -> void: out.append({"icon": icon, "name": name, "n": n, "says": says, "bad": bad, "k": k})
static func _fiber() -> int: var v = _station("paper_mill"); return int(G.paper_use(v if v != null else {"type": "paper_mill", "lvl": 1}).fiber)
static func _goods() -> int:
	var n := 0; var g := G.goods_stock()
	for k in g: n += int(g[k])
	return n

# ------------------------------------------------------------------ what to do next
static func ideas(most := MOST) -> Array:
	## The best few, most pressing first, and never what the main goal already says.
	var all := _all(); all.sort_custom(func(a, b): return float(a.s) > float(b.s)); var out := []; var fam := {}; var j := int(G.state.journal); var same: Array = SAME.get(String(DB.JOURNAL[j][0]), []) if j < DB.JOURNAL.size() else []; var mine := pin()
	for d in all:
		var id := String(d.id); var f := String(FAMILY.get(id.get_slice(":", 0), id))
		if same.has(id) or same.has(id.get_slice(":", 0)) or id == String(mine.get("id", "")) or int(fam.get(f, 0)) >= int(ROOM.get(f, 1)): continue
		fam[f] = int(fam.get(f, 0)) + 1; out.append(d)
		if out.size() >= most: break
	return out
static func _add(out: Array, id: String, icon: String, title: String, why: String, hint: String, want: int, s: float) -> void:
	out.append({"id": id, "icon": icon, "title": title, "why": why, "hint": hint, "want": want, "from": _count(id), "s": s})
static func _all() -> Array:
	var out := []; _make(out); _sell(out); _learn(out); _staff(out); _grow(out); _north(out); return out

static func _make(out: Array) -> void:
	## Paper, the inks, and what they are made of.
	var n := sells(); var paper := G.count("paper"); var use := ink_use(n)
	if paper < n:
		var each := _fiber(); var k := mini(n - paper, G.have("fiber") / each); var s := 80.0 if paper == 0 else 62.0
		if _station("paper_mill") != null and k > 0: _add(out, "paper", "paper", "Make %d sheet%s of paper" % [k, _s(k)], "You have %d left, and each card takes one." % paper, "At the Paper Vat", paper + k, s)
		if G.have("fiber") < (n - paper) * each and k < n - paper: _add(out, "item:fiber", "fiber", "Gather fiber", "Paper is made from it. You have %d sheet%s of paper left." % [paper, _s(paper)], "Grass, in a garden below", (n - paper) * each, s - (0.0 if k <= 0 else 9.0))
	var worst := DB.INKS.filter(func(k): return float(use.get(k, 0.0)) > 0.0 and ink_for(k, n, use) < n); worst.sort_custom(func(a, b): return ink_for(a, n, use) < ink_for(b, n, use))
	for k in worst.slice(0, 2):
		var m := ink_for(k, n, use); var aim := int(ceil(float(use[k]))); var s := 76.0 if m == 0 else 58.0 - m; var left := "You have enough left for about %d card%s." % [m, _s(m)] if m > 0 else "You are nearly out."
		if _station("ink_vat") != null and G.pigments_for(k).any(func(p): return G.have(String(p)) > 0): _add(out, "ink:" + k, k, "Grind some %s" % _name(k).to_lower(), left, "At the Ink Mill", maxi(aim, G.count(k) + 3), s)
		else: var p := pigment(k); _add(out, "item:" + p, p, "Gather %s" % _name(p).to_lower(), "%s is made from it. %s" % [_name(k), left], String(PIG_AT[p]), maxi(3, int(ceil(float(aim - G.count(k)) / float(DB.PIGMENT[p][1])))), s)

static func _sell(out: Array) -> void:
	var n := sells(); var cards := to_sell(); var shown := on_show(); var room := 0; var cap := 0; var free := G.binder().filter(func(c): return not c.get("worn", false)).size()
	for b in G.cases(): room += G.case_room(b); cap += G.case_cap(b)
	var known := G.reprint_forms(); var queue := G.line().size()
	if cards < n and not known.is_empty() and (G.count("paper") > 0 or queue > 0):
		var k := clampi(n - cards + 2, 3, 12); _add(out, "print", "deck", "Print %d cards" % k, "You have %s to sell, and you sell about %d a day." % ["%d card%s" % [cards, _s(cards)] if cards > 0 else "nothing", n], "Card Press, then Cutter", k, 88.0 if cards == 0 else 66.0)
	if room > 0 and free > 0 and (shown.size() < n or room * 2 >= cap):
		var k := mini(room, free); _add(out, "case", "deck", "Fill your display case%s" % ("" if G.cases().size() == 1 else "s"), "There is room for %d more card%s, and you have some to put in." % [k, _s(k)], "At a Display Case", shown.size() + k, 84.0 if shown.is_empty() else 56.0)
	var missed := _missed(known)
	if missed[0] >= 0: _add(out, "want:%d" % missed[0], "deck", "Put out more %s cards" % String(DB.RARITY[missed[0]]), "%d people came in for one %s and didn't find any." % [missed[1], missed[2]], "At a Display Case", _shown_of(missed[0]) + 3, 58.0 + minf(9.0, missed[1]))
	var asked := _wished(known)
	if not asked.is_empty(): _add(out, "wish:" + String(asked[0]), "deck", "Print %s" % Wish.short({"t": asked[0], "most": 0}), "%d customers asked you for one %s, and you had none to show them." % [asked[1], asked[2]], "Card Press, then Cutter", _suiting(String(asked[0])) + 2, 56.0 + minf(10.0, 2.0 * asked[1]))
	var cheap := shown.filter(func(c): return Buyers.share("browser", float(G.ticket(c))) >= 0.5)
	if shown.size() >= 4 and cheap.size() < 3: _add(out, "cheap", "deck", "Put out some cheaper cards", "Most customers can't afford the cards you have on show.", "Commons and Uncommons", 3, 64.0)
	elif not shown.is_empty():
		var best: int = shown.map(func(c): return G.ticket(c)).max(); var pick := ""; var pays := 0.0
		for k in known:
			var c := G.key_card(String(k)); var t := float(G.ticket(c)); var r := Buyers.per_day(c, t)
			if t > best * 1.6 and r >= 0.4 and t * minf(1.0, r) > pays: pays = t * minf(1.0, r); pick = String(k)
		if pick != "": var pc := G.key_card(pick); _add(out, "one:" + pick, "star", "Print a better card", "%s sells for %s gold. Some customers have that much to spend." % [_card_name(pc), Coin.s(G.ticket(pc))], _card_name(pc), 1, 45.0)
	for o in G.orders():
		if o.done: continue
		var c = G.order_card(o); var pay_o := G.order_pay(o, c); var gold := Coin.s(int(pay_o[0]) + int(pay_o[1])); var what := "%s %s" % [String(DB.RARITY[int(o.v)]), String(DB.species[o.sp].name)]
		if c != null: _add(out, "order:%d" % int(o.uid), "deck", "Fill %s's order" % String(o.who), "You have the %s they asked for. It pays %s gold." % [what, gold], "At the Letter Box", 0, 69.0)
		elif G.printed(String(o.sp), int(o.v)): _add(out, "order:%d" % int(o.uid), "deck", "Fill %s's order" % String(o.who), "Print a %s for them. It pays %s gold." % [what, gold], "Print it, then Letter Box", 0, 57.0)
	var bad: Array = G.repairs().filter(func(o): return String(o.stage) == "in")
	if not bad.is_empty(): _add(out, "repair", "paper", "Restore %d worn card%s" % [bad.size(), _s(bad.size())], "Your customers are waiting to get %s back." % ("it" if bad.size() == 1 else "them"), "At the Restoration Table", 0, 71.0 if bad.any(func(o): return int(o.due) <= int(G.state.day)) else 55.0)
	if _station("pack_sealer") != null and G.rack_level() > 0 and G.boosters().size() < 4:
		var k := mini(3, Packs.possible())
		if k > 0: _add(out, "pack", "booster", "Seal %d booster pack%s" % [k, _s(k)], "You have the cards for %s, and %s on the Goods Rack." % ["one" if k == 1 else "them", "it sells" if k == 1 else "they sell"], "At the Pack Sealer", k, 47.0)
	if G.rack_level() > 0 and _goods() < 3: _add(out, "goods", "sleeves", "Stock the Goods Rack", "It is almost empty. Make sleeves, binders, playmats or packs for it.", "Sleeves, packs and more", 5, 40.0)
static func _missed(known: Array) -> Array:
	## 2.1.0: the rarity most people came in for last time and did not find, of those you can print: [rarity or -1, how many people, when].
	var y: Dictionary = G.state.get("yesterday", {}); var out := [-1, 0, ""]; var ago := int(G.state.day) - int(y.get("day", 0))
	if not y.has("asked") or ago > 3: return out
	for v in 5:
		var n := int(y.asked[v]) - int(y.found[v])
		if n >= (4 if v < 2 else 3) and n > int(out[1]) and known.any(func(k): return Buyers.rarity(G.key_card(String(k))) == v): out = [v, n, "yesterday" if ago == 1 else "on %s" % G.day_name(int(y.day))]
	return out
static func _wished(known: Array) -> Array:
	## 2.3.0: what most customers asked for at the counter last time while you had nothing like it (Wish.note), of what you can print: [what, how many, when], or nothing.
	var y: Dictionary = G.state.get("yesterday", {}); var l: Dictionary = y.get("wished", {}); var ago := int(G.state.day) - int(y.get("day", 0)); var best := ""; var n := 1
	if l.is_empty() or ago > 3: return []
	for t in l:
		if int(l[t]) <= n or String(t) in ["cheap", "holo", "rare", "epic"] or not known.any(func(k): return Wish.suits({"t": t, "most": 0}, G.key_card(String(k)))): continue
		best = String(t); n = int(l[t])
	return [] if best == "" else [best, n, "yesterday" if ago == 1 else "on %s" % G.day_name(int(y.day))]
static func _suiting(t: String) -> int: return G.state.cards.filter(func(c): return (c.has("sp") or c.has("spell")) and Wish.suits({"t": t, "most": 0}, c)).size()
static func _shown_of(v: int) -> int: return on_show().filter(func(c): return Buyers.rarity(c) == v).size()
static func _card_name(c: Dictionary) -> String: return G.inst_name(c) if c.has("spell") else "%s %s" % [String(DB.RARITY[int(c.v)]), String(DB.species[c.sp].name)]

static func _learn(out: Array) -> void:
	var held := func(v: int) -> int: return Learn.have(v) + (G.bag().packs as Array).filter(func(p): return int(p.g) == v + 1).size()
	var known := Packs.known(); var pick := -1; var top := -1.0; var ready := -1
	for v in 5:
		if Learn.left(v) == 0: continue
		var h: int = held.call(v); var need := Learn.need(v)
		if h >= need: ready = v; continue
		var s: float = [46.0, 42.0, 40.0, 30.0, 20.0][v] + 8.0 * h / need + (14.0 if v == 0 and int(known[0]) < Packs.KNOW_C else 0.0) + (10.0 if v == 2 and int(known[1]) < Packs.KNOW_R and int(known[0]) >= Packs.KNOW_C else 0.0)
		if s > top: top = s; pick = v
	if ready >= 0:
		var w := String(DB.RARITY[ready]); _add(out, "learn:%d" % ready, "essence", "Learn a new %s card" % w, "You have the essence for it." if Learn.can(ready) > 0 else "You are carrying the essence for it. Store it first.", "At the Essence Altar", 1, 74.0)
	if pick >= 0:
		var need := Learn.need(pick); var h: int = held.call(pick); var w := String(DB.RARITY[pick]); var says := "%d %s essence teach%s you a new %s card." % [need, w, "es" if need == 1 else "", w]
		if pick == 2 and int(known[1]) < Packs.KNOW_R and _station("pack_sealer") != null: says += " Packs need %d Rares." % Packs.KNOW_R
		elif h > 0: says += " You have %d." % h
		_add(out, "ess:%d" % pick, "essence", "Get %d more %s essence" % [need - h, w], says, "Dig for it under the shop" if pick < 2 else "Dig far out, or beat leaders", need, top)

static func _staff(out: Array) -> void:
	var out_n := Crew.unpaid().size(); var hired := G.hands(); var wage := int(Crew.WAGES[0])
	if out_n > 0: _add(out, "wages", "wages", "Pay your staff", "%s not paid this morning and stayed home." % ("%s was" % String(Crew.unpaid()[0].name) if out_n == 1 else "%d of your staff were" % out_n), "Shop menu (%s), Staff" % G.key_name("shop"), 0, 92.0)
	if hired == 0 and int(G.state.stats.sold) >= 8 and G.funds() >= wage * 4: _add(out, "hire", "wages", "Hire a clerk", "They serve customers while you are out. %s gold a day." % Coin.s(wage), "Shop menu (%s), Staff" % G.key_name("shop"), 1, 50.0)
	elif hired > 0 and hired < G.pop_cap() and G.bare_stations() > 0 and G.funds() >= (Crew.bill() + wage) * 6: _add(out, "hire", "wages", "Hire someone else", "A station has nobody to work it. The wage is %s gold a day." % Coin.s(wage), "Shop menu (%s), Staff" % G.key_name("shop"), hired + 1, 32.0)
	for h in G.state.crew:
		if Crew.fresh(h): _add(out, "promote:%d" % int(h.uid), "promote", "Promote %s" % String(h.name), "You choose an upgrade for them. Their wage goes up to %s gold a day." % Coin.s(int(Crew.WAGES[Crew.rank(h)])), "Shop menu (%s), Staff" % G.key_name("shop"), 0, 60.0); break
	var idle: Array = G.state.crew.filter(func(h): return String(h.get("post", "")) == "")
	if not idle.is_empty(): _add(out, "job", "hammer", "Give %s a job" % String(idle[0].name), "%s nothing to do, but you still pay them." % ("They have" if idle.size() == 1 else "%d of your staff have" % idle.size()), "Shop menu (%s), Staff" % G.key_name("shop"), 0, 73.0)
	for b in Loads.waiting(): _add(out, "load:%d" % int(b.uid), "hammer", "Load the %s" % String(DB.BUILDINGS[b.type].name), "It is empty, so your staff can't work there.", "At the %s" % String(DB.BUILDINGS[b.type].name), 0, 75.0); break
	var eat := G.eaters().size(); var meals := G.meals_in_stock()
	if eat > 0 and meals < eat: _add(out, "meals", "food", "%s some meals" % ("Cook" if _station("kitchen") != null else "Buy"), "Staff who have not eaten work at half speed. You have %d meal%s." % [meals, _s(meals)], "At the Staff Kitchen" if _station("kitchen") != null else "At %s" % String(DB.SHOPS.bakery.name), eat * 2, 59.0)
	if not G.crates().is_empty(): _add(out, "crates", "booster", "Unload %d crate%s" % [G.crates().size(), _s(G.crates().size())], "Your deliveries are outside your shop door.", "Outside your shop door", 0, 53.0)

static func _grow(out: Array) -> void:
	for id in StationGuide.good_next(6):
		if StationGuide.short_of(String(id)).is_empty(): _add(out, "build:" + String(id), "hammer", "Build %s" % _a(String(DB.BUILDINGS[id].name)), "%s You have everything it takes." % String(StationGuide.INFO[id].why), "Press %s in your shop" % G.key_name("build"), 1, 82.0 if String(id) in ["paper_mill", "ink_vat", "card_press", "card_cutter"] else 44.0); break
	for q in Plans.upgrades():
		if Plans.why(String(q[0]), int(q[1])) == "": _add(out, "model:%s:%d" % [q[0], int(q[1])], "hammer", "Upgrade the %s" % String(DB.BUILDINGS[q[0]].name), "You can afford the next model: %s." % Plans.title(String(q[0]), int(q[1])), "Press %s in your shop" % G.key_name("build"), 0, 39.0); break
	var lv := int(G.state.hall_level)
	if lv + 1 < DB.HALL_UPGRADES.size() and G.can_pay(DB.HALL_UPGRADES[lv + 1].cost): _add(out, "size:%d" % (lv + 1), "house", "Expand your shop", "You have everything it takes. A bigger shop has room for more stations.", "Shop menu (%s), Grow" % G.key_name("shop"), 0, 48.0)
	if not GrandHall.finished() and (GrandHall.stage() > 0 or Trophy.mine("meadow")):
		var st := GrandHall.next(); var nm := String(st.name).trim_prefix("The ")
		if GrandHall.all_in(): _add(out, "hall:%d" % GrandHall.stage(), "star", "Build the %s" % nm, "Everything is paid for. The builders are waiting for you.", "Grand Card Hall, in town", 0, 61.0)
		else:
			var give: Array = (st.cost as Dictionary).keys().filter(func(id): return GrandHall.can_give(String(id)) > 0)
			if not give.is_empty(): _add(out, "hall:%d" % GrandHall.stage(), "star", "Work on the Grand Card Hall", "You have some of what the %s still needs." % nm, "Grand Card Hall, in town", 0, 31.0)
	var ready: int = G.milestones().filter(func(m): return m.ready).size()
	if ready > 0: _add(out, "claim", "star", "Claim your milestones", "You have reached %d. Each one gives gold and reputation." % ready, "Goals page (%s)" % G.key_name("journal"), 0, 41.0)
	if G.stat_points() > 0: _add(out, "stats", "star", "Spend %d stat point%s" % [G.stat_points(), _s(G.stat_points())], "Stats make you stronger, and better gear needs them.", "Hero page (%s)" % G.key_name("skills"), 0, 43.5)
	if G.skill_points() > 0 and DB.PASSIVES.any(func(id): return G.can_learn(String(id)) == ""): _add(out, "skills", "star", "Pick %d passive%s" % [G.skill_points(), _s(G.skill_points())], "They are always on and make your hero stronger.", "Hero page (%s)" % G.key_name("skills"), 0, 43.0)

static func _north(out: Array) -> void:
	## The dig: what there is to do under the shop.
	var n_old := G.count("old_card"); var g := G.tool_grade(); var ripe: int = (G.state.get("dig", {}).get("beds", {}) as Dictionary).values().filter(func(b): return DigBuild.grown(b) >= 1.0).size()
	if n_old > 0 and _station("restoration_table") != null: _add(out, "old", "old_card", "Restore %d damaged card%s" % [n_old, _s(n_old)], "Any of them could be worth a lot. You won't know until they are clean.", "At the Restoration Table", 0, 57.0)
	if ripe > 0: _add(out, "garden", "seed_fiber", "Pick your garden", "%d garden bed%s ready. A bed grows nothing new until it is picked." % [ripe, " is" if ripe == 1 else "s are"], "In the basement", 0, 63.0)
	var ln := G.lantern()
	if ln < DB.LANTERNS.size() - 1 and G.can_pay(DB.LANTERNS[ln + 1].cost, true): _add(out, "lantern:%d" % (ln + 1), "lantern_%d" % (ln + 1), "Make a %s" % String(DB.LANTERNS[ln + 1].name).to_lower(), "You have everything it takes. You will see farther in the dark.", "At a Crafting Table, under Tools", 0, 58.0)
	if g < DB.TOOLS.size() - 1 and G.can_pay(DB.tool_craft(g + 1), true): _add(out, "mytools:%d" % (g + 1), "hammer", "Make %s" % String(DB.TOOLS[g + 1].name).to_lower(), "You have everything it takes. You will dig much faster, and through harder rock.", "At a Crafting Table", 0, 65.0)
	var deep := DigLift.deepest(); var z := Travel.next()
	if deep > 0 and not DigLift.been(deep): _add(out, "layer:%d" % deep, "map", "Go down to %s" % DigThemes.in_text(deep), "The lift goes there now. It has new creatures, so there are new cards to learn.", "Take the lift in the basement", 0, 54.0)
	if z != "" and Plans.beaten(DigLift.lord_of(DB.ZONE_ORDER.find(z) - 1)):      # the shaft is open as far as somebody's tool
		var own := ToolDuel.own_cards(); var nm := Travel.name_of(z); var who := ToolDuel.who(z)
		if own < Ring.DECK: _add(out, "deck", "deck", "Build your own deck", "You need %d cards of your own in it to play for the %s." % [Ring.DECK, nm], "Cards page (%s)" % G.key_name("cards"), Ring.DECK, 46.0)
		elif ToolDuel.left(z) > 0 or G.funds() >= Travel.price(z): _add(out, "tool:" + z, "deck", "Play %s for the %s" % [who, nm], "The lift can't go to %s without %s. You have %s." % [String(DB.BIOME[z].name), "them" if Travel.plural(z) else "it", ToolDuel.tries(ToolDuel.left(z)) if ToolDuel.left(z) > 0 else "the %s gold for the buy-in" % Coin.s(Travel.price(z))], "At %s" % ToolDuel.place(), 0, 51.0)
		else: _add(out, "tool:" + z, "gold", "Save up for the %s" % nm, "%s plays for %s at %s. The buy-in is %s gold." % [who, "them" if Travel.plural(z) else "it", ToolDuel.place(), Coin.s(Travel.price(z))], "%s gold" % Coin.s(Travel.price(z)), 0, 38.0)
	var lv := int(G.state.player.level)
	for l in deep + 1:
		if not DigLift.been(l): continue
		for id in BossBook.of_zone(DigThemes.zone(l)):
			if Plans.beaten(String(id)) or BossBook.level(String(id)) > lv + 1 or (l == 0 and String(id) == "meadow_3" and not G.state.poi.has("kgate")): continue
			var gv := (BossBook.ALL[id].gives as Array).map(func(p): return Plans.name_of(String(p))); _add(out, "boss:" + String(id), "sword", "Beat %s" % String(BossBook.ALL[id].name), "You are strong enough for this one now, and it gives: %s." % ", ".join(gv), "In %s" % DigThemes.in_text(l), 0, 36.0 + l * 0.2); break
	if G.tour_day() and ToolDuel.own_cards() >= Ring.DECK: _add(out, "cup:%d" % int(G.state.day), "star", "Play in the Championship", "It is tonight at the Champions' Hall. The best three win gold and a card.", "Doors open at 5 pm", 0, 52.0)
	var po := G.have("potion")
	if po < 2: _add(out, "potion", "potion", "Get some potions", "You have %d. Each one restores 45%% of your health." % po, "At %s" % String(DB.SHOPS.apoth.name), 3, 49.0 if po == 0 else 34.0)
# ------------------------------------------------------------------ the pin
static func pin() -> Dictionary: return G.state.get("player", {}).get("pin", {})
static func pin_up(d: Dictionary) -> void:
	var p := d.duplicate(); p.erase("s"); p["from"] = _count(String(d.id)); p["day"] = int(G.state.day); G.state.player["pin"] = p; G.changed.emit()
static func take_down() -> void: G.state.player.erase("pin"); G.changed.emit()
static func _count(id: String) -> int:
	## Where a count begins that goes on from what has been done before.
	var s: Dictionary = G.state.stats
	match id.get_slice(":", 0):
		"print": return int(s.get("made", 0))
		"learn": return int(s.get("opened", 0))
		"pack": return int(s.get("packs", 0))
		"order": return int(s.get("orders", 0))
		"cup": return int(s.get("cups", 0))
		"one": return _copies(id.substr(4))
	return 0
static func _copies(key: String) -> int: return G.state.cards.filter(func(c): return G.mkey(c) == key).size()
static func at(p: Dictionary) -> Array:
	## How far along a pinned idea is: [so far, of how many]. [1, 1] is done, [-1, 1] can't be done any more.
	var id := String(p.id); var a := id.get_slice(":", 0); var b := id.substr(a.length() + 1); var want := int(p.get("want", 0)); var from := int(p.get("from", 0)); var done := func(ok: bool) -> Array: return [1, 1] if ok else [0, 1]
	match a:
		"paper": return [G.count("paper"), want]
		"ink": return [G.count(b), want]
		"item": return [G.have(b), want]
		"potion": return [G.have("potion"), want]
		"meals": return [G.meals_in_stock(), want]
		"goods": return [_goods(), want]
		"case": return [on_show().size(), want]
		"want": return [_shown_of(int(b)), want]
		"wish": return [_suiting(b), want]
		"cheap": return [on_show().filter(func(c): return Buyers.share("browser", float(G.ticket(c))) >= 0.5).size(), want]
		"print", "learn", "pack", "one": return [_count(id) - from, want]
		"ess": return [Learn.have(int(b)) + (G.bag().packs as Array).filter(func(q): return int(q.g) == int(b) + 1).size(), want]
		"deck": return [ToolDuel.own_cards(), want]
		"hire": return [G.hands(), want]
		"build": return [G.count_of(b), want]
		"old": return done.call(G.count("old_card") == 0)
		"garden": return done.call(not (G.state.get("dig", {}).get("beds", {}) as Dictionary).values().any(func(q): return DigBuild.grown(q) >= 1.0))
		"mytools": return done.call(G.tool_grade() >= int(b))
		"lantern": return done.call(G.lantern() >= int(b))
		"wages": return done.call(Crew.unpaid().is_empty())
		"job": return done.call(not G.state.crew.any(func(h): return String(h.get("post", "")) == ""))
		"crates": return done.call(G.crates().is_empty())
		"repair": return done.call(not G.repairs().any(func(o): return String(o.stage) == "in"))
		"claim": return done.call(not G.milestones().any(func(m): return m.ready))
		"skills": return done.call(G.skill_points() == 0)
		"stats": return done.call(G.stat_points() == 0)
		"size": return done.call(int(G.state.hall_level) >= int(b))
		"zone": return done.call(bool(G.town(b).found))
		"layer": return done.call(DigLift.been(int(b)))
		"boss": return done.call(Plans.beaten(b))
		"tool": return done.call(Travel.mine(b))
		"hall": return done.call(GrandHall.stage() > int(b))
		"model": return done.call(Plans.places(b.get_slice(":", 0), int(b.get_slice(":", 1))).is_empty())
		"cup": return [1, 1] if _count(id) > from else ([0, 1] if int(G.state.day) <= int(b) else [-1, 1])
		"order":
			if _count(id) > from and not G.orders().any(func(o): return int(o.uid) == int(b)): return [1, 1]
			return [0, 1] if G.orders().any(func(o): return int(o.uid) == int(b)) else [-1, 1]
		"promote":
			var h: Array = Crew.everyone().filter(func(q): return int(q.uid) == int(b)); return [-1, 1] if h.is_empty() else done.call(not Crew.ready(h[0]))
		"load":
			var s: Array = G.state.buildings.filter(func(q): return int(q.uid) == int(b)); return [-1, 1] if s.is_empty() else done.call(not Loads.empty(s[0]))
	return [-1, 1]
static func share(p: Dictionary) -> float: var a := at(p); return clampf(float(a[0]) / maxf(1.0, float(a[1])), 0.0, 1.0)
static func words(p: Dictionary) -> String:
	## "3 / 8", or nothing for something that is done or not.
	if int(p.get("want", 0)) <= 1: return ""
	var a := at(p); return "%d / %d" % [clampi(int(a[0]), 0, int(a[1])), int(a[1])]
static func step() -> bool:
	## Looked at twice a second (Aims): a pin that is done comes down, and says so. Returns true if it came down.
	var p := pin()
	if p.is_empty(): return false
	var a := at(p)
	if int(a[0]) < 0: take_down(); G.toast.emit("Your pinned task is over: %s." % String(p.title), "clock"); return true
	if int(a[0]) < int(a[1]): return false
	take_down(); G.toast.emit("Done: %s" % String(p.title), "check"); Sfx.play("confirm", 0.8); return true

# ------------------------------------------------------------------ whether today's window has been up
static func seen() -> bool: return int(G.state.player.get("morning", -1)) == int(G.state.day)
static func mark_seen() -> void: G.state.player["morning"] = int(G.state.day)
