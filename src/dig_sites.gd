class_name DigSites
extends RefCounted
## 2.4.0 ("i feel like there isnt enough hostile areas on the map ... areas that feel like mini dungeons or cities"): a town, a fort or a temple, some works and six outposts in every layer, each held
## by whoever lives there. How each lies and what stands in it is drawn in art_src/sites240.py (data/sites.json). Here they are given a place, cut into the rock and filled: after everything DigGen and
## DigRooms draw lots for, and with dice of their own, so a layer somebody knows stays as it is. Where they lie is chosen once, clear of whatever has been found, dug or built, and kept (st().sites).
## A cavern nobody has found may be in the way of one: then it lies somewhere else, with everything in it (st().moved), and so does what lay in the rock there. If there is no room left for it, it isn't
## there any more (kind "gone"), and its number and those of its things stay unused. The three old camps are built anew from plans of their own.
##   A site: {k: its number, kind, plan, name, at: its first tile, flip, ids: its caverns (a room of a fort is a cavern of its own), gate: where you come in, packs: [[cavern, which of its folk], ...]}
const WHERE := [["town", 60.0, 112.0], ["hold", 74.0, 124.0], ["works", 48.0, 104.0], ["post", 30.0, 60.0], ["post", 60.0, 98.0], ["post", 88.0, 130.0]]      # how far out each lies (DigGen.far)
const FIXED := ["cellar", "landing", "king", "hall", "chief", "lair", "aisle"]      # what stays where it is
const MOVES := ["scene", "hermit", "trader", "cursed", "miner", "drill", "shrine", "wagon", "mine", "pond", "spring", "vault", "garden", "lode", "geode"]      # what there are only a few of: nobody has found it, so it lies somewhere else then
const TRIES := ["cavern", "spores", "spark", "cistern", "gasroom", "lavaroom", "pool", "den", "nest", "cave", "cache"]      # and these do if there is room in the rock for them
const DEAR := {"cavern": [26.0, 1.4], "cache": [20.0, 1.0], "nest": [20.0, 1.0], "den": [20.0, 1.0], "cave": [16.0, 1.0], "street": [30.0, 2.6], "room": [30.0, 2.6], "spores": [16.0, 1.2], "spark": [16.0, 1.2], "gasroom": [12.0, 1.0], "pool": [12.0, 1.0], "tunnel": [6.0, 0.6], "river": [4.0, 0.6]}      # how much of a pity it is about each: [for the cavern, for every tile of it]
const SUFFIX := {"hut": "hut_", "round": "hut_round_", "hall": "hall_", "store": "store_", "tower": "tower_", "tent": "tent_", "pen": "pen_", "totem": "totem_", "banner": "banner_", "fence": "fence_", "fencev": "fencev_", "wall": "wall_", "wallv": "wallv_", "gatehouse": "gate_", "rack": "rack_", "spit": "spit_"}
const B := 4; const BW := DigGen.W / B; const BH := DigGen.H / B      # the ground is looked over in squares of four tiles
static var _all := {}
static func all() -> Dictionary:
	if _all.is_empty(): _all = DB._json("res://data/sites.json")
	return _all
static func skin(z: String) -> Dictionary: return all().skins.get(z, {})

var d: Dig; var g: DigGen; var r := RandomNumberGenerator.new(); var z := ""; var S := {}; var bad := PackedByteArray(); var soft := PackedFloat32Array(); var bads := PackedInt32Array(); var softs := PackedFloat32Array()
static func lay(dig: Dig) -> void:
	## Called as a layer is worked out (Dig.prepare), perhaps aside: nothing of the world is touched.
	dig.sites = []
	if dig.plain or dig.gen.lv >= DigThemes.LAST or not skin(dig.gen.z).has("town"): return
	var o := DigSites.new(); o.d = dig; o.g = dig.gen; o.z = dig.gen.z; o.S = skin(o.z); o.r.seed = hash([int(G.state.seed), "sites", 1, dig.gen.lv]); var s: Dictionary = Dig.st()
	if not s.has("sites"): o._choose(s)
	var up := {}
	for id in s.get("moved", {}): var c: Dictionary = o.g.caves[int(id) - 1]; up[id] = o._lift(c)
	for k in (s.sites as Array).size(): o._clear(k, s.sites[k])
	for id in up: o._drop(o.g.caves[int(id) - 1], up[id], Vector2i(int(s.moved[id][0]), int(s.moved[id][1])))
	for k in (s.sites as Array).size(): o._set_down(k, s.sites[k])
	o._after()

# ------------------------------------------------------------------ where each lies
func _mark(x: int, y: int) -> void: bad[(y / B) * BW + x / B] = 1
func _mark_box(q: Rect2i) -> void:
	for y in range(maxi(0, q.position.y / B), mini(BH, (q.end.y - 1) / B + 1)):
		for x in range(maxi(0, q.position.x / B), mini(BW, (q.end.x - 1) / B + 1)): bad[y * BW + x] = 1
