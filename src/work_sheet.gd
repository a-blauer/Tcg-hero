class_name WorkSheet
extends WorkGame
## The Paper Vat by hand. The mould is in your hand: lower it into the pulp, lift it out when enough has gathered,
## then rock it side to side while the water drains so the sheet lies level. Rock it too hard and the pulp slops off.

const SURF := 150.0             # where the pulp's surface lies
const MW := 140.0               # the mould, side to side
var my := Vector2(170, 70)      # its middle
var thick := 0.0
var cols := PackedFloat32Array()
var phase := 0                  # 0 dipping, 1 draining, 2 done
var drain := 0.0
var want := 0.52
var band := 0.06
var lift_q := 0.0               # how well the lift was timed: shaking the excess off afterwards does not mend a late one
var drips := []
var slop := 0.0                 # how long the hand has been too rough
var rise := 0.0
var wet := 0.0                  # a splash, counting down, where the mould last broke the surface
var wet_x := 0.0
var was_under := false

func begin() -> void:
	view = "side"; steps = ["Dip the frame in the pulp", "Lift it out at the right moment", "Rock it gently to level it as it drains"]; hint = "Lower the frame into the pulp."
	band = 0.06 * ease; cols.resize(14); want = rng.randf_range(0.46, 0.6)

func _mean() -> float:
	var s := 0.0
	for c in cols: s += c
	return s / float(cols.size())
func evenness() -> float:
	var m := _mean(); var dev := 0.0
	if m < 0.02: return 0.0
	for c in cols: dev += absf(c - m)
	return clampf(1.0 - (dev / float(cols.size())) / (m * 0.3), 0.0, 1.0)

func tick(dt: float) -> void:
	var target := Vector2(clampf(mouse.x, 100.0, 240.0), clampf(mouse.y, 40.0, SURF + 36.0))
	if phase == 2: target = Vector2(170, 64)
	var prev := my; my = my.lerp(target, 1.0 - pow(0.0002, dt)); var depth := my.y - SURF; var vx := (my.x - prev.x) / maxf(dt, 0.001)
	wet = maxf(0.0, wet - dt)
	if (depth > 0.0) != was_under: was_under = depth > 0.0; wet = 0.3; wet_x = my.x; Sfx.play("water", 0.35)      # in or out: the surface breaks
	for d in drips.duplicate():
		d.y += 150.0 * dt
		if d.y > SURF: drips.erase(d)
	if phase == 0:
		if depth > 0.0:
			if step == 0: next_step("Hold it under until the needle reaches the green zone, then lift.")
			thick = minf(1.0, thick + dt * (0.2 + 0.26 * clampf(depth / 30.0, 0.0, 1.0)))
		elif depth < -6.0 and thick > 0.06:
			phase = 1; drain = 3.4; var tilt := 1.0 if rng.randf() < 0.5 else -1.0
			for i in cols.size(): cols[i] = thick * (1.0 + tilt * (float(i) / 13.0 - 0.5) * 0.9 + rng.randf_range(-0.22, 0.22))
			lift_q = near(thick, want, band, band * 4.0)
			word(lift_q, "Just right", "Close enough", "Too thick" if thick > want else "Too thin", my + Vector2(0, -16))
			next_step("Rock it gently side to side until the sheet lies level."); Sfx.play("water", 0.6)
	elif phase == 1:
		drain -= dt
		var k := clampf(absf(my.x - prev.x) / 26.0, 0.0, 0.45)
		if k > 0.0:
			var old := cols.duplicate()
			var m := _mean()                                                # rocking runs the pulp into its neighbours and, more slowly, from the deep end to the shallow
			for i in cols.size(): cols[i] = lerpf(lerpf(old[i], (old[maxi(0, i - 1)] + old[i] + old[mini(cols.size() - 1, i + 1)]) / 3.0, k), m, k * 0.12)
		if absf(vx) > 430.0:
			slop += dt
			for i in cols.size(): cols[i] *= 1.0 - 0.7 * dt
			if rng.randf() < dt * 30.0: drips.append({"x": my.x + rng.randf_range(-MW / 2.0, MW / 2.0), "y": my.y + 4.0, "c": 1})
			if slop > 0.15: slop = -0.6; pop("Too rough. Pulp is spilling", my + Vector2(0, -18), RED)
		elif slop > 0.0: slop = 0.0
		elif slop < 0.0: slop = minf(0.0, slop + dt)
		if depth > -2.0:
			for i in cols.size(): cols[i] *= 1.0 - 1.6 * dt
			say("Keep it out of the pulp or the sheet washes off.")
		if rng.randf() < dt * 14.0 * (drain / 3.4): drips.append({"x": my.x + rng.randf_range(-MW / 2.0 + 4.0, MW / 2.0 - 4.0), "y": my.y + 4.0, "c": 0})
		if drain <= 0.0:
			phase = 2; var th := minf(lift_q, near(_mean(), want, band, band * 4.0)); var ev := evenness()      # the lift, and what is still on the mould after the rocking
			mark("Thickness", th); mark("Evenness", ev); word(ev, "An even sheet", "An okay sheet", "A lumpy sheet", my + Vector2(0, -18)); hint = "The sheet is pressed and left to dry."; wrap_up(1.0)
	else: rise += dt

