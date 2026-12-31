class_name RingBudget
## 1.27.0: the rules every card of the card game keeps, checked (tests/smoke.gd) and written up in docs/card_ledger.md (tests/balance.gd).
##
## Creatures: no two do the same thing. A creature has something no other one does (its fx), or keywords no other one has, or it is there for its numbers alone. Two with the same
## keywords and nothing else have to differ in cost, or each be better than the other at something (2.1.0).
## Its words are short and say what the fx does; the numbers in them are the fx's. How strong it is for its cost is not worked out on paper: it is measured
## (tests/balance.gd plays thousands of matches), and nothing may win much more or less often than other cards of its cost.
##
## Spells, utility, traps, gear and fields: cards that do the same thing (the same kind, target and operation) form a family. Within a
## family, what a card does for each spirit spent, counting the card itself as one more spirit, must not fall as the cost rises; and no
## two cards of a family may cost the same. Cards the player has set the numbers of himself are his to judge (HIS).

const LONGEST := 100         # letters on a creature card, at most
const HIS := ["meteor", "soul_pact"]      # 2.1.0: his numbers ("Here are my changes to balance") that do not fit their family

static func plain(sp: String) -> Dictionary: return {"sp": sp, "v": 0, "mods": [], "lvl": 1, "grade": "living", "gen": 0}

static func creatures() -> Array:
	## [{sp, st}] for every species that is a card.
	return DB.species_list.map(func(sp): return {"sp": String(sp), "st": Ring.stats(plain(String(sp)))})

static func creature_problems() -> Array:
	## What is wrong with a creature card, in words.
	var out := []; var seen := {}
	for c in creatures():
		var st: Dictionary = c.st; var sp := String(c.sp); var r := Ring.row(sp); var fx := String(st.tr); var text := String(st.text)
		if not Ring.rows().has(sp): out.append("%s: has no row in data/ring_cards.json" % sp); continue
		var kws: Array = (st.kw as Array).duplicate(); kws.sort(); var key := fx if fx != "" else ("+".join(kws) if not kws.is_empty() else "plain, costs %d" % int(st.cost))
		for o in seen.get(key, []):
			var so := Ring.stats(plain(String(o))); var fs := ["atk", "hp", "spd"]
			if fx != "" or (int(so.cost) == int(st.cost) and (fs.all(func(f): return int(so[f]) >= int(st[f])) or fs.all(func(f): return int(st[f]) >= int(so[f])))): out.append("%s and %s: the same card twice (%s)" % [o, sp, key])
		seen.get_or_add(key, []).append(sp)
		if (fx == "") != (text == ""): out.append("%s: %s" % [sp, "does something its card does not say" if text == "" else "says something it does not do"])
		if text.length() > LONGEST: out.append("%s: %d letters on the card" % [sp, text.length()])
		if text != "" and not text.ends_with("."): out.append("%s: its words end without a period" % sp)
		if fx != "" and int(st.tn) > 1 and not text.contains(str(int(st.tn))) and not fx in ["play_refill"]: out.append("%s: its number (%d) is not on the card" % [sp, int(st.tn)])
		for k in st.kw: if not Ring.KW.has(k): out.append("%s: no such keyword: %s" % [sp, k])
		if String(r.tip) == "" or String(r.tip).length() > 90: out.append("%s: what it is good for is missing or too long" % sp)
		if String(r.deck) == "": out.append("%s: belongs in no kind of deck" % sp)
		if int(st.spd) < 1 or int(st.spd) > 9 or int(st.hp) < 1 or int(st.atk) < 0 or int(st.cost) < 1: out.append("%s: a number is out of range" % sp)
	return out

## What one card of a family does, as a number to compare by cost: its n, plus a card drawn counted as 1.5.
static func amount(id: String) -> float:
	var d: Dictionary = Ring.SPELLS[id]; var n := float(d.n)
	if String(d.op) == "grow": n *= 2.0                                   # +n attack and +n health
	return n + 1.5 * float(d.get("draw", 0))

static func family(id: String) -> String:
	var d: Dictionary = Ring.SPELLS[id]
	if String(d.op) in ["aura", "trap", "equip", "field", "give_kw"]: return ""    # each of these does its own thing: no family
	return "%s/%s/%s" % [String(d.kind), String(d.on), String(d.op)]

static func families() -> Dictionary:
	var out := {}
	for id in Ring.SPELL_ORDER:
		var f := family(String(id))
		if f == "": continue
		if not out.has(f): out[f] = []
		(out[f] as Array).append(String(id))
	for f in out: (out[f] as Array).sort_custom(func(a, b): return int(Ring.SPELLS[a].cost) < int(Ring.SPELLS[b].cost))
	return out

static func spell_problems() -> Array:
	## ["firebolt: does less for its cost than spark", ...] for every family that breaks the rules.
	var out := []; var fams := families()
	for f in fams:
		var ids: Array = fams[f]
		if String(Ring.SPELLS[ids[0]].op) == "kill": continue            # a kill's number is the biggest it can destroy: checked by cost order alone
		for i in range(1, ids.size()):
			var a: String = ids[i - 1]; var b: String = ids[i]
			if HIS.has(a) or HIS.has(b): continue
			var ca := int(Ring.SPELLS[a].cost); var cb := int(Ring.SPELLS[b].cost)
			if ca == cb: out.append("%s and %s: the same thing at the same cost" % [a, b]); continue
			if amount(b) / float(cb + 1) < amount(a) / float(ca + 1) - 0.001: out.append("%s: does less for its cost than %s" % [b, a])
	return out