func _choose(s: Dictionary) -> void:
	## s.sites: [[plan, x, y, turned round (1 or 0), the camp it takes the place of or 0], ...]; s.moved: {cavern: [so far across, so far down]}
	var out := []; var P: Dictionary = all().plans; bad.resize(BW * BH); bad.fill(0); soft.resize(BW * BH); soft.fill(0.0)
	for y in BH: for x in BW: if DigGen.far(x * B + 2, y * B + 2) > 137.0: bad[y * BW + x] = 1
	_mark_box(Rect2i(DigGen.MID - Vector2i(24, 20), Vector2i(48, 38)))
	for c in g.caves:
		var k := String(c.kind)
		if k in FIXED: var m: int = {"king": 7, "chief": 6, "lair": 6}.get(k, 3); _mark_box(Rect2i(Vector2i(c.at) - Vector2i(c.r) - Vector2i(m, m), Vector2i(c.r) * 2 + Vector2i(m, m) * 2))
		elif c.known or (k in ["street", "room"] and _quarter(c).any(func(o): return o.known)): for p in c.tiles: _mark_box(Rect2i(p - Vector2i(2, 2), Vector2i(5, 5)))
		elif k != "camp":                                             # (a camp nobody has found is built anew in any case)
			var dear: Array = [12.0, 1.0] if k in MOVES else DEAR.get(k, [12.0, 1.0]); var each: float = float(dear[1]) + float(dear[0]) / maxf(1.0, (c.tiles as Array).size())
			for p in c.tiles: soft[(p.y / B) * BW + p.x / B] += each
	var old := String(s.get("bits", ""))                              # whatever has been dug, and built
	if old != "":
		var b := Marshalls.base64_to_raw(old).decompress(Dig.W * Dig.H / 8, FileAccess.COMPRESSION_DEFLATE)
		for q in b.size(): if b[q] != 0: var t := q * 8; _mark_box(Rect2i(t % Dig.W - 2, t / Dig.W - 2, 12, 5))
	for nm in ["put", "beds", "floor", "rails", "fill"]: for i in (s.get(nm, {}) as Dictionary): _mark_box(Rect2i(int(i) % Dig.W - 2, int(i) / Dig.W - 2, 5, 5))
	for m in s.get("mach", []): _mark_box(Rect2i(int(m.x) - 3, int(m.y) - 3, 7, 7))
	var posts: Array = P.keys().filter(func(q): return String(q).begins_with("post_")); posts.sort(); var turn := g.lv
	var camps := g.caves.filter(func(c): return String(c.kind) == "camp" and not c.known and P.has("camp_%d" % clampi(int(c.get("rank", 1)), 1, 3))); var left := []; _sums()
	for c in camps:                                                   # the camps nobody has found yet are built anew, each where it is (the goals say where the first one is), before anything else
		var nm := "camp_%d" % clampi(int(c.get("rank", 1)), 1, 3); var size := Vector2i(int(P[nm].w), int(P[nm].h)); var home := Vector2i((c.at as Vector2).round()) - size / 2
		var at := Vector2i(-1, -1); var best := 1e9
		for dy in range(-20, 21, 2):
			for dx in range(-20, 21, 2):
				var n := _costs(home + Vector2i(dx, dy), size.x, size.y); var e := Vector2(dx, dy).length() * 12.0 + n
				if n >= 0.0 and e < best: best = e; at = home + Vector2i(dx, dy)
		if at.x >= 0: out.append([nm, at.x, at.y, r.randi() % 2, int(c.id)]); _mark_box(Rect2i(at, size).grow(3)); _sums()
		else: left.append(c)
	for w in WHERE:
		var nm := String(S.get("plan_" + String(w[0]), "")) if w[0] != "post" else ("" if posts.is_empty() else String(posts[turn % posts.size()]))
		if w[0] == "post": turn += 1
		if P.has(nm): _place(out, nm, float(w[1]), float(w[2]), 0)
	for c in left: _place(out, "camp_%d" % clampi(int(c.get("rank", 1)), 1, 3), maxf(30.0, float(c.d) - 16.0), float(c.d) + 16.0, int(c.id))      # or if there is no room there, about as far out
	s["sites"] = out; var moved := {}
	var in_way := func(c: Dictionary) -> bool: return out.any(func(q): return Rect2i(int(q[1]) - 2, int(q[2]) - 2, int(P[q[0]].w) + 4, int(P[q[0]].h) + 4).intersects(_box_of(c)))
	var late := g.caves.filter(func(c): return not c.known and (String(c.kind) in MOVES or String(c.kind) in TRIES) and in_way.call(c)); soft.fill(0.0)
	for c in g.caves:
		if c in late or c.known or String(c.kind) in FIXED: continue
		if String(c.kind) in MOVES: _mark_box(_box_of(c)); continue
		for p in c.tiles: soft[(p.y / B) * BW + p.x / B] = 1.0
	late.sort_custom(func(a, b): var ka: int = TRIES.find(String(a.kind)); var kb: int = TRIES.find(String(b.kind)); return ka < kb if ka != kb else int(a.id) < int(b.id))      # (what has to be somewhere comes first: it isn't in TRIES)
	for c in late:
		var box := _box_of(c).grow(1); var at := _free_rock(box.size, float(c.d))
		if at.x < 0 and String(c.kind) in MOVES: at = _room_for(box.size.x, box.size.y, maxf(26.0, float(c.d) - 25.0), minf(132.0, float(c.d) + 25.0), 0.0)
		if at.x >= 0: moved[str(int(c.id))] = [at.x - box.position.x, at.y - box.position.y]; _mark_box(Rect2i(at, box.size))
	s["moved"] = moved
func _free_rock(size: Vector2i, d_: float) -> Vector2i:
	## Somewhere about as far out with nothing in it but rock.
	for t in 480:
		var near := maxf(26.0, d_ - 22.0 - t * 0.2); var far_ := minf(134.0, d_ + 22.0 + t * 0.2); var at := Vector2i(g._at(r.randf() * TAU, sqrt(lerpf(near * near, far_ * far_, r.randf()))).round()) - size / 2; var ok := _inside(Rect2i(at, size))
		for y in range(at.y / B, (at.y + size.y - 1) / B + 1):
			if not ok: break
			for x in range(at.x / B, (at.x + size.x - 1) / B + 1):
				if bad[y * BW + x] != 0 or soft[y * BW + x] > 0.0: ok = false; break
		if ok: return at
	return Vector2i(-1, -1)
func _place(out: Array, nm: String, near: float, far_: float, camp: int) -> void:
	var size := Vector2i(int(all().plans[nm].w), int(all().plans[nm].h)); var at := _room_for(size.x, size.y, near, far_)
	if at.x < 0: return
	out.append([nm, at.x, at.y, r.randi() % 2, camp]); _mark_box(Rect2i(at, size).grow(3))
