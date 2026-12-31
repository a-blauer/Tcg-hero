class_name DigGen
extends RefCounted
## The dig: what lies under the shop. One big layer of ground, worked out from the save's seed the same way every time, so a save only has to keep what has
## been dug out, taken and built. Nothing in it grows back.
## The basement is in the middle. Round it the ground is soft; farther out come stone, thick roots, slate that needs a better pick, and at the very edge
## bedrock. In it lie caverns nobody can see until they are broken into, and what is worth digging for: essence, ore, coal, damaged cards.

const W := 384
const H := 336
const MID := Vector2i(192, 168)

# what a tile is made of (0: open)
const OPEN := 0
const SOIL := 1
const STONE := 2
const ROOT := 3
const SLATE := 4
const BED := 5                   # can't be broken: the edge of the layer
const BRICK := 6                 # nor can this: the wall round the Slime King's chamber
const OWN := 7                   # what only this layer has: loose sand, coral, crystal ... (DigThemes.T.rock)
const NAMES := ["", "Earth", "Stone", "Root", "Slate", "Bedrock", "Old brick"]

# what is in it
const COAL := 1
const IRON := 2
const ESS := 3                   # Common essence; 4 is Uncommon, 5 Rare
const ESS_U := 4
const ESS_R := 5
const GEL := 6
const CARD := 7
const GILT := 8
const RESIN := 9; const FLINT := 10; const SALT := 11; const SHELL := 12; const PRISM := 13; const MITHRIL := 14; const MOON := 15; const ADAMANT := 16; const STAR := 17; const CRYSTAL := 18; const SULPHUR := 19; const JET := 20; const AZURITE := 21; const LAPIS := 22; const NUGGET := 23; const GEODE := 24
const ESS_E := 25                # Epic essence: next to none, and only far down
const NEST := 26                 # wasps (the Amber Barrows)
const ITEM_OF := {1: "coal", 2: "ore", 6: "gel", 8: "gilt_leaf", 9: "resin", 10: "flint", 11: "salt", 12: "shell", 13: "prism_glass", 14: "mithril_ore", 15: "moonsilver", 16: "adamant_ore", 17: "starglass", 18: "crystal", 19: "sulphur", 20: "jet", 21: "azurite", 22: "lapis"}      # what plain things are in your bag
const VEIN_N := {1: [3, 6], 2: [3, 6], 3: [1, 2], 6: [2, 3], 9: [2, 4], 10: [2, 4], 11: [3, 5], 12: [2, 4], 14: [3, 5], 16: [2, 5], 18: [3, 5], 19: [2, 3], 20: [2, 3], 21: [2, 3], 22: [2, 3], 23: [1, 2]}      # how many tiles of it lie together

# floors
const F_EARTH := 0
const F_STONE := 1
const F_GRASS := 2
const F_PATH := 3
const F_SLIME := 4
const F_BRICK := 5
const F_PLANK := 6               # from here on: laid by hand, with straight edges
const F_SLAB := 7
const F_BED := 8                # a garden bed
const F_WATER := 9
const F_LAVA := 10; const F_MUD := 11; const F_DEEP := 12; const F_ICE := 13; const F_FLOOD := 14      # nobody walks on water, lava or a chasm; mud is slow, ice is smooth, a flood is water no higher than your knees
const F_OWN := 15                # the seventh floor of a layer's own
const LAID := 16                 # and from here on more floors laid by hand: tile, cobbles, brick, marble, red, blue and green carpet, grass, boards over water, a rope walk, cooled lava, dark wood, checkers
const F_DECK := 24; const F_ROPE := 25; const F_CRUST := 26
static func wet(f: int) -> bool: return f == F_WATER or f == F_LAVA or f == F_DEEP      # what nobody can walk on
static func by_hand(f: int) -> bool: return (f >= F_PLANK and f <= F_BED) or f >= LAID