static func _cards(n: int) -> Dictionary: return {"draw": n, "draw_dead": n, "draw_attack": n}
static func does(id: String) -> Dictionary:
	## 2.1.1: what a card that is not a creature does, in parts that can be held beside another card's: {"hit": 3, "heal": 2}. What it takes from you besides spirit is a part
	## below zero, and what lasts for the match counts for this round too. A card that does something of its own has a part of its own.
	var d: Dictionary = Ring.SPELLS[id]; var n := int(d.n); var o := {}; var dr := int(d.get("draw", 0))
	match String(d.op):
		"dmg": o = {"hit": n}
		"blast": o = {"hit": n, "beside": 1}
		"dmg_all": o = {"hit": n, "beside": n, "all": n}
		"ping": o = {"hit": n}; dr = 1
		"drain": o = {"hit": n, "heal": 2}
		"venom": o = {"hit": 1, "poison": 1}
		"poison_all": o = {"hit": 1, "beside": 1, "all": 1, "poison": 1, "poison_all": 1}
		"kill", "face": o = {String(d.op): n}
		"stun": o = {"stun": 1, "less_now": 9, "last": 1}
		"stun2": o = {"stun": 2, "less_now": 9, "last": 1}
		"stun_all": o = {"stun": 1, "less_now": 9, "last": 1, "stun_all": 1}
		"atk": o = {"more": n, "more_now": n} if n > 0 else {"less": -n, "less_now": -n}
		"disarm": o = {"less_now": n, "last": 1}
		"atk_temp": o = {"more_now": n}
		"pay_rally": o = {"more_now": n, "health": -int(d.lose)}
		"atk_round": o = {"more_now": n, "more_now_all": n, "more_now_three": n}
		"stampede": o = {"more_now": n, "more_now_all": n, "more_now_three": n, "trample_now": 1}
		"kin_rally": o = {"more_now_three": n, "life_now_three": int(d.life)}
		"hp": o = {"life": n}
		"grow": o = {"life": n, "more": n, "more_now": n}
		"grow_all": o = {"life": n, "more": n, "more_now": n, "grow_all": n}
		"heal": o = {"mend": n}
		"heal_all": o = {"mend": n, "mend_all": n}
		"cleanse": o = {"mend": n, "cure": 1}
		"heal_me": o = {"heal": n}
		"give_kw": o = {String(d.kw) + "_now": 1, "life": n}; if String(d.kw) == "guard": o["in_the_way"] = -1      # (Guard is also a burden: it takes the blows meant for you)
		"draw": o = _cards(n)
		"pact": o = _cards(n); o["health"] = -int(d.lose)
		"rummage": o = _cards(n); o["discard"] = -1
		"grave_draw": o = {"draw_dead": n}
		"atk_draw": o = {"draw_attack": n, "disarmed": -1}
		"equip":
			o = {"thorn_mail": {"life": 2}, "tower_shield": {"life": 2}, "war_harness": {"more": 1, "more_now": 1}, "blood_charm": {"more": 1, "more_now": 1}, "banner": {"more": 1, "more_now": 1, "banner": 1}}.get(id, {id: 1}).duplicate()
			var kw: String = Ring.GEAR_KW.get(id, "thorns" if id == "thorn_mail" else ""); if kw != "": o[kw] = 1; o[kw + "_now"] = 1; o["in_the_way"] = -1 if kw == "guard" else 0
		_: o = {id: 1}
	for i in dr: for k in ["draw", "draw_dead", "draw_attack"]: o[k] = int(o.get(k, 0)) + 1
	return o
static func beaten() -> Array:
	## [["disarm", "wither"], ...]: cards another card does all of, and more, for no more spirit. Every card is to have a use of its own; a change to one number can take another
	## card's away (Deep Study at 2 spirit took Insight's), and he balances them himself: run this after his changes, and tell him.
	var out := []; var all := {}
	for id in Ring.SPELLS: all[id] = does(String(id))
	for a in all:
		for b in all:
			if a == b or int(Ring.SPELLS[b].cost) > int(Ring.SPELLS[a].cost): continue
			if (all[a].keys() + all[b].keys()).all(func(k): return int(all[b].get(k, 0)) >= int(all[a].get(k, 0))): out.append([a, b])
	return out

static func name_clashes() -> Array:
	## Names that two different things share: two cards, or a card and a keyword.
	var seen := {}; var out := []
	for id in Ring.SPELL_ORDER: seen[String(Ring.SPELLS[id].name).to_lower()] = "card " + String(id)
	for sp in DB.species_list:
		var nm0 := String(DB.species[sp].name).to_lower().trim_prefix("the ")
		if seen.has(nm0): out.append("%s: creature and %s" % [nm0, seen[nm0]])
		seen[nm0] = "creature " + String(sp)
	for k in Ring.KW:                                                     # (a Ward gives a ward: the words in Ring.WORDS are no names)
		var nm := String(Ring.KW[k][0]).to_lower()
		if seen.has(nm): out.append("%s: keyword and %s" % [nm, seen[nm]])
		seen[nm] = "keyword " + String(k)
	return out
