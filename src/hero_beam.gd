class_name HeroBeam
extends Node2D
## 1.12.0: the wand's charged attack: a beam of light, there at once from end to end, that thins and breaks up as it fades.
var dir := Vector2.RIGHT
var far := 100.0
var ramp := "magic_violet"
var age := 0.0
const LAST := 0.30
static func fire(w, at: Vector2, dir_: Vector2, far_: float, ramp_: String) -> void:
	var b := HeroBeam.new(); b.position = at; b.dir = dir_.normalized(); b.far = clampf(far_, 6.0, 240.0); b.ramp = ramp_; b.z_index = 2; w.fx_root.add_child(b); Net.hushed += 1
	var n := int(b.far / 34.0) + 1
	for i in n: FxDraw.flash(w.fx_root, at + b.dir * (i * b.far / n), FxDraw.c(ramp_, 3), 0.55, LAST, 1.0)
	FxSheet.play(w.fx_root, "burst_big", at + b.dir * b.far, ramp_, {"world": w}); Net.hushed -= 1
func _process(dt: float) -> void:
	age += dt; queue_redraw()
	if age >= LAST: queue_free()
func _draw() -> void:
	var ci := get_canvas_item(); FxDraw.snap_origin(ci, self); var k := clampf(age / LAST, 0.0, 1.0); var r := FxDraw.ramp(ramp); var n := r.size(); var e := dir * far; var wide := 1.0 - k * k
	var side := dir.orthogonal()
	for q in [[8.0, 1], [6.0, 2], [4.0, 3]]: var w0 := float(q[0]) * wide; if w0 >= 1.0: FxDraw.streak(ci, Vector2.ZERO, e, w0, w0 * 0.8, r[mini(int(q[1]), n - 1)])
	if k < 0.75: FxDraw.streak(ci, Vector2.ZERO, e, maxf(1.0, 2.6 * wide), maxf(1.0, 2.0 * wide), FxDraw.c("foam", 2))
	var m := int(far / 13.0)
	for i in m:                                                        # two threads winding round it, and motes coming off
		var u := (i + 0.5) / m; var s := sin(u * 16.0 - age * 34.0) * (5.0 + 5.0 * k); FxDraw.px(ci, e * u + side * s, r[n - 1], 2 if k < 0.4 else 1); FxDraw.px(ci, e * u - side * s, r[mini(3, n - 1)], 1)
