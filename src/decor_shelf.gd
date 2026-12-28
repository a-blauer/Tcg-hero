class_name DecorShelf
extends Control
## 1.10.1: the list down the side of the Build screen for its Decor, Outside and Rooms pages, made like the Stations page beside it. Every piece has
## its picture, its name, what it would add to your appeal as things stand, and whether you can place it; a card beside the list explains the one
## under the pointer. Walls, floors and paint work by trying them on: a click shows the shop in the new finish, and a bar asks you to confirm
## before anything is paid (DecorScreen.try_on).

const W := StationShelf.W
const CARD_W := 200.0
static var can_only := false
static var scroll_at := {}               # where each page's list was scrolled to

var screen
var shown := ""
var list: VBoxContainer
var sc: ScrollContainer
var card: PanelContainer
var body: VBoxContainer
var rows := []
var info_d := {}                         # the appeal of the shop as it stands, worked out once for the whole list
var out_n := {}                          # type -> how many of it are out

func _init(s) -> void:
	screen = s; mouse_filter = Control.MOUSE_FILTER_IGNORE; position = Vector2(0, DecorScreen.TOP_H); size = Vector2(640, 360.0 - DecorScreen.TOP_H)
func _ready() -> void:
	var side := PanelContainer.new(); side.theme_type_variation = "HeroSlim"; side.mouse_filter = Control.MOUSE_FILTER_STOP; side.mouse_force_pass_scroll_events = false; side.size = Vector2(W, size.y); side.custom_minimum_size = side.size; add_child(side)      # 1.25.1: the wheel is the list's own while the pointer is on it: at its end it went on to the shop behind, and zoomed that
	var v := UIKit.vbox(4); side.add_child(v); _heads(v)
	list = UIKit.vbox(2); list.size_flags_horizontal = Control.SIZE_EXPAND_FILL; var fl := UIKit.fill(list); v.add_child(fl)
	sc = fl if fl is ScrollContainer else null
	card = PanelContainer.new(); card.theme_type_variation = "Card"; card.position = Vector2(W + 5, 5); card.custom_minimum_size = Vector2(CARD_W, 0); card.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(card)
	body = UIKit.vbox(3); card.add_child(body); fill()
	if sc != null: var key := _page(); sc.set_deferred("scroll_vertical", int(scroll_at.get(key, 0))); sc.get_v_scroll_bar().value_changed.connect(func(x): scroll_at[key] = int(x))
func _page() -> String: return "%s|%s|%s|%s|%s" % [DecorScreen.tab, DecorScreen.out_part if DecorScreen.tab == "outside" else "", DecorScreen.kind, DecorScreen.theme_set, DecorScreen.room_id if DecorScreen.tab == "rooms" else ""]

# ------------------------------------------------------------------ what stands over the list
func _heads(v: VBoxContainer) -> void:
	match DecorScreen.tab:
		"decor":
			var r1 := UIKit.hbox(3); v.add_child(r1); var k := _menu(r1, DecorScreen.DECOR_KINDS.map(func(q): return "All kinds" if q[0] == "" else String(q[1])), DecorScreen.DECOR_KINDS.map(func(q): return q[0]).find(DecorScreen.kind), "Show one kind of piece.")
			k.item_selected.connect(func(i): DecorScreen.kind = String(DecorScreen.DECOR_KINDS[i][0]); Sfx.play("ui_click", 0.5); screen.refresh_tray()); k.size_flags_stretch_ratio = 0.72
			var s := _menu(r1, ["All sets"] + Decor.THEME_ORDER.map(func(th): return String(Decor.THEMES[th][0])), Decor.THEME_ORDER.find(DecorScreen.theme_set) + 1, "Show one set. Different pieces of a set placed together earn a bonus.")
			s.item_selected.connect(func(i): DecorScreen.theme_set = "" if i == 0 else String(Decor.THEME_ORDER[i - 1]); Sfx.play("ui_click", 0.5); screen.refresh_tray()); _two(v)
		"outside":
			var r := UIKit.hbox(3); v.add_child(r)
			for p in [["street", "Sidewalk"], ["window", "Windows"], ["front", "Shop front"]]: r.add_child(screen._pill(String(p[1]), DecorScreen.out_part == p[0], func(): DecorScreen.out_part = String(p[0]); Sfx.play("ui_click", 0.5); screen.drop_try(); screen.refresh_tray()))
			if DecorScreen.out_part != "front": _two(v)
		"rooms":
			var rr := UIKit.hbox(3); v.add_child(rr)
			for q in screen._rooms(): rr.add_child(screen._pill(String(Decor.ROOMS[q]), DecorScreen.room_id == q, func(): screen.drop_try(); DecorScreen.room_id = String(q); screen._look_room(); Sfx.play("ui_click", 0.5); screen.refresh_tray(); screen.marks.queue_redraw()))