var rng := RandomNumberGenerator.new()
var mat := PackedByteArray(); var was := PackedByteArray(); var stuff := PackedByteArray(); var floor_ := PackedByteArray(); var cav := PackedByteArray()
var caves: Array = []            # {id, kind, at, r, known, lv, n (tiles)}; id 0 is nothing, 1 the basement
var links: Array = []            # [cave, cave, tile]: two that open into each other
var careful := false             # a new cavern takes no tile from another
var n_wob: PackedByteArray; var n_stone: PackedByteArray; var n_hard: PackedByteArray; var n_fine: PackedByteArray

static func idx(x: int, y: int) -> int: return y * W + x
static func inside(x: int, y: int) -> bool: return x >= 0 and y >= 0 and x < W and y < H
static func far(x: float, y: float) -> float:
	## How far out a tile is, in tiles; the layer is wider than it is tall.
	return Vector2((x - MID.x) / 1.1, y - MID.y).length()

func _noise(seed_: int, freq: float, oct := 2) -> PackedByteArray:
	var n := FastNoiseLite.new(); n.seed = seed_; n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; n.frequency = freq; n.fractal_octaves = oct
	var im := n.get_image(W, H, false, false, false); im.convert(Image.FORMAT_L8)      # 0..255, 128 the middle
	return im.get_data()

var lv := 0; var z := "meadow"; var th := {}; var seed0 := 0
var marks: Array = []            # what the layer's danger starts from: {kind, at (its tile), ...}
func make(seed_: int, layer := 0) -> DigGen:
	lv = layer; z = DigThemes.zone(lv); th = DigThemes.of(lv); seed0 = seed_
	rng.seed = hash([seed_, "dig", 1]) if lv == 0 else hash([seed_, "dig", 1, lv])
	if lv > 0: seed_ += 1009 * lv
	mat.resize(W * H); was.resize(W * H); stuff.resize(W * H); floor_.resize(W * H); cav.resize(W * H); mat.fill(SOIL)
	n_wob = _noise(seed_ + 11, 0.09, 2); n_stone = _noise(seed_ + 23, 0.028, 3); n_hard = _noise(seed_ + 37, 0.022, 2); n_fine = _noise(seed_ + 53, 0.16, 1)
	if lv == 0: _ground(); _roots(); _places(); _tunnels(); _join(); _veins(); mat0 = mat.duplicate(); cav0 = cav.duplicate(); first_n = caves.size(); _later(); _join()
	elif lv == DigThemes.LAST: _bottom()
	else: DigLand.new().lay(self)
	return self

func _ground() -> void:
	for y in H:
		for x in W:
			var i := y * W + x; var d := far(x, y); var edge := 148.0 + (int(n_wob[i]) - 128) * 0.10
			if d > edge: mat[i] = BED; floor_[i] = F_STONE; continue
			if d < 22.0: continue
			var s := int(n_stone[i]) - 128; var h := int(n_hard[i]) - 128
			if h > 46 - (d - 60.0) * 0.18 and d > 58.0: mat[i] = SLATE; floor_[i] = F_STONE
			elif s > 44 - (d - 22.0) * 0.16: mat[i] = STONE; floor_[i] = F_STONE

func _roots() -> void:
	## Thick roots, winding outward from under the city's trees. They branch, and they thin out toward their ends.
	for k in 19:
		var a := k * TAU / 19.0 + rng.randf_range(-0.2, 0.2); var p := Vector2(MID) + Vector2.from_angle(a) * (rng.randf_range(24.0, 60.0) if k % 2 == 0 else rng.randf_range(70.0, 112.0)) * Vector2(1.1, 1.0)
		_root(p, a + rng.randf_range(-1.1, 1.1), rng.randf_range(2.1, 3.1), rng.randi_range(36, 66), 2)

