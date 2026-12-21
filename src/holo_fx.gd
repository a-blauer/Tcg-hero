class_name HoloFx
extends ColorRect
## 1.5.1: the film on a holographic card. A shader over the card's picture and its border reads what is drawn under it and lays a
## prism foil on it, the way a real holo catches the light:
##  - bands of rainbow colour run across the foil at a slant, in six colours with a dithered edge between each (pixel art, no smooth
##    gradients), with a slow ripple in them like pressed foil;
##  - the colours slide as the card tilts: toward the pointer when it is over the card, a slow sway when it is not;
##  - a bright band of light sweeps across where the light catches it, and glitter pixels wink on and off;
##  - the film shows strongest on the light parts of the picture and only faintly on the dark, as foil under ink does.
## Two layers: one multiplies the foil's colour into the card (so dark ink stays dark), one adds its light.
## over() puts one on a card; win is the picture window in the card's own pixels, border how many pixels of its edge carry foil too.

const HEAD := """shader_type canvas_item;
render_mode {MODE};
uniform vec2 px_size = vec2(136.0, 226.0);
uniform vec4 win = vec4(6.0, 24.0, 124.0, 100.0);
uniform float border = 3.0;
uniform vec2 tilt = vec2(0.0);
uniform float strength = 1.0;
uniform float seed = 0.0;

float hash(vec2 p) { return fract(sin(dot(p + seed, vec2(127.1, 311.7))) * 43758.5453); }
float bayer(vec2 p) {
	int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
	float m[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
	return (m[x + y * 4] + 0.5) / 16.0;
}
vec3 pal(int i) {
	if (i == 0) return vec3(1.00, 0.45, 0.58);
	if (i == 1) return vec3(1.00, 0.74, 0.32);
	if (i == 2) return vec3(0.96, 0.95, 0.45);
	if (i == 3) return vec3(0.42, 0.92, 0.58);
	if (i == 4) return vec3(0.40, 0.72, 1.00);
	return vec3(0.74, 0.50, 1.00);
}
void fragment() {
	vec2 p = floor(UV * px_size);
	bool in_win = p.x >= win.x && p.y >= win.y && p.x < win.x + win.z && p.y < win.y + win.w;
	bool in_edge = p.x < border || p.y < border || p.x >= px_size.x - border || p.y >= px_size.y - border;
	float m = (in_win ? 1.0 : (in_edge ? 0.85 : 0.0)) * strength;
	float b = bayer(p);
	// the rainbow: slanted bands that ripple like pressed foil, and slide as the card tilts; a dithered step from each colour to the next
	float ph = dot(p, vec2(0.0105, 0.0060)) + tilt.x * 0.55 + tilt.y * 0.35 + TIME * 0.045
		+ 0.055 * sin(p.y * 0.11 + p.x * 0.05 + TIME * 0.9) + 0.03 * sin(p.x * 0.23 - TIME * 0.6);
	float f = fract(ph) * 6.0; int i0 = int(floor(f)); float fr = f - float(i0);
	vec3 foil = pal(fr > b ? (i0 + 1) % 6 : i0);
	// where the light catches it: a band across the card that follows the tilt, dithered at its edges
	float d = (p.x + (px_size.y - p.y) * 0.55) / (px_size.x + px_size.y * 0.55);
	float c = 0.5 + tilt.x * 0.42 - tilt.y * 0.18 + 0.12 * sin(TIME * 0.55);
	float band = 1.0 - smoothstep(0.02, 0.14, abs(d - c));
	float lit = band > b ? 1.0 : 0.0;
	// glitter: single pixels that wink, more of them where the light is
	float h = hash(p);
	float tw = step(0.989 - band * 0.03, h) * step(0.55, sin(TIME * 5.0 + h * 90.0));
{BODY}
}
"""
const MUL := """	// over what is printed: the colour of the foil, strong on the light parts of the picture and hardly at all on its dark ink
	COLOR = vec4(mix(vec3(1.0), mix(foil, vec3(1.0), 0.18), 0.52 * m), 1.0);"""
const ADD := """	// and the light off it: a little of the foil's colour everywhere, the bright band, and the glitter
	vec3 add = foil * 0.07 + foil * lit * 0.20 + vec3(lit * 0.09) + vec3(1.0, 0.98, 0.92) * tw * 0.85;
	COLOR = vec4(add * m, 1.0);"""
static var _mul: Shader = null
static var _add: Shader = null
var host: Control = null
var tilt := Vector2.ZERO
var t := 0.0

static func over(parent: Control, card_size: Vector2, win: Rect2, border := 3.0, strength := 1.0, seed := 0.0) -> HoloFx:
	## Lays the film over a card drawn in parent (at its 0,0, card_size big). Returns the top layer; clear() takes the film off.
	if _mul == null: _mul = Shader.new(); _mul.code = HEAD.replace("{MODE}", "blend_mul").replace("{BODY}", MUL); _add = Shader.new(); _add.code = HEAD.replace("{MODE}", "blend_add").replace("{BODY}", ADD)
	var top: HoloFx = null
	for sh in [_mul, _add]:
		var h := HoloFx.new(); h.host = parent; h.name = "Holo"; h.mouse_filter = Control.MOUSE_FILTER_IGNORE; h.position = Vector2.ZERO; h.size = card_size
		var mat := ShaderMaterial.new(); mat.shader = sh; h.material = mat
		mat.set_shader_parameter("px_size", card_size); mat.set_shader_parameter("win", Vector4(win.position.x, win.position.y, win.size.x, win.size.y))
		mat.set_shader_parameter("border", border); mat.set_shader_parameter("strength", strength); mat.set_shader_parameter("seed", seed)
		parent.add_child(h); top = h
	return top

static func clear(parent: Control) -> void:
	for n in parent.get_children():
		if n is HoloFx: parent.remove_child(n); n.queue_free()

func _process(dt: float) -> void:
	if not is_visible_in_tree(): return
	t += dt
	var aim := Vector2(sin(t * 0.7) * 0.4, cos(t * 0.53) * 0.25)                     # at rest: a slow sway, as a card held in the hand
	if host != null and is_instance_valid(host):
		var m := host.get_local_mouse_position(); var sz := size
		if Rect2(Vector2(-24, -24), sz + Vector2(48, 48)).has_point(m): aim = ((m - sz * 0.5) / (sz * 0.5)).clamp(Vector2(-1, -1), Vector2(1, 1))      # tilted toward the pointer
	tilt = tilt.lerp(aim, 1.0 - exp(-dt * 5.0))
	(material as ShaderMaterial).set_shader_parameter("tilt", tilt)
