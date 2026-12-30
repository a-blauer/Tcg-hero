class_name LookEditor
extends Control
## The character creator: a page of its own size, for the start of a game, for joining a friend's, and for the mirror upstairs. Read `look` when done.
## 1.27.0: done over. The hero looks out of a mirror, large, as everybody in town is seen up close (HeroBust), and walks on the rug under it as they will be seen in
## the game. On the paper beside it, five pages of choices, each choice a picture of this hero with it: body (build, skin, the shape of the face, ears, marks), face
## (eyes, brows, nose, mouth), hair (32 styles, beards), clothes (outfits, hats, what is worn on the face) and colors. Painted page: art_src/art390_mirror.py.
signal changed
const SIZE := Vector2(609, 278)
const GLASS := Rect2(17, 13, 168, 176)  # the glass of the mirror on the painted page
const PAPER := Rect2(206, 27, 396, 244)
const PAGES := {"body": "Body", "face": "Face", "hair": "Hair", "clothes": "Clothes", "colors": "Colors"}
const WHOLE := Rect2(4, 43, 24, 37)     # the whole small figure, for the outfits
const KEYS := {"shirt": "Shirt", "coat": "", "scarf": "Scarf", "legs": "Pants", "boot": "Boots", "belt": "Belt", "trim": "Metal", "hat_col": "Hat"}
var look := {}
var fig: Node2D
var stage: Control
var bust: Bust
const WAYS := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(1, -1), Vector2(0, -1), Vector2(-1, -1), Vector2(-1, 0), Vector2(-1, 1)]
var face := 0                           # 1.29.0: which of the eight ways the small figure faces, from the front round to its left
const USUAL := {"a": {"hair": "short", "beard": "none"}, "b": {"hair": "long", "beard": "none"}}
var own_hair := false                   # they have picked a hairstyle: it stays, whichever build they try
var was := {}                           # the hair and the beard each build had when they went to look at the other
var t := 0.0
var sheet: Control                      # the choices of the page that is open
var page := "body"
var _mat: ShaderMaterial
var _scroll := {}                       # how far down each page was scrolled, kept when a choice lays it out again
var _tabs: Control

func _init(start := {}) -> void:
	look = Looks.fix(start); custom_minimum_size = SIZE; size = SIZE; clip_contents = true; name = "LookEditor"

func _ready() -> void:
	var bg := TextureRect.new(); bg.texture = DB.t("ui/desk_mirror"); bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; bg.mouse_filter = Control.MOUSE_FILTER_IGNORE; bg.name = "Scene"; add_child(bg)
	bust = Bust.new(); Desk.put(self, bust, GLASS.position, GLASS.size)
	stage = Control.new(); stage.clip_contents = true; stage.mouse_filter = Control.MOUSE_FILTER_IGNORE; Desk.put(self, stage, Vector2(61, 192), Vector2(80, 84))
	var tb := Desk.key(self, "Turn", func(): face = (face + 1) % WAYS.size(); t = 0.0, Vector2(8, 236), Vector2(50, 0), "Ghost", "", "Turn your hero around."); tb.name = "Turn"
	var rb := Desk.key(self, "Random", func(): look = Looks.random(null, String(look.build)); own_hair = false; was.clear(); _rebuild(); changed.emit(), Vector2(143, 236), Vector2(54, 0), "Ghost", "", "Someone new, with the same build."); rb.name = "Random"
	_tabs = Control.new(); Desk.put(self, _tabs, Vector2(PAPER.position.x, 4), Vector2(PAPER.size.x, 20))
	_rebuild()

