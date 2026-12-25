class_name FxDraw
## 0.92.0: how every effect is drawn: in whole art pixels, in the palette's own colours.
## The game is drawn at 640 x 360 and the window shows it at a whole multiple of that, but a shape drawn in code the usual way
## (draw_arc, draw_line, a slanted polygon) is filled at the window's own size: it came out in half pixels beside the sprites, a
## thin smeared line next to crisp art. Everything here is built instead from whole-pixel rows: a shape becomes a list of spans
## (x0, x1, y: one row of pixels from x0 to x1), and the spans are filled as rects. So an effect sits on the same grid as the art.
## Colours come from the master palette (data/palette.json): an effect names a ramp ("fire", "ice", "magic_green") and a step,
## and it fades by stepping down its ramp and shrinking, not by turning see-through.

static var _pal := {}
static var _tex := {}

static func known(nm: String) -> bool: ramp("neutral"); return _pal.has(nm)
static func ramp(nm: String) -> PackedColorArray:
	## A ramp of the master palette, dark to light.
	if _pal.is_empty():
		var f := FileAccess.open("res://data/palette.json", FileAccess.READ)
		var d = JSON.parse_string(f.get_as_text()) if f != null else null
		if d is Dictionary and d.has("ramps"):
			for k in d.ramps:
				var pc := PackedColorArray()
				for h in d.ramps[k]: pc.append(Color(String(h)))
				_pal[k] = pc
		_pal["goo"] = PackedColorArray([Color("02422c"), Color("055d35"), Color("107148"), Color("27a461"), Color("68dc88"), Color("93ea9b")])      # 1.13.2: the Slime King's own green, out of two of the palette's ramps
		_pal["smoke"] = PackedColorArray([Color("8a838a"), Color("9c9ba2"), Color("a5a6ae"), Color("adabb4"), Color("c0c0c5"), Color("cfcdd4"), Color("e3dfd8")])      # 1.17.0: smoke is soft: few grays, close together. (In "neutral", from near black to near white, a bank of it was a heap of boulders)
		_pal["soot"] = PackedColorArray([Color("3d363f"), Color("4c444e"), Color("5f5660"), Color("746c74"), Color("8a838a")])      # and what an explosion leaves is dark and warm, not blue
		if not _pal.has("neutral"): _pal["neutral"] = PackedColorArray([Color("1e1c24"), Color("6a6873"), Color("efeef2")])
	return _pal.get(nm, _pal["neutral"])

static func c(nm: String, step: int, a := 1.0) -> Color:
	## One colour of a ramp; a negative step counts from the light end (-1 is the lightest).
	var r := ramp(nm); var i := clampi(step if step >= 0 else r.size() + step, 0, r.size() - 1); var col := r[i]; col.a = a; return col

static func at(nm: String, k: float, a := 1.0) -> Color:
	## The step of a ramp a fraction k of the way from dark (0) to light (1).
	var r := ramp(nm); var col := r[clampi(int(roundf(clampf(k, 0.0, 1.0) * (r.size() - 1))), 0, r.size() - 1)]; col.a = a; return col

## The ramps each element's effects are painted in: [dark, body, light] (glow colours, from the palette's glow and material ramps).
const ELEM := {"fire": "fire", "frost": "ice", "storm": "magic_gold", "earth": "stone_warm", "water": "water", "nature": "magic_green",
	"shadow": "magic_violet", "light": "magic_gold", "poison": "magic_green", "physical": "steel", "crystal": "magic_pink", "spirit": "magic_teal"}

static func near_ramp(col: Color) -> String:
	## The glow ramp nearest a colour, for effects that are handed a plain colour (an element's, a rarity's): its steps are what it fades through.
	var best := "neutral"; var bd := 99.0
	for nm in ["fire", "ember", "magic_blue", "magic_violet", "magic_green", "magic_pink", "magic_gold", "magic_teal", "magic_red", "ice", "foam", "stone_warm", "steel", "neutral", "leaf", "water", "sand", "rarity_uncommon", "rarity_rare", "rarity_epic", "rarity_mythic"]:
		for k: Color in ramp(nm):
			var d: float = Vector3(k.r - col.r, k.g - col.g, k.b - col.b).length() + absf(k.get_luminance() - col.get_luminance()) * 0.4
			if d < bd: bd = d; best = nm
	return best