func _menu(to: Control, names: Array, at: int, tip: String) -> OptionButton:
	var ob := OptionButton.new(); ob.focus_mode = Control.FOCUS_NONE; ob.add_theme_font_size_override("font_size", 12); ob.custom_minimum_size.x = 86; ob.clip_text = true; ob.size_flags_horizontal = Control.SIZE_EXPAND_FILL; ob.tooltip_text = tip
	for n in names: ob.add_item(String(n))
	ob.select(maxi(0, at)); to.add_child(ob); return ob
func _two(v: VBoxContainer) -> void:
	var r := UIKit.hbox(3); v.add_child(r); r.add_child(screen._pill("All", not can_only and not DecorScreen.stored_only, func(): can_only = false; DecorScreen.stored_only = false; Sfx.play("ui_click", 0.5); screen.refresh_tray()))
	r.add_child(screen._pill("Can place now", can_only, func(): can_only = not can_only; DecorScreen.stored_only = false; Sfx.play("ui_click", 0.5); screen.refresh_tray(), "Only what you have the materials for, or have in storage"))
	var n := G.stored_total(); r.add_child(screen._pill("Stored (%d)" % n, DecorScreen.stored_only, func(): DecorScreen.stored_only = not DecorScreen.stored_only; can_only = false; Sfx.play("ui_click", 0.5); screen.refresh_tray(), "Pieces you have put away. They are free to place again."))

# ------------------------------------------------------------------ the list
func fill() -> void:
	UIKit.clear(list); rows = []; info_d = G.appeal_info(); out_n = {}
	for b in G.state.buildings: out_n[String(b.type)] = int(out_n.get(String(b.type), 0)) + 1
	match DecorScreen.tab:
		"rooms": _finishes("Walls", "wall", Decor.WALL_ORDER); _finishes("Floor", "floor", Decor.FLOOR_ORDER)
		"outside" when DecorScreen.out_part == "front": _finishes("Paint", "paint", Decor.PAINT_ORDER); _finishes("Window frames", "frame", Decor.FRAME_ORDER); _finishes("Awning", "awning", Decor.AWNING_ORDER)
		_: _pieces()
	if rows.is_empty(): list.add_child(UIKit.note("Nothing here is in storage." if DecorScreen.stored_only else "You cannot place anything here yet. Gather more materials.", "Dim"))
	if shown == "" or not rows.any(func(r): return r.key() == shown): shown = rows[0].key() if not rows.is_empty() else ""
	explain(shown)
func _pieces() -> void:
	var ids: Array = screen.decor_ids()
	if can_only: ids = ids.filter(func(id): return ready_(id))
	var th := DecorScreen.theme_set if DecorScreen.tab == "decor" else ""
	if th != "": list.add_child(SetBar.new(th, int(info_d.sets.get(th, 0))))
	elif DecorScreen.tab == "decor" and DecorScreen.kind == "" and not DecorScreen.stored_only and not can_only:
		var best := best_next(ids)
		if not best.is_empty(): list.add_child(_head("Recommended")); for id in best: _row(id)
	var groups := {}; var order := []
	for id in ids:
		var g := "In storage" if G.stored(id) > 0 and not DecorScreen.stored_only else _group_of(id)
		if not groups.has(g): groups[g] = []; order.append(g)
		groups[g].append(id)
	var want := ["In storage"] + DecorScreen.DECOR_KINDS.map(func(q): return String(q[1])) + ["Flooring", "Sidewalk", "Windows"]; order.sort_custom(func(a, b): return want.find(a) < want.find(b))
	for g in order:
		list.add_child(_head(String(g))); for id in groups[g]: _row(id)
func _group_of(id: String) -> String:
	if not Decor.CATALOG.has(id): return "Flooring"
	var c := String(Decor.CATALOG[id].cat)
	for q in DecorScreen.DECOR_KINDS: if q[0] == c: return String(q[1])
	return "Windows" if c == "window" else "Sidewalk"
func best_next(ids: Array) -> Array:
	## Three pieces you could place now that would do the most for your appeal, counting what each does for its set.
	var o := ids.filter(func(id): return ready_(id) and Decor.CATALOG.has(id) and adds(id) > 0.0); var worth := {}
	for id in o:
		var th := String(Decor.CATALOG[id].theme); var n := int(info_d.sets.get(th, 0)); worth[id] = adds(id) + (Decor.set_bonus(n + 1, th) - Decor.set_bonus(n, th) if th != "" and int(out_n.get(id, 0)) == 0 else 0.0)
	o.sort_custom(func(a, b): return worth[a] > worth[b]); return o.slice(0, 3)
