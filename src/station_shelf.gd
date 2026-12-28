class_name StationShelf
extends Control
## 1.7.0: the Stations page of the Decorate screen. Down the left side, every station by the job it does, each with its picture, its name and
## what it does, and how it stands with you: how many you have, that you can build it, what you are short of, or what opens it. The best next
## steps come first. While you point at the list, a card beside it explains the one under the pointer: what goes in, what comes out, where
## that goes, and what it costs. (1.21.0: it is gone as soon as the pointer is over the shop, and never in the way of a click. It used to stay,
## with the far left of the shop under it.) Clicking a row takes the station up to place.

const W := 218.0
const CARD_W := 200.0
static var only := "all"                 # "all", "can" (you can build it now) or "new" (not in the shop yet)

var screen
var shown := ""                          # the station the card is about
var list: VBoxContainer
var card: PanelContainer
var body: VBoxContainer
var rows := []

func _init(s) -> void:
	screen = s; mouse_filter = Control.MOUSE_FILTER_IGNORE; position = Vector2(0, DecorScreen.TOP_H); size = Vector2(640, 360.0 - DecorScreen.TOP_H)

func _ready() -> void:
	var side := PanelContainer.new(); side.theme_type_variation = "HeroSlim"; side.mouse_filter = Control.MOUSE_FILTER_STOP; side.mouse_force_pass_scroll_events = false; side.size = Vector2(W, size.y); side.custom_minimum_size = side.size; add_child(side)      # 1.25.1: the wheel is the list's own while the pointer is on it: at its end it went on to the shop behind, and zoomed that
	var v := UIKit.vbox(4); side.add_child(v); var pills := UIKit.hbox(3); v.add_child(pills)
	for p in [["all", "All"], ["can", "Can build now"], ["new", "Not built yet"]]:
		pills.add_child(screen._pill(String(p[1]), only == p[0], func(): only = String(p[0]); Sfx.play("ui_click", 0.5); screen.refresh_tray()))
	list = UIKit.vbox(2); list.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.add_child(UIKit.fill(list))
	card = PanelContainer.new(); card.theme_type_variation = "Card"; card.position = Vector2(W + 5, 5); card.custom_minimum_size = Vector2(CARD_W, 0); card.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(card)
	body = UIKit.vbox(3); card.add_child(body)
	fill()

func fill() -> void:
	UIKit.clear(list); rows = []
	var nx := StationGuide.good_next(); var ups := Plans.upgrades() if only != "new" else []
	if only == "can": ups = ups.filter(func(u): return int(Plans.kits().get(Plans.kit_key(u[0], u[1]), 0)) > 0 or Plans.why(u[0], u[1]) == "")
	if not ups.is_empty():
		list.add_child(_head("Better machines"))
		for u in ups: var ur := UpRow.new(); ur.setup(self, String(u[0]), int(u[1])); ur.pressed.connect(func(): screen.pick_up(String(u[0]), int(u[1]))); list.add_child(ur); rows.append(ur)
	if only != "can" and not nx.is_empty():
		list.add_child(_head("Recommended")); for id in nx: _row(id, true)
	for g in StationGuide.GROUPS:
		var ids: Array = (g[1] as Array).filter(func(id): return _shows(id))
		if ids.is_empty(): continue
		list.add_child(_head(String(g[0]))); for id in ids: _row(id, false)
	if rows.is_empty(): list.add_child(UIKit.note("You can't build anything right now. Gather materials or raise your shop's level.", "Dim"))
	if shown.begins_with("up:"):
		var sp := shown.split(":")
		if ups.any(func(u): return String(u[0]) == sp[1] and int(u[1]) == int(sp[2])): explain_up(sp[1], int(sp[2])); return
		shown = ""
	if shown == "" or not DB.BUILDINGS.has(shown): shown = String(nx[0]) if not nx.is_empty() else "market_stall"
	explain(shown)

func _shows(id: String) -> bool:
	match only:
		"can": return G.build_lock(id) == "" and G.can_pay(DB.BUILDINGS[id].cost)
		"new": return StationGuide.built(id) == 0
	return true
