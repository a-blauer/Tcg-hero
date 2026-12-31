class_name ShopRoom
extends Node2D
## The walls of the shop, and of every room you walk into. Out front: plaster over a panelled wainscot, cases of boxed cards and
## framed cards. Behind the wall with the staff door: a plainer back room of brick, pipes and stock. Drawn over the floor and under
## everything that stands on it.
## 0.92.0: built from pieces of pixel art (assets/interior/room.png, drawn by art_src/art92_cityin_room.py with the fixtures' renderer):
## a room's back wall is a strip that repeats along it, what is built into it or hung on it is set along it where it always stood, the
## tops of the walls are dressed stone, and each room has the small things that make it look lived in (stacked card boxes, a broom,
## a cat asleep on a chair). The lamps on these walls are lights of their own after dark (_sync_lights).
## 0.93.0: the rooms are bare but for what makes them rooms (doors, windows, signs and lamps): the shelves, boards, boxes, brooms and the cat's
## chair are pieces you place yourself now (the Print Shop set). Every back wall you can hang things on stands 42 px, tall enough for two
## rows of wall pieces, and each room's walls and floor are a finish you choose (G.state.finish; art_src/art93_finish.py).
var world
const T := DB.TILE
var prompt_up := false      # a prompt is on screen: the words under the street door step aside for it, since standing at the door puts one on top of the other
var night_was := false
const INK := Color("1f1a28")            # 0.92.0: the palette's ink, for the outline round a wall's top
const STONE_EDGE := Color("645142")     # stone_warm 1: the shaded edge of a wall's top
const STONE_LIT := Color("bcac97")      # stone_warm 4: its lit edge

static var tex: Texture2D = null        # 0.92.0: the room pieces and where each lies in the sheet: name -> [x, y, w, h, the row of its floor line]
static var at := {}
static var wall_tex: Texture2D = null   # the city's shops: one picture of each back wall, by day and by night (art_src/art92_cityin_walls.py)
static var wall_at := {}
static var fin_tex: Texture2D = null    # 0.93.0: the finishes: wall strips (16 x 42) and floor squares (32 x 32), and where each lies
static var fin_at := {}
const WALL_H := 42.0                    # 0.93.0: every back wall you can hang things on
const CAP_H := 6.0                      # the top of a wall, seen from above
var lights := {}                        # 0.92.0: key -> the LightSpot of a lamp on these walls
var light_sig := ""
var light_sig0 := ""
var sign_rects := {}                    # 0.98.0: each sign drawn last time, by its words -> its plate's rect (for the checks)
var wall_rev := 0                       # 0.93.0: counts each change to what hangs on the walls (a lamp a piece covers gives no light)

func _process(_dt: float) -> void:
	var up: bool = world != null and world.hud != null and world.hud.prompt.visible
	if up != prompt_up: prompt_up = up; queue_redraw()
	if G.is_night() != night_was: night_was = G.is_night(); queue_redraw()      # 0.86.0: the windows go dark at nightfall while you are inside
	_sync_lights(); _sync_doors()

var doors := []                         # 1.10.1: what of each doorway stands in front of whoever walks through it
var door_sig := ""
func _sync_doors() -> void:
	if world == null or not world.in_shop() or not world.blocks.has(World.SHOP_SLOT): return
	var sig := str([world.shop_rect(), world.back_rect(), world.has_loft(), finish_of("front", "wall"), finish_of("back", "wall"), finish_of("up", "wall")])
	if sig == door_sig and doors.all(func(d): return is_instance_valid(d) and d.is_inside_tree()): return
	door_sig = sig
	for d in doors: if is_instance_valid(d): d.queue_free()
	doors.clear(); var sd: Vector2i = world.staff_door(); var fy := float(world.shop_rect().position.y * T)
	doors.append(Doorway.put(world, world.ents, "door_staff", sd.x * T, fy, "front", "Staff", Color("3a6a48"))); doors[-1].line_y = fy - 45.0
	if world.has_loft():
		var ld: Vector2i = world.loft_door(); var by := float(world.back_rect().position.y * T)
		doors.append(Doorway.put(world, world.ents, "stair_loft", ld.x * T, by, "back", "Loft", Color("6a4a8a"))); doors[-1].line_y = by - 45.0
	for i in World.BEDROOMS:
		var ud: Vector2i = world.up_door(i); doors.append(Doorway.put(world, world.ents, "door_bed", ud.x * T, float(world.up_rect().position.y * T), "up", "", Color.WHITE, BED_COL[i]))

static func load_pieces() -> void:
	if tex == null: tex = load("res://assets/interior/room.png"); at = DB._json("res://data/room.json")
	if wall_tex == null: wall_tex = load("res://assets/interior/walls.png"); wall_at = DB._json("res://data/walls.json")
	if fin_tex == null: fin_tex = load("res://assets/interior/finish.png"); fin_at = DB._json("res://data/finish.json")

