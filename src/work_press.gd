class_name WorkPress
extends WorkGame
## The Proof Press by hand. A card is printed one color at a time, each from a plate of its own.
##  1. Ink the plates, one after another. Load the roller on the ink slab and roll the plate once all over. The plate lies on a stone with
##     clear room on every side, so a stroke can run right off its edge. Once over is an even coat; three times over the same place is a blot.
##  2. Lay a sheet square on the bed.
##  3. Pull the lever once for each plate: every pull prints one more color over the last.
## Left, the bench from above. Right, the press from the side.

const CELL := 4.0
const NX := 35
const NY := 21
const PLATE := Rect2(59, 56, 140, 84)       # the plate. Nothing stands within 40 px of it on any side
const STONE := Rect2(14, 30, 230, 132)      # the inking stone it lies on: the room there is to roll off into
const SLAB := Rect2(96, 176, 66, 72)        # the ink, under the plate
const STACK := Rect2(59, 168, 140, 84)      # the sheets take the slab's place once the plates are inked
const WIPE := Rect2(178, 232, 70, 16)
const ROLL := 46.0                           # how long the roller is
const COST := 1.0 / 900.0                   # ink off the roller for each small square it coats: one load does a plate with a little to spare
const LEVER_X := 352.0
const REST := 62.0
const FULL := 190.0
var inks: Array = []            # the colors this run needs, as ink ids: one plate each
var layers := {}                # ink id -> how many coats each small square of its plate has had
var under := PackedByteArray()  # which squares the roller is on right now: a square is coated when the roller comes on to it, not for every moment it rests there
var plate_i := 0                # the plate on the stone
var plate_scores := []
var beat := 0.0                 # a moment to look at a finished plate before the next one is set down
var cur := ""                   # the color on the roller
var wipes := 0                  # plates wiped clean and rolled again: each costs a tenth of the quality
var charge := 0.0
var dry_said := 0.0
var roller := Vector2(129, 212)
var last_roller := Vector2(129, 212)
var sheet := Vector2.ZERO       # where the sheet in your hand is (its middle)
var sheet_v := Vector2.ZERO
var carrying := false
var laid := false
var laid_at := Vector2.ZERO
var pull := 0.0                 # the lever: 0 at rest, 1 hard down
var creep := 0.0
var on_lever := false
var in_band := 0.0
var pulled := 0.0
var crush := 0.0
var band_lo := 0.66
var band_hi := 0.82
var pulls_done := 0             # colors printed on the sheet so far
var pull_scores := []
var rearm := false              # a color has just printed: the lever has to come back up before the next
var printed := 0.0
var full := false               # every plate is inked

func begin() -> void:
	inks = (opts.get("inks", []) as Array).duplicate()
	if inks.is_empty(): inks = ["ink_k"]
	for k in inks: var a := PackedByteArray(); a.resize(NX * NY); a.fill(0); layers[k] = a
	under.resize(NX * NY); under.fill(0)
	var one := inks.size() == 1
	view = "top"; steps = ["Ink the plate" if one else "Ink each plate, one color at a time", "Place a sheet straight on the plate", "Pull the lever and hold it in the green" if one else "Pull the lever once for each color"]
	hint = _ink_hint()
	band_lo = 0.74 - 0.08 * ease; band_hi = 0.74 + 0.08 * ease

func ink_word(i: int) -> String: return String(DB.INK_WORD[inks[clampi(i, 0, inks.size() - 1)]])
func _ink_hint() -> String: return ("Load the roller on the ink. Roll the %s plate once all over." if charge <= 0.0 else "Roll the %s plate once all over. Run off both ends.") % ink_word(plate_i)
func thick() -> int: return 3 + int(G.perk("forgiving_plate"))          # this many coats on one small square is a blot
func cost() -> float: return COST / (1.0 + G.perk("long_roller"))      # what one small square takes off the roller
func need_hold() -> float: return 1.4 if inks.size() == 1 else 0.8        # how long each pull is held in the green
func coverage(k := "") -> float:
	## How much of a plate (or of all of them) has ink on it, 0 to 1.
	var n := 0; var m := 0
	for kk in ([k] if k != "" else inks):
		for v in layers[kk]: n += 1 if v >= 1 else 0; m += 1
	return float(n) / float(maxi(1, m))
