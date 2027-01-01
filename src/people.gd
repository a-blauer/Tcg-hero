class_name People
## 2.1.0: who the customers are, and what they say. 2.3.0: all of it written new ("NPC dialogue is weird and doesnt seem natural. It seems random and inhuman, frequently not making sense"):
## everyday speech, and every line is an answer to what is going on. Everybody has a way of talking (data/talk/voices.json), which holds their words for each occasion, and something they like.
## When they chat they tell you about themselves, a piece at a time (data/talk/lives.json; no two people have the same life), or say something about what is going on just now
## (data/talk/when.json). What they would buy besides, and why a card you show them isn't it, is in data/talk/wishes.json (see Wish).
## Rules for a line: a normal person would say it at a shop counter; it makes sense by itself; no jokes out of nowhere, no stories nobody asked for.
## Somebody (G.regulars()): {id, name, kind, look, hue, visits, loyal, known, talked, day, ...}, v (their voice), life, beat (how much of it they have told), taste, got (the last card
## they bought), got_day, sad (they found nothing last time), mended (you restored a card for them), gave (they gave you something). known: you know their name, which they
## tell you by themselves the second time you serve them.
## In a line, {name} is their own name, {card} the card in their hand, {last} the one they bought last, {want} what they came in for, {taste} what they like, {price} a price.

const AGES := {"collector": "yyomyymy", "patron": "oooymyom",      # how old each picture is: young, middle-aged, old. In the order of DB.COLLECTORS and DB.FINE_FOLK
	"town": "yyooyyyoyymy" + "mommyoymymyy" + "myymmoyymmom" + "ymyyoyoyoyyo" + "ymymymymymoy"}      # and of DB.TOWNSFOLK
const OCCASIONS := ["hi", "hi2", "browse", "look", "dear", "none", "wait", "bye", "take_hi", "take_mid", "take_lo", "many_hi", "many_mid", "many_lo", "goods", "exact", "name", "like", "chat", "deal", "close", "mid", "final", "nosale", "drop", "fixed", "late", "suits"]      # what every voice has words for (_hi, _mid, _lo: keen on it, interested, lukewarm)
const RARE := ["Common cards", "Uncommon cards", "Rare cards", "Epic cards", "Mythic cards"]
const PLANS := {"quad": "animal cards", "bird": "bird cards", "blob": "slime cards", "bug": "bug cards", "shroom": "mushroom and plant cards", "serpent": "snake cards", "golem": "golem cards", "seal": "seal cards", "frog": "toad cards", "crab": "crab cards"}      # the kinds of creature somebody can be fond of (Species.plan)
const HEARTS := [0, 0, 1, 2, 3]         # how many hearts before they tell you each piece of their story
const GIFT_AT := 4                       # hearts before they bring you something

static var _voices := {}; static var _lives := {}; static var _order := []; static var _when := {}; static var _wishes := {}
static var _recent := []                 # the last lines said, so that nobody says what somebody has just said
static func _read(f: String) -> Variant: return JSON.parse_string(FileAccess.get_file_as_string("res://data/talk/%s.json" % f))
static func _load() -> void:
	if not _voices.is_empty(): return
	_voices = _read("voices"); _wishes = _read("wishes")
	for l in _read("lives"): _lives[String(l.id)] = l; _order.append(String(l.id))
	_when = _read("when")
static func voices() -> Dictionary: _load(); return _voices
static func lives() -> Dictionary: _load(); return _lives
static func moments() -> Dictionary: _load(); return _when

# ------------------------------------------------------------------ who somebody is
static func age(kind: String, look: int) -> String:
	if kind == "kid": return "k"
	var s := String(AGES.get(kind, AGES.town)); return s[posmod(look, s.length())]
static func fem(who: Dictionary) -> bool: return Looks.fem(Looks.visitor(String(who.get("kind", "browser")), int(who.get("look", 0))))
static func _voice_fits(id: String, kind: String, how_old: String) -> bool:
	var v: Dictionary = voices()[id]; var k := String(v.get("kind", "")); return k == kind if (k != "" or kind in ["kid", "patron"]) else String(v.get("ages", "ymo")).contains(how_old)
