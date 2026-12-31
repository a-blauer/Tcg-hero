class_name DigLand
extends RefCounted
## How the layers under the first one lie (DigGen holds them and has the tools). Each is laid out in the same order: its ground, what a pickaxe finds hard and an axe cuts, the places that are always there
## (the lord's chamber, the chief's camp, the great beast's lair, three smaller camps), its rivers, its streets, everything that lies wherever there is room, and what is worth digging for.
## What makes a layer its own is LAY: how much of each, and which of the pieces below it uses.
##   own: [how much of its own ground there is (128 would be none, 0 all of it), how fine the patches are, from how far out]      cut: [how many, how wide from, to, how long from, to, how much they bend, how often they branch]
##   river: [what flows in it, how many, how wide, how much bank]      pools: [what, how many, how large from, to]      streets: how many quarters of rooms      many: how many of each kind of place
const F := {"water": DigGen.F_WATER, "lava": DigGen.F_LAVA, "mud": DigGen.F_MUD, "deep": DigGen.F_DEEP, "ice": DigGen.F_ICE}
const LAY := {
	"forest": {"own": [54, 0.05, 40.0], "cut": [40, 2.4, 4.0, 40, 84, 1.0, 0.05], "pools": ["water", 2, 3.0, 4.6], "streets": 1, "many": {"garden": 13, "cavern": 5, "den": 9, "nest": 7}},
	"autumn": {"own": [46, 0.045, 26.0], "cut": [16, 1.8, 2.8, 26, 50, 1.0, 0.04], "streets": 4, "many": {"garden": 11, "cave": 14, "lode": 9}},
	"coast": {"own": [40, 0.05, 30.0], "cut": [16, 1.6, 2.6, 10, 26, 0.3, 0.0], "river": ["water", 3, 4.2, 2.0], "pools": ["water", 5, 4.0, 8.0], "streets": 1, "many": {"cistern": 14, "garden": 8, "cavern": 4, "cave": 14}},
	"swamp": {"own": [34, 0.04, 24.0], "cut": [24, 1.8, 3.2, 20, 54, 1.1, 0.05], "river": ["mud", 3, 4.6, 1.8], "pools": ["mud", 9, 3.6, 7.0], "streets": 1, "many": {"gasroom": 15, "garden": 9, "cavern": 5, "cave": 14}},
	"fungal": {"own": [30, 0.04, 22.0], "cut": [20, 3.4, 5.4, 12, 30, 0.7, 0.03], "river": ["water", 1, 3.4, 2.0], "pools": ["water", 3, 3.0, 5.0], "streets": 1, "many": {"cavern": 9, "spores": 10, "garden": 10, "cave": 12, "nest": 9}},
	"steppe": {"own": [36, 0.05, 24.0], "cut": [10, 1.8, 2.8, 14, 34, 0.5, 0.02], "river": ["deep", 4, 3.2, 2.2], "streets": 3, "many": {"cavern": 6, "garden": 8, "cave": 14}},
	"desert": {"own": [8, 0.035, 20.0], "cut": [16, 1.6, 2.2, 10, 24, 0.0, 0.0], "streets": 8, "many": {"garden": 6, "cavern": 4, "cave": 10, "cache": 12}},
	"barrens": {"own": [36, 0.05, 26.0], "cut": [22, 2.0, 3.2, 16, 30, 2.4, 0.0], "river": ["deep", 1, 2.8, 2.0], "streets": 3, "many": {"cavern": 6, "den": 10, "garden": 6, "cave": 16}},
	"volcanic": {"own": [40, 0.05, 30.0], "cut": [14, 1.8, 2.8, 20, 44, 1.0, 0.04], "river": ["lava", 4, 3.8, 2.2], "pools": ["lava", 6, 3.0, 5.6], "streets": 3, "many": {"lavaroom": 14, "garden": 5, "cavern": 5, "cave": 13}},
	"crystal": {"own": [44, 0.06, 26.0], "cut": [16, 1.8, 2.8, 18, 40, 0.9, 0.05], "pools": ["water", 2, 3.0, 4.6], "streets": 2, "many": {"geode": 13, "spark": 9, "cavern": 6, "garden": 7, "lode": 13}},
	"tundra": {"own": [40, 0.045, 26.0], "cut": [14, 1.8, 2.8, 20, 40, 0.9, 0.04], "river": ["ice", 3, 4.6, 1.6], "pools": ["ice", 7, 4.0, 7.6], "streets": 1, "many": {"cavern": 6, "garden": 7, "cave": 15, "den": 9}}}
