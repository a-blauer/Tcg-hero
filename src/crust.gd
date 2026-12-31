class_name Crust
## 2.0.1: The dirt caked on a card that has lain in the ground. The card lies face up under it, and nothing shows through until it comes off: in whole
## clods, each when the dirt round its middle is worn thin enough (THIN to HARD), then a film of dust that wipes away like the dust on any worn card.
##   over(): the dirt over a card on the bench, drawn by a shader from how thick it lies: thick, a picture of GW x GH numbers (WorkRestore keeps them).
##   small(w, h, n): the same dirt as a still picture, for the damaged cards in their tray.
## Its colors are the soil and slate of the palette. The light comes from the top left, as everywhere.

const THIN := 0.22                 # a clod holds on until the dirt is this thin,
const HARD := 0.44                 # or this. Whatever lies thicker than HARD everywhere hides the card whole
const CLOD := 12.0                 # about how many pixels a clod is across
const CODE := "shader_type canvas_item;
render_mode unshaded;
uniform sampler2D thick : filter_linear, repeat_disable;
uniform float seed = 0.0;
uniform vec4 soil[8] : source_color;
uniform vec4 stone[4] : source_color;
const vec2 SZ = vec2(136.0, 226.0);
const float CLOD = 12.0;
float h1(vec2 p) { p = fract((p + seed * 0.37) * vec2(0.1031, 0.1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 57.31); }
vec2 mid(vec2 k) { return (k + 0.1 + 0.8 * vec2(h1(k), h1(k.yx + 5.0))) * CLOD; }
// the clod a pixel is part of, and how far the pixel is from its edge
vec3 clod(vec2 p) {
	vec2 c = floor(p / CLOD); float d1 = 1e9; float d2 = 1e9; vec2 id = vec2(0.0);
	for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
		vec2 k = c + vec2(float(x), float(y)); vec2 v = p - mid(k); float d = length(v * vec2(1.0, 1.25)) + 0.9 * sin(v.x * 0.9 + v.y * 1.3 + k.x * 2.0);
		if (d < d1) { d2 = d1; d1 = d; id = k; } else if (d < d2) d2 = d;
	}
	return vec3(id, d2 - d1);
}
bool holds(vec2 p, vec2 k) {
	if (p.x < 0.0 || p.y < 0.0 || p.x >= SZ.x || p.y >= SZ.y) return false;
	vec2 at = clamp(mix(p, mid(k), 0.65), vec2(1.0), SZ - 2.0); return texture(thick, (at + 0.5) / SZ).r > mix(0.22, 0.44, h1(k + 3.0));
}
float soft(vec2 p) { vec2 c = floor(p); vec2 f = p - c; f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(c), h1(c + vec2(1.0, 0.0)), f.x), mix(h1(c + vec2(0.0, 1.0)), h1(c + 1.0), f.x), f.y); }
void fragment() {
	vec2 p = floor(UV * SZ); vec3 k = clod(p); vec2 q = min(p, SZ - 1.0 - p); vec4 c = vec4(0.0);
	if (q.x + q.y < 2.0) discard;
	if (holds(p, k.xy)) {
		vec2 a = p - 1.0; vec2 b = p + 1.0; vec3 ka = clod(a); vec3 kb = clod(b); float r = h1(k.xy + 9.0); float n = soft(p / 34.0 + 7.0); int s = 3;
		if (r < 0.24) s = 2; else if (r > 0.78) s = 4;
		if (n > 0.66) s += 1; else if (n < 0.30) s -= 1;
		bool lit = ka.xy != k.xy || !holds(a, ka.xy); bool dim = kb.xy != k.xy || !holds(b, kb.xy); float g = h1(p * 1.7 + 40.0);
		if (k.z < 1.1) s = 1; else if (lit) s += 1; else if (dim) s -= 1; else if (g > 0.96) s += 1; else if (g < 0.05) s -= 1;
		c = soil[clamp(s, 0, 6)];
		vec2 pc = floor(p / 21.0); vec2 pm = floor((pc + 0.2 + 0.6 * vec2(h1(pc + 60.0), h1(pc.yx + 71.0))) * 21.0); float pr = 1.4 + 1.5 * h1(pc + 80.0);      // here and there a pebble
		if (h1(pc + 50.0) > 0.5) {
			vec2 v = p - pm; float d = length(v * vec2(0.9, 1.1));
			if (d <= pr) c = stone[v.x + v.y < -pr * 0.5 ? 3 : (v.x + v.y > pr * 0.7 ? 1 : 2)]; else if (length((v - 1.0) * vec2(0.9, 1.1)) <= pr) c = soil[1];
		}
	} else {
		float g = texture(thick, (p + 0.5) / SZ).r;                    // the film of dust that is left where a clod has come off
		if (g > 0.2) c = vec4(soil[5].rgb, g < 0.5 ? 0.42 : 0.56);
		vec2 a = p - 1.0; vec2 a2 = p - 2.0; float sh = holds(a, clod(a).xy) ? 0.55 : (holds(a2, clod(a2).xy) ? 0.3 : 0.0);      // and the shadow of the dirt still standing beside it
		if (sh > 0.0) { float o = sh + c.a * (1.0 - sh); c = vec4((soil[0].rgb * sh + c.rgb * c.a * (1.0 - sh)) / o, o); }
	}
	COLOR = c;
}"

