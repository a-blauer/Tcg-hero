class_name LookEditor
extends HBoxContainer
## The character creator: the hero on the left, walking on the spot and turning when asked; on the right three pages of choices.
## 0.92.11: Body (build, skin, the eyes' shape and color, marks on the face), Hair (24 styles and 8 beards, each a picture of the hero
## wearing it, in the hero's own colors) and Clothes (outfit, nine hats, eyewear, and the color of every part). Read `look` when done.
signal changed
var look := {}
var fig: Node2D
var stage: Control
var face := 1                   # 0 side, 1 front, 2 back
var t := 0.0
var walking := true
var rows: VBoxContainer
var page := "body"              # which page of choices is open: "body", "hair" or "clothes"
var tall := false               # 1.18.0: the mirror has more room than the title: a larger hero, and more of the choices at once
const PAGES := {"body": "Body", "hair": "Hair", "clothes": "Clothes"}
const HEAD := Rect2(5, 40, 22, 22)        # the head and what is on it, in the first frame facing us (row 1 of a sheet)
const CHIN := Rect2(7, 46, 18, 18)        # the lower face, for beards
const EYES := Rect2(9, 50, 14, 9)         # the eyes and cheeks (1.1.2: the eyes sit a row higher)
const WHOLE := Rect2(4, 44, 24, 36)       # the whole figure, for the outfits
var _mat: ShaderMaterial
var _scroll := {}               # how far down each page was scrolled, kept when a choice rebuilds it

func _init(start := {}) -> void:
	look = Looks.fix(start); add_theme_constant_override("separation", 8)

func _ready() -> void:
	## Left: the hero on a dark plate, with the buttons that turn them and pick a random look. Right: the pages of choices.
	var hp := PanelContainer.new(); hp.theme_type_variation = "Hero"; add_child(hp); var left := UIKit.vbox(4); hp.add_child(left)
	var frame := PanelContainer.new(); frame.theme_type_variation = "Well"; frame.custom_minimum_size = Vector2(112, 194 if tall else 138); left.add_child(frame)
	stage = Control.new(); stage.custom_minimum_size = Vector2(104, 186 if tall else 130); stage.clip_contents = true; frame.add_child(stage)
	stage.draw.connect(func():                                          # 0.92.0: a corner of the shop on whole pixels in palette steps: plaster, a rail, planks, and a contact shadow
		var sw: float = stage.size.x; var sh: float = stage.size.y; var fy: float = sh - 26.0
		stage.draw_rect(Rect2(0, 0, sw, fy), Color("ecdcc0")); stage.draw_rect(Rect2(0, 0, sw, 2), Color("d1c5ad"))
		stage.draw_rect(Rect2(0, fy - 22, sw, 22), Color("a87a4c")); stage.draw_rect(Rect2(0, fy - 22, sw, 1), Color("cfb490")); stage.draw_rect(Rect2(0, fy - 24, sw, 2), Color("693e1f"))
		for x in range(6, int(sw), 14): stage.draw_rect(Rect2(x, fy - 21, 1, 21), Color("875933"))
		stage.draw_rect(Rect2(0, fy, sw, 26), Color("b99669")); stage.draw_rect(Rect2(0, fy, sw, 1), Color("cfb490"))
		for k in 3: stage.draw_rect(Rect2(0, fy + 7 + k * 7, sw, 1), Color("875933"))
		for k in 4: stage.draw_rect(Rect2(10 + k * 27 + (k % 2) * 9, fy + 1 + (k % 3) * 7, 1, 6), Color("875933"))
		var col := Color(0.102, 0.078, 0.141, 0.36); var cx := roundf(sw / 2.0); var cy := sh - 17.0
		for r in 10:
			var kk := 1.0 - pow((r + 0.5 - 5.0) / 5.0, 2.0); var hw := roundf(27.0 * sqrt(maxf(kk, 0.0)))
			if hw > 0.0: stage.draw_rect(Rect2(cx - hw, cy - 5.0 + r, hw * 2.0, 1), col))
	var tools := UIKit.hbox(3); left.add_child(tools)
	var tb := UIKit.button("Turn", func(): face = [1, 0, 2][([1, 0, 2].find(face) + 1) % 3]; Sfx.play("ui_click"), "Ghost"); tb.tooltip_text = "Turn your character around."; tb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tools.add_child(tb)
	var wb := UIKit.button("Stand", func(): walking = not walking, "Ghost"); wb.size_flags_horizontal = Control.SIZE_EXPAND_FILL; tools.add_child(wb); wb.pressed.connect(func(): wb.text = "Stand" if walking else "Walk")
	var rb := UIKit.button("Randomize", func(): look = Looks.random(); _rebuild(); changed.emit(); Sfx.play("ui_click"), "Ghost"); rb.tooltip_text = "Pick a random look."; left.add_child(rb)
	rows = UIKit.vbox(2); rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL; add_child(rows)
	_rebuild()

