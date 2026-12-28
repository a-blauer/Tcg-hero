class_name Desk
## 1.18.0: the pages of the shop's stations and of the town as real things: a rack of pigeonholes, an auction stage, a grader's desk. A page is a picture
## from edge to edge (assets/ui/desk_<name>.png, painted by art_src/art280_desks.py) and what stands on it is laid by hand, at whole pixels, as in the
## hero's book. page() gives the sheet to lay it on: 609 px wide, 278 tall with the action bar under it, 305 without. The loose pieces (envelopes,
## seals, plates, mats) are in assets/ui/desk280.png.
const W := 609.0
const H := 305.0
const HF := 278.0

static func page(win, scene: String) -> Control:
	var st := bare(win); var bg := TextureRect.new(); bg.texture = DB.t("ui/desk_" + scene); bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; bg.name = "Scene"; st.add_child(bg); return st
static func bare(win) -> Control:
	## The page without its margins, and nothing on it yet.
	win.margins(false); var st := Control.new(); st.name = "Desk"; st.custom_minimum_size = Vector2(W, HF); st.size_flags_vertical = Control.SIZE_EXPAND_FILL; st.clip_contents = true; st.mouse_filter = Control.MOUSE_FILTER_IGNORE; win.body.add_child(st); return st
static func tex(name: String) -> AtlasTexture: return UIKit.sprite("desk280", name)

# ------------------------------------------------------------------ laying things down
static func put(into: Control, c: Control, at: Vector2, sz := Vector2.ZERO) -> Control:
	## One thing at whole pixels; without a size it keeps its own.
	if sz != Vector2.ZERO: c.custom_minimum_size = sz; c.size = sz; c.ready.connect(func(): c.set_deferred("size", sz))      # again once it is on the screen: before that it goes by a font and a frame that are not its own, and stays too large
	c.position = at.round(); into.add_child(c); return c
static func font_of(look: String) -> Font: return DB.theme.get_font("font", look) if look != "" and DB.theme.has_font("font", look) else DB.theme.default_font
static func size_of(look: String) -> int: return DB.theme.get_font_size("font_size", look) if look != "" and DB.theme.has_font_size("font_size", look) else DB.theme.default_font_size
static func wide(text: String, look := "", fs := 0) -> float: return font_of(look).get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs if fs > 0 else size_of(look)).x
static func words(into: Control, text: String, at: Vector2, w: float, look := "", fs := 0, al := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	## One line, its top left at `at`, in a place `w` wide. A line too long for its place is set smaller, never cut.
	var l := UIKit.label(text, look); var s := fs if fs > 0 else size_of(look)
	while s > 10 and wide(text, look, s) > w: s -= 1
	l.add_theme_font_size_override("font_size", s); l.horizontal_alignment = al; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.set_meta("room", w); return put(into, l, at, Vector2(w, 0)) as Label
static func text(into: Control, s: String, at: Vector2, w: float, look := "", fs := 0, lines := 0, al := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	## A few lines of text, wrapped at `w`. With `lines`, it is set smaller until it takes no more than so many.
	var f := font_of(look); var z := fs if fs > 0 else size_of(look)
	while lines > 0 and z > 11 and f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, w, z).y > lines * f.get_height(z) + 1.0: z -= 1
	var l := Label.new(); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size = Vector2(w, 0); l.size = Vector2(w, 0); l.add_theme_font_size_override("font_size", z); l.add_theme_constant_override("line_spacing", -3)      # the wrap before the words: a label that has not been on the screen yet keeps the width it was first given
	if look != "": l.theme_type_variation = look
	l.text = s; l.horizontal_alignment = al; l.vertical_alignment = VERTICAL_ALIGNMENT_TOP; l.mouse_filter = Control.MOUSE_FILTER_IGNORE; l.set_meta("lines", lines); l.tree_entered.connect(func(): l.set_deferred("size", Vector2(w, 0)))
	return put(into, l, at, Vector2(w, 0)) as Label
static func tall(s: String, w: float, look := "", fs := 0) -> float:
	## How many pixels down a wrapped text goes.
	var f := font_of(look); var z := fs if fs > 0 else size_of(look); var n := roundf(f.get_multiline_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, w, z).y / f.get_height(z)); return n * (f.get_height(z) - 3.0) + 3.0
static func pic(into: Control, t: Texture2D, at: Vector2, mod := Color.WHITE) -> TextureRect:
	var r := TextureRect.new(); r.texture = t; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.modulate = mod; return put(into, r, at) as TextureRect
static func icon(into: Control, id: String, at: Vector2, tip := "", mod := Color.WHITE) -> TextureRect:
	var r := pic(into, DB.icon(id), at, mod)
	if tip != "": r.tooltip_text = tip; r.mouse_filter = Control.MOUSE_FILTER_STOP
	return r
static func sheet(into: Control, kind: String, at: Vector2, sz: Vector2, pin := "") -> Control:
	## A piece of paper lying on the page (note, note_kraft, note_mint, note_photo), pinned or not. Returns it, to write on.
	var c := Control.new(); put(into, c, at, sz); c.mouse_filter = Control.MOUSE_FILTER_PASS; BookGoals._sheet(c, kind, sz, pin); return c
