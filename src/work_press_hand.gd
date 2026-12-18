class_name WorkPressHand
extends WorkGame
## The Iron Hand Press, seen from the side. All the colors are locked up in one bed of type, so one pull prints the whole card.
## The pressman's round: roll ink over the type, lay a sheet on the hinged frame, wind the bed in under the platen with the
## crank until it stands on the mark, pull the bar and hold the pressure, and let it all run back out.

const OUT := 122.0                             # the middle of the bed, run out and run in
const IN := 270.0
const TOP := 160.0                             # the face of the type
const N := 18                                  # the type, in strips the roller inks one at a time
const REST := Vector2(26, 138)                 # where the roller hangs
const STACK := Rect2(2, 40, 52, 14)
const HUB := Vector2(150, 202)                 # the crank that winds the bed
const ARM := 15.0
const PIV := Vector2(270, 102)                 # the bar's pivot in the head of the press
const LINE := Rect2(72, 14, 138, 84)           # where the printed sheet is hung
var phase := 0                  # 0 inking, 1 a sheet to lay, 2 winding in, 3 the pull, 4 running back out
var coat := PackedFloat32Array()
var roller := REST
var on_roller := false
var went := 0.0
var went_x := 26.0               # where the roller was at the last look
var slow := true
var said := 0.0
var bed := OUT
var fold := 0.0                 # the frame with the sheet on it: 0 standing open, 1 folded down on the type
var laid := false
var ang := -2.2
var on_crank := false
var last_a := 0.0
var pull := 0.0
var on_bar := false
var lo := 0.68
var hi := 0.84
var t_in := 0.0
var t_all := 0.0
var crush := 0.0
var out_t := 0.0

func begin() -> void:
	view = "side"; steps = ["Ink the type", "Lay a sheet", "Crank the bed in", "Pull the bar"]; hint = "Drag the roller across the type and back."
	tool_note = "All colors in one pull."
	coat.resize(N); lo = 0.76 - 0.08 * ease; hi = 0.76 + 0.08 * ease

func inked() -> float:
	var s := 0.0
	for c in coat: s += c
	return s / float(N)
func handle() -> Vector2: return HUB + Vector2.RIGHT.rotated(ang) * ARM
const BAR := 76.0                              # the bar's length: it swings on its pivot and never changes
func knob() -> Vector2: return PIV + Vector2.RIGHT.rotated(lerpf(PI + 0.36, PI - 0.36, pull)) * BAR
func off_mark() -> float: return bed - IN

func press(p: Vector2) -> void:
	if phase <= 1 and p.distance_to(roller) < 18.0 and not laid: on_roller = true; Sfx.play("grab", 0.4)
	elif phase <= 1 and STACK.grow(8).has_point(p):
		if inked() < 0.5: pop("Ink the type first", STACK.get_center() + Vector2(20, -14), GOLD); return
		if phase == 0: mark("Ink", inked()); word(inked(), "Well inked", "Thin in places", "Barely inked", Vector2(OUT, 140)); step = 1; stepped.emit()
		phase = 2; laid = true; Sfx.play("card", 0.5); next_step("Turn the crank until the bed reaches the gold mark.")
	elif phase == 2 and (p.distance_to(handle()) < 15.0 or (p.distance_to(HUB) < ARM + 9.0 and p.distance_to(HUB) > 5.0)): on_crank = true; last_a = (p - HUB).angle(); Sfx.play("grab", 0.4)
	elif (phase == 2 or phase == 3) and p.distance_to(knob()) < 18.0:
		if bed < IN - 34.0: pop("Crank the bed in first", knob() + Vector2(0, -16), GOLD); return
		if phase == 2: var q := near(off_mark(), 0.0, 3.0 * ease, 14.0); mark("On the mark", q); word(q, "Right on the mark", "A little off the mark", "Far off the mark", Vector2(IN, 60)); phase = 3; next_step("Pull the bar down and hold the pressure in the green.")
		on_bar = true; Sfx.play("grab", 0.4)
