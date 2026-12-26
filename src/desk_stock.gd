class_name DeskStock
## 1.18.0: the shelves of the shop's stock and a bedroom's chest, each beside your own open bag. Everything is a label on its place, and a place with nothing in it
## is there to be seen: how much room your bag has left, and what your stations need that you are out of.

class Tile extends Button:
	## One kind of goods: its mark, its name and how many. With `none`, one there is nothing of.
	var id := ""
	var n := ""
	var tint := Color.WHITE
	var picked := false
	var full := false
	var none := false
	func _init() -> void:
		flat = true; focus_mode = Control.FOCUS_NONE
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(queue_redraw); mouse_exited.connect(queue_redraw)
	func _draw() -> void:
		var f: Font = DB.fonts["Jersey10-Regular"]; var r := Rect2(Vector2.ZERO, size); var hot := is_hovered(); draw_rect(r, UIKit.NIGHT); r = r.grow(-1)
		var paper: Color = Color("fddcb0") if picked else (Color("fbf1df") if hot else Color("f3e8cc")); var ink := UIKit.INK
		if none and not picked: paper = Color("6b4a30") if hot else Color("54381f"); ink = Color("bcac97")
		draw_rect(r, paper); draw_rect(Rect2(r.position, Vector2(r.size.x, 1)), paper.lightened(0.35 if not none else 0.12)); draw_rect(Rect2(r.position.x, r.end.y - 1, r.size.x, 1), paper.darkened(0.16))
		if picked: draw_rect(Rect2(Vector2.ZERO, size), UIKit.BRASS, false, 1.0)
		draw_texture(DB.icon(id), Vector2(3, floorf((size.y - 16.0) / 2.0)), Color(tint.r, tint.g, tint.b, 0.5) if none and not picked else tint); var base := floorf(size.y / 2.0) + 5.0
		var tw := f.get_string_size(n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x; var nm: String = "Gold" if id == "gold" else ("Essence" if id == "essence" else String(DB.ITEMS[id][0])); var room := size.x - tw - 28.0; var fs: int = CardView.fit(f, nm, room, [15, 14, 13, 12, 11, 10])
		draw_string(f, Vector2(21, base - 1), nm, HORIZONTAL_ALIGNMENT_LEFT, room, fs, ink); draw_string(f, Vector2(size.x - tw - 4, base), n, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, (Color("fc8a7c") if none and not picked else (Color("b33a3a") if none else (Color("8a5a1a") if full else ink))))

static func name_of(id: String) -> String: return "Gold" if id == "gold" else ("Sealed essence" if id == "essence" else String(DB.ITEMS[id][0]))
static func shelves(into: Control, box: Rect2, cols: int, tw: float, pitch: float, list: Array, least: int, boards: bool) -> ScrollContainer:
	## Labels in rows, and an empty place for whatever is still to come. list: [{id, n, tint, full, none, tip, pick, twice, on}, ...]; least: how many places there are at the least.
	var rows := maxi(ceili(float(maxi(list.size(), least)) / cols), int(box.size.y / pitch)); var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_PASS; c.custom_minimum_size = Vector2(cols * (tw + 2.0), rows * pitch); var th := pitch - (4.0 if boards else 2.0)
	c.draw.connect(func():
		for r in rows:
			if boards: var y := r * pitch + th; c.draw_rect(Rect2(0, y, c.size.x, 3), UIKit.NIGHT); c.draw_rect(Rect2(0, y, c.size.x, 2), Color("85553a")); c.draw_rect(Rect2(0, y, c.size.x, 1), Color("bb8a5a"))
			for k in cols:
				if r * cols + k < maxi(list.size(), least) or boards: var p := Rect2(k * (tw + 2.0), r * pitch, tw, th); c.draw_rect(p, Color(0, 0, 0, 0.26)); c.draw_rect(Rect2(p.position, Vector2(tw, 1)), Color(0, 0, 0, 0.35)); c.draw_rect(Rect2(p.position, Vector2(1, th)), Color(0, 0, 0, 0.35 if boards else 0.0)); c.draw_rect(Rect2(p.position.x, p.end.y - 1, tw, 1), Color(1, 0.9, 0.7, 0.0 if boards else 0.14)))
	for i in list.size():
		var q: Dictionary = list[i]; var t := Tile.new(); t.id = q.id; t.n = q.n; t.tint = q.get("tint", Color.WHITE); t.full = q.get("full", false); t.none = q.get("none", false); t.picked = q.get("on", false); t.tooltip_text = String(q.get("tip", "")); t.pressed.connect(q.pick)
		if q.has("twice"): var tb: Callable = q.twice; t.gui_input.connect(func(e: InputEvent): if e is InputEventMouseButton and e.double_click and e.button_index == MOUSE_BUTTON_LEFT: tb.call())
		Desk.put(c, t, Vector2((i % cols) * (tw + 2.0), (i / cols) * pitch), Vector2(tw, th))
	return Desk.scroll(into, c, box.position, box.size)

static func needs() -> Dictionary:
	## What your stations use, and wood and stone to build with: {item: the station that wants it}.
	var out := {"wood": "", "stone": ""}
	for b in G.state.buildings:
		var kind := String(DB.BUILDINGS[b.type].get("kind", "")); var nm := String(DB.BUILDINGS[b.type].name); var ks: Array = []
		match kind:
			"paper": ks = ["fiber"]
			"ink": ks = DB.PIGMENT_TIER[0]
			"restore": ks = G.restore_cost().keys()
			"recipe": ks = (DB.BUILDINGS[b.type].recipes[clampi(int(b.get("recipe", 0)), 0, DB.BUILDINGS[b.type].recipes.size() - 1)]["in"] as Dictionary).keys()
			"press": ks = ["paper"] + Array(DB.INKS)
		for k in ks: if not out.has(String(k)): out[String(k)] = nm
	return out

static func bag(_win, st: Control, ids: Array, tip: String, top := 24.0) -> void:
	## Your open bag: what you carry, and the slots still empty.
	Desk.words(st, "Your bag", Vector2(14, top + 3), 90, "LightStrong", 15); Desk.words(st, "%d of %d slots" % [G.slots_used(), G.bag_slots()], Vector2(104, top + 4), 100, "LightWarn" if G.slots_used() >= G.bag_slots() else "Dim", 13, HORIZONTAL_ALIGNMENT_RIGHT); var free: int = maxi(0, G.bag_slots() - G.slots_used())
	shelves(st, Rect2(12, top + 22, 200, 250.0 - top), 2, 94.0, 22.6, ids, ids.size() + free, false)
	if ids.is_empty(): var s := Desk.sheet(st, "note", Vector2(32, 116), Vector2(156, 44), "red"); Desk.text(s, tip, Vector2(10, 9), 136, "", 14, 2, HORIZONTAL_ALIGNMENT_CENTER)

static func bar(win, id: String, mine: String, theirs: String, steps: Array) -> void:
	## The bar along the bottom: the thing picked, how many on each side, and the buttons that move it. steps: [[words, may it, what it does, why], ...], "" for a gap.
	var f: HBoxContainer = win.footer(); f.add_theme_constant_override("separation", 3)
	if id == "": f.add_child(UIKit.label("Pick something to move it. Double-click moves it at once.", "Soft"))
	else:
		var ic := UIKit.icon_rect(id); f.add_child(ic); f.add_child(UIKit.label(name_of(id), "Strong")); f.add_child(UIKit.spacer(4, 1)); f.add_child(UIKit.label("%s  ·  %s" % [mine, theirs], "Caption"))
		if id == "essence": var a: Array = G.bag_stacks() if not G.bag().packs.is_empty() else G.essence_stacks(); ic.modulate = DB.ESSENCE_COL[int(a[0].g)] if not a.is_empty() else Color.WHITE
	f.add_child(UIKit.spacer())
	for s in steps:
		if s is String: f.add_child(UIKit.spacer(5, 1)); continue
		var b := UIKit.button(String(s[0]), s[2], "Small"); b.disabled = not bool(s[1]); b.tooltip_text = String(s[3]); f.add_child(b)
	f.add_child(UIKit.spacer(5, 1)); f.add_child(UIKit.button("Done", func(): win.hud.close_window(), "GoldButton"))
