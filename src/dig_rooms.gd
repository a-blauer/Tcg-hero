class_name DigRooms
extends RefCounted
## What stands in each cavern of the dig: worked out once from the save's seed, like the ground itself.
## A cavern gets `props` (things of the world, as anywhere: [name, x, y]), `things` (what you can open, take or use: Dig._thing) and `folk` (who lives in it:
## {sp, x, y, up, ...}). Whoever is beaten and whatever is taken stays gone (Dig.keep).
## Coordinates are the dig's own tiles.

var d: Dig; var r := RandomNumberGenerator.new(); var used := {}      # tiles spoken for

static func furnish(dig: Dig) -> void:
	var o := DigRooms.new(); o.d = dig; o.r.seed = hash([int(G.state.seed), "rooms", 1] if dig.gen.lv == 0 else [int(G.state.seed), "rooms", 1, dig.gen.lv]); o.th = dig.gen.th; o.z = dig.gen.z; o._all()

func _all() -> void:
	for c in d.gen.caves: c["tiles"] = []; c["props"] = []; c["things"] = []; c["folk"] = []
	for i in d.gen.cav.size():
		var id := int(d.gen.cav[i])
		if id > 0: (d.gen.caves[id - 1].tiles as Array).append(Vector2i(i % Dig.W, i / Dig.W))
	for c in d.gen.caves:
		var k := String(c.kind); var plain: bool = d.gen.lv == 0 and has_method("_" + k); call(("_" if plain else "t_") + k, c)      # (the caverns of the first tests are furnished as they were)
var th := {}; var z := "meadow"

# ------------------------------------------------------------------ setting things down
func _open(p: Vector2i, id: int, r_: int) -> bool:
	## Whether there is open ground this far round a tile, all of it this cavern's and none of it taken.
	for y in range(p.y - r_, p.y + r_ + 1):
		for x in range(p.x - r_, p.x + r_ + 1):
			if not DigGen.inside(x, y) or int(d.gen.cav[y * Dig.W + x]) != id: return false
	return true
func _spot(c: Dictionary, room := 1, gap := 2.0, ring := Vector2(0.0, 9.0)) -> Vector2i:
	## A free tile with room round it, so far from everything else, between two parts of the way out from the middle (0 the middle, 1 the wall). (-1, -1): none.
	var ts: Array = c.tiles; if ts.is_empty(): return Vector2i(-1, -1)
	for k in 60:
		var p: Vector2i = ts[r.randi() % ts.size()]; var out: float = ((Vector2(p) - (c.at as Vector2)) / (c.r as Vector2)).length()
		if out < ring.x or out > ring.y or not _open(p, int(c.id), room): continue
		if _near(p, gap): continue
		return p
	return Vector2i(-1, -1)
static var _round := []             # the tiles round one, nearest first: [how far, which way]
func _near(p: Vector2i, gap: float) -> bool:
	## Whether something stands too close to this tile: closer than this gap, or than the room it keeps for itself (6 tiles at most).
	if used.has(p): return true
	if _round.is_empty():
		for y in range(-6, 7):
			for x in range(-6, 7): if Vector2(x, y).length() < 6.01 and (x != 0 or y != 0): _round.append([Vector2(x, y).length(), Vector2i(x, y)])
		_round.sort_custom(func(a, b): return a[0] < b[0])
	for q in _round:
		if used.has(p + q[1]) and (float(q[0]) < gap or float(q[0]) < float(used[p + q[1]])): return true
	return false
func _put(c: Dictionary, id: String, p: Vector2i, wide := 1.5) -> bool:
	if p.x < 0 or not DB.props.has(id): return false
	c.props.append([id, p.x, p.y]); used[p] = wide; return true
func _some(c: Dictionary, ids: Array, n: int, room := 1, gap := 2.0, ring := Vector2(0.0, 9.0)) -> void:
	for k in n:
		var id := String(ids[r.randi() % ids.size()])
		if id in ["hanging_roots", "barrow_roots"]: _by_wall(c, [id], 1, gap)            # (they hang from the wall at the back)
		else: _put(c, id, _spot(c, room, gap, ring), gap)
func _by_wall(c: Dictionary, ids: Array, n: int, gap := 2.0) -> void:
	## Against the wall at the back, where it does not stand in anybody's way.
	var old: bool = int(c.id) <= d.gen.first_n; var M: PackedByteArray = d.gen.mat0 if old else d.gen.mat; var C: PackedByteArray = d.gen.cav0 if old else d.gen.cav      # (the first layer's older caverns stand as they stood before there were others)
	var ts: Array = (c.tiles as Array).filter(func(p): return int(C[(p.y - 1) * Dig.W + p.x]) != int(c.id) and int(M[(p.y - 1) * Dig.W + p.x]) != DigGen.OPEN and _open(p + Vector2i(0, 1), int(c.id), 0))
	for k in n:
		for t in 24:
			if ts.is_empty(): return
			var p: Vector2i = ts[r.randi() % ts.size()]
			if _near(p, gap): continue
			_put(c, String(ids[r.randi() % ids.size()]), p, gap); break
func _thing(c: Dictionary, kind: String, p: Vector2i, more := {}) -> void:
	if p.x < 0: return
	var t := {"kind": kind, "x": p.x, "y": p.y}; t.merge(more); c.things.append(t); used[p] = 2.0
func _who(c: Dictionary, sp: String, n: int, up := 0, room := 1, more := {}) -> void:
	for k in n:
		var p := _spot(c, room, 1.5)
		if p.x < 0: p = _spot(c, 0, 0.5)
		if p.x < 0: continue
		var f := {"sp": sp, "x": p.x, "y": p.y, "up": up}; f.merge(more); c.folk.append(f)
