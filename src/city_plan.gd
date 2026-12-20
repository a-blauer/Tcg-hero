class_name CityPlan
## The street plan of Inkhaven. In the middle is Fountain Square, your shop on its north side. You can walk the square, the shops and
## greens round it and the lanes of houses beyond; every street out of that quarter is closed off, and carries on past the barrier.
##
## Everything is counted in tiles from the middle of the square. A house fronts its street, so which way it is drawn depends on
## which edge of its block it stands on: "f" door toward us, "b" back toward us, "l"/"r" end-on with the door in the left/right wall.

const VS := [-68, -50, -32, -14, 14, 32, 50, 68]        # streets that run up the screen: the tile each is centred on (three tiles wide)
const HS := [-62, -46, -30, -14, 2, 22, 38, 54, 70]     # streets that run across
## 0.55.0: the quarter you walk is laid out by hand, and is twice the size it was. In the middle is Fountain Square, paved from edge
## to edge, with the shops you deal with every day standing round it. Past the shops are greens: a tavern garden, an orchard, a herb
## garden, the sky dock. Beyond the greens, along the four outer lanes, are the houses, one row to a lane with gardens behind.
## Past the barriers the old grid of streets carries on, block after block, as it always did.
const PLAZA := Rect2i(-15, -5, 31, 15)                  # Fountain Square: x -15..15, y -5..9
const WALK := Rect2i(-48, -28, 97, 65)                  # as far as you can go: x -48..48, y -28..36
const SEEN := Rect2i(-72, -44, 145, 97)                 # as far as the eye ever reaches from inside WALK: houses are only stood up in here
const CORE := Rect2i(-30, -12, 61, 33)                  # the shops and the greens: no houses in here (x -30..30, y -12..20)
const HIGH := [0, 10, 21]                               # the High Street: x, and the rows it runs from and to, south of the square
const DOCK := Rect2i(16, -11, 11, 6)                    # the paved yard of the sky dock, off the north-east corner of the square
const PAVED := [Rect2i(16, -11, 11, 6), Rect2i(2, 17, 10, 3), Rect2i(-12, -6, 24, 1)]      # the dock yard, the forecourt of the Grand Hall, the step before the north row

## Where each shop stands: the picture, and the top-left tile of its footprint. North of the square: the Guild, your own shop, the
## Exchange. West: the tavern and the bakery, their doors on the square. East: the smith and the apothecary. On the square itself the
## two stalls, in its lower corners. The outfitter is a few doors along East Street, and your rival is down the High Street on Mill Row.
const SITES := {      # 0.85.0: every shop its own building, twice the size, all facing the street
	"guild": ["city2_guild", -17, -10],
	"exchange": ["city2_exchange", 8, -10],
	"tavern": ["city2_tavern", -27, -5],
	"bakery": ["city2_bakery", -25, 5],
	"smith": ["city2_smith", 18, -5],
	"apoth": ["city2_apoth", 18, 5],
	"outfit": ["city2_outfit", 24, 5],
	"market": ["npc_stall2_market", -13, 6],
	"stable": ["npc_stall2_stable", 10, 6],
	"rival": ["city2_rival", -11, 17],
	"arena": ["city2_arena", 35, -4]}      # 1.2.0: the Champions' Hall, at the east end of East Street, its doors on the street