func _root(p: Vector2, a: float, w: float, n: int, more: int) -> void:
	var turn := rng.randf_range(-0.05, 0.05)
	for k in n:
		var wide := w * (1.0 - 0.72 * float(k) / n); turn = clampf(turn + rng.randf_range(-0.045, 0.045), -0.12, 0.12); a += turn; p += Vector2.from_angle(a)
		var r := int(ceil(wide))
		for y in range(int(p.y) - r, int(p.y) + r + 1):
			for x in range(int(p.x) - r, int(p.x) + r + 1):
				if inside(x, y) and Vector2(x + 0.5, y + 0.5).distance_to(p) <= wide * 0.5 + 0.35 and int(mat[idx(x, y)]) in [SOIL, STONE] and far(x, y) > 20.0: mat[idx(x, y)] = ROOT
		if more > 0 and k > 8 and rng.randf() < 0.045: _root(p, a + (1.0 if rng.randf() < 0.5 else -1.0) * rng.randf_range(0.5, 1.0), wide * 0.72, int((n - k) * 0.7), more - 1)

# ------------------------------------------------------------------ caverns
func _clear_of(at: Vector2, r: float, gap: float) -> bool:
	if absf(at.x - MID.x) < 20.0 + r and absf(at.y - MID.y) < 16.0 + r: return false
	if far(at.x, at.y) + r > 139.0: return false
	if careful:                                                      # (nothing open anywhere near: a river, a tunnel, a street)
		var q := int(r + gap * 0.6) + 1
		for y in range(-q, q + 1, 2):
			for x in range(-q, q + 1, 2):
				if x * x + y * y > q * q: continue
				var p := Vector2i(int(at.x) + x, int(at.y) + y)
				if not inside(p.x, p.y) or cav[idx(p.x, p.y)] != 0 or mat[idx(p.x, p.y)] == BRICK: return false
	return not caves.any(func(c): return (c.at as Vector2).distance_to(at) < maxf(c.r.x, c.r.y) + r + gap)

func _cave(kind: String, at: Vector2, r: Vector2, wob := 0.4, fl := -1) -> Dictionary:
	## One cavern: an egg of open ground with bays and bulges. fl: its floor; -1: whatever the ground is.
	var c := {"id": caves.size() + 1, "kind": kind, "at": at, "r": r, "known": false, "d": far(at.x, at.y), "n": 0}
	for y in range(int(at.y - r.y * 1.5) - 1, int(at.y + r.y * 1.5) + 2):
		for x in range(int(at.x - r.x * 1.5) - 1, int(at.x + r.x * 1.5) + 2):
			if not inside(x, y): continue
			var i := idx(x, y); var e := Vector2((x + 0.5 - at.x) / r.x, (y + 0.5 - at.y) / r.y).length()
			if e + (int(n_wob[i]) - 128) / 128.0 * wob >= 1.0 or int(mat[i]) in [BED, BRICK] or (careful and int(cav[i]) != 0): continue
			_open(i, int(c.id), fl); c.n += 1
	caves.append(c); return c

func _open(i: int, id: int, fl: int) -> void:
	if int(mat[i]) != OPEN: was[i] = mat[i]                           # what it looks like from outside until somebody breaks in
	mat[i] = OPEN; cav[i] = id
	if fl >= 0: floor_[i] = fl

func _box(x0: int, y0: int, w: int, h: int, id: int, fl: int) -> int:
	var n := 0
	for y in range(y0, y0 + h):
		for x in range(x0, x0 + w): if inside(x, y): _open(idx(x, y), id, fl); n += 1
	return n

func _at(a: float, d: float) -> Vector2: return Vector2(MID) + Vector2(cos(a) * 1.1, sin(a)) * d

func _place(kind: String, a: float, d: float, r: Vector2, wob: float, fl: int, spread := 0.35) -> Dictionary:
	## A place that is always there, near where it is meant to be.
	for k in 60:
		var at := _at(a + rng.randf_range(-spread, spread), d + rng.randf_range(-6.0, 6.0))
		if _clear_of(at, maxf(r.x, r.y) * 1.15, 5.0) or k == 59: return _cave(kind, at, r, wob, fl)
	return {}

