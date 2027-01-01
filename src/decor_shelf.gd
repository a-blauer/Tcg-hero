class_name DecorShelf
extends ShopList
## 1.10.1: the Decor, Outside and Rooms pages of the build menu. 2.1.3: pieces are pictures in rows of four, one kind at a time; those you can place now come first, then those
## you need more materials for, and what opens later is out of the way at the foot. Colors and finishes say what they would change against what is there now.
## Walls, floors and paint work by trying them on: a click shows the shop in the new finish, and a bar asks you to confirm before anything is paid (DecorScreen.try_on).
func page() -> String: return "%s|%s|%s|%s|%s" % [DecorScreen.tab, DecorScreen.out_part if DecorScreen.tab == "outside" else "", DecorScreen.kind if DecorScreen.tab == "decor" else "", DecorScreen.theme_set, DecorScreen.room_id if DecorScreen.tab == "rooms" else ""]

func heads() -> void:
	match DecorScreen.tab:
		"decor":
			for q in DecorScreen.DECOR_KINDS:
				var k := String(q[0]); if k == "stored" and G.stored_total() <= 0 and DecorScreen.kind != "stored": continue
				pill(String(q[1]) if k != "stored" else "Stored (%d)" % G.stored_total(), DecorScreen.kind == k, func(): DecorScreen.kind = k; DecorScreen.theme_set = ""; screen.refresh_tray(), {"": "The pieces that would do the most for your shop now", "sets": "Different pieces of a set placed together earn a bonus", "stored": "Pieces you have put away. They are free to place again."}.get(k, ""))
		"outside":
			for p in [["street", "Sidewalk"], ["window", "Windows"], ["front", "Shop front"]]: pill(String(p[1]), DecorScreen.out_part == p[0], func(): DecorScreen.out_part = String(p[0]); screen.drop_try(); screen.refresh_tray())
		"rooms":
			for q in screen._rooms(): pill(String(Decor.ROOMS[q]), DecorScreen.room_id == q, func(): screen.drop_try(); DecorScreen.room_id = String(q); screen._look_room(); screen.refresh_tray(); screen.marks.queue_redraw())

func fill() -> void:
	match DecorScreen.tab:
		"rooms": _finishes("Walls", "wall", Decor.WALL_ORDER, Vector2(48, 41)); _finishes("Floor", "floor", Decor.FLOOR_ORDER, Vector2(48, 41))
		"outside" when DecorScreen.out_part == "front": _finishes("Paint", "paint", Decor.PAINT_ORDER, Vector2(38, 41)); _finishes("Window frames", "frame", Decor.FRAME_ORDER, Vector2(38, 41)); _finishes("Awning", "awning", Decor.AWNING_ORDER, Vector2(38, 41))
		"outside": _pieces(screen.decor_ids())
		_:
			if DecorScreen.theme_set != "": list.add_child(SetBar.new(DecorScreen.theme_set, int(info_d.sets.get(DecorScreen.theme_set, 0)))); _pieces(screen.decor_ids())
			elif DecorScreen.kind == "": _best()
			elif DecorScreen.kind == "sets": _sets()
			else: _pieces(screen.decor_ids())
func _best() -> void:
	## What would do the most for the shop now: single pieces, sets that are nearly there, and colors that are better than what you have.
	var best := best_now(self, 8, false)
	if not best.is_empty(): head("Adds the most appeal"); for id in best: tile(id)
	else: say("You need more materials for the pieces you don't have yet.")
	for th in near_sets(self).slice(0, 2):
		var n := int(info_d.sets.get(th, 0)); var nx: Array = Decor.next_tier(n, th); head(String(Decor.THEMES[th][0]), "%d more for +%d" % [int(nx[0]) - n, int(nx[1]) - int(Decor.set_bonus(n, th))])
		var miss: Array = Decor.CATALOG.keys().filter(func(id): return String(Decor.CATALOG[id].theme) == th and int(out_n.get(id, 0)) == 0 and G.build_lock(id) == "" and not best.has(id)); miss.sort_custom(func(a, b): return [0 if ready_(a) else 1, -adds(a)] < [0 if ready_(b) else 1, -adds(b)]); for id in miss.slice(0, 4): tile(id)
	var paint_ := best_colors(4)
	if not paint_.is_empty(): head("New colors"); for id in paint_: tile(id, Vector2(48, 41))
func _sets() -> void:
	head("Sets", "bonus at 3, 5 and 8")
	var o: Array = Decor.THEME_ORDER.duplicate(); o.sort_custom(func(a, b): return int(info_d.sets.get(a, 0)) > int(info_d.sets.get(b, 0))); for th in o: row("set:" + String(th))