const FADE_RAMPS := ["fire", "ember", "lava", "magic_blue", "magic_violet", "magic_green", "magic_pink", "magic_gold", "magic_teal", "magic_red", "ice",
	"foam", "steel", "stone", "stone_warm", "sandstone", "neutral", "leaf", "reed", "water", "crystal_blue", "crystal_pink", "petal_yellow", "petal_violet",
	"rarity_uncommon", "rarity_rare", "rarity_epic", "rarity_mythic", "ink", "shadow", "dirt", "sand", "snow", "ash", "berry", "cloth_red"]
static var _fades := {}
static func fade(col: Color) -> PackedColorArray:
	## The colours something of this colour fades through, brightest first: the nearest palette colour, then down its own ramp.
	## A white flash fades through the palette's pale blue-whites. Kept, so each colour is worked out once.
	var key := col.to_html(false)
	if _fades.has(key): return _fades[key]
	var out := PackedColorArray()
	if col.get_luminance() > 0.93 and col.s < 0.12:
		out = PackedColorArray([c("foam", 2), c("foam", 1), c("foam", 0), c("ice", 2)])
	else:
		var best := "neutral"; var bs := 0; var bd := 99.0
		for nm in FADE_RAMPS:
			var r := ramp(nm)
			for i in r.size():
				var k: Color = r[i]; var d: float = (k.r - col.r) * (k.r - col.r) + (k.g - col.g) * (k.g - col.g) + (k.b - col.b) * (k.b - col.b)
				if d < bd: bd = d; best = nm; bs = i
		var r2 := ramp(best)
		for i in range(bs, maxi(0, bs - 3) - 1, -1): out.append(r2[i])
		if out.size() < 2: out.append(r2[0])
	_fades[key] = out; return out

static func _ground_of(world, at: Vector2) -> Array:
	## What dust kicked up here is made of: the ground's own colours, lightest first (snow on the tundra, sand in the desert, ash on the volcano).
	var b := ""
	if world != null and world.zone.is_empty() and not world.in_shop() and world.in_house() == "": b = String(world.biome_at(at))
	var rk: Array = {"tundra": ["snow", 7, 5, 3], "desert": ["desert", 7, 5, 4], "barrens": ["barrens", 7, 5, 4], "volcanic": ["ash", 7, 5, 4], "coast": ["sand", 7, 5, 3],
		"steppe": ["sand", 6, 4, 3], "swamp": ["mud", 7, 5, 4], "crystal": ["ground_crystal", 7, 5, 4], "fungal": ["moss_fungal", 7, 5, 4]}.get(b, ["dirt", 7, 6, 4] if b != "" else ["stone_warm", 5, 4, 3])
	if world != null and String(world.zone.get("kind", "")) in ["delve", "grotto"]:      # 1.13.2: under the ground, by the floor of the place
		rk = {"tundra": ["snow", 6, 4, 3], "ice": ["snow", 6, 4, 3], "volcanic": ["ash", 6, 4, 3], "sand": ["sand", 6, 4, 3], "desert": ["desert", 6, 4, 3], "swamp": ["mud", 6, 4, 3], "crystal": ["ground_crystal", 6, 4, 3], "fungal": ["moss_fungal", 6, 4, 3]}.get(String(DB.DUNGEON[String(world.zone.biome)].floor), ["dirt", 6, 5, 3])
	return rk
static func ground_ramp(world, at: Vector2) -> String: return String(_ground_of(world, at)[0])
static func ground_fade(world, at: Vector2) -> PackedColorArray:
	var rk := _ground_of(world, at); return PackedColorArray([c(String(rk[0]), int(rk[1])), c(String(rk[0]), int(rk[2])), c(String(rk[0]), int(rk[3]))])