func _box_of(c: Dictionary) -> Rect2i:
	## Where a cavern lies, its wall with it if it is a strongroom.
	var q := Rect2i((c.tiles as Array)[0], Vector2i.ONE) if not (c.tiles as Array).is_empty() else Rect2i(Vector2i(c.at), Vector2i.ONE)
	for p in c.tiles: q = q.merge(Rect2i(p, Vector2i.ONE))
	return q.grow(2) if String(c.get("was", c.kind)) == "vault" else q
func _inside(q: Rect2i) -> bool: return [q.position, q.end, Vector2i(q.position.x, q.end.y), Vector2i(q.end.x, q.position.y)].all(func(p): return DigGen.far(p.x, p.y) < 141.0)
func _sums() -> void:
	## What lies in every corner of the ground, added up, so that what lies under a place can be told at once wherever it is tried.
	bads.resize((BW + 1) * (BH + 1)); softs.resize((BW + 1) * (BH + 1)); bads.fill(0); softs.fill(0.0)
	for y in BH:
		var n := 0; var v := 0.0; var j := (y + 1) * (BW + 1)
		for x in BW: n += bad[y * BW + x]; v += soft[y * BW + x]; bads[j + x + 1] = bads[j - BW + x] + n; softs[j + x + 1] = softs[j - BW + x] + v
func _costs(at: Vector2i, w: int, h: int) -> float:
	## How much lies there that would have to go, or -1 if it can't be built there.
	if not _inside(Rect2i(at, Vector2i(w, h))): return -1.0
	var a := (at.y / B) * (BW + 1) + at.x / B; var right := (at.x + w - 1) / B + 1 - at.x / B; var b := ((at.y + h - 1) / B + 1) * (BW + 1) + at.x / B
	return -1.0 if bads[b + right] - bads[b] - bads[a + right] + bads[a] > 0 else maxf(0.0, softs[b + right] - softs[b] - softs[a + right] + softs[a])
func _room_for(w: int, h: int, near: float, far_: float, north := 1.2) -> Vector2i:
	## The place for it that costs the least of what is there already, and lies to the north for choice: their gates look south, to where you come from.
	_sums(); var best := Vector2i(-1, -1); var cost := 1e9
	for go in 4:
		for y in range(0, DigGen.H - h, B):
			for x in range(0, DigGen.W - w, B):
				var d_ := DigGen.far(x + w / 2.0, y + h / 2.0)
				if d_ < near or d_ > far_: continue
				var n := _costs(Vector2i(x, y), w, h)
				if n < 0.0: continue
				n = (n + maxf(0.0, y + h / 2.0 - DigGen.MID.y) * north) * r.randf_range(1.0, 1.3) + r.randf() * 12.0
				if n < cost: cost = n; best = Vector2i(x, y)
		if best.x >= 0: return best
		near = maxf(30.0, near - 14.0); far_ = minf(132.0, far_ + 12.0)
	return best

# ------------------------------------------------------------------ cutting it into the rock
func _gone(c: Dictionary, only := Rect2i()) -> void:
	## A cavern nobody has found makes room: the rock it was cut from is there again. only: just this part of it (a river goes on outside).
	var all_ := only.size == Vector2i.ZERO; var left := []
	for p in c.tiles:
		if not all_ and not only.has_point(p): left.append(p); continue
		var i: int = p.y * Dig.W + p.x
		if int(g.cav[i]) == int(c.id): _rock(i)
	c.tiles = left; c["n"] = left.size()
	if all_ or left.size() < 30:
		for p in left: var i: int = p.y * Dig.W + p.x; if int(g.cav[i]) == int(c.id): _rock(i)
		c["was"] = c.kind; c.kind = "gone"; c.tiles = []; c.props = []; c.things = []; c.folk = []; for k in ["flood", "cloud", "sparks", "mother", "glow", "shaft", "scene", "liquid", "line"]: c.erase(k)
		return
	var here := func(x: int, y: int) -> bool: return not only.has_point(Vector2i(x, y))
	c.props = (c.props as Array).filter(func(q): return here.call(int(q[1]), int(q[2]))); for t in c.things: if not here.call(int(t.x), int(t.y)): t.kind = "none"
	for f in c.folk: if not here.call(int(f.x), int(f.y)): f["no"] = true
func _rock(i: int) -> void:
	var m := int(g.was[i]); g.mat[i] = m if m > 0 and m != DigGen.BED and m != DigGen.BRICK else DigGen.SOIL; g.cav[i] = 0; g.stuff[i] = 0; g.floor_[i] = DigGen.F_STONE if m in [DigGen.STONE, DigGen.SLATE] else (DigGen.F_OWN if m == DigGen.OWN and z in ["desert", "coast", "tundra"] else DigGen.F_EARTH)
func _clear(_k: int, q: Array) -> void:
	## What lay there before makes room.
	var P: Dictionary = all().plans.get(String(q[0]), {})
	if P.is_empty(): return
	var box := Rect2i(int(q[1]), int(q[2]), int(P.w), int(P.h)).grow(2); var halls := []; var camp: int = int(q[4]) if q.size() > 4 else 0
	for c in g.caves:
		if String(c.kind) == "gone" or c.known or String(c.kind) in FIXED or Dig.st().get("moved", {}).has(str(int(c.id))) or not (c.tiles as Array).any(func(p): return box.has_point(p)): continue
		if String(c.kind) in ["street", "room"]: halls.append(c)
		elif String(c.kind) == "river": _gone(c, box)
		else: _gone(c)
	for c in halls:                                                   # of a quarter of old halls nothing is left at all, and none of its walls
		for o in _quarter(c):
			var e := Rect2i(Vector2i(o.at) - Vector2i(o.r) - Vector2i(4, 5), Vector2i(o.r) * 2 + Vector2i(9, 10)); _gone(o)
			for y in range(e.position.y, e.end.y): for x in range(e.position.x, e.end.x): if DigGen.inside(x, y) and int(g.mat[y * Dig.W + x]) == DigGen.BRICK: g.mat[y * Dig.W + x] = DigGen.STONE; g.floor_[y * Dig.W + x] = DigGen.F_STONE
	if camp > 0: for c in g.caves: if int(c.id) == camp and String(c.kind) != "gone": _gone(c)