func _band(c: Dictionary, list: Array, more := {}) -> void:
	## Some who keep together, away from everybody else in the cavern: they notice you together, and the others do not come with them. list: [[kind, how many], ...]
	var others: Array = (c.folk as Array).map(func(f): return Vector2(int(f.x), int(f.y))); var ts: Array = c.tiles; var mid := Vector2i(-1, -1); var far := 9.0
	while mid.x < 0 and far > 0.0:
		for k in 40:
			var p := _spot(c, 1, 1.5)
			if p.x >= 0 and others.all(func(q): return (q as Vector2).distance_to(Vector2(p)) >= far): mid = p; break
		far -= 3.0
	if mid.x < 0: mid = _spot(c, 0, 0.5)
	if mid.x < 0: return
	var near: Array = ts.filter(func(p): return Vector2(p).distance_to(Vector2(mid)) <= 4.6 and _open(p, int(c.id), 0) and not used.has(p)); var set_ := [mid]; var band := {"pack": int(c.id) * 10 + bands(c), "up": _up(c)}; band.merge(more, true)
	for l in list:
		for k in int(l[1]):
			var p := mid
			if not (k == 0 and l == list[0]):
				for t in 30:
					if near.is_empty(): break
					p = near[r.randi() % near.size()]
					if set_.all(func(q): return Vector2(q).distance_to(Vector2(p)) >= 1.6): break
			set_.append(p); var f := {"sp": String(l[0]), "x": p.x, "y": p.y}; f.merge(band); c.folk.append(f)
func bands(c: Dictionary) -> int:
	var seen := {}; for f in c.folk: seen[int(f.get("pack", 0))] = 1
	return seen.size() + 1
static func reach(c: Dictionary) -> int:
	## How far out it lies: 0 the first caverns anybody finds, 1 farther, 2 the far ones. How many live in it goes by this. (Test 2: the player's first cavern had eight in it, all at
	## once: now one to three round home, two to four farther out, three to six by the edge, and in bands that do not all come together.)
	return 0 if float(c.d) < 66.0 else (1 if float(c.d) < 100.0 else 2)
func _up(c: Dictionary) -> int: return clampi(int(float(c.d) / 38.0), 0, 4)      # how much more dangerous it is out here than by the basement

const LITTER := ["bones", "skull", "mushrooms", "stalag_earth"]
# ------------------------------------------------------------------ each kind of cavern
func _cellar(c: Dictionary) -> void:
	var x := DigGen.MID.x; var y := DigGen.MID.y
	for q in [["torch", -4, -4], ["torch", 2, -4], ["barrel", -7, -4], ["barrel", -6, -4], ["crate", -7, -3], ["d_sacks", 6, -4], ["crate", 7, -3], ["lantern_post", -7, 3], ["bench_log", 5, 2]]: _put(c, String(q[0]), Vector2i(x + int(q[1]), y + int(q[2])))
	_thing(c, "stairs", Vector2i(x, y - 5)); _thing(c, "lift", Vector2i(x + 4, y - 5))

func _garden(c: Dictionary) -> void:
	## Daylight comes down through a hole in the roof, and things grow in it: the ink plants, long grass for paper, and somebody shy who lives here.
	c["shaft"] = 1.0; var big: bool = (c.tiles as Array).size() > 90
	if big: _put(c, ["tree_oak0", "tree_blossom0", "tree_oak1"][r.randi() % 3], _spot(c, 2, 3.0, Vector2(0.0, 0.5)), 3.0)
	var inks := ["pig_woad", "pig_marigold", "bush_berry"]; var first := r.randi() % 3
	_some(c, [inks[first]], 3 + (2 if big else 0), 1, 1.6); _some(c, [inks[(first + 1 + r.randi() % 2) % 3]], 2 + (1 if big else 0), 1, 1.6)
	_some(c, ["clump_meadow_grass"], 3 + (2 if big else 0), 1, 2.2); _some(c, ["clump_meadow_daisy", "clump_meadow_gold", "clump_meadow_poppy", "clump_meadow_corn"], 3 + (2 if big else 0), 1, 2.4)
	for k in 2 if big else 1: _who(c, ["meadow_hopper", "clover_stag", "bramble_hen", "honey_beetle", "burrow_fox", "dew_slime"][r.randi() % 6], 1)

func _pond(c: Dictionary) -> void:
	c["shaft"] = 1.35; var m := Vector2(c.at)                              # still water in the middle, reeds along it, and the biggest garden of all round it
	for p in c.tiles:
		var e := Vector2((p.x + 0.5 - m.x) / (float(c.r.x) * 0.42), (p.y + 0.5 - m.y) / (float(c.r.y) * 0.40)).length()
		if e < 1.0: d.gen.floor_[p.y * Dig.W + p.x] = DigGen.F_WATER; used[p] = 0.8
	for k in 5: _put(c, ["reeds", "reeds_rush", "reeds_tall"][k % 3], _spot(c, 0, 1.0, Vector2(0.40, 0.62)), 1.0)
	_some(c, ["pig_woad"], 4, 1, 1.6, Vector2(0.5, 1.0)); _some(c, ["pig_marigold"], 3, 1, 1.6, Vector2(0.5, 1.0)); _some(c, ["bush_berry"], 3, 1, 1.8, Vector2(0.5, 1.0)); _some(c, ["clump_meadow_grass", "clump_meadow_daisy"], 6, 1, 2.0, Vector2(0.5, 1.0)); _put(c, "tree_willow0", _spot(c, 1, 3.0, Vector2(0.55, 0.8)), 3.0)
	_who(c, "clover_stag", 1); _who(c, "dew_slime", 2)

func _spring(c: Dictionary) -> void:
	c["shaft"] = 0.7; _thing(c, "spring", _spot(c, 1, 1.0, Vector2(0.0, 0.3))); _some(c, ["clump_meadow_daisy", "clump_forest_fern", "clump_meadow_corn"], 3, 1, 2.2); _some(c, ["glowshrooms"], 2, 0, 1.6)

func _nest(c: Dictionary) -> void:
	_some(c, ["glowshrooms", "mushrooms"], 2, 0, 1.6); _some(c, ["bones", "skull"], 2, 0, 1.6)
	_band(c, [["gloom_slime", 2 + reach(c)]])
	if (c.tiles as Array).size() > 45 and r.randf() < 0.6: _thing(c, "chest", _spot(c, 1), {"rank": 1 + (1 if _up(c) >= 2 else 0)})

func _hall(c: Dictionary) -> void:
	## Before the Slime King's gate. 2.1.4: his guards have a look of their own, a helm and a shield ("they need to look different from the slime king model").
	_thing(c, "gate", d.gen.caves[1].gate); _by_wall(c, ["torch"], 4, 3.0); _some(c, ["bones", "skull", "skull_heap"], 6, 0, 1.5); _band(c, [["gloom_slime", 3]], {"art": "heirs/guard", "up": 2})

