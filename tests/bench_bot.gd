class_name BenchBot
extends RefCounted
## Plays the station machines through the same mouse the player has, a frame at a time. `good` plays it well; otherwise
## it plays carelessly, so a test can see that care is what earns the grade. Used by the smoke test and by the screenshots.

static func act(g: WorkGame, good: bool) -> void:
	if g.get_script() == WorkPress: _proof(g, good)                     # the first press of all: the one every new game starts with
	elif g is WorkSheetStamper: _stamper(g, good)
	elif g is WorkSheetBeater: _beater(g, good)
	elif g is WorkSheetWire: _wire(g, good)
	elif g is WorkStirMuller: _muller(g, good)
	elif g is WorkStirRoller: _roller(g, good)
	elif g is WorkStirTriple: _triple(g, good)
	elif g is WorkPressHand: _hand_press(g, good)
	elif g is WorkPressPlaten: _platen(g, good)
	elif g is WorkPressRotary: _rotary(g, good)
	elif g is WorkPressAuto: _cylinder(g, good)
	elif g is WorkPourPump: _pump(g, good)
	elif g is WorkCutLever: _lever(g, good)
	elif g is WorkCutIron: _iron(g, good)
	elif g is WorkCutDie: _die(g, good)
	elif g is WorkPourTaps: _taps(g, good)
	elif g is WorkCrimpPocket: _pocket(g, good)
	elif g is WorkFilm: _film(g, good)
	elif g is WorkBind: _bind(g, good)
	elif g is WorkMat: _mat(g, good)
	elif g is WorkWeave: _weave(g, good)
	elif g is WorkTan: _tan(g, good)
	elif g is WorkSmelt: _smelt(g, good)
	else: _steady(g)

static func run(g: WorkGame, good: bool, limit := 4000, each := Callable()) -> float:
	## Plays the whole piece of work and gives back how it was marked. `each` is called every frame with the frame number.
	var res := [-1.0]; g.finished.connect(func(q: float): res[0] = q)
	for i in limit:
		if g.over or float(res[0]) >= 0.0: break
		if g.ending < 0.0 and (WorkGame.unsteady <= 0.0 or randf() < 0.4): act(g, good)      # an unsteady hand is late as well, now by a little, now by more
		g._process(1.0 / 30.0)
		if each.is_valid(): await each.call(i)
	return float(res[0])

static func _stamper(g: WorkSheetStamper, good: bool) -> void:
	if not g.open: g.down(g.knob()); g.up(); return
	for i in [2, 1, 0]:
		if (g.slots[i] as Dictionary).is_empty(): continue
		if float(g.slots[i].v) >= float(g.wants[i]) + (0.0 if good else 0.22): g.down(Vector2(g.TX[i] + 40.0, 210)); g.up()

static func _beater(g: WorkSheetBeater, good: bool) -> void:
	if g.step >= 2:
		if g.drained < 0.0: g.down(g.VALVE); g.up()
		return
	var w := g.want() + (0.0 if good or fmod(g.age, 2.0) < 0.8 else 0.2)
	if not (g.on_lever and g.held): g.down(g.knob())
	g.at(Vector2(g.SLOT.get_center().x, g.SLOT.position.y + w * g.SLOT.size.y))

static func _wire(g: WorkSheetWire, good: bool) -> void:
	if not g.locked:
		if not (g.on_lever and g.held): g.down(g.knob()); return
		var f := g.want + (0.0 if good else g.band * 0.95)
		if absf(g.flow - f) > 0.01: g.at(Vector2(g.SLOT.get_center().x, g.SLOT.end.y - f * g.SLOT.size.y))
		else: g.up()
		return
	if g.cut < g.batch and g.chop <= 0.0 and g.run > g.AT_KNIFE and g.edge_x() >= g.KNIFE + g.SHEET - (0.0 if good else 16.0): g.down(Vector2(g.KNIFE + 20.0, 150)); g.up()

