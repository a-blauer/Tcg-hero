class_name UIKit
## Theme and small widget builders shared by every screen.

## 0.90.0: the look is a craftsman's ledger: a walnut frame with an inlaid brass line and riveted brass corners, parchment inside it, ink on
## the parchment. Every edge is a hard pixel line drawn in code and cut in nine, so the whole interface is one hand and stays crisp at any
## whole-pixel size. Gold is kept for the one thing to press, red for closing and for "not enough", green for "good". See UI_DESIGN.md.
const INK := Color("2d1b12")         # 0.92.0: every colour of the interface is a palette step (ui_walnut 1)
const INK_SOFT := Color("6a4630")    # wood_dark 2
const CREAM := Color("fbf1df")       # ui_paper 4
const GOLD := Color("e6b832")        # gold 3
const RED := Color("b8443c")         # cloth_red 2
const GREEN := Color("1e6334")       # cloth_green 1
const SHADOW := Color("201109")      # ui_walnut 0

static func sbt(path: String, m: int, cm := -1) -> StyleBoxTexture:
	var s := StyleBoxTexture.new(); s.texture = DB.t(path); s.set_texture_margin_all(m)
	s.set_content_margin_all(cm if cm >= 0 else m)
	return s

static func flat(c: Color, m := 0) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color = c; s.set_content_margin_all(m); return s

const PAPER := Color("f3e8cc")       # ui_paper 2
const PAPER_HI := Color("fbf1df")    # ui_paper 4
const PAPER_LO := Color("ecdcc0")    # fur_cream 2
const LINE := Color("d8c08e")        # sand 4: hairlines on the page
const HEAD := Color("3b281c")        # walnut: the band, the frame, the dark plates (ui_walnut 2)
const SLATE := Color("4b2a1b")       # a lighter walnut: a chosen pill, a plain key (wood_dark 1)
const NIGHT := Color("201109")       # the outline round everything (ui_walnut 0)
const WOOD_HI := Color("6a4630")     # wood_dark 2
const WOOD_LO := Color("2d1b12")     # ui_walnut 1
const BRASS := Color("c9973a")       # brass 3
const BRASS_HI := Color("fec665")    # gold 4
const BRASS_LO := Color("825106")    # brass 1
const DIM := Color("d1c5ad")         # small print on wood (ui_paper 1)

# ------------------------------------------------------------------ 0.92.0: the kit
## Every piece of the interface (keys, frames, plates, wells, tabs, chips, bars) is pixel art in the palette, drawn by
## art_src/art92_uiart_kit.py into one atlas (assets/ui/kit.png, data/uikit.json), and sliced here with the margins it was drawn for.
## The painters below are kept for a colour the kit has no piece for: they paint in the nearest palette colours.
static var _kit_map := {}
static var _kit2 := {}            # 1.7.0: the new pieces (art_src/art170_pieces.py -> assets/ui/kit2.png, data/uikit2.json); a name in both is taken from here
static func in_kit2(name: String) -> bool:
	if _kit2.is_empty():
		var f2 := FileAccess.open("res://data/uikit2.json", FileAccess.READ)
		if f2 != null: _kit2 = JSON.parse_string(f2.get_as_text())
	return _kit2.has(name)
static func kit_tex(name: String) -> Texture2D: return DB.t("ui/kit2" if in_kit2(name) else "ui/kit")
static func kit_rect(name: String) -> Rect2:
	if in_kit2(name): var q: Array = _kit2[name]; return Rect2(q[0], q[1], q[2], q[3])
	if _kit_map.is_empty():
		var f := FileAccess.open("res://data/uikit.json", FileAccess.READ)
		if f != null: _kit_map = JSON.parse_string(f.get_as_text())
	var r = _kit_map.get(name, null)
	return Rect2() if r == null else Rect2(r[0], r[1], r[2], r[3])
static func kit(name: String) -> AtlasTexture:
	## One piece of the kit as a texture of its own (for an icon slot, a checkbox, the slider knob).
	var k := "kit:" + name
	if not _tex.has(k): var a := AtlasTexture.new(); a.atlas = kit_tex(name); a.region = kit_rect(name); _tex[k] = a
	return _tex[k]
static func piece(name: String, l: int, tp: int, r: int, bt: int, cl: int, ct: int, cr: int, cb: int, tile := false) -> StyleBoxTexture:
	## A piece of the kit as a nine-slice style box.
	var sb := StyleBoxTexture.new(); sb.texture = kit_tex(name); sb.region_rect = kit_rect(name)
	sb.texture_margin_left = l; sb.texture_margin_top = tp; sb.texture_margin_right = r; sb.texture_margin_bottom = bt
	sb.content_margin_left = cl; sb.content_margin_top = ct; sb.content_margin_right = cr; sb.content_margin_bottom = cb
	if tile: sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE; sb.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	return sb
static var _sheets := {}
static func sprite(sheet: String, name: String) -> AtlasTexture:
	## 0.92.0: one picture from a sheet of small pictures: "hud" (assets/ui/hud.png, data/uihud.json: the round map's rim, arrows and marks)
	## or "map_marks" (the Map page's marks). Null if the sheet has no such picture.
	var k := "spr:%s:%s" % [sheet, name]
	if _tex.has(k): return _tex[k]
	if not _sheets.has(sheet):
		var f := FileAccess.open("res://data/%s.json" % ("uihud" if sheet == "hud" else sheet), FileAccess.READ)
		_sheets[sheet] = JSON.parse_string(f.get_as_text()) if f != null else {}
	var r = (_sheets[sheet] as Dictionary).get(name, null)
	if r == null: return null
	var a := AtlasTexture.new(); a.atlas = DB.t("ui/" + sheet); a.region = Rect2(r[0], r[1], r[2], r[3]); _tex[k] = a; return a
static func dir8(v: Vector2) -> int:
	## Which of eight directions a vector points, clockwise from north (0 north, 2 east, 4 south, 6 west).
	if v.length() < 0.001: return 0
	return posmod(int(roundf(atan2(v.x, -v.y) / (PI / 4.0))), 8)
static var _pal: PackedColorArray = PackedColorArray()
static func snap(c: Color) -> Color:
	## The nearest palette colour (data/palette.json), keeping alpha: what the fallback painters paint with.
	if _pal.is_empty():
		var f := FileAccess.open("res://data/palette.json", FileAccess.READ)
		if f != null:
			var d: Dictionary = JSON.parse_string(f.get_as_text())
			for rk in d.ramps:
				for hx in d.ramps[rk]: _pal.append(Color(String(hx)))
	var best := c; var bd := 99.0
	for q in _pal:
		var dd := (q.r - c.r) * (q.r - c.r) * 0.30 + (q.g - c.g) * (q.g - c.g) * 0.59 + (q.b - c.b) * (q.b - c.b) * 0.11
		if dd < bd: bd = dd; best = q
	return Color(best, c.a)
static func _near(c: Color, opts: Dictionary) -> String:
	## Which of the kit's materials a colour asked for is: the one whose body colour is nearest.
	var best := ""; var bd := 99.0
	for k in opts:
		var q: Color = opts[k]; var dd := (q.r - c.r) * (q.r - c.r) + (q.g - c.g) * (q.g - c.g) + (q.b - c.b) * (q.b - c.b)
		if dd < bd: bd = dd; best = k
	return best if bd < 0.012 else ""
const KEY_MAT := {"walnut": Color("4b2a1b"), "gold": Color("e6b832"), "ghost": Color("6a4630"), "paper": Color("f3e8cc"), "red": Color("b8443c"), "cap": Color("5e4130"), "capl": Color("efe3c6")}