static func _life_fits(id: String, who: Dictionary) -> bool:
	var l: Dictionary = lives()[id]; var kind := String(who.get("kind", "browser")); var sex := String(l.get("sex", ""))
	if not (l.get("kinds", ["browser", "player"]) as Array).has(kind) or (sex != "" and (sex == "w") != fem(who)): return false
	return kind == "kid" or String(l.get("ages", "ymo")).contains(age(kind, int(who.get("look", 0))))
static func settle(who: Dictionary) -> void:
	## Gives somebody their way of talking and what they like, once and for good. (Somebody from before 2.3.0 talks differently now, and starts again with what they tell you about themselves.)
	if who.is_empty() or (voices().has(String(who.get("v", ""))) and who.has("taste")): return
	var r := RandomNumberGenerator.new(); r.seed = hash([int(G.state.get("seed", 0)), int(who.get("id", 0)), "who"]); var kind := String(who.get("kind", "browser")); var how_old := age(kind, int(who.get("look", 0)))
	if not voices().has(String(who.get("v", ""))): var pool: Array = voices().keys().filter(func(v): return _voice_fits(String(v), kind, how_old)); who["v"] = String(pool[r.randi() % pool.size()]); who["life"] = ""; who["beat"] = 0; for k in ["sore", "soured"]: who.erase(k)
	if who.has("taste"): return
	if int(who.get("talked", 0)) > 0 and DB.BIOME.has(String(who.get("likes", ""))): who["taste"] = "zone:" + String(who.likes)      # (an older save: they have told you already)
	else: who["taste"] = _taste(r, kind, String(who.get("isle", "")))
static func _taste(r: RandomNumberGenerator, kind: String, isle: String) -> String:
	## Something there are cards of in the layers you have seen, and now and then in the next one down.
	if kind == "tourist" and DB.BIOME.has(isle): return "zone:" + isle
	var seen: Array = G.isles_seen().duplicate(); var i := DB.ZONE_ORDER.find(String(seen[-1])); if r.randf() < 0.25 and i >= 0 and i + 1 < DB.ZONE_ORDER.size(): seen.append(String(DB.ZONE_ORDER[i + 1]))
	var x := r.randf()
	if x < 0.4: return "zone:" + String(seen[r.randi() % seen.size()])
	var pool: Array = []; for b in seen: pool.append_array(DB.by_biome.get(String(b), []))
	if pool.is_empty(): return "zone:" + String(seen[0])
	var s: Dictionary = DB.species[pool[r.randi() % pool.size()]]; return ("plan:" + String(s.plan)) if x < 0.75 and PLANS.has(String(s.plan)) else ("el:" + String(s.element))
static func _alive(who: Dictionary) -> bool:
	## They start to tell you about themselves: from now on this life is theirs alone. false if everybody who would fit has been told already.
	if lives().has(String(who.get("life", ""))): return true
	var taken := {}
	for r in G.regulars(): if not is_same(r, who) and String(r.get("life", "")) != "": taken[String(r.life)] = true
	var free: Array = _order.filter(func(id): return not taken.has(id) and _life_fits(id, who)); if free.is_empty(): return false
	who["life"] = String(free[posmod(hash([int(G.state.get("seed", 0)), int(who.get("id", 0)), "life"]), free.size())]); who["beat"] = 0; return true
static func voice(who: Dictionary) -> Dictionary: settle(who); return voices().get(String(who.get("v", "")), voices().friendly)
static func life(who: Dictionary) -> Dictionary: return lives().get(String(who.get("life", "")), {})
static func told(who: Dictionary) -> Array:
	## What they have told you of their life so far.
	var l := life(who); return (l.says as Array).slice(0, int(who.get("beat", 0))) if not l.is_empty() else []

# ------------------------------------------------------------------ what they are fond of
static func fond(who: Dictionary, card: Dictionary) -> bool:
	if who.is_empty() or card.has("spell") or not DB.species.has(String(card.get("sp", ""))): return false
	settle(who); return _is(String(who.taste), DB.species[card.sp])
static func _is(taste: String, s: Dictionary) -> bool:
	var k := taste.get_slice(":", 0); var v := taste.get_slice(":", 1); return String(s.get({"zone": "biome", "plan": "plan", "el": "element"}.get(k, "biome"), "")) == v