static func _muller(g: WorkStirMuller, good: bool) -> void:
	if g.scraping:
		if not (g.on_knife and g.held): g.up(); g.down(g.knife); return
		var goal: Vector2 = g.JAR
		if g.left_on_slab() > 0.0 and g.load < g.total0 * 0.5:
			for i in g.film.size():
				if g.film[i] > 0.0: goal = g.SLAB.position + Vector2((i % g.GW) * g.C + 2, (i / g.GW) * g.C + 2); break
		g.at(g.knife + (goal - g.knife).limit_length(14.0)); return
	if (good and g.grit.is_empty()) or (not good and g.ground() >= 0.62): g.up(); g.down(g.KNIFE0); return
	if not (g.on and g.held): g.down(g.mull); return
	var to: Vector2 = g.MID
	if not g.grit.is_empty():
		var best := 99999.0
		for sp in g.grit:
			var d: float = (sp.p as Vector2).distance_to(g.mull)
			if d < best: best = d; to = sp.p
	to += Vector2.RIGHT.rotated(g.age * 9.0) * 9.0
	g.at(g.mull + (to - g.mull).limit_length(8.0 if good else 60.0))

static func _wheel(g: WorkGame, hub: Vector2, ang: float, arm: float, cw: bool, grabbed: bool) -> void:
	## One frame of turning a handwheel: take hold of its handle, then carry it a little way round.
	if not grabbed: g.down(hub + Vector2.RIGHT.rotated(ang) * arm); return
	g.at(hub + Vector2.RIGHT.rotated(ang + (0.16 if cw else -0.16)) * arm)

static func _roller(g: WorkStirRoller, good: bool) -> void:
	if g.busy(): return
	var w: float = float(g.wants[g.pass_n]) + (0.0 if good else g.tol() * 2.6)
	if absf(g.gap - w) > g.tol() * 0.4: _wheel(g, g.HUB, g.ang, g.ARM, g.gap > w, g.on_wheel and g.held)
	else: g.up(); g.down(g.knob()); g.up()

static func _triple(g: WorkStirTriple, good: bool) -> void:
	if g.going:                                                          # 1.7.1: hold the lever, easing off before the rolls get too hot; a careless hand never lets go
		var to: float = 0.72 if g.lump < 0.35 else 0.6
		var press: bool = g.heat + (g.fast - g.heat) * 0.35 < to if good else true
		if press and not g.held: g.down(g.knob())
		elif not press and g.held: g.up()
		return
	for i in 2:
		if g.grab >= 0 and g.grab != i: continue
		var w: float = float(g.wants[i]) + (0.0 if good else g.band * 2.6)
		if absf(float(g.gaps[i]) - w) > g.band * 0.45: _wheel(g, g.HUBS[i], float(g.angs[i]), g.ARM, float(g.gaps[i]) > w, g.grab == i and g.held); return
		elif g.grab == i: g.up()
	g.up(); g.down(g.knob())

static func _proof(g: WorkPress, good: bool) -> void:
	## The Proof Press. Each plate: load the roller on the slab, then two strokes across the plate that run off both ends, one over the top half and one
	## over the bottom. Then a sheet from the stack, set down on the plate. Then one pull for each color, eased down to stay in the green.
	if g.step == 0:
		if g.beat > 0.0: g.set_meta("bot_s", 0); return
		var st: int = int(g.get_meta("bot_s", 0)); var x0 := g.PLATE.position.x - 12.0; var x1 := g.PLATE.end.x + 12.0; var rows: Array = [g.PLATE.position.y + 21.0, g.PLATE.position.y + 63.0]
		if st == 0: g.at(g.SLAB.get_center()); g.set_meta("bot_s", 1)
		elif st == 1 or st == 3:
			g.at(Vector2(x0, float(rows[0 if st == 1 else 1]) + (0.0 if good else 9.0))); g.set_meta("bot_s", st + 1)
		elif st == 2 or st == 4:
			if g.mouse.x >= x1: g.set_meta("bot_s", st + 1 if st == 2 else 0)
			else: g.at(Vector2(g.mouse.x + (12.0 if good else 40.0), g.mouse.y))
	elif g.step == 1:
		if not g.carrying: g.down(g.STACK.get_center()); return
		g.at(g.PLATE.get_center() + (Vector2.ZERO if good else Vector2(7, 4)))
		if g.sheet.distance_to(g.mouse) < 0.6 and g.sheet_v.length() < 3.0: g.up()
	elif g.step == 2:
		if g.rearm:
			if g.held: g.up()
			return
		if not (g.on_lever and g.held): g.down(Vector2(g.LEVER_X, g._knob_y())); return
		g.at(Vector2(g.LEVER_X, g.REST + (0.74 if good else 0.97) * (g.FULL - g.REST) + g.creep + 0.3))