# ------------------------------------------------------------------ 0.93.0: finishes
static func finish_of(room: String, part: String) -> String:
	## The finish chosen for a room's walls or floor ("" for a floor left as its boards).
	if not Decor.trying.is_empty() and String(Decor.trying.part) == part and String(Decor.trying.room) == room: return String(Decor.trying.id)
	var f: Dictionary = (G.state.get("finish", {}) as Dictionary).get(room, {}) if not G.state.is_empty() else {}
	var v := String(f.get(part, ""))
	if part == "wall" and not Decor.WALL_FINISHES.has(v): v = String(Decor.DEFAULT_WALL.get(room, "wainscot"))
	if part == "floor" and not Decor.FLOOR_FINISHES.has(v): v = ""
	return v
func _wall_face(room: String, x0: float, x1: float, y: float) -> void:
	## A back wall's face in its finish, the strip laid end to end from x0 to x1 with its top at y.
	var a: Array = fin_at.walls[finish_of(room, "wall")]; var x := roundf(x0)
	while x < x1:
		var cw := minf(16.0, roundf(x1) - x)
		draw_texture_rect_region(fin_tex, Rect2(x, roundf(y), cw, WALL_H), Rect2(float(a[0]), float(a[1]), cw, WALL_H)); x += 16.0
func _floor(room: String, r: Rect2i) -> void:
	## A room's floor in its finish, over the boards; a carpet or tiles you laid stay on top, and the wall's foot throws a line of shade.
	var fl := finish_of(room, "floor")
	if fl == "": return
	var a: Array = fin_at.floors[fl]; var laid := {}
	for q in G.state.get("roads", []):
		if int(q[2]) >= 0: laid[Vector2i(int(q[0]), int(q[1]))] = true
	for y in range(r.position.y, r.end.y):
		for x in range(r.position.x, r.end.x):
			if laid.has(Vector2i(x, y)): continue
			draw_texture_rect_region(fin_tex, Rect2(x * T, y * T, T, T), Rect2(float(a[0]) + posmod(x, 2) * T, float(a[1]) + posmod(y, 2) * T, T, T))
	draw_rect(Rect2(r.position.x * T, r.position.y * T, r.size.x * T, 2), Color(0.1, 0.07, 0.12, 0.22))

# ------------------------------------------------------------------ drawing the pieces
func _pc(nm: String, x: float, floor_y: float, mod := Color.WHITE) -> void:
	## 0.92.0: a piece set with its left edge (the model's x 0) at x and its floor line, where it meets the wall, at floor_y.
	if not at.has(nm): return
	var a: Array = at[nm]
	draw_texture_rect_region(tex, Rect2(roundf(x) - 1.0, roundf(floor_y) - float(a[4]), float(a[2]), float(a[3])), Rect2(float(a[0]), float(a[1]), float(a[2]), float(a[3])), mod)

func _strip(nm: String, x0: float, x1: float, y: float) -> void:
	## 0.92.0: a wall's face, its strip laid end to end from x0 to x1 with its top at y (the last copy cut to fit).
	var a: Array = at[nm]; var w := float(a[2]); var x := roundf(x0)
	while x < x1:
		var cw := minf(w, roundf(x1) - x)
		draw_texture_rect_region(tex, Rect2(x, roundf(y), cw, float(a[3])), Rect2(float(a[0]), float(a[1]), cw, float(a[3]))); x += w

func _cap(r: Rect2) -> void: cap(self, r)
static func cap(ci: CanvasItem, r: Rect2) -> void:
	## 0.92.0: the top of a wall seen from above, filling r: dressed stone in big quiet blocks, an ink line round it, lit along its top
	## edge and shaded along its foot. ShopFront lays the building's outer walls with it too, so every wall top in the shop is one stone.
	load_pieces(); r = Rect2(r.position.round(), r.size.round())
	if r.size.x <= 0.0 or r.size.y <= 0.0: return
	var a: Array = at["w_top"]; var y := r.position.y
	while y < r.end.y:
		var ch := minf(16.0, r.end.y - y); var x := r.position.x
		while x < r.end.x:
			var cw := minf(16.0, r.end.x - x)
			ci.draw_texture_rect_region(tex, Rect2(x, y, cw, ch), Rect2(float(a[0]), float(a[1]), cw, ch)); x += 16.0
		y += 16.0
	ci.draw_rect(Rect2(r.position.x, r.position.y, r.size.x, 1), INK); ci.draw_rect(Rect2(r.position.x, r.end.y - 1, r.size.x, 1), INK)
	ci.draw_rect(Rect2(r.position.x, r.position.y, 1, r.size.y), INK); ci.draw_rect(Rect2(r.end.x - 1, r.position.y, 1, r.size.y), INK)
	if r.size.y > 3.0: ci.draw_rect(Rect2(r.position.x + 1, r.position.y + 1, r.size.x - 2, 1), STONE_LIT); ci.draw_rect(Rect2(r.position.x + 1, r.end.y - 2, r.size.x - 2, 1), STONE_EDGE)