func _places() -> void:
	# the basement: a square room, dug out by hand a long time ago
	caves.append({"id": 1, "kind": "cellar", "at": Vector2(MID) + Vector2(0, 0), "r": Vector2(8, 5), "known": true, "d": 0.0, "n": _box(MID.x - 8, MID.y - 5, 16, 10, 1, F_EARTH)})
	for y in range(MID.y - 5, MID.y + 1):
		for x in range(MID.x - 5, MID.x + 5): floor_[idx(x, y)] = F_PLANK
	# the Slime King's chamber, to the north: round, with old brick nobody can break all round it, and one way in, from the south
	var ka := -PI / 2.0 + rng.randf_range(-0.42, 0.42); var kat := _at(ka, 106.0).round(); var kr := Vector2(21.0, 16.0)
	var king := {"id": 2, "kind": "king", "at": kat, "r": kr, "known": false, "d": far(kat.x, kat.y), "n": 0}; caves.append(king)
	for y in range(int(kat.y - kr.y) - 5, int(kat.y + kr.y) + 6):
		for x in range(int(kat.x - kr.x) - 5, int(kat.x + kr.x) + 6):
			var e := Vector2((x + 0.5 - kat.x) / kr.x, (y + 0.5 - kat.y) / kr.y).length(); var i := idx(x, y)
			if e < 1.0: _open(i, 2, F_BRICK); king.n += 1
			elif Vector2((x + 0.5 - kat.x) / (kr.x + 3.4), (y + 0.5 - kat.y) / (kr.y + 3.4)).length() < 1.0: mat[i] = BRICK; floor_[i] = F_BRICK
	var gx := int(kat.x); var gy := int(kat.y + kr.y) - 1
	for y in range(gy - 1, gy + 8):                                  # the way in: three wide, with brick on both sides, and a gate across it
		for x in range(gx - 5, gx + 6):
			var i := idx(x, y); if int(mat[i]) == OPEN and int(cav[i]) == 2: continue
			if absi(x - gx) <= 1: _open(i, 2 if y <= gy + 3 else 3, F_BRICK)
			else: mat[i] = BRICK
	king["gate"] = Vector2i(gx, gy + 4)
	var hall := _cave("hall", Vector2(gx + 0.5, gy + 11.0), Vector2(8.0, 4.6), 0.25, F_SLIME); assert(int(hall.id) == 3)
	# the camps, each farther out and better manned than the last
	_place("camp", 0.05, 58.0, Vector2(13.0, 9.5), 0.3, F_PATH, 0.4)["rank"] = 1
	_place("camp", PI * 0.93, 92.0, Vector2(15.0, 11.0), 0.3, F_PATH, 0.35)["rank"] = 2
	_place("camp", PI * 0.36, 114.0, Vector2(17.0, 12.5), 0.3, F_PATH, 0.35)["rank"] = 3
	# places with something of their own
	_place("wagon", PI * 0.72, 40.0, Vector2(6.0, 4.4), 0.3, F_EARTH)
	_place("mine", -PI * 0.86, 62.0, Vector2(9.0, 4.0), 0.2, F_STONE)
	_place("pond", PI * 0.30, 50.0, Vector2(10.0, 7.5), 0.35, F_GRASS)
	_place("shrine", -PI * 0.2, 78.0, Vector2(6.5, 5.5), 0.2, F_STONE)
	_place("spring", -PI * 0.62, 46.0, Vector2(5.0, 4.0), 0.3, F_GRASS)
	_place("shrine", PI * 0.6, 112.0, Vector2(6.5, 5.5), 0.2, F_STONE)
	# and those that lie wherever there is room
	for q in [["cavern", 4, 52.0, 130.0, 13.0, 16.5, -1], ["garden", 9, 20.0, 134.0, 4.6, 8.0, F_GRASS], ["nest", 13, 30.0, 136.0, 3.2, 5.2, F_SLIME], ["lode", 11, 34.0, 136.0, 3.8, 6.4, F_STONE], ["cave", 17, 24.0, 136.0, 3.6, 8.0, -1], ["cache", 16, 26.0, 138.0, 1.9, 2.6, -1], ["den", 7, 40.0, 134.0, 4.4, 6.8, -1]]:
		for k in int(q[1]):
			for t in 40:
				var r0 := rng.randf_range(float(q[4]), float(q[5])); var k_d := (k + rng.randf()) / float(q[1])      # spread out from near to far
				var at := _at(rng.randf() * TAU, sqrt(lerpf(float(q[2]) * float(q[2]), float(q[3]) * float(q[3]), k_d))); var r := Vector2(r0 * rng.randf_range(1.0, 1.35), r0 * rng.randf_range(0.75, 1.0))
				if _clear_of(at, maxf(r.x, r.y) * 1.2, 4.0): _cave(String(q[0]), at, r, 0.45, int(q[6])); break

