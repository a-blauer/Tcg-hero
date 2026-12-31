class_name ShopFront
extends Node2D
## 0.90.0: the shop as a building on a street, not a box in the dark. Its front is a row of shop windows either side of a wide open
## doorway, with the pavement and the square beyond, people going by, and lamps, potted plants and a board outside. A lane runs
## down each side to the neighbours' houses. By day the sun falls in through the glass in long bright shapes on the floor; at night
## the lamps are lit inside, the windows glow out on to the pavement and the street lamps are on.
## This node draws over the ground and under everyone; `glow` lays the light over everyone; `street` holds what stands outside,
## sorted with everyone in the shop so that people walk in front of and behind it properly.

var world
const T := DB.TILE
const PANE := 46.0                  # the widest one pane of the shop window is, in pixels
const SILL := 23.0                  # how deep the front wall is drawn, from the edge of the floor to the pavement
## What stands on the pavement: [what, tiles across from the middle of the door, tiles out from the front wall]. One list, so the
## outdoor display can be made the player's to choose: a save's own list in G.state.stoop is used instead when there is one.
const STOOP := [["board", -4.2, 2.2], ["pot", -2.6, 1.6], ["pot", 2.6, 1.6], ["bargain", 4.2, 2.0], ["bench", 7.0, 3.3], ["lamp", -8.5, 3.4], ["lamp", 8.5, 3.4], ["planter", 0.0, 0.0]]
const NEIGHBOURS_L := ["row1_r", "row3_r", "row5_r", "row7_r", "row9_r", "row0_r"]
const NEIGHBOURS_R := ["row2_l", "row4_l", "row6_l", "row8_l", "row10_l", "row11_l"]
const CORNER := ["row4_f", "row7_f"]

var glow: Node2D                    # light: added to what is under it
var street: Node2D                  # lamps, plants, the board, the neighbours' houses and the people going by
var walkers := []                   # {n, v (pixels a second), stop (seconds left looking in a window), done (was looking), off (leaving for good)}
var lamps := []                     # where the street lamps' lights are
var dark_was := -1.0
var pane_at := []                   # the panes as they were when it was laid out, for the people going by to stop at
var glow_t := 0.0

func _ready() -> void:
	z_index = -9
	glow = Node2D.new(); glow.material = Atmosphere.add_mat(); glow.z_as_relative = false; glow.z_index = 30; glow.draw.connect(_draw_glow); add_child(glow)
	add_to_group("light_painter")                                    # 0.92.0: the lamps and lit windows at night are light in Lighting's light map (paint_light)

# ------------------------------------------------------------------ where things are
func geo() -> Dictionary:
	## The front wall, in pixels: the floor's left and right edges, the line where the floor meets the front wall, and the doorway.
	var r: Rect2i = world.shop_rect(); var dc := float((r.position.x + r.size.x / 2) * T); var dh := float(World.DOOR_HALF * T)
	return {"r": r, "x0": float(r.position.x * T), "x1": float(r.end.x * T), "y1": float(r.end.y * T), "dc": dc, "da": dc - dh, "db": dc + dh}

func panes() -> Array:
	## The panes of the shop window, left to right, each [left, right] in pixels. Stout posts stand at the corners and either side of the doorway.
	var g := geo(); var out := []
	for run in [[float(g.x0) + 6.0, float(g.da) - 6.0], [float(g.db) + 6.0, float(g.x1) - 6.0]]:
		var w: float = run[1] - run[0]
		if w < 12.0: continue
		var n := maxi(1, ceili(w / PANE)); var pw := (w - (n - 1) * 4.0) / n
		for i in n: out.append([run[0] + i * (pw + 4.0), run[0] + i * (pw + 4.0) + pw])
	return out

func open_share() -> float:
	## How much of the front wall, corner to corner, is glass or open doorway (the rest is posts).
	var g := geo(); var open: float = float(g.db) - float(g.da)
	for p in panes(): open += float(p[1]) - float(p[0])
	return open / (float(g.x1) - float(g.x0))

func stoop() -> Array: return G.state.get("stoop", STOOP) if not G.state.is_empty() else STOOP

func way_in(from_left: bool) -> Array:
	## The way a customer comes in off the street: along the pavement, to the doorway, and over the threshold.
	var g := geo(); var e: Vector2i = world.blocks[World.SHOP_SLOT].entry; var s := -1.0 if from_left else 1.0; var lane: float = float(g.y1) + randf_range(54.0, 64.0)
	var ax := float(g.dc) + s * randf_range(0.6, 1.4) * T      # 0.93.0: along the pavement past what stands out front, then straight up to the door
	return [Vector2(float(g.dc) + s * randf_range(5.0, 7.0) * T, lane), Vector2(ax, lane), Vector2(ax, float(g.y1) + 30.0), Vector2(float(g.dc) + s * randf_range(0.0, 1.0) * T, float(g.y1) + 4.0), Vector2(e.x * T + randf_range(-12.0, 12.0), (e.y + 1.5) * T)]

