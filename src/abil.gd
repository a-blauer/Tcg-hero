class_name Abil
extends RefCounted
## 2.2.0: abilities come from armor ("I want abilities and spells to be tied to individual pieces of armor and you have those while its equipped. A helm will give you an ability, a chest an
## ability, etc."). There is no class. What you wear is what you can do, and what you put your points in decides what you can wear.
## - A piece has one ability, written in its id after its level and modifiers: "hands_3~0~~firebolt". `of` reads it, `put` writes it. A piece nobody gave one (a test's) has none.
## - Each place has abilities of its own (DB.SKILLS[..].slot), and none is on two places: a boot never throws fire. Whoever makes a piece picks the ability; one that is found or bought has one
##   drawn from its place's list.
## - How strong it is goes by the level of the piece and by nothing else: not its +1 to +5, nor its modifiers ("The strength of an ability tied to its quality might be too strong").
## - Wearing a piece asks for so much of one stat: the ability's own (DB.SKILLS[..].stat), or for a weapon the one its kind is swung with (DB.WEAPON_STAT). More for a later piece.
## - The keys go by the place: helm 1, chest 2, gloves 3, boots 4, charm 5.
const PLACES := ["head", "body", "hands", "feet", "charm"]
const SLOTS := {"head": ["cry", "mark", "spark", "starfall"], "body": ["hold", "thorns", "ward", "nova", "mend"], "hands": ["bash", "hook", "knives", "smoke", "firebolt"],
	"feet": ["rush", "slam", "whirl", "step", "blink"], "charm": ["stampede", "wolf", "totem", "vines"]}
const TOP := 22.0                      # the level of the last grade: what "v" in DB.SKILLS ends at
const LOOK := [8, 16]                  # the levels from which an ability looks and works like more: more shards, a wider ring, frost that holds
## What a piece or a weapon of a level asks of its stat: [[level, weapon, armor], ...], and between them as a straight line. At level L a hero has 8 + 3 (L - 1) points: a weapon takes half of them,
## armor of another stat a third, so two stats can be had at once, with little left to stay alive on.
const ASKS := [[1, 0, 0], [3, 6, 4], [5, 10, 6], [10, 18, 11], [16, 28, 17], [22, 38, 23]]

# ------------------------------------------------------------------ an id and its ability
static func is_armor(id: String) -> bool: return not (":" in id) and DB.GEAR_WEIGHT.has(DB.bare(id).get_slice("_", 0))
static func of(id: String) -> String:
	## The ability on a piece of armor, or "" (a weapon, a piece without one, or one whose id names an ability that is not of its place).
	var q := id.split("~")
	if q.size() < 4 or ":" in q[0]: return ""
	var slot := q[0].get_slice("_", 0); return q[3] if SLOTS.has(slot) and (SLOTS[slot] as Array).has(q[3]) else ""
static func put(id: String, a: String) -> String:
	## The same piece with this ability on it.
	if not is_armor(id) or not (SLOTS[DB.bare(id).get_slice("_", 0)] as Array).has(a): return id
	var q := id.split("~"); return "%s~%s~%s~%s" % [q[0], q[1] if q.size() > 1 else "0", q[2] if q.size() > 2 else "", a]
static func plain(id: String) -> String:
	## The piece without its ability: what two with the same grade and modifiers have in common.
	var q := id.split("~")
	if q.size() < 4: return id
	return q[0] if q[1] == "0" and q[2] == "" else "~".join(q.slice(0, 3))
static func drawn(id: String, pool: Array = []) -> String:
	## A piece as it is found or bought: with an ability, if it has none. A zone's heavy pieces carry what Strength and Vitality do, its light ones the rest.
	if not is_armor(id) or of(id) != "": return id
	var l: Array = pool if not pool.is_empty() else fits(id); return put(id, String(l[randi() % l.size()]))
static func fits(id: String) -> Array:
	## The abilities a piece can have: all of its place's, or for a zone's armor those that go with its weight.
	var all: Array = SLOTS[DB.bare(id).get_slice("_", 0)]; var no := DB.gear_no(id)
	if no < 100: return all.duplicate()
	var light := (no - 100) % 2 == 1; return all.filter(func(a): return light == (String(DB.SKILLS[a].stat) in ["finesse", "spirit"]))