static var _snaps := {}
static func snap(c2: Color) -> Color:
	## The palette colour nearest to a colour (alpha kept). Kept, so each colour is looked up once.
	if _pal.is_empty(): ramp("neutral")
	var key := c2.to_html(false)
	if _snaps.has(key): var hit: Color = _snaps[key]; hit.a = c2.a; return hit
	var best := c2; var bd := 99.0
	for nm in _pal:
		for k: Color in _pal[nm]:
			var d: float = (k.r - c2.r) * (k.r - c2.r) + (k.g - c2.g) * (k.g - c2.g) + (k.b - c2.b) * (k.b - c2.b)
			if d < bd: bd = d; best = k
	_snaps[key] = best; best.a = c2.a; return best

# ------------------------------------------------------------------ shapes, as spans: PackedInt32Array of (x0, x1, y), x1 included
static func _hw(r: float, ry: float, y: float) -> int:
	if ry <= 0.0: return int(roundf(r))
	var q := 1.0 - (y * y) / (ry * ry)
	return -1 if q < 0.0 else int(roundf(r * sqrt(q)))

static func disc_spans(cx: int, cy: int, rx: float, ry: float) -> PackedInt32Array:
	## A filled ellipse round the pixel (cx, cy): rx and ry are its half sizes in pixels.
	var out := PackedInt32Array(); var iry := int(floor(ry + 0.25))      # the top and bottom rows are flat runs, never a lone pixel sticking up
	for y in range(-iry, iry + 1):
		var h := _hw(rx, ry + 0.5, float(y))
		if h >= 0: out.append_array([cx - h, cx + h, cy + y])
	return out

static func ring_spans(cx: int, cy: int, rx: float, ry: float, th: int) -> PackedInt32Array:
	## The rim of an ellipse, th pixels thick, with no gaps: each row is the outer ellipse less the inner one.
	if th <= 0 or rx < 0.5: return PackedInt32Array()
	var out := PackedInt32Array(); var iry := int(floor(ry + 0.25)); var rxi := rx - th; var ryi := ry - th
	for y in range(-iry, iry + 1):
		var ho := _hw(rx, ry + 0.5, float(y))
		if ho < 0: continue
		var ay := absi(y)
		var hi := _hw(rxi, ryi + 0.5, float(y)) if (rxi >= 0.0 and ryi >= 0.0 and ay <= int(floor(ryi + 0.25))) else -1
		var hn := _hw(rx, ry + 0.5, float(ay + 1)) if ay + 1 <= iry else -1      # the next row out toward the rim: this row reaches over to it, so the rim never breaks
		var lim := -1 if (hi < 0 or hn < 0) else mini(mini(hi, hn), ho - th)
		if lim < 0: out.append_array([cx - ho, cx + ho, cy + y])
		else: out.append_array([cx - ho, cx - lim - 1, cy + y, cx + lim + 1, cx + ho, cy + y])
	return out

static func arc_filter(sp: PackedInt32Array, cx: int, cy: int, rx: float, ry: float, a0: float, a1: float) -> PackedInt32Array:
	## Keeps the pixels of some spans whose angle round (cx, cy), measured on the ellipse, lies from a0 to a1 (radians, clockwise from +x on screen).
	var out := PackedInt32Array(); var span := fposmod(a1 - a0, TAU) if absf(a1 - a0) < TAU - 0.0001 else TAU
	for i in range(0, sp.size(), 3):
		var y := sp[i + 2]; var run0 := -9999
		for x in range(sp[i], sp[i + 1] + 1):
			var a := atan2(float(y - cy) * rx / maxf(ry, 0.5), float(x - cx)); var inside := span >= TAU or fposmod(a - a0, TAU) <= span
			if inside and run0 == -9999: run0 = x
			if not inside and run0 != -9999: out.append_array([run0, x - 1, y]); run0 = -9999
		if run0 != -9999: out.append_array([run0, sp[i + 1], y])
	return out