func _king(c: Dictionary) -> void:
	for q in [[-0.5, -0.80], [0.5, -0.80], [-0.86, -0.42], [0.86, -0.42], [-0.93, 0.22], [0.93, 0.22], [-0.66, 0.70], [0.66, 0.70]]: _put(c, "brazier", Vector2i(int(c.at.x + float(q[0]) * float(c.r.x)), int(c.at.y + float(q[1]) * float(c.r.y))))
	for k in 12:
		var a := r.randf() * TAU; _put(c, ["bones", "skull", "skull_heap", "bone_pile"][r.randi() % 4], Vector2i(int(c.at.x + cos(a) * float(c.r.x) * 0.9), int(c.at.y + sin(a) * float(c.r.y) * 0.86)))

func _lode(c: Dictionary) -> void:
	var big: bool = (c.tiles as Array).size() > 60; _put(c, "ore_iron_big" if r.randf() < 0.6 else "ore_coal_big", _spot(c, 2, 3.5), 3.5)
	if big: _put(c, "ore_coal_big" if r.randf() < 0.6 else "ore_iron_big", _spot(c, 2, 4.0), 3.5)
	_some(c, ["ore_iron", "ore_iron", "pig_coal"], 2 + (1 if big else 0), 1, 2.2); _some(c, ["stalag_stone", "rock_cave"], 3, 0, 1.8)
	if float(c.d) > 60.0 and r.randf() < 0.5: _put(c, "vein_gilt", _spot(c, 1, 2.0))
	var t := reach(c); var luck := r.randf()
	if luck < 0.4 or t == 2: _band(c, [["ore_crawler", 1]])
	if luck > 0.6 or t == 2: _band(c, [["cave_bat", 1 + t / 2]])

func _cave(c: Dictionary) -> void:
	var big: bool = (c.tiles as Array).size() > 110
	_some(c, ["stalag_earth", "stalag_earth", "stalag_stone", "rock_cave"], 3 + (4 if big else 0), 1, 2.4); _some(c, ["mushrooms", "glowshrooms", "bones", "skull", "mushrooms"], 3 + (3 if big else 0), 0, 1.6); _by_wall(c, ["hanging_roots"], 1 + int(big), 3.0)
	if r.randf() < 0.5: _some(c, ["barrel", "crate", "urn"], 1 + r.randi() % 2, 0, 1.4)
	var t := reach(c); var luck := r.randf(); var n := 1 + (1 if t > 0 else 0) + int(big and t == 2)
	if luck < 0.40: _band(c, [["cave_bat", n]])
	elif luck < 0.68: _band(c, [[["blind_newt", "stalag_crab", "ore_crawler"][r.randi() % 3], maxi(1, n - 1)]])
	elif big: _band(c, [["foe_poacher", 1 + int(t == 2)], ["foe_snarer", int(t > 0)]])
	if r.randf() < 0.28: _thing(c, "chest", _spot(c, 0, 1.5, Vector2(0.4, 9.0)), {"rank": 1})

func _cavern(c: Dictionary) -> void:
	## One of the few great caverns: tall stones standing about in it, a little of everything growing along its foot, bats under the roof, and somebody who camps there.
	_some(c, ["stalag_earth", "stalag_stone", "rock_cave"], 11, 1, 3.0, Vector2(0.25, 1.1)); _by_wall(c, ["hanging_roots"], 4, 4.0); _some(c, ["mushrooms", "glowshrooms", "glowshrooms"], 7, 0, 2.2); _some(c, ["bones", "skull"], 4, 0, 1.6); _some(c, ["ore_iron", "pig_coal"], 3, 1, 3.0)
	var t := reach(c); _band(c, [["foe_poacher", 1 + int(t == 2)], ["foe_snarer", int(t > 0)]]); _band(c, [["cave_bat", 2]])
	if t == 2: _band(c, [["tunnel_worm" if r.randf() < 0.5 else ["blind_newt", "stalag_crab", "ore_crawler"][r.randi() % 3], 1]])
	_thing(c, "chest", _spot(c, 1, 2.0, Vector2(0.5, 9.0)), {"rank": 2}); _thing(c, "card", _spot(c, 0, 1.5))

func _den(c: Dictionary) -> void:
	## Something fierce sleeps here, on a heap of what it has dragged in.
	_some(c, ["bones", "bone_pile", "skull", "skull_heap", "bones"], 6, 0, 1.5); _some(c, ["stalag_earth"], 2, 1, 2.0); _by_wall(c, ["hanging_roots"], 1, 3.0)
	if reach(c) == 0: _band(c, [[["stalag_crab", "blind_newt"][r.randi() % 2], 1]])      # (close to home nothing worse than one crab: a mauler or a worm is more than somebody with a first sword can fight)
	elif r.randf() < 0.55: _band(c, [["foe_mauler", 1], ["foe_poacher", int(reach(c) == 2)]])
	else: _band(c, [["tunnel_worm", 1]])
	_thing(c, "chest", _spot(c, 1, 1.5), {"rank": 2})

func _cache(c: Dictionary) -> void:
	_thing(c, "chest", _spot(c, 0, 0.5, Vector2(0.0, 0.6)), {"rank": 1 + int(float(c.d) > 85.0)}); _some(c, ["bones", "skull", "urn", "pots"], 1 + r.randi() % 2, 0, 1.2)

func _wagon(c: Dictionary) -> void:
	## A card seller's wagon that came through the roof a long time ago, with his stock still in it.
	_put(c, "wagon", _spot(c, 2, 3.0, Vector2(0.0, 0.45)), 3.0); _some(c, ["crate", "barrel", "crate"], 4, 0, 1.4); _some(c, ["bones", "skull"], 1, 0, 1.4); _put(c, "lantern_post", _spot(c, 0, 1.6))
	for k in 5: _thing(c, "card", _spot(c, 0, 1.3))
	_thing(c, "chest", _spot(c, 0, 1.5), {"rank": 1})

func _mine(c: Dictionary) -> void:
	## Somebody dug here before you. Their lamps have oil in them still.
	_put(c, "winch", _spot(c, 1, 3.0, Vector2(0.0, 0.5)), 3.0); _some(c, ["minecart"], 1, 1, 2.0); _some(c, ["spoil_heap"], 2, 1, 2.5); _some(c, ["ore_iron_big"], 1, 2, 3.5); _some(c, ["ore_iron", "pig_coal"], 3, 1, 2.0); _some(c, ["lantern_post"], 3, 0, 3.0); _some(c, ["crate", "barrel"], 4, 0, 1.3); _by_wall(c, ["d_scaffold"], 1, 3.0)
	for k in 2: _thing(c, "card", _spot(c, 0, 1.5))
	_thing(c, "chest", _spot(c, 0, 1.5), {"rank": 2}); _band(c, [["cave_bat", 2]])

