class_name HoloFx
extends ColorRect
## 1.7.0: the foil on a holographic card, made over. A real foil is stamped with a pattern, and every little piece of the pattern faces its
## own way, so as the card tilts the pieces light up one after another. Each rarity has its own stamping: fine laser lines (Common and
## Uncommon), bubbles and stars (Rare), cracked ice (Epic), a sunburst (Mythic), rings on water (spells).
##  - it follows the pointer when that is over the card, and sways slowly when it is not;
##  - it shines round the creature, not over it: the middle of the picture stays clear;
##  - the colours are flat and hard-edged, like the rest of the art. Nothing is dithered: that is what used to make it look muddy;
##  - now and then one clean streak of light crosses the whole card.
## Two layers: one tints what is printed (so ink stays ink), one adds the light. over() puts one on a card; win is the picture's window in
## the card's own pixels, border how many pixels of its edge carry foil too, kind the stamping.

const HEAD := """shader_type canvas_item;
render_mode {MODE};
uniform vec2 px_size = vec2(136.0, 226.0);
uniform vec4 win = vec4(6.0, 24.0, 124.0, 100.0);
uniform float border = 3.0;
uniform vec2 tilt = vec2(0.0);
uniform float strength = 1.0;
uniform float seed = 0.0;
uniform int kind = 0;
uniform float grain = 1.0;

float h1(vec2 p) { p = fract((p + seed * 0.37) * vec2(0.1031, 0.1130)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 57.31); }
vec3 rainbow(float h) {
	h = floor(fract(h) * 14.0) / 14.0;
	return clamp(0.56 + 0.52 * cos(6.28318 * (h + vec3(0.0, 0.67, 0.33))), 0.0, 1.0);
}
// a piece of the stamping at a pixel: x, y two random numbers of that piece, z 1 on its bright edge, w how much foil it carries
vec4 piece(vec2 p, vec2 mid) {
	if (kind == 0) {                                   // laser lines, a slant of hair-fine rules
		float s = p.x + floor(p.y * 0.5); float id = floor(s / 6.0);
		return vec4(h1(vec2(id, 3.0)), h1(vec2(id, 9.0)), step(mod(s, 6.0), 0.9), 0.75);
	}
	if (kind == 1) {                                   // bubbles, big ones and small, some with a star in them
		vec4 best = vec4(h1(floor(p / 40.0)), 0.5, 0.0, 0.18);
		for (int l = 0; l < 2; l++) {
			float g = l == 0 ? 19.0 : 11.0;
			vec2 c = floor(p / g);
			for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
				vec2 k = c + vec2(float(x), float(y)); float a = h1(k + float(l) * 41.0); float b = h1(k.yx + 7.0 + float(l) * 13.0);
				vec2 o = (k + 0.5 + (vec2(a, b) - 0.5) * 0.7) * g; float r = floor(g * mix(0.14, 0.42, fract(a * 7.3)));
				float d = length(p - floor(o));
				if (d < r + 0.5) best = vec4(a, b, step(r - 0.8, d), 1.0);
				vec2 q = abs(p - floor(o));
				if (r > 5.0 && b > 0.5 && q.x + q.y < r * 0.7 && min(q.x, q.y) < 0.9) best = vec4(b, a, 1.0, 1.0);
			}
		}
		return best;
	}
	if (kind == 2) {                                   // cracked ice: shards with a bright crack between them
		vec2 c = floor(p / 17.0); float d1 = 1e9; float d2 = 1e9; vec2 id = vec2(0.0);
		for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
			vec2 k = c + vec2(float(x), float(y)); vec2 o = (k + vec2(h1(k), h1(k.yx + 5.0))) * 17.0; vec2 v = p - o; float d = abs(v.x) * 0.9 + abs(v.y) + 0.35 * length(v);
			if (d < d1) { d2 = d1; d1 = d; id = k; } else if (d < d2) d2 = d;
		}
		return vec4(h1(id + 2.0), h1(id.yx + 11.0), step(d2 - d1, 1.7), 1.0);
	}
	vec2 v = p - mid;
	if (kind == 3) {                                   // a sunburst from behind the creature
		float a = atan(v.y, v.x) / 6.28318 + 0.5; float id = floor(a * 34.0); float r = floor((length(v) + h1(vec2(id, 1.0)) * 30.0) / 26.0);
		return vec4(h1(vec2(id, 2.0)), h1(vec2(id, r)), step(fract(a * 34.0) * length(v) * 0.185, 0.9), 1.0);
	}
	float rr = length(v * vec2(1.0, 1.15)); float ring = floor(rr / 7.0); float seg = floor((atan(v.y, v.x) / 6.28318 + 0.5) * (6.0 + ring * 2.0) + h1(vec2(ring, 4.0)) * 5.0);      // rings on water, each broken into arcs
	return vec4(h1(vec2(ring, seg)), h1(vec2(seg, ring + 9.0)), step(mod(rr, 7.0), 1.0), 0.85);
}
void fragment() {
	vec2 p = floor(UV * px_size);
	bool in_win = p.x >= win.x && p.y >= win.y && p.x < win.x + win.z && p.y < win.y + win.w;
	bool in_edge = p.x < border || p.y < border || p.x >= px_size.x - border || p.y >= px_size.y - border;
	vec2 mid = floor(win.xy + win.zw * 0.5); vec2 q = (p - mid) / (win.zw * 0.5);
	// the streak: every few seconds one clean band of light runs across the card
	float d = p.x + p.y * 0.45; float run = fract(TIME * 0.16 + seed * 0.13) * 3.2 * (px_size.x + px_size.y * 0.45) - 40.0;
	float streak = (d > run && d < run + 9.0 * grain) || (d > run + 13.0 * grain && d < run + 16.0 * grain) ? 1.0 : 0.0;
	vec3 tint = vec3(1.0); vec3 light = vec3(0.0);
	if (px_size.x > 100.0 && kind < 4 && (length(p - vec2(15.0, 126.0)) < 12.0 || length(p - vec2(120.0, 126.0)) < 12.0 || length(p - vec2(118.0, 36.0)) < 10.5)) in_win = false;      // never over the attack, the health or the element
	if (in_win) {
		vec4 c = piece(p / grain, mid / grain);
		float clear = mix(0.22, 1.0, smoothstep(0.30, 0.85, length(q * vec2(1.0, 1.08))));      // round the creature, not over it
		vec2 n = vec2(cos(c.x * 6.28318), sin(c.x * 6.28318));                                 // the way this piece faces
		float face = dot(n, tilt) * 1.15 + 0.34 * sin(TIME * 0.8 + c.y * 6.28318);
		float lit = floor(smoothstep(-0.05, 0.62, face) * 4.0) / 4.0;
		vec3 hue = rainbow(c.y * 0.30 + dot(p, vec2(0.0062, 0.0040)) + tilt.x * 0.45 + tilt.y * 0.30 + TIME * 0.03);
		float w = c.w * clear * strength;
		tint = mix(vec3(1.0), hue * 0.85 + 0.15, (0.20 + 0.34 * lit) * w);
		light = hue * (0.06 + 0.34 * lit) * w + (hue * 0.5 + 0.5) * c.z * (0.07 + 0.42 * lit) * w;
		// stars: a few four-pointed glints that open and close
		vec2 g = floor(p / (23.0 * grain)); vec2 o = floor((g + 0.2 + 0.6 * vec2(h1(g + 71.0), h1(g.yx + 37.0))) * 23.0 * grain); vec2 s = abs(p - o);
		float tw = max(0.0, sin(TIME * (0.9 + h1(g + 5.0)) + h1(g + 3.0) * 40.0) * 1.6 - 0.75); float arm = floor(tw * 5.0 * grain);
		if (h1(g + 19.0) > 0.45 && ((s.x < 0.5 && s.y <= arm) || (s.y < 0.5 && s.x <= arm) || (s.x + s.y <= floor(arm * 0.4))) && arm >= 1.0) light += vec3(0.85, 0.87, 0.95) * mix(0.4, 1.0, clear) * strength;
		light += vec3(0.20) * streak * mix(0.45, 1.0, clear) * strength;
	} else if (in_edge) {                                // the rim: the whole rainbow runs round it, brightest where the light falls
		float a = (p.x + p.y) * 0.008 + tilt.x * 0.6 + tilt.y * 0.4 + TIME * 0.06; vec3 hue = rainbow(a);
		float spot = 0.5 + 0.5 * cos((p.x / px_size.x - 0.5 - tilt.x * 0.5) * 3.2) * cos((p.y / px_size.y - 0.5 - tilt.y * 0.5) * 3.2);
		tint = mix(vec3(1.0), hue, 0.55 * strength); light = (hue * (0.10 + 0.34 * spot) + vec3(0.35) * streak) * strength;
	} else light = vec3(0.10) * streak * strength;
{BODY}
}
"""
const MUL := """	COLOR = vec4(tint, 1.0);"""
const ADD := """	COLOR = vec4(light, 1.0);"""
static var _mul: Shader = null
static var _add: Shader = null
var host: Control = null
var tilt := Vector2.ZERO
var t := 0.0