func see_off(s: Sprite2D) -> void:
	## A customer who has gone out of the door: they walk off along the pavement and are gone.
	if street == null or not is_instance_valid(street) or not world.in_shop(): s.queue_free(); return
	for l in s.get_children(): l.queue_free()
	s.get_parent().remove_child(s); street.add_child(s); var g := geo()
	var left := randf() < 0.5; var lane: float = float(g.y1) + randf_range(54.0, 66.0)
	walkers.append({"n": s, "v": randf_range(30.0, 40.0), "way": [Vector2(s.position.x, float(g.y1) + 28.0), Vector2(s.position.x, lane), Vector2(_far(left), lane)], "off": true, "t": 0.0})

func _far(left: bool) -> float:
	var g := geo(); return (float(g.x0) - 15.0 * T) if left else (float(g.x1) + 15.0 * T)

# ------------------------------------------------------------------ building it
func rebuild() -> void:
	## Lay out what stands outside, for the shop at its present size.
	if world == null: return
	if street != null and is_instance_valid(street): street.queue_free()
	walkers.clear(); lamps.clear(); pane_at = panes()
	street = Node2D.new(); street.y_sort_enabled = true; world.ents.add_child(street)
	var g := geo(); var top := float(world.shop_top() * T)
	# 0.93.0: what stands out front is the player's own now (decorations on the pavement and in the window, placed by Town); the old fixed
	# display (STOOP) is kept only so an older save can be given its pieces where they stood
	# 1.1.2: what is really there. The shop stands on the north side of Fountain Square between the Adventurers' Guild (to the west) and
	# the Exchange (to the east), each on its own green; behind all three runs North Lane with its row of houses; in front is the square:
	# its lamps and banners along the top, the fountain in the middle, a bench either side of it.
	var dc := float(g.dc); var y1 := float(g.y1)
	for side in [-1, 1]:
		var id: String = "next_guild" if side < 0 else "next_exchange"      # 1.10.0: as big beside the shop as the shop is inside
		if DB.batlas.has(id):
			var d: Dictionary = DB.batlas[id]; var edge: float = (float(g.x0) - 3.0 * T) if side < 0 else (float(g.x1) + 3.0 * T)
			_put(DB.building_tex(id), Vector2(edge + side * int(d.w) / 2.0, y1 + 4.0), 1.0, true)
			for k in 2:                                                # the clipped bushes at each one's door, and a tree on the green beyond
				if DB.props.has("planter"): _put(DB.prop_tex("planter"), Vector2(edge + side * (int(d.w) / 2.0 + (k * 2 - 1) * (38.0 if side < 0 else 76.0)), y1 + 12.0))
			var tid: String = "tree_oak0" if side < 0 else "tree_maple0"
			if DB.props.has(tid): _put(DB.prop_tex(tid), Vector2(edge + side * (int(d.w) + 2.5 * T), y1 - 2.0 * T)); _put(DB.prop_tex(tid), Vector2(edge + side * (int(d.w) * 0.5), top - 1.0 * T))
	var hx := float(g.x0) - 12.0 * T; var hk := 0                       # the houses of North Lane, fronts to us
	while hx < float(g.x1) + 12.0 * T and hk < 16:
		var hid := "row%d_f" % ((hk * 5 + 3) % 12)
		if DB.batlas.has(hid): _put(DB.building_tex(hid), Vector2(hx, top - 7.0 * T), 1.0, true)
		hx += (5.0 if hk % 2 == 0 else 7.0) * T; hk += 1
	for pr in [["fountain_square", 0.0, 9.0], ["lamp", -7.0, 2.6], ["lamp", 7.0, 2.6], ["lamp", -14.0, 2.6], ["lamp", 14.0, 2.6], ["banner_meadow", -8.0, 1.6], ["banner_coast", 6.0, 1.6], ["bench", -7.0, 9.6], ["bench", 7.0, 9.6]]:
		if DB.props.has(String(pr[0])): _put(DB.prop_tex(String(pr[0])), Vector2(dc + float(pr[1]) * T, y1 + float(pr[2]) * T))
	for i in 5: _walker(true)
	dark_was = -1.0; queue_redraw(); glow.queue_redraw()

func _put(tex: Texture2D, at: Vector2, k := 1.0, shade := false) -> Sprite2D:
	var s := Sprite2D.new(); s.texture = tex; s.centered = false; s.offset = Vector2(-tex.get_width() / 2.0, -tex.get_height() + 2.0); s.position = at.round(); s.scale = Vector2(k, k); street.add_child(s)
	if shade: s.set_meta("house", true)
	return s

func _crate_cards(n: Node2D) -> void:
	## The bargain crate: cards stood on end in it, a little out of line, and a price card on the front.
	for i in 5:
		var c: Color = [Color("e85a6a"), Color("5a8ae8"), Color("e8b230"), Color("6ac86a"), Color("a05ae0")][i]
		n.draw_rect(Rect2(-6 + i * 2.6, -15 - (i % 2), 3, 5), Color("2e2226")); n.draw_rect(Rect2(-5.5 + i * 2.6, -14.5 - (i % 2), 2, 4), c)
	n.draw_rect(Rect2(-4, -7, 8, 5), Color("f6f0e0")); n.draw_rect(Rect2(-3, -5, 6, 1), Color("c0392b"))