static func box(into: Control, sb: StyleBox, at: Vector2, sz: Vector2) -> Control:
	var p := Panel.new(); p.add_theme_stylebox_override("panel", sb); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; return put(into, p, at, sz)
static func rule(into: Control, at: Vector2, w: float, col := UIKit.LINE) -> void:
	var r := ColorRect.new(); r.color = col; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; put(into, r, at, Vector2(w, 1))
static func bar(into: Control, v: float, at: Vector2, w: float, h := 6.0, kind := "bar_xp") -> ProgressBar:
	var b := UIKit.bar(kind, int(w), int(h)); b.value = clampf(v, 0.0, 1.0); b.mouse_filter = Control.MOUSE_FILTER_IGNORE; return put(into, b, at, Vector2(w, h)) as ProgressBar
static func key(into: Control, t: String, cb: Callable, at: Vector2, sz := Vector2.ZERO, look := "", why := "", tip := "") -> Button:
	## A button. With `why`, it cannot be pressed, and says why.
	## A place whose x is below zero is measured from the right edge of what it lies on.
	var b := UIKit.button(t, cb, look); b.disabled = why != ""; b.tooltip_text = why if why != "" else tip; var w := maxf(sz.x, key_wide(t, look))
	return put(into, b, Vector2(maxf(into.size.x, into.custom_minimum_size.x) + at.x - w, at.y) if at.x < 0.0 else at, Vector2(w, sz.y) if sz != Vector2.ZERO else Vector2.ZERO) as Button
static func key_wide(t: String, look := "") -> float:
	## How wide a button is with these words on it.
	var sb: StyleBox = DB.theme.get_stylebox("normal", look if look != "" else "Button"); return ceilf(wide(t, look if look != "" else "Button") + sb.get_margin(SIDE_LEFT) + sb.get_margin(SIDE_RIGHT))
static func paint(into: Control, at: Vector2, sz: Vector2, draw: Callable, tip := "") -> Control:
	## A place painted by hand: draw(ci) is called with the control to draw on.
	var c := Control.new(); c.mouse_filter = Control.MOUSE_FILTER_STOP if tip != "" else Control.MOUSE_FILTER_IGNORE; c.tooltip_text = tip; c.draw.connect(func(): draw.call(c)); return put(into, c, at, sz)
static func hot(into: Control, at: Vector2, sz: Vector2, draw: Callable, cb: Callable, tip := "") -> Button:
	## A place to press that is painted by hand: draw(button) is called with it, and again whenever the pointer comes or goes.
	var b := TipButton.new(); b.flat = true; b.focus_mode = Control.FOCUS_NONE; b.tooltip_text = tip
	for st in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]: b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	b.draw.connect(func(): draw.call(b)); b.mouse_entered.connect(func(): Sfx.play("ui_hover", 0.35); b.queue_redraw()); b.mouse_exited.connect(b.queue_redraw)
	b.pressed.connect(func(): Sfx.play("ui_click", 0.6); cb.call()); return put(into, b, at, sz) as Button
static func scroll(into: Control, child: Control, at: Vector2, sz: Vector2) -> ScrollContainer:
	return put(into, UIKit.scroll(child, sz), at, sz) as ScrollContainer
static func face(into: Control, actor: String, hue: float, at: Vector2, small := true) -> TextureRect:
	## Someone's portrait: 32 px, or 64 px.
	var r := pic(into, DB.portrait(actor, small), at); Looks.vary(r, actor, hue); return r

# ------------------------------------------------------------------ small things that are drawn
static func draw_words(ci: CanvasItem, s: String, at: Vector2, w: float, fs := 13, col := UIKit.INK, al := HORIZONTAL_ALIGNMENT_LEFT, strong := false) -> void:
	## One line drawn with its top at `at`, set smaller if it does not fit.
	var f := font_of("Strong" if strong else "")
	while fs > 9 and f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > w: fs -= 1
	ci.draw_string(f, at + Vector2(0, f.get_ascent(fs)), s, al, w, fs, col)
static func stamp(ci: CanvasItem, at: Vector2, sp: String, v: int, dim := false) -> void:
	## A postage stamp with a card's picture on it: 26 px.
	CardPic.draw_crop(ci, sp, v, Rect2(at + Vector2(3, 3), Vector2(20, 20)), Color(0.72, 0.68, 0.7) if dim else Color.WHITE); ci.draw_texture(tex("stamp"), at)
static func card_bit(into: Control, at: Vector2, card: Dictionary, tip := "") -> Control:
	## 1.24.0: a card as a stamp, 26 px: a creature's picture, or a spell's sign on a slip of paper.
	if card.has("spell"):
		var ic := DB.icon(String(Ring.SPELL_ICON.get(String(card.spell), "book"))); return paint(into, at, Vector2(26, 26), func(ci): slip(ci); ci.draw_texture(ic, Vector2(5, 5)), tip)
	return paint(into, at, Vector2(26, 26), func(ci): stamp(ci, Vector2.ZERO, String(card.sp), int(card.get("v", 0))), tip)