## What stands on the greens and the square, placed by hand: [prop, x, y, tiles wide, tiles deep].
const DECOR := [      # 0.85.0: what was in the way of the bigger shops was moved or taken up
	["fountain_square", -3, 1, 6, 2], ["bench", -7, 3, 2, 1], ["bench", 6, 3, 2, 1], ["bench", -1, 6, 2, 1], ["lamp", -14, -4, 1, 1],
	["lamp", 14, -4, 1, 1], ["lamp", -7, -4, 1, 1], ["lamp", 7, -4, 1, 1], ["banner_meadow", -8, -5, 1, 1], ["banner_coast", 6, -5, 1, 1],
	["flowerbed", -5, 9, 2, 1], ["flowerbed", 4, 9, 2, 1], ["tree_oak1", -27, -10, 1, 1], ["tree_oak0", -21, -11, 1, 1], ["lamp", -19, -8, 1, 1],
	["tree_blossom0", -28, 6, 1, 1], ["tree_blossom0", -22, 11, 1, 1], ["tree_blossom0", -28, 14, 1, 1], ["tree_blossom0", -19, 14, 1, 1], ["bench", -24, 14, 2, 1],
	["hay_bale", -29, 10, 1, 1], ["tree_oak0", -11, 12, 1, 1], ["tree_maple0", -5, 13, 1, 1], ["flowerbed", -8, 11, 2, 1], ["well", -12, 15, 1, 1],
	["lamp", -3, 11, 1, 1], ["lamp", 2, 11, 1, 1], ["tree_oak0", 27, -3, 1, 1], ["tree_maple0", 28, 0, 1, 1], ["bench", 20, 11, 2, 1],
	["tree_oak1", 25, 13, 1, 1], ["well", 28, 12, 1, 1], ["banner_coast", 34, 0, 1, 1], ["banner_meadow", 46, 0, 1, 1], ["lamp", 37, 4, 1, 1], ["lamp", 43, 4, 1, 1], ["lamp", 26, -11, 1, 1], ["crate", 25, -10, 1, 1], ["crate", 25, -9, 1, 1],
	["tree_oak0", 29, -9, 1, 1], ["tree_oak0", 12, 12, 1, 1], ["tree_blossom0", 12, 16, 1, 1], ["lamp", 2, 20, 1, 1], ["lamp", -3, 20, 1, 1],
	["bench", -24, -9, 2, 1], ["barrel", -20, -10, 1, 1], ["tree_blossom0", -26, 12, 1, 1], ["tree_blossom0", -20, 12, 1, 1], ["flowerbed", 24, 11, 2, 1],
	["flowerbed", 27, 11, 2, 1], ["crate", 26, -5, 1, 1], ["crate", 26, -4, 1, 1], ["banner_crystal", 17, -12, 1, 1]]      # 0.92.0: fountain_square: the square's own, bigger fountain with a lamp either side (only its basin is in the way)

static func _old_grid(dx: int, dy: int) -> bool:
	for x in VS:
		if absi(dx - int(x)) <= 1: return true
	for y in HS:
		if absi(dy - int(y)) <= 1: return true
	return false

const SQUARE := "tile"                                   # 0.92.0: the city's own paving (art92_cityout_ground.py): the square's flagstones
const SETTS := "cobble"                                  # and the setts of its streets
static func ground(dx: int, dy: int) -> String:
	## What lies underfoot at a tile: SQUARE is the warm flagstones of the square and the forecourts, SETTS the stone setts of the streets,
	## "meadow" a green or a garden. 0.92.0: the city has grounds of its own (it borrowed a dungeon's floors before); the square is paved
	## edge to edge round its fountain, with a border of setts.
	var p := Vector2i(dx, dy)
	if PLAZA.has_point(p):
		if dx == PLAZA.position.x or dx == PLAZA.end.x - 1 or dy == PLAZA.position.y or dy == PLAZA.end.y - 1: return SETTS      # a border of setts
		return SQUARE
	if not WALK.has_point(p): return SETTS if _old_grid(dx, dy) else "meadow"
	if absi(absi(dx) - 14) <= 1: return SETTS                             # the two lanes either side of the square, straight
	if absi(dx - west_lane(dy)) <= 1 or absi(dx - east_lane(dy)) <= 1: return SETTS      # West Lane and East Lane, which bend
	if absi(dy - north_lane(dx)) <= 1 or absi(dy - 22) <= 1: return SETTS  # North Lane, which bends too, and Mill Row, right across
	if absi(dy - 2) <= 1 and absi(dx) >= 16: return SETTS                 # West Street and East Street, from the sides of the square
	if absi(dx - int(HIGH[0])) <= 1 and dy >= int(HIGH[1]) and dy <= int(HIGH[2]): return SETTS
	for i in PAVED.size():
		if (PAVED[i] as Rect2i).has_point(p): return SETTS if i == 0 else SQUARE      # the dock yard in setts; the Grand Hall's forecourt and the step before the north row in flagstones
	return "path" if footpaths().has(p) else "meadow"