static func _hand_press(g: WorkPressHand, good: bool) -> void:
	if g.phase == 0:
		if not (g.on_roller and g.held): g.down(g.roller); return
		if good and g.inked() >= 0.999: g.up(); return
		if not good and g.inked() >= 0.5: g.up(); g.down(g.STACK.get_center()); g.up(); return
		var back: bool = g.has_meta("bot_back")
		if g.roller.x >= g.OUT + 51.0: g.set_meta("bot_back", true); back = true
		elif g.roller.x <= g.OUT - 50.0: g.remove_meta("bot_back"); back = false
		g.at(Vector2(g.roller.x + (7.0 if good else 24.0) * (-1.0 if back else 1.0), 150))
	elif g.phase == 1: g.up(); g.down(g.STACK.get_center()); g.up()
	elif g.phase == 2:
		var aim := g.IN + (0.0 if good else -12.0)
		if absf(g.bed - aim) > 1.5: _wheel(g, g.HUB, g.ang, g.ARM, g.bed < aim, g.on_crank and g.held)
		else: g.up(); g.down(g.knob())
	elif g.phase == 3:
		if not (g.on_bar and g.held): g.down(g.knob()); return
		g.at(Vector2(g.knob().x, g.PIV.y - 26.0 + 52.0 * ((g.lo + g.hi) / 2.0 if good or fmod(g.age, 0.9) < 0.3 else 1.0)))

static func _platen(g: WorkPressPlaten, good: bool) -> void:
	if not g.on: g.down(g.knob()); g.up(); return
	if g.can_feed() and g.ph >= (g.SWEET - 0.01 if good else 0.5): g.down(g.OPEN.get_center()); g.up()

static func _rotary(g: WorkPressRotary, good: bool) -> void:
	if g.going and g.on_lever and g.held:                                 # 1.7.1: into a middling gear (a careless hand goes flat out), then keep nudging whichever ink is furthest out
		var to := 0.35 if good else 1.0; var y := g.LEVER.y - 20.0 + (0.3 + 0.7 * to) * 46.0
		if absf(g.gear - to) > 0.03: g.at(Vector2(g.LEVER.x, g.mouse.y + clampf(y - g.knob().y, -6.0, 6.0))); return
		g.up(); return
	if g.going and not good: return
	var worst := -1; var bad := 0.012 if not g.going else g.band * 0.5
	for i in g.inks.size():
		var d := absf(float(g.keys[i]) - (float(g.wants[i]) + (0.0 if good else g.band * 2.4)))
		if d > bad and (g.going or worst < 0): bad = d; worst = i
	if g.grab >= 0 and g.held:
		var w: float = float(g.wants[g.grab]) + (0.0 if good else g.band * 2.4)
		if absf(float(g.keys[g.grab]) - w) > 0.012: g.at(Vector2(g.ux(g.grab), g.mouse.y + clampf(g.SLOT_Y + g.SLOT_H - w * g.SLOT_H - g.mouse.y, -9.0, 9.0) if g.going else g.SLOT_Y + g.SLOT_H - w * g.SLOT_H)); return
		g.up()
	if worst >= 0: g.down(g.key_at(worst)); return
	if not g.going: g.down(g.knob())

static func _lever(g: WorkCutLever, good: bool) -> void:
	if g.sheets.is_empty(): return
	var push: bool = not g.flush() and (good or g.stack_rect().end.x < g.BX + 20.0)
	if push or not g.armed:
		if g.pull > 0.05: g.up(); return                                # let the lever come back up first
		if not push: return
		if not (g.dragging and g.held): g.up(); g.down(g.stack_rect().get_center()); return
		g.at(g.mouse + Vector2(6, -3 if good else 0)); return
	if not (g.on_arm and g.held): g.up(); g.down(g.handle()); return
	g.at(Vector2(g.handle().x, g.mouse.y + 8.0))