const MANY := {"cavern": 4, "garden": 9, "nest": 8, "lode": 11, "cave": 16, "cache": 15, "den": 7, "scene": 4, "geode": 4, "vault": 2, "cursed": 3, "hermit": 2, "trader": 1, "miner": 2, "drill": 3, "pond": 1, "spring": 2, "shrine": 2, "wagon": 1, "mine": 1}
const SIZE := {      # [how large from, to, how uneven, floor (-1: whatever the ground is), from how far out]
	"cavern": [12.0, 16.5, 0.45, -1, 46.0], "garden": [4.6, 8.4, 0.45, 2, 20.0], "nest": [3.2, 5.4, 0.45, -1, 28.0], "lode": [3.8, 6.4, 0.45, 1, 28.0], "cave": [3.6, 8.0, 0.45, -1, 22.0], "cache": [1.9, 2.6, 0.45, -1, 24.0], "den": [4.6, 7.0, 0.45, -1, 36.0], "cistern": [3.4, 6.0, 0.35, 4, 26.0], "gasroom": [3.2, 5.6, 0.35, 4, 26.0],
	"lavaroom": [3.0, 5.0, 0.35, 4, 28.0], "spores": [6.0, 10.5, 0.4, 2, 30.0], "spark": [5.0, 8.0, 0.35, 4, 34.0], "pond": [8.0, 9.6, 0.35, 2, 40.0], "spring": [4.4, 5.2, 0.3, 2, 36.0], "shrine": [5.6, 6.6, 0.2, 1, 60.0], "wagon": [5.4, 6.2, 0.3, 0, 34.0], "mine": [7.0, 8.4, 0.2, 1, 50.0]}
var g: DigGen; var rng: RandomNumberGenerator; var L := {}; const W := DigGen.W; const H := DigGen.H; const MID := DigGen.MID

func lay(gen: DigGen) -> void:
	g = gen; rng = g.rng; L = LAY[g.z]; _ground(); _cuts(); _fixed(); g.careful = true
	if L.has("river"): _rivers(L.river)
	for k in int(L.get("streets", 0)): _quarter()
	_pools(); _all_over(); g._tunnels(); g._join(); _veins(); _marks()

# ------------------------------------------------------------------ the ground
func _ground() -> void:
	var own := g._noise(g.seed0 + 1009 * g.lv + 71, float(L.own[1]), 2); var cut := int(L.own[0]); var from := float(L.own[2])
	for y in H:
		for x in W:
			var i := y * W + x; var d := DigGen.far(x, y); var edge := 148.0 + (int(g.n_wob[i]) - 128) * 0.10
			if d > edge: g.mat[i] = DigGen.BED; g.floor_[i] = DigGen.F_STONE; continue
			g.mat[i] = DigGen.SOIL; g.floor_[i] = DigGen.F_EARTH
			if d < 17.0: continue
			var s := int(g.n_stone[i]) - 128; var h := int(g.n_hard[i]) - 128
			if h > 50 - (d - 50.0) * 0.18 and d > 44.0: g.mat[i] = DigGen.SLATE; g.floor_[i] = DigGen.F_STONE
			elif d > from and int(own[i]) - 128 > cut: g.mat[i] = DigGen.OWN; g.floor_[i] = DigGen.F_OWN if g.z in ["desert", "coast", "tundra"] else DigGen.F_EARTH
			elif s > 42 - (d - 17.0) * 0.14: g.mat[i] = DigGen.STONE; g.floor_[i] = DigGen.F_STONE