func _shrine(c: Dictionary) -> void:
	_thing(c, "statue", _spot(c, 1, 1.0, Vector2(0.0, 0.25))); _some(c, ["standing_stone", "menhir0", "menhir1"], 4, 1, 2.6, Vector2(0.5, 1.0)); _some(c, ["glowshrooms", "clump_fungal_glow"], 5, 0, 1.8)

func _tunnel(c: Dictionary) -> void:
	if (c.tiles as Array).size() > 50: _some(c, ["mushrooms", "glowshrooms", "bones"], 2, 0, 3.0)
	if r.randf() < 0.3: _who(c, "cave_bat", 1, _up(c), 0)

func _camp(c: Dictionary) -> void:
	## The Hedge Goblins have dug themselves in: a fire in the middle, tents round it, their stores and what they have taken behind, and a chest with a lock.
	var k := int(c.get("rank", 1)); var m := Vector2i(c.at)
	_put(c, "bonfire", m, 2.6); _put(c, "totem_meadow", _spot(c, 1, 2.6, Vector2(0.25, 0.5)), 2.0)
	_some(c, ["tent_meadow"], 2 + k, 1, 3.6, Vector2(0.45, 0.95)); _some(c, ["rack_meadow", "spit_meadow", "hide_line"], 1 + k, 1, 3.0, Vector2(0.4, 0.95)); _some(c, ["goblin_flag", "banner_meadow"], 1 + k, 0, 2.4, Vector2(0.4, 1.0)); _by_wall(c, ["crate_stack", "loot_pile", "barrel_stack"], 1 + k, 3.0)
	_some(c, ["barrel", "crate", "urn"], 3 + 2 * k, 0, 1.3, Vector2(0.4, 1.1)); _by_wall(c, ["torch"], 3 + k, 3.4); _some(c, ["cage_beast"], k - 1, 1, 3.0, Vector2(0.4, 0.95))
	var up: int = [0, 0, 2, 3][k]                                     # two round the edge of it who can be met by themselves, and the captain with the rest: four, five or seven in all
	_band(c, [["foe_poacher", 1], ["foe_snarer", int(k > 1)]], {"camp": k, "up": up}); _band(c, [["foe_poacher", k - 1 + int(k == 1)], ["foe_snarer", int(k != 2)]], {"camp": k, "up": up})
	if k > 1: _band(c, [["foe_mauler", 1]], {"camp": k, "up": up})
	_who(c, "foe_poacher_captain", 1, up + (1 if k > 1 else 0), 1, {"pack": int(c.id) * 10 + 9, "camp": k, "chief": true})
	_thing(c, "war", _spot(c, 1, 2.0, Vector2(0.35, 0.8)), {"rank": 2 + k, "camp": k})

# ------------------------------------------------------------------ the layers under the first one, and what came to the first later: the same kinds of places, furnished out of DigThemes
func _any(k: String) -> String: var l: Array = th[k]; return "" if l.is_empty() else String(l[r.randi() % l.size()])
func _foe(i: int) -> String: return String(th.foes[i])
func _big(c: Dictionary) -> bool: return (c.tiles as Array).size() > 100
func _lit(c: Dictionary, n: int, gap := 5.0) -> void: _by_wall(c, [String(th.lamp_prop) if DB.props.has(String(th.lamp_prop)) else "torch"], n, gap)
func _glow(c: Dictionary, k: float) -> void:
	## Light in a cavern: daylight through the roof in the upper layers; farther down the plants and stones shine by themselves.
	if d.gen.lv <= 2: c["shaft"] = k
	else: c["glow"] = k
func _beasts(c: Dictionary, n: int) -> void:
	var t := reach(c); var l := r.randf()
	if l < 0.42: _band(c, [[_any("crawl"), n]])
	elif l < 0.74: _band(c, [[_any("prowl"), maxi(1, n - 1)]])
	else: _band(c, [[_foe([0, 0, 4, 3][r.randi() % 4]), maxi(1, n - 1)]])
	if t == 2 and _big(c) and r.randf() < 0.5: _band(c, [[_any("crawl"), 1 + r.randi() % 2]])

func t_landing(c: Dictionary) -> void:
	## Where the lift stops: a square room dug by hand, with a hatch to the shop's stock.
	var x := DigGen.MID.x; var y := DigGen.MID.y; var lamp := String(th.lamp_prop)
	if d.gen.lv >= DigThemes.LAST:                                     # the bottom: the way north goes through the middle, so the lift stands beside it
		for q in [["torch", -3, -4], ["brazier", -7, 3], ["brazier", 7, 3], ["bench_log", -5, 2]]: _put(c, String(q[0]), Vector2i(x + int(q[1]), y + int(q[2])))
		_thing(c, "lift", Vector2i(x + 5, y - 5)); _thing(c, "hatch", Vector2i(x - 6, y - 4)); return
	for q in [["torch", -5, -4], ["torch", 5, -4], ["barrel", -7, -4], ["crate", 7, -4], ["crate", 7, -3], [lamp, -7, 3], [lamp, 7, 3], ["bench_log", 5, 2]]: _put(c, String(q[0]), Vector2i(x + int(q[1]), y + int(q[2])))
	_thing(c, "lift", Vector2i(x, y - 5)); _thing(c, "hatch", Vector2i(x - 3, y - 4)); if d.gen.lv > 0: _thing(c, "note", Vector2i(x + 3, y - 4))
func t_garden(c: Dictionary) -> void:
	var big: bool = (c.tiles as Array).size() > 90; _glow(c, 1.0)
	if big: _put(c, _any("trees"), _spot(c, 2, 3.0, Vector2(0.0, 0.5)), 3.0); if (c.tiles as Array).size() > 150: _put(c, _any("trees"), _spot(c, 2, 3.4), 3.0)
	var inks: Array = th.inks; var first := r.randi() % inks.size()
	_some(c, [inks[first]], 3 + (2 if big else 0), 1, 1.6); _some(c, [inks[(first + 1 + r.randi() % (inks.size() - 1)) % inks.size()]], 2 + int(big), 1, 1.6)
	_some(c, th.fiber, 3 + (2 if big else 0), 1, 2.2); _some(c, th.small if not (th.small as Array).is_empty() else th.fiber, 3 + (2 if big else 0), 1, 2.4); _some(c, th.crops, 3 + 2 * int(big), 1, 2.0)
	for k in 2 if big else 1: _who(c, _any("shy"), 1)