# ------------------------------------------------------------------ how strong it is
static func at(a: String, lv: int) -> float:
	## What an ability does on a piece of this level.
	var v: Array = DB.SKILLS[a].v; var k := clampf((lv - 1) / (TOP - 1.0), 0.0, 1.0); var x := lerpf(float(v[0]), float(v[1]), k); return roundf(x) if float(v[1]) >= 10.0 else snappedf(x, 0.01)
static func look_at(lv: int) -> int: return 1 + int(lv >= int(LOOK[0])) + int(lv >= int(LOOK[1]))
static func num(x: float) -> String:
	## A figure as it is written: "25", "1.5", "0.45".
	return str(int(round(x))) if absf(x - roundf(x)) < 0.005 else str(snappedf(x, 0.1)) if x >= 1.0 or absf(x - snappedf(x, 0.1)) < 0.005 else "%.2f" % x
static func words(a: String, lv: int) -> String:
	## What it does on a piece of this level. Damage is written in percent of the weapon's: "139% weapon damage".
	var d := String(DB.SKILLS[a].desc); var v := at(a, lv)
	if "%% weapon damage" in d: v *= 100.0
	elif "%s tiles" in d: v /= DB.TILE
	return d % num(v)
static func cost_words(a: String) -> String: return "%d mana, %s s" % [int(DB.SKILLS[a].mana), num(float(DB.SKILLS[a].cd))]
static func level(id: String) -> int: return int(DB.gear(id).level) if is_armor(id) else 0

# ------------------------------------------------------------------ what you have on
static func worn(pl: Dictionary) -> Array:
	## The abilities of what somebody wears, in the order of the keys; "" where there is none, or where the piece asks for more than they have.
	return PLACES.map(func(sl): var id := String(pl.get("equip", {}).get(sl, "")); return of(id) if id != "" and G.equip_why(id) == "" else "")
static func place_of(a: String) -> String: return String(DB.SKILLS[a].slot)
static func key_of(a: String) -> int: return PLACES.find(place_of(a)) + 1

# ------------------------------------------------------------------ what it asks of you
static func asks(lv: int, armor: bool) -> int:
	var c := 2 if armor else 1
	for i in range(1, ASKS.size()):
		if lv <= int(ASKS[i][0]): return int(round(lerpf(float(ASKS[i - 1][c]), float(ASKS[i][c]), (lv - float(ASKS[i - 1][0])) / (float(ASKS[i][0]) - float(ASKS[i - 1][0])))))
	return int(ASKS[-1][c])
static func need(id: String) -> Dictionary:
	## {stat, n} for a weapon or a piece of armor; empty if anybody can use it.
	if id == "": return {}
	if is_armor(id): var a := of(id); var n := asks(int(DB.gear(id).level), true); return {} if a == "" or n <= 0 else {"stat": String(DB.SKILLS[a].stat), "n": n}
	var type := String(DB.zone_weapon(id).type) if ":" in id else id.get_slice("_", 0)
	if not DB.WEAPON_STAT.has(type): return {}
	var lv: int = int(DB.zone_weapon(id).level) if ":" in id else int(DB.weapon(type, int(id.get_slice("_", 1))).level); var n2 := asks(lv, false); return {} if n2 <= 0 else {"stat": String(DB.WEAPON_STAT[type]), "n": n2}
static func need_words(id: String) -> String:
	## "11 Intelligence", or "" if it asks for nothing.
	var q := need(id); return "" if q.is_empty() else "%d %s" % [int(q.n), String(DB.STAT_NAME[q.stat])]

# ------------------------------------------------------------------ a hero from before 2.2.0
## What a class put into the stats by itself: what it began with, and the one that grew with every level.
const CLASS_WAS := {"knight": [{"vigor": 3, "might": 2}, "vigor", "might"], "berserker": [{"might": 4, "vigor": 1}, "might", "might"], "rogue": [{"finesse": 4, "might": 1}, "finesse", "finesse"],
	"ranger": [{"finesse": 3, "might": 2}, "finesse", "finesse"], "sage": [{"spirit": 4, "vigor": 1}, "spirit", "spirit"]}