static func soft(bg: Color, edge := Color(0, 0, 0, 0), _radius := 3, mx := 6, my := 4, _shadow := 0.0) -> StyleBoxFlat:
	## A plain panel: fill, a hairline edge, room inside. 0.90.0: square and hard-edged like everything else (no soft rounded corners).
	var s := StyleBoxFlat.new(); s.bg_color = bg; s.border_color = edge; s.set_border_width_all(1 if edge.a > 0.0 else 0); s.anti_aliasing = false
	s.content_margin_left = mx; s.content_margin_right = mx; s.content_margin_top = my; s.content_margin_bottom = my
	return s

static func box(bg: Color, border := Color(0, 0, 0, 0), bw := 0, mx := 0, my := -1) -> StyleBoxFlat:
	## A flat panel: fill, an even border, and room inside (mx left and right, my top and bottom).
	var s := StyleBoxFlat.new(); s.bg_color = bg; s.border_color = border; s.set_border_width_all(bw); s.anti_aliasing = false
	s.content_margin_left = mx + bw; s.content_margin_right = mx + bw; s.content_margin_top = (my if my >= 0 else mx) + bw; s.content_margin_bottom = (my if my >= 0 else mx) + bw
	return s

static var _tex := {}
static var quiet_until := 0         # until this tick, buttons that find the pointer already on them make no sound and do not bounce (GameWindow.rebuild sets it)

static func _img(key: String, w: int, h: int, paint: Callable) -> ImageTexture:
	## A small picture drawn once in code and kept: paint(image, w, h) sets its pixels.
	if not _tex.has(key):
		var im := Image.create(w, h, false, Image.FORMAT_RGBA8); paint.call(im, w, h); _tex[key] = ImageTexture.create_from_image(im)
	return _tex[key]

static func _nine(t: Texture2D, l: int, tp: int, r: int, bt: int, cl: int, ct: int, cr: int, cb: int, tile := false) -> StyleBoxTexture:
	var sb := StyleBoxTexture.new(); sb.texture = t
	sb.texture_margin_left = l; sb.texture_margin_top = tp; sb.texture_margin_right = r; sb.texture_margin_bottom = bt
	sb.content_margin_left = cl; sb.content_margin_top = ct; sb.content_margin_right = cr; sb.content_margin_bottom = cb
	if tile: sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE; sb.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	return sb

static func _corner(x: int, y: int, w: int, h: int, nip := 1) -> bool:
	## Whether a pixel is one of the nipped-off corners of a w x h plate (nip 1: the corner pixel; nip 2: a two-pixel bevel).
	var cx: int = mini(x, w - 1 - x); var cy: int = mini(y, h - 1 - y)
	return cx + cy < nip

static func key_box(body: Color, edge: Color, state := "normal", mx := 8, top := 2, bot := 3) -> StyleBoxTexture:
	## A key to press: a hard outline, a lit top row, a body that darkens a little toward the foot and a two-pixel lip it sinks onto when
	## pressed. Its corners are nipped off. In every colour the game uses for buttons. 0.92.0: the kit's own piece when the colour is one
	## of its keys (walnut, gold, ghost, paper, red, the keycaps); any other colour is painted here in palette colours.
	var st := "hover" if state == "focus" else state
	var p: int = 1 if st == "pressed" else 0
	var mat := _near(body, KEY_MAT)
	if mat != "" and st in ["normal", "hover", "pressed"]:
		var nm := "key_%s_%s" % [mat, "normal" if mat in ["cap", "capl"] else st]
		match mat:                                                    # 1.7.0: brass plates, stitched leather and paper labels, each cut for its own corners
			"gold": return piece(nm, 6, 5, 6, 6, mx, top + 1 + p, mx, bot + 1 - p)
			"walnut", "ghost":
				var lb := piece(nm, 5, 4, 5, 6, mx, top + 1 + p, mx, bot + 1 - p); lb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE; return lb
			"paper": return piece(nm, 4, 3, 4, 4, mx, top + 1 + p, mx, bot + 1 - p)
			"red": return piece(nm, 9, 9, 9, 9, mx, top + 1, mx, bot + 1)
		return piece(nm, 3, 3, 3, 4, mx, top + 1 + p, mx, bot + 1 - p)
	var k := "key|%s|%s|%s" % [body.to_html(), edge.to_html(), state]
	var t := _img(k, 10, 14, func(im: Image, w: int, h: int):
		for y in h:
			for x in w:
				var c := body
				if st == "hover": c = body.lightened(0.10)
				if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = edge
				elif st == "pressed": c = body.darkened(0.30) if y == 1 else (body.darkened(0.34) if y >= h - 2 else body.darkened(0.08))
				elif y == 1: c = body.lightened(0.34)
				elif y == h - 2: c = body.darkened(0.36)
				elif y == h - 3: c = body.darkened(0.22)
				elif y == h - 4: c = body.darkened(0.10)
				im.set_pixel(x, y, Color(0, 0, 0, 0) if _corner(x, y, w, h) else snap(c)))
	return _nine(t, 3, 3, 3, 4, mx, top + 1 + p, mx, bot + 1 - p)

const FLAT_MAT := {"off_page": Color("d1c5ad"), "off_wood": Color("3b281c"), "off_paper": Color("ecdcc0")}
static func flat_key(body: Color, edge: Color, mx := 8, top := 2, bot := 3) -> StyleBoxTexture:
	## A key that cannot be pressed: flat, no lit edge, no lip.
	var mat := _near(body, FLAT_MAT)
	if mat != "": return piece("flat_" + mat, 3, 3, 3, 3, mx, top + 1, mx, bot + 1)
	var k := "flat|%s|%s" % [body.to_html(), edge.to_html()]
	var t := _img(k, 10, 14, func(im: Image, w: int, h: int):
		for y in h:
			for x in w:
				var c := edge if (x == 0 or y == 0 or x == w - 1 or y == h - 1) else body
				im.set_pixel(x, y, Color(0, 0, 0, 0) if _corner(x, y, w, h) else snap(c)))
	return _nine(t, 3, 3, 3, 3, mx, top + 1, mx, bot + 1)

static func plate(base: Color, edge: Color, kind := "button", pressed := false) -> StyleBoxTexture:
	## Older name for a key or a sheet, kept for anything that still asks for it.
	if kind == "paper": return paper_box(base, edge)
	return key_box(base, edge, "pressed" if pressed else "normal")

static func paper_box(body := PAPER_HI, edge := LINE, mx := 6, my := 5, bar := Color(0, 0, 0, 0)) -> StyleBoxTexture:
	## A raised sheet on the page: a hairline edge with nipped corners, a lit top row and a line of shade along its foot. With bar, a strip
	## of brass down its left side (the chosen one of a list). 0.92.0: the kit's two sheets, the plain one and the chosen one.
	return piece("paper_on" if bar.a > 0.0 else "paper_card", 4, 3, 4, 4, mx + (3 if bar.a > 0.0 else 0), my, mx, my)

const SUNK_MAT := {"sunk_slot": Color("ecdcc0"), "sunk_slot_hover": Color("f8ecd4"), "sunk_slot_off": Color("f3e8cc"), "sunk_field": Color("fbf1df")}
static func sunk_box(body := PAPER_LO, edge := Color("bda375"), mx := 5, my := 5, ring := Color(0, 0, 0, 0)) -> StyleBoxTexture:
	## A hollow in the page: the edge, two rows of shade along its top and left, lighter along its foot. With ring, a brass rim inside it
	## (chosen). 0.92.0: dark bodies are the kit's dark well (on walnut plates and the HUD); light ones its slot, field or chosen slot.
	var nm := ""
	if body.get_luminance() < 0.3: nm = "sunk_well"
	elif ring.a > 0.0: nm = "sunk_field_on" if body.get_luminance() > 0.93 else "sunk_slot_on"
	else: nm = _near(body, SUNK_MAT)
	if nm == "": nm = "sunk_slot"
	return piece(nm, 4, 4, 4, 4, mx, my, mx, my)