func blots(k := "") -> int:
	## Small squares rolled three times or more.
	var n := 0
	for kk in ([k] if k != "" else inks):
		for v in layers[kk]:
			if v >= thick(): n += 1
	return n
func evenness(k: String) -> float:
	## How even the coat on one plate is, 0 to 1. Some overlap between two strokes is expected; a lot of it, or any blot, is not.
	var twice := 0; var thick_n := 0; var lay: PackedByteArray = layers[k]
	for v in lay:
		if v >= thick(): thick_n += 1
		elif v >= 2: twice += 1
	var n := float(lay.size()); return clampf(1.0 - 4.0 * float(thick_n) / n - 1.5 * maxf(0.0, float(twice) / n - 0.34), 0.0, 1.0)
func wipe() -> void:
	## Wipe the plate on the stone clean to roll it again. It costs a tenth of the quality of the work.
	if step != 0 or beat > 0.0: return
	var k: String = inks[plate_i]
	if coverage(k) <= 0.0: return
	var bare: PackedByteArray = layers[k]; bare.fill(0); layers[k] = bare; wipes += 1; Sfx.play("paper", 0.6); pop("Wiped clean. Quality -10%", PLATE.get_center() + Vector2(0, -30), GOLD)
func rack(i: int) -> Rect2: return Rect2(10, 176 + i * 20, 34, 16)        # the plates in their rack: which are inked, which is on the stone, which have printed

func _plate_done() -> void:
	var sc := evenness(String(inks[plate_i])); plate_scores.append(sc); word(sc, "An even coat", "A little heavy in places", "Blotted", PLATE.get_center()); beat = 0.75
func _next_plate() -> void:
	plate_i += 1; charge = 0.0; cur = ""; under.fill(0)
	if plate_i < inks.size(): say(_ink_hint()); return
	plate_i = 0; full = true; var sum := 0.0
	for s in plate_scores: sum += float(s)
	mark("Inking", sum / maxf(1.0, float(plate_scores.size()))); next_step("Lay a sheet from the stack straight on the plate.")

func press(p: Vector2) -> void:
	if step == 0 and WIPE.has_point(p): wipe(); return
	if step == 1 and not carrying and STACK.has_point(p): carrying = true; sheet = STACK.get_center(); sheet_v = Vector2.ZERO; Sfx.play("paper", 0.5)
	elif step == 2 and not rearm and absf(p.x - LEVER_X) < 22.0 and absf(p.y - _knob_y()) < 16.0: on_lever = true; creep = 0.0
func release(_p: Vector2) -> void:
	on_lever = false
	if not carrying: return
	carrying = false
	if PLATE.grow(26).has_point(sheet):
		laid = true; laid_at = sheet; var off := (sheet - PLATE.get_center()).length(); var sc := near(off, 0.0, 1.5 * ease, 9.0)
		mark("Register", sc); word(sc, "Perfectly straight", "Nearly straight", "Askew", sheet + Vector2(0, -30)); next_step(_pull_hint())
	else: pop("Place it on the plate", sheet, GOLD)
func _knob_y() -> float: return REST + pull * (FULL - REST)
func _pull_hint() -> String:
	if inks.size() == 1: return "Pull the lever down into the green zone and hold it there."
	return "%s plate, %d of %d: pull the lever into the green and hold." % [ink_word(pulls_done).capitalize(), pulls_done + 1, inks.size()]

