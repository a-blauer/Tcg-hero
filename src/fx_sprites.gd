class_name FxSprites
## 0.92.0: the small pictures the hero's abilities throw (a ball of fire, a barbed hook, a knife), drawn once at each of 32 angles
## from plain shapes and kept, in the palette's colours: a thing that turns is drawn at its angle, never a sprite turned on screen
## (which breaks its pixels). Also the storm totem, and the spirit colouring the wolf and the elk are shown in.

const ANGLES := 32
static var _cache := {}
static var _spirit_shader: Shader

static func _P(pts: Array) -> PackedVector2Array:
	var out := PackedVector2Array()
	for i in range(0, pts.size(), 2): out.append(Vector2(pts[i], pts[i + 1]))
	return out

static func raster(layers: Array, S: int, ang: float, outline := "dark", upright := false) -> Image:
	## Shapes laid along a line of flight (+x forward, +y to its right), turned to `ang` and filled pixel by pixel: the first layer
	## that covers a pixel's middle colours it (layers in ShotLook's form). outline: "dark" puts a 1 px rim round it in a dark step
	## of whatever colour it borders (the guide's selective outline), "" none.
	S = S | 1
	var img := Image.create(S, S, false, Image.FORMAT_RGBA8); var d := Vector2(cos(ang), sin(ang)); var n := Vector2(-d.y, d.x)
	if upright and d.x < -0.01: n = -n
	var got := PackedByteArray(); got.resize(S * S)
	for y in S:
		for x in S:
			var p := Vector2(x + 0.5 - S * 0.5, y + 0.5 - S * 0.5); var q := Vector2(p.dot(d), p.dot(n))
			for ly in layers:
				if ShotLook._in(ly, q): img.set_pixel(x, y, ly[ly.size() - 1]); got[y * S + x] = 1; break
	if outline == "dark":
		var out := img.duplicate()
		for y in S:
			for x in S:
				if got[y * S + x] == 1: continue
				var best := Color(0, 0, 0, 0); var bl := 9.0
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var xx: int = x + o.x; var yy: int = y + o.y
					if xx < 0 or yy < 0 or xx >= S or yy >= S or got[yy * S + xx] == 0: continue
					var c := img.get_pixel(xx, yy)
					if c.get_luminance() < bl: bl = c.get_luminance(); best = c
				if best.a > 0.0: out.set_pixel(x, y, FxDraw.dark_of(best))
		img = out
	FxDraw.unchecker(img)
	return img

static func _bake(key: String, make: Callable) -> ImageTexture:
	if _cache.has(key): return _cache[key]
	var t := ImageTexture.create_from_image(make.call()); _cache[key] = t; return t

static func _ai(ang: float) -> int: return posmod(int(roundf(ang / TAU * ANGLES)), ANGLES)

static func fireball(ang: float, fr: int) -> ImageTexture:
	## A ball of fire: a white-hot heart, a yellow and orange head, and three tongues of flame licking back from it that flicker
	## (four frames). Its rim is the fire's own dark red, not a black line: it is light, not a solid thing.
	var ai := _ai(ang); fr = posmod(fr, 4)
	return _bake("fire|%d|%d" % [ai, fr], func() -> Image:
		var F := func(s: int) -> Color: return FxDraw.c("fire", s)
		var j: Array = [[0.0, 0.0, 0.0, 0.0], [0.6, -1.0, 0.9, -0.6], [-0.4, 0.7, -0.9, 0.8], [0.5, -0.5, 0.6, -1.1]][fr]; var a := float(j[0])
		var tail := _P([1.6, -3.9, -5.0 + float(j[1]), -3.6 + a, -8.8 + float(j[2]), -3.1, -6.2 + float(j[3]), -1.3, -10.6 + float(j[2]), 0.3 * a, -6.2 + float(j[3]), 1.3, -8.8 + float(j[2]), 3.1, -5.0 + float(j[1]), 3.6 - a, 1.6, 3.9])
		var rim := PackedVector2Array()
		for p in tail: rim.append(p * 1.14 + Vector2(-0.4, 0))
		var lick := _P([1.4, -1.8, -4.6 + float(j[2]) * 0.5, 0.4 * a, 1.4, 1.8])
		var layers := [["c", 2.4, -0.7, 1.3, F.call(5)], ["c", 1.8, -0.2, 2.5, F.call(4)], ["p", lick, F.call(4)], ["c", 1.3, 0.0, 3.7, F.call(3)], ["p", tail, F.call(2)],
			["c", 1.3, 0.0, 4.6, F.call(1)], ["p", rim, F.call(1)]]
		return raster(layers, 23, ai * TAU / ANGLES, ""))