static var shader: Shader = null
static func over(n: int, thick: Texture2D) -> ColorRect:
	## The dirt over a card of 136 x 226 pixels. n: which dirt it is.
	if shader == null: shader = Shader.new(); shader.code = CODE
	var r := ColorRect.new(); var m := ShaderMaterial.new(); m.shader = shader; r.material = m; r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var soil := PackedColorArray(); var stone := PackedColorArray()
	for i in 8: soil.append(WorkGame.P("soil", i))
	for i in 4: stone.append(WorkGame.P("slate", 2 + i))
	m.set_shader_parameter("thick", thick); m.set_shader_parameter("seed", float(absi(n) % 977)); m.set_shader_parameter("soil", soil); m.set_shader_parameter("stone", stone)
	return r

static var _small := {}
static func small(w: int, h: int, n: int) -> ImageTexture:
	## A card of this size under its dirt, all of it but a worn corner or two where the paper shows. Made once.
	var key := "%d:%d:%d" % [w, h, n]
	if _small.has(key): return _small[key]
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8); var r := RandomNumberGenerator.new(); r.seed = n; var mids := []; var cl := 9.0
	for y in range(-1, int(h / cl) + 2):
		for x in range(-1, int(w / cl) + 2): mids.append([Vector2((x + r.randf_range(0.1, 0.9)) * cl, (y + r.randf_range(0.1, 0.9)) * cl), r.randf()])
	var near := func(p: Vector2) -> Array:
		var d1 := 1e9; var d2 := 1e9; var id := 0
		for i in mids.size():
			var d: float = ((p - (mids[i][0] as Vector2)) * Vector2(1.0, 1.2)).length()
			if d < d1: d2 = d1; d1 = d; id = i
			elif d < d2: d2 = d
		return [id, d2 - d1]
	for y in h:
		for x in w:
			var q := Vector2i(mini(x, w - 1 - x), mini(y, h - 1 - y))
			if q.x + q.y < 2: continue
			if q.x == 0 or q.y == 0: img.set_pixel(x, y, WorkGame.P("ink", 0)); continue
			var k: Array = near.call(Vector2(x, y)); var bare := bool(float(mids[k[0]][1]) > 0.86) and (q.x < 6 or q.y < 6); var s := 3 + (1 if float(mids[k[0]][1]) > 0.6 else (-1 if float(mids[k[0]][1]) < 0.2 else 0))
			if bare: img.set_pixel(x, y, WorkGame.P("ui_paper", 1 if float(k[1]) < 1.2 or q.x < 2 or q.y < 2 else 2)); continue
			if float(k[1]) < 1.0: s = 1
			elif int((near.call(Vector2(x - 1, y - 1)) as Array)[0]) != int(k[0]): s += 1
			elif int((near.call(Vector2(x + 1, y + 1)) as Array)[0]) != int(k[0]): s -= 1
			img.set_pixel(x, y, WorkGame.P("soil", clampi(s, 0, 6)))
	var t := ImageTexture.create_from_image(img); _small[key] = t; return t