func _walker(anywhere: bool) -> void:
	## Someone going about their day along the pavement or across the square.
	var s := Sprite2D.new(); s.texture = DB.t("actors/villager_" + DB.TOWNSFOLK[randi() % DB.TOWNSFOLK.size()]); s.hframes = 17; s.vframes = Looks.ROWS; s.offset = Vector2(0, -17)
	var child := randf() < 0.15
	if child: s.texture = DB.t(Looks.child(randi()))                     # 0.92.0: a child drawn at a child's size, not a grown-up shrunk
	Looks.vary(s, s.texture.resource_path, randf())
	var g := geo(); var left := randf() < 0.5; var lane: float = float(g.y1) + [56.0, 68.0, 84.0, 108.0, 128.0][randi() % 5]
	var a := Vector2(_far(left), lane); var b := Vector2(_far(not left), lane)
	s.position = a.lerp(b, randf()) if anywhere else a; street.add_child(s)
	walkers.append({"n": s, "v": randf_range(46.0, 58.0) if child else randf_range(22.0, 34.0), "way": [b], "off": false, "t": randf() * 3.0, "look": not child and lane < float(g.y1) + 72.0 and randf() < 0.45})

# ------------------------------------------------------------------ every frame
func _process(dt: float) -> void:
	if world == null or street == null or not is_instance_valid(street): return
	var inside: bool = world.in_shop() and not world.upstairs_at(world.player.position)
	street.visible = inside; glow.visible = inside
	_sync_lamps(inside)
	if not inside: return
	var dk := darkness()
	if absf(dk - dark_was) > 0.04 or (dk > 0.5) != (dark_was > 0.5): dark_was = dk; queue_redraw(); glow.queue_redraw(); _tint(dk)
	glow_t -= dt
	if glow_t <= 0.0: glow_t = 1.0; glow.queue_redraw()                # the sun moves slowly: once a second is plenty
	var want := 2 if dk > 0.6 else 5; var g := geo(); var going := 0
	for w in walkers.duplicate():
		var s: Sprite2D = w.n
		if not is_instance_valid(s): walkers.erase(w); continue
		w.t += dt
		if not w.off: going += 1
		if float(w.get("stop", 0.0)) > 0.0:                              # looking in the window
			w.stop -= dt; s.frame = 34 + int(w.t * 1.5) % 2; continue
		var way: Array = w.way
		if way.is_empty(): s.queue_free(); walkers.erase(w); continue
		var to: Vector2 = way[0] - s.position
		if to.length() < 2.0: way.pop_front(); continue
		s.position += to.normalized() * minf(float(w.v) * dt, to.length()); Looks.go(s, _face(w, s, to), float(w.v) * dt)
		if w.get("look", false) and not w.get("done", false) and absf(to.y) < 1.0:      # passing a window: some stop and look in
			for p in pane_at:
				if absf(s.position.x - (float(p[0]) + float(p[1])) / 2.0) < 2.0 and absf(s.position.x - float(g.dc)) > 3.0 * T: w["stop"] = randf_range(1.6, 3.2); w["done"] = true; s.position.y = float(g.y1) + 52.0; break
	if going < want and randf() < dt * 0.5: _walker(false)

func _face(_w: Dictionary, s: Sprite2D, v: Vector2) -> int: return Looks.face(s, v)

func darkness() -> float:
	## How dark it is out in the street: 0 by day, 1 at night, between at dusk and dawn.
	var h := G.hour(); return clampf((h - 19.0) / 2.0, 0.0, 1.0) if h > 12.0 else clampf((6.0 - h) / 1.5, 0.0, 1.0)

func _tint(dk: float) -> void:
	## Out in the street it is as dark as it is outside, whatever the lamps in the shop are doing to the room.
	var c := Color(1, 1, 1).lerp(Color(0.52, 0.58, 0.86), dk)
	for s in street.get_children():
		if s is CanvasItem: (s as CanvasItem).modulate = c * (Color(0.86, 0.86, 0.9) if s.has_meta("house") else Color.WHITE)
	if world.town != null: world.town.tint_out(c)                     # 0.93.0: the decorations out front are in the same light