static func _iron(g: WorkCutIron, good: bool) -> void:
	if g.busy(): return
	var w := g.want + (0.0 if good else g.band * 2.6)
	if g.grip < w:
		if not (g.holding and g.held): g.down(g.CLAMP.get_center())
		return
	g.up(); g.down(g.knob()); g.up()

static func _die(g: WorkCutDie, good: bool) -> void:
	if g.busy(): return
	var to: Vector2 = g.DIE.position + (Vector2.ZERO if good else Vector2(5, 3))
	if (g.pos - to).length() > 0.7:
		if not (g.dragging and g.held): g.down(g.pos + Vector2(60, 30)); return
		g.at(g.mouse + (to - g.pos).limit_length(4.0)); return
	g.up(); g.down(g.knob()); g.up()

static func _taps(g: WorkPourTaps, good: bool) -> void:
	if g.tip >= 0.0: return
	for i in g.n:
		if g.shut[i]: continue
		if not g.open[i]: g.down(g.tap(i)); g.up(); return
		if float(g.level[i]) >= float(g.want[i]) + (0.0 if good else 0.09): g.down(g.tap(i)); g.up(); return

static func _pocket(g: WorkCrimpPocket, good: bool) -> void:
	if g.got >= g.want_n or g.dropped >= 0.0 or g.full.has(g.nearest()): return
	if absf(g.miss() + (0.0 if good else 22.0)) <= 1.5: g.down(Vector2(g.CX, 130)); g.up()

static func _cylinder(g: WorkPressAuto, good: bool) -> void:
	if not g.laid:
		if g.fly < 0.0: g.down(g.STACK.get_center()); g.up()
		return
	if g.u >= 1.0: return
	if not (g.on_crank and g.held): g.down(g.handle()); return
	g.at(g.HUB + Vector2.RIGHT.rotated(g.ang + (0.2 if good else 0.9)) * g.ARM)

static func _pump(g: WorkPourPump, good: bool) -> void:
	if g.swap > 0.0 or g.ending >= 0.0 or g.layers.size() >= g.need.size(): g.up(); return
	if g.strokes >= int(g.need[g.layers.size()]) + (0 if good else 1): g.up(); return
	if not (g.on_lever and g.held): g.down(g.knob()); return
	g.at(Vector2(g.knob().x, g.PIV.y + (60.0 if g.armed else -60.0)))