func _roll(dt: float) -> void:
	## The roller follows the hand. What it passes over between one moment and the next is coated once.
	last_roller = roller; roller = Vector2(clampf(mouse.x, 8.0, 250.0), clampf(mouse.y, 28.0, 254.0)); dry_said = maxf(0.0, dry_said - dt)
	var k: String = inks[plate_i]
	if SLAB.has_point(roller):
		if charge < 0.99: Sfx.play("paper", 0.3)
		cur = k; charge = 1.0
	var lay: PackedByteArray = layers[k]; var now := PackedByteArray(); now.resize(NX * NY); now.fill(0); var touched := false
	var swept: bool = absf(roller.x - last_roller.x) < 70.0 and absf(roller.y - last_roller.y) < 30.0      # a jump across the bench is the hand being lifted, not a stroke
	var x0 := (minf(roller.x, last_roller.x) if swept else roller.x) - 3.0; var x1 := (maxf(roller.x, last_roller.x) if swept else roller.x) + 3.0
	var cx0 := int(floor((x0 - PLATE.position.x) / CELL)); var cx1 := int(floor((x1 - PLATE.position.x) / CELL)); var nx0 := int(floor((roller.x - 3.0 - PLATE.position.x) / CELL)); var nx1 := int(floor((roller.x + 3.0 - PLATE.position.x) / CELL))
	for cy in NY:
		var yc := PLATE.position.y + (float(cy) + 0.5) * CELL
		if yc < roller.y - ROLL / 2.0 or yc > roller.y + ROLL / 2.0: continue
		for cx in range(maxi(0, cx0), mini(NX - 1, cx1) + 1):
			var i := cy * NX + cx; touched = true
			if cx >= nx0 and cx <= nx1: now[i] = 1
			if under[i] == 0 and charge > 0.0 and cur == k: lay[i] = mini(9, int(lay[i]) + 1); charge = maxf(0.0, charge - cost())
	under = now; layers[k] = lay
	if touched and cur == k and charge <= 0.0 and dry_said <= 0.0 and coverage(k) < 1.0: dry_said = 1.6; pop("The roller is dry. Load it again.", roller + Vector2(0, -30), GOLD)      # only once it has been loaded and has run out: before that the line at the top already says to load it
	var least := 9
	for v in lay: least = mini(least, int(v))
	if least >= 1: _plate_done()

func tick(dt: float) -> void:
	if step == 0:
		if beat > 0.0:
			beat -= dt; roller = Vector2(clampf(mouse.x, 8.0, 250.0), clampf(mouse.y, 28.0, 254.0)); last_roller = roller
			if beat <= 0.0: _next_plate()
		else: _roll(dt)
		if step == 0 and beat <= 0.0: say("Wipe this plate clean and roll it again. It costs 10% quality." if (WIPE.has_point(mouse) and coverage(String(inks[plate_i])) > 0.0) else _ink_hint())
	elif step == 1 and carrying:
		sheet_v += ((mouse - sheet) * 60.0 - sheet_v * 7.0) * dt; sheet += sheet_v * dt                       # a sheet in the hand lags and swings a little
	elif step == 2 and ending < 0.0:
		if on_lever and held:
			creep += 16.0 * dt; pull = clampf((mouse.y - creep - REST) / (FULL - REST), 0.0, 1.0)              # the screw pushes back: keep easing down
		else: pull = maxf(0.0, pull - 2.2 * dt)
		if rearm:                                                       # the lever comes back up, the next plate goes on the bed
			if pull <= 0.1: rearm = false; pulled = 0.0; in_band = 0.0; crush = 0.0; creep = 0.0; say(_pull_hint())
			return
		if pull > 0.3: pulled += dt
		if pull >= band_lo and pull <= band_hi:
			in_band += dt
			if in_band >= need_hold():
				var sc := clampf((need_hold() + 0.3) / maxf(pulled, 0.01), 0.0, 1.0) - crush * 0.6; pull_scores.append(clampf(sc, 0.0, 1.0)); pulls_done += 1; on_lever = false; Sfx.play("press", 0.5)
				if pulls_done >= inks.size():
					var sum := 0.0
					for s in pull_scores: sum += float(s)
					var avg := sum / float(pull_scores.size()); mark("Pressure", avg); word(avg, "A clean print", "An okay print", "A crushed sheet", Vector2(322, 70))
					hint = "Printed. Cutting is next."; wrap_up(1.1); result_q = maxf(0.0, result_q - 0.1 * wipes)      # each plate wiped and rolled again cost a tenth
				else: pop("%s printed" % ink_word(pulls_done - 1).capitalize(), Vector2(322, 70), GREEN if sc >= 0.5 else GOLD); rearm = true; say("Let the lever come back up.")
		elif pull > 0.93:
			crush += dt
			if fmod(crush, 0.5) < dt: pop("Too hard", Vector2(322, 80), RED)
	if ending >= 0.0: pull = maxf(0.0, pull - 1.6 * dt); printed = minf(1.0, printed + dt * 2.0)

