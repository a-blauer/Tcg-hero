class_name FieldArt
extends RefCounted
## 0.92.9: a thing that a minigame keeps track of in coarse patches (the flesh left on a hide, paste on a slab), drawn as pixel art in
## whole pixels instead of as a grid of blocks. Each patch holds a value from 0 to 1. A pixel's value is blended from the four patches
## round it, nudged by a soft noise so the edges wander like a real smear rather than stepping in squares, and sorted into a few levels
## (none, thin, spread, thick...). Each level has its own colour (or a picture to take its colours from), and where a level gives way to
## a lower one the edge is drawn the way the rest of the game draws an edge: a lit step along the top and left, a dark step along the
## bottom and right. Only the patches that changed are redrawn, so it costs little while it is being worked.

var w := 0                          # the size of the picture, in pixels
var h := 0
var cell := 4                       # one patch, in pixels
var gw := 0                         # how many patches across and down
var gh := 0
var vals := PackedFloat32Array()    # each patch's value
var cuts := PackedFloat32Array()    # a pixel above cuts[k] is at level k + 1
var noise := PackedFloat32Array()   # each pixel's nudge
var inside := PackedByteArray()     # where the thing may be at all (1), or empty for everywhere
var fills: Array = []               # per level (1..n): a Color, or a PackedByteArray of w*h*4 to take each pixel's colour from
var lit: Array = []                 # per level: the colour along a top or left edge where it meets less (null for none)
var dark: Array = []                # per level: the colour along a bottom or right edge where it meets less
var step_dark: Array = []           # per level: the colour along a bottom or right edge where it meets a lower level that is not nothing
var data := PackedByteArray()
var img: Image
var tex: ImageTexture
var _dirty := {}
var _all := true

func _init(pw: int, ph: int, pcell: int, levels: PackedFloat32Array, amp := 0.16, scale := 5.0, seed := 1) -> void:
	w = pw; h = ph; cell = pcell; gw = int(ceil(float(w) / cell)); gh = int(ceil(float(h) / cell)); cuts = levels
	vals.resize(gw * gh); vals.fill(0.0); data.resize(w * h * 4); data.fill(0)
	var nw := maxi(2, int(ceil(w / scale)) + 2); var nh := maxi(2, int(ceil(h / scale)) + 2)
	var r := RandomNumberGenerator.new(); r.seed = seed; var small := Image.create(nw, nh, false, Image.FORMAT_L8)
	for y in nh:
		for x in nw: small.set_pixel(x, y, Color(r.randf(), 0, 0))
	small.resize(int(nw * scale), int(nh * scale), Image.INTERPOLATE_CUBIC)
	noise.resize(w * h)
	var off := int(scale)
	for y in h:
		for x in w: noise[y * w + x] = (small.get_pixel(mini(x + off, small.get_width() - 1), mini(y + off, small.get_height() - 1)).r - 0.5) * 2.0 * amp
	img = Image.create(w, h, false, Image.FORMAT_RGBA8); tex = ImageTexture.create_from_image(img)

func level_count() -> int: return cuts.size()
func set_cell(i: int, v: float) -> void:
	if absf(vals[i] - v) > 0.0001: vals[i] = v; _dirty[i] = true
func set_xy(cx: int, cy: int, v: float) -> void:
	if cx >= 0 and cy >= 0 and cx < gw and cy < gh: set_cell(cy * gw + cx, v)
func get_xy(cx: int, cy: int) -> float:
	return vals[clampi(cy, 0, gh - 1) * gw + clampi(cx, 0, gw - 1)]
func redraw_all() -> void: _all = true

func _value(px: int, py: int) -> float:
	## The value at a pixel's middle, blended from the four patches round it.
	var u := (px + 0.5) / cell - 0.5; var v := (py + 0.5) / cell - 0.5
	var x0 := int(floor(u)); var y0 := int(floor(v)); var fx := u - x0; var fy := v - y0
	var a := get_xy(x0, y0); var b := get_xy(x0 + 1, y0); var c := get_xy(x0, y0 + 1); var d := get_xy(x0 + 1, y0 + 1)
	return lerpf(lerpf(a, b, fx), lerpf(c, d, fx), fy)

func _level(px: int, py: int) -> int:
	if px < 0 or py < 0 or px >= w or py >= h: return -1
	var i := py * w + px
	if not inside.is_empty() and inside[i] == 0: return -1                 # outside what it may cover: no edge is drawn against it
	var vv := _value(px, py)
	if vv <= 0.0: return 0
	vv += noise[i]; var n := 0
	for k in cuts.size():
		if vv > cuts[k]: n = k + 1
	return n

func _paint(x0: int, y0: int, x1: int, y1: int) -> void:
	## Redraw the pixels from (x0, y0) up to (x1, y1), not including the far edges.
	x0 = maxi(0, x0); y0 = maxi(0, y0); x1 = mini(w, x1); y1 = mini(h, y1)
	if x1 <= x0 or y1 <= y0: return
	var lw := x1 - x0 + 2; var lh := y1 - y0 + 2; var lv := PackedInt32Array(); lv.resize(lw * lh)
	for yy in lh:
		for xx in lw: lv[yy * lw + xx] = _level(x0 - 1 + xx, y0 - 1 + yy)
	for y in range(y0, y1):
		for x in range(x0, x1):
			var li := (y - y0 + 1) * lw + (x - x0 + 1); var l := lv[li]; var o := (y * w + x) * 4
			if l <= 0: data[o + 3] = 0; continue
			var up := lv[li - lw]; var lf := lv[li - 1]; var dn := lv[li + lw]; var rt := lv[li + 1]
			var c = null
			if (dn == 0 or rt == 0) and dark[l - 1] != null: c = dark[l - 1]
			elif (up == 0 or lf == 0) and lit[l - 1] != null: c = lit[l - 1]
			elif ((dn > 0 and dn < l) or (rt > 0 and rt < l)) and step_dark[l - 1] != null: c = step_dark[l - 1]
			if c == null:
				var f = fills[l - 1]
				if f is Color: c = f
				else:
					var pb: PackedByteArray = f
					if pb[o + 3] == 0: data[o + 3] = 0; continue
					data[o] = pb[o]; data[o + 1] = pb[o + 1]; data[o + 2] = pb[o + 2]; data[o + 3] = 255; continue
			var cc: Color = c; data[o] = cc.r8; data[o + 1] = cc.g8; data[o + 2] = cc.b8; data[o + 3] = 255

func update() -> void:
	## Redraw whatever changed since the last time, and hand the picture on.
	if _all: _paint(0, 0, w, h); _all = false; _dirty.clear()
	elif _dirty.is_empty(): return
	elif _dirty.size() > gw * gh / 3: _paint(0, 0, w, h); _dirty.clear()
	else:
		for i in _dirty:
			var cx: int = i % gw; var cy: int = i / gw
			_paint((cx - 1) * cell - 1, (cy - 1) * cell - 1, (cx + 2) * cell + 1, (cy + 2) * cell + 1)
		_dirty.clear()
	img.set_data(w, h, false, Image.FORMAT_RGBA8, data); tex.update(img)

static func from_texture(t: Texture2D, r: Rect2i) -> PackedByteArray:
	## A piece of an atlas, as the bytes FieldArt takes a level's colours from.
	var im := t.get_image().get_region(r); im.convert(Image.FORMAT_RGBA8); return im.get_data()