func _finishes(head: String, part: String, order: Array) -> void:
	list.add_child(_head(head))
	for id in order: var r := FinishRow.new(); r.setup(self, part, String(id)); r.pressed.connect(func(): explain(r.key()); screen.try_on(part, String(id))); list.add_child(r); rows.append(r)
func _head(t: String) -> Control:
	var l := UIKit.label(t, "LightStrong"); l.add_theme_font_size_override("font_size", 13); l.add_theme_color_override("font_color", UIKit.BRASS_HI)
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_top", 3); m.add_theme_constant_override("margin_left", 2); m.add_child(l); return m
func _row(id: String) -> void:
	var r := Row.new(); r.setup(self, id); r.pressed.connect(func(): explain(id); screen.pick(id)); list.add_child(r); rows.append(r)

static func ready_(id: String) -> bool: return G.build_lock(id) == "" and (G.stored(id) > 0 or G.can_pay(DB.BUILDINGS[id].cost))
func adds(id: String) -> float: return float(DB.BUILDINGS[id].get("appeal", 0)) * Decor.copy_k(int(out_n.get(id, 0)))      # what one more of it would add, out front

# ------------------------------------------------------------------ the card
func explain(key: String) -> void:
	shown = key; UIKit.clear(body)
	if key == "": card.visible = false; return
	if key.contains(":"): _explain_finish(key.get_slice(":", 0), key.get_slice(":", 1)); return
	var d: Dictionary = DB.BUILDINGS[key]; var deco := Decor.is_decor(key); var n := int(out_n.get(key, 0)); var st := G.stored(key)
	var top := UIKit.hbox(6); body.add_child(top); top.add_child(UIKit.well(DB.fixture_tex(key, 0, 1), Vector2(64, 62)))
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv)
	_say(tv, String(d.name), "Strong", 16, CARD_W - 90); _say(tv, screen._where(key), "Caption", 11, CARD_W - 90)
	if n > 0 or st > 0: _say(tv, ", ".join((["%d out" % n] if n > 0 else []) + (["%d in storage" % st] if st > 0 else [])), "Green", 11, CARD_W - 90)
	if deco and int(d.get("appeal", 0)) > 0:
		var pts := adds(key); var ar := UIKit.hbox(4); body.add_child(ar); ar.add_child(UIKit.chip("+%s appeal" % num(pts), "Good" if pts > 0.0 else ""))
		var says: String = "" if n == 0 else ("A second one counts for half." if n == 1 else "Only the first two of a piece count.")
		if says != "": _say(ar, says, "Caption" if n == 1 else "Red", 11, CARD_W - 84)
	var th := String(d.get("theme", ""))
	if deco and th != "":
		var have := int(info_d.sets.get(th, 0)); var nx: Array = Decor.next_tier(have, th); var line := "%s: %d of %d pieces out." % [String(Decor.THEMES[th][0]), have, Decor.set_size(th)]
		if not nx.is_empty(): line += " %d more for +%d appeal." % [int(nx[0]) - have, int(nx[1]) - int(Decor.set_bonus(have, th))]
		_say(body, line, "Caption", 11, CARD_W - 14)
	if G.build_lock(key) != "":
		var lr := UIKit.hbox(3); body.add_child(lr); lr.add_child(UIKit.icon_rect("lock")); _say(lr, G.build_lock_long(key), "Red", 12, CARD_W - 34); _settle(); return
	body.add_child(_rule())
	if st > 0: _say(body, "You have one in storage. Click it to place it for free.", "Green", 12, CARD_W - 14); _settle(); return
	if (d.cost as Dictionary).is_empty(): _say(body, "Free. Click it to place it.", "Green", 12, CARD_W - 14); _settle(); return
	var cg := GridContainer.new(); cg.columns = 2; cg.add_theme_constant_override("h_separation", 6); cg.add_theme_constant_override("v_separation", 0); body.add_child(cg); var short := []
	for k in d.cost:
		var own: int = G.funds() if k == "gold" else G.count(k); var need := Coin.q(int(d.cost[k])) if k == "gold" else int(d.cost[k]); var low := own < need
		if low: short.append(StationGuide.item_name(k).to_lower())
		var il := UIKit.icon_label(k, ("%s gold" % Coin.s(int(d.cost[k]))) if k == "gold" else "%d of %d" % [mini(own, need), need], "Red" if low else "Green"); il.custom_minimum_size.x = (CARD_W - 20) / 2; il.tooltip_text = StationGuide.item_name(k); il.mouse_filter = Control.MOUSE_FILTER_STOP; cg.add_child(il)
	_say(body, "Click it, then click where it goes." if short.is_empty() else "You still need %s." % " and ".join([", ".join(short.slice(0, -1)), short[-1]] if short.size() > 1 else short), "Caption" if short.is_empty() else "Red", 11, CARD_W - 14); _settle()
