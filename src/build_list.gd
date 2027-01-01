class_name BuildList
extends Control
## 2.1.3: the list down the left side of every build menu, in the shop and under it ("We should make a standard for our building menu and keep it consistent"). They all look and
## work alike:
##   at the top a line or two of plain words, one for each kind of thing, so that no list is much longer than the screen;
##   what you can build now comes first, then what you need more materials for; what opens later is a strip of small dark pictures at the foot;
##   what does a job is a row (its picture, its name, what it is for); what is there for its looks is a tile (its picture, and what it adds);
##   a card beside the list tells about whatever is under the pointer, and is gone as soon as you point at the world.
## A page says what stands in it (heads, fill), what each thing shows (look), what its card says (about) and what a click does (choose). All the drawing is here.
const W := 218.0
const CARD_W := 200.0
const TOP_H := 26.0
const TILE := Vector2(48, 46)
static var held := false                 # for pictures and checks: as if the pointer were on the list
static var kept_at := {}                 # where each page's list was scrolled to

var screen                               # what it belongs to: DecorScreen in the shop, DigMenu under it
var shown := ""                          # what the card is about
var list: VBoxContainer
var sc: ScrollContainer
var pills: HFlowContainer
var card: PanelContainer
var body: VBoxContainer
var rows := []                           # every row and tile in it, in order
var grid: GridContainer                  # the tiles being laid

# ------------------------------------------------------------------ what a page says for itself
func page() -> String: return ""         # its name, to find its place in the list again
func heads() -> void: pass               # the words at its top (pill)
func fill() -> void: pass                # what stands in it (head, row, tiles, later)
func look(_id: String) -> Dictionary: return {}      # {tex or swatch, name, line, fact, fc, mark, dim, on, edge, needs}: what a row or a tile shows
func about(_id: String) -> void: pass    # the card
func choose(_id: String) -> void: pass   # a click
func away() -> bool: return false        # something is in hand: the card stays out of the way

func _init(s) -> void:
	screen = s; mouse_filter = Control.MOUSE_FILTER_IGNORE; position = Vector2(0, TOP_H); size = Vector2(640, 360.0 - TOP_H)
func _ready() -> void:
	var side := PanelContainer.new(); side.theme_type_variation = "HeroSlim"; side.mouse_filter = Control.MOUSE_FILTER_STOP; side.mouse_force_pass_scroll_events = false; side.size = Vector2(W, size.y); side.custom_minimum_size = side.size; add_child(side)      # 1.25.1: the wheel is the list's own while the pointer is on it: at its end it went on to the shop behind, and zoomed that
	var v := UIKit.vbox(3); side.add_child(v); pills = HFlowContainer.new(); pills.add_theme_constant_override("h_separation", 2); pills.add_theme_constant_override("v_separation", 2); v.add_child(pills); heads(); pills.visible = pills.get_child_count() > 0
	list = UIKit.vbox(2); sc = UIKit.fill(list); v.add_child(sc)
	card = PanelContainer.new(); card.theme_type_variation = "Card"; card.position = Vector2(W + 5, 5); card.custom_minimum_size = Vector2(CARD_W, 0); card.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(card)
	body = UIKit.vbox(3); card.add_child(body); again()
	var key := page(); sc.set_deferred("scroll_vertical", int(kept_at.get(key, 0))); sc.get_v_scroll_bar().value_changed.connect(func(x): kept_at[key] = int(x))
func again() -> void:
	## The list made anew, as things now stand.
	UIKit.clear(list); rows = []; grid = null; fill()
	if shown == "" or not rows.any(func(r): return r.id == shown): shown = String(rows[0].id) if not rows.is_empty() else ""
	explain(shown)
func explain(id: String) -> void:
	shown = id; UIKit.clear(body)
	if id == "": card.visible = false; return
	about(id); hush(card); card.reset_size(); card.set_deferred("size", Vector2(CARD_W, 0))
func redraw() -> void: for r in rows: r.queue_redraw()

# ------------------------------------------------------------------ what a page is made of
func pill(text: String, on: bool, cb: Callable, tip := "") -> Button:
	var b := Button.new(); b.text = text; b.theme_type_variation = "Pill"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE; b.set_pressed_no_signal(on); b.add_theme_font_size_override("font_size", 12); b.tooltip_text = tip
	b.pressed.connect(func(): Sfx.play("ui_click", 0.5); cb.call()); pills.add_child(b); return b