func t_pond(c: Dictionary) -> void:
	_glow(c, 1.35); _liquid(c, {"volcanic": DigGen.F_LAVA, "tundra": DigGen.F_ICE, "steppe": DigGen.F_WATER}.get(z, DigGen.F_WATER), 0.42)
	_some(c, th.inks, 7, 1, 1.6, Vector2(0.5, 1.0)); _some(c, th.fiber, 5, 1, 2.0, Vector2(0.5, 1.0)); _some(c, th.crops, 7, 1, 1.8, Vector2(0.45, 1.0)); _put(c, _any("trees"), _spot(c, 1, 3.0, Vector2(0.55, 0.85)), 3.0); _some(c, th.big, 1, 1, 3.0, Vector2(0.55, 0.9)); _who(c, _any("shy"), 2)
func _liquid(c: Dictionary, f: int, k: float) -> void:
	var m := Vector2(c.at)
	for p in c.tiles:
		if Vector2((p.x + 0.5 - m.x) / (float(c.r.x) * k), (p.y + 0.5 - m.y) / (float(c.r.y) * k)).length() < 1.0: d.gen.floor_[p.y * Dig.W + p.x] = f; used[p] = 0.8
func _dry(c: Dictionary) -> void:
	## Nothing is set down on what flows here.
	for p in c.tiles: if int(d.gen.floor_[p.y * Dig.W + p.x]) >= DigGen.F_WATER and int(d.gen.floor_[p.y * Dig.W + p.x]) <= DigGen.F_ICE: used[p] = 0.7
func t_pool(c: Dictionary) -> void:
	_dry(c); _some(c, th.fiber, 3, 0, 1.6); _some(c, th.small if not (th.small as Array).is_empty() else th.litter, 2, 0, 1.8); _some(c, th.stal, 2, 0, 2.2)
	if String(c.get("liquid", "")) in ["water", "mud"] and r.randf() < 0.6: _band(c, [[_any("prowl") if reach(c) > 0 else _any("shy"), 1]])
	if r.randf() < 0.35: _thing(c, "chest", _spot(c, 0, 1.5, Vector2(0.5, 9.0)), {"rank": 1})
func t_river(c: Dictionary) -> void:
	_dry(c); _some(c, th.fiber, 4, 0, 2.6); _some(c, th.stal, 3, 0, 3.0); _some(c, th.litter, 3, 0, 2.6); if r.randf() < 0.4: _some(c, th.inks, 2, 0, 2.0)
	var l := r.randf(); if l < 0.35: _band(c, [[_any("crawl"), 1 + int(reach(c) > 0)]])
	elif l < 0.55: _band(c, [[_foe(4), 1]])
	if r.randf() < 0.16: _thing(c, "chest", _spot(c, 0, 1.5), {"rank": 1 + int(reach(c) == 2)})
func t_spring(c: Dictionary) -> void:
	_glow(c, 0.8); _thing(c, "spring", _spot(c, 1, 1.0, Vector2(0.0, 0.3))); _some(c, th.fiber, 2, 1, 2.2); _some(c, ["glowshrooms"], 2, 0, 1.6); _some(c, th.stal, 1, 0, 2.0)
func t_nest(c: Dictionary) -> void:
	_some(c, th.litter, 3, 0, 1.6); _some(c, ["glowshrooms", "mushrooms"], 1, 0, 1.6); _band(c, [[_any("crawl"), 2 + int(reach(c) > 0)]])
	if (c.tiles as Array).size() > 45 and r.randf() < 0.6: _thing(c, "chest", _spot(c, 1), {"rank": 1 + int(_up(c) >= 2)})
func t_hall(c: Dictionary) -> void:
	_thing(c, "gate", d.gen.caves[1].gate); _lit(c, 4, 3.0); _some(c, th.litter, 6, 0, 1.5); _some(c, th.yard, 1, 0, 2.5); _band(c, [[_foe(0), 2], [_foe(1), 1]], {"up": 2})
func t_king(c: Dictionary) -> void:
	c["boss"] = z + "_3"
	for q in [[-0.5, -0.80], [0.5, -0.80], [-0.86, -0.42], [0.86, -0.42], [-0.93, 0.22], [0.93, 0.22], [-0.66, 0.70], [0.66, 0.70]]: _put(c, "brazier", Vector2i(int(c.at.x + float(q[0]) * float(c.r.x)), int(c.at.y + float(q[1]) * float(c.r.y))))
	for k in 12: var a := r.randf() * TAU; _put(c, _any("litter"), Vector2i(int(c.at.x + cos(a) * float(c.r.x) * 0.9), int(c.at.y + sin(a) * float(c.r.y) * 0.86)))
func t_aisle(c: Dictionary) -> void:
	c["boss"] = ""; for k in 6: for s in [-3, 3]: _put(c, "d_column" if k % 2 == 0 else "brazier", Vector2i(DigGen.MID.x + s, DigGen.MID.y - 9 - k * 6))
func t_lair(c: Dictionary) -> void:
	## The ground of the layer's great beast: open in the middle, what it has dragged in along the walls.
	c["boss"] = z + "_2"; var rim := Vector2(0.86, 1.2)
	_some(c, ["bones", "bone_pile", "skull", "skull_heap"], 9, 0, 1.8, rim); _some(c, th.big, 4, 0, 3.0, Vector2(0.92, 1.2)); _some(c, th.stal, 5, 0, 2.4, rim); _some(c, th.fiber, 4, 0, 2.0, rim); _lit(c, 0)
	_thing(c, "chest", _spot(c, 0, 2.0, rim), {"rank": 4, "after": z + "_2"}); _thing(c, "card", _spot(c, 0, 1.5, rim)); _thing(c, "card", _spot(c, 0, 1.5, rim))
