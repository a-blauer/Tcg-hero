class_name MapPaint
## 0.88.0: the map, drawn as a map and not as a picture of the tiles: a sheet of parchment with the land washed in each zone's own color (muted toward the
## paper), the sea in a soft ink blue with lines drawn round every shore, an inked coastline with a pale strand inside it, woods drawn as little trees,
## cliffs in sepia, and the city laid out as a town plan. Zones nobody has walked into yet are left as blank parchment, hatched over. MapView draws
## the roads, the marks and the names on top of it; the minimap takes its colors from here too, so the two read as one map.

const PAPER := Color("e8dab4")
const INK := Color("4a3828")                     # coastlines, cliffs, outlines
const SEA := Color("86b2c0")
const SHOAL := Color("a9cdcc")
const DEEP := Color("74a0b6")
const LINE := Color("6890a4")                    # the lines drawn round a shore, out in the water
const SAND := Color("eedfae")
const LAVA := Color("c8573a")
const ICE := Color("dde9ea")
const STONE := Color("8c7a64")
const STREET := Color("f1e4c0")

static func zone_tint(w: World, ab: int) -> Color:
	## A zone's land on the map: its ground's own color, washed toward the paper.
	var c: Color = w.gcol[Lands.base_of(w, World.ALLB[ab])] if DB.BIOME.has(World.ALLB[ab]) else Color("9ccc65")      # 1.18.0: of what its land is drawn as
	c = Color.from_hsv(c.h, c.s * 0.62, minf(1.0, c.v * 1.04)); return PAPER.lerp(c, 0.58)

