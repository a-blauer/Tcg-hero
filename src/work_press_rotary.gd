class_name WorkPressRotary
extends WorkGame
## The Rotary Press, seen from the side. Paper comes off a roll in one unbroken web and runs through a printing unit for
## every color: a plate cylinder above, an impression cylinder below, an ink fountain feeding it. Each fountain has a key.
## 1.7.1: it is a machine to master. Once it is in gear it never stops: the lever sets how fast it runs, and the faster it runs the
## quicker the ink in the fountains drifts, so the keys have to be nudged back into the green while it prints.

const WEB := 150.0                             # the height the web runs at
const U0 := 98.0                               # the first unit, and the step to the next
const STEP := 54.0
const SLOT_Y := 28.0
const SLOT_H := 50.0
const CUT := 316.0
const PILE := Rect2(338, 186, 50, 40)
const LEVER := Vector2(34, 64)                  # 1.7.1: by the roll of paper, out of the way of the cards
const SLOW := 3.6                               # cards a second in the slowest gear, and in the fastest
const FAST := 11.0
const PROOF := Rect2(322, 22, 62, 54)
var inks: Array = []
var cards: Array = []
var keys := []                  # how far each fountain's key is open
var wants := []
var goal := []                  # where the ink in each fountain is drifting to
var sum := []                   # how near each color was, card by card
var looks := []                 # how strongly each card came out
var band := 0.07
var grab := -1
var on_lever := false
var grab_dy := 0.0
var moved_lever := false
var going := false
var gear := 0.0                 # how far the lever is down, 0 (slowest) to 1
var run := 0.0
var out := 0                    # cards cut and stacked
var fly := []
var lever_a := 0.0              # how far the lever is from its rest: 0.3 is the slowest gear
var roll := 0.0

func begin() -> void:
	inks = (opts.get("inks", []) as Array).duplicate()
	if inks.is_empty(): inks = ["ink_k"]
	inks = inks.slice(0, 4); cards = (opts.get("cards", []) as Array).duplicate(); band = 0.07 * ease; runs_on = true;
	for i in inks.size(): keys.append(0.12); wants.append(rng.randf_range(0.42, 0.82)); goal.append(rng.randf_range(0.3, 0.88)); sum.append(0.0)
	view = "side"; steps = ["Move every ink key into the green", "Pull the lever to start the press", "Keep every ink green as it prints"]; hint = "Drag each ink key until its color is in the green."
	tool_note = "Never stops. Pull the lever lower to print faster, but the inks drift faster too."
	if (last_piece.get("keys", []) as Array).size() == inks.size():       # 0.95.0: the keys stay where they were set, and the ink in the fountains drifts a little from run to run
		keys = (last_piece.keys as Array).duplicate(); wants = (last_piece.wants as Array).duplicate()
		if last_piece.get("going", false):                            # 1.7.1: still in gear: the next run comes straight on
			going = true; gear = float(last_piece.gear); goal = (last_piece.goal as Array).duplicate(); roll = float(last_piece.roll); lever_a = _lever_to(); step = 2; hint = _riding()
			hold_on(last_piece); grab = int(last_piece.grab); on_lever = bool(last_piece.on_lever); grab_dy = float(last_piece.grab_dy); moved_lever = bool(last_piece.moved_lever); return
		for i in inks.size(): wants[i] = clampf(float(wants[i]) + rng.randf_range(-0.07, 0.07), 0.3, 0.9)
		if all_ok(): step = 1; hint = "The inks are still set right. Pull the lever to run the press."
		else: hint = "The ink has drifted. Move the keys back into the green."
func leave(c: Dictionary) -> void: c["keys"] = keys.duplicate(); c["wants"] = wants.duplicate(); c["going"] = going; c["gear"] = gear; c["goal"] = goal.duplicate(); c["roll"] = roll; c["mouse"] = mouse; c["held"] = held; c["grab"] = grab; c["on_lever"] = on_lever; c["grab_dy"] = grab_dy; c["moved_lever"] = moved_lever