func head(t: String, tail := "") -> void:
	grid = null; var l := UIKit.label(t, "LightStrong"); l.add_theme_font_size_override("font_size", 13); l.add_theme_color_override("font_color", UIKit.BRASS_HI); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var m := MarginContainer.new(); m.add_theme_constant_override("margin_top", 2 if rows.is_empty() else 4); m.add_theme_constant_override("margin_left", 2); m.add_theme_constant_override("margin_right", 3); var h := UIKit.hbox(4); m.add_child(h); h.add_child(l)
	if tail != "": var q := UIKit.label(tail, "Light"); q.add_theme_font_size_override("font_size", 12); q.modulate.a = 0.75; h.add_child(q)
	list.add_child(m)
func say(text: String) -> void: grid = null; list.add_child(UIKit.note(text, "Dim"))
func row(id: String, tall := false) -> Row:
	grid = null; var r := Row.new(); r.setup(self, id, Vector2(192, 44 if tall else 31)); r.tall = tall; list.add_child(r); rows.append(r); return r
func tile(id: String, sz := TILE, small := false) -> Tile:
	if grid == null:
		grid = GridContainer.new(); grid.columns = maxi(1, int((W - 20.0 + 2.0) / (sz.x + 2.0))); grid.add_theme_constant_override("h_separation", 2); grid.add_theme_constant_override("v_separation", 2); list.add_child(grid)
	var r := Tile.new(); r.setup(self, id, sz); r.small = small; r.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN; grid.add_child(r); rows.append(r); return r
func later(ids: Array, t := "Opens later") -> void:
	## What is not open yet: small and dark, at the foot, and never between you and what you can have. The card says what opens it.
	if ids.is_empty(): return
	head(t); for id in ids: tile(String(id), Vector2(26, 24), true)

# ------------------------------------------------------------------ the card
func title(tex, nm: String, lines: Array) -> void:
	## Its picture, its name, and a few short lines under that: [[text, look], ...].
	var top := UIKit.hbox(6); body.add_child(top)
	if tex is Texture2D: top.add_child(UIKit.well(tex, Vector2(60, 54)))
	else: top.add_child(tex)
	var tv := UIKit.vbox(0); tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tv.alignment = BoxContainer.ALIGNMENT_CENTER; top.add_child(tv); tell(tv, nm, "Strong", 16, CARD_W - 86)
	for q in lines: if String(q[0]) != "": tell(tv, String(q[0]), String(q[1]), 11, CARD_W - 86)
func tell(to: Control, text: String, v := "", px := 13, w := CARD_W - 14.0) -> void:
	var l := UIKit.label(text, v, true); l.add_theme_font_size_override("font_size", px); l.custom_minimum_size.x = w; to.add_child(l)
func rule() -> void: var c := ColorRect.new(); c.color = UIKit.LINE; c.custom_minimum_size = Vector2(0, 1); c.mouse_filter = Control.MOUSE_FILTER_IGNORE; body.add_child(c)
func locked(text: String) -> void: var lr := UIKit.hbox(3); body.add_child(lr); lr.add_child(UIKit.icon_rect("lock")); tell(lr, text, "Red", 12, CARD_W - 34)
func goods(what: String, ids: Array) -> void:
	## What goes in or comes out, each with its picture and its name.
	var r := UIKit.hbox(4); body.add_child(r); var l := UIKit.label(what, "Caption"); l.add_theme_font_size_override("font_size", 11); l.custom_minimum_size.x = 50; l.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(l)
	var flow := HFlowContainer.new(); flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL; flow.add_theme_constant_override("h_separation", 5); flow.add_theme_constant_override("v_separation", 0); r.add_child(flow)
	for k in ids:
		if not (DB.ITEMS.has(k) or StationGuide.NAMES.has(k)): var wl := UIKit.label(String(k), "Strong"); wl.add_theme_font_size_override("font_size", 12); flow.add_child(wl); continue
		var il := UIKit.icon_label(k, StationGuide.item_name(k), ""); flow.add_child(il)
		if ids.size() > 2: for ch in il.get_children(): if ch is Label: ch.add_theme_font_size_override("font_size", 12)