func _sides(x0: float, x1: float, top: float, bottom: float) -> void:
	## 0.92.0: a room's side walls, seen from above, from the top of its back wall down to its floor's far edge.
	_cap(Rect2(x0 - 6, top, 6, bottom - top)); _cap(Rect2(x1, top, 6, bottom - top))

# ------------------------------------------------------------------ the rooms
func _back_wall(r: Rect2i, kind: String, lv: int) -> void:
	## A workroom's far wall, 42 px tall, standing on the floor's top edge, in its finish (the back room's brick, the loft's boards). Built
	## into it: high windows with the day or the night in them, and a lamp now and then. A wall piece you hang there takes their place.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var night: bool = G.is_night()
	_cap(Rect2(x0 - 6, y0 - WALL_H - CAP_H, x1 - x0 + 12, CAP_H))
	_wall_face(kind, x0 - 4, x1 + 4, y0 - WALL_H)
	var cb: Vector2i = world.card_bin(); var ld: Vector2i = world.loft_door(); var row := r.position.y; var bsr: Rect2 = bin_sign(world)[0]
	var clear := func(tx: int, w: int) -> bool:                       # nothing over the bin or the loft's stair, nor behind a wall piece you hung there
		if kind == "back" and tx + w > cb.x - 1 and tx < cb.x + 3: return false
		if kind == "back" and float(tx * T) - 8.0 < bsr.end.x and float((tx + w) * T) + 8.0 > bsr.position.x: return false      # 0.98.0: nor under the bin's sign
		if kind == "back" and world.has_loft() and tx + w > ld.x - 1 and tx < ld.x + 3: return false
		for k in w:
			if world.town != null and world.town.wall_taken(row, tx + k): return false
		return true
	for i in r.size.x:
		var tx := r.position.x + i; var x := x0 + i * T
		if i % 8 == 2 and clear.call(tx - 1, 2): _pc("win_high_n" if night else "win_high", x - 8, y0 - 22)       # a high window with the day or the night behind it
		elif i % 8 == 6 and clear.call(tx, 1): _pc("sconce_lit" if night else "sconce", x - 8, y0 - 19)          # 0.92.0: a lamp, lit after dark
const FRONT_H := 42.0       # 0.90.0: how tall the shop floor's back wall stands (0.93.0: and every other wall you can hang things on)
func _shop_wall(r: Rect2i, lv: int) -> void:
	## 0.90.0: the shop floor's back wall, in its finish (cream plaster over a walnut wainscot, unless you chose another), with a lamp in
	## every bay. 0.93.0: nothing else is hung there unless you hang it: the cases and frames it used to have are pieces of the Print Shop set.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var H := FRONT_H
	_wall_face("front", x0 - 4, x1 + 4, y0 - H)
	var lamps: Array = world.town.front.sconces() if world.town != null and world.town.front != null else []
	var sd: Vector2i = world.staff_door(); var bs: Vector2i = world.bed_stair(); var sh: Vector2i = world.stock_hatch(); var cs: Vector2i = world.cellar_stair(); var night: bool = G.is_night()
	var row := r.position.y
	var clear := func(tx: int, w: int) -> bool:                       # nothing hangs over the doorways and the hatch, or a tile either side of them
		for o in [sd.x, bs.x, sh.x, cs.x]:
			if tx + w > o - 1 and tx < o + 3: return false
		for k in w:                                                     # 0.90.0: nor behind a wall piece you hung there
			if world.town != null and world.town.wall_taken(row, tx + k): return false
		return true
	for lx in lamps:                                                   # the lamps, one in each bay
		var l: float = lx
		if clear.call(int(floor(l / T)), 1): _pc("sconce_lit" if night else "sconce", l - 8, y0 - 19)