func _head(t: String) -> Control:
	var l := UIKit.label(t, "LightStrong"); l.add_theme_font_size_override("font_size", 13); l.add_theme_color_override("font_color", UIKit.BRASS_HI)
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_top", 3); m.add_theme_constant_override("margin_left", 2); m.add_child(l); return m
func _row(id: String, next: bool) -> void:
	var r := Row.new(); r.setup(self, id, next); r.pressed.connect(func(): explain(id); screen.pick(id)); list.add_child(r); rows.append(r)

func explain(id: String) -> void:
	## The card about one station.
	shown = id; UIKit.clear(body); var d: Dictionary = DB.BUILDINGS[id]; var i: Dictionary = StationGuide.INFO.get(id, {})
	var top := UIKit.hbox(6); body.add_child(top); top.add_child(UIKit.well(DB.fixture_tex(id, 0, 1), Vector2(58, 50)))
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv)
	_say(tv, String(d.name), "Strong", 16, CARD_W - 84); _say(tv, screen._where(id), "Caption", 11, CARD_W - 84)
	var n := StationGuide.built(id); _say(tv, "You have %d" % n if n > 0 else "Not in your shop yet", "Green" if n > 0 else "Caption", 11, CARD_W - 84)
	_say(body, String(i.get("says", d.desc)), "", 13, CARD_W - 14)
	if not (i.get("in", []) as Array).is_empty(): _goods("Uses", i["in"])
	if not (i.get("out", []) as Array).is_empty(): _goods("Makes" if not (i.get("in", []) as Array).is_empty() else "Gives you", i["out"])
	if String(i.get("next", "")) != "": _say(body, String(i.next), "Caption", 11, CARD_W - 14)
	if G.build_lock(id) != "":
		var lr := UIKit.hbox(3); body.add_child(lr); lr.add_child(UIKit.icon_rect("lock")); _say(lr, G.build_lock_long(id), "Red", 12, CARD_W - 34); _settle(); return
	body.add_child(_rule())
	if (d.cost as Dictionary).is_empty(): _say(body, "Free", "Green", 12, CARD_W - 14); _settle(); return
	var cg := GridContainer.new(); cg.columns = 2; cg.add_theme_constant_override("h_separation", 6); cg.add_theme_constant_override("v_separation", 0); body.add_child(cg)
	for k in d.cost:
		var have: int = G.funds() if k == "gold" else G.count(k); var need := int(d.cost[k]); var low := have < need
		var il := UIKit.icon_label(k, ("%s gold" % Coin.s(need)) if k == "gold" else "%d of %d" % [mini(have, need), need], "Red" if low else "Green")
		il.custom_minimum_size.x = (CARD_W - 20) / 2.0; cg.add_child(il)
	var short := StationGuide.short_of(id)
	if short.is_empty(): _say(body, "You have everything. Click it to place it.", "Caption", 11, CARD_W - 14)
	else: _say(body, "You still need: " + ", ".join(short.map(func(q): return "%s %s" % [Coin.s(int(q[1])) if q[0] == "gold" else str(int(q[1])), StationGuide.item_name(String(q[0])).to_lower()])) + ".", "Red", 11, CARD_W - 14)
	_settle()

func explain_up(type: String, n: int) -> void:
	## The card about a better machine: what it replaces, what it does better, what it takes.
	shown = "up:%s:%d" % [type, n]; UIKit.clear(body); var have := int(Plans.kits().get(Plans.kit_key(type, n), 0)); var old := Plans.places(type, n)
	var top := UIKit.hbox(6); body.add_child(top); top.add_child(UIKit.well(DB.fixture_tex(type, 0, n), Vector2(58, 50)))
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv)
	_say(tv, Plans.title(type, n), "Strong", 16, CARD_W - 84); _say(tv, "A better %s" % String(DB.BUILDINGS[type].name), "Caption", 11, CARD_W - 84)
	if have > 0: _say(tv, "Built and ready", "Green", 11, CARD_W - 84)
	_say(body, Plans.gain(type, n), "", 12, CARD_W - 14)
	if not old.is_empty(): _say(body, "It replaces your %s. Everything inside stays, and so does whoever works there." % G.model_name(old[0]), "Caption", 11, CARD_W - 14)
	body.add_child(_rule())
	if have > 0: _say(body, "Click it, then click the station it replaces.", "Green", 12, CARD_W - 14); _settle(); return
	var c := Plans.cost(type, n); var cg := GridContainer.new(); cg.columns = 2; cg.add_theme_constant_override("h_separation", 6); cg.add_theme_constant_override("v_separation", 0); body.add_child(cg)
	for k in c:
		var own: int = G.funds() if k == "gold" else G.count(k); var need := Coin.q(int(c[k])) if k == "gold" else int(c[k]); var low := own < need
		var il := UIKit.icon_label(k, ("%s gold" % Coin.s(int(c[k]))) if k == "gold" else "%d of %d" % [mini(own, need), need], "Red" if low else "Green"); il.custom_minimum_size.x = (CARD_W - 20) / 2; cg.add_child(il)
	var y := Plans.why(type, n); _say(body, y if y != "" else "You have everything. Click it to build it.", "Red" if y != "" else "Caption", 11, CARD_W - 14); _settle()

