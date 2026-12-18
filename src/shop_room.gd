class_name ShopRoom
extends Node2D
## The walls of the shop, and of every room you walk into. Out front: plaster over a panelled wainscot, cases of boxed cards and
## framed cards. Behind the wall with the staff door: a plainer back room of brick, pipes and stock. Drawn over the floor and under
## everything that stands on it.
## 0.92.0: built from pieces of pixel art (assets/interior/room.png, drawn by art_src/art92_cityin_room.py with the fixtures' renderer):
## a room's back wall is a strip that repeats along it, what is built into it or hung on it is set along it where it always stood, the
## tops of the walls are dressed stone, and each room has the small things that make it look lived in (stacked card boxes, a broom,
## a cat asleep on a chair). The lamps on these walls are lights of their own after dark (_sync_lights).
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
var lights := {}                        # 0.92.0: key -> the LightSpot of a lamp on these walls
var light_sig := ""
var light_sig0 := ""

func _process(_dt: float) -> void:
	var up: bool = world != null and world.hud != null and world.hud.prompt.visible
	if up != prompt_up: prompt_up = up; queue_redraw()
	if G.is_night() != night_was: night_was = G.is_night(); queue_redraw()      # 0.86.0: the windows go dark at nightfall while you are inside
	_sync_lights()

static func load_pieces() -> void:
	if tex == null: tex = load("res://assets/interior/room.png"); at = DB._json("res://data/room.json")
	if wall_tex == null: wall_tex = load("res://assets/interior/walls.png"); wall_at = DB._json("res://data/walls.json")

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
	## A workroom's far wall, 34 px tall, standing on the floor's top edge: the back room's brick with its pipe, or the loft's boards.
	## High windows with the day or the night in them, tools on a peg rail, a lamp now and then, and stock stood along its foot.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var night: bool = G.is_night()
	_cap(Rect2(x0 - 6, y0 - 40, x1 - x0 + 12, 6))
	_strip("w_loft" if kind == "loft" else "w_back", x0 - 4, x1 + 4, y0 - 34)
	var cb: Vector2i = world.card_bin(); var ld: Vector2i = world.loft_door(); var row := r.position.y
	var clear := func(tx: int, w: int) -> bool:                       # nothing over the bin or the loft's stair, nor behind a wall piece you hung there
		if kind == "back" and tx + w > cb.x - 1 and tx < cb.x + 3: return false
		if kind == "back" and world.has_loft() and tx + w > ld.x - 1 and tx < ld.x + 3: return false
		for k in w:
			if world.town != null and world.town.wall_taken(row, tx + k): return false
		return true
	for i in r.size.x:
		var tx := r.position.x + i; var x := x0 + i * T
		if i % 8 == 2 and clear.call(tx - 1, 2): _pc("win_high_n" if night else "win_high", x - 8, y0 - 16)       # a high window with the day or the night behind it
		elif i % 8 == 6 and clear.call(tx - 1, 3): _pc("pegs", x - 16, y0 - 20)                                   # tools on pegs
		elif i % 8 == 4 and clear.call(tx, 1): _pc("sconce_lit" if night else "sconce", x - 8, y0 - 17)          # 0.92.0: a lamp, lit after dark
		if kind == "back" and i % 16 == 10 and clear.call(tx, 2): _pc("c_notes", x, y0 - 13)                     # 0.92.0: the orders board
		if kind == "back" and i % 16 == 14 and clear.call(tx, 2): _pc("c_shelf", x, y0 - 22)
	for it in (_FOOT_BACK if kind == "back" else _FOOT_LOFT):              # 0.92.0: stock stood along the wall's foot (anything set down there stands in front of it)
		var i2: int = int(it[1])
		while i2 < r.size.x - 1:
			var tx2 := r.position.x + i2
			if clear.call(tx2 - 1, int(it[2]) + 2): _pc(String(it[0]), x0 + i2 * T, y0 + 1)
			i2 += int(it[3])