func _cuts() -> void:
	## Roots, bones, driftwood, stems of great mushrooms, old beams: whatever an axe goes through here.
	var c: Array = L.cut
	for k in int(c[0]):
		var a := k * TAU / float(c[0]) + rng.randf_range(-0.2, 0.2); var p := Vector2(MID) + Vector2.from_angle(a) * rng.randf_range(24.0, 128.0) * Vector2(1.1, 1.0); var dir := a + rng.randf_range(-1.4, 1.4)
		if g.z == "desert": dir = [0.0, PI / 2.0][k % 2]                 # (beams lie straight)
		if g.z == "barrens": _ribs(p, dir, rng.randi_range(4, 7)); continue
		_strand(p, dir, rng.randf_range(float(c[1]), float(c[2])), rng.randi_range(int(c[3]), int(c[4])), float(c[5]), float(c[6]), 2)
func _strand(p: Vector2, a: float, w: float, n: int, bend: float, fork: float, more: int) -> void:
	var turn := rng.randf_range(-0.05, 0.05) * bend
	for k in n:
		var wide := w * (1.0 - 0.6 * float(k) / n); turn = clampf(turn + rng.randf_range(-0.045, 0.045) * bend, -0.12 * bend, 0.12 * bend); a += turn; p += Vector2.from_angle(a); _dab(p, wide * 0.5 + 0.35)
		if more > 0 and k > 8 and rng.randf() < fork: _strand(p, a + (1.0 if rng.randf() < 0.5 else -1.0) * rng.randf_range(0.5, 1.0), wide * 0.72, int((n - k) * 0.7), bend, fork, more - 1)
func _dab(p: Vector2, r: float) -> void:
	var q := int(ceil(r))
	for y in range(int(p.y) - q, int(p.y) + q + 1):
		for x in range(int(p.x) - q, int(p.x) + q + 1):
			if DigGen.inside(x, y) and Vector2(x + 0.5, y + 0.5).distance_to(p) <= r and int(g.mat[y * W + x]) in [DigGen.SOIL, DigGen.STONE, DigGen.OWN] and DigGen.far(x, y) > 18.0: g.mat[y * W + x] = DigGen.ROOT
func _ribs(p: Vector2, a: float, n: int) -> void:
	## A back bone, and the ribs that stand out from it on both sides.
	for k in n * 4: _dab(p + Vector2.from_angle(a) * k, 1.0)
	for k in n:
		for s in [-1.0, 1.0]:
			var q: Vector2 = p + Vector2.from_angle(a) * (k * 4.0 + 1.0); var b: float = a + s * 1.35
			for t in 11 - absi(k * 2 - n) / 2: b -= s * 0.11; q += Vector2.from_angle(b); _dab(q, 0.8 if t < 8 else 0.55)