func _draw() -> void:
	if world == null or not world.blocks.has(World.SHOP_SLOT): return
	load_pieces()
	sign_rects.clear()
	if world.in_house() != "": _house(world.in_house())
	var r: Rect2i = world.shop_rect(); var bk: Rect2i = world.back_rect(); var lv := int(G.state.hall_level)
	var up := FRONT_H - 34.0      # 0.90.0: the shop floor's wall is taller: its openings and signs go up with it
	_floor("front", r); _floor("back", bk); _floor("up", world.up_rect())      # 0.93.0: the floors in their finishes, under the walls
	if world.has_loft(): _floor("loft", world.loft_rect())
	if world.has_loft():                                             # the loft, past the back room
		var lf: Rect2i = world.loft_rect(); _back_wall(lf, "loft", lv); _sides(float(lf.position.x * T), float(lf.end.x * T), float(lf.position.y * T) - WALL_H - CAP_H, float(lf.end.y * T))
	_back_wall(bk, "back", lv); _sides(float(bk.position.x * T), float(bk.end.x * T), float(bk.position.y * T) - WALL_H - CAP_H, float(bk.end.y * T))
	if world.has_loft():                                             # the top of the wall between the loft and the back room, and the stair through it
		var lf2: Rect2i = world.loft_rect(); _cap(Rect2(lf2.position.x * T - 6, lf2.end.y * T, lf2.size.x * T + 12, bk.position.y * T - WALL_H - CAP_H - lf2.end.y * T))
		var ld: Vector2i = world.loft_door(); _pc("stair_loft", ld.x * T - 8, bk.position.y * T); _sign(ld.x * T + T, bk.position.y * T - 45, "Loft", Color("6a4a8a"))
	# 0.61.1: the Finished Cards bin, against the back room's far wall, with the cut cards standing in it (six shown at most) and a sign
	var cbn: Vector2i = world.card_bin(); var cbx := float(cbn.x * T); var cby := float(cbn.y * T); var n_bin: int = G.fresh_cards().size() if not G.state.is_empty() else 0
	var bsg: Array = bin_sign(world); var bsr: Rect2 = bsg[0]; sign_rects[String(bsg[1])] = plate(self, bsr.get_center().x, bsr.position.y, String(bsg[1]), Color("7a4a8a"), INF, "stack")      # 0.98.0: on the wall over the bin
	_pc("bin", cbx, cby - 2)
	for k in mini(n_bin, 6): _pc("bin_card", cbx - 3 + k * 4, cby - 8)
	# the top of the wall between the rooms, seen from the back room, then the shop floor's own wall under it
	_cap(Rect2(bk.position.x * T - 6, bk.end.y * T, bk.size.x * T + 12, r.position.y * T - FRONT_H - bk.end.y * T))
	_shop_wall(r, lv); _sides(float(r.position.x * T), float(r.end.x * T), float(r.position.y * T) - FRONT_H, float(r.end.y * T))
	var dy := float(r.position.y * T)
	var sd: Vector2i = world.staff_door(); _pc("door_staff", sd.x * T - 8, dy); _sign(sd.x * T + T, dy - 37 - up, "Staff", Color("3a6a48"))
	# the stairs up to your own room, where you sleep: steps going up into the wall, a lamp-lit landing, and a sign
	var bs: Vector2i = world.bed_stair(); _pc("stair_up", bs.x * T - 8, dy)
	if G.can_sleep(): draw_rect(Rect2(bs.x * T, dy - 33 - up, 2 * T, 7), Color(1.0, 0.86, 0.5, 0.22))      # the landing's light is brighter once it is time for bed
	_sign(bs.x * T + T, dy - 37 - up, "Upstairs", Color("3a5a8a"))
	var cs: Vector2i = world.cellar_stair(); draw_texture(DB.t("dig/stair_down"), Vector2(cs.x * T - 9, dy - 45)); _sign(cs.x * T + T, dy - 37 - up, "Basement", Color("7a4a34"))      # and the steps down to the dig
	# the stock hatch, beside the staff door: a recess with the shop's shelves behind it and a ledge to pass things over
	var sh: Vector2i = world.stock_hatch(); _pc("hatch", sh.x * T - 8, dy); _sign(sh.x * T + T, dy - 37 - up, "Stock", Color("8a5a2a"))
	# 0.90.0: the front wall, its windows and the street door are ShopFront's
	_upstairs()

# ------------------------------------------------------------------ upstairs
const BED_COL := [Color("b8443c"), Color("4066b2"), Color("4e8a4c"), Color("7a4c9c")]      # 0.92.0: the palette's cloth red, blue, green and purple
func _plain_wall(r: Rect2i, room := "") -> void:
	## A room's back wall and side walls: plaster over a painted dado, a wooden skirting; the near wall seen from above. A bedroom's wall is
	## 34 px; 0.93.0: the room upstairs (room "up") takes wall pieces, so its wall is 42 px and in its finish.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var y1 := float(r.end.y * T)
	if room != "":
		_cap(Rect2(x0 - 6, y0 - WALL_H - CAP_H, x1 - x0 + 12, CAP_H)); _wall_face(room, x0 - 4, x1 + 4, y0 - WALL_H); _sides(x0, x1, y0 - WALL_H - CAP_H, y1); return
	_cap(Rect2(x0 - 6, y0 - 40, x1 - x0 + 12, 6)); _strip("w_plain", x0 - 4, x1 + 4, y0 - 34)
	_sides(x0, x1, y0 - 40, y1); _cap(Rect2(x0 - 6, y1, x1 - x0 + 12, CAP_H))      # the near wall, seen from above