static func _steady(g: WorkGame) -> void:
	## One frame of a steady hand at the benches BenchBot does not play: the first models and a few others.
	if g is WorkSheetRig:
		if g.phase == 0:
			if g.thick < g.want - 0.06:
				if not (g.on_lever and g.held): g.down(g.knob())
				g.at(Vector2(g.knob().x, g.PIV.y + 60.0))
			elif g.held: g.up()
	elif g is WorkSheet:
		if g.phase == 0: g.at(Vector2(170, 184) if g.thick < g.want - 0.01 else Vector2(170, 60))
		elif g.phase == 1: g.at(Vector2(170.0 + (14.0 if int(g.age * 10.0) % 2 == 0 else -14.0), 60))
	elif g is WorkStirMill:
		if g.open: return
		if g.shade < g.want - 0.01:
			if not (g.on_crank and g.held): g.down(g.handle()); g.set_meta("a", g.ang)
			var a: float = float(g.get_meta("a", g.ang)) + 0.14; g.set_meta("a", a); g.at(g.HUB + Vector2.RIGHT.rotated(a) * 34.0)
		else: g.up(); g.down(g.TAP + Vector2(0, -8)); g.up()
	elif g is WorkStir:
		if g.step == 0:
			if g.grab < 0:
				for b in g.bits:
					if not b["in"]: g.down(b.home); g.set_meta("k", 0); break
				return
			var k: int = int(g.get_meta("k", 0)) + 1; g.set_meta("k", k); var b: Dictionary = g.bits[g.grab]
			g.at((b.home as Vector2).lerp(g.POT + Vector2(10 * g.grab - 15, 8), minf(1.0, k / 6.0)))
			if k >= 7: g.up()
		elif g.step <= 2:
			if not g.stirring: g.down(g.POT + Vector2(30, 0)); g.set_meta("ang", 0.0)
			var aim: Vector2 = g.POT + Vector2.RIGHT.rotated(float(g.get_meta("ang", 0.0))) * 40.0
			if g.crushed() < 1.0:
				for bt in g.bits:
					if int(bt.hp) > 0: aim = bt.p; break
			else: g.set_meta("ang", float(g.get_meta("ang", 0.0)) + 0.12)
			g.at(aim)
			if g.crushed() >= 1.0 and g.shade >= g.want - 0.01: g.up(); g.down(g._button().get_center()); g.up()
	elif g is WorkCutShear:
		var st: int = int(g.get_meta("s", 0)); var k2: int = int(g.get_meta("k", 0)) + 1; g.set_meta("k", k2)
		if st == 0:
			if k2 == 1: g.set_meta("c", g.sheet_rect().get_center()); g.down(g.sheet_rect().get_center()); return
			g.at((g.get_meta("c") as Vector2) + Vector2(220.0 * minf(1.0, k2 / 12.0), 0))
			if k2 >= 13: g.up(); g.set_meta("s", 1); g.set_meta("k", 0)
		elif st == 1:
			if k2 == 1: g.down(g.handle()); return
			g.at(g.PIV + Vector2.RIGHT.rotated(lerpf(g.UP, 0.0, minf(1.0, k2 / 12.0))) * g.LEN)
			if k2 >= 17: g.up(); g.set_meta("s", 2); g.set_meta("k", 0)
		elif k2 >= 18: g.set_meta("s", 0); g.set_meta("k", 0)
	elif g is WorkCut:
		if g.ci >= g.paths.size(): return
		var pts: PackedVector2Array = g.paths[g.ci]
		if not g.cutting:
			var w8: int = int(g.get_meta("w", 0)) + 1; g.set_meta("w", w8)
			if w8 >= 8: g.set_meta("w", 0); g.set_meta("j", 0); g.down(pts[0])
			return
		var j: int = int(g.get_meta("j", 0)) + 2; g.set_meta("j", j); g.at(pts[mini(j, pts.size() - 1)])
		if j >= pts.size() - 1: g.up()
	elif g is WorkPour:
		if g.swap > 0.0: return
		var m: float = float(g.marks[g.layers.size()]) if g.layers.size() < g.marks.size() else 1.0; var fall := 0.0
		for f in g.falling: fall += float(f[0])
		if g.level + fall + g.flow * 0.12 < m - 0.004:
			if g.grab_y < 0.0: g.down(g.PIVOT + Vector2(-30, -30)); g.set_meta("y", g.PIVOT.y - 30.0)
			g.set_meta("y", minf(float(g.get_meta("y")) + 4.0, g.grab_y + 70.0)); g.at(Vector2(g.PIVOT.x - 30.0, float(g.get_meta("y"))))
		elif g.held: g.up()
	elif g is WorkCrimpBelt:
		for s in 2:
			if not g.sealed[s] and absf(g.seam_x(s) - g.JX) <= 1.5: g.down(Vector2(100, 100)); g.up(); return
	elif g is WorkCrimp:
		if g.step == 0:
			if not g.carrying: g.down(g.cards); g.set_meta("k", 0); return
			var k3: int = int(g.get_meta("k", 0)) + 1; g.set_meta("k", k3); g.at(g.CARDS.lerp(g.PACK.get_center(), minf(1.0, k3 / 8.0)))
			if k3 >= 9: g.up()
		elif not g.sealing:
			var w9: int = int(g.get_meta("w", 0)) + 1; g.set_meta("w", w9)
			if w9 >= 8: g.set_meta("w", 0); g.remove_meta("t"); g.down(g._start())
		else:
			var dir := 1.0 if g.seam == 0 else -1.0; var was: float = float(g.get_meta("t", g.age)); g.set_meta("t", g.age); g.at(Vector2(g.mouse.x + dir * 70.0 * clampf(g.age - was, 1.0 / 30.0, 0.3), g._seam_y()))