## 1.1.1: the three outer lanes are not ruled lines: each leans a tile out of true for a stretch and comes back, as a lane does that was
## a track before it was paved. They are straight again where they leave the quarter, so they meet the streets beyond.
static func _lean(v: int, lo: int, hi: int, ph: float) -> int:
	if v < lo + 4 or v > hi - 4: return 0
	return 1 if sin(v * 0.14 + ph) + 0.45 * sin(v * 0.33 + ph * 2.0) > 0.2 else 0
static func west_lane(dy: int) -> int: return -32 + _lean(dy, WALK.position.y, WALK.end.y, 0.6)      # leans toward the square
static func east_lane(dy: int) -> int: return 32 - _lean(dy, WALK.position.y, WALK.end.y, 2.9)
static func north_lane(dx: int) -> int: return -14 - _lean(dx, WALK.position.x, WALK.end.x, 1.7)      # leans away from the shops' back walls

## The quarter is not all streets either. Behind the houses a worn footpath wanders right round it: along the back gardens to the
## north and the south, and down through the greens to the west and the east, crossing the lanes where it meets them. Nothing is built or
## planted on it, so the gardens and the trees arrange themselves along it.
static var _foot := {}
static func footpaths() -> Dictionary:
	if not _foot.is_empty(): return _foot
	var lay := func(a: Vector2i) -> void: _foot[a] = true
	var prev := Vector2i(-999, 0)
	for x in range(-46, 47):                                          # the back path north of North Lane, and the one south of Mill Row
		for row in [[-24.0, 1.7, 0.21, 0.4], [31.5, 1.9, 0.17, 2.1]]:
			var y := roundi(float(row[0]) + float(row[1]) * sin(x * float(row[2]) + float(row[3])) + 0.8 * sin(x * 0.53 + float(row[3]) * 2.0))
			var y0 := roundi(float(row[0]) + float(row[1]) * sin((x - 1) * float(row[2]) + float(row[3])) + 0.8 * sin((x - 1) * 0.53 + float(row[3]) * 2.0))
			lay.call(Vector2i(x, y))
			if x > -46 and y != y0: lay.call(Vector2i(x, y0))             # so it never steps corner to corner
	for y in range(-24, 33):                                          # and down through the greens either side
		for col in [[-43.0, 1.6, 0.19, 1.0], [43.0, 1.6, 0.23, 3.0]]:
			var x := roundi(float(col[0]) + float(col[1]) * sin(y * float(col[2]) + float(col[3])) + 0.7 * sin(y * 0.47 + float(col[3])))
			var x0 := roundi(float(col[0]) + float(col[1]) * sin((y - 1) * float(col[2]) + float(col[3])) + 0.7 * sin((y - 1) * 0.47 + float(col[3])))
			lay.call(Vector2i(x, y))
			if y > -24 and x != x0: lay.call(Vector2i(x0, y))
	for hx in range(33, 48):                                          # (not under the Champions' Hall)
		for hy in range(-8, 1): _foot.erase(Vector2i(hx, hy))
	return _foot

static func street(dx: int, dy: int) -> bool: return ground(dx, dy) != "meadow"

static func blocks() -> Array:
	## Every block of houses beyond the barriers that can be seen: Rect2i of its ground, inside the streets round it. (Inside WALK nothing is left to chance: see houses().)
	var out := []; var xs: Array = [-86] + VS + [86]; var ys: Array = [-80] + HS + [86]
	for i in xs.size() - 1:
		for j in ys.size() - 1:
			var r := Rect2i(int(xs[i]) + 2, int(ys[j]) + 2, int(xs[i + 1]) - int(xs[i]) - 3, int(ys[j + 1]) - int(ys[j]) - 3)
			if r.intersects(SEEN) and not WALK.grow(1).intersects(r) and r.position.y > World.WALL_DY + 2: out.append(r)
	return out

static func gardens() -> Array:
	## The ground behind the houses of the four outer lanes: Rect2i each, for trees and flowerbeds. Never the shops, never the greens.
	return [Rect2i(-47, -27, 14, 7), Rect2i(-29, -27, 13, 7), Rect2i(-11, -27, 22, 7), Rect2i(17, -27, 13, 7), Rect2i(35, -27, 13, 7),
		Rect2i(-47, 28, 14, 8), Rect2i(-29, 28, 13, 8), Rect2i(-11, 28, 22, 8), Rect2i(17, 28, 13, 8), Rect2i(35, 28, 13, 8),
		Rect2i(-47, -11, 9, 11), Rect2i(-47, 5, 9, 15), Rect2i(39, -11, 9, 4), Rect2i(39, 5, 9, 15)]      # (1.2.0: the Champions' Hall took the south of the north-east garden)

