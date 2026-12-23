class_name CityPlan
## The plan of Inkhaven. 1.7.0: laid out by hand, lane by lane and house by house, in art_src/town_plan.py, which writes data/town.json:
## this only reads it. In the middle is Fountain Square, your shop on its north side. Gate Street comes down to it from the North Gate, Tavern
## Lane climbs west to the Old Quarter, Baker's Row falls away to the farms and the windmill, Harbor Street runs down to the quay, and the
## High Street goes south past the mill pond to the orchards. Everything is counted in tiles from the middle of the square.
const PLAZA := Rect2i(-12, -5, 25, 13)                  # the open floor of Fountain Square that is paved whatever the shape of its edge
const WALK := Rect2i(-58, -34, 116, 82)                 # the town proper: lanes, houses and yards. People keep inside it
const SQUARE := "tile"                                   # the square's flagstones (art92_cityout_ground.py)
const SETTS := "cobble"                                  # the setts of the streets
const NAMES := ["meadow", "path", "cobble", "tile", "water", "bridge"]
const GW := 200                                          # the ground is worked out once, on a grid this big, its corner this far from the middle
const GH := 170
const OX := 100
const OY := 60

static var _plan := {}
static var _ground := PackedByteArray()
static var SITES: Dictionary = plan().sites              # where each shop stands: the picture, and the top-left tile of its footprint
static var DECOR: Array = plan().props                   # [prop, x, y, tiles wide, tiles deep, is it in the way]

static func plan() -> Dictionary:
	if _plan.is_empty():
		_plan = JSON.parse_string(FileAccess.get_file_as_string("res://data/town.json"))
		for k in _plan.sites: _plan.sites[k] = [String(_plan.sites[k][0]), int(_plan.sites[k][1]), int(_plan.sites[k][2])]
		for it in _plan.props:
			for i in range(1, 6): it[i] = int(it[i])
	return _plan
static func spots(key: String) -> Dictionary:
	var out := {}
	for k in plan()[key]: out[k] = [int(plan()[key][k][0]), int(plan()[key][k][1])]
	return out
static func hall() -> Rect2i: var h: Array = plan().hall; return Rect2i(int(h[0]), int(h[1]), int(h[2]), int(h[3]))

static func line_of(p: Array, step := 0.4) -> PackedVector2Array:
	## A lane's points joined by a smooth curve through every one of them.
	var q: Array = p.map(func(v): return Vector2(float(v[0]), float(v[1]))); q.push_front(q[0]); q.append(q[-1]); var out := PackedVector2Array()
	for i in range(1, q.size() - 2):
		var a: Vector2 = q[i - 1]; var b: Vector2 = q[i]; var c: Vector2 = q[i + 1]; var d: Vector2 = q[i + 2]; var n := maxi(2, int(b.distance_to(c) / step))
		for k in n: var t := float(k) / n; out.append(0.5 * (2.0 * b + (c - a) * t + (2.0 * a - 5.0 * b + 4.0 * c - d) * t * t + (3.0 * b - a - 3.0 * c + d) * t * t * t))
	out.append(q[-1]); return out

static func _raster() -> void:
	## Lays the ground: tracks of earth, the paved lanes over them, then the square, the quay, the water and the jetties.
	_ground.resize(GW * GH)
	for kind in ["path", "cobble"]:
		for r in plan().roads:
			if String(r.k) != kind: continue
			var pts := line_of(r.p); var id := NAMES.find(kind); var nl := String(r.n).length()
			for k in pts.size():
				var w := float(r.w) + 0.28 * sin(k * 0.21 + nl) * (1.0 if kind == "cobble" else 0.6)      # no lane keeps to one width
				for ty in range(floori(pts[k].y - w), ceili(pts[k].y + w) + 1):
					for tx in range(floori(pts[k].x - w), ceili(pts[k].x + w) + 1):
						if Vector2(tx, ty).distance_squared_to(pts[k]) <= w * w + 0.3: _ground[(ty + OY) * GW + tx + OX] = id
	for kinds in [["cobble", "tile"], ["water"], ["bridge"]]:
		for a in plan().areas:
			if not String(a.k) in kinds: continue
			var poly := PackedVector2Array()
			for v in a.p: poly.append(Vector2(float(v[0]), float(v[1])))
			var lo := poly[0]; var hi := poly[0]
			for v in poly: lo = lo.min(v); hi = hi.max(v)
			var inside := {}
			for ty in range(maxi(-OY, floori(lo.y)), mini(GH - OY, ceili(hi.y) + 1)):
				for tx in range(maxi(-OX, floori(lo.x)), mini(GW - OX, ceili(hi.x) + 1)):
					if Geometry2D.is_point_in_polygon(Vector2(tx + 0.5, ty + 0.5), poly): inside[Vector2i(tx, ty)] = true
			for t in inside:
				var k := String(a.k)
				if String(a.rim) != "" and not (inside.has(t + Vector2i.RIGHT) and inside.has(t + Vector2i.LEFT) and inside.has(t + Vector2i.UP) and inside.has(t + Vector2i.DOWN)): k = String(a.rim)
				_ground[(t.y + OY) * GW + t.x + OX] = NAMES.find(k)

static func ground(dx: int, dy: int) -> String:
	## What lies underfoot at a tile: SQUARE is the warm flagstones of the square and the forecourts, SETTS the stone setts of the lanes, "path"
	## a track of beaten earth, "water" the harbor and the pond, "bridge" a jetty's planks, "meadow" everything that grows.
	if dx < -OX or dy < -OY or dx >= GW - OX or dy >= GH - OY: return "meadow"
	if _ground.is_empty(): _raster()
	return NAMES[_ground[(dy + OY) * GW + dx + OX]]

static func street(dx: int, dy: int) -> bool: return ground(dx, dy) != "meadow"

static func houses() -> Array:
	## Every house: [{id, tx, ty, face, tw, th}]. "f" has its door toward us, "b" stands on the south side of its lane with its back to us, "l" and "r" are side-on, the door in the wall on that side.
	return plan().houses.map(func(h): return {"id": String(h[0]), "tx": int(h[1]), "ty": int(h[2]), "face": String(h[0]).right(1), "tw": int(DB.batlas[String(h[0])].tw), "th": int(DB.batlas[String(h[0])].th)})

static func built() -> Array:
	## The ground every building stands on, for the map: Rect2i each.
	var out := [Rect2i(-9, -11, 18, 6), hall()]
	for h in houses(): out.append(Rect2i(h.tx, h.ty, h.tw, h.th))
	for k in SITES: var d: Dictionary = DB.batlas[SITES[k][0]]; out.append(Rect2i(SITES[k][1], SITES[k][2], int(d.tw), int(d.th)))
	for v in spots("lots").values(): out.append(Rect2i(v[0], v[1], 4, 2))
	return out
