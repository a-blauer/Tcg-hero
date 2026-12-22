class_name WorkSheetRig
extends WorkGame
## The Paper Vat with better tools: the mould hangs from a hoist over the vat, and a shaker frame levels the sheet.
## Pull the hoist lever to lower the mould into the pulp, hold it under until the float gauge reads in the green, and
## let the lever go: the counterweight lifts the mould out and the shaker does the levelling.

const SURF := 150.0             # where the pulp's surface lies
const TOP := 66.0               # where the mould hangs at rest
const PIV := Vector2(318, 104)  # the hoist lever's pivot, on its post
const TRAVEL := 78.0            # how far the lever's handle comes down
var my := Vector2(170, TOP)     # the middle of the mould
var lever := 0.0                # 0 at rest, 1 pulled right down
var on_lever := false
var thick := 0.0
var want := 0.52
var band := 0.085
var phase := 0                  # 0 at the vat, 1 the shaker running, 2 done
var shake := 0.0
var cols := PackedFloat32Array()
var drips := []
var wet := 0.0
var was_under := false
var rise := 0.0

func begin() -> void:
	view = "side"; steps = ["Pull the hoist lever to lower the frame", "Let go when the gauge is in the green"]; hint = "Grab the hoist lever and pull it down."
	tool_note = "Lifts and levels the sheet for you."
	want = rng.randf_range(0.46, 0.6); cols.resize(14)

const LEV := 42.19              # 0.92.0: the hoist lever is one rigid bar: its handle swings on an arc about the pivot instead of sliding (it used to stretch)
const LEV_A := -0.5485          # where it stands at rest (the handle where it always was), and how far round it swings when pulled right down
const LEV_B := 1.2
func knob() -> Vector2: return PIV + Vector2.RIGHT.rotated(lerpf(LEV_A, LEV_B, lever)) * LEV
func _mean() -> float:
	var s := 0.0
	for c in cols: s += c
	return s / float(cols.size())

func press(p: Vector2) -> void:
	if phase == 0 and p.distance_to(knob()) < 18.0: on_lever = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: on_lever = false

func tick(dt: float) -> void:
	wet = maxf(0.0, wet - dt)
	for d in drips.duplicate():
		d.y += 150.0 * dt
		if d.y > SURF: drips.erase(d)
	if phase == 0 and on_lever and held: lever = clampf((mouse.y - (PIV.y - 22.0)) / TRAVEL, 0.0, 1.0)
	else: lever = maxf(0.0, lever - 2.2 * dt)                             # the counterweight takes it back up
	my.y = lerpf(my.y, TOP + lever * (SURF + 34.0 - TOP), 1.0 - pow(0.0008, dt)); my.x = 170.0 + (sin(age * 46.0) * 1.6 if phase == 1 else 0.0)
	var depth := my.y - SURF
	if (depth > 0.0) != was_under: was_under = depth > 0.0; wet = 0.3; Sfx.play("water", 0.35)
	if phase == 0:
		if depth > 0.0:
			if step == 0: next_step("Hold until the needle is in the green, then let go of the lever.")
			thick = minf(1.0, thick + dt * (0.2 + 0.26 * clampf(depth / 30.0, 0.0, 1.0)))
		elif depth < -6.0 and thick > 0.06 and not (on_lever and held):
			phase = 1; shake = 1.5; var tilt := 1.0 if rng.randf() < 0.5 else -1.0
			for i in cols.size(): cols[i] = thick * (1.0 + tilt * (float(i) / 13.0 - 0.5) * 0.9 + rng.randf_range(-0.22, 0.22))
			var q := near(thick, want, band, band * 4.0); mark("Thickness", q)
			word(q, "Just right", "Close enough", "Too thick" if thick > want else "Too thin", my + Vector2(0, -16)); say("The shaker levels the sheet while it drains."); Sfx.play("water", 0.6)
	elif phase == 1:
		shake -= dt; var m := _mean()
		for i in cols.size(): cols[i] = lerpf(cols[i], m, 1.0 - pow(0.06, dt))
		if rng.randf() < dt * 22.0 * (shake / 1.5): drips.append({"x": my.x + rng.randf_range(-66.0, 66.0), "y": my.y + 4.0})
		if fmod(shake, 0.12) < dt: Sfx.play("water", 0.15)
		if shake <= 0.0:
			phase = 2; mark("Evenness", 1.0); pop("Leveled by the shaker", my + Vector2(0, -18), GREEN); hint = "The sheet is pressed and left to dry."; wrap_up(1.0)
	else: rise += dt

