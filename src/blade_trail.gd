class_name BladeTrail
extends Node2D
## 1.7.0: the trail a blade leaves as it is swung: bright along its outer edge, shaded inward in steps, thin at the tail and torn into
## streaks where it is oldest. Worked out for every whole pixel, so it is as crisp at one angle as at another. The colours are a palette
## ramp: pale steel for a plain weapon, the element's or the region's own for one that has it, gold for an empowered blow.

const CODE := "shader_type canvas_item;
uniform vec4 ramp[7]; uniform float a0; uniform float span; uniform float way; uniform float reach; uniform float width; uniform float age; uniform float seed;
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec2 p = floor(lp) + 0.5; float d = length(p); float a = atan(p.y, p.x);
	float k = mod(way * (a - a0), 6.2831853) / span; float cut = age * 1.15;
	if (k > 1.0 || k < cut || span < 0.05) discard;
	float w = width * pow(k, 0.9) * (1.0 - 0.75 * age) * sqrt(clamp((1.0 - k) * 6.5, 0.05, 1.0)); float dd = reach - d;
	if (dd < 0.0 || dd > w || w < 0.8) discard;
	float q = dd / w; float lane = fract(sin(floor(d) * 12.99 + seed) * 43758.5);
	if (q > 0.38 && lane > 0.42 + 0.6 * k) discard;
	float v = q < 0.24 ? 6.0 : (q < 0.46 ? 5.0 : (q < 0.72 ? 4.0 : 3.0));
	v -= k < 0.28 ? 3.0 : (k < 0.55 ? 1.0 : 0.0); v -= floor(age * 3.0);
	COLOR = vec4(ramp[int(clamp(v, 1.0, 6.0))].rgb, 1.0);
}"
static var _sh: Shader
var m: ShaderMaterial
var ramp_now := ""
var R := 0.0

func _init() -> void:
	if _sh == null: _sh = Shader.new(); _sh.code = CODE
	m = ShaderMaterial.new(); m.shader = _sh; material = m; visible = false

func sweep(o: Vector2, from: float, to: float, reach: float, width: float, age: float, ramp: String) -> void:
	position = o; visible = true
	if ramp != ramp_now:
		ramp_now = ramp; var r := FxDraw.ramp(ramp); var cols := PackedColorArray([r[0]])
		for i in 6: cols.append(r[clampi(int(roundf(i / 5.0 * (r.size() - 1))), 0, r.size() - 1)])
		m.set_shader_parameter("ramp", cols)
	m.set_shader_parameter("a0", from); m.set_shader_parameter("span", absf(to - from)); m.set_shader_parameter("way", signf(to - from) if to != from else 1.0)
	m.set_shader_parameter("reach", roundf(reach)); m.set_shader_parameter("width", width); m.set_shader_parameter("age", age); m.set_shader_parameter("seed", floorf(from * 3.0))
	if R != roundf(reach): R = roundf(reach)
	queue_redraw()

func _draw() -> void:
	FxDraw.snap_origin(get_canvas_item(), self); draw_rect(Rect2(-R - 1, -R - 1, R * 2 + 2, R * 2 + 2), Color.WHITE)