static func taste_words(taste: String) -> String:
	var v := taste.get_slice(":", 1)
	match taste.get_slice(":", 0):
		"plan": return String(PLANS.get(v, "animal cards"))
		"el": return "%s cards" % String(DB.ELEMENT.get(v, "Nature"))
	return "cards from %s" % String(DB.BIOME[v].name) if DB.BIOME.has(v) else "cards"
static func want_words(c: Dictionary) -> String:
	## What somebody in the shop came in for: "Rare cards", "holo cards", "cards from the Rootwood".
	if String(c.get("want", "")) != "": return {"holo": "holo cards", "graded": "graded cards"}.get(String(c.want), "good cards")
	if String(c.get("kind", "")) == "tourist" and DB.BIOME.has(String(c.get("isle", ""))): return "cards from %s" % String(DB.BIOME[c.isle].name)
	return String(RARE[clampi(int(c.get("came", 0)), 0, 4)])

static func one_words(c: Dictionary) -> String:
	## The same of one card: "a Rare card", "a holo card", "a card from the Rootwood".
	if String(c.get("want", "")) != "": return {"holo": "a holo card", "graded": "a graded card"}.get(String(c.want), "a good card")
	if String(c.get("kind", "")) == "tourist" and DB.BIOME.has(String(c.get("isle", ""))): return "a card from %s" % String(DB.BIOME[c.isle].name)
	return ["a Common card", "an Uncommon card", "a Rare card", "an Epic card", "a Mythic card"][clampi(int(c.get("came", 0)), 0, 4)]
static func came_for(c: Dictionary, other: String) -> String:
	## Under the title at the counter: what they came in for; and where the card they put down isn't that, it says so (four plain cards under "came in for a holo card" made no sense).
	var kind := String(c.get("kind", "browser")); var who := G.who_name(c.get("who", {}), kind); var v := int(c.get("came", -1)); var want := String(c.get("want", ""))
	if v < 0 and want == "": return "%s came in for %s" % [who, other]
	var got: bool = G.card_is(c.card, want) if want != "" else (kind == "tourist" and DB.BIOME.has(String(c.get("isle", "")))) or Buyers.rarity(c.card, kind) == clampi(v, 0, 4)
	return ("%s came in for %s" if got else "%s wanted %s, but picked something else") % [who, one_words(c)]

# ------------------------------------------------------------------ what they say
static func fill(line: String, who: Dictionary, more := {}) -> String:
	## The words put in, and a capital letter at the start of every sentence.
	var f := {"name": String(who.get("name", "")), "last": String(who.get("got", "card")), "taste": taste_words(String(who.get("taste", "")))}; var w := fem(who); f.merge({"spouse": "husband" if w else "wife", "they": "he" if w else "she", "them": "him" if w else "her", "their": "his" if w else "her", "They": "He" if w else "She"}); f.merge(more, true)
	var out := line.format(f); var up := not line.begins_with("...")
	for i in out.length():
		var ch := out[i]
		if up and ch.to_lower() != ch.to_upper(): out[i] = ch.to_upper(); up = false
		elif up and ch >= "0" and ch <= "9": up = false
		elif ch in [".", "!", "?"] and (i + 1 >= out.length() or out[i + 1] in [" ", "'"]): up = i < 1 or out[i - 1] != "." or ch != "."      # (not after three dots)
	return out
static func pick(lines: Array) -> String:
	## One of these that has not been heard lately; or else the one it is longest ago.
	if lines.is_empty(): return ""
	var fresh: Array = lines.filter(func(l): return not _recent.has(l)); var l := ""
	if not fresh.is_empty(): l = String(fresh[randi() % fresh.size()])
	else: l = String(lines.reduce(func(a, b): return a if _recent.find(a) <= _recent.find(b) else b))
	_recent.erase(l); _recent.append(l)
	if _recent.size() > 160: _recent = _recent.slice(40)
	return l
static func say(who: Dictionary, what: String, more := {}) -> String:
	## Something this person would say on an occasion ("hi", "take", "far"...), in their own way of talking. (A visitor nobody has a record of talks like anybody.)
	return fill(pick(voice(who).get(what, [])), who, more)