func _tunnels() -> void:
	## Old tunnels between caverns that lie near one another: some, not all. Whoever breaks into one can follow it.
	var made := 0; var tries := 0
	while made < 24 and tries < 400:
		tries += 1; var a: Dictionary = caves[rng.randi_range(3, caves.size() - 1)]; var best := {}; var bd := 46.0
		for b in caves:
			if b == a or int(b.id) <= 2 or String(b.kind) in ["cache", "tunnel"] or links.any(func(l): return (int(l[0]) == int(a.id) and int(l[1]) == int(b.id)) or (int(l[1]) == int(a.id) and int(l[0]) == int(b.id))): continue
			var d: float = (a.at as Vector2).distance_to(b.at)
			if d < bd: bd = d; best = b
		if best.is_empty() or String(a.kind) in ["cache", "tunnel"]: continue
		_tunnel(a, best); made += 1

func _tunnel(a: Dictionary, b: Dictionary) -> void:
	var id := caves.size() + 1; if id > 250: return
	var t := {"id": id, "kind": "tunnel", "at": ((a.at as Vector2) + (b.at as Vector2)) * 0.5, "r": Vector2(3, 3), "known": false, "d": (float(a.d) + float(b.d)) * 0.5, "n": 0, "line": []}; caves.append(t)
	var p: Vector2 = a.at; var to: Vector2 = b.at; var way := (to - p).angle(); var bend := rng.randf_range(-0.9, 0.9); way += bend
	for k in 220:
		var want := (to - p).angle(); way = lerp_angle(way, want, 0.10) + rng.randf_range(-0.13, 0.13); p += Vector2.from_angle(way) * 0.8; var wide := 1.35 + 0.4 * sin(k * 0.23)
		if k % 5 == 0: t.line.append(p)
		for y in range(int(p.y) - 2, int(p.y) + 3):
			for x in range(int(p.x) - 2, int(p.x) + 3):
				if inside(x, y) and Vector2(x + 0.5, y + 0.5).distance_to(p) <= wide and int(mat[idx(x, y)]) != OPEN and not int(mat[idx(x, y)]) in [BED, BRICK]: _open(idx(x, y), id, -1); t.n += 1
		if p.distance_to(to) < 2.0: break
	links.append([int(a.id), int(b.id), Vector2i(-1, -1)])

func _join() -> void:
	## Where two caverns open into each other, and nothing thinner than it looks: one tile left standing between two is taken away.
	links.clear(); var seen := {}
	for y in range(1, H - 1):
		for x in range(1, W - 1):
			var i := y * W + x; var c := int(cav[i])
			if c == 0: continue
			for o in [1, W]:
				var e := int(cav[i + o])
				if e == 0 or e == c: continue
				var key := mini(c, e) * 1000 + maxi(c, e)
				if not seen.has(key): seen[key] = links.size(); links.append([mini(c, e), maxi(c, e), []])
				(links[int(seen[key])][2] as Array).append(Vector2i(x, y))