func _quarter(c: Dictionary) -> Array: return g.caves.filter(func(o): return String(o.kind) in ["street", "room"] and absf(o.at.x - c.at.x) <= 30.0 and absf(o.at.y - c.at.y) <= 12.0 and absf(float(o.d) - float(c.d)) <= 0.01)      # a street and the rooms on both sides of it
func _lift(c: Dictionary) -> Array:
	## A cavern is taken out of the rock whole: [[tile, what it is, its floor, whether it is open], ...]
	var out := []; var box := _box_of(c)
	for y in range(box.position.y, box.end.y):
		for x in range(box.position.x, box.end.x):
			var i := y * Dig.W + x; var mine: bool = int(g.cav[i]) == int(c.id)
			if not mine and not (String(c.kind) == "vault" and int(g.mat[i]) in [DigGen.BRICK, DigGen.SLATE] and int(g.cav[i]) == 0): continue
			out.append([Vector2i(x, y), int(g.mat[i]), int(g.floor_[i]), mine])
	for q in out: var i: int = q[0].y * Dig.W + q[0].x; if q[3]: _rock(i)
	else: g.mat[i] = DigGen.STONE; g.floor_[i] = DigGen.F_STONE
	return out
func _drop(c: Dictionary, what: Array, by: Vector2i) -> void:
	## And set down again somewhere else, with everything in it.
	var box := _box_of(c); box.position += by
	for o in g.caves: if o != c and String(o.kind) != "gone" and not o.known and not String(o.kind) in FIXED and not Dig.st().moved.has(str(int(o.id))) and (o.tiles as Array).any(func(p): return box.has_point(p)): _gone(o, box if String(o.kind) == "river" else Rect2i())
	for q in what:
		var t: Vector2i = q[0] + by; var i := t.y * Dig.W + t.x; _take(i)
		if q[3]: g._open(i, int(c.id), int(q[2]))
		else: g.mat[i] = int(q[1]); g.floor_[i] = int(q[2]); g.cav[i] = 0
	c.tiles = (c.tiles as Array).map(func(p): return p + by); c.at = (c.at as Vector2) + Vector2(by); c.d = DigGen.far(c.at.x, c.at.y)
	for p in c.props: p[1] = int(p[1]) + by.x; p[2] = int(p[2]) + by.y
	for l in [c.things, c.folk]: for t in l: if t.has("x"): t.x = int(t.x) + by.x; t.y = int(t.y) + by.y
	if c.has("sparks"): c.sparks = (c.sparks as Array).map(func(p): return p + by)
	if not c.has("nudge"): return
	var all_ := {}; for t in c.nudge: all_[t + by] = c.nudge[t]
	c.nudge = all_
var lost := {}                     # what lay in the rock where something stands now: kind -> how much
func _take(i: int) -> void:
	var k := int(g.stuff[i]); g.stuff[i] = 0
	if k > 0 and k != DigGen.CARD and k != DigGen.NEST and int(g.mat[i]) != DigGen.OPEN: lost[k] = int(lost.get(k, 0)) + 1
func _lay_again() -> void:
	## It lies in the rock somewhere else.
	r.seed = hash([int(G.state.seed), "again", g.lv]); g.rng.seed = r.seed; var kinds := lost.keys(); kinds.sort()
	for k in kinds:
		var left := int(lost[k]); var vn: Array = DigGen.VEIN_N.get(k, [1, 1]) if g.lv > 0 else {DigGen.IRON: [3, 6], DigGen.COAL: [3, 6], DigGen.ESS: [1, 2], DigGen.GEL: [2, 3]}.get(k, [1, 1])
		for t in left * 20:
			if left <= 0: break
			var p := Vector2i(g._at(r.randf() * TAU, sqrt(lerpf(900.0, 17900.0, r.randf()))).round()); var i := p.y * Dig.W + p.x
			if not int(g.mat[i]) in ([DigGen.SOIL, DigGen.STONE, DigGen.SLATE] if g.lv == 0 else [DigGen.SOIL, DigGen.STONE, DigGen.SLATE, DigGen.OWN]) or int(g.stuff[i]) != 0: continue
			var n := mini(left, r.randi_range(int(vn[0]), int(vn[1]))); g._vein(p.x, p.y, k, n); left -= n
func _cave(kind: String, k: int) -> Dictionary:
	var c := {"id": g.caves.size() + 1, "kind": kind, "at": Vector2.ZERO, "r": Vector2(3, 3), "known": false, "d": 0.0, "n": 0, "tiles": [], "props": [], "things": [], "folk": [], "site": k}; g.caves.append(c); return c