const _FOOT_BACK := [["c_boxes", 1, 2, 23], ["c_broom", 7, 1, 23], ["c_rolls", 12, 2, 23], ["c_crate", 18, 1, 23], ["c_mop", 21, 1, 23]]      # [piece, first column, tiles wide, every how many]
const _FOOT_LOFT := [["c_crate", 2, 1, 13], ["c_boxes", 8, 2, 13]]

const FRONT_H := 42.0       # 0.90.0: how tall the shop floor's back wall stands (the back room's is 34)
func _shop_wall(r: Rect2i, lv: int) -> void:
	## 0.90.0: the shop floor's back wall, made to look like a shop and not a box: a moulded cornice, cream plaster above a panelled
	## wainscot with a rail along it, and in every bay between two wooden pilasters a case of boxed cards, a lamp and a framed card.
	## The sides are ShopRoom's usual walls; the front wall is ShopFront's.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var H := FRONT_H
	_strip("w_shop", x0 - 4, x1 + 4, y0 - H)
	var lamps: Array = world.town.front.sconces() if world.town != null and world.town.front != null else []
	var sd: Vector2i = world.staff_door(); var bs: Vector2i = world.bed_stair(); var sh: Vector2i = world.stock_hatch(); var night: bool = G.is_night()
	var row := r.position.y
	var clear := func(tx: int, w: int) -> bool:                       # nothing hangs over the doorways and the hatch, or a tile either side of them
		for o in [sd.x, bs.x, sh.x]:
			if tx + w > o - 1 and tx < o + 3: return false
		for k in w:                                                     # 0.90.0: nor behind a wall piece you hung there
			if world.town != null and world.town.wall_taken(row, tx + k): return false
		return true
	for i in range(0, r.size.x, 6):
		var tx := r.position.x + i; var x := x0 + i * T
		if i > 0 and clear.call(tx, 1): _pc("pilaster", x - 8, y0)                                    # a pilaster between two bays
		if clear.call(tx + 1, 2) and tx + 3 <= r.end.x: _pc("case", x + 8, y0 - 15)                  # a glass-fronted case of boxed cards
		if clear.call(tx + 4, 2) and tx + 6 <= r.end.x:                                                # a framed card, the shop's pride; now and then a poster
			if (i / 6) % 3 == 2: _pc("c_poster%d" % ((i / 18) % 3), x + 4.0 * T + 8, y0 - 18)
			else: _pc("frame%d" % ((i / 6) % 4), x + 4.0 * T + 8, y0 - 17)
	for lx in lamps:                                                   # the lamps, one in each bay
		var l: float = lx
		if clear.call(int(floor(l / T)), 1): _pc("sconce_lit" if night else "sconce", l - 8, y0 - 19)