static func slip(ci: CanvasItem) -> void: ci.draw_rect(Rect2(1, 1, 24, 24), UIKit.LINE); ci.draw_rect(Rect2(2, 2, 22, 22), UIKit.PAPER_LO)
static func person(into: Control, look: int, hue: float, at: Vector2, big := false, kind := "") -> TextureRect:
	## A customer's portrait, 32 px or 64: the same person as in the shop. One who has none is shown as they stand there.
	var nm := Looks.visitor(kind, look).get_file()                   # 1.21.0: a child's own portrait (they had a grown-up's), and each collector's and patron's
	if ResourceLoader.exists("res://assets/portraits/%s.png" % nm): return face(into, "actors/" + nm, hue, at, not big)
	var a := AtlasTexture.new(); a.atlas = DB.t("actors/" + nm); a.region = Rect2(0, 40, 32, 32); var r := pic(into, UIKit.smooth(a, 2) if big else a, at); Looks.vary(r, "actors/" + nm, hue); return r
static func back(into: Control, look: int, hue: float, at: Vector2, h := 40.0) -> TextureRect:
	## Someone seen from behind, as they stand in the shop; h: how much of them, from the top of the head.
	var nm := "actors/villager_" + String(DB.TOWNSFOLK[look % DB.TOWNSFOLK.size()]); var a := AtlasTexture.new(); a.atlas = DB.t(nm); a.region = Rect2(0, 80, 32, h); var r := pic(into, a, at); Looks.vary(r, nm, hue); return r
static func hearts(into: Control, n: int, at: Vector2) -> void:
	for i in 5: pic(into, DB.icon("heart"), at + Vector2(i * 13, 0), Color.WHITE if i < n else Color(0.25, 0.16, 0.18, 0.35))
static func crop(ci: CanvasItem, c: Dictionary, r: Rect2, dim := false) -> void:
	## A card no larger than a stamp: its picture in the color of its rarity. An empty one is a place for it.
	ci.draw_rect(r, UIKit.NIGHT); var mod := Color(0.45, 0.4, 0.46) if dim else Color.WHITE
	if c.is_empty(): ci.draw_rect(r.grow(-1), Color(0.16, 0.1, 0.12)); ci.draw_rect(r.grow(-3), Color(1, 0.94, 0.8, 0.14), false, 1.0); return
	if not (c.has("spell") and SpellFace.picture_crop(ci, String(c.spell), r.grow(-1), mod)): CardPic.draw_crop(ci, String(c.get("sp", "")), int(c.get("v", 0)), r.grow(-1), mod)
	ci.draw_rect(r.grow(-1), (DB.RARITY_COL[clampi(int(c.get("v", 0)), 0, 4)] as Color) * mod, false, 1.0)
static var _seen := {}
static func creature(ci: CanvasItem, sp: String, r: Rect2) -> void:
	## A creature or an enemy standing at the foot of a place, without the empty air round it: a small one twice its size.
	if not _seen.has(sp):
		var fr: AtlasTexture = DB.creature_frame(sp, 0, 0); var img: Image = fr.atlas.get_image().get_region(Rect2i(fr.region)); var u := Rect2(img.get_used_rect()); var a := AtlasTexture.new(); a.atlas = fr.atlas; a.region = Rect2(fr.region.position + u.position, u.size)
		_seen[sp] = UIKit.smooth(a, 2) if u.size.x * 2.0 <= r.size.x and u.size.y * 2.0 <= r.size.y else a
	var t: Texture2D = _seen[sp]; var ts := t.get_size(); var f := minf(1.0, minf(r.size.x / ts.x, r.size.y / ts.y)); ts = (ts * f).round(); ci.draw_texture_rect(t, Rect2(Vector2(r.position.x + (r.size.x - ts.x) / 2.0, r.end.y - ts.y).round(), ts), false)
static func thumbs(cols: int, gap := 2) -> GridContainer:
	var g := GridContainer.new(); g.columns = cols; g.add_theme_constant_override("h_separation", gap); g.add_theme_constant_override("v_separation", 3); return g
static func thumb(into: Control, c: Dictionary, mark: String, cb: Callable, more := "", on := false) -> CardThumb:
	## A small card to press.
	var th := CardThumb.new().setup(c, "card", mark); th.selected = on
	if more != "": th.tooltip_text += "\n" + more
	if cb.is_valid(): th.pressed.connect(cb)
	else: th.mouse_default_cursor_shape = Control.CURSOR_ARROW
	into.add_child(th); return th
static func hole(into: Control, tip := "") -> CardThumb:
	## A place for a card with none in it.
	var e := CardThumb.new().setup({}, "empty"); e.disabled = true; e.tooltip_text = tip; into.add_child(e); return e
static func card(into: Control, c: Dictionary, at: Vector2) -> CardSlot:
	## A card to look at, two thirds of its size: 98 x 153.
	var cs := CardSlot.new().setup(c); cs.mouse_filter = Control.MOUSE_FILTER_IGNORE; return put(into, cs, at, Vector2(98, 153)) as CardSlot