static func hook(ang: float) -> ImageTexture:
	## A barbed iron hook-head: a bright upper bevel and a darker lower one, two barbs, and the eye the chain runs through.
	var ai := _ai(ang)
	return _bake("hook|%d" % ai, func() -> Image:
		var S := func(s: int) -> Color: return FxDraw.c("steel", s)
		var layers := [["p", _P([6.4, 0, 1.6, -2.8, 2.6, 0]), S.call(5)], ["p", _P([6.4, 0, 2.6, 0, 1.6, 2.8]), S.call(3)],
			["l", 2.0, -2.4, -0.6, -3.4, 0.5, S.call(3)], ["l", 2.0, 2.4, -0.6, 3.4, 0.5, S.call(2)],
			["l", -3.4, 0, 2.2, 0, 0.75, FxDraw.c("iron", 3)], ["r", -4.4, 0, 0.6, 1.6, FxDraw.c("iron", 4)]]
		return raster(layers, 15, ai * TAU / ANGLES))

static func knife(ang: float) -> ImageTexture:
	## A throwing knife: a lit bevel and a shaded one along the blade, a brass guard, a dark grip, and a bead of poison on its edge.
	var ai := _ai(ang)
	return _bake("knife|%d" % ai, func() -> Image:
		var layers := [["l", 1.2, 0.9, 4.8, 0.3, 0.35, FxDraw.c("magic_green", 3)], ["p", _P([6.6, 0, 0.6, -1.6, -0.6, -1.3, -0.6, 0]), FxDraw.c("steel", 5)], ["p", _P([6.6, 0, -0.6, 0, -0.6, 1.3, 0.6, 1.6]), FxDraw.c("steel", 3)],
			["l", -1.1, -2.3, -1.1, 2.3, 0.55, FxDraw.c("brass", 3)], ["l", -5.4, 0, -1.6, 0, 0.9, FxDraw.c("wood_dark", 2)], ["c", -6.0, 0, 1.05, FxDraw.c("brass", 4)]]
		return raster(layers, 17, ai * TAU / ANGLES))

static func totem(lit: int) -> ImageTexture:
	## The storm totem: a carved post, round in the light from the top left, two bands and a face cut into it, stub wings, and a
	## storm stone on top that brightens as it pulses (two frames).
	return _bake("totem|%d" % lit, func() -> Image:
		var W := 15; var H := 36; var img := Image.create(W, H, false, Image.FORMAT_RGBA8)
		var wd := func(s: int) -> Color: return FxDraw.c("wood", s)
		for y in range(11, H):                                          # the post: lit on the left, round, shaded on the right
			for x in range(3, 12):
				img.set_pixel(x, y, wd.call(4) if x <= 4 else (wd.call(3) if x <= 7 else (wd.call(2) if x <= 9 else wd.call(1))))
		for by in [16, 26]:                                             # two bands
			for x in range(3, 12): img.set_pixel(x, by, FxDraw.c("bark", 1)); img.set_pixel(x, by + 1, wd.call(4) if x <= 7 else wd.call(3))
		for e in [Vector2i(5, 19), Vector2i(8, 19)]:                    # the face between them
			img.set_pixel(e.x, e.y, FxDraw.c("wood_dark", 0)); img.set_pixel(e.x + 1, e.y, FxDraw.c("wood_dark", 0)); img.set_pixel(e.x, e.y + 1, FxDraw.c("wood_dark", 1)); img.set_pixel(e.x + 1, e.y + 1, FxDraw.c("wood_dark", 1))
		for x in range(5, 10): img.set_pixel(x, 23, FxDraw.c("wood_dark", 0))
		for x in range(0, 3): img.set_pixel(x, 13, wd.call(3)); img.set_pixel(x, 14, wd.call(2))      # stub wings
		for x in range(12, 15): img.set_pixel(x, 13, wd.call(3)); img.set_pixel(x, 14, wd.call(2))
		for x in range(3, 12): img.set_pixel(x, 11, wd.call(3)); img.set_pixel(x, 12, wd.call(4) if x <= 7 else wd.call(3))      # the cap the stone sits in
		var mb := func(s: int) -> Color: return FxDraw.c("magic_blue", clampi(s + lit, 0, 4))
		var rows := [[7, 7], [6, 8], [5, 9], [5, 9], [4, 10], [5, 9], [5, 9], [6, 8], [7, 7]]      # the stone: a cut crystal, lit face and shaded face
		for i in rows.size():
			for x in range(int(rows[i][0]), int(rows[i][1]) + 1): img.set_pixel(x, 2 + i, mb.call(3) if x < 7 else (mb.call(2) if x == 7 else mb.call(1)))
		img.set_pixel(6, 4, FxDraw.c("foam", 2)); img.set_pixel(6, 5, FxDraw.c("foam", 2) if lit else mb.call(3))
		var out := img.duplicate()                                        # the outline: a dark step of what it borders
		for y in H:
			for x in W:
				if img.get_pixel(x, y).a > 0.0: continue
				var best := Color(0, 0, 0, 0); var bl := 9.0
				for o in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
					var xx: int = x + o.x; var yy: int = y + o.y
					if xx < 0 or yy < 0 or xx >= W or yy >= H: continue
					var c := img.get_pixel(xx, yy)
					if c.a > 0.0 and c.get_luminance() < bl: bl = c.get_luminance(); best = c
				if best.a > 0.0: out.set_pixel(x, y, FxDraw.dark_of(best))
		return out)