func _draw() -> void:
	if world == null or not world.blocks.has(World.SHOP_SLOT): return
	load_pieces()
	if world.in_house() != "": _house(world.in_house())
	var r: Rect2i = world.shop_rect(); var bk: Rect2i = world.back_rect(); var lv := int(G.state.hall_level)
	var up := FRONT_H - 34.0      # 0.90.0: the shop floor's wall is taller: its openings and signs go up with it
	if world.has_loft():                                             # the loft, past the back room
		var lf: Rect2i = world.loft_rect(); _back_wall(lf, "loft", lv); _sides(float(lf.position.x * T), float(lf.end.x * T), float(lf.position.y * T) - 40.0, float(lf.end.y * T))
	_back_wall(bk, "back", lv); _sides(float(bk.position.x * T), float(bk.end.x * T), float(bk.position.y * T) - 40.0, float(bk.end.y * T))
	if world.has_loft():                                             # the top of the wall between the loft and the back room, and the stair through it
		var lf2: Rect2i = world.loft_rect(); _cap(Rect2(lf2.position.x * T - 6, lf2.end.y * T, lf2.size.x * T + 12, bk.position.y * T - 40 - lf2.end.y * T))
		var ld: Vector2i = world.loft_door(); _pc("stair_loft", ld.x * T - 8, bk.position.y * T); _sign(ld.x * T + T, bk.position.y * T - 36, "Loft", Color("6a4a8a"))
	# 0.61.1: the Finished Cards bin, against the back room's far wall, with the cut cards standing in it (six shown at most) and a sign
	var cbn: Vector2i = world.card_bin(); var cbx := float(cbn.x * T); var cby := float(cbn.y * T); var n_bin: int = G.fresh_cards().size() if not G.state.is_empty() else 0
	_pc("bin", cbx, cby - 2)
	for k in mini(n_bin, 6): _pc("bin_card", cbx - 3 + k * 4, cby - 8)
	_sign(cbx + T, cby - 36, "Finished Cards", Color("7a4a8a"), float(bk.end.x * T) + 2.0)
	# the top of the wall between the rooms, seen from the back room, then the shop floor's own wall under it
	_cap(Rect2(bk.position.x * T - 6, bk.end.y * T, bk.size.x * T + 12, r.position.y * T - FRONT_H - bk.end.y * T))
	_shop_wall(r, lv); _sides(float(r.position.x * T), float(r.end.x * T), float(r.position.y * T) - FRONT_H, float(r.end.y * T))
	var dy := float(r.position.y * T)
	var sd: Vector2i = world.staff_door(); _pc("door_staff", sd.x * T - 8, dy); _sign(sd.x * T + T, dy - 36 - up, "Staff", Color("3a6a48"))
	# the stairs up to your own room, where you sleep: steps going up into the wall, a lamp-lit landing, and a sign
	var bs: Vector2i = world.bed_stair(); _pc("stair_up", bs.x * T - 8, dy)
	if G.can_sleep(): draw_rect(Rect2(bs.x * T, dy - 33 - up, 2 * T, 7), Color(1.0, 0.86, 0.5, 0.22))      # the landing's light is brighter once it is time for bed
	_sign(bs.x * T + T, dy - 36 - up, "Upstairs", Color("3a5a8a"))
	# the stock hatch, beside the staff door: a recess with the shop's shelves behind it and a ledge to pass things over
	var sh: Vector2i = world.stock_hatch(); _pc("hatch", sh.x * T - 8, dy); _sign(sh.x * T + T, dy - 36 - up, "Stock", Color("8a5a2a"))
	# 0.90.0: the front wall, its windows and the street door are ShopFront's
	_upstairs()

# ------------------------------------------------------------------ upstairs
const BED_COL := [Color("b8443c"), Color("4066b2"), Color("4e8a4c"), Color("7a4c9c")]      # 0.92.0: the palette's cloth red, blue, green and purple
func _plain_wall(r: Rect2i) -> void:
	## A room's back wall and side walls with nothing hung on them: plaster over a painted dado, a wooden skirting; the near wall seen from above.
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var y1 := float(r.end.y * T)
	_cap(Rect2(x0 - 6, y0 - 40, x1 - x0 + 12, 6)); _strip("w_plain", x0 - 4, x1 + 4, y0 - 34)
	_sides(x0, x1, y0 - 40, y1); _cap(Rect2(x0 - 6, y1, x1 - x0 + 12, 7))      # the near wall, seen from above