static func leather_box(body := HEAD, mx := 8, my := 6, stitch := true) -> StyleBoxTexture:
	## A dark plate on the page: walnut leather with a lit top row, a dark foot, and a line of brass stitching just inside its edge.
	return piece("leather_head" if stitch else ("leather_tip" if body.get_luminance() < 0.11 else "leather_side"), 5, 5, 5, 5, mx, my, mx, my, true)

static func glass_box(mx := 6, my := 4) -> StyleBoxTexture:
	## The plates of the heads-up display: dark walnut you can half see through, a hard outline and a lit top row.
	return piece("glass", 4, 4, 4, 4, mx, my, mx, my)

static func shell_box(cover := "green") -> StyleBoxTexture:
	## The frame of a window. 1.7.0: a cloth-bound book: stitched boards in the window's own colour (see GameWindow.cover), brass caps on
	## the corners, and the page inside with the edges of the pages under it showing at the right and the foot.
	return piece("shell_" + cover, 16, 16, 16, 16, 10, 8, 13, 13, true)

static func band_box(cover := "green") -> StyleBoxTexture:
	## The head of a window: the cloth of its cover, with a gold rule where the page begins. It runs out over the page's edge line on three
	## sides, so cover and head are one piece.
	var sb := piece("band_" + cover, 0, 0, 0, 4, 6, 1, 3, 0); sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	sb.expand_margin_left = 3; sb.expand_margin_right = 5; sb.expand_margin_top = 2; return sb

static func pennant(col: String, state: String) -> StyleBoxTexture:
	## 1.7.0: a page of the hero's book: a strip of dyed cloth hung over the beam. The open page's hangs lower.
	var on := state == "pressed"; var sb := piece("pen_%s_%s" % [col, "on" if on else ("hover" if state == "hover" else "off")], 4, 3, 4, 7, 6, 4 if on else 2, 7, 8)
	sb.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE; return sb

static func hero_box() -> StyleBoxTexture:
	## The plate at the head of a page: walnut leather, so what stands on it reads first.
	return leather_box(HEAD, 8, 7)

static func tab_box(state: String) -> StyleBoxTexture:
	## A page's tab: a bookmark of parchment with its top corners bevelled. The open one is the page's own colour and has no foot, so it joins
	## the page under it; the others are a shade darker and stand back behind a dark line.
	return piece("tab_" + (state if state in ["normal", "hover", "pressed", "disabled"] else "normal"), 3, 3, 3, 1, 5, 2, 5, 2)

const CHIP_MAT := {"chip_slate": Color("4b2a1b"), "chip_good": Color("1e6334"), "chip_warn": Color("825106"), "chip_bad": Color("871d29")}
static func chip_box(col: Color) -> StyleBoxTexture:
	## A small status pill.
	var nm := _near(col, CHIP_MAT)
	if nm != "": return piece(nm, 3, 3, 3, 3, 5, 0, 5, 1)
	var k := "chip|" + col.to_html()
	var t := _img(k, 8, 10, func(im: Image, w: int, h: int):
		for y in h:
			for x in w:
				var c := col
				if x == 0 or y == 0 or x == w - 1 or y == h - 1: c = col.darkened(0.45)
				elif y == 1: c = col.lightened(0.25)
				im.set_pixel(x, y, Color(0, 0, 0, 0) if _corner(x, y, w, h) else snap(c)))
	return _nine(t, 3, 3, 3, 3, 5, 0, 5, 1)

const BAR_RED := Color("c32d3f")       # 0.92.0: the bars' fills, as the kit draws them (magic_red 1, magic_blue 1, brass 3, cloth_green 2, leaf 3, cloth_orange 2)
const BAR_BLUE := Color("3b73c4")
const BAR_WORK := Color("4e8a4c")
const BAR_METER := Color("4a9a3e")
const BAR_FOOD := Color("d8843c")
const BAR_MAT := {"bar_red": BAR_RED, "bar_blue": BAR_BLUE, "bar_brass": BRASS, "bar_green": BAR_WORK, "bar_meter": BAR_METER, "bar_food": BAR_FOOD}
static func bar_box(col: Color, track := false) -> StyleBoxTexture:
	## A bar: the sunk track it runs in, or the fill, lit along its top row and shaded along its foot.
	if track: return piece("track_dark" if col.get_luminance() < 0.3 else "track_paper", 2, 2, 2, 2, 1, 1, 1, 1)
	var nm := _near(col, BAR_MAT)
	if nm != "": return piece(nm, 2, 2, 2, 2, 0, 0, 0, 0)
	var k := "bar|%s" % col.to_html()
	var t := _img(k, 6, 6, func(im: Image, w: int, h: int):
		for y in h:
			for x in w: im.set_pixel(x, y, snap(col.lightened(0.38) if y == 0 else (col.darkened(0.28) if y == h - 1 else col))))
	return _nine(t, 2, 2, 2, 2, 0, 0, 0, 0)

static func knob(lit: bool) -> Texture2D:
	## A slider's handle: a small brass key with a lit top and a dark foot.
	return kit("knob_lit" if lit else "knob")

static func _btn(th: Theme, type: String, bg: Color, edge: Color, text: Color, mx: int, top: int, bot: int, off_bg := Color("d1c5ad"), off_text := Color("a58961")) -> void:
	## A button in five states: a pixel key with a lip under it. It lightens under the pointer and sinks on to its lip when pressed.
	for st in ["normal", "hover", "pressed", "focus"]: th.set_stylebox(st, type, key_box(bg, edge, "hover" if st == "focus" else st, mx, top, bot))
	th.set_stylebox("disabled", type, flat_key(off_bg, off_bg.darkened(0.18), mx, top, bot))
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color", "font_hover_pressed_color"]: th.set_color(c, type, text)
	th.set_color("font_disabled_color", type, off_text)

static var _caps: FontVariation
static func caps_font() -> Font:
	## The face for small-capital headings: the strong face, its letters spaced a pixel apart.
	if _caps == null: _caps = FontVariation.new(); _caps.base_font = DB.fonts["Jersey15-Regular"]; _caps.spacing_glyph = 1
	return _caps

const BODY := 14          # 0.90.0: the size of words on a page (was 16): calmer, and every page gets back a sixth of its room
const SMALL := 12