func release(_p: Vector2) -> void: on_roller = false; on_crank = false; on_bar = false

func tick(dt: float) -> void:
	said -= dt
	fold = move_toward(fold, 1.0 if laid and phase < 4 else (0.0 if phase < 4 else 1.0 - clampf((out_t - 0.9) / 0.4, 0.0, 1.0)), dt * 3.0) if phase < 4 else 1.0 - clampf((out_t - 0.9) / 0.4, 0.0, 1.0)
	if phase <= 1:
		if on_roller and held:
			var to := Vector2(clampf(mouse.x, REST.x, OUT + 52.0), 0.0); to.y = TOP - 7.0 if to.x > OUT - 52.0 else REST.y; var d := absf(to.x - roller.x); roller = Vector2(to.x, lerpf(roller.y, to.y, 1.0 - pow(0.0001, dt)))
			var sp := d / maxf(dt, 0.001); var x0 := roller.x; var k1 := int(floor((to.x - (OUT - 45.0)) / 5.0)); var k0 := int(floor((went_x - (OUT - 45.0)) / 5.0)); went_x = to.x
			if d > 0.0:
				for k in range(maxi(0, mini(k0, k1)), mini(N, maxi(k0, k1) + 1)):          # every strip the roller has gone over since the last look
					if sp <= 300.0: coat[k] = 1.0
					else:
						coat[k] = maxf(coat[k], 0.55)
						if said <= 0.0: said = 0.8; pop("Too fast. The coat is thin.", Vector2(x0, roller.y - 18.0), GOLD)
				if x0 > OUT - 50.0: went += d
				if went > 24.0: went = 0.0; Sfx.play("paper", 0.25)
			if phase == 0 and inked() >= 0.999: phase = 1; mark("Ink", 1.0); pop("Well inked", Vector2(OUT, 140), GREEN); Sfx.play("beat_perfect", 0.5); next_step("Click the sheets to put one on the frame.")
		else: roller = roller.lerp(REST, 1.0 - pow(0.001, dt))
	elif phase == 2:
		roller = roller.lerp(REST, 1.0 - pow(0.001, dt))
		if on_crank and held and mouse.distance_to(HUB) > 5.0:
			var a := (mouse - HUB).angle(); var da := wrapf(a - last_a, -PI, PI); last_a = a; ang = a; var was := bed
			bed = clampf(bed + da / TAU * 78.0, OUT, IN + 22.0)                   # clockwise winds it in
			if int(bed / 12.0) != int(was / 12.0): Sfx.play("ratchet", 0.2)
	elif phase == 3:
		pull = move_toward(pull, clampf((mouse.y - (PIV.y - 26.0)) / 52.0, 0.0, 1.0), 3.0 * dt) if on_bar and held else maxf(0.0, pull - 2.4 * dt)
		if pull >= lo or t_in > 0.0:                                          # from the moment the pressure first comes into the green, every moment out of it counts against the print
			t_all += dt
			if pull >= lo and pull <= hi: t_in += dt
			elif pull > hi + 0.05:
				crush += dt
				if said <= 0.0: said = 0.8; pop("Too hard", Vector2(IN, 96), RED)
		if t_in >= 0.7:
			var q2 := clampf(t_in / maxf(0.01, t_all) - crush * 0.5, 0.0, 1.0); mark("Impression", q2); word(q2, "A clean print", "An okay print", "A rough print", Vector2(IN, 60))
			phase = 4; on_bar = false; Sfx.play("press", 0.6); step = steps.size(); hint = "Printed. The bed rolls back out."; stepped.emit()
	else:
		out_t += dt; pull = maxf(0.0, pull - 2.4 * dt); bed = lerpf(bed, OUT, 1.0 - pow(0.02, dt)) if out_t > 0.25 else bed; ang -= dt * 5.0 * clampf((bed - OUT) / 40.0, 0.0, 1.0)
		if out_t > 2.1 and ending < 0.0: wrap_up(0.6)