static func paper(w: World, nm: String, wpx: int, hidden: Array = []) -> ImageTexture:
	## The map of a place (a zone, a region, the city, an isle) at a width in pixels, drawn the first time it is asked for. hidden: zones left blank.
	var key := "paper:%s:%d:%s" % [nm, wpx, ",".join(hidden)]
	if w.charts.has(key): return w.charts[key]
	var r: Rect2i = w.chart_rect(nm); var step := float(r.size.x) / float(wpx); var hpx := int(round(r.size.y / step)); var n := wpx * hpx
	var kind := PackedByteArray(); kind.resize(n)                 # 0 land, 1 water, 2 lava, 3 rock, 4 ice, 5 street, 6 paving, 7 the city wall
	var zb := PackedByteArray(); zb.resize(n); var wood := PackedFloat32Array(); wood.resize(n); var veil := PackedByteArray(); veil.resize(n)
	var hide_b := {}
	for hb in hidden: hide_b[World.ALLB.find(String(hb))] = true
	var trees := _trees(w)                                        # where trees stand, four tiles to a cell
	for y in hpx:
		for x in wpx:
			var cx := int((r.position.x + (x + 0.5) * step) / 4.0); var cy := int((r.position.y + (y + 0.5) * step) / 4.0)
			if cx >= 0 and cy >= 0 and cx < World.N / 4 and cy < World.OH / 4: wood[y * wpx + x] = float(trees[cy * (World.N / 4) + cx]) * step * step / 16.0
	var city := nm == "city"
	var town_kind := func(t: Vector2i) -> int:
		var g: int = w._tile(t.x, t.y)
		return 1 if g == w.gi.water else (5 if g == w.gi.ruin_floor or g == int(w.gi.get(CityPlan.SETTS, -1)) else (6 if g == w.gi.tomb_floor or g == int(w.gi.get(CityPlan.SQUARE, -1)) else (7 if g == w.gi.ruin_wall else (8 if g == w.gi.path else 0))))
	var at := func(x: int, y: int) -> void:                        # the ground at one pixel, from the land itself
		if city:                                                   # 1.17.0: the town is drawn larger than its tiles: each spot goes to whichever of the four tiles round it weigh most, so lanes and shores run smooth
			var fx := r.position.x + (x + 0.5) * step - 0.5; var fy := r.position.y + (y + 0.5) * step - 0.5; var tx := int(floor(fx)); var ty := int(floor(fy)); fx -= tx; fy -= ty
			var ks: Array = [town_kind.call(Vector2i(tx, ty)), town_kind.call(Vector2i(tx + 1, ty)), town_kind.call(Vector2i(tx, ty + 1)), town_kind.call(Vector2i(tx + 1, ty + 1))]
			var ws := [(1.0 - fx) * (1.0 - fy), fx * (1.0 - fy), (1.0 - fx) * fy, fx * fy]; var best := 0; var most := -1.0
			for a in 4:
				var sum := 0.0
				for b in 4: if ks[b] == ks[a]: sum += ws[b]
				if sum > most: most = sum; best = ks[a]
			kind[y * wpx + x] = best; w._tile(tx, ty); zb[y * wpx + x] = w._tb; return
		var t := Vector2i(r.position.x + int((x + 0.5) * step), r.position.y + int((y + 0.5) * step)); var g: int = w._tile(t.x, t.y); var i := y * wpx + x; zb[i] = w._tb
		if t.y < World.OH and t.y >= 0 and Lands.border(w, t.y) >= 0: zb[i] = Lands.look(w, t.y * World.N + clampi(t.x, 0, World.N - 1))      # 1.18.0: round those borders it goes by the barrier, as on the land
		var k := 0
		if g == w.gi.water: k = 1
		elif g == w.gi.lava: k = 2
		elif city and (g == w.gi.ruin_floor or g == int(w.gi.get(CityPlan.SETTS, -1))): k = 5      # 0.92.0: the city's own paving
		elif city and (g == w.gi.tomb_floor or g == int(w.gi.get(CityPlan.SQUARE, -1))): k = 6
		elif g == w.gi.ruin_wall: k = 7
		kind[i] = k
	var xs := []; var ys := []                                     # every other pixel first; the ones between are read only where those either side differ
	for x in range(0, wpx, 2): xs.append(x)
	if (wpx - 1) % 2 == 1: xs.append(wpx - 1)
	for y in range(0, hpx, 2): ys.append(y)
	if (hpx - 1) % 2 == 1: ys.append(hpx - 1)
	for y in ys:
		for x in xs: at.call(x, y)
	for y in hpx:
		var y0: int = y if y % 2 == 0 or y == hpx - 1 else y - 1; var y1: int = y if y % 2 == 0 or y == hpx - 1 else y + 1
		for x in wpx:
			if (x % 2 == 0 or x == wpx - 1) and (y % 2 == 0 or y == hpx - 1): continue
			var x0: int = x if x % 2 == 0 or x == wpx - 1 else x - 1; var x1: int = x if x % 2 == 0 or x == wpx - 1 else x + 1
			var a := y0 * wpx + x0; var bq := y0 * wpx + x1; var cq := y1 * wpx + x0; var dq := y1 * wpx + x1; var i := y * wpx + x
			if kind[a] == kind[bq] and kind[a] == kind[cq] and kind[a] == kind[dq] and zb[a] == zb[bq] and zb[a] == zb[cq] and zb[a] == zb[dq]: kind[i] = kind[a]; zb[i] = zb[a]
			else: at.call(x, y)
	if not hide_b.is_empty():
		for i in n: veil[i] = 1 if hide_b.has(zb[i]) else 0
	if not city:                                                   # what was laid by hand, shape by shape in the order it was laid (as the ground itself is)
		var seen := {}; var todo := []
		for by in range(maxi(0, r.position.y) / World.BUCKET, (r.end.y - 1) / World.BUCKET + 1):
			for bx in range(maxi(0, r.position.x) / World.BUCKET, (r.end.x - 1) / World.BUCKET + 1):
				for st in w.plan_stamps.get(by * 1000 + bx, []):
					if not seen.has(st.n) and String(st.g) in ["water", "lava", "land", "rock", "ice"]: seen[st.n] = true; todo.append(st)
		todo.sort_custom(func(p, q): return int(p.n) < int(q.n))
		for st in todo:
			var g2 := String(st.g)
			for y in range(maxi(0, int((st.y0 - r.position.y) / step)), mini(hpx, int((st.y1 - r.position.y) / step) + 1)):
				for x in range(maxi(0, int((st.x0 - r.position.x) / step)), mini(wpx, int((st.x1 - r.position.x) / step) + 1)):
					var t := Vector2i(r.position.x + int((x + 0.5) * step), r.position.y + int((y + 0.5) * step))
					if t.y >= World.SY or not w._plan_in(st, t.x, t.y): continue
					var i := y * wpx + x; var k := kind[i]
					match g2:
						"water": if k != 3: kind[i] = 1
						"lava": if k != 3: kind[i] = 2
						"rock": kind[i] = 3
						"ice": if k <= 1: kind[i] = 4
						"land": if k == 1 or k == 2: kind[i] = 0
	var calm := kind.duplicate()                                  # a lone speck of water or land is noise at this size: it takes after its neighbors
	for y in range(1, hpx - 1):
		for x in range(1, wpx - 1):
			var i := y * wpx + x; var k0 := kind[i]
			if k0 > 1: continue
			var u := i - wpx; var dn := i + wpx
			var s := int(kind[u - 1] == 1) + int(kind[u] == 1) + int(kind[u + 1] == 1) + int(kind[i - 1] == 1) + int(k0 == 1) + int(kind[i + 1] == 1) + int(kind[dn - 1] == 1) + int(kind[dn] == 1) + int(kind[dn + 1] == 1)
			if s >= 7 and k0 == 0: calm[i] = 1
			elif s <= 2 and k0 == 1: calm[i] = 0
	kind = calm
	var far := PackedByteArray(); far.resize(n)                    # how far each pixel of water is from land, and each pixel of land from water (two sweeps)
	var near := PackedByteArray(); near.resize(n)
	for i in n:
		var wt: bool = kind[i] == 1 or kind[i] == 2
		far[i] = 60 if wt else 0; near[i] = 0 if wt else 60
	for y in hpx:
		for x in wpx:
			var i := y * wpx + x
			if x > 0: far[i] = mini(far[i], far[i - 1] + 1); near[i] = mini(near[i], near[i - 1] + 1)
			if y > 0: far[i] = mini(far[i], far[i - wpx] + 1); near[i] = mini(near[i], near[i - wpx] + 1)
	for y in range(hpx - 1, -1, -1):
		for x in range(wpx - 1, -1, -1):
			var i := y * wpx + x
			if x < wpx - 1: far[i] = mini(far[i], far[i + 1] + 1); near[i] = mini(near[i], near[i + 1] + 1)
			if y < hpx - 1: far[i] = mini(far[i], far[i + wpx] + 1); near[i] = mini(near[i], near[i + wpx] + 1)
	var tint := []
	for b in World.ALLB.size(): tint.append(zone_tint(w, b))
	var img := Image.create(wpx, hpx, false, Image.FORMAT_RGB8)
	for y in hpx:
		for x in wpx:
			var i := y * wpx + x; var k := kind[i]; var c: Color
			if k == 1:
				var d := far[i]
				c = SHOAL if d <= 2 else (SEA.lerp(SHOAL, 0.35) if d <= 5 else (SEA if d <= 10 else DEEP))
				if d == 3 or d == 7: c = LINE                         # lines round the shore, as an old chart has them
				elif d >= 12 and (y % 7 == 3) and ((x + (y / 7) * 5) % 19) < 3: c = c.lightened(0.12)      # a stroke of swell far out
			elif k == 2: c = LAVA if far[i] >= 2 else LAVA.darkened(0.25)
			elif k == 3: c = STONE
			elif k == 5: c = STREET
			elif k == 6: c = Color("e6cf9c")
			elif k == 7: c = INK
			elif k == 8: c = STREET.lerp(tint[zb[i]], 0.35)
			else:
				var za := zb[maxi(0, y - 3) * wpx + x]; var zz := zb[mini(hpx - 1, y + 3) * wpx + x]
				if za == zz and za == zb[i]: c = tint[za]
				else:
					var acc := Color(0, 0, 0); var m := 0               # the zone's tint, shaded into the next up and down the column
					for dy in range(-3, 4):
						var cc: Color = tint[zb[clampi(y + dy, 0, hpx - 1) * wpx + x]]; acc.r += cc.r; acc.g += cc.g; acc.b += cc.b; m += 1
					c = Color(acc.r / m, acc.g / m, acc.b / m)
				if k == 4: c = ICE
				if near[i] == 1: c = INK                                 # the coastline, inked
				elif near[i] == 2: c = c.lerp(SAND, 0.6)                 # and a pale strand inside it
				else:
					var nl := w.n_land.get_noise_2d((r.position.x + x * step) * 1.1, (r.position.y + y * step) * 1.1)
					c = c.lightened(0.05) if nl > 0.18 else (c.darkened(0.04) if nl < -0.22 else c)      # the lie of the land, faintly (0.92.0: no speckled grain of paper any more)
			img.set_pixel(x, y, c)
	for y in range(1, hpx - 1):                                    # cliffs: grey stone, lit along the top, with their shadow on the ground below
		for x in range(1, wpx - 1):
			var i := y * wpx + x
			if kind[i] == 3:
				img.set_pixel(x, y, STONE.lightened(0.28) if kind[i - wpx] != 3 else (STONE if kind[i + wpx] == 3 else STONE.darkened(0.12)))
			elif kind[i] == 0 and kind[i - wpx] == 3: img.set_pixel(x, y, img.get_pixel(x, y).darkened(0.16))
	if city: _city(w, r, step, img)
	var wm := PackedByteArray(); wm.resize(n)                      # woods: where the trees stand thick, a canopy with its edge drawn in
	var thr := 1.6 * step * step / 16.0 + 0.6
	for y in range(1, hpx - 1):
		for x in range(1, wpx - 1):
			var i := y * wpx + x
			if kind[i] != 0 or near[i] <= 2: continue
			var wd := 0.0
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]: wd += wood[(y + dy) * wpx + x + dx]
			if wd >= thr: wm[i] = 1
	for y in range(1, hpx - 1):
		for x in range(1, wpx - 1):
			var i := y * wpx + x
			if wm[i] == 0: continue
			var base: Color = img.get_pixel(x, y); var leaf := base.lerp(Color("3c5a32"), 0.32); var h := (x * 7349 + y * 1913 + (x * y) % 7) % 9
			var c := leaf
			if wm[i - wpx] == 0 or wm[i - 1] == 0 or wm[i + 1] == 0: c = leaf.lightened(0.1)          # the sunlit rim of the wood
			if wm[i + wpx] == 0: c = leaf.darkened(0.3)                                                    # and its shadow side
			elif h == 0 or h == 4: c = leaf.darkened(0.18)                                                 # the crowns
			elif h == 2: c = leaf.lightened(0.12)
			img.set_pixel(x, y, c)
	for y in hpx:                                                  # a zone nobody has been to: blank parchment, hatched across
		for x in wpx:
			var i := y * wpx + x
			if veil[i] == 0: continue
			var c := PAPER.darkened(0.06) if kind[i] == 1 else PAPER
			if (x + y) % 6 == 0: c = c.darkened(0.1)
			img.set_pixel(x, y, c)
	for y in hpx:                                                  # the edges of the sheet, a little darker (0.92.0: in two clean steps)
		for x in wpx:
			var e := minf(minf(x, wpx - 1 - x), minf(y, hpx - 1 - y))
			if e < 4.0: img.set_pixel(x, y, img.get_pixel(x, y).darkened(0.09 if e < 2.0 else 0.045))
	for y in hpx:                                                  # 0.92.0: every pixel of the map is a palette colour
		for x in wpx: img.set_pixel(x, y, pal(img.get_pixel(x, y)))
	w.charts[key] = ImageTexture.create_from_image(img); return w.charts[key]