static func now(c: Dictionary, town, lately := true) -> Array:
	## What there is to say just now, for somebody in the shop: about the weather, the day, the shop, you, and the card they bought last. Lines still to be filled in: [[line, words], ...].
	var who: Dictionary = c.get("who", {}); var kind := String(c.get("kind", "browser")); var k := "kid" if kind == "kid" else "all"; var out := []; var h := G.hour(); var w = town.world if town != null else null
	var add := func(id: String, more := {}):
		for l in (moments()[id] as Dictionary).get(k, []): out.append([String(l), more])
	if lately and String(who.get("got", "")) != "" and int(who.get("got_day", 0)) < int(G.state.day): for i in 3: add.call("got_" + (kind if moments().has("got_" + kind) else "browser"))      # (three times as likely as the rest)
	if who.get("sad", false): add.call("miss")
	if int(G.state.day) - int(who.get("mended", -99)) in range(1, 13): add.call("fixed")
	if int(who.get("visits", 0)) > 1 and int(who.get("away", 0)) >= 9: add.call("long")
	if w != null and String(w.weather) == "rain": add.call("rain"); add.call("rain")
	if h >= DB.SHOP_CLOSE - 1.0: add.call("evening")
	elif h < DB.SHOP_OPEN + 0.6: add.call("first")
	if G.weekday() == 0: add.call("monday")
	elif G.weekday() == 4: add.call("friday"); add.call("friday")
	var n: int = town.customers.size() if town != null else 1
	if n >= 6: add.call("crowded")
	elif n <= 1: add.call("alone")
	if G.price_tier() == 0: add.call("cheap")
	elif G.price_tier() == 2: add.call("pricey")
	var cl = G.hand_at("counter"); if cl != null: add.call("clerk", {"clerk": String(cl.name)})
	var deep := DigLift.deepest(); if deep >= 1: add.call("deep", {"layer": String(DB.BIOME[DB.ZONE_ORDER[clampi(deep, 0, DB.ZONE_ORDER.size() - 1)]].name)})
	var b := String(G.state.get("last_boss", "")); if b != "" and int(G.state.day) - int(G.state.get("last_boss_day", -99)) <= 12: add.call("boss", {"boss": b}); add.call("boss", {"boss": b})
	if GrandHall.stage() > 0: add.call("hall")
	if G.prosperity() >= 120: add.call("looks")
	var rv: Dictionary = G.rival(); if not rv.owned and String(rv.last) != "": add.call("rival_won" if String(rv.last) == "won" else "rival_lost")
	if G.event_on(): add.call("event")
	return out
static func chat(c: Dictionary, town) -> Dictionary:
	## Small talk with whoever is at the counter: {say, gift}. The first time they tell you what they like. After that mostly something about themselves, a piece a visit, and in
	## between what is going on. gift: [what, how many], from somebody who thinks a lot of you.
	var who: Dictionary = c.get("who", {}); settle(who); var n := int(who.get("talked", 0)); who["talked"] = n + 1
	if n == 0: return {"say": say(who, "like")}
	var beat := int(who.get("beat", 0)); var hs := G.hearts(who)
	if who.get("known", false) and _alive(who):
		var l := life(who); var says: Array = l.says
		if l.has("gift") and not who.get("gave", false) and hs >= GIFT_AT and beat >= says.size() - 1: who["gave"] = true; return {"say": fill(String(l.gift[2]), who), "gift": [String(l.gift[0]), int(l.gift[1])]}
		if beat < says.size() and hs >= int(HEARTS[mini(beat, HEARTS.size() - 1)]) and randf() < 0.75: who["beat"] = beat + 1; return {"say": fill(String(says[beat]), who)}
	var L := now(c, town)
	if not L.is_empty() and randf() < 0.6: var one := pick(L.map(func(q): return q[0])); for q in L: if String(q[0]) == one: return {"say": fill(one, who, q[1])}
	return {"say": say(who, "chat")}
static func arrive(who: Dictionary) -> void:
	## They have come in again: how long it has been, and what they think back to.
	settle(who); var today := int(G.state.day); who["away"] = today - int(who.get("day", today)); who["in"] = 1; who["visits"] = int(who.get("visits", 0)) + 1; who["day"] = today