func paint() -> void:
	## 0.92.0: the iron hand press from the side: an iron staple with its head and a brass finial, the platen on its screw, the bed running
	## on long iron ribs with the type locked up on it and the oak tympan hinged to it, the crank that winds it, the ink table and its roller,
	## the shelf of fresh sheets, and the bar. The printed sheet is hung up on the line to dry.
	var bench := float(H - 36); var down := roundf(10.0 * clampf((pull - 0.25) / 0.45, 0.0, 1.0))
	R(62, 12, 158, 1, P("straw", 2)); for px in [62.0, 219.0]: blk(px - 1, 6, 3, 8, "wood", 2)      # the line the printed sheets dry on
	if phase == 4 and out_t > 1.3:
		var a := clampf((out_t - 1.3) / 0.5, 0.0, 1.0); R(LINE.position.x, LINE.position.y, LINE.size.x, LINE.size.y, Color(P("ui_paper", 3), a)); _print(LINE, a)
		for px2 in [LINE.position.x + 20.0, LINE.end.x - 24.0]: R(px2, LINE.position.y - 4, 4, 8, Color(P("wood_light", 3), a))
	shadow_e(272, bench - 1.0, 50, 3)
	spr("hpress_frame", 0, 0)                                                                         # 0.92.9: the cast staple, lined in gold, and its plinth
	spr("hpress_rails", 0, 0)                                                                         # the ribs the bed runs out on
	R(IN - 1, 183, 3, 10, P("gold", 0)); R(IN, 183, 1, 9, P("gold", 4)); poly(PackedVector2Array([Vector2(IN - 5, 198), Vector2(IN + 6, 198), Vector2(IN + 0.5, 192)]), P("gold", 4))      # the mark the bed is wound in to
	cylv(268, 64, 8, 72.0 + down - 64.0, "steel", 4); spr("hpress_nut", 258, 99)      # the platen, hung from the head, and the screw that drives it
	spr("hpress_platen", 232, 133.0 + down)
	# the bed on its ribs, the type locked up on it, and the frame the sheet lies on
	spr("hpress_bed", bed - 55, 166)
	R(bed - 46, TOP - 1, 92, 7, P("ink", 0))
	for k in N:
		var cx := bed - 45.0 + k * 5.0; var tc := P("iron", 4).lerp(P("ink", 1), coat[k]); R(cx, TOP, 5, 6, tc); R(cx + 4, TOP, 1, 6, tone(tc, -1)); R(cx, TOP, 4, 1, tone(tc, 1))
	R(bed - 46, TOP + 5, 92, 1, P("ink", 0))
	var hinge := Vector2(bed - 55, TOP - 2); var ta := lerpf(deg_to_rad(-112.0), 0.0, smoothstep(0.0, 1.0, fold)); var tip := hinge + Vector2.RIGHT.rotated(ta) * 94.0; var nrm := Vector2.RIGHT.rotated(ta - PI / 2.0)
	barm(hinge, tip, 4, "wood", 3); line(hinge + nrm * -2.0 + (tip - hinge) * 0.06, tip + nrm * -2.0 - (tip - hinge) * 0.06, 2, P("ui_paper", 1))      # an oak frame with a skin stretched over it
	if laid and not (phase == 4 and out_t > 1.3): line(hinge + nrm * -4.0 + (tip - hinge) * 0.05, tip + nrm * -4.0 - (tip - hinge) * 0.05, 2, P("ui_paper", 4))
	ballm(hinge.x, hinge.y, 3, "brass", 3)
	R(bed - 1, 176, 3, 8, P("ink", 0)); R(bed, 176, 1, 7, P("leaf", 5) if absf(off_mark()) <= 3.0 * ease else P("ui_paper", 3))
	line(HUB + Vector2(0, -8), Vector2(bed - 50, 180), 1, P("leather", 1)); line(HUB + Vector2(0, -8), Vector2(bed + 50, 180), 1, P("leather", 1))
	discm(HUB.x, HUB.y, 9, "iron", 3); ballm(HUB.x, HUB.y, 3, "iron", 4)
	var h := handle(); barm(HUB, h, 3, "brass", 3); grip_ball(h, 6, on_crank and held)
	if phase == 2 and not (on_crank and held) and absf(off_mark()) > 3.0 * ease: cue_ring(h, 9.0)
	# the ink table, its slab, and the roller
	spr("ink_table", 3, 146)
	barm(roller, roller + Vector2(-10, -22), 2, "wood", 3); ballm(roller.x - 10, roller.y - 24, 5, "wood", 4 if on_roller and held else 3)
	discm(roller.x, roller.y, 7, "ink", 2); R(roller.x + roundf(cos(roller.x * 0.2) * 3.0), roller.y + roundf(sin(roller.x * 0.2) * 3.0), 1, 1, P("ink", 3)); ballm(roller.x, roller.y, 2, "iron", 4)
	if phase == 0 and not (on_roller and held): cue_ring(roller, 11.0)
	# the fresh sheets on their shelf
	blk(-2, STACK.end.y, 60, 4, "wood", 3); poly(PackedVector2Array([Vector2(2, STACK.end.y + 4.0), Vector2(10, STACK.end.y + 4.0), Vector2(2, STACK.end.y + 14.0)]), P("wood", 2))
	for k in 5: paperm(STACK.position.x, STACK.end.y - 3.0 - k * 2.0, STACK.size.x, 3, 3)
	if phase == 1: cue_ring(STACK.get_center() + Vector2(0, 2), 20.0)
	# the bar, and the pressure it brings
	for k in 7: var sw := PIV + Vector2.RIGHT.rotated(lerpf(PI + 0.36, PI - 0.36, float(k) / 6.0)) * (BAR + 12.0); R(sw.x, sw.y, 2, 2, Color(P("ui_paper", 3), 0.25))      # the sweep of the bar
	var kn := knob(); lever_arm(PIV, kn, 7, 4, "iron", 3); ballm(PIV.x, PIV.y, 6, "iron", 3); rivet(PIV.x - 1, PIV.y - 1, "brass")
	spr("knob_%d" % (1 if on_bar and held else 0), kn.x - 10, kn.y - 10)
	if phase == 3 and not (on_bar and held): cue_ring(kn, 12.0); arrow(kn + Vector2(4, 14), kn + Vector2(4, 34))
	elif phase == 2 and absf(off_mark()) <= 3.0 * ease and not (on_crank and held): cue_ring(kn, 13.0)
	meter_v(350, 44, 120, pull, lo, hi, "")
	if phase <= 1: bar_h(92, 214, 90, inked(), P("leaf", 4) if inked() >= 0.999 else P("gold", 4), "")

func _print(r: Rect2, a: float) -> void:
	## What has come off the type: the cards of this run, each with its creature on it, the rest of the sheet's places left bare.
	## (0.92.0: each creature at its own size, cut off at the edge of its frame)
	var cards: Array = opts.get("cards", [])
	for k in 6:
		var c := Rect2(r.position.x + 6 + (k % 3) * 44, r.position.y + 5 + (k / 3) * 39, 40, 35)
		R(c.position.x, c.position.y, c.size.x, c.size.y, Color(P("ink", 1), a)); R(c.position.x + 1, c.position.y + 1, c.size.x - 2, c.size.y - 2, Color(P("ui_paper", 2), a))
		if k < cards.size():
			var sp: Dictionary = G.card_art(cards[k])[3]; var win := Rect2(c.position.x + 2, c.position.y + 2, c.size.x - 4, c.size.y - 4)
			R(win.position.x, win.position.y, win.size.x, win.size.y, Color(snap(DB.BIOME[sp.biome].col if DB.BIOME.has(sp.biome) else Color("6a6470")), a * 0.5))
			creature_crop(cards[k], win, Color(1, 1, 1, a))