static func over(parent: Control, card_size: Vector2, win: Rect2, border := 3.0, strength := 1.0, seed := 0.0, kind := 0, grain := 1.0) -> HoloFx:
	## Lays the film over a card drawn in parent (at its 0,0, card_size big). Returns the top layer; clear() takes the film off.
	if _mul == null: _mul = Shader.new(); _mul.code = HEAD.replace("{MODE}", "blend_mul").replace("{BODY}", MUL); _add = Shader.new(); _add.code = HEAD.replace("{MODE}", "blend_add").replace("{BODY}", ADD)
	var top: HoloFx = null
	for sh in [_mul, _add]:
		var h := HoloFx.new(); h.host = parent; h.name = "Holo"; h.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.position = Vector2.ZERO; h.size = card_size
		var mat := ShaderMaterial.new(); mat.shader = sh; h.material = mat
		mat.set_shader_parameter("px_size", card_size); mat.set_shader_parameter("win", Vector4(win.position.x, win.position.y, win.size.x, win.size.y))
		mat.set_shader_parameter("border", border); mat.set_shader_parameter("strength", strength); mat.set_shader_parameter("seed", seed); mat.set_shader_parameter("kind", kind); mat.set_shader_parameter("grain", grain)
		parent.add_child(h); top = h
	return top

static func kind_of(card: Dictionary) -> int:
	## Which stamping a card's foil has: by its rarity, and spells their own.
	return 4 if card.has("spell") else [0, 0, 1, 2, 3][clampi(int(card.get("v", 0)), 0, 4)]

static func clear(parent: Control) -> void:
	for n in parent.get_children():
		if n is HoloFx: parent.remove_child(n); n.queue_free()

func _process(dt: float) -> void:
	if not is_visible_in_tree(): return
	t += dt
	var aim := Vector2(sin(t * 0.7) * 0.65, cos(t * 0.53) * 0.45)                     # at rest: a slow sway, as a card held in the hand
	if host != null and is_instance_valid(host):
		var m := host.get_local_mouse_position(); var sz := size
		if Rect2(Vector2(-24, -24), sz + Vector2(48, 48)).has_point(m): aim = ((m - sz * 0.5) / (sz * 0.5)).clamp(Vector2(-1, -1), Vector2(1, 1))      # tilted toward the pointer
	tilt = tilt.lerp(aim, 1.0 - exp(-dt * 5.0))
	(material as ShaderMaterial).set_shader_parameter("tilt", tilt)