func _upstairs() -> void:
	## 0.74.0: the floor over the shop. Four bedrooms along the back, each with a bed, a chest and a window; the middle room they open on to; the stairwell down.
	var ur: Rect2i = world.up_rect(); var night: bool = G.is_night()
	for i in World.BEDROOMS:
		var br: Rect2i = world.up_bed(i); _plain_wall(br); var bx := float(br.position.x * T); var by := float(br.position.y * T)
		_pc("win_bed%d%s" % [i, "_n" if night else ""], bx + br.size.x * T / 2.0 - 18.0, by - 15)      # a window over the middle of the wall, curtains in the room's colour
		_pc("lamp_small" if night else "lamp_small_off", bx + br.size.x * T - 26.0, by - 16)      # 0.92.0: and a lamp by it, lit after dark
		_pc("bed%d" % i, bx, by - 4)                                                                    # the bed, its head to the wall
		var ct: Vector2i = world.up_chest_tile(i); _pc("chest", ct.x * T, ct.y * T - 1)               # the chest, its lid to the wall
	# the wall between the bedrooms and the middle room: its top seen from above, its face to the middle room, and a doorway under each bedroom
	_plain_wall(ur, "up"); var uy := float(ur.position.y * T)
	for i in World.BEDROOMS:
		var ud: Vector2i = world.up_door(i); var dx0 := float(ud.x * T)
		_pc("door_bed", dx0 - 8, uy)
		draw_rect(Rect2(dx0 + T - 4, uy - 37, 8, 6), INK); draw_rect(Rect2(dx0 + T - 3, uy - 36, 6, 4), BED_COL[i])      # a plate in the room's colour over its door
		for wxk in [dx0 - 22.0, dx0 + 2 * T + 6.0]:                                                     # a lamp on the wall either side of the door
			if wxk < ur.position.x * T + 4 or wxk > ur.end.x * T - 16: continue
			if i == World.MIRROR_DOOR and wxk > dx0: continue                                           # 0.92.11: where the mirror stands instead
			_pc("lamp_small" if night else "lamp_small_off", wxk, uy - 18)
	_pc("c_mirror", world.mirror_x(), uy + 1)                                                            # 0.92.11: a cheval mirror by the third door: change how you look
	# the stairwell: a railed opening in the floor with the steps going down into the dark
	var st: Vector2i = world.up_stair(); var sx := float(st.x * T); var sy := float(st.y * T)
	_pc("stairwell", sx - 2, sy - 2)
	for px in [sx + 4.0, sx + 2 * T - 6.0]: draw_rect(Rect2(px, sy - 16, 2, 5), INK)                  # the sign stands on the rail, on two short posts
	_sign(sx + T, sy - 33, "Downstairs", Color("3a5a8a"), float(ur.end.x * T) + 2.0)

# ------------------------------------------------------------------ the city's shops
func _house(id: String) -> void:
	## One of the city's shops, inside: its back wall (one picture for each shop, its trade on the shelves; the windows dark at night) with its name over it, its side walls, and the front wall with the street door.
	var r: Rect2i = world.house_rect(id); var f: Font = DB.fonts["Jersey10-Regular"]
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var y1 := float(r.end.y * T)
	var key := ("works" if world.is_lot(id) else id) + ("_night" if G.is_night() else "_day"); var mid := (x0 + x1) / 2.0
	if not World.house_plan(id).is_empty(): _planned(id, r, World.house_plan(id), key); return
	if wall_at.has(key):
		var a: Dictionary = wall_at[key]; var ww := minf(float(a.w), x1 - x0 + 8.0)
		_cap(Rect2(x0 - 6, y0 - 78, x1 - x0 + 12, 7))
		draw_texture_rect_region(wall_tex, Rect2(x0 - 4, y0 - 72, ww, float(a.h)), Rect2(float(a.x), float(a.y), ww, float(a.h)))
	var ny := y0 - 68.0
	sign_rects[String(world.house_name(id))] = plate(self, mid, ny - (17.0 if id == "hall" else 3.0), String(world.house_name(id)), Color("5a3d28"))      # (1.17.0: in the Grand Hall it hangs over the cards: they covered half of it) 0.98.0: its name on a sign like the shop's, sized to the name
	_sides(x0, x1, y0 - 78, y1 + 8)
	var dx := float((r.position.x + r.size.x / 2) * T)
	_cap(Rect2(x0 - 6, y1, dx - T - x0 + 6, 8)); _cap(Rect2(dx + T, y1, x1 - dx - T + 6, 8))      # the front wall, seen from above, either side of the door
	if not prompt_up: draw_string(f, Vector2(dx - 60, y1 + 26), "To the street", HORIZONTAL_ALIGNMENT_CENTER, 120, 16, Color("d8c4a0"))