func count() -> int: return maxi(1, cards.size())
func ux(i: int) -> float: return U0 + i * STEP
func key_at(i: int) -> Vector2: return Vector2(ux(i), SLOT_Y + SLOT_H - float(keys[i]) * SLOT_H)
func ok(i: int) -> bool: return absf(float(keys[i]) - float(wants[i])) <= band
func all_ok() -> bool:
	for i in inks.size():
		if not ok(i): return false
	return true
func _lever_to() -> float: return 0.3 + 0.7 * gear if going else 0.0
func knob() -> Vector2: return LEVER + Vector2(0, -20.0 + lever_a * 46.0)
func pace() -> float: return lerpf(SLOW, FAST, gear)
func _riding() -> String: return "Fix any ink that leaves the green. Lever down is faster." if all_ok() else "An ink has left the green. Move its key back."
func strength() -> float:
	## How the proof looks: under 1 it is pale, over 1 it is heavy.
	var s := 0.0
	for i in inks.size(): s += float(keys[i]) / float(wants[i])
	return s / float(inks.size())

func press(p: Vector2) -> void:
	if p.distance_to(knob()) < 20.0 or Rect2(LEVER.x - 16, LEVER.y - 32, 32, 68).has_point(p):
		if not going:
			going = true; gear = 0.0; Sfx.play("clack", 0.6); next_step(_riding())
		on_lever = true; moved_lever = false; grab_dy = knob().y - p.y; grab = -1; return
	for i in inks.size():
		if absf(p.x - ux(i)) < 14.0 and p.y > SLOT_Y - 12.0 and p.y < SLOT_Y + SLOT_H + 12.0: grab = i; Sfx.play("grab", 0.4); _drag(p)
func release(_p: Vector2) -> void:
	grab = -1; on_lever = false
	if not going and step == 0 and all_ok(): Sfx.play("beat_perfect", 0.5); next_step("Every color is right. Pull the lever to run the press.")
func moved(p: Vector2, rel: Vector2) -> void:
	if not held: return
	if grab >= 0: _drag(p)
	elif on_lever and (moved_lever or absf(rel.y) > 0.5):
		if not moved_lever: moved_lever = true; grab_dy = knob().y - p.y
		var a := (p.y + grab_dy - LEVER.y + 20.0) / 46.0; gear = clampf((a - 0.3) / 0.7, 0.0, 1.0); lever_a = _lever_to()
func _drag(p: Vector2) -> void: keys[grab] = clampf((SLOT_Y + SLOT_H - p.y) / SLOT_H, 0.0, 1.0)

func tick(dt: float) -> void:
	lever_a = move_toward(lever_a, _lever_to(), dt * 6.0); roll += dt * (4.0 + 13.0 * gear if going else 1.2)
	for f in fly.duplicate():
		f.t += dt / maxf(0.1, 0.22 - 0.1 * gear)
		if float(f.t) >= 1.0: fly.erase(f); out += 1; Sfx.play("card", 0.25)
	if not going: return
	for i in inks.size():                                                 # the ink drifts: slowly at a walk, quickly at a run
		wants[i] = move_toward(float(wants[i]), float(goal[i]), dt * (0.012 + 0.15 * gear * gear))
		if is_equal_approx(float(wants[i]), float(goal[i])): goal[i] = rng.randf_range(0.28, 0.88)
	say(_riding())
	if looks.size() < count():
		run += dt * pace()
		if run >= 1.0:
			run -= 1.0; fly.append({"k": looks.size(), "t": 0.0}); looks.append(strength())
			for i in inks.size(): sum[i] = float(sum[i]) + near(float(keys[i]), float(wants[i]), band, band * 2.6)
		if fmod(age, 0.15) < dt: Sfx.play("ratchet", 0.12 + 0.12 * gear)
	elif fly.is_empty() and ending < 0.0:
		for i in inks.size(): mark(String(DB.INK_WORD[inks[i]]).capitalize(), float(sum[i]) / float(count()))
		wrap_up(0.05); hint = _riding()