# ------------------------------------------------------------------ the places that are always there
func _fixed() -> void:
	g.caves.append({"id": 1, "kind": "landing", "at": Vector2(MID), "r": Vector2(8, 5), "known": true, "d": 0.0, "n": g._box(MID.x - 8, MID.y - 5, 16, 10, 1, DigGen.F_PATH)})
	var a0 := rng.randf() * TAU; g.careful = false
	# the lord's chamber: round, old brick all round it, one way in from the south with a gate across it, and a hall before the gate
	var kat := g._at(a0, 102.0).round(); kat.y = clampf(kat.y, 24.0, H - 48.0); var kr := Vector2(21.0, 16.0)
	var king := {"id": 2, "kind": "king", "at": kat, "r": kr, "known": false, "d": DigGen.far(kat.x, kat.y), "n": 0}; g.caves.append(king)
	for y in range(int(kat.y - kr.y) - 5, int(kat.y + kr.y) + 6):
		for x in range(int(kat.x - kr.x) - 5, int(kat.x + kr.x) + 6):
			if not DigGen.inside(x, y): continue
			var e := Vector2((x + 0.5 - kat.x) / kr.x, (y + 0.5 - kat.y) / kr.y).length(); var i := y * W + x
			if e < 1.0: g._open(i, 2, DigGen.F_BRICK); king.n += 1
			elif Vector2((x + 0.5 - kat.x) / (kr.x + 3.4), (y + 0.5 - kat.y) / (kr.y + 3.4)).length() < 1.0: g.mat[i] = DigGen.BRICK; g.floor_[i] = DigGen.F_BRICK
	var gx := int(kat.x); var gy := int(kat.y + kr.y) - 1
	for y in range(gy - 1, gy + 8):
		for x in range(gx - 5, gx + 6):
			var i := y * W + x
			if int(g.mat[i]) == DigGen.OPEN and int(g.cav[i]) == 2: continue
			if absi(x - gx) <= 1: g._open(i, 2 if y <= gy + 3 else 3, DigGen.F_BRICK)
			else: g.mat[i] = DigGen.BRICK
	king["gate"] = Vector2i(gx, gy + 4); g._cave("hall", Vector2(gx + 0.5, gy + 11.0), Vector2(8.0, 4.6), 0.25, DigGen.F_PATH)
	g._ring_cave("chief", a0 + 2.2, 88.0, Vector2(15.5, 11.5), DigGen.F_PATH, 0.4); g._ring_cave("lair", a0 + 4.1, 98.0, Vector2(18.0, 13.0), DigGen.F_EARTH if g.z != "tundra" else DigGen.F_GRASS, 0.4)
	g._place("camp", a0 + 3.2, 54.0, Vector2(12.5, 9.0), 0.3, DigGen.F_PATH, 0.5)["rank"] = 1
	g._place("camp", a0 + 1.1, 78.0, Vector2(14.5, 10.5), 0.3, DigGen.F_PATH, 0.4)["rank"] = 2
	g._place("camp", a0 + 5.2, 114.0, Vector2(16.5, 12.0), 0.3, DigGen.F_PATH, 0.4)["rank"] = 3

# ------------------------------------------------------------------ rivers, pools and streets
func _may(x: int, y: int) -> bool:
	if not DigGen.inside(x, y): return false
	var i := y * W + x; return int(g.cav[i]) == 0 and not int(g.mat[i]) in [DigGen.BED, DigGen.BRICK, DigGen.OPEN]
func _rivers(q: Array) -> void:
	## From one edge of the layer to the other, never straight through the middle. A river is a row of caverns, each found as you come to it.
	for n in int(q[1]):
		var a := (n + rng.randf_range(0.1, 0.9)) * PI / float(q[1]); var miss := rng.randf_range(34.0, 84.0) * (1.0 if n % 2 == 0 else -1.0); var way := Vector2.from_angle(a); var side := way.orthogonal(); var c := {}; var wob := rng.randf() * TAU; var bend := rng.randf_range(10.0, 22.0); var in_ := 0
		var liquid := int(F[q[0]]); var half := float(q[2]) * 0.5; var bank := float(q[3])
		for k in 330:
			var t := (k - 165) * 1.0; var p := Vector2(MID) + way * t + side * (miss + sin(t * 0.026 + wob) * bend + sin(t * 0.075 + wob * 2.0) * 4.0); var d := DigGen.far(p.x, p.y)
			if d > 141.0 or d < 25.0: c = {}; continue
			if c.is_empty() or in_ >= 40:
				if g.caves.size() > 235: return
				c = {"id": g.caves.size() + 1, "kind": "river", "at": p, "r": Vector2(6, 6), "known": false, "d": d, "n": 0, "line": [], "liquid": String(q[0])}; g.caves.append(c); in_ = 0
			in_ += 1; c.at = p
			if k % 4 == 0: c.line.append(p)
			var w := half * (0.86 + 0.24 * sin(t * 0.11 + wob)); var r := int(ceil(w + bank)) + 1
			for y in range(int(p.y) - r, int(p.y) + r + 1):
				for x in range(int(p.x) - r, int(p.x) + r + 1):
					var e := Vector2(x + 0.5, y + 0.5).distance_to(p)
					if DigGen.inside(x, y) and e <= w and int(g.cav[y * W + x]) == int(c.id): g.floor_[y * W + x] = liquid; continue
					if e > w + bank + (int(g.n_wob[y * W + x]) - 128) * 0.012 if DigGen.inside(x, y) else true: continue
					if _may(x, y): g._open(y * W + x, int(c.id), liquid if e <= w else (DigGen.F_OWN if g.z in ["coast"] else -1)); c.n += 1
		# somewhere along it the banks come close: a ford, or a fallen trunk, so that no river cuts a layer in two for whoever has nothing to build with