func _upstairs() -> void:
	## 0.74.0: the floor over the shop. Four bedrooms along the back, each with a bed, a chest and a window; the middle room they open on to; the stairwell down.
	var ur: Rect2i = world.up_rect(); var night: bool = G.is_night()
	for i in World.BEDROOMS:
		var br: Rect2i = world.up_bed(i); _plain_wall(br); var bx := float(br.position.x * T); var by := float(br.position.y * T)
		_pc("win_bed%d%s" % [i, "_n" if night else ""], bx + br.size.x * T / 2.0 - 18.0, by - 15)      # a window over the middle of the wall, curtains in the room's colour
		_pc("lamp_small" if night else "lamp_small_off", bx + br.size.x * T - 26.0, by - 16)      # 0.92.0: and a lamp by it, lit after dark
		_pc("bed%d" % i, bx, by - 4)                                                                    # the bed, its head to the wall
		var ct: Vector2i = world.up_chest_tile(i); _pc("chest", ct.x * T, ct.y * T - 1)               # the chest, its lid to the wall
		if i % 2 == 0: _pc("c_poster%d" % (i / 2), bx + 2.0 * T + 6.0, by - 17)                       # 0.92.0: a poster in every other room
	# the wall between the bedrooms and the middle room: its top seen from above, its face to the middle room, and a doorway under each bedroom
	var b0: Rect2i = world.up_bed(0); var top := float(b0.end.y * T) + 7.0
	_cap(Rect2(ur.position.x * T - 6, top, ur.size.x * T + 12, ur.position.y * T - 40 - top + 6))
	_plain_wall(ur); var uy := float(ur.position.y * T)
	for i in World.BEDROOMS:
		var ud: Vector2i = world.up_door(i); var dx0 := float(ud.x * T)
		_pc("door_bed", dx0 - 8, uy)
		draw_rect(Rect2(dx0 + T - 4, uy - 37, 8, 6), INK); draw_rect(Rect2(dx0 + T - 3, uy - 36, 6, 4), BED_COL[i])      # a plate in the room's colour over its door
		for wxk in [dx0 - 22.0, dx0 + 2 * T + 6.0]:                                                     # a lamp on the wall either side of the door
			if wxk < ur.position.x * T + 4 or wxk > ur.end.x * T - 16: continue
			if i == World.MIRROR_DOOR and wxk > dx0: continue                                           # 0.92.11: where the mirror stands instead
			_pc("lamp_small" if night else "lamp_small_off", wxk, uy - 18)
	_pc("c_mirror", world.mirror_x(), uy + 1)                                                            # 0.92.11: a cheval mirror by the third door: change how you look
	_pc("c_shelf", ur.position.x * T + 5.0 * T, uy - 24); _pc("c_cat", ur.position.x * T + 5.0 * T, uy + 1)      # 0.92.0: between the first two doors, a shelf and the cat's chair under it
	_pc("c_plant", ur.position.x * T + 20.0 * T, uy + 1); _pc("c_boxes", ur.position.x * T + 12.0 * T, uy + 1)      # a plant, and boxes no one has unpacked
	# the stairwell: a railed opening in the floor with the steps going down into the dark
	var st: Vector2i = world.up_stair(); var sx := float(st.x * T); var sy := float(st.y * T)
	_pc("stairwell", sx - 2, sy - 2)
	for px in [sx + 4.0, sx + 2 * T - 6.0]: draw_rect(Rect2(px, sy - 16, 2, 5), INK)                  # the sign stands on the rail, on two short posts
	_sign(sx + T, sy - 27, "Downstairs", Color("3a5a8a"), float(ur.end.x * T) + 2.0)