# ------------------------------------------------------------------ what is worth digging for
func _veins() -> void:
	## Something to find on every screen or so, more and better the farther out. Test 2: a third of what there was: whoever looked for it had 14 essence in two minutes.
	for cy in range(2, H / 8 - 1):
		for cx in range(2, W / 8 - 1):
			var x := cx * 8 + rng.randi_range(0, 7); var y := cy * 8 + rng.randi_range(0, 7); var i := idx(x, y); var d := far(x, y); var m := int(mat[i]); var roll := rng.randf()
			if d < 13.0 or not m in [SOIL, STONE, SLATE]: continue
			var up := clampf((d - 20.0) / 120.0, 0.0, 1.0); var kind := 0
			for q in [[ESS, lerpf(0.052, 0.042, up)], [ESS_U, lerpf(0.010, 0.040, up)], [ESS_R, 0.0 if d < 80.0 else 0.008], [IRON, lerpf(0.046, 0.058, up) * (1.5 if m == STONE else 1.0)], [COAL, 0.045], [CARD, lerpf(0.034, 0.040, up)], [GEL, 0.022], [GILT, 0.0 if d < 40.0 else 0.018]]:
				roll -= float(q[1])
				if roll < 0.0: kind = int(q[0]); break
			if kind == 0: continue
			_vein(x, y, kind, {IRON: rng.randi_range(3, 6), COAL: rng.randi_range(3, 6), ESS: rng.randi_range(1, 2), GEL: rng.randi_range(2, 3)}.get(kind, 1))
	# near the basement there is always something to begin with: the first essence, coal and iron can be seen from the first tunnels
	for q in [[ESS, 2, 16.0], [COAL, 3, 17.0], [CARD, 1, 20.0], [IRON, 4, 21.0], [ESS, 1, 22.0], [ESS, 1, 26.0]]:
		for t in 60:
			var p := Vector2i(_at(rng.randf() * TAU, float(q[2])).round())
			if int(mat[idx(p.x, p.y)]) == SOIL and int(stuff[idx(p.x, p.y)]) == 0: _vein(p.x, p.y, int(q[0]), int(q[1])); break

func _vein(x: int, y: int, kind: int, n: int) -> void:
	## A vein grows from its first tile to those beside it.
	var open: Array = [Vector2i(x, y)]; var got := 0
	while got < n and not open.is_empty():
		var p: Vector2i = open.pop_at(rng.randi_range(0, open.size() - 1)); var i := idx(p.x, p.y)
		if not inside(p.x, p.y) or int(stuff[i]) != 0 or not int(mat[i]) in ([SOIL, STONE, SLATE] if lv == 0 else [SOIL, STONE, SLATE, OWN]): continue
		stuff[i] = kind; got += 1
		for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]: open.append(p + o)

func count() -> Dictionary:
	var out := {}
	for i in mat.size():
		var m := int(mat[i]); out["m%d" % m] = int(out.get("m%d" % m, 0)) + 1
		if int(stuff[i]) > 0 and m != OPEN: out["s%d" % int(stuff[i])] = int(out.get("s%d" % int(stuff[i]), 0)) + 1
	for c in caves: out[c.kind] = int(out.get(c.kind, 0)) + 1
	return out

const CHART_S := {1: "101010", 2: "ff9a5a", 3: "e8e8ff", 4: "50e070", 5: "50a0ff", 6: "40c0a0", 7: "ffe060", 8: "ffd000"}
func chart(k := 3) -> Image:
	## A picture of the whole layer, for looking at how it lies.
	var im := Image.create(W, H, false, Image.FORMAT_RGB8); var lk := DigThemes.look(z); var rc: Array = (lk.rock as Array).map(func(c): return Color(String(c))); var fc: Array = (lk.floors as Array).map(func(c): return Color(String(c)))
	for y in H:
		for x in W:
			var i := y * W + x; var c: Color = rc[int(mat[i])]; var f := int(floor_[i])
			if int(mat[i]) == OPEN: c = fc[f].lightened(0.25) if f < 6 else (fc[6].lightened(0.2) if f == F_OWN else Color(String({9: "2f7fd0", 10: "ff7a20", 11: "5a4630", 12: "08060c", 13: "b0e4ff"}.get(f, "c08a50"))))
			elif int(stuff[i]) > 0: c = Color(String(CHART_S.get(int(stuff[i]), "ffffff")))
			im.set_pixel(x, y, c)
	im.resize(W * k, H * k, Image.INTERPOLATE_NEAREST); return im