# ------------------------------------------------------------------ drawing
func _draw() -> void:
	if world == null or G.state.is_empty() or not world.blocks.has(World.SHOP_SLOT): return
	var g := geo(); var dk := darkness(); var x0: float = g.x0; var x1: float = g.x1; var y1: float = g.y1
	var dark := Color("1f1a28"); var wood := Decor.frame_col(); var paint := Decor.paint_col(); var stone := Color("a6927c")      # 0.92.0: the palette's ink, walnut, leaf green and warm stone (0.93.0: the frames and the paint are yours to choose)
	var post := wood.lightened(0.12) if wood.v < 0.6 else wood.darkened(0.06)
	var top := float(world.shop_top() * T)
	# the outside of the walls: stone, seen from above, round the whole building
	var mt := top - 6.0      # 0.98.0: the outer wall's top stands just behind the back wall's own top, so none of that wall's 42 px is hidden
	for side in [x0 - 16.0, x1 + 6.0]: _masonry(Rect2(side, mt, 10.0, y1 - mt + SILL))
	_masonry(Rect2(x0 - 16.0, mt, x1 - x0 + 32.0, 12.0))
	# windows in the side walls of the shop floor, looking out on the lanes
	var r: Rect2i = g.r
	for wy in side_windows():
		for sx in [x0 - 14.0, x1 + 8.0]:
			draw_rect(Rect2(sx - 1, wy - 1, 8, 2 * T + 2), dark); draw_rect(Rect2(sx, wy, 6, 2 * T), Color("b8dcf0") if dk < 0.5 else Color("ffc884"))
			draw_rect(Rect2(sx + 1, wy + 2, 1, 2 * T - 4), Color(1, 1, 1, 0.55 if dk < 0.5 else 0.25)); draw_rect(Rect2(sx, wy + T - 1, 6, 2), wood)
	# the street at night: as dark as outdoors
	if dk > 0.01:
		var night := Color(0.05, 0.07, 0.2, 0.58 * dk); var big := 40.0 * T
		draw_rect(Rect2(x0 - big, y1 + SILL, x1 - x0 + 2 * big, 12.0 * T), night)
		draw_rect(Rect2(x0 - big, top - 12.0 * T, big - 16.0, y1 + SILL - top + 12.0 * T), night); draw_rect(Rect2(x1 + 16.0, top - 12.0 * T, big, y1 + SILL - top + 12.0 * T), night)
		draw_rect(Rect2(x0 - 16.0, top - 12.0 * T, x1 - x0 + 32.0, 12.0 * T), night)
	# the floor darkens a little into the corners, where the walls stand over it
	var y0 := float(r.position.y * T); var sh0 := Color(0.12, 0.06, 0.04, 0.22); var sh1 := Color(0.12, 0.06, 0.04, 0.0)
	draw_polygon(PackedVector2Array([Vector2(x0, y0), Vector2(x1, y0), Vector2(x1, y0 + 10), Vector2(x0, y0 + 10)]), PackedColorArray([sh0, sh0, sh1, sh1]))
	draw_polygon(PackedVector2Array([Vector2(x0, y0), Vector2(x0 + 8, y0), Vector2(x0 + 8, y1), Vector2(x0, y1)]), PackedColorArray([sh0, sh1, sh1, sh0]))
	draw_polygon(PackedVector2Array([Vector2(x1 - 8, y0), Vector2(x1, y0), Vector2(x1, y1), Vector2(x1 - 8, y1)]), PackedColorArray([sh1, sh0, sh0, sh1]))
	draw_rect(Rect2(x0, y1 - 3, x1 - x0, 3), Color(0, 0, 0, 0.16)); draw_rect(Rect2(x0, y1 - 1, x1 - x0, 1), Color(0, 0, 0, 0.12))      # and under the front wall
	# the shop window: a sill, glass, a painted panel under it and a stone footing, either side of the doorway
	var glass_a := Color("cfedfb").lerp(Color("ffdcaa"), dk); var glass_b := Color("a6cde6").lerp(Color("ffb466"), dk)      # 0.92.0: ice by day, the lamps' warm light at night
	for run in [[x0 - 16.0, float(g.da)], [float(g.db), x1 + 16.0]]:
		var a: float = run[0]; var w: float = run[1] - run[0]
		draw_rect(Rect2(a, y1 - 1, w, SILL + 2), dark)
		draw_rect(Rect2(a, y1, w, 3), wood); draw_rect(Rect2(a, y1, w, 1), wood.lightened(0.3))
		draw_rect(Rect2(a, y1 + 3, w, 4), glass_a); draw_rect(Rect2(a, y1 + 7, w, 6), glass_b)
		draw_rect(Rect2(a, y1 + 13, w, 2), wood); draw_rect(Rect2(a, y1 + 13, w, 1), wood.lightened(0.2))
		draw_rect(Rect2(a, y1 + 15, w, 6), paint); draw_rect(Rect2(a, y1 + 15, w, 1), paint.lightened(0.25))
		draw_rect(Rect2(a, y1 + 21, w, 2), stone); draw_rect(Rect2(a, y1 + 21, w, 1), stone.lightened(0.2))
	for p in panes():                                                  # each pane: light catching the glass, and a sunk panel under it
		var a: float = p[0]; var b: float = p[1]
		for k in 2:
			var gx := a + 5.0 + k * 6.0
			for j in 7: draw_rect(Rect2(gx + j, y1 + 11 - j, 1, 1), Color(1, 1, 1, (0.65 if dk < 0.5 else 0.3) - k * 0.2))
		draw_rect(Rect2(a + 3, y1 + 16, b - a - 6, 4), paint.darkened(0.3), false, 1.0)
		draw_rect(Rect2(b, y1, 4, 15), dark); draw_rect(Rect2(b + 1, y1, 2, 15), wood); draw_rect(Rect2(b + 1, y1, 1, 15), wood.lightened(0.25))      # the post after it
	for px in [x0 - 16.0, x1 - 6.0, float(g.da) - 6.0, float(g.db)]:       # the corner posts and the door posts
		var pw := 22.0 if (px == x0 - 16.0 or px == x1 - 6.0) else 6.0
		draw_rect(Rect2(px, y1 - 3, pw, SILL + 3), dark); draw_rect(Rect2(px + 1, y1 - 2, pw - 2, SILL + 1), post); draw_rect(Rect2(px + 1, y1 - 2, pw - 2, 2), post.lightened(0.18)); draw_rect(Rect2(px + pw - 2, y1 - 2, 1, SILL + 1), post.darkened(0.25))
		draw_rect(Rect2(px + 1, y1 + 19, pw - 2, 3), stone)
	# the doorway: a stone step to the pavement and the doors folded right back
	var da: float = g.da; var db: float = g.db
	draw_rect(Rect2(da, y1 + 15, db - da, 7), Color("836f5c")); draw_rect(Rect2(da, y1 + 15, db - da, 2), Color("bcac97")); draw_rect(Rect2(da, y1 + 21, db - da, 1), dark)
	draw_rect(Rect2(da, y1 + 13, db - da, 2), Color("c9973a")); draw_rect(Rect2(da, y1 + 13, db - da, 1), Color("f1c992"))
	for lx in [da - 3.0, db]:                                           # the two leaves, open, standing out over the pavement
		draw_rect(Rect2(lx - 1, y1 + 2, 5, 26), dark); draw_rect(Rect2(lx, y1 + 3, 3, 24), paint); draw_rect(Rect2(lx, y1 + 3, 1, 24), paint.lightened(0.2))      # 0.93.0: the doors in the front's paint
	var mat := Rect2(float(g.dc) - 22.0, y1 + SILL + 2.0, 44.0, 10.0)        # a mat outside the door
	draw_rect(mat.grow(1), dark); draw_rect(mat, Color("8c5c38")); draw_rect(mat.grow(-2), Color("a07854"))
	for k in range(4, 42, 4): draw_rect(Rect2(mat.position.x + k, mat.position.y + 2, 1, 6), Color("8c5c38"))