static func turned(path: String, ang: float, keep := 1.0) -> ImageTexture:
	## A small sprite (a crossbow bolt) drawn at one of 32 angles, once, from its own pixels: each new pixel takes the colour most of
	## its 4 x 4 sample points land on (no smoothing, no new colours), so its outline stays whole at every angle.
	## keep: how much of its length is drawn, from the back (1.23.0: an arrow whose head is in somebody).
	var ai := _ai(ang)
	return _bake("turn|%s|%d" % [path, ai] + ("" if keep >= 1.0 else "|%.2f" % keep), func() -> Image:
		var src: Image = DB.t(path).get_image(); src.convert(Image.FORMAT_RGBA8); var sw := src.get_width(); var sh := src.get_height()
		var S := (int(ceil(sqrt(float(sw * sw + sh * sh)))) + 2) | 1; var img := Image.create(S, S, false, Image.FORMAT_RGBA8)
		var a := ai * TAU / ANGLES; var ca := cos(a); var sa := sin(a)
		for y in S:
			for x in S:
				var votes := {}; var best := Color(0, 0, 0, 0); var bn := 0
				for sy in 4:
					for sx in 4:
						var px := x + (sx + 0.5) / 4.0 - S * 0.5; var py := y + (sy + 0.5) / 4.0 - S * 0.5
						var u := px * ca + py * sa + sw * 0.5; var v := -px * sa + py * ca + sh * 0.5      # back into the sprite's own pixels
						if u < 0.0 or v < 0.0 or u >= sw * keep or v >= sh: continue
						var c := src.get_pixel(int(u), int(v))
						if c.a < 0.5: continue
						var key := c.to_html(); votes[key] = int(votes.get(key, 0)) + 1
						if int(votes[key]) > bn: bn = int(votes[key]); best = c
				if bn >= 6: img.set_pixel(x, y, FxDraw.snap(best))      # in the palette's colours, whatever the sprite was drawn in
		FxDraw.unchecker(img)
		return img)

static func spirit_mat() -> ShaderMaterial:
	## The spirit colouring: each pixel of a creature's own frame takes the step of one teal ramp that matches how light it is, so
	## the wolf and the elk keep every line of their art and read as one cool spirit colour, crisp, not a washed-out tint.
	if _spirit_shader == null:
		_spirit_shader = Shader.new()
		_spirit_shader.code = """shader_type canvas_item;
uniform vec4 c0 : source_color; uniform vec4 c1 : source_color; uniform vec4 c2 : source_color; uniform vec4 c3 : source_color; uniform vec4 c4 : source_color;
uniform float fade = 1.0;
void fragment() {
	vec4 s = COLOR;
	float l = dot(s.rgb, vec3(0.299, 0.587, 0.114));
	vec3 o = l < 0.16 ? c0.rgb : (l < 0.3 ? c1.rgb : (l < 0.48 ? c2.rgb : (l < 0.7 ? c3.rgb : c4.rgb)));
	COLOR = vec4(o, s.a * 0.9 * fade);
}"""
	var m := ShaderMaterial.new(); m.shader = _spirit_shader
	for i in 5: m.set_shader_parameter("c%d" % i, FxDraw.c("magic_teal", i))
	return m