func costs(cost: Dictionary, own := false, ready_says := "You have everything. Click it to place it.") -> void:
	## What it takes, against what you have, and where to get what is missing.
	rule()
	if cost.is_empty(): tell(body, "Free. Click it to place it.", "Green", 12); return
	var cg := GridContainer.new(); cg.columns = 2; cg.add_theme_constant_override("h_separation", 6); cg.add_theme_constant_override("v_separation", 0); body.add_child(cg)
	for q in needs(cost, own):
		var il := UIKit.icon_label(String(q[0]), ("%s gold" % Coin.s(int(q[2]))) if q[0] == "gold" else "%d of %d" % [mini(int(q[1]), int(q[2])), int(q[2])], "Red" if int(q[1]) < int(q[2]) else "Green"); il.custom_minimum_size.x = (CARD_W - 20) / 2.0; cg.add_child(il)
	var no := short(cost, own)
	if no.is_empty(): tell(body, ready_says, "Caption", 11); return
	tell(body, "You still need %s." % G.and_list(no.map(func(q): return "%s %s" % [Coin.s(int(q[1])), "gold"] if q[0] == "gold" else "%d %s" % [int(q[1]), Jobs.plural(StationGuide.item_name(String(q[0])).to_lower(), int(q[1]))])), "Red", 11)
	for q in no: var wh := where_from(String(q[0])); if wh != "": tell(body, wh, "Caption", 11); break
static func needs(cost: Dictionary, own := false) -> Array:
	## [[what, how much you have, how much it takes], ...]
	var out := []
	for k in cost: out.append([k, (G.funds() if k == "gold" else (G.have(k) if own else G.count(k))), Coin.q(int(cost[k])) if k == "gold" else int(cost[k])])
	return out
static func short(cost: Dictionary, own := false) -> Array: return needs(cost, own).filter(func(q): return int(q[1]) < int(q[2])).map(func(q): return [q[0], int(q[2]) - int(q[1])])
static func lack(cost: Dictionary, own := false) -> String:
	## The same in a word or two, for a row: "Need 2 leather", or "Need materials" when it is more than one thing.
	var no := short(cost, own)
	if no.is_empty(): return ""
	if no.size() > 1: return "Need %d things" % no.size()
	return "Need %s gold" % Coin.s(int(no[0][1])) if no[0][0] == "gold" else "Need %d %s" % [int(no[0][1]), Jobs.plural(StationGuide.item_name(String(no[0][0])).to_lower(), int(no[0][1]))]
static func where_from(id: String) -> String:
	## Where a material comes from, in one short line: from what it says of itself.
	if id == "gold": return "Gold comes from selling cards."
	if DB.LEATHERS.has(id) and id != "": return "%s: tan hides at your Tannery. Hides come from animals, or from Hesper's Stall." % StationGuide.item_name(id)
	if not DB.ITEMS.has(id): return ""
	var s := String(DB.ITEMS[id][1]).get_slice(". ", 0).trim_suffix("."); return "%s: %s." % [StationGuide.item_name(id), s.left(1).to_lower() + s.substr(1)]
static func hush(n: Control) -> void:
	## The card and all that is on it let every click through to what lies under it.
	n.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for c in n.get_children(): if c is Control: hush(c)

func _process(dt: float) -> void: show_card(self, card, shown != "" and not away(), dt)
static func show_card(list_: Control, card_: Control, may: bool, dt: float) -> void:
	## The card is there while the pointer is on the list, and fades the moment it leaves.
	var m := list_.get_local_mouse_position(); var on: bool = may and (held or (m.x >= 0.0 and m.x < W and m.y >= 0.0 and m.y < list_.size.y))
	card_.modulate.a = move_toward(card_.modulate.a, 1.0 if on else 0.0, dt * (12.0 if on else 9.0)); card_.visible = card_.modulate.a > 0.02