# ------------------------------------------------------------------ laying out a page
func _choose(part: String, v) -> void:
	if part == "build" and String(look.build) != String(v):            # 1.29.0: each build comes with hair of its own (it started with a ponytail on the masculine one, and changing the build changed little that could be seen)
		was[String(look.build)] = {"hair": look.hair, "beard": look.beard}; var got: Dictionary = was.get(String(v), USUAL[String(v)])
		if not own_hair: look.hair = got.hair
		look.beard = got.beard
	look[part] = v
	if part == "hair": own_hair = true
	if part == "build":                                                # a face of the other build has its own usual nose and cheeks; and a woman has no beard
		if v == "b": look.beard = "none"
		if v == "b" and look.nose == "straight": look.nose = "button"
		elif v == "a" and look.nose == "button": look.nose = "straight"
		if v == "b" and look.marks == "plain": look.marks = "rosy"
		elif v == "a" and look.marks == "rosy": look.marks = "plain"
		if v == "a": look.lip = "lip_natural"; look.eyes = "round" if look.eyes == "lashes" else look.eyes
	_rebuild(); changed.emit(); Sfx.play("ui_click")

func _head(into: VBoxContainer, title: String, chosen := "") -> void:
	## What the choices under it are, and which one is taken.
	var h := UIKit.hbox(5); into.add_child(h); var l := UIKit.label(title, "Section" if DB.theme.get_type_variation_list("Label").has("Section") else ""); h.add_child(l)
	if chosen != "": var c := UIKit.label(chosen, "Soft"); c.name = "chosen"; h.add_child(c)

func _flow(into: VBoxContainer, sep := 2) -> HFlowContainer:
	var f := HFlowContainer.new(); f.size_flags_horizontal = Control.SIZE_EXPAND_FILL; f.add_theme_constant_override("h_separation", sep); f.add_theme_constant_override("v_separation", sep); into.add_child(f); return f