func _cyl(c: Vector2, r: float, ramp: String, dir: float) -> void:
	## 0.92.0: a cylinder of the press, end on, turning.
	roll_end(c, r, roll * dir, ramp)
func _card(c: Vector2, k: int, st := 1.0) -> void:
	## 0.92.0: a card off the press as it really is (40 x 52), printed pale (paper showing through) or heavy (darkened) by the ink keys.
	var x := roundf(c.x - 20.0); var y := roundf(c.y - 26.0)
	var cr := card_in(Rect2(x, y, 40, 52))
	if k >= cards.size(): paperm(cr.position.x, cr.position.y, cr.size.x, 52, 3); return
	card(x, y, cards[k], 1.0, clampf((1.0 - st) * 0.9, 0.0, 0.85))
	var over := clampf((st - 1.0) * 2.0, 0.0, 0.7)
	if over > 0.0: R(cr.position.x + 1, cr.position.y + 1, cr.size.x - 2, cr.size.y - 2, Color(P("ink", 1), over * 0.5))

func paint() -> void:
	## 0.92.0: the rotary press from the side, in steel with brass: the roll of paper on its stand, the web running through a printing unit
	## for every colour (a fountain with its key, a plate cylinder over the web, an impression cylinder under it), the cutter at the end, the
	## pile of cards, the proof in its brass frame, and the gear lever in its slot.
	var bench := float(H - 36); var n := inks.size(); var moving := going
	shadow_e(200, bench - 1.0, 140, 4)
	spr("rot_rails", 0, 0)                                                                         # 0.92.9: cast pieces, lined in gold
	spr("roll_stand", 0, 0)
	spr("paper_roll", 3, 119)
	ballm(34, 150, 6, "brass", 3); R(34 + roundf(cos(roll) * 24.0), 150 + roundf(sin(roll) * 24.0), 2, 2, P("ui_paper", 0))
	line(Vector2(34, 121), Vector2(70, WEB), 2, P("ui_paper", 3)); R(70, WEB - 1, CUT - 70.0, 2, P("ui_paper", 3)); R(70, WEB - 1, CUT - 70.0, 1, P("ui_paper", 4)); R(70, WEB + 1, CUT - 70.0, 1, P("ui_paper", 1))
	for i in n:
		var x := ux(i); var col := snap(DB.INK_COL[inks[i]]); var cr := String(step_of(col)[0]); var good := ok(i)
		spr("rot_unit", x - 21, 86)
		_cyl(Vector2(x, WEB + 17.0), 16.0, "steel", -1.0); _cyl(Vector2(x, WEB - 17.0), 16.0, cr, 1.0)
		ballm(x + 13, WEB - 36.0, 5, cr, 3)                                                                      # the roller that carries ink down from the fountain
		blk(x - 16, 92, 32, 12, "steel", 3); R(x - 14, 94, 28, roundf(2.0 + float(keys[i]) * 7.0), col); R(x - 14, 94, 28, 1, tone(col, 2))
		if moving or going:                                                                                    # what this unit has laid on the web, going on down the press
			for k in 6:
				var bx := (x + 6.0 + fposmod(k * 22.0 + roll * 14.0, CUT - x - 8.0)) if moving else x + 6.0 + k * 22.0
				if bx < CUT - 4.0: R(bx, WEB - 1.0, 10, 2, Color(col, 0.6))
		R(x - 5, SLOT_Y - 2, 10, SLOT_H + 4, P("ink", 0)); R(x - 4, SLOT_Y - 1, 8, SLOT_H + 2, P("ink", 1))
		var gy := SLOT_Y + SLOT_H - (float(wants[i]) + band) * SLOT_H; var gh := band * 2.0 * SLOT_H
		R(x - 3, gy, 6, gh, Color(P("leaf", 3), 0.85)); R(x - 3, gy, 6, 1, P("leaf", 5)); R(x - 3, gy + gh - 1.0, 6, 1, P("leaf", 2))
		cylv(x - 1, SLOT_Y + SLOT_H + 2, 3, 12, "steel", 4)
		var kp := key_at(i); blk(x - 9, kp.y - 3, 18, 6, "leaf" if good else "steel", 4 if good else 3); ballm(kp.x, kp.y, 6, cr, 3)
		if not good and grab != i: cue_ring(kp, 9.0)
	spr("rot_cutter", CUT - 10, 110); _cyl(Vector2(CUT, WEB - 13.0), 12.0, "steel", 1.0); _cyl(Vector2(CUT, WEB + 13.0), 12.0, "steel", -1.0); var kd := Vector2.RIGHT.rotated(roll); line(Vector2(CUT, WEB - 13.0), Vector2(CUT, WEB - 13.0) + kd * 11.0, 2, P("steel", 5))
	blk(PILE.position.x - 4, PILE.end.y - 8, PILE.size.x + 8, 8, "wood", 3)
	for k in mini(out, 9): R(PILE.position.x + 5, PILE.end.y - 11.0 - k * 2.0, PILE.size.x - 10, 2, P("ui_paper", 3 if k % 2 == 0 else 1))
	if out > 0: _card(Vector2(PILE.get_center().x, PILE.end.y - 12.0 - mini(out, 9) * 2.0 - 24.0), out - 1, float(looks[mini(out, looks.size()) - 1]))
	for f in fly: var t := smoothstep(0.0, 1.0, float(f.t)); _card(Vector2(CUT + 8.0, WEB).lerp(Vector2(PILE.get_center().x, PILE.end.y - 50.0), t) + Vector2(0, -sin(t * PI) * 10.0), int(f.k), float(looks[int(f.k)]))
	for nn in count(): ballm(PILE.get_center().x - (count() - 1) * 5.0 + nn * 10.0, PILE.end.y + 10.0, 3, "leaf" if nn < out else "stone", 4 if nn < out else 1)      # a pip for every card of the run
	# the proof: how a card is coming out at these settings, and which way the keys still have to go
	blk(PROOF.position.x - 3, PROOF.position.y - 3, PROOF.size.x + 6, PROOF.size.y + 6, "brass", 3); R(PROOF.position.x, PROOF.position.y, PROOF.size.x, PROOF.size.y, P("ink", 1))
	_card(PROOF.get_center(), mini(out, count() - 1), strength())
	var st := strength(); var mk := Vector2(PROOF.get_center().x, PROOF.end.y + 12.0)
	if all_ok():
		ballm(mk.x, mk.y, 6, "leaf", 3)
		for q in [Vector2(-3, 0), Vector2(-2, 1), Vector2(-1, 2), Vector2(0, 1), Vector2(1, 0), Vector2(2, -1), Vector2(3, -2)]: R(mk.x + q.x, mk.y + q.y, 1, 1, P("foam", 2))
	else: arrow(mk + Vector2(0, 6 if st < 1.0 else -6), mk + Vector2(0, -6 if st < 1.0 else 6))           # up: open the keys; down: close them
	plate(LEVER.x - 9, LEVER.y - 28, 18, 62, "steel", 2); var kn := knob(); R(LEVER.x - 2, LEVER.y - 22, 4, 50, P("ink", 0))
	for k in 5: R(LEVER.x + 5, LEVER.y - 6 + k * 8, 3, 2, P(["leaf", "leaf", "gold", "gold", "cloth_red"][k], 4) if going and gear * 4.0 >= k - 0.2 else P("steel", 0))      # how fast it is running
	spr("knob_%d" % (1 if going else 0), kn.x - 10, kn.y - 10)
	if not going and all_ok(): cue_ring(kn, 12.0)