func _settle() -> void: hush(card); card.reset_size(); card.set_deferred("size", Vector2(CARD_W, 0))
static func hush(n: Control) -> void:
	## The card and all that is on it let every click through to what lies under it.
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in n.get_children(): if c is Control: hush(c)
func _say(to: Control, text: String, v: String, px: int, w: float) -> void:
	var l := UIKit.label(text, v, true); l.add_theme_font_size_override("font_size", px); l.custom_minimum_size.x = w; to.add_child(l)
func _rule() -> Control: var c := ColorRect.new(); c.color = UIKit.LINE; c.custom_minimum_size = Vector2(0, 1); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
func _goods(what: String, ids: Array) -> void:
	## One line of the card: what goes in or comes out, each with its picture and its name.
	var row := UIKit.hbox(4); body.add_child(row); var l := UIKit.label(what, "Caption"); l.add_theme_font_size_override("font_size", 11); l.custom_minimum_size.x = 50; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; row.add_child(l)
	var flow := HFlowContainer.new(); flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL; flow.add_theme_constant_override("h_separation", 5); flow.add_theme_constant_override("v_separation", 0); row.add_child(flow)
	for k in ids:
		if not (DB.ITEMS.has(k) or StationGuide.NAMES.has(k)): var wl := UIKit.label(String(k), "Strong"); wl.add_theme_font_size_override("font_size", 12); flow.add_child(wl); continue
		var il := UIKit.icon_label(k, StationGuide.item_name(k), ""); il.mouse_filter = Control.MOUSE_FILTER_IGNORE; flow.add_child(il)
		if ids.size() > 2: for ch in il.get_children(): if ch is Label: ch.add_theme_font_size_override("font_size", 12)

func _process(dt: float) -> void: show_card(self, card, screen.town.placing == "" and screen.sel.is_empty() and screen.fitting.is_empty(), dt)      # out of the way while you place something
static func show_card(shelf_: Control, card_: Control, may: bool, dt: float) -> void:
	## The card is there while the pointer is on the list, and fades the moment it leaves.
	var m := shelf_.get_local_mouse_position(); var on: bool = may and (held or (m.x >= 0.0 and m.x < W and m.y >= 0.0 and m.y < shelf_.size.y))
	card_.modulate.a = move_toward(card_.modulate.a, 1.0 if on else 0.0, dt * (12.0 if on else 9.0)); card_.visible = card_.modulate.a > 0.02
static var held := false                 # for pictures and checks: as if the pointer were on the list