static func line_pts(a: Vector2, b: Vector2) -> PackedVector2Array:
	## A line one pixel wide with no doubled corners (Bresenham, then the L-shaped steps taken out).
	var x0 := int(roundf(a.x)); var y0 := int(roundf(a.y)); var x1 := int(roundf(b.x)); var y1 := int(roundf(b.y))
	var dx := absi(x1 - x0); var dy := -absi(y1 - y0); var sx := 1 if x0 < x1 else -1; var sy := 1 if y0 < y1 else -1; var e := dx + dy
	var pts := PackedVector2Array()
	while true:
		pts.append(Vector2(x0, y0))
		if x0 == x1 and y0 == y1: break
		var e2 := 2 * e
		if e2 >= dy: e += dy; x0 += sx
		if e2 <= dx: e += dx; y0 += sy
	if pts.size() < 3: return pts
	var out := PackedVector2Array([pts[0]]); var i := 1
	while i < pts.size() - 1:
		var p0 := out[out.size() - 1]; var p2 := pts[i + 1]
		if absf(p2.x - p0.x) == 1.0 and absf(p2.y - p0.y) == 1.0 and (pts[i].x == p0.x or pts[i].y == p0.y): i += 1; continue
		out.append(pts[i]); i += 1
	out.append(pts[pts.size() - 1]); return out

static func poly_spans(pts: PackedVector2Array) -> PackedInt32Array:
	## A filled polygon: each row takes the pixels whose middles are inside it.
	var out := PackedInt32Array(); var n := pts.size()
	if n < 3: return out
	var y_lo := INF; var y_hi := -INF
	for p in pts: y_lo = minf(y_lo, p.y); y_hi = maxf(y_hi, p.y)
	for y in range(int(floor(y_lo)), int(ceil(y_hi)) + 1):
		var yc := y + 0.5; var xs := PackedFloat32Array()
		for i in n:
			var a := pts[i]; var b := pts[(i + 1) % n]
			if (a.y <= yc and b.y > yc) or (b.y <= yc and a.y > yc): xs.append(a.x + (yc - a.y) / (b.y - a.y) * (b.x - a.x))
		xs.sort()
		for k in range(0, xs.size() - 1, 2):
			var xa := int(ceil(xs[k] - 0.5)); var xb := int(floor(xs[k + 1] - 0.5))
			if xb >= xa: out.append_array([xa, xb, y])
	return out

static func _rows(sp: PackedInt32Array) -> Dictionary:
	var rows := {}
	for i in range(0, sp.size(), 3):
		var y := sp[i + 2]
		if not rows.has(y): rows[y] = []
		rows[y].append(Vector2i(sp[i], sp[i + 1]))
	for y in rows:
		var r: Array = rows[y]; r.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.x < b.x)
		var m := []
		for iv: Vector2i in r:
			if not m.is_empty() and iv.x <= (m[-1] as Vector2i).y + 1: m[-1] = Vector2i((m[-1] as Vector2i).x, maxi((m[-1] as Vector2i).y, iv.y))
			else: m.append(iv)
		rows[y] = m
	return rows

static func _spans(rows: Dictionary) -> PackedInt32Array:
	var out := PackedInt32Array(); var ys := rows.keys(); ys.sort()
	for y in ys:
		for iv: Vector2i in rows[y]: out.append_array([iv.x, iv.y, int(y)])
	return out

static func merge(sp: PackedInt32Array) -> PackedInt32Array:
	## Spans that overlap made into one shape: each pixel once, so a see-through shape has no darker seams where its parts cross.
	return _spans(_rows(sp))

static func rim(sp: PackedInt32Array) -> PackedInt32Array:
	## 1.10.0: the outline of a shape, just inside it: every pixel with nothing on one of its four sides.
	var out := PackedInt32Array()
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var m := sp.duplicate()
		for i in range(0, m.size(), 3): m[i] += d.x; m[i + 1] += d.x; m[i + 2] += d.y
		out.append_array(cut(sp, m))
	return merge(out)
static func cut(a: PackedInt32Array, b: PackedInt32Array) -> PackedInt32Array:
	## The pixels of a that are not in b.
	var ra := _rows(a); var rb := _rows(b)
	for y in ra:
		if not rb.has(y): continue
		var keep: Array = ra[y]
		for cv: Vector2i in rb[y]:
			var nxt := []
			for iv: Vector2i in keep:
				if cv.y < iv.x or cv.x > iv.y: nxt.append(iv); continue
				if cv.x > iv.x: nxt.append(Vector2i(iv.x, cv.x - 1))
				if cv.y < iv.y: nxt.append(Vector2i(cv.y + 1, iv.y))
			keep = nxt
		ra[y] = keep
	return _spans(ra)