func side_windows() -> Array:
	## The tops of the windows in each side wall of the shop floor, in pixels: one in a short room, two in a deep one.
	var r: Rect2i = world.shop_rect(); var out := []
	if r.size.y >= 12: out = [float((r.position.y + 2) * T), float((r.position.y + r.size.y - 5) * T)]
	else: out = [float((r.position.y + r.size.y / 2 - 1) * T)]
	return out

func _masonry(rc: Rect2) -> void:
	## The top of a stone wall. 0.92.0: the same dressed stone as every wall top inside (ShopRoom.cap).
	ShopRoom.cap(self, rc)

func _draw_glow() -> void:
	## The light: the sun through the windows by day, the lamps at night, and what the lit windows throw out on to the pavement.
	if world == null or G.state.is_empty(): return
	var g := geo(); var dk := darkness(); var day := 1.0 - dk; var h := G.hour(); var y1: float = g.y1; var x0: float = g.x0; var x1: float = g.x1; var r: Rect2i = g.r
	var sk := lerpf(-60.0, 60.0, clampf((h - 7.0) / 11.0, 0.0, 1.0))         # morning sun from the east throws the light west as it comes in; evening, east
	var gold := maxf(0.0, 1.0 - absf(h - 18.0) / 2.0) + maxf(0.0, 1.0 - absf(h - 6.8) / 1.4)
	var sun := Color(1.0, 0.94, 0.74).lerp(Color(1.0, 0.74, 0.42), clampf(gold, 0.0, 1.0))
	var depth := minf(float(r.size.y * T) * 0.62, 7.0 * T)
	if day > 0.02:
		var shafts: Array = panes() + [[float(g.da) + 2.0, float(g.db) - 2.0]]
		for p in shafts:
			var a: float = p[0]; var b: float = p[1]; var k := 0.2 * day if b - a > 50.0 else 0.15 * day
			var c0 := Color(sun.r, sun.g, sun.b, k); var c1 := Color(sun.r, sun.g, sun.b, 0.0)
			glow.draw_polygon(PackedVector2Array([Vector2(a, y1), Vector2(b, y1), Vector2(b + sk, y1 - depth), Vector2(a + sk, y1 - depth)]), PackedColorArray([c0, c0, c1, c1]))
			var c2 := Color(sun.r, sun.g, sun.b, k * 0.6)                      # and a brighter patch just inside the glass
			glow.draw_polygon(PackedVector2Array([Vector2(a + 2, y1 - 2), Vector2(b - 2, y1 - 2), Vector2(b - 2 + sk * 0.25, y1 - depth * 0.25), Vector2(a + 2 + sk * 0.25, y1 - depth * 0.25)]), PackedColorArray([c2, c2, c1, c1]))
		for wy in side_windows():                                         # the side windows: a softer spill across the floor
			for side in [-1.0, 1.0]:
				var ex: float = x0 if side < 0.0 else x1; var reach: float = 4.5 * T * -side; var c0 := Color(sun.r, sun.g, sun.b, 0.11 * day); var c1 := Color(sun.r, sun.g, sun.b, 0.0)
				glow.draw_polygon(PackedVector2Array([Vector2(ex, wy), Vector2(ex - reach, wy + 14.0), Vector2(ex - reach, wy + 2 * T + 22.0), Vector2(ex, wy + 2 * T)]), PackedColorArray([c0, c1, c1, c0]))
	var lamp := DB.t("fx/light2"); var warm := Color(1.0, 0.78, 0.48)
	var lk := 0.06 * (1.0 - dk)                                           # by day the wall lamps add only a little glow; at night they are lights (paint_light)
	for x in sconces():                                                   # each lamp on the back wall: its glow on the wall, and a pool of light on the floor below it
		glow.draw_texture_rect(lamp, Rect2(x - 70.0, float(r.position.y * T) - 50.0, 140.0, 120.0), false, Color(warm.r, warm.g, warm.b, lk))