func paint() -> void:
	## 0.92.0: the washtub cut through: its far wall, the pulp standing in it (the mould seen through it when it is under), the near walls in
	## section with their rope hoops, and your two hands on the mould's grips.
	var vx := 50.0; var vy := float(H - 36) - 102.0                                     # the vat stands on the bench, cut through so the pulp shows
	shadow_e(vx + 122.0, vy + 101.0, 128.0, 4.0)
	spr("vat_back", vx + 8, vy + 2)
	var under: bool = my.y > SURF
	if phase == 2:                                                                       # the finished sheet, lifted clear
		spr("sheet_side", my.x - 70.0, my.y - 10.0 - minf(rise * 30.0, 22.0))
	pulp_box(vx + 10, SURF, 224, vy + 90.0 - SURF)
	if under: _mould(); pulp_box(vx + 10, SURF, 224, vy + 90.0 - SURF, 0.7)          # under the surface: seen through the pulp
	for k in 5: spr_part("wave_%d" % frame_of(5.0, 4), vx + 10 + k * 48, SURF - 1, minf(48.0, 224.0 - k * 48.0), 4)
	for d in drips:
		if int(d.c) == 0: drip(float(d.x), float(d.y), P("ice", 3))
		else: R(float(d.x), float(d.y), 2, 3, P("ui_paper", 2))
	spr("vat_front", vx - 6, vy)
	if not under: _mould()
	if wet > 0.0: spr("splash_%d" % clampi(int((0.3 - wet) / 0.1), 0, 2), wet_x - 13.0, SURF - 13.0)       # where it broke the surface
	var shown := thick if phase == 0 else _mean()
	meter_v(318, 44, 150, shown, want - band, want + band, "Sheet")
	if phase >= 1: meter_v(356, 44, 150, evenness(), 0.8, 1.0, "Level")
	if phase == 1: bar_h(100, 26, 140, drain / 3.4, P("ice", 3), "")

func _mould() -> void:
	## The mould and what has gathered on its wire: one even layer while it is dipped, then the sheet as it lies while it drains.
	var x0 := my.x - 78.0; var y := my.y
	if phase == 0 and thick > 0.02:
		var th := roundf(thick * 12.0); R(x0 + 12, y - 2.0 - th, 132, th, P("ui_paper", 2)); R(x0 + 12, y - 2.0 - th, 132, 1, P("ui_paper", 4))
	elif phase == 1:
		for i in cols.size():
			var th2 := roundf(cols[i] * 12.0); var cx := x0 + 12 + roundf(i * 132.0 / 14.0); var cw := roundf((i + 1) * 132.0 / 14.0) - roundf(i * 132.0 / 14.0)
			R(cx, y - 2.0 - th2, cw, th2, P("ui_paper", 2)); R(cx, y - 2.0 - th2, cw, 1, P("ui_paper", 4))
	spr("mould", x0, y - 17.0); spr("hand_l", x0 - 5, y - 20.0); spr("hand_r", x0 + 143, y - 20.0)       # the mould, and your hands on its grips