static var _darks := {}
static func dark_of(col: Color, steps := 99) -> Color:
	## The outline colour for a colour: a darker step of its own ramp (step 0, or `steps` below it), as the guide's selective outline asks.
	if _pal.is_empty(): ramp("neutral")
	var dkey := "%s|%d" % [col.to_html(false), steps]
	if _darks.has(dkey): return _darks[dkey]
	var best := ""; var bs := 0; var bd := 99.0
	for nm in _pal:
		var r: PackedColorArray = _pal[nm]
		for i in r.size():
			var k := r[i]; var d: float = (k.r - col.r) * (k.r - col.r) + (k.g - col.g) * (k.g - col.g) + (k.b - col.b) * (k.b - col.b)
			if d < bd: bd = d; best = nm; bs = i
	_darks[dkey] = _pal[best][maxi(0, bs - steps)]; return _darks[dkey]

# ------------------------------------------------------------------ filling (ci: a canvas item's RID: get_canvas_item() in _draw, or an "under" node's)
static func fill(ci: RID, sp: PackedInt32Array, col: Color, off := Vector2i.ZERO) -> void:
	if col.a <= 0.003: return
	for i in range(0, sp.size(), 3): RenderingServer.canvas_item_add_rect(ci, Rect2(sp[i] + off.x, sp[i + 2] + off.y, sp[i + 1] - sp[i] + 1, 1), col)

static func fill_img(img: Image, sp: PackedInt32Array, col: Color, off := Vector2i.ZERO) -> void:
	for i in range(0, sp.size(), 3):
		var x0 := maxi(0, sp[i] + off.x); var x1 := mini(img.get_width() - 1, sp[i + 1] + off.x); var y := sp[i + 2] + off.y
		if y >= 0 and y < img.get_height() and x1 >= x0: img.fill_rect(Rect2i(x0, y, x1 - x0 + 1, 1), col)

static func rect(ci: RID, x: float, y: float, w: float, h: float, col: Color) -> void:
	if col.a > 0.003 and w > 0.0 and h > 0.0: RenderingServer.canvas_item_add_rect(ci, Rect2(roundf(x), roundf(y), roundf(w), roundf(h)), col)

static func px(ci: RID, p: Vector2, col: Color, s := 1) -> void:
	## A square of s x s pixels round p (whole pixels).
	if col.a > 0.003 and s > 0: RenderingServer.canvas_item_add_rect(ci, Rect2(floor(p.x + 0.5) - (s - 1) / 2, floor(p.y + 0.5) - (s - 1) / 2, s, s), col)

static func disc(ci: RID, p: Vector2, rx: float, ry: float, col: Color) -> void:
	if rx < 0.5 and ry < 0.5: px(ci, p, col); return
	fill(ci, disc_spans(int(floor(p.x + 0.5)), int(floor(p.y + 0.5)), rx, ry), col)

static func ring(ci: RID, p: Vector2, rx: float, ry: float, th: int, col: Color, a0 := 0.0, a1 := TAU) -> void:
	var cx := int(floor(p.x + 0.5)); var cy := int(floor(p.y + 0.5)); var sp := ring_spans(cx, cy, rx, ry, th)
	if absf(a1 - a0) < TAU - 0.0001: sp = arc_filter(sp, cx, cy, rx, ry, a0, a1)
	fill(ci, sp, col)

static func line(ci: RID, a: Vector2, b: Vector2, col: Color, w := 1) -> void:
	## A pixel-perfect line; w > 1 is a line of w x w squares.
	if col.a <= 0.003: return
	var pts := line_pts(a, b)
	if w <= 1:
		var i := 0
		while i < pts.size():                                         # a level run of pixels is one rect
			var j := i
			while j + 1 < pts.size() and pts[j + 1].y == pts[i].y and absf(pts[j + 1].x - pts[j].x) == 1.0: j += 1
			RenderingServer.canvas_item_add_rect(ci, Rect2(minf(pts[i].x, pts[j].x), pts[i].y, absf(pts[j].x - pts[i].x) + 1, 1), col); i = j + 1
	else:
		var o := float((w - 1) / 2)
		for q in pts: RenderingServer.canvas_item_add_rect(ci, Rect2(q.x - o, q.y - o, w, w), col)