func _set_down(k: int, q: Array) -> void:
	var nm := String(q[0]); var P: Dictionary = all().plans.get(nm, {})
	if P.is_empty(): return
	var w := int(P.w); var h := int(P.h); var at := Vector2i(int(q[1]), int(q[2])); var flip := int(q[3]) == 1; var camp: int = int(q[4]) if q.size() > 4 else 0; var rows: Array = P.rows; var fl: Dictionary = S.floor
	var site := {"k": k, "kind": String(P.kind), "plan": nm, "at": at, "flip": flip, "ids": [], "size": Vector2i(w, h), "camp": camp, "packs": {}, "gates": [], "name": String(S.get({"camp": "post"}.get(String(P.kind), String(P.kind)), "Camp")), "gate": Vector2i(-1, -1), "pos": []}; d.sites.append(site)
	var own := {}
	if camp > 0: var old: Dictionary = g.caves[camp - 1]; old.merge({"kind": "camp", "site": k, "things": [], "folk": [], "props": []}, true); own = old
	# its rooms: what hangs together without going through a doorway is one cavern
	var by := PackedByteArray(); by.resize(w * h); by.fill(0); var rooms := []
	for y in h:
		for x in w:
			if by[y * w + x] != 0 or not _open(rows, x, y) or _door(rows, x, y): continue
			var c: Dictionary = own if camp > 0 and rooms.is_empty() else _cave("site", k); rooms.append(c); var n := rooms.size(); by[y * w + x] = n; var open := [Vector2i(x, y)]; site.ids.append(int(c.id))
			while not open.is_empty():
				var p: Vector2i = open.pop_back()
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var e: Vector2i = p + o
					if e.x < 0 or e.y < 0 or e.x >= w or e.y >= h or by[e.y * w + e.x] != 0 or not _open(rows, e.x, e.y) or _door(rows, e.x, e.y): continue
					by[e.y * w + e.x] = n; open.append(e)
	for go in 12:                                                     # a doorway belongs to the room before it (the one found first)
		var left := false
		for y in h: for x in w: if by[y * w + x] == 0 and _open(rows, x, y):
			for o in [Vector2i(0, 1), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, -1)]:
				var e: Vector2i = Vector2i(x, y) + o
				if e.x >= 0 and e.y >= 0 and e.x < w and e.y < h and by[e.y * w + e.x] != 0: by[y * w + x] = by[e.y * w + e.x]; break
			left = left or by[y * w + x] == 0
		if not left: break
	var hard := z == "desert"
	for y in h:
		for x in w:
			var ch := String(rows[y])[x]; var t := at + Vector2i(w - 1 - x if flip else x, y)
			if not DigGen.inside(t.x, t.y): continue
			var i := t.y * Dig.W + t.x
			if ch == " ":
				if (int(g.mat[i]) == DigGen.OWN and hard) or int(g.mat[i]) == DigGen.BRICK: g.mat[i] = DigGen.STONE      # (loose sand would run into it)
				continue
			_take(i)
			if ch == "#": g.mat[i] = DigGen.BRICK; g.cav[i] = 0; g.floor_[i] = DigGen.F_BRICK; continue
			var c: Dictionary = rooms[maxi(0, by[y * w + x] - 1)]; g._open(i, int(c.id), int(fl.get(ch, 0))); (c.tiles as Array).append(t); c.n = int(c.n) + 1
	for c in rooms:
		var x0 := 9999; var y0 := 9999; var x1 := 0; var y1 := 0
		for p in c.tiles: x0 = mini(x0, p.x); y0 = mini(y0, p.y); x1 = maxi(x1, p.x); y1 = maxi(y1, p.y)
		c.at = Vector2(x0 + x1 + 1, y0 + y1 + 1) / 2.0; c.r = Vector2(x1 - x0 + 1, y1 - y0 + 1) / 2.0; c.d = DigGen.far(c.at.x, c.at.y); c.known = Dig.st().caves.any(func(id): return int(id) == int(c.id)); c["room"] = rooms.size() > 1
		c["far"] = DigGen.far(at.x + w / 2.0, at.y + h / 2.0)
		if rooms.size() > 1: c["near"] = 7
	_fill(site, P, flip)

static func _open(rows: Array, x: int, y: int) -> bool: var ch := String(rows[y])[x]; return ch != " " and ch != "#"
static func _door(rows: Array, x: int, y: int) -> bool: var ch := String(rows[y])[x]; return ch == "+" or ch == "%"

# ------------------------------------------------------------------ and filling it
func _room_at(t: Vector2i) -> Dictionary: var id := int(g.cav[t.y * Dig.W + t.x]) if DigGen.inside(t.x, t.y) else 0; return g.caves[id - 1] if id > 0 else {}
const ORES := ["ore_iron_big", "ore_iron_big", "ore_iron_big", "ore_coal_big", "ore_coal_big", "ore_coal_big", "ore_mithril_big", "ore_mithril_big", "ore_mithril_big", "ore_adamant_big", "ore_adamant_big", "ore_adamant_big"]
func _piece(role: String, kind := "", wide := 9) -> String:
	## What stands for it in this layer ("big.works": what it is only in some works), no wider than there is room for.
	var v: Variant = S.get(role + "." + kind, S.get(role, null)); var th: Dictionary = g.th
	if v == null: v = {"lamp": th.lamp_prop, "yard": th.yard, "rock": th.stal, "litter": th.litter, "tree": th.trees, "grow": (th.fiber as Array) + (th.small as Array), "plant": th.inks, "crop": th.crops, "ore": ORES[mini(g.lv, ORES.size() - 1)]}.get(role, null)
	if v == null and SUFFIX.has(role): v = String(SUFFIX[role]) + z
	if v == null: v = role
	if v is Array and wide < 9:
		var fits: Array = (v as Array).filter(func(q): return not DB.props.has(q) or not (DB.props[q].get("foot") is Array) or int(DB.props[q].foot[0]) <= wide)
		if not fits.is_empty(): v = fits
	if v is Array: v = (v as Array)[r.randi() % (v as Array).size()] if not (v as Array).is_empty() else ""
	return String(v)