static func _film(g: WorkFilm, good: bool) -> void:
	if g is WorkFilmBar:
		if g.ci < 3:
			if not g.on:
				if g.down_a > 0.05: return                              # a hand needs a moment to go on to the next line
				g.down(Vector2(g.FILM.position.x + float(g.LINES[g.ci]) + (0.0 if good else 9.0), 120))
			elif float(g.melts[g.ci]) >= (0.7 if good else 0.45): g.up()
		elif not g.pulling: g.down(Vector2(150, 120))
		else: g.at(g.mouse + Vector2(9, 0))
	elif g is WorkFilmPress:
		if g.cut_t >= 0.0 or g.on:
			if g.on and g.melt >= (0.7 if good else 0.45): g.up()
			return
		var to := 1.0 if good else 0.92
		if absf(g.feed - to) > 0.01:
			if not g.on_film: g.up(); g.down(Vector2(60, 120)); return
			g.at(g.mouse + Vector2(clampf((to - g.feed) * 176.0, -9.0, 9.0), 0)); return
		if g.on_film: g.up(); return
		g.down(g.TREADLE.get_center())
	elif g is WorkFilmRoll:
		if not good: return
		if not g.on: g.down(Vector2(g.SLOT.get_center().x, g.y_of(g.heat))); return
		g.at(Vector2(g.SLOT.get_center().x, g.mouse.y + clampf(g.y_of(g.want(4.0)) - g.mouse.y, -5.0, 5.0)))
static func _bind(g: WorkBind, good: bool) -> void:
	if g.step >= 2 and g.fitted > 0.0: return
	if g is WorkBindHand:
		if g.step == 0:
			if g.poke <= 0.0: g.down((g.marks[g.holes.size()] as Vector2) + (Vector2.ZERO if good else Vector2(7, 4))); g.up()
		elif not g.sewing: g.down(g.needle)
		else: var to: Vector2 = g.holes[mini(g.at_n, g.holes.size() - 1)]; g.at(g.needle + (to - g.needle).limit_length(7.0) + (Vector2.ZERO if good else Vector2(0, 14.0 * sin(g.age * 9.0))))
	elif g is WorkBindWheel:
		if g.step == 0:
			if not g.on: g.down(g.wheel); return
			g.at(g.pts[mini(g.idx + (1 if good else 9), g.pts.size() - 1)] + (Vector2.ZERO if good else Vector2(6, 5)))
		elif not g.pulling:
			if g.pull < 0.05: g.down(g.HANDLE)
		elif g.pull >= (0.7 if good else 0.4): g.up()
	elif g is WorkBindTreadle:
		var x: float = g.NEEDLE.x + (g._line(g.d + 8.0) if good else 0.0) / 0.75
		if not g.held: g.down(Vector2(x, 150)); return
		g.at(Vector2(g.mouse.x + clampf(x - g.mouse.x, -11.0, 11.0), 150))
static func _mat(g: WorkMat, good: bool) -> void:
	if g is WorkMatHand:
		if g.fly >= 0.0 or g.rows.size() >= g.want.size(): return
		if fmod(g.age, 0.1) > 0.034: return                              # about ten clicks a second at the most
		if good or g.rows.size() % 2 == 0:
			for i in 6:
				if g.lift[i] != g.want[g.rows.size()][i]: g.down(Vector2(g.MAT.position.x + (i + 0.5) * g.CW, g.TABS_Y + 4)); g.up(); return
		g.down(g.home(g.from_left)); g.up()
	elif g is WorkMatPedal:
		if g.fly >= 0.0 or g.rows.size() >= g.want.size() or g.beat > 0.2: return
		g.down(g.pedal(int(g.want[g.rows.size()]) if good else 0).get_center()); g.up()
	elif g is WorkMatCards:
		if not g.hit and g.ph >= (0.99 if good else 0.6): g.down(Vector2(196, 140)); g.up()