func _plate(r: Rect2, k: String, coats: bool) -> void:
	## One plate: iron, with the six cards of the sheet standing proud of it, and whatever ink has been rolled on. (0.92.0: in the palette's
	## steps; the coat in three tones of the ink: one coat, two, and the dark of a blot)
	blk(r.position.x - 2, r.position.y - 2, r.size.x + 4, r.size.y + 4, "iron", 3)
	var sx := r.size.x / 140.0; var sy := r.size.y / 84.0
	for j in 6: blk(r.position.x + (6 + (j % 3) * 44) * sx, r.position.y + (5 + (j / 3) * 39) * sy, 40 * sx, 35 * sy, "iron", 4)
	var col: Color = DB.INK_COL[k]
	if not coats: return
	var lay: PackedByteArray = layers[k]; var c1 := snap(col); var c2 := tone(c1, -1); var c3 := tone(c1, -3)
	for cy in NY:                                                       # the coat, drawn in runs along each row: one flat film of ink, no squares
		var cx := 0
		while cx < NX:
			var v := int(lay[cy * NX + cx])
			if v <= 0: cx += 1; continue
			var run := 1
			while cx + run < NX and int(lay[cy * NX + cx + run]) == v: run += 1
			R(r.position.x + cx * CELL * sx, r.position.y + cy * CELL * sy, run * CELL * sx, CELL * sy, c1 if v == 1 else (c2 if v < thick() else c3))
			cx += run
	for cy in range(1, NY, 5):                                          # wet ink shines along the stroke
		for cx in range(0, NX - 3, 9):
			if int(lay[cy * NX + cx]) >= 1 and int(lay[cy * NX + cx + 3]) >= 1: R(r.position.x + cx * CELL * sx + 2, r.position.y + cy * CELL * sy + 1, 10 * sx, 1, tone(c1, 2))