static var house_tex: Texture2D = null  # 1.18.0: the shops' own floors (art_src/art280_rooms.py)
static var house_at := {}
static func runs_of(pl: Dictionary) -> Array:
	## A room's floor, cut into runs of columns that begin and end in the same rows: [first column, last + 1, first row, last row + 1], in tiles from its corner.
	var w := int(pl.size[0]); var h := int(pl.size[1]); var xs := {0: true, w: true}
	for q in pl.get("cut", []): xs[int(q[0])] = true; xs[int(q[0]) + int(q[2])] = true
	var ks: Array = xs.keys(); ks.sort(); var out := []
	for i in ks.size() - 1:
		var top := 0; var bot := h
		for q in pl.get("cut", []):
			if int(ks[i]) < int(q[0]) or int(ks[i]) >= int(q[0]) + int(q[2]): continue
			if int(q[1]) == 0: top = maxi(top, int(q[3]))
			else: bot = mini(bot, int(q[1]))
		if not out.is_empty() and out[-1][2] == top and out[-1][3] == bot: out[-1][1] = int(ks[i + 1])
		else: out.append([int(ks[i]), int(ks[i + 1]), top, bot])
	return out
func _planned(id: String, r: Rect2i, pl: Dictionary, key: String) -> void:
	## 1.18.0: a shop with a shape and a floor of its own (data/house_plans.json): corners cut off it, its door and its sign where its trade wants them.
	if house_tex == null: house_tex = load("res://assets/interior/house_floors.png"); house_at = DB._json("res://data/house_floors.json")
	var o := Vector2(r.position * T); var fa: Array = house_at[id]; var R := runs_of(pl); var wa: Dictionary = wall_at[key]; var fc: Dictionary = wall_at[id + "_face"]; var dx := float(world.house_door(id) * T); var n := R.size()
	for i in n:
		var a := float(int(R[i][0]) * T); var b := float(int(R[i][1]) * T); var t := float(int(R[i][2]) * T); var u := float(int(R[i][3]) * T)
		draw_texture_rect_region(house_tex, Rect2(o.x + a, o.y + t, b - a, u - t), Rect2(float(fa[0]) + a, float(fa[1]) + t, b - a, u - t))
		var x := a - (4.0 if i == 0 else 0.0); var e := b + (4.0 if i == n - 1 else 0.0); var wy := o.y + t - 72.0
		if t == 0.0: draw_texture_rect_region(wall_tex, Rect2(o.x + x, wy, e - x, 72.0), Rect2(float(wa.x) + x + 4.0, float(wa.y), e - x, 72.0))
		else:                                                            # a corner cut off: a plain stretch of the same wall, nearer
			var q := x
			while q < e: var cw := minf(float(fc.w), e - q); draw_texture_rect_region(wall_tex, Rect2(o.x + q, wy, cw, 72.0), Rect2(float(fc.x), float(fc.y), cw, 72.0)); q += cw
			draw_rect(Rect2(o.x + (b - 1.0 if i == 0 else a), wy, 1, 72), INK)
		_cap(Rect2(o.x + x - (2.0 if i == 0 else 0.0), wy - 6.0, e - x + (2.0 if i == 0 else 0.0) + (2.0 if i == n - 1 else 0.0), 7))
		var fy := o.y + u                                                # the front wall, seen from above, but for the doorway
		if dx - T >= o.x + a and dx + T <= o.x + b and u == float(r.size.y * T): _cap(Rect2(o.x + a - (6.0 if i == 0 else 0.0), fy, dx - T - o.x - a + (6.0 if i == 0 else 0.0), 8)); _cap(Rect2(dx + T, fy, o.x + b - dx - T + (6.0 if i == n - 1 else 0.0), 8))
		else: _cap(Rect2(o.x + a - (6.0 if i == 0 else 0.0), fy, b - a + (6.0 if i == 0 else 0.0) + (6.0 if i == n - 1 else 0.0), 8))
	_cap(Rect2(o.x - 6, o.y + int(R[0][2]) * T - 78, 6, (int(R[0][3]) - int(R[0][2])) * T + 86)); _cap(Rect2(o.x + r.size.x * T, o.y + int(R[-1][2]) * T - 78, 6, (int(R[-1][3]) - int(R[-1][2])) * T + 86))
	draw_texture_rect_region(house_tex, Rect2(dx - T, o.y + r.size.y * T, 2 * T, 15), Rect2(float(fa[0]) + dx - o.x - T, float(fa[1]) + float(fa[3]) - 2.0, 2 * T, 2)); draw_rect(Rect2(dx - T, o.y + r.size.y * T + 15, 2 * T, 1), INK)      # the mat runs out under the door
	for i in n - 1:                                                      # where one stretch steps back from the next
		var x := o.x + int(R[i][1]) * T; var t0 := int(R[i][2]) * T; var t1 := int(R[i + 1][2]) * T; var b0 := int(R[i][3]) * T; var b1 := int(R[i + 1][3]) * T
		if t0 != t1: _cap(Rect2(x - (6.0 if t0 > t1 else 0.0), o.y - 78 + minf(t0, t1), 6, absf(t0 - t1) + 7))
		if b0 != b1: _cap(Rect2(x - (6.0 if b0 < b1 else 0.0), o.y + minf(b0, b1), 6, absf(b0 - b1) + 8))
	sign_rects[String(world.house_name(id))] = plate(self, o.x + float(pl.sign) * T, o.y - 71.0, String(world.house_name(id)), Color("5a3d28"))
	if not prompt_up: draw_string(DB.fonts["Jersey10-Regular"], Vector2(dx - 60, o.y + r.size.y * T + 26), "To the street", HORIZONTAL_ALIGNMENT_CENTER, 120, 16, Color("d8c4a0"))

