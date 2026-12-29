class_name HeroBust
extends RefCounted
## 1.27.0: the hero up close, painted as everybody else in town is (src/bust.gd), in the look the player chose. Painted in layers by art_src/art390_hero.py into
## data/hero_bust.json (its header says what a layer is), at two sizes: whole (168 x 176) and small (71 x 74, for the choices in the character creator and a
## portrait at the card table). `texture(look)` is the picture, twice: below it once more with the eyes shut, for a blink. `tile(look, what)` is a cut of it.
const FULL := 0
const SMALL := 1
const NO_MOUTH := ["short", "full", "long", "moustache"]            # beards that bring a mouth of their own
static var _d := {}
static var _raw := PackedByteArray()
static var _layers := {}                # "size/build/name" -> [the layer as an image of numbers, where it lies]
static var _luts := {}                  # the colors of a look, by what decides them
static var _done := {}                  # pictures made, by look

static func d() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://data/hero_bust.json")); _raw = Marshalls.base64_to_raw(String(_d.blob)).decompress(int(_d.raw), FileAccess.COMPRESSION_DEFLATE); _d.erase("blob")
	return _d

static func _layer(size: int, build: String, name: String) -> Array:
	var id := "%d/%s/%s" % [size, build, name]
	if _layers.has(id): return _layers[id]
	var at = d()["small" if size == SMALL else "full"][build].get(name); var out := []
	if at != null:                                                     # two bytes a pixel: the number, and whether there is anything (what blit_rect_mask goes by)
		var w := int(at[2]); var h := int(at[3]); var from := int(at[4]); var b := PackedByteArray(); b.resize(w * h * 2)
		for i in w * h:
			var v := _raw[from + i]; b[i * 2] = v; b[i * 2 + 1] = 255 if v > 0 else 0
		out = [Image.create_from_data(w, h, false, Image.FORMAT_LA8, b), Vector2i(int(at[0]), int(at[1]))]
	_layers[id] = out; return out

static func compose(look: Dictionary, size := FULL, shut := false, cut := Rect2i()) -> Image:
	## The look laid together from the back to the front, as numbers. cut: only that part of the picture.
	var full: Array = d().sizes[size]; var r := cut if cut.size.x > 0 else Rect2i(0, 0, int(full[0]), int(full[1])); var out := Image.create_empty(r.size.x, r.size.y, false, Image.FORMAT_LA8)
	var b := "f" if String(look.build) == "b" else "a"; var hat := String(look.hat); var hooded: bool = (d().closed as Array).has(hat); var line := int(d().line[size].get(hat, 0)); var beard := String(look.beard); var sh := "shut" if shut else "eyes"
	var lay := func(name: String, from := 0, only: Array = []) -> void:
		var l := _layer(size, b, name)
		if l.is_empty(): return
		var im: Image = l[0]; var at: Vector2i = l[1]; var top := maxi(0, from - at.y)      # from: nothing of it above this row (hair under a hat)
		if top >= im.get_height(): return
		if not only.is_empty():                                        # only what lies in the opening of a hood
			var o := Image.create_empty(im.get_width(), im.get_height(), false, Image.FORMAT_LA8); var m := Image.create_empty(im.get_width(), im.get_height(), false, Image.FORMAT_LA8); var ma: Image = only[0]; m.blit_rect(ma, Rect2i(Vector2i.ZERO, ma.get_size()), (only[1] as Vector2i) - at); o.blit_rect_mask(im, m, Rect2i(Vector2i.ZERO, im.get_size()), Vector2i.ZERO); im = o
		out.blit_rect_mask(im, im, Rect2i(0, top, im.get_width(), im.get_height() - top), at + Vector2i(0, top) - r.position)
	var hair := String(look.hair)
	if not hooded: lay.call("hair_back_" + hair, line)
	lay.call("body_" + String(look.outfit))
	if not hooded: lay.call("hair_mid_" + hair, line)
	lay.call("head_" + String(look.face))
	if not hooded and String(look.ears) == "pointed": lay.call("ears_pointed")
	lay.call("marks_" + String(look.marks)); lay.call("nose_" + String(look.nose))
	if not beard in NO_MOUTH: lay.call("mouth_" + String(look.mouth))
	if not hooded: lay.call("earrings_" + String(look.earrings))
	lay.call("beard_" + beard + ("_" + String(look.face) if beard == "stubble" else "")); lay.call("hat_shade_" + hat); lay.call(sh + "_skin_" + String(look.eyes))
	lay.call("hair_front_" + hair, line, _layer(size, b, "open") if hooded else [])
	lay.call("hat_" + hat); lay.call("brows_" + String(look.brows)); lay.call(sh + "_" + String(look.eyes)); lay.call("eyewear_" + String(look.eyewear))
	return out