static func _weave(g: WorkWeave, good: bool) -> void:
	if g.tier >= 3:
		if g.broken >= 0 and g.broken_t > (0.35 if good else 1.2): g.down(Vector2(g.thread_x(g.broken), g._lane_y(0.0))); g.up()
		return
	if g.phase == 0 and g.tier == 2:
		if g.fly >= 0.0: return
		if not g.on_cord: g.down(g.cord()); return
		var w: float = g.want + (0.0 if good else 0.25)
		if absf(g.tug - w) < 0.02: g.up()
		else: g.at(g.CORD + Vector2(0, (g.tug + clampf(w - g.tug, -0.09, 0.09)) * g.CORD_L))
	elif g.phase == 0:
		if not g.carrying: g.down(g.sh); return
		var x: float = g.sh.x + (9.0 if g._from_left() else -9.0); g.at(Vector2(x, g._lane_y(x) + (0.0 if good else 12.0)))
	elif not g.on_beat: g.up(); g.down(Vector2(196, g._beat_y()))
	else:
		var to: float = (g._fell() - g._beat_top()) / (g._beat_end() - g._beat_top()) if good else 1.0
		if absf(g.beat - to) < 0.01: g.up()
		else: g.at(Vector2(196, lerpf(g._beat_top(), g._beat_end(), move_toward(g.beat, to, 0.07))))
static func _tan(g: WorkTan, good: bool) -> void:
	if g.step == 0:
		var dir: float = float(g.get_meta("dir", 1.0)); var lane: float = g.wide * g.CW * 2.0 + g.CW; var i: int = int(g.get_meta("lane", 0))
		var y: float = g.HIDE.position.y + minf(g.HIDE.size.y - 4.0, (i + 0.5) * lane); var x0: float = g.HIDE.position.x - 6.0; var x1: float = g.HIDE.end.x + 6.0
		if not g.scraping: g.down(Vector2(x0 if dir > 0.0 else x1, y)); return
		if absf(g.mouse.y - y) > 1.0: g.at(Vector2(g.mouse.x, move_toward(g.mouse.y, y, 9.0))); return
		g.at(g.mouse + Vector2(dir * (8.5 if good else 30.0), 0))
		if g.mouse.x > x1 or g.mouse.x < x0: g.set_meta("dir", -dir); g.set_meta("lane", (i + 1) % int(ceilf(g.HIDE.size.y / lane)))
		return
	if g.grab < 0:
		g.up()
		for c in g.cords:
			if not c.done: g.down(g._peg(c)); return
		return
	var c2: Dictionary = g.cords[g.grab]; var to: float = float(c2.want) + (g.SLIP if good else 0.0)
	if absf(float(c2.pull) - to) < 0.01: g.up()
	else: g.at(c2.at + c2.dir * (14.0 + 44.0 * move_toward(float(c2.pull), to, 0.09)))
static func _smelt(g: WorkSmelt, good: bool) -> void:
	if g.step < 2:
		if g.lift_t >= 0.0: g.up(); return
		if not g.grabbing:
			if g.pump < 0.05 and (g.heat + g.surge < (g.lo + g.hi) / 2.0 if good else true): g.down(g.grip())
			return
		if g.pump >= 0.98: g.up()
		else: g.at(g.mouse + Vector2(0, g._grip_span() * 0.14))
	elif g.casting < 0.0:
		# each clump is shoved toward the lip: the blade goes round behind it, then through it
		var lipv: Vector2 = Vector2.from_angle(g.LIP); var best = null; var far := -1.0
		for c in g.clumps:
			if float(c.out) < 0.0:
				var d: float = ((c.p as Vector2) - g.C - lipv * g.RI).length()
				if best == null or d > far: far = d; best = c
		if best == null: return
		var to_lip: Vector2 = (g.C + lipv * (g.RI + 14.0) - (best.p as Vector2)).normalized(); var behind: Vector2 = (best.p as Vector2) - to_lip * (float(best.r) + g.RS + 5.0)
		if not g.held:
			if g.mouse.distance_to(behind) > 3.0: g.at(behind)
			else: g.set_meta("shove", 0); g.down(behind)
			return
		var n: int = int(g.get_meta("shove", 0)) + 1; g.set_meta("shove", n); var sp: float = (130.0 if good else 420.0) / 30.0
		g.at(g.mouse + (g.C + lipv * (g.RI + 24.0) - g.mouse).limit_length(sp))
		if g.mouse.distance_to(g.C + lipv * (g.RI + 24.0)) < 3.0 or n > 60: g.up()