func _pools() -> void:
	if not L.has("pools"): return
	var q: Array = L.pools; var liquid := int(F[q[0]])
	for k in int(q[1]):
		for t in 40:
			var r0 := rng.randf_range(float(q[2]), float(q[3])); var at := g._at(rng.randf() * TAU, rng.randf_range(30.0, 130.0)); var r := Vector2(r0 * 1.25, r0) + Vector2(2.0, 1.8)
			if not g._clear_of(at, maxf(r.x, r.y) * 1.15, 3.0): continue
			var c := g._cave("pool", at, r, 0.35, -1); c["liquid"] = String(q[0])
			for y in range(int(at.y - r.y * 1.5), int(at.y + r.y * 1.5) + 1):
				for x in range(int(at.x - r.x * 1.5), int(at.x + r.x * 1.5) + 1):
					if DigGen.inside(x, y) and int(g.cav[y * W + x]) == int(c.id) and Vector2((x + 0.5 - at.x) / (r.x - 1.7), (y + 0.5 - at.y) / (r.y - 1.6)).length() + (int(g.n_wob[y * W + x]) - 128) / 128.0 * 0.3 < 1.0: g.floor_[y * W + x] = liquid
			break
func _quarter() -> void:
	## A street with rooms on both sides, brick all round: what is left of somebody's halls. The street is open at its ends; every room has a door on it.
	for t in 60:
		var n := rng.randi_range(2, 3); var half := n * 5 + 1; var at := g._at(rng.randf() * TAU, rng.randf_range(40.0, 122.0)).round()
		if not g._clear_of(at, 15.0 + n * 1.2, 2.0): continue
		var id := g.caves.size() + 1; if id > 228: return
		var st := {"id": id, "kind": "street", "at": at, "r": Vector2(half, 3), "known": false, "d": DigGen.far(at.x, at.y), "n": 0}; g.caves.append(st); var x0 := int(at.x) - half; var y0 := int(at.y) - 1
		for y in range(y0 - 8, y0 + 11):                                # brick everywhere first
			for x in range(x0 - 1, x0 + half * 2 + 1): if _may(x, y): g.mat[y * W + x] = DigGen.BRICK; g.floor_[y * W + x] = DigGen.F_BRICK
		st.n = g._box(x0 - 1, y0, half * 2 + 2, 3, id, DigGen.F_OWN if g.z == "desert" else DigGen.F_PATH)
		for side in 2:
			for k in n:
				if g.caves.size() > 234: return
				var rx := x0 + 1 + k * 10; var ry := y0 - 7 if side == 0 else y0 + 5; var hh := 5; var rid := g.caves.size() + 1; var door := rx + rng.randi_range(2, 5)
				var room := {"id": rid, "kind": "room", "at": Vector2(rx + 4, ry + 2.5), "r": Vector2(4, 2.5), "known": false, "d": st.d, "n": 0, "box": Rect2i(rx, ry, 8, hh), "door": Vector2i(door, y0 - 2 if side == 0 else y0 + 3), "north": side == 0}; g.caves.append(room)
				room.n = g._box(rx, ry, 8, hh, rid, DigGen.F_BRICK); g._box(door, y0 - 2 if side == 0 else y0 + 3, 2, 2, rid, DigGen.F_BRICK)
		return