static func make_theme() -> Theme:
	var th := Theme.new()
	th.default_font = DB.fonts["Jersey10-Regular"]; th.default_font_size = BODY
	th.set_color("font_color", "Label", INK)
	th.set_constant("line_spacing", "Label", -2)
	for v in [["Light", CREAM], ["Soft", INK_SOFT], ["Gold", GOLD], ["Red", RED], ["Green", GREEN], ["Warn", Color("a65720")]]:
		th.set_type_variation(v[0], "Label"); th.set_color("font_color", v[0], v[1])
	th.set_type_variation("Strong", "Label"); th.set_font("font", "Strong", DB.fonts["Jersey15-Regular"]); th.set_color("font_color", "Strong", INK)                 # a name, a figure: the word in a row that matters
	th.set_type_variation("Brass", "Label"); th.set_font("font", "Brass", DB.fonts["Jersey15-Regular"]); th.set_color("font_color", "Brass", Color("8a560a"))                    # gold, on light paper: "Gold" is for dark wood, and its shadow made it muddy there
	th.set_type_variation("Caption", "Label"); th.set_font_size("font_size", "Caption", SMALL); th.set_color("font_color", "Caption", INK_SOFT)                              # small print under a figure
	th.set_type_variation("CaptionLight", "Label"); th.set_font_size("font_size", "CaptionLight", SMALL); th.set_color("font_color", "CaptionLight", DIM)                    # the same, on wood
	for v2 in [["Dim", DIM], ["LightWarn", Color("f0c187")], ["LightGood", Color("93ea9b")], ["LightBad", Color("fc8a7c")]]:
		th.set_type_variation(v2[0], "Label"); th.set_color("font_color", v2[0], v2[1])
	th.set_type_variation("LightStrong", "Label"); th.set_font("font", "LightStrong", DB.fonts["Jersey15-Regular"]); th.set_color("font_color", "LightStrong", CREAM)
	for tv in [["LightTitle", CREAM], ["BigLight", BRASS_HI], ["Title", INK], ["TitleLight", CREAM], ["BigWarn", RED], ["Big", Color("825106")]]:
		th.set_type_variation(tv[0], "Label"); th.set_font("font", tv[0], DB.fonts["Jersey15-Regular"]); th.set_font_size("font_size", tv[0], 19)      # 1.7.0: titles are set in the clear face of the cards, not the blocky one
		th.set_color("font_color", tv[0], tv[1])
	th.set_type_variation("Section", "Label"); th.set_font("font", "Section", caps_font()); th.set_font_size("font_size", "Section", 13); th.set_color("font_color", "Section", Color("825106"))      # the small heading over a group of things
	for sv in ["TitleLight", "LightTitle", "Light", "Gold", "BigLight"]:
		th.set_color("font_shadow_color", sv, SHADOW); th.set_constant("shadow_offset_x", sv, 1); th.set_constant("shadow_offset_y", sv, 1)
	# panels
	th.set_stylebox("panel", "PanelContainer", shell_box())
	th.set_type_variation("Dark", "PanelContainer"); th.set_stylebox("panel", "Dark", glass_box())      # the plates of the heads-up display
	th.set_type_variation("Inset", "PanelContainer"); th.set_stylebox("panel", "Inset", sunk_box())
	var slim := leather_box(HEAD, 8, 4); th.set_type_variation("HeroSlim", "PanelContainer"); th.set_stylebox("panel", "HeroSlim", slim)      # the same plate, as a heading
	th.set_type_variation("Hero", "PanelContainer"); th.set_stylebox("panel", "Hero", hero_box())                    # the dark plate at the head of a page
	th.set_type_variation("Well", "PanelContainer"); th.set_stylebox("panel", "Well", sunk_box(Color("1f150e"), NIGHT, 3, 3))      # a sunk slot on that plate: a picture, an icon
	th.set_type_variation("Side", "PanelContainer"); th.set_stylebox("panel", "Side", leather_box(Color("33231a"), 4, 4, false))
	th.set_type_variation("HeadTab", "Button")                                                                      # 0.77.0: a page, in a window's title band: the lit one joins the page below
	for st in ["normal", "hover", "pressed", "disabled"]: th.set_stylebox(st, "HeadTab", tab_box(st))
	th.set_stylebox("focus", "HeadTab", StyleBoxEmpty.new())
	th.set_color("font_color", "HeadTab", INK_SOFT); th.set_color("font_hover_color", "HeadTab", INK); th.set_color("font_pressed_color", "HeadTab", INK); th.set_color("font_hover_pressed_color", "HeadTab", INK); th.set_color("font_focus_color", "HeadTab", INK_SOFT)
	th.set_color("font_disabled_color", "HeadTab", Color("d8c08e")); th.set_font("font", "HeadTab", DB.fonts["Jersey15-Regular"])
	th.set_color("icon_normal_color", "HeadTab", Color(1, 1, 1, 0.78)); th.set_color("icon_pressed_color", "HeadTab", Color.WHITE); th.set_color("icon_hover_color", "HeadTab", Color.WHITE); th.set_color("icon_hover_pressed_color", "HeadTab", Color.WHITE)
	th.set_constant("h_separation", "HeadTab", 3)
	th.set_type_variation("Nav", "Button")                                                                          # one section of a menu, on a dark strip
	for st in [["normal", Color(0, 0, 0, 0)], ["hover", Color(1, 1, 1, 0.08)], ["pressed", PAPER], ["disabled", Color(0, 0, 0, 0)], ["focus", Color(0, 0, 0, 0)]]:
		var nb := box(st[1], Color(0, 0, 0, 0), 0, 6, 3); nb.border_color = BRASS; nb.border_width_left = 3 if st[0] == "pressed" else 0; nb.content_margin_left = 6; th.set_stylebox(st[0], "Nav", nb)
	th.set_color("font_color", "Nav", DIM); th.set_color("font_hover_color", "Nav", Color.WHITE); th.set_color("font_pressed_color", "Nav", INK); th.set_color("font_hover_pressed_color", "Nav", INK); th.set_color("font_focus_color", "Nav", DIM)
	th.set_type_variation("Head", "PanelContainer"); th.set_stylebox("panel", "Head", band_box())
	th.set_type_variation("Card", "PanelContainer"); th.set_stylebox("panel", "Card", paper_box())
	th.set_type_variation("CardOn", "PanelContainer"); th.set_stylebox("panel", "CardOn", paper_box(Color("fee0b8"), BRASS, 6, 5, BRASS))      # the chosen one of a list of cards
	var fs := box(PAPER_LO, Color(0, 0, 0, 0), 0, 7, 4); fs.border_color = LINE; fs.border_width_top = 1
	th.set_type_variation("Foot", "PanelContainer"); th.set_stylebox("panel", "Foot", fs)                                              # the action bar along the bottom of a window
	for cv in [["Chip", SLATE], ["ChipGood", Color("1e6334")], ["ChipWarn", Color("825106")], ["ChipBad", Color("871d29")], ["ChipGold", Color("8a6512")]]:
		th.set_type_variation(cv[0], "PanelContainer"); th.set_stylebox("panel", cv[0], chip_box(cv[1]))
	# buttons
	_btn(th, "Button", SLATE, NIGHT, CREAM, 8, 1, 2)
	th.set_color("font_hover_color", "Button", Color.WHITE)
	th.set_type_variation("GoldButton", "Button"); _btn(th, "GoldButton", GOLD, Color("603604"), INK, 9, 1, 2); th.set_font("font", "GoldButton", DB.fonts["Jersey15-Regular"])
	th.set_type_variation("Primary", "Button"); _btn(th, "Primary", GOLD, Color("603604"), INK, 14, 4, 5); th.set_font("font", "Primary", DB.fonts["Jersey15-Regular"])      # the one action a page is for, large
	th.set_type_variation("Ghost", "Button"); _btn(th, "Ghost", WOOD_HI, NIGHT, CREAM, 8, 0, 1, HEAD, Color("9b846f"))                                       # a quiet key on wood
	th.set_type_variation("Small", "Button"); _btn(th, "Small", PAPER, Color("81634c"), INK, 6, 0, 1, PAPER_LO, Color("bda375"))      # quiet tools on the page: move, turn, remove
	th.set_type_variation("CloseButton", "Button"); _btn(th, "CloseButton", RED, Color("56061c"), CREAM, 4, 0, 1)
	th.set_type_variation("Tab", "Button")
	for st in [["normal", Color(0, 0, 0, 0), DIM], ["hover", Color(1, 1, 1, 0.08), Color.WHITE], ["pressed", PAPER, INK], ["disabled", Color(0, 0, 0, 0), Color("9b846f")], ["focus", Color(0, 0, 0, 0), DIM]]:
		var sb := box(st[1], Color(0, 0, 0, 0), 0, 9, 2); sb.content_margin_bottom = 3; th.set_stylebox(st[0], "Tab", sb)
	th.set_color("font_color", "Tab", DIM); th.set_color("font_hover_color", "Tab", Color.WHITE); th.set_color("font_pressed_color", "Tab", INK); th.set_color("font_hover_pressed_color", "Tab", INK); th.set_color("font_focus_color", "Tab", DIM)
	th.set_type_variation("Pill", "Button")                                                                                            # a choice among a few, inside the page: filters, sub-tabs
	for st in [["normal", key_box(PAPER, Color("81634c"), "normal", 7, 0, 1)], ["hover", key_box(PAPER, Color("81634c"), "hover", 7, 0, 1)], ["pressed", piece("pill_on", 4, 4, 4, 5, 7, 1, 7, 2)], ["disabled", flat_key(PAPER_LO, LINE, 7, 0, 1)], ["focus", key_box(PAPER, Color("81634c"), "normal", 7, 0, 1)]]:
		th.set_stylebox(st[0], "Pill", st[1])
	th.set_color("font_color", "Pill", INK); th.set_color("font_hover_color", "Pill", INK); th.set_color("font_pressed_color", "Pill", CREAM); th.set_color("font_hover_pressed_color", "Pill", CREAM); th.set_color("font_focus_color", "Pill", INK)
	th.set_type_variation("Pocket", "Button")                                                                                          # 1.7.0: a pocket in the pack: a dark hollow behind a leather lip
	for st in [["normal", "normal"], ["hover", "hover"], ["pressed", "on"], ["disabled", "off"], ["focus", "normal"], ["hover_pressed", "on"]]: th.set_stylebox(st[0], "Pocket", piece("pocket_" + String(st[1]), 5, 5, 5, 5, 4, 4, 4, 4))
	for c in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]: th.set_color(c, "Pocket", CREAM)
	th.set_type_variation("Slot", "Button")
	for st in [["normal", sunk_box(PAPER_LO, Color("bda375"), 4, 4)], ["hover", sunk_box(Color("f8ecd4"), BRASS_LO, 4, 4)], ["pressed", sunk_box(Color("fee0b8"), BRASS_LO, 4, 4, BRASS)], ["disabled", sunk_box(PAPER, Color("b9a991"), 4, 4)], ["focus", sunk_box(PAPER_LO, Color("bda375"), 4, 4)]]:
		th.set_stylebox(st[0], "Slot", st[1])
	th.set_color("font_color", "Slot", INK); th.set_color("font_hover_color", "Slot", INK); th.set_color("font_pressed_color", "Slot", INK); th.set_color("font_focus_color", "Slot", INK); th.set_color("font_disabled_color", "Slot", INK_SOFT)
	# bars, fields, scrolling
	th.set_stylebox("background", "ProgressBar", bar_box(PAPER_LO, true)); th.set_stylebox("fill", "ProgressBar", bar_box(BAR_WORK))
	th.set_stylebox("normal", "LineEdit", sunk_box(PAPER_HI, Color("bda375"), 6, 2)); th.set_stylebox("focus", "LineEdit", sunk_box(PAPER_HI, BRASS_LO, 6, 2, BRASS)); th.set_color("font_color", "LineEdit", INK); th.set_color("caret_color", "LineEdit", INK)
	th.set_color("font_placeholder_color", "LineEdit", INK_SOFT)
	th.set_stylebox("panel", "TooltipPanel", leather_box(Color("2b1d14"), 7, 4, false)); th.set_color("font_color", "TooltipLabel", CREAM); th.set_font_size("font_size", "TooltipLabel", 13)
	var sbar := box(PAPER_LO, Color(0, 0, 0, 0), 0, 2, 2); var grab := box(Color("bda375"), Color("8e724d"), 1, 1, 1)
	th.set_stylebox("scroll", "VScrollBar", sbar); th.set_stylebox("grabber", "VScrollBar", grab); th.set_stylebox("grabber_highlight", "VScrollBar", box(Color("8e724d"), Color("6a4630"), 1, 1, 1)); th.set_stylebox("grabber_pressed", "VScrollBar", box(Color("6a4630"), Color("4b2a1b"), 1, 1, 1))
	th.set_stylebox("slider", "HSlider", bar_box(PAPER_LO, true)); th.set_stylebox("grabber_area", "HSlider", bar_box(BRASS)); th.set_stylebox("grabber_area_highlight", "HSlider", bar_box(BRASS))
	th.set_icon("grabber", "HSlider", knob(false)); th.set_icon("grabber_highlight", "HSlider", knob(true))
	th.set_constant("separation", "HBoxContainer", 4); th.set_constant("separation", "VBoxContainer", 4)
	th.set_constant("h_separation", "GridContainer", 4); th.set_constant("v_separation", "GridContainer", 4)
	th.set_stylebox("separator", "HSeparator", flat(LINE, 0)); th.set_constant("separation", "HSeparator", 6)
	var vs := StyleBoxLine.new(); vs.color = LINE; vs.vertical = true; vs.thickness = 1; th.set_stylebox("separator", "VSeparator", vs); th.set_constant("separation", "VSeparator", 12)
	th.set_color("font_color", "CheckBox", INK); th.set_color("font_hover_color", "CheckBox", INK); th.set_color("font_pressed_color", "CheckBox", INK); th.set_color("font_focus_color", "CheckBox", INK); th.set_color("font_hover_pressed_color", "CheckBox", INK)
	for st in ["normal", "hover", "pressed", "focus", "hover_pressed", "disabled"]: th.set_stylebox(st, "CheckBox", StyleBoxEmpty.new())
	th.set_icon("checked", "CheckBox", kit("check_on")); th.set_icon("unchecked", "CheckBox", kit("check_off"))      # 0.92.0: the kit's own checkbox
	return th