func paint() -> void:
	## 0.92.0: left, the bench from above: the inking stone with the plate on it, the ink slab, the rack of plates; then the plate on the
	## press's bed and the stack of sheets. Right, the timber proof press from the side, its screw, platen and pull rod.
	var n_ink := inks.size(); var k_now: String = inks[clampi(plate_i if step == 0 else mini(pulls_done, n_ink - 1), 0, n_ink - 1)]
	if step == 0:
		shadow_r(STONE.position.x + 3, STONE.position.y + 4, STONE.size.x, STONE.size.y, 0.3)
		blk(STONE.position.x, STONE.position.y, STONE.size.x, STONE.size.y, "slate", 3, true)
		_plate(PLATE, k_now, true)
		shadow_r(SLAB.position.x + 3, SLAB.position.y + 3, SLAB.size.x, SLAB.size.y, 0.3); blk(SLAB.position.x, SLAB.position.y, SLAB.size.x, SLAB.size.y, "marble", 3, true)
		var ic: Color = snap(DB.INK_COL[k_now]); var pc := SLAB.get_center()
		disc(pc.x, pc.y + 2, 24, tone(ic, -2)); disc(pc.x, pc.y + 1, 23, ic); R(pc.x - 14, pc.y - 12, 12, 2, tone(ic, 2)); R(pc.x - 17, pc.y - 8, 4, 2, tone(ic, 2))
		bar_h(184, 194, 62, charge, tone(ic, 1) if charge > 0.0 else P("iron", 2), "")
		if charge <= 0.0 and beat <= 0.0: cue_ring(pc, 28.0)
		if coverage(k_now) > 0.0 and beat <= 0.0:
			var hot := WIPE.has_point(mouse); blk(WIPE.position.x, WIPE.position.y, WIPE.size.x, WIPE.size.y, "cloth_white", 4 if hot else 3, true)
			draw_string(DB.fonts["Jersey10-Regular"], Vector2(WIPE.position.x, WIPE.position.y + 12), "Wipe plate", HORIZONTAL_ALIGNMENT_CENTER, WIPE.size.x, 16, P("ink", 1))
		for wi in wipes: R(WIPE.position.x + 2 + wi * 5, WIPE.position.y - 6, 3, 4, P("cloth_red", 2))      # a red mark for every plate wiped and rolled again
	else:
		spr("bed", PLATE.position.x - 10, PLATE.position.y - 10); _plate(PLATE, k_now, false)
		var kc := snap(DB.INK_COL[k_now])
		R(PLATE.position.x, PLATE.position.y, PLATE.size.x, PLATE.size.y, kc)                               # the plate on the bed, inked and ready
		for j in 6: R(PLATE.position.x + 6 + (j % 3) * 44, PLATE.position.y + 5 + (j / 3) * 39, 40, 35, tone(kc, -1)); R(PLATE.position.x + 6 + (j % 3) * 44, PLATE.position.y + 5 + (j / 3) * 39, 40, 1, tone(kc, 1))
		spr("stack", STACK.position.x - 2, STACK.position.y - 2)
		if step == 1 and not carrying and not laid: cue_ring(STACK.get_center(), 22.0)
	for j in n_ink:                                                     # the rack: every plate of the run, and how far along each is
		var rr := rack(j); var kj: String = inks[j]; var done: bool = (j < plate_i or full) if step == 0 else true
		var on_now: bool = (j == plate_i and step == 0 and not full) or (step == 2 and j == pulls_done and ending < 0.0)
		blk(rr.position.x - 2, rr.position.y - 2, rr.size.x + 4, rr.size.y + 4, "gold" if on_now else "wood", 4 if on_now else 2)
		R(rr.position.x, rr.position.y, rr.size.x, rr.size.y, snap(DB.INK_COL[kj]) if done else P("iron", 4))
		if not done and j == plate_i: R(rr.position.x, rr.position.y, rr.size.x * coverage(kj), rr.size.y, snap(DB.INK_COL[kj]))
		if step == 2 and j < pulls_done:                                # this color is on the sheet
			for q in [Vector2(0, 2), Vector2(1, 3), Vector2(2, 4), Vector2(3, 3), Vector2(4, 2), Vector2(5, 1), Vector2(6, 0)]: R(rr.end.x + 3 + q.x, rr.position.y + 5 + q.y, 1, 2, P("leaf", 5))
	if laid:
		var r := Rect2(laid_at - PLATE.size / 2.0, PLATE.size); paperm(r.position.x, r.position.y, r.size.x, r.size.y, 3)
		_print(r)
	if carrying:
		var r2 := Rect2(sheet - PLATE.size / 2.0, PLATE.size); shadow_r(r2.position.x + 6, r2.position.y + 8, r2.size.x, r2.size.y, 0.3); paperm(r2.position.x, r2.position.y, r2.size.x, r2.size.y, 3)
		R(sheet.x - 4, sheet.y, 9, 1, Color(P("ink", 1), 0.5)); R(sheet.x, sheet.y - 4, 1, 9, Color(P("ink", 1), 0.5))
	if step == 1 and not laid: R(PLATE.get_center().x - 5, PLATE.get_center().y, 11, 1, P("gold", 4)); R(PLATE.get_center().x, PLATE.get_center().y - 5, 1, 11, P("gold", 4))
	if step == 0 and not (WIPE.has_point(mouse) and coverage(k_now) > 0.0):                                    # the roller, in your hand (set down while you reach for the rag)
		spr("brayer_0", roller.x - 2, roller.y - 21, Color(P("shadow", 0), 0.3)); spr("brayer_0", roller.x - 5, roller.y - 23)
		if charge > 0.0 and cur != "":                                                                          # the roller itself carries the color, and pales as the ink runs out
			var rc := snap(DB.INK_COL[cur]); var wet := P("iron", 4).lerp(rc, 0.35 + 0.65 * charge)
			R(roller.x - 4, roller.y - 22, 8, 44, wet); R(roller.x - 3, roller.y - 21, 2, 42, tone(wet, 1)); R(roller.x + 2, roller.y - 21, 1, 42, tone(wet, -1))
	# ---- the press, from the side, in a frame of its own
	var bench := inset_room()
	var px0 := 268.0; var py0 := bench - 214.0
	var py := py0 + 60.0 + pull * 100.0                                                                        # the platen comes down as the lever does
	var sl := py - py0 - 18.0; spr_part("screw", px0 + 44, py0 + 20, 8, minf(sl, 120.0))                      # the screw, as much of it as is out
	if sl > 120.0: spr_part("screw", px0 + 44, py0 + 140, 8, sl - 120.0)
	spr("press_side", px0, py0)
	if laid: R(px0 + 22, py0 + 173, 52, 3, P("ui_paper", 3)); R(px0 + 22, py0 + 173, 52, 1, P("ui_paper", 4))
	spr("platen", px0 + 16, py)
	var ky := _knob_y(); cylv(LEVER_X - 3, ky - 96, 6, 96, "iron", 4)                                          # the pull rod: one length of iron, sliding in its guide
	blk(LEVER_X - 8, py0 + 22, 16, 12, "iron", 2); blk(px0 + 60, py0 + 26, LEVER_X - 8.0 - px0 - 60.0, 4, "iron", 2)
	spr("knob_%d" % (1 if on_lever else 0), LEVER_X - 10, ky - 10)
	if step == 2:
		meter_v(372, REST, FULL - REST, pull, band_lo, band_hi, "")
		bar_h(270, 4, 62, in_band / need_hold(), P("leaf", 4), "")
		if n_ink > 1:                                                   # one lamp for each color still to print
			for j in n_ink:
				if j == pulls_done and ending < 0.0: ring(341 + j * 12, 8, 6, 1, P("gold", 4))
				ballm(341 + j * 12, 8, 4, String(step_of(DB.INK_COL[inks[j]])[0]) if j < pulls_done else "iron", 3 if j < pulls_done else 1)
		if not on_lever and not rearm and ending < 0.0: cue_ring(Vector2(LEVER_X, ky), 12.0); arrow(Vector2(LEVER_X - 16, ky + 6), Vector2(LEVER_X - 16, ky + 26))
	else: R(263, 0, 130, H, Color(P("shadow", 0), 0.45))
	if step >= 2: R(0, 22, 258, H - 22, Color(P("shadow", 0), 0.22))