var lamp_spots := {}                # 0.92.0: x of a wall lamp -> its LightSpot (the pool it throws on the floor below it)
func _sync_lamps(inside: bool) -> void:
	## Each lamp on the back wall is a light of its own (Lighting kind "lamp"): kept in step with the wall as the shop grows.
	var want := {}
	if inside:
		var y := float(world.shop_rect().position.y * T) + 34.0
		for x in sconces(): want[float(x)] = y
	for x in lamp_spots.keys():
		if not want.has(x) or not is_instance_valid(lamp_spots[x]):
			if is_instance_valid(lamp_spots[x]): lamp_spots[x].queue_free()
			lamp_spots.erase(x)
	for x in want:
		if not lamp_spots.has(x): lamp_spots[x] = Lighting.spot(self, "lamp", Vector2(x, want[x]) - position, 0.85)

func paint_light(c: CanvasItem) -> void:
	## 0.92.0: Lighting calls this while it draws its light map (world coordinates, added together): after dark the wall lamps light the
	## floor below them in warm pools, the lit panes and the open doorway throw their light out on to the pavement (round 2: the wall lamps and
	## the street lamps are LightSpots of their own; this paints only the shapes a round pool cannot make).
	if world == null or G.state.is_empty() or not world.in_shop() or world.upstairs_at(world.player.position): return
	var dk := darkness()
	if dk <= 0.02: return
	var g := geo(); var y1: float = g.y1
	var warm := Color(1.0, 0.74, 0.44)
	var oval: Texture2D = Lighting.me.spill_tex if Lighting.me != null and Lighting.me.spill_tex != null else DB.t("fx/light2")
	for p in panes():                                                     # the lit windows, out on the pavement: a soft oval under each (round 3: was a hard-sided trapezoid)
		var a: float = p[0]; var b: float = p[1]; var k := 0.55 * dk
		c.draw_texture_rect(oval, Rect2(a - 14.0, y1 + SILL - 12.0, b - a + 28.0, 50.0), false, Color(warm.r * k, warm.g * k, warm.b * k))
	var kd := 0.7 * dk                                                    # and the open doorway, a larger one
	c.draw_texture_rect(oval, Rect2(float(g.da) - 26.0, y1 - 2.0, float(g.db) - float(g.da) + 52.0, 84.0), false, Color(warm.r * kd, warm.g * kd, warm.b * kd))
	# round 2: the street lamps are LightSpots of their own now (street_lamp, made in rebuild), with a bright middle and a glow at the head

func sconces() -> Array:
	## Where the lamps on the shop floor's back wall hang, in pixels across. ShopRoom draws them; the light comes from here.
	var r: Rect2i = world.shop_rect(); var out := []; var sd: Vector2i = world.staff_door(); var bs: Vector2i = world.bed_stair(); var sh: Vector2i = world.stock_hatch(); var cs: Vector2i = world.cellar_stair()
	for i in range(3, r.size.x - 2, 6):
		var tx := r.position.x + i
		if absi(tx - sd.x - 1) <= 2 or absi(tx - bs.x - 1) <= 2 or absi(tx - sh.x - 1) <= 2 or absi(tx - cs.x - 1) <= 2: continue
		out.append(float(tx * T))
	var mid := float(((cs.x + 2 + sd.x) / 2) * T)                      # one over the counter, between the doorways
	if not out.any(func(l): return absf(float(l) - mid) < 40.0): out.append(mid)
	return out

# ------------------------------------------------------------------ the same front, seen from the square
static func dress_facade(s: Sprite2D, w: int) -> void:
	## 0.90.0: the shop's front on the square gets the shop window that is seen from inside: glass either side of an open doorway,
	## the same green panels under it, and cards set out behind the glass. Laid over the ground floor of the house it is.
	var old := s.get_node_or_null("Shopfront")
	if old != null: old.queue_free()
	var f := FacadeFront.new(); f.name = "Shopfront"; f.w = w; s.add_child(f)