func _line(into: VBoxContainer, name: String, sep: int, chosen := "") -> HFlowContainer:
	## A row: its name on the left (and, under it, what is chosen, where the choices are pictures), the choices flowing on the right.
	var line := UIKit.hbox(4); into.add_child(line); var lab := UIKit.label(name, "Soft"); lab.custom_minimum_size.x = 58; lab.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	if chosen == "": line.add_child(lab)
	else:
		var lv := UIKit.vbox(-3); lv.custom_minimum_size.x = 58; lv.size_flags_vertical = Control.SIZE_SHRINK_BEGIN; line.add_child(lv); lv.add_child(lab)
		var ch := UIKit.label(chosen, "Caption"); ch.name = "chosen"; ch.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; ch.custom_minimum_size.x = 58; lv.add_child(ch)
	var flow := HFlowContainer.new(); flow.size_flags_horizontal = Control.SIZE_EXPAND_FILL; flow.add_theme_constant_override("h_separation", sep); flow.add_theme_constant_override("v_separation", sep); line.add_child(flow); return flow

func _choose(part: String, v) -> void:
	look[part] = v; _rebuild(); changed.emit(); Sfx.play("ui_click")

func _pills(into: VBoxContainer, title: String, part: String, list: Array, names: Dictionary) -> void:
	var flow := _line(into, title, 2)
	for v in list:
		var b := UIKit.button(String(names.get(v, v)), func(): _choose(part, v), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(String(look[part]) == String(v)); b.name = "%s_%s" % [part, v]; flow.add_child(b)

func _swatches(into: VBoxContainer, part: String) -> void:
	var flow := _line(into, String(Looks.OUTFIT_NAMES.get(String(look.outfit), "Vest")) if part == "coat" else String(Looks.PART_NAMES[part]), 1)
	for hexc in Looks.d().swatch[Looks.GROUP[part]]:
		var sw := UIKit.swatch(Looks.swatch_color(String(hexc)), String(look[part]) == String(hexc), func(): _choose(part, String(hexc))); sw.custom_minimum_size = Vector2(13, 13); flow.add_child(sw)      # 0.92.0: a palette ramp's light middle tone

func _tile(part: String, v: String, names: Dictionary, crop: Rect2, sc: int) -> Button:
	## 0.92.11: a choice shown as a picture: the hero's head (or chin, or eyes) wearing it, in the hero's own colors.
	var lk := look.duplicate(); lk[part] = v
	if part != "hat" and part != "outfit": lk.hat = "none"            # each picture shows the one thing it offers: no hat over a hairstyle, no glasses over the eyes
	if part != "eyewear": lk.eyewear = "none"
	var b := Button.new(); b.toggle_mode = true; b.theme_type_variation = "Pill"; b.focus_mode = Control.FOCUS_NONE; b.name = "%s_%s" % [part, v]; b.tooltip_text = String(names.get(v, v))
	b.custom_minimum_size = crop.size * sc + Vector2(6, 6); b.set_pressed_no_signal(String(look[part]) == v)
	b.pressed.connect(func(): _choose(part, v)); UIKit.juice(b)
	var pic := Control.new(); pic.material = _mat; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE; pic.position = Vector2(3, 3); pic.size = crop.size * sc; b.add_child(pic)
	for path in Looks.layers(lk, [0, 0, 0], part == "outfit"):
		var at := AtlasTexture.new(); at.atlas = DB.t(path); at.region = crop
		var tr := TextureRect.new(); tr.texture = at; tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; tr.stretch_mode = TextureRect.STRETCH_SCALE; tr.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		tr.size = crop.size * sc; tr.use_parent_material = true; tr.mouse_filter = Control.MOUSE_FILTER_IGNORE; pic.add_child(tr)
	return b

func _tiles(into: VBoxContainer, part: String, list: Array, names: Dictionary, crop: Rect2, sc: int, title: String) -> void:
	var flow := _line(into, title, 2, String(names.get(String(look[part]), look[part])))
	for v in list: flow.add_child(_tile(part, String(v), names, crop, sc))

func _rebuild() -> void:
	if fig != null: fig.queue_free()
	fig = Looks.figure(look, [0, 0, 0], true); fig.scale = Vector2(4, 4) if tall else Vector2(3, 3); fig.position = Vector2(52, 168 if tall else 112); stage.add_child(fig)
	_mat = Looks.material(look)
	UIKit.clear(rows)
	var tabs := UIKit.hbox(3); rows.add_child(tabs)                   # three pages, so that every choice has room: the person, their hair, and what they wear
	for pg in PAGES:
		var tb2 := UIKit.button(String(PAGES[pg]), func(): page = pg; _rebuild(); Sfx.play("ui_click"), "Pill"); tb2.toggle_mode = true; tb2.set_pressed_no_signal(page == pg); tb2.custom_minimum_size.x = 76; tb2.name = "page_" + pg; tabs.add_child(tb2)
	# 1.1.2: the choices scroll inside a box of a fixed height, so a long page (every color of every part) can never push the window off the screen
	var one_card := UIKit.card(3); rows.add_child(one_card[0]); (one_card[0] as Control).custom_minimum_size.y = 236 if tall else 214
	var sc := ScrollContainer.new(); sc.name = "choices"; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sc.custom_minimum_size = Vector2(0, 226 if tall else 204); sc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.size_flags_vertical = Control.SIZE_EXPAND_FILL
	(one_card[1] as VBoxContainer).add_child(sc); var bc := UIKit.vbox(2); bc.size_flags_horizontal = Control.SIZE_EXPAND_FILL; sc.add_child(bc)
	sc.ready.connect(func(): sc.scroll_vertical = _scroll.get(page, 0)); sc.get_v_scroll_bar().value_changed.connect(func(v): _scroll[page] = int(v))
	match page:
		"body":
			_pills(bc, "Build", "build", ["a", "b"], Looks.BUILD_NAMES)
			_swatches(bc, "skin")
			_tiles(bc, "eyes", Looks.d().get("eyes", ["round"]), Looks.EYES_NAMES, EYES, 2, "Eye shape")
			_swatches(bc, "eye")
			_tiles(bc, "marks", Looks.d().get("marks", ["rosy"]), Looks.MARK_NAMES, EYES, 2, "Face"); _all_round(bc)
		"hair":
			_tiles(bc, "hair", Looks.d().hairs, Looks.HAIR_NAMES, HEAD, 1, "Style")
			_swatches(bc, "hair_col")
			_tiles(bc, "beard", Looks.d().beards, Looks.BEARD_NAMES, CHIN, 1, "Beard")
			if tall: _all_round(bc)
		"clothes":
			_tiles(bc, "outfit", Looks.d().get("outfits", ["vest"]), Looks.OUTFIT_NAMES, WHOLE, 1, "Outfit")      # 1.1.2: each outfit shown on the hero
			_tiles(bc, "hat", Looks.d().get("hats", ["none"]), Looks.HAT_NAMES, HEAD, 1, "Hat")
			_tiles(bc, "eyewear", Looks.d().get("eyewear", ["none"]), Looks.EYEWEAR_NAMES, EYES, 2, "Eyewear")
			for part in ["shirt", "coat", "legs", "boot", "scarf", "belt", "hat_col"]:
				if part == "hat_col" and String(look.hat) == "none": continue
				if part == "scarf" and String(look.outfit) in Looks.NO_SCARF: continue
				if part == "legs" and String(look.outfit) in ["robe", "dress"]: continue      # nothing of them shows
				_swatches(bc, part)

func _all_round(into: VBoxContainer) -> void:
	## 1.18.0: under the short pages: the hero from all four sides at once, along a shelf.
	var sheet: Texture2D = Looks.baked(look, [0, 0, 0]); var c := Control.new(); c.name = "AllRound"; c.custom_minimum_size = Vector2(300, 86); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; into.add_child(c); var four: Array = []
	var mid := func(k: int) -> float: return roundf(c.size.x * (k * 2 + 1) / 8.0)
	for k in 4:
		var a := AtlasTexture.new(); a.atlas = sheet; a.region = Rect2(0, [40, 0, 80, 0][k], 32, 40); var r := TextureRect.new(); r.texture = a; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.flip_h = k == 3; r.size = Vector2(64, 80); c.add_child(r); four.append(r)
	var place := func() -> void:
		for k in 4: four[k].position = Vector2(float(mid.call(k)) - 32.0, -2.0)
	c.resized.connect(place); place.call()
	c.draw.connect(func():
		var w := c.size.x - 4.0; c.draw_rect(Rect2(2, 76, w, 8), UIKit.NIGHT); c.draw_rect(Rect2(3, 77, w - 2.0, 6), Color("a87a4c")); c.draw_rect(Rect2(3, 77, w - 2.0, 1), Color("cfb490"))
		for k in 4: c.draw_rect(Rect2(float(mid.call(k)) - 18.0, 75, 36, 2), Color(0.1, 0.05, 0.1, 0.30)))

func _process(dt: float) -> void:
	t += dt
	if fig == null: return
	var fr := (2 + int(t * 9.0) % 6) if walking else int(t * 2.0) % 2
	Looks.pose(fig, fr + 17 * face); stage.queue_redraw()