static func _pack(c: Color) -> int: return c.r8 | (c.g8 << 8) | (c.b8 << 16) | (255 << 24)
static func _edge(c: Color, ink: Color) -> Color: return c.lerp(ink, 0.66 if c.r8 + c.g8 + c.b8 > 250 else 0.5)
static func colors(look: Dictionary) -> Array:
	## [what each number is in this look, the same for the line round the whole of it].
	var id := "|".join(Looks.SLOTS.keys().map(func(k): return String(look[k])))
	if _luts.has(id): return _luts[id]
	var part := {"hair": "hair_col", "hat": "hat_col"}; var ink := Color(String(d().ink)); var lids: Array = d().lids["hair_black" if (d().dark_hair as Array).has(String(look.hair_col)) else "hair_brown"]; var a := PackedInt32Array([0]); var e := PackedInt32Array([0])
	for c in d().colors:
		var col := Color(String(c)) if c is String else Color(String(lids[int(c[1])])) if String(c[0]) == "lid" else Looks.tone(look, String(part.get(String(c[0]), c[0])), int(c[1]))
		a.append(_pack(col)); e.append(_pack(_edge(col, ink)))
	if _luts.size() > 40: _luts.clear()
	_luts[id] = [a, e]; return _luts[id]

static func paint(im: Image, look: Dictionary) -> Image:
	## Numbers to colors. Whatever has nothing beside it gets the dark line that everybody has round them.
	var w := im.get_width(); var h := im.get_height(); var q := im.get_data(); var lut := colors(look); var a: PackedInt32Array = lut[0]; var e: PackedInt32Array = lut[1]; var out := PackedInt32Array(); out.resize(w * h); var up := w * 2
	for y in h:
		var i := y * w
		for x in w:
			var p := (i + x) * 2; var v := q[p]
			if v == 0: continue
			out[i + x] = e[v] if (x > 0 and q[p - 2] == 0) or (x < w - 1 and q[p + 2] == 0) or (y > 0 and q[p - up] == 0) or (y < h - 1 and q[p + up] == 0) else a[v]
	return Image.create_from_data(w, h, false, Image.FORMAT_RGBA8, out.to_byte_array())

static func texture(look_: Dictionary) -> ImageTexture:
	## The whole picture, and under it the same with the eyes shut (168 x 352), as assets/busts/<name>.png has it.
	var look := Looks.fix(look_); var id := JSON.stringify(look)
	if _done.has(id): return _done[id]
	var sz: Array = d().sizes[FULL]; var both := Image.create_empty(int(sz[0]), int(sz[1]) * 2, false, Image.FORMAT_RGBA8)
	for k in 2: both.blit_rect(paint(compose(look, FULL, k == 1), look), Rect2i(0, 0, int(sz[0]), int(sz[1])), Vector2i(0, k * int(sz[1])))
	if _done.size() > 10: _done.clear()
	_done[id] = ImageTexture.create_from_image(both); return _done[id]
static func top(look_: Dictionary) -> int: return texture(look_).get_image().get_region(Rect2i(0, 0, 168, 176)).get_used_rect().position.y

const CUTS := {      # what a tile shows: which size, and where
	"head": [SMALL, Rect2i(16, 1, 40, 46)], "face": [SMALL, Rect2i(18, 14, 36, 36)], "hat": [SMALL, Rect2i(11, 0, 49, 46)], "jaw": [FULL, Rect2i(51, 68, 66, 52)],
	"eyes": [FULL, Rect2i(59, 71, 51, 21)], "brows": [FULL, Rect2i(61, 62, 47, 22)], "nose": [FULL, Rect2i(68, 76, 33, 24)], "mouth": [FULL, Rect2i(68, 93, 33, 18)], "ear": [SMALL, Rect2i(14, 16, 44, 32)]}
static func tile(look_: Dictionary, what: String) -> ImageTexture:
	## A cut of the picture, for a choice in the character creator.
	var look := Looks.fix(look_); return ImageTexture.create_from_image(paint(compose(look, int(CUTS[what][0]), false, CUTS[what][1]), look))
static func portrait(look_: Dictionary) -> ImageTexture:
	## Head and shoulders at 64 px, as assets/portraits has everybody else's.
	var look := Looks.fix(look_); var id := "64" + JSON.stringify(look)
	if not _done.has(id): _done[id] = ImageTexture.create_from_image(paint(compose(look, SMALL, false, Rect2i(3, 2, 64, 64)), look))
	return _done[id]