func paint() -> void:
	## 0.92.0: the oak vat cut through, under a hoist of two oak posts and a beam: the mould hangs from it on two chains over iron pulleys,
	## a shaker on its frame, and the hoist lever stands on its own post with a counterweight on its tail.
	var vx := 50.0; var vy := float(H - 36) - 102.0; var bench := float(H - 36)
	shadow_e(vx + 122.0, vy + 101.0, 128.0, 4.0)
	for px in [60.0, 284.0]: blk(px, 12, 9, vy + 8.0 - 12.0, "wood", 2); R(px + 2, 14, 1, vy - 8.0, P("wood", 3))
	blk(52, 8, 250, 11, "wood", 3); R(54, 19, 246, 2, Color(P("shadow", 0), 0.36))
	for k in 6: rivet(70 + k * 42, 12, "iron")
	spr("vat_back", vx + 8, vy + 2)
	var under: bool = my.y > SURF
	if phase == 2: spr("sheet_side", my.x - 70.0, my.y - 10.0 - minf(rise * 30.0, 22.0))      # the finished sheet, lifted clear
	_chains()
	pulp_box(vx + 10, SURF, 224, vy + 90.0 - SURF)
	if under: _mould(); pulp_box(vx + 10, SURF, 224, vy + 90.0 - SURF, 0.7)
	for k in 5: spr_part("wave_%d" % frame_of(5.0, 4), vx + 10 + k * 48, SURF - 1, minf(48.0, 224.0 - k * 48.0), 4)
	for d in drips: drip(float(d.x), float(d.y), P("ice", 3))
	spr("vat_front", vx - 6, vy)
	if not under: _mould()
	if wet > 0.0: spr("splash_%d" % clampi(int((0.3 - wet) / 0.1), 0, 2), my.x - 13.0, SURF - 13.0)
	# the hoist lever on its post: one rigid iron bar through the pivot, the handle on one end and a counterweight on the other, and the
	# rope from the counterweight up over the beam
	blk(PIV.x - 5, PIV.y - 10, 10, bench - (PIV.y - 10), "wood", 2); R(PIV.x - 3, PIV.y - 8, 1, bench - PIV.y + 4, P("wood", 3)); blk(PIV.x - 12, bench - 6, 24, 6, "wood", 2)
	var k := knob(); var tail := PIV + (PIV - k) * 0.55
	line(tail + Vector2(0, -4), Vector2(296, 18), 1, P("straw", 2))
	lever_arm(tail, k, 7, 4, "iron", 3)
	blk(tail.x - 6, tail.y - 3, 12, 14, "iron", 2); R(tail.x - 4, tail.y - 1, 8, 1, P("iron", 4)); rivet(tail.x - 1, tail.y + 5, "iron")      # the counterweight
	ballm(PIV.x, PIV.y, 5, "iron", 4); rivet(PIV.x - 1, PIV.y - 1, "brass")
	spr("knob_%d" % (1 if on_lever and held else 0), k.x - 10, k.y - 10)
	if phase == 0 and not (on_lever and held) and ending < 0.0: cue_ring(k, 12.0); arrow(k + Vector2(0, 16), k + Vector2(0, 36))
	meter_v(364, 44, 150, thick if phase == 0 else _mean(), want - band, want + band, "Sheet")
	if phase == 1: bar_h(100, 30, 140, shake / 1.5, P("ice", 3), "")

func _chains() -> void:
	## The two chains the mould hangs from, each over an iron pulley on the beam: links of alternate sides, so they read as a chain.
	for cx in [my.x - 62.0, my.x + 62.0]:
		var y := 26.0; var i := 0
		while y < my.y - 19.0:
			if i % 2 == 0: R(cx - 1, y, 3, 4, P("iron", 1)); R(cx, y + 1, 1, 2, P("iron", 4))
			else: R(cx, y, 1, 4, P("iron", 3))
			y += 3.0; i += 1
		discm(cx, 22, 6, "iron", 3); ballm(cx, 22, 2, "iron", 4)

func _mould() -> void:
	var x0 := my.x - 78.0; var y := my.y
	if phase == 0 and thick > 0.02:
		var th := roundf(thick * 12.0); R(x0 + 12, y - 2.0 - th, 132, th, P("ui_paper", 2)); R(x0 + 12, y - 2.0 - th, 132, 1, P("ui_paper", 4))
	elif phase == 1:
		for i in cols.size():
			var th2 := roundf(cols[i] * 12.0); var cx := x0 + 12 + roundf(i * 132.0 / 14.0); var cw := roundf((i + 1) * 132.0 / 14.0) - roundf(i * 132.0 / 14.0)
			R(cx, y - 2.0 - th2, cw, th2, P("ui_paper", 2)); R(cx, y - 2.0 - th2, cw, 1, P("ui_paper", 4))
	spr("mould", x0, y - 17.0)
	cylh(x0 + 14, y - 21.0, 128, 5, "iron", 3)                                                                # 1.7.2: the bar between the shackles that the shaker is bolted to (it used to hang from nothing)
	for hx in [x0 + 10.0, x0 + 136.0]: blk(hx, y - 22.0, 10, 7, "iron", 2); R(hx + 3, y - 24.0, 4, 2, P("iron", 1))      # the shackles the chains hook to
	# the shaker: a brass cam box on the frame, its wheel turning while it runs
	blk(x0 + 62, y - 27.0, 32, 12, "brass", 2); R(x0 + 64, y - 25.0, 28, 1, P("brass", 4)); rivet(x0 + 64, y - 20.0, "brass"); rivet(x0 + 90, y - 20.0, "brass")
	var a := age * (26.0 if phase == 1 else 0.0); var c := Vector2(x0 + 78, y - 21.0)
	discm(c.x, c.y, 4, "iron", 3); R(c.x + roundf(cos(a) * 2.0), c.y + roundf(sin(a) * 2.0), 1, 1, P("ink", 0))

func prize(c: Vector2) -> Vector2: return show_paper(c, batch)
