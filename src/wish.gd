class_name Wish
## 2.3.0: what a customer would buy besides, if you show them the right card. About half of those who bring a card to the counter have something else on their mind: a bird for a
## daughter's birthday, a spell for a deck, a card for the 12 gold they have left. They say what it is when you ask (Show a card), you pick one of five cards from your stock, and if it
## suits them they buy it along with the rest and like the shop more. If it doesn't, they say why not, and nothing is lost.
## ("Remembering customer names isnt fun. Think of another system.")
## c.wish = {t: what it is ("plan:bird", "zone:forest", "el:fire", "rare", "epic", "cheap", "spell", "low", "high", "strong", "tough", "kw:guard", "holo"), most: what they have for it,
## say: how they put it, done: 1 they took it, -1 not this time, tries: cards shown}; {} for somebody who wants nothing more. c.tray: the five cards, settled with it.
const CHANCE := 0.5              # how many have a wish
const HAVE := 0.85               # how many of those wish for something you have in stock, if there is such a thing
const SHOWN := 5                 # cards to pick from
const KINDS := {"bird": "a bird card", "blob": "a slime card", "bug": "a bug card", "shroom": "a mushroom or plant card", "serpent": "a snake card", "golem": "a golem card", "seal": "a seal card", "frog": "a toad card", "crab": "a crab card"}
const BY := {"browser": ["plan", "plan", "plan", "zone", "cheap", "cheap", "rare"], "kid": ["plan", "plan", "cheap", "strong", "zone"], "player": ["spell", "low", "high", "strong", "tough", "kw", "kw", "el"], "collector": ["zone", "zone", "rare", "holo", "plan"], "tourist": ["zone", "zone", "plan", "cheap"], "patron": ["epic", "epic", "holo", "rare"]}
const WORDS := ["guard", "swift", "charge", "flying", "trample", "lifelink", "poison", "thorns", "sturdy", "chill", "regenerate"]

static func open(c: Dictionary) -> bool: return not (c.get("wish", {}) as Dictionary).is_empty() and int(c.wish.get("done", 0)) == 0
static func suits(w: Dictionary, card: Dictionary) -> bool:
	## Whether a card is what they have in mind, whatever it costs.
	var t := String(w.t); var k := t.get_slice(":", 0); var v := t.get_slice(":", 1) if ":" in t else ""; var spell: bool = card.has("spell")
	match k:
		"spell": return spell
		"cheap": return G.ticket(card) <= int(w.most)
		"rare": return int(card.v) >= 2
		"epic": return int(card.v) >= 3
		"holo": return String(card.get("finish", "")) == "holo"
	if spell: return false
	var s: Dictionary = DB.species[card.sp]; var st := Ring.stats(card)
	match k:
		"plan": return String(s.plan) == v
		"zone": return String(s.biome) == v
		"el": return String(s.element) == v
		"low": return int(st.cost) <= 2
		"high": return int(st.cost) >= 5
		"strong": return int(st.atk) >= 5
		"tough": return int(st.hp) >= 6
		"kw": return (st.kw as Array).has(v)
	return false
static func takes(w: Dictionary, card: Dictionary) -> bool: return suits(w, card) and G.ticket(card) <= int(w.most)
static func short(w: Dictionary) -> String:
	## What they are looking for, in a few words.
	var t := String(w.t); var v := t.get_slice(":", 1) if ":" in t else ""
	match t.get_slice(":", 0):
		"plan": return String(KINDS[v])
		"zone": return "a card from %s" % String(DB.BIOME[v].name)
		"el": return "%s %s card" % ["an" if String(DB.ELEMENT[v])[0] in "AEIOU" else "a", String(DB.ELEMENT[v])]
		"kw": return "a creature with %s" % String(Ring.KW[v][0])
		"cheap": return "a card for %s gold or less" % Coin.s(int(w.most))
	return {"spell": "a spell card", "rare": "a Rare card or better", "epic": "an Epic card or better", "holo": "a holo card", "low": "a creature that costs 2 or less", "high": "a creature that costs 5 or more", "strong": "a creature with 5 attack or more", "tough": "a creature with 6 health or more"}[t]

static func stock() -> Array:
	## One of each card you could sell them: out of a case, off the pile of finished cards, or a spare from storage. Never the last one of a kind you keep.
	var n := {}; var out := {}; var key := func(k: Dictionary) -> String: return "%s|%s|%d" % [G.mkey(k), String(k.get("finish", "")), int(k.get("slab", 0))]
	for k in G.state.cards: if G.card_free(k): var i: String = key.call(k); n[i] = int(n.get(i, 0)) + 1
	for k in G.state.cards:
		if k.get("held", false) or k.get("worn", false) or not (k.has("sp") or k.has("spell")): continue
		var i: String = key.call(k)
		if not out.has(i) and (k.get("stall", false) or k.get("fresh", false) or int(n.get(i, 0)) > 1): out[i] = k
	return out.values()