func _pieces(ids: Array) -> void:
	## Those you have put away, those you can place, those you need more for, and at the foot those that are not open yet.
	var g := [[], [], [], []]
	for id in ids: g[0 if G.stored(id) > 0 else (3 if G.build_lock(id) != "" else (1 if ready_(id) else 2))].append(id)
	for k in 3:
		if (g[k] as Array).is_empty(): continue
		var part: Array = g[k].filter(func(id): return DecorScreen.kind == "wall" and String(Decor.CATALOG.get(id, {}).get("cat", "")) == "part"); head(["In storage, free to place", "You can place these", "You need more materials"][k]); for id in g[k]: if not part.has(id): tile(id)
		if not part.is_empty(): head("Walls and pillars that stand by themselves"); for id in part: tile(id)
	if g[0].is_empty() and g[1].is_empty() and g[2].is_empty() and g[3].is_empty(): say("You have put nothing away." if DecorScreen.kind == "stored" else "Nothing here yet.")
	later(g[3])
func _finishes(t: String, part: String, order: Array, sz: Vector2) -> void: head(t, "%s gold each" % Coin.s(int(price(part).gold))); for id in order: tile("%s:%s" % [part, String(id)], sz)

# ------------------------------------------------------------------ what is worth doing next
static func best_now(l: ShopList, n: int, colors := true) -> Array:
	## The pieces you could place now that would do the most, counting what each does for its set; with colors, a new coat of paint too, where that does more.
	var o := []
	for id in Decor.CATALOG:
		if ready_(id) and l.adds(id) > 0.0: o.append([l.with_set(id), id])
	if colors: for id in best_colors(2): o.append([gain(String(id).get_slice(":", 0), String(id).get_slice(":", 1)), id])
	o.sort_custom(func(a, b): return float(a[0]) > float(b[0]) if a[0] != b[0] else String(a[1]) < String(b[1])); return o.slice(0, n).map(func(q): return q[1])
static func best_colors(n: int) -> Array:
	## For each thing that can be painted, the best color, if it is better than what is there and you can pay for it.
	var o := []; var was := DecorScreen.room_id; DecorScreen.room_id = "front"
	for q in [["wall", Decor.WALL_ORDER], ["floor", Decor.FLOOR_ORDER], ["paint", Decor.PAINT_ORDER], ["frame", Decor.FRAME_ORDER], ["awning", Decor.AWNING_ORDER]]:
		var part := String(q[0]); if (part == "awning" and not G.front_has("awning")) or not G.can_pay(price(part)): continue
		var best := ""; for id in q[1]: if gain(part, String(id)) > (gain(part, best) if best != "" else 0.05): best = String(id)
		if best != "": o.append([gain(part, best), "%s:%s" % [part, best]])
	DecorScreen.room_id = was; o.sort_custom(func(a, b): return float(a[0]) > float(b[0])); return o.slice(0, n).map(func(q): return q[1])
static func near_sets(l: ShopList) -> Array:
	## The sets you have begun, the one that needs the fewest more pieces first.
	var o: Array = Decor.THEME_ORDER.filter(func(th): return int(l.info_d.sets.get(th, 0)) > 0 and not Decor.next_tier(int(l.info_d.sets[th]), th).is_empty())
	o.sort_custom(func(a, b): return int(Decor.next_tier(int(l.info_d.sets[a]), a)[0]) - int(l.info_d.sets[a]) < int(Decor.next_tier(int(l.info_d.sets[b]), b)[0]) - int(l.info_d.sets[b])); return o

# ------------------------------------------------------------------ colors and finishes
static func _table(part: String) -> Dictionary: return Decor.WALL_FINISHES if part == "wall" else (Decor.FLOOR_FINISHES if part == "floor" else Decor.front_table(part))
static func price(part: String) -> Dictionary: return Decor.FINISH_COST if part in ["wall", "floor"] else Decor.FRONT_COST
static func is_free(part: String, id: String) -> bool: return id == ((String(Decor.DEFAULT_WALL.get(DecorScreen.room_id, "")) if part == "wall" else "") if part in ["wall", "floor"] else String(Decor.FRONT_FIRST.get(part, "")))
static func points(part: String, id: String) -> float: var t: Array = _table(part)[id]; return 0.0 if part == "awning" and not G.front_has("awning") else float(t[1]) * (1.0 if DecorScreen.room_id == "front" else Decor.BACK_K) if part in ["wall", "floor"] else float(t[2])
static func gain(part: String, id: String) -> float: return points(part, id) - points(part, real(part))      # 2.1.3: against what is there now
static func signed(x: float) -> String: return "Same" if is_zero_approx(x) else ("+" if x > 0.0 else "-") + num(absf(x))
static func where_(part: String) -> String: return {"wall": "%s walls" % String(Decor.ROOMS[DecorScreen.room_id]), "floor": "%s floor" % String(Decor.ROOMS[DecorScreen.room_id]), "paint": "Panels and doors", "frame": "Window frames", "awning": "Awning over the door"}[part]
static func real(part: String) -> String:
	## What is really there, whatever is being tried on.
	var keep := Decor.trying; Decor.trying = {}; var v := ShopRoom.finish_of(DecorScreen.room_id, part) if part in ["wall", "floor"] else Decor.facade(part); Decor.trying = keep; return v
static func num(x: float) -> String: return str(int(roundf(x))) if absf(x - roundf(x)) < 0.05 else "%.1f" % x