# ------------------------------------------------------------------ what came to the first layer later
var mat0 := PackedByteArray(); var cav0 := PackedByteArray(); var first_n := 0      # how the first layer lay before that, for whoever furnishes its older caverns
func _later() -> void:
	## After everything the first tests had, with dice of its own, so that all of that lies where it lay: a save from then goes on. Two more bosses, some places made by hand, a trader, somebody to play cards with.
	var was := rng; rng = RandomNumberGenerator.new(); rng.seed = hash([seed0, "later", 1]); careful = true
	_ring_cave("chief", 0.62, 96.0, Vector2(15.5, 11.5), F_PATH, 0.5); _ring_cave("lair", -PI * 0.05, 108.0, Vector2(18.0, 13.0), F_GRASS, 0.5)
	for q in [["scene", 3, 34.0, 128.0], ["hermit", 1, 44.0, 70.0], ["trader", 1, 56.0, 90.0], ["cursed", 2, 60.0, 130.0], ["miner", 1, 50.0, 90.0], ["vault", 1, 80.0, 130.0], ["drill", 2, 48.0, 124.0]]: _scatter(String(q[0]), int(q[1]), float(q[2]), float(q[3]))
	careful = false; rng = was
func _ring_cave(kind: String, a: float, d: float, r: Vector2, fl: int, spread: float) -> Dictionary:
	## The ground a boss fights on: wide and nearly round, its walls bedrock, with a way in that can be dug.
	for k in 120:
		var at := _at(a + rng.randf_range(-spread, spread) * (1.0 + k * 0.02), d + rng.randf_range(-10.0, 10.0)).round()
		if not _clear_of(at, maxf(r.x, r.y) * 1.12 + 3.0, 4.0) and k < 119: continue
		var c := _cave(kind, at, r, 0.10, fl); var gate := rng.randf() * TAU
		for y in range(int(at.y - r.y) - 6, int(at.y + r.y) + 7):
			for x in range(int(at.x - r.x) - 6, int(at.x + r.x) + 7):
				if not inside(x, y): continue
				var i := idx(x, y)
				if int(mat[i]) in [OPEN, BRICK]: continue
				var e := Vector2((x + 0.5 - at.x) / (r.x + 3.2), (y + 0.5 - at.y) / (r.y + 3.2)); var turn := absf(angle_difference(e.angle(), gate))
				if e.length() < 1.0 and turn > 0.24 and absf(angle_difference(e.angle(), gate + PI)) > 0.24: mat[i] = BED; stuff[i] = 0      # two ways in, across from each other
				elif e.length() < 1.0: mat[i] = SOIL; stuff[i] = 0
		c["gate_a"] = gate; return c
	return {}
func _scatter(kind: String, n: int, d0: float, d1: float) -> void:
	for k in n: _drop_in(kind, d0, d1, (k + rng.randf()) / float(n))
func _drop_in(kind: String, d0: float, d1: float, k_d: float) -> Dictionary:
	## One place of a kind, somewhere between two distances from the landing.
	var spec: Array = {"scene": [Vector2(12.5, 10.0), 0.18, -1], "hermit": [Vector2(5.6, 4.4), 0.25, F_PATH], "trader": [Vector2(7.0, 5.4), 0.22, F_PATH], "cursed": [Vector2(6.0, 5.0), 0.2, F_STONE], "miner": [Vector2(4.4, 3.4), 0.35, -1], "vault": [Vector2(5.0, 4.0), 0.0, F_BRICK], "drill": [Vector2(4.6, 3.8), 0.25, F_STONE], "geode": [Vector2(3.8, 3.2), 0.12, F_OWN]}[kind]
	for t in 70:
		var r: Vector2 = spec[0]; var at := _at(rng.randf() * TAU, sqrt(lerpf(d0 * d0, d1 * d1, k_d if t < 40 else rng.randf()))).round()
		if not _clear_of(at, maxf(r.x, r.y) * 1.15 + (2.0 if kind == "vault" else 0.0), 3.0): continue
		var c := _cave(kind, at, r, float(spec[1]), int(spec[2])) if kind != "vault" else _vault(at, r)
		if kind == "geode": _line(c, OWN)
		return c
	return {}