# ------------------------------------------------------------------ building blocks every window is laid out with
static func section(text: String, right: Control = null) -> HBoxContainer:
	## A small heading with a rule running out to the right of it; anything passed as `right` sits at the end of the rule.
	## 0.90.0: a brass lozenge, the words in spaced small capitals, a hairline.
	var h := hbox(5); var dia := Control.new(); dia.custom_minimum_size = Vector2(5, 9); dia.size_flags_vertical = Control.SIZE_SHRINK_CENTER; dia.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dia.draw.connect(func():
		dia.draw_rect(Rect2(2, 1, 1, 7), BRASS_LO); dia.draw_rect(Rect2(1, 2, 3, 5), BRASS_LO); dia.draw_rect(Rect2(0, 4, 5, 1), BRASS_LO)
		dia.draw_rect(Rect2(2, 2, 1, 5), BRASS); dia.draw_rect(Rect2(1, 4, 3, 1), BRASS); dia.draw_rect(Rect2(2, 3, 1, 1), BRASS_HI)); h.add_child(dia)
	var l := label(text, "Section"); l.uppercase = true; h.add_child(l)
	var rule := ColorRect.new(); rule.color = LINE; rule.custom_minimum_size = Vector2(8, 1); rule.size_flags_horizontal = Control.SIZE_EXPAND_FILL; rule.size_flags_vertical = Control.SIZE_SHRINK_CENTER; rule.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.add_child(rule)
	if right != null: h.add_child(right)
	return h

static func kv(key: String, value: String, variation := "") -> HBoxContainer:
	## One line of a list of facts: the name on the left, the figure hard against the right.
	var h := hbox(6); h.add_child(label(key, "Soft")); h.add_child(spacer()); h.add_child(label(value, variation)); return h

static func note(text: String, variation := "Soft") -> Label:
	## A wrapped line of explanation.
	return label(text, variation, true)

static var _smooth := {}
static func smooth(tex: Texture2D, k: int) -> Texture2D:
	## A small picture enlarged k times for a window, with its stair-stepped edges rounded off (the Scale2x and Scale3x rules) instead of every pixel becoming a square block.
	if k < 2 or tex == null: return tex
	var key := "%d:%d" % [tex.get_rid().get_id(), k]
	if tex is AtlasTexture: key = "%d:%s:%d" % [(tex as AtlasTexture).atlas.get_rid().get_id(), str((tex as AtlasTexture).region), k]
	if _smooth.has(key): return _smooth[key]
	var img: Image = (tex as AtlasTexture).atlas.get_image().get_region(Rect2i((tex as AtlasTexture).region)) if tex is AtlasTexture else tex.get_image()
	if img == null: return tex
	if img.is_compressed(): img.decompress()
	img.convert(Image.FORMAT_RGBA8)
	if k == 3: img = _scale3(img)
	else:
		img = _scale2(img)
		if k >= 4: img = _scale2(img)
	var out := ImageTexture.create_from_image(img); _smooth[key] = out; return out