func t_chief(c: Dictionary) -> void:
	## The great camp: tents and stores all round, the middle left free for the fight.
	c["boss"] = z + "_1"; var rim := Vector2(0.80, 1.2)
	_some(c, ["tent_" + z], 5, 0, 3.4, rim); _some(c, ["totem_" + z], 2, 0, 3.0, rim); _some(c, ["banner_" + z], 3, 0, 2.6, rim); _some(c, ["rack_" + z, "spit_" + z], 3, 0, 2.8, rim); _some(c, th.yard, 4, 0, 2.6, rim); _by_wall(c, ["crate_stack", "loot_pile", "barrel_stack"], 3, 3.0); _some(c, ["barrel", "crate", "urn"], 6, 0, 1.3, rim); _by_wall(c, ["torch"], 7, 3.4)
	_thing(c, "chest", _spot(c, 0, 2.0, rim), {"rank": 5, "after": z + "_1"})
func t_camp(c: Dictionary) -> void:
	var k := int(c.get("rank", 1)); var m := Vector2i(c.at)
	_put(c, "bonfire", m, 2.6); _put(c, "totem_" + z, _spot(c, 1, 2.6, Vector2(0.25, 0.5)), 2.0)
	_some(c, ["tent_" + z], 2 + k, 1, 3.6, Vector2(0.45, 0.95)); _some(c, ["rack_" + z, "spit_" + z, "hide_line"], 1 + k, 1, 3.0, Vector2(0.4, 0.95)); _some(c, ["banner_" + z], 1 + k, 0, 2.4, Vector2(0.4, 1.0)); _by_wall(c, ["crate_stack", "loot_pile", "barrel_stack"], 1 + k, 3.0)
	_some(c, th.yard, 1 + k, 0, 2.6, Vector2(0.4, 1.1)); _some(c, ["barrel", "crate", "urn"], 2 + 2 * k, 0, 1.3, Vector2(0.4, 1.1)); _by_wall(c, ["torch"], 3 + k, 3.4); _some(c, ["cage_beast"], k - 1, 1, 3.0, Vector2(0.4, 0.95))
	var up: int = [0, 0, 1, 2][k]
	_band(c, [[_foe(0), 1], [_foe(1), int(k > 1)]], {"camp": k, "up": up}); _band(c, [[_foe(0), k - 1 + int(k == 1)], [_foe(1), int(k != 2)]], {"camp": k, "up": up})
	if k > 1: _band(c, [[_foe(3), 1]], {"camp": k, "up": up})
	_who(c, _foe(2), 1, up + int(k > 1), 1, {"pack": int(c.id) * 10 + 9, "camp": k, "chief": true}); _thing(c, "war", _spot(c, 1, 2.0, Vector2(0.35, 0.8)), {"rank": 2 + k, "camp": k})
func t_lode(c: Dictionary) -> void:
	var big: bool = (c.tiles as Array).size() > 60; var ore: String = ["ore_iron", "ore_iron", "ore_iron", "ore_coal", "ore_coal", "ore_coal", "ore_mithril", "ore_mithril", "ore_mithril", "ore_adamant", "ore_adamant", "ore_adamant", "ore_adamant"][d.gen.lv]; var other: String = "ore_salt" if z in ["coast", "desert", "tundra"] else ("pig_coal" if d.gen.lv < 6 else "crystal_c")
	_put(c, ore + "_big", _spot(c, 2, 3.5), 3.5)
	if big: _put(c, ore + "_big" if r.randf() < 0.5 else "ore_coal_big", _spot(c, 2, 4.0), 3.5)
	_some(c, [ore, ore, other], 2 + int(big), 1, 2.2); _some(c, th.stal, 3, 0, 1.8)
	if float(c.d) > 60.0 and r.randf() < 0.5: _put(c, ["vein_gilt", "vein_gilt", "vein_gilt", "vein_prism", "vein_prism", "vein_prism", "vein_moon", "vein_moon", "vein_moon", "vein_star", "vein_star", "vein_star", "vein_star"][d.gen.lv], _spot(c, 1, 2.0))
	if r.randf() < 0.55 or reach(c) == 2: _band(c, [[_any("crawl"), 1 + reach(c) / 2]])
func t_cave(c: Dictionary) -> void:
	var big := _big(c); _some(c, th.stal, 3 + (4 if big else 0), 1, 2.4); _some(c, th.litter, 3 + (3 if big else 0), 0, 1.6); _by_wall(c, ["hanging_roots"] if d.gen.lv < 3 else th.stal, 1 + int(big), 3.0); if r.randf() < 0.4: _some(c, th.fiber, 2, 0, 1.8)
	if r.randf() < 0.35: _some(c, ["barrel", "crate", "urn"], 1 + r.randi() % 2, 0, 1.4)
	var t := reach(c); if r.randf() < 0.80: _beasts(c, 1 + int(t > 0) + int(big and t == 2))
	if r.randf() < 0.28: _thing(c, "chest", _spot(c, 0, 1.5, Vector2(0.4, 9.0)), {"rank": 1})
func t_cavern(c: Dictionary) -> void:
	_some(c, th.stal, 9, 1, 3.0, Vector2(0.25, 1.1)); _some(c, th.big, 3, 1, 3.6, Vector2(0.3, 1.1)); _some(c, th.litter, 7, 0, 2.2); _some(c, th.fiber, 4, 0, 2.4); _some(c, th.small if not (th.small as Array).is_empty() else th.litter, 4, 0, 2.4); _some(c, th.crops, 2, 0, 2.6)
	if z in ["forest", "fungal", "autumn", "tundra", "crystal", "coast"]: _some(c, th.trees, 4, 2, 4.0, Vector2(0.2, 0.95)); _glow(c, 1.3)
	var t := reach(c); _band(c, [[_foe(0), 1 + int(t == 2)], [_foe(1), int(t > 0)]]); _band(c, [[_any("crawl"), 2]])
	if t == 2: _band(c, [[_any("prowl") if r.randf() < 0.6 else String(th.worm), 1]])
	_thing(c, "chest", _spot(c, 1, 2.0, Vector2(0.5, 9.0)), {"rank": 2}); _thing(c, "card", _spot(c, 0, 1.5))
func t_den(c: Dictionary) -> void:
	_some(c, ["bones", "bone_pile", "skull", "skull_heap", "bones"], 6, 0, 1.5); _some(c, th.stal, 2, 1, 2.0)
	if reach(c) == 0: _band(c, [[_any("prowl"), 1]])
	elif r.randf() < 0.55: _band(c, [[_foe(3), 1], [_foe(0), int(reach(c) == 2)]])
	else: _band(c, [[String(th.worm), 1]])
	_thing(c, "chest", _spot(c, 1, 1.5), {"rank": 2})