func _fill(site: Dictionary, P: Dictionary, flip: bool) -> void:
	var w := int(P.w); var at: Vector2i = site.at; var k := int(site.k); var kind := String(site.kind); var rank: int = {"camp": int(g.caves[int(site.camp) - 1].get("rank", 1)) if int(site.camp) > 0 else 1, "post": 1 + int(g.lv > 0), "works": 2, "town": 3, "hold": 3}.get(kind, 1)
	var to := func(x: int, y: int) -> Vector2i: return at + Vector2i(w - 1 - x if flip else x, y)
	r.seed = hash([int(G.state.seed), "site", g.lv, k])
	for q in P.things:
		var role := String(q[0]); var t: Vector2i = to.call(int(q[1]), int(q[2])); var c := _room_at(t); var id := _piece(role, kind, int(q[3]) if (q as Array).size() > 3 else 9)
		if c.is_empty() or not DB.props.has(id) or (role in ["litter", "grow"] and r.randf() < 0.25): continue
		if DB.STORES.has(id): id = "gd_" + id                             # (their goods can be broken open: World._stores)
		var m: Dictionary = DB.props[id]; var one := [id, t.x, t.y]; var wide: int = int(m.foot[0]) if int(m.solid) == 1 and m.get("foot") is Array else 1
		if role in ["big", "mid", "machine", "stall", "altar", "statue"] and int(m.solid) != 1: wide = maxi(1, int(ceil(float(m.w) / 16.0)) - 2); one.append([wide, 2 if float(m.w) > 60.0 else 1])      # (a great piece that lets everybody walk through it keeps its own ground here)
		if wide % 2 == 0:                                               # one of an even width stands on the tiles to the left of its own: turned round it is one farther on, and its picture is over the ground it takes up
			if flip: one[1] = t.x + 1
			if not c.has("nudge"): c["nudge"] = {}
			c.nudge[Vector2i(int(one[1]), t.y)] = [Vector2(-8, 0), false]
		c.props.append(one)
	for q in P.enter: var t: Vector2i = to.call(int(q[0]), int(q[1])); if site.gate.x < 0: site.gate = t
	var foes: Array = g.th.foes; var lead: Array = S.get("lead_" + kind, [])
	for n in (P.packs as Array).size():
		var p: Dictionary = P.packs[n]; var band := 5000 + k * 24 + n; var mine := []; var key := str(p.n); var first := -1; var route: Array = (p.get("route", []) as Array).map(func(e): return to.call(int(e[0]), int(e[1])))
		for q in p.who:
			var what := String(q[0]); var t: Vector2i = to.call(int(q[1]), int(q[2])); var c := _room_at(t)
			if c.is_empty(): continue
			var f := {"x": t.x, "y": t.y, "up": 0, "pack": band, "camp": rank, "site": k, "of": key, "lv": 0}; var sp := ""
			match what[0]:
				"f": sp = String(foes[int(what.substr(1, 1))])
				"b": sp = String((g.th.prowl as Array)[r.randi() % (g.th.prowl as Array).size()])
				"v": sp = String((g.th.crawl as Array)[r.randi() % (g.th.crawl as Array).size()])
				"L": sp = String(foes[2])
			f["sp"] = sp
			if what.ends_with("!"): f["lookout"] = true
			if what.ends_with("*"): f["mods"] = ["elder"]; f["lv"] = 1
			if what[0] == "L":
				f["chief"] = true; f["lv"] = 1 if kind in ["town", "hold"] else 0; f["mods"] = ["giant", "elder"] if kind in ["town", "hold"] else ["elder"]
				if not lead.is_empty(): f["title"] = String(lead[1]); f["leader"] = true; if Clay.has("chiefs/" + String(lead[0])): f["art"] = "chiefs/" + String(lead[0])
			if not route.is_empty(): f["route"] = route; f["nth"] = mine.size()
			mine.append([int(c.id), (c.folk as Array).size()]); (c.folk as Array).append(f)
		if int(site.camp) == 0 or key != "L": site.packs[key] = mine
		else: site.packs["L"] = mine
	var war := 0
	for q in P.chests:
		var t: Vector2i = to.call(int(q[0]), int(q[1])); var c := _room_at(t)
		if c.is_empty(): continue
		var one := {"kind": "chest", "x": t.x, "y": t.y, "rank": int(q[2]), "few": true}
		if String(q[3]) == "L" and int(site.camp) > 0: one = {"kind": "war", "x": t.x, "y": t.y, "rank": 2 + rank, "camp": rank}; (c.things as Array).push_front(one); continue      # (an old camp's chest opens when everybody there is beaten, as it always did)
		if String(q[3]) != "": one["keeper"] = String(q[3]); one["site"] = k; war += 1
		c.things.append(one)
	for q in P.cards: var t: Vector2i = to.call(int(q[0]), int(q[1])); var c := _room_at(t); if not c.is_empty(): c.things.append({"kind": "card", "x": t.x, "y": t.y})
	for q in P.traps: var t: Vector2i = to.call(int(q[0]), int(q[1])); var c := _room_at(t); if not c.is_empty(): c.things.append({"kind": "trap", "x": t.x, "y": t.y, "phase": float(q[2])})
	for q in P.rolls:
		var way: Array = (q.path as Array).map(func(e): return to.call(int(e[0]), int(e[1]))); var c := _room_at(way[0]); if not c.is_empty(): c.things.append({"kind": "roller", "x": way[0].x, "y": way[0].y, "path": way, "rest": float(q.rest)})
	for n in (P.gates as Array).size():
		var q: Dictionary = P.gates[n]; var t: Vector2i = to.call(int(q.x), int(q.y)); var c := _room_at(t)
		if c.is_empty(): continue
		c.things.append({"kind": "sgate", "x": t.x, "y": t.y, "site": k, "gate": n, "wide": int(q.wide), "need": q.need, "look": String(S.get("gate", "dgate"))}); site.gates.append({"need": q.need, "n": n})

# ------------------------------------------------------------------ the way there, and what else has to know
func _after() -> void:
	for site in d.sites: if int(site.camp) == 0: _way(site)
	_lay_again(); g._join(); d.known.fill(0); d.known[0] = 1
	for c in g.caves: if int(c.id) < 256: d.known[int(c.id)] = 1 if c.known else 0
	g.marks = g.marks.filter(func(m): return not (m.has("cave") and String(g.caves[int(m.cave) - 1].kind) == "gone") and not (String(m.kind) == "nest" and int(g.stuff[int(m.at.y) * Dig.W + int(m.at.x)]) != DigGen.NEST))