static func bring(pl: Dictionary) -> void:
	## Once for each hero. The points their class had put in become theirs, and three more to spend for what the class gave besides. Then what they hold and wear is made to fit: points are moved to the
	## weapon's stat until it can be used, and every piece of armor gets an ability, first of all the ones they had learned. What they had put into abilities is theirs to put into passives.
	if int(pl.get("abil", 0)) > 0 or not pl.has("level"): return
	if String(pl.get("first", "")) == "" and (String(pl.get("class", "")) != "" or int(pl.level) > 1): pl["first"] = String(pl.get("weapon", "sword"))      # (they picked a class once: nobody asks them again)
	pl["abil"] = 1; var lv := maxi(1, int(pl.level)); var st: Dictionary = (pl.get("stats", {}) as Dictionary).duplicate(); var was: Array = CLASS_WAS.get(String(pl.get("class", "")), [{}, "", ""])
	for s in DB.STATS: st[s] = int(st.get(s, 0)) + int((was[0] as Dictionary).get(s, 0)) + (lv - 1 if String(was[1]) == s else 0)
	var knew: Dictionary = {}
	for k in (pl.get("skills", {}) as Dictionary).keys():
		if not DB.SKILLS.has(k) or bool(DB.SKILLS[k].active): knew[k] = int(pl.skills[k]); pl.skills.erase(k)
	# the weapon in hand
	var hand := String(pl.get("zhand", "")); var type := String(pl.get("weapon", "sword")); var wid := hand if hand != "" else "%s_%d" % [type, maxi(1, int((pl.get("wgrade", {}) as Dictionary).get(type, (pl.get("wbest", {}) as Dictionary).get(type, 1))))]
	var wn := need(wid); var main := String(DB.WEAPON_STAT.get(String(DB.zone_weapon(hand).type) if hand != "" else type, "might"))
	if not wn.is_empty(): _move(st, main, int(wn.n), lv)
	pl["stats"] = st
	# the armor: what is on first, then the rest
	var named := {}; var on: Dictionary = pl.get("equip", {})
	for sl in PLACES:
		var id := String(on.get(sl, ""))
		if id == "" or of(id) != "": continue
		var l := fits(id); var free: int = DB.STAT_START + DB.STAT_POINTS * (lv - 1) - DB.STATS.reduce(func(t, k): return t + int(st.get(k, 0)), 0); l.sort_custom(func(a, b): return _wants(a, knew, main, st, id, free) > _wants(b, knew, main, st, id, free)); var now := put(id, String(l[0])); named[id] = now; on[sl] = now
		var n := need(now); if not n.is_empty() and int(st.get(n.stat, 0)) < int(n.n): _move(st, String(n.stat), int(n.n), lv, main, int(wn.get("n", 0)))
	var r := RandomNumberGenerator.new()
	for k in ["gear", "stored"]:
		if not pl.has(k): continue
		pl[k] = (pl[k] as Array).map(func(q):
			var id := String(q)
			if not is_armor(id) or of(id) != "": return id
			if not named.has(id): r.seed = hash(id + String(pl.get("name", ""))); var l := fits(id); named[id] = put(id, String(l[r.randi() % l.size()]))
			return named[id])
	(pl.get("wares", {}) as Dictionary).erase("outfit"); pl["stats"] = st; pl["free_reset"] = 1; pl.erase("class"); pl.erase("bar")
static func _wants(a: String, knew: Dictionary, main: String, st: Dictionary, id: String, free: int) -> float:
	## How much an older hero would want this ability on a piece they wear: one they had learned, if they can use it without giving points up elsewhere; then one of their weapon's stat.
	var s := String(DB.SKILLS[a].stat); var n := need(put(id, a)); var can: bool = n.is_empty() or int(st.get(s, 0)) + free >= int(n.n); return (10.0 if can else 1.0) * int(knew.get(a, 0)) + (5.0 if s == main else 0.0) + (3.0 if can else 0.0)
static func _move(st: Dictionary, to: String, n: int, lv: int, keep := "", keep_n := 0) -> void:
	## Points for one stat until it has n: free ones first, then from whichever other has the most (but what the weapon needs stays).
	var all := DB.STAT_START + DB.STAT_POINTS * (lv - 1)
	while int(st.get(to, 0)) < n:
		var spent := 0; var from := ""
		for s in DB.STATS:
			spent += int(st.get(s, 0))
			if s != to and int(st.get(s, 0)) > (keep_n if s == keep else 0) and (from == "" or int(st[s]) > int(st[from])): from = s
		if spent >= all:
			if from == "": return
			st[from] = int(st[from]) - 1
		st[to] = int(st.get(to, 0)) + 1
