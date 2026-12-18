class_name WorkStirTriple
extends WorkGame
## The Triple Roll Mill, seen from its end. Three rolls run without stopping: the paste is drawn through the feed gap, carried
## round the middle roll, through the apron gap, and scraped off the last roll into the jars. It does in one pass what the
## two-roll mill does in three. Set each gap once with its handwheel, throw the lever, and it fills every jar by itself.

const ROLLS := [Vector2(98, 136), Vector2(156, 136), Vector2(214, 136)]
const RR := 27.0
const HUBS := [Vector2(98, 196), Vector2(214, 196)]
const DIALS := [Vector2(52, 70), Vector2(244, 70)]
const NAMES := ["Feed gap", "Apron gap"]
const ARM := 17.0
var gaps := [0.9, 0.9]
var wants := [0.5, 0.35]
const LEVER := Vector2(352, 104)
var lever_a := 0.0
var angs := [-0.7, -2.2]
var grab := -1
var last_a := 0.0
var band := 0.075
var going := false
var filled := 0.0               # jars filled so far
var turn := 0.0
var dark := Color("3a2a6e")
var bit_col := Color("b8324a")

func begin() -> void:
	view = "side"; batch = maxi(3, batch); steps = ["Set the feed gap", "Set the apron gap", "Pull the lever to start the mill"]; hint = "Turn the left handwheel until the feed gap is in the green."
	tool_note = "One pass, %d jars a run. Runs by itself." % batch
	if opts.has("dark"): dark = opts.dark
	if opts.has("bit"): bit_col = opts.bit
	wants = [rng.randf_range(0.45, 0.6), rng.randf_range(0.28, 0.42)]; band = 0.08 * ease
	if last_piece.has("gaps"):                                    # 0.95.0: the gaps stay where they were set, and the rolls wear a little from run to run
		gaps = (last_piece.gaps as Array).duplicate(); angs = (last_piece.angs as Array).duplicate(); turn = float(last_piece.get("turn", 0.0))
		wants = [clampf(float(last_piece.wants[0]) + rng.randf_range(-0.04, 0.04), 0.42, 0.62), clampf(float(last_piece.wants[1]) + rng.randf_range(-0.04, 0.04), 0.26, 0.44)]
		hint = "Check both gaps are still in the green, then pull the lever."
func leave(c: Dictionary) -> void: c["gaps"] = gaps.duplicate(); c["angs"] = angs.duplicate(); c["wants"] = wants.duplicate(); c["turn"] = turn

func handle(i: int) -> Vector2: return HUBS[i] + Vector2.RIGHT.rotated(float(angs[i])) * ARM
func ok(i: int) -> bool: return absf(float(gaps[i]) - float(wants[i])) <= band

func knob() -> Vector2: return LEVER + Vector2.RIGHT.rotated(lerpf(-0.5517, 0.6058, lever_a)) * 30.6      # 0.92.0: one rigid lever swinging about its pivot (at rest where it always was)
func press(p: Vector2) -> void:
	if going: return
	if p.distance_to(knob()) < 20.0 or Rect2(LEVER.x - 12, LEVER.y - 32, 52, 68).has_point(p):
		for i in 2: mark(String(NAMES[i]), near(float(gaps[i]), float(wants[i]), band, band * 3.0))
		var worst := minf(float(scores[0][1]), float(scores[1][1])); going = true; grab = -1; Sfx.play("clack", 0.5); step = steps.size(); hint = "Running. It fills the jars by itself."; stepped.emit()
		word(worst, "Both gaps right", "Near enough", "A gap is off. The ink is coarse.", Vector2(156, 96)); return
	for i in 2:
		if p.distance_to(handle(i)) < 15.0 or (p.distance_to(HUBS[i]) < ARM + 10.0 and p.distance_to(HUBS[i]) > 6.0): grab = i; last_a = (p - HUBS[i]).angle(); Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: grab = -1

func tick(dt: float) -> void:
	turn += dt * (6.0 if going and filled < float(batch) else 2.0)
	if grab >= 0 and held and not going and mouse.distance_to(HUBS[grab]) > 6.0:
		var a = (mouse - HUBS[grab]).angle(); var da := wrapf(a - last_a, -PI, PI); last_a = a; angs[grab] = a
		gaps[grab] = clampf(float(gaps[grab]) - da / TAU * 0.3, 0.0, 1.0)                 # clockwise screws the roll in
	lever_a = move_toward(lever_a, 1.0 if going else 0.0, dt * 6.0)
	if not going:
		if step == 0 and ok(0): Sfx.play("beat_good", 0.4); next_step("Now turn the right wheel until the apron gap is green.")
		elif step == 1 and ok(0) and ok(1): Sfx.play("beat_good", 0.4); next_step("Both set. Pull the lever to start the mill.")
		return
	var was := int(filled); filled = minf(float(batch), filled + dt * 0.85)
	if fmod(age, 0.25) < dt: Sfx.play("grind", 0.2)
	if int(filled) > was: Sfx.play("beat_good", 0.4); pop("Jar %d full" % int(filled), Vector2(296, 170), GREEN)
	if filled >= float(batch) and ending < 0.0: hint = "Done. %d jars of ink." % batch; wrap_up(0.9)