# ------------------------------------------------------------------ the band along the top, the same everywhere
static func band(tabs: Array, now_: String, cb: Callable) -> Array:
	## [the band, the row everything stands in, tab -> its button]: "Build", and a tab for each page.
	var top := PanelContainer.new(); top.theme_type_variation = "HeroSlim"; top.position = Vector2.ZERO; top.size = Vector2(640, TOP_H); top.custom_minimum_size = top.size; top.mouse_filter = Control.MOUSE_FILTER_STOP; top.mouse_force_pass_scroll_events = false
	var r := UIKit.hbox(2); top.add_child(r); var btns := {}; var ttl := UIKit.label("Build", "LightStrong"); ttl.add_theme_font_size_override("font_size", 16); ttl.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(ttl); r.add_child(UIKit.spacer(6))
	for t in tabs:
		var b := Button.new(); b.text = String(t[1]); b.theme_type_variation = "Tab"; b.toggle_mode = true; b.focus_mode = Control.FOCUS_NONE; b.set_pressed_no_signal(now_ == t[0]); b.pressed.connect(func(): cb.call(String(t[0]))); b.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(b); btns[String(t[0])] = b
	r.add_child(UIKit.spacer()); r.get_child(-1).size_flags_horizontal = Control.SIZE_EXPAND_FILL; return [top, r, btns]

# ------------------------------------------------------------------ pictures
static var _thumbs := {}; static var _sheets := {}
static func thumb(tex: Texture2D, box: Vector2) -> Texture2D:
	## A picture as it fits a place in the list: without the empty space round it, whole pixels if it fits, or else made smaller with hard edges.
	if tex == null: return tex
	var at: bool = tex is AtlasTexture; var key := "%d:%s:%s" % [(tex as AtlasTexture).atlas.get_rid().get_id() if at else tex.get_rid().get_id(), str((tex as AtlasTexture).region) if at else "", str(box)]
	if _thumbs.has(key): return _thumbs[key]
	var src: Texture2D = (tex as AtlasTexture).atlas if at else tex; var sid := src.get_rid().get_id()
	if not _sheets.has(sid):
		var si := src.get_image()
		if si == null: return tex
		if si.is_compressed(): si.decompress()
		si.convert(Image.FORMAT_RGBA8); _sheets[sid] = si
	var img: Image = (_sheets[sid] as Image).get_region(Rect2i((tex as AtlasTexture).region)) if at else (_sheets[sid] as Image).duplicate(); var used := img.get_used_rect()
	if used.size.x <= 0: _thumbs[key] = tex; return tex
	img = img.get_region(used); var k := minf(1.0, minf(box.x / img.get_width(), box.y / img.get_height()))
	if k < 1.0:
		img.premultiply_alpha(); img.resize(maxi(1, int(roundf(img.get_width() * k))), maxi(1, int(roundf(img.get_height() * k))), Image.INTERPOLATE_LANCZOS if k > 0.5 else Image.INTERPOLATE_TRILINEAR)
		for y in img.get_height():
			for x in img.get_width():
				var c := img.get_pixel(x, y); img.set_pixel(x, y, Color(0, 0, 0, 0) if c.a < 0.42 else Color(minf(1.0, c.r / c.a), minf(1.0, c.g / c.a), minf(1.0, c.b / c.a)))
	var out := ImageTexture.create_from_image(img); _thumbs[key] = out; return out
static func paint(ci: CanvasItem, q: Dictionary, view: Rect2, dim: bool) -> void:
	## A thing's picture in its place: on a pale ground, standing at its foot.
	if q.has("swatch"): DecorShelf.Swatch.paint(ci, view, String(q.swatch[0]), String(q.swatch[1])); return
	ci.draw_rect(view, q.get("back", Color("ecdcc0")) if not dim else Color("4a3324")); var th := thumb(q.get("tex"), view.size - Vector2(2, 2))
	if th == null: return
	var s := th.get_size(); var y := view.end.y - 1.0 - s.y if s.y > view.size.y * 0.55 else roundf(view.get_center().y - s.y / 2.0)
	ci.draw_texture(th, Vector2(roundf(view.get_center().x - s.x / 2.0), y), Color.WHITE if not dim else Color(0.42, 0.36, 0.34, 0.9))

class Item extends Button:
	## Something in the list: it knows its own name, and asks the page for all it shows.
	var shelf; var id := ""
	func key() -> String: return id
	func setup(s, i: String, sz: Vector2) -> void:
		shelf = s; id = i; flat = true; focus_mode = Control.FOCUS_NONE; custom_minimum_size = sz; size_flags_horizontal = Control.SIZE_EXPAND_FILL; name = "Item_" + i.replace(":", "_").replace(".", "_")
		for st in ["normal", "hover", "pressed", "focus", "disabled"]: add_theme_stylebox_override(st, StyleBoxEmpty.new())
		mouse_entered.connect(func(): shelf.explain(id); shelf.redraw()); mouse_exited.connect(queue_redraw); pressed.connect(func(): shelf.explain(id); shelf.choose(id))
	func plate(on: bool) -> void:
		var r := Rect2(Vector2.ZERO, size); draw_style_box(UIKit.paper_box(UIKit.PAPER, UIKit.LINE, 6, 5, UIKit.BRASS if on else Color(0, 0, 0, 0)), r)
		if is_hovered() and not on: draw_rect(r.grow_individual(-1, -1, -1, -2), Color(1.0, 0.97, 0.86, 0.55)); draw_rect(r, UIKit.BRASS, false, 1.0)