# ------------------------------------------------------------------ lamps
func _sync_lights() -> void:
	## 0.92.0: every lamp on these walls is a light of its own (Lighting kind "lamp", a little less reach than a street lamp's): the back room's and the loft's,
	## those upstairs, and the city shops' (their places come with the wall pictures, data/walls.json). Kept in step with the rooms as they change.
	if world == null or G.state.is_empty() or not world.blocks.has(World.SHOP_SLOT): return
	var sig0 := "%s|%s|%d|%s|%d" % [world.in_house(), world.in_shop(), int(G.state.hall_level), world.has_loft(), wall_rev]
	if sig0 == light_sig0: return
	light_sig0 = sig0
	var want := {}
	if world.in_house() != "":
		var hid: String = world.in_house(); var r: Rect2i = world.house_rect(hid); var key := ("works" if world.is_lot(hid) else hid) + "_night"
		if wall_at.has(key):
			for l in wall_at[key].get("lamps", []): want["h:%s:%d:%d" % [hid, int(l[0]), int(l[1])]] = [Vector2(r.position.x * T - 4 + float(l[0]), r.position.y * T - 72 + float(l[1])), String(l[2]) if (l as Array).size() > 2 else "lamp"]
	elif world.in_shop():
		var rooms := [[world.back_rect(), "back"]]
		if world.has_loft(): rooms.append([world.loft_rect(), "loft"])
		for rr in rooms:
			var rm: Rect2i = rr[0]
			for i in rm.size.x:
				if i % 8 == 6 and not _lamp_hidden(rm, String(rr[1]), rm.position.x + i): want["w:%d:%d" % [rm.position.x + i, rm.position.y]] = [Vector2((rm.position.x + i) * T, rm.position.y * T - 11), "lamp"]
		var ur: Rect2i = world.up_rect()
		for i in World.BEDROOMS:
			var br: Rect2i = world.up_bed(i); want["b:%d" % i] = [Vector2(br.position.x * T + br.size.x * T - 18, br.position.y * T - 9), "candle"]
			var ud: Vector2i = world.up_door(i)
			for wxk in [ud.x * T - 22.0, ud.x * T + 2 * T + 6.0]:
				if wxk < ur.position.x * T + 4 or wxk > ur.end.x * T - 16: continue
				want["u:%d" % int(wxk)] = [Vector2(wxk + 8, ur.position.y * T - 11), "candle"]
	var sig := ",".join(want.keys())
	if sig == light_sig: return
	light_sig = sig
	for k in lights.keys():
		if not want.has(k):
			if is_instance_valid(lights[k]): lights[k].queue_free()
			lights.erase(k)
	for k in want:
		if not lights.has(k): lights[k] = Lighting.spot(self, String(want[k][1]), want[k][0] - position, 0.8 if String(want[k][1]) == "lamp" else 1.0)

func _lamp_hidden(r: Rect2i, kind: String, tx: int) -> bool:
	## 0.93.0: a lamp built into a workroom's wall is not there where a wall piece hangs (or over the bin or the loft stair): it gives no light then.
	if world.town != null and world.town.wall_taken(r.position.y, tx): return true
	var cb: Vector2i = world.card_bin(); var ld: Vector2i = world.loft_door()
	var bsr: Rect2 = bin_sign(world)[0]
	if kind == "back" and float(tx * T) - 8.0 < bsr.end.x and float((tx + 1) * T) + 8.0 > bsr.position.x: return true      # 0.98.0
	return (kind == "back" and tx + 1 > cb.x - 1 and tx < cb.x + 3) or (kind == "back" and world.has_loft() and tx + 1 > ld.x - 1 and tx < ld.x + 3)

# ------------------------------------------------------------------ signs
func _sign(cx: float, top: float, text: String, col: Color, right_limit := INF) -> void: sign_rects[text] = plate(self, cx, top, text, col, right_limit)