func _roll(c: Vector2, dir: float, coat: Color, a: float) -> void:
	roll_end(c, RR, turn * dir, "steel", Color(coat, a))

func paint() -> void:
	## 0.92.0: the triple roll mill, end on, in polished steel with brass: three rolls in a heavy frame, the hopper over the feed gap, the
	## apron scraping the last roll into a chute, a red handwheel under each outer roll with its gap dial over it, and the starting lever.
	var bench := float(H - 36); var rough := bit_col.darkened(0.15).lerp(dark, 0.3)
	shadow_e(156, bench - 1.0, 104, 4)
	blk(60, 100, 192, bench - 100.0, "steel", 2); R(64, 104, 184, 1, P("brass", 3)); blk(52, bench - 8, 208, 8, "steel", 1)
	for k in 7: rivet(67 + k * 29, 107, "brass")
	plate(132, 180, 48, 12, "brass", 3, false); R(137, 184, 38, 1, P("brass", 1)); R(137, 187, 24, 1, P("brass", 1))
	var nx := (ROLLS[0].x + ROLLS[1].x) / 2.0
	poly(PackedVector2Array([Vector2(nx - 34, 62), Vector2(nx + 34, 62), Vector2(nx + 8, 112), Vector2(nx - 8, 112)]), P("steel", 0)); poly(PackedVector2Array([Vector2(nx - 31, 64), Vector2(nx + 31, 64), Vector2(nx + 6, 110), Vector2(nx - 6, 110)]), rough)
	R(nx - 31, 64, 62, 1, tone(rough, 1)); for k in 7: R(nx - 22 + (k * 13) % 44, 68 + (k * 7) % 26, 2, 2, tone(bit_col, 2))
	blk(nx - 36, 59, 72, 5, "brass", 3)
	var run_a := 1.0 if going else 0.0
	_roll(ROLLS[0], 1.0, rough, run_a * 0.9); _roll(ROLLS[1], -1.0, rough.lerp(dark, 0.5), run_a * 0.9); _roll(ROLLS[2], 1.0, dark, run_a)
	var a0: Vector2 = ROLLS[2] + Vector2(RR - 2.0, 2); var a1 := Vector2(290, 172)
	barm(a0, a1, 3, "brass", 3)
	if going and filled < float(batch): line(a0 + Vector2(2, -2), a1 + Vector2(0, -2), 2, dark); R(a1.x, a1.y - 1, 2, 14, dark)
	var cur := int(filled); var part := filled - float(cur)
	for n in batch:
		var jx := 282.0 if n == cur else 318.0 + (n if n < cur else n - 1) * 26.0; var fill := 1.0 if n < cur else (part if n == cur else 0.0)
		if n > cur and jx > 380.0: continue
		jar_glass(Rect2(jx, 186, 22, bench - 186.0), fill, dark)
	for n2 in batch: ballm(300 + n2 * 12 - (batch - 3) * 6, 158, 3, "leaf" if n2 < cur else "stone", 4 if n2 < cur else 1)      # a pip for each jar filled
	for i in 2:
		var hb: Vector2 = HUBS[i]; var dl: Vector2 = DIALS[i]; var good := ok(i)
		cylv(hb.x - 2, ROLLS[0].y + RR - 4.0, 5, hb.y - ROLLS[0].y - RR + 4.0, "steel", 3)
		handwheel(hb, 21, float(angs[i]))
		grip_ball(handle(i), 6, grab == i and held)
		if not good and grab != i and not going and (i == 0 or ok(0)): cue_ring(hb, 25.0)
		dial(dl, 24, float(gaps[i]), float(wants[i]) - band, float(wants[i]) + band)
	plate(LEVER.x - 8, LEVER.y - 30, 16, 60, "steel", 2)
	var kn := knob(); lever_arm(LEVER, kn, 7, 4, "steel", 3); ballm(LEVER.x, LEVER.y, 5, "brass", 3)
	spr("knob_%d" % (1 if going else 0), kn.x - 10, kn.y - 10)
	if not going and ok(0) and ok(1): cue_ring(kn, 12.0); arrow(kn + Vector2(12, 10), kn + Vector2(12, 30))