# ------------------------------------------------------------------ the city's shops
func _house(id: String) -> void:
	## One of the city's shops, inside: its back wall (one picture for each shop, its trade on the shelves; the windows dark at night) with its name over it, its side walls, and the front wall with the street door.
	var r: Rect2i = world.house_rect(id); var f: Font = DB.fonts["Jersey10-Regular"]
	var x0 := float(r.position.x * T); var x1 := float(r.end.x * T); var y0 := float(r.position.y * T); var y1 := float(r.end.y * T)
	var key := ("works" if world.is_lot(id) else id) + ("_night" if G.is_night() else "_day"); var mid := (x0 + x1) / 2.0
	if wall_at.has(key):
		var a: Dictionary = wall_at[key]; var ww := minf(float(a.w), x1 - x0 + 8.0)
		_cap(Rect2(x0 - 6, y0 - 78, x1 - x0 + 12, 7))
		draw_texture_rect_region(wall_tex, Rect2(x0 - 4, y0 - 72, ww, float(a.h)), Rect2(float(a.x), float(a.y), ww, float(a.h)))
	var ny := y0 - 68.0
	var nm := String(world.house_name(id)); var nw := f.get_string_size(nm, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 12.0
	draw_rect(Rect2(mid - nw / 2.0 - 1, ny - 1, nw + 2, 14), INK); draw_rect(Rect2(mid - nw / 2.0, ny, nw, 12), Color("3b281c")); draw_rect(Rect2(mid - nw / 2.0, ny, nw, 1), Color("dfad65"))
	draw_string(f, Vector2(mid - nw / 2.0, ny + 9), nm, HORIZONTAL_ALIGNMENT_CENTER, nw, 16, Color("f1c992"))
	_sides(x0, x1, y0 - 78, y1 + 8)
	var dx := float((r.position.x + r.size.x / 2) * T)
	_cap(Rect2(x0 - 6, y1, dx - T - x0 + 6, 8)); _cap(Rect2(dx + T, y1, x1 - dx - T + 6, 8))      # the front wall, seen from above, either side of the door
	if not prompt_up: draw_string(f, Vector2(dx - 60, y1 + 26), "to the street", HORIZONTAL_ALIGNMENT_CENTER, 120, 16, Color("a6927c"))

# ------------------------------------------------------------------ lamps
func _sync_lights() -> void:
	## 0.92.0: every lamp on these walls is a light of its own (Lighting kind "lamp", a little less reach than a street lamp's): the back room's and the loft's,
	## those upstairs, and the city shops' (their places come with the wall pictures, data/walls.json). Kept in step with the rooms as they change.
	if world == null or G.state.is_empty() or not world.blocks.has(World.SHOP_SLOT): return
	var sig0 := "%s|%s|%d|%s" % [world.in_house(), world.in_shop(), int(G.state.hall_level), world.has_loft()]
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
				if i % 8 == 4: want["w:%d:%d" % [rm.position.x + i, rm.position.y]] = [Vector2((rm.position.x + i) * T, rm.position.y * T - 9), "lamp"]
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

# ------------------------------------------------------------------ signs
func _sign(cx: float, top: float, text: String, col: Color, right_limit := INF) -> void:
	## 0.63.0: a sign over a door or a hatch: an enamel plate on the wall, as wide as its word, with a lit top edge, a shaded foot, a thin
	## cream line round the face, a brass screw at each end and its word in cream with a shadow under it. One look for every sign in the shop.
	var f: Font = DB.fonts["Jersey10-Regular"]; var tw: float = ceilf(f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x); var w: float = tw + 18.0; var h := 12.0
	var x: float = roundf(cx - w / 2.0)
	if x + w > right_limit: x = roundf(right_limit - w)
	var cream := Color("f8ecd4"); var brass := Color("dfad65")
	draw_rect(Rect2(x + 2, top + h + 1, w - 4, 1), Color(0.1, 0.08, 0.14, 0.3))                       # its shadow on the wall
	draw_rect(Rect2(x + 1, top - 1, w - 2, h + 2), INK); draw_rect(Rect2(x, top, w, h), INK)            # the outline, corners cut
	draw_rect(Rect2(x + 1, top, w - 2, h), col); draw_rect(Rect2(x + 1, top, w - 2, 1), col.lightened(0.4)); draw_rect(Rect2(x + 1, top + h - 2, w - 2, 2), col.darkened(0.35))
	draw_rect(Rect2(x + 2.5, top + 1.5, w - 5, h - 3), Color(cream, 0.4), false, 1.0)                  # the line round the face
	for sx in [x + 4.0, x + w - 6.0]: draw_rect(Rect2(sx, top + 5, 2, 2), INK); draw_rect(Rect2(sx, top + 5, 1, 1), brass)
	draw_string(f, Vector2(x + 9, top + 10), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Color(0.08, 0.06, 0.1, 0.55)); draw_string(f, Vector2(x + 9, top + 9), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, cream)