class FacadeFront extends Node2D:
	var w := 112
	var night := false
	func _ready() -> void: night = G.is_night()
	func _process(_dt: float) -> void:
		var lk := "%s/%s/%d" % [Decor.facade("paint"), Decor.facade("frame"), _wins().hash()]
		if G.is_night() != night or lk != look: night = G.is_night(); look = lk; queue_redraw()
	func _wins() -> Array:
		## 0.93.0: what is set in the shop's front windows, by pane, as seen from the square.
		var out := []
		if G.state.is_empty(): return out
		for b in G.state.buildings:
			if Decor.is_decor(String(b.type)) and Decor.spot(String(b.type)) == "window": out.append([int(b.get("pane", -1)), String(b.type)])
		out.sort(); return out
	func _colours() -> void:
		OAK = Decor.frame_col(); OAK_LIT = OAK.lightened(0.2); OAK_DARK = OAK.darkened(0.3)
		PANEL = Decor.paint_col().darkened(0.08); PANEL_LIT = PANEL.lightened(0.28)
	## 0.92.0: drawn in the palette's colours (art92 guide): an oak frame with a lit sill, glass that holds the sky by day (pale at the top,
	## deeper below, two clean glints) and glows warm at night, shelves of cards and boxes behind it, a painted panel under the sill on a
	## stone footing, and the doorway standing open on the shop's floor.
	const INK := Color("2b2536"); const STONE := Color("a6927c"); const STONE_LIT := Color("bcac97")
	var OAK := Color("6a4630"); var OAK_LIT := Color("81634c"); var OAK_DARK := Color("4b2a1b")      # 0.93.0: the frames and the panels in what was chosen for them
	var PANEL := Color("1e6334"); var PANEL_LIT := Color("4e8a4c")
	var look := ""
	const SKY_A := Color("92c1e0"); const SKY_B := Color("4e86b3"); const GLINT := Color("cfedfb")
	const LIT_A := Color("ffdcaa"); const LIT_B := Color("ffc884"); const FLOOR := Color("875933"); const FLOOR_LIT := Color("cfb490")
	const CARDS := [Color("b8443c"), Color("4066b2"), Color("e6b832"), Color("4e8a4c"), Color("7a4c9c")]
	func _draw() -> void:
		_colours()
		# 1.10.0: at the size of the people who walk in: a ground floor forty rows high, the doorway thirty wide
		var x0 := -w / 2.0 + 12.0; var x1 := w / 2.0 - 12.0; var da := -15.0; var db := 15.0; var top := -38.0
		for run in [[x0, da - 5.0], [db + 5.0, x1]]:
			var a: float = run[0]; var b: float = run[1]; var ww := b - a
			draw_rect(Rect2(a - 1, top - 1, ww + 2, 39), INK)
			draw_rect(Rect2(a, top, ww, 4), OAK); draw_rect(Rect2(a, top, ww, 1), OAK_LIT)                          # the head of the frame
			if night: draw_rect(Rect2(a, top + 4, ww, 8), LIT_A); draw_rect(Rect2(a, top + 12, ww, 14), LIT_B)
			else: draw_rect(Rect2(a, top + 4, ww, 7), SKY_A); draw_rect(Rect2(a, top + 11, ww, 15), SKY_B)
			var n := maxi(1, int(round(ww / 26.0))); var pw := ww / n
			for i in n:                                                    # each pane: two shelves of cards and boxes behind it, a glint on the glass
				var px := a + i * pw
				draw_rect(Rect2(px + 3, top + 15, pw - 6, 1), OAK_DARK); draw_rect(Rect2(px + 3, top + 25, pw - 6, 1), OAK_DARK)
				for k in int((pw - 8.0) / 5.0):                             # cards stood along the upper shelf, faces out
					var bc: Color = CARDS[(k * 2 + i) % CARDS.size()]; draw_rect(Rect2(px + 4 + k * 5, top + 9, 4, 6), Color("e9ddc3")); draw_rect(Rect2(px + 5 + k * 5, top + 10, 2, 3), bc)
				for k in int((pw - 8.0) / 9.0):                             # boxes of packs along the lower
					var bc2: Color = CARDS[(k + i * 3 + 1) % CARDS.size()]; var bh := 6 + (k + i) % 2 * 2; draw_rect(Rect2(px + 4 + k * 9, top + 25 - bh, 7, bh), bc2); draw_rect(Rect2(px + 4 + k * 9, top + 25 - bh, 7, 1), bc2.lightened(0.35)); draw_rect(Rect2(px + 6 + k * 9, top + 27 - bh, 3, 2), Color("f0d58a"))
				if not night:
					for j in 5: draw_rect(Rect2(px + pw - 12 + j, top + 10 - j, 3, 1), Color(GLINT, 0.8))
				if i > 0: draw_rect(Rect2(px - 1, top, 3, 26), OAK); draw_rect(Rect2(px - 1, top, 1, 26), OAK_LIT)
			draw_rect(Rect2(a - 1, top + 26, ww + 2, 3), OAK); draw_rect(Rect2(a - 1, top + 26, ww + 2, 1), OAK_LIT)    # the sill
			draw_rect(Rect2(a, top + 29, ww, 6), PANEL); draw_rect(Rect2(a, top + 29, ww, 1), PANEL_LIT)
			for i in n: draw_rect(Rect2(a + i * pw + 3, top + 31, pw - 6, 3), PANEL.darkened(0.22)); draw_rect(Rect2(a + i * pw + 3, top + 33, pw - 6, 1), PANEL_LIT)      # the painted panels
			draw_rect(Rect2(a, top + 35, ww, 3), STONE); draw_rect(Rect2(a, top + 35, ww, 1), STONE_LIT)        # the stone footing
		_draw_wins([[x0, da - 5.0], [db + 5.0, x1]], top)
		# the doorway, open: the shop inside, lit at night; its counter at the back; the doors folded back; a stone step
		draw_rect(Rect2(da - 5, top - 1, db - da + 10, 39), INK)
		var fl: Color = FLOOR_LIT if night else FLOOR; var fl_dark: Color = Color("a87a4c") if night else Color("693e1f"); var back: Color = Color("c98a58") if night else Color("5a3826")
		draw_rect(Rect2(da, top + 2, db - da, 33), fl); draw_rect(Rect2(da, top + 2, db - da, 13), back); draw_rect(Rect2(da, top + 14, db - da, 1), fl_dark)
		for k in 4: draw_rect(Rect2(da + 3 + k * 7, top + 4, 4, 6), Color("e9ddc3")); draw_rect(Rect2(da + 4 + k * 7, top + 5, 2, 4), CARDS[k])      # frames on the wall behind
		draw_rect(Rect2(da + 7, top + 12, 16, 6), OAK_DARK); draw_rect(Rect2(da + 7, top + 12, 16, 2), OAK_LIT)
		for k in range(20, 34, 4): draw_rect(Rect2(da, top + k, db - da, 1), fl_dark)                    # the floorboards inside
		draw_rect(Rect2(da + 7, top + 23, db - da - 14, 11), Color("b8443c")); draw_rect(Rect2(da + 7, top + 23, db - da - 14, 1), Color("cc6851")); draw_rect(Rect2(da + 8, top + 25, 1, 8), Color("e6b832")); draw_rect(Rect2(db - 9, top + 25, 1, 8), Color("e6b832"))
		for lx in [[da - 4.0, 1.0], [db, -1.0]]:                         # the two leaves, folded back against the frame, glass in their tops
			draw_rect(Rect2(lx[0], top + 1, 4, 34), PANEL); draw_rect(Rect2(lx[0] + (0 if lx[1] > 0 else 3), top + 1, 1, 34), PANEL_LIT); draw_rect(Rect2(lx[0] + 1, top + 4, 2, 13), LIT_A if night else SKY_A); draw_rect(Rect2(lx[0] + (3 if lx[1] > 0 else 0), top + 20, 1, 3), Color("e6b832"))
		draw_rect(Rect2(da - 6, top - 3, db - da + 12, 4), OAK); draw_rect(Rect2(da - 6, top - 3, db - da + 12, 1), OAK_LIT)      # the lintel
		draw_rect(Rect2(da - 6, top + 35, db - da + 12, 4), INK); draw_rect(Rect2(da - 5, top + 35, db - da + 10, 3), STONE); draw_rect(Rect2(da - 5, top + 35, db - da + 10, 1), STONE_LIT)
	func _draw_wins(runs: Array, top: float) -> void:
		## 0.93.0: what you set in the front windows, small, in the same places along the glass: the street sees your displays from the square too.
		var tw = Decor.world_ref.town if Decor.world_ref != null and is_instance_valid(Decor.world_ref) else null
		if tw == null or tw.front == null: return
		var ps: Array = tw.front.panes(); var g: Dictionary = tw.front.geo()
		if ps.is_empty(): return
		var inner := [[float(g.x0) + 6.0, float(g.da) - 6.0], [float(g.db) + 6.0, float(g.x1) - 6.0]]
		for it in _wins():
			var i: int = int(it[0])
			if i < 0 or i >= ps.size(): continue
			var side := 0 if float(ps[i][1]) <= float(g.da) else 1; var ia: float = inner[side][0]; var il: float = maxf(1.0, float(inner[side][1]) - ia)
			var a: float = runs[side][0]; var ww: float = float(runs[side][1]) - a
			var fa := (float(ps[i][0]) - ia) / il; var fb := (float(ps[i][1]) - ia) / il
			var r := Rect2(roundf(a + fa * ww) + 1.0, top + 5.0, maxf(3.0, roundf((fb - fa) * ww) - 2.0), 20.0)
			if Decor.slot(String(it[1])) == "box":                       # a box of flowers under the sill
				var bx := Rect2(r.position.x, top + 26.0, r.size.x, 4.0); draw_rect(bx.grow(1), INK); draw_rect(bx, OAK_LIT)
				for k in int(r.size.x / 3.0): draw_rect(Rect2(r.position.x + 1 + k * 3, top + 24.0 + (k % 2), 2, 2), [Color("c8423c"), Color("e6b832"), Color("4e8a4c")][k % 3])
				continue
			var tex: Texture2D = DB.fixture_tex(String(it[1]), 0, 1)
			if tex == null: continue
			draw_texture_rect(tex, r, false, Color(1, 1, 1, 0.92))