class UpRow extends Button:
	## One better machine in the list.
	var shelf; var type := ""; var n := 2
	func setup(s, t: String, m: int) -> void:
		shelf = s; type = t; n = m; flat = true; focus_mode = Control.FOCUS_NONE; custom_minimum_size = Vector2(192, 34); size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): shelf.explain_up(type, n); for r in shelf.rows: r.queue_redraw()); mouse_exited.connect(queue_redraw)
	func _draw() -> void:
		var on: bool = shelf.screen.fitting == [type, n]; var lit: bool = shelf.shown == "up:%s:%d" % [type, n]; var have := int(Plans.kits().get(Plans.kit_key(type, n), 0)); var y := Plans.why(type, n) if have <= 0 else ""
		draw_style_box(UIKit.paper_box(Color("fee0b8") if on else UIKit.PAPER_HI if lit else UIKit.PAPER, UIKit.BRASS if on or lit else UIKit.LINE), Rect2(0, 0, size.x, size.y))
		var view := Rect2(3, 3, 32, 28); draw_rect(view, Color("d4e4f0")); var tex: Texture2D = DB.fixture_tex(type, 0, n); var sz := tex.get_size(); var k := 1.0
		while sz.x * k > view.size.x + 4.0 or sz.y * k > view.size.y + 6.0: k *= 0.5
		var dst := Rect2(floorf(view.get_center().x - sz.x * k / 2.0), floorf(view.end.y - 1.0 - sz.y * k), sz.x * k, sz.y * k); var vis := dst.intersection(view); draw_texture_rect_region(tex, vis, Rect2((vis.position - dst.position) / k, vis.size / k))
		var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; draw_string(f15, Vector2(40, 14), Plans.title(type, n), HORIZONTAL_ALIGNMENT_LEFT, size.x - 42, 14, UIKit.INK)
		var tail := "Place it" if have > 0 else ("Can build" if y == "" else "Need materials"); var tw := f.get_string_size(tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
		draw_string(f, Vector2(size.x - tw - 4, 26), tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, UIKit.GREEN if y == "" else UIKit.RED); draw_string(f, Vector2(40, 26), "Better " + String(DB.BUILDINGS[type].name), HORIZONTAL_ALIGNMENT_LEFT, size.x - tw - 48, 11, UIKit.INK_SOFT)

class Row extends Button:
	## One station in the list.
	var shelf; var id := ""; var next := false
	func setup(s, i: String, n: bool) -> void:
		shelf = s; id = i; next = n; flat = true; focus_mode = Control.FOCUS_NONE; custom_minimum_size = Vector2(192, 34); size_flags_horizontal = Control.SIZE_EXPAND_FILL
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): shelf.explain(id); _all()); mouse_exited.connect(queue_redraw)
	func _all() -> void: for r in shelf.rows: r.queue_redraw()
	func _draw() -> void:
		var on: bool = shelf.screen.picked == id and shelf.screen.town.placing == id; var lit: bool = shelf.shown == id; var lock := G.build_lock(id); var short := StationGuide.short_of(id) if lock == "" else []; var n := StationGuide.built(id)
		draw_style_box(UIKit.paper_box(Color("fee0b8") if on else UIKit.PAPER_HI if lit else UIKit.PAPER, UIKit.BRASS if on or lit else UIKit.LINE), Rect2(0, 0, size.x, size.y))
		var view := Rect2(3, 3, 32, 28); draw_rect(view, Color("ecdcc0")); var tex: Texture2D = DB.fixture_tex(id, 0, 1); var sz := tex.get_size(); var k := 1.0
		while sz.x * k > view.size.x + 4.0 or sz.y * k > view.size.y + 6.0: k *= 0.5
		var dst := Rect2(floorf(view.get_center().x - sz.x * k / 2.0), floorf(view.end.y - 1.0 - sz.y * k), sz.x * k, sz.y * k); var vis := dst.intersection(view)
		draw_texture_rect_region(tex, vis, Rect2((vis.position - dst.position) / k, vis.size / k), Color.WHITE if lock == "" else Color(0.6, 0.56, 0.54, 0.9))
		var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]; var i: Dictionary = StationGuide.INFO.get(id, {})
		draw_string(f15, Vector2(40, 14), String(DB.BUILDINGS[id].name), HORIZONTAL_ALIGNMENT_LEFT, size.x - 42, 14, UIKit.INK if lock == "" else UIKit.INK_SOFT)
		var tail := "" ; var col := UIKit.INK_SOFT
		if lock != "": tail = lock if lock.begins_with("Shop level") or lock.begins_with("Rank") else "Locked"; col = Color("825106")
		elif n > 0: tail = "Have %d" % n; col = UIKit.GREEN
		elif short.is_empty(): tail = "Can build"; col = UIKit.GREEN
		else: tail = "Need materials"; col = UIKit.RED
		var tw := f.get_string_size(tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x; var line := String(i.get("why" if next else "short", ""))
		if next: draw_string(f, Vector2(40, 26), line, HORIZONTAL_ALIGNMENT_LEFT, size.x - 43, 11, UIKit.INK_SOFT)
		else:
			draw_string(f, Vector2(size.x - tw - 4, 26), tail, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, col)
			draw_string(f, Vector2(40, 26), line, HORIZONTAL_ALIGNMENT_LEFT, size.x - tw - 48, 11, UIKit.INK_SOFT)
