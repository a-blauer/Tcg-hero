class_name ChargeGlow
extends Node2D
## 1.13.0: an attack being charged, so that it reads from any side, with the weapon in plain view or behind your back: a ring on the ground round your feet
## that fills from behind you to the front, and light drawn in to the weapon from all round. Full, the ring closes, turns gold and beats.
## It stands behind the figure (Player, RemotePlayer) and is told how far along it is, where the weapon's point is and in what colour.
var k := 0.0
var tip := Vector2.ZERO
var ramp := "magic_gold"
var t := 0.0
var full_t := 0.0
func show_charge(k_: float, tip_: Vector2, ramp_: String, dt: float) -> void:
	if k_ <= 0.0 and k <= 0.0: visible = false; return
	full_t = full_t + dt if k_ >= 1.0 else 0.0; k = k_; tip = tip_; ramp = ramp_; t += dt; visible = k > 0.0; queue_redraw()
func _draw() -> void:
	if k <= 0.0: return
	var ci := get_canvas_item(); var full := k >= 1.0; var beat := full and int(full_t * 9.0) % 2 == 0; var rx := 15.0 + (2.0 if beat else 0.0); var ry := 6.0 + (1.0 if beat else 0.0); var at := Vector2(0, 2)
	FxDraw.ring(ci, at, 16.0, 7.0, 3, FxDraw.c("shadow", 0, 0.42 * minf(1.0, k * 4.0)))
	if full:
		FxDraw.ring(ci, at, rx, ry, 2, FxDraw.c("magic_gold", 4 if beat else 3))
		if full_t < 0.16: FxDraw.ring(ci, at, 16.0 + full_t * 90.0, 7.0 + full_t * 40.0, 1, FxDraw.c("magic_gold", 4, 1.0 - full_t / 0.16))
	else:
		var a := PI * k; FxDraw.ring(ci, at, 15.0, 6.0, 2, FxDraw.c(ramp, 3), -PI / 2 - a, -PI / 2 + a)      # from behind you round both sides to the front
		for s in [-1.0, 1.0]: FxDraw.px(ci, (at + Vector2(cos(-PI / 2 + a * s) * 15.0, sin(-PI / 2 + a * s) * 6.0)).round() - Vector2(1, 1), FxDraw.c(ramp, 4), 2)
	for i in 9:                                                         # and what it is filled with
		var ph := fposmod(t * (1.5 + k) + i / 9.0, 1.0); var d := Vector2.from_angle(i * 2.4 + ph * 1.3) * lerpf(27.0, 1.0, ph * ph); if ph < 0.12: continue
		FxDraw.px(ci, (tip + d).round(), FxDraw.c("magic_gold" if full else ramp, 3 if ph < 0.6 else 4, minf(1.0, 0.35 + ph)), 2 if ph > 0.45 and k > 0.35 else 1)