static func houses(seed_v: int, taken: Array) -> Array:
	## The houses in sight: [{id, tx, ty, face, tw, th}]. Inside the quarter they stand only along the outer lanes, one row to a lane, each
	## with its door on the lane: fronts along North Lane, backs along Mill Row, gable ends down West Lane and East Lane. Beyond the barriers
	## the blocks are filled as before. Nothing is put where a shop, a street or the square already is.
	var rng := RandomNumberGenerator.new(); rng.seed = seed_v; var out := []
	var put := func(face: String, tx: int, ty: int) -> void:
		var tw := 4 if face in ["f", "b"] else 3; var th := 3 if face in ["f", "b"] else 4; var r := Rect2i(tx, ty, tw, th)      # 0.85.0: bigger houses
		if not SEEN.encloses(r) or ty <= World.WALL_DY + 3: return
		for t in taken:
			if (t as Rect2i).grow(1).intersects(r): return
		for dx in tw:
			for dy in th:
				if street(tx + dx, ty + dy): return
		out.append({"id": "row%d_%s" % [rng.randi() % 12, face], "tx": tx, "ty": ty, "face": face, "tw": tw, "th": th}); taken.append(r)
	# the four lanes of the quarter: a house every five or six tiles, a garden's width between each and the next
	for seg in [[-46, -35], [-28, -17], [-10, 9], [18, 29], [36, 46]]:
		var x := int(seg[0])
		var pair := rng.randf() < 0.5
		while x + 4 <= int(seg[1]) + 1:
			put.call("f", x, north_lane(x + 2) - 4 - (1 if rng.randf() < 0.4 else 0))        # North Lane: doors on the lane, facing us. 1.1.1: some stand a step back from it,
			put.call("b", x, 25 + (1 if rng.randf() < 0.4 else 0))         # Mill Row, south side: backs to us, doors on the row
			x += 5 if pair else 7 + (1 if rng.randf() < 0.5 else 0); pair = not pair      # and they stand in twos, a yard's width between one pair and the next
	for seg in [[-11, -3], [6, 18]]:
		var y := int(seg[0])
		while y + 3 <= int(seg[1]) + 1:
			put.call("f", west_lane(y + 2) - 5, y); put.call("f", east_lane(y + 2) + 2, y); y += 7 + (1 if rng.randf() < 0.4 else 0)      # West Lane and East Lane. 1.1.0: fronts to us here too: the end-on houses were drawn at a slant no house stands at
	for b in blocks():                                                    # and the city beyond, as dense as a city is
		var r: Rect2i = b
		if r.size.x < 3 or r.size.y < 3: continue
		var x := r.position.x
		while x + 4 <= r.end.x:
			put.call("f", x, r.end.y - 3); x += 4 + (1 if rng.randf() < 0.3 else 0)
		if r.size.y >= 7:
			x = r.position.x + (1 if rng.randf() < 0.5 else 0)
			while x + 4 <= r.end.x:
				put.call("b", x, r.position.y + 1); x += 4 + (1 if rng.randf() < 0.35 else 0)
		if r.size.x >= 8 and r.size.y >= 10:
			var y := r.position.y + 4
			while y + 4 <= r.end.y - 3:
				put.call("f", r.position.x, y); put.call("f", r.end.x - 4, y); y += 4 + (1 if rng.randf() < 0.4 else 0)
	return out

static func exits() -> Array:
	## Where each street leaves the quarter you can walk: [{tx, ty, across}] for the middle tile of the barrier; across = it blocks a street running up the screen.
	var out := []; var x0 := WALK.position.x - 1; var x1 := WALK.end.x; var y0 := WALK.position.y - 1; var y1 := WALK.end.y
	for x in VS:
		if int(x) > x0 and int(x) < x1: out.append({"tx": int(x), "ty": y0, "across": true}); out.append({"tx": int(x), "ty": y1, "across": true})
	for y in HS:
		if int(y) > y0 and int(y) < y1: out.append({"tx": x0, "ty": int(y), "across": false}); out.append({"tx": x1, "ty": int(y), "across": false})
	return out