class SetBar extends Control:
	## The set you are looking at: how much of it is out, and the bonus at each step.
	var th := ""; var n := 0
	func _init(t: String, c: int) -> void: th = t; n = c; custom_minimum_size = Vector2(192, 42); mouse_filter = Control.MOUSE_FILTER_IGNORE
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; var all := Decor.set_size(th); var col := UIKit.snap(Color(Decor.THEMES[th][1])); draw_rect(Rect2(0, 0, size.x, 42), Color(0, 0, 0, 0.28)); draw_rect(Rect2(0, 0, 3, 42), col)
		draw_string(f15, Vector2(8, 13), String(Decor.THEMES[th][0]), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UIKit.CREAM); draw_string(f, Vector2(size.x - 66, 13), "%d of %d out" % [n, all], HORIZONTAL_ALIGNMENT_RIGHT, 62, 12, UIKit.BRASS_HI)
		var bar := Rect2(8, 18, size.x - 16, 5); var top: int = int(Decor.SET_TIERS[-1][0]); draw_rect(bar.grow(1), UIKit.NIGHT); draw_rect(Rect2(bar.position, Vector2(roundf(bar.size.x * minf(1.0, float(n) / top)), 5)), col)
		for t in Decor.SET_TIERS:
			var x := bar.position.x + bar.size.x * float(t[0]) / top; var got: bool = n >= int(t[0]); draw_rect(Rect2(x - 2, 17, 2, 7), UIKit.BRASS_HI if got else UIKit.DIM)
			draw_string(f, Vector2(x - 58, 35), "%d: +%d" % [int(t[0]), int(t[1])], HORIZONTAL_ALIGNMENT_RIGHT, 58, 12, UIKit.BRASS_HI if got else UIKit.DIM)

class Swatch extends Control:
	## A finish or a color as it looks, in a small dark frame.
	var part := ""; var id := ""
	func _draw() -> void: paint(self, Rect2(Vector2.ZERO, size), part, id)
	static func paint(c: CanvasItem, view: Rect2, part_: String, id_: String) -> void:
		c.draw_rect(view, UIKit.NIGHT); var r := view.grow(-1)
		if part_ in ["wall", "floor"]:
			ShopRoom.load_pieces(); var at: Dictionary = ShopRoom.fin_at
			if part_ == "wall":
				var a: Array = at.walls[id_]; var top := maxf(0.0, ShopRoom.WALL_H - r.size.y)      # its lower part, where the pattern meets the panels
				for x in range(int(r.position.x), int(r.end.x), 16): var cw := minf(16.0, r.end.x - x); c.draw_texture_rect_region(ShopRoom.fin_tex, Rect2(x, r.position.y, cw, r.size.y), Rect2(float(a[0]), float(a[1]) + roundf(top * 0.5), cw, r.size.y))
			elif id_ == "":
				c.draw_rect(r, Color("875933"))
				for y in range(int(r.position.y) + 4, int(r.end.y), 6): c.draw_rect(Rect2(r.position.x, y, r.size.x, 1), Color("693e1f"))
			else:
				var a2: Array = at.floors[id_]
				for x in range(int(r.position.x), int(r.end.x), 32): for y in range(int(r.position.y), int(r.end.y), 32): var cs := Vector2(minf(32.0, r.end.x - x), minf(32.0, r.end.y - y)); c.draw_texture_rect_region(ShopRoom.fin_tex, Rect2(Vector2(x, y), cs), Rect2(Vector2(float(a2[0]), float(a2[1])), cs))
			return
		var t: Array = Decor.front_table(part_)[id_]; var col := Decor.awning_col(id_) if part_ == "awning" else Color(String(t[1]))
		if part_ == "awning":
			c.draw_rect(r, Color("efe9dd"))
			for i in range(0, int(r.size.x), 8): c.draw_rect(Rect2(r.position.x + i, r.position.y, minf(4.0, r.size.x - i), r.size.y - 5), col)
			for i in range(0, int(r.size.x) - 4, 6): c.draw_rect(Rect2(r.position.x + i + 1, r.end.y - 5, 4, 3), col.darkened(0.25))
			c.draw_rect(Rect2(r.position, Vector2(r.size.x, 2)), col.darkened(0.35))
		elif part_ == "paint": c.draw_rect(r, col); c.draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), col.lightened(0.25)); c.draw_rect(r.grow(-4), col.darkened(0.3), false, 1.0)
		else:
			c.draw_rect(r, Color("a6cde6")); c.draw_rect(Rect2(r.position, Vector2(r.size.x, r.size.y / 2.0)), Color("cfedfb"))
			for fr in [Rect2(r.position, Vector2(r.size.x, 3)), Rect2(r.position.x, r.end.y - 4, r.size.x, 4), Rect2(r.position, Vector2(3, r.size.y)), Rect2(r.end.x - 3, r.position.y, 3, r.size.y), Rect2(r.get_center().x - 1, r.position.y, 2, r.size.y)]: c.draw_rect(fr, col); c.draw_rect(Rect2(fr.position, Vector2(fr.size.x, 1)), col.lightened(0.2))