static func poly(ci: RID, pts: PackedVector2Array, col: Color) -> void: fill(ci, poly_spans(pts), col)

static func streak(ci: RID, a: Vector2, b: Vector2, w0: float, w1: float, col: Color) -> void:
	## A tapered streak from a (w0 wide) to b (w1 wide): a smear, a bolt's tail, a falling star.
	var d := b - a
	if d.length() < 0.5: px(ci, b, col, maxi(1, int(roundf(maxf(w0, w1))))); return
	var n := d.orthogonal().normalized()
	if maxf(w0, w1) <= 1.2: line(ci, a, b, col); return
	poly(ci, PackedVector2Array([a + n * w0 * 0.5, b + n * w1 * 0.5, b - n * w1 * 0.5, a - n * w0 * 0.5]), col)
	line(ci, a, b, col)                                               # the spine, so a thin streak never breaks into dots

static func star(ci: RID, p: Vector2, r: int, col: Color, core := Color(0, 0, 0, 0)) -> void:
	## A four-pointed glint: a plus with arms r long, and a bright middle.
	var x := int(floor(p.x + 0.5)); var y := int(floor(p.y + 0.5))
	if r <= 0: RenderingServer.canvas_item_add_rect(ci, Rect2(x, y, 1, 1), core if core.a > 0.0 else col); return
	RenderingServer.canvas_item_add_rect(ci, Rect2(x - r, y, r * 2 + 1, 1), col); RenderingServer.canvas_item_add_rect(ci, Rect2(x, y - r, 1, r * 2 + 1), col)
	if r >= 3: RenderingServer.canvas_item_add_rect(ci, Rect2(x - 1, y - 1, 3, 3), col)
	if core.a > 0.0: RenderingServer.canvas_item_add_rect(ci, Rect2(x, y, 1, 1), core)

static func burst_star(ci: RID, p: Vector2, r: float, rays: int, rot: float, col: Color, w := 1) -> void:
	## Rays from a point, the way a blow lands: thin lines out to r, at even angles.
	for i in rays:
		var d := Vector2.RIGHT.rotated(rot + TAU * i / float(rays)); line(ci, p + d * minf(2.0, r * 0.3), p + d * r, col, w)

static func snap_origin(ci: RID, node: Node2D) -> void:
	## Lays what this node draws on the world's whole pixels, wherever the node itself stands (it may be between two).
	var g := node.global_position
	RenderingServer.canvas_item_add_set_transform(ci, Transform2D(0.0, g.round() - g))

# ------------------------------------------------------------------ pictures made once
static func baked(key: String, w: int, h: int, paint: Callable) -> ImageTexture:
	## A small picture painted once (paint gets the Image) and kept: a crescent, a flame, a knife at one of its angles.
	if _tex.has(key): return _tex[key]
	var img := Image.create(maxi(1, w), maxi(1, h), false, Image.FORMAT_RGBA8); paint.call(img)
	var t := ImageTexture.create_from_image(img); _tex[key] = t; return t

static func outline_img(img: Image, col: Color) -> void:
	## A 1 px outline round whatever is painted on an image, in one colour (four-way, so corners stay clean).
	var w := img.get_width(); var h := img.get_height(); var fillm := PackedByteArray(); fillm.resize(w * h)
	for y in h:
		for x in w: fillm[y * w + x] = 1 if img.get_pixel(x, y).a > 0.05 else 0
	for y in h:
		for x in w:
			if fillm[y * w + x] == 1: continue
			if (x > 0 and fillm[y * w + x - 1] == 1) or (x < w - 1 and fillm[y * w + x + 1] == 1) or (y > 0 and fillm[(y - 1) * w + x] == 1) or (y < h - 1 and fillm[(y + 1) * w + x] == 1): img.set_pixel(x, y, col)

# ------------------------------------------------------------------ light
static func flash(parent: Node, at: Vector2, col: Color, k := 1.0, dur := 0.25, energy := 1.0) -> LightSpot:
	## A brief light where an effect burns or strikes: it lights the ground round it at night and glows a moment by day, then dies away.
	if Lighting.me == null or parent == null or not parent.is_inside_tree(): return null
	var l := Lighting.spot(parent, "magic", at, k, Color(col.r, col.g, col.b, 1.0)); l.energy = energy; l.pulse = 0.0
	var tw := l.create_tween(); tw.tween_property(l, "energy", 0.0, dur).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); tw.tween_callback(l.queue_free)
	return l