func _way(site: Dictionary) -> void:
	## An old road from its gate to the nearest cavern, with a lamp every few steps: whoever digs across it finds the place at the end of it.
	var from: Vector2i = site.gate
	if from.x < 0 or g.caves.size() > 250: return
	r.seed = hash([int(G.state.seed), "way", g.lv, int(site.k)]); var start := Vector2(from) + Vector2(0.5, 2.5); var best := Vector2.INF; var bd := 62.0
	for c in g.caves:
		if String(c.kind) in ["cellar", "landing", "gone", "site", "road", "king", "hall", "chief", "lair", "vault", "room", "street", "cistern", "gasroom", "lavaroom", "camp", "cache"] or (c.tiles as Array).is_empty() or int(c.get("site", -1)) >= 0: continue
		var e: float = (c.at as Vector2).distance_to(start) + (18.0 if c.at.y < start.y else 0.0) + 0.25 * float(c.d)
		if e < bd: bd = e; best = c.at
	if best == Vector2.INF: best = start + (Vector2(DigGen.MID) - start).limit_length(30.0)
	var c := _cave("road", int(site.k)); var p := start; var way := PI / 2.0; var n := 0; var last := -9; var wob := r.randf() * TAU; var f: int = int(S.floor[":"])
	for k in 150:
		way = lerp_angle(way, (best - p).angle(), 0.10 if k > 6 else 0.02) + sin(k * 0.21 + wob) * 0.05; p += Vector2.from_angle(way) * 0.9; var stop := p.distance_to(best) < 2.0 or Rect2(DigGen.MID.x - 15, DigGen.MID.y - 12, 30, 24).has_point(p)      # (never into the basement)
		for y in range(int(p.y) - 2, int(p.y) + 3):
			for x in range(int(p.x) - 2, int(p.x) + 3):
				if not DigGen.inside(x, y) or Vector2(x + 0.5, y + 0.5).distance_to(p) > 1.75 or DigGen.far(x, y) > 142.0: continue
				var i := y * Dig.W + x
				if int(g.cav[i]) > 0 and int(g.cav[i]) != int(c.id) and k > 8: stop = true      # (it has come out somewhere)
				if int(g.mat[i]) in [DigGen.OPEN, DigGen.BED, DigGen.BRICK]: continue
				g.stuff[i] = 0; g._open(i, int(c.id), f); (c.tiles as Array).append(Vector2i(x, y)); n += 1
		if k - last >= 8 and k > 3:
			var side := Vector2.from_angle(way + PI / 2.0) * 1.2; var q := Vector2i((p + (side if (k / 8) % 2 == 0 else -side)).floor())
			if int(g.cav[q.y * Dig.W + q.x]) == int(c.id): c.props.append([_piece("lamp"), q.x, q.y]); last = k
		if stop: break
	c.n = n; var x0 := 9999; var y0 := 9999; var x1 := 0; var y1 := 0; c["line"] = []
	if n == 0: c.kind = "gone"; return
	for q in c.tiles: x0 = mini(x0, q.x); y0 = mini(y0, q.y); x1 = maxi(x1, q.x); y1 = maxi(y1, q.y)
	c.at = Vector2(x0 + x1 + 1, y0 + y1 + 1) / 2.0; c.r = Vector2(x1 - x0 + 1, y1 - y0 + 1) / 2.0; c.d = DigGen.far(c.at.x, c.at.y); c.known = Dig.st().caves.any(func(id): return int(id) == int(c.id)); site["road"] = int(c.id)