static func _list(c: Dictionary, have: Array, r: RandomNumberGenerator) -> Array:
	## Everything this customer might have in mind.
	var kind := String(c.get("kind", "browser")); var out := []; var who: Dictionary = c.get("who", {}); var zones: Array = G.isles_seen(); var plans := {}
	for b in zones: for sp in DB.by_biome.get(String(b), []): if KINDS.has(String(DB.species[sp].plan)): plans[String(DB.species[sp].plan)] = true
	for t in BY.get(kind, BY.browser):
		match String(t):
			"plan": for p in plans: out.append("plan:" + String(p))
			"zone": for z in zones: out.append("zone:" + String(z))
			"el": for k in have: if k.has("sp") and not k.has("spell"): out.append("el:" + String(DB.species[k.sp].element))
			"kw": for w in WORDS: out.append("kw:" + String(w))
			_: for i in 3: out.append(String(t))
	if int(who.get("talked", 0)) > 0 and who.has("taste") and not String(who.taste).begins_with("plan:quad") and r.randf() < 0.6: return [String(who.taste)]      # (you know what they like, and that is what they ask for)
	return out
static var sure := false          # tests: everybody wants something
static func give(c: Dictionary) -> void:
	## What this customer would take besides, settled once, as you start serving them.
	if c.has("wish"): return
	c["wish"] = {}; var who: Dictionary = c.get("who", {})
	if not c.has("card") or who.is_empty() or G.lot_cards(c).size() >= 4: return
	var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.seed), int(G.state.day), int(who.get("id", 0)), int(who.get("visits", 0)), "wish"])
	if r.randf() >= CHANCE and not sure: return
	var have := stock(); var kind := String(c.get("kind", "browser")); var list := _list(c, have, r)
	if list.is_empty(): return
	var most: int = maxi(Buyers.LEAST, Buyers.roll(kind, clampi(int(c.get("came", 0)), 0, 4))); var near := have.map(func(k): return G.ticket(k)); near.sort()
	var make := func(t: String) -> Dictionary:
		var w := {"t": t, "most": most}
		if t == "cheap": w["most"] = Coin.q(maxf(30.0, float(near[r.randi() % maxi(1, ceili(near.size() * 0.6))]) * r.randf_range(1.0, 1.25))) if not near.is_empty() else 100      # (round gold, and there is something for it)
		return w
	var can := []
	for t in list: var w: Dictionary = make.call(String(t)); var n := have.filter(func(k): return takes(w, k)).size(); if n >= 1 and have.size() - n >= 2: can.append(w)
	var w: Dictionary = can[r.randi() % can.size()] if not can.is_empty() and r.randf() < HAVE else make.call(String(list[r.randi() % list.size()]))
	w["say"] = People.wish(w, c); w["tries"] = 1 + int(G.perk("good_memory")); c["wish"] = w; c["tray"] = tray(w, have, r)
	if (c.tray as Array).is_empty(): note(w)
static func tray(w: Dictionary, have: Array, r: RandomNumberGenerator) -> Array:
	## Five cards from your stock to pick from, with one or two among them that suit. None if nothing does.
	var good := have.filter(func(k): return takes(w, k)); var bad := have.filter(func(k): return not suits(w, k)); var out := []
	if good.is_empty(): return []
	for i in mini(good.size(), 1 if r.randf() < 0.6 else 2): out.append(good.pop_at(r.randi() % good.size()))
	while out.size() < SHOWN and not bad.is_empty(): out.append(bad.pop_at(r.randi() % bad.size()))
	for i in range(out.size() - 1, 0, -1): var j := r.randi() % (i + 1); var x = out[i]; out[i] = out[j]; out[j] = x
	return out
static func show(c: Dictionary, uid: int) -> String:
	## You show them one of the five. Returns what they say.
	if not open(c): return ""
	var w: Dictionary = c.wish; var card: Dictionary = {}
	if (c.get("tray", []) as Array).any(func(k): return int(k.uid) == uid): for k in G.state.cards: if int(k.get("uid", -1)) == uid: card = k      # (by its number: playing together, the card itself may have been sent anew since)
	if card.is_empty() or card.get("held", false): return ""      # (sold, or taken, in the meantime)
	var who: Dictionary = c.get("who", {})
	if takes(w, card):
		w["done"] = 1; G.lot_more(c, card); G.loyal_add(who, "show"); G.prof_gain("charisma", 10); return People.say(who, "suits")
	w["tries"] = int(w.tries) - 1; c["tray"] = (c.tray as Array).filter(func(k): return int(k.uid) != uid)
	if int(w.tries) <= 0: w["done"] = -1
	return People.not_it(w, card, who, G.lot_cards(c).size() == 1)
static func note(w: Dictionary) -> void:
	## Something somebody wanted and you didn't have: the next morning's suggestions say what to print (Morning._wished).
	var t: Dictionary = G.today(); if not t.has("wished"): t["wished"] = {}
	t.wished[String(w.t)] = int(t.wished.get(String(w.t), 0)) + 1