func _explain_finish(part: String, id: String) -> void:
	var t: Array = _table(part)[id]; var room: String = String(Decor.ROOMS[DecorScreen.room_id])
	var top := UIKit.hbox(6); body.add_child(top); var sw := Swatch.new(); sw.part = part; sw.id = id; sw.custom_minimum_size = Vector2(64, 48); top.add_child(sw)
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv); _say(tv, String(t[0]), "Strong", 15, CARD_W - 90)
	_say(tv, {"wall": "%s walls" % room, "floor": "%s floor" % room, "paint": "Panels and doors", "frame": "Window frames", "awning": "Awning over the door"}[part], "Caption", 11, CARD_W - 90)
	var pts := points(part, id)
	if pts > 0.0: var ar := UIKit.hbox(4); body.add_child(ar); ar.add_child(UIKit.chip("+%s appeal" % num(pts), "Good"))
	if part == "awning" and not G.front_has("awning"): _say(body, "Your awning goes up with your second sign.", "Red", 11, CARD_W - 14)
	body.add_child(_rule())
	if real(part) == id: _say(body, "This is what you have now.", "Green", 12, CARD_W - 14)
	else: _say(body, "%s. Click it to see how it looks. You only pay when you confirm." % ("Free" if is_free(part, id) else "Costs %s gold" % Coin.s(int(price(part).gold))), "Caption", 11, CARD_W - 14)
	_settle()
static func _table(part: String) -> Dictionary: return Decor.WALL_FINISHES if part == "wall" else (Decor.FLOOR_FINISHES if part == "floor" else Decor.front_table(part))
static func price(part: String) -> Dictionary: return Decor.FINISH_COST if part in ["wall", "floor"] else Decor.FRONT_COST
static func is_free(part: String, id: String) -> bool: return id == ((String(Decor.DEFAULT_WALL.get(DecorScreen.room_id, "")) if part == "wall" else "") if part in ["wall", "floor"] else String(Decor.FRONT_FIRST.get(part, "")))
static func points(part: String, id: String) -> float: var t: Array = _table(part)[id]; return float(t[1]) * (1.0 if DecorScreen.room_id == "front" else Decor.BACK_K) if part in ["wall", "floor"] else float(t[2])
static func real(part: String) -> String:
	## What is really there, whatever is being tried on.
	var keep := Decor.trying; Decor.trying = {}; var v := ShopRoom.finish_of(DecorScreen.room_id, part) if part in ["wall", "floor"] else Decor.facade(part); Decor.trying = keep; return v
static func num(x: float) -> String: return str(int(x)) if absf(x - roundf(x)) < 0.05 else "%.1f" % x
func _settle() -> void: StationShelf.hush(card); card.reset_size(); card.set_deferred("size", Vector2(CARD_W, 0))
func _say(to: Control, text: String, v: String, px: int, w: float) -> void:
	var l := UIKit.label(text, v, true); l.add_theme_font_size_override("font_size", px); l.custom_minimum_size.x = w; to.add_child(l)
func _rule() -> Control: var c := ColorRect.new(); c.color = UIKit.LINE; c.custom_minimum_size = Vector2(0, 1); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
func _process(dt: float) -> void: StationShelf.show_card(self, card, shown != "" and screen.town.placing == "" and screen.sel.is_empty() and Decor.trying.is_empty(), dt)      # out of the way while you place or try something, and while you point at the shop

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

