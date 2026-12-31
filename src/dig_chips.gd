class_name DigChips
extends Node2D
## What flies off when a pick strikes: bits of whatever it struck, thrown back at you, that bounce once on the floor and lie there a moment.
const G_ := 420.0
var bits: Array = []            # [where, how high, speed over the ground, speed up, size, color, how long it stays]
static func burst(w, at: Vector2, dir: Vector2, cols: Array, n: int, broke: bool) -> void:
	var c := DigChips.new(); c.position = at; c.z_index = 1
	for k in n:
		var a := (-dir).rotated(randf_range(-1.3, 1.3)) if dir != Vector2.ZERO else Vector2.from_angle(randf() * TAU); var s := randf_range(16.0, 62.0 if broke else 44.0)
		c.bits.append([Vector2(randf_range(-6, 6), randf_range(-5, 5)), randf_range(3.0, 12.0), a * s * Vector2(1.0, 0.7), randf_range(20.0, 90.0 if broke else 60.0), randi_range(1, 3 if broke else 2), Color(String(cols[randi() % cols.size()])), randf_range(0.35, 0.75)])
	w.ents.add_child(c)
func _process(dt: float) -> void:
	var left := false
	for b in bits:
		if b[6] <= 0.0: continue
		left = true; b[6] -= dt; b[0] += b[2] * dt; b[1] += b[3] * dt; b[3] -= G_ * dt
		if b[1] <= 0.0 and b[3] < 0.0: b[1] = 0.0; b[3] = -b[3] * 0.32 if b[3] < -40.0 else 0.0; b[2] *= 0.45
	if not left: queue_free(); return
	queue_redraw()
func _draw() -> void:
	for b in bits:
		if b[6] <= 0.0: continue
		var p: Vector2 = (b[0] as Vector2 - Vector2(0, b[1])).round(); var s := float(b[4]); var c: Color = b[5]; c.a = clampf(b[6] * 6.0, 0.0, 1.0); draw_rect(Rect2(p, Vector2(s, s)), c)
		if s > 2.0: draw_rect(Rect2(p, Vector2(s, 1.0)), c.lightened(0.25))
