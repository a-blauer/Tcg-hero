class_name DigShaft
extends Node2D
## Daylight that comes down through a hole in the roof of a cavern: a soft pool of it on the ground, dust turning in it, and a light that goes by the hour,
## so that a garden under the shop is bright at noon and blue at night.
var own := Color(0, 0, 0, 0)      # its own color, the same by day and by night: the light of what grows or glows here, where none comes from above
var k := 1.0; var t := 0.0; var motes: Array = []; var light: PointLight2D; var warm: PointLight2D
static var glow: Texture2D
func _ready() -> void:
	z_index = 45
	for i in int(16 * k): motes.append([Vector2(randf_range(-70, 70), randf_range(-60, 40)) * k, randf() * TAU, randf_range(3.0, 8.0)])
	light = LightSpot.new(); light.texture_scale = 2.4 * k; light.color = Color(1.0, 0.97, 0.86); light.energy = 1.0; add_child(light)
	warm = LightSpot.new(); warm.texture_scale = 1.3 * k; warm.color = Color(1.0, 0.95, 0.78); warm.energy = 0.6; add_child(warm)
func _process(dt: float) -> void:
	t += dt; var h := G.hour(); var day := smoothstep(5.0, 7.5, h) * (1.0 - smoothstep(18.5, 21.0, h)); var moon := Color(0.50, 0.62, 1.0)
	if own.a > 0.0:
		light.color = own; light.energy = 0.62 + 0.05 * sin(t * 0.7); warm.color = own.lightened(0.25); warm.energy = 0.22; queue_redraw()
		for m in motes:
			m[0] += Vector2(sin(t * 0.6 + m[1]) * 4.0, -m[2] * 0.6) * dt
			if m[0].y < -60.0 * k: m[0] = Vector2(randf_range(-70, 70) * k, 44.0 * k)
		return
	light.color = moon.lerp(Color(1.0, 0.97, 0.86), day); light.energy = lerpf(0.42, 0.92, day); warm.energy = 0.45 * day; queue_redraw()
	for m in motes: m[0] += Vector2(sin(t * 0.6 + m[1]) * 4.0, m[2]) * dt; if m[0].y > 46.0 * k: m[0] = Vector2(randf_range(-70, 70) * k, -66.0 * k)
func _draw() -> void:
	var a := light.energy
	for m in motes:
		var b := 0.30 + 0.30 * sin(t * 1.3 + m[1] * 3.0); draw_rect(Rect2((m[0] as Vector2).round(), Vector2(1, 1)), Color(light.color.r, light.color.g, light.color.b, b * a))