# 0.98.0: a sign's plate is sized to its word, so no letter runs past its edge. Each style: [letter size, pad from the plate's edge to
# the word, the plate's height outside its outline, the first line's baseline below the plate's outer top, the step to the next line].
# "wall": the signs over the doors and hatches (a brass screw and a cream line inside the pad); "stack": the same, its words on two lines
# (the Finished Cards bin, whose sign has to stand over a bin in the corner); "card": the OPEN and CLOSED card hung in the shop window.
const SIGN_STYLE := {"wall": [13, 10.0, 19.0, 13.0, 0.0], "stack": [12, 10.0, 25.0, 11.0, 10.0], "card": [10, 4.0, 13.0, 9.0, 0.0]}
static func plate_size(text: String, style := "wall") -> Vector2:
	## How big a sign's plate is for its word, outline included.
	var st: Array = SIGN_STYLE[style]; var f: Font = DB.fonts["Jersey10-Regular"]; var tw := 0.0
	for ln in text.split("\n"): tw = maxf(tw, ceilf(f.get_string_size(ln, HORIZONTAL_ALIGNMENT_LEFT, -1, int(st[0])).x))
	return Vector2(tw + 2.0 * float(st[1]), float(st[2]))
static func plate_room(text: String, style := "wall") -> Rect2:
	## Where the words may be drawn on a plate, from the plate's outer top left: inside the outline, clear of the screws and the cream line.
	var sz := plate_size(text, style)
	return Rect2(3.0, 2.0, sz.x - 6.0, sz.y - 4.0) if style == "card" else Rect2(7.0, 3.0, sz.x - 14.0, sz.y - 6.0)
static func plate_words(ci: CanvasItem, x: float, top: float, text: String, style := "wall", shadow := true) -> void:
	## A sign's words, each line centred, with their shadow, for a plate whose outer top left is (x, top).
	var st: Array = SIGN_STYLE[style]; var f: Font = DB.fonts["Jersey10-Regular"]; var w := plate_size(text, style).x - 2.0 * float(st[1])
	var y := top + float(st[3])
	for ln in text.split("\n"):
		var at := Vector2(x + float(st[1]), y)
		if shadow: ci.draw_string(f, at + Vector2(0, 1), ln, HORIZONTAL_ALIGNMENT_CENTER, w, int(st[0]), Color(0.08, 0.06, 0.1, 0.55))
		ci.draw_string(f, at, ln, HORIZONTAL_ALIGNMENT_CENTER, w, int(st[0]), Color("f8ecd4")); y += float(st[4])
static func plate(ci: CanvasItem, cx: float, top: float, text: String, col: Color, right_limit := INF, style := "wall") -> Rect2:
	## 0.63.0: a sign over a door or a hatch: an enamel plate on the wall, as wide as its word, with a lit top edge, a shaded foot, a thin
	## cream line round the face, a brass screw at each end and its word in cream with a shadow under it. One look for every sign in the shop.
	## 0.98.0: centred on cx with its outer top at top, kept left of right_limit; returns the plate's rect, outline included. Style "card"
	## (the card hung in the shop window) has smaller letters and no screws or line.
	var sz := plate_size(text, style); var w: float = sz.x; var x: float = roundf(cx - w / 2.0); top = roundf(top)
	if x + w > right_limit: x = roundf(right_limit - w)
	var y := top + 1.0; var h: float = sz.y - 2.0; var cream := Color("f8ecd4"); var brass := Color("dfad65")
	ci.draw_rect(Rect2(x + 2, y + h + 1, w - 4, 1), Color(0.1, 0.08, 0.14, 0.3))                         # its shadow on the wall
	ci.draw_rect(Rect2(x + 1, y - 1, w - 2, h + 2), INK); ci.draw_rect(Rect2(x, y, w, h), INK)              # the outline, corners cut
	ci.draw_rect(Rect2(x + 1, y, w - 2, h), col); ci.draw_rect(Rect2(x + 1, y, w - 2, 1), col.lightened(0.4)); ci.draw_rect(Rect2(x + 1, y + h - 2, w - 2, 2), col.darkened(0.35))
	if style != "card":
		ci.draw_rect(Rect2(x + 2.5, y + 1.5, w - 5, h - 3), Color(cream, 0.4), false, 1.0)                  # the line round the face
		for sx in [x + 4.0, x + w - 6.0]: ci.draw_rect(Rect2(sx, y + roundf(h / 2.0) - 1.0, 2, 2), INK); ci.draw_rect(Rect2(sx, y + roundf(h / 2.0) - 1.0, 1, 1), brass)
	plate_words(ci, x, top, text, style)
	return Rect2(x, top, w, sz.y)

static func bin_sign(w) -> Array:
	## 0.98.0: the Finished Cards sign: [its rect, its words]. It hangs at the top of the back room's wall straight over the bin, its foot
	## just behind the cards standing in the bin, and stays inside the room's corner.
	var cb: Vector2i = w.card_bin(); var bk: Rect2i = w.back_rect(); var text := "Finished\nCards"; var sz := plate_size(text, "stack")
	var x := roundf(float(cb.x * T) + float(T) - sz.x / 2.0); x = minf(x, float(bk.end.x * T) - 3.0 - sz.x)
	return [Rect2(x, float(cb.y * T) - WALL_H, sz.x, sz.y), text]