func _pills(into: Container, part: String, list: Array, names: Dictionary) -> void:
	for v in list:
		var b := UIKit.button(String(names.get(v, v)), func(): _choose(part, v), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(String(look[part]) == String(v)); b.name = "%s_%s" % [part, v]; into.add_child(b)

func _swatches(into: Container, part: String, px := 17) -> void:
	for id in Looks.d().swatch[Looks.GROUP[part]]:
		var s := String(id); var col := Looks.swatch_color(s) if s != "lip_natural" else Looks.tone(Looks.fix({"skin": look.skin}), "lip", 1)
		var sw := UIKit.swatch(col, String(look[part]) == s, func(): _choose(part, s)); sw.custom_minimum_size = Vector2(px, 15); sw.name = "%s_%s" % [part, s]
		if part == "lip": sw.tooltip_text = String(Looks.LIP_NAMES.get(s, ""))
		into.add_child(sw)

func _row(into: VBoxContainer, title: String, wide := 62.0) -> HBoxContainer:
	var h := UIKit.hbox(1); into.add_child(h); var l := UIKit.label(title, "Soft"); l.custom_minimum_size.x = wide; h.add_child(l); return h

func _with(part: String, v: String) -> Dictionary:
	## This hero with one thing changed, and nothing over it: no hat over a hairstyle, no glasses over the eyes.
	var lk := look.duplicate(); lk[part] = v
	if part != "hat" and part != "outfit": lk.hat = "none"
	if part != "eyewear": lk.eyewear = "none"
	if part in ["face", "marks", "mouth", "nose"]: lk.beard = "none"
	if part == "face" and String(lk.hair) in ["shaggy", "bob", "curtains", "wavy", "long", "locs", "afro", "curly", "braid", "pigtails", "twin"]: lk.hair = "bun" if String(lk.build) == "b" else "slick"      # hair that hides the line of the jaw is out of the way
	if part == "ears" or part == "earrings": lk.hair = "bun" if String(lk.build) == "b" else "crew"
	return lk

func _tile(part: String, v: String, names: Dictionary, cut: String) -> Button:
	## A choice, shown on this hero in this hero's colors.
	var b := Button.new(); b.toggle_mode = true; b.theme_type_variation = "Pill"; b.focus_mode = Control.FOCUS_NONE; b.name = "%s_%s" % [part, v]; b.tooltip_text = String(names.get(v, v)); b.set_pressed_no_signal(String(look[part]) == v); b.pressed.connect(func(): _choose(part, v)); b.mouse_entered.connect(func(): Sfx.play("ui_hover", 0.3)); UIKit.juice(b)
	var tex: Texture2D
	if cut == "whole":                                                 # an outfit from head to foot: the small figure
		var a := AtlasTexture.new(); a.atlas = Looks.baked(_with(part, v), [0, 0, 0]); a.region = WHOLE; tex = a
	else: tex = HeroBust.tile(_with(part, v), cut)
	var k := 2.0 if cut == "whole" else 1.0; var sz := tex.get_size() * k; b.custom_minimum_size = sz + Vector2(4, 4) - Vector2(1 if cut == "hat" else 0, 0)
	var pic := TextureRect.new(); pic.texture = tex; pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; pic.stretch_mode = TextureRect.STRETCH_SCALE; pic.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; pic.mouse_filter = Control.MOUSE_FILTER_IGNORE; pic.position = Vector2(1 if cut == "hat" else 2, 2); pic.size = sz; b.add_child(pic)
	if String(look[part]) == v:                                        # the one that is taken: a gold line round it, over the picture
		var on := Panel.new(); var sb := StyleBoxFlat.new(); sb.draw_center = false; sb.set_border_width_all(2); sb.border_color = UIKit.GOLD; on.add_theme_stylebox_override("panel", sb); on.mouse_filter = Control.MOUSE_FILTER_IGNORE; on.set_anchors_preset(Control.PRESET_FULL_RECT); on.name = "taken"; b.add_child(on)
	return b

func _tiles(into: VBoxContainer, title: String, part: String, names: Dictionary, cut: String, only: Array = []) -> void:
	_head(into, title, String(names.get(String(look[part]), ""))); var f := _flow(into, 1 if cut == "hat" else 2)
	for v in (only if not only.is_empty() else Looks.d()[Looks.PARTS[part]] as Array): f.add_child(_tile(part, String(v), names, cut))

func _rebuild() -> void:
	if not is_node_ready(): return
	look = Looks.fix(look); bust.hero(look)
	if fig != null: fig.queue_free()
	fig = Looks.figure(look, [0, 0, 0], true); fig.scale = Vector2(2, 2); fig.position = Vector2(40, 69); stage.add_child(fig); _mat = Looks.material(look)
	UIKit.clear(_tabs); var x := 0.0
	for pg in PAGES:                                                   # five pages, so that every choice has room
		var b := UIKit.button(String(PAGES[pg]), func(): page = pg; _rebuild(), "Pill"); b.toggle_mode = true; b.set_pressed_no_signal(page == pg); b.name = "page_" + String(pg); Desk.put(_tabs, b, Vector2(x, 0), Vector2(74, 19)); x += 77.0
	if sheet != null: remove_child(sheet); sheet.queue_free()
	var man: bool = String(look.build) == "a"; var bc := UIKit.vbox(3); bc.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	match page:
		"body":
			var h := UIKit.hbox(3); bc.add_child(h); _pills(h, "build", ["a", "b"], Looks.BUILD_NAMES); var gap := Control.new(); gap.custom_minimum_size.x = 22; h.add_child(gap); var el := UIKit.label("Ears", "Soft"); el.size_flags_vertical = Control.SIZE_SHRINK_CENTER; h.add_child(el); _pills(h, "ears", Looks.d().ears, Looks.EAR_NAMES)
			_swatches(_row(bc, "Skin"), "skin", 24)
			var two := UIKit.hbox(10); bc.add_child(two); var l := UIKit.vbox(3); l.custom_minimum_size.x = 214; two.add_child(l); var r := UIKit.vbox(3); r.size_flags_horizontal = Control.SIZE_EXPAND_FILL; two.add_child(r)
			_tiles(l, "Face shape", "face", Looks.FACE_NAMES, "jaw")
			_tiles(r, "Marks", "marks", Looks.MARK_NAMES, "face", (Looks.d().marks as Array).filter(func(v): return v != "mole"))      # (1.29.0: the beauty mark is for a few people in town only)
		"face":
			_swatches(_row(bc, "Eye color"), "eye", 24)
			_tiles(bc, "Eyes", "eyes", Looks.EYES_NAMES, "eyes", (Looks.d().eyes as Array).filter(func(v): return not man or v != "lashes"))
			_tiles(bc, "Eyebrows", "brows", Looks.BROW_NAMES, "brows")
			_tiles(bc, "Nose", "nose", Looks.NOSE_NAMES, "nose")
			_tiles(bc, "Mouth", "mouth", Looks.MOUTH_NAMES, "mouth")
			if not man: _swatches(_row(bc, "Lip color"), "lip", 24)
		"hair":
			_swatches(_row(bc, "Hair color"), "hair_col", 20)
			_tiles(bc, "Hairstyle", "hair", Looks.HAIR_NAMES, "head")
			if man: _tiles(bc, "Beard", "beard", Looks.BEARD_NAMES, "head")
		"clothes":
			_tiles(bc, "Outfit", "outfit", Looks.OUTFIT_NAMES, "whole")
			_tiles(bc, "Hat", "hat", Looks.HAT_NAMES, "hat")
			_tiles(bc, "Glasses", "eyewear", Looks.EYEWEAR_NAMES, "eyes")
			_tiles(bc, "Earrings", "earrings", Looks.EARRING_NAMES, "ear")
		"colors":
			for part in KEYS:
				if part == "hat_col" and String(look.hat) == "none": continue
				if part == "scarf" and String(look.outfit) in Looks.NO_SCARF and String(look.earrings) != "drop" and String(look.marks) != "paint": continue
				if part == "legs" and String(look.outfit) in ["robe", "dress"]: continue      # nothing of them shows
				_swatches(_row(bc, String(KEYS[part]) if part != "coat" else String(Looks.OUTFIT_NAMES.get(String(look.outfit), "Vest"))), part)
			_all_round(bc)
	var sc := UIKit.scroll(bc, PAPER.size - Vector2(12, 10)) as ScrollContainer; sc.name = "choices"; sc.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; sheet = Desk.put(self, sc, PAPER.position + Vector2(8, 5), PAPER.size - Vector2(12, 10)); var pg_ := page
	sc.set_deferred("scroll_vertical", _scroll.get(page, 0)); sc.get_v_scroll_bar().value_changed.connect(func(v): if v > 0.0 or sc.is_visible_in_tree(): _scroll[pg_] = int(v))

func _all_round(into: VBoxContainer) -> void:
	## 1.18.0: under the colors: the hero from all sides at once, along a shelf (1.29.0: the five that are drawn).
	var tex: Texture2D = Looks.baked(look, [0, 0, 0]); var c := Control.new(); c.name = "AllRound"; c.custom_minimum_size = Vector2(300, 88); c.size_flags_horizontal = Control.SIZE_EXPAND_FILL; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; into.add_child(c); var four: Array = []
	var mid := func(k: int) -> float: return roundf(c.size.x * (k * 2 + 1) / 10.0)
	for k in 5:
		var a := AtlasTexture.new(); a.atlas = tex; a.region = Rect2(0, 40 * Looks.row([1, 3, 0, 4, 2][k]), 32, 40); var r := TextureRect.new(); r.texture = a; r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; r.stretch_mode = TextureRect.STRETCH_SCALE; r.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST; r.mouse_filter = Control.MOUSE_FILTER_IGNORE; r.size = Vector2(64, 80); c.add_child(r); four.append(r)
	var place := func() -> void:
		for k in 5: four[k].position = Vector2(float(mid.call(k)) - 32.0, -2.0)
	c.resized.connect(place); place.call()
	c.draw.connect(func():
		var w := c.size.x - 4.0; c.draw_rect(Rect2(2, 76, w, 8), UIKit.NIGHT); c.draw_rect(Rect2(3, 77, w - 2.0, 6), Color("a87a4c")); c.draw_rect(Rect2(3, 77, w - 2.0, 1), Color("cfb490"))
		for k in 5: c.draw_rect(Rect2(float(mid.call(k)) - 18.0, 75, 36, 2), Color(0.1, 0.05, 0.1, 0.30)))

func _process(dt: float) -> void:
	t += dt
	if fig == null: return
	if t > 3.0: t -= 3.0; face = (face + 1) % WAYS.size()              # they turn by themselves now and then
	var v := Looks.way(WAYS[face]); Looks.pose(fig, Looks.step(v, t * 1.5), Looks.left(WAYS[face], v))