class Row extends Item:
	## Its picture, its name, and under that what it is for, with how it stands with you at the right. A tall one says what it takes, too.
	var tall := false
	func _draw() -> void:
		var q: Dictionary = shelf.look(id); var on: bool = q.get("on", false); var dim: bool = q.get("dim", false); plate(on)
		var view := Rect2(3, 3, 36, size.y - 7.0); BuildList.paint(self, q, view, dim); var x := view.end.x + 5.0; var f: Font = DB.fonts["Jersey10-Regular"]; var f15: Font = DB.fonts["Jersey15-Regular"]
		if q.has("edge"): draw_rect(Rect2(size.x - 3, 3, 2, size.y - 7), q.edge)
		var fact := String(q.get("fact", "")); var tw := f.get_string_size(fact, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x if fact != "" else 0.0; var line := String(q.get("line", "")); var two: bool = tw + f.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x + x + 10.0 < size.x
		draw_string(f15, Vector2(x, 13), String(q.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 4.0 - (tw + 6.0 if not two else 0.0), 14, UIKit.INK if not dim else UIKit.INK_SOFT)
		if fact != "": draw_string(f, Vector2(size.x - tw - 5.0, 25 if two else 12), fact, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, q.get("fc", UIKit.INK_SOFT))
		draw_string(f, Vector2(x, 25), line, HORIZONTAL_ALIGNMENT_LEFT, size.x - x - 4.0 - (tw + 6.0 if two else 0.0), 11, UIKit.INK_SOFT)
		if not tall: return
		var ns: Array = q.get("needs", []); var nx := x - 1.0
		if ns.is_empty(): draw_string(f, Vector2(x, 38), String(q.get("done", "Free")), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.GREEN); return
		for n in ns:
			var low: bool = int(n[1]) < int(n[2]); var t := Coin.s(int(n[2])) if n[0] == "gold" else ("%d/%d" % [mini(int(n[1]), int(n[2])), int(n[2])]); var w := f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x
			if nx + 14.0 + w > size.x - 4.0: draw_string(f, Vector2(nx + 1.0, 39), "...", HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.INK_SOFT); break
			draw_texture_rect(DB.icon(String(n[0])), Rect2(nx, 28, 14, 14), false); draw_string(f, Vector2(nx + 14.0, 39), t, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UIKit.RED if low else UIKit.GREEN); nx += 14.0 + w + 5.0

class Tile extends Item:
	## Its picture, and a figure or a word under it. A small one is only a dark picture: it opens later.
	var small := false
	func _draw() -> void:
		var q: Dictionary = shelf.look(id); var on: bool = q.get("on", false); var f: Font = DB.fonts["Jersey10-Regular"]
		if small: draw_rect(Rect2(Vector2.ZERO, size), UIKit.BRASS if shelf.shown == id and is_hovered() else UIKit.NIGHT); BuildList.paint(self, q, Rect2(1, 1, size.x - 2, size.y - 2), true); return
		plate(on); BuildList.paint(self, q, Rect2(3, 3, size.x - 6.0, size.y - 17.0), false); var y := size.y - 5.0
		if q.has("edge"): draw_rect(Rect2(3, size.y - 14.0, size.x - 6.0, 1), q.edge)
		var fact := String(q.get("fact", "")); var mark := String(q.get("mark", "")); var mw := f.get_string_size(mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x if mark != "" else 0.0
		draw_string(f, Vector2(4, y), fact, HORIZONTAL_ALIGNMENT_LEFT if mark != "" else HORIZONTAL_ALIGNMENT_CENTER, size.x - 8.0 - mw, 12, q.get("fc", UIKit.INK_SOFT))
		if mark != "": draw_string(f, Vector2(size.x - 4.0 - mw, y), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, q.get("mc", UIKit.INK_SOFT))