static func glow(parent: Node, at: Vector2, col: Color, k := 1.0, energy := 0.8) -> LightSpot:
	## A steady light carried by an effect for as long as it lasts (a fireball, a totem's stone): freed with it.
	if Lighting.me == null or parent == null: return null
	var l := Lighting.spot(parent, "magic", at, k, Color(col.r, col.g, col.b, 1.0)); l.energy = energy; return l

# ------------------------------------------------------------------ shadows for things that move
## Contact shadows drawn at each size (assets/fx/shadows.png): no blob is stretched to fit. The width of each, left to right.
const SHADOW_W := [8, 12, 16, 20, 24, 32, 40, 48, 64]
const SHADOW_H := [3, 4, 5, 6, 7, 9, 11, 13, 16]
static var _shadows := {}
static func shadow(width: float) -> Texture2D:
	## The drawn contact shadow nearest a width in pixels.
	var bi := 0; var bd := 1e9
	for i in SHADOW_W.size():
		if absf(SHADOW_W[i] - width) < bd: bd = absf(SHADOW_W[i] - width); bi = i
	if _shadows.has(bi): return _shadows[bi]
	var x := 0
	for i in bi: x += SHADOW_W[i] + 2
	var at := AtlasTexture.new(); at.atlas = load("res://assets/fx/shadows.png"); at.region = Rect2(x, 0, SHADOW_W[bi], SHADOW_H[bi]); _shadows[bi] = at; return at

static func pool_tex(w: int, h: int) -> ImageTexture:
	## A pool of light on the ground, w x h, in whole pixels: three bands, each a step brighter toward the middle (white: it is tinted
	## and added over the ground by whoever lays it). Made once for each size.
	w = maxi(3, w); h = maxi(2, h)
	return baked("pool|%d|%d" % [w, h], w, h, func(img: Image) -> void:
		var cx := w / 2; var cy := h / 2
		for band in [[1.0, 0.20], [0.7, 0.36], [0.4, 0.55]]:
			fill_img(img, disc_spans(cx, cy, (w - 1) * 0.5 * float(band[0]), (h - 1) * 0.5 * float(band[0])), Color(1, 1, 1, float(band[1]))))

static var _flash_mat: ShaderMaterial
static func flash_mat() -> ShaderMaterial:
	## The hit flash: whatever the sprite is, it shows as one clean white silhouette (the palette's white), its own shape kept.
	if _flash_mat == null:
		var sh := Shader.new(); sh.code = "shader_type canvas_item;\nvoid fragment() { COLOR = vec4(1.0, 1.0, 1.0, texture(TEXTURE, UV).a * clamp(COLOR.a, 0.0, 1.0)); }"
		_flash_mat = ShaderMaterial.new(); _flash_mat.shader = sh
	return _flash_mat

static func flash_on(spr: CanvasItem, on: bool) -> void:
	## Lays the hit flash over a sprite while `on`, and gives back whatever material it had before when it ends.
	var m := flash_mat()
	if on and spr.material != m: spr.set_meta("fx_mat0", spr.material); spr.material = m
	elif not on and spr.material == m: spr.material = spr.get_meta("fx_mat0", null)

static func unchecker(img: Image) -> void:
	## Breaks every 2 x 2 checker (a b / b a) that turning a shape to an angle leaves where two tones meet on a slant: the odd corner
	## takes its neighbour's colour. A few passes; a picture with none is left as it is.
	var w := img.get_width(); var h := img.get_height()
	for pass_i in 3:
		var hit := false
		for y in h - 1:
			for x in w - 1:
				var p := img.get_pixel(x, y); var q := img.get_pixel(x + 1, y); var r := img.get_pixel(x, y + 1); var s := img.get_pixel(x + 1, y + 1)
				if p.a > 0.0 and q.a > 0.0 and r.a > 0.0 and s.a > 0.0 and p == s and q == r and p != q: img.set_pixel(x + 1, y, p); hit = true
		if not hit: break