class Row extends Button:
	## One piece in the list.
	var shelf; var id := ""
	func key() -> String: return id
	func setup(s, i: String) -> void:
		shelf = s; id = i; flat = true; focus_mode = Control.FOCUS_NONE; custom_minimum_size = Vector2(192, 36); size_flags_horizontal = Control.SIZE_EXPAND_FILL; name = "Piece_" + i
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): shelf.explain(id); _all()); mouse_exited.connect(queue_redraw)
	func _all() -> void: for r in shelf.rows: r.queue_redraw()
	func _draw() -> void:
		var on: bool = shelf.screen.picked == id and shelf.screen.town.placing == id; var lit: bool = shelf.shown == id; var lock := G.build_lock(id); var st := G.stored(id); var can := DecorShelf.ready_(id); var d: Dictionary = DB.BUILDINGS[id]
		draw_style_box(UIKit.paper_box(Color("fee0b8") if on else UIKit.PAPER_HI if lit else UIKit.PAPER, UIKit.BRASS if on or lit else UIKit.LINE), Rect2(0, 0, size.x, size.y))
		var view := Rect2(3, 3, 38, 30); draw_rect(view, Color("ecdcc0")); var tex: Texture2D = DB.fixture_tex(id, 0, 1); var sz := tex.get_size(); var k := 1.0
		if sz.x > view.size.x or sz.y > view.size.y + 6.0: k = maxf(0.4, minf(view.size.x / sz.x, (view.size.y + 2.0) / sz.y))
		var dst := Rect2(roundf(view.get_center().x - sz.x * k / 2.0), roundf(view.end.y - 1.0 - sz.y * k), sz.x * k, sz.y * k); if dst.size.y < view.size.y - 4.0: dst.position.y = roundf(view.get_center().y - dst.size.y / 2.0)
		var vis := dst.intersection(view); draw_texture_rect_region(tex, vis, Rect2((vis.position - dst.position) / k, vis.size / k), Color.WHITE if lock == "" else Color(0.6, 0.56, 0.54, 0.9))
		var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; draw_string(f15, Vector2(46, 15), String(d.name), HORIZONTAL_ALIGNMENT_LEFT, size.x - 48, 14, UIKit.INK if lock == "" else UIKit.INK_SOFT)
		var x := 46.0; var n := int(shelf.out_n.get(id, 0))
		if Decor.is_decor(id) and int(d.get("appeal", 0)) > 0:
			var pts: float = shelf.adds(id); var t := "+%s appeal" % DecorShelf.num(pts); draw_string(f, Vector2(x, 28), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.GREEN if pts > 0.0 else UIKit.INK_SOFT); x += f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 5.0
		if n > 0: draw_string(f, Vector2(x, 28), "%d out" % n, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.INK_SOFT)
		var tail := lock if lock != "" else ("%d stored" % st if st > 0 else ("" if can else "Need materials")); var col := Color("825106") if lock != "" else (UIKit.GREEN if st > 0 else UIKit.RED); var tw := f.get_string_size(tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		draw_string(f, Vector2(size.x - tw - 6, 28), tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, col)
		var th := String(d.get("theme", "")); if Decor.is_decor(id) and th != "": draw_rect(Rect2(size.x - 3, 3, 2, size.y - 6), UIKit.snap(Color(Decor.THEMES[th][1])))

class FinishRow extends Button:
	## One finish for the walls or the floor, or one color for the front.
	var shelf; var part := ""; var id := ""
	func key() -> String: return "%s:%s" % [part, id]
	func setup(s, p: String, i: String) -> void:
		shelf = s; part = p; id = i; flat = true; focus_mode = Control.FOCUS_NONE; custom_minimum_size = Vector2(192, 34); size_flags_horizontal = Control.SIZE_EXPAND_FILL; name = "Finish_%s_%s" % [p, i]
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): shelf.explain(key()); for r in shelf.rows: r.queue_redraw()); mouse_exited.connect(queue_redraw)
	func _draw() -> void:
		var try_: bool = not Decor.trying.is_empty() and String(Decor.trying.part) == part and String(Decor.trying.id) == id; var now := DecorShelf.real(part) == id; var lit: bool = shelf.shown == key(); var pts := DecorShelf.points(part, id)
		draw_style_box(UIKit.paper_box(Color("fee0b8") if try_ else UIKit.PAPER_HI if lit else UIKit.PAPER, UIKit.BRASS if try_ or lit else UIKit.LINE), Rect2(0, 0, size.x, size.y)); Swatch.paint(self, Rect2(3, 3, 44, 28), part, id)
		var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; draw_string(f15, Vector2(52, 14), String(DecorShelf._table(part)[id][0]), HORIZONTAL_ALIGNMENT_LEFT, size.x - 54, 14, UIKit.INK)
		if pts > 0.0: draw_string(f, Vector2(52, 26), "+%s appeal" % DecorShelf.num(pts), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.GREEN)
		var tail := "You have this" if now else ("Previewing" if try_ else ("Free" if DecorShelf.is_free(part, id) else "%s gold" % Coin.s(int(DecorShelf.price(part).gold)))); var tw := f.get_string_size(tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		draw_string(f, Vector2(size.x - tw - 5, 26), tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.GREEN if now else (Color("825106") if try_ else UIKit.INK_SOFT))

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