static func crossed(d: Dig) -> void:
	## A road may come out in a tunnel you had dug before there were any: then you know it.
	if d.bits.is_empty(): return
	for s in d.sites:
		if not s.has("road") or d.gen.caves[int(s.road) - 1].known: continue
		var c: Dictionary = d.gen.caves[int(s.road) - 1]; var open := false
		for t in c.tiles:
			for o in [Vector2i.ZERO, Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var i: int = (t.y + o.y) * Dig.W + t.x + o.x
				if i >= 0 and (i >> 3) < d.bits.size() and d.bits[i >> 3] & (1 << (i & 7)) != 0: open = true; break
			if open: break
		if not open: continue
		c.known = true; d.known[int(c.id)] = 1
		if not Dig.st().caves.any(func(q): return int(q) == int(c.id)): Dig.st().caves.append(int(c.id))

# ------------------------------------------------------------------ who keeps it, and what opens when they are beaten
static func key(k: int, who: String) -> String: return Dig.pid("site", "%d:%s" % [k, who])      # what is kept (G.state.poi) once these of it are beaten; "L" is its leader
static func gate_need(k: int, n: int) -> String: return Dig.pid("site", "%d:g%d" % [k, n])
static func won(k: int) -> bool: return G.state.poi.has(key(k, "L"))
static func leader(d: Dig, k: int) -> Dictionary:
	if k >= d.sites.size(): return {}
	for q in d.sites[k].packs.get("L", []): var f: Dictionary = d.gen.caves[int(q[0]) - 1].folk[int(q[1])]; if f.get("chief", false): return f
	return {}
static func keeper(d: Dig, k: int, who: String) -> String:
	var l := leader(d, k) if who == "L" else {}
	return "Somebody here" if l.is_empty() else (String(l.title) if l.has("title") else "The %s" % String(DB.species[l.sp].name))
static func gate_why(d: Dig, k: int, n: int) -> String:
	for q in d.sites[k].gates: if int(q.n) == n and (q.need as Array).has("L"): return "It's locked. %s has the key." % keeper(d, k, "L")
	return "It's locked. Beat the guards around here to open it."
static func ready(_l: DigLife, c: Dictionary, f: Dictionary, o) -> void:
	## Somebody who lives in one of them stands there now: a lookout at a post, a patrol on its round.
	if not is_instance_valid(o) or o.puppet: return
	if f.get("lookout", false) and o.can_horn(): o.lookout = true; o.roam = 0.0
	if f.has("leader"): o.roam = 12.0
	if not f.has("route"): return
	var lead = null; var n := 0
	for q in c.folk: if q != f and int(q.get("pack", -1)) == int(f.pack) and q.get("out") != null and is_instance_valid(q.out) and q.out.state != Creature.S_DEAD and not q.out.aggro: n += 1; if not q.out.route.is_empty(): lead = q.out
	if lead == null:
		var way: Array = (f.route as Array).map(func(t): return Dig.p_of(t)); var near := 0
		for k in way.size(): if (way[k] as Vector2).distance_to(o.position) < (way[near] as Vector2).distance_to(o.position): near = k
		o.route = way; o.route_i = near; o.home = way[near]
	else: o.lead = lead; o.form_off = Vector2(13.0 * ((n + 1) / 2) + 2.0, 7.0 if n % 2 == 1 else -7.0)
static func fell(d: Dig, cave: Dictionary, n: int) -> void:
	## One of them has been beaten, for good. When it was the last of its pack, or the leader, something opens.
	var f: Dictionary = cave.folk[n]; var k := int(cave.site)
	if k >= d.sites.size() or not f.has("of"): return
	var s: Dictionary = d.sites[k]; var who := String(f.of); var day := int(G.state.day)
	if G.state.poi.has(key(k, who)): return
	if who == "L":
		if not f.get("chief", false): return
	elif (s.packs.get(who, []) as Array).any(func(q): return not d.life.gone.has("%d:%d" % [int(q[0]), int(q[1])])): return
	G.state.poi[key(k, who)] = day
	for q in s.gates: if (q.need as Array).all(func(e): return G.state.poi.has(key(k, str(e)))): G.state.poi[gate_need(k, int(q.n))] = day
	for p in d.zone.pois: if str(p.get("lock", "")) == key(k, who): d.w._poi_free(p.id)      # (a chest that says it is locked says so no more)
	if who != "L" or int(s.camp) > 0: return                              # (a camp is cleared when everybody there is beaten: DigLife.fell)
	G.state.stats["sites"] = int(G.state.stats.get("sites", 0)) + 1
	d.w._tell_all("You beat %s. The big chest is unlocked." % keeper(d, k, "L").replace("The ", "the "), "star"); Sfx.play("ratchet", 0.8)

# ------------------------------------------------------------------ finding them
static func at(d: Dig, t: Vector2i) -> Dictionary:
	## The place this tile lies in, or nothing (the road to it isn't part of it).
	var id := int(d.gen.cav[t.y * Dig.W + t.x]) if d.gen != null and DigGen.inside(t.x, t.y) else 0
	if id == 0 or not d.gen.caves[id - 1].has("site") or String(d.gen.caves[id - 1].kind) == "road" or int(d.gen.caves[id - 1].site) >= d.sites.size(): return {}
	return d.sites[int(d.gen.caves[id - 1].site)]
static func found(d: Dig, c: Dictionary) -> bool:
	## Somebody comes upon a cavern of one of them. Whether it was found before: then this is only another of its rooms.
	if String(c.kind) == "road" or int(c.site) >= d.sites.size(): return false
	var s: Dictionary = d.sites[int(c.site)]
	if known(d, s): return true
	var box := Rect2(Vector2(s.at), Vector2(s.size)).grow(16.0)            # (a digging machine may come upon one with nobody there to see it)
	if d.on() and not won(int(s.k)) and box.has_point(Vector2(Dig.t_of(d.w.player.position))): d.w.hud.place(String(s.name), "Level %d" % G.rec_level(d.level_at(Dig.p_of((c.tiles as Array)[0])))); Sfx.play("reward", 0.35); G.tip("sites", "Beat their leader to open the big chest. Their stacks and crates hold supplies.")
	return false
static func known(d: Dig, s: Dictionary) -> bool: return (s.ids as Array).any(func(id): return d.known[int(id)] == 1)
static func mark_at(s: Dictionary) -> Vector2: return Vector2(s.at) + Vector2(s.size) / 2.0
const SOUNDS := {"town": "You hear drums from the %s.", "hold": "You hear a gate creak in the %s.", "works": "You hear hammering from the %s.", "post": "You hear voices from the %s.", "camp": "You hear voices from the %s."}
static var hear_t := 0.0
static func tick(d: Dig, dt: float) -> void:
	## You hear them before you find them, once each: which way it is, and a mark on the map.
	hear_t -= dt
	if hear_t > 0.0 or d.w.player.dead: return
	hear_t = 1.3; var at := Vector2(Dig.t_of(d.w.player.position)); var heard: Array = Dig.st().get_or_add("heard", [])
	if d.w.creatures.any(func(c): return is_instance_valid(c) and c.aggro and c.state != Creature.S_DEAD and c.position.distance_to(d.w.player.position) < 260.0): return
	for s in d.sites:
		if heard.any(func(q): return int(q) == int(s.k)) or known(d, s): continue
		var near := at.clamp(Vector2(s.at), Vector2(s.at) + Vector2(s.size)); var way := near - at
		if way.length() > 20.0 or way.length() < 3.0: continue
		heard.append(int(s.k)); var v := mark_at(s) - at; hear_t = 12.0
		G.toast.emit(String(SOUNDS[s.kind]) % ["east", "southeast", "south", "southwest", "west", "northwest", "north", "northeast"][int(round(v.angle() / (PI / 4.0))) & 7], "map"); Sfx.src = Dig.p_of(Vector2i(near)); Sfx.play("thud" if s.kind == "town" else ("ratchet" if s.kind == "hold" else ("anvil" if s.kind == "works" else "step_stone")), 0.7); Sfx.src = Vector2.INF; return