static var tree_grid := PackedByteArray(); static var tree_stamp := -1
static func _trees(w: World) -> PackedByteArray:
	## How many trees were set down by hand in each four-by-four square of the overworld (counted once each time the land is laid).
	if tree_stamp == w.chart_stamp and not tree_grid.is_empty(): return tree_grid
	tree_grid = PackedByteArray(); tree_grid.resize((World.N / 4) * (World.OH / 4)); tree_stamp = w.chart_stamp
	for i in w.placed:
		var id := String(w.placed[i])
		if not w.tree_like(id): continue
		var o := (int(i) / World.N / 4) * (World.N / 4) + (int(i) % World.N) / 4
		if o < tree_grid.size(): tree_grid[o] = mini(255, tree_grid[o] + 1)
	return tree_grid

static func _city(w: World, r: Rect2i, step: float, img: Image) -> void:
	## The city as a town plan: every house from above, among the lanes drawn above. 1.17.0: roofs in the town's own colors with a ridge, a lit side and a
	## shadow; a kerb along the streets; and the trees where they stand. (Every house was the same hatched red box.)
	var W := img.get_width(); var H := img.get_height(); var kerb := []
	for y in range(1, H - 1):
		for x in range(1, W - 1):
			var c := img.get_pixel(x, y)
			if c != STREET and c != Color("e6cf9c"): continue
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var q := img.get_pixel(x + d.x, y + d.y)
				if q != STREET and q != Color("e6cf9c"): kerb.append(Vector2i(x, y)); break
	for q in kerb: img.set_pixel(q.x, q.y, STREET.darkened(0.24))
	var roofs := ["b4654a", "5a6a8a", "8a5a3c", "4a8280", "a87848", "7a5a8a", "9a5048", "566478"]
	for b in CityPlan.built():
		var br: Rect2i = b; var a := Vector2(World.CITY_MID + br.position - r.position) / step; var z := Vector2(World.CITY_MID + br.end - r.position) / step
		var x0 := maxi(1, int(a.x)); var y0 := maxi(1, int(a.y)); var x1 := mini(W - 3, int(z.x)); var y1 := mini(H - 3, int(z.y))
		if x1 - x0 < 3 or y1 - y0 < 3: continue
		var roof := Color(String(roofs[posmod(br.position.x * 7 + br.position.y * 3, roofs.size())])); var wide := x1 - x0 >= y1 - y0; var mid := (y0 + y1) / 2 if wide else (x0 + x1) / 2
		for y in range(y0 + 2, y1 + 3): for x in range(x0 + 2, x1 + 3): if x > x1 or y > y1: img.set_pixel(x, y, img.get_pixel(x, y).darkened(0.22))
		for y in range(y0, y1 + 1):
			for x in range(x0, x1 + 1):
				var along := y if wide else x; var c := roof.lightened(0.14) if along < mid else (roof.lightened(0.34) if along == mid else roof.darkened(0.10))
				if along != mid and ((x if wide else y) + (along % 2) * 2) % 4 == 0: c = c.darkened(0.08)      # its tiles
				if x == x0 or x == x1 or y == y0 or y == y1: c = roof.darkened(0.5)
				img.set_pixel(x, y, c)
	for tr in CityPlan.plan().props:
		var id := String(tr[0]); var tx := World.CITY_MID.x + int(tr[1]); var ty := World.CITY_MID.y + int(tr[2])
		if not id.begins_with("tree_") or not r.has_point(Vector2i(tx, ty)): continue
		var o := Vector2i(int((tx + 0.5 - r.position.x) / step), int((ty - 0.5 - r.position.y) / step)); var leaf := Color("c86a7a") if id.contains("blossom") else (Color("b8643c") if id.contains("autumn") or id.contains("maple") else Color("4c7a3e"))
		for y in range(-2, 4):
			for x in range(-3, 4):
				if o.x + x < 1 or o.y + y < 1 or o.x + x >= W - 1 or o.y + y >= H - 1: continue
				var d := Vector2(x, y * 1.15).length()
				if d <= 2.6: img.set_pixel(o.x + x, o.y + y, leaf.lightened(0.18) if x + y < -1 else (leaf.darkened(0.25) if x + y > 2 else leaf))
				elif d <= 3.3 and x + y > 1: img.set_pixel(o.x + x, o.y + y, img.get_pixel(o.x + x, o.y + y).darkened(0.18))