static func _px(img: Image, x: int, y: int) -> Color:
	var c := img.get_pixel(clampi(x, 0, img.get_width() - 1), clampi(y, 0, img.get_height() - 1)); return c if c.a > 0.0 else Color(0, 0, 0, 0)

static func _scale2(img: Image) -> Image:
	var w := img.get_width(); var h := img.get_height(); var out := Image.create(w * 2, h * 2, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var p := _px(img, x, y); var a := _px(img, x, y - 1); var b := _px(img, x + 1, y); var c := _px(img, x - 1, y); var d := _px(img, x, y + 1)
			out.set_pixel(x * 2, y * 2, a if (c == a and c != d and a != b) else p); out.set_pixel(x * 2 + 1, y * 2, b if (a == b and a != c and b != d) else p)
			out.set_pixel(x * 2, y * 2 + 1, c if (d == c and d != b and c != a) else p); out.set_pixel(x * 2 + 1, y * 2 + 1, d if (b == d and b != a and d != c) else p)
	return out

static func _scale3(img: Image) -> Image:
	var w := img.get_width(); var h := img.get_height(); var out := Image.create(w * 3, h * 3, false, Image.FORMAT_RGBA8)
	for y in h:
		for x in w:
			var a := _px(img, x - 1, y - 1); var b := _px(img, x, y - 1); var c := _px(img, x + 1, y - 1); var d := _px(img, x - 1, y); var e := _px(img, x, y); var f := _px(img, x + 1, y)
			var g := _px(img, x - 1, y + 1); var hh := _px(img, x, y + 1); var i := _px(img, x + 1, y + 1)
			var db := d == b and d != hh and b != f; var bf := b == f and b != d and f != hh; var hd := hh == d and hh != f and d != b; var fh := f == hh and f != b and hh != d
			out.set_pixel(x * 3, y * 3, d if db else e); out.set_pixel(x * 3 + 1, y * 3, b if ((db and e != c) or (bf and e != a)) else e); out.set_pixel(x * 3 + 2, y * 3, f if bf else e)
			out.set_pixel(x * 3, y * 3 + 1, d if ((hd and e != a) or (db and e != g)) else e); out.set_pixel(x * 3 + 1, y * 3 + 1, e); out.set_pixel(x * 3 + 2, y * 3 + 1, f if ((bf and e != i) or (fh and e != c)) else e)
			out.set_pixel(x * 3, y * 3 + 2, d if hd else e); out.set_pixel(x * 3 + 1, y * 3 + 2, hh if ((fh and e != g) or (hd and e != i)) else e); out.set_pixel(x * 3 + 2, y * 3 + 2, f if fh else e)
	return out

static var _trims := {}
static func trimmed(tex: Texture2D) -> Texture2D:
	## 1.17.0: a picture without the empty space round it, so it can be shown as large as it will go (a small station stood tiny in a big dark box).
	if tex == null: return tex
	if _trims.has(tex): return _trims[tex]
	var out: Texture2D = tex; var img := tex.get_image()
	if img != null and not img.is_compressed():
		var r := img.get_used_rect()
		if r.size.x > 0 and r.size != img.get_size():
			var at := AtlasTexture.new()
			if tex is AtlasTexture: at.atlas = (tex as AtlasTexture).atlas; at.region = Rect2((tex as AtlasTexture).region.position + Vector2(r.position), r.size)
			else: at.atlas = tex; at.region = Rect2(r)
			out = at
	_trims[tex] = out; return out
static func picture(tex: Texture2D, box_size: Vector2, tint := Color.WHITE, flip := false) -> PanelContainer:
	## A thing's own picture, as large as whole pixels allow, centred on an inset plate. Enlarged pictures are smoothed (see smooth()), not blown up into blocks.
	tex = trimmed(tex)
	var pc := PanelContainer.new(); pc.theme_type_variation = "Inset"; pc.custom_minimum_size = box_size
	var k: float = clampf(floor(min((box_size.x - 8.0) / tex.get_width(), (box_size.y - 8.0) / tex.get_height())), 1.0, 4.0)
	var tr := TextureRect.new(); tr.texture = smooth(tex, int(k)); tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	tr.custom_minimum_size = Vector2(tex.get_width(), tex.get_height()) * k; tr.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; tr.size_flags_vertical = Control.SIZE_SHRINK_CENTER; tr.self_modulate = tint; tr.flip_h = flip; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	pc.add_child(tr); return pc

static func goods(items: Dictionary, show_have := false) -> HBoxContainer:
	## A row of materials with amounts: "2 fiber  1 ink". With show_have, each is red when you are short of it.
	var h := hbox(8)
	for k in items:
		var have: int = G.funds() if k == "gold" else G.count(k)
		var r := icon_label(k, "%s %s" % [Coin.s(items[k]) if k == "gold" else str(int(items[k])), "gold" if k == "gold" else Jobs.plural(String(DB.ITEMS[k][0]).to_lower(), int(items[k]))], "Red" if (show_have and have < int(items[k])) else "")
		r.tooltip_text = "You have %s" % Coin.s(have) if k == "gold" else ("%d in stock, %d in your bag" % [have, G.carried(k)] if G.carried(k) > 0 else "%d in stock" % have); r.mouse_filter = Control.MOUSE_FILTER_STOP; h.add_child(r)
	return h

static func label(text: String, variation := "", wrap := false) -> Label:
	var l := Label.new(); l.text = text
	if variation != "": l.theme_type_variation = variation
	if wrap:
		# 0.59.2: a wrapped label that has not been given its width yet asks for one line per character, hundreds of pixels tall, until its
		# column is laid out. That was enough to stretch a whole window for good when it was laid out again. It starts at a sensible width.
		l.size = Vector2(180, 0); l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l

static func button(text: String, cb: Callable, variation := "") -> Button:
	var b := TipButton.new(); b.text = text; b.focus_mode = Control.FOCUS_NONE
	if variation != "": b.theme_type_variation = variation
	b.pressed.connect(func(): Sfx.play("ui_click", 0.7); cb.call())
	b.mouse_entered.connect(func(): if not b.disabled and Time.get_ticks_msec() >= quiet_until: Sfx.play("ui_hover", 0.4))
	juice(b); return b

static func juice(b: Control) -> void:
	## A thing you can press answers the pointer: it lifts a touch as you come over it and dips as you press.
	var grow := func(to: float, secs: float) -> void:
		if not is_instance_valid(b) or not b.is_inside_tree(): return
		b.pivot_offset = b.size / 2.0; var tw := b.create_tween(); tw.tween_property(b, "scale", Vector2(to, to), secs).set_trans(Tween.TRANS_BACK if to >= 1.0 else Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	b.mouse_entered.connect(func():
		if b is BaseButton and b.disabled: return
		if Time.get_ticks_msec() < quiet_until: b.pivot_offset = b.size / 2.0; b.scale = Vector2(1.05, 1.05); return      # the window was just laid out again under the pointer: the button is simply as it was, lifted, without the bounce
		grow.call(1.05, 0.10))
	b.mouse_exited.connect(func(): grow.call(1.0, 0.12))
	if b is BaseButton:
		b.button_down.connect(func(): grow.call(0.95, 0.05))
		b.button_up.connect(func(): grow.call(1.05 if b.is_hovered() else 1.0, 0.12))

static func stat(value: String, caption: String, variation := "Big", small := "Caption") -> VBoxContainer:
	## A figure and what it counts: the figure large, the words small beneath it.
	var v := vbox(-3); v.alignment = BoxContainer.ALIGNMENT_CENTER; var a := label(value, variation); a.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(a)
	var c := label(caption, small); c.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; v.add_child(c); v.custom_minimum_size.x = 54; return v

static func page_head(title: String, about: String, stats: Array = []) -> PanelContainer:
	## The head of a page, on a dark plate: what it is, and the two or three figures that matter most, hard against the right.
	## 0.90.0: the line about it is shown only when it is short; anything longer is the plate's tooltip.
	var pc := PanelContainer.new(); pc.theme_type_variation = "HeroSlim"; var h := hbox(8); pc.add_child(h)
	var v := vbox(-3); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; v.alignment = BoxContainer.ALIGNMENT_CENTER; h.add_child(v)
	v.add_child(label(title, "LightTitle"))
	if about != "" and about.length() <= 48: var ab := label(about, "CaptionLight"); ab.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; ab.custom_minimum_size.x = 60; v.add_child(ab)
	elif about != "": pc.tooltip_text = about
	for sv in stats:
		var sep := ColorRect.new(); sep.color = Color("6b4a30"); sep.custom_minimum_size = Vector2(1, 22); sep.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(sep); h.add_child(stat(str(sv[0]), String(sv[1]), "BigLight", "CaptionLight"))
	return pc

static func figures(stats: Array) -> HBoxContainer:
	## 0.90.0: a page's few key figures as a quiet line: "20 cards  ·  786 worth". [[figure, what it counts, tooltip?], ...]
	var h := hbox(10); h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	for sv in stats:
		var r := hbox(3); var a := label(str(sv[0]), "Strong"); r.add_child(a); var c := label(String(sv[1]), "Caption"); c.size_flags_vertical = Control.SIZE_SHRINK_END; r.add_child(c)
		if sv.size() > 2: r.tooltip_text = String(sv[2]); r.mouse_filter = Control.MOUSE_FILTER_STOP
		h.add_child(r)
	return h

static func chip(text: String, kind := "") -> PanelContainer:
	## A small status pill: "Staffed", "No staff", "Level 2".
	var pc := PanelContainer.new(); pc.theme_type_variation = "Chip" + kind; pc.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := Label.new(); l.text = text; l.add_theme_color_override("font_color", CREAM); l.add_theme_font_size_override("font_size", 13); pc.add_child(l); return pc

static func card(sep := 3) -> Array:
	## A pale card that groups related things. Returns [the card, the box to fill].
	var pc := PanelContainer.new(); pc.theme_type_variation = "Card"; var v := vbox(sep); pc.add_child(v); return [pc, v]

static func swatch(col: Color, on: bool, cb: Callable) -> Button:
	## A square of colour to click.
	var bt := Button.new(); bt.custom_minimum_size = Vector2(15, 15); bt.focus_mode = Control.FOCUS_NONE; bt.pressed.connect(cb)
	for st in ["normal", "hover", "pressed", "focus", "disabled"]:
		var sb := StyleBoxFlat.new(); sb.bg_color = col; sb.set_border_width_all(2 if on or st == "hover" else 1); sb.border_color = GOLD if on else (NIGHT if st != "hover" else BRASS_LO); bt.add_theme_stylebox_override(st, sb)
	return bt

static func big_icon(id: String, px := 32, dim := false) -> TextureRect:
	## An icon shown large: gear in a slot, a weapon in a list. 0.92.0: at 24 px and up, the icon as drawn at 24 px (art92_uiart_icons24.py),
	## shown 1:1 in the middle of its box; never an enlarged 16 px one (that drew it at one and a half pixels to the pixel).
	var big: Texture2D = DB.icon24(id) if px >= 24 else null
	var t := TextureRect.new(); t.texture = big if big != null else DB.icon(id); t.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	t.custom_minimum_size = Vector2(px, px); t.size_flags_vertical = Control.SIZE_SHRINK_CENTER; t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if dim: t.modulate = Color(1, 1, 1, 0.3)
	return t

static func spills(root: Node, slack := 1.0) -> Array:
	## For the tests: every piece of text that runs outside the button or panel it sits in, as "text (how far)". A window can fit the screen and still have this wrong.
	## One line of text is judged by where its letters are (from the top of a capital to the baseline, or to the bottom of a tail), not by the box the label is given.
	var out := []
	if root == null: return out
	for l in root.find_children("*", "Label", true, false):
		if not (l as Label).is_visible_in_tree() or String(l.text).strip_edges() == "": continue
		var a: Node = l.get_parent(); var scrolled := false
		while a != null and a != root and not (a is Button or a is PanelContainer):
			if a is ScrollContainer: scrolled = true
			a = a.get_parent()
		if a == null or not (a is Button or a is PanelContainer) or scrolled: continue
		var lr: Rect2 = l.get_global_rect(); var ar: Rect2 = (a as Control).get_global_rect(); var wraps: bool = l.autowrap_mode != TextServer.AUTOWRAP_OFF
		var top: float = lr.position.y; var bottom: float = lr.end.y
		if not wraps and not String(l.text).contains("\n"):
			var f: Font = l.get_theme_font("font"); var fs: int = l.get_theme_font_size("font_size"); var asc: float = f.get_ascent(fs); var desc: float = f.get_descent(fs); var lh: float = asc + desc
			var base: float = lr.position.y + asc + (0.0 if l.vertical_alignment == VERTICAL_ALIGNMENT_TOP else ((lr.size.y - lh) * (0.5 if l.vertical_alignment == VERTICAL_ALIGNMENT_CENTER else 1.0)))
			var tails := false
			for ch in "gjpqy,;": tails = tails or String(l.text).contains(ch)
			top = base - asc * 0.72; bottom = base + (desc * 0.6 if tails else 0.0)
		var over: float = maxf(maxf(bottom - ar.end.y, ar.position.y - top), 0.0 if (l.clip_text or wraps) else maxf(lr.end.x - ar.end.x, ar.position.x - lr.position.x))
		if over > slack and over < 160.0: out.append("%s (%.0f px)" % [String(l.text).substr(0, 28), over])      # far more than that is a paragraph that has not been laid out yet
	for c in cuts(root): out.append(c)
	return out

static func cuts(root: Node) -> Array:
	## For the tests: every label or button whose words are cut short because they do not fit, as "CUT text (how many px short)". A tooltip with the rest is no excuse.
	var out := []
	if root == null: return out
	for n in root.find_children("*", "Control", true, false):
		if not (n is Label or n is Button) or not (n as Control).is_visible_in_tree() or not bool(n.get("clip_text")): continue
		var words := String(n.get("text"))
		if words.strip_edges() == "" or (n is Label and (n as Label).autowrap_mode != TextServer.AUTOWRAP_OFF): continue
		var f: Font = (n as Control).get_theme_font("font"); var fs: int = (n as Control).get_theme_font_size("font_size"); var room: float = (n as Control).size.x
		if n is Button:
			var sb: StyleBox = (n as Button).get_theme_stylebox("normal"); room -= sb.get_margin(SIDE_LEFT) + sb.get_margin(SIDE_RIGHT)
			if (n as Button).icon != null: room -= float((n as Button).icon.get_width()) + 2.0
		var need: float = 0.0
		for ln in words.split("\n"): need = maxf(need, f.get_string_size(ln, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x)
		if need > room + 1.0 and room > 4.0: out.append("CUT %s (%.0f px short)" % [words.substr(0, 28), need - room])
	return out

static func icon_rect(id: String) -> TextureRect:
	var t := TextureRect.new(); t.texture = DB.icon(id); t.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED; t.custom_minimum_size = Vector2(16, 16); t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t

static func icon_label(id: String, text: String, variation := "") -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_child(icon_rect(id)); h.add_child(label(text, variation)); h.add_theme_constant_override("separation", 2); return h

static func cost_row(cost: Dictionary, own := false) -> HBoxContainer:
	## What something costs, each figure red when there is not enough. The shop pays from its stock; with own, what you carry counts too (your own gear).
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", 6)
	for k in cost:
		var have: int = G.funds() if k == "gold" else (G.have(k) if own else G.count(k))
		var r := icon_label(k, Coin.s(cost[k]) if k == "gold" else str(int(cost[k])), "" if have >= cost[k] else "Red")
		r.tooltip_text = "Gold (you have %s)" % Coin.s(have) if k == "gold" else ("%s (%d in stock, %d in your bag)" % [DB.ITEMS[k][0], G.count(k), G.carried(k)] if (own or G.carried(k) > 0) else "%s (%d in stock)" % [DB.ITEMS[k][0], have]); r.mouse_filter = Control.MOUSE_FILTER_STOP
		h.add_child(r)
	if cost.is_empty(): h.add_child(label("Free", "Soft"))
	return h

static func vbox(sep := 3) -> VBoxContainer:
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", sep); return v
static func hbox(sep := 4) -> HBoxContainer:
	var h := HBoxContainer.new(); h.add_theme_constant_override("separation", sep); return h
static func spacer(w := 0, h := 0) -> Control:
	var c := Control.new(); c.custom_minimum_size = Vector2(w, h)
	if w == 0 and h == 0: c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE; return c
static func scroll(child: Control, min_size: Vector2) -> ScrollContainer:
	var s := ScrollContainer.new(); s.custom_minimum_size = min_size; s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.add_child(child); return s
static func fill(child: Control, min_h := 40) -> ScrollContainer:
	## A scrolling list that takes whatever height its column has left, so a long list never pushes a window off the screen.
	var s := ScrollContainer.new(); s.custom_minimum_size = Vector2(0, min_h); s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; s.size_flags_vertical = Control.SIZE_EXPAND_FILL; s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	child.size_flags_horizontal = Control.SIZE_EXPAND_FILL; s.add_child(child); return s
static func clear(n: Node) -> void:
	for c in n.get_children(): n.remove_child(c); c.queue_free()
static func bar(fill: String, w: int, h := 10) -> ProgressBar:
	## A bar: green for work in hand, brass for experience and rank, red for health, blue for mana. 0.90.0: all drawn in the one hand.
	var p := ProgressBar.new(); p.show_percentage = false; p.custom_minimum_size = Vector2(w, h); p.max_value = 1.0; p.step = 0.0
	var col: Color = {"bar_xp": BRASS, "bar_hp": BAR_RED, "bar_mana": BAR_BLUE}.get(fill, Color(0, 0, 0, 0))
	if col.a > 0.0: p.add_theme_stylebox_override("fill", bar_box(col))
	return p

# ------------------------------------------------------------------ the dark plate at the head of a page, and what stands on it
static func hero(sep := 10) -> Array:
	## The plate. Returns [the plate, the row to fill].
	var pc := PanelContainer.new(); pc.theme_type_variation = "Hero"; var h := hbox(sep); pc.add_child(h); return [pc, h]

static func well(tex: Texture2D, box_size: Vector2, tint := Color.WHITE) -> PanelContainer:
	## A thing's own picture in a sunk slot on the plate, as large as whole pixels allow.
	var pc := picture(tex, box_size, tint); pc.theme_type_variation = "Well"; return pc

static func tile(id: String, figure: String, caption := "", bad := false, tip := "") -> HBoxContainer:
	## One thing in a line of work: its icon in a slot, how many of it, and what it is called underneath.
	var h := hbox(5); var slot := PanelContainer.new(); slot.theme_type_variation = "Well"; slot.custom_minimum_size = Vector2(26, 26); slot.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var ic := icon_rect(id); ic.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER; slot.add_child(ic); h.add_child(slot)
	var v := vbox(-4); v.alignment = BoxContainer.ALIGNMENT_CENTER; v.add_child(label(figure, "LightBad" if bad else "LightStrong"))
	if caption != "": v.add_child(label(caption, "CaptionLight"))
	h.add_child(v)
	if tip != "": h.tooltip_text = tip; h.mouse_filter = Control.MOUSE_FILTER_STOP
	return h

static func arrow(col := BRASS) -> Control:
	## This becomes that.
	var a := Control.new(); a.custom_minimum_size = Vector2(18, 12); a.size_flags_vertical = Control.SIZE_SHRINK_CENTER; a.mouse_filter = Control.MOUSE_FILTER_IGNORE
	a.draw.connect(func(): a.draw_rect(Rect2(1, 5, 10, 2), col); a.draw_colored_polygon(PackedVector2Array([Vector2(10, 1), Vector2(17, 6), Vector2(10, 11)]), col)); return a

static func status(text: String, kind := "good") -> HBoxContainer:
	## How things stand, in a word or a line, behind a lamp: green for at work, amber for held up, red for stopped, grey for off.
	var ramp: Array = {"good": [Color("107148"), Color("27a461"), Color("68dc88"), Color("bdfab7")], "warn": [Color("8c6613"), Color("c59503"), Color("ffd04a"), Color("fff2dc")],
		"bad": [Color("8b0a2b"), Color("c32d3f"), Color("ff5a5a"), Color("feb0a0")], "off": [Color("33313c"), Color("4d4b56"), Color("6a6873"), Color("adabb4")]}.get(kind, [Color("107148"), Color("27a461"), Color("68dc88"), Color("bdfab7")])
	var h := hbox(5); var lamp := Control.new(); lamp.custom_minimum_size = Vector2(8, 8); lamp.size_flags_vertical = Control.SIZE_SHRINK_CENTER; lamp.mouse_filter = Control.MOUSE_FILTER_IGNORE
	lamp.draw.connect(func() -> void:                                   # 0.92.0: a round lamp on whole pixels, lit from the top left (it was three soft circles)
		for row in [[2, 0, 4, 0], [1, 1, 6, 0], [0, 2, 8, 0], [0, 3, 8, 0], [0, 4, 8, 0], [0, 5, 8, 0], [1, 6, 6, 0], [2, 7, 4, 0]]: lamp.draw_rect(Rect2(row[0], row[1], row[2], 1), ramp[0])
		for row in [[2, 1, 4], [1, 2, 6], [1, 3, 6], [1, 4, 6], [1, 5, 6], [2, 6, 4]]: lamp.draw_rect(Rect2(row[0], row[1], row[2], 1), ramp[1])
		for row in [[2, 2, 3], [2, 3, 4], [3, 4, 3]]: lamp.draw_rect(Rect2(row[0], row[1], row[2], 1), ramp[2])
		lamp.draw_rect(Rect2(2, 2, 2, 1), ramp[3])); h.add_child(lamp)
	var l := label(text, {"good": "LightGood", "warn": "LightWarn", "bad": "LightBad", "off": "Dim"}.get(kind, "Light")); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.custom_minimum_size.x = 60; h.add_child(l)      # a long line goes onto a second one: it is never cut short
	return h

static func meter(w: int, h := 8) -> ProgressBar:
	## A bar of work in hand, for the dark plate.
	var p := ProgressBar.new(); p.show_percentage = false; p.custom_minimum_size = Vector2(w, h); p.max_value = 1.0; p.step = 0.0
	p.add_theme_stylebox_override("background", bar_box(WOOD_LO, true)); p.add_theme_stylebox_override("fill", bar_box(BAR_METER)); return p

static func pips(n: int, of: int, tip := "") -> Control:
	## So many out of so many, as a row of studs: which model of five, which rank of three.
	var c := Control.new(); c.custom_minimum_size = Vector2(of * 8 - 2, 7); c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	c.draw.connect(func():
		for i in of: c.draw_rect(Rect2(i * 8, 0, 6, 7), BRASS_LO if i < n else Color("bda375")); c.draw_rect(Rect2(i * 8 + 1, 1, 4, 5), BRASS if i < n else PAPER_LO); c.draw_rect(Rect2(i * 8 + 1, 1, 4, 1), BRASS_HI if i < n else PAPER_HI))
	if tip != "": c.tooltip_text = tip; c.mouse_filter = Control.MOUSE_FILTER_STOP
	else: c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c
