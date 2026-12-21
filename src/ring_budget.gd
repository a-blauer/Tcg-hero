class_name RingBudget
## 1.4.0: the card game's power budget. Every card is measured against its cost by the same rules, so a card that is too strong or too
## weak for what it costs stands out (tests/smoke.gd checks them all; tests/balance.gd writes them into docs/card_ledger.md).
##
## Creatures: every creature of a tier has the same attack and health at a given rarity, so what sets one apart from another of its tier
## is what it has beyond them: its keywords, its ability and its move. Each is worth a fixed number of points (in spirit); a creature's
## extras should sit near the middle of its tier's.
##
## Spells, utility, traps, gear and fields: cards that do the same thing (the same kind, target and operation) form a family. Within a
## family, what a card does for each spirit spent, counting the card itself as one more spirit, must not fall as the cost rises; and no
## two cards of a family may cost the same.

const KW_VAL := {"trample": 0.75, "guard": 0.5, "swift": 0.5, "lifelink": 0.75, "thorns": 0.5, "flying": 0.75, "stealth": 0.25,
	"regenerate": 0.75, "sturdy": 0.75, "chill": 0.5, "pierce": 0.5, "enrage": 0.5}
## an ability: [points it is worth before its number, points for each step of its number]
const TR_VAL := {"rally": [0.0, 0.6], "rally_all": [0.0, 0.9], "pack": [0.0, 0.6], "center_atk": [0.0, 0.4], "spell_grow": [0.0, 0.5],
	"feast": [0.0, 0.6], "hit_steal": [0.0, 0.6], "surge": [0.0, 0.6], "scavenge": [0.0, 0.5], "prism": [0.0, 0.6],
	"play_draw": [1.0, 0.0], "play_heal": [0.0, 0.35], "play_ping": [0.0, 0.5], "play_zap": [0.0, 1.0], "play_stun": [0.75, 0.0],
	"play_bounce": [0.0, 0.3], "play_ward": [0.75, 0.0], "play_spirit": [0.0, 0.9], "play_grow_allies": [0.0, 0.5], "play_weaken": [0.0, 0.4],
	"play_kill": [0.0, 0.5], "breath_dmg": [0.0, 0.4], "breath_heal": [0.0, 0.25], "breath_draw": [0.8, 0.0], "breath_spirit": [0.0, 0.5],
	"breath_allies": [0.0, 0.6], "breath_return": [1.0, 0.0], "play_poison": [0.6, 0.0], "end_heal": [0.0, 0.5], "end_grow": [0.0, 0.6],
	"end_atk": [0.0, 0.8], "end_zap": [0.0, 0.8], "end_ward": [1.0, 0.0], "end_heal_me": [0.0, 0.5]}
const MOVE_VAL := {"bite": 0.0, "charge": 0.5, "sting": 0.6, "slam": 0.8, "spit": 0.6, "volley": 0.8, "burst": 0.6}
const SPREAD := 1.25          # how far a creature's extras may sit from the middle of its tier's before it is flagged

static func extras(st: Dictionary) -> float:
	## What a creature has beyond its tier's attack and health, in points.
	var v: float = float(MOVE_VAL.get(String(st.pat), 0.5))
	for k in st.kw: v += float(KW_VAL.get(String(k), 0.5))
	var tr := String(st.tr)
	if TR_VAL.has(tr): v += float(TR_VAL[tr][0]) + float(TR_VAL[tr][1]) * int(st.tn)
	return v

static func plain(sp: String) -> Dictionary: return {"sp": sp, "v": 0, "mods": [], "lvl": 1, "grade": "living", "gen": 0}

static func creatures() -> Array:
	## [{sp, tier, extras, mid, off}] for every species, with the middle of its tier's extras and how far it sits from it.
	var by_tier := {}; var rows := []
	for sp in DB.species_list:                                          # creature cards only (enemies are never cards)
		var st := Ring.stats(plain(String(sp))); var e := extras(st)
		rows.append({"sp": String(sp), "tier": int(st.cost), "extras": e, "st": st})
		if not by_tier.has(int(st.cost)): by_tier[int(st.cost)] = []
		(by_tier[int(st.cost)] as Array).append(e)
	var mid := {}
	for t in by_tier:
		var a: Array = by_tier[t]; a.sort(); mid[t] = float(a[a.size() / 2])
	for r in rows: r["mid"] = float(mid[int(r.tier)]); r["off"] = float(r.extras) - float(r.mid)
	return rows

static func creature_outliers() -> Array:
	return creatures().filter(func(r): return absf(float(r.off)) > SPREAD)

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
			var a: String = ids[i - 1]; var b: String = ids[i]; var ca := int(Ring.SPELLS[a].cost); var cb := int(Ring.SPELLS[b].cost)
			if ca == cb: out.append("%s and %s: the same thing at the same cost" % [a, b]); continue
			if amount(b) / float(cb + 1) < amount(a) / float(ca + 1) - 0.001: out.append("%s: does less for its cost than %s" % [b, a])
	return out

static func name_clashes() -> Array:
	## Names that two different things share: a card and a keyword, an ability or a move.
	var seen := {}; var out := []
	for id in Ring.SPELL_ORDER: seen[String(Ring.SPELLS[id].name).to_lower()] = "card " + String(id)
	for k in Ring.KW:
		var nm := String(Ring.KW[k][0]).to_lower()
		if seen.has(nm): out.append("%s: keyword and %s" % [nm, seen[nm]])
		seen[nm] = "keyword " + String(k)
	for m in Ring.MOVE:
		var nm2 := String(Ring.MOVE[m][0]).to_lower()
		if seen.has(nm2): out.append("%s: move and %s" % [nm2, seen[nm2]])
		seen[nm2] = "move " + String(m)
	for tr in Ring.TRIG:
		var nm3 := String(Ring.TRIG[tr][0]).to_lower()
		if nm3 in ["on play", "last breath", "round end", "rally"]: continue          # labels several abilities share on purpose
		if seen.has(nm3) and not String(seen[nm3]).begins_with("ability"): out.append("%s: ability and %s" % [nm3, seen[nm3]])
		seen[nm3] = "ability " + String(tr)
	return out