func t_cache(c: Dictionary) -> void: _thing(c, "chest", _spot(c, 0, 0.5, Vector2(0.0, 0.6)), {"rank": 1 + int(float(c.d) > 85.0)}); _some(c, ["bones", "skull", "urn", "pots"], 1 + r.randi() % 2, 0, 1.2)
func t_wagon(c: Dictionary) -> void: _wagon(c)
func t_mine(c: Dictionary) -> void:
	var ore: String = "ore_iron" if d.gen.lv < 3 else ("ore_coal" if d.gen.lv < 6 else ("ore_mithril" if d.gen.lv < 9 else "ore_adamant"))
	_put(c, "winch", _spot(c, 1, 3.0, Vector2(0.0, 0.5)), 3.0); _some(c, ["minecart"], 1, 1, 2.0); _some(c, ["spoil_heap"], 2, 1, 2.5); _some(c, [ore + "_big"], 1, 2, 3.5); _some(c, [ore], 3, 1, 2.0); _some(c, ["lantern_post"], 3, 0, 3.0); _some(c, ["crate", "barrel"], 4, 0, 1.3); _by_wall(c, ["d_scaffold"], 1, 3.0)
	for k in 2: _thing(c, "card", _spot(c, 0, 1.5))
	_thing(c, "chest", _spot(c, 0, 1.5), {"rank": 2}); _band(c, [[_any("crawl"), 2]])
func t_shrine(c: Dictionary) -> void: _thing(c, "statue", _spot(c, 1, 1.0, Vector2(0.0, 0.25))); _some(c, ["standing_stone", "menhir0", "menhir1"], 4, 1, 2.6, Vector2(0.5, 1.0)); _some(c, ["glowshrooms", "clump_fungal_glow"], 5, 0, 1.8)
func t_tunnel(c: Dictionary) -> void:
	if (c.tiles as Array).size() > 50: _some(c, th.litter, 2, 0, 3.0)
	if r.randf() < 0.3: _who(c, _any("crawl"), 1, _up(c), 0)
func t_street(c: Dictionary) -> void:
	_lit(c, 3, 6.0); _some(c, th.litter, 4, 0, 2.4); _some(c, ["urn", "crate", "barrel"], 2, 0, 2.0); _band(c, [[_foe(0), 1 + int(reach(c) > 0)], [_foe(1), int(reach(c) == 2)]])
func t_room(c: Dictionary) -> void:
	## One room off a street: a store, a place to sleep, a tomb, somebody's papers, or what they kept their money in.
	var b: Rect2i = c.box; var top := b.position.y; for x in range(b.position.x, b.end.x): used[Vector2i(x, (c.door as Vector2i).y)] = 1.0
	var l := r.randf(); var t := reach(c)
	if l < 0.30:
		_some(c, ["crate", "barrel", "urn", "crate_stack", "barrel_stack"], 6, 0, 1.2)
		if r.randf() < 0.4: _thing(c, "chest", _spot(c, 0, 1.2), {"rank": 1})
	elif l < 0.52: _some(c, ["rack_" + z, "d_sacks", "in_bench", "in_stool"], 4, 0, 1.6); _put(c, "torch", Vector2i(b.position.x + 3, top)); _band(c, [[_foe(0), 1 + int(t > 0)], [_foe(1), int(t == 2)]])
	elif l < 0.70: for k in 3: _put(c, "barrow_slab" if DB.props.has("barrow_slab") else "grave0", Vector2i(b.position.x + 1 + k * 3, top + 2), 1.6)
	elif l < 0.86: _some(c, ["in_cardcase", "in_jars", "in_table_map", "urn"], 3, 0, 1.8); for k in 2: _thing(c, "card", _spot(c, 0, 1.2))
	else: _put(c, "brazier", Vector2i(b.position.x, top)); _put(c, "brazier", Vector2i(b.end.x - 1, top)); _thing(c, "chest", Vector2i(b.position.x + 4, top + 1), {"rank": 2 + int(t == 2)}); _band(c, [[_foe(3) if t > 0 else _foe(0), 1]])
	if l >= 0.52 and l < 0.70: _some(c, ["skull", "bones", "urn"], 3, 0, 1.2); _thing(c, "chest", _spot(c, 0, 1.0), {"rank": 2, "cursed": r.randf() < 0.5})
func t_cistern(c: Dictionary) -> void: c["flood"] = "water"; _some(c, ["shell", "shell", "driftwood"], 4, 0, 1.3); if r.randf() < 0.55: _thing(c, "chest", _spot(c, 0, 1.0, Vector2(0.0, 0.7)), {"rank": 1 + int(reach(c) > 0)})
func t_gasroom(c: Dictionary) -> void: c["flood"] = "gas"; _some(c, ["mushrooms", "clump_swamp_cap", "bones"], 3, 0, 1.3); if r.randf() < 0.55: _thing(c, "chest", _spot(c, 0, 1.0, Vector2(0.0, 0.7)), {"rank": 1 + int(reach(c) > 0)})
func t_lavaroom(c: Dictionary) -> void: c["flood"] = "lava"; _some(c, ["rock_obsidian", "rock_cinder"], 2, 0, 1.6); if r.randf() < 0.55: _thing(c, "gem", _spot(c, 0, 1.0, Vector2(0.0, 0.7)), {"g": 3})
func t_spores(c: Dictionary) -> void:
	## A garden of great mushrooms nobody can stay in for long, until the one that makes the spores is cut down.
	c["cloud"] = true; _glow(c, 1.2); _put(c, "yd_fungal_spores" if DB.props.has("yd_fungal_spores") else "glowshrooms", _spot(c, 1, 2.0, Vector2(0.0, 0.3)), 2.4); c["mother"] = c.props[-1] if not (c.props as Array).is_empty() else []
	_some(c, th.trees, 3, 1, 3.4, Vector2(0.3, 1.0)); _some(c, th.crops, 5, 0, 1.6); _some(c, th.inks, 4, 1, 1.8); _some(c, th.small, 5, 0, 1.6); _thing(c, "chest", _spot(c, 0, 1.5, Vector2(0.4, 9.0)), {"rank": 2}); _thing(c, "gem", _spot(c, 0, 1.2, Vector2(0.4, 9.0)), {"g": 2}); _band(c, [[_foe(4), 1 + int(reach(c) == 2)]])