# ------------------------------------------------------------------ wherever there is room
func _all_over() -> void:
	var many: Dictionary = MANY.duplicate(); many.merge(L.many, true)
	for kind in ["cavern", "pond", "scene", "spores", "spark", "mine", "shrine", "wagon", "trader", "cursed", "vault", "hermit", "spring", "garden", "den", "miner", "drill", "geode", "cistern", "gasroom", "lavaroom", "nest", "lode", "cave", "cache"]:
		var n := int(many.get(kind, 0))
		if kind in ["scene", "trader", "cursed", "vault", "hermit", "miner", "drill", "geode"]: g._scatter(kind, n, {"hermit": 40.0, "trader": 36.0, "miner": 44.0, "geode": 36.0, "drill": 40.0, "scene": 30.0}.get(kind, 60.0), 132.0); continue
		var z: Array = SIZE[kind]
		for k in n:
			if g.caves.size() > 212: return
			for t in 44:
				var r0 := rng.randf_range(float(z[0]), float(z[1])); var k_d := (k + rng.randf()) / float(n); var at := g._at(rng.randf() * TAU, sqrt(lerpf(float(z[4]) * float(z[4]), 134.0 * 134.0, k_d))); var r := Vector2(r0 * rng.randf_range(1.0, 1.35), r0 * rng.randf_range(0.75, 1.0))
				if g._clear_of(at, maxf(r.x, r.y) * 1.2, 3.2): g._cave(kind, at, r, float(z[2]), int(z[3])); break

# ------------------------------------------------------------------ what is worth digging for
func _veins() -> void:
	var list: Array = DigThemes.STUFF[g.z]
	for cy in range(2, H / 8 - 1):
		for cx in range(2, W / 8 - 1):
			var x := cx * 8 + rng.randi_range(0, 7); var y := cy * 8 + rng.randi_range(0, 7); var i := y * W + x; var d := DigGen.far(x, y); var m := int(g.mat[i]); var roll := rng.randf()
			if d < 13.0 or not m in [DigGen.SOIL, DigGen.STONE, DigGen.SLATE, DigGen.OWN]: continue
			var up := clampf((d - 20.0) / 120.0, 0.0, 1.0)
			for q in list:
				roll -= lerpf(float(q[1]), float(q[2]), up)
				if roll < 0.0: var vn: Array = DigGen.VEIN_N.get(int(q[0]), [1, 1]); g._vein(x, y, int(q[0]), rng.randi_range(int(vn[0]), int(vn[1]))); break
	for q in [[int(list[0][0]), 2, 16.0], [int(list[3][0]), 4, 19.0], [DigGen.CARD, 1, 21.0], [int(list[0][0]), 1, 24.0]]:      # something to begin with, near the landing
		for t in 60:
			var p := Vector2i(g._at(rng.randf() * TAU, float(q[2])).round())
			if int(g.mat[p.y * W + p.x]) == DigGen.SOIL and int(g.stuff[p.y * W + p.x]) == 0: g._vein(p.x, p.y, int(q[0]), int(q[1])); break

# ------------------------------------------------------------------ where the danger starts from (DigDanger)
func _marks() -> void:
	match String(g.th.danger):
		"bramble":                                                     # hearts of the brambles, in caverns and tunnels away from the landing
			var at: Array = g.caves.filter(func(c): return String(c.kind) in ["cave", "garden", "cavern", "den", "tunnel"] and float(c.d) > 34.0); for k in mini(16, at.size()): var c: Dictionary = at.pop_at(rng.randi_range(0, at.size() - 1)); g.marks.append({"kind": "heart", "cave": int(c.id)})
		"wasps":
			for k in 30:
				for t in 40:
					var p := Vector2i(g._at(rng.randf() * TAU, rng.randf_range(24.0, 134.0)).round()); var i := p.y * W + p.x
					if int(g.mat[i]) != DigGen.SOIL or int(g.stuff[i]) != 0: continue
					g._vein(p.x, p.y, DigGen.NEST, rng.randi_range(2, 3)); g.marks.append({"kind": "nest", "at": p}); break