func _print(r: Rect2) -> void:
	## What is on the sheet so far: every color pulled lies over the last, and with the final one the cards stand there whole.
	## (0.92.0: the creature at its own size, cut off at the edge of its frame, never shrunk to fit)
	if pulls_done <= 0: return
	var cards: Array = opts.get("cards", []); var whole: bool = pulls_done >= inks.size()
	for j in 6:
		var c := Rect2(r.position.x + 6 + (j % 3) * 44, r.position.y + 5 + (j / 3) * 39, 40, 35)
		for q in pulls_done:                                              # the frame of each card takes every color in turn
			var qc := snap(DB.INK_COL[inks[q]]); R(c.position.x, c.position.y, c.size.x, 1, Color(qc, 0.6)); R(c.position.x, c.end.y - 1, c.size.x, 1, Color(qc, 0.6)); R(c.position.x, c.position.y, 1, c.size.y, Color(qc, 0.6)); R(c.end.x - 1, c.position.y, 1, c.size.y, Color(qc, 0.6))
		if j >= cards.size(): continue
		var sp: Dictionary = G.card_art(cards[j])[3]; var win := Rect2(c.position.x + 2, c.position.y + 2, c.size.x - 4, c.size.y - 4)
		if not whole or printed < 1.0:
			for q in pulls_done:                                          # each color alone is a flat tint of the picture
				var qc2: Color = DB.INK_COL[inks[q]]; creature_crop(cards[j], win, Color(qc2.r, qc2.g, qc2.b, 0.45))
		if whole:
			R(win.position.x, win.position.y, win.size.x, win.size.y, Color(snap(DB.BIOME[sp.biome].col if DB.BIOME.has(sp.biome) else Color("6a6470")), printed * 0.5))
			creature_crop(cards[j], win, Color(1, 1, 1, printed))