static func mini_col(w: World, t: Vector2i, near := false) -> Color:
	## The minimap's color for a tile, in the map's own colors: the ground that is really there (roads, bridges, water, rock), washed like the map.
	if t.x < 0 or t.y < 0 or t.x >= World.N or t.y >= World.OH: return pal(DEEP)
	var g := w.ground_at(t); var i := t.y * World.N + t.x
	if near and Lands.look(w, i) != w.biome[i]: g = Lands.raw(w, i)
	if g == w.gi.water: return pal(SEA)
	if g == w.gi.lava: return pal(LAVA)
	if g == w.gi.path or g == w.gi.bridge or g == w.gi.ruin_floor or g == w.gi.tomb_floor or g == int(w.gi.get(CityPlan.SETTS, -1)) or g == int(w.gi.get(CityPlan.SQUARE, -1)): return pal(Color("f3e3b8") if g != w.gi.bridge else Color("b98a5a"))      # 0.92.0: the city's paving too
	if w.rock_ids.has(g) or g == w.gi.ruin_wall: return pal(STONE.darkened(0.15))
	if g == w.gi.ice: return pal(ICE)
	var c: Color = w.gcol[g]; c = PAPER.lerp(Color.from_hsv(c.h, c.s * 0.7, c.v), 0.72)
	if w.solid[i] & 1 != 0: c = c.darkened(0.18)
	return pal(c)

static var _snap := {}
static func pal(c: Color) -> Color:
	## 0.92.0: the nearest palette colour (UIKit.snap), remembered: a map has only a few hundred colours, used many times over.
	var k := c.to_rgba32()
	if not _snap.has(k): _snap[k] = UIKit.snap(Color(c, 1.0))
	return _snap[k]

static func tree_col(c: Color) -> Color:
	## 0.92.0: where a tree stands on the round map: the ground's colour, a step darker and greener, as a palette colour.
	return pal(Color(c.r * 0.7, c.g * 0.74, c.b * 0.66))