func t_spark(c: Dictionary) -> void:
	## Charged crystals, and lightning going from one to the next.
	c["sparks"] = []
	for k in 5 + int(_big(c)) * 2:
		var p := _spot(c, 1, 4.0); if p.x >= 0 and _put(c, "crystal_c" if k % 2 == 0 else "crystal_p", p, 3.6): c.sparks.append(p)
	_some(c, th.small, 3, 0, 1.8); _thing(c, "gem", _spot(c, 0, 1.2, Vector2(0.0, 0.6)), {"g": 3 if r.randf() < 0.5 else 2}); if r.randf() < 0.6: _thing(c, "chest", _spot(c, 0, 1.4), {"rank": 2})
func t_geode(c: Dictionary) -> void:
	_some(c, ["crystal_c", "crystal_p"] if d.gen.lv > 2 else ["crystal_p", "stalag_glim"], 3, 0, 1.4, Vector2(0.4, 9.0)); _thing(c, "gem", _spot(c, 0, 0.8, Vector2(0.0, 0.5)), {"g": 3 if r.randf() < (0.35 + 0.03 * d.gen.lv) else 2})
func t_cursed(c: Dictionary) -> void:
	## A chest nobody has touched for a long time, and a good reason why.
	_thing(c, "chest", Vector2i(c.at), {"rank": 4, "cursed": true}); for k in 6: var a := k * TAU / 6.0; _put(c, "sconce_skull" if false else "brazier" if k % 3 == 0 else "skull_pole", Vector2i(int(c.at.x + cos(a) * 3.6), int(c.at.y + sin(a) * 2.8)), 1.0)
	_some(c, ["bones", "skull", "skull_heap"], 6, 0, 1.2, Vector2(0.4, 9.0))
func t_vault(c: Dictionary) -> void:
	var m := Vector2i(c.at)
	for q in [[-3, -3, 3], [0, -3, 4], [3, -3, 3]]: _thing(c, "chest", m + Vector2i(int(q[0]), int(q[1]) + 1), {"rank": int(q[2])})
	for q in [["brazier", -4, 1], ["brazier", 3, 1], ["loot_pile", -4, -3], ["urn", 2, 2], ["urn", -2, 2]]: _put(c, String(q[0]), m + Vector2i(int(q[1]), int(q[2])))
func t_hermit(c: Dictionary) -> void:
	_put(c, "campfire", Vector2i(c.at) + Vector2i(-2, 1), 1.6); _thing(c, "player", Vector2i(c.at) + Vector2i(1, 0)); _put(c, "bench_log", Vector2i(c.at) + Vector2i(-2, -1)); _some(c, ["d_tent"], 1, 1, 2.4); _some(c, ["crate", "d_sacks", "barrel"], 3, 0, 1.4, Vector2(0.4, 9.0)); _lit(c, 1)
func t_trader(c: Dictionary) -> void:
	_put(c, "wagon", Vector2i(c.at) + Vector2i(-3, -1), 2.6); _thing(c, "trader", Vector2i(c.at) + Vector2i(1, 0)); _put(c, "lantern_post", Vector2i(c.at) + Vector2i(3, 1)); _put(c, "lantern_post", Vector2i(c.at) + Vector2i(-5, 1)); _some(c, ["crate", "crate_stack", "barrel", "d_sacks", "urn"], 6, 0, 1.4, Vector2(0.4, 9.0)); _put(c, "campfire", Vector2i(c.at) + Vector2i(0, 3), 1.4)
func t_miner(c: Dictionary) -> void:
	_thing(c, "miner", Vector2i(c.at)); _some(c, ["rock_cave", "spoil_heap", "rock_cave"], 4, 0, 1.4); _some(c, ["minecart", "crate"], 1, 0, 1.6); _put(c, "lantern_post", _spot(c, 0, 1.4)); DigRescue.beset(self, c)
func t_drill(c: Dictionary) -> void:
	## A lode too big for a pick: it takes an Ore Drill (DigMachines).
	_thing(c, "deeplode", Vector2i(c.at)); _some(c, th.stal, 3, 0, 1.8, Vector2(0.55, 9.0)); if reach(c) > 0: _band(c, [[_any("crawl"), 1 + reach(c) / 2]])
func t_scene(c: Dictionary) -> void:
	## One of the places somebody made by hand (data/scenes), standing in a cavern of its own.
	var all: Array = Scenes.of(z).filter(func(s): return int(s.get("clear", [8, 6])[0]) <= 11 and int(s.get("clear", [8, 6])[1]) <= 9 and not scenes_used.has(String(s.id)) and not (s.get("ground", []) as Array).any(func(g): return String(g[0]) == "water"))
	if all.is_empty(): _some(c, th.stal, 5, 1, 2.6); _some(c, th.small, 5, 0, 2.0); return
	var s: Dictionary = all[r.randi() % all.size()]; scenes_used[String(s.id)] = true; c["scene"] = String(s.id); _glow(c, 1.4); c["nudge"] = {}; var m := Vector2i(c.at)
	for q in s.get("props", []):
		var nm := String(q[2]).trim_suffix("!"); var p := m + Vector2i(int(q[0]), int(q[1]))
		if not _put(c, nm, p, 1.0): continue
		c.nudge[p] = [Vector2(float(q[3]), float(q[4])) if (q as Array).size() > 4 else Vector2.ZERO, (q as Array).size() > 5 and int(q[5]) == 1]
	for k in ["folk", "read"]: for f in s.get(k, []): used[m + Vector2i(int(round(float(f.at[0]))), int(round(float(f.at[1]))))] = 1.6
	if s.has("find"): var fa: Array = s.find.get("at", [0, 0]); used[m + Vector2i(int(round(float(fa[0]))), int(round(float(fa[1]))))] = 1.6
	_some(c, th.small if not (th.small as Array).is_empty() else th.fiber, 5, 0, 2.4, Vector2(0.75, 1.2)); _some(c, th.stal, 3, 0, 2.6, Vector2(0.85, 1.2)); _some(c, th.fiber, 3, 0, 2.4, Vector2(0.75, 1.2))
var scenes_used := {}