func _vault(at: Vector2, r: Vector2) -> Dictionary:
	## A strongroom: brick all round, and one stretch of wall mended with hard rock.
	var c := {"id": caves.size() + 1, "kind": "vault", "at": at, "r": r, "known": false, "d": far(at.x, at.y), "n": 0}; caves.append(c); c.n = _box(int(at.x - r.x), int(at.y - r.y), int(r.x) * 2, int(r.y) * 2, int(c.id), F_BRICK); var gx := int(at.x) + rng.randi_range(-2, 1)
	for y in range(int(at.y - r.y) - 2, int(at.y + r.y) + 2):
		for x in range(int(at.x - r.x) - 2, int(at.x + r.x) + 2):
			var i := idx(x, y)
			if int(mat[i]) != OPEN: mat[i] = SLATE if y > int(at.y) and x >= gx and x < gx + 2 else BRICK; stuff[i] = 0
	return c
func _line(c: Dictionary, m: int) -> void:
	## The walls of a cavern are of another rock.
	for y in range(int(c.at.y - c.r.y) - 4, int(c.at.y + c.r.y) + 5):
		for x in range(int(c.at.x - c.r.x) - 4, int(c.at.x + c.r.x) + 5):
			if not inside(x, y) or int(mat[idx(x, y)]) in [OPEN, BED, BRICK]: continue
			for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]:
				if inside(x + o.x, y + o.y) and int(cav[idx(x + o.x, y + o.y)]) == int(c.id): mat[idx(x, y)] = m; stuff[idx(x, y)] = 0; break

# ------------------------------------------------------------------ the bottom
func _bottom() -> void:
	## Under the twelfth layer there is only this: a landing, a long hall, and the vault everything above was built to hide.
	for y in H:
		for x in W: var i := y * W + x; mat[i] = BED if far(x, y) > 46.0 else SOIL; floor_[i] = F_STONE
	caves.append({"id": 1, "kind": "landing", "at": Vector2(MID), "r": Vector2(8, 5), "known": true, "d": 0.0, "n": _box(MID.x - 8, MID.y - 5, 16, 10, 1, F_BRICK)})
	var kr := Vector2(21.0, 16.0); var kat := Vector2(MID.x, MID.y - 64); caves.append({"id": 2, "kind": "king", "at": kat, "r": kr, "known": false, "d": 64.0, "n": 0}); caves.append({"id": 3, "kind": "aisle", "at": Vector2(MID.x, MID.y - 26), "r": Vector2(4, 22), "known": false, "d": 26.0, "n": 0})
	for y in range(int(kat.y - kr.y) - 4, MID.y - 4):
		for x in range(int(kat.x - kr.x) - 4, int(kat.x + kr.x) + 5):
			var i := idx(x, y); var e := Vector2((x + 0.5 - kat.x) / kr.x, (y + 0.5 - kat.y) / kr.y).length()
			if e < 1.0: _open(i, 2, F_BRICK)
			elif absi(x - MID.x) <= 3 and y > int(kat.y): _open(i, 3 if y > int(kat.y + kr.y) + 1 else 2, F_PATH if absi(x - MID.x) <= 1 else F_SLIME)
			elif e < 1.2 or (absi(x - MID.x) <= 6 and y > int(kat.y)): mat[i] = BRICK
	caves[1]["gate"] = Vector2i(MID.x, int(kat.y + kr.y) + 2); _join()
	for t in 60: var a := rng.randf() * TAU; var p := Vector2i(_at(a, rng.randf_range(16.0, 42.0))); if int(mat[idx(p.x, p.y)]) == SOIL: _vein(p.x, p.y, [ESS_R, STAR, NUGGET][rng.randi() % 3], 2)