static func let_down(c: Dictionary) -> void:
	## They go home with nothing, and will think of it next time.
	var who: Dictionary = c.get("who", {}); if not who.is_empty(): who["sad"] = true
static func opening(c: Dictionary) -> String:
	## The first thing they say at the counter. 2.3.0: the second time you serve somebody, they start with their name.
	var who: Dictionary = c.get("who", {}); var line := ""
	if c.has("drop"): line = say(who, "drop")
	elif c.has("pickup"): line = say(who, "fixed" if G.repair_late(G.repair_by(int(c.pickup))) == 0 else "late")
	else: line = "I'm here for the tournament." if c.has("entrant") else ask(c)
	if who.is_empty() or who.get("known", false) or int(who.get("visits", 0)) < 2: return line
	who["known"] = true; G.loyal_add(who, "back"); return say(who, "name") + " " + line
static func ask(c: Dictionary) -> String:
	## What they say as they put it all down: what they would like, and what they offer for it, the way somebody says it who is keen on it, or isn't.
	var who: Dictionary = c.get("who", {}); var cards: Array = G.lot_cards(c); var g: int = (c.get("goods", []) as Array).size()
	if cards.is_empty(): return say(who, "goods")
	var how := String({"keen": "_hi", "interested": "_mid", "lukewarm": "_lo"}[G.haggle_mood(c)]); var more := {"price": "%s gold" % Coin.s(G.lot_price(c)), "card": card_words(cards[0])}
	if cards.size() + g > 1: return say(who, "many" + how, more)
	return say(who, "exact" if how == "_hi" and c.get("exact", false) and (c.get("fond", false) or String(c.get("want", "")) != "") else "take" + how, more)
static func card_words(card: Dictionary) -> String: return G.inst_name(card) if card.has("spell") else String(DB.species[card.sp].name)
static func wish(w: Dictionary, c: Dictionary) -> String:
	## What they would buy besides, as they put it (Wish).
	_load(); var t := String(w.t); var k := t.get_slice(":", 0); var all: Dictionary = _wishes.ask; var kid := String(c.get("kind", "")) == "kid"
	return fill(pick(all.get("kid:" + k, all.kid) if kid else all.get(t, all.get(k, []))), c.get("who", {}), _wish_words(w))
static func _wish_words(w: Dictionary) -> Dictionary:
	var t := String(w.t); var v := t.get_slice(":", 1) if ":" in t else ""
	return {"short": Wish.short(w), "most": "%s gold" % Coin.s(int(w.most)), "place": String(DB.BIOME[v].name) if DB.BIOME.has(v) else "", "el": String(DB.ELEMENT.get(v, "")), "kw": String(Ring.KW[v][0]) if Ring.KW.has(v) else ""}
static func not_it(w: Dictionary, card: Dictionary, who: Dictionary, one := true) -> String:
	## Why the card you showed them isn't what they meant; and whether they would look at another (the perk), or leave it at what they have. one: they are buying a single card.
	_load(); var all: Dictionary = _wishes["not"]; var k := String(w.t).get_slice(":", 0); var more := _wish_words(w); var sp: bool = card.has("spell")
	if not sp: var st := Ring.stats(card); more.merge({"cost": str(int(st.cost)), "atk": str(int(st.atk)), "hp": str(int(st.hp)), "from": String(DB.BIOME[DB.species[card.sp].biome].name)}, true)
	var why := "creature" if k == "spell" else ("spell" if sp and not k in ["rare", "epic", "cheap", "holo"] else k)
	return fill(pick(all[why]), who, more) + " " + fill(pick(all["again" if int(w.get("tries", 0)) > 0 else ("end1" if one else "end")]), who, more)
static func bought(c: Dictionary) -> void:
	## They remember what they went home with.
	var who: Dictionary = c.get("who", {})
	if who.is_empty(): return
	who.erase("sad")
	if c.has("card") and not c.card.has("spell") and DB.species.has(String(c.card.get("sp", ""))): who["got"] = String(DB.species[c.card.sp].name); who["got_day"] = int(G.state.day)
